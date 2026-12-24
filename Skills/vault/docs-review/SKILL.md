---
name: Docs Structure Review
description: Review a project's vault documentation profile against the project documentation guide, report structure/accuracy/scale findings, and recommend whether to keep, expand, promote, or refactor it. Use when the user asks to review/audit project docs or decide the next documentation step.
---

# Docs Structure Review

Read-only review skill for personal project documentation under `Docs/projects/`.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — canonical documentation architecture, scale tiers, and rules.
- `Docs/README.md` — Docs contract (single-file vs folder profiles, style/tool docs, local-only rules).
- The project's profile: `Docs/projects/<Project>.md` or `Docs/projects/<Project>/README.md` (and linked files).
- The project's `AGENTS.md` / README / actual code layout only as needed to verify accuracy.
- `Docs/projects/_TEMPLATE.md` / `_TEMPLATE/`.

## Process

1. Locate the profile. If missing, report that and recommend creating one (per `rule-project-docs`) rather than creating it unasked.
2. Read the profile and every file it links/contains. Note line counts, headings, links, and metadata.
3. Review against the guide:
   - **Entry point:** `README.md` exists, is short/scannable, states path/status/purpose, quick commands, doc map, vault usage.
   - **Accuracy:** paths, stack, commands, status, links match reality; no stale/conflicting/duplicated facts.
   - **Scale:** single file still small enough vs >~150–250 lines or hard to scan; folder split by topic when needed; `architecture/` split by subsystem if large.
   - **Layers:** only real content exists (`architecture`, `conventions`, `workflows`, `how-to`, `reference`, `decisions`, `runbooks`, `releases`); flag missing high-value layer or empty/unneeded folders.
   - **Hygiene:** broken links, naming (`<Project>.md` or `<Project>/README.md`), no secrets, `Style:` / `Tool docs:` / `MCPs:` references current, decisions immutable (superseded not edited).
4. Output:
   - **Verdict:** OK / Expand / Promote / Refactor / Fix (primary recommendation).
   - **Findings:** concise list by severity with file references.
   - **Recommended next action:** exact promotion/refactor steps or "leave as is".
5. Do not modify files unless the user explicitly asks; if changes seem needed, ask whether to apply them (for promotion/refactor, point to `docs-promote` / `docs-refactor` skills).
