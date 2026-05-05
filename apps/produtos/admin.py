from django.contrib import admin
from .models import Produto


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ("nome", "ncm", "cfop", "csosn_icms", "preco")
    search_fields = ("nome", "ncm")
    list_filter = ("cfop",)
