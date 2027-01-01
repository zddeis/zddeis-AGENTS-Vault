# <Style Name>

- **ID:** `<style-id>` (filename without `.md`)
- **Vibe:** <one-line visual character>
- **Fits:** any page type — dashboards/data apps, landing/marketing, docs/content, settings/forms, tables/lists, overlays/mobile. This is a **visual base**, not a layout template.
- **Reference values are defaults:** concrete hex/size/shadow values below are recommended tokens, not hard rules; adapt per product while keeping the visual identity.
- **Base-only rule:** styles define visual attributes only (color, typography, spacing/density, surfaces, borders, elevation, radii, texture, motion, interaction states). Page structure/layout/components come from the page's job — never copy a test panel layout or app-specific components.

## Fonts & assets

- <Open-licensed fonts used + license + bundled asset path under `Docs/styles/assets/…`, or system fallback only.>
- <No proprietary fonts/app logos/screenshots are required; list any bundled open assets and licenses.>

## 1. Visual foundation (portable)

- **Color system:** <background/canvas, surface layers, text hierarchy, borders, accent, semantic colors and roles>
- **Typography system:** <font families, scale, weights, tracking, line-height, casing rules>
- **Spacing & density rhythm:** <base spacing steps, how rhythm adapts from dense data to airy marketing>
- **Surfaces, borders & elevation:** <filled/bordered/transparent surfaces, shadow/glow/rim rules; state border restraint — separate mainly by surface/luminance, spacing and subtle elevation, using 1px lines sparingly (control boundaries, dense row dividers, focus edges) rather than outlining every card/panel/sidebar/badge>
- **Shape, texture & imagery:** <radii, patterns/grid/texture/halftone/glass, icon/imagery treatment>
- **Motion & interaction states:** <hover/active/focus/selected/disabled/loading, easing/duration, reduced-motion>
- **Tone / Do & Don't:** <visual rules; explicitly avoid app-specific components/assets>

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#...` | page/canvas base |
| surface / surface-2 | `#...` | any container level |
| text / text-strong | `#...` | body/headings |
| muted / subtle | `#...` | secondary/tertiary |
| border-subtle / border-control | `#...` | rules/controls |
| accent / accent-hover | `#...` | primary/focus/active |
| semantic (success/warning/danger) | `#...` | pair with text/icon, never color alone |
| shadow / elevation | `...` | default/hover |
| spacing | `<scale>` | padding/gaps/section rhythm |
| radius | `<values>` | surfaces/controls/tags |
| borders | `<widths>` | hairlines/frames |
| font-display / font-body / font-mono | `<stacks>` | include fallbacks |
| type scale | `<display/H1/H2/title/body/label ratios>` | weights, tracking, line-height |
| motion | `<duration/easing>` | hover/focus/page transitions |

## 3. Applying to any page type (token-level guidance, not layouts)

- **SaaS dashboards / data apps:** <which tokens to emphasize for dense data, navigation, controls; adjust density while keeping identity>
- **Landing / marketing:** <how to scale display type, whitespace, surfaces/media treatments>
- **Docs / content / editors:** <readability rules, headings, links, code/table treatments>
- **Settings / forms / auth:** <control styles, focus/validation/disabled states, grouping>
- **Tables / lists / feeds:** <row density, separators/hover/selected, badges/stamps>
- **Overlays / modals / toasts / mobile:** <surface/elevation/backdrop/radius, touch sizing>
- **Charts / media / illustrations:** <palette, contrast, chart fills/legends, imagery treatment>

## 4. Platform recipes (reference, optional)

### Web / CSS

```css
/* :root tokens + base element/utility rules only; no prescribed page layout */
```

### Terminal / TUI

- <how the visual identity translates to plain text/ANSI without layout prescription>

### Native / desktop / mobile

- <font/stack, surface/border/elevation, controls, touch/accessibility mapping>

### CLI / non-visual

- <plain text structure, emphasis, status labels>

## 5. Accessibility & adaptation

- **Invariants (keep on every page):** <visual must-keeps>
- **Flexible (adapt freely):** <layout, component mix, density, exact token values>
- **Accessibility:** <contrast, focus, non-color indicators, zoom/reflow, reduced motion/transparency>

## Usage prompt

> Use `Docs/styles/<style-id>.md` as a **base visual style**, not a layout template. Choose page structure/components from the page's purpose (dashboard, landing, docs, settings, table, overlay, …) and apply this style's tokens, typography, color, surfaces, borders/radii, texture, motion and interaction states to whatever components the page needs. Do not copy style test panel layouts or app-specific components.
