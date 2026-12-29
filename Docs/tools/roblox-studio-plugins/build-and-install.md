# Roblox Studio Plugin Build & Install

How Roblox Studio plugins are built from project files and installed into Studio on this machine.

## Prerequisites

- **Rokit tool shims:** `rokit` installs `rojo`, `wally`, `wally-package-types`, `stylua`, `selene` into `~/.rokit/bin`.
  - `export PATH="$HOME/.rokit/bin:$PATH"` (scripts add it when present).
  - If tools are missing, run `rokit install` in the plugin project.
- Plugin project files: `default.project.json`, `wally.toml`, `rokit.toml`, `src/`, `Packages/`.
- Studio plugin destination: Vinegar/Wine prefix's `AppData/Local/Roblox/Plugins` (auto-detected by `install.sh`).
- Rojo Studio plugin: install the release `Rojo.rbxm` matching the pinned CLI version into the Studio Plugins folder. `rojo plugin install` fails on Linux with "Your platform is not currently supported"; download `https://github.com/rojo-rbx/rojo/releases/download/v<version>/Rojo.rbxm` (currently v7.7.1) and copy it into the Vinegar Plugins folder.

## Script placement

| Project | `rebuild.sh` | `build.sh` | `install.sh` |
| --- | --- | --- | --- |
| RoadBuilder V2.0 | `./scripts/rebuild.sh` | `./scripts/build.sh` | `./scripts/install.sh` |
| PluginTemplate | `./rebuild.sh` | `./build.sh` | `./install.sh` |

## Full pipeline (`rebuild.sh`)

```sh
./scripts/rebuild.sh               # in RoadBuilder V2.0 (template: ./rebuild.sh)
./scripts/rebuild.sh --no-install  # skip copying into Studio
```

Runs in order:

1. `wally install` — installs package dependencies into `Packages/`
2. `rojo sourcemap default.project.json -o sourcemap.json`
3. `wally-package-types --sourcemap sourcemap.json Packages/`
4. `stylua src` — format
5. `selene src` — lint
6. `./scripts/install.sh` when installing (which builds + copies), otherwise `./scripts/build.sh`

Unknown options fail; `-h`/`--help` prints usage.

## Build only (`build.sh`)

```sh
./scripts/build.sh
```

- Reads `"name"` from `default.project.json` (fails if `rojo` is not on PATH).
- Runs `rojo build default.project.json -o <name>.rbxm` and writes `<name>.rbxm` at the project root.
- RoadBuilder V2.0 output: `RoadBuilder.rbxm`.

## Install (`install.sh`)

```sh
./scripts/install.sh                         # auto-detect Studio Plugins folder
./scripts/install.sh /path/to/Plugins        # explicit destination
ROBLOX_PLUGINS_DIR=/path/to/Plugins ./scripts/install.sh
```

- Runs `build.sh` first, then copies `<name>.rbxm` into the destination (creating it if needed) and prints `Installed <file> -> <dir>`.
- Auto-detection checks flatpak Vinegar prefix first, then `~/.local/share/vinegar/prefixes/studio`, looking for `*/AppData/Local/Roblox`.
- Current destination:
  `/home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/prefixes/studio/drive_c/users/zddeis/AppData/Local/Roblox/Plugins`

## Verify

1. Script outputs `Built <name>.rbxm` and/or `Installed <name>.rbxm -> <plugins_dir>`.
2. Confirm the file exists in the Studio Plugins folder:
   `ls -l "/home/zddeis/.var/app/org.vinegarhq.Vinegar/data/vinegar/prefixes/studio/drive_c/users/zddeis/AppData/Local/Roblox/Plugins/RoadBuilder.rbxm"`
3. Reload the plugin in Roblox Studio and check the Output window for warnings/errors.

## Caveats

- `rojo build --plugin` is not supported under Linux/Wine; use these separate build/install scripts.
- Source of truth is the project's `src/` + `default.project.json`; do not hand-edit the installed `.rbxm` (build overwrites it).
- Read the plugin project's `AGENTS.md` and `docs/` before editing plugin code.
