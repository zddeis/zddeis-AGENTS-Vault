# rea MCP

REA (Reverse Engineer Anything) local stdio MCP server from `morluto/rea` / npm `rea-agents`. It exposes reverse-engineering analyses (native binaries, JS/Electron, web, .NET, Android, firmware, runtime/network captures) through one MCP server backed by providers such as Ghidra, IDA, Hopper, Kuna, Frida.

## Scope and status

- Scope: reusable project-local (or global) MCP; currently configured in the `MxREA` and `fps-test` projects.
- Official sources: `https://github.com/morluto/rea`, `https://rea.tools`, npm `rea-agents`.
- MCP Registry name: `io.github.morluto/rea`.
- Latest npm release at time of writing: `7.2.0` (pinned versions are recommended).
- Current on this machine: `/home/zddeis/projects/MxREA/opencode.json` and `/home/zddeis/projects/fps-test/opencode.json` → `mcp.rea`, pinned to `rea-agents@6.8.0`; npx cache at `/home/zddeis/.npm/_npx/da7caeae9db9c589/node_modules/rea-agents`; T3 project-scoped registry entry `rea` configured for both projects.
- There is only **one** MCP server in the REA repo (`rea`); other tools are providers/CLI commands, not separate MCP servers.

## Prerequisites

- Node.js at a REA-supported version with `npx` (check `npm view rea-agents engines` for the pinned release's exact range).
- Optional native-analysis provider if using deep binary analysis; this machine has:
  - Ghidra: `GHIDRA_INSTALL_DIR=/home/zddeis/tools/ghidra_12.1.4_PUBLIC`
  - Java: `JAVA_HOME=/usr/lib/jvm/java-21-openjdk`
- Commercial providers (IDA, Hopper, JEB, etc.) require valid licenses; never store license keys in the vault.

## Wiring

Use an exact package version (recommended by REA). Project config example (`<project>/opencode.json`, legacy-compatible shape):

```json
{
  "mcp": {
    "rea": {
      "type": "local",
      "command": ["/usr/bin/npx", "-y", "rea-agents@6.8.0", "mcp"],
      "environment": {
        "GHIDRA_INSTALL_DIR": "/home/zddeis/tools/ghidra_12.1.4_PUBLIC",
        "JAVA_HOME": "/usr/lib/jvm/java-21-openjdk"
      },
      "enabled": true,
      "timeout": 450000
    }
  }
}
```

Global OpenCode V2 shape (if making it available to all projects):

```jsonc
{
  "mcp": {
    "servers": {
      "rea": {
        "type": "local",
        "command": ["/usr/bin/npx", "-y", "rea-agents@<version>", "mcp"],
        "environment": {
          "GHIDRA_INSTALL_DIR": "<ghidra-dir>",
          "JAVA_HOME": "<java-home>"
        },
        "enabled": true,
        "timeout": 450000
      }
    }
  }
}
```

T3 project registry (if used): name `rea`, command `/usr/bin/npx`, args `["-y", "rea-agents@<version>", "mcp"]`, env `GHIDRA_INSTALL_DIR` / `JAVA_HOME`; manage via T3 MCP tools (`t3_mcp_server_update`), not settings files.

Alternative: REA's guided setup (`npx rea-agents setup` from a trusted folder outside the analyzed project) can write/refresh agent registrations; review its plan before approving.

## Verify

- Reload OpenCode; the `rea` server should connect and advertise its tools (non-empty tool list).
- Run a real REA tool/investigation against a small known target and confirm evidence is returned.
- Check the pinned version: `npm view rea-agents version` for latest; your registration should pin the intended version explicitly.
- First tool call may be slower while `npx` resolves/caches the package.

## Caveats

- `npx -y rea-agents@<version>` resolves/downloads the package if not cached; the package is large (~200 MB unpacked), so startup can take time on first run.
- Update the pinned version deliberately and re-verify; don't use an unpinned `@latest` in persistent registrations.
- Native analysis depends on external tools/Ghidra setup and their licenses/terms; REA grants no license for commercial tools.
- REA performs local analysis; avoid analyzing untrusted targets without appropriate isolation.
- No vault secrets; provider paths are machine-specific.

## Remove

1. Remove `rea` from the project/global `opencode.json` and/or T3 project MCP registry.
2. Reload/restart; verify the REA tools are gone.
3. Optionally clear the npx cache (`~/.npm/_npx/...`) if reclaiming disk; no vault wiring changes needed.
