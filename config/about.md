# config/

Configuração central do projeto Django.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `settings.py` | Configurações do Django: BD, apps instalados, variáveis NFE/marketplace via `python-decouple` |
| `urls.py` | Roteamento raiz: inclui `fiscal/`, `produtos/`, `integracoes/`, `admin/` |
| `wsgi.py` | Ponto de entrada WSGI para deploy (ex.: gunicorn) |

## Variáveis de ambiente relevantes (`.env.local`)

- `SECRET_KEY` — chave Django
- `NFE_CERTIFICADO_CAMINHO`, `NFE_CERTIFICADO_SENHA` — certificado A1 padrão
- `ML_APP_ID`, `ML_CLIENT_SECRET`, `ML_REDIRECT_URI` — Mercado Livre
- `SHOPEE_PARTNER_ID`, `SHOPEE_PARTNER_KEY`, `SHOPEE_REDIRECT_URI` — Shopee
- `FERNET_KEY` — chave de criptografia dos tokens armazenados no banco
