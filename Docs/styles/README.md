# Style Docs

Reusable visual style bases for projects, pages, and panels.

## Contract

- One style per markdown file: `Docs/styles/<style-id>.md` (lowercase kebab-case IDs; e.g. `terminal-minimal-dark.md`).
- **Style = visual base, not a layout or page template.** A style defines visual attributes (color/token system, typography/scale, spacing/density, surfaces/borders/elevation, radii, textures/imagery, motion, interaction states) that can be applied to **any page type** — SaaS dashboards, landing/marketing pages, docs/content, settings/forms, tables, overlays, mobile, etc. It must not require a specific page structure, layout, navigation, container width/max-width, column count, or app-specific components.
- Not auto-loaded; read/reference the style when building UI for a project/page/panel.
- Each style defines **fonts & assets**, **visual foundation** (portable rules), **recommended token defaults** (values are defaults, not hard rules), **page-type application guidance** (token-level, not layouts), **optional platform recipes** (Web/CSS tokens/base rules, TUI, native, CLI), **accessibility & adaptation**, and a short **usage prompt**.
- Keep immutable visual invariants separate from flexible/adaptable values and page layout choices.
- **Border restraint:** styles should prefer surface/luminance contrast, spacing and subtle elevation for separation; treat borders as sparse accents (control boundaries, dense table/list dividers, focus edges), not as outlines around every card, panel, sidebar, badge or container.
- **Assets & licensing:** any bundled asset (font, image, icon) must be usable/redistributable with a clear open license and license file; put them under `Docs/styles/assets/` and document paths, licenses, and `@font-face`/usage in the style. Use open-source fonts or system fallback stacks only; never bundle or require proprietary fonts (e.g. SF Pro) or app-specific logos/screenshots. Prefer inline SVG/CSS for decorative marks.
- **Test panels are not templates:** `Panels/Styles/<style-id>/` panels are comparison swatches using one fixed test-bench layout. Never use their layout/section order as the design for a real page — use the style doc as the base and design the page for its own job.
- List every style under `## Docs` → `### Style docs` in `INDEX.md`; validated by `scripts/validate.py`.
- Project profiles may reference styles via the `Style:` field; panels should follow the referenced style's visual base.

## Add / change a style

1. Copy `Docs/styles/_TEMPLATE.md` to `Docs/styles/<style-id>.md` (or edit an existing style).
2. Fill fonts/assets + visual foundation + tokens + page-type application + optional platform recipes + accessibility; keep exact values as defaults.
3. Add/update its entry under `Docs` → `Style docs` in `INDEX.md`.
4. If adding/changing bundled assets, place them under `Docs/styles/assets/` with licenses and update `Docs/styles/assets/fonts/README.md`/asset notes.
5. `python3 scripts/validate.py`.

## Remove a style

1. Check references in project profiles, guides, skills, and panels.
2. Delete the file (and any exclusive assets); remove its `INDEX.md` entry.
3. `python3 scripts/validate.py`.

Do not store secrets here.
