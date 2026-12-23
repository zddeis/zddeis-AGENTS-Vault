---
name: Directory Strictness Map
description: Produce a directory tree of a target directory (defaults to the vault root) and label every directory Strict, Partially strict, or Fully open based on its governing guidelines, contracts, validators, and READMEs. Use when the user asks to map or label a directory structure by strictness.
---

# Directory Strictness Map

Read-only reporting skill: inspect a directory and label each directory by how strictly its structure is defined.

## Inputs

- **Target directory:** from the user's request (absolute, `~/...`, or relative to the current workspace). If the user gives none, default to the vault root `~/projects/zddeis-AGENTS-Vault`.
- If the user names a subdirectory (e.g. `Skills/`, `Docs/projects/`, or another project path), scope the tree to that directory while still consulting the governing docs above it.
- If the user explicitly overrides a label for a directory, honor the override and mark it `(user override)`.

## Label definitions

- **Strict** — exact layout, names, frontmatter, or required files are enforced by a validator/contract; violating them fails validation.
- **Partially strict** — entry files, names, registration, or wiring are defined/enforced or documented, while content/leaf/support files are flexible.
- **Fully open** — free-form content; no internal structure or naming rules beyond general guidance.

## Process

1. Resolve the target directory. If it does not exist, say so and stop.
2. Read the governing rules before labeling:
   - For the vault: `AGENTS.md`, `INDEX.md`, `vault.json`, `README.md`, relevant section `README.md` contracts, `Docs/guides/*.md`, and `scripts/validate.py` / `scripts/wire.py`.
   - For another project: look for `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, docs guides, lint/validator/CI config, and explicit schemas.
   - Base labels on what is actually enforced/documented, not assumptions.
3. Walk the target directory:
   - Skip `.git`, `node_modules`, `__pycache__`, and other generated directories.
   - In the vault, mark ignored local-only files as `(local-only, gitignored)` when noticed.
   - Include files as leaves; label every directory line.
4. Label each directory in its own scope, for example:
   - `Skills/` → Strict (validator enforces nested `SKILL.md`, IDs, frontmatter)
   - a skill directory → Partially strict (`SKILL.md` strict; support files open)
   - a skill `references/` dir → Fully open
   - `Rules/`, `MCPs/`, `Docs/guides/`, `Docs/tools/` → Partially strict (naming/entry/index enforced; content flexible)
   - `Docs/cross-project/` → Fully open
5. If no governing guideline applies to a directory, label it **Fully open** and note "no structural rules found" if relevant.

## Output format

- ASCII tree rooted at the target directory.
- Append `[Strict]`, `[Partially strict]`, or `[Fully open]` to every directory line.
- Mark local-only/gitignored files when visible.
- End with a short legend.
- Add 1–3 concise notes only for non-obvious labels or ambiguities.

Do not create, edit, or delete files while producing the map unless the user separately asks.
