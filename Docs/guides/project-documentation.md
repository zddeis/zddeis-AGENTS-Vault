# Project Documentation Architecture Guide

Guide for personal project profiles under `Docs/projects/`. The same skeleton works at every scale: a small project stays one file, and a larger project adds files/folders without renaming or reorganizing what already exists.

## Core rules

- `README.md` is always the single entry point; agents/readers start there and follow links.
- Progressive disclosure: put identity, quick commands, and the doc map in `README.md`; push details into linked files.
- Use the same filenames/vocabulary in every project; no ad-hoc `misc.md`/`notes2.md`.
- One topic per file. Split a file into a folder (with `README.md` as index) when it exceeds ~150-250 lines or becomes hard to scan.
- Link instead of duplicating; one fact lives in one place.
- Mark generated content clearly and never hand-edit it; record the regeneration command.
- Personal project docs are local-only and gitignored in the vault; templates stay tracked.
- If a project auto-loads its docs in `opencode.json`, load `README.md` (optionally `workflows.md`), not the whole tree.

## Canonical tree

```text
Docs/projects/<Project>/
├── README.md                  # ALWAYS — entry point / dashboard
│                              #   what/why/status, quick commands, doc map, vault usage
│
├── architecture.md            # GROW — how it works: modules, boundaries, data flow, invariants
│   OR architecture/           # SCALE — replaces architecture.md when it gets long
│   ├── README.md              #   overview + index of subsystem docs
│   ├── overview.md
│   ├── <subsystem>.md
│   └── data-flow.md
│
├── conventions.md             # GROW — patterns, style, do/don't, gotchas
├── workflows.md               # GROW — run, test, build, debug, release, verify
│
├── how-to/                    # SCALE — task-oriented recipes ("add X", "migrate Y")
│   └── <task>.md
│
├── tutorials/                 # VERY LARGE — onboarding walkthroughs only when needed
│   └── getting-started.md
│
├── reference/                 # SCALE / AS NEEDED
│   ├── README.md              #   index of reference docs
│   ├── api.md                 #   interfaces, contracts
│   ├── data-model.md          #   schemas, entities, persistence
│   ├── config.md              #   config keys, env vars, flags, tunables
│   ├── external.md            #   dependencies, external links/constraints
│   └── generated/             #   generated artifacts (never hand-edited)
│
├── decisions/                 # SCALE / AS NEEDED — numbered, immutable ADRs/RFCs
│   ├── README.md              #   index + status overview
│   └── 0001-<slug>.md         #   one decision per file
│
├── runbooks/                  # SCALE / AS NEEDED — repeatable operational/debug procedures
│   ├── README.md              #   index
│   └── <task>.md
│
└── releases/                  # VERY LARGE / AS NEEDED — version notes & migration guides
    └── vX.Y.md
```

## Scale tiers

| Component | Small | Medium | Large | Very large / public |
| --- | --- | --- | --- | --- |
| Entry point | `README.md` | `README.md` | `README.md` | `README.md` + per-folder `README.md` indexes |
| Architecture | Short section in `README.md` | `architecture.md` | `architecture/README.md` + subsystem files | Recursive subsystem folders + indexes; diagrams |
| Conventions | Gotchas in `README.md` | `conventions.md` | `conventions.md` + subsystem notes | Split per subsystem/team as needed |
| Workflows | Quick commands in `README.md` | `workflows.md` | `workflows.md` + `how-to/` | `how-to/` + `runbooks/` + `releases/` |
| Reference | Links only | Links in `README.md` | `reference/README.md` + files | `reference/` + generated reference + versioning |
| Decisions | None / inline | Inline notes | `decisions/README.md` + numbered ADRs | RFC/KEP-style process + archive + statuses |
| Runbooks | None | None | `runbooks/` | `runbooks/` + ownership/on-call/escalation |
| Tutorials | None | None | Optional | `tutorials/` |
| Governance | None | None | Maybe `owners.md` | `OWNERS`/`CODEOWNERS`, CI docs/link checks, search |

Adopt only the layer that has real content. Do not create empty folders/templates just to fill the tree.

## Standard file purposes

- **`README.md`** — project identity (path, status, purpose), quick run/test/build commands, doc map links, vault usage (skills/rules/MCPs), current state/next steps.
- **`architecture*.md`** — components, responsibilities, boundaries, data flow, invariants, failure modes, tradeoffs.
- **`conventions.md`** — naming/style/patterns, do/don't rules, project-specific gotchas.
- **`workflows.md`** — repeatable dev commands and verification steps (run, test, build, lint, debug, release).
- **`how-to/<task>.md`** — task recipe with prerequisites, steps, verification.
- **`tutorials/`** — sequential learning walkthrough for newcomers; only for large projects.
- **`reference/`** — factual lookup material: APIs, schemas, config/env keys, external contracts; generated outputs under `reference/generated/`.
- **`decisions/NNNN-<slug>.md`** — immutable decision record; supersede with a new record instead of editing history.
- **`runbooks/<task>.md`** — operational procedure for deploy/rollback/recovery/incident/debug under pressure.
- **`releases/`** — versioned release notes/migrations when the project has releases.

## Decision record format (`decisions/NNNN-<slug>.md`)

```markdown
# NNNN <Title>

- Status: proposed | accepted | superseded by NNNN | deprecated
- Date: YYYY-MM-DD

## Context
<what problem/constraints forced a choice>

## Decision
<what was decided>

## Consequences
<positive, negative, follow-ups>
```

Decisions are immutable: changing course writes a new record and marks the old one superseded.

## Runbook format (`runbooks/<task>.md`)

```markdown
# Runbook: <task>

When to use:
Stop conditions / warnings:
Preconditions:
Steps:
1. <command / action>
Verify:
Rollback / recovery:
Escalation / contacts:
```

## Big-project patterns (what large public repos do)

- **Django docs** split by doc type: `intro/`, `topics/`, `howto/`, `ref/`, `internals/`, `releases/` — maps here to README/architecture+conventions/workflows+how-to/reference/decisions/runbooks/releases.
- **Linux kernel `Documentation/`** uses ~89 domain folders (`admin-guide/`, `core-api/`, `driver-api/`, `filesystems/`, `arch/`, `process/`, ...) each with its own index — recursive `architecture/` folders with `README.md` indexes.
- **Kubernetes** keeps `docs/` empty in the code repo, publishes user docs separately, and stores design decisions in `enhancements/keps/` grouped per SIG with numbered records + `OWNERS` — separate docs site/repo and governance/ownership at huge scale.
- **Rust RFCs** archive 651+ numbered markdown files in a flat `rfcs/text/` folder — numbered immutable decision archive with a process.

## Adoption checklist

1. Start with `Docs/projects/_TEMPLATE.md` for small projects or `Docs/projects/_TEMPLATE/` for projects already needing structure.
2. Keep `README.md` as the only required file and link every other doc from it.
3. Add `architecture.md`, `conventions.md`, `workflows.md` when details stop fitting in README.
4. Promote a long file to a folder with a `README.md` index; add `how-to/`, `reference/`, `decisions/`, `runbooks/`, `releases/` only when real content exists.
5. For very large projects add per-folder indexes, ownership metadata, generated reference handling, versioning, and CI/link validation; split docs into a separate site/repo if needed.
6. Keep the vault `INDEX.md` pointing to the project entry point (`<Project>.md` or `<Project>/README.md`) and run `python3 scripts/validate.py`.
7. Multi-agent / swarm work on shared docs: see `Docs/guides/agent-swarm-coordination.md`.
8. For docs work: use `docs-import` (bring a project's docs into the vault at the right tier), `docs-review` (audit/verdict), `docs-promote` (advance scale tier), `docs-refactor` (cleanup/accuracy/links).
