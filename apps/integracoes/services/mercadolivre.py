"""
Mercado Livre — OAuth2 Authorization Code + sync de pedidos.
Docs: https://developers.mercadolivre.com.br/
"""
import logging
from datetime import timedelta

import requests
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

ML_AUTH_URL = "https://auth.mercadolivre.com.br/authorization"
ML_TOKEN_URL = "https://api.mercadolibre.com/oauth/token"
ML_API = "https://api.mercadolibre.com"


class MercadoLivreService:

    def __init__(self):
        self.app_id = settings.ML_APP_ID
        self.client_secret = settings.ML_CLIENT_SECRET
        self.redirect_uri = settings.ML_REDIRECT_URI

    # ------------------------------------------------------------------
    # OAuth
    # ------------------------------------------------------------------

    def url_autorizacao(self, state: str) -> str:
        return (
            f"{ML_AUTH_URL}"
            f"?response_type=code"
            f"&client_id={self.app_id}"
            f"&redirect_uri={self.redirect_uri}"
            f"&state={state}"
        )

    def trocar_code_por_token(self, code: str) -> dict:
        resp = requests.post(
            ML_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": self.app_id,
                "client_secret": self.client_secret,
                "code": code,
                "redirect_uri": self.redirect_uri,
            },
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()

    def _renovar_token_se_necessario(self, credencial):
        if not credencial.token_expirado():
            return
        logger.info("ML: renovando access_token...")
        resp = requests.post(
            ML_TOKEN_URL,
            data={
                "grant_type": "refresh_token",
                "client_id": self.app_id,
                "client_secret": self.client_secret,
                "refresh_token": credencial.refresh_token,
            },
            timeout=15,
        )
        resp.raise_for_status()
        dados = resp.json()
        credencial.access_token = dados["access_token"]
        credencial.refresh_token = dados["refresh_token"]
        credencial.token_expires_at = timezone.now() + timedelta(seconds=dados["expires_in"])
        credencial.save(update_fields=["_access_token", "_refresh_token", "token_expires_at"])
        logger.info("ML: token renovado, expira em %s", credencial.token_expires_at)

    def _get(self, credencial, path: str, params: dict = None):
        self._renovar_token_se_necessario(credencial)
        resp = requests.get(
            f"{ML_API}{path}",
            headers={"Authorization": f"Bearer {credencial.access_token}"},
            params=params or {},
            timeout=20,
        )
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # Sync de pedidos
    # ------------------------------------------------------------------

    def sincronizar_pedidos(self, credencial) -> int:
        from apps.integracoes.models import PedidoMarketplace
        from apps.produtos.models import Produto

        seller_id = credencial.ml_user_id
        offset = 0
        novos = 0

        while True:
            dados = self._get(
                credencial,
                "/orders/search",
                params={
                    "seller": seller_id,
                    "order.status": "paid",
                    "sort": "date_desc",
                    "offset": offset,
                    "limit": 50,
                },
            )
            resultados = dados.get("results", [])
            if not resultados:
                break

            for pedido_raw in resultados:
                order_id = str(pedido_raw["id"])
                if PedidoMarketplace.objects.filter(marketplace="ml", order_id=order_id).exists():
                    continue  # já importado

                itens = [
                    {
                        "nome": item["item"]["title"],
                        "sku": item["item"].get("seller_sku") or item["item"].get("seller_custom_field") or "",
                        "quantidade": item["quantity"],
                        "preco_unitario": float(item["unit_price"]),
                    }
                    for item in pedido_raw.get("order_items", [])
                ]

                buyer = pedido_raw.get("buyer", {})
                comprador_nome = buyer.get("nickname") or buyer.get("full_name") or ""
                comprador_email = buyer.get("email") or ""

                produto_sugerido = self._match_produto(itens)

                pedido = PedidoMarketplace(
                    marketplace="ml",
                    order_id=order_id,
                    comprador_nome=comprador_nome,
                    comprador_email=comprador_email,
                    valor_total=pedido_raw.get("total_amount", 0),
                    data_pedido=pedido_raw["date_created"],
                    produto_sugerido=produto_sugerido,
                )
                pedido.itens = itens
                pedido.save()
                novos += 1

            if len(resultados) < 50:
                break
            offset += 50

        credencial.ultimo_sync = timezone.now()
        credencial.save(update_fields=["ultimo_sync"])
        logger.info("ML: %d novos pedidos importados", novos)
        return novos

    @staticmethod
    def _match_produto(itens: list):
        from apps.produtos.models import Produto

        if not itens:
            return None

        primeiro = itens[0]

        # Camada 1: SKU externo exato
        sku = primeiro.get("sku", "").strip()
        if sku:
            p = Produto.objects.filter(sku_externo=sku).first()
            if p:
                return p

        # Camada 2: nome substring (case-insensitive)
        nome = primeiro["nome"].lower()
        for p in Produto.objects.all():
            pn = p.nome.lower()
            if pn in nome or nome in pn:
                return p

        return None
