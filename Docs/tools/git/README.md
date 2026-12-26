# Git

Shared tool documentation for Git usage across personal projects and this vault.

## Vault repository

- Repo root: `/home/zddeis/projects/zddeis-AGENTS-Vault` (branch `main`).
- Remote: `origin` → `https://github.com/zddeis/zddeis-AGENTS-Vault.git`.
- Local-only files stay untracked via `.gitignore`: personal project profiles (`Docs/projects/*` except templates) and cross-project docs (`Docs/cross-project/*`).
- Vault changes should pass `python3 scripts/validate.py` (or `./bootstrap.sh`) before commit.

## Commit message structure

See [commit-messages.md](commit-messages.md) for the required format, types, scopes, and examples.

Skills:
- Current project repo: `git-commit` (commit only), `git-commit-push` (commit + push), `git-pull` (safe pull).
- Vault repo (`~/projects/zddeis-AGENTS-Vault`): `git-vault-commit` (commit only), `git-vault-commit-push` (commit + push), `git-vault-pull` (safe pull + validate).

All follow this guide and the rules below.

Journal format:

```text
<type>(<scope>): <imperative summary>

Why: <reason, when not obvious>
What:
- <change>
- <change>
Check: <verification command/result>
```

(Only include `Why`/`What`/`Check` when they add useful information.)

## Pull request message structure

See [pull-request-messages.md](pull-request-messages.md) for the PR title/description format (whole-branch summary), rules, examples, and the T3 Code instruction.

## Rules

- **Commit only when the user explicitly asks.** Never auto-commit after edits.
- **Push only when the user explicitly asks.** Never force-push or rewrite published history without explicit approval.
- Do not commit secrets, tokens, credentials, local-only docs, or generated build artifacts.
- Keep commits atomic: one logical change per commit.
- Before commit: `git status --short`, `git diff --staged`, and run validation/tests relevant to the change.
- Never edit history (amend/rebase/reset/filter) unless explicitly asked; prefer new commits.

## Common commands

```sh
git status --short
git diff
git add <paths>                    # prefer explicit paths
git diff --staged
git commit                         # message per commit-messages.md
git log --oneline --decorate -10
git push -u origin main            # only when asked
```

Vault init/re-init workflow (only when asked): remove `.git` if requested, `git init -b main`, `git add -A`, initial commit `chore: initialize zddeis-AGENTS-Vault`.

## Recovering safely

- Unstaged edit: `git restore <file>` (only if user approves losing edits).
- Unstage: `git restore --staged <file>`.
- Fix last local commit message: `git commit --amend` (only before push and only when asked).
- Never run `git reset --hard`, `git clean -fd`, or history rewrites without explicit user approval.
