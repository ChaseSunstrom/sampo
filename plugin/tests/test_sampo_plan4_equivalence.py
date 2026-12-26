"""T-7288: `sampo plan4 ID …` makes the same calls a plan_4*.sh version makes. The script is read as text (shlex), never run:
its `s` helper and `sampo task ac/step/set/log`, `sampo lane brief` lines become the expected chain, and the verb's dry run
must print that chain in the same order with the same arguments."""
import os
import re
import json
import shlex
import unittest

import helpers  # noqa: F401
from helpers import ForemanTestCase
from sampo import core as c

SCRIPTS = os.path.expanduser("~/.cache/claude-ops/scripts")
REAL = ["plan_4154.sh", "plan_4155.sh", "plan_4363b.sh"]

# Three versions in the shape 103 of the 131 real scripts share: a verify per criterion, four sections through `s`,
# one step, then the brief. Each names its own task, so the chain is checked for three tasks, not one.
SYNTH = {
    "plan_4101.sh": """#!/bin/bash
cd ~/.claude/foreman || exit 1
s() { sampo task set T-4101 --section "$1" --text "$2" 2>&1 | tail -n 1 | cut -c1-40; }
sampo task ac T-4101 edit 1 --verify "python3 plugin/tests/run.py test_alpha -k one" 2>&1 | tail -n 1 | cut -c1-50
sampo task ac T-4101 edit 2 --verify "python3 plugin/tests/run.py test_alpha -k two" 2>&1 | tail -n 1 | cut -c1-50
s Interpretation "Reading 1: the first thing. Reading 2 ruled out: the second thing."
s Approach "Option A: use what exists. Choice A (80%)."
s Non-goals "No change to the guard."
s "Risks and rollback" "Risk: small. Rollback: revert."
sampo task step T-4101 "do the first thing" 2>&1 | tail -n 1 | cut -c1-40
sampo lane brief T-4101 2>&1 | grep -v "://" | grep "launch\\|refus" | cut -c1-260
""",
    "plan_4102.sh": """#!/bin/bash
cd ~/.claude/foreman || exit 1
s() { sampo task set T-4102 --section "$1" --text "$2" 2>&1 | tail -n 1 | cut -c1-40; }
sampo task ac T-4102 edit 1 --verify "python3 plugin/tests/run.py test_beta -k one" 2>&1 | tail -n 1 | cut -c1-50
s Interpretation "Beta reading: quoted 'single' words stay whole."
s Approach "Option A: a wrapper. Choice A (70%)."
s Non-goals "Nothing else."
s "Risks and rollback" "Risk: none. Rollback: revert the commit."
sampo task step T-4102 "wrap the calls" 2>&1 | tail -n 1 | cut -c1-40
sampo lane brief T-4102 2>&1 | grep -v "://" | grep "launch" | cut -c1-260
""",
    "plan_4103.sh": """#!/bin/bash
cd ~/.claude/foreman || exit 1
s() { sampo task set T-4103 --section "$1" --text "$2" 2>&1 | tail -n 1 | cut -c1-40; }
sampo task ac T-4103 edit 1 --verify "python3 plugin/tests/run.py test_gamma -k one" 2>&1 | tail -n 1 | cut -c1-50
sampo task ac T-4103 edit 2 --verify "python3 plugin/tests/run.py test_gamma -k two" 2>&1 | tail -n 1 | cut -c1-50
s Interpretation "Gamma reading: a = b and c=d stay as written."
s Approach "Option A: use what exists. Choice A (60%)."
s Non-goals "None."
s "Risks and rollback" "Risk: low. Rollback: revert."
sampo task step T-4103 "first step" 2>&1 | tail -n 1 | cut -c1-40
sampo task step T-4103 "second step" 2>&1 | tail -n 1 | cut -c1-40
sampo lane brief T-4103 2>&1 | grep -v "://" | grep "plan\\|rival" | cut -c1-260
""",
    "plan_4104.sh": """#!/bin/bash
cd ~/.claude/foreman || exit 1
s() { sampo task set T-4104 --section "$1" --text "$2" 2>&1 | tail -n 1 | cut -c1-40; }
sampo task ac T-4104 edit 1 --verify "python3 plugin/tests/run.py test_delta -k one" 2>&1 | tail -n 1 | cut -c1-50
s Interpretation "Delta reading: a criterion added by the script."
s Approach "Option A: use what exists. Choice A (75%)."
sampo task ac T-4104 add "delta extra criterion" --verify "python3 plugin/tests/run.py test_delta -k extra" 2>&1 | tail -n 1 | cut -c1-50
sampo task step T-4104 "the delta step" 2>&1 | tail -n 1 | cut -c1-40
sampo task log T-4104 "delta logged by the script" 2>&1 | tail -n 1 | cut -c1-40
sampo lane brief T-4104 2>&1 | grep -v "://" | grep "launch" | cut -c1-260
""",
}


def statements(text):
    """The script's statements: a line, or several lines when a quoted argument runs over (plan_4363b.sh's Approach).
    A comment or the cd line is none; a quote that never closes is an error, never a silent drop."""
    buf = None
    for raw in text.splitlines():
        if buf is None:
            line = raw.strip()
            if not line or line.startswith(("#", "cd ", "s() ")):
                continue
            buf = line
        else:
            buf += "\n" + raw
        try:
            shlex.split(buf, posix=True)
        except ValueError:
            continue  # the quote is open: the statement goes on to the next line
        yield buf
        buf = None
    if buf is not None:
        raise ValueError(f"a statement never closes its quote: {buf[:80]!r}")


def script_chain(text):
    """The verb's argv calls a script makes, read from its text: `s SECTION "TEXT"` lines, `sampo task ac ID edit N
    --verify CMD`, `sampo task step ID "TEXT"`, `sampo lane brief ID`. Each line is split by shlex up to its first pipe."""
    tid = re.search(r"T-\d+[a-z]?", text).group(0)
    calls = []
    for stmt in statements(text):
        toks = []
        for t in shlex.split(stmt, posix=True):
            if t.startswith(("|", "2>", ">")) or t == "|":
                break
            toks.append(t)
        if not toks:
            continue
        if toks[0] == "s" and len(toks) == 3:  # the helper: s SECTION TEXT
            calls.append(["task", "set", tid, "--section", toks[1], "--text", toks[2]])
        elif toks[:3] == ["sampo", "task", "ac"] and toks[4:5] == ["edit"]:
            calls.append(["task", "ac", tid, "edit", toks[5], "--verify", toks[toks.index("--verify") + 1]])
        elif toks[:3] == ["sampo", "task", "ac"] and toks[4:5] == ["add"]:  # with --verify: the task new --ac form
            cmd = toks[toks.index("--verify") + 1] if "--verify" in toks else None
            calls.append(["task", "ac", tid, "add", f"{toks[5]} :: {cmd}" if cmd else toks[5]])
        elif toks[:3] == ["sampo", "task", "step"] and len(toks) == 5:
            calls.append(["task", "step", tid, "add", toks[4]])
        elif toks[:3] == ["sampo", "task", "log"] and len(toks) == 5:
            calls.append(["task", "log", tid, toks[4]])
        elif toks[:3] == ["sampo", "lane", "brief"]:
            calls.append(["lane", "brief", tid])
    return tid, calls


def shown(calls):
    """The chain as the dry run prints it, split back: a newline inside an argument is shown as \\n, one line a call."""
    return [["sampo", *[x.replace("\n", "\\n") for x in c]] for c in calls]


def plan_args(tid, calls):
    """The plan4 flags that name the same calls, in the same order the verb runs them."""
    args = [tid]
    for c in calls:
        if c[:2] == ["task", "ac"] and c[3] == "edit":
            args += ["--verify", f"{c[4]}={c[6]}"]
    for c in calls:
        if c[:2] == ["task", "set"] and c[3] == "--section":
            args += ["--section", f"{c[4]}={c[6]}"]
    for c in calls:
        if c[:2] == ["task", "step"]:
            args += ["--step", c[4]]
    for c in calls:
        if c[:2] == ["task", "ac"] and c[3] == "add":
            args += ["--ac", c[4]]
    for c in calls:
        if c[:2] == ["task", "log"]:
            args += ["--log", c[3]]
    if any(c[:2] == ["lane", "brief"] for c in calls):
        args += ["--brief"]
    return args


class Equivalence(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)  # the verifies name this file: task ac checks it exists
        open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w").close()
        with open(os.path.join(self.repo, "plugin", "tests", "test_delta.py"), "w") as f:  # T-8612: the tests they select
            f.write("import unittest\n\n\nclass Delta(unittest.TestCase):\n    def test_one(self):\n        pass\n\n"
                    "    def test_extra(self):\n        pass\n")

    def new_task(self):
        r = self.fm("task", "new", "Plan4 equivalence fixture", "--type", "FIX", "--tier", "S", "--raw", "equivalence",
                    "--ac", "first :: python3 -c 'print(1)'", "--step", "old step", "--json")
        return json.loads(r.stdout)["id"]

    def test_live_run_leaves_the_effects_the_script_makes(self):
        tid = self.new_task()
        self.fm("task", "ac", tid, "add", "second :: python3 -c 'print(2)'")
        tid, calls = script_chain(SYNTH["plan_4104.sh"].replace("T-4104", tid))
        calls = [x for x in calls if x[:2] != ["lane", "brief"]]  # the brief is the verb's own check, not this one
        r = self.fm("plan4", *plan_args(tid, calls))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(b.section("Interpretation").strip(), "Delta reading: a criterion added by the script.")
        self.assertEqual([cmd for _, cmd in b.verify_cmds()],
                         ["python3 plugin/tests/run.py test_delta -k one", "python3 -c 'print(2)'",
                          "python3 plugin/tests/run.py test_delta -k extra"])  # the fixture's own criterion 2 stays
        self.assertIn("the delta step", [s.text for s in b.steps()])
        self.assertEqual(sum(ln.endswith("delta logged by the script") for ln in b.section("Log").splitlines()), 1)

    def dry(self, args):
        r = self.fm("plan4", *args, "--dry-run")
        return [shlex.split(ln) for ln in r.stdout.splitlines() if ln.startswith("sampo ")]

    def test_three_script_versions_make_the_same_calls(self):
        for name, text in SYNTH.items():
            with self.subTest(script=name):
                tid, calls = script_chain(text)
                self.assertGreaterEqual(len(calls), 5, calls)
                got = self.dry(plan_args(tid, calls))
                self.assertEqual(shown(calls), got)

    def test_real_versions_when_the_cache_holds_them(self):
        present = [n for n in REAL if os.path.isfile(os.path.join(SCRIPTS, n))]
        if len(present) < 3:
            self.skipTest(f"{len(present)} of {len(REAL)} real plan_4 versions in {SCRIPTS}: the synthetic three run here")
        for name in present:
            with self.subTest(script=name), open(os.path.join(SCRIPTS, name), encoding="utf-8") as f:
                tid, calls = script_chain(f.read())
                if not calls:
                    continue
                got = self.dry(plan_args(tid, calls))
                self.assertEqual(shown(calls), got)


if __name__ == "__main__":
    unittest.main()
