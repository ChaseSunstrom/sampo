"""T-5535: a land's close settles the mechanical blockers of a merged, audited lane itself: a file edited outside scope gets
a scope reason naming the reviewed lane tip, each open follow-up is captured to the inbox, and a step with no verify
command of its own takes the first criterion's run as its evidence. Each settlement is one Log line; the land's summary
counts the settled closes. A lane with no fresh audit still goes to a hand close, with nothing settled."""
# map-links: plugin/lib/sampo/train.py
import json
import os
import subprocess
import time
import unittest

from helpers import ForemanTestCase
from test_lane_land import LandCase

from sampo import cli
from sampo import core as c
from sampo import lanes
from sampo import triggers

CALC_TEST = ("import unittest\n\n\nclass Calc(unittest.TestCase):\n    def test_add(self):\n"
             "        self.assertEqual(1 + 1, 2)\n")
CALC_RUN = "python3 plugin/tests/run.py test_calc"


class Settle(LandCase):
    def sha(self, n):
        """The short tip of lane n: what the close names as the reviewed tip."""
        return self.git("rev-parse", "--short", "HEAD", cwd=self.lane_path(n)).strip()

    def lane_path(self, n):
        return os.path.join(self.tmp, f"lane{n}")

    def follow(self, tid, text="FIX: 1.txt never flushes its last line", key="a1b2c3d4"):
        """An open follow-up on a lane's task, as the fold writes one (triggers._place): a lane's task never takes an
        appended capture itself, so the item goes on its brief directly."""
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        body = b.section(triggers.FOLLOW).strip("\n")
        b.set_section(triggers.FOLLOW, (body + "\n" if body else "") + f"- [ ] {text} (f-{key} discovered)\n")
        c.save_brief(p, b)

    def audited_m(self, tid):
        """An M lane's audits: the lenses its finish asks for (intent and adversary) besides the self pass."""
        self.audited(tid)
        self.fm("task", "audit", tid, "intent", "read the brief against the diff", "no findings")
        self.fm("task", "audit", tid, "adversary", "read the diff as an attacker", "no findings")

    def open_follows(self, tid):
        return triggers.follow_gaps(c.find_project(self.repo), self.brief(tid))

    def tasks(self):
        return c.load_briefs(c.find_project(self.repo))


class SettleScope(Settle):
    def test_an_out_of_scope_file_is_settled_with_a_reason_naming_the_lane_tip(self):
        tid = self.lane(1, "1.txt", when="2026-01-01T00:00:00")
        self.fm("task", "set", tid, "scope=other/**")  # 1.txt is outside it
        self.audited(tid)
        self.returned(tid)
        tip = self.sha(1)  # read before the land: its close removes the lane's folder
        r = self.land()
        self.assertEqual(self.brief(tid).status, "done", r.stdout + r.stderr)
        self.assertIn(f"scope: widened by the lane diff reviewed and merged at tip {tip} (land)",
                      self.brief(tid).section("Log"), r.stdout + r.stderr)
        self.assertIn("1 closed (1 settled)", r.stdout + r.stderr)


class SettleFollowUp(Settle):
    def test_an_open_follow_up_is_captured_to_the_inbox_and_named_in_the_log(self):
        tid = self.lane(1, "1.txt", when="2026-01-01T00:00:00")
        self.fm("task", "set", tid, "scope=1.txt")  # in scope: only the follow-up is open
        self.follow(tid)
        self.assertEqual(len(self.open_follows(tid)), 1, "one open follow-up on the lane's task")
        self.audited(tid)
        self.returned(tid)
        before = len(self.tasks())
        r = self.land()
        self.assertEqual(self.brief(tid).status, "done", r.stdout + r.stderr)
        self.assertEqual(self.open_follows(tid), [], r.stdout + r.stderr)
        self.assertRegex(self.brief(tid).section("Follow-ups captured"), r"\[captured T-\d+\]")
        self.assertEqual(len(self.tasks()), before + 1, "one task per captured follow-up")
        self.assertRegex(self.brief(tid).section("Log"), r"follow-ups settled \(land\): f-[0-9a-f]{8} captured T-\d+")
        self.assertIn("1 closed (1 settled)", r.stdout + r.stderr)


    def test_a_follow_up_folded_into_the_lane_is_filed_as_a_task_by_its_land(self):
        # T-6065: a capture folded into an unlanded lane that no round settled is never lost: the land files it
        tid = self.lane(1, "1.txt", when="2026-01-01T00:00:00")
        self.fm("task", "set", tid, "scope=1.txt")
        r = self.fm("capture", "FIX: 1.txt never flushes its last line when the buffer is empty", "--parent", tid,
                    "--source", "followup")
        self.assertIn("folded into", r.stdout)
        self.assertEqual(len(self.open_follows(tid)), 1)
        self.audited(tid)
        self.returned(tid)
        before = len(self.tasks())
        r = self.land()
        self.assertEqual(self.brief(tid).status, "done", r.stdout + r.stderr)
        self.assertEqual(self.open_follows(tid), [], r.stdout + r.stderr)
        self.assertEqual(len(self.tasks()), before + 1, "the folded item became a task of its own")
        filed = max(self.tasks(), key=lambda b: c.id_num(b.id))
        self.assertEqual(filed.meta.get("source"), "followup")


class SettleSteps(Settle):
    def test_a_step_with_no_verify_of_its_own_takes_the_first_criterion_as_its_run(self):
        tid = self.lane(1, "1.txt", ac="true", tier="M", when="2026-01-01T00:00:00")  # M: a step has no run of its own
        self.fm("task", "step", tid, "add", "check the output")  # step 1 has the lane's clean run; step 2 has none
        self.audited_m(tid)
        self.returned(tid)
        r = self.land()
        self.assertEqual(self.brief(tid).status, "done", r.stdout + r.stderr)
        self.assertRegex(self.brief(tid).section("Log"), r"steps settled \(land\): step 2 took criterion 1's run \(true\)")
        self.assertIn("1 closed (1 settled)", r.stdout + r.stderr)


class SettleNoAudit(Settle):
    def test_no_audit_a_lane_with_all_three_gaps_goes_to_a_hand_close_and_settles_nothing(self):
        tid = self.lane(1, "1.txt", ac="true", tier="M", when="2026-01-01T00:00:00")
        self.fm("task", "set", tid, "scope=other/**")
        self.follow(tid)
        self.returned(tid)  # no audit at all
        before = len(self.tasks())
        r = self.land()
        b = self.brief(tid)
        self.assertNotEqual(b.status, "done", r.stdout + r.stderr)
        self.assertIn("left for a hand close", r.stdout + r.stderr)
        self.assertNotIn("settled", b.section("Log"))
        self.assertNotIn("scope: widened", b.section("Log"))
        self.assertEqual(len(self.tasks()), before, "no follow-up captured")
        self.assertTrue(self.open_follows(tid), "its follow-up is still open")
        self.assertIn("0 closed, 1 left for a hand close", r.stdout + r.stderr)
        self.assertNotIn("settled", r.stdout + r.stderr)


class CloseCpuOnRefusal(ForemanTestCase):
    """T-7017: a close that reruns its checks and is then refused (a failing run, a tree that moved) still writes the
    close_cpu event: the CPU its reruns used is what the sweep's CPU per hour sums, refused closes included."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("calc.py", "X = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def test_a_close_refused_after_its_reruns_still_logs_its_cpu(self):
        tid = self.fm_json("task", "new", "Change calc", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        self.write("calc.py", "X = 2\n")
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "false", check=False,
                    env={"FOREMAN_SENTINEL": "off"})
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)  # the failing rerun refuses the close
        events = c.ledger_events(c.find_project(self.repo), ("close_cpu",))
        self.assertTrue(events, "a refused close wrote no close_cpu event: " + r.stdout + r.stderr)
        self.assertEqual(events[-1]["task"], tid)
        self.assertGreaterEqual(events[-1]["data"]["reruns"], 1)

    def test_an_unwritable_ledger_does_not_replace_a_refused_close_result(self):
        tid = self.fm_json("task", "new", "Change calc", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        self.write("calc.py", "X = 2\n")
        ledger = os.path.join(c.find_project(self.repo).dir, "ledger.jsonl")
        self.assertTrue(os.path.isfile(ledger), "the test needs a ledger to make read-only")
        os.chmod(ledger, 0o444)  # reads still work, appends are refused (EACCES for a non-root user)
        try:
            r = self.fm("task", "finish", tid, "--audit", "self", "--run", "false", check=False,
                        env={"FOREMAN_SENTINEL": "off"})
        finally:
            os.chmod(ledger, 0o644)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr, "the close's finally raised over its own result: " + r.stderr)

    def test_a_dry_close_writes_no_cpu_line(self):  # T-7017: a dry close reruns nothing and logs nothing
        tid = self.fm_json("task", "new", "Change calc", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        self.write("calc.py", "X = 2\n")
        self.fm("task", "finish", tid, "--dry", check=False, env={"FOREMAN_SENTINEL": "off"})
        events = c.ledger_events(c.find_project(self.repo), ("close_cpu",))
        self.assertFalse([e for e in events if e.get("task") == tid], "a dry close wrote a close_cpu line")


class CloseCpuOnReuse(ForemanTestCase):
    """T-7017: a close that reuses every record it needs and reruns nothing still writes its
    close_cpu event, with reruns 0 and the reused runs counted (the old gate was `if args.timings:`, which skipped it)."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("calc.py", "X = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def test_a_close_that_reuses_every_run_still_logs_its_cpu(self):
        tid = self.fm_json("task", "new", "Change calc", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        self.write("calc.py", "X = 2\n")
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true", env={"FOREMAN_SENTINEL": "off"})
        r = self.fm("task", "finish", tid, "--audit", "self", check=False, env={"FOREMAN_SENTINEL": "off"})
        events = [e for e in c.ledger_events(c.find_project(self.repo), ("close_cpu",)) if e.get("task") == tid]
        self.assertTrue(events, "a reuse-only close wrote no close_cpu event: " + r.stdout + r.stderr)
        self.assertEqual(events[-1]["data"]["reruns"], 0, "a reuse-only close reran a check")
        self.assertGreaterEqual(events[-1]["data"]["reused"], 1)


class PmRevertedUnknown(ForemanTestCase):
    """T-7017: a git that cannot say whether a merge was reverted (not a repo, a bad sha, a timeout) returns None, not
    True: the merge gates keep their old reading (unknown is not reverted), and the close treats None as reverted."""

    def test_a_merge_git_cannot_read_is_unknown_not_reverted(self):
        from sampo import lanes
        self.assertIsNone(lanes._pm_reverted(self.tmp, "0" * 40), "git failed: unknown (None), which the gates read as not reverted")


class PmMergeRecWindow(ForemanTestCase):
    """T-7017: _pm_merge_rec reads at most PM_LOOK in-window green records (each one a git ancestry read) and
    returns the first whose commit contains the task's merge; past that window it returns None."""

    def test_the_walk_stops_after_pm_look_ancestry_reads(self):
        import types
        from unittest import mock
        recs = {"m0": {"sha": "m0", "task": "T-1", "state": "merged", "at": "2026-11-01T00:00:00Z"}}
        for i in range(8):  # s7 is the newest green record, s0 the oldest
            recs[f"s{i}"] = {"sha": f"s{i}", "task": "other", "state": "green", "at": f"2026-11-{10 + i:02d}T00:00:00Z"}
        p = types.SimpleNamespace(root=self.tmp, dir=self.tmp)
        names = ("test_calc",)
        with mock.patch("sampo.lanes.pm_records", return_value=recs), \
                mock.patch("sampo.lanes._pm_reverted", return_value=False), \
                mock.patch("sampo.core.age_days", return_value=0.0), \
                mock.patch("sampo.lanes._pm_anc", side_effect=lambda root, m, top: top == "s2") as anc:
            # s2 is the sixth newest: past the window (s7..s3), so the merge it contains is never reached
            self.assertIsNone(cli._pm_merge_rec(p, "T-1", names))
            self.assertEqual(anc.call_count, cli.PM_LOOK, "one ancestry read per window record, no more")
            anc.side_effect = lambda root, m, top: top == "s3"  # the fifth newest: inside the window
            self.assertEqual(cli._pm_merge_rec(p, "T-1", names)["sha"], "s3")


class SettleSuiteEvidence(ForemanTestCase):
    """T-5732: a close takes a covered verify command's evidence from a green post-merge record whose commit contains
    the task's own merge, after trunk has moved on (the same-tree record of T-5368 no longer matches), and reruns only
    what no such record covers: a -k run, a narrowed or pending record, a merge a revert undid."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("plugin/tests/test_calc.py", CALC_TEST)
        self.write("calc.py", "X = 1\n")
        self.base = self.commit("base")

    def write(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def commit(self, msg):
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", msg], check=True)
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def change(self, text, msg="a commit"):
        self.write("calc.py", text)
        return self.commit(msg)

    def seed(self, sha, task, state="green", **kv):
        """A post-merge record as pm_record and pm_set write it (lanes.pm_records reads these files)."""
        p = c.find_project(self.repo)
        os.makedirs(lanes._pm_dir(p), exist_ok=True)
        rec = {"sha": sha, "task": task, "state": state, "run_at": sha, "n": time.time_ns(), "at": c.now()}
        rec.update(kv)
        c.write_atomic(os.path.join(lanes._pm_dir(p), f"{sha}.json"), json.dumps(rec))

    def proof(self, tid, cmd=CALC_RUN):
        p = c.find_project(self.repo)
        rec = cli._pm_proof(p, cmd, lambda: c.code_tree(self.repo), tid=tid)
        return rec and rec["sha"]

    def test_suite_evidence_a_green_record_on_a_later_commit_covers_the_merge_after_trunk_moves(self):
        merge = self.change("X = 2\n", "the task's merge")
        self.seed(merge, "T-1", state="pending")
        later = self.change("X = 3\n", "a train landed another lane")
        self.seed(later, "T-2")
        self.change("X = 4\n", "trunk moved on: the tree no record ran on")
        self.assertEqual(self.proof("T-1"), later)

    def test_suite_evidence_the_task_own_green_record_covers_its_merge(self):
        merge = self.change("X = 2\n", "the task's merge")
        self.seed(merge, "T-1")
        self.change("X = 3\n", "trunk moved on")
        self.assertEqual(self.proof("T-1"), merge)

    def test_suite_evidence_a_record_whose_commit_lacks_the_merge_covers_nothing(self):
        merge = self.change("X = 2\n", "the task's merge")
        self.seed(merge, "T-1", state="pending")
        self.seed(self.base, "T-0")  # green, but before the merge
        self.change("X = 3\n", "trunk moved on")
        self.assertIsNone(self.proof("T-1"))
        self.assertIsNone(self.proof("T-9"), "a task with no merge record has no evidence to take")

    def test_suite_evidence_a_later_revert_of_the_merge_covers_nothing(self):
        merge = self.change("X = 2\n", "the task's merge")
        self.seed(merge, "T-1", state="pending")
        self.change("X = 1\n", f"Revert the merge\n\nThis reverts commit {merge}.")
        later = self.change("X = 1\n# later\n", "a later green suite")
        self.seed(later, "T-2")
        self.change("X = 5\n", "trunk moved on: the tree is no record's")
        self.assertIsNone(self.proof("T-1"))

    def test_suite_evidence_a_dash_k_or_env_command_is_uncovered_and_only_the_plain_one_is_covered(self):
        merge = self.change("X = 2\n", "the task's merge")
        self.seed(merge, "T-1", state="pending")
        later = self.change("X = 3\n", "a train landed another lane")
        self.seed(later, "T-2")
        self.change("X = 4\n", "trunk moved on")
        self.assertIsNone(self.proof("T-1", cmd=CALC_RUN + " -k add"), "a -k run is not the suite's run")
        self.assertIsNone(self.proof("T-1", cmd="FOO=1 " + CALC_RUN), "an env prefix is not the suite's run")
        self.assertEqual(self.proof("T-1"), later)

    def test_suite_evidence_only_a_green_unnarrowed_record_proves_it(self):
        merge = self.change("X = 2\n", "the task's merge")
        self.seed(merge, "T-1", state="pending")
        later = self.change("X = 3\n", "a later suite")
        self.seed(later, "T-2", state="pending")
        self.change("X = 4\n", "trunk moved on")
        self.assertIsNone(self.proof("T-1"), "a pending record says nothing")
        self.seed(later, "T-2", state="green", narrowed=True)  # a narrowed run covered classes alone
        self.assertIsNone(self.proof("T-1"), "a narrowed record says nothing about the rest")


if __name__ == "__main__":
    unittest.main()
