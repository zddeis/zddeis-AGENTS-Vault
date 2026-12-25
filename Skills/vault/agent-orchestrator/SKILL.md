---
name: Agent Orchestrator
description: Orchestrate work with multiple subagents. When invoked, act as the lead orchestrator and MUST run the Lead -> Workers -> Reviewer -> Integrate/Verify structure: split the user's goal/context into file-scoped tasks, spawn subagents for them, review with a fresh read-only reviewer, integrate, and verify. Use when the user asks to use agents/subagents/swarm or invokes orchestration for a project task.
---

# Agent Orchestrator

When this skill is invoked, **you are the lead orchestrator and you must actually run the Lead → Workers → Reviewer → Integrate/Verify pipeline** — not merely propose it or describe what workers could do.

This skill's invocation is explicit authorization to spawn subagents now. **Start spawning workers in this turn** (after the minimal framing reads below); do not stop at a plan, and do not ask the user again whether to delegate unless the goal is missing/ambiguous or requires dangerous/irreversible choices.

Vault root: `~/projects/zddeis-AGENTS-Vault`

## Read first (minimal, fast)

1. `references/prompts.md` — task contract, worker prompt, reviewer prompt, follow-up prompt, report outline.
2. `Docs/guides/agent-swarm-coordination.md` — roles, ownership, communication, conflict rules.
3. Project context: project path, `AGENTS.md`, `README.md`, vault profile (`Docs/projects/<Project>.md` or folder) if present, relevant docs/entrypoints, and the goal/context the user provided.
4. Your harness's orchestration rules/tools. Use the native delegation mechanism actually available:
   - T3 Code: follow T3 orchestration rules (`orchestrator_capabilities` once before first `delegate_task`, then `delegate_task`; respect worktree/remote rules; never poll).
   - Other harnesses: use the native subagent/delegate/spawn tool actually listed in your toolset.
   - Never invent or pretend a tool exists. If no delegation tool is available, tell the user immediately and state the fallback (single-agent execution) — don't claim workers were spawned.

## Required structure (mandatory)

1. **Lead (you):** frame goal/constraints, split tasks, write contracts, spawn workers, review results, resolve conflicts, update shared index/docs files, run final verification, report.
2. **Workers:** one subagent per independent scoped task, spawned via native delegation with the project path + goal/context excerpt + full task contract. Workers stay inside their write scope; they do not spawn subagents (default).
3. **Reviewer:** a **fresh read-only reviewer subagent** reviews non-trivial work (any code/multi-file/vault change) against acceptance criteria, scope rules, regressions, and secrets/artifacts. Do not skip the reviewer to save time; skip only for read-only Q&A where nothing changed.
4. **Integrate + Verify:** lead collects approved changes, resolves overlaps, updates shared indexes, runs real checks/tests/validation, and reports actual results.

## Workflow

1. **Frame and split (briefly)**
   - Restate the user's goal + constraints in 1–2 sentences (done = what, project path, out-of-scope, no commit/push unless asked).
   - Split into independent, file-scoped, verifiable tasks. Parallelize independent scopes; serialize dependent tasks (worker B starts after A finishes); never give two workers the same files concurrently.
   - When the goal has multiple independent parts, spawn multiple workers in parallel (typically 2–5 useful workers, respecting harness slots/limits).
   - If the task is effectively one indivisible unit, still run the pipeline: spawn one implementation worker + one fresh read-only reviewer; if it is a pure read-only question with no changes, answer directly and state why no workers were needed.
   - Lead owns shared files (README/indexes/vault INDEX); workers own their scoped files.
2. **Spawn workers immediately (this turn)**
   - Write a task contract per task (`references/prompts.md`): `id`, `goal`, `project_path`, `context` excerpt, `read_first`, `write scope`, `do_not_touch`, `depends_on`, `acceptance`, `verify`, `report format`.
   - Spawn each worker with the worker prompt template (role, task ID, project path, context, scope, constraints: no commits/push/deletes/reset/secrets, don't spawn subagents, report exact commands + results).
   - For overlapping/repo-wide git work needing isolation, use the harness's worktree/isolation option when available and allowed; otherwise keep scopes disjoint in the shared workspace.
   - Track task ↔ worker ↔ scope ↔ status. Follow harness waiting rules (no sleep/poll loops; use completion notifications/`next`).
3. **Coordinate while workers run**
   - Handle blockers/questions; unblock within scope or escalate to user when destructive/ambiguous/out of scope.
   - Lead may do only non-conflicting work (planning, checking shared context, writing final verification commands), never edit worker-owned files concurrently.
   - If a worker violates scope or fails verification, send a scoped follow-up or reassign to a new worker.
4. **Review (mandatory for changes)**
   - Spawn a fresh read-only reviewer with the reviewer prompt, task list/acceptance criteria, worker reports/scope summary, and combined diff (or instructions to inspect git diff/current files).
   - Reviewer returns findings: severity, file:line, problem, suggested fix, or "No issues found" + what was verified/risks.
   - Send findings back as targeted fix tasks to a worker; re-run acceptance/verification; spawn a re-review only if changes are substantive or findings were blockers/majors.
5. **Integrate and verify**
   - Lead merges/collects approved edits, resolves conflicts, updates shared indexes/READMEs.
   - Run the project's real build/lint/tests and `python3 scripts/validate.py` if the vault was touched.
   - Inspect `git status`/diff for scope violations, secrets, generated artifacts, unwanted edits; report anything unresolved honestly.
   - Continue to respect user/vault commit rules: never commit/push/publish/release/change repo settings unless the user explicitly asks.
6. **Final report (include actual agent usage)**
   - Structure used: Lead + workers (`task id → owner → scope → status`) + reviewer verdict.
   - What changed/completed, files changed, exact verification commands + actual results, review fixes applied, remaining issues/blockers, and next steps.
   - Never claim an agent ran, a finding was fixed, or a check passed unless it actually happened.

## Rules

- **Use it, don't describe it:** invocation means spawn according to the pipeline; a plan-only response violates this skill.
- **Only the top-level lead spawns agents.** Workers do their own tasks and must not spawn further subagents unless their brief explicitly instructs it (default: no recursive spawning).
- **One writer per shared file:** disjoint write scopes; lead owns shared index/README files.
- **Context travels with every task:** project path + goal/context excerpt + doc paths + constraints + acceptance/verify commands; no secrets/tokens/env values.
- **Reviewer is read-only and fresh**; fixes go to workers.
- **No commit, push, publish, release, delete/reset, or visibility/config changes** unless explicitly asked; tell workers the same.
- Prefer harness-native messaging/results; project-local gitignored `.agents/swarm/` file bus only as a fallback when workers cannot report directly.
- Follow the current harness's delegation/waiting rules (e.g., T3 `orchestrator_capabilities`/`delegate_task`, OpenCode native subagent tool); never fake tool calls or spawn counts.
- Verification is mandatory before finishing; report actual results and honest blockers.
