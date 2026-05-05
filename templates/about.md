# templates/

Templates HTML Django organizados por app. Todos estendem `base.html`.

## Estrutura

| Pasta | Templates |
|---|---|
| `/` (raiz) | `base.html` — shell do app: sidebar, topbar, modal global de emissão, toggle de tema |
| `fiscal/` | `lista.html` — listagem de NF-e com filtros e download de DANFE |
| `produtos/` | `lista.html` — 3 abas (catálogo, ML, Shopee) + modal de cadastro |
| `integracoes/` | `dashboard.html`, `emitir_pedido.html` |

## base.html

Contém:
- Sidebar com navegação (Pedidos, Notas Fiscais, Produtos, Config. Fiscal, Admin)
- Topbar com breadcrumb, toggle claro/escuro e botão "Emitir NF-e"
- Modal global de emissão de NF-e (avulso ou do catálogo)
- Script de tema: lê `localStorage` antes do render para evitar flash
