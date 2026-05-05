# ERP Loja Retro Games

_Started 2026-05-04 03:40 UTC_

---

## User

Meu sogro possui uma loja de vídeo-games antigos e precisa gerar notas fiscais para seus produtos, logo quero desenvolver um programa que gere essa nota NFCe para ele, pois ele vende via Shoppe e Mercado Livre, entretanto, gostaria que fosse um sistema que roda-se localmente e só tivesse o 'controle online', exemplo: 'quantos pedidos vendidos, quantas notas criadas, produtos cadastrados, aviso de entrega.

Idealize uma tela de ERP única para começarmos a desenvolver, caso queira inspirações de temas, a loja dele é no tema de capitão américa, azul e vermelho

## Assistant

Vou idealizar uma tela de ERP única para o sistema do seu sogro — um dashboard local com controle de NF-e, pedidos, produtos e integrações com marketplaces. Tema inspirado em Capitão América (azul/vermelho), mas com design original e profissional.

_[tool: update_todos]_

**Sistema visual escolhido** (declarando antes de construir, para manter coerência):

- **Paleta**: azul marinho profundo `#0A2463` como primário, vermelho `#C8102E` como ação/alerta, branco off `#F7F7F2` de fundo, cinza grafite `#1B1F2A` para texto. Inspirado em Capitão América **sem usar a estrela ou escudo** — uso geometria circular concêntrica como motivo gráfico original.
- **Tipografia**: `Space Grotesk` para títulos (geométrica, levemente militar), `IBM Plex Sans` para UI/dados, `JJM Plex Mono` para números/códigos fiscais.
- **Layout**: sidebar fixa esquerda (navegação) + topbar (busca/status SEFAZ/usuário) + grid principal com cards de métricas, tabela de pedidos recentes, fila de NF-e e atalhos.
- **Motivo gráfico**: anéis concêntricos azul/vermelho como acento (em logo, status indicators, gráfico de progresso).

Vou começar.

_[tool: copy_starter_component]_

_[tool: write_file]_

_[tool: write_file]_

_[tool: write_file]_

_[tool: snip]_

_[tool: done]_

_[tool: fork_verifier_agent]_

Pronto — **Capitaine ERP** está no ar.

**Tela única que entreguei:**
- **Sidebar** com navegação (Dashboard, Pedidos, NF-e, Produtos, Marketplaces, Config Fiscal), status SEFAZ-SP em tempo real, validade do certificado A1 e usuário.
- **Topbar** com busca global (⌘K), sincronização e botão primário **Emitir NF-e**.
- **4 métricas-chave**: vendas do dia, NF-e emitidas no mês, pedidos aguardando envio, produtos com estoque baixo (com sparklines).
- **Pedidos recentes** com filtros segmentados (Todos / Aguardando NF-e / ML / Shopee), tags coloridas dos marketplaces, status pill e ação rápida "Emitir NF-e" inline.
- **Painel de Marketplaces** mostrando Mercado Livre + Shopee conectados, com receita/reputação/volume.
- **Catálogo** resumido com SKU, NCM, preço e alerta de estoque baixo.
- **Lista de NF-e** com chave de acesso, protocolo SEFAZ e botão DANFE.
- **Feed de atividade** cronológico (importações, autorizações, alertas).
- **Modal de emissão** com fluxo animado em 4 etapas (XML → assina → SEFAZ → DANFE) e tela de sucesso.

**Sistema visual original**: paleta azul marinho `#0A2463` + vermelho `#C8102E` sobre off-white, motivo gráfico de **anéis concêntricos** (substituindo escudo/estrela), tipografia Space Grotesk + IBM Plex Sans/Mono.

**Tweaks** disponíveis (botão na barra superior): troca de tema (Capitão / Azul corporativo / Noturno), densidade compacta vs. confortável, e toggle do motivo gráfico.

**Próximos passos sugeridos**:
1. Quer que eu detalhe a tela de **Pedidos** (lista completa com timeline de envio + integração de etiqueta ML/Shopee)?
2. Tela de **cadastro de produto** com campos fiscais (NCM lookup, CFOP, CSOSN) e foto?
3. Variações do dashboard num design canvas para comparar layouts?

