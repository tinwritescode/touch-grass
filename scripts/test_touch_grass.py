#!/usr/bin/env python3
"""End-to-end verification tests for touch-grass scripts and repo integrity."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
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
            for req in ["agents/comment-sicko.md", "scripts/install.sh", "NOTICE.md", "README.md"]:
                p = root / req
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("ok\n", encoding="utf-8")
            (root / ".claude-plugin").mkdir(parents=True, exist_ok=True)
            (root / ".claude-plugin" / "plugin.json").write_text('{"name":"touch-grass"}\n', encoding="utf-8")
            good = root / "skills" / "good"
            (good / "references").mkdir(parents=True, exist_ok=True)
            (good / "SKILL.md").write_text(
                "---\nname: good\ndescription: Good skill\n---\nRead [ref](references/ref.md).\n",
                encoding="utf-8",
            )
            (good / "references" / "ref.md").write_text("Back to [skill](../SKILL.md).\n", encoding="utf-8")
            self.assertEqual(mod.check_repo(root), [])

            # Defects: name mismatch, broken link in a SKILL.md, broken link in a reference, nested SKILL.md, stale pstack ref.
            (root / "skills" / "bad").mkdir(parents=True, exist_ok=True)
            (root / "skills" / "bad" / "SKILL.md").write_text(
                "---\nname: wrong-name\ndescription: Bad skill\n---\nSee [missing](../nope/SKILL.md) and `pstack:comment-sicko`.\n",
                encoding="utf-8",
            )
            (good / "references" / "ref.md").write_text("See [gone](gone.md).\n", encoding="utf-8")
            (good / "references" / "old").mkdir()
            (good / "references" / "old" / "SKILL.md").write_text("old\n", encoding="utf-8")
            joined = "\n".join(mod.check_repo(root))
            self.assertIn("does not match folder name", joined)
            self.assertIn("Broken relative link in skills/bad/SKILL.md -> ../nope/SKILL.md", joined)
            self.assertIn("Stale pstack reference (pstack:comment-sicko) in skills/bad/SKILL.md", joined)
            self.assertIn("Broken relative link in skills/good/references/ref.md -> gone.md", joined)
            self.assertIn("Nested SKILL.md (rename it): skills/good/references/old/SKILL.md", joined)


class TestInstaller(unittest.TestCase):
    def test_clean_room_idempotent_migration_and_prune(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            fake_home.mkdir()
            claude_skills = fake_home / ".claude" / "skills"
            claude_skills.mkdir(parents=True)

            # An old clone's symlink, plus one local non-symlink folder
            old_repo = Path(tmp) / "old" / "touch-grass" / "skills"
            (old_repo / "ship").mkdir(parents=True)
            (claude_skills / "ship").symlink_to(old_repo / "ship")
            (claude_skills / "custom-local-dir").mkdir()
            # Links left by the old 120-skill layout: one skill and one agent this repo no longer ships.
            (claude_skills / "ask-matt").symlink_to(REPO_ROOT / "skills" / "ask-matt")
            agents_dir = fake_home / ".claude" / "agents"
            agents_dir.mkdir(parents=True)
            (agents_dir / "poteto-agent.md").symlink_to(REPO_ROOT / "agents" / "poteto-agent.md")
            # A dangling link that is not ours stays, with a warning.
            (claude_skills / "someone-else").symlink_to(Path(tmp) / "elsewhere" / "skill")

            env = {"HOME": str(fake_home)}
            bin_dir = fake_home / ".local" / "bin"
            bot_link = bin_dir / "pr-review-bot"
            bot_script = REPO_ROOT / "skills" / "pr-review-bot" / "scripts" / "pr-review-bot"

            dry = run_cmd(["bash", str(INSTALL_SCRIPT), "--dry-run"], env=env)
            self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
            self.assertIn(f"[link] {bot_link} -> {bot_script}", dry.stdout)
            self.assertIn(f"{bin_dir} is not on PATH", dry.stderr)
            self.assertFalse(bin_dir.exists())

            # First install
            r1 = run_cmd(["bash", str(INSTALL_SCRIPT), "--target", "claude"], env=env)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertIn("[migrate] ship", r1.stdout)
            self.assertIn("[prune] ask-matt", r1.stdout)
            self.assertFalse((claude_skills / "ask-matt").is_symlink())
            self.assertFalse((agents_dir / "poteto-agent.md").is_symlink())
            self.assertTrue((claude_skills / "someone-else").is_symlink())
            self.assertEqual(
                os.readlink(claude_skills / "ship"),
                str(REPO_ROOT / "skills" / "ship"),
            )
            self.assertTrue((fake_home / ".claude" / "agents" / "comment-sicko.md").is_symlink())
            self.assertEqual(bot_link.readlink(), bot_script)
            for name in ["ask-tin", "night-ship", "ship", "review", "understand", "debug", "plan", "babysit", "session", "tune", "pr-review-bot", "ub-mode"]:
                self.assertTrue((claude_skills / name / "SKILL.md").is_file(), name)

            # Second install must be idempotent (0 linked, 0 updated, 0 warnings)
            r2 = run_cmd(["bash", str(INSTALL_SCRIPT), "--target", "claude"], env=env)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertIn("linked=0 updated=0", r2.stdout)
            self.assertIn("warnings=1", r2.stdout)  # the foreign dangling link
            self.assertEqual(bot_link.readlink(), bot_script)

            bot_link.unlink()
            bot_link.write_text("local executable")
            forced = run_cmd(["bash", str(INSTALL_SCRIPT), "--force"], env=env)
            self.assertEqual(forced.returncode, 0, forced.stdout + forced.stderr)
            self.assertEqual(bot_link.read_text(), "local executable")
            self.assertFalse(bot_link.is_symlink())

            # Local custom directory must remain untouched
            self.assertTrue((claude_skills / "custom-local-dir").is_dir())
            self.assertFalse((claude_skills / "custom-local-dir").is_symlink())


if __name__ == "__main__":
    unittest.main()
