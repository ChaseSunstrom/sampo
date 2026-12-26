"""T-1059: a self-change is a pre-registered trial: the metric it should move and by when; the digest grades it."""
import datetime
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import trials as tr


def ago(days):
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")


class Trials(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def events(self, per_day_before, per_day_after, age=10):
        """Corrections over the `age` days before the trial's registration and the `age` days after."""
        for d in range(1, 2 * age + 1):
            n = per_day_before if d > age else per_day_after
            for _ in range(n):
                with mock.patch.object(c, "now", lambda d=d: ago(d - 0.5)):
                    c.log_event(self.p, "correction", data={"text": "no"})

    def register(self, age=10, by=10):
        with mock.patch.object(c, "now", lambda: ago(age)):
            tr.add(self.p, "rule X", "corrections", by)

    def test_unchanged_rate_proposes_revert_and_halved_moved(self):
        self.events(5, 5)
        self.register()
        self.assertIn("no movement: propose revert", tr.lines(self.p)[-1])
        self.setUp()
        self.events(6, 3)
        self.register()
        self.assertIn("moved", tr.lines(self.p)[-1])
        self.assertNotIn("revert", tr.lines(self.p)[-1])

    def test_pending_before_due(self):
        self.register(age=4, by=10)
        self.assertIn("pending, 6 days left", tr.lines(self.p)[-1])

    def test_rule_add_with_moves_writes_a_trial_the_digest_prints(self):
        self.fm("rule", "add", "rm -rf", "--why", "no", "--moves", "corrections", "--by", "30")
        out = self.fm("digest").stdout
        self.assertIn("rule add rm -rf", out)
        self.assertIn("pending, 30 days left", out)

    def test_by_below_one_is_refused(self):
        from sampo import cli
        for by in (0, -3):
            with self.assertRaises(cli.UsageError):
                tr.add(self.p, "rule X", "corrections", by)
        self.assertEqual(tr.load(self.p), [])

    def test_malformed_trial_record_is_skipped_by_lines(self):
        c.write_atomic(tr._path(self.p), '[{"what": "x", "by": 0, "at": "bad"}, 5, {"what": "ok", "moves": "corrections", "by": 10, "at": "%s"}]' % ago(1))
        out = "\n".join(tr.lines(self.p))
        self.assertIn("ok: pending", out)
        self.assertNotIn("x:", out)

    def test_no_moves_records_nothing(self):
        self.fm("rule", "add", "rm -rf", "--why", "no")
        self.assertEqual(tr.load(self.p), [])
        self.assertNotIn("Trials", self.fm("digest").stdout)


class ShippedTrials(ForemanTestCase):
    """A part of Sampo that shipped with its bar written beforehand is graded on its own ledger rows, and says when it must go."""
    ROW = {"id": "X-1", "what": "the search for a red trunk", "event": "search_ran", "good": "named", "need": 2, "of": 3, "by": 14,
           "undo": "delete find_it"}

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"))
        with open(os.path.join(self.repo, "plugin", "lib", "sampo", "trials.py"), "w"):
            pass
        self.table = os.path.join(self.tmp, "shipped.json")
        self.start = os.path.join(self.p.dir, "shipped-trials.start.json")
        for patch in (mock.patch.object(tr, "SHIPPED", self.table), mock.patch.object(tr, "_lane_copy", return_value=False)):
            patch.start()
            self.addCleanup(patch.stop)

    def ship(self, age, named, **row):
        """The part in the table, its count started `age` days ago (None: not yet), and one row of its event per name."""
        with open(self.table, "w") as f:
            json.dump([dict(self.ROW, **row)], f)
        if age is not None:
            c.write_atomic(self.start, json.dumps({"X-1": ago(age)}))
        for x in named:
            c.log_event(self.p, "search_ran", data={"named": x})

    def verdict(self):
        return tr.grade_shipped(self.p, tr.shipped(self.p)[0])[0]

    def test_enough_good_rows_keep_it(self):
        self.ship(1, ["a", None])
        self.assertEqual(self.verdict(), "pending")
        c.log_event(self.p, "search_ran", data={"named": "b"})
        self.assertEqual(self.verdict(), "kept")
        self.assertIn("- the search for a red trunk: kept (2 of 3 good, bar 2 of 3)", tr.lines(self.p))

    def test_a_missed_bar_files_one_fix_that_says_how_it_goes(self):
        self.ship(1, ["a", None, None])
        tr.lines(self.p)
        self.assertEqual(c.load_briefs(self.p), [], "a read files nothing")
        for _ in range(2):
            self.assertIn("take out (1 of 3 good, bar 2 of 3): delete find_it", "\n".join(tr.lines(self.p, act=True)))
        self.assertEqual([b.meta["type"] for b in c.load_briefs(self.p)], ["FIX"])

    def test_the_first_digest_of_a_merged_version_starts_the_count(self):
        with mock.patch.object(c, "now", lambda: ago(0.1)):  # the old code's rows, enough to miss the bar
            self.ship(None, [None, None, None])
        with mock.patch.object(tr, "_lane_copy", return_value=True):
            tr.lines(self.p, act=True)
        self.assertIn("counts from the first digest", "\n".join(tr.lines(self.p)))
        self.assertFalse(os.path.exists(self.start), "a lane's copy or a read starts nothing")
        self.assertIn("pending, 14 days left (0 of 0 good", "\n".join(tr.lines(self.p, act=True)))
        with open(self.start) as f:
            began = f.read()
        with mock.patch.object(c, "now", lambda: ago(-1)):
            tr.lines(self.p, act=True)
        with open(self.start) as f:
            self.assertEqual(f.read(), began, "it starts once")
        self.assertEqual(c.load_briefs(self.p), [], "no false Take out")

    def test_a_row_without_the_field_counts_as_nothing(self):
        self.ship(1, ["a", "b"])
        for _ in range(3):
            c.log_event(self.p, "search_ran", data={"tries": 9})
        self.assertEqual(self.verdict(), "pending")
        c.log_event(self.p, "search_ran", data={"named": None})
        self.assertEqual(self.verdict(), "kept")

    def test_too_few_rows_by_its_day_are_no_verdict(self):
        self.ship(15, ["a", "b"])
        self.assertEqual(self.verdict(), "unmeasured")

    def test_rows_from_before_it_shipped_do_not_count_and_no_other_project_sees_it(self):
        with mock.patch.object(c, "now", lambda: ago(3)):
            c.log_event(self.p, "search_ran", data={"named": None})
        self.ship(1, ["a", "b", "c"])
        self.assertEqual(self.verdict(), "kept")
        os.remove(os.path.join(self.repo, "plugin", "lib", "sampo", "trials.py"))
        self.assertEqual(tr.shipped(self.p), [])

    def test_a_finding_is_good_once_its_task_is_done_in_whichever_project(self):
        from sampo import cli
        self.ship(1, [], only={"area": "links"}, everywhere=True, **{"good": "task done", "need": 1, "of": 2})
        other = c.find_project(self.other(), create=False)
        for p, status, area in ((self.p, "done", "links"), (other, "dropped", "links"), (other, "planned", "links"), (self.p, "done", "ci")):
            b = cli._create(p, f"finding {status} {area}", "FIX", "S", status, raw="x", net=False)
            c.log_event(p, "search_ran", task=b.id, data={"area": area})
        self.assertEqual(tr._shipped_rows(self.p, tr.shipped(self.p)[0], ago(1)), [True, False], "an open task is no answer yet")
        self.assertEqual(self.verdict(), "kept")

    def other(self):
        import subprocess
        root = os.path.join(self.tmp, "other")
        subprocess.run(["git", "init", "-q", root], check=True)
        self.fm("init", cwd=root)
        return root

    def test_the_shipped_table_itself_can_be_read(self):
        with open(os.path.join(c.PLUGIN_ROOT, "data", "shipped-trials.json"), encoding="utf-8") as f:
            table = json.load(f)
        self.assertEqual(len({row["id"] for row in table}), len(table))
        for row in table:
            with self.subTest(row=row["id"]):
                self.assertEqual(set(row) - {"only", "everywhere"}, {"id", "what", "by", "event", "good", "need", "of", "undo"})
                self.assertLessEqual(row["need"], row["of"])


class SelfFixTrials(ForemanTestCase):
    """T-2351: a task a trigger filed is a trial on its trigger's own key: the digest says whether that key came back."""
    KEY = "CONTEXT: https://ci.example/run/7, "

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def capture(self, days, source="ci", key=KEY, title="FIX: CI red on main"):
        from sampo import eco
        with mock.patch.object(c, "now", lambda: ago(days)):
            return eco.capture_once(self.p, f"{title}\n{key}", "FIX", source, key=key)[0]

    def fixed(self, sightings_before, finished=20):
        """A ci capture seen sightings_before times (the filing included), focused and finished `finished` days ago."""
        b = self.capture(finished + 5)
        for i in range(1, sightings_before):
            self.capture(finished + 5 - i * 0.1)
        with mock.patch.object(c, "now", lambda: ago(finished + 1)):
            c.log_event(self.p, "focus", task=b.id)
        with mock.patch.object(c, "now", lambda: ago(finished)):
            tr.register_fix(self.p, c.find_brief(self.p, b.id))
        return b

    def test_a_trigger_filed_capture_carries_its_trigger_and_key_and_a_user_one_registers_nothing(self):
        b = self.capture(1)
        self.assertEqual(b.meta.get("trigger"), "ci")
        self.assertTrue(b.meta.get("trigger_key"))
        self.assertIsNotNone(tr.register_fix(self.p, b))
        self.assertIsNone(tr.register_fix(self.p, b))  # once per task
        u = self.capture(1, source="user", key="CONTEXT: mine, ", title="FIX: my own")
        self.assertIsNone(tr.register_fix(self.p, u))
        self.assertEqual([t["task"] for t in tr.load(self.p) if t.get("kind") == "self-fix"], [b.id])

    def test_fm_task_done_registers_the_trial(self):
        b = self.capture(1)
        self.fm("task", "set", b.id, "--section", "Interpretation", "--text", "Reading 1: fix it. Reading 2: no.")
        self.fm("task", "ac", b.id, "add", "ok :: true")
        self.fm("task", "step", b.id, "add", "fix")
        self.fm("focus", b.id)
        self.fm("task", "evidence", b.id, "--step", "1", "--run", "true")
        self.fm("task", "check", b.id, "1", "--run", "true", check=False)
        self.fm("task", "set", b.id, "--section", "Regression test", "--text", "none: a test fixture")
        r = self.fm("task", "finish", b.id, "--run", "true", "--audit", "self: fixture", "--lesson", "x", check=False)
        self.assertEqual(c.find_brief(self.p, b.id).status, "done", r.stderr[:600])
        self.assertEqual([t["task"] for t in tr.load(self.p) if t.get("kind") == "self-fix"], [b.id])

    def verdict(self):
        return [ln for ln in tr.lines(self.p) if "Self-fix" in ln][-1]

    def test_held_when_the_key_stays_gone(self):
        self.fixed(3)
        self.assertIn("held: its key was seen 3 times", self.verdict())

    def test_didnt_hold_when_the_key_comes_back_and_the_fix_is_filed_once(self):
        b = self.fixed(3)
        self.capture(10)  # seen again inside the 14 days after the fix landed
        line = self.verdict()
        self.assertIn("didn't hold: its key was seen 3 times before the fix, 1 since", line)
        fixes = lambda: [x for x in c.load_briefs(self.p) if x.title.startswith(f"Self-fix {b.id} didn't hold")]  # noqa
        self.assertEqual(fixes(), [])  # fm trial only reads; the digest files it
        tr.lines(self.p, act=True)
        tr.lines(self.p, act=True)  # the digest runs again: the verdict is stored, nothing new is filed or logged
        self.assertEqual(len(fixes()), 1, [x.title for x in c.load_briefs(self.p)])
        self.assertIn("git revert", fixes()[0].section("Raw request"))
        self.assertIsNone(tr.register_fix(self.p, fixes()[0]))  # the trial's own FIX never trials itself (no loop)
        self.assertEqual([t.get("verdict") for t in tr.load(self.p)], ["didn't hold"])

    def test_two_fixes_for_one_key_that_did_not_hold_leave_one_open_fix_which_names_both(self):  # T-14179
        from sampo import eco
        first = self.fixed(3)
        self.fm("task", "drop", first.id, "fixed in fixture")
        with mock.patch.object(c, "now", lambda: ago(19)):  # the key's next task, and its fix landed the same day
            second = eco.capture_once(self.p, f"FIX: CI red on main\n{self.KEY}", "FIX", "ci", key=self.KEY,
                                      open_only=True)[0]
            tr.register_fix(self.p, second)
        self.assertNotEqual(first.id, second.id)
        self.capture(10)
        tr.lines(self.p, act=True)
        self.assertEqual([t.get("verdict") for t in tr.load(self.p)], ["didn't hold", "didn't hold"])
        fixes = [x for x in c.load_briefs(self.p) if x.meta.get("trigger") == "trial"]
        self.assertEqual(len(fixes), 1, [x.title for x in fixes])
        self.assertIn(first.id, fixes[0].title)
        self.assertIn(f"Self-fix {second.id} didn't hold either", fixes[0].section("Log"))

    def test_an_existing_concern_trial_cannot_file_or_earn_credit_from_a_repeat(self):
        """T-14657: an old pending trial can outlive the exemption added at registration."""
        from sampo import outcomes
        t = {"kind": "self-fix", "task": "T-9999", "trigger": "concern", "key": "report",
             "focus": ago(25), "at": ago(20), "by": 14, "what": "Old concern trial"}
        with mock.patch.object(c, "now", lambda: ago(17)):
            c.log_event(self.p, "trigger_seen", data={"key": t["key"], "trigger": "concern"})
        c.write_atomic(tr._path(self.p), json.dumps([t]))
        self.assertEqual(tr.grade(self.p, t)[0], "unmeasured")
        tr.lines(self.p, act=True)
        self.assertEqual(tr.load(self.p)[0]["verdict"], "unmeasured")
        self.assertEqual(list(c.load_briefs(self.p)), [], "a repeat is no failure report")
        c.write_atomic(tr._path(self.p), json.dumps([dict(t, verdict="held")]))
        with mock.patch.object(outcomes, "outcomes", return_value={t["task"]: {"survival": "survived", "fate": "held"}}):
            self.assertEqual(tr.held_fixes(self.p), {})

    def test_a_signal_filed_as_discovered_registers_by_its_trigger(self):  # T-2351 review: ci-red, did-not-hold, …
        from sampo import eco
        b = eco.capture_once(self.p, "FIX: CI on main is red at abc1234 (test)\nCI-red: abc1234", "FIX", "discovered",
                               key="CI-red: abc1234", trigger="ci-red", trial_key="ci:main:test")[0]
        self.assertEqual(b.meta.get("trigger"), "ci-red")
        mine = eco.capture_once(self.p, "FIX: something I noticed", "FIX", "discovered")[0]
        self.assertIsNone(mine.meta.get("trigger_key"))  # the session's own capture: no signal fired

    def test_a_ci_red_fix_registers_no_trial_and_an_old_one_files_nothing(self):  # T-5573
        from sampo import eco
        reds = [eco.capture_once(self.p, f"FIX: CI on main is red at {sha} (test)\nCI-red: {sha}", "FIX", "discovered",
                                 key=f"CI-red: {sha}", trigger="ci-red")[0] for sha in ("abc1234", "def5678")]
        for b in reds:
            self.assertIsNone(b.meta.get("trigger_key"))
            self.assertIsNone(tr.register_fix(self.p, b))
        self.assertEqual([t for t in tr.load(self.p) if t.get("kind") == "self-fix"], [])
        old = {"kind": "self-fix", "task": "T-9998", "trigger": "ci-red", "key": "CI-red: abc1234", "focus": ago(25),
               "at": ago(20), "by": 14, "what": "Old ci-red trial"}
        c.write_atomic(tr._path(self.p), json.dumps([old]))
        self.assertEqual(tr.grade(self.p, old)[0], "unmeasured")
        tr.lines(self.p, act=True)
        self.assertEqual(tr.load(self.p)[0]["verdict"], "unmeasured")
        self.assertEqual([b for b in c.load_briefs(self.p) if b.title.startswith("Self-fix")], [])
        ci = eco.capture_once(self.p, "FIX: CI failed on main: run 7\nCONTEXT: https://ci/7, ", "FIX", "ci",
                              key="CONTEXT: https://ci/7, ", trial_key="ci:main:test")[0]
        self.assertIsNotNone(tr.register_fix(self.p, ci))  # the cause-keyed ci trigger still trials

    def test_a_ci_failure_on_a_new_run_is_the_same_key(self):  # T-2351 review: the run URL changes every run
        from sampo import eco
        keys = []
        for run in (7, 8):
            with mock.patch.object(c, "now", lambda: ago(1)):
                eco.capture_once(self.p, f"CI failed on main: run {run}\nCONTEXT: https://ci/{run}, ", "FIX", "ci",
                                   key=f"CONTEXT: https://ci/{run}, ", trial_key="ci:main:test")
        seen = [e["data"]["key"] for e in c.ledger_events(self.p, ("trigger_seen",))]
        self.assertEqual(len(seen), 2)
        self.assertEqual(len(set(seen)), 1)

    def test_a_key_seen_only_when_filed_is_unmeasured_never_held(self):
        self.fixed(1)
        self.assertIn("unmeasured", self.verdict())

    def test_pending_until_due(self):
        self.fixed(3, finished=3)
        self.assertIn("pending", self.verdict())


class MinedFactTrials(ForemanTestCase):
    """T-10440: a cardmine pass that files card requests also files the top three as pre-registered trials, tagged
    mined (unverified); a rerun files none again."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        from sampo import cardmine, repeats
        self.cardmine = cardmine
        cands = [{"source": "pick_miss", "title": f"Card request {i}", "subject": f"subject {i}", "why": "why",
                  "count": count, "examples": [], "key": f"key-{i}"} for i, count in enumerate((9, 8, 7, 6, 5))]
        for name, val in (("_pick_misses", lambda rows: list(cands)), ("_covered", lambda cand, root: False)):
            patch = mock.patch.object(cardmine, name, val)
            patch.start()
            self.addCleanup(patch.stop)
        seq = mock.patch.object(repeats, "sequences", lambda p, days=30: {"sequences": [], "days": days,
                                                                         "truncated": False})
        seq.start()
        self.addCleanup(seq.stop)

    def mined(self):
        return [t for t in tr.load(self.p) if isinstance(t, dict) and t.get("kind") == "mined"]

    def test_a_mining_pass_files_the_top_three_as_mined_trials(self):
        r = self.cardmine.mine(self.p, bench=None)
        self.assertEqual(len(r["added"]), 5)
        trials = self.mined()
        self.assertEqual(len(trials), 3, trials)
        self.assertEqual({t["key"] for t in trials}, {"key-0", "key-1", "key-2"})  # the three most repeated
        for t in trials:
            self.assertTrue(t["what"].startswith("mined (unverified)"), t["what"])
            self.assertTrue(t["moves"], t)
            self.assertGreaterEqual(int(t["by"]), 1)
            self.assertTrue(t["at"], t)

    def test_a_rerun_files_no_duplicate_trials(self):
        self.cardmine.mine(self.p, bench=None)
        before = self.mined()
        self.assertEqual(self.cardmine.mine(self.p, bench=None)["added"], [])
        self.assertEqual(self.mined(), before)

    def test_a_busy_trials_lock_files_no_request_so_the_next_run_files_both(self):
        with mock.patch.object(tr, "add_mined", side_effect=c.LockTimeout("busy")):
            r = self.cardmine.mine(self.p, bench=None)
        self.assertEqual(r["added"], [])
        self.assertEqual(self.mined(), [])
        r = self.cardmine.mine(self.p, bench=None)
        self.assertEqual(len(r["added"]), 5)
        self.assertEqual({t["key"] for t in self.mined()}, {"key-0", "key-1", "key-2"})

    def test_a_corrupt_trials_file_is_not_overwritten(self):
        path = os.path.join(self.p.dir, "trials.json")
        with open(path, "w") as f:
            f.write("[{not json")
        self.assertEqual(self.cardmine.mine(self.p, bench=None)["added"], [])
        with open(path) as f:
            self.assertEqual(f.read(), "[{not json")

    def test_a_trials_file_that_is_not_a_list_is_not_overwritten(self):
        path = os.path.join(self.p.dir, "trials.json")
        for text in ("{}", "null", "3"):
            with open(path, "w") as f:
                f.write(text)
            with self.assertRaises(ValueError):
                tr.add_mined(self.p, {"key": "k", "title": "t", "source": "pick_miss", "count": 1})
            with open(path) as f:
                self.assertEqual(f.read(), text)

    def test_a_mined_title_is_printable(self):
        tr.add_mined(self.p, {"key": "esc", "title": "card\x1b[2J\nrequest", "source": "pick_miss", "count": 1})
        what = self.mined()[-1]["what"]
        self.assertNotRegex(what, r"[\x00-\x1f\x7f-\x9f]")
        self.assertIn("card", what)
