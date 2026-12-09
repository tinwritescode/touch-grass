import importlib.machinery
import importlib.util
import json
import os
import tempfile
import unittest
from unittest import mock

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


class PickDue(unittest.TestCase):
    def test_new_request_waits_for_the_quiet_period(self):
        due, state = bot.pick_due([pr()], {}, REPOS, T0)
        self.assertIsNone(due)
        due, _ = bot.pick_due([pr()], state, REPOS, T0 + 10 * MIN)
        self.assertEqual(due["number"], 1)

    def test_a_new_push_restarts_the_quiet_period(self):
        _, state = bot.pick_due([pr()], {}, REPOS, T0)
        _, state = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + 8 * MIN)
        due, _ = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + 12 * MIN)
        self.assertIsNone(due)
        due, _ = bot.pick_due([pr(sha="b" * 40)], state, REPOS, T0 + 18 * MIN)
        self.assertEqual(due["headSha"], "b" * 40)

    def test_the_same_pr_fires_again_only_after_30_minutes(self):
        _, state = bot.pick_due([pr()], {}, REPOS, T0)
        due, state = bot.pick_due([pr()], state, REPOS, T0 + 10 * MIN)
        self.assertIsNotNone(due)
        due, state = bot.pick_due([pr()], state, REPOS, T0 + 39 * MIN)
        self.assertIsNone(due)
        due, _ = bot.pick_due([pr()], state, REPOS, T0 + 40 * MIN)
        self.assertIsNotNone(due)

    def test_default_daily_cap_is_1000(self):
        self.assertEqual(bot.DEFAULT_DAILY_CAP, 1000)
        self.assertEqual(bot.DAILY_CAP, 1000)

    def test_custom_daily_cap_stops_after_n_runs_until_tomorrow(self):
        day = 86_400 * 20_000  # one day later is a new local date in any time zone
        prs = [pr(number=n) for n in range(1, 6)]
        _, state = bot.pick_due(prs, {}, REPOS, day, daily_cap=3)
        fired = []
        for tick in range(1, 6):
            due, state = bot.pick_due(prs, state, REPOS, day + 10 * MIN + tick, daily_cap=3)
            fired.append(due and due["number"])
            if due:
                state = bot.delivered(state)
        self.assertEqual(fired, [1, 2, 3, None, None])
        due, _ = bot.pick_due(prs, state, REPOS, day + 86_400, daily_cap=3)
        self.assertEqual(due["number"], 4)

    def test_unlimited_daily_cap_never_blocks(self):
        prs = [pr(number=n) for n in range(1, 6)]
        _, state = bot.pick_due(prs, {}, REPOS, T0, daily_cap=None)
        state = {**state, "count": 10_000}
        due, _ = bot.pick_due(prs, state, REPOS, T0 + 10 * MIN, daily_cap=None)
        self.assertEqual(due["number"], 1)

    def test_skips_drafts_bot_authors_and_repos_not_in_the_config(self):
        for skipped in (pr(draft=True), pr(bot_author=True), pr(repo="other/repo")):
            _, state = bot.pick_due([skipped], {}, REPOS, T0)
            due, _ = bot.pick_due([skipped], state, REPOS, T0 + 60 * MIN)
            self.assertIsNone(due, skipped)

    def test_a_failed_delivery_uses_no_daily_run(self):
        prs = [pr(number=n) for n in range(1, 6)]
        _, state = bot.pick_due(prs, {}, REPOS, T0, daily_cap=3)
        for tick in range(1, 6):
            due, state = bot.pick_due(prs, state, REPOS, T0 + 10 * MIN + tick, daily_cap=3)
            self.assertIsNotNone(due)

    def test_a_sol_request_skips_the_wait_but_counts_toward_the_daily_cap(self):
        ask = sol(comment_id=7)
        due, state = bot.pick_due([], {}, REPOS, T0, [ask], daily_cap=3)
        self.assertEqual((due["number"], due["commentId"], due["sol"]), (1, 7, True))
        due, _ = bot.pick_due([], {"day": state["day"], "count": 3}, REPOS, T0, [ask], daily_cap=3)
        self.assertIsNone(due)

    def test_a_sol_request_that_failed_to_start_retries_after_30_minutes(self):
        _, state = bot.pick_due([], {}, REPOS, T0, [sol()])
        due, state = bot.pick_due([], state, REPOS, T0 + 29 * MIN, [sol()])
        self.assertIsNone(due)
        due, _ = bot.pick_due([], state, REPOS, T0 + 30 * MIN, [sol()])
        self.assertIsNotNone(due)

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


class ConfigDailyCap(unittest.TestCase):
    def _load(self, payload):
        with tempfile.TemporaryDirectory() as tmp:
            clone = os.path.join(tmp, "repo")
            os.mkdir(clone)
            cfg_path = os.path.join(tmp, "config.json")
            data = {"repos": {"acme/app": clone}, **payload}
            with open(cfg_path, "w") as f:
                json.dump(data, f)
            with mock.patch.object(bot, "CONFIG", cfg_path):
                return bot.load_config()

    def test_omitted_daily_cap_defaults_to_1000(self):
        self.assertEqual(self._load({})["daily_cap"], 1000)

    def test_positive_int_daily_cap_is_preserved(self):
        self.assertEqual(self._load({"daily_cap": 250})["daily_cap"], 250)

    def test_zero_or_null_daily_cap_means_unlimited(self):
        self.assertIsNone(self._load({"daily_cap": 0})["daily_cap"])
        self.assertIsNone(self._load({"daily_cap": None})["daily_cap"])

    def test_invalid_daily_cap_exits(self):
        for bad in (-1, True, False, "100", 1.5, []):
            with self.assertRaises(SystemExit, msg=repr(bad)):
                self._load({"daily_cap": bad})


if __name__ == "__main__":
    unittest.main()
