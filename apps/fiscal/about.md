# apps/fiscal/

App responsável por tudo que envolve NF-e: modelos de dados, serviço de emissão e interface de listagem.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `models.py` | `Certificado`, `ConfigFiscal`, `NotaFiscal` |
| `services.py` | `NFeService` — monta XML, assina, transmite para SEFAZ, gera DANFE |
| `views.py` | `lista_nfe` (listagem com filtros), `emitir_nfe` (POST via modal global) |
| `urls.py` | Rotas: `/fiscal/` e `/fiscal/emitir/` |
| `admin.py` | Registro dos três models no Django Admin |

## Models

- **Certificado** — caminho do .p12 + senha criptografada com Fernet
- **ConfigFiscal** — CNPJ, razão social, endereço, regime tributário, série/número da NF-e
- **NotaFiscal** — chave de acesso, status (`pendente/autorizada/rejeitada`), XML assinado, DANFE PDF

## Fluxo de emissão

1. Modal global → POST `/fiscal/emitir/`
2. View cria `NotaFiscal` e chama `NFeService.emitir()`
3. `NFeService`: monta XML PyNFe → assina (AssinaturaA1) → transmite (ComunicacaoSefaz) → gera DANFE
4. Redireciona para `/fiscal/` com flash message de sucesso ou rejeição
