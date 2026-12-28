# Project Documentation Guide

Personal project docs live under `Docs/projects/`. **There is no intended structure and there are no documentation tiers.** Organize docs however fits the project, and reorganize freely as the content changes.

## Core rules

- **Location:** `Docs/projects/<Project>.md` (single file) or `Docs/projects/<Project>/` (folder of Markdown files and subfolders). The name matches the project folder name.
- **No required layout:** no required file names, folders, entry file, or template. Do not create empty folders/files just to look like an example. A folder may contain a `README.md` or any other Markdown files; a single file can stay a single file.
- **No tiers:** there is no L0/L1/L2, small/medium/large, scale level, or promotion ladder. Change layout whenever it helps.
- **Easy to navigate:** give readers/agents a clear way to find key facts; use headings, links, or an index file when useful. Split or merge files when it improves clarity/scannability; don't split for its own sake.
- **One source of truth:** link instead of duplicating; one fact lives in one place; fix stale/conflicting info.
- **Accuracy over volume:** record real paths, status, commands, and gotchas; verify against the project. Mark generated content clearly and record how to regenerate it.
- **Local-only:** personal docs and templates are local-only/gitignored in the vault; templates stay tracked.
- **Optional starters:** `Docs/projects/_TEMPLATE.md` and `Docs/projects/_TEMPLATE/README.md` are optional starting points, not requirements — copy, modify, or ignore them.

## How docs are discovered

- The vault dashboard/docs viewer discovers both `Docs/projects/<Project>.md` and any Markdown files under `Docs/projects/<Project>/`.
- In a folder profile, `README.md` (if present) is opened first; otherwise the first Markdown file is used.
- To auto-load docs in a project's `opencode.json`, add the single file or a glob/list of files to `instructions`; prefer a small entry file rather than loading an entire doc tree.

## Writing project docs

Cover what is useful for working on the project — for example identity/status/purpose, stack, run/test/build commands, conventions/gotchas, vault usage (skills, styles, tool docs, MCPs), and links to deeper notes. These are content prompts, not a required outline or file layout.

Use your own topic files/folders whenever they make sense (or a single file when they don't). No particular filename, folder name, or document format is required.

## Adoption checklist

1. Follow `Rules/rule-project-docs.md` (ask before creating docs; create once approved).
2. Start with a single file or folder — whichever fits the content. Use `_TEMPLATE.md`/`_TEMPLATE/README.md` only if helpful.
3. Organize files however makes sense; keep links working and facts accurate.
4. Keep personal profiles local-only; update `INDEX.md` per `rule-project-docs.md`.
5. Run `python3 scripts/validate.py`.
6. Multi-agent/swarm work on shared docs: see `Docs/guides/agent-swarm-coordination.md`.
7. Docs work: use `docs-import` (bring source docs into the vault in any layout), `docs-review` (audit accuracy/usefulness/navigation), `docs-promote` (restructure/expand when the current layout stops fitting), `docs-refactor` (cleanup/accuracy/links). All are tier-free and structure-free.
