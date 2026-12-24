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
import re
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

VAULT = Path(__file__).resolve().parent.parent
PANELS_DIR = (VAULT / "Panels").resolve()
DOCS_DIR = (VAULT / "Docs" / "projects").resolve()
STATE_FILE = PANELS_DIR / ".server_state.json"
WATCH_INTERVAL = 0.25

_subscribers: set[queue.Queue] = set()
_sub_lock = threading.Lock()
_state_lock = threading.Lock()
_closed: set[str] = set()
_served_since: dict[str, float] = {}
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


def _scan_docs_watch() -> dict[str, tuple[int, int]]:
    snap: dict[str, tuple[int, int]] = {}
    if not DOCS_DIR.is_dir():
        return snap
    for path in DOCS_DIR.rglob("*"):
        try:
            rel = path.relative_to(DOCS_DIR)
        except ValueError:
            continue
        if any(part.startswith(".") for part in rel.parts):
            continue
        if not path.is_file():
            continue
        try:
            st = path.stat()
            snap["__docs__/" + rel.as_posix()] = (st.st_mtime_ns, st.st_size)
        except OSError:
            pass
    return snap


def _scan_watch() -> dict[str, tuple[int, int]]:
    snap = _scan_panels()
    snap.update(_scan_docs_watch())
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
    _snapshot = _scan_watch()
    while True:
        time.sleep(WATCH_INTERVAL)
        new = _scan_watch()
        if new == _snapshot:
            continue
        changed = sorted(
            p for p in (set(new) | set(_snapshot))
            if new.get(p) != _snapshot.get(p)
        )
        _snapshot = new
        _broadcast(changed)


def _load_state() -> None:
    global _closed, _served_since
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        _closed = {str(x).strip("/") for x in data.get("closed", [])}
        raw_since = data.get("served_since", {})
        if isinstance(raw_since, dict):
            _served_since = {
                str(k).strip("/"): float(v)
                for k, v in raw_since.items()
                if isinstance(v, (int, float))
            }
        else:
            _served_since = {}
    except Exception:
        _closed = set()
        _served_since = {}


def _save_state() -> None:
    try:
        tmp = STATE_FILE.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(
                {
                    "closed": sorted(_closed),
                    "served_since": {
                        k: _served_since[k]
                        for k in sorted(_served_since)
                    },
                },
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )
        tmp.replace(STATE_FILE)
    except OSError:
        pass


def _format_duration(seconds: float) -> str:
    sec = max(0, int(seconds))
    days, rem = divmod(sec, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    if minutes:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


def _list_panels() -> list[dict[str, object]]:
    items: list[dict[str, object]] = []
    added_since = False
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
                if closed:
                    since = 0.0
                else:
                    if key not in _served_since:
                        _served_since[key] = time.time()
                        added_since = True
                    since = _served_since[key]
            items.append({
                "key": key,
                "project": project_dir.name,
                "panel": panel_dir.name,
                "closed": closed,
                "since": since,
            })
    if added_since:
        with _state_lock:
            _save_state()
    return items



def _list_docs() -> list[dict[str, object]]:
    items: list[dict[str, object]] = []
    if not DOCS_DIR.is_dir():
        return items
    for entry in sorted(DOCS_DIR.iterdir()):
        if entry.name.startswith((".", "_")):
            continue
        if entry.is_file() and entry.suffix.lower() == ".md":
            items.append({
                "project": entry.stem,
                "kind": "file",
                "path": entry,
                "files": [(entry.name, "")],
            })
        elif entry.is_dir():
            files: list[tuple[str, str]] = []
            for p in sorted(entry.rglob("*.md")):
                rel = p.relative_to(entry)
                if any(part.startswith(".") for part in rel.parts):
                    continue
                rels = rel.as_posix()
                files.append((rels, rels))
            if not files:
                continue
            default = "README.md" if (entry / "README.md").is_file() else files[0][1]
            items.append({
                "project": entry.name,
                "kind": "dir",
                "path": entry,
                "files": files,
                "default": default,
            })
    return items


def _md_inline(text: str) -> str:
    t = html_lib.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)

    def link(match: re.Match[str]) -> str:
        label, url = match.group(1), match.group(2)
        return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'

    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, t)
    return t


def _md_to_html(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    para: list[str] = []
    i = 0

    def flush_para() -> None:
        nonlocal para
        if para:
            out.append("<p>" + _md_inline(" ".join(line.strip() for line in para)) + "</p>")
            para = []

    while i < len(lines):
        raw = lines[i]
        line = raw.strip()
        if line.startswith("```"):
            flush_para()
            lang = line[3:].strip()
            code: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{html_lib.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>" + html_lib.escape("\n".join(code)) + "</code></pre>")
            continue
        if not line:
            flush_para()
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            flush_para()
            level = min(6, len(m.group(1)))
            out.append(f"<h{level}>" + _md_inline(m.group(2)) + f"</h{level}>")
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", line):
            flush_para()
            out.append("<hr>")
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
            flush_para()

            def cells(row: str) -> list[str]:
                row = row.strip()
                if row.startswith("|"):
                    row = row[1:]
                if row.endswith("|"):
                    row = row[:-1]
                return [c.strip() for c in row.split("|")]

            header = cells(line)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i].strip()))
                i += 1
            table = "<table><thead><tr>" + "".join(f"<th>{_md_inline(c)}</th>" for c in header) + "</tr></thead><tbody>"
            for r in rows:
                table += "<tr>" + "".join(f"<td>{_md_inline(c)}</td>" for c in r) + "</tr>"
            out.append(table + "</tbody></table>")
            continue
        if re.match(r"^[-*+]\s+", line):
            flush_para()
            items: list[str] = []
            while i < len(lines) and re.match(r"^[-*+]\s+", lines[i].strip()):
                items.append(_md_inline(re.sub(r"^[-*+]\s+", "", lines[i].strip())))
                i += 1
            out.append("<ul>" + "".join(f"<li>{it}</li>" for it in items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", line):
            flush_para()
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(_md_inline(re.sub(r"^\d+\.\s+", "", lines[i].strip())))
                i += 1
            out.append("<ol>" + "".join(f"<li>{it}</li>" for it in items) + "</ol>")
            continue
        if line.startswith(">"):
            flush_para()
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append("<blockquote>" + _md_to_html("\n".join(quote_lines)) + "</blockquote>")
            continue
        para.append(raw)
        i += 1
    flush_para()
    return "\n".join(out)


def _render_docs_viewer(project: str, files: list[tuple[str, str]], current_rel: str, body_html: str) -> str:
    def esc(value: object) -> str:
        return html_lib.escape(str(value), quote=True)

    def href(rel: str) -> str:
        base = "/__docs/" + quote(project) + "/"
        return base if not rel else base + quote(rel, safe="/")

    show_nav = not (len(files) == 1 and files[0][1] == "")
    nav_html = ""
    layout_class = "layout"
    if show_nav:
        tree: dict = {}
        for _label, rel in files:
            if not rel:
                continue
            parts = rel.split("/")
            node = tree
            for part in parts[:-1]:
                node = node.setdefault(part, {})
            node.setdefault("__files__", []).append((parts[-1], rel))

        def render_tree(node: dict) -> str:
            out: list[str] = []
            files_here = sorted(
                node.get("__files__", []),
                key=lambda item: (item[0].lower() != "readme.md", item[0].lower()),
            )
            for name, rel in files_here:
                cls = ' class="active"' if rel == current_rel else ""
                out.append(f'<li class="file"><a{cls} href="{href(rel)}">{esc(name)}</a></li>')
            for dir_name in sorted(k for k in node if k != "__files__"):
                children = render_tree(node[dir_name])
                out.append(
                    f'<li class="folder"><details open><summary>{esc(dir_name)}</summary>'
                    f'<ul class="tree">{children}</ul></details></li>'
                )
            return "".join(out)

        nav_html = (
            '<aside class="doc-nav"><div class="nav-title">files</div>'
            '<ul class="tree">' + render_tree(tree) + "</ul></aside>"
        )
        layout_class = "layout with-nav"

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(project)} — docs</title>
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 28px 20px; background: #0a0a0a; color: #d4d4d4;
    font: 13px/1.65 ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  }}
  .doc-shell {{ max-width: 1060px; margin: 0 auto; }}
  .doc-head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; border-bottom: 1px solid #222; padding-bottom: 12px; margin-bottom: 22px; color: #737373; font-size: 12px; }}
  .doc-head a {{ color: #a3a3a3; text-decoration: none; }}
  .doc-head a:hover {{ color: #f4f4f4; text-decoration: underline; }}
  .layout {{ display: grid; gap: 24px; align-items: start; }}
  .layout.with-nav {{ grid-template-columns: 220px minmax(0, 1fr); }}
  .doc-nav {{ border-right: 1px solid #222; padding-right: 16px; position: sticky; top: 20px; }}
  .nav-title {{ font-size: 11px; color: #737373; text-transform: uppercase; letter-spacing: .08em; margin-bottom: 8px; }}
  .doc-nav ul.tree {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 3px; }}
  .doc-nav ul.tree ul.tree {{ margin: 3px 0 3px 9px; padding-left: 10px; border-left: 1px solid #222; }}
  .doc-nav li {{ margin: 0; }}
  .doc-nav .folder summary {{ cursor: pointer; list-style: none; color: #8a8a8a; font-size: 12px; padding: 3px 4px; display: flex; align-items: center; gap: 5px; user-select: none; border-radius: 3px; }}
  .doc-nav .folder summary::-webkit-details-marker {{ display: none; }}
  .doc-nav .folder summary::before {{ content: "▸"; color: #666; font-size: 10px; width: 10px; display: inline-block; }}
  .doc-nav .folder details[open] > summary::before {{ content: "▾"; }}
  .doc-nav .folder summary:hover {{ color: #e5e5e5; background: #111; }}
  .doc-nav a {{ display: block; color: #a3a3a3; text-decoration: none; font-size: 12px; padding: 3px 6px; border-left: 2px solid transparent; overflow-wrap: anywhere; }}
  .doc-nav a:hover {{ color: #f4f4f4; background: #0f0f0f; }}
  .doc-nav a.active {{ color: #f4f4f4; border-left-color: #d4d4d4; background: #111; }}
  .doc h1 {{ color: #f4f4f4; font-size: 22px; font-weight: 600; letter-spacing: -.01em; margin: 0 0 14px; padding-bottom: 8px; border-bottom: 1px solid #222; }}
  .doc h2 {{ color: #f4f4f4; font-size: 16px; font-weight: 600; margin: 22px 0 8px; padding-bottom: 4px; border-bottom: 1px solid #1c1c1c; }}
  .doc h3 {{ color: #e5e5e5; font-size: 14px; font-weight: 600; margin: 18px 0 6px; }}
  .doc p {{ margin: 0 0 10px; }}
  .doc a {{ color: #93c5fd; text-decoration: none; }}
  .doc a:hover {{ text-decoration: underline; }}
  .doc strong {{ color: #f4f4f4; }}
  .doc code {{ background: #151515; border: 1px solid #262626; border-radius: 3px; padding: 1px 4px; font-size: 12px; color: #e5e5e5; }}
  .doc pre {{ background: #111; border: 1px solid #222; border-radius: 4px; padding: 12px; overflow: auto; line-height: 1.5; margin: 0 0 12px; }}
  .doc pre code {{ background: transparent; border: none; padding: 0; color: #d4d4d4; }}
  .doc ul, .doc ol {{ margin: 0 0 12px; padding-left: 22px; }}
  .doc li {{ margin: 3px 0; }}
  .doc blockquote {{ border-left: 2px solid #333; margin: 0 0 12px; padding: 2px 12px; color: #a3a3a3; }}
  .doc hr {{ border: none; border-top: 1px solid #222; margin: 18px 0; }}
  .doc table {{ border-collapse: collapse; width: 100%; margin: 0 0 14px; font-size: 12px; }}
  .doc th, .doc td {{ border: 1px solid #262626; padding: 6px 8px; text-align: left; vertical-align: top; }}
  .doc th {{ background: #111; color: #e5e5e5; font-weight: 600; }}
  @media (max-width: 700px) {{
    .layout.with-nav {{ grid-template-columns: 1fr; }}
    .doc-nav {{ position: static; border-right: none; border-bottom: 1px solid #222; padding: 0 0 12px 0; }}
  }}
</style>
</head>
<body>
  <main class="doc-shell">
    <header class="doc-head">
      <a href="/">← vault dashboard</a>
      <span>Docs / projects / {esc(project)}</span>
    </header>
    <div class="{layout_class}">
      {nav_html}
      <article class="doc">
        {body_html}
      </article>
    </div>
  </main>
</body>
</html>"""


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


def _render_dashboard(panels: list[dict[str, object]], docs: list[dict[str, object]] | None = None) -> str:
    docs = docs or []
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
            since = float(p.get("since", time.time()))
            state = f'<span class="state on" data-since="{int(since * 1000)}">served for {esc(_format_duration(time.time() - since))}</span>'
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

    doc_items = []
    for d in docs:
        project = str(d["project"])
        href = "/__docs/" + quote(project) + "/"
        search_key = esc(("docs " + project).lower())
        count = len(d.get("files", []))
        doc_items.append(f'''      <li class="item" data-search="{search_key}">
        <a class="name" href="{href}" target="_blank" rel="noopener">{esc(project)}</a>
        <span class="state">{count} file{'s' if count != 1 else ''}</span>
        <span class="actions"><a class="icon" title="Open docs" aria-label="Open docs" href="{href}" target="_blank" rel="noopener">{icon_open}</a></span>
      </li>''')
    docs_list = (
        '<ul class="list">' + "".join(doc_items) + '</ul>'
        if doc_items
        else '<p class="muted">No project documentation yet. Create Docs/projects/&lt;Project&gt;.md or &lt;Project&gt;/README.md.</p>'
    )

    if not panels:
        panels_body = '<p class="muted">No panels yet. Create Panels/&lt;Project&gt;/&lt;panel&gt;/index.html.</p>'
    else:
        active_list = (
            f'<ul class="list">{active_html}</ul>'
            if active
            else '<p class="muted">No panels currently served.</p>'
        )
        panels_body = f"""
    <h2>Served <span class="count">{len(active)}</span></h2>
    {active_list}"""
        if closed:
            closed_list = f'<ul class="list">{closed_html}</ul>'
            panels_body += f"""
    <h2>Closed <span class="count">{len(closed)}</span></h2>
    {closed_list}"""
    body = f"""
    <div class="dash-grid">
      <aside class="docs-side">
        <h2>Project docs <span class="count">{len(docs)}</span></h2>
        {docs_list}
      </aside>
      <section class="panels-main">
        <h2>Panels <span class="count">{len(panels)}</span></h2>
        {panels_body}
      </section>
    </div>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vault — Management</title>
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 28px 20px;
    background: #0a0a0a; color: #d4d4d4;
    font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  }}
  main {{ max-width: 1060px; margin: 0 auto; }}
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
  .dash-grid {{ display: grid; grid-template-columns: 240px minmax(0, 1fr); gap: 24px; align-items: start; }}
  .docs-side {{ border-right: 1px solid #222; padding-right: 18px; position: sticky; top: 20px; }}
  .docs-side h2, .panels-main h2:first-child {{ margin-top: 0; }}
  .panels-main {{ min-width: 0; }}
  @media (max-width: 700px) {{
    .dash-grid {{ grid-template-columns: 1fr; gap: 8px; }}
    .docs-side {{ position: static; border-right: none; border-bottom: 1px solid #222; padding-right: 0; padding-bottom: 8px; }}
  }}
</style>
</head>
<body>
<main>
  <header>
    <div>
      <h1>Vault</h1>
      <div class="sub">{len(docs)} projects · {len(active)} served · {len(closed)} closed</div>
    </div>
    <input id="search" type="search" placeholder="search docs + panels..." autocomplete="off" aria-label="Search docs and panels">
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
function formatServed(sec) {{
  const s = Math.max(0, Math.floor(sec));
  const d = Math.floor(s / 86400);
  const h = Math.floor((s % 86400) / 3600);
  const m = Math.floor((s % 3600) / 60);
  const r = s % 60;
  if (d > 0) return d + "d " + h + "h";
  if (h > 0) return h + "h " + m + "m";
  if (m > 0) return m + "m " + r + "s";
  return r + "s";
}}
function tickServed() {{
  const now = Date.now();
  document.querySelectorAll("[data-since]").forEach(function (el) {{
    const since = Number(el.getAttribute("data-since"));
    if (!since) return;
    el.textContent = "served for " + formatServed(Math.max(0, (now - since) / 1000));
  }});
}}
tickServed();
setInterval(tickServed, 1000);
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
        if path == "/__docs" or path.startswith("/__docs/"):
            self._serve_docs(path)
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
        if path in ("/", "/__panels", "/__panels/") or path == "/__docs" or path.startswith("/__docs/"):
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
                _served_since.pop(panel, None)
            else:
                _closed.discard(panel)
                _served_since[panel] = time.time()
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
        self._send_html(_render_dashboard(_list_panels(), _list_docs()), "/")

    def _serve_docs(self, path: str) -> None:
        parts = [unquote(p) for p in path.split("/") if p]
        if len(parts) < 2:
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return
        project = parts[1]
        if project.startswith((".", "_")):
            self.send_error(404)
            return
        rel = "/".join(parts[2:])
        docs = {str(d["project"]): d for d in _list_docs()}
        item = docs.get(project)
        if item is None:
            self.send_error(404)
            return
        root = item["path"]
        files = item["files"]
        if item["kind"] == "file":
            if rel and rel != root.name:
                self.send_error(404)
                return
            target = root
            current_rel = ""
        else:
            current_rel = rel or str(item.get("default", "README.md"))
            try:
                target = (root / current_rel).resolve()
                target.relative_to(root.resolve())
            except (ValueError, OSError):
                self.send_error(404)
                return
            if any(part.startswith(".") for part in Path(current_rel).parts):
                self.send_error(404)
                return
            if not target.is_file() or target.suffix.lower() != ".md":
                self.send_error(404)
                return
        try:
            text = target.read_text(encoding="utf-8", errors="replace")
        except OSError:
            self.send_error(404)
            return
        html = _render_docs_viewer(project, files, current_rel, _md_to_html(text))
        self._send_html(html, "/__docs__/")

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
