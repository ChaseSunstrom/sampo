import json
import unittest

from sampo_pipeline import collect, models


class LookupRate(unittest.TestCase):
    def test_count_commands_once_per_distinct_tool_call_and_emit_only_totals(self):
        from sampo_pipeline import lookups
        def row(i, command, when=1, tool="Bash"):
            return {"type": "assistant", "timestamp": f"2026-12-14T0{when}:00:00.000Z", "message": {
                "id": f"msg{i}", "content": [{"type": "tool_use", "name": tool, "id": f"call{i}",
                                               "input": {"command": command}}]}}
        e = row(1, 'sampo task plan --help && fm which "private thing"; sampo next')
        entries = [("main", e), ("resume", e), ("main", row(2, "sampo next", tool="Read")),
                   ("other", row(3, "sampo help", 2)), ("older", row(4, "sampo help", 0)),
                   ("dir/subagents/run", row(5, 'echo "example; sampo private --help"\nfm lane -h')),
                   ("dir/subagents/run2", row(6, "sampo task log T-1 'run --help later'")),
                   ("main", row(7, "sampo private --help")), ("main", {"type": "user"})]
        got = lookups(entries, "2026-12-14T01:00:00Z", "2026-12-14T02:00:00Z")
        self.assertEqual(got["main"]["commands"], 4)
        self.assertEqual(got["main"]["lookups"], 3)
        self.assertEqual(got["main"]["sessions"], 1)
        self.assertEqual(got["sub"]["commands"], 2)
        self.assertEqual(got["sub"]["per_session"], 0.5)
        self.assertEqual(got["sub"]["with_lookups"], 1)
        self.assertNotIn("private", json.dumps(got))
        self.assertIsNone(lookups([], "a", "b")["sub"]["per_session"])


class FileReplay(unittest.TestCase):
    def test_local_window_counts_only_paths_in_the_model_input(self):
        from collections import Counter
        from sampo_pipeline import core, local_window
        b = core.Brief.new("T-1000", "Review src/module88.ts", "FIX", "S")
        report = Counter()
        paths = [f"src/module{i}.ts" for i in range(900)]
        local_window(report, b, paths, {paths[5], paths[88]})
        self.assertEqual(report["local_compared"], 1)
        self.assertEqual(report["prefix_hits"], 1)
        self.assertEqual(report["named_hits"], 2)
        self.assertEqual(report["named_complete"], 1)
        self.assertGreater(report["local_added_estimate"], 0)


class LandingReplay(unittest.TestCase):
    def event(self, clock, name, **data):
        return dict(event="lane_train_" + name, ts=f"2026-12-12T{clock}Z", data=data)

    def test_only_dated_stops_are_replayed_and_mirrored_summaries_are_ignored(self):
        from sampo_pipeline import land_stops
        cut = ("the merged batch's repo-shape run did not pass, nothing landed: its repo-shape run "
               "was cut (no verdict) at SAMPO_SHAPE_BATCH_WALL_S=1800 s")
        base = ("the repo-shape run of the base aabbccdde has no verdict (cut at "
                "SAMPO_SHAPE_BATCH_WALL_S=1800 s, or its tree would not build)")
        history = [self.event("15:00:00", "dependents", wall=7.2, width=16),
                   self.event("15:30:00", "step", step="batch", seconds=1770, waited_s=23, lanes=3),
                   self.event("15:30:12", "shape_unrun", secs=0),
                   self.event("16:00:00", "dependents", wall=8, width=16),
                   self.event("16:45:00", "step", step="batch", seconds=2660, waited_s=400, lanes=4),
                   self.event("16:59:57", "step", step="extras", seconds=880, waited_s=600, lanes=4),
                   self.event("17:03:00", "shape_unrun", secs=0)]
        log = ["09:30:13 sampo lane land: stopped: " + cut, "09:49:31 Stopped: " + cut,
               "11:03:24 sampo lane land: stopped: " + base, "11:44:00 sampo lane land: stopped: " + cut]
        log[2] += " private detail"
        result = land_stops(history, log)
        self.assertEqual(result["stops"], 2)
        rows = result["attempts"]
        self.assertEqual([r["reason"] for r in rows], ["batch_cut", "base_missing"])
        self.assertEqual([r["stop_line"] for r in rows], [1, 3])
        self.assertTrue(all(r["scheduler_refused"] for r in rows))
        self.assertEqual(rows[0]["seconds"], {"batch": 1770})
        self.assertEqual(rows[1]["seconds"], {"batch": 2660, "extras": 880})
        self.assertEqual(rows[1]["waited_s"], {"batch": 400, "extras": 600})
        self.assertEqual(rows[1]["dependency_s"], 8)
        self.assertNotIn("private", str(result))
        self.assertEqual(land_stops(history, [log[0], log[0]])["stops"], 0)

    def test_incomplete_and_ambiguous_timing_is_never_attributed(self):
        from sampo_pipeline import land_stops
        line = ("09:00:00 sampo lane land: stopped: the merged batch's repo-shape run did not pass, "
                "nothing landed: its repo-shape run was cut (no verdict) at SAMPO_SHAPE_BATCH_WALL_S=1800 s")
        step = self.event("14:59:59", "step", step="batch", lanes=1, seconds=1790, waited_s=0)
        end = self.event("15:00:00", "shape_unrun")
        for events in ([step], [end], [step, end, end], [step, step, end],
                       [step, self.event("14:59:59", "dependents"), end],
                       [self.event("14:59:59", "step", step="batch", seconds=float("nan")), end]):
            self.assertEqual(land_stops(events, [line])["stops"], 0)


class Pipeline(unittest.TestCase):
    def test_missing_route_and_repeated_refusals_stay_visible(self):
        refusal = {"event": "plan_refused", "task": "T-1", "data": {"refused": "private task details"}}
        overview, events, touched = collect([refusal] * 8 + [
            {"event": "run_lane", "task": "T-1"}, {"event": "gate_refused", "task": "T-1", "data": {"gate": "close:audit"}},
            {"event": "run_route", "task": "T-2", "data": {"model": "haiku"}},
            {"event": "finding", "task": "T-1", "data": {"severity": "HIGH", "text": "— shifted",
                                                          "fix": "private task details", "verdict": "reported"}}])
        self.assertEqual(overview["beyond_three"], 5)
        self.assertEqual(overview["gate_count"], 1)
        self.assertEqual(overview["findings"]["high"], 1)
        self.assertEqual(models.queue_funnel(events)["launches"], {"unknown": 1})
        self.assertEqual(touched, {"T-1": set()})
        self.assertNotIn("private task details", json.dumps([overview, events]))

    def test_serial_attempts_join_the_queue_without_inventing_lanes(self):
        from sampo_flow import counts
        start = dict(event="run_serial", task="T-7", data=dict(model="haiku"), ts="now")
        end = dict(event="run_session", task="T-7", data={"exit": 1})
        _, queue, paths = collect([start, end, start])
        self.assertEqual(models.queue_funnel(queue)["launches"], {"haiku": 2})
        self.assertEqual(paths, {"T-7": set()})
        view = counts([start, end, start])
        self.assertEqual(view["launches"], 2)
        self.assertEqual(view["launch_cohort"]["started"], 1)
        self.assertIn("T-7", view["unmatched_launches"])

    def test_file_selection_denominator(self):
        edit = {"event": "touched", "task": "T-1", "data": {"tool": "Edit", "file": "/lane/plugin/lib/a.py"}}
        _, _, paths = collect([edit, {"event": "run_lane", "task": "T-1"}, edit, edit,
                               dict(edit, data={"tool": "Bash", "file": "plugin/b.py"}),
                               dict(edit, task="T-2")])
        self.assertEqual(paths, {"T-1": {"plugin/lib/a.py"}})

    def test_escalation_report_only_retains_safe_fields_and_joins_batch_landing(self):
        events = [{"event": "pilot_escalate", "task": "T-1", "data": dict(
            reason="private comment", code="run_failed", digest="12abcdf45109")},
            {"event": "pilot_escalate", "task": "T-2", "data": {}},
            {"event": "lane_landed", "data": {"tasks": ["T-3", "T-1"], "tip": "abc"}},
            {"event": "pilot_exception", "task": "T-2"}]
        stats, _, _ = collect(events, details=True)
        self.assertEqual(stats["escalation_outcomes"], {"landed": 1, "exception": 1})
        self.assertEqual(stats["escalations"][0], dict(task="T-1", code="run_failed",
                                                        digest="12abcdf45109", outcome="landed"))
        self.assertNotIn("private comment", json.dumps(stats))


class SmithEvidence(unittest.TestCase):
    def test_windowed_counts_ignore_duplicate_messages_and_keep_paths_and_content_private(self):
        import tempfile
        from pathlib import Path
        from sampo_pipeline import smith_evidence
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            err = dict(ts=1, event="verify", exit=4, output="private/.lock: permission denied", label="before")
            records = [dict(err, ts=0), err, dict(err, event="say"), dict(err, exit=1),
                       dict(err, ts=2, exit=0), dict(err, ts=3, exit=4, output="test failure"),
                       dict(err, ts=3, event="blocked", reason="fm code: no matching evidence for criterion 1"),
                       dict(err, ts=4)]
            body = "\n".join(json.dumps(r) for r in records) + '\n{"cut":'
            (d / "T-100.events.jsonl").write_text(body)
            (d / "T-100.jsonl").write_text(body)
            summary = smith_evidence(d, "1970-01-01T00:00:01Z", "1970-01-01T00:00:04Z")
            self.assertEqual(summary["checks"], 4)
            self.assertEqual(summary["passes"], 1)
            self.assertEqual(summary["lock_denied"], 1)
            self.assertEqual(summary["affected_tasks"], 1)
            self.assertEqual(summary["missing_receipt_blocks"], 1)
            self.assertNotIn("private", str(summary))
