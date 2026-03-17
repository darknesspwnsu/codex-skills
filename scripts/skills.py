#!/usr/bin/env python3
"""Generic skill-pack CLI: list, install, and validate skills."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import sys

from skilllib import default_repo_root, discover_skill_dirs, parse_frontmatter, skills_root


REQUIRED_FRONTMATTER_KEYS = ("name", "description")
REQUIRED_INTERFACE_KEYS = ("display_name", "short_description", "default_prompt")


def _default_dest() -> Path:
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
    return codex_home / "skills"


def _resolve_repo_root(raw_root: str) -> Path:
    return Path(raw_root).expanduser().resolve()


def _skill_map(repo_root: Path) -> dict[str, Path]:
    return {path.name: path for path in discover_skill_dirs(repo_root)}


def _resolve_selected_skills(requested: list[str], available: dict[str, Path]) -> list[str]:
    if not available:
        raise ValueError("No skills found under skills/.")

    if not requested:
        requested = ["all"]

    if requested == ["all"]:
        return sorted(available)

    if "all" in requested:
        raise ValueError("Use --skills all by itself, or provide explicit skill names.")

    selected: list[str] = []
    unknown: list[str] = []
    seen: set[str] = set()
    for skill_name in requested:
        if skill_name in seen:
            continue
        seen.add(skill_name)
        if skill_name not in available:
            unknown.append(skill_name)
            continue
        selected.append(skill_name)

    if unknown:
        known = ", ".join(sorted(available))
        raise ValueError(f"Unknown skills: {', '.join(sorted(unknown))}. Available: {known}")

    return selected


def _remove_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def _validate_openai_yaml(openai_yaml: Path) -> list[str]:
    errors: list[str] = []
    text = openai_yaml.read_text(encoding="utf-8")

    if not re.search(r"(?m)^interface:\s*$", text):
        errors.append("missing top-level `interface:` block")
    if not re.search(r"(?m)^policy:\s*$", text):
        errors.append("missing top-level `policy:` block")

    for key in REQUIRED_INTERFACE_KEYS:
        pattern = rf"(?m)^[ \t]+{re.escape(key)}\s*:\s*.+$"
        if not re.search(pattern, text):
            errors.append(f"missing `interface.{key}`")

    if not re.search(r"(?m)^[ \t]+allow_implicit_invocation\s*:\s*(true|false)\s*$", text):
        errors.append("missing `policy.allow_implicit_invocation: true|false`")

    return errors


def _validate_skill_dir(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"

    if not skill_md.is_file():
        errors.append("missing required file SKILL.md")
    else:
        frontmatter, frontmatter_error = parse_frontmatter(skill_md)
        if frontmatter_error:
            errors.append(frontmatter_error)
        else:
            for key in REQUIRED_FRONTMATTER_KEYS:
                if not frontmatter.get(key, "").strip():
                    errors.append(f"frontmatter missing required key `{key}`")

    agents_dir = skill_dir / "agents"
    openai_yaml = agents_dir / "openai.yaml"
    if agents_dir.exists() and not openai_yaml.is_file():
        errors.append("agents/ exists but agents/openai.yaml is missing")
    if openai_yaml.is_file():
        errors.extend(_validate_openai_yaml(openai_yaml))

    return errors


def cmd_list(args: argparse.Namespace) -> int:
    repo_root = _resolve_repo_root(args.root)
    skills = sorted(_skill_map(repo_root))

    if not skills:
        print("No skills found.")
        return 0

    for skill_name in skills:
        skill_md = repo_root / "skills" / skill_name / "SKILL.md"
        description = ""
        if skill_md.is_file():
            frontmatter, _ = parse_frontmatter(skill_md)
            description = frontmatter.get("description", "").strip()
        print(f"{skill_name}\t{description}")

    return 0


def cmd_install(args: argparse.Namespace) -> int:
    repo_root = _resolve_repo_root(args.root)
    available = _skill_map(repo_root)
    selected = _resolve_selected_skills(args.skills, available)
    dest = Path(args.dest).expanduser().resolve()

    if args.dry_run:
        print(f"DRY-RUN install to {dest}")
    else:
        dest.mkdir(parents=True, exist_ok=True)

    for skill_name in selected:
        source = available[skill_name].resolve()
        target = dest / skill_name

        action = "Installing"
        if target.exists() or target.is_symlink():
            action = "Replacing"

        if args.dry_run:
            print(f"[dry-run] {action} {skill_name}: {source} -> {target} ({args.method})")
            continue

        if target.exists() or target.is_symlink():
            _remove_path(target)

        if args.method == "copy":
            shutil.copytree(source, target, symlinks=True)
        else:
            target.symlink_to(source)

        print(f"{action} {skill_name}: {source} -> {target} ({args.method})")

    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    repo_root = _resolve_repo_root(args.root)
    skills_path = skills_root(repo_root)
    available = _skill_map(repo_root)

    if not skills_path.exists():
        print(f"skills/ directory not found at: {skills_path}", file=sys.stderr)
        return 1

    try:
        selected = _resolve_selected_skills(args.skills, available)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    failures = 0
    for skill_name in selected:
        skill_dir = available[skill_name]
        errors = _validate_skill_dir(skill_dir)
        if not errors:
            print(f"OK {skill_name}")
            continue

        failures += 1
        print(f"FAIL {skill_name}")
        for error in errors:
            print(f"  - {error}")

    if failures:
        print(f"\nValidation failed for {failures} skill(s).", file=sys.stderr)
        return 1

    print("\nValidation passed.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Skill-pack helper commands.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List discovered skills.")
    list_parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Repo root containing a skills/ directory (default: this repo root).",
    )
    list_parser.set_defaults(func=cmd_list)

    install_parser = subparsers.add_parser("install", help="Install one or more skills.")
    install_parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Repo root containing a skills/ directory (default: this repo root).",
    )
    install_parser.add_argument(
        "--skills",
        nargs="+",
        default=["all"],
        help="`all` or one/more skill names (default: all).",
    )
    install_parser.add_argument(
        "--dest",
        default=str(_default_dest()),
        help="Destination skill directory (default: $CODEX_HOME/skills or ~/.codex/skills).",
    )
    install_parser.add_argument(
        "--method",
        choices=("copy", "symlink"),
        default="copy",
        help="Install method (default: copy).",
    )
    install_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without writing anything.",
    )
    install_parser.set_defaults(func=cmd_install)

    validate_parser = subparsers.add_parser("validate", help="Validate skill folders and metadata.")
    validate_parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Repo root containing a skills/ directory (default: this repo root).",
    )
    validate_parser.add_argument(
        "--skills",
        nargs="+",
        default=["all"],
        help="`all` or one/more skill names (default: all).",
    )
    validate_parser.set_defaults(func=cmd_validate)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
