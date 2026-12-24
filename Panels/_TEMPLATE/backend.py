"""Optional interactive backend for this panel.

The vault server discovers this file as ``Panels/<Project>/<panel>/backend.py``,
exposes decorated actions at ``/<Project>/<panel>/__api/actions`` and runs them
in an isolated worker when the panel calls ``vault.invoke(actionId, inputs)``.

Copy this template into a real project's panel and replace the demo actions.
Do NOT add ``from __future__ import annotations`` here: input annotations must
be real objects for the worker to inspect.
"""

from vault_panels import Context, Number, Text, Toggle, action

# Default project root: ~/projects/<Project> (from the panel folder name).
# Override with an absolute path or ~ path if the project lives elsewhere:
# PROJECT_ROOT = "~/projects/MyApp"


@action("Run demo", description="Replace with a real project command.")
def demo(
    ctx: Context,
    message: Text("Message", default="hello", placeholder="text to echo"),
    repeat: Number("Repeat", min=1, max=10, default=1),
    loud: Toggle("Uppercase", default=False),
):
    for i in range(repeat):
        text = message.upper() if loud else message
        ctx.log(f"run {i + 1}/{repeat}")
        ctx.run(["echo", text])


@action("Reset demo", confirm=True, danger=True, description="Shows confirmation/danger handling.")
def reset_demo(ctx: Context):
    ctx.log("Replace this demo action with a real destructive command (with confirmation).")
