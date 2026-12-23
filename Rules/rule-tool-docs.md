# Tool documentation rule

- Read tool docs only when necessary: if the task/project involves a documented tool (e.g. `Docs/tools/<tool>/`) and the agent determines those docs are relevant to the work. Do not read unrelated tool docs.
- Follow the same pattern as `Rules/rule-tool-docs.md` (never dump every tool doc).
- When needed, read `Docs/tools/<tool>/README.md` and only the relevant topic docs (e.g. `build-and-install.md`) before setup/building/installing/configuring.
- Example: new Roblox Studio plugin project → `Docs/tools/roblox-studio-plugins/README.md` + `build-and-install.md` if relevant to the task.
- Link the matching tool docs from the project profile (`Docs/projects/<Project>.md` or `Docs/projects/<Project>/README.md`).
- If a reusable tool workflow has no doc yet, add it under `Docs/tools/<tool>/` and list it in `INDEX.md`; link it from project profiles instead of duplicating.
