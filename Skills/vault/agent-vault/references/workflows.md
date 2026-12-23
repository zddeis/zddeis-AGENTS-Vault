# Vault workflows

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Setup / re-wire / new machine

For full steps see `SETUP.md`. Short version:

1. Clone/copy the vault (recommended path `~/projects/zddeis-AGENTS-Vault`).
2. Run `./bootstrap.sh` from the vault root. It wires `~/.config/opencode/AGENTS.md` (symlink) and the vault `skills`/`instructions` entries in `~/.config/opencode/opencode.json`, preserving other keys, then validates.
3. Verify with `python3 scripts/wire.py --check`; reload OpenCode if needed and confirm `agent-vault` is advertised.
4. Recreate any MCP live configs from `MCPs/<id>/SETUP.md`; the vault never stores secrets or live MCP config.

## Preflight (all operations)

1. Read `INDEX.md` and the affected section contract (`Rules/README.md`, `Docs/README.md`, `MCPs/README.md`, or `INDEX.md` for Skills).
2. Check for existing references (`script_search`/grep in the vault; check project `AGENTS.md`/`opencode.json` if touching project wiring).
3. Make the change inside the vault; never edit global OpenCode vault-managed entries by hand.
4. Update `INDEX.md` (and `vault.json` if sections/wiring changed) in the same change.
5. Run `python3 scripts/wire.py` when global wiring changed (or `./bootstrap.sh`), then `python3 scripts/validate.py`.
6. For behavior claims, verify the real target: load the skill, run the MCP tool, read the config back.

## Rules

### Add a rule

1. Create `Rules/rule-<topic>.md` with short, normative bullets.
2. Add an entry under `## Rules` in `INDEX.md`.
3. Run `python3 scripts/validate.py`.
4. New files matching `Rules/rule-*.md` load on the next config change/reload; to apply immediately, trigger a config reload (e.g. `/reload` in TUI, `opencode reload`, or save a config change).

### Change a rule

1. Edit `Rules/rule-<topic>.md`; keep it concise.
2. Update `INDEX.md` only if the topic/purpose changed.
3. `python3 scripts/validate.py`.

### Remove a rule

1. Search the vault and project configs for references.
2. Delete the file; remove its `INDEX.md` entry.
3. `python3 scripts/validate.py` (reload config if it was loaded).

## Docs

### Add a cross-project doc (always loaded)

1. Create `Docs/cross-project/<topic>.md`; reference facts/conventions only.
2. Add an entry under `## Docs` → `### Cross-project` in `INDEX.md`.
3. `python3 scripts/validate.py`; reload config so the new glob match loads.

### Add/change a style doc (on demand)

1. Create/edit `Docs/styles/<style-id>.md` using `Docs/styles/_TEMPLATE.md` (tokens, typography, layout, components, CSS snippet, do/don't, usage prompt).
2. Add/update its entry under `## Docs` → `### Style docs` in `INDEX.md`.
3. `python3 scripts/validate.py`.

### Add/change a tool doc (on demand)

1. Create/edit under `Docs/tools/<tool>/` (`README.md` as overview + topic files like `build-and-install.md`).
2. Add/update entries under `## Docs` → `### Tools` in `INDEX.md`.
3. `python3 scripts/validate.py`.

### Add/change a shared guide (cross-project guide, on demand)

1. Create/edit `Docs/guides/<topic>.md`; use for reusable processes/structures/explanations that aren't project-specific.
2. Add/update its entry under `## Docs` → `### Guides` in `INDEX.md`.
3. `python3 scripts/validate.py`.

### Add/change a project profile (on demand)

See `Docs/guides/project-documentation.md` for the scaling architecture (single file → folder → large-project layers).

1. Choose the form based on project size:
   - **Small:** copy `Docs/projects/_TEMPLATE.md` → `Docs/projects/<Project>.md`.
   - **Larger:** copy `Docs/projects/_TEMPLATE/` → `Docs/projects/<Project>/`; keep `README.md` as the overview/index and add topic `.md` files (`architecture.md`, `conventions.md`, `workflows.md`, or more as needed). Link every topic file from `README.md`.
2. Fill in path, stack, commands, conventions, and vault usage; keep it factual.
3. Add/update the entry under `## Docs` → `### Projects` in `INDEX.md`, pointing to the entry point (`<Project>.md` or `<Project>/README.md`).
4. Optional auto-load in that project: add `"instructions"` to the project's `opencode.json` (preserve existing fields; use `~/` or absolute path):
   - single file: `~/projects/zddeis-AGENTS-Vault/Docs/projects/<Project>.md`
   - folder: `~/projects/zddeis-AGENTS-Vault/Docs/projects/<Project>/*.md` or list specific files.
5. `python3 scripts/validate.py`.

### Change/remove a doc

- Edit in place for changes; update `INDEX.md` if name/purpose changed.
- For removal: check references first (project profiles, skills, rules, project `opencode.json`), delete, remove from `INDEX.md`, validate.

## Skills

### Add a skill

1. Choose a unique lowercase kebab-case ID (`^[a-z0-9]+(-[a-z0-9]+)*$`, <= 64 chars), e.g. `my-skill`, and a category folder:
   - `Skills/vault/<id>/` — vault-owned skills (e.g. `agent-vault`, `agent-panels`).
   - `Skills/external/<id>/` — imported/third-party skills.
   - `Skills/personal/<id>/` — skills you author yourself.
   - New grouping categories are allowed (e.g. `Skills/<category>/<id>/SKILL.md`); they only organize files, and the ID stays the folder containing `SKILL.md`.
2. Create `Skills/<category>/<id>/SKILL.md` (or `Skills/<id>/SKILL.md` for a top-level skill):
   - YAML frontmatter with `name` and a clear `description` (this is how OpenCode advertises it).
   - Body: when to use, required reading, workflow, verification.
   - Optional `references/*.md`, `scripts/`, templates beside `SKILL.md`; paths inside the skill are relative to its directory. Supporting files load only when the skill tells the agent to read them.
3. Add the skill under `## Skills` in `INDEX.md` (grouped by category) with ID, location, and one-line purpose.
4. `python3 scripts/validate.py`; config reload/save if the new skill isn't advertised yet.
5. Verify discovery/loading in a fresh turn (`skill` tool by exact ID).

Do **not** place markdown files directly in `Skills/` root; they would be registered as flat skills. Do not nest extra skill folders inside a skill directory (the folder containing `SKILL.md` is not searched for more skills). Keep IDs unique across all categories. OpenCode only scans up to 6 levels below `Skills/`.

### Change a skill

1. Edit the skill's `SKILL.md` and supporting files (path shown in `INDEX.md`, e.g. `Skills/vault/<id>/`, `Skills/personal/<id>/`, or `Skills/external/<id>/`).
2. Keep ID/path stable unless intentionally renaming (then update `INDEX.md` and references).
3. Update `INDEX.md` if purpose/description changed; validate.

### Remove a skill

1. Search for references in vault docs/rules/other skills and project configs.
2. Delete the skill folder under its category (ask before removing if user-authored content or unsure).
3. Remove its `INDEX.md` entry.
4. `python3 scripts/validate.py`; verify it is no longer listed.

### Import a skill/docs from a project or external source

1. Locate the source; inspect its `SKILL.md`/docs, supporting files, and any hardcoded paths.
2. Decide destination:
   - External/third-party/project skill → `Skills/external/<id>/` (choose a non-conflicting ID; vault skills have highest skill precedence).
   - Skill you author/modify for yourself → `Skills/personal/<id>/`.
   - Shared reference → `Docs/cross-project/`.
   - Project-specific reference → `Docs/projects/<Project>.md` or `Docs/projects/<Project>/`.
   - MCP connection → `MCPs/<id>/SETUP.md` (guide only).
3. Copy content; adapt paths to the vault or `~/`; remove secrets/tokens and machine-specific credentials; keep external licenses/attribution.
4. If importing a project-local skill that lives in `.opencode/skills`, `.agents/skills`, or `.claude/skills`: do not delete the original unless the user explicitly approves; after verification, suggest removing the duplicate to avoid ID shadowing.
5. Update `INDEX.md`; update `vault.json` only if sections/wiring changed.
6. Run `python3 scripts/validate.py`; if wiring changed run `./bootstrap.sh`. Verify by loading the skill/reading the doc.
7. For MCP imports, also follow the MCP add/change workflow for live wiring.

## MCPs

### Add an MCP

> Applies to any MCP setup request in any project: always create the vault guide + `INDEX.md` entry too, unless the user explicitly says not to (live wiring stays in OpenCode/T3; the vault gets only the guide, no secrets). If the user asks to set up an MCP and the vault guide already exists, update it to match what was wired.

1. Create `MCPs/<id>/SETUP.md` from the template in `references/templates.md`; document purpose, scope, prerequisites, exact wiring, verification, caveats, removal.
2. Add to `INDEX.md`.
3. Wire live config:
   - OpenCode global: `~/.config/opencode/opencode.json` (`mcp.servers.<id>`; preserve existing `browse` entry and vault `skills`/`instructions`).
   - OpenCode project: project `opencode.json` (keep existing shape).
   - T3 project/environment registry where the agent runs: use T3 MCP management tools (`t3_mcp_server_update`, project-scoped with `projectId`); never edit T3 `settings.json`.
   - Secrets: use env placeholders or T3 secret references; never write tokens into the vault.
4. Reload/verify: call a real tool from the MCP and confirm expected behavior/side effects.
5. `python3 scripts/validate.py`.

### Change or remove an MCP

- Change `SETUP.md` and live config; re-verify. If a T3 registry entry exists, update it too.
- Remove: unwire live config first (OpenCode global/project + T3 registry), stop stale processes, then delete `MCPs/<id>/`, update `INDEX.md`, validate.

## Sections (categories)

Sections are top-level folders listed in `vault.json` → `sections`. Adding/removing/changing a section is like changing a plugin in a menu system.

### Add a section

1. Pick a clear top-level folder name (e.g. `Templates/`, `Playbooks/`).
2. Create the folder and a contract `README.md` (except `Skills/`, which must not have root markdown).
3. Add the section to `vault.json` → `sections`:
   - `description`, `path`, `activation` (`instructions`, `skills`, `on-demand`, etc.), optional `glob`, `contract`.
   - If it has always-on instructions, add its glob to `wiring.instructions`.
   - If it is a skill source root, add its path to `wiring.skills`.
4. Add a row under `## Sections` in `INDEX.md` and list initial items.
5. Run `./bootstrap.sh`; verify skill/doc discovery as applicable.

### Change a section

1. Rename folder/path or update contract/wiring in `vault.json` and `INDEX.md` in the same change.
2. Run `./bootstrap.sh` (rewrites vault-managed entries in global config; preserves unrelated entries).
3. Validate and verify the new activation.

### Remove a section

1. Confirm with the user if the section contains user-authored content.
2. Remove its `vault.json` entry and `INDEX.md` row, remove its glob/path from `wiring` if any.
3. Run `./bootstrap.sh` (removes stale vault-managed entries), then delete/archive the folder.
4. Validate and verify the content is no longer loaded.

## Rollback

- `scripts/wire.py` backs up the previous global config to `~/.config/opencode/opencode.json.bak` before changing it, and renames a non-symlink `AGENTS.md` to `AGENTS.md.bak-<timestamp>` instead of deleting it.
- To unwire the vault manually: restore the backup, remove the `~/.config/opencode/AGENTS.md` symlink, then reload.
