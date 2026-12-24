---
name: Docs Import
description: Import a project's documentation into the vault — read all importable project docs (README, AGENTS.md, docs/**, architecture, decisions, runbooks), assess the right documentation scale tier (L0 profile / L1 structured / L2 full snapshot), and translate them into Docs/projects/<Project>/ using the project documentation guide. Use when the user asks to import or copy a project's docs into the vault.
---

# Docs Import

Import a source project's documentation into personal vault docs at `Docs/projects/<Project>/`.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — canonical structure, scale tiers, splitting rules.
- `Docs/README.md` — Docs contract (local-only profiles, dashboard discovery).
- `Docs/projects/_TEMPLATE.md` and `Docs/projects/_TEMPLATE/` — target templates.
- `Skills/vault/docs-review/SKILL.md`, `docs-promote/SKILL.md`, `docs-refactor/SKILL.md`.
- Source project: `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `docs/**`, and any architecture/reference/decision/runbook/release markdown.

## Workflow

1. **Locate source:** resolve the project path (user-provided or current workspace). Confirm it exists; if the source project has no docs, say so and propose a minimal L0 profile from its README/AGENTS/code layout instead of importing nothing.
2. **Read everything importable:** walk the project's markdown docs (README, AGENTS/CONTRIBUTING, docs/**, nested topic files, decisions, runbooks, releases, API/reference docs). Track a source inventory. Skip `.git/`, `node_modules/`, build/dist/generated output, binaries/large assets, `.env`, credentials/tokens, secrets.
3. **Assess tier and choose the import scale:**
   - **L0 — Profile:** small / few docs → single `Docs/projects/<Project>.md` (path, status, purpose, stack, quick commands, conventions/gotchas, vault usage, links to source docs).
   - **L1 — Structured:** medium / several topics → folder `Docs/projects/<Project>/README.md` (overview/index) + `architecture.md`, `conventions.md`, `workflows.md` (only files with real content; link to source where duplication isn't needed).
   - **L2 — Snapshot:** large or full doc tree → folder with `README.md` index + translated `architecture/` (split by subsystem if large), `reference/`, `decisions/`, `runbooks/`, `releases/`, `how-to/`, etc.
   - Base tier on the total volume/topics of source docs using the guide's scale/splitting rules (roughly: one small file → L0; a handful of topics → L1; large tree/folders/many topics → L2; a sub-file > ~150–250 lines or multiple subsystems → split into its folder).
   - Report the chosen tier and one-line rationale. Ask the user before overwriting an existing imported profile or if the tier is ambiguous/substantial; otherwise proceed with the recommended tier.
4. **Translate to the vault structure:**
   - Preserve all useful information; reorganize/normalize headings and naming into the guide's standard filenames.
   - Rewrite relative links so they work inside the vault; link to original source paths where content stays in the project.
   - Add provenance at the top of the profile entry file:
     ```markdown
     > Source: `<project path>` @ `<git commit or date>`
     > Imported: <YYYY-MM-DD> · tier: L0|L1|L2
     ```
   - Add `Style:` / `Tool docs:` / `MCPs:` references in Vault usage when known from the project profile/setup.
   - For L1/L2, include a local `source-map.md` mapping source file → vault target (so future updates/drift are traceable).
5. **Privacy / scope:**
   - Personal project profiles are local-only and gitignored; do **not** add project names to tracked `INDEX.md` unless the user explicitly asks. The dashboard discovers `Docs/projects/` automatically.
   - Never copy secrets, credentials, tokens, env files, or sensitive data; skip and report them.
   - Do not modify or move the source project's docs; import is a copy/translation (unless the user asks to migrate/remove source docs).
6. **Verify & report:**
   - Check links/paths, run `python3 scripts/validate.py`, and mention dashboard auto-discovery if relevant.
   - Report: source inventory, chosen tier + rationale, source → target file map, anything skipped/redacted, and any follow-ups.
   - If a profile already exists, compare first and ask whether to merge/update, promote, or refactor instead of silently overwriting.

## Rules

- Do not commit unless the user explicitly asks (per `Rules/rule-no-commits.md`).
- Do not copy secrets or generated/binary artifacts.
- Do not lose useful documentation content during translation.
- After import, later growth/cleanup uses `docs-promote` / `docs-review` / `docs-refactor`.
