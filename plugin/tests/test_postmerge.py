"""T-5791: the live landing's behind verify must not stop silently. 2026-11-22: 133 merge records sat pending from 02:21
with no runner (a spawn that died with its caller was never retried), two trunk reds (T-5774, T-5782: docs, left_out,
EnvClassified and more) were found by builders hours later, about 20 closes were blocked on them, and a red between two
lanes that were each green alone had no one lane to revert. So: a stale pending record always gets a runner (pm_ensure,
asked by the land loop and the close sweep), the repo-shape modules run first and a shape red is recorded within that
short pass, and a shape red between two lanes green alone becomes one express FIX naming both, with the closes that fail
only on its classes queued to close again when it lands. All in temp repos with shell stand-ins for the suite."""
import json
import os
import subprocess
import time
import unittest.mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes
from sampo import train

first = lambda text: json.JSONDecoder().raw_decode(text)[0]
OLD = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7200))
RED_BOTH = "[ -f a.txt ] && [ -f b.txt ] && { echo 'FAIL: t (m.B.t)'; exit 1; }; exit 0"  # red only when both lanes' files meet


class PmCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.mark = os.path.join(self.tmp, "order.txt")  # what ran, in order: a command writes to it by absolute path
        self.base = self.git("rev-parse", "HEAD")
        self.trunk = self.git("rev-parse", "--abbrev-ref", "HEAD")

    def env(self, **kv):
        for k, v in kv.items():
            os.environ[k] = v
            self.addCleanup(os.environ.pop, k, None)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout.strip()

    def task(self, title="Landed"):
        return first(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                             "--step", "s", "--json").stdout)["id"]

    def lane(self, name, text="x\n"):
        """A branch off the base holding one file: a lane that never saw what landed after the base."""
        self.git("checkout", "-qb", f"b-{name}", self.base)
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", self.trunk)

    def merge(self, name, tid):
        """A --no-ff merge of the lane, recorded pending like merge() does (no runner spawned)."""
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {name} ({tid})", f"b-{name}")
        sha = self.git("rev-parse", "HEAD")
        with unittest.mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, tid, self.repo)
        return sha

    def rec(self, sha):
        return slanes.pm_records(self.p)[sha]

    def ran(self):
        try:
            with open(self.mark) as f:
                return f.read().split()
        except OSError:
            return []


class PmRespawn(PmCase):
    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD="exit 0", FM_POSTMERGE_RERUN="exit 0")
        self.tid = self.task()
        self.lane("a.txt")
        self.sha = self.merge("a.txt", self.tid)
        os.environ.pop("FOREMAN_NO_BACKGROUND", None)  # the test base sets it: pm_spawn is mocked below, never run

    def test_respawn_with_no_background_set_asks_for_nothing_and_logs_nothing(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        os.environ["FOREMAN_NO_BACKGROUND"] = "1"
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            self.assertFalse(slanes.pm_ensure(self.p, self.repo))
        self.assertEqual(spawn.call_count, 0)
        self.assertEqual([e for e in c.ledger_tail(self.p, 200) if e.get("event") == "postmerge_respawn"], [],
                         "no spawn was made, so none is said to be")
        self.assertFalse(os.path.exists(os.path.join(slanes._pm_dir(self.p), ".ensure")), "and no gap is started")

    def test_respawn_the_close_wait_asks_again_at_each_poll_not_once(self):
        with open(train.__file__) as f:
            src = f.read()
        body = src.split("    def wait_closes():", 1)[1].split("    def to_close", 1)[0]
        loop = body.split("while not closer.idle():", 1)[1]
        self.assertIn("ensure_pm()", loop, "a close that waits for hours is asked about at every poll")
        self.assertNotIn("ensure_pm()", body.split("while not closer.idle():", 1)[0])

    def test_respawn_the_post_merge_switches_are_test_overrides(self):
        for name in ("FM_POSTMERGE_CMD", "FM_POSTMERGE_RERUN", "FM_POSTMERGE_SHAPE"):
            self.assertIn(name, c.TEST_OVERRIDES)

    def ensure(self):
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            slanes.pm_ensure(self.p, self.repo)
        return spawn.call_count

    def test_respawn_a_pending_record_older_than_20_minutes_with_no_runner_gets_one(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        self.assertEqual(self.ensure(), 1)

    def test_respawn_leaves_a_fresh_record_alone(self):
        self.assertEqual(self.ensure(), 0, "just landed: its own spawn is on the way")

    def test_respawn_leaves_a_record_a_live_runner_holds_alone(self):
        slanes.pm_set(self.p, self.sha, at=OLD, state="running", pid=os.getpid())
        self.assertEqual(self.ensure(), 0)
        other = self.task("Other")
        self.lane("b.txt")
        sha2 = self.merge("b.txt", other)
        slanes.pm_set(self.p, sha2, at=OLD)  # pending behind it: the live runner takes it next
        self.assertEqual(self.ensure(), 0)

    def test_respawn_a_record_whose_runner_died_gets_one(self):
        slanes.pm_set(self.p, self.sha, at=OLD, state="running", pid=2 ** 22 + 12345)
        self.assertEqual(self.ensure(), 1)

    def test_respawn_asks_once_per_gap_not_at_every_tick(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            slanes.pm_ensure(self.p, self.repo)
            slanes.pm_ensure(self.p, self.repo)
        self.assertEqual(spawn.call_count, 1, "a runner that dies at once is not respawned every few seconds")
        with open(os.path.join(slanes._pm_dir(self.p), ".ensure"), "w") as f:
            json.dump({"t": time.time() - 3600}, f)
        self.assertEqual(self.ensure(), 1, "a gap later it tries again")

    def test_respawn_waits_for_nothing_when_a_conflict_already_holds_the_queue(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        other = self.task("Other")
        self.lane("b.txt")
        sha2 = self.merge("b.txt", other)
        slanes.pm_set(self.p, sha2, state="conflict", settle_head=self.git("rev-parse", "HEAD"))
        self.assertEqual(self.ensure(), 0, "a runner could do nothing: the conflict was checked at this HEAD")

    def test_respawn_the_land_loop_and_the_close_sweep_both_ask_for_it(self):
        with unittest.mock.patch.object(slanes, "pm_ensure") as ens:
            train.land_merged(self.p, self.repo)
        self.assertEqual(ens.call_count, 1, "the close sweep")
        with unittest.mock.patch.object(slanes, "pm_ensure") as ens, unittest.mock.patch.object(train, "start_verify"):
            train._land_trains(self.p, self.repo, 1, [False])
        self.assertGreaterEqual(ens.call_count, 1, "the land loop")

    def test_respawn_none_without_a_suite_command(self):
        os.environ.pop("FM_POSTMERGE_CMD")
        slanes.pm_set(self.p, self.sha, at=OLD)
        self.assertEqual(self.ensure(), 0, "no suite, no verify to run")


class PmShapeFirst(PmCase):
    def setUp(self):
        super().setUp()
        self.shape_ish = f"echo shape >> {self.mark}; " + RED_BOTH
        self.full = f"echo full >> {self.mark}; " + RED_BOTH
        self.env(FM_POSTMERGE_SHAPE=self.shape_ish, FM_POSTMERGE_CMD=self.full, FM_POSTMERGE_RERUN=RED_BOTH)
        patcher = unittest.mock.patch.object(c, "REPO_SHAPE", ("m",))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.tid = self.task()

    def both(self):
        self.lane("a.txt")
        self.lane("b.txt")
        return self.merge("a.txt", self.tid), self.merge("b.txt", self.task("Other"))

    def test_shape_first_the_default_command_is_the_repo_shape_modules_of_this_repos_runner(self):
        os.environ.pop("FM_POSTMERGE_SHAPE")
        self.assertEqual(slanes.pm_shape_cmd(self.repo), "", "no runner here: no shape pass")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("")
        self.assertEqual(slanes.pm_shape_cmd(self.repo), "python3 plugin/tests/run.py m")
        self.env(FM_POSTMERGE_SHAPE="echo x")
        self.assertEqual(slanes.pm_shape_cmd(self.repo), "echo x")

    def test_shape_first_a_green_shape_pass_goes_on_to_the_full_suite(self):
        self.lane("a.txt")
        sha = self.merge("a.txt", self.tid)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["shape", "full"])
        self.assertEqual(self.rec(sha)["state"], "green")

    def test_shape_first_a_shape_red_is_recorded_before_the_full_suite_runs(self):
        a, b = self.both()
        slanes.pm_run(self.p, self.repo)
        red = [r for r in slanes.pm_records(self.p).values() if r["state"] in ("red", "reverted", "semantic")]
        self.assertEqual([r["classes"] for r in red], [["m.B"]])
        self.assertEqual(red[0]["sha"], b)
        # the HEAD probe stopped at the shape pass, so it stands for nothing else: A is green only by a full run of its own
        # tree (the one "full" below), never "the rest of the suite green on HEAD" (that run never happened)
        self.assertEqual(self.ran(), ["shape", "shape", "full", "shape"], "b's red came after one real full run, on a")
        ra = self.rec(a)
        self.assertEqual((ra["state"], ra.get("covered_by"), ra.get("narrowed")), ("green", a, False))

    def test_shape_first_a_shape_only_probe_never_covers_a_merge_it_did_not_run_the_suite_on(self):
        a, b = self.both()
        with unittest.mock.patch.object(slanes, "_pm_green_at", return_value=False) as probe, \
                unittest.mock.patch.object(slanes, "pm_verify", return_value=False), \
                unittest.mock.patch.object(slanes, "_pm_first_red", return_value=1), \
                unittest.mock.patch.object(slanes, "_pm_cmd_green_at", return_value=False), \
                unittest.mock.patch.object(slanes, "_pm_cover") as cover:
            def stopped(p, main, sha, reds=None, short=None, **_):  # T-5936: part, since, heads
                if reds is not None:
                    reds.append("m.B")
                if short is not None:
                    short.append(True)  # the probe ended at the shape pass
                return False
            probe.side_effect = stopped
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(cover.call_count, 0, "no narrowing and no cover on a probe whose full suite never ran")

    def test_shape_first_a_shape_run_that_names_no_class_is_no_verdict_and_the_full_suite_decides(self):
        for shape in ("echo 'run.py: no test matches m.Gone'; exit 1", "exit 1", "echo 'run.py: m not started'; exit 1"):
            with self.subTest(shape=shape):
                self.env(FM_POSTMERGE_SHAPE=f"echo shape >> {self.mark}; " + shape, FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0")
                os.remove(self.mark) if os.path.exists(self.mark) else None
                self.lane(f"n{len(shape)}.txt")
                sha = self.merge(f"n{len(shape)}.txt", self.task())
                slanes.pm_run(self.p, self.repo)
                self.assertEqual(self.ran(), ["shape", "full"], "a module missing from an older tree is not a red")
                self.assertEqual(self.rec(sha)["state"], "green")

    def test_shape_first_a_shape_run_that_names_no_class_is_no_verdict_at_the_head_probe_too(self):
        self.env(FM_POSTMERGE_SHAPE=f"echo shape >> {self.mark}; echo 'run.py: no test matches m.Gone'; exit 1",
                 FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0")
        self.lane("a.txt")
        self.lane("c.txt")
        sa = self.merge("a.txt", self.tid)
        sc = self.merge("c.txt", self.task("Other"))
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["shape", "full"])
        self.assertEqual((self.rec(sa)["state"], self.rec(sc)["state"]), ("green", "green"))

    def test_shape_first_a_shape_class_red_only_inside_the_full_run_is_flaky_and_the_full_suite_still_runs(self):
        self.lane("a.txt")
        self.lane("b.txt")
        self.env(FM_POSTMERGE_RERUN="exit 0")  # red in the shape pass, green alone
        self.merge("a.txt", self.tid)
        sha = self.merge("b.txt", self.task("Other"))
        slanes.pm_run(self.p, self.repo)
        self.assertIn("full", self.ran(), "a shape red that is no merge's does not stand in for the suite")
        self.assertEqual(self.rec(sha)["state"], "green")

    def test_shape_first_the_head_probe_of_several_pending_merges_runs_the_shape_modules_first_too(self):
        self.lane("a.txt")
        self.lane("c.txt")
        self.merge("a.txt", self.tid)
        self.merge("c.txt", self.task("Other"))
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["shape", "full"], "one probe covers both merges: one shape pass, one full run")

    def test_shape_first_a_shape_pass_that_times_out_does_not_stand_for_a_red(self):
        self.env(FM_POSTMERGE_SHAPE="exit 124")
        self.lane("a.txt")
        sha = self.merge("a.txt", self.tid)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["full"])
        self.assertEqual(self.rec(sha)["state"], "green")


    def test_shape_first_a_timed_out_alone_rerun_of_a_shape_red_falls_through_to_the_full_suite(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        self.both()
        head = self.git("rev-parse", "HEAD")
        short, reds = [], []
        self.assertFalse(slanes._pm_green_at(self.p, self.repo, head, reds=reds, short=short, since=self.base))
        self.assertEqual(short, [], "a timed-out alone rerun is no short answer: it says nothing of the suite")
        self.assertIn("full", self.ran(), "a timed-out alone rerun is no red alone and no green: the full suite decides")

    def test_shape_first_a_timed_out_rerun_keeps_the_partial_plan_from_going_green_on_nothing(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        self.both()
        head = self.git("rev-parse", "HEAD")
        part, short = [], []
        with unittest.mock.patch.object(slanes, "_pm_partial", return_value=("", [])):  # a plan that selects no test
            ok = slanes._pm_green_at(self.p, self.repo, head, reds=[], short=short, part=part, since=self.base)
        self.assertFalse(ok, "a plan that selects nothing must not stand as a green after a timed-out rerun")
        self.assertEqual(part, [], "no partial plan: the full suite decides")
        self.assertIn("full", self.ran())

    def test_shape_first_a_timed_out_alone_rerun_in_verify_leaves_the_merge_pending_and_reverts_nothing(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        a, b = self.both()
        slanes.pm_run(self.p, self.repo)
        self.assertIn("full", self.ran(), "a shape red whose alone rerun timed out still gets the full suite's verdict")
        self.assertIn(self.rec(b)["state"], ("pending", "timeout"), "a timed-out alone run blames no merge: no revert")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual((self.rec(b)["state"], self.rec(b).get("timeout_classes")), ("timeout", ["m.B"]),
                         "after the tries: timeout, never reverted; the full run's red class is kept on the record")
        self.assertNotIn("reverted", [r["state"] for r in slanes.pm_records(self.p).values()])

    def test_shape_first_a_shape_red_in_verify_whose_alone_rerun_times_out_still_gets_the_full_suite(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        a, b = self.both()
        slanes.pm_set(self.p, a, state="green")  # the older merge is settled: verify claims b, the newer one
        slanes.pm_verify(self.p, self.repo, b)  # the shape block of verify itself, not the HEAD probe's
        self.assertIn("full", self.ran(), "a timed-out alone rerun gives no verdict: verify falls through to the full suite")
        self.assertIn(self.rec(b)["state"], ("pending", "timeout"), "and the merge is never reverted for the timeout")


class PmSemanticRed(PmCase):
    """Lane A and lane B each pass the shape modules alone; merged together they fail m.B (the first parent, with only
    B on it, is green). No one lane is to blame, so no revert: one express FIX names both."""

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_SHAPE=RED_BOTH, FM_POSTMERGE_CMD=RED_BOTH, FM_POSTMERGE_RERUN=RED_BOTH)
        patcher = unittest.mock.patch.object(c, "REPO_SHAPE", ("m",))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.a, self.b = self.task("Lane A"), self.task("Lane B")

    def green_alone(self, *tids):
        """Mark the lanes as the accept does: check_shape is the tip the shape modules ran green at. The tip is the
        branch's own, so it is written when the lane exists (lane() below), and a lane merged later is that tip's sha^2."""
        self.alone = getattr(self, "alone", set()) | set(tids)
        self.mark_alone()

    def mark_alone(self):
        from sampo import cli
        for t in getattr(self, "alone", ()):
            name = {self.a: "a.txt", self.b: "b.txt"}.get(t) or getattr(self, "names", {}).get(t)
            tip = self.git("rev-parse", "--verify", "-q", f"b-{name}") if name else ""
            if tip:
                cli.mutate(self.p, t, lambda x, tip=tip: x.meta.update(check_shape=tip), "test_mark", {})

    def lane(self, name, text="x\n"):
        super().lane(name, text)
        self.mark_alone()

    def meet(self):
        """B lands first, A on top of it (A's lane never saw B): A's merge is red in m.B."""
        self.lane("a.txt")
        self.lane("b.txt")
        sb = self.merge("b.txt", self.b)
        sa = self.merge("a.txt", self.a)
        return sa, sb

    def fixes(self):
        return [b for b in c.load_briefs(self.p, include_archive=True)
                if b.id not in (self.a, self.b) and "m.B" in b.section("Raw request")]

    def test_semantic_red_two_lanes_each_green_alone_file_one_express_fix_and_no_revert(self):
        self.green_alone(self.a, self.b)
        sa, sb = self.meet()
        slanes.pm_run(self.p, self.repo)
        r = self.rec(sa)
        self.assertEqual((r["state"], r["classes"]), ("semantic", ["m.B"]))
        self.assertEqual(self.rec(sb)["state"], "green")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), "nothing was reverted")
        (fix,) = self.fixes()
        self.assertEqual(fix.type, "FIX")
        self.assertTrue(train.is_express(fix), "urgent: it trains next and alone")
        text = fix.section("Raw request")
        self.assertIn(self.a, text)
        self.assertIn(self.b, text)
        self.assertIn("m.B", fix.title)
        self.assertEqual(fix.meta.get("trunk_red"), ["m.B"])
        slanes.pm_wait(self.p, self.repo)  # a semantic red holds no land: the FIX is the way out

    def test_semantic_red_is_filed_once(self):
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        slanes.pm_run(self.p, self.repo)
        slanes.pm_set(self.p, sa, state="pending")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(len(self.fixes()), 1)

    def test_semantic_red_a_lane_not_green_alone_is_reverted_as_before(self):
        self.green_alone(self.b)  # A has no shape pass on record: it may be A's own fault
        sa, _ = self.meet()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "reverted")
        self.assertEqual(self.fixes(), [])

    def test_semantic_red_a_stale_mark_is_no_green_alone_the_lane_tip_moved_since_the_shape_pass(self):
        from sampo import cli
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        cli.mutate(self.p, self.a, lambda x: x.meta.update(check_shape="0" * 40), "test_mark", {})  # a tip since replaced
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "reverted", "the mark names another tip than the one merged")
        self.assertEqual(self.fixes(), [])

    def test_semantic_red_a_partner_with_a_stale_mark_is_no_partner(self):
        from sampo import cli
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        cli.mutate(self.p, self.b, lambda x: x.meta.update(check_shape="0" * 40), "test_mark", {})
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "reverted")

    def test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first(self):
        with open(os.path.join(self.repo, "m.py"), "w") as f:  # the red class's module, naming c.txt and not b.txt
            f.write("# reads c.txt\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "m")
        self.base = self.git("rev-parse", "HEAD")
        d = self.task("Lane C")
        self.names = {d: "c.txt"}
        self.green_alone(self.a, self.b, d)
        for n in ("a.txt", "b.txt", "c.txt"):
            self.lane(n)
        self.merge("b.txt", self.b)
        self.merge("c.txt", d)
        sa = self.merge("a.txt", self.a)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["partners"], [d, self.b], "the lane whose file the class reads leads")

    def test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix(self):
        """After the semantic red, the next merge fails the same classes on its first parent too: it is trunk's red, which
        the open semantic FIX already owns (by class subset), not a second FIX under another key."""
        self.green_alone(self.a, self.b)
        self.meet()
        slanes.pm_run(self.p, self.repo)
        (fix,) = self.fixes()
        e = self.task("Lane E")
        self.lane("e.txt")
        se = self.merge("e.txt", e)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(se)["state"], "inherited")
        self.assertEqual([f.id for f in self.fixes()], [fix.id], "one FIX for the one red")
        self.assertEqual([b.id for b in c.load_briefs(self.p) if b.type == "FIX" and b.id != fix.id], [])

    def test_semantic_red_a_class_in_the_lanes_own_test_module_is_never_spared_the_revert(self):  # T-10409
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        with unittest.mock.patch.object(slanes, "_pm_own_mods", return_value=["m"]):  # A's criteria name module m
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "reverted", "m.B is a class of a module the lane owns: the lane's to answer for")
        self.assertEqual(self.fixes(), [])

    def test_semantic_red_a_merge_with_no_lane_landed_since_its_base_is_reverted_as_before(self):
        self.green_alone(self.a)
        self.lane("a.txt")
        self.lane("b.txt")
        with open(os.path.join(self.repo, "b.txt"), "w") as f:  # b.txt on trunk by hand: no merge of a lane
            f.write("x\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "b by hand")
        sa = self.merge("a.txt", self.a)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "reverted")

    def test_semantic_red_a_red_outside_the_shape_modules_is_reverted_as_before(self):
        self.green_alone(self.a, self.b)
        self.env(FM_POSTMERGE_SHAPE="exit 0", FM_POSTMERGE_CMD=RED_BOTH.replace("m.B", "other.C"),
                 FM_POSTMERGE_RERUN=RED_BOTH.replace("m.B", "other.C"))
        sa, _ = self.meet()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "reverted", "only the shape modules' green alone is on record")

    # ---- the closes that fail only on the FIX's classes wait for it, and close again when it lands
    def fix_and_refusal(self, why="the gates are red: failing test_docs.Agents (t)"):
        self.green_alone(self.a, self.b)
        from sampo import cli
        fix, _ = __import__("sampo.eco", fromlist=["eco"]).capture_once(self.p, "Trunk red: test_docs.Agents\n\nx", "FIX",
                                                                          "trunk-red", key="Trunk red: test_docs.Agents")
        cli.mutate(self.p, fix.id, lambda x: x.meta.update(priority="urgent", trunk_red=["test_docs.Agents"]), "test_mark", {})
        return fix.id, why

    def test_semantic_red_a_close_failing_only_on_the_fixs_classes_waits_for_it(self):
        fid, why = self.fix_and_refusal()
        self.assertTrue(train._fix_wait(self.p, self.repo, self.a, why))
        b = c.find_brief(self.p, self.a)
        self.assertEqual(b.meta.get("close_waits_on"), fid)
        self.assertIn(fid, b.section("Log"))

    def test_semantic_red_a_close_failing_on_anything_else_is_left_as_before(self):
        fid, _ = self.fix_and_refusal()
        for why in ("the gates are red: failing test_docs.Agents and test_run.EnvClassified",
                    "no audit recorded: review the merged diff",
                    "the gates are red: failing test_other.Thing"):
            with self.subTest(why=why):
                self.assertFalse(train._fix_wait(self.p, self.repo, self.a, why))
        self.assertIsNone(c.find_brief(self.p, self.a).meta.get("close_waits_on"))

    def test_semantic_red_a_closed_fix_is_not_waited_for(self):
        fid, why = self.fix_and_refusal()
        from sampo import cli
        cli.mutate(self.p, fid, lambda x: x.meta.update(status="done"), "test_mark", {})
        self.assertFalse(train._fix_wait(self.p, self.repo, self.a, why))

    def test_semantic_red_the_close_is_queued_to_close_again_when_the_fix_lands(self):
        fid, why = self.fix_and_refusal()
        tid = self.a
        b = c.find_brief(self.p, tid)
        b.append_log(f"land: close refused: {why} @ {train._brief_hash(b)} abc1234 {train._code_id()}")
        c.save_brief(self.p, b)
        self.assertTrue(train._fix_wait(self.p, self.repo, tid, why))
        self.assertFalse(train._fix_released(self.p, self.repo, tid, landed=[]), "the FIX is not on trunk yet")
        b = c.find_brief(self.p, tid)
        self.assertIsNotNone(train._refused_before(b, "abc1234"), "the refusal memo stands while it waits")
        self.assertTrue(train._fix_released(self.p, self.repo, tid, landed=[fid]), "it landed in this land")
        b = c.find_brief(self.p, tid)
        self.assertIsNone(b.meta.get("close_waits_on"))
        self.assertIn("land: close queued again", b.section("Log"))
        self.assertIsNone(train._refused_before(b, "abc1234"), "the memo no longer says 'no retry': the close runs again")
        self.assertFalse(train._fix_released(self.p, self.repo, tid, landed=[fid]), "once: nothing left to release")

    def test_semantic_red_a_leftover_waiting_for_its_fix_is_not_closed_by_the_sweep(self):
        fid, why = self.fix_and_refusal()
        self.assertTrue(train._fix_wait(self.p, self.repo, self.a, why))
        self.assertEqual(train._fix_waiting(self.p, self.repo, [self.a, self.b]), {self.a: fid})


class PmShipCovers(PmCase):
    """T-6012: 266 landed merges sat unverified past 30 min: the verify yields to every ship, and a ship's own full suite
    on trunk was never credited to the pending records, so the same suite ran twice. A ship's full, uncut green suite on
    sha X now settles the pending merges in X's history; a red one leaves them pending with its red classes, which the
    verify's bisect uses alone (no full suite at HEAD first)."""

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD="exit 0")
        self.shas = []
        for name in ("a.txt", "b.txt", "c.txt"):
            self.lane(name)
            self.shas.append(self.merge(name, self.task(name)))
        self.a, self.b, self.c = self.shas

    def states(self):
        return [self.rec(s)["state"] for s in self.shas]

    def test_ship_covers_a_full_green_run_covers_every_pending_ancestor_and_none_after_it(self):
        slanes.pm_ship_settle(self.p, self.repo, self.b, 0, "")
        self.assertEqual(self.states(), ["green", "green", "pending"])
        for s in (self.a, self.b):
            self.assertEqual(self.rec(s)["covered_by"], self.b)
            self.assertFalse(self.rec(s)["narrowed"], "the full suite ran on that tree: no narrowing to say")
            self.assertFalse(self.rec(s)["partial"])
        said = c.find_brief(self.p, self.rec(self.a)["task"]).section("Log")
        self.assertIn("ship", said, "how names the ship run")
        self.assertIn(self.b[:9], said)

    def test_ship_covers_a_merge_not_in_the_run_s_history_stays_pending(self):
        slanes.pm_ship_settle(self.p, self.repo, self.a, 0, "")
        self.assertEqual(self.states(), ["green", "pending", "pending"])

    def test_ship_covers_a_partial_run_covers_nothing(self):
        slanes.pm_ship_settle(self.p, self.repo, self.c, 0, "", full=False)
        self.assertEqual(self.states(), ["pending"] * 3)

    def test_ship_covers_a_run_cut_at_its_limit_covers_nothing_and_names_no_red(self):
        slanes.pm_ship_settle(self.p, self.repo, self.c, 124, "not run class: m.B\n")
        self.assertEqual(self.states(), ["pending"] * 3)
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas))

    def test_ship_covers_a_red_run_leaves_them_pending_with_its_red_classes(self):
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, "FAIL: test_t (m.B.test_t)\n")
        self.assertEqual(self.states(), ["pending"] * 3)
        for s in (self.a, self.b):
            self.assertEqual(self.rec(s)["ship_red"], {"sha": self.b, "classes": ["m.B"]})
        self.assertNotIn("ship_red", self.rec(self.c), "not in the red run's history")

    def test_ship_covers_a_red_that_names_no_class_is_no_narrowing(self):
        slanes.pm_ship_settle(self.p, self.repo, self.b, 2, "Traceback: boom\n")
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas))

    def test_ship_covers_a_live_runner_s_record_is_left_alone(self):
        slanes.pm_set(self.p, self.a, state="running", pid=os.getpid(), ticks=c.proc_ticks(os.getpid()))
        slanes.pm_ship_settle(self.p, self.repo, self.b, 0, "")
        self.assertEqual(self.states(), ["running", "green", "pending"])

    def test_ship_covers_the_verify_bisects_a_ship_red_with_its_classes_alone(self):
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0",
                 FM_POSTMERGE_RERUN=f"echo rerun {{classes}} >> {self.mark}; [ -f b.txt ] && exit 1; exit 0")
        slanes.pm_ship_settle(self.p, self.repo, self.c, 1, "FAIL: test_t (m.B.test_t)\n")
        with unittest.mock.patch.object(slanes, "ship_yield", return_value=0), \
                unittest.mock.patch.object(slanes, "_pm_revert", return_value=False):
            slanes.pm_run(self.p, self.repo)
        ran = self.ran()
        self.assertEqual(ran[:2], ["rerun", "m.B"], "the classes alone first: no full suite at HEAD")
        self.assertEqual(ran.count("full"), 1, "then one full suite for the rest, not one per merge")
        self.assertGreater(ran.index("full"), max(i for i, w in enumerate(ran) if w == "rerun"))
        self.assertEqual(self.rec(self.a)["state"], "green", "green on the classes, the rest of the ship's suite green")
        self.assertEqual(self.rec(self.a)["covered_by"], self.a)
        self.assertTrue(self.rec(self.a)["narrowed"])
        self.assertIn("ship", c.find_brief(self.p, self.rec(self.a)["task"]).section("Log"))
        self.assertIsNone(self.rec(self.b).get("ship_red"), "the note is used once")

    def test_ship_covers_release_covers_only_the_tree_it_ran_on_with_the_projects_own_suite(self):
        from sampo import release
        tree = self.git("rev-parse", f"{self.b}^{{tree}}")
        settle = lambda t, test, hit=None, code=0: release._settle_verify(  # noqa: E731
            self.p, self.repo, self.b, t, test, hit, code, "")
        settle(self.git("rev-parse", f"{self.a}^{{tree}}"), ["exit", "0"])
        self.assertEqual(self.states(), ["pending"] * 3, "the ship's tree is not X's: it proves nothing of X")
        settle(tree, ["make", "check"])
        self.assertEqual(self.states(), ["pending"] * 3, "not the project's full suite command")
        settle(tree, ["exit", "0"], hit="the gates' pass")
        self.assertEqual(self.states(), ["pending"] * 3, "a reuse ran no suite")
        settle(tree, ["exit", "0"], code=0)
        self.assertEqual(self.states(), ["green", "green", "pending"])

    def test_ship_covers_a_run_that_is_not_a_test_failure_exit_covers_nothing_and_notes_nothing(self):
        for code in (2, 137, 124):  # a crash, a kill, a cut: even with a FAIL line in the output
            slanes.pm_ship_settle(self.p, self.repo, self.b, code, "FAIL: test_t (m.B.test_t)\n")
        self.assertEqual(self.states(), ["pending"] * 3)
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas))

    def test_ship_covers_a_run_cut_at_its_deadline_with_one_red_class_covers_nothing_and_notes_nothing(self):
        cut = ("FAIL: test_t (m.B.test_t)\n\n  failed class: m.B\n\nRan 90 tests in 5.0s\n\nFAILED (1 classes: m.B)\n"
               "not run (deadline): 1\n  not run class: m.C\n")  # run.py's own report of a run it stopped: exit 1
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, cut)
        self.assertEqual(self.states(), ["pending"] * 3)
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas), "no class set is the whole red")
        slanes.pm_ship_settle(self.p, self.repo, self.b, 0, "Ran 9 tests\n\nINCOMPLETE (stopped at its deadline)\n")
        self.assertEqual(self.states(), ["pending"] * 3, "and no green of a cut run is a whole green, whatever its exit")

    def test_ship_covers_a_red_note_names_every_class_the_closing_block_lists_too(self):
        out = "FAIL: test_t (m.B.test_t)\n  failed class: m.A\n  failed class: m.B\n"  # m.A's FAIL line fell off a 1 MB tail
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, out)
        self.assertEqual(self.rec(self.a)["ship_red"]["classes"], ["m.A", "m.B"])

    def test_ship_covers_a_bisect_that_is_not_taken_up_keeps_its_note_for_the_next_look(self):
        self.env(FM_POSTMERGE_RERUN=f"echo rerun {{classes}} >> {self.mark}; exit 0")
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, "FAIL: test_t (m.B.test_t)\n")
        recs = slanes.pm_records(self.p)
        with unittest.mock.patch.object(slanes, "_pm_claim", return_value=None):
            self.assertFalse(slanes._pm_ship_bisect(self.p, self.repo, [self.a, self.b, self.c], recs, set()))
        self.assertEqual(self.rec(self.a)["ship_red"]["classes"], ["m.B"], "not claimed: the note is not spent")
        self.assertEqual(self.ran(), [])


class PmOneRunner(PmCase):
    """T-6012: four `lane verify` runners were found sleeping in ship_yield at once. One lives per project: pm_spawn
    starts none while a live one holds the claim, and a runner that finds another live one exits at once."""

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0")
        self.lane("a.txt")
        self.sha = self.merge("a.txt", self.task())
        os.environ.pop("FOREMAN_NO_BACKGROUND", None)
        self.other = subprocess.Popen(["sleep", "120"])  # a real process: another runner's stand-in
        self.addCleanup(self.other.wait)
        self.addCleanup(self.other.kill)

    def spawn(self):
        with unittest.mock.patch.object(slanes.subprocess, "Popen") as popen:  # its pid never reaches a signal
            slanes.pm_spawn(self.p, self.repo)
        return popen.call_count

    def test_one_runner_spawn_starts_none_while_a_live_runner_holds_the_claim(self):
        self.assertTrue(slanes._pm_runner_claim(self.p, self.other.pid))
        self.assertEqual(self.spawn(), 0)

    def test_one_runner_spawn_starts_one_with_no_claim_or_a_dead_one(self):
        self.assertEqual(self.spawn(), 1)
        slanes._pm_runner_claim(self.p, self.other.pid)
        self.other.kill()
        self.other.wait()
        self.assertEqual(self.spawn(), 1, "the claim's process is gone")

    def test_one_runner_a_reused_pid_with_another_start_time_holds_nothing(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        path = os.path.join(slanes._pm_dir(self.p), ".runner")
        with open(path) as f:
            row = json.load(f)
        row["ticks"] += 7
        with open(path, "w") as f:
            json.dump(row, f)
        self.assertEqual(self.spawn(), 1)

    def test_one_runner_a_runner_that_finds_another_live_one_exits_at_once(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), [], "it verified nothing")
        self.assertEqual(self.rec(self.sha)["state"], "pending")
        self.assertTrue(slanes._pm_runner_live(self.p), "and the live runner's claim stands")

    def test_one_runner_a_runner_takes_the_claim_for_its_pass_and_gives_it_back(self):
        seen = []
        real = slanes._pm_pass
        with unittest.mock.patch.object(slanes, "ship_yield", return_value=0), \
                unittest.mock.patch.object(slanes, "_pm_pass",
                                           lambda *a: seen.append(slanes._pm_runner_live(self.p)) or real(*a)):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(seen, [True])
        self.assertFalse(slanes._pm_runner_live(self.p))
        self.assertEqual(self.rec(self.sha)["state"], "green")

    def test_one_runner_a_merge_recorded_during_the_pass_is_taken_by_the_same_runner(self):
        self.lane("b.txt")
        real = slanes._pm_pass
        calls = []

        def pass_(*a):
            calls.append(1)
            out = real(*a)
            if len(calls) == 1:  # lands as the pass ends, claim still held: its pm_spawn found the runner live, started none
                self.second = self.merge("b.txt", self.task("B"))
            return out
        with unittest.mock.patch.object(slanes, "ship_yield", return_value=0), \
                unittest.mock.patch.object(slanes, "_pm_pass", pass_):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(len(calls), 2)
        self.assertEqual(self.rec(self.second)["state"], "green")

    def test_one_runner_a_claim_its_owner_stopped_refreshing_is_nobody_s_though_the_process_lives(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        path = os.path.join(slanes._pm_dir(self.p), ".runner")
        with open(path) as f:
            row = json.load(f)
        row["t"] -= slanes.PM_RUNNER_STALE_S + 5  # a wedged runner: alive, silent
        with open(path, "w") as f:
            json.dump(row, f)
        self.assertFalse(slanes._pm_runner_live(self.p))
        self.assertEqual(self.spawn(), 1)

    def test_one_runner_a_long_pass_keeps_its_claim_fresh_past_the_stale_bound(self):
        stamps = []

        def pass_(*a):
            path = os.path.join(slanes._pm_dir(self.p), ".runner")
            for _ in range(3):
                with open(path) as f:
                    stamps.append(json.load(f)["t"])
                time.sleep(0.15)
        with unittest.mock.patch.object(slanes, "PM_RUNNER_BEAT_S", 0.05), \
                unittest.mock.patch.object(slanes, "_pm_pass", pass_):
            slanes.pm_run(self.p, self.repo)
        self.assertGreater(stamps[-1], stamps[0], "the owner refreshed the claim while the pass ran")
        self.assertFalse(slanes._pm_runner_live(self.p), "and gave it back after")

    def test_one_runner_a_spawn_that_finds_a_live_runner_leaves_a_trace(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        self.spawn()
        with open(os.path.join(self.p.dir, "ledger.jsonl")) as f:
            events = [json.loads(ln).get("event") for ln in f if ln.strip()]
        self.assertIn("postmerge_spawn_held", events)

    def test_one_runner_after_its_passes_a_merge_still_waiting_gets_a_fresh_runner(self):
        spawned = []

        def pass_(*a):
            self.merge_n = getattr(self, "merge_n", 0) + 1
            self.lane(f"n{self.merge_n}.txt")
            self.merge(f"n{self.merge_n}.txt", self.task(f"N{self.merge_n}"))  # one lands in every pass
        with unittest.mock.patch.object(slanes, "_pm_pass", pass_), \
                unittest.mock.patch.object(slanes, "pm_spawn", lambda p, m: spawned.append(1)):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.merge_n, slanes.PM_RUNNER_PASSES, "the passes are bounded")
        self.assertEqual(spawned, [1], "and the last one's merge is handed to a new runner")
        self.assertFalse(slanes._pm_runner_live(self.p), "the claim was given back first, so that runner may start")

    def test_one_runner_a_runner_that_raises_hands_the_merges_held_for_it_to_a_new_one(self):
        spawned = []

        def pass_(*a):
            self.lane("late.txt")
            self.merge("late.txt", self.task("Late"))  # lands while the claim is held: its pm_spawn started none
            raise RuntimeError("boom")
        with unittest.mock.patch.object(slanes, "_pm_pass", pass_), \
                unittest.mock.patch.object(slanes, "pm_spawn", lambda p, m: spawned.append(slanes._pm_runner_live(p))):
            with self.assertRaises(RuntimeError):
                slanes.pm_run(self.p, self.repo)
        self.assertEqual(spawned, [False], "one new runner, started after the claim was given back")

    def test_one_runner_a_runner_that_raises_with_nothing_held_spawns_none(self):
        spawned = []

        def pass_(*a):
            raise RuntimeError("boom")
        with unittest.mock.patch.object(slanes, "_pm_pass", pass_), \
                unittest.mock.patch.object(slanes, "pm_spawn", lambda p, m: spawned.append(1)):
            with self.assertRaises(RuntimeError):
                slanes.pm_run(self.p, self.repo)
        self.assertEqual(spawned, [], "a crash that no merge waited behind is not retried in a loop")

    def test_one_runner_with_no_project_the_pass_runs_bare_once(self):
        with unittest.mock.patch.object(slanes, "_pm_pass") as pass_, \
                unittest.mock.patch.object(slanes, "_pm_runner_claim") as claim:
            slanes.pm_run(None, self.repo)
        self.assertEqual(pass_.call_count, 1)
        claim.assert_not_called()


def symlink_merge(repo, git, tid):
    """T-7750: the merge that wedged main on 2026-11-28. A lane turns folder m/old into m/new plus a symlink m/old -> new,
    then trunk edits m/new: `git revert -m 1` of that merge conflicts, and `git revert --abort` then exits 128 and leaves
    REVERT_HEAD and conflict markers in the checkout. `git` gives a command's stripped stdout. The merge's sha."""
    def put(rel, text):
        with open(os.path.join(repo, rel), "w") as f:
            f.write(text)
    os.makedirs(os.path.join(repo, "m", "old"))
    put("m/old/a", "a1\na2\na3\n")
    put("m/old/b", "b\n")
    put("side.txt", "side\n")
    git("add", "-A")
    git("commit", "-qm", "m and side")
    trunk = git("rev-parse", "--abbrev-ref", "HEAD")
    git("checkout", "-qb", "b-link")
    git("mv", "m/old", "m/new")
    os.symlink("new", os.path.join(repo, "m", "old"))
    git("add", "-A")
    git("commit", "-qm", "rename, the old path a link")
    git("checkout", "-q", trunk)
    put("t.txt", "t\n")
    git("add", "-A")
    git("commit", "-qm", "trunk side")
    git("merge", "-q", "--no-ff", "-m", f"Merge link ({tid})", "b-link")
    sha = git("rev-parse", "HEAD")
    put("m/new/a", "a1\nA2 trunk\na3\n")
    put("m/new/extra", "extra\n")
    git("add", "-A")
    git("commit", "-qm", "after")
    return sha


class PmRevertOffTree(PmCase):
    """T-7750: a red merge is reverted without touching main's files: the revert is built with merge-tree and main is
    fast-forwarded to it. A conflict leaves main exactly as it was, never mid-revert (2026-11-28: every verb that read
    main's code crashed on its conflict markers)."""
    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD="exit 0")
        settle = unittest.mock.patch.object(slanes, "_pm_settle", return_value=False)
        settle.start()
        self.addCleanup(settle.stop)

    def red(self, sha):
        slanes.pm_set(self.p, sha, state="red", classes=["m.T.t"])

    def dirty(self):
        """An unrelated edit and an untracked file, like another session's work in main: both must stay."""
        with open(os.path.join(self.repo, "side.txt"), "a") as f:
            f.write("mine\n")
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("n\n")

    def assert_untouched(self, head, status):
        self.assertEqual(self.git("rev-parse", "-q", "--verify", "REVERT_HEAD"), "", "no revert left in progress")
        self.assertEqual(self.git("ls-files", "-u"), "", "no unmerged entry")
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(self.git("status", "--porcelain"), status, "main's files are as they were")
        self.assertTrue(os.path.islink(os.path.join(self.repo, "m", "old")), "the link stays a link")
        with open(os.path.join(self.repo, "side.txt")) as f:
            self.assertEqual(f.read(), "side\nmine\n")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "notes.txt")))

    def conflicted(self):
        sha = symlink_merge(self.repo, self.git, self.task())
        with unittest.mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, "T-0001", self.repo)
        self.dirty()
        self.red(sha)
        return sha, self.git("rev-parse", "HEAD"), self.git("status", "--porcelain")

    def test_revert_that_conflicts_leaves_main_as_it_was(self):
        sha, head, status = self.conflicted()
        self.assertTrue(slanes._pm_revert(self.p, self.repo, sha))
        self.assertEqual(self.rec(sha)["state"], "conflict")
        self.assert_untouched(head, status)

    def test_revert_that_applies_is_one_commit_on_main_and_keeps_other_work(self):
        with open(os.path.join(self.repo, "side.txt"), "w") as f:
            f.write("side\n")
        self.git("add", "side.txt")
        self.git("commit", "-qm", "side")
        self.lane("a.txt")
        sha = self.merge("a.txt", self.task())
        head = self.git("rev-parse", "HEAD")
        self.dirty()
        self.red(sha)
        self.assertTrue(slanes._pm_revert(self.p, self.repo, sha))
        self.assertIn(f"This reverts commit {sha}", self.git("log", "-1", "--format=%B"))
        self.assertTrue(self.git("log", "-1", "--format=%s").startswith('Revert "Merge a.txt'))
        self.assertEqual(self.git("rev-parse", "HEAD^"), head, "one commit on top of main")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")), "the lane's file is gone from the files too")
        self.assertEqual(self.git("status", "--porcelain"), "M side.txt\n?? notes.txt")  # the helper strips the leading space
        self.assertTrue(slanes._pm_reverted(self.repo, sha))

    def test_revert_falls_back_in_place_and_a_stuck_one_is_undone(self):
        real = slanes._git

        def git(root, *args, **kw):
            if args[:1] == ("merge-tree",):
                return subprocess.CompletedProcess(["git", *args], 129, "", "unknown option")  # an old git
            return real(root, *args, **kw)
        sha, head, status = self.conflicted()
        with unittest.mock.patch.object(slanes, "_git", git):
            self.assertTrue(slanes._pm_revert(self.p, self.repo, sha))
        self.assertEqual(self.rec(sha)["state"], "conflict")
        self.assert_untouched(head, status)
        self.assertFalse(os.path.exists(slanes._pm_revert_mark(self.repo)), "Sampo's mark goes with its revert")

    def test_revert_git_cannot_commit_waits_and_never_reverts_in_place(self):
        """A commit-tree failure (no identity, a hook) is no older git: the record stays red and main is untouched."""
        real = slanes._git

        def git(root, *args, **kw):
            if args[:1] == ("commit-tree",):
                return subprocess.CompletedProcess(["git", *args], 128, "", "fatal: empty ident name not allowed")
            return real(root, *args, **kw)
        self.lane("a.txt")
        sha = self.merge("a.txt", self.task())
        head = self.git("rev-parse", "HEAD")
        self.red(sha)
        with unittest.mock.patch.object(slanes, "_git", git):
            self.assertFalse(slanes._pm_revert(self.p, self.repo, sha))
        self.assertEqual(self.rec(sha)["state"], "red", "retried by a later pass")
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "no revert commit made in place")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertEqual(self.git("rev-parse", "-q", "--verify", "REVERT_HEAD"), "")


class PmDropGone(unittest.TestCase):
    """T-7750: the files a stuck revert made go, then the folders that leaves empty: never through a symlinked folder."""
    def test_a_folder_reached_through_a_link_outside_the_checkout_stays(self):
        import tempfile
        top = tempfile.mkdtemp()
        self.addCleanup(subprocess.run, ["rm", "-rf", top])
        main, out = os.path.join(top, "main"), os.path.join(top, "out")
        os.makedirs(os.path.join(out, "b"))
        os.makedirs(os.path.join(main, "m", "x"))
        os.symlink(out, os.path.join(main, "a"))
        with open(os.path.join(main, "m", "x", "y"), "w") as f:
            f.write("y\n")
        slanes._drop_gone(main, ["a/b/z", "m/x/y"])
        self.assertTrue(os.path.isdir(os.path.join(out, "b")), "outside the checkout: left")
        self.assertTrue(os.path.islink(os.path.join(main, "a")))
        self.assertFalse(os.path.exists(os.path.join(main, "m")), "the file and the folders it left empty go")


# T-9594 review: a class in a test module the merge itself changed is its own, red on the parent too
OWN_SUITE = "[ -f base_red.txt ] && { echo 'FAIL: t (test_m.A.t)'; exit 1; }; exit 0"


class RequeuedHeadCover(PmCase):
    """T-9594: a requeued merge (after_reverts) is judged on HEAD, whose tree holds every revert. A class HEAD fails that
    the oldest pending merge's first parent fails too is trunk's, so one HEAD pass covers every pending record with no
    per-merge verify (609 of 686 pending went one full suite each, oldest first, when this fell back to pm_verify). A class
    red at HEAD only is still narrowed: the plain records by their first red, the requeued ones left to their own verify."""
    SUITE = ("[ -f base_red.txt ] && { echo 'FAIL: t (m.A.t)'; exit 1; }; "
             "[ -f bad.txt ] && { echo 'FAIL: t (m.B.t)'; exit 1; }; exit 0")

    def setUp(self):
        super().setUp()
        # the full suite and the narrowed rerun (the RERUN) each note themselves in the mark file: a per-record narrowed run shows
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; {self.SUITE}",
                 FM_POSTMERGE_RERUN=f"echo rerun >> {self.mark}; {self.SUITE}")

    def merge(self, name, tid):
        self.lane(name)  # the lane's branch first: a merge recorded pending like the land does
        return super().merge(name, tid)

    def requeued(self, name, after):
        sha = self.merge(name, self.tid)
        slanes.pm_set(self.p, sha, after_reverts=[after])
        return sha

    def verify(self, result=False):
        """pm_verify is stood in for: each call is noted, and it returns `result` (False ends the pass there)."""
        calls = []
        patch = unittest.mock.patch.object(slanes, "pm_verify",
                                           side_effect=lambda p, main, sha: calls.append(sha) or result)
        patch.start()
        self.addCleanup(patch.stop)
        return calls

    def test_requeued_and_plain_pending_red_only_before_the_oldest_are_one_pass_with_no_verify(self):
        self.tid = self.task()
        base = self.merge("base_red.txt", self.tid)  # trunk red in m.A before any pending merge, and it stays there
        slanes.pm_set(self.p, base, state="green")
        rev = self.merge("rev.txt", self.tid)  # what the requeued merge's revert takes back: no red of its own
        slanes.pm_set(self.p, rev, state="green")
        r1 = self.requeued("other.txt", rev)
        p1 = self.merge("plain.txt", self.tid)
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(calls, [], "no merge's own verify ran")
        # HEAD's own full run, its red classes alone at HEAD, then one narrowed run on each pending record's first parent (two
        # records): none is a per-merge full suite
        self.assertEqual(self.ran(), ["full", "rerun", "rerun", "rerun"], "one full suite, narrowed runs only")
        self.assertEqual((self.rec(r1)["state"], self.rec(p1)["state"]), ("green", "green"))
        self.assertTrue(self.rec(r1).get("covered_by"), "covered by HEAD")

    def test_requeued_flake_at_head_covers_every_pending_record_with_no_verify(self):
        self.tid = self.task()
        self.env(FM_POSTMERGE_RERUN="exit 0")  # HEAD's red classes are green alone: a flake, for requeued records too
        base = self.merge("base_red.txt", self.tid)
        slanes.pm_set(self.p, base, state="green")
        r1 = self.requeued("other.txt", base)
        p1 = self.merge("plain.txt", self.tid)  # two pending: the HEAD probe runs for a backlog only
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(calls, [])
        self.assertEqual((self.rec(r1)["state"], self.rec(p1)["state"]), ("green", "green"))

    def test_a_class_red_at_head_only_narrows_the_plain_records_and_leaves_the_requeued_to_their_own_verify(self):
        self.tid = self.task()
        p1 = self.merge("plain1.txt", self.tid)  # green on its own tree
        p2 = self.merge("bad.txt", self.tid)  # the first merge that fails m.B
        r1 = self.requeued("other.txt", p2)
        calls = self.verify(result=False)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(p1)["state"], "green", "the plain record before the first red one is covered by its narrowing")
        self.assertEqual(calls, [p2], "the first red plain record is judged by its own verify, not the requeued one")
        self.assertEqual(self.rec(r1)["state"], "pending", "a requeued record is never covered by a narrowing")


    def test_a_class_in_a_test_module_the_merge_changed_is_its_own_not_the_parents_inheritance(self):
        self.tid = self.task()
        self.env(FM_POSTMERGE_CMD=OWN_SUITE, FM_POSTMERGE_RERUN=OWN_SUITE)
        base = self.merge("base_red.txt", self.tid)  # test_m.A red from here on, the parent of the merge below
        slanes.pm_set(self.p, base, state="green")
        m1 = self.merge("test_m.py", self.tid)  # the merge changes test_m: its red is the merge's own
        self.requeued("other.txt", m1)  # a requeued record makes the HEAD pass the one that judges it
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(calls, [m1], "the merge changing test_m is judged on its own verify, not excused as trunk's")

    def test_a_first_parent_judged_once_is_not_run_again_for_the_same_classes(self):
        self.tid = self.task()
        base = self.merge("base_red.txt", self.tid)
        slanes.pm_set(self.p, base, state="green")
        rev = self.merge("rev.txt", self.tid)  # what the revert takes back: no red of its own
        slanes.pm_set(self.p, rev, state="green")
        r1 = self.requeued("other.txt", rev)
        again =slanes.pm_rerun_cmd(self.repo, ["m.A"])
        for memo in ({}, None):
            open(self.mark, "w").close()
            for _ in range(2):
                got = slanes._pm_excused(self.p, self.repo, self.rec(r1), r1, ["m.A"], again, memo)
                self.assertEqual(got, {"m.A"})
            self.assertEqual(self.ran().count("rerun"), 1 if memo is not None else 2,
                             "a memo keeps a repeated probe from running the same parent again")

    def edit(self, name, path, delete=False, text="x\n"):
        """A merge of a lane that writes path (or deletes it) on a branch off the trunk: a fix or a re-break of trunk's red.
        A rewrite must change the file's content, or the commit is empty and the merge adds nothing."""
        self.git("checkout", "-qb", f"b-{name}")
        if delete:
            self.git("rm", "-q", path)
        else:
            with open(os.path.join(self.repo, path), "w") as f:
                f.write(text)
            self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", self.trunk)
        return super().merge(name, self.tid)

    def test_a_class_the_oldest_merges_parent_fails_is_not_excused_for_a_later_merge_that_breaks_it_again(self):
        self.tid = self.task()
        base = self.merge("base_red.txt", self.tid)  # m.A red from here on
        slanes.pm_set(self.p, base, state="green")
        p0 = self.edit("fix", "base_red.txt", delete=True)  # fixes m.A: the oldest pending merge's first parent fails it
        p1 = self.edit("again", "base_red.txt")  # breaks m.A again: its own red, not trunk's
        r1 = self.requeued("other.txt", p1)
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertIn(p1, calls, "the merge that breaks m.A again is judged on its own verify, not covered by HEAD")
        self.assertNotEqual(self.rec(r1)["state"], "green", "the requeued record is not covered by a red excused for the others")

    def test_a_requeued_records_first_parent_is_judged_with_its_reverts_applied_so_its_red_is_its_own(self):
        self.tid = self.task()
        x = self.merge("base_red.txt", self.tid)  # X breaks m.A; trunk reverted it, so s is requeued after X
        slanes.pm_set(self.p, x, state="green")
        s = self.edit("again", "base_red.txt", text="y\n")  # s breaks m.A on its own: its parent holds X's red only until X's revert
        slanes.pm_set(self.p, s, after_reverts=[x])
        self.merge("plain.txt", self.tid)  # a second pending merge: the HEAD probe runs for a backlog only
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertIn(s, calls, "s's red is its own: X reverted, its parent is green for m.A, so no class is excused")
        self.assertNotEqual(self.rec(s)["state"], "green")

    def test_a_requeued_record_changing_a_test_module_keeps_that_class_its_own_when_the_oldest_merge_does_not(self):
        self.tid = self.task()
        self.env(FM_POSTMERGE_CMD=OWN_SUITE, FM_POSTMERGE_RERUN=OWN_SUITE)
        base = self.merge("base_red.txt", self.tid)  # test_m.A red from here on
        slanes.pm_set(self.p, base, state="green")
        p0 = self.merge("other0.txt", self.tid)  # the oldest pending merge changes no test module
        r1 = self.requeued("test_m.py", p0)  # the requeued merge changes test_m: its red is its own
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertNotEqual(self.rec(r1)["state"], "green", "test_m.A is the requeued merge's own red, not trunk's")
        self.assertFalse(self.rec(r1).get("covered_by"), "no cover of the requeued merge by a HEAD red it owns")


LONG_AGO = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3 * 86400))  # a merge three days behind trunk


class StaleSupersede(PmCase):
    """T-10750: a pending record whose merge is more than a day old and sits under a later green whole-suite pass on trunk
    settles with no run (2026-12-04: 804 pending, 771 older than a day; 42 min of suite on a 2026-11-22 merge). Newest
    first, one ancestry test each, against one anchor; a record with no whole-suite anchor after it keeps its own verify."""

    def setUp(self):
        super().setUp()
        # a red suite: a HEAD probe covers nothing, so a settled record is the supersede's own work (and a run shows in ran())
        red = "echo 'FAIL: t (m.A.t)'; exit 1"
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; {red}", FM_POSTMERGE_RERUN=f"echo rerun >> {self.mark}; {red}")
        self.tid = self.task()
        self.calls = []
        patch = unittest.mock.patch.object(slanes, "pm_verify",
                                           side_effect=lambda p, main, sha: self.calls.append(sha) or False)
        patch.start()
        self.addCleanup(patch.stop)

    def merge(self, name, tid=None, old=True, **kv):
        self.lane(name)
        sha = super().merge(name, tid or self.tid)
        slanes.pm_set(self.p, sha, **({"at": LONG_AGO} if old else {}), **kv)
        return sha

    def log(self):
        return self.fm("task", "show", self.tid, "--full").stdout

    def test_stale_records_under_a_later_green_record_settle_covered_by_it_with_no_run_and_no_verify(self):
        s1, s2 = self.merge("s1.txt"), self.merge("s2.txt")
        g = self.merge("g.txt", state="green")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls, [], "no pm_verify")
        self.assertEqual(self.ran(), [], "no suite run")
        for s in (s1, s2):
            self.assertEqual((self.rec(s)["state"], self.rec(s).get("covered_by")), ("green", g))
            self.assertFalse(self.rec(s).get("partial") or self.rec(s).get("narrowed"))
        self.assertRegex(self.log(), rf"superseded.*{g[:9]}")

    def test_stale_record_with_no_whole_suite_anchor_after_it_is_left_to_its_own_verify(self):
        s1 = self.merge("s1.txt")
        self.merge("p.txt", state="green", partial=True)  # a partial cover is no whole-suite pass
        self.merge("n.txt", state="green", narrowed=True)  # nor is a narrowed one
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls[:1], [s1], "its own verify, oldest first")
        self.assertEqual(self.rec(s1)["state"], "pending")

    def test_stale_record_with_no_record_after_it_goes_to_its_own_verify(self):
        s1 = self.merge("s1.txt")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls, [s1])

    def test_a_record_under_a_day_old_is_never_superseded(self):
        f1 = self.merge("f1.txt", old=False)
        self.merge("g.txt", old=False, state="green")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls, [f1])
        self.assertEqual(self.rec(f1)["state"], "pending")

    def test_a_stale_record_is_covered_and_a_fresh_one_after_the_anchor_is_not(self):
        s1 = self.merge("s1.txt")
        g = self.merge("g.txt", state="green")
        f1 = self.merge("f1.txt", old=False)  # after the anchor: no ancestor of it
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["covered_by"], g)
        self.assertEqual(self.calls, [f1])

    def test_they_settle_newest_first_one_ancestry_test_each_against_one_anchor(self):
        s1, s2, s3 = self.merge("s1.txt"), self.merge("s2.txt"), self.merge("s3.txt")
        g = self.merge("g.txt", state="green")
        seen = []
        real = slanes._pm_anc
        with unittest.mock.patch.object(slanes, "_pm_anc", side_effect=lambda m, a, b: seen.append((a, b)) or real(m, a, b)):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual([a for a, b in seen if b == g], [s3, s2, s1], "newest first, once each, all against g")

    def test_a_whole_suite_pass_row_is_an_anchor_but_a_cached_one_is_not(self):
        s1 = self.merge("s1.txt")
        f1 = self.merge("f1.txt", old=False)  # the pass ran on this tree, which holds s1
        head = self.git("rev-parse", "HEAD")
        slanes.pm_full_pass(self.p, self.repo, head, "cmd", cached=True)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls[:1], [s1], "a cached sweep is not the whole suite")
        self.calls.clear()
        slanes.pm_full_pass(self.p, self.repo, head, "cmd")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["state"], "green")
        self.assertEqual(self.rec(s1)["covered_by"], head)
        self.assertEqual(self.calls, [f1])

    def test_a_reverted_anchor_is_no_anchor(self):
        s1 = self.merge("s1.txt")
        g = self.merge("g.txt", state="green")
        self.git("revert", "--no-edit", "-m", "1", g)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["state"], "pending")
        self.assertEqual(self.calls[:1], [s1])

    def test_a_git_that_cannot_say_leaves_the_record_pending(self):
        s1 = self.merge("s1.txt")
        self.merge("g.txt", state="green")
        with unittest.mock.patch.object(slanes, "_pm_anc", return_value=None):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["state"], "pending")
