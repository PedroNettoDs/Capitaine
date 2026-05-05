import secrets
import logging

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods, require_POST
from django.conf import settings

from apps.produtos.models import Produto
from apps.fiscal.models import ConfigFiscal, NotaFiscal
from .models import CredencialMarketplace, PedidoMarketplace

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------
# Dashboard de pedidos
# ------------------------------------------------------------------

def dashboard(request):
    pedidos = PedidoMarketplace.objects.select_related(
        "produto_sugerido", "nota_fiscal"
    ).all()[:100]

    try:
        ml_cred = CredencialMarketplace.objects.get(marketplace="ml")
    except CredencialMarketplace.DoesNotExist:
        ml_cred = None

    try:
        shopee_cred = CredencialMarketplace.objects.get(marketplace="shopee")
    except CredencialMarketplace.DoesNotExist:
        shopee_cred = None

    return render(request, "integracoes/dashboard.html", {
        "pedidos": pedidos,
        "ml_cred": ml_cred,
        "shopee_cred": shopee_cred,
        "aguardando_nfe": sum(1 for p in pedidos if p.aguardando_nfe),
    })


# ------------------------------------------------------------------
# Sincronizar ambos os marketplaces
# ------------------------------------------------------------------

@require_POST
def sincronizar(request):
    total = 0
    erros = []

    try:
        ml_cred = CredencialMarketplace.objects.get(marketplace="ml", ativo=True)
        from .services.mercadolivre import MercadoLivreService
        total += MercadoLivreService().sincronizar_pedidos(ml_cred)
    except CredencialMarketplace.DoesNotExist:
        pass
    except Exception as e:
        logger.error("Erro sync ML: %s", e)
        erros.append(f"Mercado Livre: {e}")

    try:
        shopee_cred = CredencialMarketplace.objects.get(marketplace="shopee", ativo=True)
        from .services.shopee import ShopeeService
        total += ShopeeService().sincronizar_pedidos(shopee_cred)
    except CredencialMarketplace.DoesNotExist:
        pass
    except Exception as e:
        logger.error("Erro sync Shopee: %s", e)
        erros.append(f"Shopee: {e}")

    if erros:
        messages.error(request, "Erros no sync: " + " | ".join(erros))
    else:
        messages.success(request, f"Sync concluído — {total} novo(s) pedido(s) importado(s).")

    return redirect("integracoes:dashboard")


# ------------------------------------------------------------------
# Mercado Livre OAuth2
# ------------------------------------------------------------------

def ml_connect(request):
    if not settings.ML_APP_ID:
        messages.error(request, "Configure ML_APP_ID e ML_CLIENT_SECRET no .env.local.")
        return redirect("integracoes:dashboard")

    state = secrets.token_urlsafe(16)
    request.session["ml_oauth_state"] = state

    from .services.mercadolivre import MercadoLivreService
    url = MercadoLivreService().url_autorizacao(state)
    return redirect(url)


def ml_callback(request):
    code = request.GET.get("code")
    state = request.GET.get("state")

    if not code or state != request.session.pop("ml_oauth_state", None):
        messages.error(request, "Autorização do Mercado Livre inválida ou expirada.")
        return redirect("integracoes:dashboard")

    try:
        from .services.mercadolivre import MercadoLivreService
        from datetime import timedelta
        from django.utils import timezone

        svc = MercadoLivreService()
        dados = svc.trocar_code_por_token(code)

        cred, _ = CredencialMarketplace.objects.update_or_create(
            marketplace="ml",
            defaults={
                "ml_user_id": str(dados["user_id"]),
                "token_expires_at": timezone.now() + timedelta(seconds=dados["expires_in"]),
                "ativo": True,
            },
        )
        cred.access_token = dados["access_token"]
        cred.refresh_token = dados["refresh_token"]
        cred.save()

        messages.success(request, "Mercado Livre conectado com sucesso!")
    except Exception as e:
        logger.error("Erro no callback ML: %s", e)
        messages.error(request, f"Erro ao conectar Mercado Livre: {e}")

    return redirect("integracoes:dashboard")


# ------------------------------------------------------------------
# Shopee Auth
# ------------------------------------------------------------------

def shopee_connect(request):
    if not settings.SHOPEE_PARTNER_ID or not settings.SHOPEE_PARTNER_KEY:
        messages.error(request, "Configure SHOPEE_PARTNER_ID e SHOPEE_PARTNER_KEY no .env.local.")
        return redirect("integracoes:dashboard")

    from .services.shopee import ShopeeService
    url = ShopeeService().url_autorizacao()
    return redirect(url)


def shopee_callback(request):
    code = request.GET.get("code")
    shop_id = request.GET.get("shop_id")

    if not code or not shop_id:
        messages.error(request, "Callback da Shopee inválido — code ou shop_id ausentes.")
        return redirect("integracoes:dashboard")

    try:
        from .services.shopee import ShopeeService
        from datetime import timedelta
        from django.utils import timezone

        svc = ShopeeService()
        dados = svc.trocar_code_por_token(code, int(shop_id))

        cred, _ = CredencialMarketplace.objects.update_or_create(
            marketplace="shopee",
            defaults={
                "shop_id": str(shop_id),
                "token_expires_at": timezone.now() + timedelta(seconds=dados.get("expire_in", 14400)),
                "ativo": True,
            },
        )
        cred.access_token = dados["access_token"]
        cred.refresh_token = dados["refresh_token"]
        cred.save()

        messages.success(request, "Shopee conectada com sucesso!")
    except Exception as e:
        logger.error("Erro no callback Shopee: %s", e)
        messages.error(request, f"Erro ao conectar Shopee: {e}")

    return redirect("integracoes:dashboard")


# ------------------------------------------------------------------
# Emitir NF-e a partir de um pedido
# ------------------------------------------------------------------

@require_http_methods(["GET", "POST"])
def emitir_nfe_pedido(request, pk):
    pedido = get_object_or_404(PedidoMarketplace, pk=pk)
    produtos = Produto.objects.all()

    if request.method == "POST":
        produto_id = request.POST.get("produto")
        quantidade = request.POST.get("quantidade", "1")

        try:
            produto = Produto.objects.get(id=produto_id)
            config = ConfigFiscal.objects.first()

            if not config:
                messages.error(request, "Configuração fiscal não encontrada. Cadastre no admin.")
                return redirect("integracoes:emitir_nfe_pedido", pk=pk)

            from apps.fiscal.services import NFeService

            numero = config.proximo_numero_nfe
            config.proximo_numero_nfe += 1
            config.save(update_fields=["proximo_numero_nfe"])

            svc = NFeService(config)
            chave = svc.gerar_chave_acesso(numero, config.serie_nfe)

            nota = NotaFiscal.objects.create(
                config=config,
                numero=numero,
                chave_acesso=chave,
                produto=produto,
                quantidade=quantidade,
            )

            sucesso = svc.emitir(nota, produto, quantidade)

            if sucesso:
                pedido.nota_fiscal = nota
                pedido.status = "nfe_emitida"
                pedido.save(update_fields=["nota_fiscal", "status"])
                messages.success(request, f"NF-e {numero:06d} autorizada!")
                return redirect("fiscal:lista")
            else:
                messages.error(request, f"NF-e rejeitada: {nota.mensagem}")

        except Produto.DoesNotExist:
            messages.error(request, "Produto não encontrado.")
        except Exception as e:
            messages.error(request, f"Erro: {e}")

        return redirect("integracoes:emitir_nfe_pedido", pk=pk)

    # GET — pré-preencher com dados do pedido
    qtd_sugerida = 1
    if pedido.itens:
        qtd_sugerida = pedido.itens[0].get("quantidade", 1)

    return render(request, "integracoes/emitir_pedido.html", {
        "pedido": pedido,
        "produtos": produtos,
        "produto_sugerido": pedido.produto_sugerido,
        "qtd_sugerida": qtd_sugerida,
    })
