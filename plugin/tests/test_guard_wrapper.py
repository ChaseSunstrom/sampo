"""hooks/guard and the end of hooks/fast: the shell above the Python guard. The guard's answers are exit 0 and 2; whatever else
becomes of its process (a crash, a kill by the kernel, a file that is gone) refuses the call. Claude Code documents what it
does with a failed hook (onFailure: block), but not for one that a signal ended, so the refusal does not rest on it."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from helpers import PLUGIN, busy_factor

DATA = b'{"tool_name": "Bash", "tool_input": {"command": "x"}}\n\xff\x00tail'
STUB = """#!/bin/sh
printf '%s\\n' "$@"
cat
echo "the guard's own words" >&2
{end}
"""


class GuardWrapper(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="sampo-guard-wrapper-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.hooks = os.path.join(self.tmp, "a plugin", "hooks")  # a space in the path
        os.makedirs(self.hooks)
        for name in ("guard", "fast"):  # no native binary beside this copy of fast
            shutil.copy2(os.path.join(PLUGIN, "hooks", name), self.hooks)

    def run_entry(self, entry, end):
        hook = os.path.join(self.hooks, "hook")
        if end is not None:
            with open(hook, "w") as f:
                f.write(STUB.replace("{end}", end))
            os.chmod(hook, 0o755)
        elif os.path.exists(hook):
            os.remove(hook)
        return subprocess.run([os.path.join(self.hooks, entry), "PreToolUse", "two words"], input=DATA, capture_output=True,
                              timeout=30 * busy_factor())

    def test_an_answer_passes_as_it_is(self):
        for entry in ("guard", "fast"):
            for code in (0, 2):
                with self.subTest(entry=entry, code=code):
                    r = self.run_entry(entry, f"exit {code}")
                    self.assertEqual((r.returncode, r.stdout, r.stderr),
                                     (code, b"PreToolUse\ntwo words\n" + DATA, b"the guard's own words\n"))

    def test_anything_else_refuses_the_call(self):
        for entry in ("guard", "fast"):
            for name, end in (("an exit 1", "exit 1"), ("126", "exit 126"), ("127", "exit 127"), ("255", "exit 255"),
                              ("killed", "kill -KILL $$"), ("ended", "kill -TERM $$"), ("no such file", None)):
                with self.subTest(entry=entry, end=name):
                    r = self.run_entry(entry, end)
                    self.assertEqual(r.returncode, 2, r)
                    self.assertIn(b"the call is refused", r.stderr.splitlines()[-1])

    def test_a_guard_that_may_not_run_refuses_too(self):
        hook = os.path.join(self.hooks, "hook")
        for entry in ("guard", "fast"):
            with self.subTest(entry):
                with open(hook, "w") as f:
                    f.write("#!/bin/sh\nexit 0\n")
                os.chmod(hook, 0o644)
                r = subprocess.run([os.path.join(self.hooks, entry), "PreToolUse"], input=DATA, capture_output=True,
                                   timeout=30 * busy_factor())
                self.assertEqual(r.returncode, 2, r)

    def test_every_guard_event_runs_through_it(self):
        with open(os.path.join(PLUGIN, "hooks", "hooks.json"), encoding="utf-8") as f:
            table = json.load(f)["hooks"]
        for event in ("PreToolUse", "PreSkillShellCommand"):
            for e in table[event]:
                with self.subTest(event=event, matcher=e["matcher"][:40]):
                    self.assertEqual([h["command"].rsplit("/", 1)[1] for h in e["hooks"]],
                                     ["fast" if e["matcher"] == "Read" else "guard"])
        self.assertTrue(os.access(os.path.join(PLUGIN, "hooks", "guard"), os.X_OK))
