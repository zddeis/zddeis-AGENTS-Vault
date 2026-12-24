---
name: Docs Promote
description: Promote a project's vault documentation to the next scale tier — single file to folder, add architecture/conventions/workflows, split long files into indexed folders, or add reference/decisions/runbooks only when real content exists. Use when project docs outgrow their current structure or the user asks to promote docs.
---

# Docs Promote

Promote project documentation under `Docs/projects/` to the next scale tier without losing content.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — canonical tree, scale tiers, splitting rules.
- `Docs/README.md` — Docs contract.
- `Docs/projects/_TEMPLATE.md` and `Docs/projects/_TEMPLATE/` — target templates.
- Current profile (`Docs/projects/<Project>.md` or `<Project>/README.md`) and linked files.

## Promotion triggers

- **Single file → folder:** file exceeds ~150–250 lines, is hard to scan, or covers multiple distinct areas.
- **Flat topic file → topic folder:** e.g. `architecture.md` > ~150–250 lines or multiple subsystems → `architecture/README.md` (index) + subsystem files.
- **Add layers only when content exists:** `how-to/`, `reference/`, `decisions/`, `runbooks/`, `releases/`, `tutorials/`. Never create empty scaffold folders just to fill the tree.
- Always keep `README.md` as the single entry point and index linking everything.

## Workflow

1. If unsure whether to promote, run the `docs-review` skill first.
2. Read the existing profile and outline the target structure:
   - single-file → `Docs/projects/<Project>/README.md` (overview/index) + extract sections into `architecture.md`, `conventions.md`, `workflows.md` as needed.
   - split a long topic file into `topic/README.md` + topic files.
   - add deeper layer only if real content supports it.
3. Preserve all existing content; move/adapt it into the target files (no loss). Keep `README.md` short; move details into linked files.
4. Copy/adapt the relevant template files from `Docs/projects/_TEMPLATE/`; keep standard filenames.
5. Update all links and references (inside docs, project `AGENTS.md` / `opencode.json` `instructions` paths if they pointed at the old file/folder). Remove the old single file after the new structure is verified (or move it during promotion).
6. Do not add personal project profiles to the tracked vault `INDEX.md` unless the user asks (personal profiles are local-only/gitignored).
7. Verify with `python3 scripts/validate.py`, check links/paths, and report the before → after file map.

## Rules

- No content loss; no secrets; no empty folders.
- Follow the style/tool/MCP reference fields already in the profile.
- Do not commit unless the user explicitly asks.
