# Pull Request Message Structure

Custom PR title/description format for this vault and personal projects.

## Format

```markdown
<type>(<scope>): <imperative summary>

## Why
<one or two sentences: problem, motivation, or context>

## What
- <grouped change / area>
- <grouped change / area>

## Checks
- `<command>` -> `<result>`

## Notes
- <breaking change, risk/rollback, follow-up, screenshot/link> (optional)
```

- **Title** is required. `(scope)` and the `## Notes` section are optional when they add value.
- Title: lowercase imperative verb, no trailing period, ≤ 72 characters.
- **Why** and **What** describe the whole branch/stack relative to its base, not a single commit.
- Group changes by theme or area; do not paste the raw commit list.
- **Checks** records real verification run on the branch (e.g. `python3 scripts/validate.py -> OK`). Say `Not run` when not run — never invent results.
- **Notes** covers breaking changes, risks/rollback, follow-ups, reviewer focus, screenshots, and issue/thread links.

## Types

| Type | Use for |
| --- | --- |
| `feat` | new feature, skill, doc section, capability |
| `fix` | bug fix or correction |
| `docs` | documentation-only changes |
| `refactor` | restructuring without behavior change |
| `chore` | maintenance, setup, deps, git bootstrap |
| `test` | tests/validation tooling only |
| `perf` | performance improvement |
| `revert` | reverting a previous change |

## Scopes (suggested)

- Vault: `rules`, `docs`, `guides`, `tools`, `skills`, `mcps`, `vault`, `git`
- Other repos: project name or subsystem (e.g. `roadbuilder`, `render`, `ui`, `auth`)

Omit scope if none fits.

## Rules

- One logical change per PR; if stacked, describe the layer this PR covers and link the others.
- Base the summary on the actual branch diff against the base branch.
- Never include secrets, tokens, credentials, or internal sensitive values.
- Open or update a PR only when the user explicitly asks.
- Keep description scannable; omit empty optional sections rather than padding them.
- Add `BREAKING CHANGE: <description>` in **Notes** when applicable.
- Reference issues/decisions/threads in **Notes** or a `Refs:` line when relevant.

## Examples

```markdown
feat(skills): add docs-import vault skill

## Why
Projects need a repeatable way to bring their docs into the vault in a free-form layout.

## What
- Add `Skills/vault/docs-import/SKILL.md` (inventory, single-file/folder layout choice, translation, provenance, optional source map)
- Wire `docs-import` into `INDEX.md`, the project-docs guide, and `agent-vault` routing

## Checks
- `python3 scripts/validate.py` -> Validation OK (13 skills)
```

```markdown
fix(ui): keep toolbar sticky on narrow screens

## Why
The toolbar scrolled out of view below 720px.

## What
- Adjust layout breakpoint and overflow handling

## Checks
- `npm test` -> 42 passed
- `npm run build` -> OK

## Notes
- Manual check on mobile viewport; no API changes
```

```markdown
docs(tools): add Git tool documentation
```

## In T3 Code

Paste this as the PR title/description instruction:

```text
Write the pull request title and description in this format:

<type>(<scope>): <imperative summary>

## Why
<problem, motivation, or context>

## What
- <grouped change by area or theme>
- <grouped change>

## Checks
- <real command -> actual result>

## Notes
- <breaking changes, risks, follow-ups, links> (optional)

Rules:
- Base the description on the actual branch diff against the base branch, not just the last commit.
- Title: lowercase imperative verb, no trailing period, max 72 characters.
- Types: feat, fix, docs, refactor, chore, test, perf, revert.
- Scope: project name or subsystem (vault scopes: rules, docs, guides, tools, skills, mcps, vault, git). Omit if none fits.
- Summarize changes by theme or area; do not paste the raw commit list.
- Include only checks actually run with their real results; write "Not run" if none.
- Omit empty optional sections and never pad with generic filler.
- Never include secrets, tokens, or credentials.
- Add `BREAKING CHANGE: <description>` in Notes only when actually breaking.
- Output only the PR title and description.
```
