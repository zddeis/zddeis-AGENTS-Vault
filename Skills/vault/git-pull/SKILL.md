---
name: Git Pull
description: Pull the current project repository safely using the vault's Git rules. When invoked, inspect branch/upstream/working tree, fetch, pull only when fast-forwardable, stop on dirty trees or diverged branches, and report what changed. Never force, rebase, reset, stash, or discard local work.
---

# Git Pull

Invoking this skill is the user's explicit request to pull updates for the **current project repository** (not the vault — use `git-vault-pull` for the vault).

## Read first

- `Rules/rule-no-commits.md` (never rewrite/reset history unless asked)
- `Docs/tools/git/README.md`
- Project `AGENTS.md` and project profile if present.

## Workflow

1. **Inspect the repo**
   ```sh
   git rev-parse --show-toplevel
   git branch --show-current
   git status --short
   git remote -v
   git rev-parse --abbrev-ref '@{u}' 2>/dev/null || true
   git log --oneline --decorate -5
   ```
   - Resolve the current project repo explicitly (`git -C <project>` if needed); do not run this on the vault unless asked.
   - Stop/report if: detached HEAD, merge/rebase/cherry-pick in progress, no current branch, no upstream configured (`@{u}` missing), or no remote.
   - Stop/report if the working tree has staged or unstaged changes (or untracked files that could conflict); do **not** stash, reset, clean, commit, or discard local work. Tell the user to commit/stash or ask how to proceed.

2. **Fetch and check divergence**
   - Determine the upstream remote/branch and fetch safely:
     ```sh
     git fetch --prune
     git rev-list --left-right --count 'HEAD...@{u}'
     ```
   - Interpret counts (`left` = local ahead, `right` = upstream behind):
     - `0 0` → already up to date; report and stop.
     - `0 N` → behind only; continue with fast-forward pull.
     - `N 0` → local ahead only; nothing to pull; report and stop (do not push).
     - both `> 0` → diverged; **stop and report** both counts. Do not merge, rebase, force, or reset unless the user explicitly asks and confirms the strategy.

3. **Pull fast-forward only**
   - Run `git pull --ff-only` (never `--rebase`, `--force`, or `reset --hard` unless explicitly requested).
   - If it fails (non-fast-forward, local changes, conflicts), stop, report the exact error, and leave the repo untouched; do not invent alternatives.

4. **Verify and report**
   - Check `git status -sb` and `git log --oneline --decorate -5`; confirm branch is synced with upstream.
   - Report: branch/remote, old..new commit range (or up-to-date), files changed summary (`git diff --stat ORIG_HEAD..HEAD` when updated), and checks/tests only if run.
   - If the project has validation/tests that should run after a pull, run the relevant project checks and report actual results.

## Rules

- Never `git reset --hard`, `git clean`, `git stash` (unless explicitly asked), rebase, force-push, or delete branches in this skill.
- Never commit or push in this skill.
- Leave dirty/diverged repos untouched and report clearly.
- Report actual results; if blocked, say why.
