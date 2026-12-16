#!/usr/bin/env python3
"""Validate the Marketing skills, their Codex mirrors and local references, read-only."""

from pathlib import Path
import re
import sys

SKILLS = ("marketing", "edicion-reels")


def validate(owner: Path) -> list[str]:
    errors = []
    if not (owner / "AGENTS.md").is_file():
        errors.append("Missing AGENTS.md")
    for name in SKILLS:
        primary = owner / "skills" / name
        mirror = owner / ".codex" / "skills" / name
        for path in (primary / "SKILL.md", mirror / "SKILL.md"):
            if not path.is_file():
                errors.append(f"Missing {path.relative_to(owner)}")
        if not primary.is_dir() or not mirror.is_dir():
            continue
        ignore = lambda p: "__pycache__" in p.parts or p.suffix == ".pyc"
        original = {p.relative_to(primary) for p in primary.rglob("*") if p.is_file() and not ignore(p)}
        copies = {p.relative_to(mirror) for p in mirror.rglob("*") if p.is_file() and not ignore(p)}
        for relative in sorted(original ^ copies):
            errors.append(f"Missing mirror counterpart: {name}/{relative}")
        for relative in sorted(original & copies):
            if (primary / relative).read_bytes() != (mirror / relative).read_bytes():
                errors.append(f"Mirror differs: {name}/{relative}")
        for tree in (primary, mirror):
            for document in tree.rglob("*.md"):
                for link in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", document.read_text(encoding="utf-8")):
                    if link.startswith("#") or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", link):
                        continue
                    if not (document.parent / link.split("#", 1)[0]).exists():
                        errors.append(f"Broken link: {document.relative_to(owner)} -> {link}")
    return errors


if __name__ == "__main__":
    failures = validate(Path(__file__).resolve().parents[1])
    if failures:
        print("\n".join(failures), file=sys.stderr)
        sys.exit(1)
    print("OK: marketing and edicion-reels skills, mirrors and local references match.")
