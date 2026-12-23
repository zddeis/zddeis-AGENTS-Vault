# <Style Name>

- **ID:** `<style-id>` (filename without `.md`)
- **Vibe:** <one-line description>
- **Best for:** <panels / dashboards / apps / terminals / ...>
- **Reference values are defaults:** concrete hex values/sizes below are recommended tokens, not hard rules; adapt per platform while keeping the core style and roles.

## 1. Core style (portable)

- **Principles:** <3-5 platform-agnostic rules (e.g. monochrome, flat borders, content-first)>
- **Hierarchy:** <how title, body, secondary, labels are distinguished>
- **Density / spacing rhythm:** <compact vs airy; rhythm rules>
- **Color roles:** <background, surface, text, muted, border, semantic/danger — roles first, values later>
- **Typography roles:** <font families, weights, casing, what uses mono vs sans>
- **Interaction & state:** <hover/focus/active/disabled; how links and buttons signal affordance>
- **Do / Don't:** <platform-agnostic rules>

## 2. Tokens (recommended defaults)

| Role | Default | Notes / adapt |
| --- | --- | --- |
| background | `#...` | |
| surface | `#...` | |
| text | `#...` | |
| text-strong | `#...` | |
| muted | `#...` | |
| subtle | `#...` | |
| border-subtle | `#...` | rows/dividers |
| border-control | `#...` | inputs/buttons |
| border-focus | `#...` | |
| danger / danger-border | `#...` | semantic, optional per platform |
| spacing | `<scale>` | |
| radius | `<value>` | |
| borders | `<width>` | |
| font-body / font-mono | `<stacks>` | |

## 3. Platform recipes (reference, optional)

### Web / CSS

```css
/* reference implementation; tokens may be overridden */
```

### Terminal / TUI

- <how it translates: borders/whitespace/inverse/underline instead of color, alignment>

### Native / desktop / mobile

- <how it translates: list rows, 1px dividers, touch targets, system fonts>

### CLI / non-visual

- <plain text structure, columns, state labels, optional dim/bold>

## 4. Scale adaptation

- **Small / single panel:** <rules>
- **Medium app:** <navigation + reused primitives>
- **Large / dense:** <toolbar/filter/list patterns, preserve invariants>
- **Accessibility:** <contrast, focus, don't rely on color alone>
- **Invariants (keep on every platform):** <must-keep list>
- **Flexible (adapt):** <optional list>

## Usage prompt

> Use `Docs/style/<style-id>.md` for the UI of this project/panel, adapting the tokens and platform recipe to the target stack.
