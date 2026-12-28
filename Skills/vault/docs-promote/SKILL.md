---
name: Docs Restructure
description: Restructure or expand a project's vault documentation without tiers or a prescribed target structure — split, merge, move, rename, or add docs/files freely while preserving content and links. Use when the current layout no longer fits, docs need a single-file/folder change, or the user asks to reorganize or expand project docs (skill ID docs-promote).
---

# Docs Restructure (docs-promote)

Restructure/expand project documentation under `Docs/projects/` when the current layout stops fitting. **There are no tiers and no intended target structure** — this skill is not a promotion ladder; the goal is a clearer layout for the project's actual content.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — free-form docs guidance (no tiers/structure requirements).
- `Docs/README.md` — Docs contract.
- Current profile (`Docs/projects/<Project>.md` or any files under `Docs/projects/<Project>/`) and linked files.
- `Docs/projects/_TEMPLATE.md` / `_TEMPLATE/README.md` only as optional starters (do not force them).

## When to restructure/expand

- A file is long/hard to scan or covers unrelated topics → split it into any files/folders that fit.
- Several tiny/overlapping files → merge or group them.
- Single file needs its own folder, or a folder can be simpler as one file → convert freely.
- New content area needs a new file/folder (add only when real content exists; no empty scaffolds).
- Navigation needs an index/link section — use one only if it helps; no required `README.md` or filename set.

## Workflow

1. If unsure whether/what to change, run `docs-review` first (or include its checks).
2. Read the existing docs and outline a practical target layout based only on their content and the project's needs — no standard tree, tier, or required filenames. Ask before large/destructive reorganizations or ambiguous choices.
3. Move/split/merge/rename/add files freely while preserving all useful content; keep files reasonably scannable. No fixed filenames/folders are required; existing names are fine if they still make sense.
4. Update every internal link and external reference (project `AGENTS.md` / README / `opencode.json` `instructions` paths) that pointed at moved/renamed files. Delete old files only after replacements are verified.
5. Verify links/paths and run `python3 scripts/validate.py`.
6. Report a before → after file map and verification results.

## Rules

- No tiers (no L0/L1/L2, no small/medium/large level), no target template/structure, no content loss, no empty folders/files.
- Personal profiles are local-only/gitignored; don't add project names to tracked `INDEX.md` unless the user explicitly asks (follow `rule-project-docs.md` when creating profiles).
- No secrets; do not commit unless the user explicitly asks.
