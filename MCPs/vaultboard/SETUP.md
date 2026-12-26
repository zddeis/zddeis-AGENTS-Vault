# vaultboard MCP

Local stdio MCP server (`agent/vaultboard_agent.py mcp`) that exposes VaultBoard whiteboard/document tools to agents, proxying tool calls to a running VaultBoard HTTP API on localhost.

## Scope and status

- Scope: project / reusable per VaultBoard checkout (local stdio server; not a hosted endpoint). Intended for sessions working on `~/projects/vault-board` or operating a local VaultBoard instance.
- Live wiring status: **configured in the T3 project registry for the `vault-board` project** (project-scoped local stdio server, enabled, command `/home/zddeis/projects/vault-board/.venv/bin/python` args `agent/vaultboard_agent.py mcp`, env `VAULTBOARD_URL=http://127.0.0.1:8788`). OpenCode global config was not modified. Registry readback verified; manual live stdio MCP session verified earlier with 10 tools + health/boards; live MCP tool calls (`vaultboard_health`, `list_boards`) were verified directly in an OpenCode/T3 session against the running server on 127.0.0.1:8788 (G17). The server now exposes **25 tools** (G17's 10 + G18/G19 5 panel + 5 widget + G20 5 component CRUD); fresh-session live verification is recommended before claiming the new tools are live — wiring config is unchanged.
- Server implementation: `/home/zddeis/projects/vault-board/agent/vaultboard_agent.py` (Python 3.11+, stdlib only; no extra packages).
- Tools exposed (25): original 10 — `vaultboard_health`, `list_boards`, `get_board`, `apply_commands`, `undo_board`, `redo_board`, `export_board`, `import_board`, `list_vault_docs`, `read_vault_doc`; panel CRUD — `list_panels`, `get_panel`, `create_panel`, `update_panel`, `delete_panel`; widget CRUD — `list_widgets`, `get_widget`, `create_widget`, `update_widget`, `delete_widget`; component CRUD — `list_components`, `get_component`, `create_component`, `update_component`, `delete_component` (schemas in repo `agent/README.md`, `docs/design.md`). `create_widget` can create a markdown panel from `title` + `content` inline and returns the widget plus `panel`, create a sandboxed `html` widget from `html` (required non-empty ≤131072 chars), or create builtin design widgets `pages`/`screens`/`components` (no refs/content; refs/content rejected locally for those kinds); widget tools also accept `media_type: "audio"` (`""`/`image`/`video`/`audio`). `create_component` requires `name`, `width`, `height`, `shapes` (array of objects, max 200/512 KiB) with optional `description`/`id`; `update_component` PATCHes optional fields; component definitions are plain non-executable scene JSON and agent definition updates do not modify board instances (the UI **Update component** action regenerates instances on the current board only). G17 HTTP/WS surfaces (assets, live boards) and G18–G20 widget drop-to-embed, dock-back, resizing, context menus, HTML iframe rendering, and design widget/component UI actions remain outside MCP tools (use HTTP/WS/UI).

## Prerequisites

- Repo at `/home/zddeis/projects/vault-board` with `.venv/bin/python` (run `./scripts/setup.sh` if missing) or any Python 3.11+ interpreter.
- VaultBoard server running at `http://127.0.0.1:8788`:
  - Docker: `cp .env.example .env && mkdir -p ~/.local/share/vaultboard/vault && docker compose up -d --build`
  - Local: `./scripts/setup.sh && ./scripts/run.sh`
- Vault mounted read-only at `/vault` (container) / configured via `VAULT_ROOT` for docs tools; only markdown under `Docs/` is readable.
- Localhost only; no auth, no tokens, no secrets needed.

## Wiring

### OpenCode (V2 shape)

Global `~/.config/opencode/opencode.json` or a project config using the V2 shape:

```jsonc
{
  "mcp": {
    "servers": {
      "vaultboard": {
        "type": "local",
        "command": [
          "/home/zddeis/projects/vault-board/.venv/bin/python",
          "/home/zddeis/projects/vault-board/agent/vaultboard_agent.py",
          "mcp"
        ],
        "cwd": "/home/zddeis/projects/vault-board",
        "environment": {
          "VAULTBOARD_URL": "http://127.0.0.1:8788"
        }
      }
    }
  }
}
```

Notes:
- `VAULTBOARD_URL` is optional (default `http://127.0.0.1:8788`); `VAULTBOARD_TIMEOUT` is optional (default `10` seconds). `--url` / `--timeout` can be appended to `command` instead.
- `--timeout`/`VAULTBOARD_TIMEOUT` matters if the API is slow; server failures/timeouts are returned as `isError: true` tool results.
- Legacy project shape (`"mcp": {"vaultboard": {...}}`, as used by some existing project `opencode.json` files): put the same server object under `mcp.vaultboard` instead of `mcp.servers.vaultboard`; follow the existing project config's shape and verify after edits.
- Reload OpenCode / start a new session after the edit; do not hand-edit vault-managed global config outside the vault's `wire.py` workflow if the entry belongs there. (Project-level `opencode.json` belongs to the project.)

### T3 Code registry

Register the same local server through T3's MCP server update tool (`t3_mcp_server_update`), project-scoped with the project id when appropriate — never hand-edit T3 `settings.json`:

- name: `vaultboard`
- command: `/home/zddeis/projects/vault-board/.venv/bin/python`
- args: `/home/zddeis/projects/vault-board/agent/vaultboard_agent.py mcp`
- cwd: `/home/zddeis/projects/vault-board`
- env: `VAULTBOARD_URL=http://127.0.0.1:8788`

## Verify

1. Server health and CLI surface:

```sh
cd /home/zddeis/projects/vault-board
curl -fsS http://127.0.0.1:8788/api/health
.venv/bin/python agent/vaultboard_agent.py health
.venv/bin/python agent/vaultboard_agent.py boards
.venv/bin/python agent/vaultboard_agent.py list-widgets
.venv/bin/python agent/vaultboard_agent.py create-widget --kind html --title "Counter" --html '<h1>Hi</h1>'
.venv/bin/python agent/vaultboard_agent.py create-widget --kind pages --title "Pages"
.venv/bin/python agent/vaultboard_agent.py create-widget --kind media --title "Theme" --media-url https://example.com/theme.mp3 --media-type audio
.venv/bin/python agent/vaultboard_agent.py list-components
.venv/bin/python agent/vaultboard_agent.py create-component --name "Primary button" --width 180 --height 48 --shapes '[{"id":"shape_a","type":"shape.rectangle","x":0,"y":0,"width":180,"height":48}]'
```

2. Manual stdio MCP session (no live wiring needed):

```sh
cd /home/zddeis/projects/vault-board
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"vaultboard_health","arguments":{}}}' \
| .venv/bin/python agent/vaultboard_agent.py mcp
```

Expected: three JSON-RPC response lines (notification produces none): `initialize` result with `serverInfo.name = "vaultboard"`, `tools/list` with the twenty-five tools (original 10 + 5 panel + 5 widget + 5 component), and `tools/call` returning `isError: false` health JSON. Nothing else goes to stdout.

3. Live MCP check after wiring: in a new OpenCode/T3 session/turn, confirm the `vaultboard_*` tools appear and call `vaultboard_health` / `list_boards` successfully (and optionally `list_panels`/`list_widgets`/`list_components` and `tools/list` to verify the 25-tool G20 surface). Do not claim the MCP is connected until a real tool call succeeds.

4. Optional E2E/protocol check (not part of `test.sh`; needs a running server + rebuilt frontend + Chrome/Chromium + Node 22+): `node e2e/protocol-check.mjs --url http://127.0.0.1:8788` and `node e2e/run-e2e.mjs --url http://127.0.0.1:8788` (browser UI tests including widgets/context menus/resizing/dock-back/HTML/audio and G20 Pages/Screens/Components flows; summary includes server preflight; final widget-editor/menu-focus: 47 UI tests → 48 passed / 0 failed / 0 skipped; g19 slices 1,077 assertions). Use a throwaway server/`DATA_DIR` (no board/asset delete API).

## Whiteboard hierarchy (G21)

- `migrations/004_board_hierarchy.sql` adds nullable `boards.parent_id` (`ON DELETE SET NULL`, `idx_boards_parent`; schema `004_board_hierarchy`). Fresh data seeds root **Main**; `GET /api/boards` returns a flat list ordered `(created_at, id)` with `parent_id`; `POST /api/boards` accepts `{name?, parent_id?}` (existing parent required; 400 otherwise); `PATCH` remains name/viewport only; existing/imported boards are roots; no delete/reparent/reorder API. The top bar dropped its board `<select>` for a `ChevronDown` hierarchy dropdown (`BoardNav.tsx`: whiteboard icon+name buttons indented by depth, active highlighted, click opens, right-click **New child whiteboard** / **Open whiteboard** / **Rename whiteboard**, Escape/outside click closes) plus clickable breadcrumbs root→active; **New board** plus creates a child of the active board and opens it; active board id is `.vb-app[data-active-board-id]` (read by Pages/Screens widgets). Pure helpers in `frontend/src/boardTree.ts`. No new MCP tools (25 unchanged); board creation via HTTP/UI.

## Caveats

- A VaultBoard server must already be running; the MCP server does not start/stop it and reports connection failures as tool errors.
- Localhost-only and unauthenticated (including the G17 assets endpoints and live WebSocket); never expose the API publicly. Live WS validates Origin/Host at handshake (same-origin or missing `Origin` allowed; cross-origin rejected 4403/handshake 403), accepts then closes unknown/invalid boards with 4404, caps inbound text at 64 KiB, and uses a bounded 128-entry outbound queue dropping oldest. Do not store secrets/tokens in config, commands, or docs; none are required here.
- stdout carries MCP protocol messages only (newline-delimited JSON-RPC 2.0; `Content-Length` input accepted); keep diagnostics off stdout.
- Stateless across sessions; tools only (no resources/prompts/sampling); no JSON-RPC batch requests.
- Agent CLI/MCP covers health, boards, board state, docs/read-doc, apply, undo, redo, export, import, panel CRUD (`list-panels`/`get-panel`/`create-panel`/`update-panel`/`delete-panel` → MCP `list_panels`/etc.), widget CRUD (`list-widgets`/`get-widget`/`create-widget`/`update-widget`/`delete-widget` → MCP `list_widgets`/etc.; `create_widget` can create a panel from content inline, an HTML widget via `html`, or builtin design kinds; `--html`/`--html-file` and `media_type` audio are supported; `update_widget`/`update-widget` with `html`/ref fields first calls `GET /api/widgets/<id>` and rejects invalid/non-applicable widgets locally before PATCH; missing widgets surface the GET 404), and component CRUD (`list-components`/`get-component`/`create-component`/`update-component`/`delete-component` → MCP `list_components`/etc.; `create-component` `--shapes`/`--shapes-file` or `--component-file`; `update-component` PATCH), still 25 tools total; board create/patch, search, image assets (`POST /api/assets` raw raster PNG/JPEG/WebP/GIF ≤10 MiB; `GET /api/assets/<id>`), and live WebSocket (`WS /api/boards/<board_id>/live?client_id=`) use HTTP/WS/curl (see `Skills/vault/vaultboard/SKILL.md` or repo `README.md`). Assets/live are not MCP tools yet.
- Command batches are capped at 200 ops; legacy sidebar batches require `board_id` (the workspace sidebar UI was removed in G18, so legacy `sidebar.*`/`/api/sidebar` data is stored/snapshot-compatible but unrendered); mutating `/api` calls enforce same-origin and 1 MiB limits (10 MiB dedicated limit for `POST /api/assets`). Asset uploads validate bare raster content types + magic bytes and reject SVG/HTML; assets live under `<DATA_DIR>/assets/`, are not in SQLite/snapshots, and have no listing endpoint. Asset GET errors include the asset id for missing well-formed ids (`404 asset not found: <id>`), generic 404 for malformed/traversal/extra paths, and `400 invalid asset storage path` for symlinked storage root/boundary (symlinked asset files never served).
- Workspace widgets and component definitions are JSON files under `<DATA_DIR>/plugins/widgets/<widget_id>.json` and `<DATA_DIR>/plugins/components/<component_id>.json` managed via `/api/widgets` and `/api/components` CRUD (whiteboard hierarchy uses latest schema `004_board_hierarchy`; widgets/components need no migration of their own): widget kinds `panel`/`docs`/`media`(image/video/audio)/`html` plus builtin design kinds `pages`/`screens`/`components`; placement `{mode: docked|floating, dock: left|right|bottom, order, x, y, width, height, z}` with strict bounds, validated canonical `Docs/...md` doc paths, safe `http(s)`/relative `/...` media URLs, panel-existence checks, `html` required non-empty ≤131072 chars for `html` (stored `""` for others; non-string rejected), atomic writes and symlink/path checks; errors 400/404/409. Builtin design kinds require no refs/content (supplied refs validated where applicable then stored `""`; title fallbacks `Pages`/`Screens`/`Components`), poll boards/frames/components (~2 s; Pages active board ~400 ms), and show Pages/Screens/Components UI with `.vb-design-*` styling; they are non-embeddable. Components use `format_version 1` (`id`, `name`, `description`, `width`, `height`, `shapes`, timestamps), kebab IDs max 64/reserved-name rejection, unique slug on create or explicit 409, immutable ID, name 1–120 no control chars, description ≤500, finite width/height >0 ≤100000, non-empty shapes ≤200 objects with non-empty string `id`/string `type`, no nested non-finite numbers, canonical JSON ≤512 KiB, unknown fields/`null`s 400, missing 404, catch-all `invalid component id`, atomic writes/symlink checks, `plugins/` backups include components; definitions are non-executable scene JSON never rendered server-side and are not in board snapshots. Scene masters/instances use `componentId`/`componentMaster`/`componentInstanceId`/`componentSourceShapeId` + `component_instance_<instanceId>` groups; UI context actions Create/Update/Insert/Detach; updates regenerate instances on the current board only (no load/cross-board reconciliation, overrides, variants, nested components, or versioning); deleting a definition leaves masters/instances; API definition changes do not touch board nodes. HTTP API widget validation allows empty `media_url` (media) and empty/whitespace `html` (html) for blank editable UI shells (CLI/MCP still require non-empty HTML on create). Widget add-menu actions click-create and focus the new/existing widget; HTML/Media/Markdown-panel widgets have in-widget editors after creation; inputs inside widget editors do not open the widget action menu. HTML widgets/embeds render only in a browser sandboxed opaque-origin iframe (`sandbox="allow-scripts allow-forms allow-modals"`; no `allow-same-origin`/`allow-top-navigation`; max 131072 chars; not sanitized; trusted content only; can load network resources; never server-executed) with a `postMessage` context-menu bridge (`vb-html-widget-contextmenu`, parent validates source/finite coordinates). The UI creates widgets from the **Widgets** icon menu (docs/media incl. audio/HTML/markdown/panels plus Design widgets: Pages/Screens/Components), docks them in resizable left/right/bottom docks (splitters, `localStorage` `vaultboard:workspace-dock-sizes`) or resizable floating windows, polls `/api/widgets` every 1500 ms + focus, and drops `panel`/`docs`/`media`/`html` widgets on the whiteboard as `embed.panel`/`embed.docs`/`embed.media`/`embed.html` with `payload.widget_placement` (widget deleted only after embed creation; docs widget needs a selected doc; invalid media/panel/HTML blocked; design widgets show `this widget cannot be dropped on the board`). Embeds resize via 8 handles (min 180×120, zoom-adjusted, `node.update` x/y/width/height), dock back via header dock button/context menu **Dock to workspace** (docked widget created first, embed deleted after; invalid/link/media/docs/HTML/panel references keep embed + error), and have a custom context menu; widget and embed app menus (`AppContextMenu`) replace the browser native right-click menu (suppressed globally on `.vb-app`). There is still no server-side HTML/plugin runtime, HTML markdown panel, or full widget editor UI beyond menus/context menu. Lucide icons (`lucide-react@0.468.0`) keep `aria-label`/`title` and the terminal-minimal-dark style. Legacy sidebar action items are no longer rendered in the UI.
- Whiteboard scene nodes are `shape.*` (`shape.rectangle`, `shape.ellipse`, `shape.diamond`, `shape.line`, `shape.arrow`, `shape.freehand`, `shape.text`, `shape.image`, `shape.frame`) with G17 payload metadata (rotation/groups/locks/links/frames/rich bound text/canonical image refs/arrow bindings/`flipX`/`flipY`/`affine {a,b,c,d}` world scaling for rotated multi-selection resize) and G20 component metadata (`componentId`/`componentMaster`/`componentInstanceId`/`componentSourceShapeId`; instance `component_instance_<instanceId>` groups; frame payload `name` serialized from `frameName` for Screens). Legacy `excalidraw.*` nodes from older boards are converted by the frontend on load for basic kinds and persisted as `shape.*` when edited; the backend command API is unchanged. Frontend UI features (predicate-driven context menu with dynamic lock labels single/multi/frame, `Reset crop`, G20 component actions, focus/outside-click/close-before-action, freehand linear editor, help overlay `?` toggle/Escape/focus restore + Components & screens row, hyperlink focus fallback, library, frame containment/reparenting/children scaling, bound-text auto-height, transformed linear/eraser/snapping/arrow bindings, element links `#board=...&element=...` + legacy `#element` with hashchange board switch/focus, clipboard hydration from `vaultboard:clipboard`, focusable canvas, view-mode interaction cancellation, image crop natural-dimension/uncropped viewBox/guards, live collab own-save echo refresh via `classifyRemoteRefresh`, Pages/Screens/Components widgets and `vaultboard:*` events) are browser-only or localStorage state and not stored through the MCP/API except resulting `shape.*` nodes; live presence is ephemeral in-memory single-worker server state (localhost-only, no auth/CRDT; concurrent edits last-write-win on reconciliation), assets are raster-only ≤10 MiB and not in snapshots; context-menu layout/labels/keyboard are VaultBoard's own, not pixel-identical. See repo `docs/design.md`, `docs/widgets.md`, `docs/whiteboard-interactions.md`, `docs/context-menu.md`, `docs/collaboration.md`, and ADR 0010/0011/0012/0013 for behavior/limits. Final G20 verification (2026-12-25): `./scripts/test.sh` exited 0 with ruff clean, 108 backend pytest tests (including `test_components.py` and builtin widget-kind coverage), 71 agent unittest tests (including component CRUD + 25 MCP tools/CLI), 182 mocked upgrade-script tests, all 10 frontend suites (including `test-design.mjs`), and the production build; rebuilt Docker container healthy at `http://127.0.0.1:8788` (`ghcr.io/zddeis/vault-board:0.1.0`, schema `003_search`); E2E protocol 7/7 and 46 browser UI tests → 47 passed / 0 failed / 0 skipped on a throwaway server; all 8 standalone `e2e/g19/*.mjs` slice scripts passed (1,077 assertions) in fresh isolated runs; vault validation OK.
- This guide lives in the vault; live configuration stays in OpenCode config and the T3 registry, and changes must be mirrored back here.

## Remove

1. Remove the `vaultboard` entry from the OpenCode config (`mcp.servers.vaultboard` or legacy `mcp.vaultboard`) and from the T3 registry via the T3 tool.
2. No daemon persists after stdin closes, but stop any stale `vaultboard_agent.py mcp` process if one was left running.
3. Confirm the `vaultboard_*` tools no longer appear in new sessions and remove the `MCPs/vaultboard/` entry from `INDEX.md` (run `python3 scripts/validate.py` from the vault root).
