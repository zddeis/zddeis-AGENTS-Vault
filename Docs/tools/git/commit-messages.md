# Git Commit Message Structure

Custom commit format for this vault and personal projects.

## Format

```text
<type>(<scope>): <imperative summary>

Why: <one-line reason>
What:
- <change>
- <change>
Check: <verification command or result>
```

- **Subject** is required. `(scope)`, body sections, and bullet lists are optional when they add value.
- Subject: lowercase imperative verb, no trailing period, ≤ 72 characters.
- Body: wrap around 72–100 chars; focus on *why* and *what*, not line-by-line diff noise.
- `Check:` records the real verification run (e.g. `python3 scripts/validate.py -> OK`).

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
| `revert` | reverting a previous commit |

## Scopes (suggested)

- Vault: `rules`, `docs`, `guides`, `tools`, `skills`, `mcps`, `vault`, `git`
- Other repos: project name or subsystem (e.g. `roadbuilder`, `render`, `ui`, `auth`)

Omit scope if none fits.

## Rules

- One logical change per commit.
- Never commit secrets or local-only/ignored files.
- Commit only when the user explicitly asks; push only when explicitly asked.
- Reference issues/decisions in `Refs:` or the body when relevant.
- Use `BREAKING CHANGE: <description>` (footer/body) when applicable.

## Examples

```text
docs(tools): add Git tool documentation

Why: Git workflow and commit format were undocumented.
What:
- add Docs/tools/git/README.md
- define commit message format in commit-messages.md
Check: python3 scripts/validate.py -> Validation OK
```

```text
feat(skills): add hello-test-skill

What:
- add Skills/personal/hello-test-skill/SKILL.md
- list under Skills -> personal in INDEX.md
Check: python3 scripts/validate.py -> Validation OK (8 skills)
```

```text
fix(mcps): correct roblox-studio wrapper path
```

```text
chore(vault): initialize zddeis-AGENTS-Vault
```
