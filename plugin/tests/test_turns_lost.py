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
from helpers import ForemanTestCase  # noqa: E402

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


class ProbeLogsOwnKind(ForemanTestCase):
    """T-8610: the guard's own self-probe (session pilot-guard-probe) is not a failure: its refusal logs the event kind
    guard_probe, never guard_block, and no turn_waste row; a real session's refusal still logs both."""

    def refuse(self, session):
        self.fm("init")
        return self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "npm publish"}, "session_id": session})

    def kinds(self):
        with open(os.path.join(self.home, "state", "events.jsonl"), encoding="utf-8") as f:
            return [json.loads(line) for line in f]

    def test_a_probe_refusal_logs_a_guard_probe_and_no_guard_block_or_turn_waste(self):
        proc = self.refuse(PROBE)
        self.assertEqual(proc.returncode, 2, proc.stderr)  # the probe still gets its refusal answer
        self.assertEqual(json.loads(proc.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
        p = c.find_project(self.repo)
        self.assertEqual([e["kind"] for e in self.kinds() if e["kind"] in ("guard_block", "guard_probe")], ["guard_probe"])
        self.assertEqual(c.ledger_events(p, ("guard_block", "turn_waste")), [])
        self.assertEqual(c.ledger_events(p, ("guard_probe",)), [], "the probe's refusal is global evidence, not a ledger row")

    def test_a_real_session_refusal_still_logs_a_guard_block_and_a_turn_waste_row(self):
        proc = self.refuse("sess-real")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        p = c.find_project(self.repo)
        self.assertEqual([e["kind"] for e in self.kinds() if e["kind"] in ("guard_block", "guard_probe")], ["guard_block"])
        self.assertEqual([e["event"] for e in c.ledger_events(p, ("guard_block", "turn_waste"))], ["guard_block", "turn_waste"])

    def test_the_readers_skip_a_probe_guard_block_row_written_before_the_kind_existed(self):
        self.fm("init")
        p = c.find_project(self.repo)
        legacy = {"ts": c.now(), "kind": "guard_block", "session_id": PROBE, "category": "confine", "project": p.slug}
        real = dict(legacy, session_id="sess-real")
        state = os.path.join(self.home, "state")
        for row in (legacy, real):
            c.append_line(os.path.join(state, "events.jsonl"), json.dumps(row) + "\n")
        c.log_event(p, "guard_block", data={"category": "confine"}, session=PROBE)
        c.log_event(p, "guard_block", data={"category": "confine"}, session="sess-real")
        since = "2000-01-01T00:00:00Z"
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": state}):
            self.assertEqual([e["session_id"] for e in c.global_events(since) if e.get("kind") == "guard_block"], ["sess-real"])
        self.assertEqual([e["session_id"] for e in c.ledger_events(p, ("guard_block",))], ["sess-real"])
        self.assertEqual([e["session_id"] for e in c.ledger_tail(p, 50, kinds=["guard_block"])], ["sess-real"])
        self.assertEqual([e["session_id"] for e in c.ledger_tail(p, 50) if e.get("event") == "guard_block"], ["sess-real"])


class UsageErrorOwnCause(ForemanTestCase):
    """T-8610: a mistyped flag or verb (argparse's usage error) costs a turn the lead can see in its own output, but it is not
    a refused command: it logs the cause usage_error, which the waste rank, `sampo status` and `sampo misses` leave out."""

    def rows(self, p):
        return [(r["data"]["cause"], r["data"]["what"]) for r in c.ledger_events(p, ("turn_waste",))]

    def test_a_usage_error_logs_the_usage_error_cause(self):
        self.fm("init")
        r = self.fm("check", "--no-such-flag", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.rows(c.find_project(self.repo)), [("usage_error", "check")])
        self.assertIn("usage_error", c.TURN_WASTE_CAUSES)

    def test_a_refusal_that_is_no_usage_error_is_still_a_refused_command(self):
        self.fm("init")
        p = c.find_project(self.repo)
        c.log_turn_waste(p, "refused_command", what="check", gap="no active task", session="s1")
        c.log_turn_waste(p, "usage_error", what="check", gap="unrecognized arguments", session="s1")
        from sampo import cost
        self.assertEqual([(x["cause"], x["what"], x["count"]) for x in cost.turn_waste_classes(p, 1)],
                         [("refused_command", "check", 1)])
        self.assertEqual([(x["cause"], x["count"]) for x in cost.turn_waste(p, 1)["causes"]], [("refused_command", 1)])
        self.assertEqual(cost.turn_waste(p, 1)["turns"], 1)
        self.assertEqual([[x["cause"] for x in rows] for rows in cost.turn_waste_by_day(p, 2).values()], [["refused_command"]])

    def test_status_and_misses_leave_a_usage_error_out(self):
        self.fm("init")
        p = c.find_project(self.repo)
        for _ in range(3):
            c.log_turn_waste(p, "usage_error", what="check", gap="unrecognized arguments", session="s1")
        for cmd in ("status", "misses"):
            out = self.fm(cmd).stdout
            self.assertNotIn("usage_error", out, cmd)
            self.assertNotIn("Turns lost", out, cmd)  # nothing real was lost: the line is not shown at all
        c.log_turn_waste(p, "refused_command", what="check", gap="no task", session="s1")
        self.assertIn("refused_command behind check", self.fm("misses").stdout)
        self.assertNotIn("usage_error", self.fm("misses").stdout)


if __name__ == "__main__":
    unittest.main()
