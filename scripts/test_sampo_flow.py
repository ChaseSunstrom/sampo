import unittest

from sampo_flow import counts


class RunnerObservation(unittest.TestCase):
    def test_idle_holds_are_visible_only_for_current_tasks_and_matching_launcher(self):
        import json
        import os
        import pathlib
        import tempfile
        from types import SimpleNamespace
        from sampo import core, lanes
        from sampo_flow import idle_holds
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            path = folder / "idle_start.json"
            fm = os.path.join(core.PLUGIN_ROOT, "bin", "fm")
            key = lanes._idle_launch_key(SimpleNamespace(root=tmp), fm)
            tasks = {"T-1", "T-2", "T-3", "T-4", "T-5", "private"}
            self.assertEqual(idle_holds(folder, tmp, tasks), {})
            row = dict(count=3, errno=13, times=[], launch=key, text="private")
            records = {"T-1": row, "T-2": dict(row, count=2), "T-3": dict(row, launch="old"),
                       "T-4": dict(row, errno="private"), "T-5": dict(row, count=True),
                       "T-6": row, "private": row}
            saved = json.dumps(dict(failed=records))
            path.write_text(saved)
            got = idle_holds(folder, tmp, tasks)
            self.assertEqual(got, {"T-1": {"errno": 13, "count": 3}, "T-4": {"errno": None, "count": 3}})
            self.assertEqual(path.read_text(), saved)
            self.assertEqual(idle_holds(folder, tmp + "/other", tasks), {})
            for bad in ("{", "[]", '{"failed":"private"}'):
                path.write_text(bad)
                self.assertIsNone(idle_holds(folder, tmp, tasks))
            path.unlink()
            path.symlink_to(folder / "absent")
            self.assertIsNone(idle_holds(folder, tmp, tasks))

    def test_idle_holds_follow_the_one_time_resource_cooldown(self):
        import errno
        import json
        import os
        import pathlib
        import tempfile
        from types import SimpleNamespace
        from sampo import core, lanes
        from sampo_flow import idle_holds
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            key = lanes._idle_launch_key(SimpleNamespace(root=tmp), os.path.join(core.PLUGIN_ROOT, "bin", "fm"))
            row = dict(count=3, errno=errno.EMFILE, times=[100, 160, 220], launch=key)
            rows = {"T-1": row, "T-2": dict(row, probe_spent=True), "T-3": dict(row, errno=errno.ENFILE, times=[])}
            (folder / "idle_start.json").write_text(json.dumps(dict(failed=rows)))
            self.assertEqual(set(idle_holds(folder, tmp, rows, now=3819)), {"T-1", "T-2"})
            self.assertEqual(set(idle_holds(folder, tmp, rows, now=3820)), {"T-2"})

    def test_absent_and_malformed_snapshots_cannot_break_status(self):
        import pathlib
        import tempfile
        from sampo_flow import observe_runner
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            self.assertEqual(observe_runner(root, root)["runner_status"], "absent")
            for data in ("{", "null", "[]", '{"pid":-5}', '{"pid":true}', '{"pid":12,"live":1}'):
                (root / "run.state.json").write_text(data)
                self.assertFalse(observe_runner(root, root)["runner"])

    def test_reboot_reuse_stop_and_zombie_are_distinct_from_an_active_runner(self):
        import json
        import pathlib
        import tempfile
        from sampo_flow import observe_runner
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "123").mkdir()
            for field in ("queue_start", "run_start"):
                snapshot = dict(pid=123, live=2, cap=20, finished=1, **{field: 42})
                (root / "run.state.json").write_text(json.dumps(snapshot))
                for value, state in ((None, "stale"), ("S 41", "stale"), ("Z 42", "stale"),
                                     ("T 42", "paused"), ("S 42", "running")):
                    stat = root / "123/stat"
                    if value:
                        status, ticks = value.split()
                        stat.write_text("123 (test) name) " + status + " " + "0 " * 18 + ticks)
                    else:
                        stat.unlink(missing_ok=True)
                    measured = observe_runner(root, root)
                    self.assertEqual(measured["runner_status"], state)
                    self.assertEqual(measured["last_run"], snapshot)
                    self.assertEqual(bool(measured["runner"]), state == "running")


class ReviewRounds(unittest.TestCase):
    @staticmethod
    def reviewed():
        attempt = dict(phase="read_retry", input=2, output=3, cache_read=10, cache_creation=5,
                       usd=0.1, missing_tokens=False, read_evidence_bytes=27)
        calls = [dict(attempt, phase="initial"), attempt, dict(attempt, usd=0, read_evidence_bytes=0),
                 dict(attempt, phase="permission"), dict(attempt, phase="repair")]
        return dict(event="review_cost", task="T-1", ts="2026-12-20T10:00:00Z",
                    data=dict(model="haiku", tier="M", lenses=["intent", "edge", "operator"], calls=calls,
                              input=10, output=15, cache_read=50, cache_creation=25, usd=0.4,
                              per_lens={"intent": {"input": 2}}, missing_token_calls=0))

    def test_legacy_read_retries_preserve_measured_components_and_unknown_totals(self):
        from sampo_flow import review_rounds
        event = self.reviewed()
        old = dict(event, data=dict(model="haiku", tier="M", lenses=["intent"], input=100, output=11,
                                    cache_read=90, cache_creation=2, usd=0.7, calls=[
                                        dict(phase="read_retry", output=11, cache_read=90, cache_creation=2)]))
        for observation in (counts([event, old])["review_log"], review_rounds([event, old])):
            row = observation["read_retry"]
            self.assertEqual((row["calls"], row["missing_token_calls"], row["unpriced_calls"]), (3, 1, 1))
            self.assertEqual((row["with_evidence"], row["hint_only"], row["unknown_evidence"]), (1, 1, 1))
            self.assertEqual(row["measured_evidence_bytes"], 27)
            self.assertEqual(row["cache_read"], 110)
            self.assertEqual((row["partial_token_calls"], row["observed_tokens"]), (1, 143))
            self.assertEqual(row["measured_tokens"], 40, "complete receipts only")
            self.assertEqual(observation["attempts"]["observed_tokens"], 203)
            self.assertIsNone(row["input"], "never infer the input from the lens or run total")
            self.assertIsNone(row["tokens"])
            self.assertIsNone(row["usd"])
            self.assertIsNone(row["evidence_bytes"])
            self.assertEqual(row["reported_usd"], 0.1)
        self.assertEqual(counts([event, old])["review_log"]["tokens"], 303)

    def test_missing_and_malformed_attempts_cannot_masquerade_as_free_or_complete(self):
        import json
        from sampo_flow import review_rounds
        event = self.reviewed()
        call = event["data"]["calls"][1]
        event["data"].update(calls=[dict(call, usd=None, missing_tokens=True, read_evidence_bytes=-1),
                                    dict(call, input=True, usd=float("nan"), read_evidence_bytes=False),
                                    dict(call, phase="unknown", private="omit me"), "omit me"],
                             usd=None, missing_token_calls=1)
        old = dict(event, data=dict(model="haiku", tier="M", output=2))
        clipped = dict(event, data=dict(model="haiku", tier="M", calls=[call], calls_n=3))
        for result in (counts([event, old, clipped])["review_log"], review_rounds([event, old, clipped])):
            self.assertEqual(result["incomplete_call_runs"], 3)
            r = result["read_retry"]
            self.assertEqual((r["calls"], r["missing_token_calls"], r["unpriced_calls"]), (3, 2, 2))
            self.assertEqual((r["hint_only"], r["unknown_evidence"]), (0, 2))
            self.assertEqual((r["partial_token_calls"], r["observed_tokens"]), (1, 38))
            self.assertIsNone(r["tokens"])
            self.assertIsNone(r["usd"])
            self.assertNotIn("omit me", json.dumps(result, allow_nan=False))
        partial = counts([event])["review_log"]
        self.assertEqual(partial["missing_tokens"], 1)
        self.assertIsNone(partial["reported_usd"])

    def test_a_retry_without_metered_components_has_no_observed_token_subtotal(self):
        from sampo_flow import review_rounds
        event = self.reviewed()
        event["data"]["calls"] = [dict(phase="read_retry", cache_read=0, output=0, cache_creation=0)]
        for result in (counts([event])["review_log"], review_rounds([event])):
            retry = result["read_retry"]
            self.assertEqual((retry["partial_token_calls"], retry["missing_token_calls"]), (0, 1))
            self.assertIsNone(retry["observed_tokens"])
            self.assertIsNone(retry["tokens"])

    def test_incomplete_call_lists_do_not_imply_zero_retries_or_free_reviews(self):
        from sampo_flow import review_rounds
        for data in (dict(calls=[], input=15), dict(calls=[], usd=0.5),
                     dict(lenses=["intent", "edge"], calls=[self.reviewed()["data"]["calls"][0]])):
            with self.subTest(data=data):
                event = dict(event="review_cost", task="T-1", data=dict(data, model="haiku", tier="M"))
                result = review_rounds([event])
                self.assertEqual(result["incomplete_call_runs"], 1)
                self.assertIsNone(result["read_retry"]["tokens"])
                self.assertIsNone(result["read_retry"]["usd"])
                self.assertIsNone(result["attempts"]["input"])

    def test_review_command_and_full_report_bill_each_child_once_without_echoing_text(self):
        import json
        import subprocess
        import sys
        from pathlib import Path
        from tempfile import TemporaryDirectory
        event = self.reviewed()
        event["data"]["calls"][1]["prompt"] = "not-for-output"
        with TemporaryDirectory() as root:
            state = Path(root, "state")
            project = state / "projects" / "foreman-4a056f"
            (project / "tasks").mkdir(parents=True)
            for kind in ("open", "active"):
                (project / f"briefs-{kind}.json").write_text('{"e":{}}')
            (project / "ledger.jsonl").write_text(json.dumps(event) + "\n")
            spend = dict(ts=event["ts"], project=project.name, tokens=777)
            (state / "spend.jsonl").write_text(json.dumps(spend) + "\n")
            script = Path(__file__).resolve().with_name("sampo_flow.py")
            for option in ([], ["--review-rounds"]):
                result = subprocess.run([sys.executable, "-BI", str(script), "--start", "2026-12-20",
                                         "--end", "2026-12-21", *option], cwd=root, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("not-for-output", result.stdout)
                report = json.loads(result.stdout)
                if not option:
                    self.assertEqual((report["spend"]["rows"], report["spend"]["tokens"]), (1, 777))
                    report = report["review_log"]
                    self.assertEqual(report["tokens"], 100)
                self.assertEqual(report["incomplete_call_runs"], 0)
                total, retry = report["attempts"], report["read_retry"]
                self.assertEqual((total["calls"], total["tokens"], total["usd"]), (5, 100, 0.4))
                self.assertEqual((retry["calls"], retry["tokens"], retry["usd"]), (2, 40, 0.1))
                self.assertEqual([retry[k] for k in ("input", "output", "cache_read", "cache_creation")], [4, 6, 20, 10])
                self.assertEqual((retry["with_evidence"], retry["hint_only"], retry["evidence_bytes"]), (1, 1, 27))
                self.assertEqual((retry["unpriced_calls"], retry["missing_token_calls"]), (0, 0))

    def test_old_aggregates_never_turn_into_inferred_truncations_or_attempts(self):
        from sampo_flow import review_rounds
        events = [dict(event="review_cost", task="t", data=dict(model="haiku", lenses=["a", "b"], output=18000,
                                                                cache_creation=20, cache_read=180)),
                  dict(event="pilot_review", task="t", data={"class": "M/FIX"}),
                  dict(event="pilot_escalate", task="t", data={"from": "haiku", "to": "sonnet", "code": "run_failed"})]
        r = review_rounds(events)
        self.assertEqual(r["legacy_runs"], 1)
        self.assertEqual(r["by_lens_count"][2]["cache_read"], 180)
        self.assertEqual(r["escalations"], 1)
        self.assertEqual(r["phases"], {})
        self.assertIsNone(r["explicit_cuts"])
        events.append(dict(event="pilot_review", task="t", data={"class": "L/FIX"}))
        self.assertEqual(review_rounds(events)["runs"], 0)

    def test_exact_tier_wins_and_only_observed_stops_count(self):
        from sampo_flow import review_rounds
        data = dict(model="haiku", tier="M", lenses=["edge"], calls=[
            dict(phase="initial", cut=True), dict(phase="repair", cut=None), dict(phase="permission", cut=False)])
        events = [dict(event="review_cost", task="t", data=data),
                  dict(event="review_cost", task="t", data=dict(data, tier="S")),
                  dict(event="review_cost", task="u", data=dict(data, model="sonnet"))]
        r = review_rounds(events)
        self.assertEqual((r["runs"], r["measured_stops"], r["explicit_cuts"]), (1, 2, 1))
        self.assertEqual(r["phases"], {"initial": 1, "repair": 1, "permission": 1})


class CacheGeneration(unittest.TestCase):
    def test_isolated_batch_view_loads_its_own_helper_from_a_separate_state_snapshot(self):
        import json
        import subprocess
        import sys
        from pathlib import Path
        from tempfile import TemporaryDirectory
        script = Path(__file__).resolve().with_name("sampo_flow.py")
        with TemporaryDirectory() as root:
            state = Path(root, "state")
            project = state / "projects" / "foreman-4a056f"
            tasks = project / "tasks"
            tasks.mkdir(parents=True)
            (project / "ledger.jsonl").touch()
            (state / "spend.jsonl").touch()
            (state / "events.jsonl").touch()
            for kind in ("open", "active"):
                (project / f"briefs-{kind}.json").write_text('{"e":{}}')
            (tasks / "T-0011-one.md").write_text("---\nid: T-0011\nstatus: planned\n---\n# One\n")
            Path(root, "sampo_batches.py").write_text("raise AssertionError('imported snapshot code')")
            result = subprocess.run([sys.executable, "-BI", str(script), "--batches", "--start", "2026-12-20T00:00:00Z",
                                     "--end", "2026-12-21T00:00:00Z"], cwd=root, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["batches_now"]["open_units"], 1)

    def test_read_legacy_snapshots_and_prefer_current_metadata(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from sampo import core
        from sampo_flow import brief_cache

        with TemporaryDirectory() as root:
            folder = Path(root)
            for kind, name in (("open", core.BRIEF_OPEN), ("active", core.BRIEF_ACTIVE)):
                old = folder / f"briefs-{kind}.json"
                old.write_bytes(b"old")
                self.assertEqual(brief_cache(folder, kind), old)
                (folder / name).write_bytes(b"new")
                old.write_bytes(b"old again")
                self.assertEqual(brief_cache(folder, kind).read_bytes(), b"new")


class InboxReview(unittest.TestCase):
    def test_only_an_explicit_change_on_an_integrated_revision_is_a_documented_lead(self):
        from sampo_flow import inbox_leads
        a, b, c, d = (char * 40 for char in "abcd")
        history = (f"{a}\tT-7 Refine one check\t\0{b}\tDocument T-8 in passing\t\0"
                   f"{c}\tT-9 Reverted work\t\0{d}\tRevert T-9\tThis reverts commit {c}.\0")
        report = ("|aaaaaaaaaa|T-7 change|4 tests|rollback|\n"
                  "|bbbbbbbbbb|T-81 unrelated|5 checks|undo|\n"
                  "|cccccccccc|T-9 reverted|1 test|undo|\n"
                  "|fffffffffe|T-8 absent|3 checks|undo|\n")
        self.assertEqual(inbox_leads(history, report), {"T-7": {"aaaaaaaaaa": "report"},
                                                        "T-81": {"bbbbbbbbbb": "report"}})
        self.assertEqual(inbox_leads(history, ""), {"T-7": {"aaaaaaaaaa": "subject"}})
        self.assertNotIn("T-7", inbox_leads(history + f"{a[:10]}{'1'*30}\tOther\t\0", report))

    def test_report_groups_resolve_each_integrated_revision_independently(self):
        from sampo_flow import inbox_leads
        a, b, c, d = (char * 40 for char in "abcd")
        history = (f"{a}\tWorker change\t\0{b}\tTests\t\0"
                   f"{c}\tOld behavior\t\0{d}\tRevert change\tThis reverts commit {c}.\0")
        report = ("|aaaaaaaaaa, bbbbbbbbbb, cccccccccc, eeeeeeeeee|T-3868 worker fallback|17 tests|undo|\n"
                  "|aaaaaaaaaa, note|T-15 ambiguous|4 tests|undo|\n"
                  "|aaaaaaaaaa, bbbbbbbbbb|Review T-24 in passing|1 test|undo|\n")
        self.assertEqual(inbox_leads(history, report),
                         {"T-3868": {"aaaaaaaaaa": "report", "bbbbbbbbbb": "report"}})

    def test_inbox_starts_at_the_first_recovery_change_before_lane_reconciliation(self):
        from pathlib import Path
        import subprocess
        from sampo_flow import RECOVERY_BASE, recovery_leads
        root = Path(__file__).resolve().parents[1]
        def rev(spec):
            r = subprocess.run(["git", "--no-replace-objects", "rev-parse", "--verify", "-q", spec],
                               cwd=root, text=True, capture_output=True)
            return r.stdout.strip() if r.returncode == 0 else None
        before_map = rev("b565841b0f^")
        if not before_map:
            self.skipTest("recovery history unavailable")
        self.assertEqual(RECOVERY_BASE, before_map)
        if rev("refs/heads/foreman/build") and rev("f1278ba64a"):
            history = recovery_leads(root)
            self.assertIn("f1278ba64a", history.get("T-12809", {}))

    def test_inbox_requires_one_matching_captured_brief_and_never_prints_requests(self):
        import tempfile
        from pathlib import Path
        from sampo_flow import inbox_census
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            tasks = p / "tasks"
            tasks.mkdir()
            (p / "INBOX.md").write_text("".join(f"- T-{n} private\n" for n in [1, 1, 2, 3, 4, 5, 6, 7]))
            def brief(n, source="user", status="captured", suffix="one"):
                f = tasks / f"T-{n}-{suffix}.md"
                f.write_text(f"---\nid: T-{n}\nstatus: {status}\nsource: {source}\n---\n"
                             "# private\n## Acceptance criteria\n- [ ] private\n## Log\n")
                return f
            one = brief(1)
            saved = one.read_bytes()
            brief(2, "steer")
            brief(3, "private")
            brief(4, status="done")
            brief(5)
            brief(5, suffix="two")
            (tasks / "T-6-link.md").symlink_to(one)
            leads = {"T-1": {"a"*10: "report"}, "T-3": {"b"*10: "subject"},
                     "T-17": {"a"*10: "report"}}
            result = inbox_census(p, leads)
            self.assertEqual((result["visible"], result["captured"], result["criteria"]), (7, 3, 3))
            self.assertEqual(result["priority_unmatched"], ["T-2"])
            self.assertEqual(result["counts"], {"report": 1, "subject": 1, "unmatched": 1})
            self.assertEqual(result["unresolved"], ["T-4", "T-5", "T-6", "T-7"])
            self.assertEqual(set(result["review"]), {"T-1", "T-3"})
            self.assertNotIn("private", str(result))
            self.assertIsNone(inbox_census(p, None)["counts"])
            self.assertEqual(saved, one.read_bytes())


class TestView(unittest.TestCase):
    def test_unmerged_snapshot_splits_acceptance_from_open_review_and_return(self):
        from unittest import mock
        from sampo_flow import unmerged_census
        tip, base = 'a' * 40, 'b' * 40
        refs = "".join(f"foreman/T-{i} {tip}\n" for i in range(1, 10)) + f"foreman/T-2-old {tip}\n"
        rows = [[1, 2, 3, dict(id=f"T-{i}", lane_branch=f"foreman/T-{i}", **extra)]
                for i, extra in enumerate([
                    dict(accepted_tip=tip, returned_tip=tip, reviewed_tip=tip, lane_stop="conflict private"),
                    dict(accepted_tip=tip, returned_tip=tip, changes_asked="private"),
                    dict(accepted_tip=tip, reviewed_tip=tip), dict(returned_tip=tip), dict(returned_tip=base),
                    {}, dict(changes_asked="private"), {}], 1)]
        rows[-1][3]["lane_branch"] = "different"
        with mock.patch("sampo_flow.subprocess.check_output", side_effect=[base, refs, refs, base]):
            report = unmerged_census(".", iter(rows))
        self.assertEqual(report["unmerged"], 9)
        self.assertEqual(report["by_stage"], {"outside_index": 1, "unbound": 1, "return_missing": 1,
                         "return_stale": 1, "returned": 1, "changes_requested": 2, "acceptance_mismatch": 1,
                         "accepted_reviewed_returned": 1})
        self.assertEqual(report["acceptance_markers"], {"T-1": ["conflict"], "T-2": ["changes_requested",
                         "review_mismatch"], "T-3": ["return_mismatch"]})
        self.assertNotIn("private", str(report))

    def test_return_markers_are_current_and_do_not_assert_readiness(self):
        from unittest import mock
        from sampo_flow import unmerged_census
        tip, base = "a" * 40, "b" * 40
        refs = "".join(f"foreman/T-{n} {tip}\n" for n in range(1, 7))
        fields = [dict(base=tip, lane_stop_tip=tip, lane_stop="conflict private"),
                  dict(lane=None, pilot_done_tip=tip, pilot_outcome="exception"),
                  dict(lane_stop_tip=base, lane_stop="guard private", pilot_done_tip=base, pilot_outcome="exception"),
                  dict(lane_stop_tip=tip, lane_stop="private"),
                  dict(lane_stop_tip=tip, lane_stop="guard private", returned_tip=base),
                  dict(accepted_tip=tip)]
        rows = [[0, 0, 0, dict(dict(id=f"T-{n}", lane_branch=f"foreman/T-{n}", lane="/private",
                                     returned_tip=tip), **extra)] for n, extra in enumerate(fields, 1)]
        with mock.patch("sampo_flow.subprocess.check_output", side_effect=[base, refs, refs, base]):
            report = unmerged_census(".", rows)
        self.assertEqual(report["return_markers"], {"T-1": ["tip_is_base", "conflict"],
                                                    "T-2": ["no_checkout_record", "pilot_exception"]})
        self.assertEqual(report["by_stage"], {"returned": 4, "return_stale": 1, "acceptance_mismatch": 1})
        self.assertNotIn("private", str(report))

    def test_missing_returns_partition_records_without_authorizing_work_or_printing_notes(self):
        from unittest import mock
        from sampo_flow import unmerged_census
        tip, base = 'a' * 40, 'b' * 40
        checks = [
            ("active", dict(status="active", resume_model="private")),
            ("blocked", dict(status="blocked", reviewed_tip=tip)),
            ("verifying", dict(status="verifying")),
            ("other_status", dict(status="private")),
            ("no_recorded_lane", dict(lane=None)),
            ("not_retained", dict(run_kept="private-other")),
            ("missing_tip", dict(builder_returned="private")),
            ("review_current", dict(reviewed_tip=tip)),
            ("prior_review", dict(accepted_tip=base, lane_stop="private")),
            ("stop_recorded", dict(lane_stop_tip=tip)),
            ("pilot_escalated", dict(pilot_escalated="private")),
            ("pilot_exception", dict(pilot_outcome="exception")),
            ("start_refused", dict(start_refused="private")),
            ("resume_escalated", dict(resume_model="private")),
            ("builder_stopped", dict(resume_why="its builder stopped with nothing running in private")),
            ("retained", dict(lane_stop_tip=base)),
            ("retained", dict(resume_why="private")),
        ]
        rows, expected, refs = [], {}, ""
        for i, (reason, fields) in enumerate(checks + [(None, dict(changes_asked="private")),
                                                      (None, dict(returned_tip=base))], 1):
            tid = f"T-{i}"
            refs += f"foreman/{tid} {tip}\n"
            b = dict(id=tid, lane_branch="foreman/" + tid, status="planned", lane="private", run_kept="private")
            rows.append([1, 2, 3, {**b, **fields}])
            if reason:
                expected.setdefault(reason, []).append(tid)
        with mock.patch("sampo_flow.subprocess.check_output", side_effect=[base, refs, refs, base]):
            report = unmerged_census(".", iter(rows), include_returns=True)
        self.assertEqual(report["missing_returns"], {k: dict(count=len(v), tasks=v) for k, v in expected.items()})
        self.assertEqual(report["by_stage"]["return_missing"], len(checks))
        self.assertFalse(report["returned_tips"])
        self.assertNotIn("private", str(report))

    def test_unmerged_snapshot_rejects_movement_and_duplicate_ownership(self):
        from unittest import mock
        from sampo_flow import unmerged_census
        tip, base = 'a' * 40, 'b' * 40
        refs = "foreman/T-1 " + tip + "\n"
        row = [0, 0, 0, dict(id="T-1", lane_branch="foreman/T-1", accepted_tip=tip)]
        for second, head in [("", base), (refs, tip)]:
            with mock.patch("sampo_flow.subprocess.check_output", side_effect=[base, refs, second, head]):
                self.assertTrue(unmerged_census(".", [row])["changed"])
        with mock.patch("sampo_flow.subprocess.check_output", side_effect=[base, refs, refs, base]):
            report = unmerged_census(".", [row, row])
        self.assertEqual(report["by_stage"], {"duplicate": 1})
        self.assertFalse(report["acceptance_markers"])

    def test_merge_inventory_requires_a_recent_check_and_the_accepted_revision(self):
        from sampo_flow import merge_inventory
        tip, other = "a" * 40, "b" * 40
        def fact(**kw):
            return dict({"sha": tip, "ct": 5, "checked_at": 96, "clean": True}, **kw)
        cache = dict(key=[tip], lanes={"T-1": fact(), "T-2": fact(clean=False), "T-3": fact(checked_at=40),
                                     "T-4": fact(sha=other), "T-5": fact(ct=None), "T-6": fact(),
                                     "T-7": fact(checked_at=110)})
        records = [[0, 0, 0, dict(id="T-" + str(n), accepted_tip=tip)] for n in (1, 2, 3, 4, 5, 7)]
        got = merge_inventory(cache, records, 100)
        self.assertEqual((got["ahead"], got["clean"], got["unknown_task"]), (6, 5, 1))
        self.assertEqual(got["accepted_recent_clean"], ["T-1"])
        self.assertEqual(got["accepted_clean"], ["T-1", "T-3", "T-7"])
        self.assertEqual(got["accepted_other"], 1)
        self.assertIsNone(merge_inventory({}, records, 100))

    def test_clean_queue_stages_require_a_current_tip_and_do_not_leak_lease_details(self):
        from sampo_flow import merge_inventory
        tip, old = "a" * 40, "b" * 40
        cache = dict(key=[tip], lanes={f"T-{i}": dict(sha=tip, ct=1, clean=i != 7) for i in range(1, 9)})
        data = [dict(accepted_tip=tip, reviewed_tip=tip), dict(reviewed_tip=tip, accepted_tip=old),
                dict(returned_tip=tip, builder_returned="time", pilot_reason="private", reviewed_tip=old),
                dict(returned_tip=old, builder_returned="time"), dict(run_kept="private", accepted_tip=old),
                dict(returned_tip=tip), dict(accepted_tip=tip)]
        records = [[0, 0, 0, dict(row, id=f"T-{i}")] for i, row in enumerate(data, 1)]
        report = merge_inventory(cache, iter(records), 123)
        self.assertEqual(report["clean_stage"], dict(accepted=1, reviewed=1, returned=1,
                         stale_return=1, no_return=2, missing_brief=1))
        self.assertEqual(report["clean_stale_acceptance"], 2)
        self.assertEqual(report["retained_without_return"], 1)
        self.assertEqual(report["clean"], sum(report["clean_stage"].values()))
        self.assertNotIn("private", str(report))

    def test_interruption_stalls_are_distinct_from_failed_checks_in_the_live_status(self):
        from sampo_flow import probe_holds
        row = dict(task="T-4", state="pending", probe_interrupt=dict(head="a"*40, count=3, key="private"))
        statuses = probe_holds([row, dict(row, state="green"), dict(row, probe_interrupt={}),
                                dict(row, probe_interrupt=dict(count=2, retry_at=142))])
        self.assertEqual([(r["attempts"], r["stalled"], r["reason"]) for r in statuses],
                         [(3, True, "interrupted"), (2, False, "interrupted")])
        self.assertEqual(statuses[1]["retry_at"], 142)
        self.assertNotIn("private", str(statuses))

    def test_pressure_separates_untagged_refusals_from_actual_worker_launches(self):
        data = {"lens": "edge", "gap": "missing_reader", "tip": "abc", "reason": "sensitive details"}
        events = [dict(event="lane_refused", data={"reason": "unmerged_cap"}),
                  dict(event="pilot_lens", task="T-1", data=data),
                  dict(event="pilot_escalate", task="T-1", data={"digest": "366e666db38e", "lens": "edge"}),
                  dict(event="pilot_escalate", task="T-1", data={"digest": "other", "lens": "intent"}),
                  dict(event="pilot_lens", task="T-1", data={"verdict": "ok", "lens": "edge"})]
        got = counts(events)
        self.assertEqual(got["launches"], 0)
        self.assertEqual(got["pressure"], dict(unmerged_cap=1, missing_reader_attempts=1, escalations=2,
                                                missing_reader_escalations=1))
        self.assertNotIn("sensitive details", str(got))

    def test_contract_census_includes_held_work_and_reports_missing_member_checks(self):
        import tempfile
        from pathlib import Path
        from sampo_flow import contract_census
        with tempfile.TemporaryDirectory() as tmp:
            tasks = Path(tmp)
            header = ("> Consolidated on 2026-12-14 from 2 backlog tasks, each dropped as folded into this one "
                      "(sampo task show ID reads its brief; planned ones keep their criteria there): "
                      "• - T-4 (FIX S, captured): private • - T-5 (FIX S, captured): private")
            def record(tid, status, raw, acs):
                path = tasks / f"{tid}-private.md"
                path.write_text(f"---\nid: {tid}\nstatus: {status}\n---\n# private\n## Raw request\n{raw}\n"
                                f"## Acceptance criteria\n{acs}\n## Log\n")
            first = "- [x] T-4: outcome — verify with `python3 private.py`"
            record("T-1", "deferred", header, first + "\n- [ ] T-5: outcome")
            record("T-2", "planned", header.replace("T-4", "T-6").replace("T-5", "T-7"), "- [ ] private")
            record("T-3", "dropped", header, first)
            record("T-8", "planned", "An ordinary reference to T-9", first)
            record("T-9", "planned", header.replace("2 backlog", "3 backlog"), "")
            (tasks / "T-10-private.md").write_text("id: T-10\nstatus: planned\n---\n## Raw request\n" + header)
            got = contract_census(tasks, None)
            self.assertEqual(got["unreadable"], 1)
            self.assertEqual(got["open"], 4)
            self.assertEqual(got["folded"], dict(parents=2, members=4, missing_checks=3, without_checks=1,
                                                 malformed=["T-9"], missing={"T-1": ["T-5"], "T-2": ["T-6", "T-7"]}))
            self.assertNotIn("private", str(got))

    def test_contract_census_skips_ambiguous_headers_without_misattributing_checks(self):
        import tempfile
        from pathlib import Path
        from sampo import core
        from sampo_flow import contract_census
        with tempfile.TemporaryDirectory() as tmp:
            tasks = Path(tmp)
            def write(tid, extra="", start="---\n", raw=""):
                text = (f"{start}id: {tid}\nstatus: planned\n{extra}---\n# title\n## Raw request\n{raw}\n"
                        "## Acceptance criteria\n- [ ] private\n")
                (tasks / f"{tid}-item.md").write_text(text)
                return text
            write("T-1")
            text = write("T-2", "id:T-3\n", raw="> Consolidated on invalid")
            self.assertEqual(core.Brief.parse(text).id, "T-3")
            write("T-4", "status:dropped\n", raw="> Consolidated on invalid")
            write("T-5", start="")
            write("T-6", "status: [planned]\n")
            got = contract_census(tasks, {})
            self.assertEqual((got["unreadable"], got["open"], got["criteria"]), (4, 1, 1))
            self.assertEqual(got["folded"]["malformed"], [])
            self.assertNotIn("private", str(got))

    def test_contract_census_isolates_parser_failures_before_counting_any_members(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from sampo import core
        from sampo_flow import contract_census
        with tempfile.TemporaryDirectory() as tmp:
            tasks = Path(tmp)
            header = ("> Consolidated on 2026-12-14 from 1 backlog tasks, each dropped as folded into this one "
                      "(sampo task show ID reads its brief; planned ones keep their criteria there): "
                      "• - T-4 (FIX S, captured): private")
            for tid, raw in (("T-1", header), ("T-2", "ordinary")):
                (tasks / f"{tid}-item.md").write_text(f"---\nid: {tid}\nstatus: planned\n---\n## Raw request\n{raw}\n"
                                                     "## Acceptance criteria\n- [ ] private\n")
            self.assertEqual(contract_census(tasks, {})["folded"]["members"], 1)
            for method, problem in (("parse", core.CorruptState), ("parse", RecursionError), ("verify_cmds", TypeError)):
                with self.subTest(method=method, problem=problem), patch.object(core.Brief, method, side_effect=problem("private")):
                    got = contract_census(tasks, {})
                    self.assertEqual((got["unreadable"], got["open"], got["criteria"]), (1, 1, 1))
                    self.assertEqual((got["folded"]["parents"], got["folded"]["members"]), (0, 0))
                    self.assertNotIn("private", str(got))

    def test_contract_census_counts_repeated_checks_and_merged_refs_without_releasing_tasks(self):
        import tempfile
        from pathlib import Path
        from sampo_flow import contract_census
        with tempfile.TemporaryDirectory() as tmp:
            tasks = Path(tmp)
            def brief(tid, status, branch="", base="c" * 40, extra=""):
                text = (f"---\nid: {tid}\nstatus: {status}\nlane_branch: {branch}\nbase: {base}\n{extra}---\n# private\n"
                        "## Acceptance criteria\n- [x] requirement A\n- [ ] requirement A\n- [ ] requirement B\n"
                        "## Log\n- [ ] private notes\n")
                file = tasks / (tid + "-private.md")
                file.write_text(text)
                return file
            active = brief("T-1", "active", "foreman/T-1")
            original = active.read_bytes()
            brief("T-2", "done", "foreman/T-2")
            brief("T-3", "planned", "foreman/T-1")
            (tasks / "T-4-private.md").symlink_to(active)
            brief("T-5", "active", "foreman/T-5", base="a" * 40)
            brief("T-6", "planned", "foreman/T-6", extra="accepted_tip: " + "a" * 40 + "\nreviewed_tip: " + "a" * 40 + "\n")
            brief("T-7", "active", "foreman/T-7")
            got = contract_census(tasks, {"foreman/T-" + str(i): ("a" * 40, i in (1, 2, 5)) for i in range(1, 8)})
            self.assertEqual((got["open"], got["criteria"], got["extra_copies"]), (5, 15, 5))
            self.assertEqual(got["reachable_refs"], {"at_recorded_base": 1, "reviewed": 1, "subject": 1, "unattributed": 1})
            self.assertEqual(set(got["review_merged_refs"]), {"T-1", "T-6"})
            self.assertEqual(got["review_merged_refs"]["T-1"]["tip"], "a" * 12)
            self.assertEqual(got["unreadable"], 1)
            self.assertNotIn("private", str(got))
            self.assertEqual(active.read_bytes(), original)
            self.assertIsNone(contract_census(tasks, None)["review_merged_refs"])

    def test_only_current_outstanding_batch_holds_are_visible_without_raw_output(self):
        from sampo_flow import probe_holds
        row = {"task": "T-42", "sha": "a" * 40, "state": "pending", "probe_hold": {
            "head": "b" * 40, "attempts": 3, "retry_at": None, "reason": "suite incomplete", "key": "private"}}
        waiting = dict(row, task="T-43", probe_hold=dict(row["probe_hold"], attempts=1, retry_at=123))
        rows = probe_holds([row, waiting, dict(row, state="green"), dict(row, probe_hold=None)])
        self.assertEqual([r["stalled"] for r in rows], [True, False])
        self.assertEqual(rows[0]["head"], "b" * 12)
        self.assertEqual(rows[1]["task"], "T-43")
        self.assertEqual(rows[1]["retry_at"], 123)
        self.assertNotIn("private", str(rows))

    def test_verifying_retires_the_worker_and_requires_fresh_delivery_evidence(self):
        events = [dict(event=kind, task="T-1", ts="00", data=data) for kind, data in (
            ("run_lane", {}), ("gate_passed", {"gates": ["close:audit"]}), ("finish", {"runs": 1, "failed": 0}),
            ("task_verifying", {}))]
        view = counts(events)
        self.assertEqual((view["close_attempts"], view["done"], view["unmatched_launches"]), (1, 0, {}))
        events.append(dict(event="task_done", task="T-1", data={"verified": "strong"}))
        self.assertEqual(counts(events)["verified"], 0)

    def test_pending_commit_is_only_the_latest_mark_and_reachability_is_not_verification(self):
        from pathlib import Path
        import tempfile
        from unittest.mock import patch
        from types import SimpleNamespace
        from sampo_flow import landing_census
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "state/projects/foreman"
            (p / "tasks").mkdir(parents=True)
            rows = {}
            for i in range(1, 4):
                name = f"T-{i}-task.md"
                rows[name] = [0, 0, 0, {"id": f"T-{i}", "status": "verifying"}]
                (p / "tasks" / name).write_text("- now land: close commit pending\n" +
                    ("- later land: close committed\n" if i == 3 else ""))
            output = ["", "foreman/T-1 a\nforeman/T-2 b\n", "c d a Merge T-1: own\ne d f Merge T-2: old\n"]
            with patch("sampo_flow.subprocess.run", side_effect=[SimpleNamespace(stdout=s) for s in output]):
                view = landing_census(p, rows, [dict(task="T-1", sha="c", state="pending")])
            self.assertEqual(view, dict(verifying=3, pending_commit=2, in_build=2, postmerge_pending=1, no_matching_merge=1))

    def test_a_missing_changelog_hold_needs_close_evidence(self):
        events = [dict(event="close_fields_held", task="T-1"), dict(event="audit", task="T-1")]
        self.assertEqual(counts(events)["last_blocks"], {"T-1": "close_fields_held"})
        events.append(dict(event="gate_passed", task="T-1", data={"gates": ["close:fields"]}))
        self.assertFalse(counts(events)["last_blocks"])
        self.assertEqual(counts(events)["verified"], 0)

    def test_a_new_audit_releases_only_an_audit_hold(self):
        events = [dict(event="close_audit_held", task="T-1"), dict(event="task_block", task="T-2")]
        self.assertEqual(counts(events)["last_blocks"]["T-1"], "close_audit_held")
        self.assertEqual(counts(events + [dict(event="audit", task=t) for t in ("T-1", "T-2")])["last_blocks"],
                         {"T-2": "task_block"})

    def test_proof_order_and_duplicate_closes(self):
        def row(key, **data):
            return dict(event=key, task="T-1", data=data)
        close = row("task_done", verified="strong")
        gate = row("gate_passed", gates=["close:audit"])
        check = row("finish", runs=1, failed=0)
        self.assertEqual(counts([gate, check, close, close])["verified"], 1)
        for records in ([close, gate, check], [gate, row("touched"), check, close],
                        [gate, row("finish", runs=0, failed=0), close],
                        [gate, check, row("gate_refused"), close]):
            self.assertEqual(counts(records)["verified"], 0)

    def test_a_late_change_or_failure_revokes_verification_until_a_fresh_close(self):
        def row(kind, **data):
            return dict(event=kind, task="T-1", ts="now", data=data)
        success = [row("gate_passed", gates=["close:audit"]), row("finish", runs=1, failed=0),
                   row("task_done", verified="strong")]
        self.assertEqual(counts(success + [row("touched", tool="close", file="CHANGELOG.md")])["verified"], 1)
        changelog = row("touched", tool="close", file="/app/CHANGELOG.md")
        self.assertEqual(counts(success + [changelog], root="/app")["verified"], 1)
        self.assertEqual(counts(success + [changelog], root="/other")["verified"], 0)
        for change in (row("touched", tool="Edit", file="CHANGELOG.md"), row("touched", tool="close", file="x.py"),
                       row("gate_refused"), row("finish", runs=1, failed=1), row("run_lane"), row("focus")):
            self.assertEqual(counts(success + [change])["verified"], 0)
            self.assertEqual(counts(success + [change] + success)["verified"], 1)

    def test_distinguish_strong_closes_from_those_still_waiting_for_the_suite(self):
        rows = [dict(event=k, task="T-1", data=d, ts="now") for k, d in (
            ("run_lane", {}), ("gate_passed", dict(gates=["close:proof"])), ("finish", dict(runs=1, failed=0)),
            ("close_affected", dict(deferred="next full gate", linked=["test_a"])), ("task_done", dict(verified="strong")))]
        ok = dict(cmd="python3 plugin/tests/run.py", exit=0)
        red = dict(ok, exit=1, failing=["test_a.C.test"], failing_n=1)
        rows.append(dict(event="check_run", data=dict(results=[red])))
        before = counts(rows)
        self.assertEqual((before["verified"], before["done"], before["strong_closes"]), (0, 1, 1))
        self.assertEqual(before["unverified_closes"], {"linked_checks_pending": 1})
        self.assertEqual(before["launch_cohort"]["verified"], 0)
        rows.append(dict(event="check_run", data=dict(results=[ok])))
        after = counts(rows)
        self.assertEqual((after["verified"], after["strong_closes"], after["unverified_closes"]), (1, 1, {}))
        self.assertEqual(after["launch_cohort"]["verified"], 1)

    def test_launches_are_scored_by_distinct_task_and_only_after_dispatch(self):
        def proof(tid):
            return [dict(event=event, task=tid, data=data) for event, data in (
                ("gate_passed", dict(gates=["close:audit"])), ("finish", dict(runs=1, failed=0)),
                ("task_done", dict(verified="strong")))]
        a = dict(event="run_lane", task="T-1", ts="now")
        b = dict(a, task="T-3")
        result = counts([a, a, b] + proof("T-1") + proof("T-2"))
        self.assertEqual(result["launch_cohort"], dict(started=2, done=1, verified=1, verified_without_launch=1))
        self.assertEqual(counts(proof("T-1") + [a])["launch_cohort"]["verified"], 0)

    def test_retry_timeout_stall_is_visible_until_new_close_evidence(self):
        early = dict(task="T-8", event="retry_close_ended", data={"exit": 124})
        final = dict(early, event="retry_close_stalled")
        events = [early, early, final, dict(task="T-9", event="run_stalled")]
        state = counts(events)
        self.assertEqual(state["stalled"], 2)
        self.assertEqual(state["last_blocks"]["T-8"], "retry_close_stalled")
        self.assertEqual(state["retry_workers"], {"failed": 3, "timeouts": 3, "held": 1})
        self.assertEqual(state["verified"], 0)
        recovered = counts(events + [dict(task="T-8", event="gate_passed", data={"gates": ["close:checks"]})])
        self.assertNotIn("T-8", recovered["last_blocks"])
        self.assertIn("T-9", recovered["last_blocks"])
        self.assertEqual(recovered["stalled"], 2)
        self.assertEqual(recovered["verified"], 0)

    def test_successful_exit_and_verified_delivery_are_independent_even_across_restart(self):
        def row(key, task="T-1", **data):
            return dict(event=key, task=task, ts="now", data=data)
        def start(task, sid):
            return row("run_lane", task, session_hash=sid)
        def end(task, sid, code=0):
            return row("run_session", task, session_hash=sid, exit=code)
        a, b = "a"*24, "b"*24
        events = [start("T-1", a), row("task_block"), end("T-1", a),
                  start("T-2", b), end("T-2", b), row("task_block", "T-2")]
        state = counts(events)
        self.assertEqual(state["worker_exits"], dict(zero=2, verified=0, blocked=2,
                          unresolved={"T-1": "task_block", "T-2": "task_block"}))
        events += [row("task_unblock"), row("gate_passed", gates=["close:audit"]),
                   row("finish", runs=1, failed=0), row("task_done", verified="strong")]
        result = counts(events)
        self.assertEqual(result["worker_exits"], dict(zero=2, verified=1, blocked=1,
                         unresolved={"T-2": "task_block"}))
        retry = counts(events + [start("T-2", a), end("T-2", b)])
        self.assertEqual(retry["unmatched_launches"], {"T-2": "now"})
        self.assertEqual(retry["worker_exits"]["zero"], 1)

    def test_unknown_or_conflicting_exits_never_supply_a_successful_worker(self):
        launch = dict(task="T-6", event="run_serial", ts="now", data=dict(session_hash="b"*24))
        end = dict(launch, event="run_session", data=dict(session_hash="b"*24, exit=0))
        for exits in ([dict(end, data=dict(exit=0))], [dict(end, data=dict(end["data"], exit=False))],
                      [dict(end, data=dict(end["data"], stop="paused"))], [end, end],
                      [dict(end, data=dict(end["data"], session_mismatch=True))]):
            self.assertEqual(counts([launch] + exits)["worker_exits"]["zero"], 0)
        self.assertEqual(counts([launch, end, launch, end])["worker_exits"]["zero"], 0)
        blocked = [launch, end, dict(task="T-6", event="task_block"), dict(task="T-6", event="task_unblock")]
        self.assertNotIn("T-6", counts(blocked)["last_blocks"])
        self.assertEqual(counts(blocked)["worker_exits"]["unresolved"], {"T-6": "no_verified_close"})

    def test_worker_stall(self):
        state = counts([dict(task="T-1", event="run_lane", ts="now"),
                        dict(task="T-1", event="run_stalled")])
        self.assertEqual(state["stalled"], 1)
        self.assertFalse(state["unmatched_launches"])

    def test_supervised_lane_activity_and_spend_do_not_become_automatic_delivery(self):
        from sampo_flow import costs
        events = [dict(event=k, task="T-1") for k in ("lane_builder", "lane_start", "lane_start")]
        events.extend([dict(event="builder_mark", task="T-1", data={"returned": True})] * 2)
        events += [dict(event="builder_mark", task="T-2", data={"returned": False}),
                   dict(event="lane_builder", task="T-3")]
        for tid in ("T-1", "T-4"):
            events += [dict(event=k, task=tid, data=d) for k, d in (
                ("gate_passed", dict(gates=["close:audit"])), ("finish", dict(runs=1, failed=0)),
                ("task_done", dict(verified="strong")))]
        verified = set()
        view = counts(events, verified_ids=verified)
        self.assertEqual(view["launches"], 0)
        self.assertEqual(view["lane_activity"], dict(briefed=2, started=1, builder_marked=2, returned=1))
        self.assertEqual(verified, {"T-1", "T-4"})
        rows = [dict(project="p", task="T-1", tokens=18), dict(project="p", task="T-1", tokens=12),
                dict(project="other", task="T-4", tokens=500), dict(project="p", task="T-3", tokens=90),
                dict(project="p", tokens=9)]
        partial = costs(rows, "p", verified_ids=verified)
        self.assertEqual((partial["tokens"], partial["verified_tasks_metered"], partial["verified_task_tokens"]),
                         (129, 1, 30))
        self.assertIsNone(partial["linked_tokens_per_verified"])
        rows.append(dict(project="p", task="T-4", tokens=40))
        self.assertEqual(costs(rows, "p", verified_ids=verified)["linked_tokens_per_verified"], 35)
        rows.append(dict(project="p", task="T-1", tokens=None))
        self.assertIsNone(costs(rows, "p", verified_ids=verified)["linked_tokens_per_verified"])

    def test_no_cost_ratio_without_complete_usage_and_verified_delivery(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from sampo_flow import report

        with TemporaryDirectory() as tmp:
            state = Path(tmp)
            project = state / "projects" / "foreman-4a056f"
            project.mkdir(parents=True)
            for kind in ("open", "active"):
                (project / f"briefs-{kind}.json").write_text('{"e": {}}')
            for usage, verified, expected in [([], 3, None), ([None], 3, None), ([30, None], 3, None),
                                               ([30], 0, None), ([30, 12], 3, 14)]:
                with self.subTest(usage=usage, verified=verified), patch("sampo_flow.counts", return_value={"verified": verified}):
                    rows = [dict(ts="2026-12-18T18:00:00Z", project=project.name, tokens=n) for n in usage]
                    (state / "spend.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
                    spend = report(state, "2026-12-18", "2026-12-19")["spend"]
                    self.assertEqual(spend["tokens_per_verified"], expected)
                    self.assertEqual(spend.get("tokens", 0), sum(n or 0 for n in usage))

    def test_weighted_cost_components_distinguish_cache_prices_and_unitemized_rows(self):
        from sampo_flow import costs
        sample = [dict(project="p", tokens=9999, use=dict(input=30, output=4, cache_read=100, cache_write=12),
                       cache_write_1h=4),
                  dict(project="p", tokens=55), dict(project="p"),
                  dict(project="other", tokens=900)]
        r = costs(sample, "p")
        self.assertEqual((r["rows"], r["missing_tokens"], r["tokens"]), (3, 1, 201))
        self.assertEqual((r["input_tokens"], r["output_tokens"], r["cache_read"], r["cache_write"]), (30, 4, 100, 12))
        self.assertEqual((r["cache_write_1h"], r["unitemized_tokens"], r["itemized_rows"]), (4, 55, 1))
        self.assertEqual(r["weighted_itemized_tokens"], 78)  # 30 + 20 + 10 + 8*1.25 + 4*2
        unknown = costs([dict(project="p", tokens=2, use="unknown"),
                         dict(project="p", tokens=3, use={"output": -4}),
                         dict(project="p", tokens=5, use={"input": True})], "p")
        self.assertEqual((unknown["tokens"], unknown["unitemized_tokens"], unknown["itemized_rows"]), (10, 10, 0))

    def test_cache_is_counted_once_and_unknowns_retained(self):
        from sampo_flow import costs
        sample = [dict(project="a", tokens=7, use=dict(input=2, cache_read=5), task="T-1"),
                  dict(project="a", tokens=None), dict(project="b", tokens=10)]
        result = costs(sample, "a")
        self.assertEqual(result["tokens"], 7)
        self.assertEqual(result["missing_tokens"], 1)
        self.assertEqual(result["unpriced"], 2)

    def test_cost_report_distinguishes_estimates_and_requires_an_exact_worker_join(self):
        from sampo_flow import costs
        key = "f" * 24
        sample = [dict(project="p", task="T-1", session_hash=key, tokens=100, usage_source="transcript", role="builder"),
                  dict(project="p", task="T-2", session_hash=key, tokens=50, role="builder", usd=0.2),
                  dict(project="p", task="T-3", estimated=True, usd=2.5, role="planner"),
                  dict(project="p", task_group=["T-1", "T-3"], usd=0.1, tokens=80, role="planner")]
        totals = costs(sample, "p", {("T-1", key)})
        self.assertEqual(totals["matched_builder_tokens"], 100)
        self.assertEqual(totals["builder_tokens"], 150)
        self.assertEqual(totals["transcript_tokens"], 100)
        self.assertEqual(totals["tokens"], 230)
        self.assertEqual(totals["group_tokens"], 80)
        self.assertEqual(totals["estimated_usd"], 2.5)
        self.assertAlmostEqual(totals["reported_usd"], 0.3)
        self.assertEqual(totals["unpriced"], 2)

    def test_report_separates_review_totals_and_builder_duration_from_step_latency(self):
        sessions = set()
        data = dict(session_hash="a" * 24)
        events = [dict(event="run_lane", task="T-1", ts="now", data=data),
                  dict(event="run_session", task="T-1", data=dict(data, minutes=60, stop="timeout")),
                  dict(event="run_session", task="T-2", data=dict(minutes=1)),
                  dict(event="review_cost", task="T-1", data=dict(input=10, output=5, cache_read=90, cache_creation=7))]
        result = counts(events, sessions=sessions)
        self.assertEqual(sessions, {("T-1", "a" * 24)})
        self.assertEqual(result["review_log"]["tokens"], 112)
        self.assertEqual(result["worker_runtime"]["total_minutes"], 61)
        self.assertEqual(result["worker_runtime"]["at_least_hour"], 1)
        self.assertEqual(result["worker_runtime"]["stops"], {"timeout": 1, "unknown": 1})

    def test_recorded_milliseconds_survive_short_parallel_workers_and_ignore_legacy_precision(self):
        data = [dict(minutes=0, elapsed_ms=x) for x in (225, 800, 1075, 2120, False, -1)]
        events = [dict(event="run_session", task="T-1", data=d) for d in [*data, {"minutes": 2}]]
        stats = counts(events)["worker_runtime"]
        self.assertEqual(stats["observations"], 7)
        self.assertEqual(stats["measured_ms"], 4)
        self.assertEqual(stats["p50_p95_ms"], [800, 1075])
        self.assertEqual(stats["total_minutes"], 2.07)
        old = counts(events[-1:])["worker_runtime"]
        self.assertEqual((old["measured_ms"], old["p50_p95_ms"]), (0, []))

    def test_worker_pid_reuse(self):
        from sampo_flow import worker_rows
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            proc = Path(directory)
            (proc / "123").mkdir()
            (proc / "123/stat").write_text("123 (a worker) S " + "0 " * 18 + "42")
            meta = dict(id="T-1", worker_proc="host|ns|123|42")
            self.assertFalse(worker_rows([[0, 0, 0, meta]], proc)["T-1"]["paused"])
            (proc / "123/stat").write_text("123 (a worker) T " + "0 " * 18 + "42")
            self.assertTrue(worker_rows([[0, 0, 0, meta]], proc)["T-1"]["paused"])
            meta["worker_proc"] = "host|ns|123|43"
            self.assertFalse(worker_rows([[0, 0, 0, meta]], proc))

    def test_a_close_that_waits_for_merge_is_not_done(self):
        record = dict(task="T-1", event="task_done", data=dict(verified="strong"))
        self.assertEqual(counts([record], lambda _: "verifying")["done"], 0)
        record["data"]["close_status"] = "verifying"
        self.assertEqual(counts([record], lambda _: "done")["done"], 0)

    def test_explicit_close_does_not_override_a_current_reopen(self):
        events = [dict(task="T-1", event=key, data=data) for key, data in (
            ("gate_passed", {"gates": ["close:proof"]}), ("finish", {"runs": 1, "failed": 0}),
            ("task_done", {"verified": "strong", "close_status": "done"}))]
        for current in ("active", "verifying", None):
            r = counts(events, lambda _: current)
            self.assertEqual((r["done"], r["verified"]), (0, 0))
        r = counts(events + [dict(event="touched", task="T-1")], lambda _: "done")
        self.assertEqual(r["unverified_closes"], {"edited_after_close": 1})

    def test_archived_status_checks_the_id_and_prefers_an_active_copy(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from sampo_flow import brief_status
        with TemporaryDirectory() as root:
            project = Path(root)
            archive = project / "archive" / "2026"
            archive.mkdir(parents=True)
            (project / "tasks").mkdir()
            for tid in ("T-1", "T-2", "T-3"):
                (archive / f"{tid}-task.md").write_text(f"---\nid: {tid}\nstatus: done\n---\n")
            (project / "tasks" / "T-2-task.md").write_text("---\nid: T-2\nstatus: active\n---\n")
            (project / "tasks" / "T-3-task.md").write_text("---\nid: T-4\nstatus: done\n---\n")
            status = brief_status(project)
            self.assertEqual([status(t) for t in ("T-1", "T-2", "T-3", "T-4")], ["done", "active", None, None])

    def test_land_window(self):
        import datetime
        from sampo_flow import recent_lands
        end = datetime.datetime.fromisoformat("2026-01-02T00:00:00+00:00")
        records = [dict(at="2026-01-01T23:30:00Z", task="T-1", sha="one"),
                   dict(at="2026-01-01T23:31:00Z", task="T-1", sha="two"),
                   dict(at="2026-01-01T23:29:59Z", task="T-2", sha="three")]
        self.assertEqual(recent_lands(records, end), 1)

    def test_backlog_partitions(self):
        from sampo_flow import backlog
        records = [[0, 0, 0, dict(id="T-1", status="planned", scope=["shared"]), "same"],
                   [0, 0, 0, dict(id="T-2", status="captured", depends_on=["T-1"]), " SAME "]]
        result = backlog(records)
        self.assertEqual(result["duplicate_title_groups"], 1)
        self.assertEqual(result["intake"], dict(scoped=1, dependency=1))

    def test_a_revert_invalidates_prior_delivery_and_proof(self):
        def row(key, **data):
            return dict(task="T-1", event=key, data=data)
        close = row("task_done", close_status="done", verified="strong")
        events = [row("gate_passed", gates=["close:audit"]), row("finish", runs=1, failed=0),
                  close, row("lane_reopened_by_revert")]
        self.assertEqual(counts(events)["done"], 0)
        self.assertEqual(counts(events + [close])["verified"], 0)

    def test_tree_census_keeps_missing_and_invalid_revisions_separate(self):
        from unittest.mock import patch
        from sampo_flow import tree_census
        pending = [dict(run_at=x * 40) for x in "abc"] + [{}, dict(run_at="HEAD")]
        with patch("sampo_flow.subprocess.run") as run:
            run.return_value.stdout = ("e" * 40 + " tree\n") * 2 + "missing\n"
            self.assertEqual(tree_census(pending, "."), dict(distinct=1, unknown=3, repeated_groups=1, extra_records=1))
            self.assertNotIn("HEAD", run.call_args.kwargs["input"])
            run.side_effect = OSError()
            self.assertEqual(tree_census(pending, ".")["unknown"], 5)

    def test_usage_session_coverage(self):
        from sampo_flow import costs
        row = dict(project="p", task="T-1", session_hash="a"*24, tokens=17)
        totals = costs([row, row, dict(row, task=None), dict(row, session_hash=None)], "p")
        self.assertEqual((totals["task_sessions"], totals["session_tokens"], totals["tokens"]), (1, 34, 68))

    def test_revert_fanout_counts_each_record_once(self):
        from sampo_flow import revert_counts
        sha = "1"*40
        report = revert_counts([dict(after_reverts=[sha, sha]), dict(after_reverts=[sha]), {}, dict(after_reverts="bad")])
        self.assertEqual(report["depth"], {"0": 1, "1": 2, "unknown": 1})
        self.assertEqual(report["affected_by_revert"], [(sha, 2)])

    def test_pending_checks_count_exact_shared_commands_without_printing_them(self):
        from sampo_flow import pending_checks
        opaque = "sensitive sample command"
        rows = [{}, {"behind": []}, {"behind": [opaque, opaque, "B"]},
                {"behind": ["B", opaque]}, {"behind": ["B "]},
                {"behind": None}, {"behind": opaque}, {"behind": [opaque, 2]}, {"behind": [" "]}]
        result = pending_checks(rows)
        self.assertEqual(result, {"suite_only": 2, "with_extra_checks": 3, "malformed": 4,
                                  "check_references": 6, "distinct_checks": 3, "distinct_sequences": 3})
        self.assertNotIn(opaque, str(result))
        self.assertEqual(pending_checks(rows + rows)["distinct_sequences"], 3)
        self.assertEqual(sum(pending_checks([]).values()), 0)


class ToolFailures(unittest.TestCase):
    def test_steps_include_timed_failures_in_the_new_series_only(self):
        from sampo_flow import tool_steps
        def row(kind, ms, ok):
            return dict(kind=kind, ms=ms, ok=ok, error="Exit code 143", target="private", tool="Bash")
        summary = tool_steps(iter([
            row("tool", 12, True), row("tool", 21, False), row("tool", 8, True),
            row("tool_fail", 550000, False), row("tool_fail", 430000, False),
            row("tool_fail", None, False), row("tool", -5, False), row("tool", True, True),
            row("tool", float("nan"), True), row("guard_block", 10, False)]))
        self.assertEqual([summary[k] for k in ("steps", "errors", "ms")], [3, 1, [12, 12]])
        self.assertEqual(summary["all_tools"], dict(steps=5, errors=3, ms=[21, 430000],
                                                   unmeasured=4, unmeasured_errors=2))
        self.assertEqual(summary["tool_failures"]["events"], 5)
        self.assertEqual(summary["tool_failures"]["unmeasured"], 2)
        self.assertNotIn("private", str(summary))
        self.assertEqual(tool_steps(iter(()))["all_tools"]["ms"], [])

    def test_all_failed_observations_have_one_bucket_and_keep_time(self):
        from sampo_flow import tool_failures
        def row(message, **kv):
            return {"kind": "tool_fail", "ok": False, "error": message, "tool": "Bash", "ms": 100, **kv}
        result = tool_failures([
            row("Exit code 143", ms=600020), row("Exit code 143", ms=5),
            row("Exit code 1", program="grep"), row("Exit code 1", program="sampo"),
            row("sampo: refused: private path", kind="tool"),
            row("private error", ms=None), row("no such file"), row("not a failure", ok=True, kind="tool")])
        self.assertEqual(result["events"], 7)
        self.assertEqual(result["unmeasured"], 1)
        self.assertEqual(result["ms"], 600425)
        self.assertEqual(result["groups"]["exit_143"]["ms"], 600025)
        self.assertEqual(result["groups"]["exit_143"]["at_least_590s"], 1)
        self.assertEqual(result["groups"]["expected_answer"]["events"], 1)
        self.assertEqual(sum(v["events"] for v in result["groups"].values()), 7)
        self.assertNotIn("private", str(result))


class LiveCheck(unittest.TestCase):
    def setUp(self):
        import hashlib
        import pathlib
        import subprocess
        import tempfile
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.root = pathlib.Path(tmp).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.cache = self.root / "cache"
        self.rows = self.cache / "running"
        self.rows.mkdir(parents=True)
        self.tag = hashlib.sha1(bytes(self.root / ".git")).hexdigest()[:16]
        self.proc = self.root / "proc"
        (self.proc / "12").mkdir(parents=True)
        self.stat = self.proc / "12/stat"
        self.stat.with_name("status").write_text("NSpid:\t12\n")
        self.stat.write_text("12 (worker) ) S " + "0 " * 18 + "456")
        (self.cache / (self.tag + ".times.json")).write_text('{"test_a.Foo.test_x": 1, "test_b.Bar": 2}')

    def marker(self, name, state, *, tag=None, **extra):
        import hashlib
        import json
        key = hashlib.sha1(name.encode()).hexdigest()[:12]
        path = self.rows / ((tag or self.tag) + "." + key + "." + "e" * 24)
        row = dict(pid=12, ticks="456", state=state, at=5, message="private contents")
        if state != "running":
            row["done"] = 15
        path.write_text(json.dumps({**row, **extra}))
        return path

    def observe(self):
        from sampo_flow import live_check
        return live_check(self.root, 12, self.cache, self.proc)

    def test_only_same_repo_and_process_markers_and_no_result_text_or_verdict(self):
        self.marker("test_a.Foo", "red")
        self.marker("test_b.Bar", "green")
        self.marker("test_c.Baz", "running")
        self.marker("test_d.Other", "red", tag="a" * 16)
        self.marker("test_e.Old", "red", ticks="998")
        self.marker("test_f.Other", "red", pid=15)
        result = self.observe()
        self.assertEqual(result["markers"], dict(green=1, red=1, running=1))
        self.assertEqual(result["red_classes"], ["test_a.Foo"])
        self.assertNotIn("private", str(result))
        self.assertNotIn("ok", result)
        self.assertNotIn("percent", result)

    def test_a_skipped_class_is_not_reported_as_a_failing_job(self):
        self.marker("test_a.Foo", "red", reason="skip_or_expected_failure")
        self.marker("test_b.Bar", "red", reason="nonzero")
        self.marker("test_c.Missing", "red", reason="private")
        view = self.observe()
        self.assertEqual(view["nonzero_classes"], ["test_b.Bar"])
        self.assertEqual(view["red_reasons"], {"skip_or_expected_failure": 1, "nonzero": 1, "unknown": 1})
        self.assertNotIn("private", str(view))

    def test_reused_pid_exit_or_pause_cannot_claim_the_previous_run(self):
        self.marker("test_a.Foo", "red")
        self.stat.write_text("12 (worker) S " + "0 " * 18 + "457")
        self.assertFalse(self.observe()["available"])
        self.stat.write_text("12 (worker) T " + "0 " * 18 + "456")
        self.assertEqual(self.observe()["process"], "paused")
        self.stat.unlink()
        self.assertFalse(self.observe()["available"])

    def test_a_fenced_runner_records_its_innermost_pid_and_the_host_start_tick(self):
        status = self.stat.with_name("status")
        status.write_text("Name:\tpython3\nNSpid:\t12\t7\t2\n")
        self.marker("test_a.Foo", "green", pid=2)
        self.marker("test_b.Bar", "red", pid=12)
        self.marker("test_c.Other", "running", pid=2, ticks="455")
        result = self.observe()
        self.assertEqual(result["markers"], dict(green=1, red=0, running=0))
        self.assertEqual(result["pid"], 12)
        status.write_text("NSpid:\t13\t2\n")
        self.assertFalse(self.observe()["available"])

    def test_bad_history_unmapped_red_and_incomplete_markers_preserve_uncertainty(self):
        import os
        history = self.cache / (self.tag + ".times.json")
        history.write_text("{")
        self.marker("test_a.Foo", "red")
        self.marker("test_b.Bar", "green", done=None)
        self.marker("test_c.Baz", "red").write_text("[]")
        path = self.marker("test_d.Other", "red")
        path.unlink()
        os.mkfifo(path)
        path = self.marker("test_e.Other", "red")
        path.unlink()
        path.symlink_to(history)
        result = self.observe()
        self.assertEqual(result["markers"], dict(green=0, red=1, running=0))
        self.assertEqual(result["unmapped_red"], 1)
        self.assertEqual(result["red_classes"], [])
        self.assertEqual(result["unreadable"], 4)


class VerificationCost(unittest.TestCase):
    def test_proof_checkouts_have_separate_costs_without_reclassifying_failures(self):
        import hashlib
        import json
        import pathlib
        import subprocess
        import tempfile
        from sampo_flow import verification_cost
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            key = hashlib.sha1(bytes(root / ".git")).hexdigest()[:16]
            proof = str(root / "private/fm-hunks-abc_0123/wt")
            paths = (proof, proof, proof + "/nested", proof + "-other", None, ["private"])
            rows = [dict(t=i, origin="builder", cpu_s=i, ok=i == 1, worktree=path)
                    for i, path in enumerate(paths, 1)]
            (root / (key + ".cpu.jsonl")).write_text("".join(json.dumps(r) + "\n" for r in rows))
            report = verification_cost(root, "1970-01-01", "1970-01-02", root)
            kinds = report["by_checkout"]
            self.assertEqual(kinds["hunk_proof"]["runs"], 2)
            self.assertEqual(kinds["hunk_proof"]["cpu_s"], 3)
            self.assertEqual(kinds["hunk_proof"]["unsuccessful_cpu_s"], 2)
            self.assertEqual(kinds["other"]["runs"], 2)
            self.assertEqual(kinds["unknown"]["runs"], 2)
            self.assertEqual(report["all"]["unsuccessful"], 5)
            self.assertEqual(sum(k["cpu_s"] for k in kinds.values()), report["all"]["cpu_s"])
            self.assertEqual(report["all"], report["by_scope"]["unknown"])
            self.assertEqual(report["all"], report["by_origin"]["builder"])
            self.assertNotIn("private", str(report))

    def test_only_this_checkout_and_window_show_up_and_missing_measurements_stay_unknown(self):
        import hashlib
        import json
        import pathlib
        import subprocess
        import tempfile
        from sampo_flow import verification_cost
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            key = hashlib.sha1(bytes(root / ".git")).hexdigest()[:16]
            cache = root / "cache"
            cache.mkdir()
            rows = [
                dict(t=1, origin="land", cpu_s=100, wall_s=100, ok=False),
                dict(t=2, origin="builder", cpu_s=1, wall_s=1, ok=True, ran=0, cached=5, whole=False),
                dict(t=3, origin="verify", cpu_s=3, wall_s=10, ok=False, ran=2, n_not_run=4, n_failed=0,
                     admission_s=2.5, waited_wall_s=4, worktree="private", whole=True),
                dict(t=4, origin="verify", cpu_s=200, wall_s=200, ok=True)]
            data = "\n".join(json.dumps(r) for r in rows) + '\nnull\n{"broken":'
            (cache / (key + ".cpu.jsonl")).write_text(data)
            (cache / "other.cpu.jsonl").write_text(data)
            summary = verification_cost(root, "1970-01-01T00:00:02Z", "1970-01-01T00:00:04Z", cache)
            self.assertNotIn("private", str(summary))
            self.assertEqual(summary["invalid_rows"], 2)
            self.assertEqual(summary["all"]["runs"], 2)
            self.assertEqual(summary["all"]["unsuccessful_cpu_pct"], 75)
            self.assertEqual(summary["all"]["ok_without_fresh_tests"], 1)
            self.assertEqual(summary["all"]["measured_wait_runs"], 1)
            self.assertEqual(summary["by_scope"]["whole"]["unsuccessful_cpu_s"], 3)
            self.assertEqual(summary["by_scope"]["selection"]["cpu_s"], 1)
            self.assertEqual(summary["by_origin"]["verify"]["admission_s"], 2.5)
            self.assertIsNone(summary["by_origin"]["builder"]["waited_wall_s"])
            self.assertEqual(summary["by_origin"]["verify"]["not_run_jobs"], 4)
            self.assertNotIn("land", summary["by_origin"])
            (cache / (key + ".cpu.jsonl")).unlink()
            self.assertFalse(verification_cost(root, "1970-01-01", "1970-01-02", cache)["available"])
