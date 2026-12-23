# zddeis-AGENTS-Vault

Cross-project source of truth for agent setup: **Rules**, **Docs**, **Skills**, **MCPs**, and any future sections you add.

It is designed to be self-describing, low-noise in context, safely extensible, and wired into OpenCode from one place.

## Why this architecture

- **Single source of truth**: content lives in this vault; `~/.config/opencode/` only points at it (one symlink + config entries).
- **Small always-on context**: only `AGENTS.md`, `Rules/rule-*.md`, and `Docs/cross-project/*.md` load in every session. Skills and project docs are loaded on demand.
- **Self-describing**: `INDEX.md` is the agent/human catalogue; `vault.json` is the machine-readable manifest; every section has a contract (`README.md`) with add/change/remove rules.
- **Reproducible wiring**: `scripts/wire.py` updates only vault-managed entries in global `opencode.json` and preserves everything else (e.g. existing `mcp` config). `bootstrap.sh` re-wires on a new machine.
- **Validated**: `scripts/validate.py` checks layout, skill frontmatter/IDs, section contracts, MCP guides, and global wiring.
- **Extensible**: sections are top-level folders listed in `vault.json`; add/remove/rename sections or items with the `agent-vault` skill.
- **No secrets**: MCP guides are recipes; live config and tokens stay in their proper stores.
- **Personal project profiles stay local**: `Docs/projects/*.md` (except `_TEMPLATE.md`) are gitignored so the vault repo is portable/shareable; agents create profiles from the template per machine.

## Layout

```text
zddeis-AGENTS-Vault/
├── AGENTS.md                  # global baseline (symlinked to ~/.config/opencode/AGENTS.md)
├── README.md                  # this file
├── SETUP.md                   # fresh machine / clone / move / re-wire runbook
├── INDEX.md                   # catalogue of sections/items + wiring map (agents read this first)
├── vault.json                 # machine-readable sections + global wiring
├── bootstrap.sh               # wire global config, then validate
├── scripts/
│   ├── wire.py                # idempotent global wiring (--check supported)
│   ├── validate.py            # structure + skills + contracts + wiring validation
│   └── panels_server.py       # Python server for Panels/ (no-cache + SSE auto-refresh)
├── Rules/
│   ├── README.md              # section contract
│   └── rule-*.md              # always loaded globally
├── Docs/
│   ├── README.md              # section contract
│   ├── cross-project/*.md     # always loaded globally
│   ├── guides/*.md            # shared on-demand guides (e.g. project-documentation.md)
│   ├── styles/<style-id>.md    # on-demand UI/visual style guides (+ _TEMPLATE.md)
│   ├── tools/<tool>/          # shared on-demand tool docs
│   └── projects/<Project>/    # on-demand personal profiles (+ _TEMPLATE.md / _TEMPLATE/)
├── Skills/
│   ├── vault/                 # vault-owned skills (agent-vault, agent-panels, ...)
│   ├── external/<skill-id>/   # imported / third-party skills
│   └── personal/<skill-id>/   # user-authored skills
│       ├── SKILL.md           # discovered by OpenCode (Skills/ is a global source root)
│       └── references/...     # loaded only when the skill says so
├── MCPs/
│   ├── README.md              # section contract
│   └── <mcp-id>/SETUP.md      # reproducible setup / verify / removal guide
└── Panels/
    ├── README.md              # section contract + create/update/remove guide
    ├── _TEMPLATE/             # index.html + data.json starter panel
    └── <Project>/<panel>/     # personal panels (local-only, gitignored)
        ├── index.html
        └── data.json
```

## Activation

| Content | Where | How it loads |
| --- | --- | --- |
| Global baseline | `AGENTS.md` | `~/.config/opencode/AGENTS.md` symlink; loads first in every session |
| Rules | `Rules/rule-*.md` | `instructions` glob in global `opencode.json` |
| Cross-project docs | `Docs/cross-project/*.md` | `instructions` glob in global `opencode.json` |
| Shared guides | `Docs/guides/*.md` | On demand; not auto-loaded |
| Style docs | `Docs/styles/*.md` | On demand; not auto-loaded |
| Tool docs | `Docs/tools/<tool>/*.md` | On demand; not auto-loaded |
| Skills | `Skills/<id>/SKILL.md` or grouped `Skills/<category>/<id>/SKILL.md` | `skills` array in global `opencode.json` (`Skills/` source root); skill ID is the folder containing `SKILL.md` |
| Project profiles | `Docs/projects/<Project>.md` | On demand; optionally wired per project via its `opencode.json` `instructions` |
| MCP guides | `MCPs/<id>/SETUP.md` | Never auto-loaded; read when setting up/changing an MCP, then wire live config |
| Panels | `Panels/<Project>/<panel>/index.html` | On demand; local-only; serve via `python3 scripts/panels_server.py` (auto-refresh) |

Ordering notes (OpenCode V2): `AGENTS.md` files (global then project) load before `instructions`; `skills` config entries have the highest skill precedence (they override same-ID project skills).

## Quickstart

Wire on this machine:

```sh
./bootstrap.sh
```

This creates `~/.config/opencode/AGENTS.md -> <vault>/AGENTS.md`, adds/updates the vault-managed `Skills/` and `instructions` entries in `~/.config/opencode/opencode.json` (backing up the old config to `opencode.json.bak`), and runs validation. Config changes reload live in OpenCode.

Full runbook (clone / fresh git init / new machine / moving / what is not restored): [SETUP.md](/home/zddeis/projects/zddeis-AGENTS-Vault/SETUP.md).

On another machine: copy/clone the vault (recommended `~/projects/zddeis-AGENTS-Vault`), then run `./bootstrap.sh`. Scripts resolve the vault path themselves; no path edits needed to wire.

## Day-to-day

- Read `INDEX.md` first to see what exists and where.
- Use the `agent-vault` skill for adding, changing, removing, or importing anything in the vault.
- Run `python3 scripts/validate.py` after vault edits; `python3 scripts/wire.py --check` to verify wiring without writing.

## Git and personal files

- The vault can be version-controlled as a repo; `git init` + commit is the intended baseline.
- Personal project profiles (`Docs/projects/*.md`, except `_TEMPLATE.md`) are **gitignored** so the repo stays reusable/shared-friendly while each machine keeps its own project profiles locally.
- Cross-project docs (`Docs/cross-project/*`) are also **gitignored** (host/machine-specific); create `environment.md` on each machine as needed.
- Never commit secrets/tokens; MCP guides are recipes only.
- `SETUP.md` has the full clone / fresh `git init` / re-wire runbook.

## Notes on design choices

- **Capitalized section folders** (`Rules`, `Docs`, `Skills`, `MCPs`) match the requested "menu options" and are referenced by `vault.json`, so renaming is a deliberate manifest change, not a hidden convention.
- **`Skills/` has no root `README.md`**: OpenCode treats root-level markdown files in a skill source root as flat skills. Skill guidance lives in `INDEX.md` and the `agent-vault` skill instead.
- **Grouped skills**: `Skills/vault/` (vault-owned: agent-vault, agent-panels, ...), `Skills/external/` (imported/third-party), `Skills/personal/` (yours). Group folders only organize files; IDs are the folder names containing `SKILL.md` (keep IDs unique).
- **MCP guides are not configs**: each `SETUP.md` documents exact working wiring, verification, and removal; live config stays in OpenCode/T3 so secrets and machine state aren't duplicated here.
- **Templates live in the meta-skill**: see `Skills/vault/agent-vault/references/templates.md`.
