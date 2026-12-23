# Setup / re-wire runbook

Use this on a fresh machine, after cloning the vault, or after moving/renaming the vault folder.

## Prerequisites

- `bash` and `python3` (standard library only; no packages needed).
- OpenCode config directory `~/.config/opencode/` exists or will be created by the script.
- Vault cloned/copied anywhere; recommended path: `~/projects/zddeis-AGENTS-Vault`.

## Fresh machine / clone / fresh `git init`

```sh
# 1. Put the vault in place (clone, copy, or init locally)
cd ~/projects
# git clone <remote-url> zddeis-AGENTS-Vault
# or, if starting from a copy: cd zddeis-AGENTS-Vault && git init

# 2. Wire global OpenCode config + validate
cd ~/projects/zddeis-AGENTS-Vault
./bootstrap.sh

# 3. Verify
python3 scripts/wire.py --check
ls -l ~/.config/opencode/AGENTS.md    # should point to <vault>/AGENTS.md
cat ~/.config/opencode/opencode.json  # vault entries in skills/instructions; existing keys kept

# 4. Verify in OpenCode
# - config reloads live; /reload forces a reload if needed
# - agent-vault skill is advertised; AGENTS.md + Rules + Docs/cross-project are loaded
```

Optional first commit:

```sh
cd ~/projects/zddeis-AGENTS-Vault
git init
git add .
git commit -m "Initial zddeis-AGENTS-Vault setup"
```

Personal project profiles (`Docs/projects/*.md`, except `_TEMPLATE.md`) are gitignored and remain local to each machine. Create them from `Docs/projects/_TEMPLATE.md` as needed after cloning.

## What `./bootstrap.sh` does

1. `scripts/wire.py`
   - Creates/repairs `~/.config/opencode/AGENTS.md` → symlink to `<vault>/AGENTS.md`.
   - Adds/replaces vault-managed entries in `~/.config/opencode/opencode.json`:
     - `skills`: `~/projects/zddeis-AGENTS-Vault/Skills`
     - `instructions`: `~/projects/zddeis-AGENTS-Vault/Rules/rule-*.md` and `.../Docs/cross-project/*.md`
   - Preserves all other config keys (including `mcp`) and unrelated skills/instructions entries.
   - Backs up changed config to `~/.config/opencode/opencode.json.bak`; backs up any existing non-symlink `AGENTS.md` to `AGENTS.md.bak-<timestamp>`.
   - Idempotent; safe to rerun after moving/cloning the vault or editing `vault.json`.
2. `scripts/validate.py`
   - Checks sections, contracts, skill frontmatter/IDs, MCP guides, and global wiring.

## Moving / cloning elsewhere

- Scripts compute the vault path from their own location; no path edit is required to wire.
- If the vault is under `$HOME`, wiring uses `~/...`; otherwise absolute paths.
- Rerunning `./bootstrap.sh` replaces previous vault entries (even from an old location) and repoints the `AGENTS.md` symlink.
- `vault.json` → `vault` is informational only.
- Host-specific notes (`Docs/cross-project/environment.md`, `Docs/projects/*.md`, `MCPs/*/SETUP.md`) contain this machine's paths/usernames; update them for a new host as needed.

## What is NOT restored by wiring

- **MCP live configs/secrets**: recreate from `MCPs/<id>/SETUP.md`. `wire.py` preserves existing `mcp` config but does not add MCP servers. Global `browse` and project MCPs (e.g. `roblox-studio`) must be configured on the new machine, including T3's project registry where applicable.
- **Project-local skills/docs/configs**: copied/imported skill files live in `Skills/` and are wired automatically; project repos and their `AGENTS.md`/`opencode.json` stay with each project.
- **Tokens/auth**: never stored in the vault (e.g. Roblox Studio MCP auth token is symlinked from the Studio prefix on this host; recreate per its SETUP guide).

## Troubleshooting

- `wire.py` error parsing `opencode.json`: file must be strict JSON; fix comments/syntax first. Existing config is backed up as `opencode.json.bak`.
- New rules/docs not loading: files matching a glob load on the next config change/reload; edit/save config or use `/reload` (TUI) / `opencode reload`.
- `wire.py --check` nonzero: run `./bootstrap.sh`.
