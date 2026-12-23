#!/usr/bin/env python3
"""Serve vault Panels over HTTP with no-cache headers, SSE auto-refresh, and a
management dashboard.

Usage (from vault root):
    python3 scripts/panels_server.py [--host 127.0.0.1] [--port 8787]

Serves the Panels/ directory at http://<host>:<port>/<Project>/<panel>/.
The root page ("/") is a management dashboard listing panels:
  - Open each panel in a new tab
  - Close a panel's serving (persisted in Panels/.server_state.json; files stay)
  - Re-serve closed panels

Every HTML response gets a small injected script that listens to
/__panels_events; when a file inside the current panel folder changes,
the browser reloads the page automatically (no manual refresh).
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import queue
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

VAULT = Path(__file__).resolve().parent.parent
PANELS_DIR = (VAULT / "Panels").resolve()
STATE_FILE = PANELS_DIR / ".server_state.json"
WATCH_INTERVAL = 0.25

_subscribers: set[queue.Queue] = set()
_sub_lock = threading.Lock()
_state_lock = threading.Lock()
_closed: set[str] = set()
_snapshot: dict[str, tuple[int, int]] = {}


def _scan_panels() -> dict[str, tuple[int, int]]:
    snap: dict[str, tuple[int, int]] = {}
    if not PANELS_DIR.is_dir():
        return snap
    for path in PANELS_DIR.rglob("*"):
        try:
            rel = path.relative_to(PANELS_DIR)
        except ValueError:
            continue
        if any(part.startswith(".") for part in rel.parts):
            continue
        if not path.is_file():
            continue
        try:
            st = path.stat()
            snap[rel.as_posix()] = (st.st_mtime_ns, st.st_size)
        except OSError:
            pass
    return snap


def _broadcast(changed: list[str]) -> None:
    payload = json.dumps({"changed": changed})
    with _sub_lock:
        targets = list(_subscribers)
    for q in targets:
        try:
            q.put_nowait(payload)
        except Exception:
            pass


def _watch_files() -> None:
    global _snapshot
    _snapshot = _scan_panels()
    while True:
        time.sleep(WATCH_INTERVAL)
        new = _scan_panels()
        if new == _snapshot:
            continue
        changed = sorted(
            p for p in (set(new) | set(_snapshot))
            if new.get(p) != _snapshot.get(p)
        )
        _snapshot = new
        _broadcast(changed)


def _load_state() -> None:
    global _closed
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        _closed = {str(x).strip("/") for x in data.get("closed", [])}
    except Exception:
        _closed = set()


def _save_state() -> None:
    try:
        tmp = STATE_FILE.with_suffix(".tmp")
        tmp.write_text(
            json.dumps({"closed": sorted(_closed)}, indent=2) + "\n",
            encoding="utf-8",
        )
        tmp.replace(STATE_FILE)
    except OSError:
        pass


def _list_panels() -> list[dict[str, object]]:
    items: list[dict[str, object]] = []
    if not PANELS_DIR.is_dir():
        return items
    for project_dir in sorted(PANELS_DIR.iterdir()):
        if not project_dir.is_dir() or project_dir.name.startswith((".", "_")):
            continue
        for panel_dir in sorted(project_dir.iterdir()):
            if not panel_dir.is_dir() or panel_dir.name.startswith((".", "_")):
                continue
            if not (panel_dir / "index.html").is_file():
                continue
            key = f"{project_dir.name}/{panel_dir.name}"
            with _state_lock:
                closed = key in _closed
            items.append({
                "key": key,
                "project": project_dir.name,
                "panel": panel_dir.name,
                "closed": closed,
            })
    return items


RELOAD_SCRIPT = """
<script>
(function () {
  if (!window.EventSource) return;
  var panelPrefix = __PANEL_PREFIX__;
  var es = new EventSource("/__panels_events");
  es.onmessage = function (event) {
    try {
      var data = JSON.parse(event.data);
      var changed = data.changed || [];
      var hit = changed.some(function (p) {
        return ("/" + p).indexOf(panelPrefix) === 0;
      });
      if (hit) location.reload();
    } catch (e) {}
  };
})();
</script>
"""


def _render_dashboard(panels: list[dict[str, object]]) -> str:
    active = [p for p in panels if not p["closed"]]
    closed = [p for p in panels if p["closed"]]

    def esc(value: object) -> str:
        return html_lib.escape(str(value), quote=True)

    icon_open = (
        '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14 3h7v7"/><path d="M10 14 21 3"/><path d="M21 14v7H3V3h7"/></svg>'
    )
    icon_close = (
        '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>'
    )
    icon_serve = (
        '<svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor">'
        '<path d="M5 3l14 9-14 9V3z"/></svg>'
    )

    def row(p: dict[str, object], is_closed: bool) -> str:
        key = str(p["key"])
        href = "/" + "/".join(esc(part) for part in key.split("/")) + "/"
        label = f"{esc(p['project'])} / {esc(p['panel'])}"
        search_key = esc((str(p["project"]) + " " + str(p["panel"]) + " " + key).lower())
        if is_closed:
            action = (
                f'<button class="icon" title="Serve again" aria-label="Serve again" '
                f'onclick="panelAction(\'open\', \'{esc(key)}\')">{icon_serve}</button>'
            )
            state = '<span class="state off">closed</span>'
        else:
            action = (
                f'<a class="icon" title="Open in new tab" aria-label="Open in new tab" '
                f'href="{href}" target="_blank" rel="noopener">{icon_open}</a>'
                f'<button class="icon danger" title="Close serving" aria-label="Close serving" '
                f'onclick="panelAction(\'close\', \'{esc(key)}\')">{icon_close}</button>'
            )
            state = '<span class="state on">served</span>'
        if is_closed:
            title_html = f'<span class="name">{label}</span>'
        else:
            title_html = f'<a class="name" href="{href}" target="_blank" rel="noopener">{label}</a>'
        return f"""
      <li class="item" data-search="{search_key}">
        {title_html}
        {state}
        <span class="actions">{action}</span>
      </li>"""

    active_html = "".join(row(p, False) for p in active)
    closed_html = "".join(row(p, True) for p in closed)
    if not panels:
        body = '<p class="muted">No panels yet. Create Panels/&lt;Project&gt;/&lt;panel&gt;/index.html.</p>'
    else:
        active_list = (
            f'<ul class="list">{active_html}</ul>'
            if active
            else '<p class="muted">No panels currently served.</p>'
        )
        body = f"""
    <h2>Served <span class="count">{len(active)}</span></h2>
    {active_list}"""
        if closed:
            closed_list = f'<ul class="list">{closed_html}</ul>'
            body += f"""
    <h2>Closed <span class="count">{len(closed)}</span></h2>
    {closed_list}"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Panels — Management</title>
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 28px 20px;
    background: #0a0a0a; color: #d4d4d4;
    font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  }}
  main {{ max-width: 760px; margin: 0 auto; }}
  header {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 22px; }}
  h1 {{ margin: 0; font-size: 15px; font-weight: 600; color: #f4f4f4; }}
  .sub {{ color: #737373; font-size: 12px; margin-top: 2px; }}
  input[type="search"] {{
    font: inherit; color: #e5e5e5; background: #111; border: 1px solid #333;
    border-radius: 4px; padding: 5px 8px; width: 200px; outline: none;
  }}
  input[type="search"]:focus {{ border-color: #666; }}
  input[type="search"]::placeholder {{ color: #666; }}
  h2 {{ font-size: 12px; font-weight: 500; color: #737373; margin: 20px 0 6px; }}
  .count {{ color: #525252; }}
  .list {{ list-style: none; margin: 0; padding: 0; border-top: 1px solid #222; }}
  .item {{
    display: flex; align-items: center; gap: 10px;
    padding: 7px 0; border-bottom: 1px solid #222;
  }}
  .name {{ flex: 1; color: #e5e5e5; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  a.name {{ text-decoration: none; }}
  a.name:hover {{ color: #fff; text-decoration: underline; }}
  .state {{ font-size: 11px; color: #737373; }}
  .actions {{ display: flex; gap: 4px; }}
  .icon {{
    display: inline-flex; align-items: center; justify-content: center;
    width: 26px; height: 26px; padding: 0; border: 1px solid #333; border-radius: 4px;
    background: transparent; color: #a3a3a3; cursor: pointer; text-decoration: none;
  }}
  .icon:hover {{ color: #f4f4f4; border-color: #666; }}
  .icon.danger:hover {{ color: #f87171; border-color: #7f1d1d; }}
  .muted {{ color: #737373; margin: 8px 0; }}
</style>
</head>
<body>
<main>
  <header>
    <div>
      <h1>Panels</h1>
      <div class="sub">{len(active)} served · {len(closed)} closed</div>
    </div>
    <input id="search" type="search" placeholder="search panels..." autocomplete="off" aria-label="Search panels">
  </header>
  {body}
</main>
<script>
async function panelAction(action, panel) {{
  try {{
    const res = await fetch("/__panels/action", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ action, panel }})
    }});
    if (!res.ok) throw new Error(await res.text());
    location.reload();
  }} catch (err) {{
    alert("Failed: " + err.message);
  }}
}}
const searchEl = document.getElementById("search");
function filterPanels() {{
  const q = (searchEl.value || "").trim().toLowerCase();
  try {{ sessionStorage.setItem("panelsSearch", searchEl.value || ""); }} catch (e) {{}}
  document.querySelectorAll("li.item").forEach(function (item) {{
    const hay = (item.getAttribute("data-search") || "").toLowerCase();
    item.style.display = !q || hay.indexOf(q) !== -1 ? "" : "none";
  }});
}}
try {{ searchEl.value = sessionStorage.getItem("panelsSearch") || ""; }} catch (e) {{}}
searchEl.addEventListener("input", filterPanels);
filterPanels();
</script>
</body>
</html>"""


class PanelsHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PANELS_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def _is_blocked(self, url_path: str) -> bool:
        parts = [p for p in url_path.split("/") if p]
        if any(part.startswith((".", "_")) for part in parts):
            return True
        if len(parts) >= 2:
            key = f"{parts[0]}/{parts[1]}"
            with _state_lock:
                return key in _closed
        return False

    def do_GET(self) -> None:
        path = unquote(urlsplit(self.path).path)
        if path == "/__panels_events":
            self._handle_sse()
            return
        if path in ("/", "/__panels", "/__panels/"):
            self._serve_dashboard()
            return
        if self._is_blocked(path):
            self.send_error(404)
            return
        target = self._html_target(path)
        if target is not None:
            self._send_html_with_reload(target)
            return
        super().do_GET()

    def do_HEAD(self) -> None:
        path = unquote(urlsplit(self.path).path)
        if path in ("/", "/__panels", "/__panels/"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            return
        if self._is_blocked(path):
            self.send_error(404)
            return
        if self._html_target(path) is not None:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            return
        super().do_HEAD()

    def do_POST(self) -> None:
        path = unquote(urlsplit(self.path).path)
        if path != "/__panels/action":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
            action = str(data.get("action", ""))
            panel = str(data.get("panel", "")).strip("/")
        except Exception:
            self.send_error(400, "Invalid JSON")
            return
        valid = {str(p["key"]) for p in _list_panels()}
        if panel not in valid or action not in ("close", "open"):
            self.send_error(404 if action in ("close", "open") else 400)
            return
        with _state_lock:
            if action == "close":
                _closed.add(panel)
            else:
                _closed.discard(panel)
            _save_state()
        _broadcast(["__state__"])
        payload = json.dumps({"ok": True, "panel": panel, "action": action}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _html_target(self, url_path: str) -> Path | None:
        rel = url_path.lstrip("/")
        self._panel_prefix = "/"
        if not rel:
            return None
        candidate = (PANELS_DIR / rel).resolve()
        try:
            candidate.relative_to(PANELS_DIR)
        except ValueError:
            return None
        if candidate.is_dir():
            if not url_path.endswith("/"):
                return None
            candidate = candidate / "index.html"
        if candidate.is_file() and candidate.suffix.lower() in (".html", ".htm"):
            rel_file = candidate.relative_to(PANELS_DIR).as_posix()
            parent = (candidate.parent.relative_to(PANELS_DIR)).as_posix()
            self._panel_prefix = "/" if parent == "." else f"/{parent}/"
            return candidate
        return None

    def _send_html(self, html: str, prefix: str) -> None:
        script = RELOAD_SCRIPT.replace("__PANEL_PREFIX__", json.dumps(prefix))
        lower = html.lower()
        idx = lower.rfind("</body>")
        if idx != -1:
            html = html[:idx] + script + html[idx:]
        else:
            html = html + script
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_dashboard(self) -> None:
        self._send_html(_render_dashboard(_list_panels()), "/")

    def _send_html_with_reload(self, target: Path) -> None:
        try:
            html = target.read_bytes().decode("utf-8", errors="replace")
        except OSError:
            self.send_error(404)
            return
        self._send_html(html, self._panel_prefix)

    def _handle_sse(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        q: queue.Queue = queue.Queue(maxsize=100)
        with _sub_lock:
            _subscribers.add(q)
        try:
            self.wfile.write(b": connected\n\n")
            self.wfile.flush()
            while True:
                try:
                    payload = q.get(timeout=10)
                except queue.Empty:
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
                    continue
                self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            with _sub_lock:
                _subscribers.discard(q)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()

    if not PANELS_DIR.is_dir():
        print(f"error: Panels directory not found: {PANELS_DIR}")
        return 1

    _load_state()
    threading.Thread(target=_watch_files, daemon=True).start()
    server = ThreadingHTTPServer((args.host, args.port), PanelsHandler)
    print(f"Serving {PANELS_DIR} at http://{args.host}:{args.port}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
