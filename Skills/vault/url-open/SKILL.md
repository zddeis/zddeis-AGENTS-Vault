---
name: URL Open
description: Open a desired URL in the user's default browser from the shell with xdg-open (detached so it does not block the agent). Use when the user asks to open, launch, or trigger a URL/page/site on their machine.
---

# URL Open

Open an `http(s)` URL in the user's default desktop browser using `xdg-open`.

## Workflow

1. **Validate the URL** — accept only `http://` or `https://` (e.g. `http://127.0.0.1:8787/`). Reject empty values, spaces/control chars, or other schemes unless the user explicitly asks for them.
2. **Check the opener** — `command -v xdg-open` must exist; if missing, report it (do not silently install anything).
3. **Launch detached** so the shell call returns immediately and closing the terminal doesn't kill the browser:

   ```sh
   nohup xdg-open 'URL' >/dev/null 2>&1 &
   ```

   - Always single-quote the URL literally (or pass as a positional arg) — never interpolate untrusted text into the shell.
   - Do not use `eval` or build the command by concatenation.
4. **Verify/report** — if `xdg-open` exits immediately with non-zero before detaching, surface stderr and report the failure. Otherwise report the URL opened (e.g. "Opened http://127.0.0.1:8787/ in the default browser").

## Rules

- Only local machine browser actions; never send URLs/tokens anywhere else.
- Strip or refuse credentials/tokens embedded in URLs when reporting back.
- Do not install packages or change default-browser settings without asking.
- No git commits or vault changes are needed for this skill's normal use.
