---
name: GitHub Distribution
description: Audit and prepare any project for GitHub use and distribution. Read project docs first (README, AGENTS, docs, vault profile) then code/manifests/build files as needed, classify the project type, score GitHub readiness, present the needed/recommended/skipped feature list, ask the user to approve all or some before implementing anything, then add only the approved applicable README/license/CI/release/packages/Pages/security/community files plus a settings checklist. Use when the user asks to publish, distribute, share, or GitHub-prepare a project, or to audit what GitHub features a repo needs.
---

# GitHub Distribution

Prepare a project repo so real users can find, install, use, and contribute to it — without adding irrelevant GitHub features.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first

1. `references/github-features.md` — full feature catalog, signals, files, settings, and skip conditions.
2. `references/templates.md` — minimal file/workflow skeletons and license selection guidance.
3. Project docs: `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `docs/**`, any `LICENSE*`, `CHANGELOG*`, and the vault profile if present (`Docs/projects/<Project>.md` or `Docs/projects/<Project>/README.md`).
4. Code evidence (only as needed to confirm or fill doc gaps): manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `*.csproj`, `*.rbxlx`/`*.rbxm`, etc.), build scripts, entrypoints, tests, existing `.github/**`, `.gitignore`, `.gitattributes`, `git remote -v`.

## Workflow

1. **Locate and frame the project**
   - Resolve the target project directory (user-specified or current workspace) and its repo root.
   - Note user constraints: public vs private, audience, platforms/targets, whether contributions are wanted, license preference, "audit only" vs "implement".
2. **Gather evidence (docs first, then code)**
   - What the project is, who it is for, how users get it (clone/build, package registry, binary release, plugin file, hosted site, container image, template).
   - What already exists: README completeness, LICENSE, community files, workflows, releases/tags, package metadata, Pages, docs site.
   - Note gaps between docs and code reality (scripts/entrypoints that are undocumented, manifests missing metadata, generated artifacts, secrets risk).
   - Do not invent features the project cannot deliver (e.g., no release binaries for a pure web app).
3. **Classify the project and select only applicable features**
   - Use the decision matrix in `references/github-features.md` (library, CLI, plugin, web app/site, container/service, template, dataset/model, docs repo, internal tool).
   - Output three buckets with one-line evidence each:
     - **Needed now** (required for usable public distribution)
     - **Recommended/optional** (nice for growth; add only if low-noise)
     - **Not applicable / skipped** (why: no contributions wanted, private/internal, docs already hosted elsewhere, no release artifacts, etc.)
4. **Report the plan and ask for approval before implementing anything**
   - Always present the three lists with one-line evidence each:
     - **Needed now** (required for usable public distribution)
     - **Recommended/optional** (nice for growth; low-noise)
     - **Skipped / not applicable** (why: no contributions wanted, private/internal, docs already hosted elsewhere, no release artifacts, etc.)
   - List the exact files/features the agent proposes to create or change.
   - **Stop and explicitly ask the user:** "Do you want me to implement all the listed recommended features, or only some of them?"
   - Do **not** create, edit, or delete any project files until the user explicitly approves (all listed features or a chosen subset), even if the original request said "prepare/set up" or "just do it".
   - If the request is "audit/check/report", stop here with the report.
   - If the user approves only some features, implement only that approved subset; never silently add or drop items. If the user wants changes to the list, revise it and ask again before implementing.
5. **Implement only the approved features**
   - **README:** complete the project's public story using real commands/outputs from the project (what/why, screenshots/demo, install, quickstart, usage, configuration, compatibility, troubleshooting, contributing/license links, project status). Preserve existing accurate content; don't pad with marketing.
   - **LICENSE:** keep existing license untouched. If missing and distributing publicly, choose using the guide in `references/templates.md`; ask the user if license preference or copyright holder is unclear. Add manifest `license`/`repository`/`homepage`/`bugs` metadata and `NOTICE`/third-party attribution when required.
   - **CI:** add one minimal workflow matching the real toolchain (install, lint/typecheck, test, build as applicable); pin actions and use least privilege. Skip CI only if there is nothing meaningful to run.
   - **Releases/distribution:** add release workflow only if the project ships versioned artifacts/registries; attach built artifacts + checksums + release notes; configure registry publishing (npm/PyPI/crates/NuGet/GHCR/Pages/Roblox `.rbxm`) only for the target users.
   - **Community/security:** add `SECURITY.md`, issue templates (forms), PR template, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, CODEOWNERS/FUNDING/CITATION only when the project is public and wants users/contributors; don't add contrib docs for a private solo repo.
   - **Discoverability/settings:** prepare repo description/topics/homepage and the settings checklist (enable Issues/Discussions, private vulnerability reporting, Pages source, rulesets, environments, secrets, template repo flag). Apply via `gh` only when explicitly asked.
6. **Verify**
   - Run the project's real checks/build/lint/tests relevant to changed commands.
   - Validate workflow/YAML/JSON/TOML syntactically and check scripts/links/commands referenced in README actually exist.
   - Check `git status --short`, ensure no secrets/tokens/env files or generated artifacts are staged/ignored incorrectly, and that existing license/notices were not altered wrongly.
   - If not pushed, state clearly that CI/releases/Pages/Discussions/security features only activate after the user commits/pushes and confirms the GitHub settings.
7. **Report**
   - Evidence summary + project classification.
   - What was added/changed vs skipped (with why).
   - Manual GitHub settings checklist and, if asked, exact `gh`/UI steps.
   - Remaining user decisions (license/copyright, visibility, release cadence, maintainers).

## Rules

- **Approval gate:** always ask the user whether to implement all listed recommended features (or a subset) and wait for an explicit yes before creating/editing/enforcing anything. No silent action after listing.
- **Never commit, push, publish packages, create releases/tags, change visibility, or enable/disable repo settings unless the user explicitly asks.**
- Prefer minimal, real, working files over boilerplate bloat; if a feature doesn't fit the project, skip it and say why.
- Do not overwrite existing license, legal notices, contributor docs, or workflows without reading and preserving them; never change license without explicit approval.
- Never copy secrets/tokens/credentials into README, workflows, or templates; document secret **names** only and prefer OIDC trusted publishing.
- Workflows: least-privilege `permissions`, pin third-party actions, timeouts/concurrency, no `pull_request_target` with untrusted code, no unpinned download-and-exec scripts.
- Keep commands/claims grounded in files actually in the repo; verify before writing.
- Follow project/vault rules (`rule-no-commits.md`, project `AGENTS.md`); don't commit unless asked.
