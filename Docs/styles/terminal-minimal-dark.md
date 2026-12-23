# Terminal Minimal Dark

- **ID:** `terminal-minimal-dark`
- **Vibe:** minimal dark monospace terminal-style UI — TUI-inspired, content-first, flat and quiet
- **Best for:** panels/dashboards, admin lists, status pages, progress lists, CLI/TUI, dense tool UIs
- **Reference values are defaults:** hex values/sizes below are recommended tokens, not hard rules; adapt per platform while keeping the core style and color/type roles.

## 1. Core style (portable)

- **Principles:**
  - Monochrome dark, near-black canvas; gray text hierarchy carries emphasis instead of color.
  - Content-first, minimal chrome: no cards, shadows, gradients, glossy badges, or decorative panels.
  - Flat, bordered structure: thin 1px lines separate rows/sections; spacing defines groups.
  - Terminal feel: monospace typography, compact density, lowercase muted labels, icon-only actions.
  - Restraint: color is reserved for meaning (e.g. destructive hover/focus/error), never decoration.
- **Hierarchy:** strong text (`#f4f4f4`) for titles/active; body (`#d4d4d4`/`#e5e5e5`); muted (`#737373`) for labels/status; subtle (`#525252`) for counts.
- **Density / spacing rhythm:** compact list rows (~7–10px vertical padding, 10px gap); larger gaps (14–24px) only between sections/header. Prefer fewer borders over nested boxes.
- **Color roles:**
  - canvas/background → default near-black
  - surface (inputs/secondary controls) → slightly lifted dark
  - text / text-strong → readable grays
  - muted / subtle → secondary labels/counts
  - border-subtle → rows/dividers; border-control → inputs/buttons; border-focus/hover → brighter gray
  - semantic: `danger` for destructive hover/focus/error only; optional `accent`/status colors only if function requires (never decorative gradients)
- **Typography roles:**
  - Monospace for UI text, labels, data, code.
  - Page title: modest size, semibold; section headings: small, muted, lowercase.
  - Status/metadata labels: smaller (11–12px), muted; no ALL-CAPS shouting or letter-spaced eyebrow pills.
- **Interaction & state:**
  - Links/titles: same color as body; underline + brighter text on hover/focus.
  - Icon buttons: 1px border, transparent fill, muted icon; hover/focus brightens border/text; destructive hover uses danger color.
  - Inputs: simple border + dark surface; focus brightens border (no glow/ring decoration).
  - Keyboard/focus must be visible on every platform; don't rely only on color.
- **Do / Don't:**
  - Do: monospace, near-black, gray monochrome, flat rows with 1px borders, compact density, icon-only SVG/vector actions, lowercase labels.
  - Don't: cards/panels, box shadows, gradients, pill badges, bright accents, non-monospace UI text, nested boxes.

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#0a0a0a` | near-black canvas |
| surface | `#111111` | inputs/secondary control background |
| text | `#d4d4d4` | body; links/titles can use `#e5e5e5` |
| text-strong | `#f4f4f4` | headings/hover |
| muted | `#737373` | labels/status |
| subtle | `#525252` | counts/secondary metadata |
| border-subtle | `#222222` | row/section dividers |
| border-control | `#333333` | inputs/icon buttons |
| border-focus | `#666666` | hover/focus border |
| danger | `#f87171` | destructive hover/error text |
| danger-border | `#7f1d1d` | destructive hover border |
| spacing | `4, 7, 10, 12, 20, 22, 28` px | compact rhythm; scale proportionally on non-web |
| radius | `4px` controls, `0` rows | square-ish; adapt per platform |
| borders | `1px` | thin dividers/controls |
| font-mono | `ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace` | use platform mono if unavailable |

## 3. Platform recipes (reference, optional)

### Web / CSS

```css
/* Reference implementation for a small admin/list page. Tokens may be overridden. */
body {
  margin: 0; padding: 28px 20px;
  background: #0a0a0a; color: #d4d4d4;
  font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
}
main { max-width: 760px; margin: 0 auto; }
header { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 22px; }
h1 { margin: 0; font-size: 15px; font-weight: 600; color: #f4f4f4; }
.sub { color: #737373; font-size: 12px; margin-top: 2px; }
input[type="search"] {
  font: inherit; color: #e5e5e5; background: #111; border: 1px solid #333;
  border-radius: 4px; padding: 5px 8px; width: 200px; outline: none;
}
input[type="search"]:focus { border-color: #666; }
input[type="search"]::placeholder { color: #666; }
h2 { font-size: 12px; font-weight: 500; color: #737373; margin: 20px 0 6px; }
.list { list-style: none; margin: 0; padding: 0; border-top: 1px solid #222; }
.item { display: flex; align-items: center; gap: 10px; padding: 7px 0; border-bottom: 1px solid #222; }
.name { flex: 1; color: #e5e5e5; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
a.name { text-decoration: none; }
a.name:hover { color: #fff; text-decoration: underline; }
.state { font-size: 11px; color: #737373; }
.actions { display: flex; gap: 4px; }
.icon {
  display: inline-flex; align-items: center; justify-content: center;
  width: 26px; height: 26px; padding: 0; border: 1px solid #333; border-radius: 4px;
  background: transparent; color: #a3a3a3; cursor: pointer; text-decoration: none;
}
.icon:hover { color: #f4f4f4; border-color: #666; }
.icon.danger:hover { color: #f87171; border-color: #7f1d1d; }
```

### Terminal / TUI

- Use whitespace and thin box-drawing or horizontal rules for row separation; avoid nesting boxes.
- Emphasize with bold/inverse/underline instead of color; use dim for muted labels/counts.
- Keep aligned columns: title left, status next, actions right; truncate long titles with ellipsis.
- If color is supported, reserve it for destructive/error/active states only.

### Native / desktop / mobile

- Use the platform monospace font (or a clean system sans only if required for accessibility) with the same size hierarchy.
- Render lists as flat rows with 1px dividers; no elevated cards/shadows/rounded containers.
- Icon buttons: ~26–32px on desktop; increase touch targets (~40–44px) on mobile while keeping icons 15–18px and thin borders.
- Inputs: dark surface + 1px border; visible focus ring/border; placeholder muted.
- Respect text scaling and high-contrast/accessibility settings; don't rely on red alone — pair with icon/label.

### CLI / non-visual

- Table/list columns: `name`, `state`, `actions`; plain-text state labels (`served`, `closed`).
- Use indentation/blank lines instead of boxes; optional ANSI dim/bold/underline; red only for errors/destructive prompts.

## 4. Scale adaptation

- **Small / single panel:** single column (max ~760px), one list, search input in header, row actions right.
- **Medium app:** add top nav/tabs using the same 1px-bordered flat structure; reuse row/list/search primitives; keep sections separated by lines/whitespace, not cards.
- **Large / dense:** sticky toolbar/filter bar, search + filters, virtualized/long lists; keep compact row density and monochrome hierarchy; use a single accent/semantic color only when it conveys state.
- **Accessibility:** maintain readable contrast on near-black; visible focus; semantic state text/icons; respect reduced motion and OS text scaling.
- **Invariants (keep on every platform):** monospace UI feel, near-black background, monochrome gray hierarchy, flat 1px lines, no cards/shadows/gradients, compact density, muted lowercase labels, restrained semantic color.
- **Flexible (adapt):** exact hex values (respect platform contrast/themes), font stack, spacing scale, radius, touch target sizes, navigation layout, optional semantic accent.

## Usage prompt

> Use `Docs/styles/terminal-minimal-dark.md` for the UI of this project/panel. Keep its core style (dark monochrome monospace, flat bordered rows, compact density, no cards/shadows/gradients), adapt the tokens and platform recipe to the target stack.
