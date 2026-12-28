---
name: Docs Refactor
description: Refactor a project's vault documentation for accuracy, links, duplication, stale/conflicting content, clarity, and scannability without tiers or a prescribed structure. Use when project docs are outdated, duplicated, disorganized, or need a cleanup pass.
---

# Docs Refactor

Refactor/cleanup skill for personal project documentation under `Docs/projects/`. **No tiers and no intended structure** — improve the docs' accuracy and usefulness in whatever file/folder layout the project uses.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — free-form docs guidance (no tiers/structure requirements).
- `Docs/README.md` — Docs contract.
- The project's profile (single file or all markdown under `Docs/projects/<Project>/`); project `AGENTS.md`/README only to verify accuracy.

## Refactor targets

- **Accuracy:** stale paths, commands, status, links, stack notes; contradictions/duplicates → one source of truth + links.
- **Clarity/organization:** make content easy to find and scan; merge overlapping files, split bloated files, or move/rename files when it helps — no required filenames/folders/tree; use `docs-promote` for a larger restructure if needed.
- **Links:** relative/valid links, updated references, no stale anchors or moved-file links.
- **Hygiene:** remove obsolete/placeholder content after confirmation; no secrets; mark generated content; keep optional `Style:` / `Tool docs:` / `MCPs:` references current when present.
- **No tier/template compliance:** never flag missing `architecture.md`/`workflows.md`/etc. or a missing canonical tree; judge by the project's actual docs needs.

## Workflow

1. Inventory the docs: files, headings, links, duplicates, missing/stale references. Verify facts against the project when feasible.
2. Propose a concise cleanup plan (edits/renames/splits/merges/deletions); ask before destructive or large changes when ambiguous.
3. Apply edits preserving all useful information; update every link and any project `opencode.json` / `AGENTS.md` references.
4. Verify links, paths, and accuracy; run `python3 scripts/validate.py`.
5. Report a before → after summary and verification; do not commit unless explicitly asked.
