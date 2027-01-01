# Panel style rule

- The **default panel style** is the dashboard style: `Docs/styles/terminal-minimal-dark.md` — near-black background, monochrome gray hierarchy, monospace font, flat 1px-bordered rows/layout, no cards, no shadows, no gradients, no rounded panels or colored progress bars.
- New panels use this default style unless the user or the project profile chooses another style from `Docs/styles/<style-id>.md`.
- Start from `Panels/_TEMPLATE/` (which follows the default style) unless the user/project selected a different style.
- Keep the dashboard and panels visually consistent when using the default style.
- Style docs are **visual bases for any page type** (dashboards, landing, docs, settings, tables, overlays, …), not layout templates. Design each page/panel structure for its own purpose and apply only the style's tokens/typography/surfaces/controls/motion. `Panels/Styles/` panels are fixed-layout comparison swatches — never copy their layout as a page/panel template.
