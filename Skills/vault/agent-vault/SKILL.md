---
name: Agent Vault
description: Manage the cross-project zddeis-AGENTS-Vault: add, change, remove, or import skills, rules, docs, MCP connection guides, and sections; keep INDEX.md/vault.json accurate; and wire/validate the vault. Use whenever the user says "the vault", works on the zddeis-AGENTS-Vault repository, or asks to add/change/remove any MCP connection in any project (mirroring it into MCPs/<id>/SETUP.md).
---

# Agent Vault

Vault root: `~/projects/zddeis-AGENTS-Vault`

Use this skill whenever a task touches the vault or cross-project agent setup: adding/editing/removing/importing a skill, rule, doc, MCP connection guide, or section; changing what is loaded globally; or wiring a project to vault content.

## Read first

1. `INDEX.md` — what exists, where, and how it is activated.
2. `vault.json` — machine-readable sections and global wiring.
3. The contract for the affected section:
   - Rules → `Rules/README.md`
   - Docs → `Docs/README.md`
   - MCPs → `MCPs/README.md`
   - Skills → `INDEX.md` and existing `Skills/**/SKILL.md` files (grouped: `Skills/vault/` vault-owned/meta + `agent-panels`, `external/` imported, `personal/` user-authored)

## Vault rules

- The vault is the source of truth for reusable cross-project knowledge. Do not copy vault content into project files unless the project needs a local override.
- Keep always-loaded content small and high-signal: `AGENTS.md`, `Rules/rule-*.md`, `Docs/cross-project/*.md`. Everything else is on-demand.
- Never store secrets, tokens, or credentials in the vault. MCP docs use placeholders and name where secrets live.
- Update `INDEX.md` and `vault.json` in the same change whenever items, sections, or wiring change.
- **MCP mirroring rule:** when adding/changing/removing an MCP for any project, always also add/update/remove `MCPs/<id>/SETUP.md` and its `INDEX.md` entry (unless the user explicitly says not to). Live config goes to the project/global OpenCode config and T3 registry; the vault gets only the setup guide, never secrets.
- Do not hand-edit `~/.config/opencode/AGENTS.md` or the vault-managed entries in `~/.config/opencode/opencode.json`; change the vault and run the scripts.
- Do not claim anything works until verified: `scripts/validate.py` for structure/wiring, plus the real live check for MCPs/projects.

## Workflows

- Detailed workflows and checklists: `references/workflows.md`
- Templates: `references/templates.md`
- Wiring mechanics, precedence, and T3/OpenCode boundaries: `references/wiring.md`

Quick routing:
- Add/change/remove rule → edit `Rules/rule-*.md`; update `INDEX.md`; run `python3 scripts/validate.py`.
- Add/change/remove doc → follow `Docs/README.md`; update `INDEX.md`; validate.
- Add/change/remove skill → choose category: vault-owned skills in `Skills/vault/<id>/` (e.g. `agent-vault`, `agent-panels`); imported/third-party skills in `Skills/external/<id>/`; user-authored skills in `Skills/personal/<id>/`; each needs `SKILL.md` (lowercase kebab ID, frontmatter `name` + `description`); update `INDEX.md`; validate.
- Panels → load the `agent-panels` skill; follow `Panels/README.md` and `Panels/_TEMPLATE/`.
- Project docs → use `docs-import` (bring source docs into the vault in any single-file/folder layout), `docs-review` (accuracy/usefulness/navigation audit), `docs-promote` (restructure/expand when the current layout stops fitting; no tiers), `docs-refactor` (cleanup/accuracy/links).
- Tool / MCP discovery for a project → use `tool-mcp-finder` (check vault + live config, research current tools/MCPs, return ranked recommendation).
- Add/change/remove MCP guide → `MCPs/<id>/SETUP.md`; update `INDEX.md`; wire/verify live OpenCode + T3 config separately (see `references/wiring.md`).
- Add/change/remove a section or an item type → follow the section workflow in `references/workflows.md`.
- Import from a project or external source → follow the import workflow in `references/workflows.md`.

## Validate

Run from the vault root:

```sh
python3 scripts/validate.py      # structure, skills, contracts, MCP guides, wiring
python3 scripts/wire.py --check  # wiring only
./bootstrap.sh                   # wire global config + validate
```
