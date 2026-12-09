#!/usr/bin/env python3
"""Static integrity checker for the touch-grass skills repository.

Verifies:
- Every skill has valid YAML frontmatter (`name` matches folder, non-empty `description`)
- Every skill is accounted for in upstream/manifest.json (owned or vendored)
- Every local_override file has a matching base snapshot in upstream/bases/
- Relative markdown links in touch-grass custom skills and pstack skills resolve
- Required support files (agents, claude-code adapter, scripts) exist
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


def check_repo(repo_root: Path) -> list[str]:
    errors: list[str] = []
    skills_dir = repo_root / "skills"
    manifest_path = repo_root / "upstream" / "manifest.json"
    bases_dir = repo_root / "upstream" / "bases"

    if not skills_dir.is_dir():
        return [f"Missing skills directory: {skills_dir}"]
    if not manifest_path.is_file():
        return [f"Missing manifest: {manifest_path}"]

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    owned_skills = set(manifest.get("touch_grass_owned_skills", []))

    # Collect skill ownership map from manifest
    vendored_skill_to_stack: dict[str, str] = {}
    for stack_name, stack_cfg in manifest.get("stacks", {}).items():
        if not stack_cfg.get("base_commit"):
            errors.append(f"Stack '{stack_name}' has empty base_commit in manifest.json")
        for dest_rel, meta in stack_cfg.get("files", {}).items():
            full_path = repo_root / dest_rel
            if not full_path.is_file():
                errors.append(f"Manifest file missing on disk: {dest_rel} (stack={stack_name})")
            if meta.get("local_override"):
                base_snap = bases_dir / stack_name / dest_rel
                if not base_snap.is_file():
                    errors.append(
                        f"Missing base snapshot for local_override {dest_rel}: expected {base_snap.relative_to(repo_root)}"
                    )
            parts = Path(dest_rel).parts
            if len(parts) >= 2 and parts[0] == "skills":
                skill_name = parts[1]
                prev = vendored_skill_to_stack.get(skill_name)
                if prev and prev != stack_name:
                    errors.append(f"Skill '{skill_name}' claimed by multiple stacks: {prev}, {stack_name}")
                vendored_skill_to_stack[skill_name] = stack_name

    # Check required support files
    for req in [
        "agents/comment-sicko.md",
        "agents/poteto-agent.md",
        "docs/harness/claude-code.md",
        ".claude-plugin/plugin.json",
        "scripts/sync-stacks.py",
        "scripts/install.sh",
        "NOTICE.md",
        "README.md",
    ]:
        if not (repo_root / req).is_file():
            errors.append(f"Missing required support file: {req}")

    # Validate plugin.json is valid JSON
    plugin_json = repo_root / ".claude-plugin" / "plugin.json"
    if plugin_json.is_file():
        try:
            pdata = json.loads(plugin_json.read_text(encoding="utf-8"))
            if pdata.get("name") != "touch-grass":
                errors.append(f".claude-plugin/plugin.json name must be 'touch-grass', got {pdata.get('name')!r}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid .claude-plugin/plugin.json: {exc}")

    seen_names: set[str] = set()
    skill_dirs = sorted([d for d in skills_dir.iterdir() if d.is_dir()])
    for skill_dir in skill_dirs:
        skill_name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Skill folder missing SKILL.md: skills/{skill_name}")
            continue

        text = skill_md.read_text(encoding="utf-8")
        if CONFLICT_RE.search(text):
            errors.append(f"Unresolved conflict marker in skills/{skill_name}/SKILL.md")

        fm = parse_frontmatter(text)
        if fm is None:
            errors.append(f"Missing or malformed YAML frontmatter in skills/{skill_name}/SKILL.md")
        else:
            fm_name = fm.get("name", "")
            fm_desc = fm.get("description", "")
            if not fm_name:
                errors.append(f"Missing frontmatter `name` in skills/{skill_name}/SKILL.md")
            elif fm_name != skill_name:
                errors.append(
                    f"Frontmatter `name` ({fm_name!r}) does not match folder name ({skill_name!r}) in skills/{skill_name}/SKILL.md"
                )
            if fm_name in seen_names:
                errors.append(f"Duplicate skill name: {fm_name}")
            seen_names.add(fm_name)
            if not fm_desc:
                errors.append(f"Missing frontmatter `description` in skills/{skill_name}/SKILL.md")

        # Provenance check
        in_owned = skill_name in owned_skills
        in_vendored = skill_name in vendored_skill_to_stack
        if not in_owned and not in_vendored:
            errors.append(f"Untracked skill (not in manifest owned or vendored): skills/{skill_name}")
        if in_owned and in_vendored:
            errors.append(
                f"Skill '{skill_name}' listed in both touch_grass_owned_skills and stack '{vendored_skill_to_stack[skill_name]}'"
            )

        # Check relative markdown links in SKILL.md
        cleaned = strip_code(text)
        for raw_target in LINK_RE.findall(cleaned):
            target = raw_target.split("#", 1)[0].split(" ", 1)[0].strip()
            if not is_checkable_rel_link(target):
                continue
            resolved = (skill_dir / target).resolve()
            if not resolved.exists():
                errors.append(f"Broken relative link in skills/{skill_name}/SKILL.md -> {target}")

    # Check README, docs/i18n, agents, and scripts for conflict markers and relative links
    i18n_docs = sorted((repo_root / "docs" / "i18n").glob("*.md")) if (repo_root / "docs" / "i18n").is_dir() else []
    for check_file in [repo_root / "README.md", *i18n_docs, *(repo_root / "agents").glob("*.md"), *(repo_root / "scripts").glob("*.py")]:
        if check_file.is_file():
            content = check_file.read_text(encoding="utf-8", errors="replace")
            if check_file.name != "check-skills.py" and CONFLICT_RE.search(content):
                errors.append(f"Unresolved conflict marker in {check_file.relative_to(repo_root)}")

    for doc_file in [repo_root / "README.md", *i18n_docs]:
        if doc_file.is_file():
            rel_doc = doc_file.relative_to(repo_root).as_posix()
            for raw_target in LINK_RE.findall(strip_code(doc_file.read_text(encoding="utf-8"))):
                target = raw_target.split("#", 1)[0].split(" ", 1)[0].strip()
                if not is_checkable_rel_link(target):
                    continue
                if not (doc_file.parent / target).resolve().exists():
                    errors.append(f"Broken relative link in {rel_doc} -> {target}")

    # Verify all touch_grass_owned_skills actually exist
    for owned in sorted(owned_skills):
        if not (skills_dir / owned / "SKILL.md").is_file():
            errors.append(f"touch_grass_owned_skills entry missing on disk: skills/{owned}/SKILL.md")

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
