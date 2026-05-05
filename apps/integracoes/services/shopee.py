"""
Shopee Open Platform v2 — HMAC-SHA256 + sync de pedidos.
Docs: https://open.shopee.com/documents
"""
import hashlib
import hmac
import logging
import time
from datetime import timedelta

import requests
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

SHOPEE_BASE = "https://partner.shopeemobile.com"


class ShopeeService:

    def __init__(self):
        self.partner_id = settings.SHOPEE_PARTNER_ID
        self.partner_key = settings.SHOPEE_PARTNER_KEY
        self.redirect_uri = settings.SHOPEE_REDIRECT_URI

    # ------------------------------------------------------------------
    # Assinatura HMAC-SHA256
    # ------------------------------------------------------------------

    def _sign(self, path: str, timestamp: int, access_token: str = "", shop_id: int = 0) -> str:
        base = f"{self.partner_id}{path}{timestamp}{access_token}{shop_id}"
        return hmac.new(
            self.partner_key.encode(),
            base.encode(),
            hashlib.sha256,
        ).hexdigest()

    def _base_params(self, path: str, access_token: str = "", shop_id: int = 0) -> dict:
        ts = int(time.time())
        return {
            "partner_id": self.partner_id,
            "timestamp": ts,
            "sign": self._sign(path, ts, access_token, shop_id),
            **({"access_token": access_token} if access_token else {}),
            **({"shop_id": shop_id} if shop_id else {}),
        }

    # ------------------------------------------------------------------
    # Auth
    # ------------------------------------------------------------------

    def url_autorizacao(self) -> str:
        path = "/api/v2/shop/auth_partner"
        ts = int(time.time())
        sign = self._sign(path, ts)
        return (
            f"{SHOPEE_BASE}{path}"
            f"?partner_id={self.partner_id}"
            f"&timestamp={ts}"
            f"&sign={sign}"
            f"&redirect={self.redirect_uri}"
        )

    def trocar_code_por_token(self, code: str, shop_id: int) -> dict:
        path = "/api/v2/auth/token/get"
        params = self._base_params(path)
        resp = requests.post(
            f"{SHOPEE_BASE}{path}",
            json={"code": code, "shop_id": shop_id, "partner_id": self.partner_id},
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()

    def _renovar_token(self, credencial) -> None:
        if not credencial.token_expirado():
            return
        logger.info("Shopee: renovando access_token...")
        path = "/api/v2/auth/access_token/get"
        shop_id = int(credencial.shop_id)
        params = self._base_params(path)
        resp = requests.post(
            f"{SHOPEE_BASE}{path}",
            json={
                "refresh_token": credencial.refresh_token,
                "partner_id": self.partner_id,
                "shop_id": shop_id,
            },
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        dados = resp.json()
        credencial.access_token = dados["access_token"]
        credencial.refresh_token = dados["refresh_token"]
        credencial.token_expires_at = timezone.now() + timedelta(seconds=dados.get("expire_in", 14400))
        credencial.save(update_fields=["_access_token", "_refresh_token", "token_expires_at"])

    def _get(self, credencial, path: str, extra_params: dict = None) -> dict:
        self._renovar_token(credencial)
        shop_id = int(credencial.shop_id)
        params = self._base_params(path, credencial.access_token, shop_id)
        params.update(extra_params or {})
        resp = requests.get(f"{SHOPEE_BASE}{path}", params=params, timeout=20)
        resp.raise_for_status()
        return resp.json()

    def _post(self, credencial, path: str, body: dict) -> dict:
        self._renovar_token(credencial)
        shop_id = int(credencial.shop_id)
        params = self._base_params(path, credencial.access_token, shop_id)
        resp = requests.post(f"{SHOPEE_BASE}{path}", json=body, params=params, timeout=20)
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # Sync de pedidos
    # ------------------------------------------------------------------

    def sincronizar_pedidos(self, credencial) -> int:
        from apps.integracoes.models import PedidoMarketplace

        novos = 0
        agora = int(time.time())
        sete_dias = agora - 7 * 24 * 3600

        dados = self._get(
            credencial,
            "/api/v2/order/get_order_list",
            extra_params={
                "time_range_field": "create_time",
                "time_from": sete_dias,
                "time_to": agora,
                "page_size": 50,
                "order_status": "READY_TO_SHIP",
            },
        )

        order_list = dados.get("response", {}).get("order_list", [])
        if not order_list:
            credencial.ultimo_sync = timezone.now()
            credencial.save(update_fields=["ultimo_sync"])
            return 0

        # Filtrar os que ainda não foram importados
        order_sns = [o["order_sn"] for o in order_list]
        ja_importados = set(
            PedidoMarketplace.objects.filter(
                marketplace="shopee", order_id__in=order_sns
            ).values_list("order_id", flat=True)
        )
        novos_sns = [sn for sn in order_sns if sn not in ja_importados]

        if not novos_sns:
            credencial.ultimo_sync = timezone.now()
            credencial.save(update_fields=["ultimo_sync"])
            return 0

        # Buscar detalhes em lote (máx 50 por chamada)
        detalhes_resp = self._post(
            credencial,
            "/api/v2/order/get_order_detail",
            body={
                "order_sn_list": novos_sns,
                "field_list": [
                    "order_sn", "buyer_username", "recipient_address",
                    "total_amount", "create_time", "item_list",
                ],
            },
        )

        for pedido_raw in detalhes_resp.get("response", {}).get("order_detail_list", []):
            order_id = pedido_raw["order_sn"]
            itens = [
                {
                    "nome": item["item_name"],
                    "sku": item.get("model_sku") or item.get("item_sku") or "",
                    "quantidade": item.get("model_quantity_purchased", 1),
                    "preco_unitario": float(item.get("model_discounted_price", 0)),
                }
                for item in pedido_raw.get("item_list", [])
            ]

            from apps.integracoes.services.mercadolivre import MercadoLivreService
            produto_sugerido = MercadoLivreService._match_produto(itens)

            pedido = PedidoMarketplace(
                marketplace="shopee",
                order_id=order_id,
                comprador_nome=pedido_raw.get("buyer_username", ""),
                valor_total=pedido_raw.get("total_amount", 0),
                data_pedido=timezone.datetime.fromtimestamp(
                    pedido_raw["create_time"], tz=timezone.get_current_timezone()
                ),
                produto_sugerido=produto_sugerido,
            )
            pedido.itens = itens
            pedido.save()
            novos += 1

        credencial.ultimo_sync = timezone.now()
        credencial.save(update_fields=["ultimo_sync"])
        logger.info("Shopee: %d novos pedidos importados", novos)
        return novos
