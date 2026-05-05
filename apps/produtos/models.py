from django.db import models


class Produto(models.Model):
    nome = models.CharField("Nome", max_length=500)
    sku_externo = models.CharField("SKU Externo (Marketplace)", max_length=100, blank=True, db_index=True)
    ncm = models.CharField("NCM", max_length=8, help_text="8 dígitos. Ex: 95045000")
    cfop = models.CharField("CFOP", max_length=4, default="5102")
    csosn_icms = models.CharField("CSOSN ICMS", max_length=3, default="102", help_text="Simples Nacional")
    preco = models.DecimalField("Preço (R$)", max_digits=10, decimal_places=2)
    descricao = models.TextField("Descrição", blank=True)

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        ordering = ["nome"]

    def __str__(self):
        return self.nome
