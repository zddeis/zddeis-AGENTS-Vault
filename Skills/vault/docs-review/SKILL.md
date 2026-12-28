---
name: Docs Review
description: Review a project's vault documentation for accuracy, usefulness, links, duplication, stale/conflicting content, and navigation fit — with no tiers or required structure. Reports findings and recommends whether to keep, refactor, restructure/expand, or fix. Use when the user asks to review/audit project docs.
---

# Docs Review

Read-only review skill for personal project documentation under `Docs/projects/`. **There are no tiers and no intended structure** — judge docs by whether they are accurate, findable, and useful, not by a template or scale level.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Docs/guides/project-documentation.md` — free-form docs guidance (no tiers/structure requirements).
- `Docs/README.md` — Docs contract (single-file or folder profiles, local-only rules).
- The project's profile (`Docs/projects/<Project>.md` or any markdown under `Docs/projects/<Project>/`).
- The project's `AGENTS.md` / README / actual code layout only as needed to verify accuracy.
- Optional starters: `Docs/projects/_TEMPLATE.md` / `_TEMPLATE/README.md` (not requirements).

## Process

1. Locate the profile. If missing, report that and recommend creating one (per `rule-project-docs`) rather than creating it unasked.
2. Read the profile and every markdown file it links/contains. Note headings, links, line counts, and metadata.
3. Review for quality (not structure compliance):
   - **Accuracy:** paths, stack, status, commands, config, links match the project; no stale/conflicting facts.
   - **Usefulness/coverage:** key purpose, setup/run/test commands, constraints/gotchas, and vault usage are present when relevant; no unexplained placeholders left over from templates.
   - **Navigation/scannability:** readers/agents can find what they need; headings and links make sense; an index/README exists only if it genuinely helps; long or hard-to-scan files may benefit from splitting/merging.
   - **Duplication/consistency:** one source of truth; consistent terminology and links; no empty or obsolete files.
   - **Hygiene:** broken links, secrets, stale references, generated content marked, local-only boundaries respected.
4. Output:
   - **Verdict:** OK / Needs cleanup (refactor) / Needs restructure (promote/expand) / Missing.
   - **Findings:** concise list by severity with file references; no findings against a preferred tree/names/tiers.
   - **Recommended next action:** exact cleanup/restructure suggestions or "leave as is".
5. Do not modify files unless the user explicitly asks; if changes are needed, ask whether to apply them (point to `docs-refactor` for cleanup or `docs-promote` for restructuring/expansion; both are tier-free).
