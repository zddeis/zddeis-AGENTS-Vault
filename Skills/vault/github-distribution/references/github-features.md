# GitHub features catalog and selection matrix

Use this catalog to decide what a project actually needs. **Apply only the "Needed" + genuinely useful "Recommended" features; list skipped features and why.** Zero features in a section is fine.

## Baseline for a public project

Almost every public project benefits from:

- Clear `README.md`: purpose, screenshot/demo when visual, install, quickstart, usage, config, compatibility, license/contributing links.
- `LICENSE` at repo root + license metadata in manifests; copyright holder accurate.
- `.gitignore` and `.gitattributes` appropriate to the stack.
- Accurate GitHub repo description, topics/tags, homepage (if any), social preview.
- One minimal CI workflow if the project has tests/lint/build worth running.
- `SECURITY.md` once there are real users; issue/PR templates only when accepting reports/contributions.

## 1. Discoverability and repository identity

| Feature | Adds | Use when / signals | Files or settings | Skip when |
| --- | --- | --- | --- | --- |
| README | Entry point for users | Always | `README.md` (+ images under `docs/`/`assets/`) | Never |
| Repo description + topics + homepage | Search/discovery and at-a-glance identity | Public repo | Repo settings (`gh repo edit --description --add-topic --homepage`) | Private/internal repo |
| Social preview image | Link card on social/chat | Public project with logo/screenshots | GitHub settings upload (not a committed file; keep source `docs/assets/social-preview.png`) | No visual asset |
| Screenshots/demo GIF/video | Shows what the project does | UI, game, plugin, visual tool, web app | README images or short demo link | Pure library/backend with no visual output |
| Badges (CI, license, version, coverage) | Quick status signals | Public repo with CI/releases | Markdown in README | Don't add fake/broken badges or badge walls |
| Topics/labels taxonomy | Browsing + issue organization | Public repo/issues enabled | Repo topics, labels | Single-user private repo |
| Documentation site (GitHub Pages) | Hosted docs/landing/demo | Library/CLI/tool with many docs, or web demo | `docs/`, Pages workflow, `actions/deploy-pages`, custom domain `CNAME` optional | README is enough, or docs hosted elsewhere |
| Wiki | Community-editable docs | Rare: large community knowledge base separate from docs | Repo Wiki setting | Most projects (split ownership, hard to review; prefer docs/ or Pages) |
| GitHub Discussions | Q&A, ideas, announcements | Project with users asking questions beyond issues | Repo setting + categories; link from README/issue config | Small/solo project; issues or chat suffice |
| Pinned/org profile/release RSS | Extra promotion | Optional later | GitHub UI | Not needed for initial distribution |
| `CITATION.cff` | Academic citation | Research/paper/dataset/model | `CITATION.cff` | Non-research software |

## 2. Licensing, legal, and repo hygiene

| Feature | Adds | Use when / signals | Files or settings | Skip when |
| --- | --- | --- | --- | --- |
| `LICENSE` (SPDX) | Legal permission for reuse | Public distribution | `LICENSE` (root); manifest `license` field | Existing license present (keep it) |
| License choice helper | Prevents accidental "all rights reserved" | Public but unlicensed project | MIT for small tools/libs/plugins; Apache-2.0 for larger libraries/services with patent concerns; GPL-3.0-or-later for copyleft intent; CC-BY-4.0 for docs/datasets; ask user when unsure | User specified a license or project is private |
| `NOTICE` / `THIRD_PARTY_NOTICES` | Attribution for Apache-2.0/third-party assets | Bundled third-party code/assets, Apache license | `NOTICE`, `THIRD_PARTY_NOTICES.md` | No third-party redistribution |
| License headers | Clear per-file licensing | Large multi-file source tree with contributors | Source file headers or `LICENSES/` (REUSE) | Small project with root LICENSE |
| `.gitignore` / `.gitattributes` | Keeps artifacts out, consistent line endings/linguist | Every repo | Root files; `.gitattributes` also `linguist-vendored`, `export-ignore` | Rarely |
| Large files handling / Git LFS | Version large binaries/assets | Datasets, models, large media, game assets | `.gitattributes` LFS rules | Source-only small repos; prefer Releases attachments |
| Contributor licensing (DCO/CLA) | Legal contribution provenance | Larger projects accepting external code | DCO app/check in PR workflow or CLA docs | Solo/small projects (overhead) |
| Trademark/usage policy | Brand rules | Named product/project with logo | `TRADEMARK.md` or section in README | Early small projects |

## 3. Community and collaboration files

GitHub recognizes community health files in repo root or `.github/`.

| Feature | Adds | Use when / signals | Files or settings | Skip when |
| --- | --- | --- | --- | --- |
| `CONTRIBUTING.md` | How to set up, test, submit changes | Accepting external contributions | `CONTRIBUTING.md` or `.github/CONTRIBUTING.md` | Private/solo/internal repo |
| `CODE_OF_CONDUCT.md` | Behavior expectations | Public community | Contributor Covenant (link/adapt) | Private/solo repo |
| `SECURITY.md` | How to report vulnerabilities privately | Public repo with real users | `SECURITY.md` or `.github/SECURITY.md` + enable private vulnerability reporting | Throwaway prototype |
| `SUPPORT.md` | Where to get help | Users have support questions | `SUPPORT.md` or `.github/SUPPORT.md` | Support handled in README/issues |
| Issue templates / issue forms | Structured bug/feature reports | Accepting issues | `.github/ISSUE_TEMPLATE/bug.yml`, `feature.yml`, `config.yml` | Issues disabled or internal |
| Pull request template | Consistent PR checks/notes | Accepting PRs | `.github/pull_request_template.md` | Solo repo; PRs not used |
| Issue/PR labels + conventions | Triage clarity | Public issue tracker | Labels via UI/`gh label` | No public tracker |
| `CODEOWNERS` | Review routing | Multiple maintainers/teams/paths | `.github/CODEOWNERS` or `CODEOWNERS` | Solo maintainer |
| `GOVERNANCE.md` / `MAINTAINERS.md` | Decision/roles clarity | Multi-maintainer/community project | Root files | Small/solo project |
| `FUNDING.yml` / GitHub Sponsors | Funding link | Maintainer wants sponsorship | `.github/FUNDING.yml` | No sponsorship setup |
| Good-first-issue labels / starter issues | Contributor onboarding | Actively recruiting contributors | Labels/issues + CONTRIBUTING | Not recruiting |
| PR/issue automation (labeler, stale, welcome) | Triage automation | High-volume public tracker | Workflows/config actions | Low volume; adds noise |
| GitHub Projects / milestones | Planning boards | Multi-workstream roadmap | Repo Projects, milestones | Small projects (issues/releases enough) |

## 4. CI, code quality, and automation

| Feature | Adds | Use when / signals | Files or settings | Skip when |
| --- | --- | --- | --- | --- |
| GitHub Actions CI | Runs lint/typecheck/tests/build on push/PR | Project has code/tests/build | `.github/workflows/ci.yml` | Docs-only repo with no checks; still consider link/markdown lint |
| Test matrix (OS/runtime versions) | Cross-platform compatibility proof | CLI/plugin/library supporting multiple OS/versions | `strategy.matrix` in CI | Single runtime/platform |
| Lint/format/type checks | Consistent quality gate | Any maintained codebase | Project-native commands in CI | No tooling exists (don't invent heavy tooling) |
| Code coverage upload | Coverage trend/badge | Library/service with meaningful tests | Coverage provider token/action (optional) | No test suite |
| CodeQL code scanning | Security static analysis | Public repo, supported language | Repo CodeQL workflow/settings | Unsupported language or tiny docs repo |
| Dependency review | Blocks vulnerable dependency PRs | Public repo with dependency manifests | `actions/dependency-review-action` workflow | No dependencies or private-only low risk |
| Dependabot version updates | Automated dependency/Actions updates | Any repo with dependencies/Actions | `.github/dependabot.yml` | No dependencies/workflows |
| Dependabot alerts/security updates | Vulnerability alerts/fixes | Public repos (free) | Repo settings/security | Disabled org policy |
| Secret scanning + push protection | Blocks leaked secrets | Public repos; enable when available | Repo settings/security | Not available/private without GHAS |
| Branch rulesets / protection | Require CI/reviews, block force-push | Public repo with collaborators or releases | Repo settings → Rulesets; document required checks | Solo throwaway repo |
| Required status checks | Merge only when CI passes | Branch protection in use | Ruleset selecting CI check names | No CI |
| Environments + approvals | Scoped secrets/approval for deploys/publishes | Release/publish/Pages/deploy workflows | Repo Settings → Environments (`production`, `github-pages`) | No deploys/publishing |
| Workflow concurrency/timeouts/permissions | Safe, economical automation | Every Actions workflow | `permissions:`, `concurrency:`, `timeout-minutes:` in workflow | Never omit least privilege |
| Auto-merge / merge queue | Safer busy PR flow | High-volume multi-contributor repo | Repo settings + branch rules | Small repos |
| Scheduled workflows (cron) | Periodic checks/updates | Link checks, nightly builds, data refresh | `on.schedule` | Nothing periodic to run |

## 5. Releases and distribution

| Feature | Adds | Use when / signals | Files or settings | Skip when |
| --- | --- | --- | --- | --- |
| Version tags (SemVer/CalVer) | Stable references | Any project with users needing versions | `git tag vX.Y.Z` (only when asked) | Docs-only internal notes |
| GitHub Releases + notes | Downloadable versions/changelogs | CLI, plugin, library consumers, binaries | Release per tag, generated notes, `CHANGELOG.md` | Purely hosted web service with no artifacts; still optional |
| Release workflow (build + attach artifacts) | Reproducible packaged downloads | Built binaries/plugins/archives | `.github/workflows/release.yml` triggered by `v*` tags | No build output |
| Build matrix artifacts | Multi-OS/arch builds | Cross-platform CLI/plugin | Workflow matrix + upload-artifact + checksums | Single-platform source-only package |
| Checksums (SHA256SUMS) | Verify downloads | Release assets | Generated in release workflow, attached | Package registry handles integrity |
| Build provenance / attestations (SLSA) | Verifiable artifact origin | Security-sensitive CLI/container | `actions/attest-build-provenance`, `id-token: write` | Small scripts; optional |
| SBOM (SPDX/CycloneDX) | Dependency inventory | Redistributed software/containers | Generated at release, attached | Tiny dependency-free scripts |
| Artifact signing (Sigstore/GPG/platform signing) | Tamper-evident releases | Security-sensitive distribution, OS installers | cosign/GPG/OS signing in release process | Early stage; document as later step |
| Automated changelog / release notes | Consistent notes from commits/PRs | Regular releases | `CHANGELOG.md`, release-drafter/release-please/semantic-release (optional) | Ad-hoc one-off release |
| Draft releases | Review before publishing | Multi-asset releases | GitHub release draft setting/workflow | One-command simple release |
| `CHANGELOG.md` | Human-readable history | Versioned project | Keep a Changelog + SemVer format | Hosted app with public release notes only |

### Registry / channel publishing (pick only what matches the project)

| Channel | Fits | GitHub setup | Notes |
| --- | --- | --- | --- |
| npm | JS/TS packages/CLIs | `NODE_AUTH_TOKEN`/OIDC trusted publishing + npm publish workflow | Set `repository`, `homepage`, `bugs`, `license`, `files`; provenance via npm OIDC |
| PyPI | Python packages/CLIs | PyPI Trusted Publishing (OIDC) workflow | Fill `pyproject.toml` metadata; build wheel/sdist |
| crates.io | Rust libraries/CLIs | `CARGO_REGISTRY_TOKEN` secret + `cargo publish` | Also attach CLI binaries via Releases if applicable |
| NuGet | .NET libraries/tools | `NUGET_API_KEY` or Trusted Publishing | Set package metadata; symbol packages optional |
| Maven Central / GitHub Packages | Java/Kotlin libraries | GPG signing/secrets or GitHub Packages token | GitHub Packages requires auth for consumers (caveat) |
| Go modules | Go libraries/CLIs | Tag releases (`vX.Y.Z`); optional binaries in Releases | No registry publish needed |
| GitHub Container Registry (GHCR) | Container images/services | `docker/login-action` with `GITHUB_TOKEN`, build-push-action, multi-arch | Set image labels, tags, digest; SBOM/provenance |
| GitHub Packages (other) | npm/NuGet/Maven/RubyGems private/internal | `packages: write` + registry setup | Prefer public registries for public OSS unless org requires |
| Homebrew tap / Scoop / winget / apt/rpm | System CLI distribution | Formula manifests or release workflow | Only when CLI has install audience |
| VS Code Marketplace / Open VSX | VS Code extensions | `vsce`/`ovsx` publish workflow with tokens | Also attach `.vsix` to Release |
| Roblox plugin distribution | Roblox Studio plugin (`.rbxm`/`.rbxl`) | Attach built `.rbxm` to Releases; README install steps | No npm/PyPI; optionally mention Creator Store separately (not GitHub) |
| GitHub Pages | Docs site / demo / static web app | Pages workflow + `pages: write`, `id-token: write`; enable Pages Source = GitHub Actions | Public repos on Free plan; check custom domain/CNAME |
| Repository template | Reusable starter repo | Settings → Template repository + `README` setup steps | Only for templates/starters |
| Release assets for non-code | Datasets/models/assets | Attach archive to Releases (or LFS for versioned large files) | Respect hosting/size limits and licenses |

## 6. Repository settings checklist (manual or `gh` after user asks)

- Description, topics, homepage URL, social preview.
- Issues on; Discussions on if selected; Wiki off unless selected.
- Private vulnerability reporting on + Security policy shown.
- Dependabot alerts/security updates, secret scanning + push protection (if available).
- Pages source = GitHub Actions (or `/docs`); custom domain DNS/TLS.
- Actions: allow selected actions if org policy; default workflow permissions read-only; environment protection for releases/publishing.
- Ruleset/branch protection for default branch: require CI checks, no force pushes/deletions, PR review when collaborators exist.
- Secrets/variables named only in docs (never values); prefer OIDC trusted publishing over long-lived tokens.
- Release tag protection pattern `v*` when releasing.
- Template repository flag if starter/template.
- Make repo public only when the user explicitly confirms (irreversible exposure).

## 7. Selection matrix by project type

| Project type | Usually needed | Common extras | Usually skip |
| --- | --- | --- | --- |
| Library / SDK | README, LICENSE, manifest metadata, CI, releases/tags, package registry publish, CHANGELOG | Pages API docs, Dependabot, CodeQL, coverage | Pages demo if docs fit README; binaries unless CLI |
| CLI tool | README install/usage, LICENSE, CI, Releases with binaries/checksums, changelog | Shell completions, signing/SBOM, Homebrew/Scoop, Pages | Package registry if only binary distribution; Discussions early |
| Roblox Studio plugin | README install/usage, LICENSE, CI build/lint, Releases with `.rbxm` asset, screenshots | Changelog, provenance/checksum, issue templates | npm/PyPI publish, Pages unless docs site, CodeQL if Luau unsupported |
| Web app / static site | README screenshots/run, LICENSE, Pages deploy workflow (if public demo), CI build | Custom domain, issue forms, Discussions | Release binaries, package registries, CodeQL if simple static |
| Container / service / bot | README config/deploy, LICENSE, CI, GHCR image workflow, SECURITY | SBOM/provenance, Compose example, healthcheck docs | npm/PyPI, Pages (unless landing docs), binaries |
| Template / starter | README setup + screenshots, LICENSE, template repo flag, CI smoke build | Issues templates, Pages preview | Releases/registries usually; keep clean |
| Dataset / model / docs | README schema/usage, LICENSE/CC, description/topics, Releases or LFS for assets, CITATION if research | Pages docs, checksums | CI workflows that don't apply, package registries |
| Internal / private repo | README runbook, LICENSE if shared, `.gitignore`, minimal CI | SECURITY/CODEOWNERS | Public community files, Pages (unless private Pages plan), public releases, discussions |
