import unittest

from sampo_trial import mismatch_report


class ShortBatchEvidence(unittest.TestCase):
    """T-14556: a short batch names its missing tasks and keeps their events before the fixture is cleaned up."""

    EVENTS = [
        {"event": "task_new", "task": "T-0001", "ts": "t1"},
        {"event": "run_lane", "task": "T-0001", "ts": "t2", "data": {"slot": 1}},
        {"event": "run_session", "task": "T-0001", "ts": "t3", "data": {"exit": 0, "elapsed_ms": 5}},
        {"event": "run_lane", "task": "T-0002", "ts": "t4"},
        {"event": "run_refused", "ts": "t5", "data": {"reason": "lock held by 12"}},
        {"event": "task_block", "task": "T-0002", "ts": "t6", "data": {"reason": "x" * 500}},
        {"event": "run_session", "task": "T-0003", "ts": "t7", "data": {"stop": "timeout"}},
        {"event": "run_session", "task": "T-0005", "ts": "t8", "data": {"exit": 3}},
    ]

    def test_missing_sessions_are_named_with_their_events_and_the_run_level_events(self):
        r = mismatch_report(self.EVENTS, ["T-0001", "T-0002", "T-0003", "T-0004"])
        self.assertEqual((r["requested"], r["launches"], r["sessions"]), (4, 2, 3))
        self.assertEqual(r["missing_session"], ["T-0002", "T-0004"])
        self.assertEqual(r["never_launched"], ["T-0003", "T-0004"])
        self.assertEqual(r["unmatched_launches"], ["T-0002"])
        self.assertEqual(r["unrequested"], ["T-0005"])
        self.assertEqual(r["session_exits"], {"exit 0": 1, "stop timeout": 1, "exit 3": 1})
        self.assertEqual(r["last_blocks"], {"T-0002": "task_block"})
        self.assertEqual(r["event_kinds"]["run_lane"], 2)
        self.assertEqual([e["event"] for e in r["missing_events"]["T-0002"]], ["run_lane", "task_block"])
        self.assertEqual(r["missing_events"]["T-0004"], [])
        self.assertEqual(r["run_events"], [{"event": "run_refused", "ts": "t5", "data": {"reason": "lock held by 12"}}])

    def test_kept_text_is_bounded(self):
        r = mismatch_report(self.EVENTS + [{"event": "run_tick", "ts": str(i)} for i in range(500)],
                            ["T-0002"], max_text=40, max_events=10)
        reason = r["missing_events"]["T-0002"][1]["data"]["reason"]
        self.assertLessEqual(len(reason), 41)
        self.assertEqual(len(r["run_events"]), 10)
        self.assertEqual(r["run_events"][-1]["ts"], "499", "the latest run-level events are the ones kept")

    def test_a_restart_needs_its_own_session_result(self):
        r = mismatch_report(self.EVENTS[:3] + [self.EVENTS[1]], ["T-0001"])
        self.assertEqual(r["unmatched_launches"], ["T-0001"])
        self.assertEqual(r["missing_session"], ["T-0001"])
        self.assertEqual(r["missing_events"]["T-0001"][-1]["event"], "run_lane")

    def test_interrupted_ledgers_survive_cleanup_and_concurrent_reports_stay_separate(self):
        import json
        from pathlib import Path
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from sampo_trial import Trial

        with tempfile.TemporaryDirectory() as tmp:
            project = SimpleNamespace(dir=tmp)
            ledger = Path(tmp, "ledger.jsonl")
            raw = b'{"event":"run_lane","task":"T-0001"}\n{}\n{"event":"run_session","task":"T-0001","data":42}\n{"event":"partial\xff'
            ledger.write_bytes(raw)
            Path(tmp, "link.log").symlink_to(ledger)
            before = Trial()
            before.evidence = str(Path(tmp, "kept"))
            with mock.patch("sampo_trial.time.strftime", return_value="same-second"):
                for i in range(2):
                    run = SimpleNamespace(returncode=1, stdout="", stderr=f"cut {i}")
                    before.keep_evidence(project, ["T-0001"], run)
            ledger.unlink()
            folders = list(Path(before.evidence).iterdir())
            self.assertEqual(len(folders), 2)
            tails = []
            for folder in folders:
                self.assertEqual(folder.stat().st_mode & 0o077, 0)
                self.assertEqual((folder / "ledger.jsonl").read_bytes(), raw)
                self.assertFalse((folder / "link.log").exists())
                report = json.loads((folder / "report.json").read_bytes())
                self.assertEqual(report["malformed_lines"], 3)
                self.assertEqual(report["launches"], 1)
                self.assertEqual(report["missing_session"], ["T-0001"])
                self.assertEqual(report["run_exit"], 1)
                tails.append(report["run_stderr_tail"])
            self.assertCountEqual(tails, ["cut 0", "cut 1"])

    def test_a_full_batch_reports_nothing_missing(self):
        events = [e for i in (1, 2) for e in ({"event": "run_lane", "task": f"T-000{i}", "ts": "a"},
                                               {"event": "run_session", "task": f"T-000{i}", "ts": "b",
                                                "data": {"exit": 0}})]
        r = mismatch_report(events, ["T-0001", "T-0002"])
        self.assertEqual((r["missing_session"], r["never_launched"], r["unmatched_launches"]), ([], [], []))


if __name__ == "__main__":
    unittest.main()
