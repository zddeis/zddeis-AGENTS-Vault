---
name: Agent Panels
description: Create, update, preview, or remove agent UI panels under Panels/<Project>/<panel>/ in the vault (self-contained HTML plus optional live data.json polling and interactive Python backend actions). Use when the user asks for a progress panel, dashboard, status UI, control buttons/actions, or changes to existing panels.
---

# Agent Panels

Vault root: `~/projects/zddeis-AGENTS-Vault`

Use when a task involves building or maintaining project progress/control UIs in `Panels/`.

## Read first

- `Panels/README.md` — layout, contract, create/update/remove guide, live data rules, interactive Python backend (`backend.py`) contract, API, safety limits.
- `Panels/_TEMPLATE/` — starter copy for new panels (`index.html`, `data.json`, `backend.py`, auto-rendered actions UI + live logs).
- `Panels/_EXAMPLES/component-gallery/index.html` — tracked reference page showing component patterns in the default style; reuse/adapt its snippets when building panels.
- `Docs/styles/<style-id>.md` — visual style **base** (not a layout template). Default: `Docs/styles/terminal-minimal-dark.md`; choose another style only if the user/project picks one. Apply the style's tokens/typography/surfaces/controls/motion to the layout the page/panel needs; **never copy `Panels/Styles/` test swatch layouts** when applying a style.
- `Rules/rule-panel-style.md` — panel style rule (dashboard style is the default; style docs are visual bases only).
- The project's profile/docs for what to show.

## Quick workflow

- **Create:** `Panels/<Project>/<panel>/` ← copy `Panels/_TEMPLATE/`; set fallback data in `index.html` + `data.json`; keep/edit/delete `backend.py` depending on whether the panel is read-only or interactive; optional `Panels/<Project>/README.md` index; validate vault.
- **Interactive actions:** edit `backend.py`:
  - `from vault_panels import Context, Number, Select, Text, Toggle, action`
  - `@action("Label", confirm=False, danger=False, timeout=600)` on functions with `ctx: Context` + input annotation params (`Number(...)`, `Toggle(...)`, `Text(...)`, `Select(...)`).
  - `PROJECT_ROOT` optional (default `~/projects/<Project>`); `ctx.run([argv...])` for commands (no shell, cwd inside project root, timeout, streaming logs); `ctx.log(...)` for messages.
  - Never use `from __future__ import annotations` in `backend.py`.
  - The template UI auto-renders inputs/buttons/logs via injected `window.vault` (`actions()`, `invoke()`, `jobs()`, `job()`, `onEvent()`); custom HTML can call `vault` directly.
  - Destructive actions: mark `confirm=True`/`danger=True`; server requires `{confirmed: true}`.
- **Update data:** edit `data.json` (atomic write); live pages polling over HTTP update within 5s; keep embedded fallback in `index.html` in sync when stable.
- **Update UI/assets:** edit `index.html` and sibling files inside the panel folder; relative paths only.
- **Update actions:** edit `backend.py`; schema cache refreshes by mtime; update panel JS if action ids/inputs changed; test via UI or curl (`GET __api/actions`, `POST __api/<action>`, `GET __api/jobs`).
- **Remove:** delete panel folder (or project folder after confirmation); update project README index; validate.
- **Preview / run:** start the Python server with `python3 scripts/panels_server.py` (from vault root; default `http://127.0.0.1:8787/`), then open `http://127.0.0.1:8787/<Project>/<panel>/` (T3 preview target environment-port 8787 path `/<Project>/<panel>/` when available). The server serves `Panels/` with no-cache headers + injected SSE script; any file change in the panel folder auto-reloads open pages. Keep it running while editing. Inline static snapshot (fallback only): `html_preview` → `html_render` (no actions under `file://`).
- **Management dashboard:** root `/` (`http://127.0.0.1:8787/`) lists panels + project docs, has a search bar, opens panels in new tabs, renders project docs at `/__docs/<Project>/`, and can close/re-serve panels (persisted in `Panels/.server_state.json`; closed panels return 404 but files stay).

## Rules

- Panels are local-only/gitignored; do not commit them unless explicitly asked.
- No secrets/tokens in HTML, data, `backend.py`, inputs, or logs; self-contained by default; no external CDN unless requested.
- Keep all assets inside the panel folder; no machine-absolute paths.
- `backend.py` is trusted local code executed as the server user in a worker process. Actions run argv commands without shell; one action at a time per project (`409` if busy); whole-action timeout (default 600s) and command timeout (default 300s); confirmation enforced server-side for confirm/danger actions.
- Do not claim live updates work without the Python server; plain `file://` cannot fetch `data.json`/API or use SSE. The static T3 asset URL doesn't run the server.
- Long-running foreground processes are not daemonized; prefer start/stop commands (`docker compose up -d`, `docker compose stop`) or scripts.
- Run `python3 scripts/validate.py` after changes.
