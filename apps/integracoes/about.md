# apps/integracoes/

App de integração com os marketplaces Mercado Livre e Shopee. Gerencia autenticação OAuth/HMAC, sincronização de pedidos e emissão de NF-e a partir de um pedido importado.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `models.py` | `CredencialMarketplace`, `PedidoMarketplace` |
| `views.py` | Dashboard, sync, callbacks OAuth, emissão por pedido |
| `urls.py` | Rotas do app (`/integracoes/...`) |
| `admin.py` | Registro dos models no Admin |
| `services/` | Lógica de API separada por marketplace |

## Models

- **CredencialMarketplace** — tokens OAuth criptografados com Fernet, `token_expires_at`, `ml_user_id`, `shop_id`
- **PedidoMarketplace** — `order_id`, `itens_json`, `valor_total`, `status`, FK para `NotaFiscal` e `Produto` (produto sugerido)

## Fluxo de sync

1. Usuário clica "Sincronizar" → POST `/integracoes/sincronizar/`
2. View chama `MercadoLivreService.sincronizar_pedidos()` e `ShopeeService.sincronizar_pedidos()`
3. Cada service auto-renova o token se necessário, busca pedidos pagos e cria `PedidoMarketplace` para os novos
4. Match de produto: SKU externo exato → substring do nome → `None` (seleção manual)
