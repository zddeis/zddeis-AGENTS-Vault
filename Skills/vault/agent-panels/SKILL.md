---
name: Agent Panels
description: Create, update, preview, or remove agent UI panels under Panels/<Project>/<panel>/ in the vault (self-contained HTML plus optional live data.json polling). Use when the user asks for a progress panel, dashboard, status UI, or changes to existing panels.
---

# Agent Panels

Vault root: `~/projects/zddeis-AGENTS-Vault`

Use when a task involves building or maintaining project progress UIs in `Panels/`.

## Read first

- `Panels/README.md` — layout, contract, create/update/remove guide, live data rules.
- `Panels/_TEMPLATE/` — starter copy for new panels.
- `Panels/_EXAMPLES/component-gallery/index.html` — tracked reference page showing component patterns in the default style; reuse/adapt its snippets when building panels.
- `Docs/styles/terminal-minimal-dark.md` — default panel style (the dashboard style; use another style only if the user/project picks one).
- `Rules/rule-panel-style.md` — panel style rule (dashboard style is the default).
- The project's profile/docs for what to show.

## Quick workflow

- **Create:** `Panels/<Project>/<panel>/` ← copy `Panels/_TEMPLATE/`; set fallback data in `index.html` + `data.json`; optional `Panels/<Project>/README.md` index; validate vault.
- **Update data:** edit `data.json` (atomic write); live pages polling over HTTP update within 5s; keep embedded fallback in `index.html` in sync when stable.
- **Update UI/assets:** edit `index.html` and sibling files inside the panel folder; relative paths only.
- **Remove:** delete panel folder (or project folder after confirmation); update project README index; validate.
- **Preview / run:** start the Python server with `python3 scripts/panels_server.py` (from vault root; default `http://127.0.0.1:8787/`), then open `http://127.0.0.1:8787/<Project>/<panel>/` (T3 preview target environment-port 8787 path `/<Project>/<panel>/` when available). The server serves `Panels/` with no-cache headers + injected SSE script; any file change in the panel folder auto-reloads open pages. Keep it running while editing. Inline static snapshot (fallback only): `html_preview` → `html_render`.
- **Management dashboard:** root `/` (`http://127.0.0.1:8787/`) lists panels, has a search bar, opens panels in new tabs, and can close/re-serve serving (persisted in `Panels/.server_state.json`; closed panels return 404 but files stay).

## Rules

- Panels are local-only/gitignored; do not commit them unless explicitly asked.
- No secrets/tokens in HTML/data; self-contained by default; no external CDN unless requested.
- Keep all assets inside the panel folder; no machine-absolute paths.
- Do not claim live updates work without the Python server; plain `file://` cannot fetch `data.json` or SSE. The static T3 asset URL doesn't run the server.
- Run `python3 scripts/validate.py` after changes.
