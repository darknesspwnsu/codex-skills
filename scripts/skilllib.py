#!/usr/bin/env python3
"""Shared helpers for skill-pack scripts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SkillInfo:
    folder_name: str
    name: str
    description: str
    path: Path
    skill_md: Path


def default_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def skills_root(repo_root: Path) -> Path:
    return repo_root / "skills"


def discover_skill_dirs(repo_root: Path) -> list[Path]:
    root = skills_root(repo_root)
    if not root.exists():
        return []
    return sorted(
        path for path in root.iterdir() if path.is_dir() and not path.name.startswith(".")
    )


def _strip_yaml_scalar(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], str | None]:
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()

    if not lines or lines[0].strip() != "---":
        return {}, "SKILL.md must start with a YAML frontmatter block delimited by ---."

    end_idx = None
    for idx, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        return {}, "SKILL.md frontmatter is missing a closing --- delimiter."

    frontmatter: dict[str, str] = {}
    for raw_line in lines[1:end_idx]:
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if line[:1].isspace():
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if not key:
            continue
        frontmatter[key] = _strip_yaml_scalar(value.strip())

    return frontmatter, None


def load_skill_info(skill_dir: Path) -> SkillInfo:
    skill_md = skill_dir / "SKILL.md"
    name = skill_dir.name
    description = ""

    if skill_md.is_file():
        frontmatter, _ = parse_frontmatter(skill_md)
        name = frontmatter.get("name", name).strip() or name
        description = frontmatter.get("description", "").strip()

    return SkillInfo(
        folder_name=skill_dir.name,
        name=name,
        description=description,
        path=skill_dir,
        skill_md=skill_md,
    )

