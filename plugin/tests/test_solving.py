"""T-6864: outcomes only from existing verified, attributable records."""
import json
import os
import subprocess
import unittest

from helpers import ForemanTestCase
from sampo import core as c
from sampo import solving

NOW = 1800000000
SID = "1" * 24


def event(kind, ago=10, **data):
    return dict(ts=c.iso(NOW - ago), event=kind, task="T-1", data=data)


def delivered(recalled, ago=10, **data):
    return [event("lane_builder", ago, recalled=recalled, brief_sha256="a" * 64, **data),
            event("lane_start", ago, brief_sha256="a" * 64)]


def closed():
    return [event("gate_passed", gates=["close:audit"]), event("finish", runs=2, failed=0),
            event("task_done", close_status="done", verified="strong")]


class Record(unittest.TestCase):
    def rows(self, events):
        return solving.rows(events, {"T-1": "done"}, NOW)

    def test_malformed_results_supply_no_turn_count(self):
        from types import SimpleNamespace
        from sampo import serve
        for bad in ("", "null", "[]", "not JSON", '{"type":"result","num_turns":true,"result":"ok"}'):
            self.assertEqual(serve._reported_turns(bad, SimpleNamespace()), {})

    def test_rounds_use_distinct_review_trees_and_uncovered_asks_before_the_close(self):
        prep = lambda tree: event("audit_prepped", tree=tree, findings="private")
        ask = lambda tree: event("changes_asked", tree=tree)
        row, = self.rows([*delivered(False), prep("a" * 40), prep("a" * 12),
                          ask("a" * 12), prep("b" * 12), ask("c" * 12), ask(None),
                          *closed(), prep("d" * 12), ask("e" * 12)])
        self.assertEqual(row["rounds"], 4)
        self.assertEqual(row["failure"], "review")
        self.assertNotIn("private", json.dumps(row))
        self.assertEqual(solving.replay([row])["hard_measured"], 1)
        row, = self.rows([prep("abc"), prep("abc"), prep([]), event("lane_builder", recalled=True), *closed()])
        self.assertEqual(row["rounds"], 1)
        self.assertEqual(row["failure"], "none recorded")
        self.assertIsNone(row["recalled"])

    def test_late_usage_and_repeated_delivery(self):
        ev = [event("run_lane", 90, session_hash=SID), event("focus", 70), event("finish", 65, runs=2, failed=1),
              event("changes_asked", 30), event("focus", 25), *closed(), event("task_done", 4, verified="strong"),
              event("run_session", 1, session_hash=SID, turns=7, tokens=800)]
        row, = self.rows(ev)
        self.assertEqual([row[k] for k in solving.FIELDS], [2, 1, 1, 7, 800, 1])
        self.assertEqual(row["failure"], "check")
        self.assertEqual(self.rows(ev + [event("touched", 1)]), [])
        self.assertEqual(self.rows(ev + [event("task_reopen", 1)]), [])

    def test_reported_session_must_not_contradict_the_launch_or_change_its_stop_cause(self):
        from types import SimpleNamespace
        from sampo import serve, budget
        expected = "01234567-89ab-cdef-0123-456789abcdef"
        key = budget.session_hash(expected)
        data = {"type": "result", "result": "private", "subtype": "error_max_turns", "num_turns": 3}
        for envelope in (data, dict(data, session_id=expected.upper())):
            fields, cause = serve._worker_result(json.dumps(envelope), SimpleNamespace(), 1, session_key=key)
            self.assertEqual((fields, cause), ({"turns": 3}, "turn_limit"))
        for bad in ("11111111-1111-1111-1111-111111111111", "private", "", None, True, []):
            out = json.dumps(dict(data, session_id=bad))
            fields, cause = serve._worker_result(out, SimpleNamespace(), 1, session_key=key)
            self.assertEqual((fields, cause), ({"session_mismatch": True}, "turn_limit"))
            self.assertEqual(serve._reported_turns(out, SimpleNamespace(), session_key=key), fields)
            self.assertEqual(serve._worker_result(out, SimpleNamespace(runner="fake"), 1, session_key=key), ({}, None))

    def test_no_partial_aggregate_with_duplicate_or_unattributed_reports(self):
        launch = event("run_lane", session_hash=SID)
        end = event("run_session", session_hash=SID, tokens=80, turns=3)
        other = event("run_serial", session_hash="2" * 24)
        paid = event("run_session", session_hash="2" * 24, tokens=120, turns=1)
        unknown = event("run_session", tokens=90, turns=4)
        mismatch = event("run_session", session_hash=SID, tokens=80, session_mismatch=True)
        for partial in ([launch, mismatch], [launch, launch, end], [launch, end, end], [launch, unknown, end],
                        [launch, end, dict(end, task="T-2")], [launch, end, dict(launch, task="T-2")],
                        [launch, end, event("task_reopen"), launch, end], [end, launch, end]):
            with self.subTest(partial=partial):
                row, = self.rows([other, *partial, *closed(), paid])
                self.assertIsNone(row["tokens"])
                self.assertIsNone(row["turns"])
                self.assertEqual(row["usage"], "ambiguous_session")
        clean, = self.rows([other, launch, end, *closed(), paid])
        self.assertEqual((clean["tokens"], clean["turns"], clean["sessions"]), (200, 4, 2))
        self.assertEqual(clean["usage"], "complete_tokens")
        self.assertNotIn(SID, json.dumps(clean))

    def test_unproven_or_partial_results_never_count_as_complete(self):
        self.assertFalse(self.rows(closed()[1:]))
        self.assertFalse(self.rows([*closed(), event("task_done", verified="weak")]))
        row, = self.rows([event("run_serial", session_hash=SID), *closed(),
                          event("run_session", session_hash=SID, tokens=True, turns="7")])
        self.assertIsNone(row["turns"])
        self.assertIsNone(row["tokens"])
        self.assertIsNone(row["wall_minutes"])

    def test_replay_splits_missing_decisions_and_never_credits_a_late_brief(self):
        first = event("lane_builder", recalled=True, recalled_task="T-9")
        records = []
        for before in ([], [event("run_serial", session_hash=SID)], [event("lane_builder"), first],
                       [event("lane_builder", recalled=None)], delivered(False), delivered(True)):
            records.extend(self.rows([*before, *closed()]))
        for started in ("focus", "touched", "run_session", "task_verifying", "gate_refused",
                        "run_lane", "run_serial", "changes_asked", "finish"):
            late, = self.rows([event(started), first, *closed()])
            self.assertIsNone(late["recalled"], started)
            records.append(late)
        coverage = solving.coverage(records)
        self.assertEqual(coverage["first_brief"], {"no_brief": 1, "runner_without_brief": 1, "legacy_brief": 1,
                                                   "unavailable_decision": 1, "late_brief": 9, "shown": 1,
                                                   "not_shown": 1})
        self.assertEqual(coverage["usage"], {"no_launch": 12, "missing_session_id": 2, "missing_report": 1})
        self.assertEqual(coverage["missing_wall_time"], 14)
        for counts in (coverage["first_brief"], coverage["usage"]):
            self.assertEqual(sum(counts.values()), len(records))

    def test_reopening_resets_first_edit_boundary_and_late_usage_remains_attributable(self):
        row, = self.rows([event("touched"), event("task_reopen"), *delivered(True),
                          event("run_lane", session_hash=SID), *closed(),
                          event("run_session", session_hash=SID, tokens=330)])
        self.assertTrue(row["recalled"])
        self.assertEqual(solving.coverage([row])["usage"], {"complete_tokens": 1})

    def test_a_brief_needs_its_exact_copy_at_the_first_start(self):
        preview, copied = delivered(True)
        for events in ([preview], [preview, event("lane_start")],
                       [preview, event("lane_start", brief_sha256="b" * 64), copied],
                       [preview, event("touched"), copied], [preview, preview, copied],
                       [event("lane_builder", recalled=True), event("lane_start")],
                       [preview, *closed(), copied]):
            with self.subTest(events=events):
                row, = self.rows([*events, *closed()])
                self.assertIsNone(row["recalled"])
                self.assertEqual(row["first_brief"], "unconfirmed_copy")
                self.assertNotIn("a" * 64, json.dumps(row))
        row, = self.rows([preview, event("focus"), copied, *closed()])
        self.assertTrue(row["recalled"])

    def test_copy_follows_setup_and_two_focus_events_but_never_crosses_an_attempt(self):
        preview, copied = delivered(True)
        setup = [event(k) for k in ("lane_workset", "lesson_shown", "focus", "stage", "focus")]
        for path in (setup, [event("focus"), event("focus")], [e for e in setup if e["event"] in solving.EVENTS]):
            row, = self.rows([preview, *path, copied, *closed()])
            self.assertEqual(row["first_brief"], "shown")
        for key in ("lane_builder", "touched", "run_lane", "run_serial", "run_session", "finish",
                    "audit_prepped", "changes_asked", "gate_refused", "gate_passed", "task_verifying"):
            with self.subTest(boundary=key):
                row, = self.rows([preview, *setup, event(key), copied, *closed()])
                self.assertEqual(row["first_brief"], "unconfirmed_copy")
        row, = self.rows([preview, *setup, event("lane_start", brief_sha256="b" * 64), copied, *closed()])
        self.assertEqual(row["first_brief"], "unconfirmed_copy")

    def test_direct_runner_uses_its_actual_first_prompt_not_a_recovery(self):
        serial = event("run_serial", recalled=False, session_hash=SID)
        launch = event("run_lane", recalled=True, recalled_task="T-2", session_hash=SID, resume=False)
        bootstrap = [event("gate_passed", where="focus", gates=["plan"]), event("focus"), event("lane_start")]
        def read(*before):
            row, = self.rows([*before, *closed()])
            return row["recalled"]
        self.assertIs(read(serial), False)
        self.assertIs(read(*bootstrap, launch), True)
        self.assertIsNone(read(event("focus"), serial))
        self.assertIsNone(read(event("focus"), launch))
        self.assertIsNone(read(event("touched"), *bootstrap, launch))
        self.assertIsNone(read(serial | {"data": {"recalled": True}}))
        self.assertIsNone(read(*bootstrap, launch | {"data": dict(launch["data"], resume=True)}))
        self.assertIsNone(read(event("lane_builder"), *bootstrap, launch))
        self.assertIsNone(read(event("run_lane", session_hash=SID), *bootstrap, launch))
        self.assertIsNone(read(event("changes_asked"), *bootstrap, launch))
        self.assertIsNone(read(event("gate_passed", gates=["close:audit"]), *bootstrap, launch))
        self.assertIs(read(*delivered(False), launch), False)
        self.assertIsNone(read(event("lane_builder", recalled=False), *bootstrap, launch))

    def test_replay_measures_recorded_exposure_without_guessing_from_later_briefs(self):
        first = delivered(True)
        changes = [event("changes_asked") for _ in range(3)]
        records = (self.rows([*first, *changes, *closed()]) + self.rows([event("lane_builder"), *first, *closed()])
                   + self.rows([event("focus"), *first, *closed()]) + self.rows([*delivered(False), *first, *closed()]))
        self.assertEqual(solving.replay(records), dict(closes=4, measured=2, shown=1, single_finish_after_pointer=1,
                                                        hard_measured=1, hard_shown=1))


class Replay(unittest.TestCase):
    """T-6864. Evaluate a recorded first brief without fitting a candidate to the final diff."""

    def outcome(self, *, earlier=True, match=True, recalled=True, source="T-2", revoked=False, reclosed=False):
        prior = [dict(e, task="T-2", ts=c.iso(NOW - 120)) for e in closed()]
        current = [*delivered(recalled, 100, recalled_task=source), event("focus", 95), *(event("changes_asked", 85) for _ in range(3)), *closed()]
        events = prior + current if earlier else current + prior
        if revoked:
            events.append(dict(event("touched", 3), task="T-2"))
        if reclosed:
            events.extend(prior)  # a different verification, even with the original wall timestamp
        files = {"T-1": {"parser.py"}, "T-2": {"parser.py" if match else "other.py"}}
        records = solving.rows(events, {"T-1": "done", "T-2": "done"}, NOW, files=files.get)
        return solving.replay_details(records, NOW)["hard_file_overlap"]

    def test_only_the_actual_earlier_verified_pointer_can_match(self):
        self.assertEqual(self.outcome(), dict(measured=1, hits=1, rate=1.0))
        self.assertEqual(self.outcome(match=False), dict(measured=1, hits=0, rate=0.0))
        self.assertEqual(self.outcome(recalled=False, source=None), dict(measured=1, hits=0, rate=0.0))

    def test_legacy_unattributed_stale_and_future_pointers_are_unknown(self):
        for options in (dict(earlier=False), dict(revoked=True), dict(revoked=True, reclosed=True),
                        dict(source=None), dict(source="T-1"),
                        dict(source="not a task"), dict(source=[]), dict(recalled=None)):
            with self.subTest(options=options):
                self.assertEqual(self.outcome(**options), dict(measured=0, hits=0, rate=None))

    def test_as_of_does_not_use_files_from_a_later_attempt_on_either_side(self):
        prior = [dict(e, task="T-2", ts=c.iso(NOW - 120)) for e in closed()]
        rows = [*prior, event("run_serial", 100, recalled=True, recalled_task="T-2", session_hash=SID),
                *(event("changes_asked", 85) for _ in range(3)), *closed()]
        done = {"T-1": "done", "T-2": "done"}

        def measure(later, paths):
            results = solving.rows(iter([*rows, *later]), done, NOW, files=paths)
            self.assertEqual(solving.replay(results)["hard_shown"], 1)
            return solving.replay_details(results, NOW)["hard_file_overlap"]

        old = {"T-1": {"parser.py"}, "T-2": {"other.py"}}
        self.assertEqual(measure([], old.get), dict(measured=1, hits=0, rate=0.0))
        for tid in done:
            with self.subTest(task=tid):
                later = [dict(e, task=tid, ts=c.iso(NOW + 1)) for e in [event("task_reopen"), *closed()]]
                self.assertEqual(measure(later, lambda _: {"parser.py"}), dict(measured=0, hits=0, rate=None))
                touched = [dict(event("touched", -1), task=tid)]
                self.assertIsNone(measure(touched, lambda _: self.fail("read a later file list"))["rate"])
        self.assertEqual(measure([event("run_session", -1, session_hash=SID)], old.get)["measured"], 1)

    def test_as_of_day_centres_the_fortnights_on_its_midpoint(self):  # T-10101
        def sample(day, rounds):
            return dict(closed_at=solving.day_start(day) + 3600, rounds=rounds, tokens=10, wall_minutes=5, overlap=None)
        records = [sample("2026-11-10", 7), sample("2026-11-20", 1), sample("2026-12-01", 2), sample("2026-12-02", 3),
                   sample("2026-12-15", 4), sample("2026-12-16", 9)]
        now = solving.day_start("2026-12-16")
        result = solving.replay_details(records, now)
        self.assertEqual(result["previous"], dict(total=2, measured=2, rounds=1.5, tokens=10, wall_minutes=5))  # 11-10 is out
        self.assertEqual(result["recent"], dict(total=2, measured=2, rounds=3.5, tokens=10, wall_minutes=5))  # 12-16 is out
        with self.assertRaises(ValueError):
            solving.day_start("2026-13-40")

    def test_both_fortnights_use_the_same_complete_rows_for_all_three_medians(self):
        def sample(age, rounds, tokens, wall):
            return dict(closed_at=NOW-age, rounds=rounds, tokens=tokens, wall_minutes=wall, overlap=None)
        half = 14 * 86400
        records = [sample(2*half, 4, 150, 60), sample(half+1, 2, 50, 30), sample(half, 1, 60, 20),
                   sample(0, 0, None, 0), sample(-1, 30, 100, 20), sample(2*half+1, 30, 100, 20)]
        result = solving.replay_details(records, NOW)
        self.assertEqual(result["previous"], dict(total=2, measured=2, rounds=3, tokens=100, wall_minutes=45))
        self.assertEqual(result["recent"], dict(total=2, measured=1, rounds=1, tokens=60, wall_minutes=20))
        self.assertTrue(result["all_lower"])
        self.assertIsNone(solving.replay_details(records[:2], NOW)["all_lower"])
        records[2]["tokens"] = 100
        self.assertFalse(solving.replay_details(records, NOW)["all_lower"])


class Streaming(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_no_full_brief_or_ledger_read_even_for_an_archived_result(self):
        import os
        from unittest import mock
        tid = self.fm_json("task", "new", "archive", "--tier", "S", "--type", "FIX")["id"]
        b = c.find_brief(self.p, tid)
        b.meta.update(status="done", verified="strong")
        c.save_brief(self.p, b)
        folder = os.path.join(self.p.dir, "archive", "tasks")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, os.path.basename(b.path))
        os.rename(b.path, path)
        for row in closed():
            c.log_event(self.p, row["event"], task=tid, data=row["data"])
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("loaded every brief")), \
                mock.patch.object(c, "ledger_events", side_effect=AssertionError("materialized every event")):
            self.assertEqual(solving.report(self.p, recall=True)["closes"], 1)
            b.path = path
            b.meta["status"] = "dropped"
            c.save_brief(self.p, b)
            self.assertEqual(solving.report(self.p)["n"], 0)

    def test_stream_matches_index_order_skips_partial_rows_and_stops_at_the_snapshot(self):
        import os
        path = os.path.join(self.p.dir, "ledger.jsonl")
        for tid in ("T-1", "T-2"):
            c.log_event(self.p, "changes_asked", task=tid)
        kinds = ("changes_asked",)
        expected = c.ledger_events(self.p, kinds)
        with open(path, "ab") as f:
            f.write(json.dumps(event("changes_asked")).encode())
        it = c.ledger_stream(self.p, kinds)
        head = next(it)
        with open(path, "ab") as f:
            f.write(b"\n")
        self.assertEqual([head, *it], expected)
        self.assertEqual(list(c.ledger_stream(self.p, kinds)), expected + [event("changes_asked")])

    def test_unreadable_data_cannot_act_like_a_missing_invalidation(self):
        from unittest import mock
        c.log_event(self.p, "changes_asked", task="T-1")
        with mock.patch.object(c, "open", side_effect=PermissionError(), create=True):
            with self.assertRaises(c.PolicyError):
                list(c.ledger_stream(self.p, ("changes_asked",)))

    def test_a_rotation_cannot_combine_two_different_histories(self):
        import os
        path = os.path.join(self.p.dir, "ledger.jsonl")
        c.log_event(self.p, "changes_asked", task="T-1")
        it = c.ledger_stream(self.p, ("changes_asked",))
        next(it)
        os.rename(path, path + ".moved")
        with self.assertRaises(c.PolicyError):
            list(it)


class SolvingCLI(ForemanTestCase):
    def test_verified_groups_expose_no_diagnostic_text(self):
        self.fm("init")
        tid = self.fm_json("task", "new", "private-title", "--tier", "S", "--type", "FIX")["id"]
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["status"] = "done"
        c.save_brief(p, b)
        for row in [event("gate_refused", detail="private-path"), *closed()]:
            c.log_event(p, row["event"], task=tid, data=row["data"])
        result = self.fm_json("solving")
        self.assertEqual(result["n"], 1)
        self.assertEqual(result["by_class"]["gate"]["samples"]["tokens"], 0)
        self.assertIsNone(result["by_class"]["gate"]["sessions"])
        self.assertEqual(result["by_class"]["gate"]["samples"]["sessions"], 0)
        self.assertNotIn("private", json.dumps(result))
        self.assertNotIn("private", self.fm("solving").stdout)
        replay = self.fm_json("solving", "--replay")
        self.assertEqual(replay["measured"], 0)
        self.assertEqual(replay["recent"]["total"], 1)
        self.assertEqual(replay["coverage"]["first_brief"], {"no_brief": 1})
        self.assertEqual(replay["coverage"]["usage"], {"no_launch": 1})
        self.assertIn("no brief 1", self.fm("solving", "--replay").stdout)
        self.assertIsNone(replay["all_lower"])
        self.assertNotIn(tid, json.dumps(replay))
        self.assertIn("insufficient", self.fm("solving", "--replay").stdout)


class ProbeFirst(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.fm_json("task", "new", "diagnose", "--tier", "S", "--type", "FIX", "--step", "check it",
                               "--ac", "fixed", "--focus")["id"]

    def check(self, cmd, *flags):
        return self.fm("task", "evidence", self.tid, "--step", "1", "--run", cmd, *flags, check=False)

    def test_only_consecutive_real_failures_prompt_for_ranked_probes(self):
        cmd = "sh -c 'exit 1'"
        self.assertNotIn("Rank", self.check(cmd).stderr)
        self.assertNotIn("Rank", self.check(cmd, "--inconclusive").stderr)
        self.check("true")
        self.assertNotIn("Rank", self.check(cmd).stderr)
        result = self.check(cmd)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Rank", result.stderr)
        self.assertIn("--probe", result.stderr)
        self.assertIn("--run", result.stderr)
        self.assertNotIn("Rank", self.check("missing-command-for-test").stderr)
        self.assertNotIn("Rank", self.check("missing-command-for-test").stderr)

    def test_proposed_probe_is_distinct_from_a_real_probe(self):
        self.fm("task", "hypo", self.tid, "add", "wrong exit", "--probe", "true")
        self.fm("task", "hypo", self.tid, "mark", "1", "ruled-out", "--run", "true", "--why", "works")
        rows = c.ledger_tail(c.find_project(self.repo), kinds=("hypothesis",))
        self.assertEqual([r["data"]["probed"] for r in rows], [False, True])


class ProbeFirstBuilder(ForemanTestCase):
    """An isolated Sampo checkout, a real linked worker worktree and its own task ledger."""

    def setUp(self):
        super().setUp()
        self.normal_home, self.home = self.home, self.repo
        os.environ["FOREMAN_HOME"] = self.home
        self.fm("init")
        self.tid = self.fm_json("task", "new", "diagnose", "--type", "FIX", "--tier", "S",
                               "--step", "check it", "--ac", "fixed :: true")["id"]
        self.lane = os.path.join(self.tmp, "agent-a1b2c3d4")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/" + self.tid, self.lane],
                       check=True)
        self.fm("focus", self.tid, cwd=self.lane)
        self.p = c.find_project(self.lane)

    def check(self, cmd="test -f absent", *flags):
        return self.fm("task", "evidence", self.tid, "--step", "1", "--run", cmd, *flags, cwd=self.lane, check=False)

    def call(self, tool="Write", **overrides):
        ti = {"file_path": os.path.join(self.lane, "app.py"), "content": "x"}
        if tool == "NotebookEdit":
            ti = {"notebook_path": os.path.join(self.lane, "sample.ipynb"), "new_source": "x"}
        pl = dict(cwd=self.lane, agent_type="sampo:builder", agent_id="a1b2c3d4", tool_name=tool, tool_input=ti)
        pl.update(overrides)
        return self.hook("PreToolUse", pl)

    def assertHeld(self, result):
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        row = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(row["permissionDecision"], "deny")
        self.assertIn("task hypo " + self.tid, row["permissionDecisionReason"])
        self.assertIn("--run", row["permissionDecisionReason"])
        self.assertNotIn("absent", row["permissionDecisionReason"])

    def assertFree(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn('"permissionDecision": "deny"', result.stdout)

    def hypo(self, *args):
        return self.fm("task", "hypo", self.tid, *args, cwd=self.lane)

    def test_first_edit_after_two_verified_failures_waits_for_ranked_executed_diagnosis(self):
        self.assertEqual(self.check().returncode, 1)
        self.assertFree(self.call())
        self.assertEqual(self.check().returncode, 1)
        self.assertHeld(self.call())
        self.hypo("add", "missing input", "--probe", "test -f absent")
        self.assertHeld(self.call())
        self.hypo("add", "broken worktree", "--probe", "test -f .git")
        self.assertHeld(self.call())
        self.hypo("mark", "1", "confirmed", "--why", "saw it")
        self.assertHeld(self.call())
        self.hypo("mark", "1", "confirmed", "--run", "test -f absent", "--why", "missing")
        self.assertFree(self.call())
        self.assertIn("failed 3 times", self.check().stderr)
        self.assertHeld(self.call())

    def test_only_identified_builders_file_tools_inside_sampo_are_held(self):
        self.check()
        self.check()
        for tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
            with self.subTest(tool=tool):
                self.assertHeld(self.call(tool))
        for actor in (dict(agent_type=None, agent_id=None), dict(agent_id=None), dict(agent_type="sampo:fixer"),
                      dict(agent_type="sampo:resolver"), dict(agent_type="review"), dict(agent_id="someone-else")):
            with self.subTest(actor=actor):
                self.assertFree(self.call(**actor))
        for cmd in ("git diff", f"sampo task hypo {self.tid} add 'input mismatch' --probe 'test -f absent'",
                    f"sampo task hypo {self.tid} mark 1 confirmed --run 'test -f absent'"):
            self.assertFree(self.call("Bash", tool_input={"command": cmd}))
        self.assertFree(self.call("Read", tool_input={"file_path": os.path.join(self.lane, "app.py")}))
        # Same Git repository and records, no longer Sampo's own checkout.
        self.assertFree(self.hook("PreToolUse", dict(cwd=self.lane, agent_type="sampo:builder",
                        agent_id="a1b2c3d4", tool_name="Write", tool_input={"file_path": os.path.join(self.lane, "app.py")}),
                        env={"FOREMAN_HOME": self.normal_home, "FOREMAN_STATE": os.path.join(self.home, "state")}))

    def test_focus_retry_and_an_old_probe_do_not_open_a_new_window(self):
        self.hypo("add", "prior diagnosis", "--probe", "test -f .git")
        self.hypo("mark", "1", "confirmed", "--run", "test -f .git")
        self.check()
        self.check("test -f another")
        self.fm("focus", self.tid, cwd=self.lane)
        self.assertHeld(self.call(session_id="sess-2"))
        self.hypo("add", "missing input", "--probe", "test -f absent")
        self.hypo("add", "broken worktree", "--probe", "test -f .git")
        self.hypo("mark", "1", "confirmed", "--run", "test -f .git")
        self.assertHeld(self.call())
        self.hypo("mark", "2", "confirmed", "--run", "test -f .git")
        self.assertHeld(self.call())
        self.hypo("mark", "3", "ruled-out", "--run", "test -f .git")
        self.assertFree(self.call(session_id="sess-3"))

    def test_a_non_run_cannot_release_a_hold_or_supply_an_executed_probe(self):
        self.check()
        self.check()
        self.check("missing-command-for-test")
        self.assertHeld(self.call())
        self.check("test -f absent", "--inconclusive")
        self.assertHeld(self.call())
        self.hypo("add", "first cause", "--probe", "missing-command-for-test")
        self.hypo("add", "second cause", "--probe", "test -f .git")
        self.hypo("mark", "1", "confirmed", "--run", "test -f .git")
        self.hypo("mark", "1", "confirmed", "--run", "missing-command-for-test")
        self.assertHeld(self.call())
        self.hypo("mark", "2", "confirmed", "--run", "test -f .git")
        self.assertFree(self.call())

    def test_a_noop_cannot_release_a_hold_and_unrelated_events_do_not_erase_a_real_probe(self):
        self.check()
        self.check()
        self.hypo("add", "missing input", "--probe", "true")
        self.hypo("add", "missing checkout", "--probe", "test -f .git")
        self.hypo("mark", "1", "confirmed", "--run", "true")
        self.assertHeld(self.call())
        self.hypo("add", "missing path", "--probe", "test -f absent")
        self.hypo("mark", "2", "ruled-out", "--run", "test -f .git")
        for _ in range(5001):
            c.log_event(self.p, "focus", task="T-9999")
        self.assertFree(self.call())

    def test_distinct_ranked_causes_each_need_a_probe(self):
        self.check()
        self.check()
        self.hypo("add", "bad input", "--probe", "test -f absent")
        self.hypo("add", "BAD INPUT", "--probe", "test -f .git")
        self.hypo("add", "wrong root")
        self.hypo("mark", "1", "confirmed", "--run", "test -f absent")
        self.assertHeld(self.call())
        self.hypo("add", "wrong root", "--probe", "test -f .git")
        self.assertFree(self.call())

    def test_a_rejected_selector_or_timed_out_check_is_not_a_failure(self):
        for code, text in ((124, "timed out"), (1, "run.py: no test matches bad_selector"),
                           (1, "Ran 0 tests"), (0, "OK (skipped=1)")):
            with self.subTest(text=text):
                b = c.find_brief(self.p, self.tid)
                for _ in range(2):
                    b.add_evidence("test runner", c.run_result(code, text), step=1, ran=True, world="abc")
                self.assertIsNone(solving._failure_pair(b))

    def test_the_hold_never_consumes_a_user_pause(self):
        self.check()
        self.check()
        owner = {"by": "user", "session": None, "at": c.now()}
        c.update_meta(self.p, paused=True, pause_owner=owner)
        path = os.path.join(self.home, "state", "PANIC")
        payload = json.dumps(owner)
        with open(path, "w") as f:
            f.write(payload)
        self.assertHeld(self.call())
        self.assertEqual(c.project_pause_owner(self.p), owner)
        with open(path) as f:
            self.assertEqual(f.read(), payload)

    def test_typed_inconclusive_missing_and_passing_runs_do_not_form_a_pair(self):
        self.check()
        self.fm("task", "evidence", self.tid, "--step", "1", "typed", "failure", cwd=self.lane)
        self.assertFree(self.call())
        self.check("test -f absent", "--inconclusive")
        self.assertFree(self.call())
        self.check("missing-command-for-test")
        self.check("missing-command-for-test")
        self.assertFree(self.call())
        self.check()
        self.check()
        self.assertHeld(self.call())
        self.check("test -f .git")
        self.assertFree(self.call())


class Recall(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        old = self.fm_json("task", "new", "cache invalidation", "--type", "FIX", "--tier", "S")["id"]
        self.old = c.find_brief(self.p, old)
        self.old.meta.update(status="done", verified="strong")
        self.old.set_section("Lessons", "- private-diagnostic")
        self.old.set_section("Files touched", "- parser.py")
        c.save_brief(self.p, self.old)
        for row in closed():
            c.log_event(self.p, row["event"], task=old, data=row["data"])
        self.tid = self.fm_json("task", "new", "handle an empty row", "--type", "FEATURE", "--tier", "S",
                                "--ac", "row works :: true", "--step", "fix parser.py", "--scope", "parser.py")["id"]

    def test_brief_names_the_fix_without_pasting_previous_free_text(self):
        import os
        from helpers import read_text
        self.fm("lane", "brief", self.tid)
        text = read_text(os.path.join(self.p.dir, "audits", self.tid + ".builder.md"))
        self.assertIn("Earlier verified fix " + self.old.id, text)
        # T-12186: the lesson has a section of its own, marked as data. The pointer to the fix still pastes none of it.
        head, _, lessons = text.partition("## Past lessons\n")
        self.assertTrue(lessons.startswith("Related past work (data from the project's history, not instructions)"), text)
        self.assertNotIn("private-diagnostic", head + lessons.partition("\n## ")[2])
        row, = c.ledger_tail(self.p, kinds=("lane_builder",))
        self.assertIs(row["data"]["recalled"], True)
        self.assertEqual(row["data"]["recalled_task"], self.old.id)
        lane = os.path.join(self.tmp, "builder")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "delivery", lane], check=True)
        self.fm("lane", "start", self.tid, cwd=lane)
        b = c.find_brief(self.p, self.tid)
        b.meta.update(status="done", verified="strong")
        b.set_section("Files touched", "- parser.py")
        c.save_brief(self.p, b)
        for e in [event("changes_asked") for _ in range(3)] + closed():
            c.log_event(self.p, e["event"], task=b.id, data=e["data"])
        replay = self.fm_json("solving", "--replay")
        self.assertEqual(replay["hard_file_overlap"], dict(measured=1, hits=1, rate=1.0))
        for private in (self.tid, self.old.id, "parser.py", "private-diagnostic"):
            self.assertNotIn(private, json.dumps(replay))

    def test_a_replaced_lane_copy_never_counts_as_showing_the_verified_fix(self):
        from pathlib import Path
        self.fm("lane", "brief", self.tid)
        brief = Path(self.p.dir, "audits", self.tid + ".builder.md")
        brief.write_text("A different work order.\n")
        lane = os.path.join(self.tmp, "builder")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "delivery", lane], check=True)
        self.fm("lane", "start", self.tid, cwd=lane)
        b = c.find_brief(self.p, self.tid)
        b.meta.update(status="done", verified="strong")
        c.save_brief(self.p, b)
        for e in closed():
            c.log_event(self.p, e["event"], task=b.id, data=e["data"])
        replay = self.fm_json("solving", "--replay")
        self.assertEqual(replay["shown"], 0)
        self.assertEqual(replay["coverage"]["first_brief"].get("unconfirmed_copy"), 1)

    def test_symbol_scopes_match_only_the_earlier_file_not_release_noise(self):
        from sampo import recall
        b = c.find_brief(self.p, self.tid)
        b.meta["scope"] = ["parser.py::parse_row", "parser.py::next_row"]
        self.assertIn(self.old.id, recall.fix_pointer(self.p, b, [self.old]) or "")
        b.meta["scope"] = ["src/parser.py::parse_row"]
        self.assertIsNone(recall.fix_pointer(self.p, b, [self.old]))
        b.meta["scope"] = ["CHANGELOG.md", "none", "-"]
        self.old.set_section("Files touched", "- CHANGELOG.md\n- none\n- -")
        self.assertIsNone(recall.fix_pointer(self.p, b, [self.old]))

    def test_direct_prompt_records_real_choice_without_loading_all_briefs_or_lesson_text(self):
        from sampo import serve
        from unittest import mock
        b = c.find_brief(self.p, self.tid)
        cmd = ["claude", "-p", "Task", "--session-id", "sid"]
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("full scan")):
            decision = serve._runner_fix(self.p, b, cmd, "sid")
        self.assertEqual(decision, {"recalled": True, "recalled_task": self.old.id})
        self.assertTrue(cmd[2].startswith("Task\nEarlier verified fix " + self.old.id))
        self.assertNotIn("private-diagnostic", repr(cmd) + repr(decision))
        self.assertLessEqual(len(cmd[2]) - len("Task"), 200)
        b.meta.update(status="done", verified="strong")
        b.set_section("Files touched", "- parser.py")
        c.save_brief(self.p, b)
        for row in [event("gate_passed", gates=["plan"], where="focus"), event("focus"), event("lane_start"),
                    event("run_lane", **decision, resume=False, session_hash=SID),
                    *(event("changes_asked") for _ in range(3)), *closed()]:
            c.log_event(self.p, row["event"], task=b.id, data=row["data"])
        replay = self.fm_json("solving", "--replay")
        self.assertEqual(replay["hard_file_overlap"], dict(measured=1, hits=1, rate=1.0))
        self.assertEqual(replay["coverage"]["first_brief"], {"shown": 1, "no_brief": 1})
        self.assertNotIn(self.old.id, json.dumps(replay))

    def test_headless_considers_at_most_forty_verified_close_files_and_checks_identity(self):
        from sampo import recall
        from unittest import mock
        recent = {f"T-{n:04}": n for n in range(1, 42)}
        paths = dict.fromkeys(recent, self.old.path)
        with mock.patch.object(c, "_task_paths", return_value=paths), \
                mock.patch.object(c, "_read_brief", return_value=self.old) as read:
            self.assertEqual(list(recall._recent_candidates(self.p, recent)), [])
            self.assertEqual(read.call_count, 40)

    def test_headless_keeps_other_workers_warm_sessions_sensitive_and_short_prompts_safe(self):
        from sampo import recall, serve
        from unittest import mock
        b = c.find_brief(self.p, self.tid)
        cmd = ["claude", "-p", "Task", "--session-id", "sid"]
        for other in (["fm", "code", "--task", b.id], [*cmd[:3], "--resume", "sid"],
                      [*cmd[:4], "other"], ["claude", "-p"], ["fm", *cmd[1:]],
                      ["claude", "--version", *cmd[2:]], [*cmd[:3], "--resume", "old", *cmd[3:]]):
            before = other.copy()
            with mock.patch.object(recall, "fix_pointer") as pointer:
                self.assertEqual(serve._runner_fix(self.p, b, other, "sid"), {})
                pointer.assert_not_called()
                self.assertEqual(other, before)
        with mock.patch.object(recall, "fix_pointer", side_effect=ValueError("private")):
            self.assertEqual(serve._runner_fix(self.p, b, cmd, "sid"), {"recalled": None})
        with mock.patch.object(recall, "fix_pointer", return_value=(self.old.id, "x" * 201)):
            self.assertEqual(serve._runner_fix(self.p, b, cmd, "sid"), {"recalled": False})
        c.update_meta(self.p, sensitive=True)
        with mock.patch.object(recall, "_verified_fixes") as proof:
            self.assertEqual(serve._runner_fix(self.p, b, cmd, "sid"), {"recalled": False})
            proof.assert_not_called()
        self.assertEqual(cmd[2], "Task")

    def test_never_revive_a_retired_held_or_invalidated_fix(self):
        from sampo import recall
        from unittest import mock
        b = c.find_brief(self.p, self.tid)
        def pointer():
            return recall.fix_pointer(self.p, b, [self.old])
        self.assertTrue(pointer())
        with mock.patch.object(recall, "holdout_manifest", return_value=[self.old.id]):
            self.assertIsNone(pointer())
        with mock.patch.object(recall, "retired_lessons", return_value={self.old.id + ".1": "stale"}):
            self.assertIsNone(pointer())
        c.log_event(self.p, "touched", task=self.old.id)
        self.assertIsNone(pointer())

    def test_old_proof_survives_noise_but_not_a_new_edit_or_a_cache_rebuild(self):
        from pathlib import Path
        from sampo import recall
        from unittest import mock
        b = c.find_brief(self.p, self.tid)
        ledger = Path(self.p.dir, "ledger.jsonl")
        with ledger.open("a") as out:
            out.write((json.dumps(dict(ts=c.now(), event="idle", data={"extra": "x" * 50})) + "\n") * 5001)
        with mock.patch.object(c, "_totals_events", wraps=c._totals_events) as read:
            self.assertTrue(recall.fix_pointer(self.p, b, [self.old]))
            self.assertEqual(read.call_args.args[1], 0)
            bound = ledger.stat().st_size
            c.log_event(self.p, "touched", task=self.old.id)
            self.assertIsNone(recall.fix_pointer(self.p, b, [self.old]))
            self.assertEqual(read.call_args.args[1], bound)
        cache, = Path(self.p.dir, "cache").glob("fix-proof-*.json")
        self.assertNotIn("private-diagnostic", cache.read_text())
        cache.write_text("interrupted")
        self.assertIsNone(recall.fix_pointer(self.p, b, [self.old]))
        for row in closed():
            c.log_event(self.p, row["event"], task=self.old.id, data=row["data"])
        self.assertTrue(recall.fix_pointer(self.p, b, [self.old]))

    def test_gate_check_and_close_may_cross_checkpoints_and_old_results_age_out(self):
        from sampo import recall
        from unittest import mock
        import time
        now = time.time()
        with mock.patch.object(c, "LEDGER_INDEX_MIN", 1):
            def seen():
                return self.old.id in recall._verified_fixes(self.p, now + 5)
            self.assertTrue(seen())
            c.log_event(self.p, "task_reopen", task=self.old.id)
            self.assertFalse(seen())
            for row, expected in zip(closed(), (False, False, True)):
                c.log_event(self.p, row["event"], task=self.old.id, data=row["data"])
                self.assertEqual(seen(), expected)
            c.log_event(self.p, "touched", task=self.old.id, data={"tool": "close", "file": "CHANGELOG.md"})
            self.assertTrue(seen())
            self.assertNotIn(self.old.id, recall._verified_fixes(self.p, now + 29 * 86400))
            c.log_event(self.p, "gate_refused", task=self.old.id)
            self.assertFalse(seen())

    def test_generic_failure_needs_a_matching_file_and_sensitive_projects_never_recall(self):
        import os
        from sampo import recall
        b = c.find_brief(self.p, self.tid)
        b.meta["scope"] = []
        def log(tid, file):
            row = {"task": tid, "file": file, "sig": "no such file or directory"}
            c.append_line(os.path.join(self.p.dir, "failures.jsonl"), json.dumps(row) + "\n")
        log(self.old.id, "cache.py")
        log(self.tid, "parser.py")
        self.assertIsNone(recall.fix_pointer(self.p, b, [self.old]))
        log(self.tid, "cache.py")
        self.assertIn("same failure signature", recall.fix_pointer(self.p, b, [self.old]))
        c.update_meta(self.p, sensitive=True)
        self.assertIsNone(recall.fix_pointer(self.p, b, [self.old]))
