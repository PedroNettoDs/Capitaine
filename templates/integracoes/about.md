# templates/integracoes/

Templates da app de integrações com marketplaces.

## dashboard.html

Página principal de pedidos.

- Cards de status de conexão (ML e Shopee): conectado/desconectado, última sync
- Botão "Sincronizar" (POST) e "Emitir NF-e avulsa" (abre modal global)
- Tabela de pedidos com filtro JS client-side por marketplace e status
- Botão "Emitir NF-e" por linha navega para o formulário de emissão vinculado ao pedido

## emitir_pedido.html

Formulário de emissão de NF-e a partir de um pedido importado.

- Exibe card de contexto com dados do pedido (comprador, itens, valor)
- Select de produto pré-selecionado com `produto_sugerido` (match automático)
- Quantidade pré-preenchida com a do primeiro item
- Alerta visual se não houver sugestão de produto
