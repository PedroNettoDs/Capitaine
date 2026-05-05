from django.db import models
from django.conf import settings


class Certificado(models.Model):
    cnpj = models.CharField("CNPJ", max_length=14, unique=True)
    caminho_arquivo = models.FileField("Arquivo .p12", upload_to="certs/")
    _senha = models.BinaryField("Senha (criptografada)", null=True, blank=True, db_column="senha")
    ativo = models.BooleanField("Ativo", default=True)

    class Meta:
        verbose_name = "Certificado Digital"
        verbose_name_plural = "Certificados Digitais"

    def __str__(self):
        return f"Certificado A1 — {self.cnpj}"

    @property
    def senha(self):
        if not self._senha:
            return None
        if not settings.FERNET_KEY:
            return None
        from cryptography.fernet import Fernet
        return Fernet(settings.FERNET_KEY.encode()).decrypt(bytes(self._senha)).decode()

    @senha.setter
    def senha(self, valor):
        if valor and settings.FERNET_KEY:
            from cryptography.fernet import Fernet
            self._senha = Fernet(settings.FERNET_KEY.encode()).encrypt(valor.encode())


class ConfigFiscal(models.Model):
    REGIME_CHOICES = [(1, "Simples Nacional"), (3, "Regime Normal")]
    AMBIENTE_CHOICES = [(1, "Produção"), (2, "Homologação")]

    cnpj = models.CharField("CNPJ", max_length=14, unique=True)
    razao_social = models.CharField("Razão Social", max_length=150)
    nome_fantasia = models.CharField("Nome Fantasia", max_length=150, blank=True)
    inscricao_estadual = models.CharField("Inscrição Estadual", max_length=20)

    logradouro = models.CharField("Logradouro", max_length=150)
    numero = models.CharField("Número", max_length=10)
    bairro = models.CharField("Bairro", max_length=100)
    municipio_ibge = models.CharField("Cód. Município IBGE", max_length=7)
    uf = models.CharField("UF", max_length=2, default="SP")
    cep = models.CharField("CEP", max_length=8)

    regime_tributario = models.IntegerField("Regime Tributário", choices=REGIME_CHOICES, default=1)
    ambiente = models.IntegerField("Ambiente SEFAZ", choices=AMBIENTE_CHOICES, default=2)
    certificado = models.OneToOneField(Certificado, on_delete=models.PROTECT, verbose_name="Certificado")

    proximo_numero_nfe = models.PositiveIntegerField("Próximo nº NF-e", default=1)
    serie_nfe = models.PositiveIntegerField("Série NF-e", default=1)

    # NFC-e (modelo 65)
    csc_id = models.CharField("CSC ID (idToken NFC-e)", max_length=6, blank=True,
                              help_text="ID do CSC obtido no portal SEFAZ")
    _csc_token = models.BinaryField("CSC Token (criptografado)", null=True, blank=True, db_column="csc_token")
    proximo_numero_nfce = models.PositiveIntegerField("Próximo nº NFC-e", default=1)
    serie_nfce = models.PositiveIntegerField("Série NFC-e", default=1)

    class Meta:
        verbose_name = "Configuração Fiscal"
        verbose_name_plural = "Configurações Fiscais"

    def __str__(self):
        return f"{self.razao_social} ({self.get_ambiente_display()})"

    @property
    def csc_token(self):
        if not self._csc_token or not settings.FERNET_KEY:
            return None
        from cryptography.fernet import Fernet
        return Fernet(settings.FERNET_KEY.encode()).decrypt(bytes(self._csc_token)).decode()

    @csc_token.setter
    def csc_token(self, valor):
        if valor and settings.FERNET_KEY:
            from cryptography.fernet import Fernet
            self._csc_token = Fernet(settings.FERNET_KEY.encode()).encrypt(valor.encode())


class NotaFiscal(models.Model):
    STATUS = [
        ("pendente", "Pendente"),
        ("autorizada", "Autorizada"),
        ("rejeitada", "Rejeitada"),
        ("cancelada", "Cancelada"),
    ]
    MODELO_CHOICES = [(55, "NF-e"), (65, "NFC-e")]

    config = models.ForeignKey(ConfigFiscal, on_delete=models.CASCADE, verbose_name="Config Fiscal")
    modelo = models.IntegerField("Modelo", choices=MODELO_CHOICES, default=55)
    numero = models.PositiveIntegerField("Número")
    chave_acesso = models.CharField("Chave de Acesso", max_length=44, unique=True)

    produto = models.ForeignKey("produtos.Produto", on_delete=models.PROTECT, verbose_name="Produto")
    quantidade = models.DecimalField("Quantidade", max_digits=10, decimal_places=4, default=1)
    cpf_destinatario = models.CharField("CPF do consumidor (NFC-e)", max_length=11, blank=True)

    xml_assinado = models.TextField("XML Assinado", blank=True)
    danfe_pdf = models.FileField("DANFE PDF", upload_to="danfe/", null=True, blank=True)
    qrcode_url = models.TextField("QR Code URL (NFC-e)", blank=True)

    status = models.CharField("Status", max_length=20, choices=STATUS, default="pendente")
    protocolo = models.CharField("Protocolo SEFAZ", max_length=15, blank=True)
    mensagem = models.TextField("Mensagem SEFAZ", blank=True)

    # Cancelamento
    data_cancelamento = models.DateTimeField("Cancelada em", null=True, blank=True)
    protocolo_cancelamento = models.CharField("Protocolo cancelamento", max_length=15, blank=True)
    motivo_cancelamento = models.TextField("Motivo cancelamento", blank=True)

    data_criacao = models.DateTimeField("Criado em", auto_now_add=True)

    @property
    def pode_cancelar(self):
        """NF-e autorizada pode ser cancelada em até 24h."""
        if self.status != "autorizada":
            return False
        from django.utils import timezone
        from datetime import timedelta
        return timezone.now() - self.data_criacao <= timedelta(hours=24)


class Inutilizacao(models.Model):
    STATUS = [
        ("pendente", "Pendente"),
        ("homologada", "Homologada"),
        ("rejeitada", "Rejeitada"),
    ]

    config = models.ForeignKey(ConfigFiscal, on_delete=models.CASCADE, verbose_name="Config Fiscal")
    serie = models.PositiveIntegerField("Série")
    numero_inicial = models.PositiveIntegerField("Número inicial")
    numero_final = models.PositiveIntegerField("Número final")
    ano = models.PositiveSmallIntegerField("Ano (AA)")
    justificativa = models.TextField("Justificativa")

    status = models.CharField("Status", max_length=20, choices=STATUS, default="pendente")
    protocolo = models.CharField("Protocolo SEFAZ", max_length=15, blank=True)
    mensagem = models.TextField("Mensagem SEFAZ", blank=True)

    data_criacao = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        verbose_name = "Inutilização de numeração"
        verbose_name_plural = "Inutilizações de numeração"
        ordering = ["-data_criacao"]

    def __str__(self):
        return f"Inutilização série {self.serie} · {self.numero_inicial:06d}-{self.numero_final:06d}"

    class Meta:
        verbose_name = "Nota Fiscal"
        verbose_name_plural = "Notas Fiscais"
        ordering = ["-data_criacao"]

    def __str__(self):
        sigla = "NFC-e" if self.modelo == 65 else "NF-e"
        return f"{sigla} {self.numero:06d} — {self.produto.nome}"
