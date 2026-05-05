# apps/integracoes/services/

Lógica de integração com cada marketplace, separada em arquivos independentes.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `mercadolivre.py` | `MercadoLivreService` — OAuth2, refresh de token, sync de pedidos |
| `shopee.py` | `ShopeeService` — HMAC-SHA256, refresh de token, sync de pedidos |

## MercadoLivreService

- Auth: `https://auth.mercadolivre.com.br/authorization` (Authorization Code Flow)
- Token: POST `https://api.mercadolibre.com/oauth/token`
- Pedidos: `GET /orders/search?seller={ml_user_id}&order.status=paid`
- Paginação: 50 pedidos por página

## ShopeeService

- Assinatura: HMAC-SHA256 com base string `partner_id + path + timestamp + access_token + shop_id`
- Token: POST `/api/v2/auth/token/get`
- Pedidos: `GET /api/v2/order/get_order_list` (últimos 7 dias) + batch detail

Ambos os services fazem auto-refresh do token se `token_expires_at - 5min < agora`.
