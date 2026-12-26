---
name: Feature Video
description: Capture a short demonstration video (MP4) of a requested feature. When invoked, find or implement the feature, run it with safe local test data, record the interaction with the best available method (Playwright for web/UI, screen capture for native apps, terminal replay for CLI), verify the video with ffprobe and a poster frame, and return the absolute video path embeddable in T3 Code. Use when the user asks to record, capture, demo, or show a video of a feature, or to implement a feature and record it.
---

# Feature Video

Produce a real, verified video of the requested feature. If the feature does not exist yet and the user asked to implement it (or to "capture/implement" it), implement it first, then record it.

## Workflow

1. **Define the feature and mode**
   - Identify the exact feature/behaviour to show and what "done" looks like in the video (visible result, not just clicking around).
   - Determine mode:
     - **Record existing feature** — locate where/how it runs.
     - **Implement then record** — if the feature is missing/incomplete and the request implies building it, implement it following project rules first. If it is unclear whether to implement or only record, ask one concise question; otherwise proceed.
   - Read project run instructions first: `README.md`, `AGENTS.md`, project profile (`Docs/projects/<Project>.md` or folder), relevant scripts/entrypoints. For vault panels also read `Panels/README.md`; its server runs at `http://127.0.0.1:8787/`.

2. **Choose the capture method**
   - **Web UI / HTML panel / docs site / web app (preferred):** Playwright scripted browser recording using `scripts/capture-web.mjs` (see `references/recipes.md`).
   - **Native desktop app:** screen/window recording with `ffmpeg` (`x11grab` on X11) / `wf-recorder` (Wayland) / OBS if available; detect session type before choosing. Never claim Wayland capture works without a working recorder.
   - **CLI / TUI / headless:** record real output; use `asciinema` (+ `agg`) if available, or render the actual captured command output into a temporary terminal-style HTML demo and record it with `capture-web.mjs`. Never fake command results.
   - **Mobile/other:** use the platform's real recorder (e.g. `adb shell screenrecord`) only if available.
   - If no capture path can actually work on this machine, report the blocker and the best alternative; do not fabricate a video or claim one was made.

3. **Prepare a safe, repeatable demo**
   - Use local/test data and isolated temporary state; do not mutate real user data or run destructive commands for the demo.
   - Keep secrets/tokens/credentials/personal info out of frame and out of temp files; close unrelated apps if screen recording.
   - Start the app/server with project-native commands; wait for readiness (health endpoint/port); stop anything you started when done.
   - Plan the shortest scenario that clearly shows the feature (typically 5–20 seconds), with short pauses after key actions so results are readable.

4. **Record**
   - **Web:** create a scenario JSON (actions: `click`, `fill`, `type`, `press`, `hover`, `select`, `wait`, `waitFor`, `assertText`, `scroll`, `goto`, `drag`, `check`/`uncheck`, `mouseMove`/`mouseClick`), then run:
     ```sh
     node <vault>/Skills/vault/feature-video/scripts/capture-web.mjs \
       --url <http://127.0.0.1:PORT/...> --out <absolute-output.mp4> \
       --scenario <scenario.json> --width 1280 --height 720
     ```
     Prerequisites and helpers are in `references/recipes.md` (Playwright resolution, temporary install if needed, install approval rules).
   - **Screen:** use the session-appropriate recorder recipe in `references/recipes.md`; ensure the target window is visible/focused and record for the planned duration.
   - **CLI:** show the command and real output; render only actual captured output if using a terminal replay.

5. **Verify before claiming success**
   - Confirm the output file exists and is non-empty.
   - Run `ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of default=nw=1 <out>` and confirm a real video stream + positive duration.
   - Extract a poster/key frame (`ffmpeg -y -ss <seconds> -i <out> -frames:v 1 <poster.png>`) and view it with the Read tool if available: verify the feature and result are actually visible, no error banner/login/secrets, and it is not blank/black.
   - Re-run the scenario if anything is wrong or if interactions did not visibly change the UI.
   - Stop any servers/recorders you started; leave no stray background processes.

6. **Deliver**
   - Default output path: `/tmp/opencode/feature-videos/<project>-<feature-slug>-<YYYYMMDD-HHMMSS>.mp4` (or the user/project path if given; do not commit generated videos unless asked).
   - Preferred format: MP4 H.264 + `yuv420p` + `+faststart`; WebM fallback only if ffmpeg is unavailable.
   - Report the absolute path, what was recorded, whether the feature was newly implemented (with files/tests), verification results (duration/resolution/frame checked), and any limitations. Include the absolute path/embedded media in the final response so T3 Code can display it, e.g. `![feature demo](/abs/path/demo.mp4)`.

## Rules

- Capture **real** feature behavior only; never synthesize a result the app did not produce.
- No secrets/tokens/credentials/personal data in the video, logs, or scenario files; sanitize fixtures.
- Do not commit, push, publish, or upload the video unless explicitly asked.
- Do not modify project dependencies or install Playwright/tools without checking project rules; prefer existing tooling or a temporary tool dir, and ask before network installs if required. Never store install files in the project manifest.
- Do not run destructive commands solely to make a video; use an isolated copy/fixture when needed.
- Always verify with `ffprobe` and inspect a key frame; if capture fails, report the actual error instead of guessing.
- T3 Code renders local media from absolute paths — always report the full path.
