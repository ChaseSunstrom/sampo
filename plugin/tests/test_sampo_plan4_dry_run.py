"""T-7288: `sampo plan4 ID … --dry-run` prints the chain of calls the live run would make, one `sampo …` line each, and writes
nothing: no task file, no log, no state under the home or the repo's .sampo folder changes."""
import hashlib
import json
import os
import shlex
import unittest

import helpers  # noqa: F401
from helpers import ForemanTestCase

ARGS = ["--verify", "1=python3 -c 'print(2)'", "--section", "Approach=Option A: use what exists. Choice A (80%).",
        "--step", "write the test", "--log", "planned by hand", "--brief"]


ACCOUNTING = ("cpu.jsonl", "calls.jsonl")  # every verb's own per-invocation rows: a read appends them, planning state is not


def tree_digest(*roots):
    """Every file under the roots with its sha1, so a write anywhere in them shows. Left out: the per-invocation rows every
    verb appends, the trunk-red fold cache a non-isolated verb refreshes (cache/, derived), and lock files."""
    out = {}
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames.sort()
            if os.path.basename(dirpath) == "cache":
                continue
            for name in sorted(f for f in filenames if f not in ACCOUNTING and not f.endswith(".lock")):
                path = os.path.join(dirpath, name)
                with open(path, "rb") as f:
                    out[path] = hashlib.sha1(f.read()).hexdigest()
    return out


class DryRun(ForemanTestCase):
    def new_task(self):
        r = self.fm("task", "new", "Plan4 dry run fixture", "--type", "FIX", "--tier", "S", "--raw", "dry run",
                    "--ac", "alpha works :: python3 -c 'print(1)'", "--step", "do it", "--json")
        return json.loads(r.stdout)["id"]

    def test_dry_run_prints_the_chain_and_writes_nothing(self):
        tid = self.new_task()
        before = tree_digest(self.home, os.path.join(self.repo, ".sampo"))
        r = self.fm("plan4", tid, *ARGS, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = [shlex.split(ln) for ln in r.stdout.splitlines() if ln.startswith("sampo ")]
        self.assertEqual(
            [ln[1:4] for ln in lines],
            [["task", "ac", tid], ["task", "set", tid], ["task", "step", tid], ["task", "log", tid], ["lane", "brief", tid]],
            r.stdout)
        self.assertEqual(lines[0][4:], ["edit", "1", "--verify", "python3 -c 'print(2)'"])
        self.assertEqual(lines[1][4:], ["--section", "Approach", "--text", "Option A: use what exists. Choice A (80%)."])
        self.assertEqual(lines[2][4:], ["add", "write the test"])
        self.assertEqual(lines[3][4:], ["planned by hand"])
        after = tree_digest(self.home, os.path.join(self.repo, ".sampo"))
        changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
        self.assertEqual(changed, [], "a dry run wrote state")

    def test_dry_run_never_calls_the_brief_without_the_flag(self):
        tid = self.new_task()
        r = self.fm("plan4", tid, "--step", "one more", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("lane brief", r.stdout)
        self.assertIn("task step", r.stdout)


if __name__ == "__main__":
    unittest.main()
