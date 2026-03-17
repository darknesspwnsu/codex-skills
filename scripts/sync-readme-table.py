#!/usr/bin/env python3
"""Sync the README skills table from discovered skills."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from skilllib import default_repo_root, discover_skill_dirs, parse_frontmatter


START_MARKER = "<!-- SKILLS_TABLE_START -->"
END_MARKER = "<!-- SKILLS_TABLE_END -->"


def _escape_cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


def _build_table(repo_root: Path) -> str:
    rows = [
        "| Skill | Description | Path |",
        "| --- | --- | --- |",
    ]

    for skill_dir in discover_skill_dirs(repo_root):
        skill_md = skill_dir / "SKILL.md"
        frontmatter = {}
        if skill_md.is_file():
            frontmatter, _ = parse_frontmatter(skill_md)

        skill_name = frontmatter.get("name", skill_dir.name).strip() or skill_dir.name
        description = frontmatter.get("description", "").strip() or "No description provided."
        rel_path = f"skills/{skill_dir.name}"
        rows.append(
            f"| `{_escape_cell(skill_name)}` | {_escape_cell(description)} | `{rel_path}` |"
        )

    return "\n".join(rows)


def _replace_table(readme: str, table: str) -> str:
    start_idx = readme.find(START_MARKER)
    end_idx = readme.find(END_MARKER)
    if start_idx == -1 or end_idx == -1:
        raise ValueError("README is missing table markers.")
    if start_idx >= end_idx:
        raise ValueError("README has invalid table marker ordering.")

    prefix = readme[:start_idx]
    suffix = readme[end_idx + len(END_MARKER) :]
    return f"{prefix}{START_MARKER}\n{table}\n{END_MARKER}{suffix}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sync README skills table.")
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Repo root containing README.md and skills/ (default: this repo root).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Do not write changes; exit non-zero if README table is out of sync.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo_root = Path(args.root).expanduser().resolve()
    readme_path = repo_root / "README.md"

    if not readme_path.is_file():
        print(f"README.md not found at {readme_path}", file=sys.stderr)
        return 1

    current = readme_path.read_text(encoding="utf-8")
    updated = _replace_table(current, _build_table(repo_root))

    if args.check:
        if current != updated:
            print("README skills table is out of date. Run scripts/sync-readme-table.py.")
            return 1
        print("README skills table is in sync.")
        return 0

    if current != updated:
        readme_path.write_text(updated, encoding="utf-8")
        print("README skills table updated.")
    else:
        print("README skills table already in sync.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

