# vaultboard MCP

Local stdio MCP server (`agent/vaultboard_agent.py mcp`) that exposes VaultBoard whiteboard/document tools to agents, proxying tool calls to a running VaultBoard HTTP API on localhost.

## Scope and status

- Scope: project / reusable per VaultBoard checkout (local stdio server; not a hosted endpoint). Intended for sessions working on `~/projects/vault-board` or operating a local VaultBoard instance.
- Live wiring status: **configured in the T3 project registry for the `vault-board` project** (project-scoped local stdio server, enabled, command `/home/zddeis/projects/vault-board/.venv/bin/python` args `agent/vaultboard_agent.py mcp`, env `VAULTBOARD_URL=http://127.0.0.1:8788`). OpenCode global config was not modified. Registry readback verified; manual live stdio MCP session verified earlier with 10 tools + health/boards; live MCP tool calls (`vaultboard_health`, `list_boards`) were verified directly in an OpenCode/T3 session against the running server on 127.0.0.1:8788 (G17). G18 extends the server to **20 tools** (adds panel and widget CRUD); re-verify `tools/list`/a panel or widget tool call in a new session before claiming the new tools are live — wiring config is unchanged.
- Server implementation: `/home/zddeis/projects/vault-board/agent/vaultboard_agent.py` (Python 3.11+, stdlib only; no extra packages).
- Tools exposed (20): original 10 — `vaultboard_health`, `list_boards`, `get_board`, `apply_commands`, `undo_board`, `redo_board`, `export_board`, `import_board`, `list_vault_docs`, `read_vault_doc`; panel CRUD — `list_panels`, `get_panel`, `create_panel`, `update_panel`, `delete_panel`; widget CRUD — `list_widgets`, `get_widget`, `create_widget`, `update_widget`, `delete_widget` (schemas in repo `agent/README.md`). `create_widget` can create a markdown panel from `title` + `content` inline and returns the widget plus `panel`. G17 HTTP/WS surfaces (assets, live boards) and G18 widget drop-to-embed/dock UI remain outside MCP tools (use HTTP/WS/UI).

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

Expected: three JSON-RPC response lines (notification produces none): `initialize` result with `serverInfo.name = "vaultboard"`, `tools/list` with the twenty tools (original 10 + 5 panel + 5 widget), and `tools/call` returning `isError: false` health JSON. Nothing else goes to stdout.

3. Live MCP check after wiring: in a new OpenCode/T3 session/turn, confirm the `vaultboard_*` tools appear and call `vaultboard_health` / `list_boards` successfully (and optionally `list_panels`/`list_widgets` to verify the G18 20-tool surface). Do not claim the MCP is connected until a real tool call succeeds.

4. Optional G18 E2E/protocol check (not part of `test.sh`; needs a running server + rebuilt frontend + Chrome/Chromium + Node 22+): `node e2e/protocol-check.mjs --url http://127.0.0.1:8788` and `node e2e/run-e2e.mjs --url http://127.0.0.1:8799` (browser UI tests including widgets; see repo `e2e/README.md` for current counts). Use a throwaway server/`DATA_DIR` (no board/asset delete API).

## Caveats

- A VaultBoard server must already be running; the MCP server does not start/stop it and reports connection failures as tool errors.
- Localhost-only and unauthenticated (including the G17 assets endpoints and live WebSocket); never expose the API publicly. Live WS validates Origin/Host at handshake (same-origin or missing `Origin` allowed; cross-origin rejected 4403/handshake 403), accepts then closes unknown/invalid boards with 4404, caps inbound text at 64 KiB, and uses a bounded 128-entry outbound queue dropping oldest. Do not store secrets/tokens in config, commands, or docs; none are required here.
- stdout carries MCP protocol messages only (newline-delimited JSON-RPC 2.0; `Content-Length` input accepted); keep diagnostics off stdout.
- Stateless across sessions; tools only (no resources/prompts/sampling); no JSON-RPC batch requests.
- Agent CLI/MCP covers health, boards, board state, docs/read-doc, apply, undo, redo, export, import, panel CRUD (`list-panels`/`get-panel`/`create-panel`/`update-panel`/`delete-panel` → MCP `list_panels`/etc.), and widget CRUD (`list-widgets`/`get-widget`/`create-widget`/`update-widget`/`delete-widget` → MCP `list_widgets`/etc.; `create_widget` can create a panel from content inline); board create/patch, search, image assets (`POST /api/assets` raw raster PNG/JPEG/WebP/GIF ≤10 MiB; `GET /api/assets/<id>`), and live WebSocket (`WS /api/boards/<board_id>/live?client_id=`) use HTTP/WS/curl (see `Skills/vault/vaultboard/SKILL.md` or repo `README.md`). Assets/live are not MCP tools yet.
- Command batches are capped at 200 ops; legacy sidebar batches require `board_id` (the workspace sidebar UI was removed in G18, so legacy `sidebar.*`/`/api/sidebar` data is stored/snapshot-compatible but unrendered); mutating `/api` calls enforce same-origin and 1 MiB limits (10 MiB dedicated limit for `POST /api/assets`). Asset uploads validate bare raster content types + magic bytes and reject SVG/HTML; assets live under `<DATA_DIR>/assets/`, are not in SQLite/snapshots, and have no listing endpoint. Asset GET errors include the asset id for missing well-formed ids (`404 asset not found: <id>`), generic 404 for malformed/traversal/extra paths, and `400 invalid asset storage path` for symlinked storage root/boundary (symlinked asset files never served).
- Workspace widgets (G18) are JSON files under `<DATA_DIR>/plugins/widgets/<widget_id>.json` managed via `/api/widgets` CRUD (no SQLite migration; schema stays `003_search`): kinds `panel`/`docs`/`media`, placement `{mode: docked|floating, dock: left|right|bottom, order, x, y, width, height, z}` with strict bounds, validated canonical `Docs/...md` doc paths, safe `http(s)`/relative `/...` media URLs, panel-existence checks, atomic writes and symlink/path checks; errors 400/404/409. The UI creates widgets from the **Widgets** icon menu, docks/floats them, polls `/api/widgets` every 1500 ms + focus, and drops widgets on the whiteboard as `embed.panel`/`embed.docs`/`embed.media` (widget deleted only after embed creation; docs widget needs a selected doc; invalid media/panel blocked). Widgets are markdown/docs/media only — no executable/HTML/iframe/custom widgets and no full widget editor UI. Lucide icons (`lucide-react@0.468.0`) replaced text glyph buttons while preserving `aria-label`/`title` and the terminal-minimal-dark style. Legacy sidebar action items are no longer rendered in the UI.
- Whiteboard scene nodes are `shape.*` (`shape.rectangle`, `shape.ellipse`, `shape.diamond`, `shape.line`, `shape.arrow`, `shape.freehand`, `shape.text`, `shape.image`, `shape.frame`) with G17 payload metadata (rotation/groups/locks/links/frames/rich bound text/canonical image refs/arrow bindings/`flipX`/`flipY`/`affine {a,b,c,d}` world scaling for rotated multi-selection resize). Legacy `excalidraw.*` nodes from older boards are converted by the frontend on load for basic kinds and persisted as `shape.*` when edited; the backend command API is unchanged. Frontend UI features (predicate-driven context menu with dynamic lock labels single/multi/frame and `Reset crop`, focus/outside-click/close-before-action, freehand linear editor, help overlay `?` toggle/Escape/focus restore, hyperlink focus fallback, library, frame containment/reparenting/children scaling, bound-text auto-height, transformed linear/eraser/snapping/arrow bindings, element links `#board=...&element=...` + legacy `#element` with hashchange board switch/focus, clipboard hydration from `vaultboard:clipboard`, focusable canvas, view-mode interaction cancellation, image crop natural-dimension/uncropped viewBox/guards, live collab own-save echo refresh via `classifyRemoteRefresh`) are browser-only or localStorage state and not stored through the MCP/API; live presence is ephemeral in-memory single-worker server state (localhost-only, no auth/CRDT; concurrent edits last-write-win on reconciliation), assets are raster-only ≤10 MiB and not in snapshots; context-menu layout/labels/keyboard are VaultBoard's own, not pixel-identical. See repo `docs/widgets.md`, `docs/whiteboard-interactions.md`, `docs/context-menu.md`, `docs/collaboration.md`, and ADR 0010/0011 for behavior/limits.
- This guide lives in the vault; live configuration stays in OpenCode config and the T3 registry, and changes must be mirrored back here.

## Remove

1. Remove the `vaultboard` entry from the OpenCode config (`mcp.servers.vaultboard` or legacy `mcp.vaultboard`) and from the T3 registry via the T3 tool.
2. No daemon persists after stdin closes, but stop any stale `vaultboard_agent.py mcp` process if one was left running.
3. Confirm the `vaultboard_*` tools no longer appear in new sessions and remove the `MCPs/vaultboard/` entry from `INDEX.md` (run `python3 scripts/validate.py` from the vault root).
