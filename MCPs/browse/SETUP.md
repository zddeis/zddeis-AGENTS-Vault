# browse MCP

Global local-stdio MCP server that provides browser automation tools (and the `browse:browse` MCP skill).

## Scope and status

- Scope: global (available in all OpenCode projects/sessions).
- Live config: `~/.config/opencode/opencode.json` → `mcp.servers.browse` (V2 shape).
- Server implementation: `/home/zddeis/.local/bin/browse` (MCP subcommand).

## Prerequisites

- `/home/zddeis/.local/bin/browse` exists and is executable.
- Runtime auto-update is enabled through `OPENCODE_BROWSER_RUNTIME=auto-update`.

## Wiring (global OpenCode)

```jsonc
{
  "mcp": {
    "servers": {
      "browse": {
        "type": "local",
        "command": ["/home/zddeis/.local/bin/browse", "mcp"],
        "cwd": "/home/zddeis",
        "pool": true,
        "environment": {
          "OPENCODE_BROWSER_RUNTIME": "auto-update"
        }
      }
    }
  }
}
```

## Verify

- Reload OpenCode if the config changed; browse tools and the `browse:browse` skill should be advertised in a new session/turn.
- Exercise a browse tool in Code Mode (e.g. list browser tabs) before relying on it.

## Caveats

- The `browse` server pools its connection and owns browser tabs; close tabs opened for a task when done unless the user wants them kept.

## Remove

1. Remove the `browse` entry from `mcp.servers` in `~/.config/opencode/opencode.json`.
2. Optionally stop any remaining `/home/zddeis/.local/bin/browse mcp` process.
3. Confirm browse tools/`browse:browse` no longer appear.
