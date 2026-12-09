#!/usr/bin/env python3
"""End-to-end verification tests for touch-grass scripts and repo integrity."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SYNC_SCRIPT = REPO_ROOT / "scripts" / "sync-stacks.py"
CHECK_SCRIPT = REPO_ROOT / "scripts" / "check-skills.py"
INSTALL_SCRIPT = REPO_ROOT / "scripts" / "install.sh"


def run_cmd(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=merged_env,
        text=True,
        capture_output=True,
    )


def git_init_commit(repo: Path, files: dict[str, str], msg: str = "init") -> str:
    if not (repo / ".git").exists():
        run_cmd(["git", "init", "-b", "main"], cwd=repo)
        run_cmd(["git", "config", "user.email", "test@example.com"], cwd=repo)
        run_cmd(["git", "config", "user.name", "Test"], cwd=repo)
    for rel, content in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    run_cmd(["git", "add", "-A"], cwd=repo)
    res = run_cmd(["git", "commit", "-m", msg], cwd=repo)
    assert res.returncode == 0, res.stderr
    return run_cmd(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()


class TestIntegrityChecker(unittest.TestCase):
    def test_real_repo_passes(self) -> None:
        res = run_cmd(["python3", str(CHECK_SCRIPT), "--repo-root", str(REPO_ROOT)])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("PASS:", res.stdout)
        self.assertIn("0 integrity errors", res.stdout)

    def test_checker_catches_real_defects(self) -> None:
        spec = importlib.util.spec_from_file_location("check_skills", CHECK_SCRIPT)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            for req in [
                "agents/comment-sicko.md",
                "agents/poteto-agent.md",
                "docs/harness/claude-code.md",
                "scripts/sync-stacks.py",
                "scripts/install.sh",
                "NOTICE.md",
                "README.md",
            ]:
                p = root / req
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("ok\n", encoding="utf-8")
            (root / ".claude-plugin").mkdir(parents=True, exist_ok=True)
            (root / ".claude-plugin" / "plugin.json").write_text('{"name":"touch-grass"}\n', encoding="utf-8")
            (root / "upstream").mkdir(parents=True, exist_ok=True)
            (root / "upstream" / "manifest.json").write_text(
                json.dumps({"touch_grass_owned_skills": ["good"], "stacks": {}}),
                encoding="utf-8",
            )
            (root / "skills" / "good").mkdir(parents=True, exist_ok=True)
            (root / "skills" / "good" / "SKILL.md").write_text(
                "---\nname: good\ndescription: Good skill\n---\n# Good\n",
                encoding="utf-8",
            )
            self.assertEqual(mod.check_repo(root), [])

            # Inject 3 defects: broken link, name mismatch, untracked orphan
            (root / "skills" / "bad").mkdir(parents=True, exist_ok=True)
            (root / "skills" / "bad" / "SKILL.md").write_text(
                "---\nname: wrong-name\ndescription: Bad skill\n---\nSee [missing](../nope/SKILL.md).\n",
                encoding="utf-8",
            )
            errs = mod.check_repo(root)
            joined = "\n".join(errs)
            self.assertIn("does not match folder name", joined)
            self.assertIn("Untracked skill", joined)
            self.assertIn("Broken relative link", joined)

            # Valid i18n doc passes, broken relative link in docs/i18n/ is caught
            i18n_dir = root / "docs" / "i18n"
            i18n_dir.mkdir(parents=True, exist_ok=True)
            (i18n_dir / "README.vi.md").write_text(
                "See [English](../../README.md) and [good](../../skills/good/SKILL.md).\n",
                encoding="utf-8",
            )
            self.assertFalse(any("docs/i18n/README.vi.md" in e for e in mod.check_repo(root)))

            (i18n_dir / "README.vi.md").write_text(
                "Broken [good](skills/good/SKILL.md).\n",
                encoding="utf-8",
            )
            i18n_errs = "\n".join(mod.check_repo(root))
            self.assertIn("Broken relative link in docs/i18n/README.vi.md -> skills/good/SKILL.md", i18n_errs)


class TestSyncStacks3WayMerge(unittest.TestCase):
    def _make_fixture(self, tmp: Path) -> tuple[Path, Path, Path]:
        upstream = tmp / "upstream_repo"
        tg = tmp / "touch_grass"
        upstream.mkdir()
        (tg / "upstream").mkdir(parents=True)
        (tg / "skills" / "full-loop").mkdir(parents=True)
        (tg / "skills" / "full-loop" / "SKILL.md").write_text(
            "---\nname: full-loop\ndescription: Tin owned\n---\nLOCAL OWNED\n",
            encoding="utf-8",
        )

        git_init_commit(
            upstream,
            {
                "skills/plain/SKILL.md": "---\nname: plain\ndescription: v1\n---\nline1\n",
                "skills/custom/SKILL.md": (
                    "---\nname: custom\ndescription: Custom\n---\n"
                    "## Top\nupstream-top-v1\n\n"
                    "## Middle\nshared-middle\n\n"
                    "## Bottom\nupstream-bottom-v1\n"
                ),
                "skills/tdd/SKILL.md": "---\nname: tdd\ndescription: pstack tdd v1\n---\nbody v1\n",
            },
            "v1",
        )

        manifest = {
            "schema_version": 1,
            "touch_grass_owned_skills": ["full-loop"],
            "stacks": {
                "mock": {
                    "repo": str(upstream),
                    "branch": "main",
                    "base_commit": "",
                    "license": "MIT",
                    "attribution": "mock",
                    "mode": "skills_dir",
                    "source_prefix": "skills",
                    "dest_prefix": "skills",
                    "renames": {"tdd": "pstack-tdd"},
                    "exclude_dirs": ["__pycache__"],
                    "extra_paths": [],
                    "files": {},
                }
            },
        }
        manifest_path = tg / "upstream" / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

        res = run_cmd(
            [
                "python3",
                str(SYNC_SCRIPT),
                "--bootstrap",
                "--repo-root",
                str(tg),
                "--manifest",
                str(manifest_path),
                "--source-override",
                f"mock={upstream}",
            ]
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        # Apply a local touch-grass customization to Top section of custom/SKILL.md
        custom_path = tg / "skills" / "custom" / "SKILL.md"
        custom_path.write_text(
            custom_path.read_text(encoding="utf-8").replace("upstream-top-v1", "touch-grass-top-custom"),
            encoding="utf-8",
        )
        res = run_cmd(
            [
                "python3",
                str(SYNC_SCRIPT),
                "--refresh-bases",
                "--repo-root",
                str(tg),
                "--manifest",
                str(manifest_path),
                "--source-override",
                f"mock={upstream}",
            ]
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        return upstream, tg, manifest_path

    def test_clean_fast_forward_3way_merge_rename_and_owned_protection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            upstream, tg, manifest_path = self._make_fixture(Path(tmp))

            # Upstream bumps:
            # 1) edits plain (fast-forward)
            # 2) edits Bottom of custom (clean 3-way merge with local Top edit)
            # 3) edits tdd (must preserve pstack-tdd rename)
            # 4) adds brand-new skill
            # 5) adds full-loop upstream (must NOT overwrite touch-grass owned skill)
            new_sha = git_init_commit(
                upstream,
                {
                    "skills/plain/SKILL.md": "---\nname: plain\ndescription: v2\n---\nline1\nline2\n",
                    "skills/custom/SKILL.md": (
                        "---\nname: custom\ndescription: Custom\n---\n"
                        "## Top\nupstream-top-v1\n\n"
                        "## Middle\nshared-middle\n\n"
                        "## Bottom\nupstream-bottom-v2\n"
                    ),
                    "skills/tdd/SKILL.md": "---\nname: tdd\ndescription: pstack tdd v2\n---\nbody v2\n",
                    "skills/new-skill/SKILL.md": "---\nname: new-skill\ndescription: New\n---\nhello\n",
                    "skills/full-loop/SKILL.md": "---\nname: full-loop\ndescription: Upstream\n---\nOVERWRITE ATTEMPT\n",
                },
                "v2",
            )

            res = run_cmd(
                [
                    "python3",
                    str(SYNC_SCRIPT),
                    "--apply",
                    "--json",
                    "--repo-root",
                    str(tg),
                    "--manifest",
                    str(manifest_path),
                    "--source-override",
                    f"mock={upstream}",
                ]
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            report = json.loads(res.stdout)[0]
            self.assertEqual(report["conflicts"], [])
            self.assertIn("skills/plain/SKILL.md", report["fast_forwarded"])
            self.assertIn("skills/pstack-tdd/SKILL.md", report["fast_forwarded"])
            self.assertIn("skills/custom/SKILL.md", report["merged"])
            self.assertIn("skills/new-skill/SKILL.md", report["added"])
            self.assertIn("skills/full-loop/SKILL.md", report["skipped_owned"])

            # Verify contents
            merged_custom = (tg / "skills" / "custom" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("touch-grass-top-custom", merged_custom)
            self.assertIn("upstream-bottom-v2", merged_custom)

            renamed_tdd = (tg / "skills" / "pstack-tdd" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: pstack-tdd", renamed_tdd)
            self.assertIn("body v2", renamed_tdd)

            owned = (tg / "skills" / "full-loop" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("LOCAL OWNED", owned)
            self.assertNotIn("OVERWRITE ATTEMPT", owned)

            # Verify manifest advanced base_commit
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["stacks"]["mock"]["base_commit"], new_sha)

    def test_overlapping_conflict_preserves_markers_and_holds_base_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            upstream, tg, manifest_path = self._make_fixture(Path(tmp))
            old_sha = json.loads(manifest_path.read_text(encoding="utf-8"))["stacks"]["mock"]["base_commit"]

            # Upstream edits the EXACT SAME Top line that touch-grass customized
            git_init_commit(
                upstream,
                {
                    "skills/custom/SKILL.md": (
                        "---\nname: custom\ndescription: Custom\n---\n"
                        "## Top\nupstream-top-CONFLICTING\n\n"
                        "## Middle\nshared-middle\n\n"
                        "## Bottom\nupstream-bottom-v1\n"
                    )
                },
                "v2-conflict",
            )

            res = run_cmd(
                [
                    "python3",
                    str(SYNC_SCRIPT),
                    "--apply",
                    "--json",
                    "--repo-root",
                    str(tg),
                    "--manifest",
                    str(manifest_path),
                    "--source-override",
                    f"mock={upstream}",
                ]
            )
            self.assertEqual(res.returncode, 1)
            report = json.loads(res.stdout)[0]
            self.assertIn("skills/custom/SKILL.md", report["conflicts"])

            conflicted = (tg / "skills" / "custom" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("<<<<<<< touch-grass (local)", conflicted)
            self.assertIn("touch-grass-top-custom", conflicted)
            self.assertIn("upstream-top-CONFLICTING", conflicted)

            # base_commit must NOT advance while conflicts remain
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["stacks"]["mock"]["base_commit"], old_sha)


class TestInstaller(unittest.TestCase):
    def test_clean_room_idempotent_migration_and_shadow_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            fake_home.mkdir()
            claude_skills = fake_home / ".claude" / "skills"
            claude_skills.mkdir(parents=True)

            # Simulate old tinwritescode/skills symlinks + one local non-symlink folder + standalone pstack cache
            old_repo = Path(tmp) / "old" / "skills"
            (old_repo / "implement-stop").mkdir(parents=True)
            (claude_skills / "implement-stop").symlink_to(old_repo / "implement-stop")
            (claude_skills / "custom-local-dir").mkdir()
            (fake_home / ".claude" / "plugins" / "cache" / "cursor-plugins" / "pstack").mkdir(parents=True)

            env = {"HOME": str(fake_home)}

            # First install
            r1 = run_cmd(["bash", str(INSTALL_SCRIPT), "--target", "claude"], env=env)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertIn("[migrate] implement-stop", r1.stdout)
            self.assertIn("standalone pstack plugin cache detected", r1.stdout)
            self.assertEqual(
                os.readlink(claude_skills / "implement-stop"),
                str(REPO_ROOT / "skills" / "implement-stop"),
            )
            self.assertTrue((fake_home / ".claude" / "agents" / "comment-sicko.md").is_symlink())
            self.assertTrue((claude_skills / "ask-tin" / "SKILL.md").is_file())
            self.assertTrue((claude_skills / "touch-grass" / "SKILL.md").is_file())
            self.assertTrue((claude_skills / "understand" / "SKILL.md").is_file())
            self.assertTrue((claude_skills / "pr-review-bot" / "SKILL.md").is_file())
            self.assertTrue((claude_skills / "pstack-tdd" / "SKILL.md").is_file())
            self.assertTrue((claude_skills / "pstack-teach" / "SKILL.md").is_file())

            # Second install must be idempotent (0 linked, 0 updated, 0 warnings)
            r2 = run_cmd(["bash", str(INSTALL_SCRIPT), "--target", "claude"], env=env)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertIn("linked=0 updated=0", r2.stdout)
            self.assertIn("warnings=0", r2.stdout)

            # Local custom directory must remain untouched
            self.assertTrue((claude_skills / "custom-local-dir").is_dir())
            self.assertFalse((claude_skills / "custom-local-dir").is_symlink())


if __name__ == "__main__":
    unittest.main()
