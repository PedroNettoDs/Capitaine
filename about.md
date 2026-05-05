# Capitaine ERP — Raiz do Projeto

Sistema ERP local, single-user, para emissão de NF-e (Nota Fiscal Eletrônica modelo 55) com integração aos marketplaces Mercado Livre e Shopee.

## Stack

- Python 3.11+ / Django 5.1.4
- SQLite (banco local, sem servidor)
- PyNFe 0.6.5 — geração, assinatura e transmissão XML para SEFAZ
- BrazilFiscalReport 0.6.6 — geração de DANFE PDF
- cryptography / pyOpenSSL — carregamento de certificado A1 e criptografia de tokens

## Estrutura de pastas

| Pasta | Conteúdo |
|---|---|
| `apps/` | Aplicações Django (fiscal, produtos, integracoes) |
| `config/` | Configuração do projeto (settings, urls, wsgi) |
| `templates/` | Templates HTML por app |
| `static/` | CSS global do sistema visual |
| `certs/` | Certificado A1 (.p12) — não versionado |
| `media/` | Arquivos gerados em runtime (DANFE PDFs, certs via admin) |
| `design/` | Referência visual original do projeto |

## Arquivos raiz

- `manage.py` — CLI do Django
- `requirements.txt` — dependências Python com versões fixas
- `.env.local` — variáveis de ambiente (não versionado)
- `.env.local.example` — template das variáveis necessárias
