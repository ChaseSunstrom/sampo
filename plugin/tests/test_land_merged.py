"""T-4596: 55 lanes held tasks still active though their work was on the trunk (a hand train, `sampo lane merge A B`,
lands lanes and closed nothing; closing one by hand ran the whole gate again). One shared close (train.close_landed, the
close sampo lane land makes for each landed lane) now serves three callers: land's trains, the multi-id lane merge, and
`sampo lane land --merged`, which sweeps every lane whose tip is already on the trunk: it closes each clean lane's task
on the gate pass already on record for the trunk (one gate run when none is), and leaves a dirty lane, a task with no
close fields or audits, and a task whose own verify fails on the trunk active, the reason on the task and in the output."""
# map-links: plugin/lib/sampo/train.py
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from helpers import read_text
from test_lane_land import OLD, LandCase

from sampo import cli
from sampo import core as c
from sampo import lanes
from sampo import train


class MergedHelpers(LandCase):
    def lanes_ready(self, n, bare=(), per=None):
        """n lanes each with one commit, audited and reported: what a finished lane's close needs (`bare`: lane
        numbers whose builder never reported, so their briefs hold no close fields; `per`: lane number -> lane()
        keywords)."""
        ids = [self.lane(i, f"f{i}.txt", when=OLD, bare=i in bare, **((per or {}).get(i) or {}))  # T-9061: no close line
               for i in range(1, n + 1)]
        self.audited(*ids)
        for i, tid in enumerate(ids, 1):
            if i not in bare:
                self.returned(tid, f"Lane {i}")
        return ids

    def hand_merge(self, *ns):
        """The trunk takes these lanes by plain git: no gate ran, no pass is on record (the 55 stuck lanes)."""
        for n in ns:
            self.git("merge", "--no-ff", "-q", "-m", f"merge lane {n}", f"foreman/lane{n}")

    def sweep(self, *a, check=True):
        return self.land("--merged", *a, check=check)

    def done(self, tid):
        return self.brief(tid).status == "done"

    def folder(self, n):
        return os.path.isdir(os.path.join(self.tmp, f"lane{n}"))

    def pm_file(self, sha, state, tid, **kv):
        """A post-merge verify record the way lanes.pm_record writes it (state: pending, running (this pid), green …)."""
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(p.dir, "postmerge"), exist_ok=True)
        with open(os.path.join(p.dir, "postmerge", f"{sha}.json"), "w") as f:
            json.dump({"sha": sha, "task": tid, "state": state, "n": time.time_ns(), "at": c.now(), "pid": os.getpid(),
                       **kv}, f)
        return p

    def sweep_here(self):
        """The sweep in this process (its waiting is patched short): (the result, what it said on stderr)."""
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.in_project():
            got = train.land_merged(c.find_project(self.repo), self.repo)
        return got, err.getvalue()

class TrunkCheckReason(unittest.TestCase):
    def test_unnamed_method_failures_use_only_a_valid_explicit_class_count(self):
        cmd = "python3 plugin/tests/run.py"
        def reason(classes, methods=0, code=1):
            row = dict(cmd=cmd, exit=code, failing_n=methods, classes_failed=classes)
            return train._land_check_reason(json.dumps({"results": [row]}), "")

        self.assertEqual(reason(1), cmd + " (1 failed class)")
        self.assertEqual(reason(2), cmd + " (2 failed classes)")
        self.assertEqual(reason(2, 4), cmd + " (4 failing)")
        self.assertEqual(reason(2, code=124), cmd)
        for invalid in (0, -1, True, False, None, "2", 1.5, [], {}, 1025):
            self.assertEqual(reason(invalid), cmd)
        for invalid in (None, -1, True, False, "0", 0.0):
            self.assertEqual(reason(1, invalid), cmd)

    def test_only_failed_checks_reach_the_report_and_their_arguments_are_redacted(self):
        rows = [{"cmd": "fm doctor", "exit": 1}, {"cmd": "ignored", "exit": 0},
                {"cmd": "plugin test --password private-value", "exit": 1},
                {"cmd": "python3 plugin/tests/run.py", "exit": 1, "failing_n": 134}]
        reason = train._land_check_reason(json.dumps({"results": rows}), "startup noise")
        self.assertIn("fm doctor", reason)
        self.assertIn("plugin test", reason)
        self.assertIn("python3 plugin/tests/run.py (134 failing)", reason)
        self.assertNotIn("private-value", reason)
        self.assertNotIn("ignored", reason)
        self.assertNotIn("startup noise", reason)

    def test_unavailable_results_preserve_startup_errors_and_never_blame_progress(self):
        waiting = "run.py: waiting for memory, free memory is low (at most 600 s)\n"
        self.assertEqual(train._land_check_reason("", waiting + "sampo: refused: no checks configured"),
                         "no checks configured")
        self.assertEqual(train._land_check_reason("actual gate failed", waiting), "actual gate failed")
        for malformed in ('{"results":[{"cmd":"private-value"', '{"results":[null]}', ""):
            self.assertEqual(train._land_check_reason(malformed, waiting), "no reason given")


class MergedReport(unittest.TestCase):
    """A handoff without a successful close is still work on the trunk."""

    def report(self, closed):
        from types import SimpleNamespace
        from sampo import cli, handclose
        tid = "T-4200"
        sweep = dict(closed=[], left=[(tid, "no audit recorded")], lines=[], empty=[], dropped=[], gate="checked")
        args = SimpleNamespace(merged=True, batch=None, json=True, id=tid)
        with mock.patch.object(c, "lock", return_value=contextlib.nullcontext()), \
                mock.patch.object(c, "launch_paused", return_value=False), \
                mock.patch.object(train.problems, "bind"), \
                mock.patch.object(train, "land_merged", return_value=sweep) as land, \
                mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "1"}), \
                mock.patch.object(handclose, "enabled", return_value=True), \
                mock.patch.object(handclose, "_tried", return_value=0), \
                mock.patch.object(handclose, "_width", return_value=1), \
                mock.patch.object(handclose.os, "unlink"), \
                mock.patch.object(handclose, "_work", return_value="/unused"), \
                mock.patch.object(handclose, "_run_closer"), \
                mock.patch.object(handclose, "_read_result", return_value={"closed": closed, "why": "waiting"}), \
                mock.patch.object(cli, "out", side_effect=lambda args, data, text: (data, text)):
            result = train.cmd_land(SimpleNamespace(dir="/unused"), args, "/unused")
        self.assertEqual(land.call_args.kwargs["only"], {tid})
        return result

    def test_waiting_handoff_does_not_disappear_from_the_merged_report(self):
        got, text = self.report(False)
        self.assertEqual(got["left"], [])
        self.assertEqual(got["closed"], [])
        self.assertEqual(got["sweep_left"], ["T-4200"])
        self.assertIn("1 lane(s) already on the trunk: 0 closed, 1 left active", text)

    def test_synchronous_recovery_counts_once_and_keeps_the_original_sweep_result(self):
        got, text = self.report(True)
        self.assertEqual(got["closed"], ["T-4200"])
        self.assertEqual(got["sweep_left"], ["T-4200"])
        self.assertIn("1 lane(s) already on the trunk: 1 closed, 0 left active", text)


class LandingSource(unittest.TestCase):
    """A train and its private rehearsal can name the same lane without reviewing the same tip."""

    title = "Merge T-4200: repair"

    def git(self, *args, stdin=None):
        return subprocess.check_output(["git", "-C", self.repo, "-c", "user.name=Fixture",
                                        "-c", "user.email=fixture@example.invalid", *args],
                                       input=stdin, text=True).strip()

    def commit(self, message, content, *parents):
        blob = self.git("hash-object", "-w", "--stdin", stdin=content)
        tree = self.git("mktree", stdin=f"100644 blob {blob}\tfile\n")
        return self.git("commit-tree", tree, *(arg for p in parents for arg in ("-p", p)), "-m", message)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = tmp.name
        self.addCleanup(lanes._TRUNK_MERGES.pop, self.repo, None)
        self.git("init", "-q")
        self.base = self.commit("base", "base")
        self.early = self.commit("T-4200: initial attempt", "early", self.base)
        revision = self.commit("address feedback", "updated", self.early)
        self.reviewed = self.commit("finish review", "ready", revision)
        self.accepted = self.commit(self.title, "ready", self.base, self.reviewed)
        self.trunk = self.commit("Land train", "ready", self.base, self.accepted)
        self.private = self.commit(self.title, "early", self.base, self.early)

    def source(self, head):
        return train._landed_parents(self.repo, "T-4200", head)

    def test_parallel_closes_walk_one_cold_history_and_keep_other_revisions_independent(self):
        from concurrent.futures import ThreadPoolExecutor
        real = lanes._merge_range
        reading, release = threading.Event(), threading.Event()
        arrived = threading.Barrier(4)
        calls = []

        def walk(root, sha):
            if sha == self.trunk:
                calls.append(sha)
                reading.set()
                if not release.wait(10):
                    raise AssertionError("a different revision was blocked by the cold history walk")
            return real(root, sha)

        def request():
            arrived.wait(5)
            return lanes._trunk_merges(self.repo, self.trunk)

        with mock.patch.object(lanes, "_merge_range", walk), ThreadPoolExecutor(max_workers=5) as pool:
            jobs = [pool.submit(request) for _ in range(4)]
            try:
                self.assertTrue(reading.wait(5))
                other = pool.submit(lanes._trunk_merges, self.repo, self.private)
                self.assertEqual(other.result(timeout=5).sources["T-4200"], (self.private, True))
            finally:
                release.set()
            for job in jobs:
                self.assertEqual(job.result(timeout=5).sources["T-4200"], (self.accepted, True))
        self.assertEqual(calls, [self.trunk])

    def test_a_slow_walk_cannot_supply_a_different_tips_evidence_or_start_a_second_walk(self):
        lanes._trunk_merges(self.repo, self.private)
        waiting = mock.Mock()
        waiting.result.side_effect = TimeoutError
        with (mock.patch.dict(lanes._HISTORY_READS, {(self.repo, self.trunk): waiting}),
              mock.patch.object(lanes, "_merge_range", side_effect=AssertionError("second walk"))):
            with self.assertRaisesRegex(c.PolicyError, "still reading merge history"):
                lanes._trunk_merges(self.repo, self.trunk)
            self.assertEqual(lanes._trunk_merges(self.repo, self.private).sources["T-4200"], (self.private, True))
        waiting.result.assert_called_once_with(timeout=15)

    def test_a_failed_history_read_does_not_poison_the_next_close(self):
        with mock.patch.object(lanes, "_merge_range", side_effect=c.PolicyError("incomplete history")):
            with self.assertRaisesRegex(c.PolicyError, "incomplete history"):
                lanes._trunk_merges(self.repo, self.trunk)
        self.assertEqual(lanes._trunk_merges(self.repo, self.trunk).sources["T-4200"], (self.accepted, True))

    def test_history_only_join_keeps_the_real_train_parent_even_on_a_later_read(self):
        for lane in (self.early, self.reviewed):
            rehearsal = self.commit(self.title, "early", self.base, lane)
            joined = self.commit("Record history", "ready", self.trunk, rehearsal)
            later = self.commit("unrelated change", "later", joined)
            for head in (self.trunk, joined, later):
                self.assertEqual(self.source(head), (self.base, self.reviewed))
                self.assertEqual(lanes._trunk_merges(self.repo, head).sources["T-4200"], (self.accepted, True))

    def test_rehearsal_does_not_restore_a_revert_but_a_real_relanding_does(self):
        undo = self.commit(f"Back out\n\nThis reverts commit {self.accepted}.", "base", self.trunk)
        joined = self.commit("Record history", "base", undo, self.private)
        self.assertIn("T-4200", lanes._trunk_merges(self.repo, joined).undone)
        self.assertEqual(self.source(joined), ("", None))
        restored = self.commit(f"Restore\n\nThis reverts commit {undo}.", "ready", joined)
        self.assertEqual(self.source(restored), (self.base, self.reviewed))
        reland = self.commit(self.title, "ready", joined, self.reviewed)
        self.assertEqual(self.source(reland), (joined, self.reviewed))

    def test_rehearsal_cannot_replace_a_later_revision_squash_or_ambiguous_octopus(self):
        for subject in ("T-4200: revise", self.title):
            latest = self.commit(subject, "revised", self.trunk)
            joined = self.commit("Record history", "revised", latest, self.private)
            self.assertEqual(self.source(joined), ("", latest))
        left = self.commit("left", "x", self.base)
        right = self.commit("right", "y", self.base)
        octopus = self.commit(self.title, "both", self.trunk, left, right)
        joined = self.commit("Record history", "both", octopus, self.private)
        self.assertEqual(self.source(joined), ("", None))

    def test_an_incomplete_parent_graph_cannot_supply_review_evidence(self):
        log = subprocess.CompletedProcess((), 0, f"{self.trunk}\0{self.git('rev-parse', self.trunk + '^{tree}')}"
                                          f"\0{self.base} {self.accepted}\0Land train\0\0", "")
        with mock.patch.object(c, "_git", return_value=log):
            with self.assertRaisesRegex(c.PolicyError, "merge history"):
                lanes._merge_range(self.repo, self.trunk)

    def test_a_history_join_across_the_incremental_boundary_requires_the_full_read(self):
        joined = self.commit("Record history", "ready", self.trunk, self.private)
        self.assertIsNone(lanes._merge_range(self.repo, joined, self.trunk))
        self.assertEqual(self.source(joined), (self.base, self.reviewed))

    def test_a_new_lane_or_a_real_train_never_inherits_an_old_review(self):
        other = self.commit("separate edits", "other", self.base)
        independent = self.commit(self.title, "other", self.base, other)
        neutral = self.commit("Record history", "ready", self.trunk, independent)
        self.assertEqual(self.source(neutral), (self.base, other))
        changed = self.commit("Land a second train", "early", self.trunk, self.private)
        self.assertEqual(self.source(changed), (self.base, self.early))
        explicit = self.commit(self.title, "ready", self.trunk, self.early)
        self.assertEqual(self.source(explicit), (self.trunk, self.early))


class Merged(MergedHelpers):  # the close and sweep tests; the helpers above serve the new classes too (T-8709)
    def test_merged_waits_for_a_running_post_merge_verify_of_its_lanes_and_says_so(self):  # verify, T-5368
        ids = self.lanes_ready(2)
        self.hand_merge(1, 2)
        sha = self.git("rev-parse", "HEAD")
        p = self.pm_file(sha, "running", ids[0])  # the merge's verify is still running: its tests are the closes' tests
        flip = threading.Timer(0.8, lanes.pm_set, (p, sha), {"state": "green"})
        flip.start()
        self.addCleanup(flip.cancel)
        t0 = time.monotonic()
        with mock.patch.object(train, "PM_POLL_S", 0.1), mock.patch.object(train, "PM_WAIT_S", 60):
            got, err = self.sweep_here()
        self.assertGreaterEqual(time.monotonic() - t0, 0.7, "the closes waited for the verify to end")
        self.assertIn("post-merge verify", err)
        self.assertIn(ids[0], err, "it names the task whose verify it waits for")
        self.assertEqual(sorted(got["closed"]), sorted(ids), got)
        self.assertIn("waited", got["gate"], "the result says it waited")

    def test_merged_waits_for_the_verify_with_no_land_lock_held(self):  # verify, T-5368 review
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        seen = []

        def probe(pp, want, who):  # a second sweep (or a hand land) must be able to take the lock while this one waits
            try:
                with c.lock(os.path.join(p.dir, "land"), timeout=0.5):
                    seen.append("free")
            except c.LockTimeout:
                seen.append("held")
            return ""
        with mock.patch.object(train, "_wait_pm", probe), self.in_project():
            got = train.land_merged(p, self.repo)
        self.assertEqual(seen, ["free"], "the land lock is not held through up to 30 minutes of waiting")
        self.assertEqual(got["closed"], ids, got)

    def test_merged_says_another_land_runs_before_it_waits_for_a_verify(self):  # verify, T-5368 re-review
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        self.pm_file(self.git("rev-parse", "HEAD"), "running", ids[0])  # a verify it would wait up to 30 minutes for
        p = c.find_project(self.repo)
        waited = []
        with c.lock(os.path.join(p.dir, "land"), timeout=1), self.in_project(), \
                mock.patch.object(train, "_wait_pm", lambda *a: waited.append(a) or ""):
            with self.assertRaises(c.PolicyError) as ctx:
                train.land_merged(p, self.repo)
        self.assertIn("the land lock (land/.lock) is held", str(ctx.exception))
        self.assertEqual(waited, [], "refused before any waiting")

    def test_a_second_closes_only_land_exits_at_once_while_one_runs(self):  # T-14251: 3 ran at once, each waiting
        self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        swept = []
        import contextlib
        import io
        with c.lock(os.path.join(p.dir, train.MERGED_LOCK), timeout=1), self.in_project(), \
                mock.patch.object(train, "land_merged", lambda *a, **kw: swept.append(a) or {}), \
                contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertTrue(train.merged_landing(p))
            from sampo import cli
            self.assertEqual(cli.main(["lane", "land", "--merged"]), 0)
        self.assertEqual(swept, [], "the second land never sweeps")
        self.assertIn("another closes-only land is running", said.getvalue())
        self.assertFalse(train.merged_landing(p))

    def test_merged_does_not_wait_for_a_verify_of_another_task_a_dead_one_or_a_finished_one(self):  # verify, T-5368
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        sha = self.git("rev-parse", "HEAD")
        p = c.find_project(self.repo)
        for what in (("running", "T-9999", {}), ("running", ids[0], {"pid": 4194305}), ("green", ids[0], {}),
                     ("red", ids[0], {}), ("pending", ids[0], {"at": "2020-01-01T00:00:00Z"})):
            with self.subTest(what):
                self.pm_file(sha, what[0], what[1], **what[2])
                self.assertEqual(train._pm_unsettled(p, ids), [], "nothing of its lanes' to wait for")
        self.pm_file(sha, "pending", ids[0])  # just landed: its runner is about to take it
        self.assertEqual([t for t, _, _ in train._pm_unsettled(p, ids)], ids)
        self.pm_file(sha, "running", ids[0])
        self.assertEqual([t for t, _, _ in train._pm_unsettled(p, ids)], ids)

    def test_merged_waits_for_a_verify_only_up_to_a_deadline_then_closes_and_says_it_was_still_running(self):  # verify
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        self.pm_file(self.git("rev-parse", "HEAD"), "running", ids[0])  # never ends
        t0 = time.monotonic()
        with mock.patch.object(train, "PM_POLL_S", 0.05), mock.patch.object(train, "PM_WAIT_S", 0.4):
            got, err = self.sweep_here()
        self.assertLess(time.monotonic() - t0, 30, "bounded by its deadline")
        self.assertIn("still running", err)
        self.assertEqual(got["closed"], ids, "the close goes on without it")

    def test_sweep_releases_the_land_lock_before_pre_run_and_finish_and_rechecks_edits(self):
        good, edited = self.lanes_ready(2)
        self.hand_merge(1, 2)
        p = c.find_project(self.repo)
        locks = []
        close = train._close

        def pre(*args, **kw):
            locks.append(("prerun", bool(train._LAND)))
            with open(os.path.join(self.tmp, "lane2", "unfinished"), "w") as f:
                f.write("new work")

        def finish(project, main, tid, *args, **kw):
            locks.append((tid, bool(train._LAND)))
            return close(project, main, tid, *args, **kw)

        with self.in_project(), mock.patch.object(train, "_land_prerun", pre), mock.patch.object(train, "_close", finish):
            got = train.land_merged(p, self.repo)
        self.assertEqual(locks, [("prerun", False), (good, False)])
        self.assertEqual(got["closed"], [good])
        self.assertIn("uncommitted", dict(got["left"])[edited])
        self.assertFalse(self.done(edited))
        self.assertTrue(self.folder(2))

    def test_live_verifier_owes_this_tip_so_the_sweep_uses_individual_checks_without_a_second_suite(self):
        good, red = self.lanes_ready(2, per={2: {"ac": "false"}})
        self.hand_merge(1, 2)
        sha = self.git("rev-parse", "HEAD")
        p = self.pm_file(sha, "pending", red, run_at=sha, fast_merge=True)
        with self.in_project(), mock.patch.object(train, "_wait_pm", return_value=""), \
                mock.patch.object(train, "live_mode", return_value=True), \
                mock.patch.object(lanes, "_pm_runner_live", return_value=True), \
                mock.patch.object(lanes, "pm_ensure"):
            got = train.land_merged(p, self.repo)
        self.assertEqual(self.gate_runs(), 0, got)
        self.assertIn("still due", got["gate"])
        self.assertEqual(got["closed"], [good], got)
        self.assertFalse(self.done(red))
        self.assertTrue(self.folder(2))
        self.assertEqual(lanes._pm_rec(p, sha)["state"], "pending")

    def test_sweep_finds_a_strict_running_batch_by_its_target_after_a_previous_hold(self):
        good, red = self.lanes_ready(2, per={2: {"ac": "false"}})
        self.hand_merge(1)
        old = self.git("rev-parse", "HEAD")
        self.hand_merge(2)
        head = self.git("rev-parse", "HEAD")
        p = self.pm_file(old, "pending", good, probe_hold={"key": "previous"})
        with self.in_project(), mock.patch.object(train, "live_mode", return_value=True), \
                mock.patch.object(lanes, "_pm_strict_landing", return_value=True), \
                mock.patch.object(train, "_wait_pm", return_value=""), mock.patch.object(lanes, "pm_ensure"):
            self.assertTrue(lanes._pm_runner_claim(p))
            self.addCleanup(lanes._pm_runner_release, p)
            claim = lanes._pm_claim(p, old, self.repo, run_at=head)
            self.assertTrue(claim)
            got = train.land_merged(p, self.repo)
            self.assertEqual(self.gate_runs(), 0, got)
            self.assertIn("still due", got["gate"])
            self.assertEqual(got["closed"], [good], got)
            self.assertFalse(self.done(red))
            self.assertTrue(self.folder(2))
            self.assertEqual(lanes._pm_rec(p, old), claim)
            self.assertFalse(lanes.pm_full_passes(p))

    def test_sweep_needs_the_current_strict_owners_running_claim_for_the_exact_head(self):
        self.lanes_ready(1)
        self.hand_merge(1)
        old = self.git("rev-parse", "HEAD")
        self.git("commit", "--allow-empty", "-qm", "newer")
        head = self.git("rev-parse", "HEAD")
        p = self.pm_file(old, "pending", "T-9")
        with self.in_project(), mock.patch.object(train, "live_mode", return_value=True), \
                mock.patch.object(lanes, "_pm_strict_landing", return_value=True) as strict:
            self.assertTrue(lanes._pm_runner_claim(p))
            self.addCleanup(lanes._pm_runner_release, p)
            claim = lanes._pm_claim(p, old, self.repo, run_at=head)
            self.assertTrue(train._sweep_verify_due(p, self.repo))
            strict.return_value = False
            self.assertFalse(train._sweep_verify_due(p, self.repo))
            strict.return_value = True
            fields = {k: claim[k] for k in ("pid", "ticks", "attempt", "run_at")}
            for change in ({"run_at": old}, {"attempt": ""}, {"pid": 4194305}, {"ticks": claim["ticks"] + 1},
                           {"ticks": 0}):
                with self.subTest(change=change):
                    self.pm_file(old, "running", "T-9", **{**fields, **change})
                    self.assertFalse(train._sweep_verify_due(p, self.repo))
            self.pm_file(old, "pending", "T-9", **fields)
            self.assertFalse(train._sweep_verify_due(p, self.repo))
            self.pm_file(old, "running", "T-9", **fields)
            lanes._pm_runner_release(p)
            self.assertFalse(train._sweep_verify_due(p, self.repo))

    def test_a_claim_without_a_current_record_or_a_live_runner_still_needs_the_shared_check(self):
        self.lanes_ready(1)
        self.hand_merge(1)
        sha = self.git("rev-parse", "HEAD")
        p = self.pm_file(sha, "pending", "T-9", run_at=sha, fast_merge=True)
        with self.in_project(), mock.patch.object(lanes, "_pm_runner_live", return_value=True), \
                mock.patch.object(train, "live_mode", return_value=False):
            self.assertFalse(train._sweep_verify_due(p, self.repo))
        with self.in_project(), mock.patch.object(train, "live_mode", return_value=True):
            with mock.patch.object(lanes, "_pm_runner_live", return_value=False):
                self.assertFalse(train._sweep_verify_due(p, self.repo))
            with mock.patch.object(lanes, "_pm_runner_live", return_value=True):
                self.pm_file(sha, "red", "T-9", run_at=sha, fast_merge=True)
                self.assertFalse(train._sweep_verify_due(p, self.repo))
                self.pm_file(sha, "pending", "T-9", run_at="a"*40, fast_merge=True)
                self.assertFalse(train._sweep_verify_due(p, self.repo))
                self.git("commit", "--allow-empty", "-qm", "next revision")
                self.assertFalse(train._sweep_verify_due(p, self.repo))

    def test_no_train_lock_during_the_real_shared_check(self):
        # T-14297: probe the actual file lock as well as the in-process ownership flag.
        ids = self.lanes_ready(2)
        self.hand_merge(1, 2)
        p = c.find_project(self.repo)
        seen, real = [], train._sampo

        def probe(argv, **kw):
            if argv == ["check", "--json"]:
                with c.lock(os.path.join(p.dir, "land"), timeout=0):
                    seen.append("free")
            return real(argv, **kw)

        with mock.patch.object(train, "_sampo", probe), self.in_project():
            got = train.land_merged(p, self.repo)
        self.assertEqual(seen, ["free"])
        self.assertEqual(sorted(got["closed"]), sorted(ids), got)
        self.assertEqual(self.gate_runs(), 1)

    def test_reuses_tree_pass_for_merged_tasks_with_an_explicit_full_check(self):
        # T-14297: exercise both the sweep's decision and the task's own acceptance command.
        self.own_commands_on_path()
        ids = self.lanes_ready(2, per={i: {"ac": "fm check"} for i in (1, 2)})
        self.train(*ids)
        before = self.gate_runs()  # the train also runs each lane's explicit acceptance
        self.assertGreaterEqual(before, 1)
        r = self.sweep()  # use the CLI environment that stamped the train's pass
        err = r.stderr
        self.assertIn("reused the gate pass", r.stdout)
        self.assertTrue(all(self.done(t) for t in ids), r.stdout + err)
        self.assertEqual(self.gate_runs(), before)
        for tid in ids:
            line, = [s for s in err.splitlines() if f"{tid} Close steps" in s]
            self.assertIn("(reused)", line)
            self.assertLess(float(line.split("verify ")[1].split()[0]), 30, line)

    def test_the_shared_gate_frees_the_land_lock_and_rechecks_dirty_lanes(self):
        tid, = self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        held = []

        def gate(argv, **kw):
            if argv != ["check", "--json"]:
                self.fail("a newly dirty lane must not start finish")
            held.append(bool(train._LAND))
            with open(os.path.join(self.tmp, "lane1", "wip.txt"), "w") as f:
                f.write("new work")
            return 0, "", ""
        with mock.patch.object(train, "_sampo", gate), self.in_project():
            got = train.land_merged(p, self.repo)
        self.assertEqual(held, [False])
        self.assertIn("uncommitted", dict(got["left"])[tid])
        self.assertFalse(self.done(tid))
        self.assertTrue(self.folder(1))

    def test_pause_during_the_shared_gate_prevents_close(self):
        tid, = self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        with self.in_project(), mock.patch.object(train, "paused_stop", side_effect=["", "pause arrived"]), \
                mock.patch.object(train, "_sampo", return_value=(0, "", "")) as gate:
            with self.assertRaisesRegex(c.PolicyError, "pause arrived"):
                train.land_merged(p, self.repo)
        self.assertEqual(gate.call_count, 1)
        self.assertFalse(self.done(tid))

    def test_merged_closes_every_merged_lane_on_one_gate_run_when_no_pass_is_on_record(self):
        ids = self.lanes_ready(3)
        self.hand_merge(1, 2, 3)
        self.assertEqual(self.gate_runs(), 0)
        r = self.sweep()
        for n, tid in enumerate(ids, 1):
            self.assertTrue(self.done(tid), r.stdout + r.stderr)
            self.assertFalse(self.folder(n), "its lane goes once its task is closed")
            self.assertRegex(r.stdout, rf"(?m)^  closed {tid}: ")
            self.assertEqual(self.log().count(f"Lane {n} lands with one gate run ({tid})"), 1)
        self.assertEqual(self.gate_runs(), 1, "three closes, one gate run (not one each)")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")

    def test_a_close_checks_each_distinct_tip_once_and_rereads_the_lane_each_time(self):
        from sampo import cli
        tid, = self.lanes_ready(1)
        self.hand_merge(1)
        self.stamp_review(tid)
        b = self.brief(tid)
        lane, tip = b.meta["lane"], b.meta["accepted_tip"]
        with mock.patch.object(c, "_git", wraps=c._git) as read:
            self.assertTrue(cli._landed_lane(b, lane, self.repo))
            self.assertEqual([a.args[3] for a in read.call_args_list if a.args[1] == "merge-base"], [tip])
        self.git("commit", "--allow-empty", "-qm", "a new lane tip", cwd=lane)
        self.assertFalse(cli._landed_lane(b, lane, self.repo), "only the accepted tip is on trunk")
        b.meta["accepted_tip"] = self.git("rev-parse", "HEAD", cwd=lane).strip()
        self.assertFalse(cli._landed_lane(b, lane, self.repo), "neither tip is on trunk")

    def test_merged_closes_a_builder_lane_whose_folder_is_still_live(self):  # T-10720
        """A lane the Agent tool or a workflow made carries `builder` meta, and its folder lives until the land removes it
        after the close: the sweep's own `task finish` passes for an accepted lane on the trunk (cli._landed_lane), while
        a merged lane nobody accepted and an accepted lane off the trunk stay open and refused (T-7934)."""
        ids = self.lanes_ready(3)
        self.hand_merge(1, 2)  # lane 3 stays off the trunk
        p = c.find_project(self.repo)
        for tid in ids:
            self.stamp_review(tid)
            b = c.find_brief(p, tid)
            b.meta["builder"] = c.now()
            if tid == ids[1]:
                for k in ("accepted_tip", "reviewed_tip"):
                    b.meta.pop(k, None)
            c.save_brief(p, b)
        r = self.sweep(check=False)
        self.assertTrue(self.done(ids[0]), r.stdout + r.stderr)
        self.assertFalse(self.folder(1), "its lane goes once its task is closed")
        for n, tid in enumerate(ids[1:], 2):
            self.assertFalse(self.done(tid), r.stdout + r.stderr)
            self.assertTrue(self.folder(n))
            f = self.fm("task", "finish", tid, check=False)
            self.assertEqual(f.returncode, 2, f.stdout + f.stderr)
            self.assertIn("builder's task", f.stderr)

    def test_a_merged_accepted_builder_lane_with_uncommitted_work_is_not_closed(self):  # T-11834: the close refuses it too
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        self.stamp_review(ids[0])
        b = c.find_brief(p, ids[0])
        b.meta["builder"] = c.now()
        c.save_brief(p, b)
        with open(os.path.join(c.find_brief(p, ids[0]).meta["lane"], "scratch.txt"), "w") as f:  # work nobody has committed
            f.write("not on trunk\n")
        f = self.fm("task", "finish", ids[0], check=False)
        self.assertEqual(f.returncode, 2, f.stdout + f.stderr)
        self.assertIn("builder's task", f.stderr)
        self.assertTrue(self.folder(1), "its lane folder stays: the uncommitted work is not removed")

    def test_the_pass_survives_each_close_s_changelog_line_for_tasks_whose_own_verify_is_the_full_check(self):
        self.own_commands_on_path()
        per = {i: {"ac": "fm check"} for i in (1, 2, 3)}  # each close re-runs the full gates unless a pass holds
        ids = self.lanes_ready(3, per=per)
        self.hand_merge(1, 2, 3)
        r = self.sweep()
        self.assertTrue(all(self.done(t) for t in ids), r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 1, "the sweep's one check served the three finishes: " + r.stdout)

    def test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all(self):
        ids = self.lanes_ready(3)
        self.train(*ids)
        self.assertEqual(self.gate_runs(), 1)
        r = self.sweep()
        self.assertTrue(all(self.done(t) for t in ids), r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 1, "the train's pass held for all three closes: " + r.stdout)

    def gates(self):
        """T-8470: the sweep's gates, the suite (the post-merge verify's own command: a plain script, so cli.suite_gate can
        name it) and one other gate. Each run appends a line to its file. Committed first: the lanes start from them."""
        self.suite_runs = os.path.join(self.tmp, "suite-runs")
        self.lint_runs = os.path.join(self.tmp, "lint-runs")
        for name, out in (("suite.sh", self.suite_runs), ("lint.sh", self.lint_runs)):
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(f"echo x >> {out}\n")
        self.git("add", "suite.sh", "lint.sh")
        self.git("commit", "-qm", "gates")
        self.fm("check", "rm", "1")  # setUp's one gate: the suite and the lint replace it
        self.fm("check", "add", "sh suite.sh")
        self.fm("check", "add", "sh lint.sh")

    @staticmethod
    def lines_in(path):
        if not os.path.exists(path):
            return 0
        with open(path) as f:
            return len(f.read().split())

    def suite_under_record(self, state, sha="HEAD", **kv):
        """T-8470: one lane hand-merged onto a trunk whose post-merge record (`state`, for commit `sha`) is on file, then
        the sweep: (suite runs, other gate runs, whether the task closed, the sweep's result, its stderr)."""
        self.gates()
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        self.pm_file(self.git("rev-parse", sha), state, ids[0], **kv)
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}):
            got, err = self.sweep_here()
        return self.lines_in(self.suite_runs), self.lines_in(self.lint_runs), self.done(ids[0]), got, err

    def test_a_green_post_merge_verify_of_the_trunk_stands_for_the_suite_so_the_sweep_runs_no_suite(self):  # T-8470
        self.gates()
        ids = self.lanes_ready(2)
        self.hand_merge(1, 2)
        self.pm_file(self.git("rev-parse", "HEAD"), "green", ids[0])
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}):
            got, err = self.sweep_here()
        self.assertEqual(sorted(got["closed"]), sorted(ids), err)
        self.assertTrue(all(self.done(t) for t in ids), err)
        self.assertEqual(self.lines_in(self.suite_runs), 0, "the green verify on this code tree is the suite's pass: " + err)
        self.assertEqual(self.lines_in(self.lint_runs), 1, "the other gate still runs, once, and the closes reuse it: " + err)
        self.assertIn("post-merge verify", got["gate"], "the gate line says whose pass it reused")

    def test_a_partial_post_merge_record_does_not_stand_for_the_suite(self):  # T-8470
        suite, lint, closed, got, err = self.suite_under_record("green", partial=True)
        self.assertEqual((suite, lint, closed), (1, 1, True), err)  # the suite runs once, as before

    def test_a_narrowed_post_merge_record_does_not_stand_for_the_suite(self):  # T-8470
        suite, lint, closed, got, err = self.suite_under_record("green", narrowed=True)
        self.assertEqual((suite, lint, closed), (1, 1, True), err)

    def test_a_suite_a_record_stood_for_is_as_old_as_the_recorded_run(self):  # GR-1
        """The check's own row said the suite passed just now, so a close could rest on a run almost twice the limit old."""
        self.gates()
        at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 11 * 3600))
        self.pm_file(self.git("rev-parse", "HEAD"), "green", "T-0001", at=at)
        self.fm("check", env={"FM_POSTMERGE_CMD": "sh suite.sh", "SAMPO_POSTMERGE_COVER": "1"})
        self.assertEqual((self.lines_in(self.suite_runs), self.lines_in(self.lint_runs)), (0, 1))
        e = next(iter(c.ledger_tail(c.find_project(self.repo), 50, kinds=["check_run"])[::-1]))
        rows = {r["cmd"]: r for r in e["data"]["results"]}
        self.assertEqual(rows["sh suite.sh"].get("since"), at)
        self.assertNotIn("since", rows["sh lint.sh"])
        e["data"]["env"] = c.env_id()  # the check ran in a process of its own
        checks, age = list(rows), c.age_days
        self.assertIsNone(cli._row_flaw(e, checks, ()), "11 hours old: it still counts")
        with mock.patch.object(c, "age_days", lambda ts: age(ts) + 2 / 24):
            self.assertIn("too old", cli._row_flaw(e, checks, ()) or "")
            del rows["sh suite.sh"]["since"]
            self.assertIsNone(cli._row_flaw(e, checks, ()), "a check of 2 hours ago that ran it itself")
            rows["sh suite.sh"]["since"] = "?"
            with mock.patch.object(c, "age_days", age):
                self.assertIn("too old", cli._row_flaw(e, checks, ()) or "", "no readable time is stale")
        p, head = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        for since, kept in ((at, True), (None, False), ("", False), ("?", False)):  # the other reader of the same row
            rows["sh suite.sh"]["since"] = since
            with self.subTest(since=since), mock.patch.object(c, "gate_history", return_value=[e]):
                self.assertEqual(cli._paths_unchanged(p, "sh suite.sh", ["*.zz"], head) is not None, kept)

    def test_a_red_post_merge_record_does_not_stand_for_the_suite(self):  # T-8470
        suite, lint, closed, got, err = self.suite_under_record("red")
        self.assertEqual(suite, 1, err)

    def test_uncommitted_code_on_the_trunk_is_not_covered_by_the_green_record_of_its_commit(self):  # T-8470
        self.gates()
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        self.pm_file(self.git("rev-parse", "HEAD"), "green", ids[0])
        with open(os.path.join(self.repo, "lint.sh"), "a") as f:  # an edit the verify never ran: the suite must run it
            f.write("# edited after the verify\n")
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh"}):
            got, err = self.sweep_here()
        self.assertEqual(self.lines_in(self.suite_runs), 1, "the suite ran on the edited code: " + err)

    def test_a_green_record_of_older_code_does_not_stand_for_the_trunk_s_suite(self):  # T-8470
        suite, lint, closed, got, err = self.suite_under_record("green", sha="HEAD~1")
        self.assertEqual(suite, 1, "the record proves its own code tree, not the trunk's: " + err)

    def test_merged_leaves_a_dirty_lane_a_failing_verify_and_a_task_with_no_close_fields_active_with_the_reason(self):
        ids = self.lanes_ready(4, bare=(4,), per={3: {"ac": "false"}})
        okay, dirty, failing, bare = ids
        self.untitle(bare)  # T-12816: no line from its title either
        with open(os.path.join(self.tmp, "lane2", "wip.txt"), "w") as f:  # uncommitted work in a merged lane
            f.write("work in progress\n")
        self.hand_merge(1, 2, 3, 4)
        r = self.sweep()
        self.assertTrue(self.done(okay), r.stdout + r.stderr)
        self.assertFalse(self.folder(1))
        for tid, n, why in ((dirty, 2, r"uncommitted"), (failing, 3, r"."), (bare, 4, r"close fields")):
            self.assertFalse(self.done(tid), tid)
            self.assertTrue(self.folder(n), "a lane left open keeps its folder")
            self.assertTrue(self.brief(tid).meta.get("lane"), tid)
            self.assertRegex(r.stdout, rf"(?m)^  left {tid}: .*{why}", r.stdout)
            self.assertIn("land --merged: left active", self.brief(tid).section("Log"), tid)
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "lane2", "wip.txt")), "nothing was discarded")
        self.assertNotIn(okay, r.stdout.split("left")[-1])

    def test_a_fix_whose_only_gap_is_its_red_to_green_proof_closes_by_running_its_criterion(self):  # T-5747
        with open(os.path.join(self.repo, "ok.txt"), "w") as f:  # red on the start tree: the criterion names a file it lacks
            f.write("old\n")
        self.git("add", "ok.txt")
        self.git("commit", "-qm", "base: ok.txt")
        tid = self.lane(1, "ok.txt", text="fixed\n", ac="grep -q fixed ok.txt", when=OLD)
        p = c.find_project(self.repo)
        fix = c.find_brief(p, tid)
        fix.meta["type"] = "FIX"  # the only gap a land must settle: no red→green proof, nothing else
        fix.meta["accepted_verify"] = [cmd for _, cmd in fix.verify_cmds() if cmd]  # what accept stamps
        c.save_brief(p, fix)
        self.audited(tid)
        self.returned(tid, "Lane 1")
        self.hand_merge(1)
        r = self.sweep()
        self.assertTrue(self.done(tid), r.stdout + r.stderr)
        self.assertTrue(self.brief(tid).red_green(), "the close's own criterion run is the red→green proof")
        self.assertNotRegex(r.stdout, rf"(?m)^  hand close {tid}: ")
        self.assertFalse(self.folder(1))

    def test_a_fix_whose_criterion_passes_on_the_start_tree_is_left_for_a_hand_close(self):  # T-6658 review: green-green
        with open(os.path.join(self.repo, "ok.txt"), "w") as f:
            f.write("fixed\n")  # the start tree already passes the criterion: no red→green proof can come of it
        self.git("add", "ok.txt")
        self.git("commit", "-qm", "base: ok.txt")
        tid = self.lane(1, "ok.txt", text="fixed\nmore\n", ac="grep -q fixed ok.txt", when=OLD)
        p = c.find_project(self.repo)
        fix = c.find_brief(p, tid)
        fix.meta["type"] = "FIX"
        fix.meta["accepted_verify"] = [cmd for _, cmd in fix.verify_cmds() if cmd]
        c.save_brief(p, fix)
        self.assertFalse(train._settle_proof(p, tid))
        self.assertFalse(self.brief(tid).red_green())

    def test_a_fix_whose_criterion_run_fails_is_left_for_a_hand_close_as_before(self):  # T-5747
        with open(os.path.join(self.repo, "ok.txt"), "w") as f:
            f.write("old\n")
        self.git("add", "ok.txt")
        self.git("commit", "-qm", "base: ok.txt")
        tid = self.lane(1, "ok.txt", text="fixed\n", ac="grep -q never ok.txt", when=OLD)
        p = c.find_project(self.repo)
        fix = c.find_brief(p, tid)
        fix.meta["type"] = "FIX"
        c.save_brief(p, fix)
        self.audited(tid)
        self.returned(tid, "Lane 1")
        self.hand_merge(1)
        r = self.sweep()
        self.assertFalse(self.done(tid), r.stdout + r.stderr)
        self.assertRegex(r.stdout, rf"(?m)^  left {tid}: .*failing", "its own criterion fails here: the close says so")
        self.assertTrue(self.folder(1))

    def test_the_land_proof_caps_each_criterion_run_so_none_outlives_the_land(self):  # T-5747 review
        with open(os.path.join(self.repo, "ok.txt"), "w") as f:
            f.write("old\n")
        self.git("add", "ok.txt")
        self.git("commit", "-qm", "base: ok.txt")
        tid = self.lane(1, "ok.txt", text="fixed\n", ac="grep -q fixed ok.txt", when=OLD)
        p = c.find_project(self.repo)
        fix = c.find_brief(p, tid)
        fix.meta["type"] = "FIX"
        fix.meta["accepted_verify"] = [cmd for _, cmd in fix.verify_cmds() if cmd]
        c.save_brief(p, fix)
        runs = []

        def fake(argv, cwd=None, timeout=None):  # the criterion never runs here: a failed prove says nothing, so the close stays a hand close
            runs.append(argv)
            return subprocess.CompletedProcess(argv, 1, "", "")
        with mock.patch.object(train, "_prove_run", side_effect=fake):
            self.assertFalse(train._settle_proof(p, tid))
        self.assertTrue(runs)
        for argv in runs:  # prove's red and green runs each stop inside the land's own limit, and their criterion with them
            self.assertIn("--timeout", argv)
            self.assertLessEqual(2 * int(argv[argv.index("--timeout") + 1]), train.PROVE_S)

    def test_the_land_proof_shares_one_deadline_across_all_criteria(self):  # T-6658 review: not PROVE_S per criterion
        with open(os.path.join(self.repo, "ok.txt"), "w") as f:
            f.write("old\n")
        self.git("add", "ok.txt")
        self.git("commit", "-qm", "base: ok.txt")
        tid = self.lane(1, "ok.txt", text="fixed\n", ac="grep -q fixed ok.txt", when=OLD)
        p = c.find_project(self.repo)
        fix = c.find_brief(p, tid)
        fix.meta["type"] = "FIX"
        fix.add_ac("a second criterion", "grep -q second ok.txt")
        fix.meta["accepted_verify"] = [cmd for _, cmd in fix.verify_cmds() if cmd]
        c.save_brief(p, fix)
        clock = iter(range(0, 10 ** 6, 600))  # each reading of the clock: 600 s later
        runs = []

        def fake(argv, cwd=None, timeout=None):  # the first criterion takes 600 s of the land's 900: the second finds none left
            runs.append(timeout)
            return subprocess.CompletedProcess(argv, 1, "", "")
        with mock.patch.object(train, "_prove_run", side_effect=fake), \
                mock.patch.object(train.time, "monotonic", side_effect=lambda: next(clock)):
            self.assertFalse(train._settle_proof(p, tid))
        self.assertEqual(len(runs), 1, runs)
        self.assertLessEqual(sum(runs), train.PROVE_S)

    def test_a_criterion_added_after_the_accept_is_not_run_by_the_land(self):  # T-6658 review: the adversary finding
        with open(os.path.join(self.repo, "ok.txt"), "w") as f:
            f.write("old\n")
        self.git("add", "ok.txt")
        self.git("commit", "-qm", "base: ok.txt")
        tid = self.lane(1, "ok.txt", text="fixed\n", ac="grep -q fixed ok.txt", when=OLD)
        p = c.find_project(self.repo)
        fix = c.find_brief(p, tid)
        fix.meta["type"] = "FIX"
        fix.meta["accepted_verify"] = [cmd for _, cmd in fix.verify_cmds() if cmd]  # stamped at the accept
        fix.add_ac("added after the review", "touch planted.txt")  # a later criterion: its command must not run
        c.save_brief(p, fix)
        runs = []

        def fake(argv, cwd=None, timeout=None):
            runs.append(argv)
            return subprocess.CompletedProcess(argv, 1, "", "")
        with mock.patch.object(train, "_prove_run", side_effect=fake):
            self.assertFalse(train._settle_proof(p, tid))
        self.assertTrue(runs)
        self.assertFalse(any("touch planted.txt" in " ".join(argv) for argv in runs), runs)

    def test_a_stamped_criterion_naming_no_file_the_task_changed_is_still_run_by_the_land(self):  # T-6658 review: intent round 2
        with open(os.path.join(self.repo, "ok.txt"), "w") as f:
            f.write("old\n")
        self.git("add", "ok.txt")
        self.git("commit", "-qm", "base: ok.txt")
        tid = self.lane(1, "ok.txt", text="fixed\n", ac="grep -q fixed ok.txt", when=OLD)
        p = c.find_project(self.repo)
        fix = c.find_brief(p, tid)
        fix.meta["type"] = "FIX"
        fix.add_ac("a second check that names no file the task changed", "touch planted.txt")
        fix.meta["accepted_verify"] = [cmd for _, cmd in fix.verify_cmds() if cmd]  # both stamped at the accept
        c.save_brief(p, fix)
        runs = []

        def fake(argv, cwd=None, timeout=None):
            runs.append(" ".join(argv))
            return subprocess.CompletedProcess(argv, 1, "", "")
        with mock.patch.object(train, "_prove_run", side_effect=fake):
            self.assertFalse(train._settle_proof(p, tid))
        self.assertTrue(any("grep -q fixed ok.txt" in r for r in runs), runs)  # the criterion naming the lane's file runs
        self.assertTrue(any("touch planted.txt" in r for r in runs), runs)  # every stamped criterion runs; red→green is the guard

    def test_a_criterion_printing_bytes_that_are_not_utf8_does_not_abort_the_land(self):  # T-6658 review: the edge lens
        argv = [sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'ok \\xff\\xfe done\\n'); sys.stderr.buffer.write(b'\\xff')"]
        r = train._prove_run(argv, self.repo, 30)  # a UnicodeDecodeError here would abort the land's close
        self.assertEqual(r.returncode, 0)
        self.assertIn("ok", r.stdout)

    def test_a_land_interrupted_during_a_criterion_run_ends_its_tree(self):  # T-6658 review: SIGINT / SIGTERM mid-run
        proc = mock.Mock(pid=424242)  # the pid never reaches a kill: kill_tree is replaced
        proc.communicate.side_effect = KeyboardInterrupt
        with mock.patch.object(train.subprocess, "Popen", return_value=proc), \
                mock.patch.object(train.c, "kill_tree") as kill:
            with self.assertRaises(KeyboardInterrupt):
                train._prove_run(["true"], self.repo, 30)
        kill.assert_called_with(424242)

    def test_a_criterion_run_gets_the_lands_env_scrubbed_as_a_check_does(self):  # T-6658 review: the adversary lens
        argv = [sys.executable, "-c", "import os; print(sorted(k for k in os.environ if k.startswith('FM_STALL')))"]
        with mock.patch.dict(os.environ, {"FM_STALL_TEST": "1"}):
            r = train._prove_run(argv, self.repo, 30)
        self.assertEqual(r.stdout.strip(), "[]", "a test's override leaks into the criterion's run")

    def test_a_criterion_run_that_outlives_its_limit_is_killed_with_its_children(self):  # T-6658 review: the process group
        pidfile = os.path.join(self.tmp, "child.pid")
        # the grandchild starts its own session, as a criterion's shell does: the process group alone would miss it
        argv = [sys.executable, "-c", "import subprocess, sys, time; "
                f"c = subprocess.Popen(['sleep', '30'], start_new_session=True); "
                f"open({pidfile!r}, 'w').write(str(c.pid)); time.sleep(30)"]
        with self.assertRaises(subprocess.TimeoutExpired):
            train._prove_run(argv, self.repo, 2)
        pid = int(read_text(pidfile))
        for _ in range(100):  # the killed group's child is reaped by init: a zombie for a moment, then gone
            try:
                with open(f"/proc/{pid}/stat") as f:
                    if f.read().rsplit(")", 1)[1].split()[0] == "Z":
                        break
            except (FileNotFoundError, ProcessLookupError):  # T-14722: the second when it ends after the open
                break
            time.sleep(0.05)
        else:
            self.fail("the criterion's own child outlived its limit")

    def test_none_left_open_after_a_land_of_lanes_accepted_under_the_close_rule(self):  # T-9061
        ids = [self.lane(n, f"f{n}.txt", when=OLD, reviewed=False, bare=n == 3) for n in (1, 2, 3)]
        self.untitle(ids[2])  # T-12816: lane 3 has no line from its title either
        for n in (1, 2):
            self.returned(ids[n - 1], f"Lane {n}")  # its report's CHANGELOG line: its close can take it
        for tid in ids:  # lane 3's builder never reported: no CHANGELOG line, so its close would be refused
            self.fm("lane", "accept", tid, "--audit", "intent", "read the diff", "no findings",
                    env={"FOREMAN_NO_BACKGROUND": "1"}, check=False)
        r = self.land()
        self.assertTrue(self.done(ids[0]) and self.done(ids[1]), r.stdout + r.stderr)
        merged = subprocess.run(["git", "-C", self.repo, "merge-base", "--is-ancestor", "foreman/lane3", "HEAD"],
                                capture_output=True).returncode == 0
        self.assertFalse(merged, "the lane its close would refuse is not merged: " + r.stdout + r.stderr)
        self.assertFalse(self.done(ids[2]))
        with self.in_project():
            on, left, _ = train._merged_lanes(c.find_project(self.repo), self.repo)
        self.assertEqual((on, left), ([], []), "no merged lane is left open")

    def test_merged_closes_a_lane_whose_only_leftover_is_its_own_andon_note(self):  # T-7411
        ids = self.lanes_ready(2)
        with open(os.path.join(self.tmp, "lane1", "ANDON.md"), "w") as f:  # Sampo's own stop note, never a builder's work
            f.write("# ANDON: an old question, answered elsewhere\n")
        self.hand_merge(1, 2)
        r = self.sweep()
        self.assertTrue(all(self.done(t) for t in ids), r.stdout + r.stderr)
        self.assertFalse(self.folder(1), "the lane goes: its ANDON.md is a note Sampo wrote, not work")

    def test_merged_closes_a_lane_whose_leftovers_are_copies_of_merged_content(self):  # T-7900
        ids = self.lanes_ready(2)
        self.hand_merge(1, 2)
        with open(os.path.join(self.tmp, "lane2", "f1.txt"), "w") as f:  # an untracked file at lane 1's merged path, same bytes
            f.write("1\n")
        r = self.sweep()
        self.assertTrue(all(self.done(t) for t in ids), r.stdout + r.stderr)
        self.assertFalse(self.folder(2), "a copy of what merged is no work: the lane goes")

    def test_an_edit_equal_to_another_merged_file_is_work(self):  # T-8418 review: a copy must match the blob at its own path
        ids = self.lanes_ready(2)
        self.hand_merge(1, 2)
        with open(os.path.join(self.tmp, "lane2", "f2.txt"), "w") as f:  # f2.txt's edit equals f1.txt's merged bytes, not its own
            f.write("1\n")
        self.sweep()
        self.assertTrue(self.folder(2), "another file's bytes are not a copy of f2.txt: the lane stays")
        self.assertFalse(self.done(ids[1]))
        self.assertEqual(read_text(os.path.join(self.tmp, "lane2", "f2.txt")), "1\n", "nothing was discarded")

    def test_a_task_a_land_leaves_for_a_hand_close_is_named_once_in_sampo_next(self):  # T-7900
        ids = self.lanes_ready(2)
        with open(os.path.join(self.tmp, "lane2", "wip.txt"), "w") as f:  # real uncommitted work: the land leaves it
            f.write("work in progress\n")
        self.hand_merge(1, 2)
        self.sweep()
        line = lanes.hand_close_line(c.load_briefs(c.find_project(self.repo)))
        self.assertIn(ids[1], line)
        self.assertIn("wip.txt", line)
        self.assertNotIn(ids[0], line, "a task that closed is not waiting")

    def test_an_empty_untracked_file_is_work_and_survives_a_land(self):  # T-8418 review: empty bytes prove no content
        ids = self.lanes_ready(2)
        lane1 = os.path.join(self.tmp, "lane1")
        open(os.path.join(lane1, "blank.txt"), "w").close()  # an empty file the trunk now holds
        subprocess.run(["git", "-C", lane1, "add", "blank.txt"], check=True)
        subprocess.run(["git", "-C", lane1, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "blank"],
                       check=True)
        self.hand_merge(1, 2)
        open(os.path.join(self.tmp, "lane2", "notes.txt"), "w").close()  # a new empty file: nothing on trunk holds it
        self.sweep()
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "lane2", "notes.txt")),
                        "an empty file matches any empty trunk blob but proves no content: it stays")
        self.assertFalse(self.done(ids[1]))

    def test_a_batch_close_commits_no_untracked_file_of_the_main_checkout(self):
        ids = self.lanes_ready(2)
        os.makedirs(os.path.join(self.repo, "notes"), exist_ok=True)
        strays = {"stray.txt": "nobody's\n", "notes/stray.txt": "another project's\n", "with space.txt": "x\n"}
        for name, text in strays.items():  # untracked in the main checkout, made by no lane
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(text)
        self.hand_merge(1, 2)
        r = self.sweep()
        self.assertTrue(all(self.done(t) for t in ids), r.stdout + r.stderr)
        shown = self.git("log", "--name-only", "--format=%s", "HEAD~4..HEAD")
        for name in strays:
            self.assertNotIn(name, shown, f"{name}: a file no member's lane made is in no commit the close made")
        for n in (1, 2):  # the members' own files are committed as before
            self.assertIn(f"f{n}.txt", shown)
        self.assertIn("CHANGELOG.md", shown)
        status = subprocess.run(["git", "-C", self.repo, "status", "--porcelain", "-z", "-uall"],
                                capture_output=True, text=True).stdout  # -z: a name with a space is not quoted
        for name, text in strays.items():
            with open(os.path.join(self.repo, name)) as f:
                self.assertEqual(f.read(), text, f"{name} is still there")
            self.assertIn(f"?? {name}\0", status, f"{name} is still untracked")

    def test_a_later_log_line_does_not_hide_a_task_a_land_left_for_a_hand_close(self):  # T-8418 review
        ids = self.lanes_ready(2)
        with open(os.path.join(self.tmp, "lane2", "wip.txt"), "w") as f:
            f.write("work in progress\n")
        self.hand_merge(1, 2)
        self.sweep()
        p = c.find_project(self.repo)
        b = c.find_brief(p, ids[1])
        b.append_log("steer: looked at it")  # a later line in the Log must not hide the land's note
        c.save_brief(p, b)
        line = lanes.hand_close_line(c.load_briefs(p))
        self.assertIn(ids[1], line)

    def test_merged_runs_a_second_time_without_repeating_what_the_first_did(self):
        ids = self.lanes_ready(2)
        with open(os.path.join(self.tmp, "lane2", "wip.txt"), "w") as f:
            f.write("wip\n")
        self.hand_merge(1, 2)
        self.sweep()
        log = self.brief(ids[1]).section("Log")
        r = self.sweep()
        self.assertEqual(self.brief(ids[1]).section("Log").count("land --merged: left active"),
                         log.count("land --merged: left active"), "the same reason is logged once")
        self.assertRegex(r.stdout, rf"(?m)^  left {ids[1]}: ")
        self.assertEqual(self.log().count(f"({ids[0]})"), 1, "a closed task is not closed twice")

    def test_merged_never_touches_a_lane_with_a_commit_the_trunk_lacks(self):
        ids = self.lanes_ready(2)
        self.hand_merge(1)
        path = os.path.join(self.tmp, "lane2")
        r = self.sweep()
        self.assertFalse(self.done(ids[1]))
        self.assertTrue(self.folder(2))
        self.assertIn("foreman/lane2", self.git("branch", "--list", "foreman/lane2"))
        self.assertNotIn(ids[1], r.stdout, "a lane still ahead of the trunk is not the sweep's business")
        self.assertTrue(os.path.isdir(path))
        self.assertTrue(self.done(ids[0]))
        # a merged lane that then took a new commit is not merged any more
        self.hand_merge(2)
        with open(os.path.join(self.tmp, "lane2", "more.txt"), "w") as f:
            f.write("more\n")
        self.git("add", "more.txt", cwd=path)
        subprocess.run(["git", "-C", path, "commit", "-qm", "more"], check=True, capture_output=True)
        r = self.sweep()
        self.assertFalse(self.done(ids[1]), r.stdout)
        self.assertTrue(self.folder(2))

    def test_merged_reports_this_checks_failed_gates_and_full_count_despite_progress(self):
        """T-14598: the load notice reached the land summary while the actual failures were on stdout."""
        self.lanes_ready(1)
        self.hand_merge(1)
        with open(os.path.join(self.repo, "probe_red.py"), "w") as f:
            f.write("for i in range(204): print(f'FAILED tests/test_probe.py::case_{i}')\nraise SystemExit(1)\n")
        self.fm("check", "add", "false")
        self.fm("check", "add", "python3 probe_red.py")
        real = train._sampo
        progress = ("sampo check: the load is sustained (27.0 over 5 minutes, 16 CPUs); going ahead, with a longer timeout\n"
                    "run.py: waiting for memory, free memory is low (at most 600 s)\n")

        def check(argv, **kw):
            rc, out, err = real(argv, **kw)
            if argv[0] == "check":
                self.assertNotEqual(rc, 0)
                return rc, out, progress + err
            return rc, out, err

        with mock.patch.object(train, "_sampo", check):
            got, _ = self.sweep_here()
        self.assertIn("false", got["gate"])
        self.assertIn("python3 probe_red.py (204 failing)", got["gate"])
        self.assertNotIn("the load is sustained", got["gate"])
        self.assertNotIn("waiting for memory", got["gate"])
        self.assertNotIn("gate-runs", got["gate"], "the passing gate is not a failure")
        self.assertIn("each close rides on its own checks", got["gate"])

    def test_merged_with_a_red_gate_still_runs_each_close_on_its_own_checks(self):  # T-13233
        ids = self.lanes_ready(3)
        self.hand_merge(1, 2, 3)
        with open(os.path.join(self.repo, "BREAK"), "w") as f:  # the trunk's gate is red: each close decides for itself
            f.write("x\n")
        r = self.sweep(check=False)
        self.assertIn("each close rides on its own checks", r.stdout + r.stderr)
        self.assertNotIn("no close rides on them", r.stdout + r.stderr, "a red trunk no longer holds every close")
        for n, tid in enumerate(ids, 1):  # whatever each finish said, it was asked: closed, or left with its own reason
            self.assertTrue(self.done(tid) or "land --merged: left active" in self.brief(tid).section("Log"), tid)
            self.assertEqual(self.done(tid), not self.folder(n), "a lane goes only with its closed task")

    def test_after_a_red_trunk_check_the_next_land_skips_its_own(self):
        # T-13806: a red check passes no close, so the land after it runs none (90 minutes under the land lock, 254 red)
        ids = self.lanes_ready(2)
        self.hand_merge(1)
        with open(os.path.join(self.repo, "BREAK"), "w") as f:  # the trunk's gate is red
            f.write("x\n")
        with mock.patch.dict(os.environ, {"FOREMAN_LAND_RED_SKIP_S": "3600"}):
            r = self.sweep(check=False)
            self.assertIn("one sampo check on the trunk, red", r.stdout + r.stderr)
            self.hand_merge(2)
            r = self.sweep(check=False)
        said = r.stdout + r.stderr
        self.assertIn("the last land's trunk check was red", said)
        self.assertNotIn("one sampo check for the", said, "no second trunk check")
        self.assertTrue(self.done(ids[1]) or "land --merged: left active" in self.brief(ids[1]).section("Log"))
        with mock.patch.dict(os.environ, {"FOREMAN_LAND_RED_SKIP_S": "0"}):  # off: every land runs its check
            self.assertIsNone(train._land_check_red(c.find_project(self.repo)))

    def forget_lane(self, n, tid):
        """What the T-13040 disk cleanup did to a merged lane: its folder, its branch and the brief's lane fields gone."""
        self.git("worktree", "remove", "--force", os.path.join(self.tmp, f"lane{n}"))
        self.git("branch", "-D", f"foreman/lane{n}")
        with self.in_project():
            p = c.find_project(self.repo)
            b = c.find_brief(p, tid)
            for k in ("lane", "lane_branch"):
                b.meta.pop(k, None)
            c.save_brief(p, b)

    def test_merged_closes_a_task_whose_lane_went_after_its_merge(self):  # T-13233: 295 such tasks stayed open
        ids = self.lanes_ready(2)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {ids[0]}: Lane 1", "foreman/lane1")
        self.forget_lane(1, ids[0])
        r = self.sweep()
        self.assertTrue(self.done(ids[0]), r.stdout + r.stderr)
        self.assertRegex(r.stdout, rf"(?m)^  closed {ids[0]}: ")
        self.assertFalse(self.done(ids[1]), "a lane not on the trunk is not the sweep's business")

    def test_held_merge_yields_its_laneless_slot_until_released(self):
        held, ready = self.lanes_ready(2)
        for n, tid in enumerate((held, ready), 1):
            self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: Lane {n}", f"foreman/lane{n}")
            self.forget_lane(n, tid)
        p = c.find_project(self.repo)
        with mock.patch.object(train, "LANELESS_MAX", 1):
            for status in ("captured", "blocked", "deferred"):
                b = c.find_brief(p, held)
                b.meta["status"] = status
                if status == "captured":
                    b.meta.pop("lane_stop", None)
                else:
                    b.meta["lane_stop"] = "merged " + c.now()
                c.save_brief(p, b)
                with self.subTest(status=status):
                    on, left, _ = train._merged_lanes(p, self.repo)
                    self.assertEqual(on, [(ready, "")])
                    if status == "captured":
                        self.assertNotIn(held, dict(left), "history alone is not a merge mark")
                    else:
                        self.assertIn(status, dict(left)[held])
            before = read_text(b.path)
            with mock.patch.object(train, "_note_left", wraps=train._note_left) as note:
                got, log = self.sweep_here()
                note.assert_not_called()
            self.assertEqual(got["closed"], [ready], log)
            self.assertTrue(self.done(ready))
            self.assertEqual(read_text(b.path), before)
            for status in ("planned", "active", "verifying"):
                b = c.find_brief(p, held)
                b.meta["status"] = status
                c.save_brief(p, b)
                self.assertEqual(train._merged_lanes(p, self.repo)[0], [(held, "")])

    def test_sweep_checks_status_again_before_pre_run_and_under_the_claim(self):
        first, second = self.lanes_ready(2)
        self.hand_merge(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {second}: Lane 2", "foreman/lane2")
        self.forget_lane(2, second)
        p = c.find_project(self.repo)
        sweep = dict(train._merged_lanes(p, self.repo)[0])
        self.assertCountEqual(sweep, [first, second])

        def change(tid, status):
            b = c.find_brief(p, tid)
            b.meta["status"] = status
            c.save_brief(p, b)

        with self.in_project():
            change(first, "blocked")
            change(second, "captured")
            with mock.patch.object(lanes, "_verify") as verify:
                train._land_prerun(p, self.repo, [first, second], "test")
                with self.subTest(stage="pre-run"):
                    verify.assert_not_called()
            with self.subTest(stage="selection"):
                self.assertFalse(train._merged_lanes(p, self.repo)[0])
            change(first, "active")
            change(second, "active")

            def pause(*args):
                change(first, "deferred")
                change(second, "blocked")

            with mock.patch.object(train, "_land_prerun", pause), \
                    mock.patch.object(train, "_close", return_value=("", "closed")) as close:
                closed, left = train.close_landed(p, self.repo, [first, second], sweep=sweep)
                close.assert_not_called()
                self.assertFalse(closed)
                self.assertIn("deferred", dict(left)[first])
                self.assertIn("blocked", dict(left)[second])

    def test_blocked_empty_lane_can_still_be_removed_without_closing(self):
        path = os.path.join(self.tmp, "lane1")
        self.git("worktree", "add", "-q", "-b", "foreman/lane1", path, "HEAD~1")
        result = self.fm("task", "new", "Lane one", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                         "--step", "s", "--json", "--focus", cwd=path)
        tid = json.loads(result.stdout)["id"]
        b = self.brief(tid)
        b.meta["status"] = "blocked"
        c.save_brief(c.find_project(self.repo), b)
        self.sweep("--drop-empty")
        self.assertFalse(self.folder(1))
        self.assertEqual(self.brief(tid).status, "blocked")
        self.assertEqual(self.gate_runs(), 0)

    def test_stale_review_yields_retry_and_sweep_slots_after_three_refusals(self):
        from sampo import bisecthunk
        ids = self.lanes_ready(2)
        for n, tid in enumerate(ids, 1):
            self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: Lane {n}", f"foreman/lane{n}")
            self.forget_lane(n, tid)
        held, ready = ids
        with self.in_project(), mock.patch.object(train, "_run_audit_prep", return_value="prepared") as prep:
            p = c.find_project(self.repo)
            b = c.find_brief(p, held)
            b.set_section("Verification evidence", "\n".join(x for x in b.evidence() if not c._AUDIT_RE.match(x)))
            b.add_audit("self", "read old code", "no findings", ts="2001-02-03T04:05:06Z")
            c.save_brief(p, b)
            for _ in range(3):
                self.assertFalse(train.retry_fields_held(p, held))
                why, _ = train._close(p, self.repo, held)
                self.assertIn("predate", why)
            prep.assert_called_once()
            with mock.patch.object(bisecthunk, "scratch_worktree", wraps=bisecthunk.scratch_worktree) as scratch:
                train._land_prerun(p, self.repo, ids, "test")
                self.assertEqual(scratch.call_count, 1)
            self.assertTrue(train.retry_fields_held(p, held))
            with mock.patch.object(train, "LANELESS_MAX", 1):
                self.assertEqual(train._merged_lanes(p, self.repo)[0], [(ready, "")])
                self.audited(held)
                self.assertFalse(train.retry_fields_held(p, held))
                self.assertEqual(train._merged_lanes(p, self.repo)[0], [(held, "")])

    def test_changes_requested_in_existing_lane_hold_until_new_work(self):
        tid, = self.lanes_ready(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: Lane 1", "foreman/lane1")
        with self.in_project():
            p = c.find_project(self.repo)
            b = c.find_brief(p, tid)
            b.add_audit("self", "still broken", "changes needed")
            c.save_brief(p, b)
            for _ in range(3):
                why, _ = train._close(p, self.repo, tid)
                self.assertIn("asks for changes", why)
            self.assertTrue(train.retry_fields_held(p, tid))
            self.assertNotIn(tid, dict(train._merged_lanes(p, self.repo)[0]))
            subprocess.run(["git", "-C", b.meta["lane"], "commit", "--allow-empty", "-qm", "addressed"], check=True)
            self.assertFalse(train.retry_fields_held(p, tid))

    def test_removed_checkout_never_revalidates_an_audit_older_than_the_landed_code(self):
        tid, = self.lanes_ready(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: Lane 1", "foreman/lane1")
        self.forget_lane(1, tid)
        with self.in_project():
            p = c.find_project(self.repo)
            b = c.find_brief(p, tid)
            b.set_section("Verification evidence", "\n".join(x for x in b.evidence() if not c._AUDIT_RE.match(x)))
            b.add_audit("self", "read the earlier commit", "no findings", ts="2001-02-03T04:05:06Z")
            c.save_brief(p, b)
        r = self.sweep()
        self.assertFalse(self.done(tid), r.stdout + r.stderr)
        self.assertIn("predate", r.stdout + r.stderr)
        self.audited(tid)
        again = self.sweep()
        self.assertTrue(self.done(tid), again.stdout + again.stderr)

    def test_review_source_tracks_the_latest_work_and_refuses_an_unreadable_parent(self):
        tid, = self.lanes_ready(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: Lane 1", "foreman/lane1")
        at = lambda ref: subprocess.check_output(["git", "rev-parse", ref], cwd=self.repo, text=True).strip()
        head, tip = at("HEAD"), at("HEAD^2")
        self.assertEqual(train._landed_audit_tip(self.repo, tid, head), tip)
        with mock.patch.object(train, "_git", return_value=subprocess.CompletedProcess([], 128, "", "")):
            self.assertIsNone(train._landed_audit_tip(self.repo, tid, head))
        self.git("commit", "--allow-empty", "-q", "-m", f"{tid}: revised the implementation")
        self.assertEqual(train._landed_audit_tip(self.repo, tid, at("HEAD")), at("HEAD"))
        self.git("revert", "--no-edit", "-m", "1", head)
        self.assertIsNone(train._landed_audit_tip(self.repo, tid, at("HEAD")))

    def test_a_laneless_task_with_no_merge_on_the_trunk_or_a_branch_ahead_stays_open(self):  # T-13233
        ids = self.lanes_ready(2)
        self.forget_lane(1, ids[0])  # never merged: its work is gone with its branch, nothing landed
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {ids[1]}: Lane 2", "foreman/lane2")
        path = os.path.join(self.tmp, "lane2")
        with open(os.path.join(path, "more.txt"), "w") as f:
            f.write("more\n")
        self.git("add", "more.txt", cwd=path)
        subprocess.run(["git", "-C", path, "commit", "-qm", "more"], check=True, capture_output=True)
        self.git("worktree", "remove", "--force", path)  # the folder went, its branch holds a commit the trunk lacks
        with self.in_project():
            p = c.find_project(self.repo)
            b = c.find_brief(p, ids[1])
            b.meta.pop("lane", None)
            c.save_brief(p, b)
        r = self.sweep()
        self.assertFalse(self.done(ids[0]), r.stdout + r.stderr)
        self.assertFalse(self.done(ids[1]), r.stdout + r.stderr)

    def test_a_batch_member_with_no_lane_closes_once_its_merge_is_on_the_trunk_under_a_batch_host(self):  # T-13391
        # Lead batches merge each member lane into the batch branch ("Merge branch 'foreman/T-N' into foreman/T-HOST");
        # only the host's own "Merge T-HOST: …" is first-parent, so the member never read as landed (~300 such tasks).
        ids = self.lanes_ready(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge branch 'foreman/{ids[0]}' into foreman/T-9999", "foreman/lane1")
        self.forget_lane(1, ids[0])  # the member's lane is gone after the batch: its work is on the trunk
        r = self.sweep()
        self.assertTrue(self.done(ids[0]), r.stdout + r.stderr)
        self.assertRegex(r.stdout, rf"(?m)^  closed {ids[0]}: ")

    def test_a_batch_member_whose_own_commits_are_on_the_trunk_closes_with_its_branch_in_it(self):  # T-13391
        # no merge names it at all: its "T-N: …" commit is on the trunk and its lane tip is an ancestor of HEAD
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        self.git("commit", "--allow-empty", "-q", "-m", f"{ids[0]}: landed in the batch")
        landed = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(train._landed_audit_tip(self.repo, ids[0], landed), landed)
        with self.in_project():
            p = c.find_project(self.repo)
            b = c.find_brief(p, ids[0])
            b.meta.pop("lane", None)  # the lane folder is gone; its branch stays, merged
            c.save_brief(p, b)
        # The batch commit is now the latest work. The earlier lane review can predate it
        # even when this fixture happens to create both in the same clock second.
        self.audited(ids[0])
        r = self.sweep()
        self.assertTrue(self.done(ids[0]), r.stdout + r.stderr)

    def test_a_reverted_landing_with_its_lane_present_cannot_be_swept_or_closed(self):
        tid, = self.lanes_ready(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: add result", "foreman/lane1")
        p = c.find_project(self.repo)
        self.assertIn(tid, dict(train._merged_lanes(p, self.repo)[0]))
        self.git("revert", "--no-edit", "-m", "1", "HEAD")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "f1.txt")))
        on, left, empty = train._merged_lanes(p, self.repo)
        self.assertNotIn(tid, dict(on))
        self.assertIn("reverted", dict(left)[tid])
        self.assertEqual(empty, [])
        self.assertEqual(lanes.close_status(p, self.brief(tid)), "verifying")
        self.assertIn("reverted", lanes.landing_wait(p, self.brief(tid), preflight=True))
        self.assertTrue(self.folder(1))
        self.assertFalse(self.done(tid))
        self.git("revert", "--no-edit", "HEAD")
        self.assertIn(tid, dict(train._merged_lanes(p, self.repo)[0]))
        self.assertEqual(lanes.close_status(p, self.brief(tid)), "done")

    def test_a_history_error_keeps_the_landing_out_of_both_close_paths(self):
        tid, = self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        with mock.patch.object(lanes, "_trunk_merges", side_effect=c.PolicyError("no history")):
            with self.assertRaises(c.PolicyError):
                train._merged_lanes(p, self.repo)
            self.assertEqual(lanes.close_status(p, self.brief(tid)), "verifying")
        self.assertTrue(self.folder(1))
        self.assertFalse(self.done(tid))

    def test_a_reverted_own_commit_is_not_a_landing_even_while_its_branch_is_reachable(self):
        tid, = self.lanes_ready(1)
        self.hand_merge(1)
        with open(os.path.join(self.repo, "own.txt"), "w") as f:
            f.write("fix\n")
        self.git("add", "own.txt")
        self.git("commit", "-qm", f"{tid}: corrected result")
        tip = self.git("rev-parse", "HEAD")
        self.git("branch", f"foreman/{tid}", tip)
        self.forget_lane(1, tid)
        self.assertEqual(train._trunk_merged_ids(self.repo).get(tid), False)
        self.git("revert", "--no-edit", tip)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "own.txt")))
        self.assertNotIn(tid, train._trunk_merged_ids(self.repo))
        self.sweep()
        self.assertFalse(self.done(tid))
        self.git("revert", "--no-edit", "HEAD")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "own.txt")))
        self.assertEqual(train._trunk_merged_ids(self.repo).get(tid), False)

    def test_an_explicit_relanding_after_a_revert_counts_even_with_the_same_subject(self):
        tid, = self.lanes_ready(1)
        subject = f"Merge {tid}: add result"
        self.git("merge", "--no-ff", "-q", "-m", subject, "foreman/lane1")
        self.git("revert", "--no-edit", "-m", "1", "HEAD")
        self.assertNotIn(tid, train._trunk_merged_ids(self.repo))
        self.git("branch", "before-repair")
        with open(os.path.join(self.repo, "fixed.txt"), "w") as f:
            f.write("corrected result\n")
        self.git("add", "fixed.txt")
        self.git("commit", "-qm", f"{tid}: fix")
        self.git("branch", "repair")
        self.git("switch", "-q", "before-repair")
        self.git("merge", "--no-ff", "-q", "-m", subject, "repair")
        self.assertTrue(train._trunk_merged_ids(self.repo).get(tid))

    def test_a_batch_member_whose_merge_a_revert_undid_stays_open(self):  # T-13391: batch 10's reverted UI lanes
        ids = self.lanes_ready(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge branch 'foreman/{ids[0]}' into foreman/T-9999", "foreman/lane1")
        self.git("revert", "--no-edit", "-m", "1", "HEAD")  # 'Revert "Merge branch …"': the member's work is off the trunk
        self.git("commit", "--allow-empty", "-q", "-m", f"{ids[0]}: its commit is still reachable")  # and not a way back in
        self.forget_lane(1, ids[0])
        r = self.sweep()
        self.assertFalse(self.done(ids[0]), r.stdout + r.stderr)

    def test_overlapping_sweeps_claim_each_task_once_and_release_after_a_failure(self):
        tid, = self.lanes_ready(1)
        calls, nested = [], []
        p = c.find_project(self.repo)

        def finish(*args, **kw):
            calls.append(tid)
            if len(calls) == 1:
                nested.append(train.close_landed(p, self.repo, [tid]))
                raise RuntimeError("interrupted")
            return "", "closed"

        with self.in_project(), mock.patch.object(train, "_close", finish):
            closed, left = train.close_landed(p, self.repo, [tid])
            self.assertFalse(closed)
            self.assertIn("interrupted", dict(left)[tid])
            self.assertEqual(len(calls), 1)
            self.assertIn("already closing", dict(nested[0][1])[tid])
            self.assertEqual(train.close_landed(p, self.repo, [tid, tid]), ([(tid, "closed")], []))
        self.assertEqual(len(calls), 2)

    def test_laneless_closes_run_on_a_pool_not_one_after_another(self):  # T-13391: the closer was serial
        import time as _t
        from unittest import mock
        ids = [f"T-{9000 + i}" for i in range(4)]
        running, peak, lock = [0], [0], threading.Lock()

        def slow_close(p, main, tid, *a, **kw):  # a stand-in for a finish: one second each
            with lock:
                running[0] += 1
                peak[0] = max(peak[0], running[0])
            _t.sleep(1.0)
            with lock:
                running[0] -= 1
            return "", f"{tid} closed"
        with self.in_project():
            p = c.find_project(self.repo)
            t0 = _t.monotonic()
            with mock.patch.object(train, "_close", side_effect=slow_close):
                closed, hand = train.close_landed(p, self.repo, ids, workers=4)
            wall = _t.monotonic() - t0
        self.assertEqual([t for t, _ in closed], ids)
        self.assertEqual(hand, [])
        self.assertGreaterEqual(peak[0], 3, f"peak concurrency {peak[0]}")
        self.assertLess(wall, 2.5, f"4 one-second closes took {wall:.1f} s: not run on the pool")

    def test_two_overlapping_lane_finishes_keep_both_close_records(self):
        ids = self.lanes_ready(2)
        self.hand_merge(1, 2)
        start = threading.Barrier(2, timeout=15)
        seen, run = set(), train._sampo

        def finish(argv, *a, **kw):
            if "--defer-changelog" in argv and argv[2] not in seen:
                seen.add(argv[2])
                start.wait()
            return run(argv, *a, **kw)

        with mock.patch.object(train, "CLOSE_WORKERS", 2), mock.patch.object(train, "_sampo", side_effect=finish):
            got, err = self.sweep_here()
        self.assertEqual(seen, set(ids), err)
        self.assertCountEqual(got["closed"], ids, err)
        for n, tid in enumerate(ids, 1):
            self.assertTrue(self.done(tid), err)
            self.assertEqual(self.log().count(f"Lane {n} lands with one gate run ({tid})"), 1)
        self.assertEqual(self.gate_runs(), 1)
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")

    def test_lane_closes_run_on_the_pool_too_and_a_bad_worker_count_is_the_default(self):  # T-13663: 226 lane closes ran one at a time
        import os as _os
        import time as _t
        from unittest import mock
        self.assertGreater(train.CLOSE_WORKERS, 1, "the sweep and the close pass close lanes CLOSE_WORKERS at a time")
        with mock.patch.dict(_os.environ, {"FOREMAN_CLOSE_WORKERS": "3"}):
            self.assertEqual(train._close_workers(), 3)
        with mock.patch.dict(_os.environ, {"FOREMAN_CLOSE_WORKERS": "x"}):
            self.assertEqual(train._close_workers(), 4)
        with mock.patch.dict(_os.environ, {"FOREMAN_CLOSE_WORKERS": "0"}):
            self.assertEqual(train._close_workers(), 1, "0 is the serial close, never a pool of none")
        ids = [f"T-{9100 + i}" for i in range(4)]
        running, peak, lock = [0], [0], threading.Lock()

        def slow_close(p, main, tid, *a, **kw):  # a stand-in for a lane's finish: one second each
            with lock:
                running[0] += 1
                peak[0] = max(peak[0], running[0])
            _t.sleep(1.0)
            with lock:
                running[0] -= 1
            return "", f"{tid} closed"
        with self.in_project():
            p = c.find_project(self.repo)
            t0 = _t.monotonic()
            with mock.patch.object(train, "_close", side_effect=slow_close):
                closed, hand = train.close_landed(p, self.repo, ids, workers=train.CLOSE_WORKERS)
            wall = _t.monotonic() - t0
        self.assertEqual([t for t, _ in closed], ids)
        self.assertGreaterEqual(peak[0], 3, f"peak concurrency {peak[0]}")
        self.assertLess(wall, 2.5, f"4 one-second closes took {wall:.1f} s: not run on the pool")

    def test_merged_refuses_beside_an_active_main_task(self):
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        self.fm("task", "new", "Main work", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus")
        with open(self.changelog, "a") as f:  # T-4692: held only by uncommitted work in a file every close writes
            f.write("- the focused task's own line (T-9990).\n")
        r = self.sweep(check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.done(ids[0]))
        self.assertTrue(self.folder(1))

    def test_merged_reads_json_and_names_the_flag_in_its_help(self):
        ids = self.lanes_ready(1)
        self.hand_merge(1)
        got = json.loads(self.sweep("--json").stdout)
        self.assertEqual(got["closed"], ids)
        self.assertIn("--merged", self.fm("lane", "--help").stdout)

    def test_a_multi_id_lane_merge_closes_what_it_lands(self):
        ids = self.lanes_ready(3)
        r = self.fm("lane", "merge", *ids)
        for n, tid in enumerate(ids, 1):
            self.assertTrue(self.done(tid), r.stdout + r.stderr)
            self.assertFalse(self.folder(n))
            self.assertRegex(r.stdout, rf"(?m)^  closed {tid}: ")
        self.assertEqual(self.gate_runs(), 1, "the train's one gate run served all three closes")

    def test_a_multi_id_lane_merge_leaves_a_lane_it_cannot_close_for_a_hand_close(self):
        ids = self.lanes_ready(2, bare=(2,))
        self.untitle(ids[1])  # T-12816: no title line either
        r = self.fm("lane", "merge", *ids)
        self.assertTrue(self.done(ids[0]), r.stdout + r.stderr)
        self.assertFalse(self.done(ids[1]))
        self.assertTrue(self.folder(2))
        self.assertRegex(r.stdout, rf"(?m)^  hand close {ids[1]}: .*close fields")

    def test_the_hand_train_alone_still_closes_nothing(self):
        ids = self.lanes_ready(2)
        self.train(*ids)
        self.assertFalse(any(self.done(t) for t in ids), "sampo lane train lands; closing is land's and merge's")


def _stale(path, rel="wip.txt", text="work in progress\n"):
    """A real edit in a lane, its mtime at the epoch: older than any stale threshold (T-8709)."""
    full = os.path.join(path, rel)
    with open(full, "w") as f:
        f.write(text)
    os.utime(full, (0, 0))
    return full


class MergedStaleEdits(MergedHelpers):
    """T-8709 (T-8418 review findings): a merged lane whose task is done and whose only leftovers are real edits older
    than the stale threshold is archived to refs/sampo/<slug>/leftovers/<id> (byte for byte, a review task names the
    ref and its diff stat) and removed. Every other lane keeps today's refusal, with nothing archived or removed."""

    def ref(self, tid):
        return f"refs/sampo/{c.find_project(self.repo).slug}/leftovers/{tid}"

    def ref_exists(self, tid):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "--verify", "-q", self.ref(tid)],
                              capture_output=True).returncode == 0

    def show(self, tid, rel):
        return subprocess.run(["git", "-C", self.repo, "show", f"{self.ref(tid)}:{rel}"], capture_output=True).stdout

    def remove_in_process(self, tid, busy=(), status=None):
        """lanes.remove on the lane of `tid` in this process (busy: the folders a process stands in)."""
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        if status:
            b.meta["status"] = status
            c.save_brief(p, b)
        with self.in_project(), mock.patch.object(lanes, "_busy_dirs", return_value=list(busy)):
            return lanes.remove(p, c.find_brief(p, tid), self.repo)

    def test_sweep_preserves_stale_work_on_an_active_lane(self):
        ids = self.lanes_ready(2)
        path = _stale(os.path.join(self.tmp, "lane2"))
        self.hand_merge(1, 2)
        r = self.sweep()
        self.assertFalse(self.done(ids[1]), r.stdout + r.stderr)
        self.assertFalse(self.ref_exists(ids[1]))
        with open(path) as f:
            self.assertEqual(f.read(), "work in progress\n")

    def test_a_stale_leftover_is_archived_and_the_lane_goes(self):
        ids = self.lanes_ready(2)
        _stale(os.path.join(self.tmp, "lane2"))
        self.hand_merge(1, 2)
        p = c.find_project(self.repo)
        # Only a proved task awaiting its close commit is eligible for archival during the sweep.
        b = c.find_brief(p, ids[1])
        b.meta["status"] = "done"
        b.append_mark(train.PENDING_COMMIT)
        c.save_brief(p, b)
        self.assertTrue(train._commit_pending(c.find_brief(p, ids[1])))
        r = self.sweep()
        self.assertTrue(self.done(ids[1]), r.stdout + r.stderr)
        self.assertFalse(train._commit_pending(c.find_brief(p, ids[1])), r.stdout + r.stderr)
        self.assertFalse(self.folder(2), r.stdout + r.stderr)
        self.assertEqual(self.show(ids[1], "wip.txt"), b"work in progress\n", "byte for byte")
        ref = self.ref(ids[1])
        reviews = [b.render() for b in c.load_briefs(p) if b.id not in ids and ref in b.render()]
        self.assertTrue(reviews, "a review task names the ref")
        text = reviews[0]
        self.assertIn("wip.txt", text)
        self.assertIn("1 file changed", text, "and its diff stat")
        self.assertNotRegex(r.stdout + r.stderr, rf"hand close {ids[1]}")
        self.assertNotIn(ids[1], lanes.hand_close_line(c.load_briefs(p)))

    def test_a_pending_commit_sweep_keeps_ignored_strays_private_after_selection(self):
        ids = self.lanes_ready(2)
        tid = ids[1]
        lane = os.path.join(self.tmp, "lane2")
        exclude = self.git("rev-parse", "--git-path", "info/exclude")
        with open(os.path.join(self.repo, exclude), "a") as f:
            f.write("\nscratch.log\n")
        stray = _stale(lane, rel="scratch.log", text="old notes\n")
        self.hand_merge(1, 2)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["status"] = "done"
        b.append_mark(train.PENDING_COMMIT)
        c.save_brief(p, b)
        self.assertIn((tid, lane), train._merged_lanes(p, self.repo)[0])
        self.assertTrue(os.path.isfile(stray), "selection is read only")
        self.assertFalse(os.path.exists(os.path.join(p.dir, "audits", f"{tid}.stray")))
        result = self.sweep()
        self.assertFalse(self.folder(2), result.stdout + result.stderr)
        self.assertFalse(train._commit_pending(c.find_brief(p, tid)))
        self.assertFalse(self.ref_exists(tid), "ignored content never goes on a shared ref")
        with open(os.path.join(p.dir, "audits", f"{tid}.stray", "scratch.log")) as f:
            self.assertEqual(f.read(), "old notes\n")

    def test_lane_rm_archives_a_stale_leftover_of_a_done_merged_lane_too(self):
        ids = self.lanes_ready(2)
        _stale(os.path.join(self.tmp, "lane2"))
        self.hand_merge(1, 2)
        self.remove_in_process(ids[1], status="done")
        self.assertFalse(self.folder(2))
        self.assertEqual(self.show(ids[1], "wip.txt"), b"work in progress\n")

    def test_a_fresh_leftover_still_refuses_with_today_s_message(self):
        ids = self.lanes_ready(2)
        with open(os.path.join(self.tmp, "lane2", "wip.txt"), "w") as f:  # written now: not stale
            f.write("work in progress\n")
        self.hand_merge(1, 2)
        with self.assertRaisesRegex(c.PolicyError, "uncommitted work"):
            self.remove_in_process(ids[1], status="done")
        self.assertTrue(self.folder(2))
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")

    def test_a_leftover_that_looks_like_a_secret_still_refuses(self):
        ids = self.lanes_ready(2)
        _stale(os.path.join(self.tmp, "lane2"), rel=".env", text="TOKEN=x\n")
        self.hand_merge(1, 2)
        with self.assertRaisesRegex(c.PolicyError, "uncommitted work"):
            self.remove_in_process(ids[1], status="done")
        self.assertTrue(self.folder(2))
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")

    def test_a_lane_a_process_stands_in_still_refuses_with_today_s_message(self):
        ids = self.lanes_ready(2)
        lane2 = os.path.join(self.tmp, "lane2")
        _stale(lane2)
        self.hand_merge(1, 2)
        with self.assertRaisesRegex(c.PolicyError, "uncommitted work"):
            self.remove_in_process(ids[1], busy=[lane2], status="done")
        self.assertTrue(self.folder(2))
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")

    def test_a_lane_whose_task_is_not_done_still_refuses_with_today_s_message(self):
        ids = self.lanes_ready(2)
        _stale(os.path.join(self.tmp, "lane2"))
        self.hand_merge(1, 2)
        with self.assertRaisesRegex(c.PolicyError, "uncommitted work"):
            self.remove_in_process(ids[1], status="active")
        self.assertTrue(self.folder(2))
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")

    def test_a_credential_file_by_its_name_still_refuses(self):  # T-8418 review: .npmrc is no _SECRETISH name
        ids = self.lanes_ready(2)
        _stale(os.path.join(self.tmp, "lane2"), rel=".npmrc", text="//registry.example/:_authToken=x\n")
        self.hand_merge(1, 2)
        with self.assertRaisesRegex(c.PolicyError, "uncommitted work"):
            self.remove_in_process(ids[1], status="done")
        self.assertTrue(self.folder(2))
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")

    def test_a_key_under_an_innocent_name_still_refuses(self):  # T-8709 review: the archive ref is pushed with the repo
        ids = self.lanes_ready(2)
        _stale(os.path.join(self.tmp, "lane2"), rel="notes.txt", text="deploy key: AKIAQ3XJ7PLMZT2RKWBN\n")  # pragma: allowlist secret
        self.hand_merge(1, 2)
        with self.assertRaisesRegex(c.PolicyError, "uncommitted work"):
            self.remove_in_process(ids[1], status="done")
        self.assertTrue(self.folder(2))
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")

    def test_a_second_archive_keeps_the_first_commit(self):  # T-8709 review: a refused removal then a new archive
        ids = self.lanes_ready(2)
        lane = os.path.join(self.tmp, "lane2")
        _stale(lane)
        p = c.find_project(self.repo)
        b = c.find_brief(p, ids[1])
        with self.in_project():
            lanes._archive_leftovers(p, b, self.repo, lane, ["?? wip.txt"])
            first = subprocess.run(["git", "-C", self.repo, "rev-parse", self.ref(ids[1])],
                                   capture_output=True, text=True).stdout.strip()
            _stale(lane, rel="more.txt", text="second\n")
            lanes._archive_leftovers(p, b, self.repo, lane, ["?? more.txt"])
        parent = subprocess.run(["git", "-C", self.repo, "rev-parse", f"{self.ref(ids[1])}^"],
                                capture_output=True, text=True).stdout.strip()
        self.assertEqual(parent, first, "the earlier archive stays the parent")
        self.assertEqual(self.show(ids[1], "wip.txt"), b"work in progress\n")
        self.assertEqual(self.show(ids[1], "more.txt"), b"second\n")

    def test_the_sweep_keeps_a_merged_lane_whose_task_cannot_close_with_stale_edits(self):  # T-8418 review
        ids = self.lanes_ready(2, bare=(2,))  # no close fields: the close refuses, so the task stays open
        self.untitle(ids[1])  # T-12816: nor a line from its title
        _stale(os.path.join(self.tmp, "lane2"))
        self.hand_merge(1, 2)
        self.sweep(check=False)
        self.assertTrue(self.folder(2), "its task is not done: the lane and its edits stay")
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")
        self.assertFalse(self.done(ids[1]))

    def test_the_sweep_keeps_a_merged_lane_whose_task_is_in_review_with_stale_edits(self):  # T-8709 review: intent, edge
        ids = self.lanes_ready(2)
        _stale(os.path.join(self.tmp, "lane2"))
        self.hand_merge(1, 2)
        p = c.find_project(self.repo)
        b = c.find_brief(p, ids[1])
        b.meta["status"] = "review"  # not done: the sweep must not close it, and must not archive its edits
        c.save_brief(p, b)
        self.sweep(check=False)
        self.assertTrue(self.folder(2), "its task is not done: the lane and its edits stay")
        self.assertFalse(self.ref_exists(ids[1]), "nothing archived")
        self.assertFalse(self.done(ids[1]))


class RemovalRace(MergedHelpers):
    """T-8709: removal drops no file it did not check last: git refuses a file written after the last check (no --force)."""

    def test_a_file_written_after_the_last_check_is_never_deleted(self):
        ids = self.lanes_ready(2)
        lane2 = os.path.join(self.tmp, "lane2")
        with open(os.path.join(lane2, "f1.txt"), "w") as f:  # a copy of merged content: removal may drop it
            f.write("1\n")
        self.hand_merge(1, 2)
        late = os.path.join(lane2, "late.txt")
        real = lanes._git
        raced = []

        def racing(root, *a, **k):  # a write lands in the lane after removal's last check, before git removes it
            if a[:2] == ("worktree", "remove") and a[-1] == lane2 and not raced:
                raced.append(a)
                with open(late, "w") as f:
                    f.write("late\n")
            return real(root, *a, **k)
        with mock.patch.object(lanes, "_git", racing):
            self.sweep_here()
        self.assertTrue(raced, "the write landed in the race window")
        self.assertNotIn("--force", raced[0], "removal uses no --force")
        self.assertEqual(open(late).read(), "late\n", "the file written in the gap stays")
        self.assertTrue(self.folder(2), "git refused the removal: the lane stays with that file")

    def test_a_write_after_the_last_hash_and_before_the_unlink_is_never_deleted(self):  # T-8418 review: _shed's window
        ids = self.lanes_ready(2)
        lane2 = os.path.join(self.tmp, "lane2")
        f1 = os.path.join(lane2, "f1.txt")
        with open(f1, "w") as f:  # a copy of merged content: removal drops it by hand
            f.write("1\n")
        self.hand_merge(1, 2)
        real = lanes._hashes
        raced = []

        def racing(path, rels):  # the shed's own hash check is the last look before the unlink: a write lands right after it
            got = real(path, rels)
            if not raced and any(".sampo-shed" in r for r in rels):
                raced.append(rels)
                with open(f1, "w") as f:
                    f.write("late\n")
            return got
        with mock.patch.object(lanes, "_hashes", racing):
            self.sweep_here()
        self.assertTrue(raced, "the write landed in the window")
        self.assertEqual(open(f1).read(), "late\n", "the file written in the window stays")
        self.assertTrue(self.folder(2), "the lane stays: git refuses the file that came back")
        self.assertFalse(any(".sampo-shed" in n for n in os.listdir(lane2)), "no quarantined copy is left behind")


class RemovalHashes(MergedHelpers):
    """T-8418 review: removal_left hashes its candidates in one process whatever their count (hash-object --stdin-paths)."""

    def test_removal_left_hashes_in_one_process_for_1200_candidates(self):
        self.lanes_ready(1)
        lane1 = os.path.join(self.tmp, "lane1")
        for i in range(1200):
            with open(os.path.join(lane1, f"u{i}.txt"), "w") as f:
                f.write(f"{i}\n")
        self.hand_merge(1)
        real = subprocess.run
        spawned = []

        def counting(cmd, *a, **k):
            if isinstance(cmd, (list, tuple)) and "hash-object" in cmd:
                spawned.append(list(cmd))
            return real(cmd, *a, **k)
        with mock.patch.object(subprocess, "run", counting):
            lanes.removal_left(lane1, self.repo, "")  # 1200 untracked candidates, each one hashed
        self.assertLessEqual(len(spawned), 1, spawned)


class StaleHours(unittest.TestCase):
    """T-8418 review: FM_LEFTOVER_STALE_H values that would switch the freshness guard off read as the default."""

    def test_a_negative_or_not_a_number_threshold_is_the_default(self):
        for bad in ("-1", "nan", "-inf"):
            with mock.patch.dict(os.environ, {"FM_LEFTOVER_STALE_H": bad}):
                self.assertEqual(lanes._stale_s(), 24 * 3600.0, bad)
        with mock.patch.dict(os.environ, {"FM_LEFTOVER_STALE_H": "2"}):
            self.assertEqual(lanes._stale_s(), 2 * 3600.0)


class RemovalCost(MergedHelpers):
    """T-8709: a 2,000-file ignored folder costs one status line, and the candidates cost no process of their own."""

    def test_a_big_ignored_folder_costs_one_status_line_and_candidates_one_process(self):
        ids = self.lanes_ready(1)
        lane1 = os.path.join(self.tmp, "lane1")
        excl = subprocess.run(["git", "-C", lane1, "rev-parse", "--git-path", "info/exclude"],
                              capture_output=True, text=True).stdout.strip()
        with open(os.path.join(lane1, excl), "a") as f:
            f.write("build/\n")
        os.makedirs(os.path.join(lane1, "build"))
        for i in range(2000):
            open(os.path.join(lane1, "build", f"o{i}.o"), "w").close()
        for i in range(40):  # 40 untracked candidates, each one a file git must hash
            with open(os.path.join(lane1, f"u{i}.txt"), "w") as f:
                f.write(f"{i}\n")
        self.hand_merge(1)
        real = lanes._git
        calls = []

        def counting(root, *a, **k):
            calls.append(a[0] if a else "")
            return real(root, *a, **k)
        with mock.patch.object(lanes, "_git", counting):
            _left, _copies, _note, lines = lanes.removal_left(lane1, self.repo, "")
        self.assertLessEqual(calls.count("status"), 2, calls)
        self.assertLessEqual(calls.count("hash-object"), 1, calls)
        self.assertLessEqual(calls.count("ls-tree"), 1, calls)
        self.assertEqual(sum(1 for ln in lines if "build" in ln), 1, "one status line for the ignored folder")


class TrunkTreeWalk(MergedHelpers):
    """T-12301: a land asks for the trunk's tree once per lane with leftovers; the walk is kept while the trunk's HEAD
    sha is unchanged, and a trunk move walks it again (the copies it finds are the trunk's blobs at that commit)."""

    def test_failed_or_partial_tree_is_not_cached_and_walk_uses_resolved_revision(self):
        from types import SimpleNamespace
        head = "1" * 40
        resolved = SimpleNamespace(returncode=0, stdout=head)
        line = "100644 blob " + "2" * 40 + "\ta.txt"
        rows = [SimpleNamespace(returncode=rc, stdout=out) for rc, out in
                [(1, line + "\0"), (0, line), (0, line + "\0")]]
        with mock.patch.dict(lanes._TRUNK_BLOBS, {}, clear=True), mock.patch.object(
                lanes, "_git", side_effect=[resolved, rows[0], resolved, rows[1], resolved, rows[2]]) as git:
            self.assertEqual(lanes._trunk_blobs(self.repo), {})
            self.assertEqual(lanes._trunk_blobs(self.repo), {})
            self.assertEqual(lanes._trunk_blobs(self.repo), {"a.txt": "2" * 40})
            self.assertEqual(git.call_args.args[-1], head)

    def test_parallel_probes_share_the_first_trunk_walk(self):
        from concurrent.futures import ThreadPoolExecutor
        from types import SimpleNamespace

        head, blob = "1" * 40, "2" * 40
        both = threading.Barrier(2)
        walks = []
        duplicate = threading.Event()

        def git(main, verb, *args):
            if verb == "rev-parse":
                both.wait(timeout=5)
                return SimpleNamespace(returncode=0, stdout=head)
            self.assertEqual((verb, args[-1]), ("ls-tree", head))
            walks.append(head)
            if len(walks) > 1:
                duplicate.set()
            duplicate.wait(0.1)  # keep the first read in flight while its peer asks for the same tree
            return SimpleNamespace(returncode=0, stdout=f"100644 blob {blob}\ta.txt\0")

        with mock.patch.dict(lanes._TRUNK_BLOBS, {}, clear=True), mock.patch.object(lanes, "_git", git), \
                ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lanes._trunk_blobs, [self.repo] * 2))
        self.assertEqual(results, [{"a.txt": blob}] * 2)
        self.assertEqual(walks, [head])

    def test_three_lanes_walk_the_trunk_tree_once_and_a_trunk_move_walks_it_again(self):
        self.lanes_ready(1)
        lane1 = os.path.join(self.tmp, "lane1")
        with open(os.path.join(lane1, "u.txt"), "w") as f:
            f.write("leftover\n")
        self.hand_merge(1)
        real = lanes._git
        walks = []

        def counting(root, *a, **k):
            if a and a[0] == "ls-tree":
                walks.append(root)
            return real(root, *a, **k)
        lanes._TRUNK_BLOBS.clear()
        with mock.patch.object(lanes, "_git", counting):
            for _ in range(3):  # three lanes' removal checks, each with a leftover file to judge
                lanes.removal_left(lane1, self.repo, "")
        self.assertEqual(len(walks), 1, f"one trunk walk for three checks, not one per lane: {walks}")
        with open(os.path.join(self.repo, "later.txt"), "w") as f:
            f.write("on the trunk now\n")
        subprocess.run(["git", "-C", self.repo, "add", "later.txt"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "later"],
                       check=True)
        with mock.patch.object(lanes, "_git", counting):
            self.assertIn("later.txt", lanes._trunk_blobs(self.repo))
        self.assertEqual(len(walks), 2, "a moved trunk HEAD is walked again, never read from the old tree")


class PostLanding(MergedHelpers):
    def test_a_lane_with_a_commit_past_its_landed_tip_is_judged_again_not_merged_already(self):  # T-6377
        [tid] = self.lanes_ready(1)
        self.hand_merge(1)  # its work is on the trunk, its task still active
        b = self.brief(tid)
        b.meta["lane_stop"] = f"merged {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}"  # a land stamped it merged
        c.save_brief(c.find_project(self.repo), b)
        path = os.path.join(self.tmp, "lane1")
        with open(os.path.join(path, "more.txt"), "w") as f:
            f.write("more\n")
        self.git("add", "more.txt", cwd=path)
        subprocess.run(["git", "-C", path, "commit", "-qm", "more"], check=True, capture_output=True)  # after the landing
        with open(os.path.join(path, "scratch.txt"), "w") as f:  # not clean yet: the lane is not finished, so not awaiting a merge
            f.write("scratch\n")
        self.audited(tid)
        self.returned(tid, "Lane 1")
        r = self.land("--first", tid, check=False)
        self.assertNotIn("merged already", r.stderr, "a lane with a commit past its landed tip is not merged already")
        self.assertIn("landed tip is behind it", r.stderr, r.stderr)


class SummaryFinalOutcome(MergedHelpers):
    """T-6133: the land's end summary listed lanes as parked that landed later in the same land (21:25:58 'parked T-6090 /
    T-5707 / T-6048' after their closes and T-5707's merge on trunk), so the lead acted on stale parks. A lane is parked in
    the summary only when its final outcome in that land is parked."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.p = c.find_project(self.repo)

    def test_a_lane_parked_in_train_1_and_landed_in_train_2_is_not_summarised_as_parked(self):
        a, b = self.lane(1, "a.txt", when=OLD), self.lane(2, "b.txt", when=OLD)
        self.audited(a, b)
        self.returned(a, "Lane one")
        self.returned(b, "Lane two")
        real, calls = train.train, []

        def fake(p, main, ids, *args, **kw):
            calls.append(list(ids))
            if len(calls) == 1:  # train 1 leaves `a` out: its park is on record
                return {"merged": [], "left_out": [(a, "its merge turns the gates red")], "gate_runs": 0,
                        "probes": 0, "tip": "", "branch": ""}
            return real(p, main, [a, b], *args, **kw)  # train 2 lands `a` with `b`: its final outcome is landed
        with self.in_project(), mock.patch.object(train, "train", fake):
            got = train.land(self.p, self.repo, 1)
        self.assertEqual(calls, [[a], [b]], got)
        self.assertIn(a, got["landed"], got)
        self.assertNotIn(a, [t for t, _ in got["parked"]], f"a landed later in the same land: {got['parked']}")


class MergedOpen(MergedHelpers):
    def test_a_failed_checkout_head_read_never_passes_for_an_empty_or_merged_lane(self):
        tid, = self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        lane = c.find_brief(p, tid).meta["lane"]
        actual = train._git

        def failed(root, *args, **kwargs):
            if root == lane and args[:1] == ("rev-parse",) and "HEAD^{commit}" in args:
                return subprocess.CompletedProcess(args, 124, "", "unavailable")
            return actual(root, *args, **kwargs)

        with mock.patch.object(train, "_git", side_effect=failed):
            on, left, empty = train._merged_lanes(p, self.repo)
        self.assertNotIn(tid, dict(on))
        self.assertEqual(empty, [])
        self.assertIn("checkout HEAD", dict(left)[tid])

    def test_distinct_checkout_ancestry_is_still_required_and_an_unreadable_one_is_not_a_divergence(self):
        tid, = self.lanes_ready(1)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["lane_stop"] = "merged 2020-01-01T00:00:00Z"
        c.save_brief(p, b)
        actual, extra = train._git, "9" * 40

        def different(root, *args, **kwargs):
            if root == b.meta["lane"] and args[:1] == ("rev-parse",) and "HEAD^{commit}" in args:
                return subprocess.CompletedProcess(args, 0, extra, "")
            if args == ("merge-base", "--is-ancestor", extra, "HEAD"):
                return subprocess.CompletedProcess(args, status, "", "")
            return actual(root, *args, **kwargs)

        for status, expected in ((1, extra[:9]), (128, "ancestry")):
            with self.subTest(status=status), mock.patch.object(train, "_git", side_effect=different):
                on, left, empty = train._merged_lanes(p, self.repo)
                self.assertNotIn(tid, dict(on))
                self.assertEqual(empty, [])
                self.assertIn(expected, dict(left)[tid])

    def test_an_unmerged_branch_skips_the_checkout_and_an_identical_tip_needs_one_ancestry_read(self):
        tid, = self.lanes_ready(1)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["lane_stop"] = "merged 2020-01-01T00:00:00Z"
        c.save_brief(p, b)
        lane = b.meta["lane"]
        tip = self.git("rev-parse", "foreman/lane1").strip()
        actual, heads, probes = train._git, [], []

        def count(root, *args, **kwargs):
            if root == lane and args[:1] == ("rev-parse",) and "HEAD^{commit}" in args:
                heads.append(root)
            if args == ("merge-base", "--is-ancestor", tip, "HEAD"):
                probes.append(root)
            return actual(root, *args, **kwargs)

        with mock.patch.object(train, "_git", side_effect=count):
            on, left, _ = train._merged_lanes(p, self.repo)
        self.assertNotIn(tid, dict(on))
        self.assertIn(tip[:9], dict(left)[tid])
        self.assertEqual(heads, [])
        self.hand_merge(1)
        probes.clear()
        with mock.patch.object(train, "_git", side_effect=count):
            self.assertIn(tid, dict(train._merged_lanes(p, self.repo)[0]))
        self.assertEqual(heads, [lane])
        self.assertEqual(probes, [self.repo])

    def test_runner_closes_only_a_verified_laneless_backlog_item_and_retains_both_checkouts(self):
        from sampo import serve
        good, red = self.lanes_ready(2, per={1: {"ac": "test -s CHANGELOG.md"},
                                            2: {"ac": "grep -q absent_marker CHANGELOG.md"}})
        with self.in_project(), mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "1"}), \
                mock.patch.dict(serve._close_tried, {}, clear=True):
            p = c.find_project(self.repo)
            for n, tid in enumerate((good, red), 1):
                self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: Lane {n}", f"foreman/lane{n}")
                b = c.find_brief(p, tid)
                b.meta.pop("lane")
                b.meta.update(hand_close=c.now(), lane_stop="merged " + c.now())
                c.save_brief(p, b)
            for _ in range(2):
                self.assertIsNone(serve._next_runnable(p, set(), set(), retry=True))
            self.assertTrue(self.done(good), self.brief(good).section("Log"))
            self.assertFalse(self.done(red))
            self.assertIn("absent_marker", self.brief(red).section("Verification evidence"))
            self.assertTrue(self.folder(1) and self.folder(2))

    def test_merged_open_lost_metadata_checks_the_checkout_even_after_selection(self):
        tid, = self.lanes_ready(1)
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {tid}: Lane 1", "foreman/lane1")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        folder = b.meta.pop("lane")
        b.meta.update(lane_stop="merged 2020-01-01T00:00:00Z")
        c.save_brief(p, b)
        self.assertIn(tid, dict(train._merged_lanes(p, self.repo)[0]))
        git = train._git
        def unreadable_index(cwd, *args, **kwargs):
            if args[:2] == ("ls-files", "-v"):
                return subprocess.CompletedProcess([], 128, "")
            return git(cwd, *args, **kwargs)

        with mock.patch.object(train, "_git", side_effect=unreadable_index):
            self.assertIn("cannot be verified", train._sweep_wait(p, self.repo, tid, ""))
        with open(os.path.join(folder, "ANDON.md"), "w") as f:
            f.write("no recorded checkout to archive this note from")
        self.assertIn("uncommitted", train._sweep_wait(p, self.repo, tid, ""))
        os.unlink(os.path.join(folder, "ANDON.md"))
        with open(os.path.join(folder, "work"), "w") as f:
            f.write("keep me")
        self.assertIn("uncommitted", train._sweep_wait(p, self.repo, tid, ""))
        on, left, _ = train._merged_lanes(p, self.repo)
        self.assertNotIn(tid, dict(on))
        self.assertIn("uncommitted", dict(left)[tid])
        with mock.patch.object(train, "_branch_folders", return_value=None):
            self.assertIn("worktree list", train._sweep_wait(p, self.repo, tid, ""))
        self.assertTrue(os.path.isfile(os.path.join(folder, "work")))

    def test_merged_open_no_confirmed_landing_is_named_and_next_alarms(self):
        tid, = self.lanes_ready(1)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["lane_stop"] = "merged 2020-01-01T00:00:00Z"
        c.save_brief(p, b)
        self.assertIn("cannot confirm", dict(train._merged_lanes(p, self.repo)[1])[tid])
        self.assertIn(f"{tid} open over 1 h", c.next_for(p, checks=False)[2])
        b.meta.pop("lane")
        c.save_brief(p, b)
        on, left, _ = train._merged_lanes(p, self.repo)
        self.assertNotIn(tid, dict(on))
        self.assertIn("no landing", dict(left)[tid])

    def test_merged_open_alarm_bounds_age_and_excludes_big_and_closed(self):
        def brief(i, at, status="planned", target=""):
            return mock.Mock(id=f"T-{i:04}", status=status, meta=dict(lane_stop="merged " + at, landed_on=target))
        with mock.patch.object(c.time, "time", return_value=3601):
            old = "1970-01-01T00:00:00Z"
            line = c._merged_open_alarm([brief(1, old), brief(2, "1970-01-01T00:00:01Z"),
                                         brief(3, old, "done"), brief(4, old, target="big/T-1234"), brief(5, "bad")])
            self.assertIn("T-0001 open over 1 h", line)
            self.assertIn("T-0005 open after a recorded merge of unknown age", line)
            for i in (2, 3, 4):
                self.assertNotIn(f"T-{i:04}", line)


if __name__ == "__main__":
    unittest.main()
