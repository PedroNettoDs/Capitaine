# apps/produtos/

App do catálogo de produtos. Gerencia os produtos usados nas NF-e, tanto os cadastrados manualmente quanto os criados automaticamente a partir de emissões avulsas ou importações de marketplace.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `models.py` | `Produto` — dados fiscais do produto |
| `views.py` | Listagem (3 abas), criação via modal (JSON), catálogo JSON para modal de emissão |
| `urls.py` | Rotas: `/produtos/`, `/produtos/criar/`, `/produtos/json/` |
| `admin.py` | Registro com `list_display`, `search_fields` |

## Model Produto

| Campo | Tipo | Notas |
|---|---|---|
| `nome` | CharField 500 | Nome exibido na NF-e |
| `sku_externo` | CharField 100 | SKU do marketplace (usado no match automático) |
| `ncm` | CharField 8 | Código NCM sem pontos |
| `cfop` | CharField 4 | Default `5102` |
| `csosn_icms` | CharField 3 | Default `102` (Simples Nacional) |
| `preco` | DecimalField | Preço unitário em R$ |
| `descricao` | TextField | Opcional |

## Endpoints

- `GET /produtos/` — listagem com 3 abas: Catálogo / ML / Shopee
- `POST /produtos/criar/` — cria produto, retorna `{"ok": true, "id": ..., "nome": ...}`
- `GET /produtos/json/` — retorna lista JSON para o modal global de emissão
