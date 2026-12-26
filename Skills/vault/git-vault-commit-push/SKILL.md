---
name: Git Vault Commit Push
description: Commit changes in the zddeis-AGENTS-Vault repository following the vault Git rules/commit-message format, validate with scripts/validate.py, then safely push the current vault branch. Targets ~/projects/zddeis-AGENTS-Vault explicitly; checks upstream/divergence, stops on rejection, never force-pushes or rewrites history.
---

# Git Vault Commit Push

Invoking this skill is the user's explicit request to **commit and push** changes in **the vault repository** at `~/projects/zddeis-AGENTS-Vault` (not the current project repo — use `git-commit-push` for projects).

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Rules/rule-no-commits.md`
- `Docs/tools/git/README.md`
- `Docs/tools/git/commit-messages.md`
- `Skills/vault/git-vault-commit/SKILL.md` (full vault commit workflow)

## Workflow

1. **Prepare and create the vault commit**
   - Target `VAULT="$HOME/projects/zddeis-AGENTS-Vault"`; verify `vault.json` exists and use `git -C "$VAULT"` for every command. Stop if merge/rebase/cherry-pick in progress, detached HEAD, or nothing to commit.
   - Inspect `git -C "$VAULT" status --short`, branch, log, unstaged/staged diffs; review for one logical change.
   - Never commit secrets/credentials, local-only/gitignored files (`Docs/projects/*` personal profiles, `Docs/cross-project/*`, personal `Panels/<Project>/`), or generated artifacts. Prefer explicit paths with `git -C "$VAULT" add -- <paths>`.
   - Run `python3 scripts/validate.py` in the vault and `git -C "$VAULT" diff --cached --check`; both must pass. Do not bypass hooks unless explicitly asked.
   - Compose the message per `Docs/tools/git/commit-messages.md`:
     ```text
     <type>(<scope>): <imperative summary>

     Why: <one-line reason>
     What:
     - <key change>
     Check: python3 scripts/validate.py -> Validation OK (...)
     ```
     Subject lowercase imperative, no trailing period, ≤ 72 chars; vault scopes (`rules`, `docs`, `guides`, `tools`, `skills`, `mcps`, `vault`, `git`) or omit; real check results.
   - Create a new commit (`git -C "$VAULT" commit -F - ...`); no amend/rebase/reset/rewrite.
   - Verify `git -C "$VAULT" log -1 --stat --decorate`.

2. **Inspect remote and upstream before pushing**
   ```sh
   git -C "$VAULT" branch --show-current
   git -C "$VAULT" status -sb
   git -C "$VAULT" remote -v
   git -C "$VAULT" fetch origin
   git -C "$VAULT" rev-list --left-right --count 'HEAD...@{u}'
   ```
   - Vault uses `main` tracking `origin/main`; don't switch branches silently. Stop/report if no upstream/remote or detached HEAD.
   - If local is behind or diverged from upstream (`right > 0`), **stop and report**; do not force-push, rebase, reset, or merge without explicit user instruction.
   - If branch has no upstream: `git -C "$VAULT" push -u origin <branch>` after confirming branch name; otherwise `git -C "$VAULT" push`.

3. **Handle push outcomes**
   - Push only the current branch unless the user explicitly asks otherwise; never force-push, delete remote branches, rewrite history, or create tags/PRs unless explicitly asked.
   - If rejected (non-fast-forward/auth/network/hook), stop, report exact error, leave commit local; never force.

4. **Verify and report**
   - Confirm `git -C "$VAULT" status -sb` shows branch synced with upstream and `git -C "$VAULT" log -1 --oneline --decorate` shows `origin/...`.
   - Report commit hash + subject, files, validation result, branch/remote pushed, remaining working-tree state. If push failed, say commit is local-only with the error.

## Rules

- Target the vault repo explicitly; do not commit/push project repos with this skill.
- Never commit secrets, credentials, env files, local-only docs/panels, or generated artifacts.
- Never force-push or rewrite published history.
- One logical change per commit; leave unrelated changes uncommitted.
- Report actual results honestly; if blocked, stop and say why.
