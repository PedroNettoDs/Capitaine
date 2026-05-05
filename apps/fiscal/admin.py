from django import forms
from django.contrib import admin
from .models import Certificado, ConfigFiscal, NotaFiscal, Inutilizacao


@admin.register(Certificado)
class CertificadoAdmin(admin.ModelAdmin):
    list_display = ("cnpj", "ativo")


class ConfigFiscalForm(forms.ModelForm):
    csc_token_input = forms.CharField(
        label="CSC Token (NFC-e)", required=False, widget=forms.PasswordInput(render_value=False),
        help_text="Token CSC obtido no portal SEFAZ (será criptografado).",
    )

    class Meta:
        model = ConfigFiscal
        exclude = ("_csc_token",)

    def save(self, commit=True):
        obj = super().save(commit=False)
        token = self.cleaned_data.get("csc_token_input")
        if token:
            obj.csc_token = token
        if commit:
            obj.save()
        return obj


@admin.register(ConfigFiscal)
class ConfigFiscalAdmin(admin.ModelAdmin):
    form = ConfigFiscalForm
    list_display = ("razao_social", "cnpj", "ambiente", "proximo_numero_nfe", "proximo_numero_nfce")


@admin.register(NotaFiscal)
class NotaFiscalAdmin(admin.ModelAdmin):
    list_display = ("numero", "modelo", "produto", "status", "protocolo", "data_criacao", "data_cancelamento")
    readonly_fields = (
        "chave_acesso", "xml_assinado", "qrcode_url", "data_criacao",
        "data_cancelamento", "protocolo_cancelamento",
    )
    list_filter = ("status", "modelo")


@admin.register(Inutilizacao)
class InutilizacaoAdmin(admin.ModelAdmin):
    list_display = ("serie", "numero_inicial", "numero_final", "ano", "status", "protocolo", "data_criacao")
    readonly_fields = ("status", "protocolo", "mensagem", "data_criacao")
    list_filter = ("status",)
