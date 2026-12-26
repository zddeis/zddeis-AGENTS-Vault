#!/usr/bin/env node
// Record a scripted browser feature demo to MP4/WebM with Playwright + ffmpeg.
// See Skills/vault/feature-video/references/recipes.md for usage.
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const USAGE = `usage: node capture-web.mjs --url <url> --out <file.mp4|file.webm>
  [--scenario <file.json>] [--width 1280] [--height 720] [--wait 800]
  [--duration 3000] [--final-wait 700] [--color-scheme dark|light|no-preference]
  [--no-cursor] [--headed] [--keep-webm]`;

function parseArgs(argv) {
  const opts = {
    width: 1280,
    height: 720,
    wait: 800,
    duration: 3000,
    finalWait: 700,
    colorScheme: "no-preference",
    cursor: true,
    headed: false,
    keepWebm: false,
  };
  const valueFlags = {
    "--url": "url",
    "--out": "out",
    "--scenario": "scenario",
    "--width": "width",
    "--height": "height",
    "--wait": "wait",
    "--duration": "duration",
    "--final-wait": "finalWait",
    "--color-scheme": "colorScheme",
  };
  for (let i = 0; i < argv.length; i++) {
    let arg = argv[i];
    let inline;
    if (arg.startsWith("--") && arg.includes("=")) {
      const idx = arg.indexOf("=");
      inline = arg.slice(idx + 1);
      arg = arg.slice(0, idx);
    }
    if (arg === "--help" || arg === "-h") {
      console.log(USAGE);
      process.exit(0);
    }
    if (arg === "--no-cursor") { opts.cursor = false; continue; }
    if (arg === "--headed") { opts.headed = true; continue; }
    if (arg === "--keep-webm") { opts.keepWebm = true; continue; }
    if (arg in valueFlags) {
      const key = valueFlags[arg];
      const val = inline ?? argv[++i];
      if (val === undefined) throw new Error(`${arg} requires a value`);
      opts[key] = val;
      continue;
    }
    throw new Error(`unknown argument: ${arg}`);
  }
  if (!opts.url) throw new Error("--url is required");
  if (!opts.out) throw new Error("--out is required");
  opts.width = Number(opts.width);
  opts.height = Number(opts.height);
  opts.wait = Number(opts.wait);
  opts.duration = Number(opts.duration);
  opts.finalWait = Number(opts.finalWait);
  if (![opts.width, opts.height, opts.wait, opts.duration, opts.finalWait].every((n) => Number.isFinite(n) && n >= 0)) {
    throw new Error("numeric options must be finite non-negative numbers");
  }
  if (opts.width < 16 || opts.height < 16) throw new Error("width/height too small");
  if (!["dark", "light", "no-preference"].includes(opts.colorScheme)) {
    throw new Error("--color-scheme must be dark, light, or no-preference");
  }
  return opts;
}

function loadPlaywright() {
  const bases = [];
  if (process.env.PLAYWRIGHT_DIR) bases.push(resolve(process.env.PLAYWRIGHT_DIR));
  bases.push(process.cwd());
  bases.push("/tmp/opencode/feature-video-tools");
  for (const entry of (process.env.NODE_PATH || "").split(":")) {
    if (entry) bases.push(entry);
  }
  try {
    const globalRoot = execFileSync("npm", ["root", "-g"], { encoding: "utf8", timeout: 5000 }).trim();
    if (globalRoot) bases.push(globalRoot);
  } catch {}
  for (const base of [...new Set(bases)]) {
    for (const name of ["playwright", "playwright-core"]) {
      try {
        return createRequire(join(base, "package.json"))(name);
      } catch {}
    }
  }
  throw new Error(
    "Playwright is not installed. Use project playwright/playwright-core or install outside the project:\n" +
    "  mkdir -p /tmp/opencode/feature-video-tools\n" +
    "  npm install --prefix /tmp/opencode/feature-video-tools playwright\n" +
    "  /tmp/opencode/feature-video-tools/node_modules/.bin/playwright install chromium"
  );
}

function findChrome() {
  const candidates = [
    process.env.CHROME_PATH,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].filter(Boolean);
  return candidates.find((p) => existsSync(p));
}

function cursorInit() {
  const styleId = "__fv_cursor_style__";
  let dot = null;
  function mount() {
    if (dot || !document.documentElement) return;
    if (!document.getElementById(styleId)) {
      const style = document.createElement("style");
      style.id = styleId;
      style.textContent = `
        #__fv_cursor__{position:fixed;left:50%;top:50%;width:18px;height:18px;margin:-9px 0 0 -9px;
          border:2px solid #fff;border-radius:50%;background:rgba(255,255,255,.16);
          box-shadow:0 0 0 1px rgba(0,0,0,.6),0 2px 8px rgba(0,0,0,.35);
          pointer-events:none;z-index:2147483647;transition:transform .06s ease-out}
        .__fv_ripple__{position:fixed;width:12px;height:12px;margin:-6px 0 0 -6px;border-radius:50%;
          border:2px solid rgba(255,255,255,.9);background:rgba(255,255,255,.2);
          pointer-events:none;z-index:2147483646;animation:__fv_ripple__ .35s ease-out forwards}
        @keyframes __fv_ripple__{to{transform:scale(3);opacity:0}}
      `;
      (document.head || document.documentElement).appendChild(style);
    }
    dot = document.createElement("div");
    dot.id = "__fv_cursor__";
    (document.body || document.documentElement).appendChild(dot);
  }
  document.addEventListener("mousemove", (event) => {
    mount();
    if (!dot) return;
    dot.style.left = event.clientX + "px";
    dot.style.top = event.clientY + "px";
  }, true);
  document.addEventListener("mousedown", (event) => {
    mount();
    const ripple = document.createElement("div");
    ripple.className = "__fv_ripple__";
    ripple.style.left = event.clientX + "px";
    ripple.style.top = event.clientY + "px";
    (document.body || document.documentElement).appendChild(ripple);
    setTimeout(() => ripple.remove(), 400);
  }, true);
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount, { once: true });
  } else {
    mount();
  }
}

function normalizeTarget(value) {
  if (typeof value === "string") return value;
  if (value && typeof value === "object" && typeof value.selector === "string") return value.selector;
  throw new Error("expected a selector string or {selector}");
}

async function runStep(page, rawStep, index) {
  const step = typeof rawStep === "string" ? { click: rawStep } : rawStep;
  if (!step || typeof step !== "object" || Array.isArray(step)) {
    throw new Error(`step ${index + 1}: must be an object or selector string`);
  }
  if ("wait" in step || "sleep" in step) {
    await page.waitForTimeout(Number(step.wait ?? step.sleep) || 0);
    return;
  }
  if ("goto" in step) {
    await page.goto(String(step.goto), { waitUntil: step.waitUntil || "domcontentloaded", timeout: step.timeout || 30000 });
    return;
  }
  if ("waitFor" in step) {
    const cfg = typeof step.waitFor === "string" ? { selector: step.waitFor } : step.waitFor;
    const locator = page.locator(normalizeTarget(cfg)).first();
    await locator.waitFor({ state: cfg.state || "visible", timeout: cfg.timeout || 15000 });
    return;
  }
  if ("click" in step) {
    const cfg = typeof step.click === "string" ? { selector: step.click } : step.click;
    const locator = page.locator(normalizeTarget(cfg)).first();
    await locator.click({
      button: cfg.button || "left",
      clickCount: cfg.clickCount || 1,
      timeout: cfg.timeout || 15000,
      force: cfg.force === true,
    });
    return;
  }
  if ("fill" in step) {
    const cfg = step.fill;
    const locator = page.locator(normalizeTarget(cfg)).first();
    await locator.fill(String(cfg.value ?? cfg.text ?? ""), { timeout: cfg.timeout || 15000 });
    return;
  }
  if ("type" in step) {
    const cfg = step.type;
    if (cfg.selector) {
      await page.locator(cfg.selector).first().click({ timeout: cfg.timeout || 15000 });
    }
    await page.keyboard.type(String(cfg.text ?? ""), { delay: Number(cfg.delay ?? 25) });
    return;
  }
  if ("press" in step || "key" in step) {
    const key = step.press ?? step.key;
    if (typeof key !== "string" || !key) throw new Error(`step ${index + 1}: press/key needs a string`);
    await page.keyboard.press(key);
    return;
  }
  if ("hover" in step) {
    await page.locator(normalizeTarget(step.hover)).first().hover({ timeout: step.timeout || 15000 });
    return;
  }
  if ("select" in step) {
    const cfg = step.select;
    const locator = page.locator(normalizeTarget(cfg)).first();
    await locator.selectOption(cfg.value, { timeout: cfg.timeout || 15000 });
    return;
  }
  if ("check" in step || "uncheck" in step) {
    const checking = "check" in step;
    const cfg = checking ? step.check : step.uncheck;
    const locator = page.locator(normalizeTarget(cfg)).first();
    if (checking) await locator.check({ timeout: 15000 });
    else await locator.uncheck({ timeout: 15000 });
    return;
  }
  if ("scroll" in step) {
    const cfg = typeof step.scroll === "number" ? { y: step.scroll } : step.scroll;
    if (cfg.selector) {
      await page.locator(cfg.selector).first().scrollIntoViewIfNeeded({ timeout: cfg.timeout || 15000 });
    } else {
      await page.evaluate(({ x, y }) => window.scrollBy(x, y), {
        x: Number(cfg.x || 0),
        y: Number(cfg.y || 0),
      });
    }
    return;
  }
  if ("drag" in step) {
    const cfg = step.drag;
    await page.locator(normalizeTarget(cfg.from)).first().dragTo(
      page.locator(normalizeTarget(cfg.to)).first(),
      { timeout: cfg.timeout || 15000 }
    );
    return;
  }
  if ("mouseMove" in step) {
    await page.mouse.move(Number(step.mouseMove.x), Number(step.mouseMove.y), { steps: Number(step.mouseMove.steps || 1) });
    return;
  }
  if ("mouseClick" in step) {
    const cfg = step.mouseClick;
    await page.mouse.click(Number(cfg.x), Number(cfg.y), { button: cfg.button || "left" });
    return;
  }
  if ("assertText" in step) {
    const cfg = step.assertText;
    const locator = page.locator(normalizeTarget(cfg)).first();
    await locator.waitFor({ state: "visible", timeout: cfg.timeout || 15000 });
    const actual = await locator.innerText();
    const expected = String(cfg.text ?? "");
    if (!actual.includes(expected)) {
      throw new Error(`assertText failed: expected substring ${JSON.stringify(expected)} in ${JSON.stringify(actual.slice(0, 300))}`);
    }
    return;
  }
  throw new Error(`step ${index + 1}: unknown step keys: ${Object.keys(step).join(", ")}`);
}

function convertOutput(webmPath, outPath) {
  mkdirSync(dirname(outPath), { recursive: true });
  if (/\.webm$/i.test(outPath)) {
    copyFileSync(webmPath, outPath);
    return { out: outPath, format: "webm" };
  }
  try {
    execFileSync("ffmpeg", [
      "-y", "-loglevel", "error", "-i", webmPath,
      "-c:v", "libx264", "-preset", "medium", "-crf", "23",
      "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
      outPath,
    ], { stdio: ["ignore", "ignore", "pipe"] });
    return { out: outPath, format: "mp4" };
  } catch (err) {
    if (err && err.code === "ENOENT") {
      const fallback = outPath.replace(/\.mp4$/i, "") + ".webm";
      copyFileSync(webmPath, fallback);
      console.error(`ffmpeg not found; saved WebM instead: ${fallback}`);
      return { out: fallback, format: "webm" };
    }
    const detail = err && err.stderr ? err.stderr.toString() : String(err);
    throw new Error("ffmpeg conversion failed: " + detail.slice(0, 1000));
  }
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  let scenario = null;
  if (opts.scenario) {
    scenario = JSON.parse(readFileSync(resolve(opts.scenario), "utf8"));
  }
  let targetUrl;
  const rawUrl = String(opts.url);
  if (existsSync(rawUrl) && statSync(rawUrl).isFile()) {
    targetUrl = pathToFileURL(resolve(rawUrl)).href;
  } else if (/^(https?|file):\/\//i.test(rawUrl)) {
    targetUrl = rawUrl;
  } else {
    throw new Error(`--url must be an http(s):// or file:// URL, or an existing file path: ${rawUrl}`);
  }
  const width = Math.max(16, Math.floor(opts.width / 2) * 2);
  const height = Math.max(16, Math.floor(opts.height / 2) * 2);
  const outPath = resolve(String(opts.out));
  const { chromium } = loadPlaywright();
  const chrome = findChrome();
  const browser = await chromium.launch({
    headless: !opts.headed,
    ...(chrome ? { executablePath: chrome } : {}),
  });
  const tempDir = mkdtempSync(join(tmpdir(), "feature-video-"));
  let context;
  let webmPath = null;
  let mainError = null;
  try {
    context = await browser.newContext({
      viewport: { width, height },
      recordVideo: { dir: tempDir, size: { width, height } },
      colorScheme: opts.colorScheme,
    });
    const page = await context.newPage();
    if (opts.cursor) await page.addInitScript(cursorInit);
    try {
      await page.goto(targetUrl, { waitUntil: "domcontentloaded", timeout: 30000 });
      await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
      await page.waitForTimeout(opts.wait);
      const steps = scenario ? (scenario.steps || []) : [];
      if (!scenario) {
        await page.waitForTimeout(opts.duration);
      } else {
        if (!Array.isArray(steps)) throw new Error("scenario.steps must be an array");
        for (let i = 0; i < steps.length; i++) await runStep(page, steps[i], i);
      }
      await page.waitForTimeout(opts.finalWait);
    } catch (err) {
      mainError = err;
    }
    const video = page.video();
    await context.close();
    context = null;
    if (video) {
      try {
        webmPath = await video.path();
      } catch {}
    }
  } finally {
    if (context) await context.close().catch(() => {});
    await browser.close().catch(() => {});
  }
  if (mainError) {
    throw new Error(`scenario failed: ${mainError.message}${webmPath ? ` (raw video: ${webmPath})` : ""}`);
  }
  if (!webmPath || !existsSync(webmPath) || statSync(webmPath).size === 0) {
    throw new Error("Playwright did not produce a video file");
  }
  const result = convertOutput(webmPath, outPath);
  const bytes = statSync(result.out).size;
  if (opts.keepWebm && result.format !== "webm") {
    const kept = outPath.replace(/\.[^.]+$/, "") + ".raw.webm";
    copyFileSync(webmPath, kept);
    result.raw = kept;
  }
  rmSync(tempDir, { recursive: true, force: true });
  console.log(JSON.stringify({
    ok: true,
    out: result.out,
    format: result.format,
    width,
    height,
    bytes,
    ...(result.raw ? { raw: result.raw } : {}),
  }));
}

main().catch((err) => {
  console.error("error: " + (err && err.message ? err.message : String(err)));
  process.exit(1);
});
