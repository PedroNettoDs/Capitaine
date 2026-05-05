// Capitaine ERP — Dashboard único
// Sistema visual: azul marinho + vermelho + off-white, anéis concêntricos como motivo

const { useState, useMemo, useEffect } = React;

// =====================
// MOCK DATA
// =====================
const METRICAS = [
  { label: "Vendas hoje", valor: "R$ 2.847,00", delta: "+18%", trend: "up", sub: "12 pedidos" },
  { label: "NF-e emitidas (mês)", valor: "184", delta: "+24", trend: "up", sub: "todas autorizadas" },
  { label: "Aguardando envio", valor: "7", delta: "−2", trend: "down", sub: "prazo médio 1.2d" },
  { label: "Estoque baixo", valor: "3", delta: "atenção", trend: "warn", sub: "produtos < 2 un." },
];

const PEDIDOS = [
  { id: "ML-9847221", marketplace: "Mercado Livre", produto: "Cartucho Mega Drive — Sonic 2 (orig.)", cliente: "R. Almeida", valor: 189.90, status: "nfe-emitida", data: "10:42", uf: "SP" },
  { id: "SH-2210884", marketplace: "Shopee", produto: "Super Nintendo + 2 controles", cliente: "M. Tanaka", valor: 749.00, status: "aguardando-nfe", data: "10:15", uf: "PR" },
  { id: "SH-2210871", marketplace: "Shopee", produto: "Game Boy Color Lilás", cliente: "C. Ferreira", valor: 320.00, status: "enviado", data: "09:58", uf: "RJ" },
  { id: "ML-9847203", marketplace: "Mercado Livre", produto: "Atari 2600 com 8 jogos", cliente: "P. Souza", valor: 480.00, status: "nfe-emitida", data: "09:22", uf: "MG" },
  { id: "SH-2210856", marketplace: "Shopee", produto: "Cartucho NES — Mario Bros 3", cliente: "L. Vieira", valor: 220.00, status: "aguardando-nfe", data: "08:47", uf: "SP" },
  { id: "ML-9847188", marketplace: "Mercado Livre", produto: "Console PS1 Fat + memory card", cliente: "A. Costa", valor: 410.00, status: "entregue", data: "ontem", uf: "BA" },
  { id: "SH-2210840", marketplace: "Shopee", produto: "Nintendo 64 — Cinza", cliente: "T. Ribeiro", valor: 540.00, status: "entregue", data: "ontem", uf: "RS" },
];

const PRODUTOS = [
  { sku: "MD-SNC2", nome: "Cartucho Mega Drive — Sonic 2", ncm: "95045000", preco: 189.90, estoque: 4, console: "Mega Drive" },
  { sku: "SNES-CMP", nome: "Super Nintendo + 2 controles", ncm: "95045000", preco: 749.00, estoque: 2, console: "SNES" },
  { sku: "GBC-LIL", nome: "Game Boy Color Lilás", ncm: "95045000", preco: 320.00, estoque: 1, console: "Game Boy" },
  { sku: "ATR-2600", nome: "Atari 2600 com 8 jogos", ncm: "95045000", preco: 480.00, estoque: 3, console: "Atari" },
  { sku: "NES-MB3", nome: "Cartucho NES — Mario Bros 3", ncm: "95045000", preco: 220.00, estoque: 6, console: "NES" },
  { sku: "PS1-FAT", nome: "Console PS1 Fat + memory card", ncm: "95045000", preco: 410.00, estoque: 1, console: "PlayStation" },
  { sku: "N64-CZA", nome: "Nintendo 64 — Cinza", ncm: "95045000", preco: 540.00, estoque: 2, console: "Nintendo 64" },
  { sku: "GBA-IND", nome: "Game Boy Advance Indigo", ncm: "95045000", preco: 290.00, estoque: 5, console: "Game Boy" },
];

const NFE_RECENTES = [
  { numero: "000184", chave: "3526 0512 3456 7800 0190 5500 1000 0001 8410 0000 1841", produto: "Cartucho Mega Drive — Sonic 2", status: "autorizada", protocolo: "135250089471234", hora: "10:43" },
  { numero: "000183", chave: "3526 0512 3456 7800 0190 5500 1000 0001 8310 0000 1834", produto: "Atari 2600 com 8 jogos", status: "autorizada", protocolo: "135250089471198", hora: "09:24" },
  { numero: "000182", chave: "3526 0512 3456 7800 0190 5500 1000 0001 8210 0000 1827", produto: "Game Boy Color Lilás", status: "autorizada", protocolo: "135250089471155", hora: "ontem 17:12" },
  { numero: "000181", chave: "3526 0512 3456 7800 0190 5500 1000 0001 8110 0000 1810", produto: "PS1 Fat + memory card", status: "rejeitada", protocolo: "—", hora: "ontem 16:48" },
];

const STATUS_LABELS = {
  "nfe-emitida": { txt: "NF-e emitida", cor: "ok" },
  "aguardando-nfe": { txt: "Aguardando NF-e", cor: "warn" },
  "enviado": { txt: "Enviado", cor: "info" },
  "entregue": { txt: "Entregue", cor: "muted" },
};

// =====================
// PRIMITIVAS VISUAIS
// =====================

const ConcentricMark = ({ size = 40, strokeRed = 3 }) => (
  <svg width={size} height={size} viewBox="0 0 40 40" style={{ flexShrink: 0 }}>
    <circle cx="20" cy="20" r="18" fill="none" stroke="var(--c-primary)" strokeWidth="2" />
    <circle cx="20" cy="20" r="13" fill="none" stroke="var(--c-primary)" strokeWidth="1.5" />
    <circle cx="20" cy="20" r="7" fill="var(--c-accent)" />
    <circle cx="20" cy="20" r="2.5" fill="var(--c-bg)" />
  </svg>
);

const StatusDot = ({ tone = "ok" }) => (
  <span className={`status-dot status-dot--${tone}`} aria-hidden="true" />
);

const Pill = ({ tone = "muted", children }) => (
  <span className={`pill pill--${tone}`}>{children}</span>
);

// =====================
// SIDEBAR
// =====================

const NAV = [
  { id: "dashboard", label: "Dashboard", icon: "▦" },
  { id: "pedidos", label: "Pedidos", icon: "◰", badge: 7 },
  { id: "nfe", label: "Notas Fiscais", icon: "❏" },
  { id: "produtos", label: "Produtos", icon: "▤" },
  { id: "marketplaces", label: "Marketplaces", icon: "◍" },
  { id: "fiscal", label: "Configuração Fiscal", icon: "✦" },
];

const Sidebar = ({ active, onNav }) => (
  <aside className="sidebar">
    <div className="brand">
      <ConcentricMark size={36} />
      <div>
        <div className="brand__name">CAPITAINE</div>
        <div className="brand__sub">ERP · NF-e local</div>
      </div>
    </div>

    <nav className="nav">
      {NAV.map(item => (
        <button
          key={item.id}
          className={`nav__item ${active === item.id ? "nav__item--active" : ""}`}
          onClick={() => onNav(item.id)}
        >
          <span className="nav__icon">{item.icon}</span>
          <span className="nav__label">{item.label}</span>
          {item.badge && <span className="nav__badge">{item.badge}</span>}
        </button>
      ))}
    </nav>

    <div className="sidebar__foot">
      <div className="sefaz-card">
        <div className="sefaz-card__row">
          <StatusDot tone="ok" />
          <span className="sefaz-card__label">SEFAZ-SP</span>
          <span className="sefaz-card__ping">38ms</span>
        </div>
        <div className="sefaz-card__sub">Ambiente: Produção</div>
        <div className="sefaz-card__bar">
          <div className="sefaz-card__bar-fill" style={{ width: "84%" }} />
        </div>
        <div className="sefaz-card__meta">
          <span>Cert. A1 válido</span>
          <span>247 dias</span>
        </div>
      </div>
      <div className="sidebar__user">
        <div className="sidebar__avatar">JR</div>
        <div>
          <div className="sidebar__user-name">João Ribeiro</div>
          <div className="sidebar__user-sub">Retro Games BR · MEI</div>
        </div>
      </div>
    </div>
  </aside>
);

// =====================
// TOPBAR
// =====================

const Topbar = ({ onEmitir }) => (
  <header className="topbar">
    <div className="topbar__crumbs">
      <span className="topbar__crumb topbar__crumb--muted">Capitaine</span>
      <span className="topbar__sep">/</span>
      <span className="topbar__crumb">Dashboard</span>
    </div>

    <div className="topbar__search">
      <span className="topbar__search-icon">⌕</span>
      <input placeholder="Buscar pedido, NF-e, produto, cliente…" />
      <kbd className="topbar__kbd">⌘K</kbd>
    </div>

    <div className="topbar__actions">
      <button className="btn btn--ghost" title="Notificações">
        <span>◔</span>
        <span className="btn__dot" />
      </button>
      <button className="btn btn--ghost" title="Sincronizar marketplaces">
        <span>↻</span>
        <span>Sincronizar</span>
      </button>
      <button className="btn btn--primary" onClick={onEmitir}>
        <span>＋</span>
        <span>Emitir NF-e</span>
      </button>
    </div>
  </header>
);

// =====================
// CARDS DE MÉTRICA
// =====================

const MetricCard = ({ m }) => (
  <div className="metric">
    <div className="metric__label">{m.label}</div>
    <div className="metric__valor">{m.valor}</div>
    <div className="metric__row">
      <span className={`metric__delta metric__delta--${m.trend}`}>
        {m.trend === "up" ? "▲" : m.trend === "down" ? "▼" : "◆"} {m.delta}
      </span>
      <span className="metric__sub">{m.sub}</span>
    </div>
    <div className="metric__sparkline">
      <svg viewBox="0 0 120 28" preserveAspectRatio="none" width="100%" height="28">
        <polyline
          fill="none"
          stroke="var(--c-primary)"
          strokeWidth="1.5"
          points={Array.from({ length: 12 }, (_, i) => {
            const seed = (m.label.length * (i + 3)) % 100;
            return `${i * 11},${24 - (seed % 20)}`;
          }).join(" ")}
        />
      </svg>
    </div>
  </div>
);

// =====================
// TABELA DE PEDIDOS
// =====================

const PedidosPanel = ({ filter, setFilter, onSelectPedido }) => {
  const filtrados = useMemo(() => {
    if (filter === "todos") return PEDIDOS;
    if (filter === "aguardando") return PEDIDOS.filter(p => p.status === "aguardando-nfe");
    if (filter === "ml") return PEDIDOS.filter(p => p.marketplace === "Mercado Livre");
    if (filter === "shopee") return PEDIDOS.filter(p => p.marketplace === "Shopee");
    return PEDIDOS;
  }, [filter]);

  return (
    <section className="panel">
      <header className="panel__head">
        <div>
          <h2 className="panel__title">Pedidos recentes</h2>
          <p className="panel__sub">Sincronizado há 2 minutos · 7 aguardando emissão</p>
        </div>
        <div className="seg">
          {[
            { id: "todos", label: "Todos" },
            { id: "aguardando", label: "Aguardando NF-e", count: 2 },
            { id: "ml", label: "Mercado Livre" },
            { id: "shopee", label: "Shopee" },
          ].map(s => (
            <button
              key={s.id}
              className={`seg__item ${filter === s.id ? "seg__item--active" : ""}`}
              onClick={() => setFilter(s.id)}
            >
              {s.label}
              {s.count != null && <span className="seg__count">{s.count}</span>}
            </button>
          ))}
        </div>
      </header>

      <div className="table">
        <div className="table__head">
          <div>Pedido</div>
          <div>Produto</div>
          <div>Cliente</div>
          <div className="ta-r">Valor</div>
          <div>Status</div>
          <div>Hora</div>
          <div className="ta-r">Ações</div>
        </div>
        {filtrados.map(p => {
          const st = STATUS_LABELS[p.status];
          return (
            <div key={p.id} className="table__row">
              <div className="cell-pedido">
                <div className={`mp-tag mp-tag--${p.marketplace === "Shopee" ? "shopee" : "ml"}`}>
                  {p.marketplace === "Shopee" ? "SH" : "ML"}
                </div>
                <div>
                  <div className="cell-pedido__id">{p.id}</div>
                  <div className="cell-pedido__uf">{p.uf}</div>
                </div>
              </div>
              <div className="cell-produto">{p.produto}</div>
              <div className="cell-cliente">{p.cliente}</div>
              <div className="ta-r mono">R$ {p.valor.toFixed(2).replace(".", ",")}</div>
              <div>
                <Pill tone={st.cor}>{st.txt}</Pill>
              </div>
              <div className="muted">{p.data}</div>
              <div className="ta-r">
                {p.status === "aguardando-nfe" ? (
                  <button className="btn btn--mini btn--accent" onClick={() => onSelectPedido(p)}>
                    Emitir NF-e
                  </button>
                ) : (
                  <button className="btn btn--mini btn--ghost">Detalhes</button>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};

// =====================
// PAINEL NF-E
// =====================

const NFePanel = () => (
  <section className="panel panel--compact">
    <header className="panel__head">
      <div>
        <h2 className="panel__title">Notas fiscais — últimas emitidas</h2>
        <p className="panel__sub">Modelo 55 · Série 1 · Próx. nº 000185</p>
      </div>
      <button className="btn btn--ghost btn--mini">Ver todas →</button>
    </header>

    <div className="nfe-list">
      {NFE_RECENTES.map(n => (
        <div key={n.numero} className="nfe-item">
          <div className="nfe-item__head">
            <div className="nfe-item__num">
              <span className="nfe-item__hash">№</span>
              <span className="mono nfe-item__numero">{n.numero}</span>
            </div>
            <Pill tone={n.status === "autorizada" ? "ok" : "danger"}>
              {n.status === "autorizada" ? "Autorizada" : "Rejeitada"}
            </Pill>
          </div>
          <div className="nfe-item__produto">{n.produto}</div>
          <div className="nfe-item__chave mono">{n.chave}</div>
          <div className="nfe-item__foot">
            <span className="muted">Protocolo {n.protocolo}</span>
            <span className="muted">{n.hora}</span>
            <button className="btn btn--mini btn--ghost">DANFE ↓</button>
          </div>
        </div>
      ))}
    </div>
  </section>
);

// =====================
// LATERAL: ATIVIDADE + ATALHOS
// =====================

const AtividadeFeed = () => {
  const itens = [
    { hora: "10:43", cor: "ok", texto: "NF-e 000184 autorizada pela SEFAZ-SP", meta: "Sonic 2" },
    { hora: "10:42", cor: "info", texto: "Pedido ML-9847221 importado do Mercado Livre", meta: "R$ 189,90" },
    { hora: "10:30", cor: "warn", texto: "Estoque de Game Boy Color Lilás abaixo do mínimo", meta: "1 un." },
    { hora: "10:15", cor: "info", texto: "Pedido SH-2210884 importado da Shopee", meta: "R$ 749,00" },
    { hora: "09:24", cor: "ok", texto: "DANFE gerada e anexada ao pedido", meta: "Atari 2600" },
    { hora: "09:00", cor: "muted", texto: "Sincronização automática concluída", meta: "12 pedidos" },
  ];
  return (
    <section className="panel panel--compact">
      <header className="panel__head">
        <div>
          <h2 className="panel__title">Atividade</h2>
          <p className="panel__sub">Hoje · 04 mai 2026</p>
        </div>
      </header>
      <ul className="feed">
        {itens.map((it, i) => (
          <li key={i} className="feed__item">
            <span className="feed__time mono">{it.hora}</span>
            <span className={`feed__dot feed__dot--${it.cor}`} />
            <div className="feed__body">
              <div>{it.texto}</div>
              <div className="feed__meta muted">{it.meta}</div>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
};

// =====================
// PRODUTOS — RESUMO
// =====================

const ProdutosResumo = () => (
  <section className="panel panel--compact">
    <header className="panel__head">
      <div>
        <h2 className="panel__title">Catálogo</h2>
        <p className="panel__sub">{PRODUTOS.length} produtos · 3 com estoque baixo</p>
      </div>
      <button className="btn btn--ghost btn--mini">Cadastrar +</button>
    </header>

    <div className="produtos">
      {PRODUTOS.slice(0, 6).map(p => (
        <div key={p.sku} className="produto">
          <div className="produto__thumb">
            <span className="produto__thumb-ph">{p.console.slice(0, 3).toUpperCase()}</span>
          </div>
          <div className="produto__info">
            <div className="produto__nome">{p.nome}</div>
            <div className="produto__meta">
              <span className="mono">{p.sku}</span>
              <span className="muted">·</span>
              <span className="muted">NCM {p.ncm}</span>
            </div>
          </div>
          <div className="produto__right">
            <div className="produto__preco mono">R$ {p.preco.toFixed(2).replace(".", ",")}</div>
            <div className={`produto__estoque ${p.estoque <= 2 ? "produto__estoque--low" : ""}`}>
              {p.estoque} un.
            </div>
          </div>
        </div>
      ))}
    </div>
  </section>
);

// =====================
// MARKETPLACES
// =====================

const Marketplaces = () => (
  <section className="panel panel--compact mp-panel">
    <header className="panel__head">
      <div>
        <h2 className="panel__title">Marketplaces</h2>
        <p className="panel__sub">2 conectados · sincronização a cada 5 min</p>
      </div>
    </header>
    <div className="mp-grid">
      <div className="mp-card">
        <div className="mp-card__head">
          <div className="mp-tag mp-tag--ml">ML</div>
          <div>
            <div className="mp-card__name">Mercado Livre</div>
            <div className="mp-card__sub muted">Loja: RetroGamesBR</div>
          </div>
          <StatusDot tone="ok" />
        </div>
        <div className="mp-card__stats">
          <div><div className="mono mp-card__n">87</div><div className="muted">pedidos/mês</div></div>
          <div><div className="mono mp-card__n">R$ 24,8k</div><div className="muted">receita</div></div>
          <div><div className="mono mp-card__n">4.9★</div><div className="muted">reputação</div></div>
        </div>
      </div>
      <div className="mp-card">
        <div className="mp-card__head">
          <div className="mp-tag mp-tag--shopee">SH</div>
          <div>
            <div className="mp-card__name">Shopee</div>
            <div className="mp-card__sub muted">Loja: retrogames.br</div>
          </div>
          <StatusDot tone="ok" />
        </div>
        <div className="mp-card__stats">
          <div><div className="mono mp-card__n">62</div><div className="muted">pedidos/mês</div></div>
          <div><div className="mono mp-card__n">R$ 18,1k</div><div className="muted">receita</div></div>
          <div><div className="mono mp-card__n">4.8★</div><div className="muted">reputação</div></div>
        </div>
      </div>
      <div className="mp-card mp-card--empty">
        <div className="mp-card__plus">＋</div>
        <div className="muted">Conectar outro<br/>marketplace</div>
      </div>
    </div>
  </section>
);

// =====================
// MODAL EMITIR NF-e
// =====================

const ModalEmitir = ({ open, onClose, pedido }) => {
  const [step, setStep] = useState(0);
  const [produtoId, setProdutoId] = useState(PRODUTOS[0].sku);
  const [qtd, setQtd] = useState(1);
  const [emitting, setEmitting] = useState(false);
  const [done, setDone] = useState(false);

  useEffect(() => {
    if (open) {
      setStep(0); setEmitting(false); setDone(false);
      if (pedido) {
        const found = PRODUTOS.find(p => pedido.produto.includes(p.console)) || PRODUTOS[0];
        setProdutoId(found.sku);
      }
    }
  }, [open, pedido]);

  if (!open) return null;

  const produto = PRODUTOS.find(p => p.sku === produtoId);

  const handleEmitir = () => {
    setEmitting(true);
    setStep(1);
    setTimeout(() => setStep(2), 800);
    setTimeout(() => setStep(3), 1600);
    setTimeout(() => { setStep(4); setDone(true); setEmitting(false); }, 2400);
  };

  const stepStates = [
    { label: "Montando XML", icon: "❏" },
    { label: "Assinando com certificado A1", icon: "✦" },
    { label: "Transmitindo SEFAZ-SP", icon: "↑" },
    { label: "Autorizada · gerando DANFE", icon: "✓" },
  ];

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <header className="modal__head">
          <div className="modal__title-row">
            <ConcentricMark size={28} />
            <div>
              <div className="modal__title">Emitir NF-e</div>
              <div className="modal__sub muted">Modelo 55 · Série 1 · Próximo nº <span className="mono">000185</span></div>
            </div>
          </div>
          <button className="modal__close" onClick={onClose}>✕</button>
        </header>

        {!done ? (
          <div className="modal__body">
            {pedido && (
              <div className="modal__ctx">
                <div className="muted">Pedido vinculado</div>
                <div className="modal__ctx-row">
                  <div className={`mp-tag mp-tag--${pedido.marketplace === "Shopee" ? "shopee" : "ml"}`}>
                    {pedido.marketplace === "Shopee" ? "SH" : "ML"}
                  </div>
                  <span className="mono">{pedido.id}</span>
                  <span>·</span>
                  <span>{pedido.cliente}</span>
                  <span>·</span>
                  <span className="mono">R$ {pedido.valor.toFixed(2).replace(".", ",")}</span>
                </div>
              </div>
            )}

            <div className="field">
              <label>Produto</label>
              <select value={produtoId} onChange={e => setProdutoId(e.target.value)}>
                {PRODUTOS.map(p => (
                  <option key={p.sku} value={p.sku}>
                    {p.nome} — R$ {p.preco.toFixed(2).replace(".", ",")}
                  </option>
                ))}
              </select>
            </div>

            <div className="field-row">
              <div className="field">
                <label>Quantidade</label>
                <input type="number" value={qtd} min={1} onChange={e => setQtd(+e.target.value)} />
              </div>
              <div className="field">
                <label>CFOP</label>
                <input value="5102" readOnly className="readonly" />
              </div>
              <div className="field">
                <label>NCM</label>
                <input value={produto.ncm} readOnly className="readonly" />
              </div>
            </div>

            <div className="modal__totais">
              <div className="modal__total-row">
                <span className="muted">Valor unitário</span>
                <span className="mono">R$ {produto.preco.toFixed(2).replace(".", ",")}</span>
              </div>
              <div className="modal__total-row">
                <span className="muted">Quantidade</span>
                <span className="mono">{qtd}</span>
              </div>
              <div className="modal__total-row modal__total-row--big">
                <span>Total</span>
                <span className="mono">R$ {(produto.preco * qtd).toFixed(2).replace(".", ",")}</span>
              </div>
            </div>

            {emitting && (
              <div className="emit-steps">
                {stepStates.map((s, i) => (
                  <div key={i} className={`emit-step ${i < step ? "emit-step--done" : ""} ${i === step - 1 ? "emit-step--active" : ""}`}>
                    <span className="emit-step__icon">{i < step ? "✓" : s.icon}</span>
                    <span>{s.label}</span>
                    {i === step - 1 && <span className="emit-step__spinner" />}
                  </div>
                ))}
              </div>
            )}

            <div className="modal__actions">
              <button className="btn btn--ghost" onClick={onClose} disabled={emitting}>Cancelar</button>
              <button className="btn btn--primary" onClick={handleEmitir} disabled={emitting}>
                {emitting ? "Emitindo…" : "Emitir NF-e"}
              </button>
            </div>
          </div>
        ) : (
          <div className="modal__body modal__body--success">
            <div className="success-mark">
              <ConcentricMark size={64} />
            </div>
            <div className="modal__title" style={{ textAlign: "center" }}>NF-e autorizada</div>
            <div className="muted" style={{ textAlign: "center", marginBottom: 20 }}>
              Protocolo recebido em 1.6s
            </div>
            <div className="success-card">
              <div className="success-card__row">
                <span className="muted">Número</span>
                <span className="mono">000185</span>
              </div>
              <div className="success-card__row">
                <span className="muted">Chave de acesso</span>
                <span className="mono success-card__chave">3526 0512 3456 7800 0190 5500 1000 0001 8510 0000 1858</span>
              </div>
              <div className="success-card__row">
                <span className="muted">Protocolo</span>
                <span className="mono">135250089471341</span>
              </div>
            </div>
            <div className="modal__actions">
              <button className="btn btn--ghost" onClick={onClose}>Fechar</button>
              <button className="btn btn--accent">↓ Baixar DANFE</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

// =====================
// APP
// =====================

const App = () => {
  const [tweaks, setTweak] = useTweaks(/*EDITMODE-BEGIN*/{
    "tema": "captain",
    "densidade": "confortavel",
    "anelMotivo": true
  }/*EDITMODE-END*/);

  const [active, setActive] = useState("dashboard");
  const [filter, setFilter] = useState("todos");
  const [modalOpen, setModalOpen] = useState(false);
  const [pedidoSel, setPedidoSel] = useState(null);

  const themeVars = useMemo(() => {
    const t = tweaks.tema;
    if (t === "noturno") return {
      "--c-bg": "#0d1220",
      "--c-bg-2": "#141a2c",
      "--c-surface": "#1a2138",
      "--c-border": "#26304a",
      "--c-text": "#e8ecf5",
      "--c-text-mute": "#8892ad",
      "--c-primary": "#5b8cff",
      "--c-primary-deep": "#3a6dff",
      "--c-accent": "#ff5a6e",
    };
    if (t === "frio") return {
      "--c-bg": "#f4f6fb",
      "--c-bg-2": "#eef2f9",
      "--c-surface": "#ffffff",
      "--c-border": "#dbe2ef",
      "--c-text": "#0f1a33",
      "--c-text-mute": "#6b7896",
      "--c-primary": "#1f3aa6",
      "--c-primary-deep": "#0e2570",
      "--c-accent": "#0a93a6",
    };
    return {
      "--c-bg": "#F4F1EA",
      "--c-bg-2": "#EDE8DD",
      "--c-surface": "#FBF9F4",
      "--c-border": "#DCD5C5",
      "--c-text": "#161A24",
      "--c-text-mute": "#6F7588",
      "--c-primary": "#0A2463",
      "--c-primary-deep": "#061843",
      "--c-accent": "#C8102E",
    };
  }, [tweaks.tema]);

  const dens = tweaks.densidade === "compacta" ? "compacta" : "confortavel";

  return (
    <div className={`app app--${dens}`} style={themeVars} data-screen-label="01 ERP Dashboard">
      <Sidebar active={active} onNav={setActive} />
      <main className="main">
        <Topbar onEmitir={() => { setPedidoSel(null); setModalOpen(true); }} />

        <div className="page-head">
          <div>
            <h1 className="page-title">Bom dia, João.</h1>
            <p className="page-sub">
              Você tem <strong>7 pedidos</strong> aguardando emissão de NF-e e <strong>2 entregas</strong> a confirmar hoje.
            </p>
          </div>
          {tweaks.anelMotivo && (
            <div className="page-mark">
              <svg viewBox="0 0 120 120" width="92" height="92">
                <circle cx="60" cy="60" r="54" fill="none" stroke="var(--c-primary)" strokeWidth="2" />
                <circle cx="60" cy="60" r="42" fill="none" stroke="var(--c-primary)" strokeWidth="1.5" strokeDasharray="3 4" />
                <circle cx="60" cy="60" r="28" fill="none" stroke="var(--c-primary)" strokeWidth="2" />
                <circle cx="60" cy="60" r="14" fill="var(--c-accent)" />
                <circle cx="60" cy="60" r="5" fill="var(--c-bg)" />
              </svg>
            </div>
          )}
        </div>

        <div className="metrics">
          {METRICAS.map(m => <MetricCard key={m.label} m={m} />)}
        </div>

        <div className="grid-main">
          <div className="grid-main__left">
            <PedidosPanel
              filter={filter}
              setFilter={setFilter}
              onSelectPedido={(p) => { setPedidoSel(p); setModalOpen(true); }}
            />
            <Marketplaces />
            <ProdutosResumo />
          </div>
          <div className="grid-main__right">
            <NFePanel />
            <AtividadeFeed />
          </div>
        </div>

        <footer className="foot">
          <span>Capitaine ERP · v0.1.0 · roda 100% local</span>
          <span>SQLite · PyNFe 0.6.5 · Django 5.1</span>
        </footer>
      </main>

      <ModalEmitir open={modalOpen} onClose={() => setModalOpen(false)} pedido={pedidoSel} />

      <TweaksPanel title="Tweaks">
        <TweakSection title="Tema visual">
          <TweakRadio
            label="Paleta"
            value={tweaks.tema}
            onChange={v => setTweak("tema", v)}
            options={[
              { value: "captain", label: "Capitão (azul/vermelho)" },
              { value: "frio", label: "Azul corporativo" },
              { value: "noturno", label: "Noturno" },
            ]}
          />
          <TweakRadio
            label="Densidade"
            value={tweaks.densidade}
            onChange={v => setTweak("densidade", v)}
            options={[
              { value: "confortavel", label: "Confortável" },
              { value: "compacta", label: "Compacta" },
            ]}
          />
          <TweakToggle
            label="Mostrar motivo gráfico"
            value={tweaks.anelMotivo}
            onChange={v => setTweak("anelMotivo", v)}
          />
        </TweakSection>
        <TweakSection title="Ações">
          <TweakButton onClick={() => { setPedidoSel(null); setModalOpen(true); }}>
            Abrir modal de emissão
          </TweakButton>
        </TweakSection>
      </TweaksPanel>
    </div>
  );
};

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
