# Modern Professional

- **ID:** `modern-professional`
- **Vibe:** crisp light-mode product UI — cool neutral canvas, white bordered surfaces, deep ink typography, confident blue accent, subtle low-spread elevation and enterprise-grade clarity
- **Fits:** any page type — SaaS dashboards, admin portals, settings/forms, tables, docs, landing/marketing pages, overlays, mobile. This is a **visual base**, not a layout template.
- **Reference values are defaults:** exact hex/type/spacing values below are recommended tokens; adapt per product while keeping the clean professional identity.
- **Base-only rule:** this style defines visual attributes (color/token system, typography, spacing/density, surfaces/borders/elevation, radii, texture/imagery, motion, interaction states) only. Page structure/layout/components come from the page's job — never copy the test panel layout, impose container widths/columns, or require app-specific components.

## Fonts & assets

- **Inter** (SIL Open Font License 1.1) — open-source variable UI font; bundled at `Docs/styles/assets/fonts/inter/inter-latin-wght-normal.woff2` with `OFL.txt` (supports weights 100–900). Copy it into the product's static/fonts folder or install via `@fontsource-variable/inter` / Google Fonts.
- System fallback: `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`. Monospace only for IDs, codes and technical values (`ui-monospace, Menlo, Consolas, "Liberation Mono", monospace`).
- No proprietary fonts, logos, screenshots, or other binary assets are included or required. Icons are inline SVG (clean 1.5px line icons) or CSS; no app-specific logos/illustrations.

## 1. Visual foundation (portable)

- **Color system:** cool light canvas (`#f6f7f9`) with pure white surfaces and soft gray insets (`#f9fafb`); deep ink text (`#0f172a`), strong headings (`#0b1220`), muted secondary (`#5b6675`), subtle meta (`#8893a2`); precise 1px borders (`#e2e8f0` surfaces, `#cbd5e1` controls); confident blue accent (`#2563eb`, hover `#1d4ed8`) for primary actions, selection, links and focus; semantic green/amber/red reserved for status, paired with text/icon. No neon, purple gradients or rainbow accents.
- **Typography system:** Inter everywhere; clear weight/contrast hierarchy rather than mixed fonts. Display/H1 32–44px weight 600 with tight tracking (-0.02em); H2 20px/600; H3 16px/600; body 14–15px/22px weight 400; UI labels/buttons 13–14px weight 500–600; captions 12px weight 500; tabular numerals for metrics and tables; uppercase only for tiny table headers/eyebrows, never body copy.
- **Spacing & density rhythm:** 4px base with 4/8/12/16/20/24/32/40px steps; comfortable padding for readability, tighter steps for dense tables/toolbars; scale whitespace for marketing/landing pages while keeping crisp control sizing.
- **Surfaces, borders & elevation:** white surfaces separated from the cool canvas primarily by background/luminance contrast, spacing and a soft low-spread shadow (`0 1px 2px rgba(15,23,42,.05), 0 1px 3px rgba(15,23,42,.04)`; larger `0 1px 2px rgba(15,23,42,.05), 0 8px 24px rgba(15,23,42,.08)` only for floating layers/menus/popovers); soft inset fields (`surface-2`). **Border restraint:** use borders sparingly — never outline cards, panels, sidebars, topbars, badges, avatars or section groups, and never nest multiple outlined boxes. Reserve 1px lines for form/control affordance boundaries, dense table/list row dividers, and focus/selected edges. Flat fills, no glass blur or gradient washes.
- **Shape, texture & imagery:** restrained radii — 6px controls, 8px panels/cards (10–12px for larger containers), 9999px only for status pills/avatars/toggles; clean 1.5px inline SVG line icons; crisp charts with subtle grid lines; imagery inside subtle bordered 8px frames, never as busy backgrounds.
- **Motion & interaction states:** fast `140–180ms ease-out` for background, border, color and shadow; hover subtly raises contrast/background (`#f8fafc`); buttons darken/brighten slightly with active press scale `.98`; links use accent + underline offset; focus is always visible with a 2px accent ring (`rgba(37,99,235,.35)`); disabled lowers opacity; respect reduced-motion.
- **Tone / Do & Don't:**
  - Do: cool light neutrals, white bordered surfaces, deep slate text, restrained blue accent, clear type hierarchy, tabular numbers, soft semantic status tags, subtle depth, generous whitespace, crisp line icons.
  - Don't: neon glows, purple/rainbow gradients, glassmorphism, border-heavy layouts (outlined cards/sidebars/topbars/badges, nested outlines), heavy card shadows, overly round pill everything, cramped walls of text, or app-specific components/assets.

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#f6f7f9` | cool light canvas |
| surface | `#ffffff` | cards/panels/topbars |
| surface-2 | `#f9fafb` | insets/inputs/subtle hover |
| surface-hover | `#f8fafc` | row/card hover |
| text | `#0f172a` | body |
| text-strong | `#0b1220` | headings/selected |
| muted | `#5b6675` | secondary labels |
| subtle | `#8893a2` | captions/meta |
| border-subtle | `#e2e8f0` | sparingly: row/divider lines only, not card outlines |
| border-control | `#cbd5e1` | inputs/controls only |
| accent | `#2563eb` | primary/selection/focus |
| accent-hover | `#1d4ed8` | primary hover |
| accent-soft | `#eff6ff` | selected/soft accent surface |
| success / warning / danger | `#15803d` / `#b45309` / `#dc2626` | status text; pair with soft tinted bg + label |
| success-soft / warning-soft / danger-soft | `#ecfdf3` / `#fffbeb` / `#fef2f2` | subtle badge backgrounds |
| shadow-card | `0 1px 2px rgba(15,23,42,.05), 0 1px 3px rgba(15,23,42,.04)` | subtle surface lift (replaces borders on cards) |
| shadow-overlay | `0 1px 2px rgba(15,23,42,.04), 0 8px 24px rgba(15,23,42,.08)` | menus/popovers/modals |
| focus-ring | `rgba(37,99,235,.35)` | 2px focus ring |
| spacing | `4, 8, 12, 16, 20, 24, 32, 40` px | 4px base |
| radius-control | `6px` | buttons/inputs/selects |
| radius-surface | `8px` (10–12px large) | cards/panels |
| radius-pill | `9999px` | status pills/avatars/toggles |
| borders | `1px` | hairline rules/borders |
| font-sans | `"Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` | SIL OFL 1.1; bundled asset |
| font-mono | `ui-monospace, Menlo, Consolas, "Liberation Mono", monospace` | IDs/codes only |
| type-h1 | `clamp(32px, 4vw, 44px)` / 600 / 1.1 / `-0.02em` | page titles/hero |
| type-h2 | `20px` / 600 / 1.3 / `-0.01em` | section headings |
| type-h3 | `16px` / 600 / 1.4 / `-0.005em` | card titles |
| type-body | `14–15px` / 400 / 22px | body/data |
| type-ui | `13–14px` / 500–600 / 1.3 | buttons/labels/inputs |
| type-label | `12px` / 500 | captions/table headers |
| motion | `160ms ease-out` | state changes only; respect reduced motion |

## 3. Applying to any page type (token-level guidance, not layouts)

- **SaaS dashboards / data apps:** use the cool canvas + white surfaces separated by luminance/whitespace and subtle shadow (not card/sidebar/topbar outlines), ink/slate hierarchy, tabular numerals, blue accent for primary actions/selection, soft semantic status tags and restrained shadows; keep hairline dividers only inside dense tables/lists.
- **Landing / marketing:** scale display type and whitespace up while keeping the clean light palette, blue accent, subtle borders/shadows, crisp line icons and restrained imagery frames.
- **Docs / content / editors:** 14–15px/22px body with 20px/600 H2 and 16px/600 H3, faint hairline separators, inset code surfaces (`surface-2` with border), blue links with underline offset.
- **Settings / forms / auth:** white/inset inputs with 1px `border-control`, 6px radius, 2px blue focus ring, clear labels and inline error text + icon; subtle blue primary and bordered secondary buttons.
- **Tables / lists / feeds:** white rows with sparse `border-subtle` row dividers only (no outer box), muted metadata, tabular numerals, soft hover wash, compact status tags, sticky headers on `surface` without heavy rules.
- **Overlays / modals / toasts / mobile:** white surfaces with 8–12px radius separated by `shadow-overlay` over a subtle dim backdrop (a single hairline only if needed for definition), 44px touch targets, visible focus and safe-area awareness.
- **Charts / media / illustrations:** crisp blue/accent line and area fills, faint `border-subtle` grid axes, muted axis labels, semantic colors only for status; clean line icons and bordered imagery frames.

## 4. Platform recipes (reference, optional)

### Web / CSS

```css
@font-face { font-family: "Inter"; font-style: normal; font-weight: 100 900; font-display: swap; src: url("./fonts/inter-latin-wght-normal.woff2") format("woff2"); }
:root {
  color-scheme: light;
  --bg: #f6f7f9; --surface: #ffffff; --surface-2: #f9fafb; --surface-hover: #f8fafc;
  --text: #0f172a; --strong: #0b1220; --muted: #5b6675; --subtle: #8893a2;
  --border: #e2e8f0; --control: #cbd5e1; --accent: #2563eb; --accent-hover: #1d4ed8; --accent-soft: #eff6ff;
  --green: #15803d; --amber: #b45309; --red: #dc2626;
  --sans: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --mono: ui-monospace, Menlo, Consolas, "Liberation Mono", monospace;
  --shadow-overlay: 0 1px 2px rgba(15,23,42,.04), 0 8px 24px rgba(15,23,42,.08);
  --ease: cubic-bezier(.2,.6,.3,1);
}
body { margin: 0; background: var(--bg); color: var(--text); font: 400 14px/22px var(--sans); -webkit-font-smoothing: antialiased; }
h1 { margin: 0; font-size: clamp(32px, 4vw, 44px); line-height: 1.1; font-weight: 600; letter-spacing: -.02em; color: var(--strong); }
h2 { margin: 0; font-size: 20px; line-height: 1.3; font-weight: 600; letter-spacing: -.01em; color: var(--strong); }
h3 { margin: 0; font-size: 16px; line-height: 1.4; font-weight: 600; color: var(--strong); }
a { color: var(--accent); text-decoration: none; transition: color .16s var(--ease); }
a:hover { color: var(--accent-hover); text-decoration: underline; text-underline-offset: 3px; }
input, select, textarea, button { font: 500 13px/1.3 var(--sans); color: var(--text); background: var(--surface); border: 1px solid var(--control); border-radius: 6px; }
input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible, a:focus-visible { outline: none; box-shadow: 0 0 0 2px rgba(37,99,235,.35); }
button { padding: 8px 12px; cursor: pointer; transition: background-color .16s var(--ease), border-color .16s var(--ease), color .16s var(--ease), transform .16s var(--ease); }
button:hover { background: var(--surface-hover); border-color: #94a3b8; }
button:active { transform: scale(.98); }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; box-shadow: 0 1px 2px rgba(15,23,42,.08); }
button.primary:hover { background: var(--accent-hover); border-color: var(--accent-hover); }
.surface { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; }
/* Apply tokens to whatever containers the page needs; no prescribed page layout. */
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
```

### Terminal / TUI

- Plain aligned mono columns, bold labels + bracketed status labels (`[OK]`, `[DUE]`), thin horizontal rules and blank line section separation; use ANSI bold/dim/underline sparingly, color only for status/errors.

### Native / desktop / mobile

- Light gray canvas with white 8px surfaces and hairline borders, Inter/system sans hierarchy, 44px touch targets, subtle overlay shadow for sheets/dialogs, 2px accent focus ring, respect dynamic type/reduced motion/safe areas.

### CLI / non-visual

- Dense aligned columns with clear status labels, short verb-first actions, blank-line section separation, minimal ANSI dim/bold; semantic colors only for errors/warnings.

## 5. Accessibility & adaptation

- **Invariants (keep on every page):** cool light neutral canvas, white surfaces separated by luminance/spacing/subtle shadow rather than outlines (minimal borders), deep slate typography with Inter weight/contrast hierarchy, restrained blue accent, 6px controls / 8px surfaces, soft semantic status tags, visible focus and calm motion.
- **Flexible (adapt freely):** page layout/component mix, density/whitespace, surface radius 6–12px, exact blue hue, optional dark-mode token inversion preserving type/border/accent language, chart series shades, number of nested surfaces (avoid excessive nesting).
- **Accessibility:** `#0f172a` on `#ffffff`/`#f6f7f9` is high contrast; use `#5b6675` for secondary copy and avoid `#8893a2` for critical text; statuses paired with text/icons; visible 2px blue focus ring; 44px touch targets where touch/keyboard needs require; support zoom/reflow; respect reduced-motion and high-contrast modes.

## Usage prompt

> Use `Docs/styles/modern-professional.md` as a **base visual style only** — not a layout template. Choose page structure/components for the page's actual job (SaaS dashboard, admin portal, landing page, docs, settings, table, overlay, mobile, …) and apply this style's cool light canvas, white surfaces with minimal borders (separate by luminance, spacing and subtle shadow), deep slate Inter typography, restrained blue accent, soft semantic status tags, 6px/8px radii, low-spread elevation, crisp line icons and fast 160ms interactions. Do not copy style test panel layouts, constrain page width/columns, or add app-specific components/assets.
