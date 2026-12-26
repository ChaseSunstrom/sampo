"""T-6403: Claude accounts as a pool (accounts.py). Each account has its own config folder and usage windows; the work goes
to the account with headroom, moves on at a usage limit, and the weekly window resets Saturday 09:00 local."""
import datetime
import json
import os
import shutil
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from helpers import ForemanTestCase

from sampo import accounts as acc


def local(*a):
    return datetime.datetime(*a).timestamp()


class UsageFile(unittest.TestCase):
    """T-9322. Synthetic usage only, no registered accounts or providers."""

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        state = mock.patch.object(acc.c, "state_dir", return_value=folder.name)
        state.start()
        self.addCleanup(state.stop)
        self.path = Path(folder.name, acc.LEDGER)
        self.now = 1700000000
        self.limits = {"seven_day": {"used_percentage": 21, "resets_at": self.now + 600}}  # T-14913: the weekly window alone counts

    def _check_preserved(self, contents):
        self.path.write_bytes(contents)
        self.assertEqual(acc.headroom("a", self.now), acc.NEUTRAL)
        acc.record("a", self.limits, self.now)
        self.assertEqual(self.path.read_bytes(), contents)
        self.assertIsNone(acc.fail_over("a", self.now))
        self.assertEqual(self.path.read_bytes(), contents)

    def test_invalid_document_is_never_replaced_by_either_writer(self):
        for raw in (b'{"b": {"five_hour": ', b'{"b":"\xff"}', b'[{"b": {}}]', b'null', b''):
            with self.subTest(raw=raw):
                self._check_preserved(raw)

    def test_failed_read_preserves_an_existing_document(self):
        with mock.patch.object(acc.json, "load", side_effect=OSError("simulated read failure")):
            self._check_preserved(b'{"b": {"limited_until": 42}}')

    def test_registry_strict_load_still_reports_non_object_json(self):
        Path(self.path.parent, acc.REGISTRY).write_bytes(b'[]')
        with self.assertRaisesRegex(ValueError, "unreadable"):
            acc._load(acc.REGISTRY, strict=True)

    def test_missing_file_and_repaired_file_accept_updates(self):
        acc.record("a", self.limits, self.now)
        self.assertEqual(acc.headroom("a", self.now), 79.0)
        self._check_preserved(b'{')
        self.path.write_text('{"b": {"limited_until": 42}}', encoding="utf-8")
        acc.record("a", self.limits, self.now)
        acc.fail_over("a", self.now)
        self.assertEqual(acc._ledger()["b"]["limited_until"], 42)
        self.assertEqual(acc.headroom("a", self.now), 0.0)


class AccountList(unittest.TestCase):
    def test_explicit_list_reads_the_same_pool_as_bare_accounts_and_never_registers(self):
        from types import SimpleNamespace
        from sampo import cli
        with mock.patch.object(acc, "status", return_value=[]) as status, mock.patch.object(acc, "add") as add, \
                mock.patch.object(cli, "out", side_effect=lambda args, data, text: (data, text)):
            bare = cli.cmd_accounts(SimpleNamespace(words=[]))
            self.assertEqual(cli.cmd_accounts(SimpleNamespace(words=["list"])), bare)
            with self.assertRaises(cli.UsageError):
                cli.cmd_accounts(SimpleNamespace(words=["list", "add", "extra"]))
            self.assertEqual(status.call_count, 2)
            add.assert_not_called()


class Pool(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.a = os.path.join(self.tmp, "acct-a")
        self.b = os.path.join(self.tmp, "acct-b")
        os.makedirs(self.a)
        os.makedirs(self.b)  # both logged in: a folder that is not set up yet is skipped (test below)
        for d in (self.a, self.b):  # T-6823 review: logged in = a login file there (a folder alone is a pending login)
            with open(os.path.join(d, ".credentials.json"), "w", encoding="utf-8") as f:
                f.write("{}")
        acc.add("work", self.a)
        acc.add("home", self.b)
        # T-5706: pick() refuses a folder child_env would refuse; the test temp folders sit under /tmp, which is not
        # ours, so they count as trusted here. The refusal itself is tested below.
        from unittest import mock

        from sampo import ideas
        trust = mock.patch.object(ideas, "config_dir_problem", return_value="")
        trust.start()
        self.addCleanup(trust.stop)
        self.wed = local(2026, 11, 25, 12, 0)  # a Wednesday noon, local
        self.later = self.wed + 3600
        self.week_end = acc.next_reset(self.wed)

    def test_accounts_are_added_and_listed_from_the_command_line_and_next_shows_the_pool(self):  # T-13942
        third = os.path.join(self.tmp, "acct-c")
        said = self.fm("accounts", "add", "third", third).stdout
        self.assertIn("CLAUDE_CONFIG_DIR=", said, "the one hand step, the login, is named")
        self.assertEqual({a["name"]: a["config_dir"] for a in acc.accounts()},
                         {"work": self.a, "home": self.b, "third": third})
        self.assertEqual([r["name"] for r in json.loads(self.fm("accounts", "list", "--json").stdout)["accounts"]],
                         ["work", "home", "third"])
        top = self.fm("next").stdout
        self.assertRegex(top, r"work.* wk .*home.* wk ", "sampo next carries the pool's line")
        self.assertNotEqual(self.fm("accounts", "add", "fourth", check=False).returncode, 0, "a folder is asked for")

    def reading(self, name, used, now, window="seven_day"):
        """A statusline reading that stands for 3000 s after `now`."""
        acc.record(name, {window: {"used_percentage": used, "resets_at": now + 3000}}, now=now)

    def test_pool_picks_the_account_with_most_headroom(self):
        self.reading("work", 90, self.wed)
        self.reading("home", 20, self.wed)
        self.assertEqual(acc.pick(self.wed)["name"], "home")
        self.assertEqual(acc.env_for(self.wed), {"CLAUDE_CONFIG_DIR": self.b})

    def test_env_for_links_shared_settings_into_an_account_added_before_they_existed(self):
        from unittest import mock
        home = os.path.join(self.tmp, "home")
        os.makedirs(os.path.join(home, ".claude"))
        c_dir = os.path.join(self.tmp, "acct-c")
        os.makedirs(c_dir)
        with open(os.path.join(c_dir, ".credentials.json"), "w", encoding="utf-8") as f:  # logged in: a folder with no login is no choice
            f.write("{}")
        with mock.patch.dict(os.environ, {"HOME": home}):
            acc.add("third", c_dir)  # ~/.claude has no settings.json yet: nothing linked at registration
            self.assertFalse(os.path.lexists(os.path.join(c_dir, "settings.json")))
            open(os.path.join(home, ".claude", "settings.json"), "w").close()
            self.reading("work", 90, self.wed)
            self.reading("home", 90, self.wed)
            self.reading("third", 10, self.wed)
            self.assertEqual(acc.env_for(self.wed), {"CLAUDE_CONFIG_DIR": c_dir})
            self.assertTrue(os.path.islink(os.path.join(c_dir, "settings.json")))
            # T-6823 review: the lane start (serve) takes its account through pick_seeded, which links the same way
            open(os.path.join(home, ".claude", "CLAUDE.md"), "w").close()
            self.assertEqual(acc.pick_seeded(self.wed)["config_dir"], c_dir)
            self.assertTrue(os.path.islink(os.path.join(c_dir, "CLAUDE.md")))

    def test_pick_seeded_links_again_only_when_a_source_or_a_link_changed(self):  # T-13942
        from unittest import mock
        home = os.path.join(self.tmp, "home")
        os.makedirs(os.path.join(home, ".claude"))
        open(os.path.join(home, ".claude", "settings.json"), "w").close()
        with mock.patch.dict(os.environ, {"HOME": home}), mock.patch.object(acc, "_seed", wraps=acc._seed) as seed:
            self.reading("work", 10, self.wed)
            self.reading("home", 90, self.wed)
            d = acc.pick_seeded(self.wed)["config_dir"]  # the first pick of this folder seeds it
            n = seed.call_count
            self.assertEqual(acc.pick_seeded(self.wed)["config_dir"], d)
            self.assertEqual(seed.call_count, n, "same sources and links: no second _seed")
            open(os.path.join(home, ".claude", "CLAUDE.md"), "w").close()
            acc.pick_seeded(self.wed)
            self.assertEqual(seed.call_count, n + 1, "a shared file that appeared is linked on the next pick")
            self.assertTrue(os.path.islink(os.path.join(d, "CLAUDE.md")))
            os.remove(os.path.join(d, "CLAUDE.md"))  # a link removed by hand is made again
            acc.pick_seeded(self.wed)
            self.assertEqual(seed.call_count, n + 2)
            self.assertTrue(os.path.islink(os.path.join(d, "CLAUDE.md")))

    def test_pool_one_account_or_none_is_no_pool(self):
        os.remove(os.path.join(acc.c.state_dir(), acc.REGISTRY))
        self.assertEqual(acc.accounts(), [])
        self.assertEqual(acc.env_for(self.wed), {})
        acc.add("only", self.a)
        self.assertEqual(acc.accounts(), [])
        self.assertEqual(acc.env_for(self.wed), {})

    def test_pool_usage_limit_fails_over_until_its_reset(self):
        acc.record("work", {"seven_day": {"used_percentage": 40, "resets_at": self.week_end}}, now=self.wed)
        self.reading("home", 10, self.wed)
        nxt = acc.fail_over("home", self.wed, until=self.wed + 7200)
        self.assertEqual(nxt["name"], "work")
        self.assertEqual(acc.pick(self.wed)["name"], "work")
        self.assertEqual(acc.headroom("home", self.wed), 0.0)
        self.assertEqual(acc.pick(self.wed + 7201)["name"], "home")  # back once its limit has ended

    def test_pool_a_folder_not_set_up_yet_is_skipped(self):
        shutil.rmtree(self.b)  # registered, but not logged in yet: its folder does not exist (add seeded symlinks)
        self.assertEqual(acc.pick(self.wed)["name"], "work")
        self.assertEqual(acc.env_for(self.wed), {"CLAUDE_CONFIG_DIR": self.a})
        shutil.rmtree(self.a)
        self.assertIsNone(acc.pick(self.wed))
        self.assertEqual(acc.env_for(self.wed), {})

    def test_pool_a_registered_account_with_no_login_yet_is_no_choice(self):  # T-6823 review: a folder alone is a pending login
        os.remove(os.path.join(self.b, ".credentials.json"))
        self.assertEqual(acc.pick(self.wed)["name"], "work")
        self.assertEqual([r["name"] for r in acc._usable()], ["work"])

    def test_pool_a_limit_with_no_reading_waits_five_hours_not_for_the_weekly_reset(self):  # T-6823 review
        acc.fail_over("home", self.wed)
        self.assertEqual(acc._ledger()["home"]["limited_until"], self.wed + 5 * 3600)
        self.assertLess(self.wed + 5 * 3600, self.week_end)
        self.assertEqual(acc.headroom("home", self.wed), 0.0)
        self.assertGreater(acc.headroom("home", self.wed + 5 * 3600 + 1), 0.0)  # usable again once the five hours pass

    def test_pool_a_folder_child_env_refuses_is_no_choice(self):
        from unittest import mock

        from sampo import ideas

        def untrusted(env):  # the folder of "work" is one the child would not be started in
            return "unsafe" if env["CLAUDE_CONFIG_DIR"] == self.a else ""
        with mock.patch.object(ideas, "config_dir_problem", side_effect=untrusted):
            self.assertEqual(acc.pick(self.wed)["name"], "home")
            self.assertEqual(acc.env_for(self.wed), {"CLAUDE_CONFIG_DIR": self.b})

    def test_pool_headless_usage_limit_fails_over_by_its_folder(self):
        self.assertEqual(acc.pick(self.wed)["name"], "work")
        nxt = acc.fail_over_dir(self.a, self.wed)  # a child that printed the limit ran on this folder
        self.assertEqual(nxt["name"], "home")
        self.assertEqual(acc.pick(self.wed)["name"], "home")
        self.assertIsNone(acc.fail_over_dir(os.path.join(self.tmp, "no-such-account"), self.wed))

    def test_pool_a_headless_child_that_hits_the_limit_moves_the_pool_on(self):
        from unittest import mock

        from sampo import ideas
        now = time.time()
        limited = mock.Mock(returncode=1)
        limited.communicate.return_value = ("", "You've hit your limit · resets 9am")
        with mock.patch.object(ideas, "config_dir_problem", return_value=""), \
                mock.patch.object(ideas, "_popen", return_value=limited):  # the temp folders are not trusted config dirs
            self.assertEqual(acc.pick(now)["name"], "work")
            ideas.run_children([(["claude", "-p"], "prompt", "")], 30, "audit")
        self.assertEqual(acc.pick(now)["name"], "home")

    def test_pool_one_limited_account_does_not_stop_the_run(self):
        acc.fail_over("work", self.wed, until=self.wed + 9000)
        self.assertFalse(acc.all_limited(self.wed))  # home is free: the run keeps its parallel lanes
        acc.fail_over("home", self.wed, until=self.wed + 600)
        self.assertTrue(acc.all_limited(self.wed))  # every account is inside a limit: the run stops taking lanes

    def test_pool_no_usable_account_is_no_pool_to_stop(self):
        shutil.rmtree(self.a)
        shutil.rmtree(self.b)
        self.assertFalse(acc.all_limited(self.wed))  # nothing usable: no limit to stop the run for

    def test_pool_usage_limit_text_is_recognised_only_on_a_failed_exit(self):
        msg = "You've hit your limit · resets 9am"
        self.assertTrue(acc.usage_limited("", msg, 1))
        self.assertFalse(acc.usage_limited("", msg, 0))  # a clean exit is not a limit
        self.assertFalse(acc.usage_limited("some model text", "crash: bad flag", 1))
        self.assertFalse(acc.usage_limited(msg, "", 1))  # T-14059: plain model text on stdout is never a limit

    def test_pool_every_account_limited_picks_the_one_freeing_soonest(self):
        acc.fail_over("work", self.wed, until=self.wed + 9000)
        acc.fail_over("home", self.wed, until=self.wed + 600)
        self.assertEqual(acc.pick(self.wed)["name"], "home")

    def test_pool_weekly_reset_is_saturday_nine_local(self):
        self.assertEqual(self.week_end, local(2026, 11, 28, 9, 0))  # Wed -> Sat 28 Nov, 09:00
        self.assertEqual(acc.next_reset(local(2026, 11, 28, 9, 0)), local(2026, 12, 5, 9, 0))  # at 09:00: the next one
        self.assertEqual(acc.next_reset(local(2026, 11, 28, 8, 59)), local(2026, 11, 28, 9, 0))

    def test_pool_window_whose_reset_passed_counts_as_empty(self):
        self.reading("work", 95, self.wed)
        self.assertEqual(acc.headroom("work", self.wed + 1000), 5.0)
        self.assertEqual(acc.headroom("work", self.wed + 3001), 100.0)  # the reset passed: the window emptied

    def test_pool_status_shows_the_week_the_reset_and_the_pick(self):  # T-3848: the 5-hour reading is not read
        acc.record("work", {"five_hour": {"used_percentage": 30, "resets_at": self.wed + 3000},
                            "seven_day": {"used_percentage": 70, "resets_at": self.week_end}}, now=self.wed)
        acc.record("home", {"seven_day": {"used_percentage": 50, "resets_at": self.week_end}}, now=self.wed)
        rows = {r["name"]: r for r in acc.status(self.wed)}
        self.assertNotIn("five_hour", rows["work"])
        self.assertEqual(rows["work"]["seven_day"], 70.0)
        self.assertEqual(rows["home"]["seven_day"], 50.0)
        self.assertEqual(rows["work"]["resets"], self.week_end)
        self.assertEqual(sum(r["picked"] for r in rows.values()), 1)
        self.assertTrue(rows["home"]["picked"])

    def test_pool_describe_survives_a_reset_time_no_clock_can_show(self):  # T-6823 review: a hand-edited ledger
        line = acc.describe([{"name": "work", "picked": True, "five_hour": None, "seven_day": 10, "resets": 1e30,
                              "limited_for": 0}])
        self.assertIn("work (next)", line)
        self.assertIn("resets -", line)

    def test_pool_bad_name_or_home_folder_is_refused(self):
        with self.assertRaises(ValueError):
            acc.add("../evil", self.a)
        with self.assertRaises(ValueError):
            acc.add("ok", os.path.expanduser("~"))
        with self.assertRaises(ValueError):
            acc.add("ok", "relative/dir")

    def test_pool_account_with_no_reading_has_neutral_headroom(self):
        self.reading("work", 10, self.wed)
        self.assertEqual([r["name"] for r in acc.accounts()], ["work", "home"])
        self.assertEqual(acc.headroom("home", self.wed), acc.NEUTRAL)  # unknown is neither first nor last
        self.assertEqual(acc.pick(self.wed)["config_dir"], self.a)  # 90 free beats the unknown 50
        self.reading("home", 100, self.wed)  # a full reading is 0 free: work's 10 free still wins
        self.assertEqual(acc.pick(self.wed)["config_dir"], self.a)
        acc.record("home", {"seven_day": {"used_percentage": 100, "resets_at": self.wed - 1}}, now=self.wed - 10)
        self.assertEqual(acc.headroom("home", self.wed), 100.0)  # its reset passed: that window is empty

    def test_pool_next_line_names_the_week_the_pick_and_the_reset(self):  # T-3848: no 5h figure in the line
        acc.record("work", {"five_hour": {"used_percentage": 30, "resets_at": self.wed + 3000},
                            "seven_day": {"used_percentage": 70, "resets_at": self.week_end}}, now=self.wed)
        line = acc.describe(acc.status(self.wed))
        self.assertIn("work wk 70%", line)
        self.assertNotIn("5h", line)
        self.assertIn("home (next) wk -", line)  # home has no reading: unknown, and it is the pick
        self.assertIn("wk 70% resets " + datetime.datetime.fromtimestamp(self.week_end).strftime("%a %H:%M"), line)

    def test_pool_a_session_reading_lands_on_its_own_account(self):
        from unittest import mock
        now = time.time()
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.b}):
            acc.record_here({"seven_day": {"used_percentage": 60, "resets_at": now + 3600}}, now=now)
        rows = {r["name"]: r for r in acc.status(now)}
        self.assertEqual(rows["home"]["seven_day"], 60.0)
        self.assertIsNone(rows["work"]["seven_day"])

    def test_pool_full_weekly_window_locks_until_that_reset_and_no_five_hour_reading_counts(self):  # T-3848
        now = time.time()
        acc.record("home", {"five_hour": {"used_percentage": 100, "resets_at": now + 600},
                            "seven_day": {"used_percentage": 100, "resets_at": now + 3600}}, now=now)
        acc.fail_over("home", now)
        self.assertAlmostEqual(acc._ledger()["home"]["limited_until"], now + 3600, delta=1)  # not the 5-hour reset
        acc.record("work", {"seven_day": {"used_percentage": 96, "resets_at": now + 1800}}, now=now)
        acc.fail_over("work", now)  # not full: the soonest standing reset, not a later one
        self.assertAlmostEqual(acc._ledger()["work"]["limited_until"], now + 1800, delta=1)

    def test_pool_child_env_gets_the_picked_account_dir(self):
        from unittest import mock

        from sampo import ideas
        now = time.time()  # child_env reads the ledger at the real time
        acc.record("work", {"seven_day": {"used_percentage": 90, "resets_at": now + 3600}}, now=now)
        acc.record("home", {"seven_day": {"used_percentage": 5, "resets_at": now + 3600}}, now=now)
        with mock.patch.object(ideas, "config_dir_problem", return_value=""):  # the temp folder is not a trusted config dir
            self.assertEqual(ideas.child_env(read_only=True).get("CLAUDE_CONFIG_DIR"), self.b)

    def test_pool_a_folder_inside_a_repo_is_refused(self):
        repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(repo, ".git"))
        inside = os.path.join(repo, "acct")
        os.makedirs(inside)
        with self.assertRaises(ValueError):  # a config folder in a checkout would be a repo's files: refused
            acc.add("third", inside)

    def test_pool_a_git_entry_above_home_is_not_a_repo_of_the_account(self):  # T-14208: the walk stops at HOME
        home = os.path.join(self.tmp, "home")
        os.makedirs(os.path.join(self.tmp, ".git"))  # a repo above the user's home folder
        os.makedirs(os.path.join(home, "acct"))
        with mock.patch.dict(os.environ, {"HOME": home}):
            self.assertFalse(acc._in_a_repo(os.path.join(home, "acct")), "a .git above HOME is not seen")
            os.makedirs(os.path.join(home, ".git"))  # control: a repo at HOME itself is seen
            self.assertTrue(acc._in_a_repo(os.path.join(home, "acct")))

    def test_pool_a_symlinked_folder_is_refused(self):  # T-6823 review: a link points the login and the links elsewhere
        real = os.path.join(self.tmp, "real")
        os.makedirs(real)
        link = os.path.join(self.tmp, "link")
        os.symlink(real, link)
        with self.assertRaises(ValueError):
            acc.add("third", link)

    def test_pool_a_folder_already_used_by_another_account_is_refused(self):
        with self.assertRaises(ValueError):  # fail_over marks one name per folder: a second name would never be limited
            acc.add("again", self.a)

    def test_pool_a_hand_edited_non_number_used_is_no_reading(self):
        now = time.time()
        acc.record("work", {"seven_day": {"used_percentage": 90, "resets_at": now + 3600}}, now=now)
        with open(os.path.join(acc.c.state_dir(), acc.LEDGER), encoding="utf-8") as f:
            led = json.load(f)
        led["work"]["seven_day"]["used"] = "high"  # a hand edit: headroom and describe must not crash on it
        with open(os.path.join(acc.c.state_dir(), acc.LEDGER), "w", encoding="utf-8") as f:
            json.dump(led, f)
        self.assertTrue(0 <= acc.headroom("work", now=now) <= 100)  # no crash: the window is read as empty, as a passed reset is

    def test_pool_a_corrupt_registry_is_never_overwritten(self):
        path = os.path.join(acc.c.state_dir(), acc.REGISTRY)
        with open(path, "w", encoding="utf-8") as f:
            f.write("{not json")
        with self.assertRaises(ValueError):  # writing a new registry over it would drop the other accounts
            acc.add("third", self.a)
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "{not json")

    def test_pool_a_held_lock_times_out_instead_of_hanging(self):
        import fcntl
        os.makedirs(acc.c.state_dir(), exist_ok=True)
        with open(os.path.join(acc.c.state_dir(), "accounts.lock"), "a") as holder:
            fcntl.flock(holder, fcntl.LOCK_EX)
            with self.assertRaises(TimeoutError):
                with acc._locked(wait=0.2):
                    pass

    def test_pool_a_session_reading_matches_its_folder_by_realpath(self):
        from unittest import mock
        now = time.time()
        link = os.path.join(self.tmp, "home-link")
        os.symlink(self.b, link)
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": link}):
            acc.record_here({"seven_day": {"used_percentage": 60, "resets_at": now + 3600}}, now=now)
        self.assertEqual({r["name"]: r for r in acc.status(now)}["home"]["seven_day"], 60.0)

    def test_pool_usage_limit_is_read_from_a_short_last_line_of_stderr_or_the_result_row(self):
        self.assertTrue(acc.usage_limited("", "long log\nYou've hit your limit", 1))
        self.assertFalse(acc.usage_limited("", "x" * 400 + " hit your limit", 1))  # a long line is a log, not the limit
        self.assertFalse(acc.usage_limited("", "You've hit your limit\nthen it crashed", 1))
        row = json.dumps({"type": "result", "is_error": True, "result": "You've hit your limit · resets 9am"})
        self.assertTrue(acc.usage_limited(row, "", 1))  # the CLI's own result row, is_error true
        ok = json.dumps({"type": "result", "is_error": False, "result": "You've hit your limit"})
        self.assertFalse(acc.usage_limited(ok, "", 1))  # a result row that says it was no error

    def test_pool_quoted_limit_phrase_in_model_output_leaves_the_account_available(self):  # T-14059
        quoted = "Fixed the parser. The test asserts You've hit your limit"
        self.assertFalse(acc.usage_limited(quoted, "", 1))
        self.assertFalse(acc.usage_limited(quoted + "\nDone", "", 1))
        self.assertFalse(acc.reset_passed(self.b, self.wed + 10**9))  # no limit was recorded on home, so none reset
        self.assertTrue(acc.usage_limited("", "You've hit your limit", 1))  # the same phrase on stderr is the limit

    def test_pool_reset_passed_once_the_recorded_limit_ends(self):  # T-14059
        acc.fail_over("home", self.wed, until=self.wed + 600)
        self.assertFalse(acc.reset_passed(self.b, self.wed))
        self.assertTrue(acc.reset_passed(self.b, self.wed + 601))
        self.assertFalse(acc.reset_passed(self.a, self.wed + 601))  # work has no recorded limit: nothing has reset

    def test_pool_out_of_usage_is_a_limit_only_as_the_start_of_the_line(self):  # T-6823 review: ordinary output is no limit
        self.assertTrue(acc.usage_limited("", "You're out of usage · resets 9am", 1))
        self.assertTrue(acc.usage_limited("", "Out of usage - resets 9am", 1))
        self.assertFalse(acc.usage_limited("", "error: the pool ran out of usage counters", 1))
        self.assertFalse(acc.usage_limited("test_x ... the cache is out of usage, evicting", "", 1))
        self.assertFalse(acc.usage_limited("", "Traceback: worker out of usage budget", 1))

    def test_pool_usage_limit_is_read_from_a_headless_json_result_line(self):
        # T-6823 review: `claude -p --output-format json` ends on one long JSON line; its result text decides
        pad = '"usage":{' + ",".join(f'"k{i}":{i}' for i in range(60)) + "}"
        line = '{"type":"result","is_error":true,' + pad + ',"result":"You\'ve hit your limit · resets 9am"}'
        self.assertGreater(len(line), 300)
        self.assertTrue(acc.usage_limited(line, "", 1))
        ok = '{"type":"result","is_error":false,' + pad + ',"result":"a review that says you hit your limit"}'
        self.assertFalse(acc.usage_limited(ok, "", 1))  # a long model answer quoting the phrase is no limit
        self.assertFalse(acc.usage_limited('{"type":"result","result":"' + "x" * 400 + ' hit your limit"}', "", 1))

    def test_pool_a_bad_limit_value_in_the_ledger_is_no_lockout(self):
        os.makedirs(acc.c.state_dir(), exist_ok=True)
        with open(os.path.join(acc.c.state_dir(), acc.LEDGER), "w", encoding="utf-8") as f:
            json.dump({"home": {"limited_until": "soon"}, "work": "oops"}, f)
        self.assertFalse(acc.all_limited(self.wed))
        self.assertEqual(acc.pick(self.wed)["name"], "work")  # both unknown: registry order, no crash

    def test_pool_shared_settings_are_linked_into_an_account_folder(self):
        from unittest import mock
        fake_home = os.path.join(self.tmp, "fake-home")
        os.makedirs(os.path.join(fake_home, ".claude"))
        with open(os.path.join(fake_home, ".claude", "settings.json"), "w", encoding="utf-8") as f:
            f.write("{}")
        fresh = os.path.join(self.tmp, "acct-c")  # not created: add() makes the folder, then links into it
        with mock.patch.dict(os.environ, {"HOME": fake_home}):
            acc.add("c", fresh)
        self.assertTrue(os.path.islink(os.path.join(fresh, "settings.json")))  # hooks and plugins read the same settings
