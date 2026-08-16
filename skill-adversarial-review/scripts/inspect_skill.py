#!/usr/bin/env python3
"""Deterministically inspect a Codex Skill package without modifying it."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Finding:
    severity: str
    code: str
    message: str
    path: str | None = None


def read_utf8(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def scalar_from_yaml(text: str, key: str) -> str | None:
    match = re.search(rf"^\s*{re.escape(key)}\s*:\s*(.+?)\s*$", text, re.MULTILINE)
    if not match:
        return None
    value = match.group(1).strip()
    if value in {"|", ">"}:
        return None
    return unquote(value)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Skill directory or SKILL.md path")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return non-zero when warnings are present",
    )
    parser.add_argument("--max-body-lines", type=int, default=500)
    args = parser.parse_args()

    supplied = Path(args.target).expanduser()
    root = supplied.parent if supplied.is_file() else supplied
    root = root.resolve()
    findings: list[Finding] = []

    def add(severity: str, code: str, message: str, path: Path | None = None) -> None:
        display = None
        if path is not None:
            try:
                display = path.resolve().relative_to(root).as_posix()
            except ValueError:
                display = str(path.resolve())
        findings.append(Finding(severity, code, message, display))

    if not root.exists() or not root.is_dir():
        add("error", "target_missing", f"Target directory does not exist: {root}")
        return emit(args, root, findings)

    skill_file = root / "SKILL.md"
    if not skill_file.exists():
        add("error", "skill_md_missing", "Required SKILL.md is missing", skill_file)
        return emit(args, root, findings)

    try:
        text = read_utf8(skill_file)
    except (OSError, UnicodeError) as exc:
        add("error", "skill_md_unreadable", f"Cannot read SKILL.md as UTF-8: {exc}", skill_file)
        return emit(args, root, findings)

    frontmatter_match = re.match(r"\A---\s*\r?\n(.*?)\r?\n---\s*\r?\n", text, re.DOTALL)
    frontmatter = ""
    body = text
    skill_name = None
    description = None

    if not frontmatter_match:
        add("error", "frontmatter_missing", "SKILL.md needs YAML frontmatter", skill_file)
    else:
        frontmatter = frontmatter_match.group(1)
        body = text[frontmatter_match.end() :]
        keys = re.findall(r"^([A-Za-z][A-Za-z0-9_-]*)\s*:", frontmatter, re.MULTILINE)
        extra_keys = sorted(set(keys) - {"name", "description"})
        if extra_keys:
            add(
                "warning",
                "frontmatter_extra_keys",
                f"Frontmatter should contain only name and description; found: {', '.join(extra_keys)}",
                skill_file,
            )
        skill_name = scalar_from_yaml(frontmatter, "name")
        description = scalar_from_yaml(frontmatter, "description")

        if not skill_name:
            add("error", "name_missing", "Frontmatter name is missing or not scalar", skill_file)
        elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill_name):
            add("error", "name_invalid", "Skill name must use lowercase hyphen-case", skill_file)
        elif root.name != skill_name:
            add(
                "error",
                "folder_name_mismatch",
                f"Folder '{root.name}' does not match Skill name '{skill_name}'",
                skill_file,
            )

        if not description:
            add("error", "description_missing", "Frontmatter description is missing or not scalar", skill_file)
        elif "TODO" in description or len(description) < 40:
            add(
                "error",
                "description_incomplete",
                "Description is placeholder-like or too short to define use and trigger context",
                skill_file,
            )

    if "TODO" in body:
        add("warning", "todo_present", "SKILL.md body still contains TODO markers", skill_file)
    body_lines = body.splitlines()
    meaningful = [line for line in body_lines if line.strip() and not line.lstrip().startswith("#")]
    if len(meaningful) < 8:
        add("error", "body_too_thin", "SKILL.md body is too thin to define a reusable workflow", skill_file)
    if len(body_lines) > args.max_body_lines:
        add(
            "warning",
            "body_too_long",
            f"SKILL.md has {len(body_lines)} body lines; prefer progressive disclosure below {args.max_body_lines}",
            skill_file,
        )

    linked_paths: set[str] = set()
    for pattern in (
        r"`((?:references|scripts|assets)/[^`\r\n]+)`",
        r"\]\(((?:references|scripts|assets)/[^)]+)\)",
    ):
        for raw in re.findall(pattern, text):
            normalized = raw.split("#", 1)[0].replace("\\", "/").strip().split()[0]
            linked_paths.add(normalized)
            linked = root / Path(normalized)
            if not linked.exists():
                add("error", "linked_resource_missing", f"Linked resource does not exist: {normalized}", skill_file)

    agents_file = root / "agents" / "openai.yaml"
    if not agents_file.exists():
        add("warning", "openai_yaml_missing", "Recommended agents/openai.yaml is missing", agents_file)
    else:
        try:
            agents_text = read_utf8(agents_file)
            if "TODO" in agents_text:
                add("error", "openai_yaml_todo", "agents/openai.yaml contains TODO", agents_file)
            display_name = scalar_from_yaml(agents_text, "display_name")
            short_description = scalar_from_yaml(agents_text, "short_description")
            default_prompt = scalar_from_yaml(agents_text, "default_prompt")
            if not display_name:
                add("warning", "display_name_missing", "interface.display_name is missing", agents_file)
            if not short_description:
                add("warning", "short_description_missing", "interface.short_description is missing", agents_file)
            elif not 25 <= len(short_description) <= 64:
                add(
                    "warning",
                    "short_description_length",
                    f"short_description length is {len(short_description)}; expected 25-64 characters",
                    agents_file,
                )
            if not default_prompt:
                add("warning", "default_prompt_missing", "interface.default_prompt is missing", agents_file)
            elif skill_name and f"${skill_name}" not in default_prompt:
                add(
                    "warning",
                    "default_prompt_skill_missing",
                    f"default_prompt should explicitly mention ${skill_name}",
                    agents_file,
                )
        except (OSError, UnicodeError) as exc:
            add("error", "openai_yaml_unreadable", f"Cannot read agents/openai.yaml: {exc}", agents_file)

    discouraged = {
        "README.md",
        "CHANGELOG.md",
        "INSTALLATION_GUIDE.md",
        "QUICK_REFERENCE.md",
    }
    for path in root.iterdir():
        if path.is_file() and path.name in discouraged:
            add("warning", "extraneous_document", f"Avoid auxiliary file {path.name}", path)

    resource_files: set[str] = set()
    for directory_name in ("references", "scripts", "assets"):
        directory = root / directory_name
        if not directory.exists():
            continue
        files = [path for path in directory.rglob("*") if path.is_file() and "__pycache__" not in path.parts]
        if not files:
            add("warning", "empty_resource_dir", f"Resource directory is empty: {directory_name}/", directory)
        for path in files:
            relative = path.relative_to(root).as_posix()
            resource_files.add(relative)
            if path.suffix == ".py":
                try:
                    ast.parse(read_utf8(path), filename=str(path))
                except (SyntaxError, UnicodeError, OSError) as exc:
                    add("error", "python_syntax_error", f"Python script cannot be parsed: {exc}", path)

    for relative in sorted(resource_files - linked_paths):
        if relative.startswith(("references/", "scripts/")):
            add(
                "warning",
                "resource_not_routed",
                f"Resource is not directly referenced from SKILL.md: {relative}",
                root / relative,
            )

    add("info", "resolved_target", f"Reviewed resolved target: {root}")
    return emit(args, root, findings)


def emit(args: argparse.Namespace, root: Path, findings: list[Finding]) -> int:
    counts = {
        severity: sum(1 for finding in findings if finding.severity == severity)
        for severity in ("error", "warning", "info")
    }
    if args.json:
        payload = {
            "target": str(root),
            "summary": counts,
            "findings": [asdict(finding) for finding in findings],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for finding in findings:
            location = f" ({finding.path})" if finding.path else ""
            print(f"[{finding.severity.upper()}] {finding.code}: {finding.message}{location}")
        print(
            f"Checked {root}: {counts['error']} error(s), "
            f"{counts['warning']} warning(s), {counts['info']} info item(s)."
        )

    if counts["error"]:
        return 1
    if args.strict and counts["warning"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
