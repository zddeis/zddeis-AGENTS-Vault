---
name: VaultBoard
description: Operate the VaultBoard whiteboard workspace from an agent (read boards, apply transactional node/board commands, manage panels and dockable/floating workspace widgets, upload image assets, read vault docs, observe live board updates) through its CLI, HTTP/WebSocket API, or stdio MCP server. Use when a task mentions VaultBoard, its boards/canvas/widgets, or wiring its agent interface.
---

# VaultBoard

Project root: `~/projects/vault-board`

VaultBoard is a local-first, agent-native whiteboard workspace with a from-scratch React+TS+SVG canvas engine, dockable/floating workspace widgets (docs/panel/media), on-canvas embeds, SQLite-backed board state, and a shared command API plus panel/widget APIs used by both the UI and agents. G18 replaced the workspace sidebar UI and top-bar `vault docs` button with workspace widgets and a Lucide icon pass. The vault stores documentation only; the project repo owns the implementation.

## Read first

- Repo `README.md` — run commands, configuration, command API, agent quick reference.
- Repo `AGENTS.md` — project rules, conventions, gotchas.
- Repo `docs/widgets.md` (G18 workspace widgets) and `docs/panels-and-embeds.md`.
- Vault profile `~/projects/zddeis-AGENTS-Vault/Docs/projects/vault-board/README.md` — status, doc map, quick facts; follow links to `architecture/agent-interface.md`, `architecture/backend.md`, `architecture/frontend.md`, `workflows.md`, `reference/config.md`, `reference/data-model.md`, `decisions/0010-g17-parity-assets-and-live-collab.md`, `decisions/0011-workspace-widgets.md`, `runbooks/upgrade.md`.
- Repo `agent/README.md` — full CLI/MCP transport contract, schemas, examples.
- Vault MCP recipe `~/projects/zddeis-AGENTS-Vault/MCPs/vaultboard/SETUP.md` and tool guide `~/projects/zddeis-AGENTS-Vault/Docs/tools/vaultboard/README.md`.

## When to use

- Reading or modifying VaultBoard boards or nodes from a session.
- Creating/updating/deleting markdown panels and workspace widgets (docs browser/viewer, panel widget, media widget) for the user's workspace.
- Wiring or debugging the VaultBoard CLI/MCP agent interface.
- Reading vault markdown through VaultBoard's docs endpoint/widget.

## Prerequisites

- VaultBoard server running at `http://127.0.0.1:8788`:
  - local: `./scripts/run.sh` (first time: `./scripts/setup.sh`)
  - Docker: `docker compose up -d --build`
- Agent script: `agent/vaultboard_agent.py` (zero third-party deps, Python 3.11+; `.venv/bin/python` works).
- Configuration: base URL `--url` or `VAULTBOARD_URL` (default `http://127.0.0.1:8788`); timeout `--timeout` or `VAULTBOARD_TIMEOUT` (default 10s). CLI flags win and may appear before or after the subcommand. Client connects directly (ignores HTTP proxy env).
- Localhost-only by default; no authentication or secrets (live WebSocket and asset endpoints are also unauthenticated).

## Agent surface

Commands run from `~/projects/vault-board` (`PY=.venv/bin/python`, `AGENT=agent/vaultboard_agent.py`):

```sh
$PY $AGENT --help
$PY $AGENT health                          # GET /api/health
$PY $AGENT boards                          # GET /api/boards
$PY $AGENT board <board_id>                # GET /api/boards/<id> (board, nodes, edges, sidebar)
$PY $AGENT docs                            # GET /api/vault/docs (markdown under Docs/)
$PY $AGENT read-doc Docs/README.md         # GET /api/vault/docs/<path>
$PY $AGENT apply --board <id> --ops-file ops.json   # POST /api/commands (- = stdin)
$PY $AGENT undo --board <id>                # POST /api/boards/<id>/undo
$PY $AGENT redo --board <id>                # POST /api/boards/<id>/redo
$PY $AGENT export --board <id> --out board.json  # GET /api/boards/<id>/export
$PY $AGENT import board.json                # POST /api/boards/import
$PY $AGENT list-panels                      # GET /api/panels
$PY $AGENT get-panel <panel_id>             # GET /api/panels/<id>
$PY $AGENT create-panel --title "Sprint notes" --content "# Sprint notes" [--description "..."] [--id sprint-notes]
$PY $AGENT update-panel <panel_id> --title "..." --content "..." [--description "..."]
$PY $AGENT delete-panel <panel_id>          # DELETE /api/panels/<id>
$PY $AGENT list-widgets                     # GET /api/widgets
$PY $AGENT get-widget <widget_id>           # GET /api/widgets/<id>
$PY $AGENT create-widget --kind docs --title "Docs" --placement '{"mode":"docked","dock":"right"}'
$PY $AGENT create-widget --kind panel --title "Sprint notes" --content "# Sprint notes"   # creates panel first
$PY $AGENT create-widget --kind panel --panel-id sprint-notes --title "Sprint notes"
$PY $AGENT create-widget --kind media --title "Map" --media-url https://example.com/map.png --media-type image
$PY $AGENT update-widget <widget_id> [--title ...] [--panel-id ...] [--doc-path ...] [--media-url ...] [--media-type image|video] [--placement '{...}']
$PY $AGENT delete-widget <widget_id>        # DELETE /api/widgets/<id>
$PY $AGENT mcp                             # stdio MCP server (JSON-RPC 2.0, 20 tools)
```

- Non-MCP subcommands print JSON to stdout, exit 0; errors print `error: ...` to stderr and exit 1; usage errors exit 2. Subcommands are kebab-case; snake_case aliases (`list_widgets`, `create_widget`, …) are accepted. `--placement` takes a JSON object string; `--placement-file <file-or-->` reads it from a file/stdin; `--content-file <file-or-->` reads markdown content.
- `apply` accepts a JSON array of ops or `{"ops": [...]}`; `--actor` is `agent` (default) or `user`.
- Stdio MCP tools (same HTTP API; 20 total): original 10 — `vaultboard_health`, `list_boards`, `get_board`, `apply_commands`, `undo_board`, `redo_board`, `export_board`, `import_board`, `list_vault_docs`, `read_vault_doc`; panel CRUD — `list_panels`, `get_panel`, `create_panel`, `update_panel`, `delete_panel`; widget CRUD — `list_widgets`, `get_widget`, `create_widget`, `update_widget`, `delete_widget`. Tools only (no resources/prompts); stdout protocol-only; tool failures return `isError: true` JSON results.
- `create_widget` convenience: for `kind: "panel"`, pass either an existing `panel_id` or `title` + `content` (optional `description`); with content and no `panel_id`, the agent calls `POST /api/panels` first (using the widget `id` as the panel id if supplied), then creates the widget and returns the widget response with an added `panel` field. `update_widget` accepts `widget_id` plus optional `title`, `panel_id`, `doc_path`, `media_url`, `media_type`, `placement` (PATCH).
- Live MCP wiring is configured project-scoped in the T3 registry for the `vault-board` project (see `MCPs/vaultboard/SETUP.md`); OpenCode global config is unchanged. The server now exposes 20 MCP tools (G17 live verification was with 10 tools) — call `tools/list`/`vaultboard_health` in a new session before claiming live availability. The server must be running at `http://127.0.0.1:8788`; the CLI works against any running server without MCP wiring.

## Command API

All mutations go through `POST /api/commands` (never edit SQLite directly):

```json
{"actor": "agent", "board_id": "<board_id>", "ops": [{"type": "node.create", "node": {"type": "note", "x": 100, "y": 100, "width": 260, "height": 180, "payload": {"text": "Hello"}}}]}
```

Supported ops: `node.create`, `node.update`, `node.upsert`, `node.delete`, `board.update`, `sidebar.add`, `sidebar.update`, `sidebar.delete`.

- Batches are transactional: any error rolls back the whole batch. Limit: 1–200 ops per batch.
- Batches containing `sidebar.*` ops require a top-level `board_id`. `node.create`, `node.upsert`, and `board.update` also require a board id (top-level or per-op). Unknown op types are rejected.
- Node fields: `id` (optional on create/upsert), `type` (required, e.g. `note`, `shape.rectangle`, `embed.docs`), `x`, `y`, `width`, `height` (non-negative), `z` (int), `style` and `payload` (JSON objects), `source_ref` (string or null). Whiteboard shapes use `shape.rectangle`/`shape.ellipse`/`shape.diamond`/`shape.line`/`shape.arrow`/`shape.freehand`/`shape.text`/`shape.image`/`shape.frame` with geometry in fields, `style` `{stroke, fill, strokeWidth, fontSize, opacity, rotation?, fontFamily?, textAlign?, lineHeight?}`, and `payload` `{version: 1, ...}` (optional `points` for line/arrow/freehand, text layout for text, `groupIds`, `locked`, `link`, `frameId`/`frameName`, `containerId`, `autoResize`, `flipX`/`flipY`, `affine {a,b,c,d}` for non-uniform world scaling of rotated shapes from multi-selection resize, image `asset_id`/`src` canonicalized to `/api/assets/<id>`/`naturalWidth`/`naturalHeight`/`crop`, `boundText`, `startBinding`/`endBinding`); the frontend syncs via debounced `node.upsert`/`node.delete`. Legacy `excalidraw.*` nodes from older boards are converted to `shape.*` on load for basic kinds; unknown legacy kinds remain untouched/unrendered. Scene sync never deletes/overwrites `embed.*` or other non-scene nodes. Browser-local canvas state (per-board undo/redo history + snap/grid modes in `localStorage` keys `vaultboard:board-session:<boardId>` + `:current` up to 25 entries each, pending-op journal `vaultboard:pending-journal:<boardId>`, library `vaultboard:library` max 100, OS/cross-tab clipboard `vaultboard:clipboard` + `BroadcastChannel` `vaultboard-clipboard`, selection) is not stored in nodes or API state; live presence is ephemeral in-memory server state.
- `board.update` accepts `name` and/or `viewport` (object). Legacy `sidebar.add` accepts `label`, `kind`, optional `id`, `position`, and `config` object; the workspace sidebar UI is removed (G18) so sidebar items are stored/snapshot-compatible but no longer rendered — use workspace widgets instead.
- Mutating `/api` requests reject cross-origin `Origin` values (must match `Host`/scheme when present) and bodies over 1 MiB (413), except `POST /api/assets` which has a dedicated 10 MiB cap. Missing `Origin` is allowed for local tools/curl.

Additional HTTP endpoints (some exposed via CLI/MCP; use curl or extend the agent deliberately for the rest):

- `POST /api/boards` — create a board; `PATCH /api/boards/<id>` — update name/viewport.
- `POST /api/boards/<id>/undo` and `/redo` — CLI `undo`/`redo` and MCP `undo_board`/`redo_board`; repeatable per-board history; a new batch clears redo; sidebar-changing batches use isolated sidebar deltas and clear redo stacks across boards.
- `GET /api/boards/<id>/export` — CLI `export` / MCP `export_board`; `POST /api/boards/import` — CLI `import` / MCP `import_board`; imports as a new independent board, remaps colliding node/edge/sidebar IDs, never overwrites existing sidebar items.
- `GET /api/search?q=...&scope=all|nodes|docs&board_id=...&limit=...` — FTS5 search across nodes/notes, board names, and live vault docs (index synced on mutations/undo/import; docs refreshed by mtime/size). Embeddings/vector cache deferred.
- `GET/POST /api/panels`, `GET/PUT/DELETE /api/panels/{id}` — markdown panel definitions stored under `<DATA_DIR>/plugins/panels/<id>.json` (safe kebab IDs, title/content limits, atomic writes). Wrapped by CLI/MCP tools `list-panels`/`get-panel`/`create-panel`/`update-panel`/`delete-panel` (MCP `list_panels`/etc.).
- `GET/POST /api/widgets`, `GET/PUT/PATCH/DELETE /api/widgets/{id}` — workspace widgets (`kind` `panel`|`docs`|`media`; fields `id`, `title`, `panel_id`, `doc_path`, `media_url`, `media_type`, `placement {mode: docked|floating, dock: left|right|bottom, order, x, y, width, height, z}`) stored under `<DATA_DIR>/plugins/widgets/<id>.json` (atomic writes, kebab-case IDs/reserved-name rejection, symlink/path checks, strict placement bounds, panel existence + canonical `Docs/...md` + safe `http(s)`/relative `/...` media URL validation). List sorted `(dock, order, created_at, id)`; CRUD wraps `{ok, widget}`/`{ok, id}`; errors 400 invalid id/path/fields/placement/doc_path/media_url/kind change, 404 widget/panel missing, 409 exists, unknown sub-paths `400 invalid widget id`. Wrapped by CLI/MCP widget tools (`list-widgets`/`get-widget`/`create-widget`/`update-widget`/`delete-widget` → MCP `list_widgets`/etc.; `create_widget` can create a panel from content inline). UI polls `/api/widgets` every 1500 ms + focus, and dropping a widget on the canvas creates `embed.panel`/`embed.docs`/`embed.media` (deletes widget only after embed creation; docs widget needs selected doc; invalid media/panel blocked). See repo `docs/widgets.md`.
- `POST /api/assets` — raw binary raster upload with bare `Content-Type` `image/png`, `image/jpeg`, `image/webp`, or `image/gif`, max 10 MiB (dedicated request guard limit; same-origin guard still applies; save offloaded to threadpool). Returns `{ok, asset:{id,url:'/api/assets/<id>',content_type,size,created_at}}`; IDs are `asset_<12 hex>`; magic bytes/content type/size validated (`400`/`413`/`415`); stored atomically under `<DATA_DIR>/assets/<asset_id>.<ext>`; not in SQLite/snapshots. `GET /api/assets/<id>` returns raw bytes with `X-Content-Type-Options: nosniff`, `Content-Length`, immutable private cache headers; missing well-formed ids return `404 asset not found: <id>`, malformed/traversal/extra paths generic `404 asset not found`, and symlinked storage root/boundary returns `400 invalid asset storage path`; symlinked asset files are never served (`404`); no listing endpoint. Use curl then reference the URL/asset id in a `shape.image` node. No asset CLI/MCP tools yet.
- `WS /api/boards/{board_id}/live?client_id=...` — process-local in-memory live room (no auth; localhost-only). Handshake validates Origin/Host like the HTTP guard: same-origin or missing `Origin` (local tools) allowed; cross-origin rejected with close `4403`/handshake HTTP 403. After accept, unknown/invalid boards close `4404` without joining a room. New client gets `welcome {board_id, client_id, peers:[{client_id,pointer,selection}]}`; others get `peer_joined`/`peer_left {client_id}`. Clients send `presence {pointer:{x,y}|null, selection?:[ids]}` (finite coords, ≤256 selection IDs ×160 chars, invalid ignored) and `ping` (→`pong`); server broadcasts `presence` only to other peers. Inbound text frames cap at 64 KiB; each peer queue caps at 128 messages and drops oldest when full; blocking DB/disk IO is offloaded via `run_in_threadpool`. Server emits `board_changed {board_id, reason:'commands'|'undo'|'redo'|'board_update'|'import'}` (commands notify every changed board; import broadcasts new board id to all rooms). Presence/rooms are never persisted; no CRDT/OT or CLI/MCP wrapper.

Implemented UI features: G17 custom clean-SVG whiteboard engine (Excalidraw 0.18.1 parity, ADR 0010): toolbar/shortcuts select `V`/hand `H`/rectangle `R`/ellipse `O`/diamond `D`/line `L`/arrow `A`/freehand `P`/text `T`/image `9`/frame `F`/eraser `E` plus `1`–`8`; wheel/trackpad/touch pan + Ctrl/Cmd+wheel/pinch zoom; selection/marquee + Ctrl/Cmd+click drill-down with groups, multi-selection resize handles (incl. `payload.affine` world scaling for rotated shapes; negative-scale rotation/flip rules), line/arrow/freehand endpoint/linear point editor (menu toggle or double-click freehand; transform-preserving world↔local, Alt mirror, Alt+Shift 15°, Alt-click point delete), rotation handle (Shift 15°), rich text + container-bound text (font family/size/align/line-height/wrap/auto-resize, container height auto-fits wrap + 20 px padding on edit/bind/font/width/scale, bind/unbind/wrap, aligned SVG export), transform-aware arrow `startBinding`/`endBinding` auto-follow (Ctrl/Cmd suppresses binding, endpoint drag unbinds, stale bindings reconciled), freehand Alt/Shift constraints, equal-gap snapping on move/resize/draw (Shift axis lock after snap, rotated reference points, frame children excluded, gap-center 2× delta/edge rules, transformed single-shape gap resize skip), world-space transformed eraser splitting/trimming preserving frame/group/flip/affine/link metadata, style toolbar, inline text editing, per-board persisted undo/redo + snap/grid modes, OS clipboard via `navigator.clipboard` + `BroadcastChannel`/`localStorage` cross-tab sync (hydrates `vaultboard:clipboard` on init/reload even without OS clipboard), `pagehide` keepalive + `localStorage` pending-op journal, focusable canvas (`tabIndex=-1`, focused on canvas pointerdown), help overlay (`?` toggle/Escape/focus restore), fit shortcuts (`Shift+1` fit all ≤100%, `Shift+2` fit selection in viewport (≤100%), `Shift+3` fit selection may zoom in (up to 30×)), groups (`Ctrl/Cmd+G` group / `Ctrl/Cmd+Shift+G` ungroup), locks (`Ctrl/Cmd+Shift+L`), links (`Ctrl/Cmd+K`; element links `#board=<encodedBoardId>&element=<encodedElementId>`, legacy `#element` on active board, startup/hashchange board switch/focus, Ctrl/Cmd+click opens only selected shape, raw/percent-encoded backslashes rejected), library (browser-local `localStorage` max 100), frames (`frames.ts` auto-assign unlocked non-frame shapes to innermost containing frame by world-AABB center/reparent on edits, frames never adopt frames, frame move moves children, single-frame resize scales children + refreshes bound arrows, frame styling `#525252`/none/`#8a8a8a`), image crop editor (natural-dimension mapping, uncropped natural viewBox while editing, rotation/flip/affine overlay, `Reset crop` context/toolbar controls, double-click/Enter toggle, Escape exit, image `src` canonicalized to `/api/assets/<id>`, upload/paste guards), z-order, flips, copy/paste styles, clean SVG/PNG/text export, full custom terminal-minimal-dark predicate-driven right-click context menu (canvas + element; dynamic lock label `Lock element`/`Unlock element` single or `Lock all`/`Unlock all` multi/frame; viewport clamp/max-height scroll; focus/keyboard nav; closes on Escape/outside click/scroll/blur and closes before dispatching action; action set matches Excalidraw but layout/labels/keyboard are VaultBoard's own), view mode cancels any active interaction/drafts/marquee/guides and clears crop/linear state, hyperlink dialog focus fallback, live collaboration client (peer cursors/selections, reconnect with backoff, `board_changed` reconciliation with SaveQueue, own-save echo classification via `classifyRemoteRefresh` avoids committing active inline edits/resetting history while genuine remote diffs/pending edits commit/drain/refetch/adopt), on-canvas `embed.docs`/`embed.media`/`embed.panel` DOM overlays via **Add embed** icon menu (drag header to move, remove; protected from scene sync), safe markdown rendering, terminal-minimal-dark UI, upgrade script `scripts/upgrade.sh`. G18 adds dockable/floating workspace widgets replacing the sidebar UI/top-bar `vault docs` button: **Widgets** icon menu (Docs browser, Media form, Markdown form creating panel+widget, Open panel with list/refresh, Workspace widgets list); left/right/bottom docks with tabs (close/float/drop actions) and floating windows (header drag, resize min 240×160/max 4000×4000, focus z-order, dock left/right/bottom/drop/close); tab drag/drop overlay zones (`left`/`right`/`bottom`/`canvas`); drop-to-whiteboard creates `embed.*` at pointer scene point (default sizes panel 360×300/docs 420×320/media 360×260) and deletes widget only after embed success; docs widget browser/viewer (`all docs` back, filter, refresh), panel widget with ~3 s polling/refresh, media widget; UI polls `/api/widgets` every 1500 ms + focus with optimistic placement PATCH + revision rollback; Lucide icons (`lucide-react@0.468.0`) in topbar (`LayoutGrid` brand, `ChevronDown`, `Plus` New board, `LoaderCircle`/`Check`/`TriangleAlert` save, `SquarePlus` Add embed, `PanelsTopLeft` Widgets), whiteboard toolbar/context menu/help/embeds/widgets with preserved aria labels/title; legacy `/api/sidebar`/`sidebar.*`/snapshot sidebar data remain backend-compatible but unrendered; widgets are markdown/docs/media only (no executable/HTML/iframe/widget runtime). Repo `docs/widgets.md`, `docs/panels-and-embeds.md`, `docs/whiteboard-interactions.md`, `docs/context-menu.md`, `docs/collaboration.md` document behavior and residual limits.

Not yet implemented / honest residuals (unchanged): clean SVG only/no rough style; live collab is localhost-only/no-auth process-local in-memory single-worker relay (no CRDT/OT, no persistence, no hosted multi-user; concurrent edits can last-write-win on reconciliation); assets raster-only ≤10 MiB, not in snapshots, no listing/deletion/GC; board/asset delete/list APIs absent; browser-local history/modes/journal/library/clipboard are not server-synced (OS clipboard depends on permissions/secure context); text formatting is paragraph-level only (no per-character bold/italic/underline; deterministic metric layout); page teardown journaling is best-effort; context menu matches Excalidraw 0.18.1 action coverage/predicates but layout/labels/keyboard are VaultBoard's own (not pixel-identical); zen/view/stats/help are transient UI state. Also not yet: executable/HTML plugin backends, embeddings, SVG/HTML asset uploads (raster only by design), rough/sketchy rendering (never: clean SVG only), GitHub public release/push automation (local artifacts prepared only; no commit/push/tag — CI/release workflow YAML exists locally targeting `ghcr.io/zddeis/vault-board:<version>`). G18 residuals: workspace widgets are markdown/docs/media only (no executable/HTML/iframe/custom widgets); no full widget editor UI beyond the create menu/docs selection; widget polling (~1.5 s) and placement updates are last-write-wins; dropped embeds have no resize handle and fetch on mount; a docs browser widget without a selected doc cannot be dropped; legacy sidebar items are unrendered (backend APIs/snapshots remain); browser-local canvas storage keys are unchanged. Live MCP wiring is configured project-scoped in T3 for `vault-board`; server now exposes 20 tools (G17 verified 10 live) — re-verify live in a new session; OpenCode global is unchanged.

## Workflow

1. `health` — confirm server is running and check version/schema.
2. `boards` then `board <board_id>` — read current state before mutating; note existing node IDs and any panel/widget references (panels/widgets are workspace-global via `/api/panels` and `/api/widgets`, not board nodes).
3. For board edits, write a small `ops.json` (or pipe via `--ops-file -`) and `apply --board <id>`. Prefer `node.upsert` for existing nodes touched by the UI; batch related changes atomically.
4. Verify with `board <board_id>` (or `get_board` via MCP) and check the JSON results/IDs.
5. For panels/widgets use CLI/MCP `list-panels`/`create-panel`/`update-panel`/`delete-panel` and `list-widgets`/`create-widget`/`update-widget`/`delete-widget` (or `/api/panels`/`/api/widgets` via HTTP). `create-widget --kind panel --title ... --content ...` creates the panel first (using widget `--id` as panel id if supplied) and returns widget + panel; `update-widget` PATCHes fields/placement. Widget changes appear in the UI within ~1.5 s polling.
6. For undo/redo, snapshots, or board creation, use CLI/MCP `undo`/`redo`/`export`/`import` where available; use HTTP/WS endpoints with `curl`/a WS client for operations without a CLI/MCP wrapper (e.g., board create/patch, search, asset upload/fetch, live board observation) and report exactly what changed. For an on-canvas image, upload the raster with `curl -X POST --data-binary @file.png -H 'Content-Type: image/png' http://127.0.0.1:8788/api/assets`, then apply a `node.create`/`node.upsert` with `type: "shape.image"` and payload `asset_id`/`src` (plus natural dimensions).

## Vault docs reading

- `docs` / `list_vault_docs` lists markdown files under `Docs/` (skips hidden and `_TEMPLATE*` paths); `read-doc` / `read_vault_doc` returns `path`, `title`, `markdown`.
- Server-side path safety: only `.md` paths under `Docs/` are allowed; `..`, absolute escapes, traversal, and non-markdown paths are rejected. Vault is mounted read-only at `/vault`; docs API never writes.
- Edits to vault content go through vault files/`agent-vault` workflows, not through VaultBoard.

## Safety rules

- Local-only: do not expose the API, live WebSocket, or assets beyond localhost; there is no auth.
- Never put secrets, tokens, or credentials in board payloads, commands, docs, or logs.
- Do not edit the SQLite DB or `DATA_DIR` directly (including `assets/`, `plugins/`); use the command API/assets API/panel and widget APIs. Assets are raster-only ≤10 MiB; do not upload SVG/HTML or attempt traversal/symlink tricks. Workspace widgets are markdown/docs/media only (no executable/HTML/iframe widgets); `doc_path` must be canonical `Docs/...md`, `media_url` only `http(s)`/relative `/...`; widget JSON lives under `<DATA_DIR>/plugins/widgets/` (included in `plugins/` backups).
- Live presence/rooms are ephemeral and in-memory only; do not rely on them for persistence or multi-user conflict resolution (no CRDT/OT).
- Never run `git commit`/push unless explicitly asked; VaultBoard has no commits yet.
- Do not run destructive actions (bulk `node.delete`, `delete-panel`, `delete-widget`, board import/overwrite concerns) without user confirmation; export a snapshot first when risk is non-trivial. Legacy sidebar ops (`sidebar.delete`) remain backend-compatible but have no UI.
- Never use `docker compose down -v`; it removes volumes.
- Do not claim success without reading back state or API results.

## Verify

```sh
cd ~/projects/vault-board
.venv/bin/python agent/vaultboard_agent.py health
.venv/bin/python agent/vaultboard_agent.py boards
.venv/bin/python agent/vaultboard_agent.py docs
.venv/bin/python agent/vaultboard_agent.py list-widgets
.venv/bin/python -m unittest discover -s agent/tests -q
./scripts/test.sh                         # ruff + backend pytest (incl. widgets) + agent tests (incl. panel/widget CLI+MCP) + upgrade tests + frontend suites (markdown/embed/widgets/whiteboard/interactions/advanced G17/save-queue/lifecycle/panel) + build; counts printed per run
# optional independent E2E (not run by test.sh; needs running server + Chrome/Chromium + Node 22+):
node e2e/protocol-check.mjs --url http://127.0.0.1:8788   # API/protocol checks (count in e2e/README.md)
node e2e/run-e2e.mjs --url http://127.0.0.1:8799          # browser UI tests incl. widgets -> summary incl. preflight (throwaway server/current dist)
```

- G17 verification (historical, 2026-12-25, after T-019 fix rounds): `./scripts/test.sh` passed (then 64 backend tests, 44 agent tests, 182 upgrade tests, all frontend suites + production build); Docker container rebuilt healthy at `127.0.0.1:8788` (`ghcr.io/zddeis/vault-board:0.1.0`, schema `003_search`); `e2e/protocol-check.mjs` 7/7 and `e2e/run-e2e.mjs` 28/28 UI tests (Summary 29 passed / 0 failed / 0 skipped) verified; live asset upload/serve and live WebSocket presence/`board_changed` verified. G18 (workspace widgets, Lucide icons, 20 MCP tools) added suites; final G18 counts/verification are tracked by the lead — run `./scripts/test.sh` / E2E and re-verify MCP tools live rather than assuming G17 counts.
- E2E harness lives in repo `e2e/` (`e2e/README.md`, `e2e/context-menu-parity.md`, `e2e/g17-qa-checklist.md`; Node 22+ built-ins + headless Chromium, no extra packages). Requires running server with rebuilt frontend; scripts never start/stop it; no board/asset delete API exists so use a throwaway `DATA_DIR`; clipboard checks depend on granted browser clipboard permissions.
- Vault edits: `cd ~/projects/zddeis-AGENTS-Vault && python3 scripts/validate.py`.
- Live MCP check: T3 project-scoped wiring is configured for `vault-board`; verify in a new session/turn by calling `vaultboard_health`/`list_boards` (and `tools/list` shows 20 tools) — do not assume; live tool calls previously succeeded with 10 tools (G17).
