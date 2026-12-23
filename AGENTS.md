# Global Agent Rules — zddeis-AGENTS-Vault

Vault root: `/home/zddeis/projects/zddeis-AGENTS-Vault` (`~/projects/zddeis-AGENTS-Vault`; the directory containing `vault.json`).

- **"the vault" always means this repository.** Whenever the user says "the vault", treat `/home/zddeis/projects/zddeis-AGENTS-Vault` as the target/working project (even if the current project folder is elsewhere), unless they explicitly say otherwise.
- This vault is the single source of truth for cross-project skills, rules, docs, and MCP connection guides.
- **Any MCP added, changed, or removed for any project** must also get its setup guide added/changed/removed in `MCPs/<id>/SETUP.md` and its `INDEX.md` entry updated, following `MCPs/README.md` — even if the user only asked to configure the MCP in the current project, unless they explicitly say not to. Live config stays in OpenCode/project/T3; the vault gets the reproducible setup guide.
- Load the `agent-vault` skill before adding, changing, removing, or importing anything in the vault or its wiring.
- Start discovery from `~/projects/zddeis-AGENTS-Vault/INDEX.md`; machine-readable sections and wiring live in `vault.json`.
- Always-on global content comes from this vault:
  - this file via the `~/.config/opencode/AGENTS.md` symlink
  - `Rules/rule-*.md` and `Docs/cross-project/*.md` via `instructions` in `~/.config/opencode/opencode.json`
  - `Skills/` via `skills` in `~/.config/opencode/opencode.json`
- Project-specific reference docs live in `Docs/projects/<Project>.md`. They are not auto-loaded globally; read the matching project profile when working in that project. If a project needs its profile loaded automatically, add its vault path to that project's `opencode.json` `instructions`.
- Live configuration (OpenCode config, T3 MCP registry, tokens/secrets) is not stored in the vault. Vault MCP docs are reproducible setup guides; inspect and verify live state before changing it.
- After vault changes, run `python3 scripts/validate.py` (or `./bootstrap.sh` when wiring changed).
