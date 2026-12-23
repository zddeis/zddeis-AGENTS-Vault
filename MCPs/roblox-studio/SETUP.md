# roblox-studio MCP

Bridges agents to a running Roblox Studio instance through `StudioMCP.exe`, using Wine/Vinegar.

## Scope and status

- Scope: project-local; configure per Roblox project as needed.
- Live wiring:
  - OpenCode project config: `<project>/opencode.json` → `mcp.roblox-studio` (legacy-compatible shape; keep it intact).
  - T3 project MCP registry (`projectId` of the chosen project) with the same command/env.
- No extra Wine window: the proxy runs in its own headless Wine prefix without the Studio prefix's virtual-desktop setting.

## How it works

- Running Studio retries a WebSocket connection to `ws://localhost:13469/studio`.
- `StudioMCP.exe` is a local stdio MCP proxy that also hosts that WebSocket server; Studio pushes its tool list and responds to tool calls.
- The wrapper resolves `StudioMCP.exe` from the currently running Studio version (or newest `version-*/StudioMCP.exe` fallback), then launches it with Wine in the dedicated prefix.

## Files

- Launcher: `/home/zddeis/.local/share/roblox-studio-mcp/run-mcp.sh`
- Dedicated Wine prefix: `/home/zddeis/.local/share/roblox-studio-mcp/prefix`
- Studio prefix (source of shared auth token/cache):
  `/home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/prefixes/studio`
- Auth/cache symlinks inside the dedicated prefix under `drive_c/users/zddeis/AppData/Local/Roblox/StudioMCP/`:
  - `auth.token` → Studio prefix's `.../Roblox/StudioMCP/auth.token`
  - `tools-cache.json` → Studio prefix's `.../Roblox/StudioMCP/tools-cache.json`
- Studio's Vinegar installation/versions:
  `/home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/versions/version-*/`

## Prerequisites

- Roblox Studio is installed and running under Vinegar, with Studio-side MCP enabled (Studio continuously attempts to connect to localhost:13469).
- Wine wrapper: `/home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/kombucha/bin/wine`.
- Dedicated prefix initialized once:

```sh
PREFIX=/home/zddeis/.local/share/roblox-studio-mcp/prefix
mkdir -p "$PREFIX"
WINEPREFIX="$PREFIX" WINEARCH=win64 WINEDLLOVERRIDES="mscoree,mshtml=" WINEDEBUG=-all \
  DISPLAY= WAYLAND_DISPLAY= \
  /home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/kombucha/bin/wineboot -i
mkdir -p "$PREFIX/drive_c/users/zddeis/AppData/Local/Roblox/StudioMCP"
SP=/home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/prefixes/studio/drive_c/users/zddeis/AppData/Local/Roblox/StudioMCP
ln -sfn "$SP/auth.token" "$PREFIX/drive_c/users/zddeis/AppData/Local/Roblox/StudioMCP/auth.token"
ln -sfn "$SP/tools-cache.json" "$PREFIX/drive_c/users/zddeis/AppData/Local/Roblox/StudioMCP/tools-cache.json"
```

## Wiring

OpenCode project config (`<project>/opencode.json`):

```json
{
  "mcp": {
    "roblox-studio": {
      "type": "local",
      "command": ["/home/zddeis/.local/share/roblox-studio-mcp/run-mcp.sh"],
      "environment": {
        "WINEPREFIX": "/home/zddeis/.local/share/roblox-studio-mcp/prefix"
      },
      "enabled": true,
      "timeout": 120000
    }
  }
}
```

T3 project MCP registry entry (chosen project, project-scoped):
- name: `roblox-studio`
- command: `/home/zddeis/.local/share/roblox-studio-mcp/run-mcp.sh`
- env: `WINEPREFIX=/home/zddeis/.local/share/roblox-studio-mcp/prefix`

Manage it through T3's MCP tool (`t3_mcp_server_update`), not by editing T3 settings files.

## Verify

```sh
ss -tlnp | grep 13469
```

- `list_roblox_studios` should return the open Studio instance (id, mode `Edit`/`Play`, optional place name).
- With Studio open, `hyprctl clients` should show only Studio's own `explorer.exe` "Wine Desktop" window — not a second one for the MCP proxy.

## Caveats

- If Studio is closed, the proxy still starts; `list_roblox_studios` returns an empty list until Studio reconnects (it retries every ~3s).
- If Studio regenerates the token, the symlink keeps both sides in sync.
- The wrapper tracks the Studio version automatically; do not hardcode a `version-*` path in MCP config.
- If port 13469 is held by a stale proxy, stop the stale `StudioMCP.exe`/`wineserver` for the dedicated prefix before restarting.

## Remove

1. Remove `roblox-studio` from the project `opencode.json` and from the T3 project MCP registry.
2. Kill remaining `StudioMCP.exe` / dedicated-prefix `wineserver` processes and confirm port 13469 is free.
3. Optionally remove `/home/zddeis/.local/share/roblox-studio-mcp/`.
