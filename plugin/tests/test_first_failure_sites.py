"""T-5103. Check every repeated gate against the first-run record without invoking a single command."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/train.py plugin/lib/sampo/lanes.py plugin/lib/sampo/release.py
import ast
import collections
from pathlib import Path
import subprocess
import unittest
from unittest import mock

import helpers  # noqa: F401  (plugin/lib on sys.path)
from sampo import lanes

# The call that repeats a test can be separate from the caller that owns its original run.
# Require both ends and their link. Do not follow arbitrary code into unrelated record readers.
OWNERS = {
    ("lanes", "_pm_judge"): ("_pm_verify_claimed",),  # T-16030: pm_verify holds the claim around it
    ("release", "_rerun_red"): ("ship", "_affected_first"),
}
# These are selectors, independent probes and comparisons, not attempts to explain a failed first run.
OTHER = {
    ("release", "_red_first"): "prior refusal from an earlier ship, new tree",
    ("release", "_keep_resume"): "save the names of unrun classes",
    ("release", "_resume_cmd"): "build the command for the unrun remainder",
    ("lanes", "_pm_hold_cmd"): "compose a command for the hold",
    ("lanes", "_pm_same_red"): "asks only whether the project can run single classes, and compares earlier records: it runs nothing",
    ("lanes", "_pm_parent_red"): "check the failure on a different revision",
    ("lanes", "_trunk_red_probe_cmd"): "compose a trunk probe",
    ("lanes", "_pm_ship_bisect"): "search other commits for a failure supplied by ship",
    ("lanes", "_pm_known_rerun"): "earlier known failures on a different tip",
    ("cli", "task_prove_hunks"): "compare individual mutations",
    ("cli", "task_prove"): "compare the old tree and the new one",
    ("cli", "_repeat_runs"): "explicit repeat measurement, not a retry on red",
    ("cli", "_fixture_check"): "one run either way: with a binary fixture to watch, or (an early return) without one",
    ("lanes", "_failing"): "T-2545: a race side's score: the second run only tells a flake (no score) from a steady red",
    ("lanes", "_verify"): "T-8898: only known flakes rerun, their names read whole from the first run's own output and printed",
}
READERS = {"first_failures", "run_record", "record_lines"}
VIA = {"_first_run_details", "_first_failures", "_red_tests", "_full_refusal", "_named", "_record_lines",
       "_pm_first_run", "_pm_green_at", "_pm_cmd_at", "_pm_behind_run", "_pm_failure_details"}


def sites(module, source):
    functions = {n.name: n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)}
    calls = {}
    for name, fn in functions.items():
        names = collections.defaultdict(list)
        for node in ast.walk(fn):
            if isinstance(node, ast.Call):
                target = getattr(node.func, "id", None) or getattr(node.func, "attr", "")
                names[target].append(node)
        calls[name] = names

    def walk(name, seen):
        if name in seen or name not in calls:
            return set()
        seen.add(name)
        result = set(calls[name])
        for helper in result.intersection(VIA):
            result.update(walk(helper, seen))
        return result

    for name, fn in functions.items():
        names = calls[name]
        duplicate = any(len(names.get(cmd, ())) > 1 for cmd in ("run_command", "_pm_behind_run"))
        if not (duplicate or {"pm_rerun_cmd", "_rerun_red", "_narrow_rerun"}.intersection(names)):
            continue
        key = (module, name)
        if key in OTHER:
            continue
        for owner in OWNERS.get(key, (name,)):
            where = f"{module}.py:{fn.lineno} {name} via {owner}"
            if name != owner and name not in calls.get(owner, {}):
                yield where + " missing caller"
                continue
            seen = set()
            route = walk(owner, seen)
            stamped = any(isinstance(node, ast.keyword) and node.arg == "run_id"
                          or isinstance(node, ast.Name) and node.id == "run_id" and isinstance(node.ctx, ast.Load)
                          or isinstance(node, ast.Attribute) and node.attr == "RUN_ID_ENV"
                          for h in seen for node in ast.walk(functions[h]))
            if "new_run_id" not in route or not stamped or not READERS.intersection(route):
                yield where + " must stamp the first run and read its own record"


class FirstFailureSites(unittest.TestCase):
    def test_all_retries_read_the_record(self):
        root = Path(__file__).resolve().parents[1] / "lib" / "sampo"
        errors = [error for m in ("release", "train", "lanes", "cli")
                  for error in sites(m, (root / (m + ".py")).read_text())]
        self.assertFalse(errors, "\n".join(errors))

    def test_the_same_red_question_starts_nothing(self):
        # its row in OTHER stands on this: the command it asks for is a yes or no, never run
        wants, new = ["test_a.One"], {"sha": "new", "n": 2}
        old = {"sha": "old", "state": "kept", "n": 1, "classes": wants}
        with (mock.patch.object(lanes, "pm_records", return_value={"old": old}), mock.patch.object(lanes, "_pm_anc", return_value=True),
              mock.patch.object(lanes, "pm_rerun_cmd", return_value="touch ran") as command,
              mock.patch.object(subprocess, "Popen", side_effect=AssertionError("a process was started"))):
            self.assertIsNone(lanes._pm_same_red(None, "/repo", new, wants), "the parent can be asked about a class")
            command.return_value = ""
            self.assertEqual(lanes._pm_same_red(None, "/repo", new, wants), old)

    def test_unstamped_and_unread_sites_fail_with_name_and_line(self):
        for missing in ("stamp", "read", "delivery"):
            with self.subTest(missing=missing):
                code = """def broken():
    token = c.new_run_id(cmd)
    c.run_command(root, cmd, run_id=token)
    c.first_failures(root, cmd, token)
    c.run_command(root, cmd)
"""
                self.assertFalse(list(sites("fixture", code)))
                cut = {"stamp": "c.new_run_id(cmd)", "read": "c.first_failures(root, cmd, token)",
                       "delivery": ", run_id=token"}[missing]
                errors = list(sites("fixture", code.replace(cut, "" if missing == "delivery" else "None")))
                self.assertEqual(len(errors), 1)
                self.assertIn("fixture.py:1 broken", errors[0])
