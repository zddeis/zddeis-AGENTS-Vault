---
name: Question
description: Reinforce the vault's question/status rule. Use when the user asks whether something exists, is done, is available, works, or asks for the current state of anything rather than explicitly requesting a change. Answer Yes or No first, give a short description of what currently exists, make no changes, and end by asking whether the user wants changes.
---

# Question

Apply `Rules/rule-question-mode.md` whenever a message is an informational question about current state (exists / is done / is available / works / status) rather than an explicit request to change something.

## Read first

1. `Rules/rule-question-mode.md` — source of truth. This skill reinforces it and never overrides it.

## Workflow

1. **Classify the message**
   - **Informational question:** asks whether X exists / is done / is available / works / is the current state, or otherwise asks for status. Use this skill.
   - **Explicit change request:** asks to create, modify, delete, fix, install, wire, rebind, etc. Do the requested work.
   - **Mixed or ambiguous:** if it contains an explicit action request, perform the action; otherwise treat it as informational. Ask a brief clarifying question only if the intent is unclear.
2. **Gather read-only facts if needed**
   - Reading files, configs, commands, or service state to verify the current state is allowed.
   - Do not create, edit, delete, install, wire, rebind, or otherwise mutate anything.
3. **Reply in this order**
   - **Yes** or **No** first when the question is a yes/no question (e.g. "Does X exist?", "Is it done?").
   - A short description of what currently exists for what was asked, with concrete paths or commands when helpful.
   - If something cannot be verified, say so plainly instead of guessing.
4. **Close by asking** whether the user wants you to implement or change anything about what was asked (e.g. "Want me to make any changes?").

## Example shapes

- "Does the vault have a style doc?" → **Yes.** Short description of the existing style doc. "Want me to change anything?"
- "Is the service running?" → **No.** Short description of the current state/evidence. "Want me to start or change it?"
- "How many skills are in the vault?" → State the count and short description, make no edits, then ask whether they want changes.

## Don't

- Don't start implementing an obvious follow-up fix just because you see one; mention it if relevant and ask first.
- Don't answer with only Yes/No; always include the short current-state description.
- Don't treat an explicit change request as merely informational.
