# Blueprint Schematic

- **ID:** `blueprint-schematic`
- **Vibe:** engineering blueprint / drafting sheet — cyan-white technical hairlines on deep blueprint blue, grid paper, callouts, sheet stamps and precise mono typography
- **Fits:** any page type — SaaS dashboards, data/status pages, landing pages, docs/specs, settings, tables, overlays, mobile. This is a **visual base**, not a layout template.
- **Reference values are defaults:** exact blue/grid/font/size values are recommended tokens; adapt per product while keeping the drafting-sheet language.
- **Base-only rule:** this style defines visual attributes (blueprint palette, grid texture, hairline rules, technical typography, stamps/annotations as a surface treatment) only. Page layout/components come from the page's job — never copy the test panel layout or assume a fixed sheet/diagram structure.

## Fonts & assets

- **System monospace stack only** — `ui-monospace, Menlo, Consolas, "Liberation Mono", monospace`; no bundled or proprietary fonts required.
- No proprietary fonts, logos, images, or app-specific assets are included or required. Grids/frames/ticks/stamps are CSS/inline SVG; optional open-source mono webfonts (e.g. JetBrains Mono/IBM Plex Mono, SIL OFL 1.1) may be loaded by the product if desired.

## 1. Visual foundation (portable)

- **Color system:** deep blueprint-blue canvas with fine major/minor grid lines; cyan-white text/lines; steel-cyan muted metadata; translucent white/cyan hairlines for frames/rules; danger only as soft coral highlight paired with text; no brand rainbow.
- **Typography system:** monospace for all labels/data; uppercase/letter-spaced technical headings and labels where appropriate; compact readable body; precise coordinates/codes; pair with tabular numerals. Use casing tracking sparingly on body copy.
- **Spacing & density rhythm:** measured technical step scale (2–28px); tighten for dense technical data and open up for airy pages while keeping the grid/line-based precision.
- **Surfaces, borders & elevation:** translucent blueprint-tinted surfaces over the grid; 1px solid cyan-white frames/borders; dashed rules for secondary divisions/annotations; flat only — no rounded cards, drop shadows, glossy gradients, or glass blur.
- **Shape, texture & imagery:** square/sharp corners; blueprint blue grid (80px major + 16px minor lines); optional corner tick marks, drawing numbers, figure labels (`FIG. 1 — ...`) and revision/approval stamps as annotations on components or containers; technical line icons/diagrams; no decorative icons unrelated to content.
- **Motion & interaction states:** restrained/fast (~120–160ms ease-out): row hover faint cyan wash, title hover dashed underline, buttons invert (light bg/dark text) on hover/focus, focus uses visible dashed/bright border, disabled/closed uses muted/dashed stamp; respect reduced-motion.
- **Tone / Do & Don't:**
  - Do: blueprint blue grid, cyan-white hairlines, dashed secondary rules, mono uppercase/technical labels, bits of diagram language (figure/annotation/stamp) applied to components, outlined/inverting controls, flat precision.
  - Don't: rounded cards, shadows/gradients, glossy glass, colorful pill fills, or unrelated decorative icons.

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#06345f` | deep blueprint blue |
| sheet/surface tint | `rgba(3,42,78,.42)` | translucent container fill (optional) |
| surface-solid | `#0a3a66` | fallback over grid |
| grid major | `rgba(255,255,255,.07)` | 80px grid lines |
| grid minor | `rgba(255,255,255,.03)` | 16px grid lines |
| text | `#d9f3ff` | primary cyan-white |
| text-strong | `#f2fbff` | headings/hover |
| muted | `#8fc6e6` | labels/legend/secondary |
| path/meta | `#7fb2d0` | paths/annotations/captions |
| border | `rgba(217,243,255,.55)` | frames/controls/rules |
| border-soft | `rgba(217,243,255,.4)` | inner frames/secondary rules |
| border-dash | `rgba(217,243,255,.35)` | dashed secondary separators |
| accent-highlight | `rgba(217,243,255,.08)` | hover/selected wash |
| danger-hover-bg / text | `#ffb4a8` / `#5a130a` | destructive hover only |
| success / warning | `#b9f6d0` / `#ffe29a` | optional semantic text only |
| spacing | `2, 6, 10, 14, 20, 28` px | precise; scale up for airy pages |
| radius | `0` | square/sharp corners |
| borders | `1px`; `2px` active/focus | hairlines; dashed for secondary |
| font-mono | `ui-monospace, Menlo, Consolas, "Liberation Mono", monospace` | all UI/data |
| type-display | `clamp(26px, 4vw, 52px)` / 600 / 1.05 / `0.06em` uppercase | large headings; scale to the page hierarchy |
| type-h2 | `13–18px` / 600 / uppercase / `0.1em` | section headings |
| type-body | `12.5–14px` / 400 / 1.5 | technical readability |
| type-label | `10–11px` / 600 / uppercase / `0.1em` | figure labels/stamps/meta |
| motion | `120–160ms ease-out` | hover/focus/selection only |

## 3. Applying to any page type (token-level guidance, not layouts)

- **SaaS dashboards / data apps:** apply the grid background, translucent surface tint, hairline borders/dashed separators, mono/uppercase labels, stamped status labels and optional figure annotations.
- **Landing / marketing:** scale display type/whitespace up while keeping the grid, hairline frames, technical annotations and precise line-art diagrams.
- **Docs / content / editors:** high-contrast cyan-white body on blueprint blue, ruled headings/tables, dashed callouts, framed code surfaces; keep body copy readable without over-uppercasing.
- **Settings / forms / auth:** use tinted inputs with 1px borders, dashed focus outlines, inverting button styling and stamp-like validation/status labels paired with text/icon.
- **Tables / lists / feeds:** use hairline/dashed rules, faint cyan hover wash, uppercase tracked headers and optional reference codes.
- **Overlays / modals / toasts / mobile:** use a blueprint-tinted surface over a dimmed grid backdrop, optional corner ticks, square corners, outlined controls and comfortable touch targets.
- **Charts / media / illustrations:** cyan-white line work and axes, translucent fills, muted steel labels, brightness/dash patterns for data series (never a rainbow), paired with series labels.

## 4. Platform recipes (reference, optional)

### Web / CSS

```css
:root {
  --blue: #06345f; --text: #d9f3ff; --strong: #f2fbff; --muted: #8fc6e6; --meta: #7fb2d0;
  --line: rgba(217,243,255,.55); --line-soft: rgba(217,243,255,.4); --dash: rgba(217,243,255,.35);
  --accent: #ffb4a8; --accent-ink: #5a130a;
  --mono: ui-monospace, Menlo, Consolas, "Liberation Mono", monospace;
}
body {
  margin: 0; color: var(--text); font: 12.5px/1.5 var(--mono); background-color: var(--blue);
  background-image:
    linear-gradient(rgba(255,255,255,.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.07) 1px, transparent 1px),
    linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 16px);
  background-size: 80px 80px, 80px 80px, 16px 16px, 16px 16px;
}
h1, h2, h3 { color: var(--strong); font-weight: 600; margin: 0 0 .4em; }
h1 { text-transform: uppercase; letter-spacing: .16em; }
h2, h3 { text-transform: uppercase; letter-spacing: .1em; }
a { color: var(--text); text-decoration: none; }
a:hover, a:focus-visible { color: var(--strong); text-decoration: underline dashed; text-underline-offset: 3px; }
input, select, textarea, button { font: inherit; color: var(--text); background: rgba(3,42,78,.42); border: 1px solid var(--line-soft); border-radius: 0; }
input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible, a:focus-visible { outline: 1px dashed var(--strong); outline-offset: 2px; }
button:hover { background: var(--text); color: var(--blue); border-color: var(--text); }
button.danger:hover { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
/* Optional utilities: .framed { border:1px solid var(--line); background:rgba(3,42,78,.42); } .stamp { border:1px solid var(--line-soft); padding:2px 6px; text-transform:uppercase; letter-spacing:.08em; } */
```

### Terminal / TUI

- ASCII/box-drawing rules and sheet frames, `FIG.` labels, aligned mono columns, dashed horizontal separators, bracketed state stamps (`[READY]`); bold/inverse instead of color.

### Native / desktop / mobile

- Blueprint-blue textured/framed surfaces with 1px cyan-soft borders, square corners, mono uppercase labels, outlined rectangular controls; keep touch targets large; maintain high contrast; optional grid texture in page background.

### CLI / non-visual

- Plain mono columns/sections with `FIG.`-style labels, dashed rules and bracketed stamps; no color needed; pair state text with symbols.

## 5. Accessibility & adaptation

- **Invariants (keep on every page):** blueprint blue grid, cyan-white hairlines, dashed secondary rules, mono technical/uppercase labels, flat sharp geometry, framed/annotation/stamp language, outlined/inverting controls.
- **Flexible (adapt freely):** page layout/component mix, grid density, exact blue hues, frame/ticks usage, display scale, touch sizing, optional patterns instead of color for data series.
- **Accessibility:** maintain high contrast cyan-white on blue; don't rely on dashed borders/color alone for state—include text/icon; visible dashed/bright focus outline; support zoom/reflow; avoid low-contrast `path/meta` for critical copy; respect reduced-motion.

## Usage prompt

> Use `Docs/styles/blueprint-schematic.md` as a **base visual style only** — not a layout template. Design page structure/components for the page's job (dashboard, landing, docs, settings, table, overlay, etc.), then apply this style's blueprint blue grid, cyan-white hairlines, dashed secondary rules, mono uppercase technical typography, flat annotation/stamp surface treatments, outlined/inverting controls and restrained motion. Do not copy style test panel layouts, constrain page width/columns, require a fixed sheet structure, or add app-specific diagrams/assets.
