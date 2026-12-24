# Blueprint Schematic

- **ID:** `blueprint-schematic`
- **Vibe:** engineering blueprint / drafting sheet — cyan-white technical lines on deep blueprint blue, grid paper, callouts and sheet stamps
- **Best for:** technical dashboards, status/spec pages, architecture/reference indices, tool/admin UIs, documentation maps
- **Reference values are defaults:** adapt exact blue/grid density/font stack per platform; keep the drafting-sheet language.

## 1. Core style (portable)

- **Principles:**
  - Drafting-sheet canvas: blueprint-blue ground with a fine grid (major + minor lines) or equivalent technical paper texture.
  - Thin cyan/white hairlines: 1px solid frames and borders; dashed rules for secondary separations/annotation dividers.
  - Schematic framing: outer sheet border with corner tick marks, figure labels (`FIG. 1 — ...`), sheet/drawing numbers, revision/approval stamps.
  - Technical typography: monospace uppercase labels, letter-spaced headings, precise coordinates/codes (`A-01`); body remains compact and readable.
  - Flat and precise: no shadows/gradients/cards; state is shown as stamped outlined labels, not color fills.
- **Hierarchy:** bright cyan-white headings → light cyan body → muted steel-cyan metadata/paths → dashed borders for lower-priority groups.
- **Density / spacing rhythm:** moderate compact technical spacing; ruled rows with consistent padding; section labels as figure annotations.
- **Color roles:** canvas = blueprint blue; grid = translucent white lines; lines/text = cyan-white; muted = steel cyan; active/hover = brighter fill or dashed underline; danger hover = soft coral/red highlight only.
- **Typography roles:** monospace for all labels/data; uppercase kicker/legend with wide tracking; page title uppercase; paths/codes small muted.
- **Interaction & state:** hover row = faint cyan wash; title hover = dashed underline; buttons = outlined rectangular boxes that invert (light bg/dark text) on hover; focus = dashed border; closed/disabled = dashed stamp/muted.
- **Do / Don't:**
  - Do: grid paper, corner ticks, figure annotations, stamps, monospace uppercase, outlined buttons, dashed secondary rules.
  - Don't: rounded cards, glossy gradients, drop shadows, colorful pills, decorative icons unrelated to drafting.

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#06345f` | deep blueprint blue |
| sheet tint | `rgba(3, 42, 78, .42)` | main sheet fill over grid |
| grid major | `rgba(255,255,255,.07)` | 80px grid lines |
| grid minor | `rgba(255,255,255,.03)` | 16px grid lines |
| text | `#d9f3ff` | primary cyan-white |
| text-strong | `#f2fbff` | titles/hover |
| muted | `#8fc6e6` | labels/legend/footer |
| path/meta | `#7fb2d0` | paths/annotations |
| border | `rgba(217,243,255,.55)` | sheet/frames/controls |
| border-soft | `rgba(217,243,255,.4)` | inner frames |
| danger-hover-bg | `#ffb4a8` | destructive hover |
| danger-hover-text | `#5a130a` | on danger hover |
| font | `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` | platform mono |
| border width | `1px` | hairlines; 2px only on active/focus |
| stamp/box padding | `2–10px` | compact |

## 3. Platform recipes (reference, optional)

### Web / CSS

```css
body {
  color:#d9f3ff; font:12.5px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  background-color:#06345f;
  background-image:
    linear-gradient(rgba(255,255,255,.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.07) 1px, transparent 1px),
    linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 1px);
  background-size:80px 80px, 80px 80px, 16px 16px, 16px 16px;
}
.sheet { max-width:920px; margin:0 auto; border:1px solid rgba(217,243,255,.55); padding:22px; background:rgba(3,42,78,.42); position:relative; }
.sheet::before, .sheet::after { content:""; position:absolute; width:14px; height:14px; border:1px solid #d9f3ff; }
.sheet::before { top:-5px; left:-5px; border-right:none; border-bottom:none; }
.sheet::after { bottom:-5px; right:-5px; border-left:none; border-top:none; }
h1 { letter-spacing:.16em; text-transform:uppercase; font-weight:600; }
.row { display:grid; grid-template-columns:46px 1fr 150px 120px; gap:12px; padding:12px; border-bottom:1px dashed rgba(217,243,255,.35); }
.btn { border:1px solid rgba(217,243,255,.55); background:transparent; color:#d9f3ff; text-transform:uppercase; font:inherit; padding:5px 7px; }
.btn:hover { background:#d9f3ff; color:#06345f; }
```

### Terminal / TUI

- Use ASCII/box-drawing sheet frames with corner ticks; label sections `FIG. 1`, `FIG. 2`.
- Show columns `CODE | NAME | STATE | ACTIONS`; dashed horizontal rules for pending/closed items.
- Invert colors for hover/selected row; use reverse video for stamps (`[SERVED]`, `[CLOSED]`).

### Native / desktop / mobile

- Use a subtle grid canvas or paper texture; 1px borders; square corners; mono/system-condensed labels.
- Keep corner ticks/figure labels on panels; buttons as outlined rectangles (invert on press/focus).
- On touch, enlarge hit targets but preserve thin borders and uppercase labels; allow horizontal scroll for wide schematic rows.

### Print / PDF / CLI

- PDF/print: cyan/blue monochrome on white or white on blueprint blue; crop marks, sheet numbers, revision stamps in corners.
- CLI: `FIG. 1` headings, aligned monospace columns, `+--` frames, state stamps in brackets.

## 4. Scale adaptation

- **Small / single sheet:** one framed sheet with header, legend, and a single list/drawing frame.
- **Medium app:** multiple numbered `FIG.` sections/panels with shared sheet frame; toolbar as a schematic legend bar.
- **Large / dense:** nested sub-sheets with callout labels/coordinates, sidebar index as table of contents/sheet list, legend/detail pane; keep hairline borders and grid legible.
- **Accessibility:** maintain high contrast of cyan-white text on blue; don't rely on dashed borders alone for state—include text `served`/`closed`; visible dashed focus outline; scale mono text for readability.
- **Invariants (keep everywhere):** blueprint blue ground + grid, cyan-white hairlines, dashed secondary rules, mono uppercase technical labels, sheet/figure annotations, outlined/inverting controls, stamps instead of pills.
- **Flexible (adapt):** exact blue/grid size, font stack, spacing, row layout, panel nesting, print/color variations.

## Usage prompt

> Use `Docs/styles/blueprint-schematic.md` for the UI of this project/panel. Keep the blueprint drafting-sheet language (blue grid, cyan-white hairlines, mono uppercase labels, figure annotations, stamps), adapting tokens and platform recipe to the target stack.
