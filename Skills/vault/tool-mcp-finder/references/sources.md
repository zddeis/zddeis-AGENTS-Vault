# Tool & MCP discovery sources and evaluation rubric

## Where to look

### Inside the environment
- Vault `INDEX.md`: `Docs/tools/*`, `MCPs/*/SETUP.md`, `Skills/*`, `Docs/guides/*`.
- Live MCP names (never values/secrets): `~/.config/opencode/opencode.json` / `.jsonc`, project `opencode.json`, T3 project MCP registry.
- Installed commands: `command -v <tool>`, project manifests/lockfiles.

### External research (prefer primary sources)
- Official vendor docs/pricing/API pages for tools/services.
- GitHub repositories — search queries like:
  - `<need> MCP server github`
  - `site:github.com "<need>" mcp`
  - `<vendor name> MCP server`
  - `awesome-mcp-servers <category>` (community lists — treat as discovery only, verify each repo)
- MCP directories/registries (verify current status on the linked repo):
  - `modelcontextprotocol/servers` (reference/official servers)
  - `awesome-mcp-servers` community lists
  - MCP registries/directories such as Smithery, mcp.so, Glama, PulseMCP (directory listings may be stale; confirm repo + latest activity)
- Package/API ecosystems: npm, PyPI, crates.io, Docker Hub/GHCR, official SDK docs.
- For categories with no good MCP: official REST/GraphQL APIs, SDKs, CLIs, or local libraries.

### Example need categories (not exhaustive)
Image/video/audio generation & editing • text/LLM APIs • embeddings/RAG/vector DB • browser automation/scraping • payments/billing • auth/identity • databases/storage • cloud/deploy/hosting • CI/CD/observability • maps/geocoding • email/SMS/notifications • docs/search/knowledge bases • design/UI assets • CAD/3D/game engines • Roblox/Studio tooling • spreadsheets/data pipelines.

## Evaluation rubric

Score or compare candidates on:

1. **Fit** — solves the actual need; works with the user's stack/platform and deployment model.
2. **Availability** — official API/service exists; MCP server exists and is installable? Check repo exists, recent commits/issues, release/version, last activity.
3. **MCP quality** — official vs community; transport (stdio/HTTP); auth flow (API key/OAuth); tool coverage; local vs remote; docs quality; known bugs.
4. **Trust/security** — maintainer/vendor reputation; permissions/data access; where data goes; secrets handling; license; supply-chain risk of running third-party MCP code locally.
5. **Cost** — free tier limits, usage pricing, subscription, hidden costs, rate limits.
6. **Privacy/compliance** — local/offline option vs cloud; data retention/training terms if relevant.
7. **Maintenance & lock-in** — activity, community, open formats, exit/migration path.
8. **Effort** — setup/account/keys required; whether a simpler API/SDK/CLI would do the job without an MCP.

## Output checklist

- [ ] Restated need + assumptions/constraints (1–2 lines)
- [ ] 2–4 ranked options max (primary + alternatives by constraint: local/cheap/enterprise/etc.)
- [ ] For each: what it is (service/API/SDK/MCP), why it fits, watch-outs (cost/license/maintenance/security)
- [ ] MCP availability clearly stated: already available here / installable MCP (source link) / no MCP use API/CLI/SDK
- [ ] Any already-installed/wired tool mentioned instead of redundant suggestion
- [ ] Source links + verify-current-info caveat
- [ ] Offer next step (wire chosen MCP/tool only if user asks)
