# Docs

Reference knowledge shared across projects, plus per-project profiles.

## Contract

### Cross-project docs (always loaded)

- Location: `Docs/cross-project/<topic>.md`
- Every `*.md` in `Docs/cross-project/` is loaded globally via `instructions` (see `vault.json`).
- Keep these concise, factual, and stable: environment facts, shared conventions, tooling quirks. No procedures (use skills) and no strict rules (use `Rules/`).
- Existing files reload on edit; new files matching the glob load on the next config change/reload.
- Local-only: `Docs/cross-project/*` is gitignored (machine/host-specific facts); create per machine as needed.

### Style docs (on demand)

- Location: `Docs/styles/<style-id>.md` + `Docs/styles/README.md` contract + `_TEMPLATE.md`.
- Reusable visual/UI styles (palette, typography, layout, components, CSS); referenced by project profiles/panels.

### Tool docs (on demand)

- Location: `Docs/tools/<tool>/README.md` + topic files alongside (e.g. `build-and-install.md`).
- Documents reusable tools/workflows/integrations shared across projects (not project-specific).
- Not loaded globally; read when a task uses that tool or profile points there.

### Shared guides (on demand)

- Location: `Docs/guides/<topic>.md` — reusable how-to/architecture guides applied across projects (not auto-loaded).
- Linked from `INDEX.md` under `## Docs` → `### Guides`; read them when a project profile or task points there.

### Project profiles (on demand)

- Two supported forms, chosen by project size:
  - **Single file (small projects):** `Docs/projects/<Project>.md`
  - **Folder (larger projects):** `Docs/projects/<Project>/README.md` is the required overview/index entry point, plus as many topic files as needed (`architecture.md`, `conventions.md`, `docs.md`, `workflows.md`, ...). All are plain markdown inside that project's folder.
- Name must match the project folder name (e.g. `CameraRotate`).
- Not loaded globally. Read the profile when working in that project. For a folder profile, start at its `README.md` and follow links to topic files.
- To auto-load a project profile, add its path/glob to the project's `opencode.json` under `instructions`:
  - single file: `~/projects/zddeis-AGENTS-Vault/Docs/projects/<Project>.md`
  - folder: `~/projects/zddeis-AGENTS-Vault/Docs/projects/<Project>/*.md` (or list specific files)
- Templates: `Docs/projects/_TEMPLATE.md` (single file) and `Docs/projects/_TEMPLATE/README.md` (folder entry).

## Add / change a doc

1. Create/edit the file in the correct folder.
2. Add/update its entry in `INDEX.md`.
3. For a changed cross-project doc, no config change is needed; for a new/removed one, reload/trigger config reload if needed.
4. Run `python3 scripts/validate.py`.

## Remove a doc

1. Check references in project profiles, skills, rules, and project configs.
2. Delete the file and remove its entry from `INDEX.md` (or archive first if user asked to keep history).
3. Run `python3 scripts/validate.py`.

Do not store secrets or credentials here.
