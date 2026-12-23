# Core cross-project rules

- Keep sources of truth in files, not in chat or GUI editors: edit the source, then sync/verify the target.
- Read before writing: inspect the project's `AGENTS.md`, vault project profile, and the existing code/config first.
- "the vault" means `/home/zddeis/projects/zddeis-AGENTS-Vault`; work on it there whenever the user mentions "the vault", unless they explicitly say otherwise.
- Any MCP added/changed/removed for a project gets a matching `MCPs/<id>/SETUP.md` guide created/updated/removed in the vault + `INDEX.md` updated, unless the user explicitly says not to.
- For anything touching the vault (skills, rules, docs, MCP guides, sections, wiring), load the `agent-vault` skill and follow its workflows.
- Never store secrets, tokens, or credentials in the vault or in project files; use environment variables or existing secure stores and reference them by name.
- Verify changes with the project's own checks/tests/build; for vault changes run `python3 scripts/validate.py`.
- After touching live configuration (OpenCode config, T3 MCP registry, running apps), verify the real behavior, not just the file edit.
