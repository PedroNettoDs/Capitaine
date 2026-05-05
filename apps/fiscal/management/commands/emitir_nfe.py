from decimal import Decimal, InvalidOperation

from django.core.management.base import BaseCommand, CommandError

from apps.fiscal.models import ConfigFiscal, NotaFiscal
from apps.produtos.models import Produto


class Command(BaseCommand):
    help = "Emite uma NF-e para um produto do catálogo."

    def add_arguments(self, parser):
        parser.add_argument("--produto", required=True, help="Nome (ou parte do nome) do produto")
        parser.add_argument("--qtd", type=Decimal, default=Decimal("1"), help="Quantidade (default: 1)")

    def handle(self, *args, **options):
        nome = options["produto"]
        qtd = options["qtd"]

        try:
            produto = Produto.objects.get(nome__iexact=nome)
        except Produto.DoesNotExist:
            qs = Produto.objects.filter(nome__icontains=nome)
            if not qs.exists():
                raise CommandError(f'Nenhum produto encontrado com nome contendo "{nome}".')
            if qs.count() > 1:
                self.stdout.write("Múltiplos produtos encontrados:")
                for p in qs:
                    self.stdout.write(f"  [{p.id}] {p.nome}")
                raise CommandError('Use um nome mais específico.')
            produto = qs.first()

        config = ConfigFiscal.objects.first()
        if not config:
            raise CommandError("Nenhuma ConfigFiscal encontrada. Cadastre no admin.")

        from apps.fiscal.services import NFeService

        self.stdout.write(f"Produto : {produto.nome}")
        self.stdout.write(f"NCM     : {produto.ncm}  CFOP: {produto.cfop}")
        self.stdout.write(f"Preço   : R$ {produto.preco}  x  {qtd}")
        self.stdout.write(f"Total   : R$ {produto.preco * qtd}")
        self.stdout.write(f"Ambiente: {'Homologação' if config.ambiente == 2 else 'Produção'}")
        self.stdout.write("")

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
            quantidade=qtd,
        )

        self.stdout.write(f"Emitindo NF-e {numero:06d}...", ending=" ")
        sucesso = svc.emitir(nota, produto, qtd)

        if sucesso:
            self.stdout.write(self.style.SUCCESS("AUTORIZADA"))
            self.stdout.write(f"Protocolo : {nota.protocolo}")
            self.stdout.write(f"Chave     : {nota.chave_acesso}")
            if nota.danfe_pdf:
                self.stdout.write(f"DANFE     : {nota.danfe_pdf.path}")
        else:
            self.stdout.write(self.style.ERROR("REJEITADA"))
            self.stdout.write(f"Motivo: {nota.mensagem}")
