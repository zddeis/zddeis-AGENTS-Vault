# Project documentation bootstrap rule

- When work starts in a project/directory whose vault profile does not exist (`Docs/projects/<Project>.md` or `Docs/projects/<Project>/README.md`), ask the user whether they want project documentation created for this project/directory.
- Ask once per project/session (unless the user later asks about docs); do not create docs without approval.
- If the user says yes: create the minimal profile from `Docs/projects/_TEMPLATE.md` at `Docs/projects/<Project>.md` (single file first; follow `Docs/guides/project-documentation.md`), add the entry under `Docs` → `Projects` in `INDEX.md`, and run `python3 scripts/validate.py`.
- If the user says no: continue without creating documentation; do not ask again in that session.
- If a profile already exists, read it and do not ask.
