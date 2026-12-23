# Panel template

Copy this folder to `Panels/<Project>/<panel>/`:

```text
Panels/<Project>/<panel>/
├── index.html          # self-contained page (edit fallback data + styling)
└── data.json           # live data polled every 5s by index.html
```

- Served by `python3 scripts/panels_server.py`; the server injects an SSE auto-refresh script so opening/changing any file in the panel folder reloads the page automatically.
- `index.html` renders embedded fallback data immediately, then fetches `./data.json` every 5s when served over HTTP and updates the DOM in place (works with the Python server; server reload also triggers on data.json edits).
- Under `file://`, fetch is blocked; the fallback remains visible.
- Keep secrets out of both files. Extra assets go inside the same panel folder with relative paths.
