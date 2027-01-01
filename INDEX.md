# Vault Index

Single entry point for agents. Sections are top-level folders; items are listed below. Keep this file, `vault.json`, and the section contracts in sync whenever adding, changing, removing, or renaming anything.

Machine-readable sections and wiring: `vault.json`.

## Sections

| Section | Folder | What it's for | Activation |
| --- | --- | --- | --- |
| Rules | `Rules/` | Short, normative, always-on rules | Every `Rules/rule-*.md` is loaded globally via `instructions` |
| Docs | `Docs/` | Reference docs and project profiles | `Docs/cross-project/*.md` loaded globally; `Docs/projects/*.md` on demand |
| Skills | `Skills/` | Reusable agent procedures | `Skills/` is a global OpenCode skill source root |
| MCPs | `MCPs/` | MCP connection guides and recipes | Not auto-loaded; follow `SETUP.md` and wire live config |
| Panels | `Panels/` | Agent-created HTML progress/status panels per project | On demand; local-only (README + template tracked) |

Future sections are allowed: add a folder + contract, add the section to `vault.json`, wire it if it needs global loading, and add a row here.

## Rules

- `Rules/rule-core.md` — core cross-project working rules.
- `Rules/rule-question-mode.md` — answer yes/no first with a short current-state description, ask if they want changes; don't implement unless asked.
- `Rules/rule-project-docs.md` — if a project has no vault profile yet, ask if they want project docs created; create minimal profile + INDEX entry only if yes.
- `Rules/rule-tool-docs.md` — read `Docs/tools/<tool>/` before setup/build/install; link tool docs from project profiles.
- `Rules/rule-no-commits.md` — never `git commit`/rewrite history/push unless the user explicitly asks.
- `Rules/rule-panel-style.md` — default panel style is the dashboard style (`Docs/styles/terminal-minimal-dark.md`); use another style only if the user/project picks one.
- `Rules/rule-phone-fallback.md` — on the T3 `question` popup (or blocked question), schedule a 30s `phone-fallback` automation first so the `twilio-phone` MCP calls the user, collects the spoken/keypad answer, and answers the popup to continue work.

## Docs

### Cross-project (always loaded globally)

- `Docs/cross-project/environment.md` — host, agent stack, and Roblox Wine environment facts (local-only; gitignored).

### Style docs (on demand)

Style docs are **visual bases for any page type** (dashboards, landing, docs, settings, tables, overlays, …) — **not** layout templates. Test panels under `Panels/Styles/` are comparison swatches only; never copy their fixed layout when applying a style to a real page.

- `Docs/styles/README.md` — style docs contract (add/change/remove/reference, open assets/fonts, base-only rule).
- `Docs/styles/terminal-minimal-dark.md` — reusable dark monospace design language (portable core + token defaults + Web/TUI/native/CLI recipes + scale/accessibility).
- `Docs/styles/blueprint-schematic.md` — engineering blueprint/drafting-sheet style (grid blue ground, cyan hairlines, sheet/figure annotations, stamps, mono uppercase).
- `Docs/styles/linear-ui.md` — Linear-style dark product UI measured from linear.app (near-black #08090a canvas, lifted #0f1011 8px surfaces with minimal borders, Inter 510/590 weights, 16px body, 9999px pills with layered detail, circular icon controls, restrained indigo; base visual style for any page type).
- `Docs/styles/modern-professional.md` — crisp light enterprise SaaS base style (cool light canvas, white surfaces separated by luminance/spacing + minimal borders and subtle shadow, deep slate Inter hierarchy, restrained blue accent, semantic status tags, 6px/8px radii, 160ms interactions).
- `Docs/styles/modern-professional-dark.md` — dark counterpart: deep slate canvas, elevated charcoal surfaces separated by luminance/spacing + minimal borders and subtle elevation, crisp ink Inter hierarchy, restrained blue accent, semantic status tags, 6px/8px radii.
- Template: `Docs/styles/_TEMPLATE.md`.

### Tools (on demand)

- `Docs/tools/roblox-studio-plugins/README.md` — Roblox Studio plugin tooling: workspaces (RoadBuilder V2.0, PluginTemplate), plugins folder, workflow overview.
- `Docs/tools/roblox-studio-plugins/build-and-install.md` — Rojo/Wally/Rokit build & install pipeline, commands, verification, caveats.
- `Docs/tools/git/README.md` — Git tool guide: vault repo/remote, rules, common commands, safe recovery.
- `Docs/tools/git/commit-messages.md` — custom commit message structure, types, scopes, rules, examples.
- `Docs/tools/git/pull-request-messages.md` — PR title/description structure, types, scopes, rules, examples, T3 Code instruction.
- `Docs/tools/vaultboard/README.md` — VaultBoard whiteboard workspace guide: run (local/Docker), config pointers, agent CLI/MCP, data/backup/upgrade, verification.

### Guides (on demand)

- `Docs/guides/project-documentation.md` — project documentation guide (no tiers or intended structure; flexible single-file/folder profiles, doc quality, optional starters).
- `Docs/guides/agent-swarm-coordination.md` — multi-agent swarm guide (roles, messaging vs file bus, doc ownership, locks, handoff/conflict handling).

### Projects (on demand)

Two supported layouts, freely chosen (personal profiles are local-only and gitignored; no tiers or required structure):
- **Single file:** `Docs/projects/<Project>.md` — optional starter `Docs/projects/_TEMPLATE.md`.
- **Folder:** `Docs/projects/<Project>/` — any Markdown files/subfolders; optional starter `Docs/projects/_TEMPLATE/`.

Local profiles:
- `Docs/projects/fps-test.md` — fps-test Roblox Studio FPS project (Rojo/Rokit setup, 007 First Light reference goal, MCPs, commands).
- `Docs/projects/RoadBuilder.md` — RoadBuilder v2.0 Roblox Studio road-network plugin (single-file profile: build/MCP workflow, data catalogs, Editor Hub, gotchas).
- `Docs/projects/vault-board/README.md` — VaultBoard whiteboard workspace (folder profile).
- `Docs/projects/proj10k/README.md` — proj10k social-media journey project (folder profile: overview/status + `sprites.md` sprite pipeline and pose catalog).

## Skills

`Skills/` is the global OpenCode skill source root. Subfolders are grouping categories — the skill ID is the folder containing `SKILL.md` (e.g. `Skills/external/unslop/SKILL.md` → ID `unslop`).

### `vault/` — vault-owned skills

- `Skills/vault/agent-vault/SKILL.md` — manage the vault: add/change/remove/import items and sections, keep indexes accurate, wire and validate.
- `Skills/vault/agent-panels/SKILL.md` — create/update/preview/remove HTML panels under `Panels/<Project>/<panel>/` (see `Panels/README.md`).
- `Skills/vault/question/SKILL.md` — reinforce `Rules/rule-question-mode.md`: for informational/status questions answer Yes/No first with a short current-state description, make no changes, and ask whether the user wants changes.
- `Skills/vault/docs-import/SKILL.md` — import a source project's docs into `Docs/projects/<Project>.md` or `Docs/projects/<Project>/` in a free-form single-file/folder layout (no tiers/required structure).
- `Skills/vault/docs-review/SKILL.md` — review a project's docs for accuracy/usefulness/navigation/links (no tiers or required structure); report findings + next action (read-only).
- `Skills/vault/docs-promote/SKILL.md` — Docs Restructure: split/merge/move/rename/add docs freely when the current layout stops fitting (no tiers or prescribed target structure; ID kept as `docs-promote`).
- `Skills/vault/docs-refactor/SKILL.md` — refactor project docs for accuracy, links, duplication, staleness, clarity, and scannability (no tiers/required structure).
- `Skills/vault/agent-orchestrator/SKILL.md` — multi-agent orchestration: when invoked, acts as lead and runs Lead → Workers → Reviewer → Integrate/Verify (spawns scoped workers with project/context, fresh read-only review, verification; prompts in `references/prompts.md`).
- `Skills/vault/feature-video/SKILL.md` — capture/record a verified short demo video of a requested feature (implement it first if missing) with Playwright/ffmpeg/screen/CLI recipes in `references/recipes.md` and `scripts/capture-web.mjs`; returns an embeddable video path.
- `Skills/vault/git-commit/SKILL.md` — current project repo: commit changes following the Git rules + commit-message format (review diffs, exclude secrets/local-only/generated files, run checks, stage intended paths, commit, report); no push or history rewrite.
- `Skills/vault/git-commit-push/SKILL.md` — current project repo: same safe commit workflow plus push the current branch safely (inspect upstream/divergence, push without force, stop on rejection, verify sync).
- `Skills/vault/git-pull/SKILL.md` — current project repo: safe fetch + fast-forward-only pull; stops on dirty trees/diverged branches, never rebase/reset/stash.
- `Skills/vault/git-vault-commit/SKILL.md` — vault repo (`~/projects/zddeis-AGENTS-Vault`) commit only: validate with `scripts/validate.py`, follow Git rules/message format, no push.
- `Skills/vault/git-vault-commit-push/SKILL.md` — vault repo commit + safe push: validate, commit, check upstream/divergence, push current branch without force, verify sync.
- `Skills/vault/git-vault-pull/SKILL.md` — vault repo safe pull: fast-forward only, stops on dirty/diverged, then runs `scripts/validate.py` + `wire.py --check`.
- `Skills/vault/github-distribution/SKILL.md` — audit a project's docs/code and make it GitHub-ready for public distribution: select only applicable README/license/CI/releases/packages/Pages/security/community features, present list, ask user approval before implementing + settings checklist (catalog in `references/github-features.md`, templates in `references/templates.md`).
- `Skills/vault/tool-mcp-finder/SKILL.md` — recommend tools/services/APIs/SDKs and MCP servers for a planned project or vague need; checks vault + live config first, researches/verifies external options, evaluates fit/security/license/maintenance, states whether a real MCP exists, and returns a concise ranked recommendation (sources/rubric in `references/sources.md`).
- `Skills/vault/url-open/SKILL.md` — open an http(s) URL in the user's default browser via detached `xdg-open`.
- `Skills/vault/vaultboard/SKILL.md` — operate VaultBoard boards, nodes, markdown panels, dockable/floating workspace widgets, embeds/assets, vault docs, and live updates via CLI, HTTP/WebSocket API, or 20-tool stdio MCP; prerequisites, ops/validation rules, workflow, safety, verification.

### `external/` — imported / third-party skills

- `Skills/external/find-skills/SKILL.md` — discover/install skills from the open agent skills ecosystem. Imported from `~/.agents/skills/find-skills`.
- `Skills/external/effect/SKILL.md` — Effect v4 / effect-smol TypeScript patterns (repo-oriented; imported from `projects/opencode/.opencode/skills/effect`).
- `Skills/external/unslop/SKILL.md` — redesign AI-looking UI into a designed interface; includes references/images/scripts (CC-BY-4.0; imported from `projects/TheOdinProject/.opencode/skills/unslop`).
- `Skills/external/code-quality/SKILL.md` — code quality report for an `orchestrator/` folder using `npm run check:all` (frontmatter name `orchestrator-code-quality`; imported from `projects/job-ops/.opencode/skills/code-quality`).
- `Skills/external/frontend-design/SKILL.md` — Anthropic Frontend Design: distinctive, intentional visual design guidance (aesthetic direction, typography, layout, copy, self-critique). Imported from `anthropics/skills` (`skills/frontend-design` @ `719bc4d`; Apache-2.0, `LICENSE.txt`).
- `Skills/external/ui-ux-pro-max/SKILL.md` — UI/UX design intelligence for web/mobile/desktop with searchable local data/scripts (styles, palettes, typography, UX rules, icons, charts, stacks) and design-system generation; includes `data/`, `references/`, `scripts/`. Imported from `nextlevelbuilder/ui-ux-pro-max-skill` (`.claude/skills/ui-ux-pro-max` @ `990fab9`; MIT, `LICENSE`).
- `Skills/external/design-principles/SKILL.md` — precise, minimal design system for dashboards/admin UIs (imported from `projects/job-ops/.codex/skills/design-principles`).

### `personal/` — user-authored skills

- `Skills/personal/directory-strictness/SKILL.md` — tree map of a target directory labeled Strict / Partially strict / Fully open from governing contracts/validators.
- `Skills/personal/effect-magnifier/SKILL.md` — add restrained, modern animations and interaction effects (motion thought process, timing budgets, React/scroll/typewriter pitfalls, verification) without AI slop.

## MCPs

- `MCPs/blender/SETUP.md` — Blender MCP (`mcp-for-blender`) live bpy bridge; project-local to `fps-test` (OpenCode + T3), addon in Flatpak Blender 5.3, loopback port 9876.
- `MCPs/browse/SETUP.md` — global browser MCP (`browse`, exposes the `browse:browse` MCP skill).
- `MCPs/twilio-phone/SETUP.md` — local stdio phone MCP that places real calls via Twilio Programmable Voice (TTS + Gather speech/keypad Q&A); works from Portugal with a Twilio trial account.
- `MCPs/roblox-studio/SETUP.md` — Roblox Studio MCP via Wine/Vinegar wrapper and dedicated prefix; generic per-project setup + T3 registry.
- `MCPs/rea/SETUP.md` — REA (Reverse Engineer Anything) stdio MCP from `morluto/rea` / npm `rea-agents`; pinned-version wiring, Ghidra/Java env, verification and caveats (live wiring project-scoped for `MxREA` and `fps-test`).
- `MCPs/vaultboard/SETUP.md` — VaultBoard local stdio MCP (`agent/vaultboard_agent.py mcp`) recipe: OpenCode V2/legacy wiring, T3 registry (live wiring configured project-scoped for `vault-board`; OpenCode global unchanged), verification, caveats, removal.

## Panels

- `Panels/README.md` — contract + guide: layout, create/update/remove panels/projects/files, default style, static vs live data, interactive Python backend actions (`backend.py`, inputs, `ctx.run`, API, safety), Python server + management dashboard (search/open/close/docs), validation.
- `Panels/_TEMPLATE/` — starter panel (`index.html`, `data.json`, `backend.py`, `README.md`) with auto-rendered interactive actions + logs.
- `Panels/_EXAMPLES/component-gallery/` — tracked reference component gallery (default style; reuse snippets; not served as a panel).
- Personal panels live at `Panels/<Project>/<panel>/` (local-only; gitignored).

## Global wiring

Managed from `vault.json` by `scripts/wire.py`:

- `~/.config/opencode/AGENTS.md` → symlink to `<vault>/AGENTS.md`
- `~/.config/opencode/opencode.json`:
  - `skills`: `~/projects/zddeis-AGENTS-Vault/Skills`
  - `instructions`: `~/projects/zddeis-AGENTS-Vault/Rules/rule-*.md`, `~/projects/zddeis-AGENTS-Vault/Docs/cross-project/*.md`

Project-level wiring is documented per project in `Docs/projects/`; the vault does not mutate project repos automatically.

## Maintenance

- `SETUP.md` — fresh machine / clone / fresh `git init` / move / re-wire runbook.
- `./bootstrap.sh` — wire global config + AGENTS symlink, then validate.
- `python3 scripts/wire.py --check` — verify wiring only.
- `python3 scripts/validate.py` — validate structure, skills, contracts, and wiring.
- Use the `agent-vault` skill for all vault workflows.
