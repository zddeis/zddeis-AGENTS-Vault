"""Helper library for interactive panel backends.

Panel backends live at ``Panels/<Project>/<panel>/backend.py`` and import:

    from vault_panels import Context, Number, Select, Text, Toggle, action

Action functions declare their inputs as parameter annotations::

    @action("Seed", confirm=True, danger=True)
    def seed(ctx: Context, count: Number("Count", min=1, max=100, default=5)):
        for i in range(count):
            ctx.run(["php", "artisan", "db:seed"])

Do not use ``from __future__ import annotations`` in ``backend.py``: the input
annotations must be real objects so the worker can inspect them.
"""
from __future__ import annotations

import inspect
import math
import os
import queue
import signal
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable

DEFAULT_ACTION_TIMEOUT = 600
DEFAULT_COMMAND_TIMEOUT = 300
MAX_OUTPUT_LINE = 4000


class PanelError(Exception):
    """Base error raised by panel backend helpers."""


class InputError(PanelError):
    """Invalid or missing panel action input."""


class CommandFailed(PanelError):
    """A command run through Context.run exited with a non-zero code."""

    def __init__(self, message: str, *, argv: list[str] | None = None, exit_code: int | None = None):
        super().__init__(message)
        self.argv = argv or []
        self.exit_code = exit_code


class CommandTimeout(PanelError):
    """A command run through Context.run exceeded its timeout."""


def _number_is_finite(value: float) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


class Input:
    """Base declaration for a panel action input (use the concrete subclasses)."""

    type_name = "input"

    def __init__(self, label: str, *, default: Any = None):
        if not isinstance(label, str) or not label.strip():
            raise PanelError("input label must be a non-empty string")
        self.label = label.strip()
        self.default = default

    def schema(self, input_id: str) -> dict[str, Any]:
        return {
            "id": input_id,
            "type": self.type_name,
            "label": self.label,
            "default": self.default,
        }

    def check(self, value: Any) -> Any:
        raise NotImplementedError


class Number(Input):
    type_name = "number"

    def __init__(
        self,
        label: str,
        *,
        min: float | None = None,
        max: float | None = None,
        step: float | None = None,
        default: float | int | None = None,
    ):
        if min is not None and not _number_is_finite(min):
            raise PanelError(f"Number({label!r}): min must be a finite number")
        if max is not None and not _number_is_finite(max):
            raise PanelError(f"Number({label!r}): max must be a finite number")
        if min is not None and max is not None and min > max:
            raise PanelError(f"Number({label!r}): min cannot be greater than max")
        if step is not None and (not _number_is_finite(step) or step <= 0):
            raise PanelError(f"Number({label!r}): step must be a positive number")
        if default is None:
            default = min if min is not None else 0
        if not _number_is_finite(default):
            raise PanelError(f"Number({label!r}): default must be a finite number")
        if min is not None and default < min:
            raise PanelError(f"Number({label!r}): default is below min")
        if max is not None and default > max:
            raise PanelError(f"Number({label!r}): default is above max")
        super().__init__(label, default=default)
        self.min = min
        self.max = max
        self.step = step

    def schema(self, input_id: str) -> dict[str, Any]:
        data = super().schema(input_id)
        data["min"] = self.min
        data["max"] = self.max
        data["step"] = self.step
        return data

    def check(self, value: Any) -> int | float:
        if not _number_is_finite(value):
            raise InputError(f"{self.label}: must be a number")
        if self.min is not None and value < self.min:
            raise InputError(f"{self.label}: must be >= {self.min}")
        if self.max is not None and value > self.max:
            raise InputError(f"{self.label}: must be <= {self.max}")
        if self.step is not None:
            origin = self.min if self.min is not None else 0
            steps = (value - origin) / self.step
            if abs(steps - round(steps)) > 1e-9:
                raise InputError(f"{self.label}: must be a multiple of {self.step} from {origin}")
        return value


class Toggle(Input):
    type_name = "toggle"

    def __init__(self, label: str, *, default: bool = False):
        if not isinstance(default, bool):
            raise PanelError(f"Toggle({label!r}): default must be True or False")
        super().__init__(label, default=default)

    def check(self, value: Any) -> bool:
        if not isinstance(value, bool):
            raise InputError(f"{self.label}: must be true or false")
        return value


class Text(Input):
    type_name = "text"

    def __init__(
        self,
        label: str,
        *,
        default: str = "",
        placeholder: str = "",
        max_length: int = 500,
    ):
        if not isinstance(default, str):
            raise PanelError(f"Text({label!r}): default must be a string")
        if not isinstance(placeholder, str):
            raise PanelError(f"Text({label!r}): placeholder must be a string")
        if not isinstance(max_length, int) or isinstance(max_length, bool) or max_length < 1:
            raise PanelError(f"Text({label!r}): max_length must be a positive integer")
        if len(default) > max_length:
            raise PanelError(f"Text({label!r}): default is longer than max_length")
        super().__init__(label, default=default)
        self.placeholder = placeholder
        self.max_length = max_length

    def schema(self, input_id: str) -> dict[str, Any]:
        data = super().schema(input_id)
        data["placeholder"] = self.placeholder
        data["max_length"] = self.max_length
        return data

    def check(self, value: Any) -> str:
        if not isinstance(value, str):
            raise InputError(f"{self.label}: must be text")
        if len(value) > self.max_length:
            raise InputError(f"{self.label}: must be at most {self.max_length} characters")
        return value


class Select(Input):
    type_name = "select"

    def __init__(self, label: str, options: list[str], *, default: str | None = None):
        if not isinstance(options, (list, tuple)) or not options:
            raise PanelError(f"Select({label!r}): options must be a non-empty list of strings")
        cleaned: list[str] = []
        for option in options:
            if not isinstance(option, str) or not option:
                raise PanelError(f"Select({label!r}): options must be non-empty strings")
            if option not in cleaned:
                cleaned.append(option)
        if default is None:
            default = cleaned[0]
        if default not in cleaned:
            raise PanelError(f"Select({label!r}): default must be one of the options")
        super().__init__(label, default=default)
        self.options = cleaned

    def schema(self, input_id: str) -> dict[str, Any]:
        data = super().schema(input_id)
        data["options"] = list(self.options)
        return data

    def check(self, value: Any) -> str:
        if not isinstance(value, str) or value not in self.options:
            raise InputError(f"{self.label}: must be one of {', '.join(self.options)}")
        return value


def action(
    label: str | None = None,
    *,
    id: str | None = None,
    description: str = "",
    confirm: bool = False,
    danger: bool = False,
    timeout: int = DEFAULT_ACTION_TIMEOUT,
):
    """Decorate a backend function as an exposed panel action.

    ``id`` defaults to the function name. Set ``confirm=True`` (and/or
    ``danger=True``) for destructive actions; the panel UI and server both
    require explicit confirmation for those.
    """
    if not isinstance(timeout, int) or isinstance(timeout, bool) or timeout < 1:
        raise PanelError("action timeout must be a positive integer")

    def decorate(func: Callable[..., Any]) -> Callable[..., Any]:
        if not callable(func):
            raise PanelError("@action must decorate a function")
        action_id = id or func.__name__
        if not isinstance(action_id, str) or not action_id.strip():
            raise PanelError("action id must be a non-empty string")
        func.__vault_action__ = {
            "id": action_id.strip(),
            "label": (label or func.__name__.replace("_", " ").title()).strip(),
            "description": description or "",
            "confirm": bool(confirm),
            "danger": bool(danger),
            "timeout": int(timeout),
        }
        return func

    return decorate


def action_spec_from_function(func: Callable[..., Any]) -> dict[str, Any]:
    """Build the public action schema from a decorated function signature."""
    meta = getattr(func, "__vault_action__", None)
    if not isinstance(meta, dict):
        raise PanelError(f"{getattr(func, '__name__', func)!r} is not decorated with @action")
    sig = inspect.signature(func)
    inputs: list[dict[str, Any]] = []
    for name, param in sig.parameters.items():
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            raise PanelError(f"action {meta['id']!r}: *args/**kwargs are not supported")
        if name == "ctx":
            continue
        annotation = param.annotation
        if not isinstance(annotation, Input):
            hint = ""
            if isinstance(annotation, str):
                hint = " (do not use `from __future__ import annotations` in backend.py)"
            raise PanelError(
                f"action {meta['id']!r}: parameter {name!r} must be annotated with "
                f"Number(...), Toggle(...), Text(...), or Select(...){hint}"
            )
        inputs.append(annotation.schema(name))
    spec = dict(meta)
    spec["description"] = spec.get("description", "")
    spec["inputs"] = inputs
    return spec


def actions_from_namespace(namespace: dict[str, Any]) -> list[dict[str, Any]]:
    """Collect decorated actions from a backend module namespace in definition order."""
    actions: list[dict[str, Any]] = []
    seen: set[str] = set()
    for obj in namespace.values():
        meta = getattr(obj, "__vault_action__", None)
        if not callable(obj) or not isinstance(meta, dict):
            continue
        spec = action_spec_from_function(obj)
        if spec["id"] in seen:
            raise PanelError(f"duplicate action id: {spec['id']}")
        seen.add(spec["id"])
        actions.append(spec)
    return actions


def action_function_from_namespace(namespace: dict[str, Any], action_id: str) -> Callable[..., Any]:
    """Find the decorated function for an action id."""
    for obj in namespace.values():
        meta = getattr(obj, "__vault_action__", None)
        if callable(obj) and isinstance(meta, dict) and meta.get("id") == action_id:
            return obj
    raise PanelError(f"unknown action: {action_id}")


def _validate_schema_value(spec: dict[str, Any], value: Any) -> Any:
    kind = spec.get("type")
    label = spec.get("label") or spec.get("id") or "input"
    if kind == "number":
        if not _number_is_finite(value):
            raise InputError(f"{label}: must be a number")
        minimum = spec.get("min")
        maximum = spec.get("max")
        step = spec.get("step")
        if minimum is not None and value < minimum:
            raise InputError(f"{label}: must be >= {minimum}")
        if maximum is not None and value > maximum:
            raise InputError(f"{label}: must be <= {maximum}")
        if step is not None:
            origin = minimum if minimum is not None else 0
            steps = (value - origin) / step
            if abs(steps - round(steps)) > 1e-9:
                raise InputError(f"{label}: must be a multiple of {step} from {origin}")
        return value
    if kind == "toggle":
        if not isinstance(value, bool):
            raise InputError(f"{label}: must be true or false")
        return value
    if kind == "text":
        if not isinstance(value, str):
            raise InputError(f"{label}: must be text")
        max_length = spec.get("max_length")
        if isinstance(max_length, int) and len(value) > max_length:
            raise InputError(f"{label}: must be at most {max_length} characters")
        return value
    if kind == "select":
        options = spec.get("options") or []
        if not isinstance(value, str) or value not in options:
            raise InputError(f"{label}: must be one of {', '.join(str(o) for o in options)}")
        return value
    raise InputError(f"{label}: unsupported input type {kind!r}")


def resolve_inputs(action_spec: dict[str, Any], submitted: Any) -> dict[str, Any]:
    """Validate submitted input values against an action schema and fill defaults."""
    if submitted is None:
        submitted = {}
    if not isinstance(submitted, dict):
        raise InputError("inputs must be a JSON object")
    inputs = action_spec.get("inputs") or []
    known = {str(item["id"]) for item in inputs}
    unknown = sorted(set(submitted) - known)
    if unknown:
        raise InputError("unknown input(s): " + ", ".join(unknown))
    resolved: dict[str, Any] = {}
    for item in inputs:
        input_id = str(item["id"])
        if input_id in submitted:
            value = submitted[input_id]
            if value is None:
                raise InputError(f"{item.get('label', input_id)}: value is required")
            resolved[input_id] = _validate_schema_value(item, value)
        else:
            resolved[input_id] = item.get("default")
    return resolved


class Context:
    """Execution context passed to panel action functions."""

    def __init__(
        self,
        *,
        project: str,
        project_root: Path,
        panel_dir: Path,
        action: str,
        emit: Callable[[dict[str, Any]], None],
        default_command_timeout: float = DEFAULT_COMMAND_TIMEOUT,
    ):
        self.project = project
        self.project_root = Path(project_root).resolve()
        self.panel_dir = Path(panel_dir).resolve()
        self.action = action
        self.default_command_timeout = float(default_command_timeout)
        self._emit = emit
        self._active_lock = threading.Lock()
        self._active: set[subprocess.Popen[str]] = set()
        self._command_count = 0

    def log(self, message: Any) -> None:
        """Send a line to the panel's action log."""
        self._emit({"type": "log", "stream": "panel", "line": str(message)[:MAX_OUTPUT_LINE]})

    def run(
        self,
        argv: list[str],
        *,
        cwd: str | os.PathLike[str] | None = None,
        timeout: float | None = None,
        check: bool = True,
        env: dict[str, str] | None = None,
    ) -> int:
        """Run an argv command inside the project root and stream its output.

        ``argv`` must be a non-empty list/tuple of strings. No shell is used;
        if shell syntax is needed, invoke a shell explicitly as argv, e.g.
        ``ctx.run(["bash", "-lc", "..."])`` (trusted backend code only).
        """
        if not isinstance(argv, (list, tuple)) or not argv or not all(isinstance(a, str) for a in argv):
            raise PanelError("ctx.run expects a non-empty list/tuple of string arguments")
        argv_list = [str(a) for a in argv]
        root = self.project_root
        if not root.is_dir():
            raise PanelError(f"project root does not exist: {root}")
        if cwd is None:
            target_cwd = root
        else:
            raw_cwd = Path(os.path.expanduser(str(cwd)))
            target_cwd = (raw_cwd if raw_cwd.is_absolute() else root / raw_cwd).resolve()
        try:
            target_cwd.relative_to(root)
        except ValueError:
            raise PanelError(f"cwd must stay inside project root: {target_cwd}") from None
        if not target_cwd.is_dir():
            raise PanelError(f"working directory does not exist: {target_cwd}")
        cmd_timeout = float(timeout if timeout is not None else self.default_command_timeout)
        if not math.isfinite(cmd_timeout) or cmd_timeout <= 0:
            raise PanelError("command timeout must be a positive number")

        self._command_count += 1
        command_id = self._command_count
        cmd_env = os.environ.copy()
        if env:
            cmd_env.update({str(k): str(v) for k, v in env.items()})
        self._emit({
            "type": "command_start",
            "id": command_id,
            "argv": argv_list,
            "cwd": str(target_cwd),
        })
        started = time.monotonic()
        try:
            proc = subprocess.Popen(
                argv_list,
                cwd=str(target_cwd),
                env=cmd_env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                encoding="utf-8",
                errors="replace",
                start_new_session=True,
            )
        except OSError as exc:
            self._emit({
                "type": "command_end",
                "id": command_id,
                "exit_code": None,
                "duration": round(time.monotonic() - started, 3),
                "timed_out": False,
                "spawn_error": str(exc),
            })
            raise PanelError(f"failed to start command {argv_list[0]!r}: {exc}") from exc

        with self._active_lock:
            self._active.add(proc)
        lines: queue.Queue[tuple[str, str]] = queue.Queue()

        def pump(stream_name: str, stream: Any) -> None:
            try:
                for raw_line in stream:
                    line = raw_line.rstrip("\r\n")
                    if len(line) > MAX_OUTPUT_LINE:
                        line = line[:MAX_OUTPUT_LINE] + "…"
                    lines.put((stream_name, line))
            except Exception:
                pass
            finally:
                try:
                    stream.close()
                except Exception:
                    pass

        threads = [
            threading.Thread(target=pump, args=("stdout", proc.stdout), daemon=True),
            threading.Thread(target=pump, args=("stderr", proc.stderr), daemon=True),
        ]
        for thread in threads:
            thread.start()

        timed_out = False
        try:
            while True:
                if time.monotonic() - started > cmd_timeout:
                    timed_out = True
                    _kill_process_tree(proc)
                while True:
                    try:
                        stream_name, line = lines.get_nowait()
                    except queue.Empty:
                        break
                    self._emit({
                        "type": "log",
                        "stream": stream_name,
                        "line": line,
                        "command_id": command_id,
                    })
                if proc.poll() is not None:
                    break
                if timed_out:
                    break
                time.sleep(0.05)
            # Drain any remaining output lines.
            drain_deadline = time.monotonic() + 1.0
            while time.monotonic() < drain_deadline:
                try:
                    stream_name, line = lines.get(timeout=0.05)
                except queue.Empty:
                    if all(not t.is_alive() for t in threads):
                        break
                    continue
                self._emit({
                    "type": "log",
                    "stream": stream_name,
                    "line": line,
                    "command_id": command_id,
                })
            if not timed_out:
                try:
                    exit_code = proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    _kill_process_tree(proc)
                    exit_code = proc.wait(timeout=5)
            else:
                exit_code = proc.wait(timeout=5)
        except BaseException:
            _kill_process_tree(proc)
            raise
        finally:
            with self._active_lock:
                self._active.discard(proc)
            for thread in threads:
                thread.join(timeout=1)

        duration = round(time.monotonic() - started, 3)
        self._emit({
            "type": "command_end",
            "id": command_id,
            "exit_code": exit_code,
            "duration": duration,
            "timed_out": timed_out,
        })
        if timed_out:
            raise CommandTimeout(f"command timed out after {cmd_timeout:g}s: {argv_list[0]}")
        if check and exit_code != 0:
            raise CommandFailed(
                f"command failed with exit code {exit_code}: {argv_list[0]}",
                argv=argv_list,
                exit_code=exit_code,
            )
        return exit_code

    def terminate_children(self) -> None:
        """Terminate any commands currently running (used by the worker on shutdown)."""
        with self._active_lock:
            procs = list(self._active)
        for proc in procs:
            _kill_process_tree(proc, grace=0.5)


def _kill_process_tree(proc: subprocess.Popen[str], grace: float = 2.0) -> None:
    if proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            proc.terminate()
        except OSError:
            pass
    try:
        proc.wait(timeout=grace)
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
        proc.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        pass
