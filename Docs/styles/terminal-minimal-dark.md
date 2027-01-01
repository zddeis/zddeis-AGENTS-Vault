# Terminal Minimal Dark

- **ID:** `terminal-minimal-dark`
- **Vibe:** minimal dark monospace terminal-style UI — TUI-inspired, content-first, flat and quiet
- **Fits:** any page type — SaaS dashboards, data tables, admin/settings pages, landing pages, docs, forms, status pages, CLI/TUI views. This is a **visual base**, not a layout template.
- **Reference values are defaults:** hex values/sizes below are recommended tokens, not hard rules; adapt per product while keeping the visual identity.
- **Base-only rule:** this style defines monochrome hierarchy, typography, surfaces/borders, density, states, and restraint. Page layout/structure/components come from the page's job — never copy the test panel layout or build specific page skeletons from this doc.

## Fonts & assets

- **System monospace stack only** — `ui-monospace, Menlo, Consolas, "Liberation Mono", monospace`; no bundled or proprietary fonts required.
- No proprietary fonts, logos, images, or app-specific assets are included or required. Icons/diagrams are inline SVG/CSS; optional open-source mono webfonts (e.g. JetBrains Mono, SIL OFL 1.1) may be loaded by the product if desired.

## 1. Visual foundation (portable)

- **Color system:** near-black canvas; slightly lifted dark surfaces for inputs/secondary areas; neutral gray text hierarchy; hairline borders; color reserved for semantic meaning (danger/error/focus or an optional functional accent), never decoration. Prefer grayscale emphasis (weight/brightness/rules) over hue.
- **Typography system:** monospace everywhere; modest semibold titles; small muted labels (sentence/lowercase, no ALL-CAPS shouting or tracked eyebrow pills); body 13–14px with compact line-height; tabular numerals for data. Use brightness/weight, not multiple fonts, for hierarchy.
- **Spacing & density rhythm:** compact 4/7/10/12/20/22/28px step scale; tighten spacing in dense regions and open it up for airy pages while keeping the monochrome flatness.
- **Surfaces, borders & elevation:** flat fills + 1px borders; no drop shadows, gradient washes, glass, or elevated cards. Group content with top/bottom rules or simple bordered surfaces when interaction demands; keep nesting minimal.
- **Shape, texture & imagery:** near-square geometry (4px controls, 0px rows/sections); flat crisp iconography (inline SVG); charts/imagery in monochrome with minimal 1px lines and semantic accents only when required.
- **Motion & interaction states:** restrained and fast (~120–180ms ease-out) or none; hover/focus brightens text/border, links underline, inputs brighten border, focus is always visible (bright border or outline); disabled lowers opacity/contrast; destructive hover/error uses danger color only. Respect reduced-motion (disable non-essential transitions).
- **Tone / Do & Don't:**
  - Do: monochrome grays, near-black canvas, flat 1px rules, compact mono typography, muted lowercase labels, icon-only controls where appropriate, visible keyboard focus, subtle semantic color.
  - Don't: cards with shadows, gradients, glossy pills, multiple brand hues, non-monospace UI fonts, nested boxes, decorative noise, or app-specific dashboard layouts/imagery.

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#0a0a0a` | near-black canvas |
| surface | `#111111` | inputs/secondary controls/insets |
| surface-2 | `#141414` | optional hover/secondary row |
| text | `#d4d4d4` | body |
| text-strong | `#f4f4f4` | titles/hover/focus |
| muted | `#737373` | labels/secondary |
| subtle | `#525252` | counts/captions |
| border-subtle | `#222222` | row/section dividers |
| border-control | `#333333` | inputs/buttons |
| border-focus | `#666666` | hover/focus edge |
| accent (optional functional) | `#a3a3a3` | monochrome emphasis; use color only if semantics need it |
| success / warning | `#86efac` / `#fbbf24` | optional functional status only |
| danger / danger-border | `#f87171` / `#7f1d1d` | destructive/error/focus only |
| spacing | `4, 7, 10, 12, 20, 22, 28` px | compact; scale up for airy pages |
| radius | `4px` controls, `0` rows/sections | square-ish |
| borders | `1px` | rules/controls |
| font-mono | `ui-monospace, Menlo, Consolas, "Liberation Mono", monospace` | all UI/data |
| type-display | `clamp(22px, 3vw, 40px)` / 600 / 1.15 | large headings; scale to the page hierarchy |
| type-h2 | `13–18px` / 500–600 / 1.3 | section heading |
| type-body | `13–14px` / 400 / 1.5 | compact UI/data |
| type-label | `11–12px` / 400–500 | muted labels/meta |
| motion | `120–180ms ease-out` | state changes only; respect reduced motion |

## 3. Applying to any page type (token-level guidance, not layouts)

- **SaaS dashboards / data apps:** apply the `surface`/`border-subtle` tokens, muted labels, compact type and tabular numerals; reserve semantic accent for meaningful state.
- **Landing / marketing:** scale display type and whitespace up while keeping the flat monochrome palette, 1px rules and monochrome graphics.
- **Docs / content / editors:** use 13–15px body type with relaxed line-height, muted headings, inline code surfaces and underlined links; keep hierarchy quiet.
- **Settings / forms / auth:** use `surface` controls with `border-control`, brighter focus border/outline, muted labels, and inline danger text + icon.
- **Tables / lists / feeds:** use compact density, `border-subtle` separators, subtle hover brightening, and muted text/icon status.
- **Overlays / modals / toasts / mobile:** use flat `background`/`surface` fills with a 1px border, 4px control radius, visible focus and comfortable touch targets.
- **Charts / media:** use monochrome lines/areas, `border-subtle` grids/axes, muted labels, and semantic accent only where data meaning requires; treat imagery monochrome or low-saturation when appropriate.

## 4. Platform recipes (reference, optional)

### Web / CSS

```css
:root {
  --bg: #0a0a0a; --surface: #111111; --text: #d4d4d4; --strong: #f4f4f4;
  --muted: #737373; --subtle: #525252; --rule: #222222; --control: #333333; --focus: #666666; --danger: #f87171;
  --mono: ui-monospace, Menlo, Consolas, "Liberation Mono", monospace;
  --radius-control: 4px; --space: 4px;
}
body { margin: 0; background: var(--bg); color: var(--text); font: 13px/1.5 var(--mono); }
h1, h2, h3 { color: var(--strong); font-weight: 600; letter-spacing: -.01em; }
a { color: inherit; text-decoration: none; }
a:hover, a:focus-visible { color: var(--strong); text-decoration: underline; }
input, select, textarea, button { font: inherit; color: var(--text); background: var(--surface); border: 1px solid var(--control); border-radius: var(--radius-control); }
input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible, a:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
button:hover { color: var(--strong); border-color: var(--focus); }
button.danger:hover, .error { color: var(--danger); border-color: #7f1d1d; }
/* Apply to whatever containers the page needs; no required layout classes. */
```

### Terminal / TUI

- Native expression: dim/bold/underline/inverse instead of color, aligned monospace columns, horizontal rules/blank lines; separate groups with whitespace, not nested boxes; status as plain text labels.

### Native / desktop / mobile

- Near-black flat windows/sheets with 1px dividers, platform monospace or readable system fallback if needed, 4px control corners, no elevated shadows; increase touch targets without decorating; keep high-contrast focus and system text scaling.

### CLI / non-visual

- Plain-text columns/rows with aligned mono output, blank line section separation, explicit text states, minimal ANSI dim/bold/underline; color only for errors/destructive prompts.

## 5. Accessibility & adaptation

- **Invariants (keep on every page):** near-black canvas, monochrome gray hierarchy, monospace typography, flat 1px rules/controls (no cards/shadows/gradients), compact density where data is dense, muted labels, semantic color only.
- **Flexible (adapt freely):** page layout/component mix, display type scale, asc/desc hierarchy, whitespace/density, optional functional accent hue, touch target sizing, whether borders or open whitespace separate groups.
- **Accessibility:** maintain ≥4.5:1 contrast for essential text (don't use `subtle` for critical copy); clear visible keyboard focus; pair color-coded states with text/icons; support zoom/reflow; respect reduced-motion and high-contrast modes.

## Usage prompt

> Use `Docs/styles/terminal-minimal-dark.md` as a **base visual style only** — not a layout template. Design the page structure/components for the page's job (SaaS dashboard, landing, docs, settings, table, overlay, etc.), then apply this style's tokens: near-black canvas, monochrome grays, system monospace typography, flat 1px rules/controls, compact density, muted lowercase labels, minimal semantic color, visible focus and restrained motion. Do not copy style test panel layouts, constrain page width/columns, or build app-specific components.
