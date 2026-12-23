# Roblox Studio Plugins — Tooling

Shared tool documentation for building and installing Roblox Studio plugins from source on this machine (Rojo + Wally + Rokit + stylua + selene).

## Locations

- **RoadBuilder V2.0 plugin workspace:** `/home/zddeis/Documents/Vinegar/Plugins/RoadBuilder V2.0`
  - Git repo; read its `AGENTS.md` and `docs/README.md` before editing.
  - Scripts live in `scripts/`; output artifact is `RoadBuilder.rbxm` at the project root.
- **Plugin template:** `/home/zddeis/Documents/Vinegar/Plugins/PluginTemplate`
  - Template project for new plugins; same stack (React-Lua via `jsdotlua/react`, `jsdotlua/react-roblox`; no Roact). Scripts live at the root.
- **Studio Plugins folder (installed plugins):**
  `/home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/prefixes/studio/drive_c/users/zddeis/AppData/Local/Roblox/Plugins`
  - Currently contains installed `RoadBuilder.rbxm` (plus other Studio plugins).
  - `install.sh` auto-detects the Vinegar/Wine prefix (flatpak path first, native fallback `~/.local/share/vinegar/prefixes/studio`).
- **Running Studio:** under Vinegar/Wine. `rojo build --plugin` cannot locate the plugins folder here, so build and install are separate scripts.

## Workflow

Detailed commands and pipeline: [build-and-install.md](build-and-install.md).

Quick reference (RoadBuilder V2.0):

```sh
export PATH="$HOME/.rokit/bin:$PATH"
cd "/home/zddeis/Documents/Vinegar/Plugins/RoadBuilder V2.0"
./scripts/rebuild.sh              # full pipeline + install into Studio
./scripts/rebuild.sh --no-install # full pipeline without copying to Studio
./scripts/build.sh                # build RoadBuilder.rbxm only
./scripts/install.sh              # build + copy into Studio Plugins
```

PluginTemplate uses the same scripts at the project root (`./rebuild.sh`, `./build.sh`, `./install.sh`).

## Related project docs

- RoadBuilder V2.0 `AGENTS.md` and `docs/development.md` (inside the plugin workspace) hold project-specific rules.
