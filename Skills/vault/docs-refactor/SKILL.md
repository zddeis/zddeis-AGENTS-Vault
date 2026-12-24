---
name: Docs Refactor
description: Refactor a project's vault documentation for structure, accuracy, links, duplication, stale/conflicting content, naming, and scannability without losing information. Use when project docs are disorganized, outdated, duplicated, overly long, or need a cleanup pass.
---

# Docs Refactor

Refactor/cleanup skill for personal project documentation under `Docs/projects/`.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — canonical structure/rules (one topic per file, split thresholds, immutable decisions).
- `Docs/README.md` — Docs contract.
- The project's profile and every linked file; project `AGENTS.md`/README only to verify accuracy.

## Refactor targets

- **Accuracy:** stale paths, commands, status, links, stack notes; contradictions/duplicates → one source of truth + links.
- **Organization:** move content into the right topic file (`architecture`, `conventions`, `workflows`, `reference`, `how-to`, `runbooks`, `releases`); keep `README.md` as a short overview/index.
- **Size/scannability:** shorten bloated README/sections; split only when > ~150–250 lines or hard to scan; merge tiny overlapping files.
- **Naming/links:** standard filenames; relative/valid links; consistent terminology/paths.
- **Hygiene:** remove obsolete content after confirmation; no secrets; preserve accepted decision records (supersede with a new decision instead of rewriting history); keep `Style:` / `Tool docs:` / `MCPs:` references current.
- **Scale fit:** if a refactor implies moving to the next tier, use `docs-promote` instead.

## Workflow

1. Inventory the docs: files, line counts, headings, links, duplicates, missing references. Verify facts against the project when feasible.
2. Propose a concise refactor plan (renames/splits/merges/deletions); ask before destructive or large restructures when ambiguous.
3. Apply edits preserving all useful information; update every link and any project `opencode.json` / `AGENTS.md` references.
4. Verify links, paths, and accuracy; run `python3 scripts/validate.py`.
5. Report a before → after summary and verification; do not commit unless explicitly asked.
