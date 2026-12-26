---
name: Git Commit Push
description: Commit the current project repository's changes (not the vault — use git-vault-commit-push for that) using the vault's Git rules and commit-message format, then push the current branch to its remote. When invoked, inspect status/diff/upstream, exclude secrets/local-only/generated files, run the project's relevant checks, create the commit, push safely (no force/history rewrite), handle non-fast-forward by stopping, and verify the branch is synced.
---

# Git Commit Push

Invoking this skill is the user's explicit request to **commit and push** in the **current project repository** (not the vault — use `git-vault-commit-push` for the vault). Use `git-commit` rules/format and then push safely.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Rules/rule-no-commits.md`
- `Docs/tools/git/README.md`
- `Docs/tools/git/commit-messages.md` (required message format/types/scopes/examples)
- `Skills/vault/git-commit/SKILL.md` (full commit preparation workflow)
- Project `AGENTS.md`, project profile if present, and its check/test commands.

## Workflow

1. **Prepare and create the commit** (same as `git-commit`)
   - Inspect repo root, branch/upstream, `git status --short`, staged/unstaged stats, recent log, and diffs.
   - Stop/report if merge/rebase/cherry-pick in progress, detached HEAD, or nothing to commit.
   - Review changes for one logical commit; stage explicit intended paths; exclude secrets/tokens/`.env`, local-only/gitignored files, generated/build artifacts, and unrelated work.
   - Run real project checks; for vault run `python3 scripts/validate.py`; run `git diff --staged --check`.
   - Compose the message per `Docs/tools/git/commit-messages.md`:
     ```text
     <type>(<scope>): <imperative summary>

     Why: <one-line reason>
     What:
     - <key change>
     Check: <command> -> <result>
     ```
     Subject lowercase imperative, no trailing period, ≤ 72 chars; valid type/scope; real `Check:` results; optional sections only when useful.
   - Create a new commit (`git commit`); no amend/rebase/reset/rewrite; don't bypass hooks (`--no-verify`) unless explicitly asked.
   - Verify `git log -1 --stat --decorate`.

2. **Inspect remote and upstream before pushing**
   - Run and review:
     ```sh
     git branch --show-current
     git status -sb
     git remote -v
     git log --oneline --decorate -5
     ```
   - If the current branch has an upstream, check divergence (`git rev-list --left-right --count HEAD...@{u}`):
     - If local is behind/diverged from the remote, **stop and report**; do not force-push and do not rebase/reset/merge without explicit user instruction.
   - If the branch has no upstream, push with `git push -u origin <branch>` (confirm branch name; never push detached HEAD; if no remote, report).
   - Otherwise push with `git push`.

3. **Handle push outcomes**
   - Push only the current branch unless the user explicitly asks for others/tags.
   - Never force-push, delete remote branches, rewrite history, or create tags/PRs unless explicitly asked.
   - If push is rejected (non-fast-forward/auth/network/hook), stop, report the exact error, and leave the commit local; do not force or invent success.

4. **Verify and report**
   - Confirm `git status -sb` shows the branch synced with its upstream (e.g. `## main...origin/main` without ahead/behind), and `git log -1 --oneline --decorate` shows the remote ref.
   - Report: commit hash + subject, files included, checks run/results, branch/remote pushed, and remaining working-tree state.
   - If push failed, state commit is local-only with the error.

## Rules

- Never commit secrets, credentials, env files, local-only/ignored docs/panels, or generated artifacts.
- Never force-push or rewrite published history; never amend/rebase/reset/filter history.
- One logical change per commit; leave unrelated changes uncommitted.
- Invoking the skill authorizes commit + push of the current branch; normal edits still do not auto-commit/push without it or an explicit user ask.
- Report actual results honestly; if blocked, stop and say why.
