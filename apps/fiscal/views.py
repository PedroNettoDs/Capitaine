from decimal import Decimal, InvalidOperation

from django.shortcuts import redirect, render
from django.contrib import messages
from django.views.decorators.http import require_POST, require_http_methods
from apps.produtos.models import Produto
from .models import NotaFiscal, ConfigFiscal, Inutilizacao


def lista_nfe(request):
    status = request.GET.get("status", "")
    qs = NotaFiscal.objects.select_related("produto", "config").order_by("-data_criacao")
    if status:
        qs = qs.filter(status=status)

    contagem = {
        "total": NotaFiscal.objects.count(),
        "autorizada": NotaFiscal.objects.filter(status="autorizada").count(),
        "rejeitada": NotaFiscal.objects.filter(status="rejeitada").count(),
        "pendente": NotaFiscal.objects.filter(status="pendente").count(),
        "cancelada": NotaFiscal.objects.filter(status="cancelada").count(),
    }
    return render(request, "fiscal/lista.html", {
        "notas": qs[:200],
        "status_filtro": status,
        "contagem": contagem,
    })


@require_POST
def emitir_nfe(request):
    modo = request.POST.get("modo", "avulso")
    quantidade = request.POST.get("quantidade", "1")
    try:
        modelo = int(request.POST.get("modelo", "55"))
    except (TypeError, ValueError):
        modelo = 55
    if modelo not in (55, 65):
        modelo = 55
    cpf_destinatario = "".join(c for c in request.POST.get("cpf_destinatario", "") if c.isdigit())

    try:
        if modo == "avulso":
            nome = request.POST.get("nome", "").strip()
            ncm = request.POST.get("ncm", "").strip().replace(".", "").replace("-", "")
            cfop = request.POST.get("cfop", "5102").strip()
            csosn = request.POST.get("csosn_icms", "102").strip()
            preco_raw = request.POST.get("preco", "").strip().replace(".", "").replace(",", ".")

            if not nome:
                messages.error(request, "Nome do produto é obrigatório.")
                return redirect("fiscal:lista")
            if len(ncm) != 8 or not ncm.isdigit():
                messages.error(request, "NCM deve ter 8 dígitos numéricos.")
                return redirect("fiscal:lista")
            if len(cfop) != 4 or not cfop.isdigit():
                messages.error(request, "CFOP deve ter 4 dígitos.")
                return redirect("fiscal:lista")
            try:
                preco = Decimal(preco_raw)
                if preco <= 0:
                    raise InvalidOperation
            except (InvalidOperation, ValueError):
                messages.error(request, "Preço inválido.")
                return redirect("fiscal:lista")

            produto = Produto.objects.create(
                nome=nome, ncm=ncm, cfop=cfop, csosn_icms=csosn, preco=preco,
            )
        else:
            produto_id = request.POST.get("produto")
            produto = Produto.objects.get(id=produto_id)

        config = ConfigFiscal.objects.first()

        if not config:
            messages.error(request, "Configuração fiscal não encontrada. Cadastre no admin.")
            return redirect("fiscal:lista")

        from .services import NFeService

        if modelo == 65:
            if not config.csc_id or not config.csc_token:
                messages.error(request, "CSC não configurado para NFC-e (csc_id / csc_token em ConfigFiscal).")
                return redirect("fiscal:lista")
            numero = config.proximo_numero_nfce
            config.proximo_numero_nfce += 1
            config.save(update_fields=["proximo_numero_nfce"])
            serie = config.serie_nfce
        else:
            numero = config.proximo_numero_nfe
            config.proximo_numero_nfe += 1
            config.save(update_fields=["proximo_numero_nfe"])
            serie = config.serie_nfe

        service = NFeService(config)
        chave = service.gerar_chave_acesso(numero, serie, modelo=modelo)

        nota = NotaFiscal.objects.create(
            config=config,
            modelo=modelo,
            numero=numero,
            chave_acesso=chave,
            produto=produto,
            quantidade=quantidade,
            cpf_destinatario=cpf_destinatario,
        )

        sigla = "NFC-e" if modelo == 65 else "NF-e"
        if service.emitir(nota, produto, quantidade):
            messages.success(request, f"{sigla} {numero:06d} autorizada com sucesso!")
        else:
            messages.error(request, f"{sigla} rejeitada: {nota.mensagem}")

    except Produto.DoesNotExist:
        messages.error(request, "Produto não encontrado.")
    except Exception as e:
        messages.error(request, f"Erro: {e}")

    return redirect("fiscal:lista")


@require_POST
def cancelar_nfe(request, pk):
    from .services import NFeService

    try:
        nota = NotaFiscal.objects.select_related("config").get(pk=pk)
    except NotaFiscal.DoesNotExist:
        messages.error(request, "Nota fiscal não encontrada.")
        return redirect("fiscal:lista")

    if not nota.pode_cancelar:
        messages.error(request, "Esta nota não pode ser cancelada (status inválido ou prazo expirado).")
        return redirect("fiscal:lista")

    justificativa = request.POST.get("justificativa", "").strip()
    if len(justificativa) < 15:
        messages.error(request, "Justificativa deve ter no mínimo 15 caracteres.")
        return redirect("fiscal:lista")

    service = NFeService(nota.config)
    if service.cancelar(nota, justificativa):
        messages.success(request, f"NF-e {nota.numero:06d} cancelada com sucesso!")
    else:
        messages.error(request, f"Falha ao cancelar: {nota.mensagem}")

    return redirect("fiscal:lista")


@require_http_methods(["GET", "POST"])
def inutilizar_view(request):
    from .services import NFeService
    from datetime import datetime

    config = ConfigFiscal.objects.first()
    historico = Inutilizacao.objects.select_related("config").all()[:50]

    if request.method == "POST":
        if not config:
            messages.error(request, "Configuração fiscal não encontrada. Cadastre no admin.")
            return redirect("fiscal:inutilizar")

        try:
            serie = int(request.POST.get("serie", "1"))
            numero_inicial = int(request.POST.get("numero_inicial", "0"))
            numero_final = int(request.POST.get("numero_final", "0"))
            modelo = int(request.POST.get("modelo", "55"))
            justificativa = request.POST.get("justificativa", "").strip()
            ano_raw = request.POST.get("ano", "").strip()
            ano = int(ano_raw) if ano_raw else None
        except ValueError:
            messages.error(request, "Valores numéricos inválidos.")
            return redirect("fiscal:inutilizar")

        try:
            service = NFeService(config)
            registro = service.inutilizar(
                serie=serie, numero_inicial=numero_inicial, numero_final=numero_final,
                justificativa=justificativa, modelo=modelo, ano=ano,
            )
            if registro.status == "homologada":
                messages.success(request, f"Inutilização homologada — protocolo {registro.protocolo}")
            else:
                messages.error(request, f"Rejeitada: {registro.mensagem}")
        except ValueError as e:
            messages.error(request, str(e))
        except Exception as e:
            messages.error(request, f"Erro: {e}")

        return redirect("fiscal:inutilizar")

    return render(request, "fiscal/inutilizar.html", {
        "config": config,
        "historico": historico,
        "ano_atual": int(datetime.now().strftime("%y")),
    })
