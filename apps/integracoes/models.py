import json
from django.db import models
from django.conf import settings
from django.utils import timezone


class CredencialMarketplace(models.Model):
    ML = "ml"
    SHOPEE = "shopee"
    CHOICES = [(ML, "Mercado Livre"), (SHOPEE, "Shopee")]

    marketplace = models.CharField("Marketplace", max_length=10, choices=CHOICES, unique=True)

    _access_token = models.BinaryField(null=True, blank=True, db_column="access_token")
    _refresh_token = models.BinaryField(null=True, blank=True, db_column="refresh_token")
    token_expires_at = models.DateTimeField("Expira em", null=True, blank=True)

    # ML: user_id do vendedor retornado no OAuth
    ml_user_id = models.CharField("User ID (ML)", max_length=50, blank=True)

    # Shopee: shop_id retornado no callback
    shop_id = models.CharField("Shop ID (Shopee)", max_length=50, blank=True)

    ativo = models.BooleanField("Conectado", default=False)
    atualizado_em = models.DateTimeField(auto_now=True)
    ultimo_sync = models.DateTimeField("Último sync", null=True, blank=True)

    class Meta:
        verbose_name = "Credencial Marketplace"
        verbose_name_plural = "Credenciais Marketplaces"

    def __str__(self):
        return f"{self.get_marketplace_display()} — {'✓ conectado' if self.ativo else '✗ desconectado'}"

    def _fernet(self):
        from cryptography.fernet import Fernet
        return Fernet(settings.FERNET_KEY.encode())

    @property
    def access_token(self):
        if not self._access_token or not settings.FERNET_KEY:
            return None
        return self._fernet().decrypt(bytes(self._access_token)).decode()

    @access_token.setter
    def access_token(self, valor):
        self._access_token = self._fernet().encrypt(valor.encode()) if valor else None

    @property
    def refresh_token(self):
        if not self._refresh_token or not settings.FERNET_KEY:
            return None
        return self._fernet().decrypt(bytes(self._refresh_token)).decode()

    @refresh_token.setter
    def refresh_token(self, valor):
        self._refresh_token = self._fernet().encrypt(valor.encode()) if valor else None

    def token_expirado(self):
        if not self.token_expires_at:
            return True
        from datetime import timedelta
        return timezone.now() >= self.token_expires_at - timedelta(minutes=5)


class PedidoMarketplace(models.Model):
    STATUS_CHOICES = [
        ("novo", "Novo"),
        ("nfe_emitida", "NF-e Emitida"),
        ("cancelado", "Cancelado"),
    ]
    MP_CHOICES = [("ml", "Mercado Livre"), ("shopee", "Shopee")]

    marketplace = models.CharField("Marketplace", max_length=10, choices=MP_CHOICES)
    order_id = models.CharField("ID do Pedido", max_length=100)

    comprador_nome = models.CharField("Comprador", max_length=200, blank=True)
    comprador_cpf = models.CharField("CPF/CNPJ", max_length=14, blank=True)
    comprador_email = models.CharField("E-mail", max_length=200, blank=True)

    # JSON string: [{nome, quantidade, preco_unitario, sku}]
    itens_json = models.TextField("Itens (JSON)", default="[]")

    valor_total = models.DecimalField("Valor Total", max_digits=10, decimal_places=2)
    data_pedido = models.DateTimeField("Data do Pedido")
    status = models.CharField("Status", max_length=20, choices=STATUS_CHOICES, default="novo")

    nota_fiscal = models.OneToOneField(
        "fiscal.NotaFiscal",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        verbose_name="NF-e",
        related_name="pedido_origem",
    )
    produto_sugerido = models.ForeignKey(
        "produtos.Produto",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        verbose_name="Produto sugerido",
        related_name="pedidos_marketplace",
    )

    sincronizado_em = models.DateTimeField("Sincronizado em", auto_now_add=True)

    class Meta:
        verbose_name = "Pedido Marketplace"
        verbose_name_plural = "Pedidos Marketplace"
        unique_together = [("marketplace", "order_id")]
        ordering = ["-data_pedido"]

    def __str__(self):
        return f"{self.get_marketplace_display()} #{self.order_id}"

    @property
    def itens(self):
        try:
            return json.loads(self.itens_json)
        except (json.JSONDecodeError, TypeError):
            return []

    @itens.setter
    def itens(self, valor):
        self.itens_json = json.dumps(valor, ensure_ascii=False)

    @property
    def primeiro_item_nome(self):
        itens = self.itens
        return itens[0]["nome"] if itens else "—"

    @property
    def aguardando_nfe(self):
        return self.status == "novo" and self.nota_fiscal_id is None
