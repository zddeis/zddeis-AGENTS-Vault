---
name: Docs Import
description: Import a project's documentation into the vault — read all importable project docs (README, AGENTS.md, docs/**, architecture, decisions, runbooks), translate them into a profile under Docs/projects/<Project>.md or Docs/projects/<Project>/ with no tiers or required structure. Use when the user asks to import or copy a project's docs into the vault.
---

# Docs Import

Import a source project's documentation into personal vault docs under `Docs/projects/`.

**No tiers and no intended structure:** choose a single file or folder layout based on what the content naturally needs; there is no L0/L1/L2 assessment or standard target layout.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — free-form docs guidance (no tiers/structure requirements).
- `Docs/README.md` — Docs contract (local-only profiles, dashboard discovery).
- `Docs/projects/_TEMPLATE.md` / `Docs/projects/_TEMPLATE/README.md` — optional starting points only.
- `Skills/vault/docs-review/SKILL.md`, `docs-promote/SKILL.md`, `docs-refactor/SKILL.md`.
- Source project: `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `docs/**`, and any architecture/reference/decision/runbook/release markdown.

## Workflow

1. **Locate source:** resolve the project path (user-provided or current workspace). Confirm it exists; if the source project has no docs, say so and propose a small profile from its README/AGENTS/code layout instead of importing nothing.
2. **Read everything importable:** walk the project's markdown docs (README, AGENTS/CONTRIBUTING, docs/**, nested topic files, decisions, runbooks, releases, API/reference docs). Track a source inventory. Skip `.git/`, `node_modules/`, build/dist/generated output, binaries/large assets, `.env`, credentials/tokens, secrets.
3. **Choose a layout from the content (not a tier):**
   - **Single file** `Docs/projects/<Project>.md` when the docs fit naturally in one profile.
   - **Folder** `Docs/projects/<Project>/` with any files/subfolders/names that fit when content benefits from separate topics or follows the source's structure. No required `README.md` or specific filenames/folders; add only files with real content.
   - Report the chosen layout and brief rationale. Ask before overwriting an existing profile or when the layout choice is ambiguous/substantial.
4. **Translate into the vault:**
   - Preserve all useful information; reorganize/normalize headings/topic names only where it improves clarity (you may keep source filenames/topics; there is no standard filename set).
   - Rewrite relative links so they work inside the vault; link to original source paths where content stays in the project.
   - Add provenance at the top of the main profile file:
     ```markdown
     > Source: `<project path>` @ `<git commit or date>`
     > Imported: <YYYY-MM-DD>
     ```
   - Optionally include `Style:` / `Tool docs:` / `MCPs:` references when known, and an optional source map (e.g. `source-map.md`) if it helps track source → vault targets.
5. **Privacy / scope:**
   - Personal project profiles are local-only and gitignored; do **not** add project names to tracked `INDEX.md` unless the user explicitly asks. The dashboard discovers `Docs/projects/` automatically.
   - Never copy secrets, credentials, tokens, env files, or sensitive data; skip and report them.
   - Do not modify or move the source project's docs; import is a copy/translation (unless the user asks to migrate/remove source docs).
6. **Verify & report:**
   - Check links/paths, run `python3 scripts/validate.py`, and mention dashboard auto-discovery if relevant.
   - Report: source inventory, chosen layout + rationale, source → target file map, anything skipped/redacted, and follow-ups.
   - If a profile already exists, compare first and ask whether to merge/update, restructure (`docs-promote`), or clean up (`docs-refactor`) instead of silently overwriting.

## Rules

- Do not commit unless the user explicitly asks (per `Rules/rule-no-commits.md`).
- Do not copy secrets or generated/binary artifacts.
- Do not lose useful documentation content during translation.
- No tiers, no required filenames/folders, no prescribed target structure.
- After import, later changes use `docs-review` / `docs-promote` (restructure/expand) / `docs-refactor`.
