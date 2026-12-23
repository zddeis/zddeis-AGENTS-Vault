# MCPs

Catalogue of MCP connection setup guides and reproducible wiring recipes.

**Mirroring rule:** whenever an agent adds, changes, or removes an MCP for any project, it must also add/change/remove `MCPs/<id>/SETUP.md` here and update `INDEX.md`, unless the user explicitly says not to. This applies even when the user only asks to set up the MCP in the current project. Live config stays in OpenCode/project/T3; the vault stores the guide only (no secrets).

## Contract

- One folder per MCP: `MCPs/<id>/SETUP.md` (`id` = lowercase kebab-case slug matching the live server name where practical).
- A guide must cover: purpose, scope (global or project), prerequisites, exact OpenCode wiring (global or project `opencode.json`), T3 registry wiring if used, verification steps, side effects/caveats, and removal steps.
- The vault is documentation only for MCPs: live config stays in OpenCode config / T3 registry, and secrets stay out of the vault (use env placeholders like `${VAR}` or T3 secret references; never paste tokens).
- Update `INDEX.md` when adding/removing/renaming an MCP guide.

## Add an MCP guide

1. Create `MCPs/<id>/SETUP.md` using the template in `Skills/vault/agent-vault/references/templates.md`.
2. Add the item to `INDEX.md`.
3. Wire live config (OpenCode global or project `opencode.json`, and T3 registry if applicable), then verify the real MCP tools/behavior.
4. Run `python3 scripts/validate.py`.

## Change an MCP guide

1. Edit `SETUP.md` and any live wiring it describes.
2. Re-run the guide's verification steps.
3. Run `python3 scripts/validate.py`.

## Remove an MCP guide

1. Unwire live config first (OpenCode global/project config, T3 registry entry, stop/clean any stale processes).
2. Delete `MCPs/<id>/`, update `INDEX.md`.
3. Run `python3 scripts/validate.py`.

Detailed workflows and wiring mechanics: `Skills/vault/agent-vault/references/workflows.md` and `Skills/vault/agent-vault/references/wiring.md`.
