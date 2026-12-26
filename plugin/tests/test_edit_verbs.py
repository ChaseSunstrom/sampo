"""T-6582: the edit verbs for the common hand chores: sampo edit --replace-fn FILE::NAME --from SRC swaps a function (or
class, or Class.method) for the text of SRC, and sampo edit --append FILE --from SRC adds a class or function to the end of
a file (before its `if __name__` guard), so neither the lead nor a builder writes a sed, cat or heredoc edit. Both go through
fm edit's checks: the task's scope, the guard's write rules, all or none, --dry-run."""
import os

from helpers import ForemanTestCase

SRC = '''import unittest


class A(unittest.TestCase):
    def test_one(self):
        self.assertEqual(1, 1)

    def test_two(self):
        self.assertEqual(2, 2)


def helper(x):
    """doc"""
    return x + 1


if __name__ == "__main__":
    unittest.main()
'''


class EditVerbs(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for name, text in (("t.py", SRC), ("other.py", "x = 1\n")):
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(text)
        tid = self.fm_json("task", "new", "Edit", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true", "--step", "a",
                           "--scope", "t.py")["id"]
        self.fm("focus", tid)

    def read(self, name="t.py"):
        with open(os.path.join(self.repo, name)) as f:
            return f.read()

    def snippet(self, text):
        path = os.path.join(self.tmp, "snippet.txt")
        with open(path, "w") as f:
            f.write(text)
        return path

    def test_replace_fn_swaps_a_function_and_keeps_its_neighbours(self):
        src = self.snippet("def helper(x):\n    return x * 2\n")
        out = self.fm("edit", "--replace-fn", "t.py::helper", "--from", src).stdout
        self.assertIn("t.py", out)
        got = self.read()
        self.assertIn("def helper(x):\n    return x * 2\n", got)
        self.assertNotIn("doc", got)
        self.assertIn("def test_two", got)
        self.assertTrue(got.endswith('if __name__ == "__main__":\n    unittest.main()\n'))
        compile(got, "t.py", "exec")

    def test_replace_fn_names_a_method_and_indents_it_to_its_class(self):
        src = self.snippet("def test_one(self):\n    self.assertEqual(3, 3)\n")
        self.fm("edit", "--replace-fn", "t.py::A.test_one", "--from", src)
        got = self.read()
        self.assertIn("    def test_one(self):\n        self.assertEqual(3, 3)\n", got)
        self.assertNotIn("assertEqual(1, 1)", got)
        self.assertIn("    def test_two(self):", got)
        compile(got, "t.py", "exec")

    def test_a_missing_or_ambiguous_name_is_refused_and_writes_nothing(self):
        src = self.snippet("def nope():\n    pass\n")
        p = self.fm("edit", "--replace-fn", "t.py::nope", "--from", src, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("no function", p.stdout + p.stderr)
        self.assertEqual(self.read(), SRC)
        p = self.fm("edit", "--replace-fn", "t.py::helper", check=False)  # no --from
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.read(), SRC)

    def test_append_adds_a_class_before_the_main_guard(self):
        src = self.snippet("class B(unittest.TestCase):\n    def test_b(self):\n        pass\n")
        self.fm("edit", "--append", "t.py", "--from", src)
        got = self.read()
        self.assertLess(got.index("class B("), got.index('if __name__ == "__main__"'))
        self.assertIn("    unittest.main()\n", got)
        self.assertIn("\n\n\nclass B(", got)  # two blank lines, as the file's own classes
        compile(got, "t.py", "exec")

    def test_append_to_a_file_with_no_guard_goes_to_the_end(self):
        path = os.path.join(self.repo, "t.py")
        with open(path, "w") as f:
            f.write("x = 1\n")
        self.fm("edit", "--append", "t.py", "--from", self.snippet("def f():\n    return 2\n"))
        self.assertEqual(self.read(), "x = 1\n\n\ndef f():\n    return 2\n")

    def test_wrong_name_extra_definition_and_invalid_body_leave_the_file_alone(self):
        for body in ("def other(): pass", "def helper():", "def helper(): pass\ndef extra(): pass",
                     "def helper():\n    break", "", "class helper: pass"):
            with self.subTest(body=body):
                run = self.fm("edit", "--replace-fn", "t.py::helper", "--from", self.snippet(body), check=False)
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(self.read(), SRC)
        for body in ("def helper(x): pass", "class A: pass", "class Broken("):
            run = self.fm("edit", "--append", "t.py", "--from", self.snippet(body), check=False)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(self.read(), SRC)

    def test_append_ignores_documentation_and_preserves_windows_newlines(self):
        from sampo import edit
        doc = '"""Example:\r\nif __name__ == "__main__":\r\n    example()\r\n"""\r\n'
        tail = "if (__name__=='__main__'):\r\n    main()\r\n"
        got = edit.append_block(doc + tail, "class Added:\n    pass\n")
        self.assertEqual(got, doc + "\r\n\r\nclass Added:\r\n    pass\r\n\r\n\r\n" + tail)

    def test_tab_indented_decorated_method_preserves_adjacent_definitions(self):
        from sampo import edit
        tail = "\tdef other(self): pass\r\n"
        original = "class C:\r\n\t@staticmethod\r\n\tdef read(): pass\r\n" + tail
        got = edit.replace_fn(original, "C.read", "@staticmethod\ndef read(): return 7\n")
        self.assertEqual(got, "class C:\r\n\t@staticmethod\r\n\tdef read(): return 7\r\n" + tail)

    def test_unicode_separators_in_strings_do_not_shift_python_line_numbers(self):
        from sampo import edit
        pre = 'note = "page\u2028two"\n'
        tail = 'if __name__ == "__main__":\n    main()\n'
        original = pre + "def load(): return 1\n" + tail
        self.assertEqual(edit.replace_fn(original, "load", "def load(): return 2"),
                         pre + "def load(): return 2\n" + tail)
        self.assertEqual(edit.append_block(original, "def view(): pass"),
                         pre + "def load(): return 1\n\n\ndef view(): pass\n\n\n" + tail)

    def test_ambiguous_modes_are_rejected(self):
        src = self.snippet("def helper(): pass")
        for args in (("--replace-fn", "t.py::helper", "--file", src), ("--file", src)):
            result = self.fm("edit", *args, "--from", src, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(self.read(), SRC)

    def test_scope_and_dry_run_hold_for_the_verbs(self):
        src = self.snippet("def helper(x):\n    return 0\n")
        p = self.fm("edit", "--replace-fn", "other.py::x", "--from", src, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.read("other.py"), "x = 1\n")  # outside the task's scope
        out = self.fm("edit", "--replace-fn", "t.py::helper", "--from", src, "--dry-run").stdout
        self.assertIn("dry run", out)
        self.assertEqual(self.read(), SRC)

    def test_a_unified_diff_applies_its_hunks_and_a_stale_one_changes_nothing(self):  # T-10897
        good = ("--- a/t.py\n+++ b/t.py\n@@ -5,4 +5,4 @@\n     def test_one(self):\n-        self.assertEqual(1, 1)\n"
                "+        self.assertEqual(1, 9)\n \n     def test_two(self):\n"
                "@@ -8,2 +8,2 @@\n     def test_two(self):\n-        self.assertEqual(2, 2)\n+        self.assertEqual(2, 8)\n")
        self.fm("edit", "--from-diff", self.snippet(good))
        got = self.read()
        self.assertIn("assertEqual(1, 9)", got)
        self.assertIn("assertEqual(2, 8)", got)
        compile(got, "t.py", "exec")
        stale = good.replace("-        self.assertEqual(2, 2)", "-        self.assertEqual(2, 7)")
        p = self.fm("edit", "--from-diff", self.snippet(stale), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.read(), got, "one stale hunk: nothing written, the good hunk included")

    def test_a_diff_path_outside_the_project_is_refused_and_writes_nothing(self):  # T-10897
        evil = "--- a/../x\n+++ b/../x\n@@ -1 +1 @@\n-a\n+b\n"
        p = self.fm("edit", "--from-diff", self.snippet(evil), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.read(), SRC)

    def test_a_diff_dry_run_writes_nothing(self):  # T-10897
        good = "--- a/t.py\n+++ b/t.py\n@@ -5,2 +5,2 @@\n     def test_one(self):\n-        self.assertEqual(1, 1)\n+        self.assertEqual(1, 9)\n"
        out = self.fm("edit", "--from-diff", self.snippet(good), "--dry-run").stdout
        self.assertIn("dry run", out)
        self.assertEqual(self.read(), SRC)

    def test_a_tree_copies_only_the_files_that_differ_and_never_deletes(self):  # T-10897
        tree = os.path.join(self.tmp, "tree")
        os.makedirs(tree)
        with open(os.path.join(tree, "t.py"), "w") as f:
            f.write(SRC.replace("assertEqual(1, 1)", "assertEqual(1, 5)"))
        self.fm("edit", "--from-tree", tree)
        self.assertIn("assertEqual(1, 5)", self.read())
        self.assertEqual(self.read("other.py"), "x = 1\n", "a file the tree lacks is never deleted")

    def put(self, text, name="t.py"):
        with open(os.path.join(self.repo, name), "w", newline="") as f:
            f.write(text)

    def raw(self, name="t.py"):
        with open(os.path.join(self.repo, name), newline="") as f:
            return f.read()

    def diffed(self, old, new):
        """The unified diff that diff(1) writes from old to new, both as t.py; in a file of its own, byte for byte."""
        import subprocess
        paths = [os.path.join(self.tmp, n) for n in ("old", "new", "it.diff")]
        for path, text in zip(paths, (old, new)):
            with open(path, "w", newline="") as f:
                f.write(text)
        out = subprocess.run(["diff", "-u", "--label", "a/t.py", "--label", "b/t.py", *paths[:2]], capture_output=True).stdout
        with open(paths[2], "wb") as f:
            f.write(out)
        return paths[2]

    def test_a_diff_applies_exactly_whatever_its_lines_and_its_last_newline(self):  # T-10897
        rows = "".join(f"line {i}\n" for i in range(9))
        for name, old, new in (
                ("neither ends in a newline", rows + "end", rows + "END"),
                ("the newline goes", rows + "end\n", rows + "end"),
                ("the newline comes", rows + "end", rows + "end\n"),
                ("an edit above an end with no newline", rows + "end", rows.replace("line 7", "seven") + "end"),
                ("a form feed and U+2028 inside lines", rows + "a\x0cb\u2028c\nend\n", rows + "a\x0cB\u2028c\nend\n"),
                ("a lone carriage return inside a line", rows + "a\rb\nend\n", rows + "a\rB\nend\n"),
                ("CRLF", (rows + "end\n").replace("\n", "\r\n"), (rows + "END\n").replace("\n", "\r\n"))):
            with self.subTest(name):
                self.put(old)
                self.fm("edit", "--from-diff", self.diffed(old, new))
                self.assertEqual(self.raw(), new)

    def test_a_diff_cut_short_or_placed_wrongly_writes_nothing(self):  # T-10897
        rows = "".join(f"line {i}\n" for i in range(9))
        with open(self.diffed(rows + "end\n", rows.replace("line 4", "four") + "end\n")) as f:
            whole = f.read()
        cut = "".join(whole.splitlines(True)[:-2])
        low = whole.replace("@@ -2,7 +2,7 @@", "@@ -2,4 +2,4 @@")
        self.assertNotEqual(low, whole)
        self.assertIn("\n-line 4\n+four\n", cut)
        bare = "--- a/t.py\n+++ b/t.py\n@@ -9,2 +9,2 @@\n line 8\n-end\n\\ No newline at end of file\n+END\n"
        mid = "--- a/t.py\n+++ b/t.py\n@@ -9,1 +9,1 @@\n-ine 8\n+INE 8\n"
        for name, text in (("the last lines are missing", cut), ("more lines than the counts say", low),
                           ("an end with no newline that is not the file's end", bare), ("a line that starts mid-line", mid)):
            with self.subTest(name):
                self.put(rows + "end\n")
                self.assertNotEqual(self.fm("edit", "--from-diff", self.snippet(text), check=False).returncode, 0)
                self.assertEqual(self.raw(), rows + "end\n")

    def test_a_tree_skips_git_and_caches_and_names_a_missing_folder(self):  # T-10897
        tree = os.path.join(self.tmp, "tree")
        for sub in (".git", "__pycache__"):
            os.makedirs(os.path.join(tree, sub))
            with open(os.path.join(tree, sub, "x"), "w") as f:
                f.write("not the project's\n")
        with open(os.path.join(tree, "t.py"), "w") as f:
            f.write(SRC.replace("assertEqual(1, 1)", "assertEqual(1, 5)"))
        self.fm("edit", "--from-tree", tree)
        self.assertIn("assertEqual(1, 5)", self.read())
        p = self.fm("edit", "--from-tree", os.path.join(self.tmp, "gone"), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("isn't a folder", p.stdout + p.stderr)
        os.symlink(self.tmp, os.path.join(tree, "linked"))
        p = self.fm("edit", "--from-tree", tree, check=False)
        self.assertIn("linked is a symlink", p.stdout + p.stderr)
