"""T-8414 batch: the turns lost to refusals and workaround scripts, as the turn_waste ledger counts them.

Each criterion (T-7343 .. T-8088) has its own test, named with its ID, so `-k T7343` runs exactly its check:
- the guard's Write refusals that are the pilot's own bypass probe (session pilot-guard-probe) are the answer it
  wants, not a turn a lead or builder lost: they are no longer ledgered (T-7343, T-7690, T-8027 keep the real ones);
- a Python `from sampo import x` line is an import, not a sampo verb call, so a scratch script that imports Sampo
  is not a workaround for the `import` verb (T-7388, T-7712, T-8067);
- a PreToolUse call killed by the harness writes its hook_timeout row with the deadline the watchdog really uses
  (T-8088). T-7878 (the builders' 60-turn cap) is measured by the same rows; its check is in test_T7878.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # `python3 -m unittest plugin.tests.test_turns_lost` finds helpers
import helpers  # noqa: E402,F401  puts plugin/lib on sys.path (the import of sampo needs it), installs killguard

from sampo import core as c  # noqa: E402
from sampo import hooks  # noqa: E402
from sampo import pilotsig  # noqa: E402

PROBE = "pilot-guard-probe"  # the session pilotsig's guard probe sends to the hook
PROJECT = object()  # log_turn_waste needs only a truthy project: log_event is patched out


def turn_rows(log_event):
    """The turn_waste rows a patched log_event was asked to write, as (cause, what, gap)."""
    return [(k.kwargs["data"]["cause"], k.kwargs["data"]["what"], k.kwargs["data"]["gap"])
            for k in log_event.call_args_list if k.args[1:2] == ("turn_waste",)]


class ProbeRowsCase(unittest.TestCase):
    def ledger(self, cause, what, gap, session):
        with mock.patch.object(c, "log_event") as log_event:
            c.log_turn_waste(PROJECT, cause, what=what, gap=gap, session=session, wait=False)
        return log_event

    def test_T7343_the_pilot_probe_write_refusal_is_no_lost_turn(self):
        log_event = self.ledger("guard_refusal", "Write", "confine", PROBE)
        self.assertEqual(log_event.call_count, 0)

    def test_T7690_the_probe_write_refusal_for_a_brief_is_no_lost_turn(self):
        log_event = self.ledger("guard_refusal", "Write", "brief", PROBE)
        self.assertEqual(log_event.call_count, 0)

    def test_T8027_a_real_session_write_refusal_is_still_a_lost_turn(self):
        log_event = self.ledger("guard_refusal", "Write", "confine", "e43fecc5-2e6f")
        self.assertEqual(turn_rows(log_event), [("guard_refusal", "Write", "confine")])

    def test_probe_session_rows_stay_out_of_the_pilot_probe_constant(self):
        # the probe the pilot sends and the session the ledger skips are the same name
        self.assertEqual(c.GUARD_PROBE_SESSION, PROBE)
        self.assertEqual(pilotsig.GUARD_PROBE_SESSION, PROBE)


class PythonImportCase(unittest.TestCase):
    def test_T7388_a_python_from_sampo_import_is_no_verb(self):
        self.assertEqual(c.turn_waste_verb("from sampo import risk\nprint(risk)"), "")

    def test_T7712_a_real_verb_after_a_python_import_is_the_verb(self):
        text = "from sampo import risk\nimport subprocess\nsampo status\n"
        self.assertEqual(c.turn_waste_verb(text), "status")

    def test_T8067_a_from_fm_import_is_no_verb_either(self):
        self.assertEqual(c.turn_waste_verb("from fm import check as k"), "")

    def test_T8067_a_sampo_verb_named_import_keeps_its_verb(self):
        # `sampo import <x>` is the verb itself: only a statement that starts a line (or follows `;`) is a Python import
        self.assertEqual(c.turn_waste_verb("sampo import sampo.json"), "import")
        self.assertEqual(c.turn_waste_verb("sampo import fm"), "import")
        self.assertEqual(c.turn_waste_verb("x=1; import sampo\nsampo status"), "status")
        self.assertEqual(c.turn_waste_verb("import\nsampo status"), "status")

    def test_T8067_a_from_sampo_import_inside_a_one_liner_is_no_verb(self):
        self.assertEqual(c.turn_waste_verb('python3 -c "from sampo import risk"'), "")
        self.assertEqual(c.turn_waste_verb("try: from sampo import risk"), "")

    def test_T8067_a_plain_import_line_is_no_verb_and_hides_no_real_verb(self):
        self.assertEqual(c.turn_waste_verb("import sampo\nimport json\n"), "")
        self.assertEqual(c.turn_waste_verb("import sampo.risk\nsampo status\n"), "status")

    def test_a_sampo_verb_call_still_names_its_verb(self):
        self.assertEqual(c.turn_waste_verb("cd lane && sampo task show T-1"), "task")
        self.assertEqual(c.turn_waste_verb("fm check --affected"), "check")


class HookDeadlineCase(unittest.TestCase):
    def test_T8088_a_killed_hook_row_states_the_watchdog_deadline(self):
        dead = subprocess.Popen(["true"])  # a pid that has exited: the sweep sees its marker as a killed call
        dead.wait()
        d = tempfile.mkdtemp(prefix="turns-lost-")
        try:
            with open(os.path.join(d, f"{dead.pid}.json"), "w", encoding="utf-8") as f:
                json.dump({"session_id": "sess-1", "cwd": d}, f)
            with mock.patch.object(hooks, "_watch_dir", return_value=d), \
                 mock.patch.object(c, "log_turn_waste") as log_turn_waste:
                hooks._sweep_killed()
        finally:
            shutil.rmtree(d, ignore_errors=True)
        self.assertEqual(log_turn_waste.call_count, 1)
        args = log_turn_waste.call_args
        self.assertEqual(args.args[1], "hook_timeout")
        self.assertEqual(args.kwargs["what"], "PreToolUse")
        self.assertEqual(args.kwargs["session"], "sess-1")
        gap = args.kwargs["gap"]
        self.assertEqual(gap, f"killed while still running past {hooks.HOOK_WATCH_S:g} s")
        self.assertNotIn("4.5", gap)


class MaxTurnsCase(unittest.TestCase):
    def test_T7878_the_probe_rows_do_not_inflate_the_turns_builders_lose(self):
        # the turn_waste ledger is what the T-7878 measurement counts per cause (the cap itself is `claude -p --max-turns`,
        # pilotsig.MAX_TURNS, and the CLI counts its own turns): a probe refusal is not a lost turn of any builder, so its
        # Write refusals are dropped at the ledger and the measured count is the real one. The cap stays where it is.
        with mock.patch.object(c, "log_event") as log_event:
            for _ in range(5):
                c.log_turn_waste(PROJECT, "guard_refusal", what="Write", gap="confine", session=PROBE, wait=False)
            c.log_turn_waste(PROJECT, "guard_refusal", what="Write", gap="confine", session="builder-1", wait=False)
        self.assertEqual(log_event.call_count, 1)


if __name__ == "__main__":
    unittest.main()
