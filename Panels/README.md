# Panels

Agent-created HTML UI panels for showing project progress, metrics, or status. Supports **multiple projects** and **multiple panels per project**; every panel is its own folder with its own HTML and supporting files.

## Layout

```text
Panels/
├── README.md                  # this contract/guide
├── _TEMPLATE/                 # starter panel (tracked)
│   ├── README.md
│   ├── index.html
│   └── data.json
└── <Project>/                 # one folder per project (local-only, gitignored)
    ├── README.md              # optional index of this project's panels
    └── <panel>/               # one folder per panel (lowercase kebab-case)
        ├── index.html         # required — self-contained HTML/CSS/JS
        ├── data.json          # optional — live data polled by index.html
        └── assets/            # optional — images/styles/scripts/fonts, relative paths
```

- `<Project>` should match the project folder name (e.g. `CameraRotate`).
- `<panel>` is a short lowercase kebab-case view name (e.g. `progress`, `roadmap`, `bugs`).
- Personal panels are **local-only/gitignored**; only `Panels/README.md` and `Panels/_TEMPLATE/**` are tracked.

## Contract

- Every panel folder must contain `index.html`; all extra files stay inside that panel folder and are referenced with relative paths.
- **Style:** the default panel style is the dashboard style (`Docs/styles/terminal-minimal-dark.md` — flat mono dark list style, no cards/shadows/gradients); use another `Docs/styles/<style-id>.md` if the user/project selects one. Start from `Panels/_TEMPLATE/` for the default.
- Keep panels self-contained by default (inline CSS/JS; no remote CDNs/dependencies unless the user requests them).
- **Reference example:** `Panels/_EXAMPLES/component-gallery/index.html` (+ `data.json`) is the tracked example of the default style and available component patterns (buttons, tags, stats, progress bars, segmented bar, tabs, forms, table/pagination, code/log, accordion/details, callouts, dialog, toast, key-value, timeline, live polling). Reuse/adapt snippets from there rather than inventing new component styles. `_EXAMPLES/` is not served as a panel.
- Never put secrets, tokens, credentials, or private keys in panels or data files.
- **Static + live data:** embed fallback data in `index.html`; optionally keep `data.json` beside it. Served by the vault's Python server (`scripts/panels_server.py`), files are served with no-cache headers and an injected SSE auto-refresh script: changing any file in the panel folder (`index.html`, `data.json`, assets) reloads open pages automatically — no manual refresh. The template also polls `./data.json` every 5 seconds when served over HTTP and updates the DOM in place. Under `file://`, fetch is blocked and the embedded fallback renders.
- Do not hand-edit the rendered DOM as the source of truth; edit `index.html` and `data.json`, then let the page render/poll.
- No vault wiring/validation config change is needed to add/remove a panel; `scripts/validate.py` checks `scripts/panels_server.py`, template files, and that existing panel folders have `index.html`.

## Create

### New project with panels

1. Create `Panels/<Project>/` and (optional) `Panels/<Project>/README.md` listing the project's panels.
2. Copy `Panels/_TEMPLATE/` to `Panels/<Project>/<panel>/`.
3. Customize `index.html` (title, layout, fallback data) and `data.json`.
4. Preview/verify (see below) and run `python3 scripts/validate.py`.

### New panel in an existing project

1. Pick a unique kebab-case `<panel>` name.
2. Copy `Panels/_TEMPLATE/` to `Panels/<Project>/<panel>/`.
3. Update the embedded fallback in `index.html` and `data.json`; link the new panel in `Panels/<Project>/README.md` if present.
4. Preview/verify; validate.

## Update

### Update live data

1. Edit `Panels/<Project>/<panel>/data.json` atomically (write temp + rename if another process may read it).
2. When served over HTTP, open pages pick it up within the 5s poll interval with no refresh.
3. Update the embedded fallback in `index.html` when data becomes stable/final (for static/file:// views).

### Update panel UI

1. Edit `Panels/<Project>/<panel>/index.html` (and sibling assets/styles/scripts).
2. Keep the expected `data.json` shape in sync with the renderer; keep fallback data valid.
3. Re-preview; validate.

### Add/change extra files

- Keep assets inside the panel folder (e.g. `assets/`) and reference them relatively; avoid machine-absolute paths.
- If a file becomes large, split CSS/JS into sibling files but still keep everything inside that panel folder.

## Preview / verify — Python panels server

Run the vault's Python server (stdlib only, no deps) from the vault root:

```sh
python3 scripts/panels_server.py                 # http://127.0.0.1:8787/
python3 scripts/panels_server.py --port 8787     # explicit port
```

Then open `http://127.0.0.1:8787/<Project>/<panel>/` (e.g. `http://127.0.0.1:8787/demo/hello/`).

- The server serves `Panels/` with no-cache headers and injects a small SSE script into HTML responses.
- Change any file inside the panel folder (`index.html`, `data.json`, assets) → open browser pages reload automatically (no manual refresh).
- **Management dashboard at `/`** (`http://127.0.0.1:8787/`):
  - **Project docs** section lists local profiles from `Docs/projects/` (single-file `Project.md` or folder `Project/README.md`); clicking opens the rendered docs viewer at `/__docs/<Project>/` (folder profiles get a file sidebar). Markdown headings/code/tables/links render; docs changes auto-reload the viewer/dashboard.
  - **Panels** section:
    - Lists all served panels; **Open ↗** opens a panel in a new browser tab.
    - **Search bar** filters project docs + panels by name (query persists across auto-refresh).
    - **Close serving** hides a panel and returns 404 for it (files stay in the vault; persisted in `Panels/.server_state.json`).
    - Closed panels appear in a separate section with **Serve again** to restore serving.
  - Dashboard auto-refreshes on panel/docs/state changes.
- Keep the server running while working on panels; stop with `Ctrl+C`.
- T3 preview can target the environment port (`kind: environment-port`, port `8787`, path `/<Project>/<panel>/`) when available; otherwise open the URL in a browser.
- The static T3 Code asset URL (`/api/assets/...`) is just a file view and does not run this Python server; prefer the Python server for panel work.
- Inline snapshot without live server (fallback data only): `html_preview` → `html_render`.

## Remove

### Remove a panel

1. Delete `Panels/<Project>/<panel>/` (ask before deleting if user-authored content is uncertain).
2. Remove its link from `Panels/<Project>/README.md` if present.
3. Run `python3 scripts/validate.py`.

### Remove a project's panels

1. Delete `Panels/<Project>/` after confirming with the user.
2. Check for references in project docs/profiles and update them.
3. Run `python3 scripts/validate.py`.

## Validation

- `python3 scripts/validate.py` checks `Panels/README.md`, template files, and that every existing panel folder has `index.html`.
- Panel files are local-only/ignored and not committed unless explicitly requested.
