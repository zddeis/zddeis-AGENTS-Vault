# Templates

Copy these when creating vault items. Replace `<...>` placeholders. Keep secrets out.

## Rule file — `Rules/rule-<topic>.md`

```markdown
# <Topic> rules

- <short normative rule>
- <short normative rule>
```

## Cross-project doc — `Docs/cross-project/<topic>.md`

```markdown
# <Topic>

Concise factual reference shared across projects.

- <fact>
- <convention or tooling quirk>
```

## Project profile — `Docs/projects/<Project>.md` (single file, small projects)

```markdown
# <Project>

- Path: `~/projects/<project>`
- Status: <active / new / archived>
- Purpose: <one-line description>

## Stack and tooling

- <language/runtime/build/test tools>

## How to run and verify

- Run:
- Test:
- Build / lint:

## Conventions and gotchas

- <things an agent must know before editing>

## Vault usage

- Skills:
- Rules / cross-project docs:
- Style:
- Tool docs:
- MCPs:
- Project `AGENTS.md` / config notes:
```

## Project profile folder — `Docs/projects/<Project>/` (larger projects)

Copy `Docs/projects/_TEMPLATE/`; keep `README.md` as the overview/index linking every topic file:

```text
Docs/projects/<Project>/
├── README.md          # overview, quick facts, index of topic files, vault usage
├── architecture.md    # modules, data flow, boundaries, gotchas
├── conventions.md     # code style/naming/rules
└── workflows.md       # run / test / build commands
```

Topic files can be added/renamed/removed freely; keep `README.md` links and `INDEX.md` accurate.

## MCP guide — `MCPs/<id>/SETUP.md`

```markdown
# <id> MCP

<one-line purpose>

## Scope and status

- Scope: <global / project / reusable per project>
- Live wiring: <file(s) and T3 registry entry if any>

## Prerequisites

- <binary, service, account, package>

## Wiring

```jsonc
// exact OpenCode config fragment (global or project); mark V2 vs legacy shape
```

T3 registry entry (if used): <name, command, args, env; managed via T3 tools>

## Verify

- <command and/or real MCP tool call with expected result>

## Caveats

- <side effects, ports, windows, stale process behavior>

## Remove

1. <unwire OpenCode / T3>
2. <stop/clean stale processes>
3. <confirm tools gone>
```

## Skill — `Skills/personal/<id>/SKILL.md` (or `Skills/external/<id>/SKILL.md`)

```markdown
---
name: <Human Name>
description: <when to use this skill; shown to the model for discovery>
---

# <Human Name>

<Use when ...>

## Read first
1. <file>

## Workflow
1. <step>

## Verify
- <command or check>
```

Supporting files (loaded only when referenced): `references/*.md`, `scripts/*`, templates.

## Section contract — `<Section>/README.md` (not for `Skills/`)

```markdown
# <Section>

<What this section is for and how it is activated.>

## Contract

- <item naming/location/format>
- <how activation/wiring works>

## Add / change an item
1. <steps>

## Remove an item
1. <steps>
```

Reminder: never put markdown files directly in `Skills/` root; they become flat skills.
