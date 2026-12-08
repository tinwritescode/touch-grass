#!/usr/bin/env python3
"""Sync vendored upstream skill stacks into touch-grass with 3-way merge safety.

Single source of truth for importing, checking, and updating upstream stacks
(tstack, pstack, aihero, ub-mode) while preserving touch-grass customizations.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "upstream" / "manifest.json"
BASES_DIR = ROOT / "upstream" / "bases"

DEFAULT_EXCLUDE_DIRS = {"__pycache__", ".git", ".DS_Store"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def is_executable(path: Path) -> bool:
    return bool(path.stat().st_mode & stat.S_IXUSR)


def apply_frontmatter_rename(data: bytes, old_name: str, new_name: str) -> bytes:
    """Deterministically rename frontmatter `name:` when resolving skill collisions."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    if not text.startswith("---\n"):
        return data
    end = text.find("\n---", 4)
    if end == -1:
        return data
    header = text[:end]
    body = text[end:]
    updated_header, count = re.subn(
        rf"(?m)^name:\s*['\"]?{re.escape(old_name)}['\"]?\s*$",
        f"name: {new_name}",
        header,
        count=1,
    )
    if count == 0:
        return data
    return (updated_header + body).encode("utf-8")


@dataclass
class MappedFile:
    dest_rel: str
    source_rel: str
    content: bytes
    executable: bool


def should_skip_path(rel_parts: tuple[str, ...], exclude_dirs: set[str]) -> bool:
    for part in rel_parts:
        if part in exclude_dirs or part.endswith(".pyc"):
            return True
    return False


def collect_stack_files(stack_cfg: dict[str, Any], source_root: Path) -> dict[str, MappedFile]:
    """Collect all mapped files from an upstream checkout using stack_cfg."""
    mode = stack_cfg["mode"]
    renames: dict[str, str] = stack_cfg.get("renames", {})
    exclude_dirs = DEFAULT_EXCLUDE_DIRS | set(stack_cfg.get("exclude_dirs", []))
    exclude_top_dirs = set(stack_cfg.get("exclude_top_dirs", []))
    exclude_skills = set(stack_cfg.get("exclude_skills", []))
    dest_prefix = stack_cfg.get("dest_prefix", "skills").strip("/")
    source_prefix = stack_cfg.get("source_prefix", "").strip("/")
    mapped: dict[str, MappedFile] = {}

    def add_skill_dir(skill_dir: Path, raw_skill_name: str) -> None:
        if raw_skill_name in exclude_skills:
            return
        final_name = renames.get(raw_skill_name, raw_skill_name)
        for src_file in sorted(skill_dir.rglob("*")):
            if not src_file.is_file():
                continue
            rel_inside = src_file.relative_to(skill_dir)
            if should_skip_path(rel_inside.parts, exclude_dirs):
                continue
            content = src_file.read_bytes()
            if final_name != raw_skill_name and rel_inside.as_posix() == "SKILL.md":
                content = apply_frontmatter_rename(content, raw_skill_name, final_name)
            dest_rel = f"{dest_prefix}/{final_name}/{rel_inside.as_posix()}"
            source_rel = src_file.relative_to(source_root).as_posix()
            mapped[dest_rel] = MappedFile(
                dest_rel=dest_rel,
                source_rel=source_rel,
                content=content,
                executable=is_executable(src_file),
            )

    if mode == "skills_dir":
        base = source_root / source_prefix if source_prefix else source_root
        if not base.is_dir():
            raise FileNotFoundError(f"Expected skills dir not found: {base}")
        for child in sorted(base.iterdir()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                add_skill_dir(child, child.name)
    elif mode == "nested_skills_dir":
        base = source_root / source_prefix if source_prefix else source_root
        if not base.is_dir():
            raise FileNotFoundError(f"Expected nested skills dir not found: {base}")
        for skill_md in sorted(base.rglob("SKILL.md")):
            rel_from_base = skill_md.relative_to(base)
            if any(part in exclude_top_dirs for part in rel_from_base.parts):
                continue
            if should_skip_path(rel_from_base.parts, exclude_dirs):
                continue
            skill_dir = skill_md.parent
            add_skill_dir(skill_dir, skill_dir.name)
    elif mode == "single_skill":
        base = source_root / source_prefix if source_prefix else source_root
        for fname in stack_cfg.get("single_files", ["SKILL.md"]):
            src_file = base / fname
            if not src_file.is_file():
                raise FileNotFoundError(f"Expected single skill file not found: {src_file}")
            dest_rel = f"{dest_prefix}/{fname}" if dest_prefix else fname
            source_rel = src_file.relative_to(source_root).as_posix()
            mapped[dest_rel] = MappedFile(
                dest_rel=dest_rel,
                source_rel=source_rel,
                content=src_file.read_bytes(),
                executable=is_executable(src_file),
            )
    else:
        raise ValueError(f"Unsupported stack mode: {mode}")

    for extra in stack_cfg.get("extra_paths", []):
        src_extra = source_root / extra["source"]
        dst_extra = extra["dest"].strip("/")
        if not src_extra.exists():
            raise FileNotFoundError(f"Expected extra path not found: {src_extra}")
        if src_extra.is_file():
            mapped[dst_extra] = MappedFile(
                dest_rel=dst_extra,
                source_rel=src_extra.relative_to(source_root).as_posix(),
                content=src_extra.read_bytes(),
                executable=is_executable(src_extra),
            )
            continue
        for src_file in sorted(src_extra.rglob("*")):
            if not src_file.is_file():
                continue
            rel_inside = src_file.relative_to(src_extra)
            if should_skip_path(rel_inside.parts, exclude_dirs):
                continue
            dest_rel = f"{dst_extra}/{rel_inside.as_posix()}"
            mapped[dest_rel] = MappedFile(
                dest_rel=dest_rel,
                source_rel=src_file.relative_to(source_root).as_posix(),
                content=src_file.read_bytes(),
                executable=is_executable(src_file),
            )

    return mapped


def run_git(args: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        check=check,
    )


def clone_upstream(stack_cfg: dict[str, Any], dest: Path) -> str:
    repo = stack_cfg["repo"]
    branch = stack_cfg["branch"]
    sparse_path = stack_cfg.get("sparse_path")
    cmd = ["clone", "--depth", "1", "--branch", branch]
    if sparse_path:
        cmd.extend(["--filter=blob:none", "--sparse"])
    cmd.extend([repo, str(dest)])
    run_git(cmd)
    if sparse_path:
        run_git(["sparse-checkout", "set", sparse_path], cwd=dest)
    return run_git(["rev-parse", "HEAD"], cwd=dest).stdout.decode().strip()


def resolve_base_bytes(
    stack_name: str,
    dest_rel: str,
    source_rel: str,
    base_commit: str,
    upstream_repo_dir: Path,
    stack_cfg: dict[str, Any],
) -> bytes | None:
    """Resolve exact base content for 3-way merge: cached base snapshot first, then git fetch."""
    cached = BASES_DIR / stack_name / dest_rel
    if cached.is_file():
        return cached.read_bytes()

    if not base_commit:
        return None

    show = run_git(["show", f"{base_commit}:{source_rel}"], cwd=upstream_repo_dir, check=False)
    if show.returncode != 0:
        run_git(["fetch", "--depth", "1", "origin", base_commit], cwd=upstream_repo_dir, check=False)
        show = run_git(["show", f"{base_commit}:{source_rel}"], cwd=upstream_repo_dir, check=False)
    if show.returncode != 0:
        return None

    data = show.stdout
    renames: dict[str, str] = stack_cfg.get("renames", {})
    if dest_rel.endswith("/SKILL.md"):
        dest_skill = Path(dest_rel).parent.name
        for old_name, new_name in renames.items():
            if new_name == dest_skill:
                data = apply_frontmatter_rename(data, old_name, new_name)
                break
    return data


def git_merge_3way(ours: bytes, base: bytes, theirs: bytes) -> tuple[bool, bytes]:
    """Run `git merge-file -p` on byte buffers. Returns (clean, merged_bytes)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        f_ours = tmp_path / "ours"
        f_base = tmp_path / "base"
        f_theirs = tmp_path / "theirs"
        f_ours.write_bytes(ours)
        f_base.write_bytes(base)
        f_theirs.write_bytes(theirs)
        res = run_git(
            [
                "merge-file",
                "-p",
                "-L",
                "touch-grass (local)",
                "-L",
                "upstream (base)",
                "-L",
                "upstream (latest)",
                str(f_ours),
                str(f_base),
                str(f_theirs),
            ],
            check=False,
        )
        # git merge-file exits 0 on clean merge, >0 (number of conflicts) on conflict, <0 on error
        if res.returncode < 0:
            raise RuntimeError(f"git merge-file failed: {res.stderr.decode(errors='replace')}")
        return (res.returncode == 0, res.stdout)


def write_file_preserving_mode(path: Path, content: bytes, executable: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    if executable:
        mode = path.stat().st_mode
        path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def save_base_snapshot(stack_name: str, dest_rel: str, content: bytes) -> None:
    target = BASES_DIR / stack_name / dest_rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)


def remove_base_snapshot(stack_name: str, dest_rel: str) -> None:
    target = BASES_DIR / stack_name / dest_rel
    if target.is_file():
        target.unlink()


@dataclass
class StackReport:
    stack: str
    old_commit: str
    new_commit: str
    added: list[str] = field(default_factory=list)
    fast_forwarded: list[str] = field(default_factory=list)
    merged: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    preserved_local: list[str] = field(default_factory=list)
    removed_upstream: list[str] = field(default_factory=list)
    skipped_owned: list[str] = field(default_factory=list)
    unchanged: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "stack": self.stack,
            "old_commit": self.old_commit,
            "new_commit": self.new_commit,
            "added": self.added,
            "fast_forwarded": self.fast_forwarded,
            "merged": self.merged,
            "conflicts": self.conflicts,
            "preserved_local": self.preserved_local,
            "removed_upstream": self.removed_upstream,
            "skipped_owned": self.skipped_owned,
            "unchanged": self.unchanged,
        }


def skill_name_from_rel(dest_rel: str) -> str | None:
    parts = Path(dest_rel).parts
    if len(parts) >= 2 and parts[0] == "skills":
        return parts[1]
    return None


def sync_stack(
    manifest: dict[str, Any],
    stack_name: str,
    repo_root: Path,
    source_override: Path | None,
    apply_changes: bool,
    bootstrap: bool = False,
) -> StackReport:
    stack_cfg = manifest["stacks"][stack_name]
    owned_skills = set(manifest.get("touch_grass_owned_skills", []))
    other_stack_files: set[str] = set()
    for other_name, other_cfg in manifest["stacks"].items():
        if other_name != stack_name:
            other_stack_files.update(other_cfg.get("files", {}).keys())

    tmp_ctx = tempfile.TemporaryDirectory() if source_override is None else None
    try:
        if source_override is not None:
            upstream_dir = source_override
            new_commit = run_git(["rev-parse", "HEAD"], cwd=upstream_dir).stdout.decode().strip()
        else:
            assert tmp_ctx is not None
            upstream_dir = Path(tmp_ctx.name) / stack_name
            new_commit = clone_upstream(stack_cfg, upstream_dir)

        old_commit = stack_cfg.get("base_commit", "")
        tracked_files: dict[str, dict[str, Any]] = stack_cfg.setdefault("files", {})
        latest_files = collect_stack_files(stack_cfg, upstream_dir)

        report = StackReport(stack=stack_name, old_commit=old_commit, new_commit=new_commit)

        for dest_rel, mfile in sorted(latest_files.items()):
            skill_name = skill_name_from_rel(dest_rel)
            if skill_name in owned_skills or dest_rel in other_stack_files:
                report.skipped_owned.append(dest_rel)
                continue

            local_path = repo_root / dest_rel
            theirs_bytes = mfile.content
            theirs_sha = sha256_bytes(theirs_bytes)
            tracked = tracked_files.get(dest_rel)

            if bootstrap:
                write_file_preserving_mode(local_path, theirs_bytes, mfile.executable)
                tracked_files[dest_rel] = {
                    "source_path": mfile.source_rel,
                    "base_sha256": theirs_sha,
                    "local_override": False,
                }
                report.added.append(dest_rel)
                continue

            if tracked is None:
                if local_path.is_file():
                    ours_bytes = local_path.read_bytes()
                    if sha256_bytes(ours_bytes) == theirs_sha:
                        report.unchanged += 1
                        if apply_changes:
                            tracked_files[dest_rel] = {
                                "source_path": mfile.source_rel,
                                "base_sha256": theirs_sha,
                                "local_override": False,
                            }
                    else:
                        report.conflicts.append(dest_rel)
                else:
                    report.added.append(dest_rel)
                    if apply_changes:
                        write_file_preserving_mode(local_path, theirs_bytes, mfile.executable)
                        tracked_files[dest_rel] = {
                            "source_path": mfile.source_rel,
                            "base_sha256": theirs_sha,
                            "local_override": False,
                        }
                continue

            base_sha = tracked["base_sha256"]
            if not local_path.is_file():
                # File was intentionally deleted or moved locally; re-add only if upstream changed? No, report conflict/preserved.
                if theirs_sha == base_sha:
                    report.preserved_local.append(dest_rel)
                else:
                    report.conflicts.append(dest_rel)
                continue

            ours_bytes = local_path.read_bytes()
            ours_sha = sha256_bytes(ours_bytes)

            if theirs_sha == base_sha:
                if ours_sha != base_sha:
                    report.preserved_local.append(dest_rel)
                    if apply_changes:
                        tracked["local_override"] = True
                else:
                    report.unchanged += 1
                continue

            if ours_sha == theirs_sha:
                report.unchanged += 1
                if apply_changes:
                    tracked["base_sha256"] = theirs_sha
                    tracked["source_path"] = mfile.source_rel
                    tracked["local_override"] = False
                    remove_base_snapshot(stack_name, dest_rel)
                continue

            if ours_sha == base_sha:
                report.fast_forwarded.append(dest_rel)
                if apply_changes:
                    write_file_preserving_mode(local_path, theirs_bytes, mfile.executable)
                    tracked["base_sha256"] = theirs_sha
                    tracked["source_path"] = mfile.source_rel
                    tracked["local_override"] = False
                    remove_base_snapshot(stack_name, dest_rel)
                continue

            # Both local and upstream modified -> 3-way merge!
            base_bytes = resolve_base_bytes(
                stack_name=stack_name,
                dest_rel=dest_rel,
                source_rel=tracked.get("source_path", mfile.source_rel),
                base_commit=old_commit,
                upstream_repo_dir=upstream_dir,
                stack_cfg=stack_cfg,
            )
            if base_bytes is None:
                report.conflicts.append(dest_rel)
                continue

            clean, merged_bytes = git_merge_3way(ours_bytes, base_bytes, theirs_bytes)
            if clean:
                report.merged.append(dest_rel)
                if apply_changes:
                    write_file_preserving_mode(local_path, merged_bytes, mfile.executable)
                    tracked["base_sha256"] = theirs_sha
                    tracked["source_path"] = mfile.source_rel
                    is_override = sha256_bytes(merged_bytes) != theirs_sha
                    tracked["local_override"] = is_override
                    if is_override:
                        save_base_snapshot(stack_name, dest_rel, theirs_bytes)
                    else:
                        remove_base_snapshot(stack_name, dest_rel)
            else:
                report.conflicts.append(dest_rel)
                if apply_changes:
                    write_file_preserving_mode(local_path, merged_bytes, mfile.executable)
                    tracked["local_override"] = True

        # Detect upstream removals
        for dest_rel in sorted(list(tracked_files.keys())):
            if dest_rel not in latest_files:
                report.removed_upstream.append(dest_rel)
                if apply_changes and not tracked_files[dest_rel].get("local_override", False):
                    local_path = repo_root / dest_rel
                    if local_path.is_file() and sha256_file(local_path) == tracked_files[dest_rel]["base_sha256"]:
                        local_path.unlink()
                        remove_base_snapshot(stack_name, dest_rel)
                        del tracked_files[dest_rel]

        if (apply_changes or bootstrap) and not report.conflicts:
            stack_cfg["base_commit"] = new_commit

        return report
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


def refresh_bases(manifest: dict[str, Any], repo_root: Path, overrides: dict[str, Path]) -> list[str]:
    """Store exact upstream base snapshots for every locally overridden file so 3-way merge always works."""
    saved: list[str] = []
    for stack_name, stack_cfg in manifest["stacks"].items():
        if stack_name not in overrides:
            continue
        source_root = overrides[stack_name]
        latest = collect_stack_files(stack_cfg, source_root)
        for dest_rel, meta in sorted(stack_cfg.get("files", {}).items()):
            local_path = repo_root / dest_rel
            if not local_path.is_file():
                continue
            is_override = sha256_file(local_path) != meta["base_sha256"]
            meta["local_override"] = is_override
            if is_override and dest_rel in latest:
                save_base_snapshot(stack_name, dest_rel, latest[dest_rel].content)
                saved.append(f"{stack_name}:{dest_rel}")
            else:
                remove_base_snapshot(stack_name, dest_rel)
    return saved


def parse_overrides(raw_overrides: list[str]) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for item in raw_overrides:
        if "=" not in item:
            raise ValueError(f"Invalid --source-override '{item}'; expected <stack>=<path>")
        k, v = item.split("=", 1)
        result[k.strip()] = Path(v).expanduser().resolve()
    return result


def print_report(reports: list[StackReport], mode_label: str) -> None:
    print(f"=== touch-grass stack sync ({mode_label}) ===")
    for r in reports:
        old_short = r.old_commit[:9] if r.old_commit else "none"
        new_short = r.new_commit[:9] if r.new_commit else "none"
        print(f"\n[{r.stack}] {old_short} -> {new_short}")
        print(
            f"  unchanged={r.unchanged}  added={len(r.added)}  fast_forward={len(r.fast_forwarded)}  "
            f"merged={len(r.merged)}  preserved_local={len(r.preserved_local)}  "
            f"conflicts={len(r.conflicts)}  removed_upstream={len(r.removed_upstream)}"
        )
        for label, items in [
            ("added", r.added),
            ("fast-forwarded", r.fast_forwarded),
            ("3-way merged", r.merged),
            ("preserved local overrides", r.preserved_local),
            ("CONFLICTS", r.conflicts),
            ("removed upstream", r.removed_upstream),
            ("skipped (owned/collision)", r.skipped_owned),
        ]:
            if items:
                preview = items[:10]
                suffix = f" (+{len(items) - 10} more)" if len(items) > 10 else ""
                print(f"  {label}: {', '.join(preview)}{suffix}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync upstream stacks into touch-grass safely.")
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--check", action="store_true", help="Dry-run: inspect upstream changes without editing files.")
    mode_group.add_argument("--apply", action="store_true", help="Apply clean updates and 3-way merges.")
    mode_group.add_argument("--bootstrap", action="store_true", help="Initial import of upstream stacks into repo + manifest.")
    mode_group.add_argument("--refresh-bases", action="store_true", help="Refresh upstream/bases snapshots for locally overridden files.")
    parser.add_argument("--stack", action="append", help="Limit to specific stack(s). Default: all stacks in manifest.")
    parser.add_argument(
        "--source-override",
        action="append",
        default=[],
        help="Use a local git repo instead of cloning remote: <stack>=<path>",
    )
    parser.add_argument("--manifest", default=str(MANIFEST_PATH), help="Path to upstream/manifest.json")
    parser.add_argument("--repo-root", default=str(ROOT), help="Path to touch-grass repository root")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON summary")
    args = parser.parse_args(argv)

    repo_root = Path(args.repo_root).resolve()
    manifest_path = Path(args.manifest).resolve()
    global BASES_DIR
    BASES_DIR = repo_root / "upstream" / "bases"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    overrides = parse_overrides(args.source_override)

    if args.refresh_bases:
        saved = refresh_bases(manifest, repo_root, overrides)
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=False) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps({"refreshed_bases": saved}, indent=2))
        else:
            print(f"Refreshed {len(saved)} base snapshot(s): {', '.join(saved)}")
        return 0

    selected = args.stack or list(manifest["stacks"].keys())
    for s in selected:
        if s not in manifest["stacks"]:
            print(f"Unknown stack: {s}", file=sys.stderr)
            return 1

    reports: list[StackReport] = []
    for s in selected:
        report = sync_stack(
            manifest=manifest,
            stack_name=s,
            repo_root=repo_root,
            source_override=overrides.get(s),
            apply_changes=args.apply,
            bootstrap=args.bootstrap,
        )
        reports.append(report)

    if args.apply or args.bootstrap:
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=False) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps([r.to_dict() for r in reports], indent=2))
    else:
        mode_label = "bootstrap" if args.bootstrap else ("apply" if args.apply else "check")
        print_report(reports, mode_label)

    has_conflicts = any(r.conflicts for r in reports)
    return 1 if (args.apply and has_conflicts) else 0


if __name__ == "__main__":
    raise SystemExit(main())
