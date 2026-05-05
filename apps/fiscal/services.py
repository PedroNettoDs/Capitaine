"""
NFeService — geração, assinatura e transmissão de NF-e via PyNFe.
Fluxo: montar XML → assinar → transmitir SEFAZ → gerar DANFE PDF
"""
import logging
import random
from decimal import Decimal
from datetime import datetime

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


class NFeService:
    def __init__(self, config_fiscal):
        self.config = config_fiscal
        self._certificado = None
        self._carregar_certificado()

    def _carregar_certificado(self):
        from pynfe.utils.flags import CODIGO_UF
        import os

        cert = self.config.certificado
        caminho = cert.caminho_arquivo.path if cert.caminho_arquivo else settings.NFE_CERTIFICADO_CAMINHO
        senha = cert.senha or settings.NFE_CERTIFICADO_SENHA

        if not os.path.exists(caminho):
            raise FileNotFoundError(f"Certificado não encontrado: {caminho}")

        try:
            from OpenSSL import crypto
            with open(caminho, "rb") as f:
                p12 = crypto.load_pkcs12(f.read(), senha.encode() if senha else b"")
            self._certificado = p12
            self._cert_path = caminho
            self._cert_senha = senha
            logger.info("Certificado A1 carregado: %s", caminho)
        except Exception as e:
            logger.error("Erro ao carregar certificado: %s", e)
            raise ValueError(f"Certificado inválido: {e}") from e

    def gerar_chave_acesso(self, numero: int, serie: int, modelo: int = 55) -> str:
        uf = int(self.config.municipio_ibge[:2]) if self.config.municipio_ibge else 35
        aamm = datetime.now().strftime("%y%m")
        cnpj = "".join(c for c in self.config.cnpj if c.isdigit())
        cnf = random.randint(10000000, 99999999)
        chave_sem_dv = (
            f"{uf:02d}{aamm}{cnpj:0<14}{modelo:02d}{serie:03d}{numero:09d}1{cnf:08d}"
        )
        dv = self._calcular_dv(chave_sem_dv)
        return chave_sem_dv + str(dv)

    @staticmethod
    def _calcular_dv(chave: str) -> int:
        pesos = [2, 3, 4, 5, 6, 7, 8, 9]
        soma = sum(int(d) * pesos[(i) % 8] for i, d in enumerate(reversed(chave)))
        resto = soma % 11
        return 0 if resto < 2 else 11 - resto

    def montar_xml(self, nota, produto, quantidade):
        from pynfe.entidades.emitente import Emitente
        from pynfe.entidades.destinatario import Destinatario
        from pynfe.entidades.notafiscal import NotaFiscal as PyNFeNF
        from pynfe.entidades.fonte_dados import _fonte_dados

        cfg = self.config
        ambiente = cfg.ambiente  # 1=producao 2=homologacao

        destinatario_nome = (
            "NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL"
            if ambiente == 2 else "Consumidor Final"
        )

        emitente = Emitente()
        emitente.razao_social = cfg.razao_social
        emitente.nome_fantasia = cfg.nome_fantasia or cfg.razao_social
        emitente.cnpj = "".join(c for c in cfg.cnpj if c.isdigit())
        emitente.inscricao_estadual = cfg.inscricao_estadual
        emitente.inscricao_estadual_uf = cfg.uf
        emitente.endereco_logradouro = cfg.logradouro
        emitente.endereco_numero = cfg.numero
        emitente.endereco_bairro = cfg.bairro
        emitente.endereco_municipio = int(cfg.municipio_ibge)
        emitente.endereco_uf = cfg.uf
        emitente.endereco_cep = "".join(c for c in cfg.cep if c.isdigit())
        emitente.endereco_pais = "1058"
        emitente.regime_tributario = cfg.regime_tributario

        destinatario = Destinatario()
        destinatario.razao_social = destinatario_nome
        destinatario.cnpj = "16716114000172"
        destinatario.email = ""
        destinatario.indicador_inscricao_estadual = 9
        destinatario.endereco_logradouro = "Rua de Teste"
        destinatario.endereco_numero = "1"
        destinatario.endereco_bairro = "Bairro"
        destinatario.endereco_municipio = 3550308
        destinatario.endereco_uf = "SP"
        destinatario.endereco_cep = "01310100"
        destinatario.endereco_pais = "1058"

        nfe = PyNFeNF()
        nfe.emitente = emitente
        nfe.cliente = destinatario
        nfe.data_emissao = timezone.localtime()
        nfe.data_saida_entrada = timezone.localtime()
        nfe.natureza_operacao = "VENDA"
        nfe.tipo_documento = 1  # saida
        nfe.indicador_destino = 1
        nfe.indicador_presenca = 1
        nfe.finalidade_emissao = "1"
        nfe.forma_pagamento = 0
        nfe.tipo_emissao = 1
        nfe.serie = nota.config.serie_nfe
        nfe.numero_nf = nota.numero
        nfe.chave_de_acesso = nota.chave_acesso
        nfe.ambiente = ambiente

        from pynfe.entidades.produto import Produto as PyNFeProduto
        item = PyNFeProduto()
        item.numero_item = 1
        item.codigo = str(produto.id)
        item.descricao = produto.nome
        item.codigo_ean = "SEM GTIN"
        item.ncm = produto.ncm
        item.cfop = produto.cfop
        item.unidade_comercial = "UN"
        item.quantidade_comercial = Decimal(str(quantidade))
        item.valor_unitario_comercial = produto.preco
        item.unidade_tributavel = "UN"
        item.quantidade_tributavel = Decimal(str(quantidade))
        item.valor_unitario_tributavel = produto.preco
        item.codigo_ean_tributavel = "SEM GTIN"
        item.indicador_total = 1

        # ICMS Simples Nacional
        item.icms_modalidade = "500"
        item.icms_origem = 0
        item.icms_csosn = int(produto.csosn_icms)

        # PIS e COFINS não tributados
        item.pis_modalidade = "07"
        item.cofins_modalidade = "07"

        nfe.informacoes_adicionais = (
            "DOCUMENTO EMITIDO POR MEI OU EPP OPTANTE PELO SIMPLES NACIONAL "
            "NAO GERA DIREITO A CREDITO FISCAL DE IPI"
        )

        nfe.produtos.append(item)
        return nfe

    def montar_xml_nfce(self, nota, produto, quantidade):
        from pynfe.entidades.emitente import Emitente
        from pynfe.entidades.destinatario import Destinatario
        from pynfe.entidades.notafiscal import NotaFiscal as PyNFeNF
        from pynfe.entidades.produto import Produto as PyNFeProduto

        cfg = self.config
        ambiente = cfg.ambiente

        emitente = Emitente()
        emitente.razao_social = cfg.razao_social
        emitente.nome_fantasia = cfg.nome_fantasia or cfg.razao_social
        emitente.cnpj = "".join(c for c in cfg.cnpj if c.isdigit())
        emitente.inscricao_estadual = cfg.inscricao_estadual
        emitente.inscricao_estadual_uf = cfg.uf
        emitente.endereco_logradouro = cfg.logradouro
        emitente.endereco_numero = cfg.numero
        emitente.endereco_bairro = cfg.bairro
        emitente.endereco_municipio = int(cfg.municipio_ibge)
        emitente.endereco_uf = cfg.uf
        emitente.endereco_cep = "".join(c for c in cfg.cep if c.isdigit())
        emitente.endereco_pais = "1058"
        emitente.regime_tributario = cfg.regime_tributario

        # NFC-e: consumidor final, pode ser anônimo
        cpf = "".join(c for c in (nota.cpf_destinatario or "") if c.isdigit())
        destinatario = Destinatario()
        if cpf and len(cpf) == 11:
            destinatario.cpf = cpf
            destinatario.razao_social = "CONSUMIDOR"
        else:
            destinatario.razao_social = (
                "NFC-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL"
                if ambiente == 2 else "Consumidor"
            )
        destinatario.indicador_inscricao_estadual = 9
        destinatario.email = ""

        nfe = PyNFeNF()
        nfe.emitente = emitente
        nfe.cliente = destinatario
        nfe.data_emissao = timezone.localtime()
        nfe.data_saida_entrada = timezone.localtime()
        nfe.natureza_operacao = "VENDA AO CONSUMIDOR"
        nfe.modelo = 65
        nfe.tipo_documento = 1
        nfe.indicador_destino = 1
        nfe.indicador_presenca = 1
        nfe.finalidade_emissao = "1"
        nfe.forma_pagamento = 0
        nfe.tipo_emissao = 1
        nfe.serie = nota.config.serie_nfce
        nfe.numero_nf = nota.numero
        nfe.chave_de_acesso = nota.chave_acesso
        nfe.ambiente = ambiente

        item = PyNFeProduto()
        item.numero_item = 1
        item.codigo = str(produto.id)
        item.descricao = produto.nome
        item.codigo_ean = "SEM GTIN"
        item.ncm = produto.ncm
        item.cfop = produto.cfop
        item.unidade_comercial = "UN"
        item.quantidade_comercial = Decimal(str(quantidade))
        item.valor_unitario_comercial = produto.preco
        item.unidade_tributavel = "UN"
        item.quantidade_tributavel = Decimal(str(quantidade))
        item.valor_unitario_tributavel = produto.preco
        item.codigo_ean_tributavel = "SEM GTIN"
        item.indicador_total = 1

        item.icms_modalidade = "500"
        item.icms_origem = 0
        item.icms_csosn = int(produto.csosn_icms)
        item.pis_modalidade = "07"
        item.cofins_modalidade = "07"

        nfe.informacoes_adicionais = (
            "DOCUMENTO EMITIDO POR MEI OU EPP OPTANTE PELO SIMPLES NACIONAL "
            "NAO GERA DIREITO A CREDITO FISCAL DE IPI"
        )

        nfe.produtos.append(item)
        return nfe

    def _gerar_qrcode_url(self, chave: str, ambiente: int) -> str:
        """Gera URL de consulta NFC-e com hash CSC. Padrão SEFAZ-SP."""
        import hashlib

        cfg = self.config
        if not cfg.csc_id or not cfg.csc_token:
            raise ValueError("CSC não configurado em ConfigFiscal (csc_id e csc_token)")

        csc_id = cfg.csc_id.strip()
        csc_token = cfg.csc_token

        base_homolog = "https://homologacao.nfce.fazenda.sp.gov.br/qrcode"
        base_prod = "https://www.nfce.fazenda.sp.gov.br/qrcode"
        base = base_homolog if ambiente == 2 else base_prod

        versao = "2"
        hash_input = f"{chave}|{versao}|{ambiente}|{csc_id}|{csc_token}"
        qr_hash = hashlib.sha1(hash_input.encode()).hexdigest().upper()

        return f"{base}?p={chave}|{versao}|{ambiente}|{csc_id}|{qr_hash}"

    def _injetar_qrcode_xml(self, xml_str: str, qrcode_url: str, ambiente: int) -> str:
        """Insere bloco <infNFeSupl> com qrCode + urlChave no XML assinado."""
        from lxml import etree

        ns = "http://www.portalfiscal.inf.br/nfe"
        sig_ns = "http://www.w3.org/2000/09/xmldsig#"
        nsmap = {"n": ns, "s": sig_ns}

        root = etree.fromstring(xml_str.encode())
        nfe = root.find(f".//n:NFe", namespaces=nsmap)
        if nfe is None:
            nfe = root if root.tag == f"{{{ns}}}NFe" else root

        url_homolog = "https://www.homologacao.nfce.fazenda.sp.gov.br/consulta"
        url_prod = "https://www.nfce.fazenda.sp.gov.br/consulta"
        url_chave = url_homolog if ambiente == 2 else url_prod

        suplemento = etree.SubElement(nfe, f"{{{ns}}}infNFeSupl")
        qr = etree.SubElement(suplemento, f"{{{ns}}}qrCode")
        qr.text = etree.CDATA(qrcode_url)
        urlc = etree.SubElement(suplemento, f"{{{ns}}}urlChave")
        urlc.text = url_chave

        # Reposiciona infNFeSupl antes da Signature (exigência SEFAZ)
        sig = nfe.find(f"s:Signature", namespaces=nsmap)
        if sig is not None:
            nfe.remove(suplemento)
            nfe.insert(list(nfe).index(sig), suplemento)

        return etree.tostring(root, encoding="unicode")

    def gerar_danfe_nfce(self, nota) -> bool:
        """Gera DANFE NFC-e em formato cupom (80mm) usando fpdf2."""
        from io import BytesIO

        import qrcode
        from django.core.files.base import ContentFile
        from fpdf import FPDF

        if not nota.qrcode_url:
            logger.warning("[NFC-e %s] qrcode_url ausente, DANFE não gerada", nota.numero)
            return False

        try:
            cfg = self.config
            largura_mm = 80
            pdf = FPDF(orientation="P", unit="mm", format=(largura_mm, 297))
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=4)
            pdf.set_margins(4, 4, 4)

            pdf.set_font("helvetica", "B", 8)
            pdf.multi_cell(0, 3, cfg.razao_social, align="C")
            pdf.set_font("helvetica", "", 7)
            pdf.multi_cell(0, 3, f"CNPJ {cfg.cnpj}  IE {cfg.inscricao_estadual}", align="C")
            pdf.multi_cell(0, 3, f"{cfg.logradouro}, {cfg.numero} - {cfg.bairro}", align="C")
            pdf.ln(1)
            pdf.set_font("helvetica", "B", 7)
            pdf.multi_cell(0, 3,
                "DANFE NFC-e - Documento Auxiliar da Nota Fiscal de Consumidor Eletronica",
                align="C")
            pdf.ln(1)

            pdf.set_font("helvetica", "B", 7)
            pdf.cell(0, 3, "DESCRICAO  QTD  VL UN   VL TOTAL", border="T")
            pdf.ln(4)
            pdf.set_font("helvetica", "", 7)
            preco = float(nota.produto.preco)
            qtd = float(nota.quantidade)
            total = preco * qtd
            pdf.multi_cell(0, 3, nota.produto.nome[:60])
            pdf.cell(0, 3, f"{qtd:.2f} x R$ {preco:.2f}   =  R$ {total:.2f}", align="R")
            pdf.ln(5)

            pdf.set_font("helvetica", "B", 9)
            pdf.cell(0, 4, f"TOTAL R$ {total:.2f}", align="R", border="T")
            pdf.ln(6)

            pdf.set_font("helvetica", "", 7)
            pdf.cell(0, 3, "Forma de pagamento: Dinheiro")
            pdf.ln(5)

            if cfg.ambiente == 2:
                pdf.set_font("helvetica", "B", 8)
                pdf.set_text_color(200, 0, 0)
                pdf.multi_cell(0, 3,
                    "EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL",
                    align="C")
                pdf.set_text_color(0, 0, 0)
                pdf.ln(1)

            pdf.set_font("helvetica", "", 7)
            if nota.protocolo:
                pdf.multi_cell(0, 3,
                    f"Autorizada o uso\nProtocolo {nota.protocolo}",
                    align="C")
                pdf.ln(1)

            chave_fmt = " ".join([nota.chave_acesso[i:i+4] for i in range(0, 44, 4)])
            pdf.set_font("helvetica", "B", 7)
            pdf.cell(0, 3, "Chave de Acesso", align="C")
            pdf.ln(3)
            pdf.set_font("courier", "", 6)
            pdf.multi_cell(0, 2.6, chave_fmt, align="C")
            pdf.ln(2)

            qr_img = qrcode.make(nota.qrcode_url, box_size=4, border=2)
            buf = BytesIO()
            qr_img.save(buf, format="PNG")
            buf.seek(0)
            pdf.image(buf, x=(largura_mm - 50) / 2, w=50)
            pdf.ln(2)

            pdf.set_font("helvetica", "", 6)
            pdf.multi_cell(0, 2.6, "Consulte pela Chave de Acesso em www.nfce.fazenda.sp.gov.br",
                           align="C")

            pdf_bytes = bytes(pdf.output())
            nota.danfe_pdf.save(
                f"danfe_nfce_{nota.chave_acesso}.pdf",
                ContentFile(pdf_bytes),
                save=True,
            )
            logger.info("DANFE NFC-e gerada: %s", nota.numero)
            return True
        except Exception as e:
            logger.error("Erro ao gerar DANFE NFC-e: %s", e)
            return False

    def _serializar(self, nfe_obj):
        from pynfe.processamento.serializacao import SerializacaoXML
        serializer = SerializacaoXML(_fonte_dados=None, homologacao=(self.config.ambiente == 2))
        return serializer.serializar(nfe_obj)

    def assinar_xml(self, xml_str: str) -> str:
        from pynfe.processamento.assinatura import AssinaturaA1
        assinador = AssinaturaA1(certificado=self._cert_path, senha=self._cert_senha)
        return assinador.assinar(xml_str)

    def inutilizar(self, serie: int, numero_inicial: int, numero_final: int,
                   justificativa: str, modelo: int = 55, ano: int = None):
        """Inutiliza uma faixa de numeração de NF-e/NFC-e na SEFAZ.

        Retorna a instância de Inutilizacao criada (status atualizado conforme resposta).
        Cria o registro mesmo em caso de rejeição, para auditoria contábil.
        """
        from datetime import datetime
        from pynfe.processamento.comunicacao import ComunicacaoSefaz
        from .models import Inutilizacao

        cfg = self.config
        cnpj_digits = "".join(c for c in cfg.cnpj if c.isdigit())
        ano = ano if ano is not None else int(datetime.now().strftime("%y"))

        justificativa = (justificativa or "").strip()
        if len(justificativa) < 15:
            raise ValueError("Justificativa deve ter no mínimo 15 caracteres.")
        if len(justificativa) > 255:
            justificativa = justificativa[:255]

        if numero_inicial > numero_final:
            raise ValueError("Número inicial deve ser ≤ número final.")

        registro = Inutilizacao.objects.create(
            config=cfg, serie=serie,
            numero_inicial=numero_inicial, numero_final=numero_final,
            ano=ano, justificativa=justificativa,
        )

        try:
            logger.info("[Inutilização] série %s, %s-%s", serie, numero_inicial, numero_final)
            comunicacao = ComunicacaoSefaz(
                uf=cfg.uf, certificado=self._cert_path, senha=self._cert_senha,
                homologacao=(cfg.ambiente == 2),
            )
            modelo_str = "nfce" if modelo == 65 else "nfe"
            resposta = comunicacao.inutilizacao(
                modelo=modelo_str, cnpj=cnpj_digits,
                numero_inicial=numero_inicial, numero_final=numero_final,
                justificativa=justificativa, ano=ano, serie=str(serie),
            )

            status = str(resposta.get("status", ""))
            if status == "102":  # 102 = Inutilização homologada
                registro.status = "homologada"
                registro.protocolo = resposta.get("protocolo", "")
                registro.mensagem = resposta.get("motivo", "Inutilização homologada")
                logger.info("[Inutilização %s] HOMOLOGADA — protocolo %s", registro.id, registro.protocolo)
            else:
                registro.status = "rejeitada"
                registro.mensagem = resposta.get("mensagem") or resposta.get("motivo") or f"Rejeitada (status {status})"
                logger.warning("[Inutilização %s] REJEITADA: %s", registro.id, registro.mensagem)

        except Exception as e:
            registro.status = "rejeitada"
            registro.mensagem = f"Erro: {e}"
            logger.error("[Inutilização %s] erro: %s", registro.id, e)

        registro.save(update_fields=["status", "protocolo", "mensagem"])
        return registro

    def cancelar(self, nota, justificativa: str) -> bool:
        """Cancela uma NF-e autorizada via evento 110111."""
        from pynfe.entidades.evento import EventoCancelarNota
        from pynfe.processamento.serializacao import SerializacaoXML
        from pynfe.processamento.assinatura import AssinaturaA1
        from pynfe.processamento.comunicacao import ComunicacaoSefaz

        if nota.status != "autorizada":
            nota.mensagem = f"Não é possível cancelar nota com status '{nota.status}'."
            nota.save(update_fields=["mensagem"])
            return False

        if not nota.protocolo:
            nota.mensagem = "Nota sem protocolo de autorização — não é possível cancelar."
            nota.save(update_fields=["mensagem"])
            return False

        justificativa = (justificativa or "").strip()
        if len(justificativa) < 15:
            nota.mensagem = "Justificativa deve ter no mínimo 15 caracteres."
            nota.save(update_fields=["mensagem"])
            return False
        if len(justificativa) > 255:
            justificativa = justificativa[:255]

        cfg = self.config
        try:
            evento = EventoCancelarNota()
            evento.cnpj = "".join(c for c in cfg.cnpj if c.isdigit())
            evento.chave = nota.chave_acesso
            evento.data_emissao = timezone.localtime()
            evento.uf = cfg.uf
            evento.orgao = int(cfg.municipio_ibge[:2]) if cfg.municipio_ibge else 35
            evento.protocolo = nota.protocolo
            evento.justificativa = justificativa
            evento.n_seq_evento = 1

            logger.info("[NF-e %s] Cancelamento 1/3 — serializando evento", nota.numero)
            serializer = SerializacaoXML(_fonte_dados=None, homologacao=(cfg.ambiente == 2))
            xml_evento = serializer.serializar_evento(evento, retorna_string=True)

            logger.info("[NF-e %s] Cancelamento 2/3 — assinando", nota.numero)
            assinador = AssinaturaA1(certificado=self._cert_path, senha=self._cert_senha)
            xml_assinado = assinador.assinar(xml_evento)

            logger.info("[NF-e %s] Cancelamento 3/3 — transmitindo", nota.numero)
            comunicacao = ComunicacaoSefaz(
                uf=cfg.uf, certificado=self._cert_path, senha=self._cert_senha,
                homologacao=(cfg.ambiente == 2),
            )
            resposta = comunicacao.evento(modelo="nfe", evento=xml_assinado)

            # Resposta varia entre status 135 (autorizado), 155 (autorizado fora do prazo)
            status = str(resposta.get("status", ""))
            if status in ("135", "155"):
                nota.status = "cancelada"
                nota.data_cancelamento = timezone.now()
                nota.protocolo_cancelamento = resposta.get("protocolo", "")
                nota.motivo_cancelamento = justificativa
                nota.mensagem = resposta.get("motivo", "Evento de cancelamento autorizado")
                nota.save(update_fields=[
                    "status", "data_cancelamento", "protocolo_cancelamento",
                    "motivo_cancelamento", "mensagem",
                ])
                logger.info("[NF-e %s] CANCELADA — protocolo %s", nota.numero, nota.protocolo_cancelamento)
                return True
            else:
                nota.mensagem = resposta.get("mensagem") or resposta.get("motivo") or f"Cancelamento rejeitado (status {status})"
                nota.save(update_fields=["mensagem"])
                logger.warning("[NF-e %s] Cancelamento REJEITADO: %s", nota.numero, nota.mensagem)
                return False

        except Exception as e:
            nota.mensagem = f"Erro no cancelamento: {e}"
            nota.save(update_fields=["mensagem"])
            logger.error("[NF-e %s] Erro cancelamento: %s", nota.numero, e)
            return False

    def transmitir(self, xml_assinado: str) -> dict:
        from pynfe.processamento.comunicacao import ComunicacaoSefaz
        comunicacao = ComunicacaoSefaz(
            uf=self.config.uf,
            certificado=self._cert_path,
            senha=self._cert_senha,
            homologacao=(self.config.ambiente == 2),
        )
        try:
            resposta = comunicacao.nfe_autorizacao(xml_assinado)
            return resposta
        except Exception as e:
            logger.error("Erro na transmissão SEFAZ: %s", e)
            return {"status": "erro", "mensagem": str(e)}

    def gerar_danfe(self, nota) -> bool:
        from lxml import etree
        from brazilfiscalreport.danfe import Danfe
        from django.core.files.base import ContentFile

        if not nota.xml_assinado:
            return False
        try:
            root = etree.fromstring(nota.xml_assinado.encode())
            danfe = Danfe(xml=root)
            pdf_bytes = danfe.output()
            nota.danfe_pdf.save(
                f"danfe_{nota.chave_acesso}.pdf",
                ContentFile(pdf_bytes),
                save=True,
            )
            logger.info("DANFE gerada: NF-e %s", nota.numero)
            return True
        except Exception as e:
            logger.error("Erro ao gerar DANFE: %s", e)
            return False

    def emitir(self, nota, produto, quantidade) -> bool:
        sigla = "NFC-e" if nota.modelo == 65 else "NF-e"
        try:
            logger.info("[%s %s] 1/3 Montando XML...", sigla, nota.numero)
            if nota.modelo == 65:
                nfe_obj = self.montar_xml_nfce(nota, produto, quantidade)
            else:
                nfe_obj = self.montar_xml(nota, produto, quantidade)

            logger.info("[%s %s] 2/3 Serializando e assinando...", sigla, nota.numero)
            xml_str = self._serializar(nfe_obj)
            xml_assinado = self.assinar_xml(xml_str)

            # Para NFC-e: gera QR code e injeta infNFeSupl no XML assinado
            if nota.modelo == 65:
                qrcode_url = self._gerar_qrcode_url(nota.chave_acesso, self.config.ambiente)
                xml_assinado = self._injetar_qrcode_xml(xml_assinado, qrcode_url, self.config.ambiente)
                nota.qrcode_url = qrcode_url

            nota.xml_assinado = xml_assinado
            nota.save(update_fields=["xml_assinado", "qrcode_url"] if nota.modelo == 65 else ["xml_assinado"])

            logger.info("[%s %s] 3/3 Transmitindo para SEFAZ...", sigla, nota.numero)
            resposta = self.transmitir(xml_assinado)

            if resposta.get("status") == "100":
                nota.status = "autorizada"
                nota.protocolo = resposta.get("protocolo", "")
                nota.mensagem = resposta.get("motivo", "Autorizado o uso")
                logger.info("[%s %s] AUTORIZADA — protocolo %s", sigla, nota.numero, nota.protocolo)
                nota.save(update_fields=["status", "protocolo", "mensagem"])
                if nota.modelo == 65:
                    self.gerar_danfe_nfce(nota)
                else:
                    self.gerar_danfe(nota)
                return True
            else:
                nota.status = "rejeitada"
                nota.mensagem = resposta.get("mensagem") or resposta.get("motivo") or "Erro desconhecido"
                logger.warning("[%s %s] REJEITADA: %s", sigla, nota.numero, nota.mensagem)
                return False

        except Exception as e:
            nota.status = "rejeitada"
            nota.mensagem = str(e)
            logger.error("[%s %s] ERRO: %s", sigla, nota.numero, e)
            return False

        finally:
            nota.save(update_fields=["status", "mensagem"])
