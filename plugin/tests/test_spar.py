# map-links: plugin/lib/sampo/spar.py plugin/lib/sampo/night.py
"""T-3281: sampo spar feeds mutated hook payloads (malformed, huge, unicode, raw, missing fields) through every hook event
in a temp home, stops at its time bound, and files each distinct traceback once as a FIX with a sandboxed replay. The
nightly job runs it at idle priority."""
import json
import os
import random
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import drill, hooks, night, spar

KINDS = {"malformed", "huge", "unicode", "missing", "raw"}
TB = 'Traceback (most recent call last):\n  File "hook", line 9, in main\nKeyError: boom\n'
STOP = ("Stop", '{"stop_hook_active": false}', TB, 0)


class FakeDay:
    """A stand-in for drill.Day, so the run tests execute no real hook."""

    def __init__(self, home):
        self.env, self.home, self.repo = {}, home, home
        self.log = os.path.join(home, "hooks.log")
        self.removed = False

    def remove(self):
        self.removed = True


class BrokenDay(FakeDay):
    def fm(self, *a):
        raise RuntimeError("setup failed")


def quick(day, event, body, timeout):
    time.sleep(0.01)
    return 0, "", "", False


class Mutate(ForemanTestCase):
    def test_the_same_seed_gives_the_same_variants(self):
        seed = ("UserPromptSubmit", {"prompt": "fix the thing"})
        self.assertEqual(list(spar.mutate(seed, random.Random(4))), list(spar.mutate(seed, random.Random(4))))
        self.assertNotEqual(list(spar.mutate(seed, random.Random(4))), list(spar.mutate(seed, random.Random(5))))

    def test_every_seed_yields_all_the_kinds(self):
        self.assertTrue(spar.SEEDS, "the seeds are the hook events")
        for seed in spar.SEEDS:
            self.assertTrue(KINDS <= {k for k, _ in spar.mutate(seed, random.Random(1))}, seed[0])

    def test_every_hook_event_is_seeded(self):
        # PreToolUse is the fail-closed guard: hooks.main routes it to _pre_tool_use before HANDLERS, so it is not a HANDLERS key
        self.assertEqual({e for e, _ in spar.SEEDS}, set(hooks.HANDLERS) | {"PreToolUse"})
        self.assertTrue(all(isinstance(p, dict) for _, p in spar.SEEDS))

    def test_no_seeds_means_no_mutants_so_the_loop_ends(self):
        with mock.patch.object(spar, "SEEDS", ()):
            self.assertEqual(list(spar._mutants(random.Random(1))), [])

    def test_each_kind_is_what_its_name_says(self):
        seed = ("PreToolUse", {"tool_name": "Edit", "tool_input": {"file_path": "README.md"}})
        first = {}
        for kind, body in spar.mutate(seed, random.Random(1)):
            first.setdefault(kind, body)
        with self.assertRaises(ValueError):
            json.loads(first["malformed"])
        self.assertGreaterEqual(len(first["huge"]), 100_000)
        self.assertTrue(any(ord(ch) > 127 for ch in first["unicode"]), "non-ASCII chars reach the hook raw")
        self.assertLess(len(json.loads(first["missing"])), len(seed[1]), "a field is gone")

    def test_the_raw_kind_is_not_utf8(self):
        seed = ("Stop", {"stop_hook_active": False})
        raw = dict(spar.mutate(seed, random.Random(1)))["raw"]
        with self.assertRaises(UnicodeEncodeError):
            raw.encode("utf-8")  # a lone surrogate: the bytes the hook reads are invalid UTF-8


class Run(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fake = FakeDay(self.tmp)

    def run_with(self, exec_fn, seed, budget, upto=None):
        with mock.patch.object(spar, "_day", return_value=self.fake), mock.patch.object(spar, "_exec", exec_fn):
            return spar.run(seed, budget, upto=upto)

    def test_a_planted_traceback_is_one_crash_with_its_event_payload_stderr_and_index(self):
        def planted(day, event, body, timeout):
            return (1, "", TB, False) if event == "Stop" else (0, "", "", False)

        r = self.run_with(planted, 1, 1)
        self.assertEqual(len(r["crashes"]), 1, "one signature, one crash entry")
        event, body, tail, k = r["crashes"][0]
        self.assertEqual(event, "Stop")
        self.assertIsInstance(body, str)
        self.assertIn("KeyError: boom", tail)
        self.assertIsInstance(k, int)
        self.assertTrue(self.fake.removed, "the temp home is removed")

    def test_a_hook_that_hangs_before_the_bound_is_a_crash(self):
        def hang(day, event, body, timeout):
            return (-1, "", "", True) if event == "Stop" else (0, "", "", False)

        r = self.run_with(hang, 1, 1)
        self.assertIn("timed out", " ".join(tail for ev, _, tail, _k in r["crashes"] if ev == "Stop"))

    def test_the_time_bound_stops_the_run_and_still_reports(self):
        r = self.run_with(quick, 3, 0.5)
        self.assertGreater(r["ran"], 0)
        self.assertLess(r["elapsed"], 0.5 + 3)
        self.assertEqual(r["crashes"], [])
        self.assertEqual(r["budget_s"], 0.5)

    def test_a_zero_budget_is_a_well_formed_empty_report(self):
        r = self.run_with(quick, 3, 0.0)
        self.assertEqual(r["ran"], 0)
        self.assertEqual(r["crashes"], [])

    def test_an_unbounded_run_needs_a_replay_index_or_it_never_ends(self):
        with self.assertRaises(ValueError):
            self.run_with(quick, 3, None)

    def test_replay_reruns_the_same_mutants_and_the_crash_recurs(self):
        seen = []

        def third(day, event, body, timeout):
            seen.append(body)
            return (1, "", TB, False) if len(seen) == 3 else (0, "", "", False)

        first = self.run_with(third, 5, 60, upto=3)
        self.assertEqual(len(first["crashes"]), 1)
        k = first["crashes"][0][3]
        self.assertEqual(k, 2, "the third mutant")
        bodies = list(seen)
        seen.clear()
        again = self.run_with(third, 5, None, upto=k + 1)
        self.assertEqual(seen, bodies, "the same mutants, in the same order")
        self.assertEqual(spar.signature(again["crashes"][0]), spar.signature(first["crashes"][0]))

    def test_the_hook_ceiling_scales_with_load(self):
        with mock.patch("sampo.core.load_scaled", return_value=42.0) as scaled:
            self.assertEqual(spar._ceiling(), 42.0)
        scaled.assert_called_once_with(spar.HOOK_S)

    def test_a_day_that_fails_to_set_up_is_removed(self):
        broken = BrokenDay(self.tmp)
        with mock.patch.object(drill, "Day", return_value=broken):
            with self.assertRaises(RuntimeError):
                spar._day()
        self.assertTrue(broken.removed)


class Capture(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_two_identical_crashes_file_one_fix_and_a_second_run_files_none(self):
        got = spar.capture(self.p, {"seed": 7, "crashes": [STOP, STOP]})
        self.assertEqual([new for _, new in got], [True, False])
        again = spar.capture(self.p, {"seed": 7, "crashes": [STOP]})
        self.assertEqual([new for _, new in again], [False])

    def test_a_different_traceback_is_a_different_fix(self):
        other = ("Stop", STOP[1], TB.replace("KeyError: boom", "ValueError: other"), 1)
        got = spar.capture(self.p, {"seed": 7, "crashes": [STOP, other]})
        self.assertEqual([new for _, new in got], [True, True])

    def test_at_most_five_new_fixes_per_run(self):
        crashes = [("Stop", STOP[1], TB.replace("KeyError: boom", f"Err{chr(97 + i)}: x"), i) for i in range(7)]
        got = spar.capture(self.p, {"seed": 7, "crashes": crashes})
        self.assertEqual(len(got), 7)
        self.assertEqual(sum(new for _, new in got), 5)
        self.assertEqual(got[5], (None, False), "the sixth waits for the next run")

    def test_numbers_and_quoted_names_do_not_split_one_bug(self):
        a = ("Stop", "", "Traceback\nKeyError: 'resume_1' at 12\n", 0)
        b = ("Stop", "", "Traceback\nKeyError: 'other_22' at 99\n", 3)
        self.assertEqual(spar.signature(a), spar.signature(b))

    def test_the_brief_names_its_signature_and_a_sandboxed_replay_by_seed(self):
        text = spar.brief_text(STOP, 7)
        self.assertTrue(text.splitlines()[0].startswith(f"spar:{spar.signature(STOP)}"), text)
        self.assertIn("KeyError: boom", text)
        self.assertIn("sampo spar --seed 7 --replay 0", text)

    def test_a_nul_byte_payload_is_fine_because_the_replay_regenerates_it(self):
        text = spar.brief_text(("Stop", "a\x00b", TB, 4), 7)
        self.assertNotIn("\x00", text)
        self.assertIn("--replay 4", text)

    def test_a_huge_payload_stays_out_of_the_brief(self):
        text = spar.brief_text(("Stop", "x" * 200_000, TB, 0), 7)
        self.assertLess(len(text), 2000)
        self.assertNotIn("x" * 50, text)


class Cli(ForemanTestCase):
    def test_fm_spar_reports_a_bounded_run_at_idle_priority(self):
        p = self.fm("spar", "--seed", "3", "--budget", "2", "--json", check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        got = json.loads(p.stdout)
        self.assertEqual(got["seed"], 3)
        self.assertEqual(got["priority"], "idle")
        self.assertGreaterEqual(got["ran"], 1, "real hooks ran inside the bound")
        self.assertLess(got["elapsed"], 2 + 10)

    def test_the_replay_flag_reruns_one_mutant_in_a_sandbox(self):
        p = self.fm("spar", "--seed", "3", "--replay", "0", "--json", check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        got = json.loads(p.stdout)
        self.assertEqual((got["replay"], got["ran"]), (0, 1))
        self.assertIsInstance(got["recurs"], bool)

    def test_json_crash_bodies_are_clipped_to_500_chars(self):
        shown = spar.for_json({"crashes": [("Stop", "x" * 200_000, TB, 0)]})
        body = shown["crashes"][0][1]
        self.assertLessEqual(len(body), 520)
        self.assertIn("200000", body)

    def test_a_lone_surrogate_body_still_prints_as_utf8_json(self):
        # the raw mutant carries a lone surrogate: printing it in --json must not raise UnicodeEncodeError
        shown = spar.for_json({"crashes": [("Stop", "ab\ud800cd", TB, 0)]})
        json.dumps(shown, ensure_ascii=False).encode("utf-8")
        self.assertIn("\\ud800", shown["crashes"][0][1])


class RealHook(ForemanTestCase):
    def test_interrupt_seed_holds_only_its_own_drill_session(self):
        self.assertIn("Interrupt", spar.PAYLOADS)
        seed = ("Interrupt", spar.PAYLOADS["Interrupt"])
        kind, body = next(spar.mutate(seed, random.Random(1)))
        self.assertEqual(kind, "seed")
        day = spar._day()
        self.addCleanup(day.remove)
        rc, _, err, timed_out = spar._exec(day, seed[0], body, 30)
        self.assertFalse(timed_out)
        self.assertEqual(rc, 0, err)
        with mock.patch.dict(os.environ, day.env, clear=True):
            project = c.find_project(day.repo, create=False)
            held = hooks._interrupt_state(project, json.loads(body)["session_id"])
            self.assertEqual((held.get("source"), held.get("held")), ("user", True))
            self.assertFalse(hooks._interrupt_state(project, spar.PAYLOADS["Stop"]["session_id"]).get("held"))

    def test_a_real_hook_run_counts_at_least_one_mutant(self):
        r = spar.run(1, 0.5)
        self.assertGreaterEqual(r["ran"], 1, "the first mutant starts before the bound")


class NightJob(ForemanTestCase):
    def test_the_spar_job_is_listed_as_a_free_job_with_its_argv(self):
        self.fm("init")
        p = c.find_project(self.repo)
        jobs = {n: (argv, usd) for n, argv, usd in night.jobs(p)}
        self.assertEqual(jobs["spar"], (["spar", "--capture", "--budget", "120"], 0.0))


class HookPayloadExtraData(ForemanTestCase):
    """T-6727 (batch of T-4212..T-4971): a payload nested past the parser's limit is malformed input. The real hook
    refuses it without a traceback on stderr or in hooks.log (base let the RecursionError escape _run_body, which only
    caught ValueError). Trailing data ('Extra data') is a ValueError the base already refused, so it can't tell the
    fix from the base; the nesting case does."""

    def check(self, event):
        body = '{"session_id": "spar", "x": ' + "[" * 5_000_000 + "]" * 5_000_000 + "}"  # a hosted runner's deeper stack parses 100,000
        day = spar._day()
        try:
            before = spar._log_size(day)
            _rc, _out, err, timed_out = spar._exec(day, event, body, 30)
            logged = spar._log_since(day, before)
        finally:
            day.remove()
        self.assertFalse(timed_out, f"{event} hung on trailing data")
        self.assertNotIn("Traceback", err, f"{event} wrote a traceback to stderr")
        self.assertNotIn("Traceback", logged, f"{event} logged a traceback")
        # T-6727 review: the six events above return early on quiet/lite before any parse; the refusal line proves the
        # payload was really parsed and refused, so the test fails if the parse is never reached
        self.assertIn("malformed hook input", logged, f"{event} never reached the payload parse")

    def test_pre_tool_use_trailing_data_refused_without_traceback(self):
        """T-6727 review: PreToolUse's own parse refuses trailing data (exit 2, a fail-closed gate) and logs no traceback."""
        body = json.dumps({"session_id": "s", "tool_name": "Read", "tool_input": {"file_path": "x"}}) + "}"
        with mock.patch.object(hooks, "log_error") as log:
            code = hooks._pre_tool_use(body)
        logged = " ".join(str(a) for call in log.call_args_list for a in call.args)
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", logged)
        self.assertIn("malformed hook input", logged)

    def test_hook_payload_extra_data_T4212(self):
        self.check("SessionStart")

    def test_hook_payload_extra_data_T4215(self):
        self.check("UserPromptSubmit")

    def test_hook_payload_extra_data_T4551(self):
        self.check("PostToolUse")

    def test_hook_payload_extra_data_T4621(self):
        self.check("PostToolUseValidate")

    def test_hook_payload_extra_data_T4696(self):
        self.check("PostToolUseFailure")

    def test_hook_payload_extra_data_T4699(self):
        self.check("PreCompact")

    def test_hook_payload_extra_data_T4885(self):
        self.check("PostModelSwitch")

    def test_hook_payload_extra_data_T4971(self):
        self.check("PreModelSwitch")

    def test_pre_tool_use_empty_stdin_refused(self):
        """T-6727 review: empty or whitespace-only stdin on PreToolUse is malformed input: the gate fails closed (exit 2)."""
        with mock.patch.object(hooks, "log_error") as log:
            self.assertEqual(hooks._pre_tool_use(""), 2)
            self.assertEqual(hooks._pre_tool_use("  \n"), 2)
        logged = " ".join(str(a) for call in log.call_args_list for a in call.args)
        self.assertNotIn("Traceback", logged)

    def test_pre_stamped_and_stuck_tick_trailing_data_no_traceback(self):
        """T-6727 review: a PreToolUse payload with trailing data through the stamp and the stuck tick: no traceback, and
        the guard's refusal stands (exit 2)."""
        body = json.dumps({"session_id": "s", "agent_id": "a", "tool_name": "Bash", "tool_use_id": "t",
                           "tool_input": {"command": "ls"}}) + "}"
        with mock.patch.object(hooks, "log_error") as log:
            self.assertEqual(hooks._pre_stamped(body), 2)
            hooks._stuck_tick_after(body)
        logged = " ".join(str(a) for call in log.call_args_list for a in call.args)
        self.assertNotIn("Traceback", logged)

    def test_typed_done_reads_top_level_tool_use_id(self):
        """T-6727 review: a nested tool_use_id before the top-level one (a model-written tool argument) is not the call's key."""
        raw = json.dumps({"session_id": "s", "tool_input": {"tool_use_id": "NESTED"}, "tool_use_id": "TOP"})
        with mock.patch.object(hooks.c, "call_done") as done, mock.patch.object(hooks.c, "typed_rec", return_value=None):
            hooks._typed_done(raw)
        done.assert_called_once_with("TOP")

    def test_repeat_streak_skips_non_object_events_lines(self):
        """T-6727 review: a line of events.jsonl that is valid JSON but no object (a list, a number) is skipped, not an
        AttributeError on the deny path (which would turn the refusal into an allow)."""
        rows = [[1, 2], 5, {"session_id": "s", "kind": "guard_block", "category": "c", "target": "t"},
                {"session_id": "s", "kind": "guard_block", "category": "c", "target": "t"}]
        with mock.patch.object(hooks.c, "tail_jsonl", return_value=rows):
            self.assertEqual(hooks._repeat_streak("s", "c", "t"), 2)

    def test_trailing_data_sibling_handlers_no_traceback(self):
        """T-6727 review: the other handlers that parse the raw payload before the refusal (Stop/SubagentStop/SessionEnd,
        PreToolUse's stamps) must not log a traceback on trailing data either."""
        import tempfile
        d = tempfile.mkdtemp(prefix="t6727-")
        try:
            body = json.dumps(spar.PAYLOADS["Stop"]) + "}"
            with mock.patch.object(hooks.c, "typed_dir", return_value=d), \
                    mock.patch.object(hooks.c, "calls_dir", return_value=d), \
                    mock.patch.object(hooks, "log_error") as log:
                hooks._typed_end(body, "Stop", hooks._payload_or_none(body))
                hooks._typed_end(body, "SessionEnd", hooks._payload_or_none(body))
                self.assertIsNone(hooks._stamp_call(json.dumps({"session_id": "s", "agent_id": "a", "tool_name": "Bash",
                                                                "tool_use_id": "t", "tool_input": {"command": "ls"}}) + "}"))
            logged = " ".join(str(a) for call in log.call_args_list for a in call.args)
            self.assertNotIn("Traceback", logged)
        finally:
            import shutil
            shutil.rmtree(d, ignore_errors=True)

    def test_deep_nesting_is_refused_not_traceback(self):
        """T-6727 review: a body nested past the parser's limit is refused like any malformed input (no traceback, no
        breaker strike) on a non-PreToolUse event too."""
        deep = '{"session_id": "spar", "x": ' + "[" * 100000 + "]" * 100000 + "}"
        day = spar._day()
        try:
            before = spar._log_size(day)
            _rc, _out, err, timed_out = spar._exec(day, "Stop", deep, 30)
            logged = spar._log_since(day, before)
        finally:
            day.remove()
        self.assertFalse(timed_out, "Stop hung on a deeply nested body")
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Traceback", logged)

    def test_tools_ran_skips_damaged_rows_and_keeps_session_and_time_filters(self):
        rows = ("5", "[]", "null", "truncated", "[" * 8000 + "]" * 8000,
                json.dumps({"session_id": "s", "kind": "tool_fail", "ts": c.iso(1000)}))
        with open(os.path.join(self.tmp, "events.jsonl"), "w", encoding="utf-8") as stream:
            stream.write("\n".join(rows) + "\n")
        with mock.patch.object(c, "state_dir", return_value=self.tmp):
            self.assertTrue(hooks._tools_ran("s", 900))
            self.assertFalse(hooks._tools_ran("other", None))
            self.assertFalse(hooks._tools_ran("s", 1100))

    def test_trailing_data_reaches_the_malformed_branch_for_every_event(self):
        import contextlib
        import io
        raw = json.dumps({"session_id": "s", "tool_use_id": "TOP"}) + " trailing"
        for event in spar.PAYLOADS:
            with self.subTest(event=event), mock.patch.dict(os.environ), \
                    mock.patch.object(hooks, "_quiet", return_value=False), \
                    mock.patch.object(hooks, "_lite", return_value=False), \
                    mock.patch.object(c, "call_done") as done, mock.patch.object(c, "typed_rec", return_value={}), \
                    mock.patch.object(c, "typed_done") as typed, mock.patch.object(hooks, "log_error") as log, \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                code = hooks._run_body(event, raw)
                self.assertEqual(code, 2 if event in hooks.UNBREAKABLE else 0)
                log.assert_called_once()
                self.assertIn("malformed hook input", log.call_args.args[1])
                self.assertNotIn("Traceback", err.getvalue())
                if event in ("PostToolUse", "PostToolUseFailure"):
                    done.assert_called_once_with("TOP")
                    # T-13953: a cut Post may have moved its call to the background, so it keeps the stamp to the fallback age
                    typed.assert_called_once_with("TOP", **({"task": ""} if event == "PostToolUse" else {}))

    def test_payload_or_none_deep_nesting(self):
        """T-6727 review: a payload nested past the parser's depth limit is malformed input, not a RecursionError."""
        self.assertIsNone(hooks._payload_or_none("[" * 100000 + "]" * 100000))


if __name__ == "__main__":
    import unittest
    unittest.main()
