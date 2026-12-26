import json
import tempfile
import unittest
from pathlib import Path

import sampo_batches as batch


class CircularWaits(unittest.TestCase):
    def fixture(self):
        tasks = [batch.c.Brief.new(f"T-{i:04d}", "hidden title", "FIX", "S", status="planned") for i in range(7)]
        left, right, a, b, x, y, alone = tasks
        for host, members in ((left, (a, b)), (right, (x, y))):
            host.meta["batch"] = [t.id for t in members]
            for t in members:
                t.meta["batched_in"] = host.id
        a.meta["depends_on"] = [x.id]
        y.meta["depends_on"] = [b.id]
        alone.meta["depends_on"] = [left.id]
        return tasks

    def read(self, tasks):
        before = [b.render() for b in tasks]
        result = batch.inspect({b.id: b for b in tasks})
        self.assertEqual(before, [b.render() for b in tasks])
        self.assertNotIn("hidden title", json.dumps(result))
        return result

    def test_rank_external_prerequisites_by_distinct_waiters_not_paths(self):
        tasks = self.fixture()
        left, right, a, b, x, y, alone = tasks
        root, other, middle = [batch.c.Brief.new(f"T-{n:04d}", "hidden title", "FIX", "S", status="planned")
                               for n in (7, 8, 9)]
        root.meta["status"] = "blocked"
        middle.meta["depends_on"] = [root.id]
        left.meta["depends_on"] = [root.id, middle.id, other.id]
        x.meta["depends_on"] = [middle.id]
        result = self.read(tasks + [middle, other, root])
        self.assertEqual(result["outside_roots"], [
            {"id": root.id, "status": "blocked", "waiters": [left.id, right.id]},
            {"id": other.id, "status": "planned", "waiters": [left.id]}])
        middle.meta["depends_on"] = [left.id]
        self.assertEqual(self.read(tasks + [middle, other, root])["outside_roots"][1]["id"], other.id)

    def test_a_prerequisite_in_a_batch_names_the_host_and_keeps_unresolved_waits(self):
        tasks = self.fixture()
        left = tasks[0]
        host, a, b = [batch.c.Brief.new(f"T-{n:04d}", "hidden title", "FIX", "S", status="planned")
                      for n in (7, 8, 9)]
        a.meta["batched_in"] = b.meta["batched_in"] = host.id
        host.meta["batch"] = [a.id, b.id]
        left.meta["depends_on"] = [a.id]
        tasks.extend([host, a, b])
        self.assertEqual(self.read(tasks)["outside_roots"], [{"id": host.id, "status": "planned", "waiters": [left.id]}])
        b.meta["depends_on"] = [left.id]
        self.assertEqual(self.read(tasks)["outside_roots"], [])

    def test_waits_follow_a_closed_redirect_to_the_current_prerequisite(self):
        tasks = self.fixture()
        old, new = [batch.c.Brief.new(f"T-{n:04d}", "hidden title", "FIX", "S", status="planned")
                    for n in (7, 8)]
        old.meta["status"] = "dropped"
        old.set_section("Log", f"- 2026-12-17T09:45:00Z dropped: folded into {new.id}")
        tasks[0].meta["depends_on"] = [old.id]
        self.assertEqual(self.read(tasks + [old, new])["outside_roots"],
                         [{"id": new.id, "status": "planned", "waiters": [tasks[0].id]}])

    def test_preserve_reserved_batch_and_wait_for_final_verification(self):
        tasks = self.fixture()
        left, right, a, b, x, y, alone = tasks
        a.meta["lane"] = "/other"
        result = self.read(tasks)
        self.assertEqual(result["cycles"], [[left.id, right.id]])
        self.assertEqual(result["recorded_work"], [left.id])
        self.assertEqual(result["additional_holds"], {left.id: [x.id], right.id: [b.id]})
        plan = result["preview"]
        self.assertEqual(plan["separate"], [right.id])
        self.assertEqual(plan["retained_verification_steps"], 1)
        self.assertEqual(plan["open_units"], 5)
        self.assertEqual(plan["free_of_known_dependencies"], 1)
        self.assertEqual(plan["review_first"], [])
        self.assertEqual(plan["remaining_cycles"], [])

    def test_mutual_siblings_keep_joint_work_and_existing_evidence_requires_review(self):
        tasks = self.fixture()
        left, right, a, b, x, y, alone = tasks
        left.meta["base"] = right.meta["base"] = "prior"
        extra = batch.c.Brief.new("T-0999", "hidden title", "FIX", "S", status="planned")
        extra.meta.update(batched_in=left.id, depends_on=[b.id])
        left.meta["batch"].append(extra.id)
        b.meta["depends_on"] = [extra.id]
        x.meta["depends_on"] = [b.id]
        plan = self.read(tasks + [extra])["preview"]
        self.assertEqual(plan["together"], [[b.id, extra.id]])
        self.assertEqual(plan["review_first"], [left.id])
        self.assertEqual(plan["remaining_cycles"], [])

    def test_cross_batch_cycle_in_original_tasks_cannot_be_repaired_by_separating(self):
        tasks = self.fixture()
        left, right, a, b, x, y, alone = tasks
        x.meta["depends_on"] = [a.id]
        result = self.read(tasks)
        self.assertIsNone(result["preview"])
        self.assertEqual(result["unresolved"], [[a.id, x.id]])

    def test_reviews_trace_through_hosts_count_diamonds_once_and_preserve_assigned_waits(self):
        tasks = self.fixture()
        left, right, a, b, x, y, root = tasks
        root.meta["depends_on"] = []
        y.meta["depends_on"] = [root.id]
        b.meta["depends_on"] = [root.id]
        by = {t.id: t for t in tasks}
        self.assertNotIn("review", batch.inspect(by))
        result = batch.inspect(by, review=True)["review"]
        self.assertEqual(result["prerequisites"], [dict(id=root.id, status="planned", hosts=2, members=4)])
        b.meta["depends_on"] = []
        y.meta["depends_on"] = []
        right.meta["depends_on"] = [x.id]
        x.meta["builder"] = "held"
        review = batch.inspect(by, review=True)["review"]
        self.assertEqual(review["retained_member_holds"], {right.id: [x.id]})
        self.assertEqual(review["prerequisites"], [])

    def test_reviews_keep_sibling_cycles_together_and_exclude_incomplete_or_owned_groups(self):
        tasks = self.fixture()
        left, right, a, b, x, y, alone = tasks
        a.meta["depends_on"] = [b.id]
        b.meta["depends_on"] = [a.id]
        by = {t.id: t for t in tasks}
        for t in (left, a, b):
            t.meta["scope"] = ["x.py"]
            t.add_ac("private check", "python3 plugin/tests/run.py test_x")
        result = batch.inspect(by, review=True)
        self.assertEqual(result["cycles"], [])
        review = result["review"]
        self.assertEqual(review["internal_cycles"], {left.id: [[a.id, b.id]]})
        self.assertEqual(review["checks_to_compare"], {left.id: {left.id: 1, a.id: 1, b.id: 1}})
        self.assertNotIn("private check", json.dumps(review))
        for key, value in (("lane", "held"), ("status", "blocked"), ("depends_on", ["T-9999"]), ("scope", [])):
            old = dict(a.meta)
            a.meta[key] = value
            self.assertEqual(batch.inspect(by, review=True)["review"]["checks_to_compare"], {})
            a.meta.clear()
            a.meta.update(old)
        b.add_ac("manual")
        self.assertEqual(batch.inspect(by, review=True)["review"]["checks_to_compare"], {})

    def test_no_circular_wait_after_dependency_completes(self):
        tasks = self.fixture()
        tasks[4].meta["status"] = "done"
        result = self.read(tasks)
        self.assertIsNone(result["preview"])
        self.assertEqual(result["cycles"], [])

    def test_partial_files_and_ownership_mismatches_do_not_report_clean(self):
        with tempfile.TemporaryDirectory() as d:
            tasks = self.fixture()
            for item in tasks:
                (Path(d) / (item.id + "-item.md")).write_text(item.render())
            self.assertEqual(batch.snapshot(Path(d)), self.read(tasks))
            (Path(d) / "T-0002-item.md").unlink()
            self.assertIsNone(batch.snapshot(Path(d)))
            (Path(d) / "T-0002-item.md").symlink_to("T-0001-item.md")
            self.assertIsNone(batch.snapshot(Path(d)))


class InterruptedWorkflow(unittest.TestCase):
    def archive(self):
        def lane(index, host):
            return {"label": f"w3-{index:02}", "host": host, "lane": "/private/work",
                    "members": [host]}

        return {"status": "killed", "agentCount": 2, "totalTokens": 71, "totalToolCalls": 8,
                "args": [lane(i, f"T-{i:04}") for i in range(1, 4)],
                "logs": ["w3-01 T-0001: 1 built of 1", "private error"],
                "workflowProgress": [{"type": "workflow_phase"},
                                     {"type": "workflow_agent", "label": "w3-01 T-0001", "state": "done",
                                      "tokens": 30, "toolCalls": 5, "promptPreview": "private prompt"},
                                     {"type": "workflow_agent", "label": "w3-02 T-0002", "state": "progress",
                                      "tokens": 41, "toolCalls": 3, "lastToolSummary": "private path"}]}

    def test_returns_are_not_verification_and_aborted_work_is_not_all_failed(self):
        doc = batch.workflow_report([self.archive()])
        self.assertNotIn("private", json.dumps(doc))
        self.assertEqual((doc["tokens"], doc["tool_calls"]), (71, 8))
        self.assertEqual([x["outcome"] for x in doc["lanes"]], ["returned", "interrupted", "no_start"])
        self.assertEqual([x["claimed"] for x in doc["lanes"]], [1, None, None])

    def test_missing_progress_or_overlapping_ownership_never_suggests_skipping_a_lane(self):
        for key in ("count", "progress", "duplicate", "label", "member", "run", "status"):
            a = self.archive()
            if key == "count":
                a["agentCount"] += 1
            elif key == "progress":
                a["workflowProgress"].pop()
            elif key == "duplicate":
                a["workflowProgress"][2] = a["workflowProgress"][1]
            elif key == "label":
                a["workflowProgress"][2]["label"] = "w3-02 T-0003"
            elif key == "member":
                a["args"][2]["members"].append("T-0001")
            elif key == "status":
                a["status"] = "running"
            with self.subTest(key=key), self.assertRaises(ValueError):
                batch.workflow_report([a, a] if key == "run" else [a])

    def test_report_counts_outside_the_actual_manifest_are_disputed(self):
        a = self.archive()
        a["logs"][0] = "w3-01 T-0001: 1 built of 2"
        got = batch.workflow_report([a])["lanes"][0]
        self.assertEqual((got["outcome"], got["claimed"]), ("disputed", None))

    def test_archive_reads_are_bounded_regular_files(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "record.json"
            path.write_text(json.dumps(self.archive()))
            self.assertEqual(batch.read_archive(path)["agentCount"], 2)
            with self.assertRaises(ValueError):
                batch.read_archive(path, limit=50)
            link = path.with_name("link")
            link.symlink_to(path)
            with self.assertRaises(OSError):
                batch.read_archive(link)
