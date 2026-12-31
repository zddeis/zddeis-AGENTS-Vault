# blender MCP

MCP bridge to a live Blender instance (`mcp-for-blender`, formerly `blender-mcp`), exposing live bpy scene creation/editing tools to agents.

## Scope and status

- Scope: project-local to `fps-test` for now (also reusable globally/per project).
- Live wiring:
  - OpenCode project config: `/home/zddeis/projects/fps-test/opencode.json` → `mcp.blender`.
  - T3 project MCP registry (`projectId` `50b144ec-7451-4c5a-9279-187a5fc53bba`, project `fps-test`) with the same command/env.

## Prerequisites

- Blender installed (on this host: Flatpak `org.blender.Blender`, Blender 5.3.0; CLI via `flatpak run org.blender.Blender`).
- Python `uv`/`uvx` (`/usr/bin/uvx`).
- Addon installed into Blender's user addons folder:
  `/home/zddeis/.var/app/org.blender.Blender/config/blender/5.3/scripts/addons/blender_mcp.py`
  via `uvx --from mcp-for-blender mcp-for-blender install-addon --addons-dir <that dir>`,
  and enabled once in Blender preferences (`bpy.ops.preferences.addon_enable(module='blender_mcp')`, saved userpref).
- Blender GUI running (addon auto-starts its socket server on `localhost:9876` when UI is up; background mode does not serve).

## Wiring

```jsonc
// OpenCode project config (legacy mcp shape; keep existing entries)
{
  "mcp": {
    "blender": {
      "type": "local",
      "command": ["/usr/bin/uvx", "--from", "mcp-for-blender", "mcp-for-blender"],
      "environment": {
        "BLENDER_HOST": "localhost",
        "BLENDER_PORT": "9876"
      },
      "enabled": true,
      "timeout": 120000
    }
  }
}
```

T3 registry (project-scoped; managed via T3 MCP tool, not settings files):
- name: `blender`
- command: `/usr/bin/uvx`
- args: `--from mcp-for-blender mcp-for-blender`
- env: `BLENDER_HOST=localhost`, `BLENDER_PORT=9876`

## Verify

```sh
ss -tlnp | grep 9876
flatpak run org.blender.Blender --background --python-expr "import bpy; print('ADDON', 'blender_mcp' in bpy.context.preferences.addons)"
```

Then call the MCP tools: `get_addon_status` (reports Blender version/addon protocol) and `get_scene_info`
(returns active scene/objects). `execute_blender_code` should run `import bpy; ...` in the live GUI.

## Caveats

- Blender GUI must stay open; if it exits, MCP calls fail until relaunched.
- The addon listens only on loopback (`localhost:9876`) by default; non-loopback binding requires explicit opt-in in addon preferences.
- `uvx` downloads/caches the `mcp-for-blender` Python package on first launch.
- The addon includes optional paid generation providers (Tripo/Meshy/etc.); local modeling via `bpy` does not need API keys.

## Remove

1. Remove `blender` from project `opencode.json` and from the T3 project MCP registry.
2. Quit Blender (stops the `9876` listener); optionally disable/remove `blender_mcp` addon from Blender addons/preferences.
3. Delete this guide and its `INDEX.md` entry; run `python3 scripts/validate.py`.
