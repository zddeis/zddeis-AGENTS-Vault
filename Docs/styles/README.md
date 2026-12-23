# Style Docs

Reusable visual/UI style guides for projects and panels.

## Contract

- One style per markdown file: `Docs/styles/<style-id>.md` (lowercase kebab-case IDs; e.g. `terminal-minimal-dark.md`).
- Not auto-loaded; read/reference the style when building UI for a project/panel.
- Each style defines a **portable core** (principles, hierarchy, color/typography roles, interaction rules, do/don't), **recommended token defaults** (values are defaults, not hard rules), **optional platform recipes** (Web/CSS, TUI, native, CLI), **scale adaptation** (small → large), and a short usage prompt.
- Avoid hard-coding one platform: keep immutable invariants separate from flexible/adaptable values.
- List every style under `## Docs` → `### Style docs` in `INDEX.md`; validated by `scripts/validate.py`.
- Project profiles may reference styles via the `Style:` field; panels should follow the referenced style.

## Add / change a style

1. Copy `Docs/styles/_TEMPLATE.md` to `Docs/styles/<style-id>.md` (or edit an existing style).
2. Fill the portable core + token defaults + optional platform recipes + scale adaptation; keep exact values as defaults.
3. Add/update its entry under `Docs` → `Style docs` in `INDEX.md`.
4. `python3 scripts/validate.py`.

## Remove a style

1. Check references in project profiles, guides, skills, and panels.
2. Delete `Docs/styles/<style-id>.md`; remove its `INDEX.md` entry.
3. `python3 scripts/validate.py`.

Do not store secrets here.
