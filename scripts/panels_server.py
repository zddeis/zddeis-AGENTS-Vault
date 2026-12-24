#!/usr/bin/env python3
"""Serve vault Panels over HTTP with no-cache headers, SSE auto-refresh, a
management dashboard, project docs viewer, and interactive Python panel actions.

Usage (from vault root):
    python3 scripts/panels_server.py [--host 127.0.0.1] [--port 8787]

Serves the Panels/ directory at http://<host>:<port>/<Project>/<panel>/.
The root page ("/") is a management dashboard listing panels + project docs:
  - Open each panel in a new tab
  - Close a panel's serving (persisted in Panels/.server_state.json; files stay)
  - Re-serve closed panels
  - View rendered project docs at /__docs/<Project>/

Interactive panels with Panels/<Project>/<panel>/backend.py expose:
  - GET  /<Project>/<panel>/__api/actions       (action + input schema)
  - POST /<Project>/<panel>/__api/<action>      (start a worker job)
  - GET  /<Project>/<panel>/__api/jobs[/<id>]   (in-memory job status/events)
Actions run in scripts/panel_worker.py subprocesses using scripts/vault_panels.py.

Every HTML response gets a small injected script that listens to
/__panels_events; when a file inside the current panel folder changes,
the browser reloads the page automatically. It also defines window.vault
for panel action calls.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import queue
import re
import signal
import subprocess
import sys
import threading
import time
import uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote, urlsplit

SCRIPTS_DIR = Path(__file__).resolve().parent
VAULT = SCRIPTS_DIR.parent
PANELS_DIR = (VAULT / "Panels").resolve()
DOCS_DIR = (VAULT / "Docs" / "projects").resolve()
STATE_FILE = PANELS_DIR / ".server_state.json"
WATCH_INTERVAL = 0.25
DEFAULT_ACTION_TIMEOUT = 600
SCHEMA_TIMEOUT = 10
MAX_BODY_BYTES = 64 * 1024
MAX_JOB_EVENTS = 2000
MAX_JOBS_PER_PANEL = 20

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import vault_panels  # noqa: E402

_subscribers: set[queue.Queue] = set()
_sub_lock = threading.Lock()
_state_lock = threading.Lock()
_closed: set[str] = set()
_served_since: dict[str, float] = {}
_snapshot: dict[str, tuple[int, int]] = {}

_schema_cache: dict[str, tuple[tuple[Any, ...], dict[str, Any]]] = {}
_schema_lock = threading.Lock()
_project_locks: dict[str, threading.Lock] = {}
_project_locks_guard = threading.Lock()
_jobs_lock = threading.Lock()
_jobs: dict[str, dict[str, Any]] = {}
_panel_jobs: dict[str, list[str]] = {}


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


def _broadcast_payload(payload: dict[str, Any]) -> None:
    raw = json.dumps(payload)
    with _sub_lock:
        targets = list(_subscribers)
    for q in targets:
        try:
            q.put_nowait(raw)
        except Exception:
            pass


def _broadcast(changed: list[str]) -> None:
    _broadcast_payload({"changed": changed})


def _emit_panel_event(project: str, panel: str, job_id: str, event: dict[str, Any]) -> None:
    _broadcast_payload({
        "type": "panel_event",
        "project": project,
        "panel": panel,
        "job_id": job_id,
        "event": event,
    })


def _project_lock(project: str) -> threading.Lock:
    with _project_locks_guard:
        return _project_locks.setdefault(project, threading.Lock())


def _panel_schema(project: str, panel: str) -> dict[str, Any]:
    panel_dir = (PANELS_DIR / project / panel).resolve()
    backend = panel_dir / "backend.py"
    base: dict[str, Any] = {
        "project": project,
        "panel": panel,
        "backend_exists": backend.is_file(),
        "project_root": None,
        "project_root_exists": False,
        "actions": [],
        "error": None,
    }
    if not backend.is_file():
        return base
    try:
        st = backend.stat()
        helper = SCRIPTS_DIR / "vault_panels.py"
        helper_mtime = helper.stat().st_mtime_ns if helper.is_file() else 0
        cache_key: tuple[Any, ...] = (str(backend), st.st_mtime_ns, st.st_size, helper_mtime)
    except OSError:
        return base
    key = f"{project}/{panel}"
    with _schema_lock:
        cached = _schema_cache.get(key)
        if cached and cached[0] == cache_key:
            return cached[1]
    worker = SCRIPTS_DIR / "panel_worker.py"
    try:
        proc = subprocess.run(
            [sys.executable, str(worker), "schema", str(panel_dir)],
            capture_output=True,
            text=True,
            timeout=SCHEMA_TIMEOUT,
            cwd=str(PANELS_DIR),
        )
        if proc.returncode != 0:
            data = dict(base)
            data["error"] = (proc.stderr or proc.stdout or f"schema worker exited {proc.returncode}").strip()[:4000]
        else:
            out_lines = [line for line in proc.stdout.splitlines() if line.strip()]
            if not out_lines:
                data = dict(base)
                data["error"] = "schema inspection returned no output"
            else:
                data = json.loads(out_lines[-1])
                for k, v in base.items():
                    data.setdefault(k, v)
    except subprocess.TimeoutExpired:
        data = dict(base)
        data["error"] = "schema inspection timed out"
    except Exception as exc:  # noqa: BLE001
        data = dict(base)
        data["error"] = f"schema inspection failed: {exc}"
    with _schema_lock:
        _schema_cache[key] = (cache_key, data)
    return data


def _job_summary(job: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": job["id"],
        "action": job["action"],
        "label": job.get("label", job["action"]),
        "status": job["status"],
        "started": job["started"],
        "finished": job.get("finished"),
        "exit_code": job.get("exit_code"),
        "error": job.get("error"),
    }


def _job_snapshot(job: dict[str, Any]) -> dict[str, Any]:
    data = _job_summary(job)
    data["project"] = job["project"]
    data["panel"] = job["panel"]
    data["result"] = job.get("result")
    data["events"] = list(job.get("events", []))
    data["events_truncated"] = bool(job.get("events_truncated"))
    return data


def _append_job_event(job_id: str, project: str, panel: str, event: dict[str, Any]) -> None:
    with _jobs_lock:
        job = _jobs.get(job_id)
        if job is not None:
            events = job.setdefault("events", [])
            if len(events) < MAX_JOB_EVENTS:
                events.append(event)
            elif not job.get("events_truncated"):
                job["events_truncated"] = True
                events.append({
                    "type": "log",
                    "stream": "panel",
                    "line": "... further output truncated ...",
                    "ts": round(time.time(), 3),
                })
    _emit_panel_event(project, panel, job_id, event)


def _terminate_worker(proc: subprocess.Popen[str]) -> None:
    if proc.poll() is not None:
        return
    try:
        proc.terminate()
    except OSError:
        pass
    try:
        proc.wait(timeout=3)
        return
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            proc.kill()
        except OSError:
            pass
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        pass


def _run_job(
    job_id: str,
    project: str,
    panel: str,
    panel_dir: Path,
    action: str,
    inputs: dict[str, Any],
    timeout: int,
    lock: threading.Lock,
) -> None:
    final_event: dict[str, Any] | None = None
    proc: subprocess.Popen[str] | None = None
    stderr_lines: list[str] = []
    try:
        worker = SCRIPTS_DIR / "panel_worker.py"
        try:
            proc = subprocess.Popen(
                [sys.executable, str(worker), "run", str(panel_dir), action],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                encoding="utf-8",
                errors="replace",
                start_new_session=True,
                cwd=str(PANELS_DIR),
            )
        except Exception as exc:  # noqa: BLE001
            final_event = {
                "type": "result",
                "status": "error",
                "action": action,
                "error": f"failed to start worker: {exc}",
                "ts": round(time.time(), 3),
            }
            _append_job_event(job_id, project, panel, final_event)
            return
        try:
            if proc.stdin is not None:
                proc.stdin.write(json.dumps({"inputs": inputs}))
                proc.stdin.close()
        except OSError:
            pass
        lines: queue.Queue[tuple[str, str | None]] = queue.Queue()

        def read_stdout() -> None:
            assert proc is not None and proc.stdout is not None
            try:
                for line in proc.stdout:
                    lines.put(("stdout", line.rstrip("\r\n")))
            except Exception:
                pass
            finally:
                try:
                    proc.stdout.close()
                except Exception:
                    pass
                lines.put(("__eof__", None))

        def read_stderr() -> None:
            assert proc is not None and proc.stderr is not None
            try:
                for line in proc.stderr:
                    stripped = line.rstrip("\r\n")
                    if not stripped:
                        continue
                    stderr_lines.append(stripped)
                    if len(stderr_lines) > 200:
                        stderr_lines.pop(0)
                    _append_job_event(job_id, project, panel, {
                        "type": "log",
                        "stream": "stderr",
                        "line": stripped[:4000],
                        "ts": round(time.time(), 3),
                    })
            except Exception:
                pass
            finally:
                try:
                    proc.stderr.close()
                except Exception:
                    pass

        out_thread = threading.Thread(target=read_stdout, daemon=True)
        err_thread = threading.Thread(target=read_stderr, daemon=True)
        out_thread.start()
        err_thread.start()
        deadline = time.time() + max(1, timeout)
        eof = False
        timed_out = False
        while not eof:
            try:
                kind, line = lines.get(timeout=0.2)
            except queue.Empty:
                kind, line = "", None
            if kind == "__eof__":
                eof = True
                break
            if kind == "stdout" and line is not None:
                stripped = line.strip()
                if not stripped:
                    pass
                else:
                    try:
                        parsed = json.loads(stripped)
                    except Exception:
                        parsed = None
                    if isinstance(parsed, dict):
                        _append_job_event(job_id, project, panel, parsed)
                        if parsed.get("type") == "result":
                            final_event = parsed
                    else:
                        _append_job_event(job_id, project, panel, {
                            "type": "log",
                            "stream": "stdout",
                            "line": stripped[:4000],
                            "ts": round(time.time(), 3),
                        })
            if time.time() > deadline:
                timed_out = True
                break
        if timed_out:
            _terminate_worker(proc)
            final_event = {
                "type": "result",
                "status": "failed",
                "action": action,
                "timed_out": True,
                "error": f"action timed out after {timeout}s",
                "ts": round(time.time(), 3),
            }
            _append_job_event(job_id, project, panel, final_event)
        else:
            try:
                rc = proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                _terminate_worker(proc)
                rc = proc.returncode
            if final_event is None:
                tail = "\n".join(stderr_lines[-10:])
                err = f"worker exited with code {rc} without a result"
                if tail:
                    err += f": {tail}"
                final_event = {
                    "type": "result",
                    "status": "error",
                    "action": action,
                    "error": err[:4000],
                    "ts": round(time.time(), 3),
                }
                _append_job_event(job_id, project, panel, final_event)
        out_thread.join(timeout=1)
        err_thread.join(timeout=1)
    finally:
        with _jobs_lock:
            job = _jobs.get(job_id)
            if job is not None:
                job["status"] = final_event.get("status", "error") if final_event else "error"
                job["finished"] = time.time()
                if final_event:
                    job["exit_code"] = final_event.get("exit_code")
                    job["error"] = final_event.get("error")
                    job["result"] = final_event.get("result")
                    if final_event.get("timed_out"):
                        job["timed_out"] = True
        try:
            lock.release()
        except RuntimeError:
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
  var panelPrefix = __PANEL_PREFIX__;
  var handlers = [];
  function emitPanelEvent(msg) {
    if (!msg || msg.type !== "panel_event") return;
    handlers.slice().forEach(function (fn) {
      try { fn(msg); } catch (e) {}
    });
    try {
      window.dispatchEvent(new CustomEvent("vault:event", { detail: msg }));
    } catch (e) {}
  }
  if (window.EventSource) {
    try {
      var es = new EventSource("/__panels_events");
      es.onmessage = function (event) {
        try {
          var data = JSON.parse(event.data);
          if (data && data.changed) {
            var changed = data.changed;
            var hit = changed.some(function (p) {
              return ("/" + p).indexOf(panelPrefix) === 0;
            });
            if (hit) location.reload();
          }
          emitPanelEvent(data);
        } catch (e) {}
      };
    } catch (e) {}
  }
  function apiBase() { return panelPrefix + "__api/"; }
  async function request(url, opts) {
    var res = await fetch(url, opts);
    var text = await res.text();
    var data = null;
    try { data = text ? JSON.parse(text) : null; } catch (e) { data = null; }
    if (!res.ok) {
      var msg = (data && (data.error || data.message)) || text || ("HTTP " + res.status);
      var err = new Error(msg);
      err.status = res.status;
      err.data = data;
      throw err;
    }
    return data;
  }
  var client = {
    actions: function () {
      return request(apiBase() + "actions", { cache: "no-store" });
    },
    invoke: function (action, inputs, opts) {
      opts = opts || {};
      return request(apiBase() + encodeURIComponent(action), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          inputs: inputs || {},
          confirmed: opts.confirmed === true
        })
      });
    },
    jobs: function () {
      return request(apiBase() + "jobs", { cache: "no-store" });
    },
    job: function (id) {
      return request(apiBase() + "jobs/" + encodeURIComponent(id), { cache: "no-store" });
    },
    onEvent: function (fn) {
      handlers.push(fn);
      return function () {
        var i = handlers.indexOf(fn);
        if (i >= 0) handlers.splice(i, 1);
      };
    }
  };
  window.vault = window.vault || client;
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
            title_html = f'<a class="name" href="{href}">{label}</a>'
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
        <a class="name" href="{href}">{esc(project)}</a>
        <span class="state">{count} file{'s' if count != 1 else ''}</span>
        <span class="actions"><a class="icon" title="Open docs in new tab" aria-label="Open docs in new tab" href="{href}" target="_blank" rel="noopener">{icon_open}</a></span>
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
        if any(part.lower().endswith(".py") for part in parts):
            return True
        if len(parts) >= 2:
            key = f"{parts[0]}/{parts[1]}"
            with _state_lock:
                return key in _closed
        return False

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _same_origin_ok(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        host = self.headers.get("Host") or ""
        if not host:
            return False
        return origin in (f"http://{host}", f"https://{host}")

    def _read_json(self) -> tuple[dict[str, Any] | None, str | None]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None, "invalid Content-Length"
        if length < 0:
            return None, "invalid Content-Length"
        if length > MAX_BODY_BYTES:
            return None, "payload too large"
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            return None, "invalid JSON"
        if not isinstance(data, dict):
            return None, "JSON body must be an object"
        return data, None

    def _api_panel(self, path: str) -> tuple[str, str, Path, list[str]] | None:
        parts = [p for p in path.split("/") if p]
        if len(parts) < 4 or parts[2] != "__api":
            return None
        project, panel = parts[0], parts[1]
        if project.startswith((".", "_")) or panel.startswith((".", "_")):
            return None
        panel_dir = (PANELS_DIR / project / panel).resolve()
        try:
            panel_dir.relative_to(PANELS_DIR)
        except ValueError:
            return None
        if not (panel_dir / "index.html").is_file():
            return None
        with _state_lock:
            if f"{project}/{panel}" in _closed:
                return None
        return project, panel, panel_dir, parts[3:]

    def _handle_api_get(self, path: str) -> bool:
        info = self._api_panel(path)
        if info is None:
            return False
        project, panel, panel_dir, rest = info
        if rest == ["actions"]:
            schema = _panel_schema(project, panel)
            self._send_json(200, {"ok": True, **schema})
            return True
        if rest == ["jobs"]:
            key = f"{project}/{panel}"
            with _jobs_lock:
                ids = list(_panel_jobs.get(key, []))
                summaries = []
                for job_id in reversed(ids):
                    job = _jobs.get(job_id)
                    if job is not None:
                        summaries.append(_job_summary(job))
            self._send_json(200, {"ok": True, "jobs": summaries})
            return True
        if len(rest) == 2 and rest[0] == "jobs":
            job_id = rest[1]
            with _jobs_lock:
                job = _jobs.get(job_id)
                snapshot = None
                if job is not None and job["project"] == project and job["panel"] == panel:
                    snapshot = _job_snapshot(job)
            if snapshot is None:
                self._send_json(404, {"ok": False, "error": "unknown job"})
                return True
            self._send_json(200, {"ok": True, "job": snapshot})
            return True
        self._send_json(404, {"ok": False, "error": "not found"})
        return True

    def _handle_api_post(self, path: str) -> bool:
        info = self._api_panel(path)
        if info is None:
            return False
        project, panel, panel_dir, rest = info
        if len(rest) != 1 or rest[0] in ("actions", "jobs"):
            self._send_json(404, {"ok": False, "error": "not found"})
            return True
        action_id = rest[0]
        if not self._same_origin_ok():
            self._send_json(403, {"ok": False, "error": "cross-origin request blocked"})
            return True
        ctype = (self.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
        if ctype != "application/json":
            self._send_json(415, {"ok": False, "error": "Content-Type must be application/json"})
            return True
        data, err = self._read_json()
        if err is not None or data is None:
            self._send_json(400, {"ok": False, "error": err or "invalid request"})
            return True
        schema = _panel_schema(project, panel)
        if not schema.get("backend_exists"):
            self._send_json(404, {"ok": False, "error": "panel has no backend.py"})
            return True
        if schema.get("error"):
            self._send_json(500, {"ok": False, "error": schema["error"]})
            return True
        actions = {str(a.get("id")): a for a in schema.get("actions", [])}
        spec = actions.get(action_id)
        if spec is None:
            self._send_json(404, {"ok": False, "error": f"unknown action: {action_id}"})
            return True
        try:
            inputs = vault_panels.resolve_inputs(spec, data.get("inputs", {}))
        except vault_panels.InputError as exc:
            self._send_json(400, {"ok": False, "error": str(exc)})
            return True
        if (spec.get("confirm") or spec.get("danger")) and data.get("confirmed") is not True:
            self._send_json(400, {"ok": False, "error": "confirmation required", "confirm": True})
            return True
        lock = _project_lock(project)
        if not lock.acquire(blocking=False):
            self._send_json(409, {"ok": False, "error": "another action is already running for this project"})
            return True
        job_id = uuid.uuid4().hex[:12]
        timeout = int(spec.get("timeout") or DEFAULT_ACTION_TIMEOUT)
        job = {
            "id": job_id,
            "project": project,
            "panel": panel,
            "action": action_id,
            "label": spec.get("label", action_id),
            "status": "running",
            "started": time.time(),
            "finished": None,
            "exit_code": None,
            "error": None,
            "result": None,
            "inputs": inputs,
            "events": [],
            "events_truncated": False,
        }
        try:
            with _jobs_lock:
                _jobs[job_id] = job
                ids = _panel_jobs.setdefault(f"{project}/{panel}", [])
                ids.append(job_id)
                while len(ids) > MAX_JOBS_PER_PANEL:
                    old = ids.pop(0)
                    _jobs.pop(old, None)
            worker_thread = threading.Thread(
                target=_run_job,
                args=(job_id, project, panel, panel_dir, action_id, inputs, timeout, lock),
                daemon=True,
            )
            worker_thread.start()
        except Exception as exc:  # noqa: BLE001
            try:
                lock.release()
            except RuntimeError:
                pass
            with _jobs_lock:
                _jobs.pop(job_id, None)
            self._send_json(500, {"ok": False, "error": f"failed to start job: {exc}"})
            return True
        self._send_json(202, {
            "ok": True,
            "job_id": job_id,
            "action": action_id,
            "status": "running",
        })
        return True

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
        if "/__api/" in path or path.endswith("/__api"):
            if not self._handle_api_get(path):
                self._send_json(404, {"ok": False, "error": "not found"})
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

    def _handle_dashboard_action(self) -> None:
        data, err = self._read_json()
        if err is not None or data is None:
            self.send_error(400, "Invalid JSON")
            return
        action = str(data.get("action", ""))
        panel = str(data.get("panel", "")).strip("/")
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
        self._send_json(200, {"ok": True, "panel": panel, "action": action})

    def do_POST(self) -> None:
        path = unquote(urlsplit(self.path).path)
        if path == "/__panels/action":
            self._handle_dashboard_action()
            return
        if "/__api/" in path or path.endswith("/__api"):
            if not self._handle_api_post(path):
                self._send_json(404, {"ok": False, "error": "not found"})
            return
        self.send_error(404)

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
        q: queue.Queue = queue.Queue(maxsize=1000)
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
