# GitHub distribution templates

Copy and adapt; replace `<...>` placeholders with real project facts and commands. Never paste secrets. Verify every command before putting it in README or workflows.

## README skeleton

```markdown
# <Project>

<One-line description of what it does and who it is for.>

<Optional screenshot/demo GIF: ![screenshot](docs/assets/screenshot.png)>

## Features
- <real capability>
- <real capability>

## Install
```sh
<actual install/package command>
```

<For Roblox plugins: attach `.rbxm` release asset and Studio install steps.>

## Quick start
```sh
<minimal working command/usage>
```

## Configuration
<only if config exists: file/env options, defaults, no secret values>

## Compatibility
<supported OS/runtime/Studio/tool versions, tested matrix>

## Troubleshooting / FAQ
<only real errors/gotchas from docs/code>

## Contributing
<Link CONTRIBUTING.md / issue tracker / discussions when present; otherwise "Open an issue to report bugs.">

## License
<SPDX name> — see [LICENSE](LICENSE).
```

## License selection and LICENSE handling

1. Check existing `LICENSE*`, `COPYING*`, README license section, and manifest `license` field first. If a license exists, keep it and align metadata only.
2. If unknown, ask the user; if they have no preference, recommend:
   - **MIT** — small libraries, CLIs, plugins, scripts, templates; simple permissive reuse.
   - **Apache-2.0** — larger libraries/services/tools where explicit patent protection + NOTICE are useful.
   - **GPL-3.0-or-later** — project wants derivative works to stay open source.
   - **CC-BY-4.0** — documentation, datasets, creative assets (not software code).
   - **BSD-3-Clause** — alternative permissive license when attribution/endorsement clauses preferred.
3. Fill copyright year(s) and holder from existing notices or git config (`git config user.name`); ask if unclear — never invent a person/company.
4. Add matching metadata: `package.json` `"license"`, `pyproject.toml` `license`, `Cargo.toml` `license`, `.csproj` `<PackageLicenseExpression>`, README section.
5. Apache-2.0 + third-party content: include `NOTICE`/`THIRD_PARTY_NOTICES.md`. Do not remove existing notices. This is legal guidance, not legal advice; user confirms the final license.

## CI workflow skeleton — `.github/workflows/ci.yml`

Look up current action versions (or pin full commit SHAs) before writing. Keep only steps that exist in the project.

```yaml
name: CI
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@<pin>
      - uses: <runtime-setup-action>@<pin>
        with:
          <runtime-version>
      - run: <install command>
      - run: <lint/typecheck command>   # only if defined in project
      - run: <test command>
      - run: <build command>            # only if project builds
```

- Add `strategy.matrix` only for real multi-OS/runtime support.
- Pin third-party actions; prefer official actions; never run untrusted PR code with write tokens.
- `pull_request` from forks gets a read-only `GITHUB_TOKEN`; don't rely on secrets there.

## Release workflow skeleton — `.github/workflows/release.yml`

Use only if the project ships artifacts/packages. Tag convention `vX.Y.Z`; verify tag matches manifest version.

```yaml
name: Release
on:
  push:
    tags: ["v*"]
permissions:
  contents: write
  id-token: write
  attestations: write   # only if generating artifact attestations
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@<pin>
      - uses: <runtime-setup-action>@<pin>
      - run: <build command>
      - run: <package/archive command>
      - run: sha256sum <artifact(s)> > SHA256SUMS.txt
      - uses: actions/upload-artifact@<pin>
        with:
          name: dist
          path: |
            <artifact paths>
            SHA256SUMS.txt
  publish:
    needs: build
    runs-on: ubuntu-latest
    environment: release
    steps:
      - uses: actions/download-artifact@<pin>
        with:
          name: dist
          path: dist
      - run: gh release create "$GITHUB_REF_NAME" dist/* --verify-tag --generate-notes
        env:
          GH_TOKEN: ${{ github.token }}
```

- Optional stronger supply chain: `actions/attest-build-provenance`, SBOM generation/attachment, platform signing.
- For multi-OS CLI builds, use a build matrix and merge artifacts before release.
- For Roblox plugins: attach the `.rbxm` build artifact (plus checksum) to the Release; no registry publish.
- Do not create tags/releases during skill setup unless the user explicitly asks.

## Pages workflow skeleton — `.github/workflows/pages.yml`

For docs sites/static demos. Requires repo Settings → Pages → Source = GitHub Actions. Check base-path settings for project pages (`/<repo>/` or custom domain).

```yaml
name: Pages
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
  pages: write
  id-token: write
concurrency:
  group: pages
  cancel-in-progress: false
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<pin>
      - run: <build docs/site command>
      - uses: actions/configure-pages@<pin>
      - uses: actions/upload-pages-artifact@<pin>
        with:
          path: <site output dir>
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@<pin>
```

## Package publishing outlines

- **npm:** add `repository`, `homepage`, `bugs`, `license`, `files` to `package.json`; publish workflow with `permissions: id-token: write` + npm Trusted Publishing (OIDC) or `NPM_TOKEN`; `npm publish --provenance --access public`.
- **PyPI:** fill `pyproject.toml` metadata + classifiers; workflow builds with `python -m build`; publish via PyPI Trusted Publishing (`id-token: write`, `pypi` environment).
- **crates.io:** metadata in `Cargo.toml`; publish with `CARGO_REGISTRY_TOKEN` secret; CLI binaries still go in Releases.
- **NuGet:** metadata in `.csproj`; OIDC trusted publishing or `NUGET_API_KEY`.
- **GHCR:** `permissions: packages: write, contents: read`; `docker/login-action` (`ghcr.io`, `github.actor`, `github.token`); build multi-arch with buildx/build-push-action; tag semver + `latest` intentionally; attach SBOM/provenance.
- **Go:** consume via module path + git tag; attach binaries to Releases if CLI.

## Community/security file skeletons

`SECURITY.md` (keep short):

```markdown
# Security Policy

## Supported versions
<which versions/branches get fixes>

## Reporting a vulnerability
Do not open a public issue. Use GitHub's private vulnerability reporting ("Security" tab → "Report a vulnerability") or contact <maintainer/contact if known>.
Include steps to reproduce and impact. <Expected response window, if known.>
```

`CONTRIBUTING.md`:

```markdown
# Contributing
## Development setup
<real commands for clone/install/build/test>
## Before opening a PR
- Run <checks>
- Keep changes focused; update docs/tests when behavior changes
## Issues / PRs
<what info to include; link issue templates>
```

`CODE_OF_CONDUCT.md`: use Contributor Covenant v2.1 (link to https://www.contributor-covenant.org/version/2/1/code_of_conduct/) and fill enforcement contact (real maintainer contact only).

`.github/ISSUE_TEMPLATE/bug.yml` minimal issue form:

```yaml
name: Bug report
description: Report a reproducible problem
labels: [bug]
body:
  - type: textarea
    id: what
    attributes:
      label: What happened?
      description: Include exact output/errors.
    validations:
      required: true
  - type: textarea
    id: steps
    attributes:
      label: Steps to reproduce
      placeholder: |
        1. ...
        2. ...
    validations:
      required: true
  - type: textarea
    id: env
    attributes:
      label: Environment
      description: OS, runtime/tool versions, project version.
    validations:
      required: true
```

`.github/ISSUE_TEMPLATE/config.yml` (optional links):

```yaml
blank_issues_enabled: false
contact_links:
  - name: Security report
    url: https://github.com/<owner>/<repo>/security/advisories/new
    about: Report vulnerabilities privately.
```

`.github/pull_request_template.md`:

```markdown
## What changed
- <...>
## Why
<...>
## Checks
- [ ] <local check/command run>
```

## Automation and repo metadata skeletons

`.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: "<ecosystem, e.g. npm/pip/cargo/gomod/nuget/github-actions>"
    directory: "/"
    schedule:
      interval: weekly
    groups:
      minor-and-patch:
        patterns: ["*"]
        update-types: ["minor", "patch"]
```

`.github/CODEOWNERS` (only with real teams/users):

```text
* <@owner-or-team>
```

`.github/FUNDING.yml` (only if active):

```yaml
github: [<username>]
```

`CITATION.cff` (research only; fill real authors/DOI/version):

```yaml
cff-version: 1.2.0
message: "If you use this work, please cite it as below."
title: "<Project>"
authors:
  - family-names: "<...>"
    given-names: "<...>"
version: "<...>"
```

`.gitattributes` starting points:

```gitattributes
* text=auto eol=lf
# Mark generated/vendored paths for GitHub linguist:
# <path> linguist-generated=true
# <path> linguist-vendored=true
# Exclude dev files from release archives:
# <path> export-ignore
```

`.gitignore`: use the stack's real build/dependency/editor/secret patterns (`node_modules/`, `dist/`, `build/`, `.venv/`, `__pycache__/`, `.env`, `.env.*` excluding committed examples, OS/editor junk). Ensure secret files are ignored before publishing.

## Repo settings checklist / safe `gh` inspection

Read-only checks (always safe):

```sh
git remote -v
command -v gh && gh auth status
gh repo view --json nameWithOwner,description,homepageUrl,repositoryTopics,visibility,defaultBranchRef
gh run list --limit 5                          # if pushed/Actions exist
gh release list --limit 5                      # if releases exist
```

Apply settings only when the user explicitly asks:

- UI: Settings → General (description/topics/social preview), Issues/Discussions, Pages source; Security → private vulnerability reporting, Dependabot alerts/security updates, Code scanning/CodeQL, Secret scanning + push protection; Rules → Rulesets/branch protection; Actions → default permissions; Environments; Tags protection; Template repository flag.
- CLI examples (verify current `gh` syntax first): `gh repo edit --description "<...>" --homepage "<url>" --add-topic <topic>`; `gh api` for security/ruleset endpoints; `gh secret list`/`gh variable list` to inspect names (never print secret values).
- Never make a repo public or delete/change repo visibility without explicit confirmation; warn that public history exposes any committed secrets.
