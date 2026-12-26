"""T-10739. Small fixtures for the standalone source inventory. No product code is run."""
import ast
import gc
import json
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import one_source


class OneSource(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("plugin/lib/a.py", "settings = ['left', 'right', 'middle']\n")

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def test_cross_file_lists_sets_and_tuples_ignore_order_and_spelling(self):
        self.write("plugin/tests/test_words.py",
                   'words = ("le" "ft", # inline\n "middle", "ri\\x67ht")\n')
        self.write("plugin/lib/nested/other.py", "items = {'middle', 'left', 'right'}\n")
        copies, bad = one_source.scan(self.root)
        self.assertFalse(bad)
        self.assertEqual(copies, {("left", "middle", "right"): {
            "plugin/lib/a.py": [1], "plugin/lib/nested/other.py": [1], "plugin/tests/test_words.py": [1]}})

    def test_a_duplicate_only_in_tests_and_records_with_non_strings_do_not_count(self):
        same = "x = ('a', 'b', 'c')\n"
        self.write("plugin/tests/test_a.py", same)
        self.write("plugin/tests/test_b.py", same)
        self.write("plugin/lib/b.py", "v = ('a', 'b', 1)\nw = ('a', 'b')\n" + repr(same))
        self.assertEqual(one_source.scan(self.root), ({}, []))

    def test_baseline_rejects_an_additional_copy_of_an_existing_group_and_reports_a_fold(self):
        literal = "item = ['left', 'right', 'middle']\n"
        self.write("plugin/lib/b.py", literal)
        copies, _ = one_source.scan(self.root)
        saved = one_source.inventory(copies)
        self.assertEqual(one_source.compare(copies, saved), [])
        self.write("plugin/lib/b.py", "\n\n" + literal)
        self.assertEqual(one_source.compare(one_source.scan(self.root)[0], saved), [])
        self.write("plugin/lib/c.py", literal)
        self.assertIn("plugin/lib/c.py:1", "\n".join(one_source.compare(one_source.scan(self.root)[0], saved)))
        self.write("plugin/lib/c.py", "")
        self.write("plugin/lib/b.py", literal * 2)
        self.assertIn("plugin/lib/b.py:2", "\n".join(one_source.compare(one_source.scan(self.root)[0], saved)))
        self.write("plugin/lib/b.py", "")
        self.assertIn("remove", "\n".join(one_source.compare(one_source.scan(self.root)[0], saved)))

    def test_named_tests_commands_paths_and_marked_examples(self):
        self.write("plugin/tests/test_actual.py", "class Ready:\n    def test_on(self): pass\n")
        self.write("plugin/lib/refs.py", '''"""test_nonexistent.No"""
targets = ("test_actual", "test_none", "test_actual.Gone", "test_actual.py::Ready::test_off")
exists = "test_actual.Ready.test_on"
path = "plugin/lib/gone.py"
here = "plugin/lib/a.py"
command = "run `sampo task badverb` first"
valid = "run `sampo task new` first"
fixture = "test_missing.Gone"  # example
label = "test_count"
dynamic = f"plugin/lib/new/{name}.py"
glob = "plugin/lib/*.py"
''')
        _, problems = one_source.scan(self.root)
        self.assertEqual(len(problems), 5, problems)
        for name in ("test_none", "Gone", "test_off", "plugin/lib/gone.py", "badverb"):
            self.assertIn(name, "\n".join(problems))

    def test_an_output_needs_a_reason_and_partial_paths_and_command_templates_are_not_references(self):
        self.write("plugin/lib/samples.py", """
export = "plugin/lib/report.txt"  # generated: export builds this file on demand
mistake = "plugin/lib/unexplained.py"  # generated
fragment = "plugin/tests/test_" + module
example = "run `sampo VERB` and `fm VERB` for help"
""")
        _, bad = one_source.scan(self.root)
        self.assertEqual(len(bad), 1, bad)
        self.assertIn("unexplained.py", bad[0])

    def test_a_baseline_cannot_repeat_a_group_or_expand_its_allowance(self):
        self.write("plugin/lib/b.py", "items = ('left', 'middle', 'right')\n")
        copies, _ = one_source.scan(self.root)
        rows = one_source.inventory(copies)
        self.assertTrue(one_source.compare(copies, rows * 2))
        with mock.patch.object(one_source, "MAX_SITES", 1):
            self.assertTrue(one_source.compare(copies, rows))

    def test_targeted_walk_matches_the_original_walk_across_nested_python_syntax(self):
        tree = ast.parse(r'''
class C:
    """test_doc.Sample"""
    @decorate(("le" "ft", "mi\x64dle", r"right"))
    async def resolved(self, fallback={"right", "middle", "left"}):
        choices = [["left", "middle", "right"] for _ in things if _]
        match choices:
            case [item]:
                return f"{item!r}: {('left', 'middle', 'right')}"
        return "left", "middle", "right"
''')
        groups = (ast.List, ast.Tuple, ast.Set)
        references = (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.JoinedStr, ast.Constant)
        for library in (True, False):
            expected = [n for n in ast.walk(tree) if isinstance(n, groups + (references if library else ()))]
            self.assertEqual(list(one_source.source_nodes(tree, library)), expected)

    def test_scanning_restores_the_cycle_collector_after_errors_and_respects_its_prior_state(self):
        original = gc.isenabled()
        try:
            for enabled in (False, True):
                (gc.enable if enabled else gc.disable)()
                with mock.patch.object(ast, "parse", side_effect=SyntaxError()):
                    with self.assertRaises(SyntaxError):
                        one_source.scan(self.root)
                self.assertEqual(gc.isenabled(), enabled)
                one_source.scan(self.root)
                self.assertEqual(gc.isenabled(), enabled)
        finally:
            (gc.enable if original else gc.disable)()

    def test_a_broken_source_is_visible(self):
        self.write("plugin/lib/unfinished.py", "x = [")
        with self.assertRaises(SyntaxError):
            one_source.scan(self.root)


class Changed(unittest.TestCase):
    """A lane answers for its own files only."""
    write = OneSource.write

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("plugin/lib/a.py", "settings = ['left', 'right', 'middle']\n")
        self.write("plugin/lib/b.py", "both = ('one', 'two', 'three')\n")
        self.write("plugin/lib/c.py", "both = ('one', 'two', 'three')\ngone = 'test_nothing.Here'\n")
        self.git("init", "-q", "-b", "main")
        self.commit()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def test_another_files_copy_and_missing_name_are_not_this_lanes(self):
        self.write("plugin/lib/d.py", "x = 1\n")
        self.assertEqual(one_source.changed_problems({"plugin/lib/d.py"}, self.root, []), [])
        self.assertEqual(len(one_source.compare(*[one_source.scan(self.root)[0], []])), 2, "the whole tree still says so")

    def test_a_copy_a_fold_and_a_gone_name_in_a_changed_file_are(self):
        self.write("plugin/lib/d.py", "mine = ['middle', 'left', 'right']\nname = 'test_nothing.Else'\n")
        self.write("plugin/tests/test_d.py", "again = {'left', 'right', 'middle'}\n")
        said = one_source.changed_problems({"plugin/lib/d.py", "plugin/tests/test_d.py"}, self.root, [])
        self.assertEqual([x.split(": ")[0] for x in said], ["plugin/lib/d.py:1", "plugin/tests/test_d.py:1", "plugin/lib/d.py:2"])
        saved = [[["one", "three", "two"], {"plugin/lib/b.py": 1, "plugin/lib/c.py": 1}]]
        self.write("plugin/lib/b.py", "from c import both\n")
        self.assertEqual(one_source.changed_problems({"plugin/lib/b.py"}, self.root, saved),
                         ["plugin/lib/b.py: remove folded copies of ('one', 'three', 'two') from the baseline"])

    def test_a_copy_that_stood_in_the_file_before_the_lane_is_not_typed_again(self):
        self.write("plugin/lib/c.py", "both = ('one', 'two', 'three')\nx = 1\n")
        self.assertEqual(one_source.changed_problems({"plugin/lib/c.py"}, self.root, [], "HEAD"), [])
        self.assertEqual(len(one_source.changed_problems({"plugin/lib/c.py"}, self.root, [])), 1, "b.py holds the other")

    def test_the_changed_files_are_the_lanes_own_and_an_untracked_folder_is_no_path_root(self):
        lane = self.root / "lane"
        self.git("worktree", "add", "-q", "-b", "work", str(lane))
        self.write("plugin/lib/a.py", "settings = 1\n")
        self.commit()  # trunk moves on: not the lane's change
        (lane / "plugin/lib/b.py").write_text("both = 2\n")
        (lane / "plugin/lib/new.py").write_text("text = 'build/x'\n")
        (lane / "build").mkdir()
        self.assertEqual(one_source.changed_files(lane)[1], {"plugin/lib/b.py", "plugin/lib/new.py"})
        self.assertEqual(one_source.changed_problems({"plugin/lib/new.py"}, lane, []), [])
        self.assertIsNone(one_source.changed_files(self.root / "nowhere"))


class LaneChange(unittest.TestCase):
    """core.REPO_INVENTORIES runs it for a change to plugin/lib: this checkout's own changed files against the baseline."""

    def test_the_files_changed_here_type_no_list_again_and_name_only_what_exists(self):
        changed = one_source.changed_files()
        if changed is None:
            self.skipTest("no git history here to say what changed; WholeTree reads it all")
        base, files = changed
        self.assertEqual(one_source.changed_problems(files, base=base), [], "give the list one name and read it from there; a folded copy leaves the "
                                                                   "baseline (python3 plugin/tests/one_source.py --inventory)")


class SharedLists(unittest.TestCase):
    """A list that several modules read from one place loses a word for all of them at once: the words each must keep."""

    def test_each_shared_list_keeps_its_words(self):
        import helpers  # noqa: F401  (plugin/lib on sys.path)
        import fmguard
        from sampo.base import text
        for name, held, least in (("on", text.ON_WORDS, "on 1 yes true"), ("no file", text.NO_FILE_PARTS, " . .. .git"),
                                  ("copies", text.COPY_TOOLS, "cp mv install ln"),
                                  ("push", fmguard.PUSH_FORCE, "--force --force-with-lease --force-if-includes"),
                                  ("forge", fmguard.FORGE_VALUED, "-R --repo --hostname")):
            with self.subTest(name):
                self.assertGreaterEqual(set(held), set(least.split(" ")))


class WholeTree(unittest.TestCase):
    """This repository itself, for the train's gate and a full run: a lane runs LaneChange."""
    maxDiff = None  # the whole list of what to repair, not its length

    def test_no_list_is_typed_again_and_every_name_resolves(self):
        copies, bad = one_source.scan()
        self.assertEqual(bad, [], "a test, module, verb or path named in plugin/lib that does not exist; mark an example with # example")
        saved = json.loads(one_source.BASELINE.read_text(encoding="utf-8"))
        problems = one_source.compare(copies, saved)
        self.assertEqual(problems, [], "give the list one name and read it from there; a folded copy leaves the baseline "
                                       "(python3 plugin/tests/one_source.py --inventory)")
