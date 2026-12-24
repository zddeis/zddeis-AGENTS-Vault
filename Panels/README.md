# Panels

Agent-created HTML UI panels for showing project progress, metrics, or status — optionally with **interactive Python-backed actions** such as "migrate fresh", "seed database", or "start containers". Supports **multiple projects** and **multiple panels per project**; every panel is its own folder with its own HTML, data, and optional backend.

## Layout

```text
Panels/
├── README.md                  # this contract/guide
├── _TEMPLATE/                 # starter panel (tracked)
│   ├── README.md
│   ├── index.html
│   ├── data.json
│   └── backend.py             # interactive actions demo
├── _EXAMPLES/
│   └── component-gallery/     # tracked static component reference
└── <Project>/                 # one folder per project (local-only, gitignored)
    ├── README.md              # optional index of this project's panels
    └── <panel>/               # one folder per panel (lowercase kebab-case)
        ├── index.html         # required — self-contained HTML/CSS/JS
        ├── data.json          # optional — live data polled by index.html
        ├── backend.py         # optional — interactive actions/commands
        └── assets/            # optional — images/styles/scripts/fonts, relative paths
```

- `<Project>` should match the project folder name (e.g. `CameraRotate`).
- `<panel>` is a short lowercase kebab-case view name (e.g. `progress`, `roadmap`, `bugs`, `ops`).
- Personal panels are **local-only/gitignored**; only `Panels/README.md`, `Panels/_TEMPLATE/**`, and `Panels/_EXAMPLES/**` are tracked.

## Contract

- Every panel folder must contain `index.html`; all extra files stay inside that panel folder and are referenced with relative paths.
- **Style:** the default panel style is the dashboard style (`Docs/styles/terminal-minimal-dark.md` — flat mono dark list style, no cards/shadows/gradients); use another `Docs/styles/<style-id>.md` if the user/project selects one. Start from `Panels/_TEMPLATE/` for the default.
- Keep panels self-contained by default (inline CSS/JS; no remote CDNs/dependencies unless the user requests them).
- **Reference example:** `Panels/_EXAMPLES/component-gallery/index.html` (+ `data.json`) is the tracked component reference in the default style (buttons, tags, stats, progress bars, segmented bar, tabs, forms, table/pagination, code/log, accordion/details, callouts, dialog, toast, key-value, timeline, live polling). `Panels/_TEMPLATE/` shows the working interactive actions UI + `backend.py`. Reuse/adapt these snippets rather than inventing new component styles. `_EXAMPLES/` is not served as a panel.
- Never put secrets, tokens, credentials, or private keys in panels, data, backend files, or logs.
- **Static + live data:** embed fallback data in `index.html`; optionally keep `data.json` beside it. Served by the vault's Python server (`scripts/panels_server.py`), files are served with no-cache headers and an injected SSE auto-refresh script: changing any file in the panel folder (`index.html`, `data.json`, assets) reloads open pages automatically — no manual refresh. The template also polls `./data.json` every 5 seconds when served over HTTP and updates the DOM in place. Under `file://`, fetch is blocked and the embedded fallback renders.
- **Interactivity:** optional `backend.py` declares Python action functions; the server exposes a per-panel API and runs actions in a worker process with live logs over SSE. Panels without `backend.py` stay read-only.
- Do not hand-edit the rendered DOM as the source of truth; edit `index.html`, `data.json`, and `backend.py`, then let the page render/poll.
- No vault wiring/validation config change is needed to add/remove a panel; `scripts/validate.py` checks `scripts/panels_server.py`, `scripts/panel_worker.py`, `scripts/vault_panels.py`, template files, and that existing panel folders have `index.html` and syntactically valid Python files.

## Interactive actions (Python backend)

A panel with `Panels/<Project>/<panel>/backend.py` becomes a small local app: `index.html` is the UI, `backend.py` holds inputs, validation, and action logic in Python. No JSON manifest or expression DSL is needed.

### `backend.py` example

```python
from vault_panels import Context, Number, Select, Text, Toggle, action

# Default project root is ~/projects/<Project>. Override if needed:
# PROJECT_ROOT = "~/projects/MyApp"

@action("Build", description="Build the project and optionally install it")
def build(
    ctx: Context,
    install: Toggle("Install after build", default=False),
):
    ctx.run(["npm", "run", "build"])
    if install:
        ctx.run(["npm", "install"])

@action("Seed", confirm=True, danger=True)
def seed(
    ctx: Context,
    count: Number("Count", min=1, max=100, default=5),
    multiplier: Number("Multiplier", min=1, max=10, default=2),
    env: Select("Environment", ["local", "staging"], default="local"),
):
    for i in range(count * multiplier):
        ctx.run(["php", "artisan", "db:seed", "--env", env, "--batch", str(i + 1)])
```

- Do **not** use `from __future__ import annotations` in `backend.py`: the worker inspects real `Number(...)`/`Toggle(...)`/`Text(...)`/`Select(...)` annotation objects.
- Every action function takes `ctx: Context` (keyword `ctx`) plus any number of input parameters annotated with an input declaration. Parameter names become input IDs.
- `@action(label=None, *, id=None, description="", confirm=False, danger=False, timeout=600)`
  - `id` defaults to the function name; `label` defaults to a readable function name.
  - `confirm`/`danger` mark destructive actions; both the template UI and the server require explicit confirmation (`confirmed: true` on invoke).
  - `timeout` is the whole-action timeout in seconds (default 600; server kills the worker + children on timeout).
- Optional module constant `PROJECT_ROOT` overrides the default project root `~/projects/<Project>`. It must be an absolute or `~` path.

### Input types

| Declaration | JSON type | Notes |
| --- | --- | --- |
| `Number("Label", min=1, max=100, step=1, default=5)` | number | Rejects booleans/NaN/inf; enforces `min`/`max`/`step`; default defaults to `min` or `0`. |
| `Toggle("Label", default=False)` | boolean | True/false. |
| `Text("Label", default="", placeholder="", max_length=500)` | string | Enforces `max_length`. |
| `Select("Label", ["a", "b"], default="a")` | string | Rejects values not in `options`; default defaults to first option. |

Server and worker both validate inputs; unknown input IDs are rejected. Missing inputs get their declared default.

### `Context` and `ctx.run`

- `ctx.project`, `ctx.project_root`, `ctx.panel_dir`, `ctx.action` — paths/names for the action.
- `ctx.log(message)` — append a line to the action log streamed to the panel.
- `ctx.run(argv, *, cwd=None, timeout=None, check=True, env=None) -> int`
  - `argv` must be a non-empty list/tuple of strings. **No shell** (`shell=False`); for shell syntax invoke a shell explicitly as argv (e.g. `["bash", "-lc", "..."]`) only in trusted backend code.
  - `cwd` defaults to the project root and must stay inside it; relative `cwd` resolves inside the project root.
  - `timeout` defaults to `min(300, action timeout)`; on timeout the command's process tree is killed and `CommandTimeout` is raised.
  - `check=True` raises `CommandFailed` (with `.exit_code`/`.argv`) on non-zero exit; set `check=False` to ignore exit codes.
  - `env` is merged over the inherited environment for that command.
  - stdout/stderr are streamed line by line to the panel (`log` events with `stream: "stdout"|"stderr"`), plus `command_start` / `command_end` events with exit code and duration.
- Exceptions: `CommandFailed` → result status `failed`; `CommandTimeout`/other errors → result status `failed`/`error` (with `error` message and limited traceback in the job snapshot).

### Frontend (`window.vault`)

The server injects a small client into every served HTML page. Panel JS can use:

```js
const schema = await vault.actions();          // {ok, project, panel, backend_exists, project_root, actions, error}
const res = await vault.invoke("seed", { count: 20, multiplier: 2 }, { confirmed: true });
// -> {ok: true, job_id: "...", action: "seed", status: "running"} (HTTP 202)
const jobs = await vault.jobs();               // recent jobs for this panel (newest first)
const job = await vault.job(res.job_id);       // full snapshot incl. events[]
const unsubscribe = vault.onEvent(function (msg) {
  // msg = {type: "panel_event", project, panel, job_id, event: {type, ...}}
});
```

- `vault.onEvent` receives live action events from SSE (`/__panels_events`); `window` also receives a `vault:event` `CustomEvent` with `detail` equal to the same message.
- Event types: `started`, `command_start` (`argv`, `cwd`), `log` (`stream`, `line`), `command_end` (`exit_code`, `duration`, `timed_out`), `result` (`status`, `exit_code`, `error`, `result`, `duration`).
- The template's Actions section auto-renders controls/buttons from `vault.actions()` (`initActions()`), asks `window.confirm` for confirm/danger actions, invokes actions, disables buttons while running, and streams logs/status. Copy it or build custom UI with `window.vault`.
- Actions UI is hidden automatically when there is no `backend.py`, when opened via `file://`, or when the API is unavailable.

### HTTP API

Per-panel API lives under `/<Project>/<panel>/__api/` (same origin; injected client uses it):

| Method / path | Purpose |
| --- | --- |
| `GET /<Project>/<panel>/__api/actions` | Action schema: ids, labels, descriptions, confirm/danger/timeout, input definitions, `project_root`, `error` if backend import fails. Does not execute anything. |
| `POST /<Project>/<panel>/__api/<action>` | Body `{"inputs": {...}, "confirmed": true}`. Validates inputs, starts a worker job, returns `202 {ok, job_id, action, status: "running"}`. |
| `GET /<Project>/<panel>/__api/jobs` | Recent job summaries for that panel (in memory, newest first, max 20). |
| `GET /<Project>/<panel>/__api/jobs/<job_id>` | Full snapshot: status, timestamps, exit code, error, result, events[]. |

- Request requirements: `Content-Type: application/json`, body ≤ 64 KB, same-origin `Origin` when present (missing `Origin` allowed for local tools/curl); cross-origin requests are rejected.
- Errors return JSON `{ok: false, error}`: `400` invalid inputs/confirmation required, `403` cross-origin, `404` unknown panel/action/job or no backend, `409` another action already running for that project, `415` wrong content type, `500` backend import/worker error.
- Confirm/danger actions require `"confirmed": true` in the body (server enforces; template sets it after the confirm dialog).
- `backend.py` is never served statically (`.py` paths under `Panels/` return 404).
- Jobs are in-memory only (not persisted across server restarts); open panel pages get live events via SSE.

### Execution flow

1. Panel page loads; injected `window.vault` + SSE client start.
2. `vault.actions()` → server runs `scripts/panel_worker.py schema <panel_dir>` in a subprocess (cached by `backend.py` mtime/size) and returns action/input metadata.
3. User clicks a button → JS validates nothing itself, sends `vault.invoke(action, inputs, {confirmed})`.
4. Server checks origin/content-type/size, looks up the action, validates inputs with `vault_panels.resolve_inputs`, enforces confirmation, and takes the per-project run lock (`409` if an action is already running for that project).
5. Server creates a job, spawns `panel_worker.py run <panel_dir> <action>` in a background thread, returns `202` with `job_id` immediately.
6. Worker loads `backend.py`, calls the action with `Context` + validated inputs; `ctx.run` executes argv commands with `cwd` inside project root, streaming NDJSON events to stdout. Worker stdout carries protocol events; backend `print()` goes to stderr.
7. Server parses worker stdout, stores events in the job (capped at 2000 events; lines truncated to 4000 chars), and broadcasts each as an SSE `panel_event`; stderr lines are also logged.
8. Browser updates status/log live via `vault.onEvent`; `result` event re-enables buttons. File watcher reloads pages only when files inside `Panels/` change (project commands outside `Panels/` do not trigger reloads).
9. Job finishes; server records status/exit code/error/result and releases the project lock. Timeouts terminate the worker and its child processes.

### Safety and limits

- **Trusted local code:** `backend.py` runs as your OS user with server permissions — it can run any argv/path you write. It is not a sandbox. Only run panels/backends you trust; keep them local-only.
- Server defaults to `127.0.0.1`; do not expose it publicly without auth/TLS (not built in). Only same-origin JSON POSTs are accepted.
- Commands run as argv with `shell=False`; `ctx.run` confines `cwd` to `PROJECT_ROOT`. Do not embed secrets in backend code, inputs, or logs; don't print tokens/env secrets from commands (logs are streamed/stored in memory).
- Confirmation dialogs reduce accidents but destructive commands are still destructive — review commands before clicking; prefer safe flags and backups.
- One running action per project; overlapping requests return `409`. Jobs have a whole-action timeout (`@action(timeout=...)`, default 600s) and per-command timeout (default 300s).
- Long-running foreground servers/processes are not managed as daemons: `ctx.run` waits for exit and streams output. Prefer start/stop style commands (`docker compose up -d`, `docker compose stop`) or start/stop scripts; there is no built-in PID/restart manager yet.
- Everything is local to the machine running `panels_server.py` and where the project root exists; other computers need the same server/shared vault and project path. Panel action results do not sync via git.
- Backend files are discovered dynamically; editing `backend.py` updates schema on the next request (mtime cache). Running workers keep the code they loaded. Do not use `from __future__ import annotations` in `backend.py`.

## Create

### New project with panels

1. Create `Panels/<Project>/` and (optional) `Panels/<Project>/README.md` listing the project's panels.
2. Copy `Panels/_TEMPLATE/` to `Panels/<Project>/<panel>/`.
3. Customize `index.html` (title, layout, fallback data), `data.json`, and `backend.py` (or delete `backend.py` for a read-only panel).
4. Preview/verify (see below) and run `python3 scripts/validate.py`.

### New panel in an existing project

1. Pick a unique kebab-case `<panel>` name.
2. Copy `Panels/_TEMPLATE/` to `Panels/<Project>/<panel>/`.
3. Update the embedded fallback in `index.html` and `data.json`; edit `backend.py` for actions; link the new panel in `Panels/<Project>/README.md` if present.
4. Preview/verify; validate.

### New interactive action

1. Add or edit a function in `backend.py` with `@action(...)`, a `ctx: Context` parameter, and input annotations (`Number`/`Toggle`/`Text`/`Select`).
2. Use `ctx.run([...])` for argv commands (no shell) and `ctx.log(...)` for progress.
3. Reload the panel page; buttons/controls are generated from the schema automatically (or call `window.vault` from custom JS). Validate.

## Update

### Update live data

1. Edit `Panels/<Project>/<panel>/data.json` atomically (write temp + rename if another process may read it).
2. When served over HTTP, open pages pick it up within the 5s poll interval with no refresh.
3. Update the embedded fallback in `index.html` when data becomes stable/final (for static/file:// views).

### Update panel UI/assets

1. Edit `Panels/<Project>/<panel>/index.html` (and sibling assets/styles/scripts).
2. Keep the expected `data.json` shape in sync with the renderer; keep fallback data valid.
3. Re-preview; validate.

### Update actions/backend

1. Edit `Panels/<Project>/<panel>/backend.py`; action list/inputs are re-read on the next API request (cache is invalidated by file mtime/size).
2. Changing inputs/action ids can break existing panel JS; update `index.html` if it calls `vault.invoke` with particular ids/inputs.
3. Test via UI and/or curl; validate.

### Add/change extra files

- Keep assets inside the panel folder (e.g. `assets/`) and reference them relatively; avoid machine-absolute paths.
- If a file becomes large, split CSS/JS into sibling files but still keep everything inside that panel folder.
- Extra Python modules imported by `backend.py` may live in the panel folder (the folder is added to the worker's import path); keep them inside the panel folder.

## Preview / verify — Python panels server

Run the vault's Python server (stdlib only, no deps) from the vault root:

```sh
python3 scripts/panels_server.py                 # http://127.0.0.1:8787/
python3 scripts/panels_server.py --host 127.0.0.1 --port 8787
```

Then open `http://127.0.0.1:8787/<Project>/<panel>/` (e.g. `http://127.0.0.1:8787/demo/hello/`).

- The server serves `Panels/` with no-cache headers and injects the reload/SSE + `window.vault` client script.
- Change any file inside the panel folder (`index.html`, `data.json`, assets, `backend.py`) → open browser pages reload automatically (no manual refresh).
- **Management dashboard at `/`** (`http://127.0.0.1:8787/`):
  - **Project docs** section lists local profiles from `Docs/projects/` (single-file `Project.md` or folder `Project/README.md`); clicking the project name opens the rendered docs viewer at `/__docs/<Project>/` in the same tab, while the arrow icon opens it in a new tab (folder profiles get a file sidebar). Markdown headings/code/tables/links render; docs changes auto-reload the viewer/dashboard.
  - **Panels** section:
    - Lists all served panels; clicking the panel name opens it in the same tab; the **Open ↗** icon opens it in a new browser tab.
    - **Search bar** filters project docs + panels by name (query persists across auto-refresh).
    - **Close serving** hides a panel and returns 404 for it (files stay in the vault; persisted in `Panels/.server_state.json`).
    - Closed panels appear in a separate section with **Serve again** to restore serving.
  - Dashboard auto-refreshes on panel/docs/state changes.
- Keep the server running while working on panels; stop with `Ctrl+C`.
- T3 preview can target the environment port (`kind: environment-port`, port `8787`, path `/<Project>/<panel>/`) when available; otherwise open the URL in a browser.
- The static T3 Code asset URL (`/api/assets/...`) is just a file view and does not run this Python server; prefer the Python server for panel work and actions.
- Inline snapshot without live server (fallback data only): `html_preview` → `html_render`; interactive actions require HTTP + the panel server.

### Verify interactive actions with curl

```sh
# schema (buttons, input definitions)
curl -s http://127.0.0.1:8787/MyApp/ops/__api/actions | python3 -m json.tool

# invoke a normal action
curl -s -X POST http://127.0.0.1:8787/MyApp/ops/__api/build \
  -H 'Content-Type: application/json' \
  -d '{"inputs":{"install":true}}'

# invoke a confirm/danger action
curl -s -X POST http://127.0.0.1:8787/MyApp/ops/__api/seed \
  -H 'Content-Type: application/json' \
  -d '{"inputs":{"count":2,"multiplier":3},"confirmed":true}'

# inspect job status/events
curl -s http://127.0.0.1:8787/MyApp/ops/__api/jobs | python3 -m json.tool
curl -s http://127.0.0.1:8787/MyApp/ops/__api/jobs/<job_id> | python3 -m json.tool
```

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

- `python3 scripts/validate.py` checks `scripts/panels_server.py`, `scripts/panel_worker.py`, `scripts/vault_panels.py`, `Panels/README.md`, template files (`index.html`, `data.json`, `backend.py`), and that every existing panel folder has `index.html` and compilable `backend.py` files (when present).
- Panel files are local-only/ignored and not committed unless explicitly requested.
