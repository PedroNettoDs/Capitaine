# apps/

Contém as três aplicações Django do Capitaine ERP. Cada subpasta é um app independente com seus próprios models, views, URLs e templates.

| App | Responsabilidade |
|---|---|
| `fiscal/` | NF-e: models, serviço de emissão, listagem |
| `produtos/` | Catálogo de produtos para uso nas notas |
| `integracoes/` | Marketplace (ML + Shopee): OAuth, sync de pedidos |
