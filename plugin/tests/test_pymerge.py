"""T-10732: plugin/lib and plugin/tests .py files merge through a driver (merge=sampo-py) that keeps both sides when each only
ADDED: entries to one dict, set, list or tuple literal, or whole functions and classes at one place. A changed line, one
key or name twice, a path outside the two folders and a result that does not compile stay a conflict. A union the driver
made is written to a ledger in the git common dir, which the train reads to prove it (test_train.InsertionUnionLib)."""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from sampo import pymerge  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = "plugin/lib/sampo/thing.py"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"})


def lines(*xs):
    return "".join(f"{x}\n" for x in xs)


class Union(unittest.TestCase):
    """pymerge.union(ours, base, theirs): the merged bytes, or None to leave the conflict."""

    def union(self, base, ours, theirs):
        got = pymerge.union(ours.encode(), base.encode(), theirs.encode())
        return None if got is None else got.decode()

    def test_an_import_inserted_into_a_body_that_rebinds_a_name_there_stays_a_conflict(self):
        # adversary review: `from tools import helper` added into run() beside another insert made `return helper`
        # return tools.helper with no conflict (imports were left out of the nested repeat check)
        base = lines("def run():", "    helper = 1", "    return helper")
        ours = lines("def run():", "    helper = 1", "    from tools import helper", "    return helper")
        theirs = lines("def run():", "    helper = 1", "    log(1)", "    return helper")
        self.assertIsNone(self.union(base, ours, theirs))

    def test_dict_keys_python_counts_as_one_stay_a_conflict(self):
        # adversary review: 1 and True are one key, so {1: "a", True: "b"} keeps only "b"
        base = lines("T = {", "    0: 'z',", "}")
        ours = lines("T = {", "    0: 'z',", "    1: 'a',", "}")
        theirs = lines("T = {", "    0: 'z',", "    True: 'b',", "}")
        self.assertIsNone(self.union(base, ours, theirs))

    def test_two_entries_added_after_a_last_entry_that_has_its_comma_keep_both(self):
        base = lines("T = {", '    "a": 1,', "}")
        self.assertEqual(self.union(base, lines("T = {", '    "a": 1,', '    "b": 2,', "}"),
                                    lines("T = {", '    "a": 1,', '    "c": 3,', "}")),
                         lines("T = {", '    "a": 1,', '    "b": 2,', '    "c": 3,', "}"))

    def test_entries_without_a_comma_on_a_last_line_get_the_comma_the_first_needs(self):
        base = lines("T = {", '    "a": 1,', "}")
        self.assertEqual(self.union(base, lines("T = {", '    "a": 1,', '    "b": 2', "}"),
                                    lines("T = {", '    "a": 1,', '    "c": 3', "}")),
                         lines("T = {", '    "a": 1,', '    "b": 2,', '    "c": 3', "}"))

    def test_both_sides_appending_after_the_same_last_entry_write_its_comma_once(self):
        """The commonest table shape: `"a": 1` became `"a": 1,` on both sides, a base line in the conflict hunk."""
        base = lines("T = {", '    "a": 1', "}")
        got = self.union(base, lines("T = {", '    "a": 1,', '    "b": 2', "}"), lines("T = {", '    "a": 1,', '    "c": 3', "}"))
        self.assertEqual(got, lines("T = {", '    "a": 1,', '    "b": 2,', '    "c": 3', "}"))

    def test_a_tuple_a_list_and_a_set_union_the_same_way(self):
        for op, cl in (("(", ")"), ("[", "]"), ("{", "}")):
            base = lines(f"N = {op}", '    "a"', cl)
            got = self.union(base, lines(f"N = {op}", '    "a",', '    "b"', cl), lines(f"N = {op}", '    "a",', '    "c"', cl))
            self.assertEqual(got, lines(f"N = {op}", '    "a",', '    "b",', '    "c"', cl), op)

    def test_the_side_that_added_nothing_but_the_comma_keeps_the_others_entry(self):
        base = lines("T = [", '    "a"', "]")
        got = self.union(base, lines("T = [", '    "a",', "]"), lines("T = [", '    "a",', '    "c"', "]"))
        self.assertEqual(got, lines("T = [", '    "a",', '    "c"', "]"))

    def test_a_comment_after_the_last_entry_keeps_its_comment_and_the_comma_goes_before_it(self):
        base = lines("T = [", '    "a",', "]")
        got = self.union(base, lines("T = [", '    "a",', '    "b"  # lane one', "]"), lines("T = [", '    "a",', '    "c"', "]"))
        self.assertEqual(got, lines("T = [", '    "a",', '    "b",  # lane one', '    "c"', "]"))

    def test_multiline_entries_and_nested_literals_union(self):
        base = lines("T = {", '    "a": [', "        1,", "    ],", "}")
        ours = lines("T = {", '    "a": [', "        1,", "    ],", '    "b": [', "        2,", "    ]", "}")
        theirs = lines("T = {", '    "a": [', "        1,", "    ],", '    "c": {"k": 3}', "}")
        self.assertEqual(self.union(base, ours, theirs),
                         lines("T = {", '    "a": [', "        1,", "    ],", '    "b": [', "        2,", "    ],",
                               '    "c": {"k": 3}', "}"))

    def test_the_same_key_on_both_sides_is_a_conflict(self):
        base = lines("T = {", '    "a": 1,', "}")
        self.assertIsNone(self.union(base, lines("T = {", '    "a": 1,', '    "b": 2,', "}"),
                                     lines("T = {", '    "a": 1,', '    "b": 3,', "}")))
        self.assertIsNone(self.union(base, lines("T = {", '    "a": 1,', '    "b": 2', "}"),
                                     lines("T = {", '    "a": 1,', '    "b": 2 + 0', "}")))

    def test_a_key_the_table_already_holds_is_a_conflict(self):
        base = lines("T = {", '    "a": 1,', "}")
        self.assertIsNone(self.union(base, lines("T = {", '    "a": 1,', '    "a": 2,', "}"),
                                     lines("T = {", '    "a": 1,', '    "c": 3,', "}")))

    def test_the_same_entry_added_to_a_list_or_a_set_by_both_sides_is_a_conflict(self):
        for op, cl in (("[", "]"), ("(", ")"), ("{", "}")):
            base = lines(f"N = {op}", '    "a",', cl)
            self.assertIsNone(self.union(base, lines(f"N = {op}", '    "a",', '    "b"  # one', cl),
                                         lines(f"N = {op}", '    "a",', '    "b"', cl)), op)

    def test_a_changed_line_is_a_conflict(self):
        base = lines("T = {", '    "a": 1,', "}")
        self.assertIsNone(self.union(base, lines("T = {", '    "a": 2,', "}"), lines("T = {", '    "a": 3,', "}")))
        self.assertIsNone(self.union(base, lines("T = {", '    "a": 2,', '    "b": 1,', "}"),
                                     lines("T = {", '    "a": 3,', '    "c": 1,', "}")))

    def test_a_comma_added_outside_a_bracket_is_not_a_table_entry(self):
        """`x = 1,` is a tuple: appending a comma to the next line would make that line a tuple too."""
        base = lines("x = 1", "y = 2")
        self.assertIsNone(self.union(base, lines("x = 1,", "z = 3", "y = 2"), lines("x = 1,", "w = 4", "y = 2")))

    def test_arguments_of_a_call_and_a_subscript_are_not_a_table(self):
        base = lines("X = dict(", "    a=1", ")")
        self.assertIsNone(self.union(base, lines("X = dict(", "    a=1,", "    b=2", ")"), lines("X = dict(", "    a=1,", "    c=3", ")")))
        base = lines("print(", '    "a"', ")")
        self.assertIsNone(self.union(base, lines("print(", '    "a",', '    "b"', ")"), lines("print(", '    "a",', '    "c"', ")")))

    def test_two_functions_at_one_place_keep_both(self):
        base = lines("def old():", "    return 0")
        one, two = lines("", "", "def one():", "    return 1"), lines("", "", "def two():", "    return 2")
        self.assertEqual(self.union(base, base + one, base + two), base + one + two)

    def test_two_functions_of_one_name_are_a_conflict(self):
        base = lines("def old():", "    return 0")
        self.assertIsNone(self.union(base, base + lines("", "", "def x():", "    return 1"),
                                     base + lines("", "", "def x():", "    return 2")))

    def test_a_union_that_does_not_compile_is_a_conflict(self):
        base = lines("def f():", "    pass")
        self.assertIsNone(self.union(base, base + "    x = 1\n", base + "    global x\n"))
        # T-5945: the other landing order compiles, and would turn one side's local x into the module's: refused alike
        self.assertIsNone(self.union(base, base + "    global x\n", base + "    x = 1\n"))

    def test_a_clean_merge_is_not_a_union(self):
        base = lines("A = 1", "", "", "B = 2")
        self.assertIsNone(self.union(base, lines("A = 0", "", "", "B = 2"), lines("A = 1", "", "", "B = 3")))

    def test_a_side_line_the_result_lost_is_named_and_a_comma_or_space_difference_is_not_a_loss(self):
        # T-12088: a union that drops a line either side added is refused; the one comma a table's last entry gets is not a loss
        self.assertEqual(pymerge._lost(b'x = 1\n', [b'y = 2\n']), [b'y = 2\n'])
        self.assertEqual(pymerge._lost(b'T = {\n    "a": 1,\n}\n', [b'    "a": 1\n']), [])
        self.assertEqual(pymerge._lost(b'    "b": 2,  # c\n', [b'    "b": 2  # c\n']), [])
        self.assertEqual(pymerge._lost(b'x = 1\n\n   \n', [b'', b'   \n', b'x = 1\n']), [])  # blank lines held: no loss
        self.assertEqual(pymerge._lost(b'x = 1\n', [b'\n']), [b'\n'])  # a blank side line the result lost is a loss
        # a line that also appears in unchanged lines is still lost when its own copy is gone: the unchanged copy is not a side's
        self.assertEqual(pymerge._lost(b'def a():\n    pass\n\ndef b():\n    pass\n', [b'    pass\n'],
                                       [b'def a():\n', b'    pass\n', b'\n', b'def b():\n', b'    pass\n']),
                         [b'    pass\n'])
        self.assertEqual(pymerge._lost(b'def a():\n    pass\n\ndef b():\n    pass\n', [b'    pass\n'],
                                       [b'def a():\n', b'    pass\n', b'\n', b'def b():\n']), [])  # b's copy is the side's
        # a changed comma or value is a loss
        self.assertEqual(pymerge._lost(b'def a():\n    log("done")\n', [b'    log("done")\n', b'    log("done")\n']),
                         [b'    log("done")\n'])
        self.assertEqual(pymerge._lost(b'x = [12]\n', [b'x = [1, 2]\n']), [b'x = [1, 2]\n'])
        self.assertEqual(pymerge._lost(b'x = 1\n', [b'    x = 1\n']), [b'    x = 1\n'])  # an indent is Python's meaning

    def test_a_dedupe_that_drops_a_line_mine_lacks_is_a_conflict(self):
        # T-12088 fault injection: an import dedupe that removes a trunk-only line must not reach the result. Without the
        # guard, the union would write a file missing it.
        from unittest import mock
        base = lines("def f():", "    pass")
        ours = base + lines("", "", "def lane():", "    return 1")
        theirs = base + lines("", "", "def trunk():", "    return 2")
        with mock.patch.object(pymerge, "_without_repeated_imports", lambda mine, other: []):
            self.assertIsNone(self.union(base, ours, theirs))

    def test_a_clean_union_with_a_repeated_import_merges(self):
        # T-14013: theirs repeats the import ours holds once; the dedupe drops both copies, and ours keeps its one
        base = lines("def f():", "    pass")
        ours = lines("import tempfile", "def f():", "    pass")
        theirs = lines("import tempfile", "import tempfile", "def f():", "    pass")
        self.assertEqual(self.union(base, ours, theirs), lines("import tempfile", "def f():", "    pass"))

    def test_a_comma_inside_a_string_is_text_and_a_comma_before_a_comment_is_not(self):
        # T-14013: "a,#b" and "a#b" are different strings, so a lost one is a loss; a trailing comma before a comment is not
        self.assertEqual(pymerge._lost(b'x = "a#b"\n', [b'x = "a,#b"\n']), [b'x = "a,#b"\n'])
        self.assertEqual(pymerge._lost(b'x = 1  # c\n', [b'x = 1,  # c\n']), [])
        self.assertEqual(pymerge._lost(b'x = "a,"\n', [b'x = "a,"\n']), [])
        self.assertEqual(pymerge._squash(b"x = '''a,\n"), b"x = '''a,")  # a string open past the line keeps its comma

    def test_a_real_conflicts_markers_carry_the_base_part(self):
        # T-14013: the fallback merge-file runs with --diff3, so the markers of a real conflict name the base as well
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        paths = {}
        for name, text in (("o", "x = 1\n"), ("a", "x = 2\n"), ("b", "x = 3\n")):
            paths[name] = os.path.join(d, name)
            with open(paths[name], "w") as f:
                f.write(text)
        self.assertEqual(pymerge.main(["pymerge", paths["o"], paths["a"], paths["b"]]), 1)
        with open(paths["a"]) as f:
            out = f.read()
        self.assertIn("\n||||||| base\n", out)
        self.assertIn("x = 1\n", out)
        # the note a stopped sync prints reads those markers: each side is its own, the base is neither side's text
        from sampo import lanes
        self.assertEqual([h[2:] for h in lanes._sync_hunks(out)], [(["x = 2\n"], ["x = 1\n"], ["x = 3\n"])])
        merged, _, stops = lanes._sync_resolve("plugin/lib/x.py", out, 200)
        self.assertIsNone(merged)
        self.assertIn("(ours: 'x = 2'; theirs: 'x = 3')", stops[0])

    def test_a_bare_first_entry_of_a_tuple_on_either_side_is_a_conflict(self):
        # T-12114: `("a")` is a string, so a side's lone entry with no comma of its own is a doubt, not a tuple's comma
        base = lines("N = (", ")")
        self.assertIsNone(self.union(base, lines("N = (", '    "a"', ")"), lines("N = (", '    "b"', ")")))
        self.assertIsNone(self.union(base, lines("N = (", '    "x",', ")"), lines("N = (", '    "y"', ")")))

    def test_a_parenthesis_that_holds_one_expression_never_becomes_a_tuple_neither_side_wrote(self):
        """T-12114: the base's `("a")` is a string; whatever the two sides add, a merged tuple is one that a side wrote."""
        for first in ('    "a"', "    f(1)", "    a + b"):
            base = lines("N = (", first, ")")
            for mine, other in (('    "x"', '    "y"'), ('    "x",', '    "y"'), ('    "x"', '    "y",'), ('    + "x"', '    + "y"')):
                got = self.union(base, lines("N = (", first, mine, ")"), lines("N = (", first, other, ")"))
                self.assertIsNone(got, (first, mine, other, got))
        # each side turned it into a tuple itself (a comma after the first entry): the union is a tuple both wrote
        one = lines("N = (", '    "a"', ")")
        self.assertIn(self.union(one, lines("N = (", '    "a",', '    "x",', ")"), lines("N = (", '    "a",', '    "y",', ")")),
                      (None, lines("N = (", '    "a",', '    "x",', '    "y",', ")")))

    def test_two_entries_with_their_own_commas_after_a_tuple_opener_still_union(self):
        base = lines("N = (", ")")
        self.assertEqual(self.union(base, lines("N = (", '    "x",', ")"), lines("N = (", '    "y",', ")")),
                         lines("N = (", '    "x",', '    "y",', ")"))

    def test_a_table_hunk_that_loses_a_trunk_entry_is_a_conflict(self):
        # T-12088 fault injection: a table hunk that keeps only the lane's entries (the trunk entry lost) must not reach
        # the result: the final no-loss check refuses it. Without that check, the union would write the table without it.
        from unittest import mock
        base = lines("T = {", '    "a": 1,', '    "b": 2', "}")
        ours = lines("T = {", '    "a": 1,', '    "b": 2,', '    "lane": 3', "}")
        theirs = lines("T = {", '    "a": 1,', '    "b": 2,', '    "trunk": 4', "}")
        with mock.patch.object(pymerge, "_table_hunk",
                               lambda op, boundary, mine, old, other, at_opener=False: ([x for x in mine], False)):
            self.assertIsNone(self.union(base, ours, theirs))

    def test_conflict_markers_already_in_a_file_are_never_merged_over(self):
        base = lines("T = [", '    "a",', "]")
        marked = lines("T = [", '    "a",', "<<<<<<< x", '    "b",', "]")
        self.assertIsNone(self.union(base, marked, lines("T = [", '    "a",', '    "c",', "]")))


class Ledger(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="fm-pymerge-ledger-")
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def test_a_record_reads_back_by_path_and_digest(self):
        self.assertTrue(pymerge.record(self.d, "plugin/lib/a b.py", b"X = 1\n"))
        self.assertEqual(pymerge.recorded(self.d), {("plugin/lib/a b.py", hashlib.sha256(b"X = 1\n").hexdigest())})

    def test_a_path_with_a_newline_is_not_recorded(self):
        self.assertFalse(pymerge.record(self.d, "plugin/lib/a\nb.py", b"X = 1\n"))
        self.assertEqual(pymerge.recorded(self.d), set())

    def test_the_ledger_stays_bounded_and_keeps_the_newest_lines(self):
        for i in range(pymerge.LEDGER_LINES * 3):
            self.assertTrue(pymerge.record(self.d, f"plugin/lib/m{i}.py", b"X = 1\n"))
        got = pymerge.recorded(self.d)
        self.assertLessEqual(len(got), pymerge.LEDGER_LINES * 2)
        self.assertIn((f"plugin/lib/m{pymerge.LEDGER_LINES * 3 - 1}.py", hashlib.sha256(b"X = 1\n").hexdigest()), got)

    def test_a_ledger_that_cannot_be_written_records_nothing_and_says_so(self):
        os.makedirs(os.path.join(self.d, pymerge.LEDGER))  # a folder where the file goes
        self.assertFalse(pymerge.record(self.d, "plugin/lib/a.py", b"X = 1\n"))

    def test_a_missing_or_garbled_ledger_reads_as_empty(self):
        self.assertEqual(pymerge.recorded(self.d), set())
        with open(os.path.join(self.d, pymerge.LEDGER), "wb") as f:
            f.write(b"no digest here\n\xff\xfe\n" + b"0" * 64 + b" plugin/lib/ok.py\n")
        self.assertEqual(pymerge.recorded(self.d), {("plugin/lib/ok.py", "0" * 64)})


class Driver(unittest.TestCase):
    """Real git merges through the driver the repo's .gitattributes names."""
    TABLE = lines("TABLE = {", '    "a": 1,', '    "b": 2', "}", "", "", "def old():", "    return 0")

    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="fm-pymerge-")
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        shutil.copy(os.path.join(ROOT, ".gitattributes"), os.path.join(self.repo, ".gitattributes"))
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "attrs")
        self.assertTrue(pymerge.ensure(self.repo))

    def put(self, rel, body, msg=None):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(body)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", msg or f"write {rel}")

    def read(self, rel):
        with open(os.path.join(self.repo, rel), encoding="utf-8") as f:
            return f.read()

    def merge(self, rel, base, lane, trunk):
        """Merge `lane` into a trunk that moved too: the git result."""
        self.put(rel, base, "base")
        git(self.repo, "checkout", "-qb", "lane")
        self.put(rel, lane, "lane")
        git(self.repo, "checkout", "-q", "main")
        self.put(rel, trunk, "trunk")
        return git(self.repo, "merge", "--no-edit", "lane")

    def test_ensure_writes_the_driver_once_and_mends_a_stale_one(self):
        got = git(self.repo, "config", "--get", "merge.sampo-py.driver").stdout.strip()
        self.assertIn("pymerge.py", got)
        self.assertIn("%O %A %B", got)
        self.assertFalse(pymerge.ensure(self.repo), "already right: nothing written")
        git(self.repo, "config", "merge.sampo-py.driver", "python3 /gone/pymerge.py %O %A %B")
        self.assertTrue(pymerge.ensure(self.repo))
        self.assertEqual(git(self.repo, "config", "--get", "merge.sampo-py.driver").stdout.strip(), got)

    def test_the_attributes_name_the_driver_for_lib_and_test_files_only(self):
        def attr(path):
            return git(self.repo, "check-attr", "merge", "--", path).stdout.strip().rsplit(": ", 1)[1]
        self.assertEqual(attr("plugin/lib/sampo/train.py"), "sampo-py")
        self.assertEqual(attr("plugin/lib/fmx.py"), "sampo-py")
        self.assertEqual(attr("plugin/tests/test_x.py"), "sampo-py")
        for outside in ("plugin/bin/sampo", "plugin/hooks/fmguard.py", "docs/x.py", "setup.py"):
            self.assertEqual(attr(outside), "unspecified", outside)

    def test_two_branches_adding_different_dict_entries_merge_clean_with_both_kept(self):
        for last in ("TABLE = {\n    \"a\": 1,\n    \"b\": 2,\n}", "TABLE = {\n    \"a\": 1,\n    \"b\": 2\n}"):
            tail = self.TABLE.split("}", 1)[1]
            self.setUp()
            lane = last.replace('"b": 2', '"b": 2,\n    "lane": 3') if not last.endswith(",\n}") else \
                last.replace('"b": 2,', '"b": 2,\n    "lane": 3,')
            trunk = lane.replace("lane", "trunk")
            r = self.merge(LIB, last + tail, lane + tail, trunk + tail)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            text = self.read(LIB)
            self.assertIn('"lane": 3', text)
            self.assertIn('"trunk": 3', text)
            compile(text, LIB, "exec")
            self.assertEqual(git(self.repo, "diff", "--name-only", "--diff-filter=U").stdout, "")

    def test_the_commonest_shape_both_branches_appending_after_one_last_entry_without_its_comma(self):
        lane = self.TABLE.replace('"b": 2\n', '"b": 2,\n    "lane": 3\n')
        trunk = self.TABLE.replace('"b": 2\n', '"b": 2,\n    "trunk": 4\n')
        r = self.merge(LIB, self.TABLE, lane, trunk)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read(LIB), self.TABLE.replace('"b": 2\n', '"b": 2,\n    "trunk": 4,\n    "lane": 3\n'))

    def test_trunk_adds_a_function_and_a_table_entry_beside_the_lanes_change_and_keeps_every_trunk_line(self):
        # T-12088: the reported shape. The lane changes the table and the file's end; trunk adds an entry and a function there too
        lane = self.TABLE.replace('"b": 2\n', '"b": 2,\n    "lane": 3\n') + lines("", "", "def lane():", "    return 1")
        trunk = self.TABLE.replace('"b": 2\n', '"b": 2,\n    "trunk": 4\n') + lines("", "", "def trunk():", "    return 2")
        r = self.merge(LIB, self.TABLE, lane, trunk)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = self.read(LIB)
        for trunk_line in ('    "trunk": 4', "def trunk():", "    return 2"):
            self.assertIn(trunk_line, text)
        self.assertIn('"lane": 3', text)
        compile(text, LIB, "exec")

    def test_tuples_and_lists_in_a_tests_file_merge_too(self):
        base = lines("NAMES = (", '    "a"', ")", "ROWS = [", "    1", "]")
        lane = lines("NAMES = (", '    "a",', '    "b"', ")", "ROWS = [", "    1,", "    2", "]")
        trunk = lines("NAMES = (", '    "a",', '    "c"', ")", "ROWS = [", "    1,", "    3", "]")
        r = self.merge("plugin/tests/test_x.py", base, lane, trunk)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read("plugin/tests/test_x.py"),
                         lines("NAMES = (", '    "a",', '    "c",', '    "b"', ")", "ROWS = [", "    1,", "    3,", "    2", "]"))

    def test_two_functions_added_at_the_same_place_merge_clean_with_both_kept(self):
        r = self.merge(LIB, self.TABLE, self.TABLE + lines("", "", "def lane():", "    return 1"),
                       self.TABLE + lines("", "", "def trunk():", "    return 2"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = self.read(LIB)
        self.assertLess(text.index("def trunk"), text.index("def lane"))
        compile(text, LIB, "exec")

    def test_edits_far_apart_merge_as_git_merges_them_and_record_no_union(self):
        base = lines("A = 1", *[f"# {i}" for i in range(10)], "B = 2")
        r = self.merge(LIB, base, base.replace("A = 1", "A = 5"), base.replace("B = 2", "B = 6"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read(LIB), base.replace("A = 1", "A = 5").replace("B = 2", "B = 6"))
        self.assertEqual(pymerge.recorded(os.path.join(self.repo, ".git")), set())

    def test_a_union_the_driver_made_is_in_the_ledger_with_the_digest_of_what_it_wrote(self):
        r = self.merge(LIB, self.TABLE, self.TABLE + lines("", "", "def lane():", "    return 1"),
                       self.TABLE + lines("", "", "def trunk():", "    return 2"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(self.repo, LIB), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        self.assertEqual(pymerge.recorded(os.path.join(self.repo, ".git")), {(LIB, digest)})

    def conflicts(self, r, rel=LIB):
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(rel, git(self.repo, "diff", "--name-only", "--diff-filter=U").stdout)

    def test_the_same_key_the_same_function_and_a_changed_line_still_conflict(self):
        self.conflicts(self.merge(LIB, self.TABLE, self.TABLE.replace('"b": 2\n', '"b": 2,\n    "k": 1\n'),
                                  self.TABLE.replace('"b": 2\n', '"b": 2,\n    "k": 2\n')))
        self.setUp()
        self.conflicts(self.merge(LIB, self.TABLE, self.TABLE + lines("", "", "def x():", "    return 1"),
                                  self.TABLE + lines("", "", "def x():", "    return 2")))
        self.setUp()
        self.conflicts(self.merge(LIB, self.TABLE, self.TABLE.replace("return 0", "return 1"),
                                  self.TABLE.replace("return 0", "return 2")))
        self.assertRegex(self.read(LIB), r"(?m)^<{7}")

    def test_a_conflict_the_driver_leaves_carries_git_style_markers_with_both_sides(self):
        self.conflicts(self.merge(LIB, self.TABLE, self.TABLE.replace("return 0", "return 1"),
                                  self.TABLE.replace("return 0", "return 2")))
        text = self.read(LIB)
        for part in ("return 1", "return 2", "=======", ">>>>>>>"):
            self.assertIn(part, text)

    def test_a_path_outside_lib_and_tests_still_conflicts(self):
        rel = "plugin/hooks/fmx.py"
        self.conflicts(self.merge(rel, self.TABLE, self.TABLE + lines("", "", "def lane():", "    return 1"),
                                  self.TABLE + lines("", "", "def trunk():", "    return 2")), rel)

    def test_a_union_that_does_not_compile_still_conflicts(self):
        base = lines("def f():", "    pass")
        self.conflicts(self.merge(LIB, base, base + "    global x\n", base + "    x = 1\n"))  # trunk's lines come first

    def test_without_the_driver_in_the_config_git_conflicts_as_before(self):
        git(self.repo, "config", "--remove-section", "merge.sampo-py")
        self.conflicts(self.merge(LIB, self.TABLE, self.TABLE + lines("", "", "def lane():", "    return 1"),
                                  self.TABLE + lines("", "", "def trunk():", "    return 2")))


class StillRead(unittest.TestCase):
    """T-14972: an undo keeps the import that later work still reads, and says what it cannot put back."""

    HEAD = lines("\"\"\"doc\"\"\"", "import errno", "import os", "from pkg.gone import helper", "", "", "def f(e):", "    return os, errno.EFBIG", "",
                 "", "def g():", "    return helper()")

    def test_the_import_a_later_line_reads_is_put_back(self):
        after = self.HEAD.replace("import errno\n", "").replace("    return helper()", "    return 1").replace(
            "from pkg.gone import helper\n", "")
        self.assertEqual(pymerge.unbound(after), ["6 errno"], "the fault of 109c7febb")
        removed = set()
        text, broken = pymerge.still_read(self.HEAD, after, {"gone"}, removed=removed)
        self.assertEqual(broken, [])
        self.assertEqual(removed, {"helper"}, "the restored errno remains available to other modules")
        self.assertEqual(text, after.replace("import os\n", "import os\nimport errno\n"))

    def test_an_import_from_a_file_the_undo_changes_and_a_lost_def_stay_broken(self):
        after = self.HEAD.replace("from pkg.gone import helper\n", "")
        self.assertEqual(pymerge.still_read(self.HEAD, after, {"gone"}), (after, ["11 helper"]))
        self.assertEqual(pymerge.still_read(self.HEAD, after, {"other"})[1], [], "a module it leaves alone")
        head = lines("def a():", "    return 1", "", "", "def b():", "    return a()")
        self.assertEqual(pymerge.still_read(head, lines("def b():", "    return a()"))[1], ["2 a"])

    def test_a_whole_file_is_untouched_and_an_old_fault_is_not_the_undos(self):
        old = lines("def b():", "    return gone")
        self.assertEqual(pymerge.still_read(old, old + "\n"), (old + "\n", []))
        self.assertEqual(pymerge.still_read(old, "def b(:\n"), ("def b(:\n", ["does not compile"]))
        self.assertEqual(pymerge.still_read("def b(:\n", "def c(:\n"), ("def c(:\n", []))

    def test_callers_use_their_own_package_and_aliases(self):
        modules = pymerge.lost_modules(["src/pkg/api.py", "src/other/api.py"], {"src/pkg/api.py": {"gone"}})
        self.assertNotIn("api", modules)
        cases = [
            ("from ..api import gone as new", "1 pkg.api.gone"),
            ("from pkg import api as a\nuse = a.gone", "2 pkg.api.gone"),
            ("import pkg.api\npkg.api.gone()", "2 pkg.api.gone"),
            ("import pkg.api as a\nasync def f():\n    return a.gone()", "3 pkg.api.gone"),
            ("def f():\n    from .. import api\n    return api.gone()", "3 pkg.api.gone"),
            ("def f():\n    return service.gone()\nimport pkg.api as service", "2 pkg.api.gone"),
            ("from other.api import gone", None),
            ("from ..api import absent", None),
            ("from pkg import api\ndef f(api):\n    return api.gone()", None),
            ("def f():\n    import pkg.api as a\ndef g(a):\n    return a.gone()", None),
            ("import pkg.api as a\na = object()\na.gone()", None),
            ("import pkg.api as a\ntext = 'a.gone()'\na.gone = 0", None),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(pymerge.lost_reads("src/pkg/sub/client.py", text, modules), [expected] if expected else [])

    def test_a_package_can_still_supply_a_child_module_and_loses_its_other_exports(self):
        modules = pymerge.lost_modules(["pkg/__init__.py", "pkg/child.py"], {"pkg/__init__.py": {"child", "gone"}})
        self.assertEqual(pymerge.lost_reads("pkg/sub/__init__.py", "from .. import child, gone", modules), ["1 pkg.gone"])
        # Sampo's command table names a function by two texts: lazy("sampo.marks", "cmd_marks"). Undone, the verb fails only when typed
        for text, expected in (('s = lazy("pkg", "gone")', ["1 pkg.gone"]), ('s = c.lazy("pkg.child", "x")', []), ('s = lazy(r"gone")', []),
                               ('s = lazy("pkg", name)', []), ('s = other("pkg", "gone")', [])):
            self.assertEqual(pymerge.lost_reads("client.py", text, modules), expected, text)
        self.assertEqual(pymerge.lost_reads("client.py", "import pkg as alias\nf = alias.gone", modules), ["2 pkg.gone"])


class Main(unittest.TestCase):
    """The driver's own call: pymerge.py %O %A %B %P %L; exit 0 merged, 1 conflict (markers in %A), 2 could not run."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="fm-pymerge-main-")
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        git(self.d, "init", "-q")
        self.files = []

    def run3(self, base, ours, theirs, path=LIB, *extra):
        names = []
        for n, text in (("o", base), ("a", ours), ("b", theirs)):
            names.append(os.path.join(self.d, n))
            with open(names[-1], "w") as f:
                f.write(text)
        code = pymerge.main(["pymerge.py", *names, path, *extra])
        with open(names[1]) as f:
            return code, f.read()

    def test_exit_0_with_the_union_written_to_the_ours_file(self):
        base = lines("def old():", "    return 0")
        code, text = self.run3(base, base + lines("", "def a():", "    pass"), base + lines("", "def b():", "    pass"))
        self.assertEqual(code, 0)
        self.assertIn("def a", text)
        self.assertIn("def b", text)

    def test_only_gits_result_file_receives_the_merged_source_bytes(self):
        from pathlib import Path
        base = "fixture = None\n"
        theirs = 'fixture = "/home/fixture/example"\n'
        label = Path(self.d, "source.py")
        label.write_text("unchanged\n")
        self.assertEqual(self.run3(base, base, theirs, str(label)), (0, theirs))
        for filename, expected in (("o", base), ("a", theirs), ("b", theirs), ("source.py", "unchanged\n")):
            self.assertEqual(Path(self.d, filename).read_bytes(), expected.encode(), filename)

    def test_exit_1_with_markers_for_a_changed_line_and_for_a_path_outside(self):
        base = lines("def old():", "    return 0")
        code, text = self.run3(base, base.replace("0", "1"), base.replace("0", "2"))
        self.assertEqual(code, 1)
        self.assertRegex(text, r"(?m)^<{7}")
        add = (base + lines("", "def a():", "    pass"), base + lines("", "def b():", "    pass"))
        code, text = self.run3(base, *add, path="plugin/bin/tool.py")
        self.assertEqual(code, 1)
        self.assertRegex(text, r"(?m)^<{7}")

    def test_a_path_that_climbs_out_of_the_two_folders_is_outside(self):
        base = lines("def old():", "    return 0")
        add = (base + lines("", "def a():", "    pass"), base + lines("", "def b():", "    pass"))
        for path in ("plugin/lib/../bin/tool.py", "/plugin/lib/x.py", "plugin/lib/x.txt", "plugin/lib/a\nb.py"):
            self.assertEqual(self.run3(base, *add, path=path)[0], 1, path)

    def test_exit_2_and_the_ours_file_untouched_when_it_cannot_run(self):
        self.assertEqual(pymerge.main(["pymerge.py", "/gone/o", os.path.join(self.d, "a")]), 2)
        a = os.path.join(self.d, "a")
        with open(a, "w") as f:
            f.write("keep\n")
        self.assertEqual(pymerge.main(["pymerge.py", "/gone/o", a, "/gone/b", LIB]), 2)
        with open(a) as f:
            self.assertEqual(f.read(), "keep\n")


class DriverCommand(unittest.TestCase):
    """The driver line git runs by itself: `python3 -I pymerge.py %O %A %B %P %L`, from a repository that has the driver
    written by ensure(). pymerge stands alone (no sampo import), so a plain interpreter run of it must load with -I."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pymerge-cmd-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"))
        git(self.repo, "init", "-q", "-b", "main")
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("*.py merge=sampo-py\n")
        self.assertTrue(pymerge.ensure(self.repo), "the driver is written into a fresh repository")
        self.path = os.path.join(self.repo, LIB)

    def commit(self, text, msg):
        with open(self.path, "w") as f:
            f.write(text)
        git(self.repo, "add", "-A")
        self.assertEqual(git(self.repo, "commit", "-qm", msg).returncode, 0)

    def test_the_driver_is_the_exact_command_and_it_runs(self):
        got = git(self.repo, "config", "--get", "merge.sampo-py.driver")
        self.assertEqual(got.stdout.strip(), pymerge.command())
        self.assertTrue(pymerge.command().startswith("python3 -I "), "the driver runs with -I, from the file itself")

    BASE = lines("TABLE = {", "    'one': 1,", "}", "", "def first():", "    return 1", "", "def last():", "    return 2")

    def diverge(self, side_text, main_text):
        """A base commit, then one side and main each commit their text; the merge of side into main is left to the test."""
        self.commit(self.BASE, "base")
        git(self.repo, "checkout", "-q", "-b", "side")
        self.commit(side_text, "side")
        git(self.repo, "checkout", "-q", "main")
        self.commit(main_text, "main")

    def merged(self):
        with open(self.path) as f:
            return f.read()

    def test_a_clean_merge_of_two_additions_runs_the_exact_command(self):
        # both sides only add (a table entry; a function at another place): the driver keeps both
        self.diverge(self.BASE.replace("    'one': 1,", "    'one': 1,\n    'two': 2,"), self.BASE + "\ndef third():\n    return 3\n")
        r = git(self.repo, "merge", "-q", "--no-edit", "side")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("'two': 2", self.merged(), "the union keeps the side's entry")
        self.assertIn("def third", self.merged(), "the clean merge keeps main's added function")

    def test_a_union_of_two_table_entries_runs_the_exact_command(self):
        self.diverge(self.BASE.replace("    'one': 1,", "    'one': 1,\n    'three': 3,"), self.BASE.replace("    'one': 1,", "    'one': 1,\n    'four': 4,"))
        r = git(self.repo, "merge", "-q", "--no-edit", "side")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("'three': 3", self.merged())
        self.assertIn("'four': 4", self.merged())


if __name__ == "__main__":
    unittest.main()
