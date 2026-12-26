---
name: Git Vault Commit
description: Commit changes in the zddeis-AGENTS-Vault repository following the vault's Git rules and commit-message format. Targets ~/projects/zddeis-AGENTS-Vault explicitly; runs python3 scripts/validate.py, excludes local-only/gitignored files, stages intended vault paths, writes <type>(<scope>): summary + Why/What/Check, and commits without pushing or rewriting history.
---

# Git Vault Commit

Invoking this skill is the user's explicit request to commit changes in **the vault repository** at `~/projects/zddeis-AGENTS-Vault` (not the current project repo — use `git-commit` for projects). **Commit only — do not push.**

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

- `Rules/rule-no-commits.md`
- `Docs/tools/git/README.md`
- `Docs/tools/git/commit-messages.md` (required format/types/scopes/examples)
- `AGENTS.md`, `INDEX.md`, and `vault.json` in the vault root as needed.

## Workflow

1. **Target and inspect the vault**
   ```sh
   VAULT="$HOME/projects/zddeis-AGENTS-Vault"
   test -f "$VAULT/vault.json"
   git -C "$VAULT" rev-parse --show-toplevel
   git -C "$VAULT" branch --show-current
   git -C "$VAULT" status --short
   git -C "$VAULT" log --oneline --decorate -5
   git -C "$VAULT" diff --stat
   git -C "$VAULT" diff --staged --stat
   ```
   - Never commit in a different project repo; use `git -C "$VAULT"`. Stop/report if merge/rebase/cherry-pick is in progress or HEAD is detached.
   - If nothing to commit, say so and stop.

2. **Review and select vault changes**
   - Review diffs; ensure one logical change per commit.
   - Never commit secrets/tokens/credentials, local-only/gitignored files (`Docs/projects/*` personal profiles, `Docs/cross-project/*`, personal `Panels/<Project>/`), or generated artifacts. Check `.gitignore`/`git status --short` so ignored files are not staged.
   - Include only intended paths (skills, rules, guides, MCP guides, templates, scripts, `INDEX.md`, etc.); prefer explicit `git -C "$VAULT" add -- <paths>`. Use `git add -A` only if every changed/untracked vault file is intended.
   - If unrelated changes exist, commit only relevant paths or ask; never discard user work.

3. **Validate the vault**
   ```sh
   cd "$VAULT"
   python3 scripts/validate.py
   git diff --cached --check
   ```
   - `validate.py` must pass before committing (for docs-only changes too); fix failures or report and stop.
   - Do not bypass hooks (`--no-verify`) unless explicitly asked.

4. **Write the commit message** (strict `Docs/tools/git/commit-messages.md`)
   ```text
   <type>(<scope>): <imperative summary>

   Why: <one-line reason>
   What:
   - <key change>
   Check: python3 scripts/validate.py -> Validation OK (...)
   ```
   - Subject: lowercase imperative verb, no trailing period, ≤ 72 chars.
   - Types: `feat`, `fix`, `docs`, `refactor`, `chore`, `test`, `perf`, `revert`.
   - Vault scopes: `rules`, `docs`, `guides`, `tools`, `skills`, `mcps`, `vault`, `git`; omit scope if none fits.
   - Include real `Check:` results; optional `Refs:`/`BREAKING CHANGE:` only when applicable.
   - Use a single-quoted heredoc with `git -C "$VAULT" commit -F - <<'EOF' ... EOF`.

5. **Commit and verify**
   - Create a new commit (`git -C "$VAULT" commit ...`); no amend/rebase/reset/rewrite.
   - Verify `git -C "$VAULT" log -1 --stat --decorate` and `git -C "$VAULT" status --short` / `status -sb`.
   - If a hook fails, fix and retry; don't skip it silently.

6. **Report**
   - Commit hash + subject, files included, validation result, remaining unstaged/untracked state; state it was **not pushed** (use `git-vault-commit-push` or ask to push).

## Rules

- Target the vault repo (`~/projects/zddeis-AGENTS-Vault`) explicitly.
- Never commit secrets, credentials, env files, local-only docs/panels, or generated artifacts.
- Never push, force-push, amend, rebase, reset, or rewrite history in this skill.
- One logical change per commit; leave unrelated changes uncommitted.
- Report actual results honestly; if blocked, stop and say why.
