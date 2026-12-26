---
name: Git Commit
description: Commit the current project repository's changes (not the vault — use git-vault-commit for that) using the vault's Git rules and commit-message format. When invoked, inspect status/diff, exclude secrets/local-only/generated files, run the project's relevant checks, stage intended files, write a <type>(<scope>): summary + Why/What/Check message, create the commit, and report the hash. Does not push or rewrite history.
---

# Git Commit

Invoking this skill is the user's explicit request to create a commit in the **current project repository** (not the vault — use `git-vault-commit` for the vault; this is still fine when the current repo is the vault, but the vault-specific skill enforces vault paths/validation). **Commit only — do not push.**

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Rules/rule-no-commits.md`
- `Docs/tools/git/README.md`
- `Docs/tools/git/commit-messages.md` (required message format/types/scopes/examples)
- Project `AGENTS.md`, project profile if present, and its check/test commands.

## Workflow

1. **Inspect the repo before staging**
   - Resolve the repo root (`git rev-parse --show-toplevel`), note current branch/upstream, existing staged/unstaged changes:
     ```sh
     git status --short
     git branch --show-current
     git log --oneline --decorate -5
     git diff --stat
     git diff --staged --stat
     ```
   - Stop and report if a merge/rebase/cherry-pick is in progress or HEAD is detached unless the user confirms.
   - If there is nothing to commit, say so and stop.

2. **Review and select intended changes**
   - Review diffs (`git diff`, `git diff --staged`) and make sure the commit is one logical change.
   - Do not commit secrets/tokens/credentials/private keys, `.env`, local-only/gitignored files, build artifacts/generated output, or unrelated user changes.
   - Prefer explicit paths when staging (`git add -- <paths>`). Use `git add -A` only when every changed/untracked file in the repo is intended and safe.
   - If there are unrelated staged/unstaged changes, commit only the intended scope or ask the user; never silently discard or unstage someone else's work.
   - Check `git status --short` after staging and review `git diff --staged --stat`.

3. **Verify before committing**
   - Run the project's real lint/test/build checks relevant to the change.
   - For a vault change: `python3 scripts/validate.py` (must pass).
   - Also run `git diff --staged --check` for whitespace/conflict markers.
   - Record actual commands/results for the `Check:` line; if checks fail, fix them first (or report; do not commit broken work unchecked).
   - Do not use `--no-verify` / skip hooks unless the user explicitly asks.

4. **Write the commit message** (strict `Docs/tools/git/commit-messages.md`)
   ```text
   <type>(<scope>): <imperative summary>

   Why: <one-line reason>
   What:
   - <key change>
   - <key change>
   Check: <command> -> <result>
   ```
   - Subject: lowercase imperative verb, no trailing period, ≤ 72 chars.
   - Types: `feat`, `fix`, `docs`, `refactor`, `chore`, `test`, `perf`, `revert`.
   - Scope: project name/subsystem, or vault scopes (`rules`, `docs`, `guides`, `tools`, `skills`, `mcps`, `vault`, `git`); omit if none fits.
   - Body sections/bullets are optional when trivial, but include real `Check:` whenever a check was run. Focus on why/what, not diff noise.
   - Add `Refs:` or `BREAKING CHANGE: <description>` only when applicable.
   - Use a single-quoted heredoc (`git commit -F - <<'EOF' ... EOF`) to preserve formatting.

5. **Commit and verify**
   - Run `git commit` (no amend/rebase/reset/rewrite; create a new commit).
   - Verify: `git log -1 --stat --decorate` and `git status --short` / `git status -sb`.
   - If a hook fails, fix the issue and create a new commit attempt; do not bypass it silently.

6. **Report**
   - Commit hash + subject, files included, verification commands/results, and remaining unstaged/untracked files.
   - State that the commit was **not pushed** (use `git-commit-push` or ask for push).

## Rules

- Never commit secrets, credentials, env files, local-only/ignored docs/panels, or generated artifacts.
- Never push, force-push, amend, rebase, reset, filter history, or delete branches in this skill.
- One logical change per commit; leave unrelated changes uncommitted.
- Invoking the skill authorizes the commit; normal edits still do not auto-commit without it or an explicit user ask.
- Report actual results honestly; if blocked, stop and say why.
