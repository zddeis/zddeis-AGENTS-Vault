#!/usr/bin/env python3
"""Wire the Agent Vault into the global OpenCode configuration.

Idempotent: replaces only vault-managed entries in `skills` and `instructions`,
preserving every other key and unrelated entry. Creates/repairs the global
`~/.config/opencode/AGENTS.md` symlink. Use --check to verify without writing.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
MANIFEST = VAULT / "vault.json"


def expand(path: str) -> Path:
    return Path(os.path.expanduser(path))


def vault_ref(path: Path) -> str:
    home = Path.home()
    try:
        return "~/" + str(path.resolve().relative_to(home))
    except ValueError:
        return str(path.resolve())


def load_json(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="verify wiring without writing")
    args = ap.parse_args()

    manifest = load_json(MANIFEST)
    wiring = manifest["wiring"]
    config_path = expand(wiring["global_config"])
    agents_path = expand(wiring["agents_symlink"])
    agents_target = (VAULT / wiring["agents_target"]).resolve()

    if config_path.exists():
        try:
            config = load_json(config_path)
        except Exception as exc:  # noqa: BLE001
            print(f"ERROR: could not parse {config_path}: {exc}", file=sys.stderr)
            return 1
    else:
        config = {}

    if not isinstance(config, dict):
        print(f"ERROR: {config_path} must contain a JSON object", file=sys.stderr)
        return 1

    vault_prefix = vault_ref(VAULT)
    prefixes = {str(VAULT.resolve()), vault_prefix}
    vault_names = {"zddeis-AGENTS-Vault", VAULT.name}

    def is_vault_entry(value: object) -> bool:
        if not isinstance(value, str):
            return False
        if any(value == p or value.startswith(p.rstrip("/") + "/") for p in prefixes):
            return True
        # Also replace entries left by an older vault location after a move/clone.
        head = value.split("*", 1)[0].rstrip("/")
        return any(part in vault_names for part in head.replace("\\", "/").split("/"))

    def refs_for(key: str) -> list[str]:
        refs: list[str] = []
        for item in wiring.get(key, []):
            refs.append(f"{vault_prefix.rstrip('/')}/{item.lstrip('/')}")
        return refs

    updated = json.loads(json.dumps(config))
    for key in ("skills", "instructions"):
        existing = updated.get(key, [])
        if not isinstance(existing, list):
            print(f"ERROR: {config_path}: '{key}' must be an array", file=sys.stderr)
            return 1
        kept = [v for v in existing if not is_vault_entry(v)]
        refs = refs_for(key)
        if refs:
            updated[key] = kept + refs
        elif kept:
            updated[key] = kept
        else:
            updated.pop(key, None)

    config_changed = updated != config
    symlink_ok = agents_path.is_symlink() and agents_path.resolve() == agents_target

    if args.check:
        ok = True
        if config_changed:
            print(f"OUT OF DATE: {config_path} needs vault skills/instructions (run scripts/wire.py)")
            ok = False
        if not symlink_ok:
            print(f"OUT OF DATE: {agents_path} is not a symlink to {agents_target} (run scripts/wire.py)")
            ok = False
        if ok:
            print(f"wiring OK: {config_path} and {agents_path}")
        return 0 if ok else 2

    if not symlink_ok:
        agents_path.parent.mkdir(parents=True, exist_ok=True)
        if agents_path.is_symlink():
            agents_path.unlink()
        elif agents_path.exists():
            backup = agents_path.with_name(agents_path.name + ".bak-" + str(int(time.time())))
            shutil.move(str(agents_path), str(backup))
            print(f"Backed up existing {agents_path} -> {backup}")
        agents_path.symlink_to(agents_target)
        print(f"Linked {agents_path} -> {agents_target}")

    if config_changed:
        if config_path.exists():
            backup = config_path.with_name(config_path.name + ".bak")
            shutil.copy2(config_path, backup)
            print(f"Backed up {config_path} -> {backup}")
        config_path.parent.mkdir(parents=True, exist_ok=True)
        mode = (config_path.stat().st_mode & 0o777) if config_path.exists() else 0o600
        tmp = config_path.with_name(config_path.name + ".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(updated, f, indent=2)
            f.write("\n")
        os.chmod(tmp, mode)
        os.replace(tmp, config_path)
        print(f"Updated {config_path}")
        print(f"  skills: {updated.get('skills', [])}")
        print(f"  instructions: {updated.get('instructions', [])}")
    else:
        print(f"Config already wired: {config_path}")

    if symlink_ok and not config_changed:
        print("Nothing to do; vault wiring is up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
