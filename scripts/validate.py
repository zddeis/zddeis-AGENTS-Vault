#!/usr/bin/env python3
"""Validate the zddeis-AGENTS-Vault structure, skills, contracts, and wiring."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
MANIFEST = VAULT / "vault.json"

errors: list[str] = []
warnings: list[str] = []


def err(message: str) -> None:
    errors.append(message)


def warn(message: str) -> None:
    warnings.append(message)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None
    data: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def check_existing(path: Path, label: str) -> None:
    if not path.exists():
        err(f"{label} is missing: {path.relative_to(VAULT) if path.is_relative_to(VAULT) else path}")


def main() -> int:
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: cannot read vault.json: {exc}", file=sys.stderr)
        return 1

    for name in ("AGENTS.md", "README.md", "SETUP.md", "INDEX.md", "vault.json", "bootstrap.sh"):
        check_existing(VAULT / name, name)

    for script in ("wire.py", "validate.py", "panels_server.py", "panel_worker.py", "vault_panels.py"):
        check_existing(VAULT / "scripts" / script, f"scripts/{script}")

    sections = manifest.get("sections", {})
    if not isinstance(sections, dict) or not sections:
        err("vault.json: sections must be a non-empty object")

    for name, section in sections.items():
        section_path = VAULT / section.get("path", "")
        if not section_path.is_dir():
            err(f"section {name}: directory missing: {section.get('path')}")
            continue
        contract = section.get("contract")
        if contract:
            contract_file = VAULT / contract.split("#", 1)[0]
            if not contract_file.exists():
                err(f"section {name}: contract file missing: {contract}")
        activation = section.get("activation", "")
        glob = section.get("glob")
        if "instructions" in activation and glob and not list(VAULT.glob(glob)):
            err(f"section {name}: instructions glob matches no files: {glob}")

    rules = sorted((VAULT / "Rules").glob("rule-*.md")) if (VAULT / "Rules").is_dir() else []
    if not rules:
        err("Rules/rule-*.md: no rule files found")

    cross_docs = sorted((VAULT / "Docs" / "cross-project").glob("*.md")) if (VAULT / "Docs" / "cross-project").is_dir() else []
    # Cross-project docs are local-only (gitignored); zero is allowed on a fresh clone.

    guides = sorted((VAULT / "Docs" / "guides").glob("*.md")) if (VAULT / "Docs" / "guides").is_dir() else []
    style_dir = VAULT / "Docs" / "styles"
    style_docs = (
        sorted(p for p in style_dir.glob("*.md") if p.name != "_TEMPLATE.md" and not p.name.startswith("."))
        if style_dir.is_dir()
        else []
    )
    if style_dir.is_dir():
        check_existing(style_dir / "README.md", "Docs/styles/README.md")
        check_existing(style_dir / "_TEMPLATE.md", "Docs/styles/_TEMPLATE.md")
    tools_dir = VAULT / "Docs" / "tools"
    tool_docs = (
        sorted(
            p for p in tools_dir.rglob("*.md")
            if not any(part.startswith(".") for part in p.relative_to(tools_dir).parts)
        )
        if tools_dir.is_dir()
        else []
    )

    projects_dir = VAULT / "Docs" / "projects"
    if not projects_dir.is_dir():
        err("Docs/projects directory is missing")
    else:
        template = manifest.get("conventions", {}).get("project_template", "Docs/projects/_TEMPLATE.md")
        check_existing(VAULT / template, template)
        template_dir = manifest.get("conventions", {}).get("project_template_dir", "Docs/projects/_TEMPLATE")
        check_existing(VAULT / template_dir / "README.md", f"{template_dir}/README.md")

    panels_dir = VAULT / "Panels"
    panel_count = 0
    if panels_dir.is_dir():
        panel_template = manifest.get("conventions", {}).get("panel_template_dir", "Panels/_TEMPLATE")
        check_existing(VAULT / panel_template / "index.html", f"{panel_template}/index.html")
        check_existing(VAULT / panel_template / "data.json", f"{panel_template}/data.json")
        check_existing(VAULT / panel_template / "backend.py", f"{panel_template}/backend.py")

        def check_python_syntax(path: Path) -> None:
            try:
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
            except Exception as exc:  # noqa: BLE001
                err(f"{path.relative_to(VAULT)}: Python syntax error: {exc}")

        template_backend = VAULT / panel_template / "backend.py"
        if template_backend.is_file():
            check_python_syntax(template_backend)
        for project_dir in sorted(panels_dir.iterdir()):
            if not project_dir.is_dir() or project_dir.name.startswith((".", "_")):
                continue
            for panel_dir in sorted(project_dir.iterdir()):
                if not panel_dir.is_dir() or panel_dir.name.startswith("."):
                    continue
                panel_count += 1
                if not (panel_dir / "index.html").is_file():
                    err(f"{panel_dir.relative_to(VAULT)}: missing index.html")
                backend_py = panel_dir / "backend.py"
                if backend_py.is_file():
                    check_python_syntax(backend_py)

    skills_dir = VAULT / "Skills"
    skill_count = 0
    seen: dict[str, Path] = {}
    if not skills_dir.is_dir():
        err("Skills directory is missing")
    else:
        pattern = manifest.get("conventions", {}).get("skill_id_pattern", r"^[a-z0-9]+(-[a-z0-9]+)*$")
        max_len = int(manifest.get("conventions", {}).get("skill_id_max_length", 64))
        id_re = re.compile(pattern)

        def check_skill(skill_dir: Path) -> None:
            skill_md = skill_dir / "SKILL.md"
            rel = skill_md.relative_to(VAULT)
            skill_id = skill_dir.name
            if not id_re.match(skill_id) or len(skill_id) > max_len:
                err(f"{rel}: invalid skill ID '{skill_id}' (use lowercase kebab-case, 1-{max_len} chars)")
            if skill_id in seen:
                err(f"{rel}: duplicate skill ID '{skill_id}' (already at {seen[skill_id].relative_to(VAULT)})")
            else:
                seen[skill_id] = skill_dir
            frontmatter = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            if frontmatter is None:
                err(f"{rel}: missing or malformed YAML frontmatter")
                return
            if not frontmatter.get("name"):
                err(f"{rel}: frontmatter 'name' is missing")
            description = frontmatter.get("description", "")
            if not description:
                err(f"{rel}: frontmatter 'description' is missing")
            elif len(description) > 1024:
                warn(f"{rel}: description is long ({len(description)} chars)")

        def walk_skills(directory: Path, depth: int) -> None:
            for entry in sorted(directory.iterdir()):
                if entry.name.startswith(".") or entry.name == "node_modules":
                    continue
                if entry.is_file() and entry.suffix.lower() == ".md":
                    if directory == skills_dir:
                        err(
                            f"Skills/{entry.name}: markdown files at the skill source root become flat skills; "
                            "move this into Skills/<category>/<id>/SKILL.md or Skills/<id>/SKILL.md"
                        )
                    continue
                if not entry.is_dir():
                    continue
                if (entry / "SKILL.md").is_file():
                    if depth > 6:
                        err(f"{entry.relative_to(VAULT)}: skill is deeper than 6 directories below Skills/ (OpenCode stops searching)")
                    check_skill(entry)
                else:
                    if depth < 6:
                        walk_skills(entry, depth + 1)
                    elif any(not p.name.startswith(".") for p in entry.iterdir()):
                        warn(f"{entry.relative_to(VAULT)}: directory deeper than 6 levels below Skills/ is not scanned")

        walk_skills(skills_dir, 1)
        skill_count = len(seen)
        if not seen:
            err("Skills/: no skills found")

    mcps_dir = VAULT / "MCPs"
    mcp_count = 0
    mcp_paths: list[Path] = []
    if not mcps_dir.is_dir():
        err("MCPs directory is missing")
    else:
        check_existing(mcps_dir / "README.md", "MCPs/README.md")
        mcp_doc = manifest.get("conventions", {}).get("mcp_doc", "SETUP.md")
        for entry in sorted(mcps_dir.iterdir()):
            if entry.is_dir() and not entry.name.startswith((".", "_")):
                mcp_count += 1
                mcp_paths.append(entry / mcp_doc)
                if not (entry / mcp_doc).exists():
                    err(f"MCPs/{entry.name}: missing {mcp_doc}")

    index_path = VAULT / "INDEX.md"
    if index_path.exists():
        index_text = index_path.read_text(encoding="utf-8")
        for rule in rules:
            rel = rule.relative_to(VAULT).as_posix()
            if rel not in index_text:
                err(f"{rel}: not listed in INDEX.md")
        for doc in cross_docs:
            rel = doc.relative_to(VAULT).as_posix()
            if rel not in index_text:
                err(f"{rel}: not listed in INDEX.md")
        for guide in guides:
            rel = guide.relative_to(VAULT).as_posix()
            if rel not in index_text:
                err(f"{rel}: not listed in INDEX.md")
        for doc in style_docs:
            rel = doc.relative_to(VAULT).as_posix()
            if rel not in index_text:
                err(f"{rel}: not listed in INDEX.md")
        for tool_doc in tool_docs:
            rel = tool_doc.relative_to(VAULT).as_posix()
            if rel not in index_text:
                err(f"{rel}: not listed in INDEX.md")
        for skill_dir in seen.values():
            rel = (skill_dir / "SKILL.md").relative_to(VAULT).as_posix()
            if rel not in index_text:
                err(f"{rel}: not listed in INDEX.md")
        for mcp_path in mcp_paths:
            rel = mcp_path.relative_to(VAULT).as_posix()
            if rel not in index_text:
                err(f"{rel}: not listed in INDEX.md")

    wire = subprocess.run(
        [sys.executable, str(VAULT / "scripts" / "wire.py"), "--check"],
        capture_output=True,
        text=True,
    )
    if wire.returncode != 0:
        detail = (wire.stdout + wire.stderr).strip()
        err("global wiring check failed:\n" + "\n".join("  " + line for line in detail.splitlines()))

    if warnings:
        print("Warnings:")
        for item in warnings:
            print(f"  - {item}")
    if errors:
        print("Validation failed:")
        for item in errors:
            print(f"  - {item}")
        return 1

    print(
        f"Validation OK: {len(sections)} sections, {len(rules)} rule files, "
        f"{len(cross_docs)} cross-project docs, {skill_count} skills, "
        f"{mcp_count} MCP guides"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
