# Rules

Always-on behavioural rules for every project/session.

## Contract

- One rule per file, named `rule-<topic>.md`.
- Files matching `rule-*.md` are loaded globally via `instructions` (configured in `vault.json` → `scripts/wire.py`).
- Keep rules short and normative (< ~50 lines). Put explanations, examples, and reference material in `Docs/`.
- Do not put this `README.md` content into a `rule-*.md` file unless it really is always-on guidance.
- Changes to existing rule files reload automatically; a newly added or removed `rule-*.md` may need a config reload to take effect.

## Add / change a rule

1. Add or edit `Rules/rule-<topic>.md`.
2. Add/update its entry in `INDEX.md`.
3. Run `python3 scripts/validate.py`.

## Remove a rule

1. Delete `Rules/rule-<topic>.md`.
2. Remove its entry from `INDEX.md`.
3. Check no doc/skill references it (update references if needed).
4. Run `python3 scripts/validate.py`.
