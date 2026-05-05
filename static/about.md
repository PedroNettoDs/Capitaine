# static/

Arquivos estáticos servidos diretamente pelo Django em desenvolvimento.

## style.css

Sistema visual completo do Capitaine ERP (~1100 linhas).

- **Temas**: variáveis CSS em `:root` (claro) e `[data-theme="dark"]` (escuro). Toggle via `localStorage`.
- **Paleta clara**: `--c-bg: #EEF3FB`, `--c-primary: #0A2463`, `--c-accent: #C8102E`
- **Paleta escura**: `--c-bg: #0B1220`, `--c-primary: #6F8FD8`, `--c-accent: #E63E5C`
- **Tipografia**: Space Grotesk (display), IBM Plex Sans (UI), IBM Plex Mono (números/chaves)
- **Componentes**: `.app`, `.sidebar`, `.topbar`, `.nav`, `.panel`, `.table`, `.modal`, `.modal-backdrop`, `.seg`, `.pill`, `.btn`, `.field`, `.field-row`, `.alert`, `.metric`, `.sefaz-card`
- `color-scheme: light` / `dark` para evitar inversão do browser em modo escuro
