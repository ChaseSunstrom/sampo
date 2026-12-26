"""T-13601/T-13602. Only a checked, opted-in outline may replace a whole-read refusal's generic symbol list."""
import json
import os
import unittest
from pathlib import Path
from unittest import mock

import test_output_hook  # the module, not its class: a class imported by name would run twice
from test_hooks import HookCase, parse
from sampo import callcards, hooks


class CardSubstitution(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.path = Path(self.repo, "module.py")
        self.path.write_text("if True:\n    class Engine:\n        def start(self):\n            return 'private value'\n"
                             + "# padding\n" * 600)
        self.payload = {"tool_name": "Read", "tool_input": {"file_path": str(self.path)}, "cwd": self.repo,
                        "agent_id": "builder", "session_id": "s1"}

    def budget(self, **extra):
        return hooks._context_budget(dict(self.payload, tool_input={**self.payload["tool_input"], **extra}))

    def test_with_nothing_switched_on_a_builders_whole_reads_and_long_outputs_come_back_replaced(self):
        """T-11374's own ask, over a small replay: nobody calls anything, the answer is a fraction of the raw text, and the
        raw text is one step away. (A grep for callers stays a grep: py-callers takes some 20 s, far past a hook.)"""
        rows = "".join(f"def f{i}(x):\n    return x + {i}\n\n\n" for i in range(400))
        raw = got = 0
        with mock.patch.dict(os.environ):
            for name in ("SAMPO_CARDS", "FOREMAN_CARDS"):
                os.environ.pop(name, None)
            for n in range(3):
                path = Path(self.repo, f"big{n}.py")
                path.write_text(rows)
                o = parse(self.hook("PreToolUse", dict(self.payload, tool_input={"file_path": str(path)})))["hookSpecificOutput"]
                self.assertEqual(o["permissionDecision"], "deny")
                self.assertIn("1 f0", o["permissionDecisionReason"])
                self.assertIn("or the whole file in one call with limit: 100000", o["permissionDecisionReason"])
                self.assertIsNone(self.budget(file_path=str(path), limit=100000), "the raw file is one call away")
                raw, got = raw + len(rows), got + len(o["permissionDecisionReason"])
            log = "".join(f"building part {i} of the release with its usual words\n" for i in range(3000))
            cut = test_output_hook.run_hook("make all", log)[1]["stdout"]  # hooks/compact, as hooks.json wires it for Bash
            self.assertRegex(cut, r"full output: \S+\.txt \| sampo out [0-9a-f]+")
            raw, got = raw + len(log), got + len(cut)
        self.assertLess(got, raw * 0.2, f"{got} of {raw} characters reached the model")

    @unittest.skipUnless(callcards.confinement()[0], "requires confined card execution")
    def test_checked_ranges_replace_one_generic_outline_with_whole_read_still_one_step_away(self):
        # The generic outline misses definitions under if statements. The bundled card follows them.
        def read():
            o = parse(self.hook("PreToolUse", self.payload, env={"SAMPO_CARDS": "on"}))["hookSpecificOutput"]
            self.assertEqual(o["permissionDecision"], "deny")
            return o["permissionDecisionReason"]

        reason = read()
        self.assertIn("py-outline", reason)
        self.assertIn("3-4 Engine.start", reason)
        self.assertIn("limit: 100000", reason)
        self.assertNotIn("private value", reason)
        self.assertNotIn("py-outline", read())
        rows = Path(callcards.calls_path()).read_text().splitlines()
        self.assertEqual(len(rows), 1)
        row = json.loads(rows[0])
        self.assertEqual((row["card"], row["class"], row["via"]), ("py-outline", "pass", "harness"))
        self.assertNotIn("replaced_bytes", row)  # the generic gate would already have denied this Read
        for private in ("module.py", "Engine", "private value"):
            self.assertNotIn(private, rows[0])

    @unittest.skipUnless(callcards.confinement()[0], "requires confined card execution")
    def test_oversized_import_prefix_does_not_hide_the_nested_read_range(self):
        self.path.write_text("import " + "a" * 40000 + "\n" + self.path.read_text())
        with mock.patch.dict(os.environ, {"SAMPO_CARDS": "on"}):
            reason = self.budget()
        self.assertIn("py-outline", reason)
        self.assertIn("4-5 Engine.start", reason)
        self.assertIn("limit: 100000", reason)
        self.assertNotIn("a" * 100, reason)

    def test_ineligible_reads_never_start_a_card(self):
        with mock.patch.object(callcards, "_run_in") as run, mock.patch.dict(os.environ, {"SAMPO_CARDS": "off"}):
            self.assertIn("whole-read cap", self.budget())
            os.environ["SAMPO_CARDS"] = "on"
            for ti in ({"limit": 100000}, {"offset": 1}, {"pages": "1"}, {"allow_large": True}):
                self.assertIsNone(self.budget(**ti))
            outside = Path(self.tmp, "outside.py")
            outside.write_bytes(self.path.read_bytes())
            self.assertIn("whole-read cap", self.budget(file_path=str(outside)))
            self.path.write_text("# padding\n" * 30000)
            self.assertIn("whole-read cap", self.budget())
            self.path.write_text("# short\n")
            self.assertIsNone(self.budget())
            run.assert_not_called()

    @unittest.skipUnless(callcards.confinement()[0], "requires confined card execution")
    def test_unparseable_source_keeps_the_plain_outline_and_only_one_failed_attempt(self):
        self.path.write_text("def todo():\n    x = (\n" + "# padding\n" * 600)
        with mock.patch.dict(os.environ, {"SAMPO_CARDS": "on"}):
            for _ in range(2):
                self.assertIn("1 todo", self.budget())
        rows = Path(callcards.calls_path()).read_text().splitlines()
        self.assertEqual([json.loads(line)["class"] for line in rows], ["failed"])

    def test_confinement_hooks_and_run_errors_keep_the_original_decision(self):
        self.path.write_text("def old(): pass\n" + "# padding\n" * 600)
        with mock.patch.dict(os.environ, {"SAMPO_CARDS": "on"}), mock.patch.object(callcards, "_run_in") as run:
            with mock.patch.object(callcards, "confinement", return_value=(False, "unavailable")):
                self.assertIn("1 old", self.budget())
            self.payload["session_id"] = "s2"
            with mock.patch.object(callcards, "_hooks", return_value={"before": ["custom"]}):
                self.assertIn("1 old", self.budget())
            run.assert_not_called()
            self.payload["session_id"] = "s3"
            run.side_effect = OSError("unavailable")
            with mock.patch.object(callcards, "confinement", return_value=(True, "")):
                self.assertIn("1 old", self.budget())
                run.assert_called_once()


class OutlineAccounting(unittest.TestCase):
    sid = "01234567-89ab-cdef-0123-456789abcdef"

    def setUp(self):
        import tempfile
        from types import SimpleNamespace

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = os.path.realpath(temp.name)
        self.project = SimpleNamespace(root=self.root)
        self.path = Path(self.root, "private_file.py")
        self.path.write_text("def private_symbol(): pass\n")
        self.context = dict(project=self.project, task="T-41", session=self.sid)
        self.enterContext(mock.patch.dict(os.environ, {"SAMPO_CARDS": "on", "SAMPO_CARD_ORIGIN": "harness"}))
        self.enterContext(mock.patch.object(callcards, "confinement", return_value=(True, "")))
        self.enterContext(mock.patch.object(callcards, "_record_call"))
        self.run_in = self.enterContext(mock.patch.object(callcards, "_run_in"))
        self.writer = callcards.c.log_event
        self.event = self.enterContext(mock.patch.object(callcards.c, "log_event"))
        self.facts = {"status": "facts", "facts": {"lines": 1, "symbols": [
            {"line": 1, "end_line": 1, "name": "private_symbol"}]}}
        self.run_in.return_value = self.facts

    def read(self, **override):
        return callcards.read_outline(self.root, str(self.path), **{**self.context, **override})

    def test_only_counts_and_existing_builder_key_on_a_nonblocking_local_event(self):
        from sampo import budget
        with mock.patch.object(callcards.c, "find_project", side_effect=AssertionError):
            self.assertEqual(self.read(), ([(1, 1, 0, "private_symbol")], 1))
        self.event.assert_called_once_with(self.project, "outline_call", task="T-41",
                                           session=budget.session_hash(self.sid), wait=False,
                                           data={"passed": 1, "machine": 0, "usable": 1})
        self.event.side_effect = OSError("unwritable ledger")
        self.assertEqual(self.read(), ([(1, 1, 0, "private_symbol")], 1))

    def test_omit_unattributed_ineligible_and_artificial_requests(self):
        from types import SimpleNamespace
        for options in (dict(session=None), dict(session="private"), dict(task=None), dict(task="private"),
                        dict(project=None), dict(project=SimpleNamespace(root="/different"))):
            self.read(**options)
        for via in ("test", "bench"):
            with mock.patch.dict(os.environ, {"SAMPO_CARD_ORIGIN": via}):
                self.read()
        self.run_in.reset_mock()
        with mock.patch.dict(os.environ, {"SAMPO_CARDS": "off"}):
            self.assertIsNone(self.read())
        self.run_in.assert_not_called()
        self.event.assert_not_called()

    def test_record_truncated_fallback_and_failures_including_a_raised_runner(self):
        self.facts["facts"]["truncated"] = True
        self.run_in.side_effect = [self.facts, {"status": "checker_failed"}, {"status": "environment"}, OSError()]
        for _ in range(3):
            self.assertIsNone(self.read())
        with self.assertRaises(OSError):
            self.read()
        self.assertEqual([call.kwargs["data"] for call in self.event.call_args_list], [
            dict(passed=1, machine=0, usable=0), dict(passed=0, machine=0, usable=0),
            dict(passed=0, machine=1, usable=0), dict(passed=0, machine=0, usable=0)])

    def test_project_ledger_gets_a_single_opaque_attempt_without_new_lookups(self):
        from sampo import budget, core
        state = Path(self.root, "private-state")
        p = core.Project("test-sampo", self.root, str(state))
        act = mock.Mock(id="T-41")
        act.section.return_value = ""
        self.path.write_text(self.path.read_text() + "# filler\n" * 600)
        pl = dict(tool_input={"file_path": str(self.path)}, cwd=self.root, session_id=self.sid, agent_id="fixture")
        self.event.side_effect = self.writer
        with (mock.patch.object(core, "find_project", return_value=p) as find,
              mock.patch.object(core, "active_brief_fast", return_value=act),
              mock.patch.object(hooks, "_project_cwd", return_value=self.root),
              mock.patch.object(hooks, "_first_time", return_value=True)):
            self.assertIn("py-outline", hooks._context_budget(pl))
        find.assert_called_once_with(self.root)
        raw = (state / "ledger.jsonl").read_text()
        self.assertNotIn("private", raw)
        self.assertNotIn(self.sid, raw)
        row = json.loads(raw)
        self.assertEqual((row["event"], row["task"], row["session_id"]),
                         ("outline_call", "T-41", budget.session_hash(self.sid)))
        self.assertEqual(row["data"], dict(passed=1, usable=1, machine=0))
