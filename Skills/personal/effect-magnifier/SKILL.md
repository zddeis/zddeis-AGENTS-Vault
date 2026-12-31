---
name: Effect Magnifier
description: Add restrained, modern animations and interaction effects to a page or feature without generic AI slop. Use when asked to make a UI feel more alive, polished or modern; add motion, micro-interactions, transitions, typing/fade effects, scroll affordances or chart/card animations; or audit/fix an existing motion pass. Includes the design-first thought process, timing/easing budgets, React/scroll/typewriter pitfalls and browser verification.
---

# Effect Magnifier

Make a static interface feel alive using a few purposeful, well-timed effects — never a pile of random animation. Motion must clarify what happened, reward an action, or preserve spatial continuity while staying out of the user's way.

## Thought process (why these rules exist)

Read this before choosing effects. The goal is **felt quality**, not "number of animations".

1. **Start from the product, not an effects catalog.**
   Inspect the page's real hierarchy, design tokens, typography, components and existing motion first. Effects must look native to that design system. Asking "which effects would look cool?" produces slop; asking "which state changes currently feel instant, dead or confusing?" produces good motion.

2. **Every effect must answer one of three questions.**
   - *What just happened?* (a sent message springs out of the composer; copy turns into a checkmark; a status badge pops).
   - *What is happening now?* (thinking dots, avatar pulse, typing words, streaming cursor replacement, chart drawing).
   - *Where did it come from / go?* (FLIP send, expand/collapse grid rows, smooth scroll following new lines, scroll anchoring).
   If an effect does none of these, delete it.

3. **Motion is hierarchy, not decoration.**
   Pick a small number of primary "beats" for the user journey — send, wait, stream, handoff, complete, scroll, hover/focus, expand/collapse, extras appear — and make those excellent. Give secondary elements less motion than the primary one. One thing should never compete with the text the user is reading.

4. **Follow the physics of the interface.**
   Things that enter from the composer move from the composer's position. Content that grows pushes the viewport smoothly rather than snapping. New words fade in at their reading edge; old words stay rock solid. Collapsible panels grow in place instead of flashing. Scroll follow eases toward a moving target and yields immediately to the user's wheel/touch/keyboard.

5. **Speed is a design choice, not the backend's choice.**
   Fast APIs must not produce instant visual teleportation. Cap front-end pacing (typing, stagger, scroll follow, FLIP) even when data arrives all at once. Conversely, never slow the actionable path: the user must be able to keep typing and send again while the previous response's visual playback finishes.

6. **Respect reduced motion and interaction alternatives.**
   Every CSS animation is disabled under `prefers-reduced-motion: reduce`; JavaScript playback (typewriter, count-up, FLIP, smooth scroll) must check it and render the final state immediately. Hover-only actions also reveal on keyboard `focus-within`; collapsed interactive regions are `inert`/`aria-hidden`.

7. **If it only looks good in isolation, it's slop.**
   Reject effects that hide latency, fake progress, fight scrolling, remount content, add constant noise, or call attention to themselves. A screenshot should look almost unchanged; a recording should feel smooth and intentional.

## Slop tells to reject

- Purple/blue gradients, giant glows, glassmorphism, floating blobs, emoji labels, confetti, cursor gimmicks, noisy parallax.
- Everything animating on initial page load at once; full-page fades; long dramatic transitions; bouncing/elastic everything.
- `transition-all`; animating width/height/box-shadow on large trees; dozens of simultaneous `ResizeObserver`-driven animations.
- Fake AI typing that delays useful content for many seconds, or animates historical messages over and over.
- An effect that remounts or re-fades the whole response whenever new content arrives.
- Motion that blocks keystrokes, scroll hijacking, or auto-scroll that fights the user.
- Hidden hover-only controls that remain clickable/tabbable while invisible.

## Motion budget (starting points)

| Beat | Duration | Easing / notes |
| --- | --- | --- |
| Button/icon press | 120–160ms | `active:scale-90..95`, color/transform only |
| Hover reveal / fade | 150–220ms | opacity/transform; `group-hover` + `focus-within` |
| Message / bubble enter | 240–340ms | fade + 6–14px translate + 0.94–1 scale, `cubic-bezier(0.22, 1, 0.36, 1)` |
| Word/letter fade | 180–220ms | fade only (opacity), anchored per new word span |
| Collapse / expand | 200–240ms | `grid-template-rows: 0fr → 1fr` + overflow hidden |
| Typing cap | adaptive 80–260 chars/sec | target ~4–6s for long answers; never instant, never endless |
| Scroll follow | rAF exponential, ~0.18/frame | min step ~0.6px; cancel on wheel/touch/pointer/keydown |
| FLIP / shared element | 300–360ms | capture source rect, WAAPI transform+opacity, skip reduced motion |
| Card/stat stagger | 35–60ms/item | cap stagger to ~8–10 items |
| Count-up | 500–700ms | ease-out cubic, final value exact |
| Ambient drift | 12–20s | very low opacity, alternate; optional and subtle |

Stick to transform, opacity and filter for continuous motion. Only animate layout properties intentionally (textarea height, grid rows) on small subtrees.

## Workflow

### 1. Read the project first

Read the project `AGENTS.md`, vault profile, frontend/design docs, existing CSS/motion utilities, tokens, shared components, and the target page itself. Note the existing design language; do not import a foreign theme.

### 2. Map states and missing motion

List the page's real transitions before editing:

- initial paint / cached paint / skeleton → content
- empty state and suggestion entry
- primary action (send, save, create) and optimistic entry
- loading / thinking state
- progressive streaming / typing / processing
- completion and persisted-data handoff
- error and retry
- scroll growth, overflow, prepend history, jump controls
- hover/focus actions and menus
- expand/collapse rows and toggles
- secondary extras: charts, cards, stats, lists, tables, forms
- long-running/background task feedback

Mark which are instant, missing, janky, blocked or visually misleading.

### 3. Select the smallest high-impact set

Prefer this order:

1. **Feedback that proves the interface responds**: send/bubble entry, button press, copy check pop, repeat spin, loading/thinking indicator.
2. **Continuity**: smooth scroll follow, scroll fade masks/header lift, jump-to-latest pill, FLIP send, collapse/expand, scroll anchoring.
3. **State clarity**: hover-only metadata with focus support, status pop/loading states, source/suggestion stagger.
4. **Data visuals**: chart draw/grow, stat count-up, card/list/table stagger, file/option hover lift.
5. **Ambient polish** only if everything above is already excellent.

### 4. Implement with the existing stack

Use existing CSS utilities/keyframes, React state/hooks, `requestAnimationFrame` and the Web Animations API. Add a dependency only when truly necessary. Put reusable keyframes/utilities in the app's global stylesheet and gate all of them behind `prefers-reduced-motion: reduce`.

## Implementation pitfalls (learned the hard way)

### React / streaming

- **Do not keep high-frequency input state in a large parent.** A composer draft living in the page root re-renders the entire message thread on every keystroke. Isolate draft state in a leaf `Composer` component; pass edit operations through an imperative ref. Measure typing latency.
- **Keep renderer component identities stable.** Building a Markdown component map or component functions inside render remounts every paragraph/word on each streamed update, restarting the fade on the *whole* response. Memoize the renderer map once and read changing callbacks/flags through refs.
- **Separate network streaming from visual playback.** Accumulate the network result, cap front-end reveal speed, and finish the visual typing before swapping to the persisted message. The composer should unlock when the network is done, not when the animation drains.
- **Prevent optimistic/persisted flashes.** Track the baseline newest message ID and send start time. Hide persisted copies while optimistic rows are shown, then swap once both the refetch and visual playback are ready; never render both at once or cut the animation short.
- **Stable keys preserve animation.** Incremental word spans need stable keys/positions so existing DOM nodes are reused; only newly mounted spans run the fade.
- **Typing reveal**: reveal a prefix at an adaptive capped speed, reveal on frame without re-rendering on every character if possible, adjust if the final target text corrects earlier content (common prefix), and wait one word-fade duration before handoff.

### Scrolling

- Replace `scrollTop = scrollHeight` with an exponential rAF `scrollToBottom` that recomputes the moving target each frame. Instant jump only on initial load/conversation switch.
- Cancel smooth-follow on `wheel`, `touchstart`, `pointerdown` and `keydown` so the user can always take over.
- When prepending older history, use a scroll anchor element/offset rather than raw height deltas; async images/fonts reflow afterwards. Observe content resize briefly and correct the anchor.
- Add top/bottom fade masks, a header shadow/blur when content scrolls under it, and a slide-in "jump to latest" pill when scrolled away.

### Hover, collapse and controls

- Footer actions appear with `opacity-0 group-hover/msg:opacity-100 focus-within:opacity-100`; keep layout reserved and keyboard reachable.
- Collapsible rows: keep mounted inside `grid transition-[grid-template-rows,opacity]` with `grid-rows-[1fr]/[0fr]`, inner `overflow-hidden`, `inert` and `aria-hidden` when closed. Cancel parent `space-y` margin on the collapsed row so no ghost gap remains.
- FLIP send: capture the composer input rect before state change, measure the new bubble after commit (retry rAF briefly), disable its CSS fallback animation, and animate with WAAPI transform/opacity from the source rect; skip under reduced motion.

### Data visuals

- Charts: bars `scaleY(0→1)` from bottom with per-bar delay; lines use `pathLength={1}` + `stroke-dasharray/offset`; areas fade after the line; dots pop; pie scales/rotates in; legends stagger.
- Stats: count up only numeric values with easing; render exact final value under reduced motion; never animate non-numeric text.
- Cards/lists/table rows: small translate+fade stagger capped to ~10 items.

## Verify, don't assume

Run the project's real checks (typecheck, lint, build). Then verify motion in a real browser, preferably with Playwright:

- Inspect computed `animationName` / `getAnimations()` for intended elements.
- For word/typing effects: confirm the first word's DOM node stays mounted and has a stable animation start time while later words get later start times (proves only new words animate).
- For smooth scroll: sample `scrollTop` over frames; confirm many intermediate steps, reasonable max step, final settle at bottom, and user-wheel cancellation.
- For optimistic handoff: record message/card counts during send and assert no duplicate spike or vanishing response.
- For hover actions: assert footer opacity `0` before hover and `1` after hover/focus.
- Check the browser console for warnings/errors (especially React key/remount warnings).
- Emulate `prefers-reduced-motion: reduce` and confirm immediate final states.
- Use route interception/static fixture responses when testing streaming UI so real user data is not mutated.

Report what changed, why each effect fits, timings/easing, reduced-motion behavior, and the verification evidence.
