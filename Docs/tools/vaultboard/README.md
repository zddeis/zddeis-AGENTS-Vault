# VaultBoard

Tool guide for VaultBoard: a local-first, agent-native visual workspace — an infinite whiteboard (from-scratch React+TS+SVG engine) with dockable/floating workspace widgets (docs/panel/media), on-canvas embeds, and SQLite-backed state that both the user and agents manage through one command API, a widget/panel HTTP API, and CLI/MCP tools.

## Locations

- **Project repo / workspace:** `/home/zddeis/projects/vault-board` (read its `README.md` and `AGENTS.md` before editing).
- **Vault profile:** `~/projects/zddeis-AGENTS-Vault/Docs/projects/vault-board/README.md` — architecture, conventions, workflows, data model, config, upgrade/backup runbook, decisions (ADR 0011 covers G18 workspace widgets).
- **Repo docs:** `docs/widgets.md` (workspace widgets), `docs/panels-and-embeds.md`, `docs/whiteboard-interactions.md`, `docs/context-menu.md`, `docs/collaboration.md`, `docs/agent-interface.md`.
- **Agent interface:** `agent/vaultboard_agent.py` (CLI + stdio MCP server, zero third-party deps); details in repo `agent/README.md`.
- **MCP recipe:** `~/projects/zddeis-AGENTS-Vault/MCPs/vaultboard/SETUP.md` (T3 project-scoped wiring configured for `vault-board`; OpenCode global unchanged).
- **Operator skill:** `~/projects/zddeis-AGENTS-Vault/Skills/vault/vaultboard/SKILL.md`.
- **Host data dir (default):** `~/.local/share/vaultboard/vault` → container `/data` (SQLite DB, assets, plugins/panels, plugins/widgets, backups).

## Run / install

Local development (Python 3.11+, Node/Vite):

```sh
cd /home/zddeis/projects/vault-board
./scripts/setup.sh                 # .venv + backend deps + npm ci
./scripts/run.sh                   # builds frontend if needed; http://127.0.0.1:8788/
```

Docker (Compose):

```sh
cd /home/zddeis/projects/vault-board
cp .env.example .env
mkdir -p ~/.local/share/vaultboard/vault
docker compose up -d --build       # http://127.0.0.1:8788/
```

- Both paths expose the app on localhost `8788` (Docker publishes to `127.0.0.1` only).
- Vault repo is bind-mounted read-only into the container at `/vault`; docs API reads markdown under `/vault/Docs/` only. Panel and widget definitions live separately under `/data/plugins/panels/` and `/data/plugins/widgets/` via `/api/panels` and `/api/widgets`.
- Multiple isolated instances: change `VAULTBOARD_INSTANCE`, `VAULTBOARD_PORT`, `VAULTBOARD_DATA_PATH` in `.env` (one data dir per container).

## Configuration

See `Docs/projects/vault-board/reference/config.md` in the vault profile and repo `README.md` / `.env.example`.

- Host/container paths: `VAULT_ROOT` (default host `~/projects/zddeis-AGENTS-Vault`, container `/vault`), `DATA_DIR` (default host `~/.local/share/vaultboard/local`, container `/data`), `FRONTEND_DIST`, `HOST`/`PORT` (`8788`).
- Compose: `VAULTBOARD_VERSION`, `VAULTBOARD_INSTANCE`, `VAULTBOARD_PORT`, `VAULTBOARD_VAULT_PATH`, `VAULTBOARD_DATA_PATH`, `VAULTBOARD_UID`/`VAULTBOARD_GID`.
- Agent client: `VAULTBOARD_URL` (default `http://127.0.0.1:8788`), `VAULTBOARD_TIMEOUT` (default `10`), or `--url`/`--timeout`.
- Never store secrets/tokens in repo, env examples, data, logs, or docs; none are required for localhost use.

## Agent CLI / MCP

```sh
cd /home/zddeis/projects/vault-board
.venv/bin/python agent/vaultboard_agent.py health
.venv/bin/python agent/vaultboard_agent.py boards
.venv/bin/python agent/vaultboard_agent.py board <board_id>
.venv/bin/python agent/vaultboard_agent.py docs
.venv/bin/python agent/vaultboard_agent.py read-doc Docs/projects/vault-board/README.md
.venv/bin/python agent/vaultboard_agent.py apply --board <board_id> --ops-file ops.json   # - for stdin
.venv/bin/python agent/vaultboard_agent.py undo --board <board_id>
.venv/bin/python agent/vaultboard_agent.py redo --board <board_id>
.venv/bin/python agent/vaultboard_agent.py export --board <board_id> --out board.json
.venv/bin/python agent/vaultboard_agent.py import board.json
# panels
.venv/bin/python agent/vaultboard_agent.py list-panels
.venv/bin/python agent/vaultboard_agent.py create-panel --title "Sprint notes" --content "# Sprint notes"
.venv/bin/python agent/vaultboard_agent.py get-panel sprint-notes
.venv/bin/python agent/vaultboard_agent.py update-panel sprint-notes --title "Sprint notes" --content "# Updated"
.venv/bin/python agent/vaultboard_agent.py delete-panel sprint-notes
# widgets (placement is a JSON string or --placement-file path/-)
.venv/bin/python agent/vaultboard_agent.py list-widgets
.venv/bin/python agent/vaultboard_agent.py create-widget --kind docs --title "Docs" --placement '{"mode":"docked","dock":"right"}'
.venv/bin/python agent/vaultboard_agent.py create-widget --kind panel --title "Sprint notes" --content "# Sprint notes"
.venv/bin/python agent/vaultboard_agent.py update-widget docs --doc-path Docs/README.md
.venv/bin/python agent/vaultboard_agent.py delete-widget docs
.venv/bin/python agent/vaultboard_agent.py mcp                                            # stdio MCP
```

- Subcommands are kebab-case (`list-panels`, `create-widget`, …); snake_case aliases (`list_panels`, `create_widget`, …) are accepted. Panel/widget flags: `--content`/`--content-file` (`-` stdin), `--placement`/`--placement-file`, `--panel-id`, `--id`, `--description`, `--doc-path`, `--media-url`, `--media-type`, `--title`.
- **Stdio MCP tools (20 total):** original 10 — `vaultboard_health`, `list_boards`, `get_board`, `apply_commands`, `undo_board`, `redo_board`, `export_board`, `import_board`, `list_vault_docs`, `read_vault_doc`; panel CRUD — `list_panels`, `get_panel`, `create_panel`, `update_panel`, `delete_panel`; widget CRUD — `list_widgets`, `get_widget`, `create_widget`, `update_widget`, `delete_widget`.
- `create_widget` convenience: for `kind="panel"`, pass either an existing `panel_id` or `title` + `content` (+ optional `description`); with content and no `panel_id`, the panel is created first via `POST /api/panels` (using the widget `id` as the panel id if supplied) and then the widget, returning the widget response with an added `panel` field. `update_widget` PATCHes `title`/`panel_id`/`doc_path`/`media_url`/`media_type`/`placement`.
- All board mutations still go through `POST /api/commands`: transactional batches (max 200 ops), ops `node.create/update/upsert/delete`, `board.update`, legacy `sidebar.add/update/delete`; sidebar batches require `board_id`. The workspace sidebar UI and top-bar `vault docs` button were removed in G18; legacy `/api/sidebar`, `sidebar.*` ops, and snapshot `sidebar` data remain compatible but unrendered.
- Workspace widgets (`/api/widgets`): kinds `panel` (existing `panel_id`), `docs` (optional canonical `Docs/...md`; empty = browser), `media` (`http(s)` or relative `/...` URL, optional `image`/`video`); placement `{mode: docked|floating, dock: left|right|bottom, order, x, y, width, height, z}` with strict bounds/unknown-key rejection; stored as JSON under `<DATA_DIR>/plugins/widgets/<widget_id>.json` (atomic writes, kebab-case IDs, reserved-name rejection, symlink/path checks, no SQLite migration/schema stays `003_search`). Errors: 400 invalid id/path/fields/placement/doc_path/media_url/kind change, 404 widget/panel not found, 409 widget already exists; unknown sub-paths `400 invalid widget id`. GET list sorted `(dock, order, created_at, id)`; PUT/PATCH partial merge; kind/id changes rejected (same value no-op). See repo `docs/widgets.md`.
- Other endpoints: `/api/boards` (list/create/patch), `/api/boards/<id>/undo` + `/redo`, `/api/boards/<id>/export` + `/api/boards/import`, `/api/search?q=...`, `/api/panels` CRUD (markdown panels), `/api/widgets` CRUD (workspace widgets), `/api/vault/docs` (+ `/<path>`), `/api/assets` (`POST` raw raster upload PNG/JPEG/WebP/GIF ≤10 MiB → `{ok, asset:{id,url,content_type,size,created_at}}`; `GET /api/assets/<id>` raw bytes; stored under `<DATA_DIR>/assets/`, magic/content-type/symlink checks, no listing, excluded from snapshots; GET errors include id for valid-format missing ids, generic 404 for malformed/traversal/extra paths, `400 invalid asset storage path` for symlinked storage root/boundary; symlinked asset files never served), `WS /api/boards/<board_id>/live?client_id=` (welcome/peers, presence `{pointer:{x,y}|null, selection?}`, peer_joined/peer_left, ping/pong, server `board_changed {reason:'commands'|'undo'|'redo'|'board_update'|'import'}`; Origin/Host validated before accept — same-origin or missing allowed, cross-origin 4403/handshake 403; unknown/invalid board accept-then-close 4404; 64 KiB inbound cap; bounded 128 outbound queue drops oldest; blocking IO offloaded via threadpool; process-local in-memory presence, unauthenticated localhost-only; client reconnects and reconciles with SaveQueue), `/api/health`. Mutating `/api` requests enforce same-origin and 1 MiB limits (dedicated 10 MiB limit for `POST /api/assets`).
- UI (G18): Widgets icon menu (Docs browser / Media / Markdown creating panel+widget / Open panel / Workspace widgets list), left/right/bottom docks with tabs and floating windows with drag/resize/z-order, drag/drop zones `left`/`right`/`bottom`/`canvas`, drop-to-whiteboard creates `embed.panel`/`embed.docs`/`embed.media` centered at pointer (widget deleted only after embed creation; docs widget needs selected doc; invalid media/panel blocked with error banner), UI polls `/api/widgets` every 1500 ms + focus. Lucide icons (`lucide-react@0.468.0`) across topbar/whiteboard toolbar/context menu/embeds/widgets with preserved `aria-label`/`title` and terminal-minimal-dark style. On-canvas embeds (`embed.docs`/`embed.media`/`embed.panel`), markdown panels, FTS5 search, G17 whiteboard/image/live features, and upgrade script remain implemented; executable/HTML plugin/widget backends and embeddings are deferred. See repo `README.md`, `docs/widgets.md`, ADR 0010/0011, and the skill.
- Wiring instructions (OpenCode V2/legacy shapes, T3 registry, verification): `MCPs/vaultboard/SETUP.md`. Live wiring is configured project-scoped in the T3 registry for the `vault-board` project (G17 verified 10 tools live; server now exposes 20 — re-verify live in a new session before claiming); OpenCode global config was not modified. The CLI still works against any running server without wiring.

## Data, backup, upgrade

- SQLite lives on the host in `DATA_DIR` (container `/data`), never in the repo or image; WAL mode with forward-only migrations (schema remains `003_search`; widgets/panels use JSON files, no new migration).
- Migrations back up the DB to `/data/backups/vaultboard-<old>-<timestamp>.db` before applying and refuse newer schemas; do not upgrade while an important action/job is running.
- Upgrade: `./scripts/upgrade.sh --dry-run <ver>` / `--backup-only` / `<ver>` (pre-upgrade backup under `<data>/backups/pre-upgrade-*`, pull/build, health wait, rollback attempt); `./scripts/test-upgrade.sh` covers the upgrade script. Pin `VAULTBOARD_VERSION` in `.env` after success.
- Manual backup: copy `vaultboard.db` (+ `assets/` image files, `plugins/` including panels and widgets JSON, `backups/`) while stopped/checkpointed; board snapshots export/import as JSON via `/api/boards/<id>/export` and `/api/boards/import` (import creates a new board and never overwrites existing sidebar items). Snapshots exclude binary assets, panel/widget files, and vault docs. Live presence/rooms are not persisted.
- Never use `docker compose down -v`; it deletes volumes. Full runbook: `Docs/projects/vault-board/runbooks/upgrade.md`.

## Verify

```sh
cd /home/zddeis/projects/vault-board
curl -fsS http://127.0.0.1:8788/api/health
./scripts/test.sh                                                     # ruff + backend pytest (incl. widgets) + agent tests (incl. panel/widget tools) + upgrade tests + frontend suites (incl. widgets) + build; counts printed per run
.venv/bin/python -m unittest discover -s agent/tests -q              # agent only (no live server needed)
node e2e/protocol-check.mjs --url http://127.0.0.1:8788              # API/protocol checks (optional; requires running server)
node e2e/run-e2e.mjs --url http://127.0.0.1:8799                     # browser UI tests incl. widgets (optional; throwaway server + headless Chrome); counts in e2e/README.md
```

- G17 verification (historical, 2026-12-25): `./scripts/test.sh` passed (then 64 backend / 44 agent / 182 upgrade tests + all frontend suites/build); Docker container rebuilt healthy at `127.0.0.1:8788` (`ghcr.io/zddeis/vault-board:0.1.0`, schema `003_search`); E2E protocol 7/7 and 28/28 UI tests (summary 29 passed incl. preflight) verified; live MCP wiring was verified with 10 tools. G18 added widgets/agent-tool/frontend suites and 20 MCP tools; final G18 counts/verification are tracked by the lead — run `./scripts/test.sh` instead of assuming old counts, and re-verify MCP tools live in a new session.
- E2E harness: repo `e2e/` (`e2e/README.md`, `e2e/context-menu-parity.md`, `e2e/g17-qa-checklist.md`; Node 22+ built-ins + headless Chromium, not run by `test.sh`). Requires a running server with rebuilt frontend; scripts never start/stop server; no board/asset delete API so use a throwaway `DATA_DIR`; clipboard checks depend on granted browser permissions.
- Vault edits: `cd ~/projects/zddeis-AGENTS-Vault && python3 scripts/validate.py`.

## Status / limits

Current G18 milestone: G17 custom from-scratch whiteboard engine with Excalidraw 0.18.1 parity (tools `V`/`H`/`R`/`O`/`D`/`L`/`A`/`P`/`T`/`9` image/`F` frame/`E` eraser plus `1`–`8`; pan/zoom/touch; selection/marquee/drill-down; multi-selection resize + `affine`; linear editor; rotation; snapping/grid/equal-gap guides; rich/bound text auto-height; arrow bindings; frames containment/reparenting; eraser splitting/trimming; library; flips; z-order; links `#board=...&element=...`; crop; clean SVG/PNG/text export; clipboard hydration/cross-tab sync; per-board persisted history/modes; pagehide journal; help overlay; predicate-driven terminal-minimal-dark context menu; view mode cancellation; live collaboration with own-save echo refresh) plus G17 assets API and live WebSocket. G18 adds workspace widgets (`panel`/`docs`/`media`, docked/floating, Widgets menu, drag/drop-to-embed, `/api/widgets`, JSON under `<DATA_DIR>/plugins/widgets/`, UI polling 1500 ms), Lucide icon pass (`lucide-react@0.468.0`) keeping terminal-minimal-dark, and 20 MCP tools / kebab-case CLI subcommands for panels and widgets (inline markdown panel creation via `create_widget`). Browser-local history/snap modes/journal/library and cross-tab clipboard are unchanged and not server-synced; live collab is localhost-only/no-auth/in-memory/single-worker (no CRDT/hosted multi-user; concurrent edits last-write-win; no persistence; WS Origin/Host validated, unknown boards accept-then-close 4404, 64 KiB inbound cap, 128-entry outbound queue drops oldest); assets are raster-only, not in snapshots; text is paragraph-level only; no rough style. Widgets are markdown/docs/media only — no executable/HTML/iframe/custom widgets, no full widget editor UI beyond the create menu/docs selection, polling/placement last-write-wins, dropped embeds have no resize handle, docs browser without a selected doc cannot be dropped, legacy sidebar items are unrendered. Residual limits documented in repo `docs/widgets.md`, `docs/whiteboard-interactions.md`, `docs/context-menu.md`, `docs/collaboration.md` and ADR [0010](../../projects/vault-board/decisions/0010-g17-parity-assets-and-live-collab.md) / [0011](../../projects/vault-board/decisions/0011-workspace-widgets.md). Not yet: executable/HTML plugin/widget backends, embeddings/vector cache, auth/TLS/hosted collaboration, asset GC/listing/CLI-MCP wrappers, full widget editor.
