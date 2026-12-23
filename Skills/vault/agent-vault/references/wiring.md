# Wiring mechanics

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Global map

Managed from `vault.json` by `scripts/wire.py`:

| What | Location | Notes |
| --- | --- | --- |
| Global baseline | `~/.config/opencode/AGENTS.md` → symlink to `<vault>/AGENTS.md` | Loaded first in every session before project `AGENTS.md` |
| Skills source root | `~/.config/opencode/opencode.json` → `skills: ["~/projects/zddeis-AGENTS-Vault/Skills"]` | Discovers `Skills/<id>/SKILL.md`, nested grouping dirs `Skills/<category>/<id>/SKILL.md`, and flat `Skills/<id>.md` (avoided) |
| Always-on rules + cross-project docs | `~/.config/opencode/opencode.json` → `instructions: ["~/projects/zddeis-AGENTS-Vault/Rules/rule-*.md", "~/projects/zddeis-AGENTS-Vault/Docs/cross-project/*.md"]` | Globs; files load after all `AGENTS.md` files |

`scripts/wire.py` only replaces entries that live under the vault path in `skills` and `instructions`; all other keys/entries (including `mcp`) are preserved. It is idempotent and supports `--check`. Before writing changed config it backs up to `~/.config/opencode/opencode.json.bak`; it never deletes an existing real `AGENTS.md` (backs it up to `AGENTS.md.bak-<timestamp>`).

## OpenCode V2 loading facts

- Config/skills reload live when saved; no restart needed. `/reload` (TUI) forces a full reload.
- `instructions` entries may be local files/globs, `~/...`, absolute paths, or HTTP(S) URLs. Relative entries resolve from the active workspace, not the config file — always use `~/` or absolute for vault paths.
- Existing local instruction files reload on edit. **New files matching a glob load on the next config change/reload.**
- `AGENTS.md` load order: global (`~/.config/opencode/AGENTS.md`), then project `AGENTS.md` from home toward workspace; nested `AGENTS.md` files load as directories are explored. Configured `instructions` load after `AGENTS.md`.
- Skill precedence (low → high): built-ins → `.claude/skills` → `.agents/skills` → `~/.config/opencode/skills` → project `.opencode/skills` → explicit `skills` config entries.
  - The vault uses the explicit `skills` config entry, so its skills have the **highest** precedence and override same-ID project skills.
  - If project-local skills should override vault skills with the same ID, point the vault at a normal global source instead (e.g. symlink `~/.config/opencode/skills` → `<vault>/Skills`) and remove the `skills` config entry from `vault.json`.
- Project profiles under `Docs/projects/` are not global. Wire a project by adding `"instructions": ["~/projects/zddeis-AGENTS-Vault/Docs/projects/<Project>.md"]` to that project's `opencode.json`.

## Skill directory rules (OpenCode)

- Discovered forms: `<source>/<id>.md` (flat) or `<source>/<id>/SKILL.md` (nested; ID from directory).
- Files named `SKILL.md` can be nested in grouping directories, e.g. `skills/teams/release/SKILL.md` → ID `release`.
- Vault categories: `Skills/vault/` (vault-owned/meta: agent-vault, agent-panels), `Skills/external/` (imported/third-party), `Skills/personal/` (user-authored). Category folders are only grouping; the ID is the folder containing `SKILL.md`.
- A directory containing `SKILL.md` is one skill; OpenCode does not search inside it for more skills.
- Hidden files/dirs and `node_modules` are skipped; search stops six directories below the source root.
- Frontmatter: `name`, `description`; `description` is required to advertise the skill. `metadata.opencode/autoinvoke: false` hides it from auto-advertising (still loadable by ID).
- IDs are exact and case-sensitive; use lowercase kebab-case matching the directory.

## Live config boundaries

- **Vault**: declarative content + manifest + scripts. No secrets.
- **OpenCode global**: `~/.config/opencode/opencode.json` (MCP `browse`, vault `skills`/`instructions`). Edit via vault scripts for vault entries; preserve the rest.
- **OpenCode project**: `<project>/opencode.json` (project `instructions`, project MCPs like `roblox-studio`). The vault never mutates project repos automatically.
- **T3 Code registry**: separate from OpenCode config files. Use T3 MCP tools (`t3_mcp_server_update`, `t3_mcp_servers_read`) with `projectId` for project-scoped servers; never edit T3 `settings.json` directly. A working T3 MCP setup may exist in both T3 registry and project `opencode.json`; keep them consistent.
- **Secrets**: use env placeholders (`${VAR}`) in config, T3 secret references, or existing secure stores; never vault content.

## MCP config shapes

- Global `~/.config/opencode/opencode.json` uses V2: `"mcp": { "servers": { "<name>": {...} } }`.
- Some project files use the compatible legacy shape: `"mcp": { "<name>": {...} }`. Leave working existing shapes intact unless migrating deliberately and verifying.
- Local stdio server fields seen in this setup: `type: "local"`, `command: [..]` or `command` + `args`, `environment` / `env`, `cwd`, `enabled`, `timeout`, `pool`.

## Commands

```sh
cd ~/projects/zddeis-AGENTS-Vault
python3 scripts/wire.py             # apply wiring
python3 scripts/wire.py --check     # verify wiring without writing
python3 scripts/validate.py         # full structural + wiring validation
./bootstrap.sh                      # wire + validate
```
