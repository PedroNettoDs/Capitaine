# 📋 TODO — Capitaine ERP

> ERP local single-user para emissão de NF-e (modelo 55) com integração a Mercado Livre e Shopee.
> Stack: Python 3.11+ · Django 5.1 · SQLite · PyNFe · BrazilFiscalReport.

---

## ✅ Concluído

- Estrutura Django (config/, apps/, templates/, static/, certs/, media/)
- `requirements.txt`, `venv`, `.env.local.example`, `.gitignore`, `LICENSE` (MIT)
- Sistema visual em [static/style.css](static/style.css) com tema claro/escuro (toggle persistente)
- App `produtos`: model, admin, listagem com 3 abas (catálogo + ML + Shopee), modal de cadastro fetch-based, endpoint JSON
- App `fiscal`: models (`Certificado`, `ConfigFiscal`, `NotaFiscal`), `NFeService` completo (montar XML, assinar, transmitir, gerar DANFE PDF), listagem com filtros
- App `integracoes`: OAuth2 ML, HMAC Shopee, sync de pedidos, match de produto, emissão por pedido
- Modal global de emissão (Avulso / Catálogo) com criação de produto na hora
- Management command `python manage.py emitir_nfe --produto="Nome" --qtd=1`
- [README.md](README.md) com setup, certificado, emitente, fluxo de emissão e marketplaces
- `about.md` em todas as pastas

---

## 🔧 Backend pendente

- [ ] **Endpoint de edição de produto** — view `editar_produto` + URL `produtos/<pk>/editar/`. O modal de edição já existe no template, mas hoje submete para `criar_produto` (gera duplicata em vez de atualizar)
- [ ] **`createsuperuser`** — manual, executar uma vez no setup do ambiente
- [ ] **Filtros e busca na lista de NF-e** — buscar por nº, chave, produto, faixa de datas

---

## 🔑 Credenciais & Setup inicial

- [ ] Cadastrar app em [developers.mercadolivre.com.br](https://developers.mercadolivre.com.br) → preencher `ML_APP_ID`, `ML_CLIENT_SECRET`, `ML_REDIRECT_URI` no `.env.local`
- [ ] Cadastrar app em [open.shopee.com](https://open.shopee.com) → preencher `SHOPEE_PARTNER_ID`, `SHOPEE_PARTNER_KEY`, `SHOPEE_REDIRECT_URI`
- [ ] Obter certificado A1 real e colocar em `certs/certificado.p12` (ou via Admin)
- [ ] Cadastrar `Certificado` e `ConfigFiscal` reais (CNPJ, IE, endereço, IBGE)

---

## 🧾 Homologação SEFAZ

- [ ] Emitir uma NF-e de teste em ambiente de homologação (ambiente=2)
- [ ] Validar: chave de acesso 44 dígitos, protocolo SEFAZ retornado, XML assinado salvo, DANFE PDF gerada e baixável
- [ ] Iterar até zero rejeições em homologação
- [ ] Trocar `ambiente=2` para `ambiente=1` (produção) quando estável

---

## 🔗 Validação das integrações Mercado Livre & Shopee

> O código já existe (`apps/integracoes/`). Falta rodar com credenciais reais.

- [ ] Testar fluxo OAuth ML: `/integracoes/ml/conectar/` → callback → token salvo
- [ ] Testar fluxo HMAC Shopee: `/integracoes/shopee/conectar/` → callback → token salvo
- [ ] Sincronizar pedidos pagos e validar que aparecem na tabela
- [ ] Validar match automático de produto (SKU exato → substring de nome)
- [ ] Testar auto-refresh de token (simular token expirado)
- [ ] Emitir NF-e a partir de um pedido real importado

---

## ❌ Cancelamento de NF-e (evento 110111) — **CONCLUÍDO** (validação em homologação fica para Fase 6)

- [x] `"cancelada"` em `NotaFiscal.STATUS`
- [x] Campos `data_cancelamento`, `protocolo_cancelamento`, `motivo_cancelamento` + property `pode_cancelar` (status=autorizada e janela de 24h)
- [x] Migration `0003_notafiscal_data_cancelamento_and_more.py` aplicada
- [x] `NFeService.cancelar(nota, justificativa)` em [apps/fiscal/services.py](apps/fiscal/services.py): valida justificativa (15-255 chars), monta `EventoCancelarNota` (PyNFe), serializa via `serializar_evento`, assina (`AssinaturaA1`) e transmite (`ComunicacaoSefaz.evento`); aceita status 135/155 como sucesso
- [x] View `cancelar_nfe(request, pk)` POST-only em [apps/fiscal/views.py](apps/fiscal/views.py); valida `pode_cancelar` e justificativa antes de chamar o service
- [x] URL `fiscal/<int:pk>/cancelar/` em [apps/fiscal/urls.py](apps/fiscal/urls.py)
- [x] Botão "✕ Cancelar" na listagem (renderizado só quando `nota.pode_cancelar`); modal de confirmação com textarea + contador de caracteres
- [x] Linha de detalhe na listagem mostra data/protocolo/motivo de cancelamento
- [x] Filtro "Canceladas" no seg control + pill com `line-through`
- [x] Admin: novos readonly fields (`data_cancelamento`, `protocolo_cancelamento`)
- [x] `requirements.txt`: explicitados `signxml==3.2.2` e `requests==2.33.1` (deps transitivas do PyNFe que faltavam)
- [ ] Testar cancelamento em homologação SEFAZ *(depende de NF-e autorizada real)*

---

## 📝 Carta de Correção (CC-e)

> Permite corrigir erros não substanciais (texto, descrição) em NF-e já autorizada.

- [ ] Criar model `CartaCorrecao` (FK para NotaFiscal, sequência, texto, protocolo, data) + migration
- [ ] `NFeService.carta_correcao(nota, texto)` — evento 110110, igual a cancelamento mas tipo diferente
- [ ] View + URL + botão na listagem
- [ ] Listar CC-es de uma nota na página de detalhe

---

## 🧹 Inutilização de numeração — **CONCLUÍDA** (validação em homologação fica para Fase 6)

- [x] Model `Inutilizacao` (FK config, serie, numero_inicial, numero_final, ano, justificativa, status, protocolo, mensagem) + migration `0004`
- [x] `NFeService.inutilizar(serie, numero_inicial, numero_final, justificativa, modelo=55, ano=None)`: valida 15-255 chars, chama `ComunicacaoSefaz.inutilizacao(...)` do PyNFe, salva registro mesmo em rejeição (auditoria contábil)
- [x] View + URL `fiscal/inutilizar/` (GET com form e histórico, POST cria registro)
- [x] Template [templates/fiscal/inutilizar.html](templates/fiscal/inutilizar.html) com form (modelo, série, ano, faixa, justificativa) + painel lateral com histórico
- [x] Link "Inutilizar numeração →" discreto na barra de filtros da listagem
- [x] Admin para `Inutilizacao`
- [ ] Testar em homologação SEFAZ *(depende de cert real)*

---

## 📊 Qualidade de vida

- [ ] **Export CSV das NF-e** (para o contador) — botão na listagem com filtros aplicados
- [ ] **Backup automático do SQLite** — comando `backup_db` que zipa `db.sqlite3` + `media/` com timestamp
- [ ] **Dashboard simples** — totais do mês: NF-e emitidas, valor total, rejeitadas, pendentes
- [ ] **Detalhe da NF-e** — página `/fiscal/<pk>/` com XML, mensagens, eventos (cancelamento, CC-e)

---

## 🧾 NFC-e modelo 65 — implementado, validação pendente

> Útil se o emitente operar também em PDV físico (loja, balcão presencial). Não é o caso principal do projeto, mas o código já está implementado.

- [x] Campos `modelo`, `cpf_destinatario`, `qrcode_url` em `NotaFiscal`; `csc_id`, `_csc_token` (Fernet), `serie_nfce`, `proximo_numero_nfce` em `ConfigFiscal`
- [x] `NFeService.montar_xml_nfce()`, `_gerar_qrcode_url()` (hash SHA1 SEFAZ-SP), `_injetar_qrcode_xml()` (insere `<infNFeSupl>`), `gerar_danfe_nfce()` (cupom 80mm via fpdf2 + qrcode lib)
- [x] Toggle "NF-e (B2B) / NFC-e (B2C)" no modal global; campo CPF opcional aparece em modo NFC-e
- [x] Admin: form custom para entrada de CSC token (criptografa antes de salvar)
- [ ] Cadastrar CSC no portal SEFAZ-SP e preencher `csc_id` + `csc_token` no `ConfigFiscal`
- [ ] Testar emissão NFC-e em homologação SEFAZ
- [ ] Validar QR Code no app oficial da SEFAZ-SP

---

## 🚫 Fora do escopo

- ❌ API REST / DRF
- ❌ Frontend SPA / React em produção (design em React é só referência visual)
- ❌ Celery / Redis (tudo síncrono, polling manual)
- ❌ PostgreSQL / Docker
- ❌ Autenticação multi-user (single-user local)
- ❌ Multi-emitente (matriz/filial)
