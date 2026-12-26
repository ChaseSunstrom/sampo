"""Exercise Sampo's real receipt writer on disposable Git history the size of the December 17 backlog.

Run with python3 scripts/test_sampo_receipts.py on Linux. Commands only check the synthetic tip.
These timings measure bookkeeping, not coding throughput or the cost of Sampo's test suite.
"""
import os
import shlex
import signal
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

PLUGIN = Path(__file__).resolve().parents[1] / "plugin"
sys.path[:0] = [str(PLUGIN / "tests"), str(PLUGIN / "lib")]
from test_postmerge import PmCase  # noqa: E402
from sampo import cli, core, lanes  # noqa: E402


class ReceiptBatch(PmCase):
    records, tasks, with_extra, interrupt_at = 1343, 1244, 43, 257
    rebuilt = 0

    def history(self):
        # Each first-parent merge has its own side commit. The checks all require the final tree.
        parent, lines = self.base, []
        for i in range(1, self.records + 1):
            for branch, mark in (("work", 2 * i - 1), ("batchtrunk", 2 * i)):
                lines.extend([f"commit refs/heads/{branch}", f"mark :{mark}",
                              f"committer Test <test@example.invalid> {1700000000 + i} +0000",
                              "data 4", "test", f"from {parent}"])
                if branch == "batchtrunk":
                    lines.append(f"merge :{mark - 1}")
                lines.extend(["M 100644 inline packet", f"data {len(str(i))}", str(i), ""])
            parent = f":{2 * i}"
        subprocess.run(["git", "-C", self.repo, "fast-import", "--quiet"], check=True, text=True,
                       input="\n".join(lines + ["done", ""]), timeout=60)
        subprocess.run(["git", "-C", self.repo, "checkout", "-q", "batchtrunk"], check=True, timeout=30)
        todo = self.git("rev-list", "--reverse", "--first-parent", self.base + "..HEAD").splitlines()
        self.assertEqual(len(todo), self.records)
        return todo

    def prepare_batch(self):
        for folder in (self.repo, self.p.dir):
            self.assertTrue(Path(folder).resolve().is_relative_to(self.tmp))
        tid = self.task()
        brief = core.find_brief(self.p, tid)
        sample = brief.render()
        ids = [tid] + [f"T-{i:04d}" for i in range(2, self.tasks + 1)]
        for other in ids[1:]:
            path = Path(brief.path)
            with path.with_name(path.name.replace(tid, other)).open("x", encoding="utf-8") as f:
                f.write(sample.replace(tid, other))
        self.assertEqual(set(core._task_paths(self.p, fresh=True)), set(ids))
        todo = self.history()
        check = f">> {shlex.quote(self.mark)} && grep -qx {self.records} packet"
        self.env(FM_POSTMERGE_CMD=f"echo suite {check}")
        checks = [f"echo extra{i} {check}" for i in range(6)]
        core.update_meta(self.p, checks=checks)
        core.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "1")
        core.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), "batchtrunk")
        self.assertTrue(lanes._pm_strict_landing(self.p))
        expected = {}
        extra = set(todo[-self.with_extra:] if self.rebuilt else todo[:self.with_extra])
        for i, sha in enumerate(todo):
            expected[sha] = ids[i % len(ids)]
            lanes.pm_record(self.p, sha, expected[sha], self.repo, spawn=False,
                            behind=checks if sha in extra else None)
            if i < self.rebuilt:
                lanes.pm_set(self.p, sha, requeued=True, after_reverts=[self.base])
        return expected

    def verify_batch(self, expected):
        head = next(reversed(expected))
        for _ in range(2):  # The second pass must be idle.
            lanes.pm_run(self.p, self.repo)
            events = core.ledger_events(self.p, ["lane_verified"])
            self.assertCountEqual([(e["data"]["sha"], e["task"]) for e in events], expected.items())
            rows = lanes.pm_records(self.p)
            self.assertEqual(set(rows), set(expected))
            self.assertTrue(all(r["state"] == "green" and r.get("covered_by") == head
                                and not r.get("receipt_pending") for r in rows.values()))
            self.assertEqual(set(lanes.pm_strict_passes(self.p, self.repo)), {head})
            self.assertCountEqual(self.ran(), ["suite"] + [f"extra{i}" for i in range(6)])

    def test_one_proof_per_merge_and_one_execution_per_distinct_check(self):
        self.verify_batch(self.prepare_batch())

    @unittest.skipUnless(hasattr(os, "fork"), "requires process isolation")
    def test_exit_between_the_green_record_and_event(self):
        self.interrupted_batch()

    @unittest.skipUnless(hasattr(os, "fork"), "requires process isolation")
    def test_exit_while_more_of_the_shared_additional_checks_are_owed(self):
        self.interrupt_at = 7
        self.interrupted_batch()

    @unittest.skipUnless(hasattr(os, "fork"), "requires process isolation")
    def test_exit_inside_the_reconstructed_prefix_of_the_real_queue_shape(self):
        self.rebuilt = 870
        self.interrupted_batch()

    def interrupted_batch(self):
        expected = self.prepare_batch()
        original = cli.mutate
        attempts = 0

        def interrupt(project, tid, fn, event, *args, **kwargs):
            nonlocal attempts
            if event == "lane_verified":
                attempts += 1
                if attempts == self.interrupt_at:
                    os._exit(77)
            return original(project, tid, fn, event, *args, **kwargs)

        pid = os.fork()
        if not pid:
            signal.alarm(120)
            try:
                with mock.patch.object(cli, "mutate", side_effect=interrupt):
                    lanes.pm_run(self.p, self.repo)
            finally:
                os._exit(78)
        _, status = os.waitpid(pid, 0)
        self.assertEqual(os.waitstatus_to_exitcode(status), 77)
        self.assertEqual(len(core.ledger_events(self.p, ["lane_verified"])), self.interrupt_at - 1)
        self.assertEqual(sum(r["state"] == "green" for r in lanes.pm_records(self.p).values()), self.interrupt_at)
        self.verify_batch(expected)


if __name__ == "__main__":
    unittest.main()
