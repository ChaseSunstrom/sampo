"""T-5518: one red post-merge record must not stop every land for hours. On 2026-11-21 T-2282's verify named two red
classes; one (EnvClassified) already failed on the merge's first parent, the other (PrivateTerm) was green on a rerun, yet
nothing was excused (the inherited test needed every red class on the parent), the revert conflicted, and 93 lanes waited
about 5 hours with nothing in `sampo next`. So: a class the first parent also fails is excused per class, a class green
alone is a flake per class, a conflicted revert settles itself when its classes pass on trunk now, and a red or conflict
record shows in `sampo next` with the command that settles it. All in temp repos with shell stand-ins for the suite."""
import json
import os
import subprocess
import time
import unittest.mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes

first = lambda text: json.JSONDecoder().raw_decode(text)[0]
OLD = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7200))


class PmSettle(ForemanTestCase):
    # the full suite and the alone rerun, as one script: A is red while base_red.txt exists, B while bad.txt holds a line "a"
    SUITE = ("[ -f base_red.txt ] && echo 'FAIL: t (m.A.t)'; grep -qx a bad.txt 2>/dev/null && echo 'FAIL: t (m.B.t)'; "
             "[ -f base_red.txt ] || grep -qx a bad.txt 2>/dev/null && exit 1; exit 0")

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        for k, v in (("FM_POSTMERGE_CMD", self.SUITE), ("FM_POSTMERGE_RERUN", self.SUITE)):
            os.environ[k] = v
            self.addCleanup(os.environ.pop, k, None)
        self.tid = first(self.fm("task", "new", "Landed", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout.strip()

    def land(self, name, text=None):
        """A --no-ff merge of one file (bad.txt or base_red.txt hold the red) recorded pending like merge() does."""
        self.git("checkout", "-qb", f"b-{name}")
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text or name)
        self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", "-")
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {name}", f"b-{name}")
        sha = self.git("rev-parse", "HEAD")
        with unittest.mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, self.tid, self.repo)
        return sha

    def rec(self, sha):
        return slanes.pm_records(self.p)[sha]

    def conflicted(self, later):
        """bad.txt lands red (class m.B) and its record is in conflict (its tree could not be rebuilt); then an edit on top."""
        sha = self.land("bad.txt", "a\n")
        slanes.pm_set(self.p, sha, state="conflict", classes=["m.B"])
        with open(os.path.join(self.repo, "bad.txt"), "w") as f:
            f.write(later)
        self.git("commit", "-qam", "edit on top")
        slanes.pm_run(self.p, self.repo)
        return sha

    def test_inherited_per_class_a_red_the_parent_also_fails_is_excused_and_the_rest_blamed(self):
        base = self.land("base_red.txt")
        slanes.pm_set(self.p, base, state="green")  # trunk-red before the merge under test
        sha = self.land("bad.txt", "a\n")
        slanes.pm_run(self.p, self.repo)
        r = self.rec(sha)
        self.assertEqual((r["state"], r["classes"]), ("kept", ["m.B"]), "only B is the merge's: A was red before it")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "bad.txt")), "the merge stays on trunk")
        self.assertEqual(c.ledger_events(self.p, ["postmerge_inherited"])[0]["data"]["classes"], ["m.A"])
        self.assertIn("m.A", c.find_brief(self.p, self.tid).section("Log"))
        captured = [b for b in c.load_briefs(self.p) if b.id != self.tid and "m.A" in b.section("Raw request")]
        self.assertEqual(len(captured), 1, "the trunk-red class is captured as a task")

    def test_inherited_per_class_captures_the_trunk_red_once(self):
        base = self.land("base_red.txt")
        slanes.pm_set(self.p, base, state="green")
        for name in ("bad.txt", "bad2.txt"):  # two merges meet the same trunk red
            sha = self.land(name, "a\n") if name == "bad.txt" else self.land(name)
            slanes.pm_run(self.p, self.repo)
        again = [b for b in c.load_briefs(self.p, include_archive=True) if b.id != self.tid and "m.A" in b.section("Raw request")]
        self.assertEqual(len(again), 1)

    def test_inherited_per_class_all_red_on_the_parent_is_inherited_as_before(self):
        base = self.land("base_red.txt")
        slanes.pm_set(self.p, base, state="green")
        sha = self.land("other.txt")  # only A is red here, and A is the parent's
        slanes.pm_run(self.p, self.repo)
        r = self.rec(sha)
        self.assertEqual((r["state"], r["classes"]), ("inherited", ["m.A"]))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "other.txt")), "not reverted")

    def test_inherited_per_class_a_class_green_alone_is_a_flake_not_the_merges(self):
        # the full suite names A and B, the alone rerun only B: A is green alone, so B is the one red
        os.environ["FM_POSTMERGE_CMD"] = "echo 'FAIL: t (m.A.t)'; echo 'FAIL: t (m.B.t)'; exit 1"
        os.environ["FM_POSTMERGE_RERUN"] = "echo 'FAIL: t (m.B.t)'; exit 1"
        sha = self.land("bad.txt", "a\n")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sha)["classes"], ["m.B"])

    def test_inherited_per_class_a_merge_with_only_flaky_classes_stays_green(self):
        os.environ["FM_POSTMERGE_CMD"] = "echo 'FAIL: t (m.A.t)'; echo 'FAIL: t (m.B.t)'; exit 1"
        os.environ["FM_POSTMERGE_RERUN"] = "exit 0"
        sha = self.land("bad.txt", "a\n")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual((self.rec(sha)["state"], self.rec(sha)["flaky"]), ("green", ["m.A", "m.B"]))

    def test_conflict_check_cannot_settle_a_changed_record_or_a_moving_head(self):
        sha = self.land("a.txt")
        for change in ("classes", "HEAD"):
            with self.subTest(change=change):
                slanes.pm_set(self.p, sha, state="conflict", classes=["m.A"])

                def changed(*args, **kwargs):
                    if change == "classes":
                        slanes.pm_set(self.p, sha, classes=["m.B"])
                    else:
                        self.git("commit", "--allow-empty", "-qm", "concurrent change")
                    return 0, ""

                with unittest.mock.patch.object(slanes, "_pm_cmd_at", side_effect=changed) as check, c.git_seen():
                    self.assertFalse(slanes._pm_settle(self.p, self.repo, sha))
                    self.assertEqual(check.call_count, 1)
                row = self.rec(sha)
                self.assertEqual(row["state"], "conflict")
                self.assertEqual(row["classes"], ["m.B" if change == "classes" else "m.A"])
                self.assertNotIn("settle_head", row)
                self.assertNotIn("settled:", c.find_brief(self.p, self.tid).section("Log"))

    def owing(self, check="test -f bad.txt"):
        """T-9983's shape: a merge in conflict over a red check, which names no test class."""
        sha = self.land("bad.txt", "fixed\n")
        self.fm("check", "add", check)
        slanes.pm_set(self.p, sha, state="conflict", classes=["check: " + check], behind_red=check)
        return sha

    def settle(self, sha, *answers, moves=0):
        """One pass, each run answered in turn; trunk moves on during the first `moves` runs. (settled, [(commit, command, its keywords)])."""
        left, ran = list(answers), []

        def run(main, head, cmd, **kw):
            ran.append((head, cmd, kw))
            if len(ran) <= moves:
                self.git("commit", "--allow-empty", "-qm", "concurrent change")
            return left.pop(0)
        with unittest.mock.patch.object(slanes, "_pm_strict_landing", return_value=True), \
                unittest.mock.patch.object(slanes, "pm_cmd", return_value="the whole suite"), \
                unittest.mock.patch.object(slanes, "_pm_cmd_at", side_effect=run):
            got = slanes._pm_settle(self.p, self.repo, sha)
        self.assertEqual(left, [], "every answer was asked for")
        return got, ran

    def why(self):
        return c.ledger_events(self.p, ["postmerge_ended"])[-1]["data"]["why"]

    def test_a_green_suite_of_hours_stands_though_trunk_moved_on_meanwhile(self):  # T-16055
        check = "test -f bad.txt"
        sha = self.owing(check)
        head = self.git("rev-parse", "HEAD")
        got, ran = self.settle(sha, (0, ""), (0, ""), moves=1)
        self.assertEqual((got, [x[:2] for x in ran]), (False, [(head, "the whole suite"), (head, check)]))
        self.assertIs(ran[0][2]["whole"], self.p, "sized, cut and gone on with as the check after a merge")
        self.assertNotIn("whole", ran[1][2])
        row = self.rec(sha)
        self.assertEqual((row["state"], row["suite_green"], row.get("settle_head")), ("conflict", head, None))
        self.assertIn(f"its whole suite is green on {head[:9]}", self.why())
        newer = self.git("rev-parse", "HEAD")
        got, ran = self.settle(sha, (1, "slow"))  # the check alone; red on a busy machine, so the next HEAD asks it again
        self.assertEqual((got, [x[:2] for x in ran]), (False, [(newer, check)]))
        row = self.rec(sha)
        self.assertEqual((row["state"], row["suite_green"], row["settle_head"]), ("conflict", head, newer))
        self.assertEqual(self.settle(sha), (False, []), "once per HEAD")
        newest = self.land("newest.txt")
        got, ran = self.settle(sha, (0, ""))
        self.assertEqual((got, [x[:2] for x in ran]), (True, [(newest, check)]))
        self.assertEqual(self.rec(sha)["state"], "settled")
        self.assertIn(f"settled: its checks pass on {newest[:9]}, its whole suite on {head[:9]};", c.find_brief(self.p, self.tid).section("Log"))

    def test_a_record_that_owes_no_check_settles_on_the_suite_that_was_green(self):  # T-16055
        sha = self.land("a.txt")
        slanes.pm_set(self.p, sha, state="conflict", classes=[])
        self.assertFalse(self.settle(sha, (0, ""), moves=1)[0], "trunk moved: no write on a HEAD nobody looked at")
        self.assertEqual(self.settle(sha), (True, []), "nothing is left to run")
        self.assertEqual(self.rec(sha)["state"], "settled")

    def test_the_reds_of_a_suite_are_told_though_trunk_moved_on(self):  # T-16055
        sha = self.owing()
        head = self.git("rev-parse", "HEAD")
        red = "FAIL: test_it (test_other.Check.test_it)\n  failed class: test_other.Check\n"
        self.assertFalse(self.settle(sha, (1, red), (1, red), (1, red), moves=1)[0])  # the suite, and its red class alone twice
        self.assertIn(f"red on {head[:9]}", self.why())
        self.assertNotIn("settle_head", self.rec(sha))
        self.assertFalse(self.rec(sha).get("suite_green"))

    def test_a_suite_green_on_a_commit_trunk_lost_answers_nothing(self):  # T-16055
        sha = self.owing()
        self.git("commit", "--allow-empty", "-qm", "gone soon")
        self.assertFalse(self.settle(sha, (0, ""), (1, ""))[0])
        self.assertEqual(self.rec(sha)["suite_green"], self.git("rev-parse", "HEAD"))
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.assertEqual([x[1] for x in self.settle(sha, (0, ""), (0, ""))[1]], ["the whole suite", "test -f bad.txt"])

    def test_a_suite_green_before_this_red_answers_nothing(self):  # T-16055: the record was verified again in between
        sha = self.owing()
        slanes.pm_set(self.p, sha, suite_green=self.git("rev-parse", "HEAD"), suite_at=OLD)
        self.assertEqual([x[1] for x in self.settle(sha, (0, ""), (0, ""))[1]], ["the whole suite", "test -f bad.txt"])

    def test_a_suite_that_was_cut_is_gone_on_with_and_not_for_ever(self):  # T-16055
        sha = self.owing()
        head = self.git("rev-parse", "HEAD")
        for n in range(1, slanes.SETTLE_TRIES):
            self.assertFalse(self.settle(sha, None)[0])
            self.assertNotIn("settle_head", self.rec(sha), "not stamped: the next pass goes on with this tree")
            self.assertIn(f"did not end on {head[:9]}, try {n} of {slanes.SETTLE_TRIES}", self.why())
        self.assertFalse(self.settle(sha, None)[0])
        self.assertEqual(self.rec(sha)["settle_head"], head, "the last try: this HEAD is left alone")
        self.git("commit", "--allow-empty", "-qm", "newer")
        self.assertFalse(self.settle(sha, None)[0])
        self.assertEqual(self.rec(sha)["suite_short"]["n"], 1, "a new HEAD has its own tries")

    def test_a_record_with_classes_that_owes_the_suite_runs_it_the_same_way(self):  # T-16055: the second place a whole suite starts
        sha = self.land("a.txt")
        slanes.pm_set(self.p, sha, state="conflict", classes=["m.A"], owed_suite=True)
        head = self.git("rev-parse", "HEAD")
        got, ran = self.settle(sha, (0, ""), (0, ""), moves=2)
        self.assertEqual((got, [("whole" in x[2]) for x in ran]), (False, [False, True]), "its classes first, then the suite")
        self.assertEqual(self.rec(sha)["suite_green"], head)
        newer = self.git("rev-parse", "HEAD")
        self.git("reset", "-q", "--hard", head + "~1")  # trunk lost the commit: the suite is owed again, not its classes alone
        self.assertEqual(["whole" in x[2] for x in self.settle(sha, (0, ""), None)[1]], [False, True])
        self.git("reset", "-q", "--hard", newer)
        self.assertEqual(self.settle(sha), (True, []))
        self.assertIn(f"settled: the full suite pass on {head[:9]};", c.find_brief(self.p, self.tid).section("Log"), "the commit it ran on")

    @staticmethod
    def alone(main, classes):
        return "alone " + " ".join(classes) if classes else ""

    @staticmethod
    def red(*classes, tail=""):
        """What the runner says at the end of a run with these red classes."""
        return 1, "".join(f"\n  failed class: {k}" for k in classes) + f"\nFAILED ({len(classes)} classes)\n{tail}"

    def test_a_class_red_in_the_suite_and_green_alone_is_a_flake(self):
        """T-16082: on 2 January 16 of 7,208 classes were red beside other work and green alone, and the record stayed."""
        check = "test -f bad.txt"
        sha = self.owing(check)
        head = self.git("rev-parse", "HEAD")
        with unittest.mock.patch.object(slanes, "pm_rerun_cmd", side_effect=self.alone):
            got, ran = self.settle(sha, self.red("m.A", "m.B"), (0, ""), (0, ""))
        self.assertTrue(got)
        self.assertEqual([x[1] for x in ran], ["the whole suite", "SAMPO_NO_TEST_CACHE=1 SAMPO_NO_JOIN=1 alone m.A m.B", check])
        self.assertEqual({x[0] for x in ran}, {head}, "on the same commit")
        self.assertEqual(self.rec(sha)["state"], "settled")
        row = c.ledger_events(self.p, ["postmerge_flakes"])[-1]["data"]
        self.assertEqual((row["classes"], row["red"]), (["m.A", "m.B"], []))

    def test_a_class_that_stays_red_alone_keeps_the_record_and_its_name(self):  # T-16082
        sha = self.owing()
        with unittest.mock.patch.object(slanes, "pm_rerun_cmd", side_effect=self.alone):
            got, ran = self.settle(sha, self.red("m.A", "m.B"), self.red("m.B"), self.red("m.B", tail="its own words"))
        self.assertFalse(got)
        self.assertEqual([x[1].rpartition("alone ")[2] for x in ran], ["the whole suite", "m.A m.B", "m.B"], "twice at most")
        row = self.rec(sha)
        self.assertEqual((row["state"], row["settle_red"], row.get("suite_green")), ("conflict", ["m.B"], None))
        self.assertIn("its own words", row["settle_tail"])
        self.assertEqual(c.ledger_events(self.p, ["postmerge_flakes"])[-1]["data"]["classes"], ["m.A"])

    def test_a_rerun_that_proves_nothing_leaves_the_suite_red(self):  # T-16082
        many = [f"m.K{i}" for i in range(slanes.SETTLE_ALONE + 1)]
        for why, answers, asked in (("red for something else", (self.red("m.A"), (1, "Killed")), 2),
                                    ("no worktree", (self.red("m.A"), None), 2),
                                    ("no test ran", (self.red("m.A"), (0, "run.py: no test matches m.A")), 2),
                                    ("too many for a busy machine", (self.red(*many),), 1)):
            with self.subTest(why=why), unittest.mock.patch.object(slanes, "pm_rerun_cmd", return_value="alone"):
                sha = self.owing()
                got, ran = self.settle(sha, *answers)
                self.assertEqual((got, len(ran)), (False, asked))
                row = self.rec(sha)
                self.assertEqual((row["state"], len(row["settle_red"])), ("conflict", len(many) if asked == 1 else 1))
                self.assertFalse(row.get("suite_green"))

    def test_the_suite_that_a_narrow_green_still_owes_has_its_reds_run_alone_too(self):  # T-16082: the second place
        sha = self.land("a.txt")
        slanes.pm_set(self.p, sha, state="conflict", classes=["m.A"], owed_suite=True)
        with unittest.mock.patch.object(slanes, "pm_rerun_cmd", side_effect=self.alone):
            got, ran = self.settle(sha, (0, ""), self.red("m.C"), (0, ""))
        self.assertEqual((got, [x[1].rpartition("alone ")[2] for x in ran]), (True, ["m.A", "the whole suite", "m.C"]))

    def test_with_strict_landing_no_settle_takes_a_cached_class(self):  # T-16055: a cached suite is no run that can be gone on with
        sha = self.owing()
        for strict in (True, False):
            slanes.pm_set(self.p, sha, state="conflict", suite_green="", settle_head="")
            with self.subTest(strict=strict), unittest.mock.patch.object(slanes, "_pm_strict_landing", return_value=strict), \
                    unittest.mock.patch.object(slanes, "_pm_cmd_at", return_value=(1, "")), \
                    unittest.mock.patch.object(slanes, "pm_cmd", return_value="the suite") as made:
                slanes._pm_settle(self.p, self.repo, sha)
                self.assertEqual(made.call_args_list[0].kwargs.get("uncached"), strict)

    def test_a_record_that_changed_during_the_suite_keeps_its_new_question(self):  # T-16055
        sha = self.owing()

        def changed(*a, **kw):
            slanes.pm_set(self.p, sha, classes=["m.B"])
            return 0, ""
        with unittest.mock.patch.object(slanes, "_pm_strict_landing", return_value=True), \
                unittest.mock.patch.object(slanes, "_pm_cmd_at", side_effect=changed) as ran:
            self.assertFalse(slanes._pm_settle(self.p, self.repo, sha))
        self.assertEqual((ran.call_count, self.rec(sha)["state"], self.rec(sha).get("suite_green")), (1, "conflict", None))

    def test_the_whole_suite_of_a_settle_runs_as_the_check_after_a_merge_does(self):  # T-16055
        sha = self.land("a.txt")
        with unittest.mock.patch.object(slanes, "_pm_first_run", return_value=(0, "fine")) as ran, \
                unittest.mock.patch.object(c, "run_command", side_effect=AssertionError("run another way")):
            self.assertEqual(slanes._pm_cmd_at(self.repo, sha, "the suite", limit=3600, whole=self.p), (0, "fine"))
            self.assertEqual((ran.call_args.args[0], *ran.call_args.args[2:5]), (self.p, sha, "the suite", 3600))
            ran.return_value = 124, "incomplete verification: cut"
            self.assertIsNone(slanes._pm_cmd_at(self.repo, sha, "the suite", limit=3600, whole=self.p), "a cut run is no verdict")

    def test_single_conflict_retry_never_loads_the_entire_backlog(self):
        sha = self.land("a.txt")
        slanes.pm_set(self.p, sha, state="conflict", classes=["m.A"])
        with unittest.mock.patch.object(slanes, "_pm_cmd_at", return_value=(0, "")), \
                unittest.mock.patch.object(slanes, "pm_records", side_effect=AssertionError("full scan")):
            self.assertTrue(slanes._pm_settle(self.p, self.repo, sha))

    def test_quarantine_records_the_first_parent_culprit_and_the_exact_classes(self):
        good = self.land("good.txt")
        culprit = self.land("break.txt")
        later = self.land("later.txt")
        seen = self.land("report.txt")
        slanes.pm_set(self.p, good, state="green")
        for merge in (culprit, later):
            slanes.pm_set(self.p, merge, state="settled")
        at = int(c.clock().timestamp())
        slanes.pm_set(self.p, seen, state="conflict", red_at=c.iso(at), classes=["test_guard.Check"])
        check = ("test -f break.txt || exit 0; echo 'FAIL: test_it (test_guard.Check.test_it)'; "
                 "echo 'AssertionError: earlier break'; exit 1")
        with unittest.mock.patch.dict(os.environ, {"FM_POSTMERGE_RERUN": check, "FOREMAN_NOW": c.iso(at + 601)}):
            slanes.pm_run(self.p, self.repo)
        r = self.rec(seen)
        self.assertEqual(r["state"], "inherited", r)
        self.assertEqual(r["classes"], ["test_guard.Check"])
        self.assertEqual(r.get("culprit"), culprit)
        self.assertLess(c.parse_ts(r["quarantined_at"]).timestamp() - at, 900)
        self.assertEqual(self.git("rev-parse", "HEAD"), seen)
        self.assertEqual(slanes.trunk_red_owner(self.p, r["classes"]), r["fix"])

    def test_quarantine_never_settles_on_a_different_class_rerunning_green(self):
        sha = self.land("change.txt")
        slanes.pm_set(self.p, sha, state="conflict", classes=["test_guard.Check"])
        cmd = ("if test '{classes}' = test_guard.Check; then echo 'FAIL: test_it (test_other.Check.test_it)'; "
               "exit 1; fi")
        with unittest.mock.patch.dict(os.environ, {"FM_POSTMERGE_RERUN": cmd}):
            self.assertFalse(slanes._pm_settle(self.p, self.repo, sha))
        self.assertEqual(self.rec(sha)["state"], "conflict")

    def test_conflict_settles_when_the_blamed_classes_pass_on_head(self):
        sha = self.conflicted("fixed forward\n")  # B no longer fails here: the later edit fixed it
        r = self.rec(sha)
        self.assertEqual(r["state"], "settled", r)
        self.assertIn("fixed forward on " + self.git("rev-parse", "HEAD")[:9], r["note"])
        self.assertIn("settled", c.find_brief(self.p, self.tid).section("Log"))
        slanes.pm_wait(self.p, self.repo)  # nothing stops the next land

    def test_conflict_stays_when_the_blamed_classes_still_fail_on_head(self):
        sha = self.conflicted("a\nlater edit\n")  # B is still red on HEAD
        self.assertEqual(self.rec(sha)["state"], "conflict")
        with self.assertRaises(c.PolicyError):
            slanes.pm_wait(self.p, self.repo)

    def red_check_conflict(self, check, registered=True):
        """A conflict whose red check is `check` (behind_red), with the suite green on HEAD; `registered` adds it to the checks."""
        sha = self.conflicted("fixed forward\n")
        if registered:
            self.fm("check", "add", check)
        slanes.pm_set(self.p, sha, state="conflict", behind_red=check, settle_head="")  # the settle reads it again
        return sha

    def test_a_conflict_whose_red_check_still_fails_on_head_stays_though_the_suite_is_green(self):  # T-14699
        sha = self.red_check_conflict("grep -qx never-written bad.txt")
        self.assertFalse(slanes._pm_settle(self.p, self.repo, sha), "the suite is green, the check is red: no settle")
        r = self.rec(sha)
        self.assertEqual(r["state"], "conflict", r)
        self.assertTrue(r.get("settle_red"), "the red check is named on the record")
        self.assertIn("settle_tail", r)
        self.assertEqual(r.get("settle_head"), self.git("rev-parse", "HEAD"), "stamped: no rerun for this head")

    def test_a_conflict_whose_red_check_passes_on_head_settles(self):  # T-14699: both green
        sha = self.red_check_conflict("grep -qx 'fixed forward' bad.txt")
        self.assertTrue(slanes._pm_settle(self.p, self.repo, sha))
        self.assertEqual(self.rec(sha)["state"], "settled")

    def test_an_unregistered_red_check_never_runs_and_the_conflict_stays(self):  # T-14699: only a registered check runs
        marker = os.path.join(self.repo, "ran.marker")
        sha = self.red_check_conflict(f"touch {marker}", registered=False)
        self.assertFalse(slanes._pm_settle(self.p, self.repo, sha))
        self.assertFalse(os.path.exists(marker), "an unregistered command is never run")
        self.assertEqual(self.rec(sha)["state"], "conflict")

    def test_conflict_is_retried_once_head_moves_and_not_before(self):
        sha = self.conflicted("a\nlater edit\n")
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            slanes.pm_run(self.p, self.repo)  # same HEAD: the answer is known, no run
        self.assertEqual((run.call_count, self.rec(sha)["state"]), (0, "conflict"))
        with open(os.path.join(self.repo, "bad.txt"), "w") as f:
            f.write("repaired\n")
        self.git("commit", "-qam", "repair")
        self.fm("lane", "verify")  # the command the refusal gives after a forward fix
        self.assertEqual(self.rec(sha)["state"], "settled")

    def test_conflict_settle_leaves_main_untouched(self):
        sha = self.conflicted("fixed forward\n")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1, "the scratch tree is gone")

    def test_surfaces_a_conflict_record_with_the_command_that_settles_it(self):
        sha = self.conflicted("a\nlater edit\n")
        self.assertEqual(slanes.pm_stuck_line(self.p), "", "fresh: the revert has just conflicted")
        slanes.pm_set(self.p, sha, red_at=OLD)
        line = slanes.pm_stuck_line(self.p)
        self.assertIn(sha[:9], line)
        self.assertIn("[MERGE-CONFLICT]", line)
        self.assertIn("forward fix on trunk", line)
        self.assertIn("sampo lane verify", line)
        self.assertNotIn("--reset", line)
        self.assertIn("m.B", line)
        self.assertIn(self.tid, line)
        self.assertIn(sha[:9], slanes.recovery_line(self.p, c.load_briefs(self.p), False), "it reaches sampo next")

    def test_surfaces_a_red_record_and_drops_it_once_settled(self):
        sha = self.land("bad.txt", "a\n")
        slanes.pm_set(self.p, sha, state="red", classes=["m.B"], red_at=OLD)
        line = slanes.pm_stuck_line(self.p)
        self.assertIn("red", line)
        self.assertNotIn("--reset", line, "a red record is still on trunk: --reset would call it reverted")
        self.assertIn("sampo lane verify", line, "it files the fix")
        slanes.pm_set(self.p, sha, state="settled")
        self.assertEqual(slanes.pm_stuck_line(self.p), "")

    def test_conflict_only_record_spawns_a_pass_until_its_head_was_checked(self):
        sha = self.conflicted("a\nlater edit\n")  # settle ran once on this HEAD and stayed red
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(self.rec(sha)["settle_head"], head)
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            with self.assertRaises(c.PolicyError) as got:
                slanes.pm_wait(self.p, self.repo)
            slanes.pm_after_train(self.p, self.repo)
            from sampo import train
            train.start_verify(self.p, self.repo, [False])
        self.assertEqual(spawn.call_count, 0, "checked at this HEAD: nothing new to learn")
        self.assertNotIn("reverted automatically", str(got.exception))
        self.assertIn("settles itself", str(got.exception))
        self.assertIn("[MERGE-CONFLICT]", str(got.exception))
        self.assertIn("forward fix on trunk", str(got.exception))
        self.assertIn("sampo lane verify", str(got.exception))
        self.assertNotIn("--reset", str(got.exception))
        slanes.pm_set(self.p, sha, settle_head="0" * 40)  # trunk moved since
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            with self.assertRaises(c.PolicyError):
                slanes.pm_wait(self.p, self.repo)
            self.assertEqual(spawn.call_count, 1, "_pm_check")
            slanes.pm_after_train(self.p, self.repo)
            self.assertEqual(spawn.call_count, 2, "pm_after_train")
            train.start_verify(self.p, self.repo, [False])
            self.assertEqual(spawn.call_count, 3, "start_verify")

    def test_inherited_per_class_a_class_that_did_not_finish_alone_is_not_excused_as_flaky(self):
        os.environ["FM_POSTMERGE_CMD"] = "echo 'FAIL: t (m.A.t)'; echo 'FAIL: t (m.B.t)'; exit 1"
        for ran in ("echo 'FAIL: t (m.A.t)'; echo 'run.py: m.B still running after 900s: killed (T-1808)'; exit 1",
                    "echo 'FAIL: t (m.A.t)'; echo 'run.py: not started: the run reached its --deadline (T-1809)'; exit 1",
                    "echo 'FAIL: t (m.A.t)'; echo 'run.py: m.B still running when the run was ended from outside'; exit 1",
                    "echo 'FAIL: t (m.A.t)'; exit 124"):
            with self.subTest(ran=ran[:60]):
                os.environ["FM_POSTMERGE_RERUN"] = "ls bad*.txt >/dev/null 2>&1 || exit 0; " + ran  # green on the parent
                sha = self.land(f"bad{len(ran)}.txt", "a\n")
                slanes.pm_run(self.p, self.repo)
                self.assertEqual(self.rec(sha)["classes"], ["m.A", "m.B"], "B did not finish alone: it is not green alone")
                self.git("rm", "-q", f"bad{len(ran)}.txt")  # fixed forward, so the next merge's parent is green
                self.git("commit", "-qm", "fixed")

    def test_inherited_per_class_a_module_level_error_alone_blames_every_red_class_of_the_module(self):
        os.environ["FM_POSTMERGE_CMD"] = "echo 'FAIL: t (m.A.t)'; echo 'FAIL: t (m.B.t)'; echo 'FAIL: t (n.C.t)'; exit 1"
        os.environ["FM_POSTMERGE_RERUN"] = ("ls bad*.txt >/dev/null 2>&1 || exit 0; "
                                            "echo 'ERROR: setUpClass (m.A)'; exit 1")  # names the module m, as run.py maps it
        sha = self.land("bad.txt", "a\n")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sha)["classes"], ["m.A", "m.B"], "n.C is green alone: a flake")

    def test_surfaces_in_sampo_next(self):
        sha = self.conflicted("a\nlater edit\n")
        slanes.pm_set(self.p, sha, red_at=OLD)
        out = self.fm("next").stdout
        self.assertIn("[MERGE-CONFLICT]", out)
        self.assertIn("forward fix on trunk", out)
        self.assertIn("sampo lane verify", out)
        self.assertNotIn("--reset", out)


class MergeAdvice(unittest.TestCase):
    def test_reset_without_any_merge_records_does_not_create_the_directory(self):
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        with TemporaryDirectory() as d:
            p = SimpleNamespace(dir=d)
            self.assertEqual(slanes.pm_reset(p, "a" * 9), [])
            self.assertFalse(os.path.exists(slanes._pm_dir(p)))

    def test_only_unexcused_states_supply_a_remedy_and_only_once(self):
        # A class field can look exactly like another refusal. It must not select a command.
        held = [(n * 40, {"task": "T-1", "state": state, "classes": ["(abcdef123, conflict"]})
                for n, state in (("a", "red"), ("b", "red"), ("c", "conflict"))]
        with unittest.mock.patch.object(slanes, "_pm_held", return_value=held), \
                unittest.mock.patch.object(slanes, "pm_spawn"), \
                unittest.mock.patch.object(slanes, "_pm_lanes_excused", return_value={"c" * 40}), \
                self.assertRaises(c.PolicyError) as error:
            slanes._pm_check(None, None)
        msg = str(error.exception)
        self.assertEqual(msg.count("[MERGE-RED]"), 1)
        self.assertEqual(msg.count("sampo lane verify"), 1)
        self.assertNotIn("[MERGE-CONFLICT]", msg)
        self.assertNotIn("--reset", msg)
        self.assertNotIn("git revert", msg)


class ResetRecord(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.a, self.b = "a" * 40, "a" * 9 + "b" * 31
        with unittest.mock.patch.object(slanes, "pm_cmd", return_value="true"):
            for sha, state in ((self.a, "red"), (self.b, "conflict")):
                slanes.pm_record(self.p, sha, "T-1", self.repo, spawn=False)
                slanes.pm_set(self.p, sha, state=state)

    def test_an_empty_reset_cannot_fall_through_to_a_verify(self):
        before = slanes.pm_records(self.p)
        result = self.fm("lane", "verify", "--reset", "", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unique prefix", result.stderr + result.stdout)
        self.assertEqual(slanes.pm_records(self.p), before)

    def test_an_ambiguous_prefix_changes_neither_record(self):
        before = slanes.pm_records(self.p)
        result = self.fm("lane", "verify", "--reset", self.a[:9], check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ambiguous", result.stderr + result.stdout)
        self.assertEqual(slanes.pm_records(self.p), before)

    def test_a_short_prefix_cannot_switch_to_the_other_record_after_one_settles(self):
        slanes.pm_set(self.p, self.a, state="settled")
        with self.assertRaisesRegex(c.PolicyError, "ambiguous"):
            slanes.pm_reset(self.p, self.a[:9])
        self.assertEqual(slanes._pm_rec(self.p, self.b)["state"], "conflict")

    def test_a_unique_prefix_reads_one_record_and_clears_only_that_one(self):
        with unittest.mock.patch.object(slanes, "pm_records", side_effect=AssertionError("read every record")):
            self.assertEqual(slanes.pm_reset(self.p, self.b[:10]), [self.b])
            self.assertEqual(slanes.pm_reset(self.p, self.b), [])
        self.assertEqual(slanes._pm_rec(self.p, self.b)["state"], "reverted")
        self.assertEqual(slanes._pm_rec(self.p, self.a)["state"], "red")


class StuckLineCap(ForemanTestCase):
    """T-5949: the stuck line names at most 3 records, then a count: with 50 unverified merges the hook notes grew to 50+
    tasks on every prompt. The 3 oldest (task and sha) and how many more; 3 or fewer are all listed as today. The red and
    conflict parts are capped the same way."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        os.environ["FM_POSTMERGE_CMD"] = "exit 0"  # a suite command: pm_record keeps the record
        self.addCleanup(os.environ.pop, "FM_POSTMERGE_CMD", None)
        self.tids = []

    def rec(self, i, **kv):
        """A merge record: its own brief, a unique sha, spawn suppressed (no runner in the test)."""
        tid = first(self.fm("task", "new", f"cap {i}", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                        "--step", "s", "--json").stdout)["id"]
        self.tids.append(tid)
        sha = ("c" if i % 2 else "d") + f"{i:03d}" + "0" * (37 - len(f"{i:03d}"))
        slanes.pm_record(self.p, sha, tid, self.repo, spawn=False)
        if kv:
            slanes.pm_set(self.p, sha, **kv)
        return sha

    def test_stuck_prompt_reads_one_snapshot_then_only_named_records_until_an_age_crossing(self):
        t = 1700000000
        first_sha, second_sha = "a" * 40, "b" * 40
        for sha, at in ((first_sha, t - 1801), (second_sha, t - 1799)):
            slanes.pm_record(self.p, sha, "T-1", self.repo, spawn=False)
            slanes.pm_set(self.p, sha, at=c.iso(at))
        with unittest.mock.patch.object(slanes, "pm_records", wraps=slanes.pm_records) as scan, \
                unittest.mock.patch.object(time, "time", return_value=t) as clock:
            before = slanes.pm_stuck_line(self.p)
            self.assertIn(first_sha[:9], before)
            self.assertNotIn(second_sha[:9], before)
            self.assertEqual(scan.call_count, 1)
            clock.return_value = t + 1  # exactly the threshold, not older
            self.assertEqual(slanes.pm_stuck_line(self.p), before)
            self.assertEqual(scan.call_count, 1)
            clock.return_value = t + 2
            self.assertIn(second_sha[:9], slanes.pm_stuck_line(self.p))
            self.assertEqual(scan.call_count, 2)
            self.assertEqual(slanes.pm_stuck_line(self.p, minutes=60), "")
            clock.return_value = t - 10
            self.assertEqual(slanes.pm_stuck_line(self.p), "")
        slanes.pm_set(self.p, first_sha, state="green")
        self.assertNotIn(first_sha[:9], slanes.pm_stuck_line(self.p))

    def test_stuck_prompt_does_not_use_a_damaged_index_or_a_foreign_filename(self):
        sha = "b" * 40
        slanes.pm_record(self.p, sha, "T-1", self.repo, spawn=False)
        slanes.pm_set(self.p, sha, state="conflict", red_at=OLD, classes=["test_green"])
        line = slanes.pm_stuck_line(self.p)
        self.assertIn("test_green", line)
        idx = os.path.join(self.p.dir, "postmerge.idx")
        with open(idx) as f:
            valid = f.read()
        for data in ("[]", "{", valid.replace(sha, "../outside")):
            c.write_atomic(idx, data)
            with unittest.mock.patch.object(slanes, "_pm_rec", wraps=slanes._pm_rec) as read:
                self.assertEqual(slanes.pm_stuck_line(self.p), line)
                self.assertTrue(all(call.args[1] == sha for call in read.call_args_list))
        slanes.pm_set(self.p, sha, state="green")
        self.assertEqual(slanes.pm_stuck_line(self.p), "")

    def test_50_pending_records_name_the_3_oldest_and_the_count(self):
        shas = [self.rec(i) for i in range(50)]  # oldest landing first
        for i, s in enumerate(shas):
            slanes.pm_set(self.p, s, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3600 - i * 30)))
        line = slanes.pm_stuck_line(self.p)
        self.assertLess(len(line), 300, line)
        for i in (0, 1, 2):  # the 3 oldest by landing, task and sha
            self.assertIn(f"{self.tids[i]} ({shas[i][:9]})", line)
        self.assertIn("47 more", line)
        for s in shas[3:]:
            self.assertNotIn(s[:9], line)
        self.assertIn("fm lane verify", line)

    def test_3_or_fewer_pending_records_are_all_listed(self):
        shas = [self.rec(60), self.rec(61)]  # 2 stuck, old enough to qualify
        for s in shas:
            slanes.pm_set(self.p, s, at=OLD)
        line = slanes.pm_stuck_line(self.p)
        for s in shas:
            self.assertIn(f"({s[:9]})", line)
        self.assertNotIn("more", line, "3 or fewer: all listed, no count")

    def test_12_red_records_cap_at_3_with_their_verbs(self):
        shas = [self.rec(i, state="red", classes=["m.B"], red_at=OLD) for i in range(12)]
        line = slanes.pm_stuck_line(self.p)
        for i in (0, 1, 2):
            self.assertIn(f"{self.tids[i]} ({shas[i][:9]}", line)
        self.assertNotIn(shas[3][:9], line)
        self.assertIn("9 more", line)
        self.assertEqual(line.count("it files the fix"), 3, line)  # the red verb, capped

    def test_conflict_and_red_records_are_capped_together(self):
        # the red and conflict records are one list (oldest first): 1 conflict + 4 reds name 3, count 2
        self.rec(80, state="conflict", classes=["m.B"], red_at=OLD)
        reds = [self.rec(81 + i, state="red", classes=["m.B"], red_at=OLD) for i in range(4)]
        line = slanes.pm_stuck_line(self.p)
        self.assertIn(f"({reds[0][:9]}", line)
        self.assertIn(f"({reds[1][:9]}", line)
        self.assertNotIn(reds[2][:9], line)
        self.assertEqual(line.count("[MERGE-CONFLICT]"), 1, line)
        self.assertEqual(line.count("[MERGE-RED]"), 2, line)
        self.assertNotIn("--reset", line)
        self.assertEqual(line.count("it files the fix"), 2, line)
        self.assertIn("2 more", line)


if __name__ == "__main__":
    unittest.main()
