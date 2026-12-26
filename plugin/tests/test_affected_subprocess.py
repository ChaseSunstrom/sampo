# map-links: plugin/lib/sampo/map.py
"""T-4554: a test that runs the hook or the CLI in a child process the run recorder can't follow (a record holding "*",
the whole tree, and no function keys) is selected by the files it read whole. The 12-lane train's gate passed T-4511
(merge b58282bb5: hooks.py's refusal text) although test_sampo_spelling.Spelling, which reads that text through the
hook, was red with it: its record names no function, so ran_tests took it for a pre-T-3603 record and added nothing."""
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase

HOOKS = "plugin/lib/sampo/hooks.py"
SPELLING = "plugin/tests/test_sampo_spelling.py"
MERGE = "b58282bb5"


class AffectedSubprocess(ForemanTestCase):
    def top(self):
        top = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        if subprocess.run(["git", "-C", top, "cat-file", "-e", MERGE + "^{commit}"], capture_output=True).returncode:
            self.skipTest(f"merge {MERGE} isn't in this clone")
        return top

    def selected(self, top, records):
        """What ran_tests picks for merge b58282bb5's files with a run cache holding `records` (class: its keys)."""
        from sampo import map as smap
        import run
        common = subprocess.run(["git", "-C", top, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                capture_output=True, text=True, check=True).stdout.strip()
        files = subprocess.run(["git", "-C", top, "diff", "--name-only", MERGE + "^1", MERGE], capture_output=True,
                               text=True, check=True).stdout.split()
        self.assertIn(HOOKS, files)
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": os.path.join(self.tmp, "real")}):
            run.save_cache(run.cache_path(os.path.realpath(common)),
                           {cid: ["d", 2, keys] for cid, keys in records.items()}, 0)
            return smap.ran_tests(top, MERGE + "^1", MERGE, files)

    def test_a_class_whose_hook_only_hashed_the_library_is_left_to_the_merge_gate(self):  # T-3939
        from sampo import map as smap
        import run
        mod, guard = "plugin/lib/sampo/mod.py", "plugin/lib/fmguard.py"
        git = lambda *a: subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *a],  # noqa: E731
                                        check=True, capture_output=True)

        def write(rel, text):
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        records = {
            "test_walk.Walk": [mod, guard, run.RAN + mod + "::", run.RAN + mod + "::g", run.RAN + guard + "::_index_stamp"],
            "test_walk.Runs": [mod, guard, run.RAN + mod + "::f", run.RAN + guard + "::_index_stamp"],
            "test_scan.Scan": [mod, run.RAN + mod + "::g"],  # it reads the file itself: no hook's hash
            "test_old.Old": [mod, guard + "::_index_stamp"],  # from before the notes: what it ran of mod is not known
            "test_far.Far": [mod + "::g"]}
        write(mod, "def f():\n    return 1\n\n\ndef g():\n    return 2\n")
        for cid in records:
            write(f"plugin/tests/{cid.partition('.')[0]}.py", "import unittest\n")
        git("add", "-A")
        git("commit", "-qm", "base")
        write(mod, "def f():\n    return 3\n\n\ndef g():\n    return 2\n")
        git("commit", "-qam", "edit f")
        common = os.path.realpath(os.path.join(self.repo, ".git"))
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": os.path.join(self.tmp, "real")}):
            run.save_cache(run.cache_path(common), {cid: ["d", 1, [*keys, f"plugin/tests/{cid.partition('.')[0]}.py::"]]
                                                    for cid, keys in records.items()}, 0)
            every, mine, classes, swept = {}, {}, {}, {}
            smap.ran_tests(self.repo, "HEAD~1", "HEAD", [mod], by_class=every)
            smap.ran_tests(self.repo, "HEAD~1", "HEAD", [mod], by_class=mine, swept=swept)
            write(mod, "import os\n")  # nothing left to tell the functions by: each reader counts
            git("commit", "-qam", "gone")
            smap.ran_tests(self.repo, "HEAD~1", "HEAD", [mod], by_class=classes, swept={})
        walk, scan, old = (f"plugin/tests/test_{n}.py" for n in ("walk", "scan", "old"))
        self.assertEqual(every, {walk: {"Walk", "Runs"}, scan: {"Scan"}, old: {"Old"}}, "the merge gate runs them all")
        self.assertEqual(mine, {walk: {"Runs"}, scan: {"Scan"}, old: {"Old"}})
        self.assertEqual(swept, {walk: {"Walk"}})
        self.assertEqual(classes[walk], {"Walk", "Runs"})

    def test_merge_b58282bb5_selects_the_spelling_test_that_ran_the_hook_in_a_child(self):
        top = self.top()
        got = self.selected(top, {
            # what a run of Spelling leaves: the whole tree ("*", a child it couldn't follow), files read whole, no function
            "test_sampo_spelling.Spelling": ["\0git", "*", HOOKS, SPELLING, "plugin/hooks/hook", "plugin/bin/sampo"],
            # a class that ran another hook function: still left out
            "test_firewall.OutlineFirst": [HOOKS + "::", HOOKS + "::_outline_first", "plugin/tests/test_firewall.py"]})
        self.assertIn(SPELLING, got)
        self.assertNotIn("plugin/tests/test_firewall.py", got)

    def test_a_record_with_no_function_and_no_unfollowed_child_still_adds_nothing(self):
        """T-3711's guard: a pre-T-3603 record (every imported module read whole, no '*') is no signal."""
        top = self.top()
        got = self.selected(top, {"test_sampo_spelling.Spelling": [HOOKS, SPELLING],
                                  "test_firewall.OutlineFirst": [HOOKS + "::", HOOKS + "::_gate_pipe_deny",
                                                                 "plugin/tests/test_firewall.py"]})
        self.assertNotIn(SPELLING, got)

    def test_an_unfollowed_child_that_read_nothing_changed_adds_nothing(self):
        top = self.top()
        got = self.selected(top, {"test_sampo_spelling.Spelling": ["*", SPELLING, "plugin/lib/sampo/core.py"]})
        self.assertNotIn(SPELLING, got)
