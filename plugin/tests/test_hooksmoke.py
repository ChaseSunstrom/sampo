"""T-5040: sampo.hooksmoke.run(plugin) feeds a tree's own hooks/hook a small payload corpus in a scratch home and says
(ok, why): ok for a sound tree, not ok (with the case and what went wrong) for a tree whose hook entry or library is
broken, within seconds and without touching the caller's state."""
import os
import shutil
import tempfile
import time
import unittest
from unittest import mock

from helpers import PLUGIN, SampoTestCase, cpu_contention

import hook_fallthrough
from sampo import hooksmoke

BUDGET_S = 5


def budget():
    """The wall-clock budget: BUDGET_S on an idle box, scaled by helpers.cpu_contention on a crowded one."""
    return BUDGET_S * cpu_contention()


def tree_stamp(path):
    """(path, mtime) of every entry under path, so a write deep in a folder that already exists shows as a change."""
    return sorted((os.path.relpath(os.path.join(d, n), path), os.lstat(os.path.join(d, n)).st_mtime_ns)
                  for d, dirs, files in os.walk(path) for n in dirs + files)


def make_tree(root, entry=None, core=None):
    """A copy of the real tree's hook entry beside a lib of symlinks to the real one; `entry` / `core` replace
    hooks/hook / sampo/core.py with that text. Returns the plugin folder."""
    plugin = os.path.join(root, "plugin")
    os.makedirs(os.path.join(plugin, "hooks"))
    hook = os.path.join(plugin, "hooks", "hook")
    shutil.copy2(os.path.join(PLUGIN, "hooks", "hook"), hook)
    if entry is not None:
        with open(hook, "w", encoding="utf-8") as f:
            f.write(entry)
    real = os.path.join(PLUGIN, "lib")
    lib = os.path.join(plugin, "lib")
    os.makedirs(os.path.join(lib, "sampo"))
    for name in os.listdir(real):
        if name not in ("sampo", "__pycache__"):
            os.symlink(os.path.join(real, name), os.path.join(lib, name))
    for name in os.listdir(os.path.join(real, "sampo")):
        if name != "__pycache__" and not (core is not None and name == "core.py"):
            os.symlink(os.path.join(real, "sampo", name), os.path.join(lib, "sampo", name))
    if core is not None:
        with open(os.path.join(lib, "sampo", "core.py"), "w", encoding="utf-8") as f:
            f.write(core)
    return plugin


class HookSmoke(SampoTestCase):
    def test_sound_tree_is_ok_and_quick(self):
        t0 = time.monotonic()
        ok, why = hooksmoke.run(PLUGIN)
        self.assertEqual((ok, why), (True, ""))
        self.assertLess(time.monotonic() - t0, budget())

    def test_default_is_the_running_tree(self):
        self.assertEqual(hooksmoke.run(), (True, ""))

    def test_broken_entry_is_named(self):
        plugin = make_tree(self.tmp, entry="#!/usr/bin/env python3\nraise SystemExit(1)\n")
        t0 = time.monotonic()
        ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok)
        self.assertIn("exit", why)
        self.assertLess(time.monotonic() - t0, budget())

    def test_broken_lib_is_named(self):
        plugin = make_tree(self.tmp, core="raise RuntimeError('smoke: a broken lib')\n")
        t0 = time.monotonic()
        ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok, why)
        self.assertIn("allow case", why)  # SessionStart fails open (exit 0); the guard's fail-closed refusal of `ls` shows it
        self.assertLess(time.monotonic() - t0, budget())

    def test_broken_working_copy_in_a_git_checkout_still_fails(self):
        import subprocess
        plugin = os.path.join(self.tmp, "plugin")
        shutil.copytree(PLUGIN, plugin, ignore=shutil.ignore_patterns("__pycache__", "tests"), symlinks=True)
        git = ["git", "-C", self.tmp, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(git + ["init", "-q"], check=True)
        subprocess.run(git + ["add", "-A"], check=True, capture_output=True)
        subprocess.run(git + ["commit", "-q", "-m", "good"], check=True, capture_output=True)
        with open(os.path.join(plugin, "lib", "sampo", "core.py"), "w", encoding="utf-8") as f:
            f.write("raise RuntimeError('smoke: a broken lib')\n")
        ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok, why)
        self.assertIn("failed to import", why)

    def test_unwritable_temp_is_a_result_not_a_raise(self):
        with mock.patch("tempfile.mkdtemp", side_effect=OSError("disk full")):
            ok, why = hooksmoke.run(PLUGIN)
        self.assertFalse(ok)
        self.assertIn("could not run", why)

    def test_a_guard_that_allows_the_block_case_fails(self):
        plugin = make_tree(self.tmp, entry="#!/usr/bin/env python3\nraise SystemExit(0)\n")
        ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok)
        self.assertIn("block", why)

    def test_a_guard_that_refuses_the_allow_case_fails(self):
        plugin = make_tree(self.tmp, entry="#!/usr/bin/env python3\nimport sys\nsys.stderr.write('no')\nraise SystemExit(2)\n")
        ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok)
        self.assertIn("exit 2", why)

    def test_output_that_is_not_json_fails(self):
        plugin = make_tree(self.tmp, entry="#!/usr/bin/env python3\nimport sys\nprint('{nope')\n"
                           "raise SystemExit(2 if 'PreToolUse' in sys.argv and 'curl' in sys.stdin.read() else 0)\n")
        ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok)
        self.assertIn("JSON", why)

    def test_a_hung_hook_is_cut_off(self):
        plugin = make_tree(self.tmp, entry="#!/usr/bin/env python3\nimport time\ntime.sleep(60)\n")
        t0 = time.monotonic()
        with mock.patch.object(hooksmoke, "CALL_SECONDS", 1):
            ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok)
        self.assertIn("timed out", why)
        self.assertLess(time.monotonic() - t0, budget())

    def test_missing_entry_is_a_result_not_a_raise(self):
        ok, why = hooksmoke.run(os.path.join(self.tmp, "nowhere"))
        self.assertFalse(ok)
        self.assertIn("hooks/hook", why)

    def test_the_callers_state_is_untouched(self):
        os.makedirs(os.path.join(self.home, "state", "logs"))  # an existing folder: a write inside it must show
        before = tree_stamp(self.home)
        hooksmoke.run(PLUGIN)
        self.assertEqual(tree_stamp(self.home), before)

    def test_the_state_check_sees_a_write_deep_in_a_folder(self):
        os.makedirs(os.path.join(self.home, "state", "logs"))
        before = tree_stamp(self.home)
        with open(os.path.join(self.home, "state", "logs", "hooks.log"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.assertNotEqual(tree_stamp(self.home), before)

    def test_budget_grows_on_a_crowded_box(self):
        with mock.patch("os.getloadavg", return_value=(0.5, 0.5, 0.5)), mock.patch("os.cpu_count", return_value=16):
            self.assertEqual(budget(), BUDGET_S)
        with mock.patch("os.getloadavg", return_value=(40.0, 40.0, 40.0)), mock.patch("os.cpu_count", return_value=16):
            self.assertGreater(budget(), BUDGET_S)

    def test_scratch_is_removed(self):
        mine = tempfile.gettempdir()
        before = {n for n in os.listdir(mine) if n.startswith("sampo-hooksmoke-")}
        hooksmoke.run(PLUGIN)
        self.assertEqual({n for n in os.listdir(mine) if n.startswith("sampo-hooksmoke-")}, before)


class Fallthrough(unittest.TestCase):
    """T-6051: the PreToolUse hook_ms rows by whether sampo-fast answered them (a row it answered carries fast true) and
    whether the tool is one it can answer at all (its eligible set; the rest always go to the Python hook)."""

    def rows(self):
        return [
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": 20.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": 1.0, "fast": True},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": 80.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "SendMessage", "ms": 10.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "mcp__claude_ai_Claude_Docs__read", "ms": 5.0},
            {"kind": "hook_ms", "event": "Stop", "ms": 900.0},
            {"kind": "tool", "tool": "Read"},
        ]

    def test_counts_and_share_over_eligible_calls(self):
        got = hook_fallthrough.fallthrough(self.rows())
        self.assertEqual(got["pre_tool_use"], 5, "Stop and non-hook rows are not PreToolUse calls")
        self.assertEqual(got["fast"], 1)
        self.assertEqual(got["python"], 4)
        self.assertEqual(got["eligible"], 4, "two Reads, SendMessage and the docs tool; Bash is always Python's")
        self.assertEqual(got["eligible_fell_through"], 3)
        self.assertAlmostEqual(got["fell_through_share"], 0.75, places=4)

    def test_ms_is_wall_time_and_says_so(self):
        got = hook_fallthrough.fallthrough(self.rows())
        self.assertAlmostEqual(got["python_ms"], 20.0 + 80.0 + 10.0 + 5.0)
        self.assertIsNone(got["cpu_s"], "no row carries cpu, so no CPU total")
        self.assertEqual(got["cpu_unmeasured_rows"], 5)
        self.assertIn("wall", got["ms_note"])

    def test_cpu_totals_per_group_in_seconds(self):
        # T-6051: hook_ms rows carry cpu in ms (hooks.py own_cpu_ms, sampo-fast clock()); sum them per group
        rows = [
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": 20.0, "cpu": 15.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": 1.0, "fast": True, "cpu": 2.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": 80.0, "cpu": 60.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "SendMessage", "ms": 10.0, "cpu": 250.0},
        ]
        got = hook_fallthrough.fallthrough(rows)
        # SendMessage is eligible (FAST_TOOLS), so the fell-through group is Read 15 + SendMessage 250 ms
        self.assertEqual(got["cpu_s"], {"fast": 0.002, "python": 0.325, "eligible_fell_through": 0.265})
        self.assertEqual(got["cpu_unmeasured_rows"], 0)

    def test_a_group_with_no_cpu_is_null_and_unusable_cpu_is_unmeasured(self):
        rows = [
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": 20.0, "cpu": 10.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": 1.0, "fast": True},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": 80.0, "cpu": -5.0},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": 80.0, "cpu": float("inf")},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": 80.0, "cpu": "7"},
            {"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": 80.0, "cpu": None},
        ]
        got = hook_fallthrough.fallthrough(rows)
        self.assertEqual(got["cpu_s"], {"fast": None, "python": 0.01, "eligible_fell_through": 0.01})
        self.assertEqual(got["cpu_unmeasured_rows"], 5, "missing, negative, non-finite and non-number cpu are not zero")

    def test_the_measurement_is_in_the_tests_folder_not_the_shipped_hooksmoke(self):
        # T-8069: the fall-through report is a test-side measurement; sampo.hooksmoke keeps only the smoke run
        self.assertFalse(hasattr(hooksmoke, "fallthrough"))
        self.assertFalse(hasattr(hooksmoke, "FAST_TOOLS"))
        self.assertTrue(hasattr(hooksmoke, "run"))

    def test_no_eligible_calls_means_no_share(self):
        got = hook_fallthrough.fallthrough([{"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": 1.0}])
        self.assertIsNone(got["fell_through_share"])

    def test_only_the_docs_tools_sampo_fast_answers_are_eligible(self):
        # T-6051: the crate's DOCS_TOOLS (main.rs) are eight names; a ninth docs tool falls through to Python always
        self.assertTrue(hook_fallthrough._eligible("mcp__claude_ai_Claude_Docs__read"))
        self.assertFalse(hook_fallthrough._eligible("mcp__claude_ai_Claude_Docs__frobnicate"))
        self.assertFalse(hook_fallthrough._eligible(None))

    def test_the_tool_lists_match_the_crate_they_mirror(self):
        # T-8069: hook_fallthrough's FAST_TOOLS and DOCS_TOOLS copy sampo-fast's lists (main.rs), with no drift test. The crate
        # answers Read, Agent, Task, and OUTWARD less the schedulers (SCHEDULERS answers None: Python's), and DOCS_TOOLS.
        import re
        with open(os.path.join(PLUGIN, "native", "crates", "sampo-fast", "src", "main.rs"), encoding="utf-8") as f:
            src = f.read()

        def arr(name):
            body = re.search(rf"const {name}: \[&str; \d+\] = \[(.*?)\];", src, re.S).group(1)
            return set(re.findall(r'"([^"]+)"', body))
        answered = {"Read", "Agent", "Task"} | (arr("OUTWARD") - arr("SCHEDULERS"))
        self.assertEqual(set(hook_fallthrough.FAST_TOOLS), answered, "FAST_TOOLS drifted from sampo-fast's answered tools (main.rs)")
        self.assertEqual(set(hook_fallthrough.DOCS_TOOLS), arr("DOCS_TOOLS"), "DOCS_TOOLS drifted from sampo-fast's DOCS_TOOLS")

    def test_a_non_numeric_ms_counts_as_zero_and_the_caveat_is_named(self):
        got = hook_fallthrough.fallthrough([{"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": "x"}])
        self.assertEqual(got["python_ms"], 0.0)
        self.assertIn("unverified", got["install_caveat"])

    def test_a_non_finite_ms_counts_as_zero(self):
        got = hook_fallthrough.fallthrough([{"kind": "hook_ms", "event": "PreToolUse", "tool": "Read", "ms": float("inf")}])
        self.assertEqual(got["python_ms"], 0.0)


class TimedOutHookGroup(SampoTestCase):  # T-7198: a hook that times out takes the children it started with it
    def test_a_timed_out_hook_takes_the_children_it_started_with_it(self):
        plugin = os.path.join(self.tmp, "plugin")
        os.makedirs(os.path.join(plugin, "hooks"))
        pid_file = os.path.join(self.tmp, "child.pid")
        with open(os.path.join(plugin, "hooks", "hook"), "w") as f:
            f.write("import subprocess, time\n"
                    "child = subprocess.Popen(['sleep', '300'])\n"
                    f"open({pid_file!r}, 'w').write(str(child.pid))\n"
                    "time.sleep(300)\n")
        started = time.monotonic()
        with mock.patch.object(hooksmoke, "CALL_SECONDS", 1):
            ok, why = hooksmoke.run(plugin)
        self.assertFalse(ok)
        self.assertIn("timed out", why)
        self.assertLess(time.monotonic() - started, 30, "the timeout bounds the smoke")
        child = int(open(pid_file).read())
        for _ in range(50):  # the group is killed: the child is gone (or reaped by init) within a moment
            try:
                os.kill(child, 0)
            except ProcessLookupError:
                return
            time.sleep(0.1)
        self.fail(f"the hook's child {child} is still running after the smoke timed out")


if __name__ == "__main__":
    unittest.main()
