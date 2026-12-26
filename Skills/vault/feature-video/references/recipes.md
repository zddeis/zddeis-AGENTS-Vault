# Feature video capture recipes

## Web / HTML UI — `capture-web.mjs`

Script: `Skills/vault/feature-video/scripts/capture-web.mjs` (Node ESM, uses Playwright + ffmpeg).

### Prerequisites

- `node` and `ffmpeg`/`ffprobe` (ffmpeg optional only if WebM output is acceptable).
- Playwright (`playwright` or `playwright-core`) available from the project, `PLAYWRIGHT_DIR`, `/tmp/opencode/feature-video-tools`, `NODE_PATH`, or npm global root, with Chromium installed.
- If missing and the user/project rules allow installing, install outside the project so no manifest changes occur:
  ```sh
  mkdir -p /tmp/opencode/feature-video-tools
  npm install --prefix /tmp/opencode/feature-video-tools playwright
  /tmp/opencode/feature-video-tools/node_modules/.bin/playwright install chromium
  ```
  Or set `PLAYWRIGHT_DIR=/path/with/node_modules`; optional `CHROME_PATH=/usr/bin/chromium` to use a system browser.

### Usage

```sh
node /home/zddeis/projects/zddeis-AGENTS-Vault/Skills/vault/feature-video/scripts/capture-web.mjs \
  --url http://127.0.0.1:8787/Test/ops/ \
  --out /tmp/opencode/feature-videos/demo.mp4 \
  --scenario /tmp/opencode/scenario.json \
  --width 1280 --height 720
```

Options:
- `--url <http(s):// | file:// | path>` initial page (required).
- `--out <path.mp4|path.webm>` output (required; parent dirs created).
- `--scenario <file.json>` ordered steps; without it records for `--duration`.
- `--width`, `--height` viewport (default `1280x720`; rounded down to even for MP4).
- `--wait <ms>` initial settle after load (default `800`).
- `--duration <ms>` wait-only recording duration (default `3000`).
- `--final-wait <ms>` settle after last step (default `700`).
- `--color-scheme <dark|light|no-preference>` (default `no-preference`).
- `--no-cursor` disables the injected cursor dot/click ripple.
- `--headed` show the browser window (default headless).
- `--keep-webm` preserve raw WebM beside output for debugging.

### Scenario JSON

```json
{
  "steps": [
    { "wait": 600 },
    { "waitFor": "text=Test Panel" },
    { "fill": { "selector": "#message", "value": "hello video" } },
    { "click": "text=Echo inputs" },
    { "waitFor": { "selector": ".action-status", "state": "visible", "timeout": 10000 } },
    { "assertText": { "selector": ".action-status", "text": "success" } },
    { "wait": 1200 }
  ]
}
```

Supported steps:
- `{"wait": 500}` / `{"sleep": 500}`
- `{"goto": "http://..."}` (optional `waitUntil`)
- `{"waitFor": "selector"}` or `{"waitFor": {"selector": "...", "state": "visible|hidden|attached", "timeout": 10000}}`
- `{"click": "selector"}` or `{"click": {"selector": "...", "button": "left", "clickCount": 1, "timeout": 10000}}`
- `{"fill": {"selector": "...", "value": "text"}}`
- `{"type": {"selector": "...", "text": "text", "delay": 35}}` (types like a user; `selector` optional)
- `{"press": "Enter"}` (keyboard key/combo)
- `{"hover": "selector"}`
- `{"select": {"selector": "select", "value": "option-value"}}` (`value` may be array)
- `{"check": "selector"}`, `{"uncheck": "selector"}`
- `{"scroll": 400}` or `{"scroll": {"x": 0, "y": 400}}` or `{"scroll": {"selector": "..."}}`
- `{"drag": {"from": "selectorA", "to": "selectorB"}}`
- `{"mouseMove": {"x": 100, "y": 100}}`, `{"mouseClick": {"x": 100, "y": 100}}`
- `{"assertText": {"selector": "...", "text": "expected substring"}}` (waits visible then checks; throws on mismatch)

Selectors are Playwright selectors (`text=...`, `#id`, `.class`, `role=button[name="Run"]`, ...); first match is used. The injected cursor overlay is visual only and never receives pointer events.

Output: prints one JSON line `{ok, out, format, width, height, bytes}`; exits non-zero on failure.

### Typical flow for a web project

1. Start the project dev/preview server (project-native command); wait until it responds.
2. Write a small scenario showing only the requested feature; reset test data first.
3. Run `capture-web.mjs`; stop the server.
4. Verify and extract a poster frame:
   ```sh
   ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of default=nw=1 /tmp/opencode/feature-videos/demo.mp4
   ffmpeg -y -ss 1 -i /tmp/opencode/feature-videos/demo.mp4 -frames:v 1 /tmp/opencode/feature-videos/demo-poster.png
   ```
   View the poster with the Read tool to confirm the feature/result is visible and no secrets/error dialogs appear.

## Native desktop apps — screen recording

Inspect session/tools first:

```sh
echo "XDG_SESSION_TYPE=${XDG_SESSION_TYPE:-} DISPLAY=${DISPLAY:-} WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-}"
command -v ffmpeg wf-recorder obs xdotool xwininfo
```

- **X11 (`DISPLAY` set, XDG_SESSION_TYPE=x11):** record the screen for N seconds with ffmpeg:
  ```sh
  SIZE=$(xdpyinfo | awk '/dimensions:/{print $2}')
  ffmpeg -y -f x11grab -framerate 30 -video_size "$SIZE" -i "$DISPLAY" -t 12 \
    -c:v libx264 -preset ultrafast -crf 23 -pix_fmt yuv420p -movflags +faststart \
    /tmp/opencode/feature-videos/desktop-demo.mp4
  ```
  You can focus a window during recording via `xdotool` if the app is already open (do not automate destructive actions). To avoid capturing unrelated content, close/move private windows first or crop with `-video_size WxH` + `-i "$DISPLAY+X,Y"`.
- **Wayland (`WAYLAND_DISPLAY` set):** `ffmpeg x11grab` does not reliably capture native Wayland surfaces. Use `wf-recorder` if installed:
  ```sh
  wf-recorder -f /tmp/opencode/feature-videos/desktop-demo.mp4 --codec libx264 --pixel-format yuv420p
  # stop with SIGINT after the feature is shown
  pkill -INT wf-recorder
  ```
  If `wf-recorder` is absent, OBS/portal requires interactive setup; report that native Wayland screen capture is unavailable and offer a browser/HTML capture of the feature or an X11 session instead. Never claim a Wayland capture succeeded without checking the output.
- Verify with the same `ffprobe` + poster-frame procedure.

## CLI / TUI / headless features

- Prefer recording the **real** command/output. If `asciinema` and `agg` are installed:
  ```sh
  asciinema rec /tmp/opencode/feature-videos/cli.cast -c '<real command>'
  agg /tmp/opencode/feature-videos/cli.cast /tmp/opencode/feature-videos/cli-demo.mp4
  ```
- Otherwise capture the actual terminal text/output to a temp log, build a clean terminal-style HTML page showing the command typed and the real output (no invented lines), and record it with `capture-web.mjs --url file:///tmp/opencode/cli-demo.html --duration 4000`. Mark it as a terminal replay of actual output, not a live desktop capture.
- Do not fake successful output or skip tests to make a demo look good.

## If the feature must be implemented first

1. Read project `AGENTS.md`, README/profile, and relevant code/tests.
2. Implement the feature following project conventions and verify with its real checks/tests.
3. Start the app with a safe fixture/state, record the feature, then report both the code changes and the video.
4. Do not commit/push unless explicitly asked.
