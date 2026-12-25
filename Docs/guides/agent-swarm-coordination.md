# Agent Swarm Coordination Guide

Guide for running multiple agents on one project while sharing the vault (`Docs/projects/<Project>/`) and project workspace.

> Runnable skill: invoke `agent-orchestrator` (`Skills/vault/agent-orchestrator/SKILL.md`) to enforce the Lead → Workers → Reviewer → Integrate/Verify pipeline with per-task prompts (`references/prompts.md`).

## Principles

- Prefer **harness-native messaging** (T3 `delegate_task` / child reports / shared thread / `task_status`) for live coordination. Files are fallback, not the default bus.
- Vault project docs are **durable shared knowledge**. Ephemeral chatter, claims, and locks stay in a project-local gitignored dir (`.agents/swarm/`), never in the vault.
- **One writer per shared file at a time.** Split large docs by subsystem so workers edit different files.
- A **lead/orchestrator** owns planning, task assignment, integration, and shared index files (`README.md`, `INDEX.md`, decision indexes).
- No secrets/tokens in swarm files or messages. No destructive actions (delete/move/reset/force push) without lead approval.
- Verify before handoff; report actual results, not assumptions.

## Roles

- **Lead / orchestrator:** reads project profile and vault `INDEX.md`, splits tasks, assigns owners, picks communication channel, integrates results, updates project `README.md`/vault `INDEX.md`, runs final validation/commit.
- **Worker:** claims task, reads required docs, edits only owned scope, reports status/blockers/results with verification.
- **Reviewer (optional):** read-only verification of a worker's change before lead integrates.

## Communication channels

1. **Preferred — harness-native:** parent/child messages, T3 `delegate_task` results, thread messages, shared task status. No custom files needed when agents can message the lead.
2. **Fallback — file bus** (only for agents that cannot message directly; project-local, gitignored):

```text
<project>/.agents/swarm/          # add to project .gitignore; never commit
├── tasks/
│   └── <task-id>.md              # atomic claim via O_EXCL/mkdir/replace
├── messages/
│   └── <timestamp>-<agent>.md    # one file per message (append-only/immutable)
└── locks/
    └── <path-slug>.lock/         # atomic mkdir; owner info inside
```

Message format:

```markdown
---
from: worker-a
to: lead            # or all
task: <task-id>
time: 2026-01-01T12:00:00Z
type: status        # claim | status | question | blocked | result | handoff
---
<what changed, files, verification, blockers, next step>
```

Task file: `id`, `owner`, `status` (`claimed|in_progress|blocked|done`), `scope` (files/dirs allowed), `depends_on`, `acceptance`.

Locks: acquire with atomic `mkdir locks/<slug>.lock` (write `owner` + timestamp inside); release by removing directory. Stale locks are cleaned only by the lead. Never force-overwrite another agent's work.

## Project documentation ownership

- Personal project docs live at `Docs/projects/<Project>/` and are **not version-controlled by the vault** (gitignored), so locks/ownership matter.
- Lead owns: `Docs/projects/<Project>/README.md`, `docs/` index files, and vault `INDEX.md` entries.
- Workers own specific topic files: `architecture/<subsystem>.md`, `reference/<topic>.md`, `how-to/<task>.md`, `runbooks/<task>.md`, etc.
- Adding a new doc file: worker creates uniquely named file in its scope; lead adds the link to `README.md`/index (or worker sends handoff request).
- Decision records (`decisions/NNNN-<slug>.md`): numbers allocated by lead; immutable once accepted — supersede, don't edit.
- Editing a shared file: acquire lock → read current content → minimal edit → atomic write (temp + rename) → release lock → report.

## Swarm workflow

1. **Lead setup:** read project profile/`AGENTS.md`, choose channel (harness messaging first), split tasks with explicit file scopes, assign owners, prepare `.agents/swarm/` only if fallback is needed.
2. **Claim:** worker claims task atomically before starting; reads relevant vault docs and conventions.
3. **Work:** stay in scope; one writer per file; update docs only for actual changes; message lead on blockers/questions immediately with options.
4. **Handoff/result:** report files changed, short summary, verification commands/results, unresolved items/next steps.
5. **Integrate:** lead reviews diffs, serializes overlapping edits, updates shared indexes/README, runs project tests/build and (if vault touched) `python3 scripts/validate.py`, then commits if asked.

## Conflict and failure handling

- Two agents need the same file: serialize via lock or split the file by subsystem; lead decides priority.
- Lock exists: wait/ask lead; do not delete another owner's lock unless lead confirms it is stale.
- Concurrent edits conflict: re-read latest, report to lead; lead merges/chooses; never overwrite blindly.
- Git worktrees/branches (if project uses git): one worktree/branch per worker; lead merges. Vault personal docs remain on shared fs, so still use ownership/locks.
- Pause and report when: task ambiguous, destructive action needed, credentials/secrets required, repeated verification failure, or scope overlap.

## Checklist

- **Before:** project profile read, task scopes/owners assigned, channel chosen, `.agents/swarm/` gitignored if used.
- **During:** claim first, lock shared files, read before write, concise status only when meaningful.
- **After:** verification reported, handoff sent, lead integrated, stale locks/tasks cleaned, vault validated if touched.
