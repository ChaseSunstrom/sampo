"""T-10590: sampo lane merge --now IDS --why REASON lands chosen accepted lanes in minutes while the pipeline is stuck
(2026-12-03: three classes red on trunk made every train blame and cull every lane). It keeps the guard replay, the private
terms, the conflict check and a compile smoke; it runs only the touched classes, on trunk and on the merged tree at once,
forgives a class red on both and refuses a lane only for a class the merge newly turns red, named by an alone-probe, while the
others land. It needs the force-merge grant (the user's standing core yes), logs a fast_merge event, and its post-merge verify
runs behind: a red it finds files an urgent fix task. Toy repos: the gate is a counter, the affected tests are unittest files."""
# map-links: plugin/lib/sampo/fastmerge.py
import os
import shutil
import tempfile
import time
import unittest
from unittest import mock

from test_lane_train import TrainCase

from sampo import cli
from sampo import core as c
from sampo import fastmerge, lanes, selfgate

TEST = "import unittest\nclass {0}(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue({1})\n"
OLD = TEST.format("Old", "False")  # the class trunk is red on


class FastBase(TrainCase):
    def setUp(self):
        super().setUp()
        self.fm("check", "affected", "python3 -m unittest {tests}")
        self.p = c.find_project(self.repo)
        for k, v in (("FOREMAN_NO_BACKGROUND", "1"), ("FM_POSTMERGE_CMD", "true")):
            os.environ[k] = v
            self.addCleanup(os.environ.pop, k, None)

    def grant(self, on=True):
        c.update_meta(self.p, standing={"core": {"at": c.now(), "task": "T-0", "why": "test"}} if on else {})

    def trunk_red(self):
        """test_old.py: a class red on trunk, so a lane that touches it runs it on both sides."""
        with open(os.path.join(self.repo, "test_old.py"), "w") as f:
            f.write(OLD)
        self.git("add", "test_old.py")
        self.git("commit", "-qm", "a red class on trunk")

    def head(self):
        return self.git("rev-parse", "HEAD")

    def now(self, *ids, why="trunk is red on three classes"):
        return fastmerge.merge_now(self.p, list(ids), why)


class FastMerge(FastBase):
    def test_a_clean_lane_lands_a_new_red_is_named_and_a_weakened_guard_is_refused_while_trunk_red_is_forgiven(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")  # the class red on trunk, red on the merge too: forgiven
        b = self.lane(2, "test_bad.py", TEST.format("Bad", "False"))  # a class the merge newly turns red
        d = self.lane(3, "test_fine.py", TEST.format("Fine", "True"))
        e = self.lane(4, "test_weak.py", TEST.format("Weak", "True"))  # its guard replay finds a weakened guard

        def gate(p, lane, main, ref, files, **kw):
            self.assertIs(kw.get("timing"), False, "the hook bench is left out")
            return ["guard: rm -rf x: base block, branch allow"] if lane.id == e else []
        before = self.head()
        with mock.patch.object(selfgate, "gate", gate):
            got = self.now(a, b, d, e)
        self.assertEqual(sorted(got["merged"]), sorted([a, d]), got)
        self.assertEqual(sorted(got["refused"]), sorted([b, e]), got)
        self.assertIn("test_bad.Bad", got["refused"][b], "the alone-probe names the lane and the class")
        self.assertIn("guard", got["refused"][e])
        self.assertIn("test_old.Old", got["forgiven"], "a class red on trunk and on the merge is forgiven")
        for name, landed in (("test_fine.py", True), ("test_bad.py", False), ("test_weak.py", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)
        self.assertEqual(self.git("rev-list", "--count", f"{before}..HEAD") != "0", True, "trunk moved forward")
        for tid in (a, d):
            self.assertTrue(self.meta(tid).get("lane_stop", "").startswith("merged"), self.meta(tid))
        for tid in (b, e):
            self.assertFalse(self.meta(tid).get("lane_stop", "").startswith("merged"))
        self.assertNotIn("sampo-fast", self.git("worktree", "list"), "the scratch trees are gone")

    def test_a_conflicting_lane_is_refused_and_the_rest_land(self):
        self.grant()
        a = self.lane(1, "same.txt", "one\n")
        b = self.lane(2, "same.txt", "two\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [a])
        self.assertIn("conflict", got["refused"][b])

    def test_it_refuses_without_the_force_merge_grant_and_lands_nothing(self):
        a = self.lane(1, "test_ok.py", TEST.format("Ok", "True"))
        before = self.head()
        with self.assertRaises(c.PolicyError) as cm:
            self.now(a)
        self.assertIn("grant", str(cm.exception))
        self.assertEqual(self.head(), before)
        r = self.fm("lane", "merge", "--now", a, "--why", "stuck", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "test_ok.py")))

    def test_it_needs_a_reason(self):
        self.grant()
        a = self.lane(1, "test_ok.py", TEST.format("Ok", "True"))
        with self.assertRaises(c.PolicyError):
            fastmerge.merge_now(self.p, [a], "  ")
        r = self.fm("lane", "merge", "--now", a, check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_the_cli_lands_the_lanes_and_the_ledger_holds_a_fast_merge_event_with_the_reason(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        r = self.fm("lane", "merge", "--now", f"{a},{d}", "--why", "pipeline blamed every lane")
        self.assertIn(a, r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_d.py")), r.stdout + r.stderr)
        ev = c.ledger_events(self.p, ["fast_merge"])
        self.assertEqual(len(ev), 1)
        data = ev[0].get("data") or ev[0]
        self.assertIn("pipeline blamed every lane", str(data))
        self.assertEqual(sorted(data["merged"]), sorted([a, d]))
        recs = lanes.pm_records(self.p)
        self.assertEqual(sorted(r["task"] for r in recs.values()), sorted([a, d]), "each merge waits for the verify behind")
        self.assertTrue(all(r.get("fast_merge") for r in recs.values()))

    def test_no_lane_blamed_alone_refuses_them_all_naming_the_interaction(self):
        """Each lane is green alone; together they turn a class red: nothing lands on a guess."""
        self.grant()
        a = self.lane(1, "test_x.py", TEST.format("X", "not __import__('os').path.exists('y.flag')"))
        b = self.lane(2, "y.flag", "1\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [])
        self.assertTrue(got["refused"][a] and got["refused"][b])
        self.assertIn("together", got["refused"][a])

    def test_trunks_side_runs_fresh_and_the_merged_side_reuses(self):
        """2026-12-04 08:48: trunk's side reused green records for classes red on trunk, so all 5 lanes were blamed for
        trunk's reds. Trunk's run is the one that says what is red there: it never reuses (origin probe)."""
        self.trunk_red()  # test_old.py on trunk: both sides run
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        seen = []

        def run_command(root, cmd, timeout=600, **kw):
            seen.append(kw.get("origin"))
            return 0, ""
        with mock.patch.object(c, "run_command", run_command):
            self.now(a)
        self.assertIn("probe", seen, "trunk's side runs fresh")
        self.assertIn("land", seen, "the merged side reuses as the gate does")

    def test_a_merged_run_that_times_out_blames_no_lane_and_probes_none(self):
        """2026-12-04: the merged tree's run timed out at load and every lane went to an alone probe of the whole list
        (433 modules each). A run that proves nothing names no lane: nothing merges, nothing is probed."""
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        before = self.head()

        def run(wt, template, tests):  # trunk's tree has neither lane's file: green; the merged tree times out
            return (124, "timed out after 1200s") if os.path.exists(os.path.join(wt, "test_b.py")) else (0, "")
        with mock.patch.object(fastmerge, "_run", run), \
                mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            with self.assertRaises(c.PolicyError) as cm:
                self.now(a, b)
        self.assertIn("timed out", str(cm.exception))
        self.assertEqual(self.head(), before, "nothing merged")

    def test_a_run_with_no_verdict_on_trunk_too_blames_no_lane_and_says_how_it_ended(self):
        """2026-12-04: the touched tests ended red with no class named on trunk's tip as well, and each of 58 lanes was
        refused for it in turn. Now nothing lands, no lane is probed or blamed, and the refusal quotes the run's end."""
        self.trunk_red()  # test_old.py is on trunk, so trunk's tip runs the command too
        self.grant()
        self.fm("check", "affected", "echo 'the runner broke before any test' >&2; test -n '{tests}'; exit 3")
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        before = self.head()
        with mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            with self.assertRaises(c.PolicyError) as cm:
                self.now(a, b)
        self.assertIn("no verdict on trunk's tip either", str(cm.exception))
        self.assertIn("the runner broke before any test", str(cm.exception))
        self.assertIn("exit 3", str(cm.exception))
        self.assertEqual(self.head(), before, "nothing merged")

    def test_a_trunk_run_with_no_verdict_blames_no_lane_for_a_class_trunk_fails_too(self):
        """2026-12-04 10:21: trunk's 545-module run gave no verdict, so every red of the merged tree counted as new and 3
        lanes were refused for classes red on trunk. Trunk's tip reruns just the modules the merged tree turns red."""
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        d = self.lane(2, "test_fine.py", TEST.format("Fine", "True"))
        real, calls = fastmerge._run_trunk, []

        def run_trunk(wt, template, tests):
            calls.append(list(tests))
            return (124, "timed out after 1200s") if len(calls) == 1 else real(wt, template, tests)
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk), \
                mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            got = self.now(a, d)
        self.assertEqual(sorted(got["merged"]), sorted([a, d]), got)
        self.assertIn("test_old.Old", got["forgiven"])
        self.assertEqual([os.path.basename(t) for t in calls[1]], ["test_old.py"], "only the red module reruns on trunk")

    def test_a_trunk_rerun_with_no_verdict_either_merges_nothing_and_blames_no_lane(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        before = self.head()
        with mock.patch.object(fastmerge, "_run_trunk", lambda wt, template, tests: (124, "timed out after 1200s")), \
                mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            with self.assertRaises(c.PolicyError) as cm:
                self.now(a)
        self.assertIn("no verdict", str(cm.exception))
        self.assertEqual(self.head(), before, "nothing merged")

    def test_a_red_module_trunk_never_judged_runs_on_trunk_before_any_lane_is_blamed(self):
        """A later round's test set, or a red in a module trunk's first run left out: trunk is asked about it first."""
        calls = []

        def run_trunk(wt, template, tests):
            calls.append(list(tests))
            return 1, "FAIL: test_it (test_b.B.test_it)\n"
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk):
            trunk, judged = fastmerge._cover("/x", "t {tests}", ["t/test_a.py", "t/test_b.py"], ("green", set(), ""),
                                             {"test_a"}, ("red", {"test_a.A", "test_b.B"}, ""))
        self.assertEqual(calls, [["t/test_b.py"]], "only the module trunk never judged")
        self.assertEqual((trunk[0], judged), ("red", {"test_a", "test_b"}))
        self.assertIn("test_b.B", trunk[1])
        self.assertEqual(fastmerge.verdict(("red", {"test_a.A", "test_b.B"}, ""), trunk), ({"test_a.A"}, {"test_b.B"}))

    def test_a_red_module_outside_the_touched_list_is_found_beside_it_in_trunks_tree(self):
        """2026-12-04 16:59: a 7-lane quick land ran 30 min, then refused 'trunk's tip cannot be asked about
        test_train_trunk_moved (no test path for it)': the merged run turned a module red that the touched list did not
        name. Its file sits beside the listed tests in trunk's tree, so trunk is asked about it there; a module with no
        file anywhere still blames no lane."""
        twt = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, twt, True)
        os.makedirs(os.path.join(twt, "t"))
        open(os.path.join(twt, "t", "test_c.py"), "w").close()
        calls = []

        def run_trunk(wt, template, tests):
            calls.append(list(tests))
            return 1, "FAIL: test_it (test_c.C.test_it)\n"
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk):
            trunk, judged = fastmerge._cover(twt, "t {tests}", ["t/test_a.py"], ("green", set(), ""), {"test_a"},
                                             ("red", {"test_c.C"}, ""))
        self.assertEqual(calls, [["t/test_c.py"]])
        self.assertEqual(fastmerge.verdict(("red", {"test_c.C"}, ""), trunk), (set(), {"test_c.C"}), "red on trunk too")
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk), self.assertRaises(c.PolicyError):
            fastmerge._cover(twt, "t {tests}", ["t/test_a.py"], ("green", set(), ""), {"test_a"},
                             ("red", {"test_gone.G"}, ""))

    def test_a_names_runner_gets_only_test_modules_never_a_helper_of_the_tests_folder(self):
        """2026-12-04: plugin/tests/__init__.py in the affected list made run.py fail 'no test matches __init__' on both
        sides, so 20 lanes could not land. A {names} runner gets test modules only, of its own kind."""
        got = fastmerge._for_template(self.p, "python3 plugin/tests/run.py {names}",
                                      ["plugin/tests/test_a.py", "plugin/tests/__init__.py", "plugin/tests/helpers.py",
                                       "plugin/tests/fixtures/data.py", "ui/app.test.mjs"])
        self.assertEqual(got, ["plugin/tests/test_a.py"])
        self.assertEqual(fastmerge._for_template(self.p, "python3 -m pytest {tests}", ["t/test_b.py", "t/conftest.py"]),
                         ["t/test_b.py", "t/conftest.py"], "a {tests} runner takes paths: a helper there collects nothing")

    def test_an_unnamed_red_only_the_merge_shows_names_its_lane_with_how_the_run_ended(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_boom.py", TEST.format("Boom", "True"))
        self.fm("check", "affected", "test -e test_boom.py && echo 'runner: test_boom.py stops every run' && exit 3; "
                "python3 -m unittest {tests}")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [a], got)
        self.assertIn("test_boom.py stops every run", got["refused"][b], "the refusal says how the run ended")

    def test_a_test_another_runner_takes_is_not_handed_to_this_template(self):
        """2026-12-04: a JavaScript test in the affected list went to the Python runner, which failed 'no test matches'
        on trunk and on the merge alike, so nothing landed. The template runs only its own kind of test."""
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "ui.test.mjs", "export const t = 1;\n")
        got = self.now(a, b)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)

    def test_the_repo_shape_modules_run_too_so_a_text_sweep_catches_a_lane_no_import_reaches(self):
        """T-10628: --affected follows imports, so a test that reads the tree as text is never picked for a lane that
        adds a plain file; the quick land runs the repo-shape modules on both sides as the train judges them."""
        self.grant()
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "test_docs.py"), "w") as f:
            f.write("import os, unittest\nclass Sweep(unittest.TestCase):\n"
                    "    def test_it(self):\n        self.assertFalse(os.path.exists('STRAY.txt'))\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a repo-shape sweep that reads the tree")
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "STRAY.txt", "x\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [a], got)
        self.assertIn(b, got["refused"])
        self.assertFalse(os.path.exists(os.path.join(self.repo, "STRAY.txt")))

    def test_a_red_found_behind_the_merge_files_an_urgent_fix(self):
        self.grant()
        suite = "grep -qx a bad.txt 2>/dev/null && echo 'FAIL: t (m.B.t)' && exit 1; exit 0"
        for k in ("FM_POSTMERGE_CMD", "FM_POSTMERGE_RERUN"):
            os.environ[k] = suite
            self.addCleanup(os.environ.pop, k, None)
        a = self.lane(1, "bad.txt", "a\n")
        self.now(a)
        lanes.pm_run(self.p, self.repo)
        fixes = [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "trunk-red" or "m.B" in b.title]
        self.assertTrue(fixes, [b.title for b in c.load_briefs(self.p)])
        self.assertEqual(fixes[0].meta.get("priority"), "urgent")
        self.assertIn("fast merge", fixes[0].title.lower())


class Interaction(FastBase):
    """T-10700: 20 accepted lanes touching no core module made one cli.affected call over the merge's whole file union (368
    of 810 modules, 42+ minutes, 2026-12-04). Each lane was green at its accept with its own tests, so the merge judges what
    lanes can break together: the tests two lanes reach, the tests of a file two lanes change, each lane's changed tests, a
    lane's tests that files trunk moved under it reach, and the repo-shape modules. An affected failure falls back wide."""

    # the toy selector: a file reaches its map links, and a test file reaches itself (cli.affected's `own`)
    REACH = {"a.txt": ["t_only_a.py", "t_big.py"], "b.txt": ["t_only_b.py", "t_big.py"], "c.txt": ["t_only_c.py"],
             "s1.txt": ["t_shared.py", "t_one.py"], "s2.txt": ["t_shared.py", "t_two.py"], "drift.txt": ["t_drift.py"],
             "d.txt": ["t_drift.py", "t_not_drifted.py"], "same.txt": ["t_same.py"]}

    def setUp(self):
        super().setUp()
        self.grant()
        self.asked = []  # every `only` the selector was asked about

        def affected(q, since=None, only=None, **kw):
            self.asked.append(sorted(only))
            if self.broken and any(f in self.broken for f in only) and len(only) <= len(self.broken):
                raise RuntimeError("the run cache is unreadable")
            ts = {t for f in only for t in self.REACH.get(f, [])} | {f for f in only if f.startswith("test_")}
            return "cmd", sorted(ts), set(only)
        self.broken = ()
        self.ran = []

        def run(wt, template, tests):
            self.ran.append(sorted(tests))
            return 0, ""
        self.enter(mock.patch.object(cli, "affected", affected))
        self.enter(mock.patch.object(fastmerge, "_run", run))
        self.shape = [f"plugin/tests/{m}.py" for m in c.repo_shape_modules()]

    def enter(self, patcher):
        patcher.start()
        self.addCleanup(patcher.stop)

    def judged(self):
        return self.ran[0]

    def test_disjoint_lanes_judge_their_own_tests_and_the_shape_modules_not_the_wide_union(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "b.txt", "2\n")
        d = self.lane(3, "test_c.py", TEST.format("C", "True"))
        got = self.now(a, b, d)
        self.assertEqual(sorted(got["merged"]), sorted([a, b, d]), got)
        ran = self.judged()
        self.assertIn("test_c.py", ran, "a lane's own changed test always runs")
        self.assertTrue(set(self.shape) <= set(ran), "the repo-shape modules run")
        # t_big.py is what the wide call gives for a.txt and b.txt together; two lanes reach it, so it stays: the one test
        # reached by two lanes; but t_only_a.py and t_only_b.py are each lane's alone: green at its accept, left to the verify
        self.assertIn("t_big.py", ran, "a test two lanes reach stays")
        self.assertNotIn("t_only_a.py", ran)
        self.assertNotIn("t_only_b.py", ran)

    def test_a_test_only_one_lane_reaches_is_left_to_its_accept_and_the_verify_behind(self):
        a = self.lane(1, "c.txt", "1\n")
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        self.now(a, b)
        ran = self.judged()
        self.assertNotIn("t_only_c.py", ran)
        self.assertIn("test_b.py", ran)

    def test_two_lanes_reaching_one_test_keep_it(self):
        a = self.lane(1, "s1.txt", "1\n")
        b = self.lane(2, "s2.txt", "2\n")
        self.now(a, b)
        ran = self.judged()
        self.assertIn("t_shared.py", ran)
        self.assertNotIn("t_one.py", ran)
        self.assertNotIn("t_two.py", ran)

    def test_a_file_two_lanes_change_keeps_the_tests_it_reaches(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "b.txt", "2\n")
        # two lanes cannot commit one file apart without a conflict (the merge would leave one out), so the shared file is
        # said by the seam that lists a lane's files
        files = {self.git("rev-parse", "foreman/lane1"): ["a.txt", "same.txt"],
                 self.git("rev-parse", "foreman/lane2"): ["b.txt", "same.txt"]}
        with mock.patch.object(fastmerge, "_lane_files", lambda git, main, base, tip: files[tip]):
            self.now(a, b)
        self.assertIn("t_same.py", self.judged(), "same.txt is changed by both lanes")

    def test_a_lane_whose_tests_files_trunk_changed_since_its_base_reach_keeps_them(self):
        a = self.lane(1, "d.txt", "1\n")  # reaches t_drift.py and t_not_drifted.py
        b = self.lane(2, "c.txt", "2\n")
        with open(os.path.join(self.repo, "drift.txt"), "w") as f:  # trunk moves under both lanes; drift.txt reaches t_drift.py
            f.write("moved\n")
        self.git("add", "drift.txt")
        self.git("commit", "-qm", "trunk moves")
        got = self.now(a, b)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)
        ran = self.judged()
        self.assertIn("t_drift.py", ran, "trunk's change reaches a test the lane also reaches: its accept never saw them together")
        self.assertNotIn("t_not_drifted.py", ran)
        self.assertNotIn("t_only_c.py", ran)

    def test_an_affected_failure_for_a_lane_falls_back_to_the_wide_union(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "c.txt", "2\n")
        self.broken = ("c.txt",)  # only the single-lane call for c.txt fails; the wide call (both files) answers
        self.now(a, b)
        ran = self.judged()
        self.assertTrue({"t_only_a.py", "t_only_c.py", "t_big.py"} <= set(ran), ran)

    def test_the_sizes_narrowed_and_wide_are_in_the_ledger_event_and_the_result(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        got = self.now(a, b)
        data =(c.ledger_events(self.p, ["fast_merge"])[0].get("data") or {})
        j = data.get("judged") or {}
        self.assertEqual(j.get("lanes"), 2, data)
        self.assertGreater(j["wide"], j["narrow"], j)
        self.assertEqual(j["narrow"], len(self.judged()) - len(self.shape), "the count is the lane-derived tests, shape apart")
        self.assertIn("narrowed", fastmerge.render(got))


class Speed(FastBase):
    def test_ten_toy_lanes_land_in_under_a_minute(self):
        self.trunk_red()
        self.grant()
        ids = [self.lane(n, f"test_l{n}.py", TEST.format(f"L{n}", "True")) for n in range(1, 11)]
        t0 = time.monotonic()
        got = self.now(*ids)
        took = time.monotonic() - t0
        self.assertEqual(sorted(got["merged"]), sorted(ids), got)
        self.assertEqual(got["refused"], {})
        self.assertLess(took, 60, f"ten lanes took {took:.1f} s")
        self.assertEqual(self.gate_runs(), 0, "the hook bench, the gate and the bisection are left out")


if __name__ == "__main__":
    unittest.main()
