#!/usr/bin/env python3
"""Worker subprocess for interactive panel backends.

Launched by ``scripts/panels_server.py``; not meant to be run directly:

    panel_worker.py schema <panel_dir>
    panel_worker.py run <panel_dir> <action_id>   # reads {"inputs": {...}} on stdin

Events for ``run`` are written as newline-delimited JSON to stdout. Any print
calls inside backend.py / action code go to stderr so they cannot corrupt the
event stream.
"""
from __future__ import annotations

import importlib.util
import inspect
import json
import os
import signal
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
VAULT_DIR = SCRIPTS_DIR.parent
PANELS_DIR = (VAULT_DIR / "Panels").resolve()
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import vault_panels  # noqa: E402
from vault_panels import (  # noqa: E402
    CommandFailed,
    CommandTimeout,
    Context,
    PanelError,
    action_function_from_namespace,
    actions_from_namespace,
    resolve_inputs,
)

_ACTIVE_CTX: Context | None = None


def _capture_stdout():
    """Reserve the real stdout for protocol messages; redirect prints to stderr."""
    real_fd = os.dup(1)
    os.dup2(2, 1)
    return os.fdopen(real_fd, "w", encoding="utf-8", buffering=1)


def _panel_info(panel_dir_arg: str) -> tuple[str, str, Path]:
    panel_dir = Path(panel_dir_arg).resolve()
    try:
        rel = panel_dir.relative_to(PANELS_DIR)
    except ValueError:
        raise PanelError(f"panel directory is outside Panels/: {panel_dir_arg}") from None
    parts = rel.parts
    if len(parts) != 2:
        raise PanelError("panel directory must be Panels/<Project>/<panel>")
    project, panel = parts
    if project.startswith((".", "_")) or panel.startswith((".", "_")):
        raise PanelError("invalid panel path")
    return project, panel, panel_dir


def _load_backend(panel_dir: Path, project: str, panel: str):
    backend_path = panel_dir / "backend.py"
    if not backend_path.is_file():
        raise PanelError(f"backend.py not found in {panel_dir.name}")
    if str(panel_dir) not in sys.path:
        sys.path.insert(0, str(panel_dir))
    module_name = f"_vault_panel_backend_{project}_{panel}".replace("-", "_")
    spec = importlib.util.spec_from_file_location(module_name, backend_path)
    if spec is None or spec.loader is None:
        raise PanelError(f"could not load backend.py for {project}/{panel}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _project_root(module: Any, project: str) -> Path:
    raw = getattr(module, "PROJECT_ROOT", None)
    if raw is None or str(raw).strip() == "":
        return (Path.home() / "projects" / project).resolve()
    path = Path(os.path.expanduser(str(raw)))
    if not path.is_absolute():
        path = Path.home() / "projects" / path
    return path.resolve()


def _install_signal_handlers() -> None:
    def handler(signum: int, _frame: Any) -> None:
        ctx = _ACTIVE_CTX
        if ctx is not None:
            try:
                ctx.terminate_children()
            except Exception:
                pass
        os._exit(143 if signum == signal.SIGTERM else 130)

    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            signal.signal(sig, handler)
        except (ValueError, OSError):
            pass


def cmd_schema(panel_dir_arg: str) -> int:
    out = _capture_stdout()
    info: dict[str, Any] = {
        "project": "",
        "panel": "",
        "backend_exists": False,
        "project_root": None,
        "project_root_exists": False,
        "actions": [],
        "error": None,
    }
    try:
        project, panel, panel_dir = _panel_info(panel_dir_arg)
        info["project"] = project
        info["panel"] = panel
        backend = panel_dir / "backend.py"
        info["backend_exists"] = backend.is_file()
        if backend.is_file():
            module = _load_backend(panel_dir, project, panel)
            root = _project_root(module, project)
            info["project_root"] = str(root)
            info["project_root_exists"] = root.is_dir()
            info["actions"] = actions_from_namespace(vars(module))
    except Exception as exc:  # noqa: BLE001
        info["error"] = f"{type(exc).__name__}: {exc}"
    out.write(json.dumps(info, ensure_ascii=False) + "\n")
    out.flush()
    return 0


def cmd_run(panel_dir_arg: str, action_id: str) -> int:
    global _ACTIVE_CTX
    out = _capture_stdout()
    emit_lock = threading.Lock()

    def emit(event: dict[str, Any]) -> None:
        event.setdefault("ts", round(time.time(), 3))
        line = json.dumps(event, ensure_ascii=False)
        with emit_lock:
            try:
                out.write(line + "\n")
                out.flush()
            except OSError:
                pass

    _install_signal_handlers()
    emit({"type": "started", "action": action_id})
    started = time.monotonic()
    try:
        project, panel, panel_dir = _panel_info(panel_dir_arg)
        module = _load_backend(panel_dir, project, panel)
        namespace = vars(module)
        specs = {spec["id"]: spec for spec in actions_from_namespace(namespace)}
        if action_id not in specs:
            raise PanelError(f"unknown action: {action_id}")
        spec = specs[action_id]
        func = action_function_from_namespace(namespace, action_id)
        raw_text = sys.stdin.read()
        try:
            payload = json.loads(raw_text) if raw_text.strip() else {}
        except Exception:
            raise PanelError("invalid input payload JSON") from None
        if not isinstance(payload, dict):
            raise PanelError("input payload must be a JSON object")
        values = resolve_inputs(spec, payload.get("inputs") or {})
        root = _project_root(module, project)
        ctx = Context(
            project=project,
            project_root=root,
            panel_dir=panel_dir,
            action=action_id,
            emit=emit,
            default_command_timeout=max(1, min(300, int(spec.get("timeout") or 300))),
        )
        _ACTIVE_CTX = ctx
        kwargs: dict[str, Any] = dict(values)
        if "ctx" in inspect.signature(func).parameters:
            kwargs["ctx"] = ctx
        return_value = func(**kwargs)
        try:
            json.dumps(return_value)
            safe_result = return_value
        except Exception:
            safe_result = str(return_value)
        emit({
            "type": "result",
            "status": "success",
            "action": action_id,
            "exit_code": 0,
            "duration": round(time.monotonic() - started, 3),
            "result": safe_result,
        })
        return 0
    except CommandFailed as exc:
        emit({
            "type": "result",
            "status": "failed",
            "action": action_id,
            "exit_code": exc.exit_code,
            "duration": round(time.monotonic() - started, 3),
            "error": str(exc),
        })
        return 0
    except CommandTimeout as exc:
        emit({
            "type": "result",
            "status": "failed",
            "action": action_id,
            "timed_out": True,
            "duration": round(time.monotonic() - started, 3),
            "error": str(exc),
        })
        return 0
    except PanelError as exc:
        emit({
            "type": "result",
            "status": "error",
            "action": action_id,
            "duration": round(time.monotonic() - started, 3),
            "error": str(exc),
        })
        return 0
    except Exception as exc:  # noqa: BLE001
        tb = traceback.format_exc(limit=8)
        emit({
            "type": "result",
            "status": "error",
            "action": action_id,
            "duration": round(time.monotonic() - started, 3),
            "error": f"{type(exc).__name__}: {exc}",
            "traceback": tb[-4000:],
        })
        return 0
    finally:
        _ACTIVE_CTX = None


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[1] == "schema":
        return cmd_schema(argv[2])
    if len(argv) >= 4 and argv[1] == "run":
        return cmd_run(argv[2], argv[3])
    print("usage: panel_worker.py schema <panel_dir> | run <panel_dir> <action_id>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
