#!/usr/bin/env python3
"""Static integrity checker for the touch-grass skills repository.

Verifies:
- Every skill has valid YAML frontmatter (`name` matches folder, non-empty `description`)
- No reference file is named SKILL.md (it would load as a skill)
- Relative markdown links in every skill file, reference, agent, and README resolve
- Required support files exist
- Zero unresolved git conflict markers
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`]*`")
CONFLICT_RE = re.compile(r"^(<{7} |>{7} )", re.MULTILINE)
STALE_PSTACK_RE = re.compile(r"\b(?:pstack:[a-z0-9_-]+|poteto-(?:agent|mode))\b", re.IGNORECASE)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    block = text[4:end]
    result: dict[str, str] = {}
    current_key: str | None = None
    for line in block.splitlines():
        if re.match(r"^[A-Za-z0-9_-]+\s*:", line):
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            result[key] = val
            current_key = key
        elif current_key and (line.startswith("  ") or line.startswith("\t")):
            if result[current_key] in (">", "|", ">-", "|-"):
                result[current_key] = line.strip()
            else:
                result[current_key] = (result[current_key] + " " + line.strip()).strip()
    return result


def is_checkable_rel_link(target: str) -> bool:
    t = target.strip()
    if not t or t.startswith(("#", "http://", "https://", "mailto:", "file://")):
        return False
    if any(ch in t for ch in ("<", ">", "*", "{", "}")):
        return False
    # Ignore example workspace paths used inside skill instructions
    if t.startswith(("./lessons", "./reference", "./assets", "./learning-records")):
        return False
    if t in ("file.md", "path/to/file.md"):
        return False
    return True


def strip_code(text: str) -> str:
    text = CODE_FENCE_RE.sub("", text)
    text = INLINE_CODE_RE.sub("", text)
    return text


def broken_links(md: Path, repo_root: Path) -> list[str]:
    errors = []
    for raw_target in LINK_RE.findall(strip_code(md.read_text(encoding="utf-8"))):
        target = raw_target.split("#", 1)[0].split(" ", 1)[0].strip()
        if is_checkable_rel_link(target) and not (md.parent / target).resolve().exists():
            errors.append(f"Broken relative link in {md.relative_to(repo_root).as_posix()} -> {target}")
    return errors


def check_repo(repo_root: Path) -> list[str]:
    errors: list[str] = []
    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        return [f"Missing skills directory: {skills_dir}"]

    for req in ["agents/comment-sicko.md", ".claude-plugin/plugin.json", "scripts/install.sh", "NOTICE.md", "README.md"]:
        if not (repo_root / req).is_file():
            errors.append(f"Missing required support file: {req}")

    plugin_json = repo_root / ".claude-plugin" / "plugin.json"
    if plugin_json.is_file():
        try:
            pdata = json.loads(plugin_json.read_text(encoding="utf-8"))
            if pdata.get("name") != "touch-grass":
                errors.append(f".claude-plugin/plugin.json name must be 'touch-grass', got {pdata.get('name')!r}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid .claude-plugin/plugin.json: {exc}")

    seen_names: set[str] = set()
    for skill_dir in sorted(d for d in skills_dir.iterdir() if d.is_dir()):
        skill_name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Skill folder missing SKILL.md: skills/{skill_name}")
            continue
        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm is None:
            errors.append(f"Missing or malformed YAML frontmatter in skills/{skill_name}/SKILL.md")
            continue
        fm_name = fm.get("name", "")
        if fm_name != skill_name:
            errors.append(f"Frontmatter `name` ({fm_name!r}) does not match folder name ({skill_name!r}) in skills/{skill_name}/SKILL.md")
        if fm_name in seen_names:
            errors.append(f"Duplicate skill name: {fm_name}")
        seen_names.add(fm_name)
        if not fm.get("description"):
            errors.append(f"Missing frontmatter `description` in skills/{skill_name}/SKILL.md")
        # A nested SKILL.md would be picked up as a skill by harnesses that scan recursively.
        for nested in skill_dir.rglob("SKILL.md"):
            if nested != skill_md:
                errors.append(f"Nested SKILL.md (rename it): {nested.relative_to(repo_root).as_posix()}")

    docs = [
        *skills_dir.rglob("*.md"),
        repo_root / "README.md",
        repo_root / "EXAMPLES.md",
        *(repo_root / "agents").glob("*.md"),
    ]
    for md in docs:
        if not md.is_file():
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        if CONFLICT_RE.search(text):
            errors.append(f"Unresolved conflict marker in {md.relative_to(repo_root).as_posix()}")
        for stale in sorted({m.group(0) for m in STALE_PSTACK_RE.finditer(text)}):
            errors.append(f"Stale pstack reference ({stale}) in {md.relative_to(repo_root).as_posix()}")
        errors.extend(broken_links(md, repo_root))

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate touch-grass repository integrity.")
    parser.add_argument("--repo-root", default=str(ROOT), help="Path to touch-grass root")
    args = parser.parse_args(argv)

    repo_root = Path(args.repo_root).resolve()
    errors = check_repo(repo_root)
    skill_count = sum(1 for d in (repo_root / "skills").iterdir() if d.is_dir() and (d / "SKILL.md").is_file())

    if errors:
        print(f"FAIL: {len(errors)} integrity error(s) across {skill_count} skills:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"PASS: {skill_count} skills validated, 0 integrity errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
