---
name: Git Vault Pull
description: Pull updates for the zddeis-AGENTS-Vault repository safely. Targets ~/projects/zddeis-AGENTS-Vault explicitly, checks branch/status/upstream, fetches, pulls fast-forward only, stops on dirty trees or diverged branches, then runs vault validation and wiring checks without force, rebase, reset, or stash.
---

# Git Vault Pull

Invoking this skill is the user's explicit request to pull updates for **the vault repository** at `~/projects/zddeis-AGENTS-Vault` (not the current project repo — use `git-pull` for projects).

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Rules/rule-no-commits.md`
- `Docs/tools/git/README.md`
- `SETUP.md` (wiring/validation expectations)

## Workflow

1. **Inspect the vault repo**
   ```sh
   VAULT="$HOME/projects/zddeis-AGENTS-Vault"
   test -f "$VAULT/vault.json"
   git -C "$VAULT" branch --show-current
   git -C "$VAULT" status --short
   git -C "$VAULT" remote -v
   git -C "$VAULT" rev-parse --abbrev-ref '@{u}' 2>/dev/null || true
   git -C "$VAULT" log --oneline --decorate -5
   ```
   - Stop/report if detached HEAD, merge/rebase/cherry-pick in progress, no upstream, or no remote.
   - Stop/report if the working tree has staged/unstaged changes or untracked files that could conflict. Do **not** stash, reset, clean, commit, or discard local work (personal docs/panels are gitignored and should remain untouched).

2. **Fetch and check divergence**
   ```sh
   git -C "$VAULT" fetch --prune
   git -C "$VAULT" rev-list --left-right --count 'HEAD...@{u}'
   ```
   - `0 0` → already up to date.
   - `0 N` → behind only; continue.
   - `N 0` → local ahead only; nothing to pull; report and stop (do not push).
   - both `> 0` → diverged; **stop and report**; do not merge/rebase/force/reset unless explicitly instructed.

3. **Pull fast-forward only**
   - Run `git -C "$VAULT" pull --ff-only`; if it fails, stop and report the exact error without destructive recovery.

4. **Validate the pulled vault**
   ```sh
   cd "$VAULT"
   python3 scripts/validate.py
   python3 scripts/wire.py --check
   ```
   - Report actual results. If validation fails, report the failure without editing unrelated files; if wiring check fails, run `./bootstrap.sh` (idempotent wiring refresh) and report.
   - Do not commit local changes automatically; a fresh machine may need its local `Docs/cross-project/environment.md` (gitignored) to satisfy validation.

5. **Report**
   - Branch/remote, old..new commit range (or up-to-date), files changed (`git -C "$VAULT" diff --stat ORIG_HEAD..HEAD`), validation/wiring results, and any remaining local state.

## Rules

- Target the vault repo explicitly; do not pull arbitrary project repos with this skill.
- Never `git reset --hard`, `git clean`, `git stash` (unless explicitly asked), rebase, force-push, or delete branches.
- Never commit or push in this skill.
- Leave dirty/diverged vaults untouched and report clearly.
- Report actual results; if blocked, say why.
