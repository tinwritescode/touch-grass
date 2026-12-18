import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

_path = os.path.join(os.path.dirname(__file__), "pr-review-bot")
_loader = importlib.machinery.SourceFileLoader("pr_review_bot", _path)
_spec = importlib.util.spec_from_loader("pr_review_bot", _loader)
bot = importlib.util.module_from_spec(_spec)
_loader.exec_module(bot)

REPOS = {"acme/app": "/src/app"}
T0 = 1_000_000.0  # seconds since epoch
MIN = 60


def pr(number=1, sha="a" * 40, repo="acme/app", draft=False, bot_author=False):
    return {"repo": repo, "number": number, "headSha": sha, "isDraft": draft, "authorIsBot": bot_author}


class DailyCap(unittest.TestCase):
    def test_default_positive_and_unlimited_caps(self):
        for config, cap in [({}, 1000), ({"daily_cap": 12}, 12),
                            ({"daily_cap": 0}, None), ({"daily_cap": None}, None)]:
            with self.subTest(config=config):
                self.assertEqual(bot.parse_daily_cap(config), cap)

    def test_invalid_caps_point_to_the_fix(self):
        for raw in (-1, True, False, 0.0, 1.5, "50", [], {}):
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, "pr-review-bot cap 1000"):
                bot.parse_daily_cap({"daily_cap": raw})


class Config(unittest.TestCase):
    def test_recognizes_github_remotes_with_or_without_dot_git(self):
        for prefix in ("git@github.com:", "ssh://git@ssh.github.com:443/", "https://github.com/"):
            for suffix in ("", ".git"):
                with self.subTest(prefix=prefix, suffix=suffix):
                    self.assertEqual(bot.repo_from_remote(f"{prefix}Acme/app{suffix}"), "Acme/app")
        with self.assertRaisesRegex(ValueError, "pr-review-bot add Acme/app"):
            bot.repo_from_remote("git@github.com:Acme/app.git", expected="other/app")
        with self.assertRaisesRegex(ValueError, "GitHub"):
            bot.repo_from_remote("https://gitlab.com/Acme/app.git")

    def test_config_merge_preserves_other_keys_and_replaces_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            before = {"repos": REPOS, "daily_cap": 20, "other": {"a": 1}}
            after = {**before, "repos": {**REPOS, "acme/tools": "/src/tools"}}
            with patch.object(bot, "CONFIG", str(path)):
                path.write_text(json.dumps(before))
                merged = bot.merge_repo(bot.read_config(), "acme/tools", "/src/tools")
                with patch.object(bot.os, "replace", side_effect=OSError("interrupted")):
                    with self.assertRaisesRegex(OSError, "interrupted"):
                        bot.write_json(path, merged)
                self.assertEqual(bot.read_config(), before)
                self.assertEqual(list(path.parent.iterdir()), [path])
                bot.write_json(path, merged)
                self.assertEqual(bot.read_config(), after)
                self.assertEqual(bot.merge_repo(after, "ACME/TOOLS"), before)

    def test_add_registers_a_missing_t3_project_then_cap_and_remove_preserve_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp).resolve()
            path = clone / "config.json"
            path.write_text('{"other":true,"daily_cap":-1}')
            output = io.StringIO()
            (clone / "sub").mkdir()
            answers = {"rev-parse": f"{clone}\n", "remote": "git@github.com:acme/app.git"}
            with patch.object(bot, "CONFIG", str(path)), patch.object(bot.os, "getcwd", return_value=str(clone / "sub")), \
                    patch.object(bot, "git", side_effect=lambda _clone, cmd, *rest: answers[cmd]), \
                    patch.object(bot, "run_t3", side_effect=[(1, bot.NO_PROJECT), (0, "added")]) as t3, \
                    contextlib.redirect_stdout(output):
                bot.add_repo()
                t3.assert_called_with("project", "add", str(clone))
                bot.set_cap("off")
                self.assertEqual(bot.read_config(),
                                 {"other": True, "daily_cap": None, "repos": {"acme/app": str(clone)}})
                bot.remove_repo("acme/app")
                self.assertEqual(bot.read_config(), {"other": True, "daily_cap": None, "repos": {}})
            self.assertIn(f"Added acme/app from {clone}", output.getvalue())
            self.assertIn("Daily cap: unlimited", output.getvalue())

    def test_doctor_reports_missing_project_and_stopped_job_with_fixes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"repos": {"acme/app": tmp}}))
            output = io.StringIO()
            with patch.object(bot, "CONFIG", str(path)), \
                    patch.object(bot, "gh", return_value=""), \
                    patch.object(bot, "git", return_value="https://github.com/acme/app"), \
                    patch.object(bot, "T3", "/fake/bin/t3"), \
                    patch.object(bot.os, "access", return_value=True), \
                    patch.object(bot, "run_t3", return_value=(1, bot.NO_PROJECT)), \
                    patch.object(bot, "load_state", return_value={}), \
                    patch.object(bot, "poller_loaded", return_value=False), \
                    contextlib.redirect_stdout(output):
                self.assertEqual(bot.doctor(), 1)
            self.assertIn("✓ T3 Code reachable", output.getvalue())
            self.assertIn(f"✗ acme/app T3 project. Fix with: /fake/bin/t3 project add {tmp}", output.getvalue())
            self.assertIn("✗ launchd poller is off. Fix with: pr-review-bot on", output.getvalue())

    def test_doctor_reports_a_missing_clone_and_an_origin_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "config.json"
            missing = Path(tmp) / "missing"
            config_path.write_text(json.dumps({"repos": {"acme/app": str(missing), "acme/tools": tmp}}))
            output = io.StringIO()
            with patch.object(bot, "CONFIG", str(config_path)), \
                    patch.object(bot, "gh", return_value=""), \
                    patch.object(bot, "git", return_value="git@github.com:someone/tools.git"), \
                    patch.object(bot.os, "access", return_value=True), \
                    patch.object(bot, "run_t3", return_value=(1, "connection refused")), \
                    patch.object(bot, "load_state", return_value={}), \
                    patch.object(bot, "poller_loaded", return_value=True), \
                    contextlib.redirect_stdout(output):
                self.assertEqual(bot.doctor(), 1)
            self.assertIn(f"git clone https://github.com/acme/app.git {missing}", output.getvalue())
            self.assertIn("origin mismatch. Fix with: pr-review-bot add acme/tools /path/to/its/clone", output.getvalue())
            self.assertIn("✗ acme/tools T3 project could not be checked", output.getvalue())

    def test_uninstall_keeps_cleaning_after_an_unreadable_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config, state_dir, widgets = root / "config.json", root / "state", root / "widgets"
            for directory in (config, state_dir, widgets):
                directory.mkdir()
            (widgets / "pr-review-bot.json").touch()
            output = io.StringIO()
            with patch.multiple(bot, CONFIG=str(config), STATE_DIR=str(state_dir), PLIST=str(root / "agent.plist"),
                                BARHUB_WIDGETS_DIR=str(widgets)), \
                    patch.object(bot, "launchctl", return_value=subprocess.CompletedProcess([], 0)) as launchctl, \
                    contextlib.redirect_stdout(output):
                self.assertEqual(bot.uninstall(), 1)
            launchctl.assert_called()
            self.assertIn(f"kept {config}", output.getvalue())
            self.assertEqual((state_dir.exists(), (widgets / "pr-review-bot.json").exists()), (False, False))

    def test_uninstall_keeps_malformed_config_so_refs_can_be_cleaned_later(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.json"
            config.write_text("{broken")
            with patch.multiple(bot, CONFIG=str(config), STATE_DIR=str(Path(tmp) / "state"),
                                PLIST=str(Path(tmp) / "agent.plist"), BARHUB_WIDGETS_DIR=str(Path(tmp) / "w")), \
                    patch.object(bot, "launchctl", return_value=subprocess.CompletedProcess([], 0)), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(bot.uninstall(), 1)
            self.assertEqual(config.read_text(), "{broken")

    def test_uninstall_unloads_and_removes_files_and_only_bot_refs(self):
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp)
            config = clone / "config.json"
            config.write_text(json.dumps({"repos": {"acme/app": tmp}}))
            state_dir = clone / "state"
            state_dir.mkdir()
            (state_dir / "poll.log").touch()
            plist = clone / "agent.plist"
            plist.touch()
            widgets = clone / "widgets"
            widgets.mkdir()
            widget = widgets / "pr-review-bot.json"
            widget.touch()
            other_widget = widgets / "other.json"
            other_widget.touch()
            with patch.multiple(bot, CONFIG=str(config), STATE_DIR=str(state_dir), PLIST=str(plist),
                                BARHUB_WIDGETS_DIR=str(widgets)), \
                    patch.object(bot, "launchctl", return_value=subprocess.CompletedProcess([], 0)), \
                    patch.object(bot, "git", side_effect=["delete refs/pr-review-bot/1\n", ""]) as git, \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(bot.uninstall(), 0)
            self.assertEqual(git.call_args_list[0].args, (tmp, "for-each-ref", "--format=delete %(refname)",
                                                         "refs/pr-review-bot/"))
            git.assert_called_with(tmp, "update-ref", "--stdin", input="delete refs/pr-review-bot/1\n")
            self.assertTrue(other_widget.exists())
            self.assertTrue(all(not path.exists() for path in (config, state_dir, plist, widget)))


class PickDue(unittest.TestCase):
    def test_new_request_fires_immediately(self):
        due, _ = bot.pick_due([pr()], {}, REPOS, T0)
        self.assertEqual(due["number"], 1)

    def test_a_new_push_restarts_the_quiet_period(self):
        with patch.object(bot, "QUIET", 3 * MIN):
            _, state = bot.pick_due([pr()], {}, REPOS, T0)
            _, state = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + 2 * MIN)
            due, _ = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + 4 * MIN)
            self.assertIsNone(due)
            due, _ = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + 5 * MIN)
            self.assertEqual(due["headSha"], "b" * 40)

    def test_the_same_head_sha_fires_again_only_after_30_minutes(self):
        due, state = bot.pick_due([pr()], {}, REPOS, T0)
        self.assertIsNotNone(due)
        state = bot.delivered(state, due)
        due, state = bot.pick_due([pr()], state, REPOS, T0 + 29 * MIN)
        self.assertIsNone(due)
        due, _ = bot.pick_due([pr()], state, REPOS, T0 + 30 * MIN)
        self.assertIsNotNone(due)

    def test_a_new_commit_on_the_same_pr_fires_immediately(self):
        due, state = bot.pick_due([pr(sha="a" * 40)], {}, REPOS, T0)
        self.assertEqual(due["headSha"], "a" * 40)
        state = bot.delivered(state, due)
        due, state = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + 30)
        self.assertIsNotNone(due)
        self.assertEqual(due["headSha"], "b" * 40)

    def test_legacy_float_fired_state_fires_immediately_on_new_commit_and_cools_on_same_sha(self):
        legacy = {
            "fired": {"acme/app#1": T0},
            "started": {"acme/app#1": {"sha": "a" * 40, "at": T0}},
        }
        due, _ = bot.pick_due([pr(sha="a" * 40)], legacy, REPOS, T0 + 30)
        self.assertIsNone(due)
        due, _ = bot.pick_due([pr(sha="b" * 40)], legacy, REPOS, T0 + 30)
        self.assertIsNotNone(due)
        self.assertEqual(due["headSha"], "b" * 40)

    def test_a_failed_start_retries_after_retry_gap(self):
        due, state = bot.pick_due([pr()], {}, REPOS, T0)
        self.assertIsNotNone(due)
        due, state = bot.pick_due([pr()], state, REPOS, T0 + MIN)
        self.assertIsNone(due)
        due, _ = bot.pick_due([pr()], state, REPOS, T0 + bot.RETRY_GAP)
        self.assertIsNotNone(due)

    def test_custom_daily_cap_stops_after_n_runs_until_tomorrow(self):
        day = 86_400 * 20_000  # one day later is a new local date in any time zone
        prs = [pr(number=n) for n in range(1, 6)]
        state = {}
        fired = []
        for tick in range(1, 6):
            due, state = bot.pick_due(prs, state, REPOS, day + tick, daily_cap=3)
            fired.append(due and due["number"])
            if due:
                state = bot.delivered(state, due)
        self.assertEqual(fired, [1, 2, 3, None, None])
        due, _ = bot.pick_due(prs, state, REPOS, day + 86_400, daily_cap=3)
        self.assertEqual(due["number"], 4)

    def test_custom_cap_blocks_due_prs_and_unlimited_allows_them(self):
        prs = [pr(number=1), pr(number=2)]
        due, state = bot.pick_due(prs, {}, REPOS, T0, daily_cap=1)
        self.assertEqual(due["number"], 1)
        state = bot.delivered(state, due)
        due, _ = bot.pick_due(prs, state, REPOS, T0, daily_cap=1)
        self.assertIsNone(due)
        due, _ = bot.pick_due(prs, {**state, "count": 10_000}, REPOS, T0, daily_cap=None)
        self.assertEqual(due["number"], 2)

    def test_skips_drafts_bot_authors_and_repos_not_in_the_config(self):
        for skipped in (pr(draft=True), pr(bot_author=True), pr(repo="other/repo")):
            _, state = bot.pick_due([skipped], {}, REPOS, T0)
            due, _ = bot.pick_due([skipped], state, REPOS, T0 + 60 * MIN)
            self.assertIsNone(due, skipped)

    def test_a_failed_delivery_uses_no_daily_run(self):
        prs = [pr(number=n) for n in range(1, 6)]
        state = {}
        for tick in range(1, 6):
            due, state = bot.pick_due(prs, state, REPOS, T0 + tick, daily_cap=3)
            self.assertIsNotNone(due)

    def test_a_sol_request_skips_the_wait_but_counts_toward_the_daily_cap(self):
        ask = sol(comment_id=7)
        due, state = bot.pick_due([], {}, REPOS, T0, [ask], daily_cap=3)
        self.assertEqual((due["number"], due["commentId"], due["sol"]), (1, 7, True))
        due, _ = bot.pick_due([], {"day": state["day"], "count": 3}, REPOS, T0, [ask], daily_cap=3)
        self.assertIsNone(due)

    def test_a_sol_request_retries_after_retry_gap_on_failure_and_waits_gap_after_delivery(self):
        due, state = bot.pick_due([], {}, REPOS, T0, [sol()])
        self.assertIsNotNone(due)
        retry_early, state = bot.pick_due([], state, REPOS, T0 + MIN, [sol()])
        self.assertIsNone(retry_early)
        retried, state = bot.pick_due([], state, REPOS, T0 + bot.RETRY_GAP, [sol()])
        self.assertIsNotNone(retried)
        state = bot.delivered(state, retried)
        too_soon, state = bot.pick_due([], state, REPOS, T0 + bot.RETRY_GAP + 29 * MIN, [sol()])
        self.assertIsNone(too_soon)
        after_gap, _ = bot.pick_due([], state, REPOS, T0 + bot.RETRY_GAP + 30 * MIN, [sol()])
        self.assertIsNotNone(after_gap)

    def test_a_sol_request_in_a_repo_not_in_the_config_is_skipped(self):
        due, _ = bot.pick_due([], {}, REPOS, T0, [sol(repo="other/repo")])
        self.assertIsNone(due)


def sol(comment_id=1, repo="acme/app"):
    return {"repo": repo, "number": 1, "headSha": "a" * 40, "commentId": comment_id}


def comment(body, association="MEMBER", reacted=False, comment_id=1):
    return {"databaseId": comment_id, "body": body, "authorAssociation": association, "reacted": reacted}


class SolRequests(unittest.TestCase):
    def requests(self, *comments):
        prs = [{"repo": "acme/app", "number": 1, "headSha": "a" * 40, "comments": list(comments)}]
        return [r["commentId"] for r in bot.sol_requests(prs, "tin")]

    def test_a_member_mentioning_you_with_the_command_asks_for_sol(self):
        self.assertEqual(self.requests(comment("Could you run this?\n@tin /sol-loop please")), [1])
        self.assertEqual(self.requests(comment("@Tin  /sol-loop", association="COLLABORATOR")), [1])

    def test_other_comments_are_not_requests(self):
        self.assertEqual(self.requests(
            comment("@tin /sol-loop", association="CONTRIBUTOR", comment_id=1),
            comment("@tin /sol-loop", reacted=True, comment_id=2),
            comment("@tin\n/sol-loop", comment_id=3),
            comment("@tinny /sol-loop", comment_id=4),
            comment("@tin /sol-loopy", comment_id=5),
            comment("/sol-loop", comment_id=6),
        ), [])


class Outcome(unittest.TestCase):
    def test_a_missing_project_or_t3_stops_the_bot_and_the_rest_retry(self):
        cases = [
            (0, "thread:project:1:2", "ok"),
            (1, "No T3 Code project matches '/src/app'. Pass a project id or a path inside a project.", "broken"),
            (127, "t3 not found", "broken"),
            (1, "connect ECONNREFUSED 127.0.0.1:3773", "retry"),
            (None, "timed out after 60 seconds", "retry"),
        ]
        for code, output, want in cases:
            self.assertEqual(bot.outcome(code, output), want, output)


class SummaryLine(unittest.TestCase):
    def test_reads_round_score_and_ci_from_the_summary(self):
        body = ("<!-- CODE_REVIEW_SUMMARY -->\n<sub>x</sub>\n\n"
                "## Code review r2: 7/10 at `abc123def`\n\n- nit\n\n**CI:** failed: lint.\n")
        self.assertEqual(bot.summary_line(body), "r2: 7/10 at `abc123def`, CI failed: lint.")

    def test_a_summary_in_the_older_format_has_no_round_line(self):
        body = "<!-- CODE_REVIEW_SUMMARY -->\n\n## Code review\n\n**Round 2 · head `c5ca046`**\n"
        self.assertEqual(bot.summary_line(body), "summary without a round heading")

    def test_no_summary_yet(self):
        self.assertEqual(bot.summary_line(""), "no review posted yet")


class DoctorHint(unittest.TestCase):
    def test_hint_is_added_once_without_a_double_period(self):
        self.assertEqual(bot.doctor_hint("gh failed."), "gh failed. Run `pr-review-bot doctor`.")
        hinted = "Clone for acme/app is missing. Run `pr-review-bot doctor`."
        self.assertEqual(bot.doctor_hint(hinted), hinted)


class BarHub(unittest.TestCase):
    BOT = ["/usr/bin/env", "PATH=/opt/bin", "/bin/python3", "/bin/pr-review-bot"]

    def widget(self, state=None, loaded=True, cap=50):
        return bot.barhub_widget(state or {}, loaded, cap, T0, "/bin/pr-review-bot", "/bin/python3", "/opt/bin")

    def test_running_widget_shows_local_day_count_and_actions(self):
        payload = self.widget({"day": bot.local_day(T0), "count": 2})
        self.assertEqual((payload["id"], payload["title"]), ("pr-review-bot", "PR Review Bot"))
        self.assertEqual((payload["status"], payload["subtitle"]), ("ok", "2/50 runs today"))
        self.assertEqual(payload["summary"], "Polling every 30 seconds.")
        self.assertEqual(payload["updatedAt"], "1970-01-12T13:46:40Z")
        self.assertEqual(payload["ttlSeconds"], bot.INTERVAL * 3)
        self.assertEqual([(action["label"], action.get("command")) for action in payload["actions"]],
                         [("Poll Now", [*self.BOT, "run"]), ("Pause", [*self.BOT, "off"]), ("Open Log", None)])
        self.assertEqual(payload["actions"][2]["kind"], "open_path")
        self.assertEqual(self.widget({"day": "2000-01-01", "count": 50})["subtitle"], "0/50 runs today")

    def test_interval_text_formats_seconds_and_minutes(self):
        for seconds, expected in ((1, "every second"), (30, "every 30 seconds"),
                                  (60, "every minute"), (300, "every 5 minutes")):
            with self.subTest(seconds=seconds), patch.object(bot, "INTERVAL", seconds):
                self.assertEqual(bot.interval_text(), expected)

    def test_paused_widget_offers_resume(self):
        payload = self.widget(loaded=False)
        self.assertEqual(payload["status"], "paused")
        self.assertEqual(payload["actions"][1]["label"], "Resume")
        self.assertEqual(payload["actions"][1]["command"][-1], "on")

    def test_broken_widget_shows_the_reason_and_doctor_command(self):
        payload = self.widget({"broken": "Missing project"}, loaded=False)
        self.assertEqual(payload["status"], "error")
        self.assertIn("Missing project", payload["summary"])
        self.assertIn("Run pr-review-bot doctor", payload["summary"])

    def test_failed_search_shows_an_error_while_polling_continues(self):
        payload = self.widget({"error": "gh search failed: bad token. Run `pr-review-bot doctor`."})
        self.assertEqual(payload["status"], "error")
        self.assertEqual(payload["actions"][1]["label"], "Pause")

    def test_missing_gh_is_saved_for_the_widget_and_fails_the_run(self):
        with patch.object(bot, "load_config", return_value={"repos": REPOS, "daily_cap": 5}), \
                patch.object(bot, "load_state", return_value={}), \
                patch.object(bot, "search", side_effect=FileNotFoundError("gh")), \
                patch.object(bot, "log"), patch.object(bot, "save_state") as save:
            self.assertEqual(bot.poll(), 1)
        self.assertIn("brew install gh", save.call_args.args[0]["error"])

    def test_poll_starts_all_due_prs_in_one_pass_and_stops_on_retry(self):
        prs = [pr(number=1), pr(number=2), pr(number=3)]
        saved = []
        with patch.object(bot, "load_config", return_value={"repos": REPOS, "daily_cap": None}), \
                patch.object(bot, "load_state", return_value={}), \
                patch.object(bot, "search", return_value=(prs, [])), \
                patch.object(bot, "start_review", return_value=(0, "mcp:ok")) as start, \
                patch.object(bot, "log"), patch.object(bot, "save_state", side_effect=saved.append):
            bot.poll()
        self.assertEqual([call.args[0]["number"] for call in start.call_args_list], [1, 2, 3])
        self.assertEqual(saved[-1]["count"], 3)

        saved.clear()
        with patch.object(bot, "load_config", return_value={"repos": REPOS, "daily_cap": None}), \
                patch.object(bot, "load_state", return_value={}), \
                patch.object(bot, "search", return_value=(prs, [])), \
                patch.object(bot, "start_review", side_effect=[(0, "mcp:ok"), (1, "connection refused")]) as start, \
                patch.object(bot, "log"), patch.object(bot, "save_state", side_effect=saved.append):
            bot.poll()
        self.assertEqual([call.args[0]["number"] for call in start.call_args_list], [1, 2])
        self.assertEqual(saved[-1]["count"], 1)

    def test_widget_actions_use_the_poller_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            plist = os.path.join(tmp, "job.plist")
            with patch.object(bot, "PLIST", plist), patch.dict(os.environ, {"PATH": "/narrow"}):
                self.assertEqual(bot.poller_path(), "/narrow")
                with open(plist, "wb") as f:
                    bot.plistlib.dump({"EnvironmentVariables": {"PATH": "/opt/homebrew/bin:/usr/bin"}}, f)
                self.assertEqual(bot.poller_path(), "/opt/homebrew/bin:/usr/bin")

    def test_cap_hint_clears_todays_runs_after_lowering_the_cap(self):
        self.assertEqual(bot.raise_cap_hint(5, 120), "Raise it with: pr-review-bot cap 240")

    def test_cap_reached_shows_the_fix_and_no_cap_keeps_running(self):
        state = {"day": bot.local_day(T0), "count": 5}
        payload = self.widget(state, cap=5)
        self.assertEqual((payload["status"], payload["subtitle"]), ("warning", "5/5 runs today"))
        self.assertIn("Raise it with: pr-review-bot cap 10", payload["summary"])
        unlimited = self.widget(state, cap=None)
        self.assertEqual((unlimited["status"], unlimited["subtitle"]), ("ok", "5 runs today (no cap)"))

    def test_eight_most_recent_items_distinguish_started_reviews_and_queued_heads(self):
        prs = [pr(number=n) for n in range(1, 11)]
        prior = {"seen": {bot.key(p): {"sha": p["headSha"], "since": T0 - MIN} for p in prs[:-1]}}
        due, state = bot.pick_due(prs, prior, REPOS, T0)
        self.assertEqual(due["number"], 1)
        self.assertEqual(self.widget(state)["items"][0]["badge"], "queued")
        state = bot.delivered(state, due)
        items = {item["id"]: item for item in self.widget(state)["items"]}
        self.assertEqual(len(items), 8)
        self.assertEqual(items["acme/app#1"]["badge"], "reviewed")
        self.assertEqual(items["acme/app#10"]["badge"], "queued")
        self.assertEqual(items["acme/app#10"]["url"], "https://github.com/acme/app/pull/10")
        self.assertEqual(next(iter(items)), "acme/app#1")
        due, state = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + MIN)
        self.assertEqual(due["headSha"], "b" * 40)
        self.assertEqual(self.widget(state)["items"][0]["badge"], "queued")

    def test_sync_noops_when_barhub_absent_and_is_atomic_when_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            widgets = root / "widgets"
            plist = root / "barhub.plist"
            with patch.multiple(bot, BARHUB_WIDGETS_DIR=str(widgets), BARHUB_PLIST=str(plist),
                                CONFIG=str(root / "config.json"), STATE=str(root / "state.json")), \
                    patch.object(bot, "poller_loaded", return_value=True) as loaded:
                self.assertFalse(bot.sync_barhub())
                loaded.assert_not_called()
                self.assertFalse(widgets.exists())
                plist.touch()
                self.assertTrue(bot.sync_barhub())
                target = Path(bot.widget_path())
                self.assertEqual(json.loads(target.read_text())["status"], "ok")
                plist.unlink()
                loaded.return_value = False
                self.assertTrue(bot.sync_barhub())
                self.assertEqual(json.loads(target.read_text())["status"], "paused")
                output = io.StringIO()
                with patch.object(bot.os, "replace", side_effect=OSError("interrupted")), \
                        contextlib.redirect_stdout(output):
                    self.assertFalse(bot.sync_barhub())
                self.assertIn("BarHub widget update failed: interrupted", output.getvalue())
                self.assertEqual(list(widgets.iterdir()), [target])
                self.assertEqual(json.loads(target.read_text())["status"], "paused")

    def test_run_refreshes_the_widget_even_when_polling_raises(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(bot, "STATE_DIR", tmp), \
                patch.object(bot, "sync_barhub") as sync, \
                patch.object(bot, "poll", side_effect=ValueError("poll failed")):
            with self.assertRaisesRegex(ValueError, "poll failed"):
                bot.run()
            sync.assert_called_once_with()

    def test_cap_command_updates_the_widget_and_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            widgets = root / "widgets"
            widgets.mkdir()
            state = root / "state.json"
            state.write_text(json.dumps({"day": bot.local_day(T0), "count": 5}))
            output = io.StringIO()
            with patch.multiple(bot, BARHUB_WIDGETS_DIR=str(widgets), BARHUB_PLIST=str(root / "barhub.plist"),
                                CONFIG=str(root / "config.json"), STATE=str(state), LOG=str(root / "poll.log")), \
                    patch.object(bot, "poller_loaded", return_value=True), \
                    patch.object(bot.time, "time", return_value=T0), contextlib.redirect_stdout(output):
                for value, want, line in (("5", "warning", "runs today: 5 of 5"),
                                          ("off", "ok", "runs today: 5 (no cap)")):
                    with patch.object(bot.sys, "argv", ["pr-review-bot", "cap", value]):
                        bot.main()
                    self.assertEqual(json.loads(Path(bot.widget_path()).read_text())["status"], want)
                    bot.status()
                    self.assertIn(line, output.getvalue())
            self.assertIn("Raise it with: pr-review-bot cap 10", output.getvalue())


if __name__ == "__main__":
    unittest.main()
