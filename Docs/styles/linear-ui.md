# Linear UI

- **ID:** `linear-ui`
- **Vibe:** near-black precision product UI — `#08090a` canvas, softly lifted `#0f1011` surfaces with 8px radii separated by faint luminance steps (minimal borders), Inter typography in 510/590 weights with tight negative heading tracking, 16px/24px body rhythm, 9999px pill controls with layered inset/shadow detail, circular icon controls, quiet gray hierarchy and restrained indigo accent
- **Fits:** any page type — SaaS dashboards, landing/marketing pages, docs/content, settings/forms, tables/lists, overlays, mobile. This is a **visual base**, not a layout template.
- **Reference values are defaults:** tokens/measurements come from linear.app/docs/start-guide, linear.app/contact, and linear.app/now (Jan 2027); adapt while keeping the dark precision language.
- **Base-only rule:** this style defines surface/border treatment, typography, color, radii, control shapes, spacing/density and motion only. Page structure/layout/components come from the page's purpose — never copy the style test panel layout or Linear-specific components (docs sidebars, issue boards, product feature cards, customer logos, etc.).

## Fonts & assets

- **Inter** (SIL Open Font License 1.1) — open-source variable UI font; bundled at `Docs/styles/assets/fonts/inter/inter-latin-wght-normal.woff2` with `OFL.txt` (supports weights 100–900, including 510/590; copy into the product's public/fonts folder or install via `@fontsource-variable/inter` / Google Fonts).
- No proprietary fonts, logos, screenshots, or other binary assets are included or required. Icons/diagrams in panels are inline SVG/CSS authored for the style.
- Copy into a web product and declare:
  ```css
  @font-face { font-family: "Inter"; font-style: normal; font-weight: 100 900; font-display: swap; src: url("./fonts/inter-latin-wght-normal.woff2") format("woff2"); }
  ```
  Then use `"Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`.

## 1. Visual foundation (portable)

- **Color system:** `#08090a` canvas with `#0f1011` raised surfaces and `#141517` inputs/nested fields; `#f7f8f8` text, `#8a8f98` muted labels, `#62666d` subtle meta; ultra-faint `rgba(255,255,255,.05)` lines used sparingly for row dividers (not card outlines) and `#1c1c1f` for control boundaries; restrained indigo `#5e6ad2` for primary actions/selection/focus; light invert `#e5e5e6`/`#08090a` for secondary-highlight controls; semantic green/yellow/red only for status dots/tags with labels. Avoid bright neon, rainbow accents, or heavy glow.
- **Typography system:** Inter everywhere; H1 clamp 32–48px weight 510 with tight tracking (measured −0.704px at 32px, −1.056px at 48px, line-height ~1–1.125); H2 24px/590 (−0.288px); H3 20px/510 (−0.24px); body 16px/24px weight 400; UI controls 13–15px weight 510 (−0.13 to −0.18px); secondary 14px 510 `#8a8f98`; mono only for IDs/code. Use weights/size/contrast for hierarchy.
- **Spacing & density rhythm:** 4px base; typical steps 4/8/12/16/20/24/32px; scale padding and gaps with the page's density from compact data views to airy marketing while keeping crisp typography. No arbitrary half-step spacing.
- **Surfaces, borders & elevation:** flat near-black surfaces separated primarily by luminance steps, spacing and subtle background transitions (surfaces are flat with `.25s` background transition); **border restraint:** use borders sparingly — never outline cards, panels, sidebars, topbars, badges, avatars or section groups, and never nest multiple outlined boxes. Reserve 1px `rgba(255,255,255,.05)` lines for dense table/list row dividers and `#1c1c1f` for control boundaries (inputs/icon buttons where needed). No heavy shadows on containers; controls get layered inset/drop micro-shadows (pills) or 1px dark borders (icon controls). Surface radius defaults to 8px (6–12px by density).
- **Shape, texture & imagery:** small controlled radii on surfaces (8px typical, 10–12px optional for large containers), pill 9999px/100px controls/toggles, 50% circle icon buttons; flat/no texture or glass blur; clean 1–1.5px inline SVG line icons; imagery/screenshots inside 8–12px rounded dark frames when needed, never as decorative backgrounds.
- **Motion & interaction states:** fast, crisp `0.16s cubic-bezier(.25,.46,.45,.94)` for border/background/color/shadow/transform; cards may transition background/transform `.25s`; buttons hover brighten/lighten with press scale `.98`; links brighten/underline; focus uses 2px soft indigo ring; hover row background `rgba(255,255,255,.02–.035)`; status dots have faint tint halo; respect reduced-motion.
- **Tone / Do & Don't:**
  - Do: #08090a canvas + #0f1011 8px surfaces separated by luminance/spacing with minimal borders, Inter 510/590 weights and tight negative display tracking, 16px/24px body, flat quiet surfaces, 9999px pill buttons with layered detail, circular icon controls, monochrome gray hierarchy + restrained indigo accent, semantic status dots.
  - Don't: bright glows/neon, border-heavy layouts (outlined cards/sidebars/topbars/badges, nested outlines), heavy drop shadows, thick borders, rainbow accents, monospace terminal styling, loud gradients, or Linear-specific components/assets (sidebar docs nav, issue tracker UI, product feature cards, logos, screenshots).

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#08090a` | app/page canvas |
| surface | `#0f1011` | flat cards/panels |
| surface-hover | `#111213` | card/row hover |
| surface-2 | `#141517` | inputs/insets |
| text | `#f7f8f8` | body |
| text-strong | `#ffffff` | display/selected |
| muted | `#8a8f98` | secondary labels |
| subtle | `#62666d` | tertiary/meta |
| border-faint | `rgba(255,255,255,.05)` | sparingly: row/divider lines only, not card outlines |
| border-control | `#1c1c1f` | inputs/icon controls only |
| control-fill | `rgba(255,255,255,.05)` | secondary pills |
| invert-fill / invert-text | `#e5e5e6` / `#08090a` | light pill |
| accent | `#5e6ad2` | primary/selection/focus |
| accent-hover | `#6875d5` | hover brighten |
| focus-ring | `rgba(94,106,210,.45)` | 2px ring |
| success / warning / danger | `#4cb782` / `#f2c94c` / `#eb5757` | status dots/tags only (pair with label) |
| shadow-pill | `inset 0 0 0 1px rgba(255,255,255,.03), inset 0 1px 0 rgba(255,255,255,.04), 0 0 0 1px rgba(0,0,0,.6), 0 4px 4px rgba(0,0,0,.1)` | secondary pill |
| shadow-invert | `0 8px 2px rgba(0,0,0,0), 0 5px 2px rgba(0,0,0,.01), 0 3px 2px rgba(0,0,0,.04), 0 1px 1px rgba(0,0,0,.07), 0 0 1px rgba(0,0,0,.08)` | light pill |
| spacing | `4, 8, 12, 16, 20, 24, 32` px | 4px base |
| radius-surface | `8px` (6–12px dense/large) | avoid huge card radii |
| radius-pill | `9999px` / `100px` | buttons/toggles/pills/tags |
| radius-circle | `50%` | icon buttons |
| font-sans | `"Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` | SIL OFL 1.1; bundled asset |
| font-mono | `ui-monospace, Menlo, Consolas, "Liberation Mono", monospace` | IDs/code only |
| type-h1 | `clamp(32px, 4.2vw, 48px)` / 510–590 / 1.0–1.125 / `-0.022em` | measured 32/36/-0.704 & 48/48/-1.056 |
| type-h2 | `24px` / 590 / 1.33 / `-0.012em` | measured 24/32/-0.288 |
| type-h3 | `20px` / 510 / 1.33 / `-0.012em` | measured 20/26.6–32/-0.24 |
| type-body | `16px` / 400 / 24px | measured body |
| type-ui | `13–15px` / 510 / `-0.13 to -0.18px` | buttons/labels |
| motion-ui | `.16s cubic-bezier(.25,.46,.45,.94)` | border/background/color/shadow/transform |
| motion-card | `background .25s, transform .25s` | surface hover |

## 3. Applying to any page type (token-level guidance, not layouts)

- **SaaS dashboards / data apps:** apply the `#08090a` canvas, `#0f1011` 8px surfaces separated by luminance/spacing and subtle shadows (not card/sidebar/topbar outlines), Inter 510/590 hierarchy, pill controls, circular icon controls, status dots + labels and restrained indigo accent; keep sparse hairlines only inside dense tables/lists.
- **Landing / marketing:** scale display H1 tracking/weight, use muted 16px copy on `#08090a`, flat surfaces or open sections with subtle separation (minimal borders), pill CTAs, subtle framed product visuals, and minimal shadows (depth via luminance steps).
- **Docs / content / editors:** use the 16px/24px body and 24px/590, 20px/510 heading hierarchy; sparse hairlines or spacing between sections; inline code on `#141517` with subtle radius/soft edge; links brighten or use indigo on hover.
- **Settings / forms / auth:** inputs on `#141517` with faint border and 8px radius (or pill search/command fields); 2px indigo focus ring; pill buttons with layered detail; toggles/selection use indigo + labels.
- **Tables / lists / feeds:** flat rows on `#0f1011` with sparse row dividers only (no outer box), muted meta, status dots + text labels, subtle hover, circular icon actions, and sticky headers on `surface` with minimal/no rules.
- **Overlays / modals / toasts / mobile:** `#0f1011` surfaces with 8–12px radius over a subtle flat backdrop dim (a single hairline only if needed for definition); pill controls, circular icon close, comfortable touch targets; respect safe areas/reduced motion.
- **Charts / media:** quiet chart surfaces (`#0f1011`/`#141517`), faint grid lines, muted axis labels, indigo/neutral series with semantic colors only for status; framed imagery with subtle border/radius.

## 4. Platform recipes (reference, optional)

### Web / CSS

```css
@font-face { font-family: "Inter"; font-style: normal; font-weight: 100 900; font-display: swap; src: url("./fonts/inter-latin-wght-normal.woff2") format("woff2"); }
:root {
  --bg: #08090a; --surface: #0f1011; --surface-hover: #111213; --surface-2: #141517;
  --text: #f7f8f8; --strong: #fff; --muted: #8a8f98; --subtle: #62666d;
  --border: rgba(255,255,255,.05); --control-border: #1c1c1f; --control-fill: rgba(255,255,255,.05);
  --accent: #5e6ad2; --accent-hover: #6875d5; --red: #eb5757; --green: #4cb782; --yellow: #f2c94c;
  --sans: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --mono: ui-monospace, Menlo, Consolas, "Liberation Mono", monospace;
  --ease: cubic-bezier(.25,.46,.45,.94);
}
body { margin: 0; background: var(--bg); color: var(--text); font: 400 16px/24px var(--sans); -webkit-font-smoothing: antialiased; }
h1 { margin: 0; font-size: clamp(32px, 4.2vw, 48px); line-height: 1.05; font-weight: 510; letter-spacing: -0.022em; color: var(--text); }
h2 { margin: 0; font-size: 24px; line-height: 1.33; font-weight: 590; letter-spacing: -0.012em; }
h3 { margin: 0; font-size: 20px; line-height: 1.33; font-weight: 510; letter-spacing: -0.012em; }
a { color: var(--text); text-decoration: none; transition: color .16s var(--ease), opacity .16s var(--ease); }
a:hover { color: #fff; text-decoration: underline; text-underline-offset: 3px; }
input, select, textarea { font: 400 14px/1.4 var(--sans); color: var(--text); background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; }
input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible, a:focus-visible { outline: none; box-shadow: 0 0 0 2px rgba(94,106,210,.45); }
button { display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 16px; border: 0; border-radius: 9999px; font: 510 15px/1 var(--sans); letter-spacing: -0.01em; cursor: pointer; transition: background-color .16s var(--ease), color .16s var(--ease), box-shadow .16s var(--ease), transform .16s var(--ease); }
button:hover { filter: brightness(1.08); }
button:active { transform: scale(.98); }
button.primary { background: var(--accent); color: #fff; box-shadow: inset 0 1px 0 rgba(255,255,255,.16), 0 1px 2px rgba(0,0,0,.3); }
button.primary:hover { background: var(--accent-hover); filter: none; }
button.secondary { background: var(--control-fill); color: var(--text); box-shadow: inset 0 0 0 1px rgba(255,255,255,.03), inset 0 1px 0 rgba(255,255,255,.04), 0 0 0 1px rgba(0,0,0,.6), 0 4px 4px rgba(0,0,0,.1); }
button.invert { background: #e5e5e6; color: var(--bg); box-shadow: 0 3px 2px rgba(0,0,0,.04), 0 1px 1px rgba(0,0,0,.07), 0 0 1px rgba(0,0,0,.08); }
.surface { background: var(--surface); border-radius: 8px; transition: background .25s, transform .25s; }
.surface:hover { background: var(--surface-hover); }
/* Minimal borders: separate surfaces by background luminance/spacing, not outlines. Reserve 1px lines for inputs/dense row dividers and optional control boundaries (e.g. circular icon control: 1px #1c1c1f). */
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
```

### Terminal / TUI

- Compact plain rows with dim metadata, bold/highlight selection, status dot/symbol + label; minimal rules; no box walls.

### Native / desktop / mobile

- `#08090a` canvas with `#0f1011` flat 8px surfaces separated by luminance/spacing (minimal borders), Inter/system sans with medium headings and tight tracking, 16px body, 40px pill buttons, 32px circular icon buttons, status dots; respect dynamic type/reduced motion/safe areas.

### CLI / non-visual

- Dense aligned columns, muted secondary text, bold labels + status symbols, minimal blank-line section separation.

## 5. Accessibility & adaptation

- **Invariants (keep on every page):** `#08090a` near-black canvas, `#0f1011` flat surfaces with 8px radius separated by luminance/spacing and minimal borders, Inter typography in 510/590 weights with tight display tracking and 16px/24px body rhythm, pill buttons with layered inset/shadow, circular icon controls, restrained indigo accent, quiet gray hierarchy, fast 0.16s transitions.
- **Flexible (adapt freely):** page layout/component mix, column/row density, heading clamp size per page, 6–12px surface radius by density, indigo hue/light accents, optional light-theme inversion preserving type/pill/border language, number of surfaces (avoid excessive nesting).
- **Accessibility:** `#f7f8f8` on `#08090a`/`#0f1011` is high contrast; use `#8a8f98` only for secondary copy; statuses paired with text/icons; visible 2px indigo focus ring; 36–44px targets where touch/keyboard use requires; respect reduced motion/text scaling/high contrast.

## Usage prompt

> Use `Docs/styles/linear-ui.md` as a **base visual style only** — not a layout template. Choose page structure/components for the page's actual job (SaaS dashboard, landing page, docs, settings, table, overlay, mobile, …) and apply this style's `#08090a` canvas, `#0f1011` flat 8px surfaces with minimal borders (separate by luminance, spacing and subtle transition), Inter typography (SIL OFL) in 510/590 weights with tight display tracking, 16px/24px body, pill controls with layered detail, circular icon controls, restrained indigo accent, quiet gray hierarchy and fast 0.16s transitions. Do not copy style test panel layouts, constrain page width/columns, or use Linear-specific components (docs sidebars, issue boards, feature cards, logos).
