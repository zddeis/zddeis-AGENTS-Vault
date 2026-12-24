# Panel template

Copy this folder to `Panels/<Project>/<panel>/`:

```text
Panels/<Project>/<panel>/
├── index.html          # self-contained page (edit fallback data + styling)
├── data.json           # live data polled every 5s by index.html
└── backend.py          # optional interactive actions (Python backend)
```

- Served by `python3 scripts/panels_server.py`; the server injects an SSE auto-refresh script plus `window.vault` API client so opening/changing any file in the panel folder reloads the page automatically.
- `index.html` renders embedded fallback data immediately, then fetches `./data.json` every 5s when served over HTTP and updates the DOM in place (works with the Python server; server reload also triggers on data.json edits).
- **Actions:** when `backend.py` exists, the server exposes `./__api/actions` and the injected `window.vault` client (`actions()`, `invoke(actionId, inputs, {confirmed})`, `jobs()`, `job(id)`, `onEvent(fn)`). The template's Actions section renders buttons + inputs from `backend.py` decorators and shows live logs. Delete `backend.py` (or ignore the hidden section) for a read-only panel. See `Panels/README.md` for the full backend contract.
- Under `file://`, fetch is blocked; the fallback remains visible and actions stay hidden.
- Keep secrets out of all files. Extra assets go inside the same panel folder with relative paths.
