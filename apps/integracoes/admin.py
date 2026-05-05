from django.contrib import admin
from .models import CredencialMarketplace, PedidoMarketplace


@admin.register(CredencialMarketplace)
class CredencialAdmin(admin.ModelAdmin):
    list_display = ("marketplace", "ativo", "ml_user_id", "shop_id", "token_expires_at", "ultimo_sync")
    readonly_fields = ("atualizado_em", "token_expires_at", "ultimo_sync")


@admin.register(PedidoMarketplace)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("order_id", "marketplace", "comprador_nome", "valor_total", "status", "data_pedido")
    list_filter = ("marketplace", "status")
    readonly_fields = ("sincronizado_em", "itens_json")
    search_fields = ("order_id", "comprador_nome")
