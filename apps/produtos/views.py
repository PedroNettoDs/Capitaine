import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from .models import Produto


def lista_produtos(request):
    # 1. Catálogo manual
    catalogo = Produto.objects.all().order_by("nome")

    # 2. Itens únicos dos pedidos por marketplace
    # Agrega por (nome, sku) contando pedidos e somando valores
    mp_itens = defaultdict(lambda: {
        "nome": "",
        "sku": "",
        "marketplace": "",
        "pedidos": 0,
        "quantidade_total": 0,
        "preco_unitario": 0.0,
        "produto_catalogo": None,
    })

    try:
        from apps.integracoes.models import PedidoMarketplace
        pedidos_mp = PedidoMarketplace.objects.only(
            "marketplace", "itens_json", "produto_sugerido_id"
        ).select_related("produto_sugerido")

        for pedido in pedidos_mp:
            try:
                itens = json.loads(pedido.itens_json or "[]")
            except (json.JSONDecodeError, TypeError):
                continue

            for item in itens:
                nome = item.get("nome", "").strip()
                sku = item.get("sku", "").strip()
                key = (pedido.marketplace, nome, sku)

                mp_itens[key]["nome"] = nome
                mp_itens[key]["sku"] = sku
                mp_itens[key]["marketplace"] = pedido.marketplace
                mp_itens[key]["pedidos"] += 1
                mp_itens[key]["quantidade_total"] += item.get("quantidade", 0)
                mp_itens[key]["preco_unitario"] = item.get("preco_unitario", 0.0)
                if not mp_itens[key]["produto_catalogo"] and pedido.produto_sugerido:
                    mp_itens[key]["produto_catalogo"] = pedido.produto_sugerido

    except Exception:
        pass

    itens_ml = sorted(
        [v for v in mp_itens.values() if v["marketplace"] == "ml"],
        key=lambda x: x["pedidos"],
        reverse=True,
    )
    itens_shopee = sorted(
        [v for v in mp_itens.values() if v["marketplace"] == "shopee"],
        key=lambda x: x["pedidos"],
        reverse=True,
    )

    aba = request.GET.get("aba", "catalogo")

    return render(request, "produtos/lista.html", {
        "catalogo": catalogo,
        "itens_ml": itens_ml,
        "itens_shopee": itens_shopee,
        "aba": aba,
        "total_ml": len(itens_ml),
        "total_shopee": len(itens_shopee),
    })


@require_POST
def criar_produto(request):
    erros = {}

    nome = request.POST.get("nome", "").strip()
    ncm = request.POST.get("ncm", "").strip().replace(".", "").replace("-", "")
    cfop = request.POST.get("cfop", "5102").strip()
    csosn_icms = request.POST.get("csosn_icms", "102").strip()
    preco_raw = request.POST.get("preco", "").strip().replace(",", ".")
    sku_externo = request.POST.get("sku_externo", "").strip()
    descricao = request.POST.get("descricao", "").strip()

    if not nome:
        erros["nome"] = "Nome é obrigatório."
    if not ncm or len(ncm) != 8 or not ncm.isdigit():
        erros["ncm"] = "NCM deve ter exatamente 8 dígitos."
    if not cfop or len(cfop) != 4 or not cfop.isdigit():
        erros["cfop"] = "CFOP deve ter 4 dígitos."

    preco = None
    try:
        preco = Decimal(preco_raw)
        if preco <= 0:
            erros["preco"] = "Preço deve ser maior que zero."
    except (InvalidOperation, ValueError):
        erros["preco"] = "Preço inválido."

    # Responde JSON para o fetch do modal
    if erros:
        return JsonResponse({"ok": False, "erros": erros}, status=422)

    produto = Produto.objects.create(
        nome=nome,
        ncm=ncm,
        cfop=cfop,
        csosn_icms=csosn_icms,
        preco=preco,
        sku_externo=sku_externo,
        descricao=descricao,
    )

    return JsonResponse({"ok": True, "id": produto.id, "nome": produto.nome})


def produtos_json(request):
    produtos = Produto.objects.all().order_by("nome").values(
        "id", "nome", "preco", "ncm", "cfop", "csosn_icms"
    )
    return JsonResponse({"produtos": [
        {**p, "preco": str(p["preco"])} for p in produtos
    ]})
