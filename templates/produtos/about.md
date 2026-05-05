# templates/produtos/

Templates da app de produtos.

## lista.html

Listagem com 3 abas via seg control:

- **Catálogo** — produtos cadastrados manualmente, com botões Editar e Emitir NF-e
- **Mercado Livre** — itens únicos extraídos dos pedidos importados, agrupados por (nome, SKU), com botão "+ Mapear" que pré-preenche o modal de cadastro
- **Shopee** — idem para pedidos Shopee

Inclui modal de cadastro/edição de produto via `fetch` (sem reload de página), com retorno JSON da view.
