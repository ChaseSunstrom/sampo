"""T-3502: run.py skips a class already green at the same code, reruns 1 in 10 of those anyway and drops the cache
when one fails; the full gate, -k runs, nested runs and FOREMAN_NO_TEST_CACHE=1 never skip. T-3593: "the same code" is
what the class read when it passed: runcover.py records every file its processes open or run, every folder they list,
and the whole tree when a child escapes it; a change outside those skips the class, a class with no record runs."""
import ast
import contextlib
import hashlib
import inspect
import io
import json
import re
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa: E402
import runcover  # noqa: E402


def _fastbuild_git_env():
    """T-14393 review: the env a sampo git helper runs under, read from fastbuild._git_env itself, so a key it gains is seen here."""
    lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "lib")
    with mock.patch.object(sys, "path", [lib, *sys.path]):
        from sampo import fastbuild
        return fastbuild._git_env()


TRUE = shutil.which("true") or "/bin/true"  # macOS keeps true in /usr/bin only

NESTED = ("SAMPO_SLOT", "FOREMAN_SLOT", "SAMPO_SLOTS", "FOREMAN_SLOTS", "SAMPO_NO_TEST_CACHE", "FOREMAN_NO_TEST_CACHE",
          "SAMPO_CACHE_FULL", "FOREMAN_CACHE_FULL")  # T-3638: a verify's opt-in in the caller's env must not skip a plain run


def outer(**extra):
    """This environment as a run.py started from a shell sees it: not inside a class's CPU slot, cache not switched off."""
    return dict({k: v for k, v in os.environ.items() if k not in NESTED}, **extra)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def scratch(d, files):
    """A git repo in d holding files ({path: text}), all committed."""
    for path, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, path)), exist_ok=True)
        with open(os.path.join(d, path), "w") as f:
            f.write(text)
    git(d, "init", "-q", "-b", "main")
    git(d, "-c", "user.email=t@example.com", "-c", "user.name=t", "add", ".")
    git(d, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "init")
    return d


TEST = "import unittest\nclass C(unittest.TestCase):\n    def test_x(self):\n        pass\n"
UNITS = '''"""A module."""
import os

X = 1


def f(a=1):
    """F's doc."""
    return a + 1


def g():
    return 2


class C:
    Y = 2

    def m(self):
        def inner():
            return 3
        return inner()


def gen():
    return [1]
'''
MON = hasattr(sys, "monitoring")  # T-3603: where runcover.py records the functions a process ran


def module(rel):
    """The key a module a process imported (ran, rather than read) is recorded under."""
    return rel + "::" if MON else rel


class CoveredDocstringNamesGap(unittest.TestCase):
    def test_stat_only_dependency_limit_and_resampling_are_documented(self):
        text = " ".join(run.covered.__doc__.split())
        self.assertIn("body edit", text)
        self.assertIn("size or mtime", text)
        self.assertIn("1-in-10 resample", text)
        self.assertLessEqual(max(map(len, inspect.getsource(run.covered).splitlines())), 120)

    def test_operations_map_and_stat_fixture_cite_the_same_historical_sample(self):
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with open(os.path.join(root, "docs", "map", "ops-1.md"), encoding="utf-8") as f:
            ops = f.read().replace("`", "")
        fixture = Coverage.test_a_stat_of_a_python_file_is_its_module_s_code_not_its_whole_text
        for source in (ops, fixture.__doc__):
            self.assertEqual(re.findall(r"(\d+) classes held localruns\.py whole", " ".join(source.split())), ["185"])


class UnitMemo(unittest.TestCase):
    def test_ordinary_bodies_and_method_only_modules_need_no_second_walk(self):
        src = "class A:\n    def f(self): return 1\n    async def g(self): return 2\n"
        with mock.patch.object(run.ast, "walk", wraps=run.ast.walk) as walk, \
                mock.patch.object(run, "_yields", wraps=run._yields) as yields:
            parts, _ = run.units(src)
        self.assertEqual(set(parts), {"A.f", "A.g"})
        walk.assert_not_called()
        yields.assert_not_called()

    def test_only_a_generator_in_the_functions_own_scope_changes_the_module_key(self):
        def key(statement):
            return run.units("def f():\n    " + statement + "\n")[1]

        plain = key("return 1")
        for body in ("return 'Yield('", "return lambda: (yield 1)", "def nested(): yield 1"):
            self.assertEqual(key(body), plain, body)
        for body in ("yield 1", "yield from []", "def nested(value=(yield 1)): pass"):
            self.assertNotEqual(key(body), plain, body)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.path = os.path.join(self.root, "run.units")

    def read(self, src=b"def f(): return 1\n", gen=3, mode="100644"):
        with open(os.path.join(self.root, "m.py"), "wb") as f:
            f.write(src)
        blob = hashlib.sha1(b"blob %d\0" % len(src) + src).hexdigest()
        with mock.patch.dict(run._UNITS, clear=True):
            memo = run.UnitMemo(self.path, gen)
            value = run.values(self.root, {"m.py": mode + " " + blob}, memo)
            result = value("m.py::"), value("m.py::f")
            memo.save()
            return result

    def test_a_new_blob_rewrites_only_its_small_part_of_the_index(self):
        memo = run.UnitMemo(self.path, 3)
        value = ({f"f{i}": "b" * 40 for i in range(20)}, "a" * 40)
        inputs = [f"source {i}".encode() for i in range(512)]
        for data in inputs:
            memo.remember(data, value)
        memo.save()
        before = {p: os.stat(os.path.join(self.root, p)) for p in os.listdir(self.root)}
        total = sum(st.st_size for st in before.values())
        self.assertGreater(total, 500_000)
        second = run.UnitMemo(self.path, 3)
        self.assertIsNone(second.lookup(b"new"))
        second.remember(b"new", value)
        with mock.patch.object(run, "_write_chunks", wraps=run._write_chunks) as write:
            second.save()
            second.save()
        self.assertEqual(write.call_count, 1)
        cost = sum(map(len, write.call_args.args[1]))
        self.assertLess(cost, total // 8)
        self.assertEqual(sum(os.stat(os.path.join(self.root, p)).st_ino != s.st_ino for p, s in before.items()), 1)
        last = run.UnitMemo(self.path, 3)
        for data in [*inputs, b"new"]:
            self.assertEqual(last.lookup(data), value)

    def test_identical_bytes_reuse_parts_but_mode_and_body_still_count(self):
        before = self.read()
        with mock.patch.object(run, "units", side_effect=AssertionError("parsed twice")):
            self.assertEqual(self.read(), before)
            mode = self.read(mode="100755")
            self.assertNotEqual(mode[0], before[0])
            self.assertEqual(mode[1], before[1])
        self.assertNotEqual(self.read(b"def f(): return 2\n")[1], before[1])

    def test_a_reversal_reuses_control_inputs_without_rewriting_the_store_for_a_temporary_edit(self):
        before = self.read()
        edited = b"def f(): return 42\n"
        with mock.patch.dict(os.environ, FM_RUN_STOP_ON_RED="1"), \
                mock.patch.object(run, "_write_chunks", wraps=run._write_chunks) as write, \
                mock.patch.object(run, "units", wraps=run.units) as parse:
            self.assertEqual(self.read(), before)
            parse.assert_not_called()
            changed = self.read(edited)
            self.assertNotEqual(changed[1], before[1])
            parse.assert_called_once()
            write.assert_not_called()
        with mock.patch.object(run, "units", wraps=run.units) as parse:
            self.assertEqual(self.read(edited), changed)
            self.assertEqual(self.read(edited), changed)
            parse.assert_called_once()

    def test_cache_reset_runner_change_and_missing_source_do_not_hit(self):
        before = self.read()
        with mock.patch.object(run, "units", wraps=run.units) as parsed:
            self.assertEqual(self.read(gen=4), before)
            with mock.patch.object(run, "RUNNER_SUM", "another runner"):
                self.assertEqual(self.read(gen=4), before)
            self.assertEqual(parsed.call_count, 2)
        with mock.patch.object(run, "_blob_bytes", return_value=None):
            self.assertNotEqual(self.read(gen=4), before)

    def test_torn_or_changed_index_is_a_miss_and_a_symlink_is_never_followed(self):
        before = self.read()
        part = self.path + '.' + hashlib.sha256(b'def f(): return 1\n').hexdigest()[0]
        with open(part, "rb") as f:
            data = f.read()
        self.assertIn(before[1].encode(), data)
        for damaged in (data[:-9], data.replace(before[1].encode(), b"0" * 40)):
            with open(part, "wb") as f:
                f.write(damaged)
            with mock.patch.object(run, "units", wraps=run.units) as parsed:
                self.assertEqual(self.read(), before)
                parsed.assert_called_once()
        dest = part + ".original"
        os.rename(part, dest)
        os.symlink(dest, part)
        with mock.patch.object(run, "units", wraps=run.units) as parsed:
            self.assertEqual(self.read(), before)
            parsed.assert_called_once()
        with open(dest, "rb") as f:
            self.assertEqual(f.read(), data)

    def test_os_without_safe_open_support_disables_the_optional_store(self):
        with mock.patch.object(run, "os", types.SimpleNamespace()):
            memo = run.UnitMemo(self.path, 3)
        memo.remember(b"pass", ({}, "a" * 40))
        self.assertIsNone(memo.lookup(b"pass"))
        memo.save()
        self.assertFalse(os.path.exists(self.path))

    def test_invalid_hash_in_a_checksummed_record_is_a_miss(self):
        memo = run.UnitMemo(self.path, 3)
        memo.remember(b"pass", ({"f": "x" * 40}, "a" * 40))
        memo.save()
        self.assertIsNone(run.UnitMemo(self.path, 3).lookup(b"pass"))

    def test_bounded_index_and_failed_save_only_cost_another_parse(self):
        with mock.patch.object(run.UnitMemo, "LIMIT", 12):
            result = self.read()
            self.assertEqual(os.listdir(self.root), ["m.py"])
        self.path = os.path.join(self.path, "missing", "file")
        self.assertEqual(self.read(), result)


class Coverage(unittest.TestCase):
    """T-3593: what a class's recorded lines count as, and which changes touch them."""

    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)
        scratch(self.d, {
            ".gitignore": "state/\n",
            "plugin/tests/run.py": "# the runner\n",
            "plugin/tests/helpers.py": "X = 1\n",
            "plugin/tests/runcover.py": "# the recorder\n",
            "plugin/tests/test_a.py": TEST,
            "plugin/tests/fixtures/data.txt": "x\n",
            "plugin/lib/mod.py": "X = 1\n",
            "plugin/lib/units.py": UNITS,
            "docs/guide.md": "words\n",
            ".sampo/tasks/T-1.md": "state\n",
        })
        os.makedirs(os.path.join(self.d, "state"))
        open(os.path.join(self.d, "state", "x.json"), "w").close()
        self.here = os.path.join(self.d, "plugin", "tests")

    def tree(self):
        with mock.patch.object(run, "HERE", self.here):
            got = run.tree()
        self.assertEqual(got[0], self.d)
        return got

    def edit(self, path, text="changed\n"):
        os.makedirs(os.path.dirname(os.path.join(self.d, path)), exist_ok=True)
        with open(os.path.join(self.d, path), "a") as f:
            f.write(text)

    def test_a_file_whose_name_is_not_utf8_is_hashed_and_saved(self):  # T-3651: the 05:20 ship crashed in digest()
        bad = os.fsdecode(b"bad\xff.txt")  # Python holds the stray byte as the surrogate '\udcff'
        try:
            with open(os.path.join(self.d, bad), "w") as f:
                f.write("x\n")
        except OSError as e:  # APFS (macOS) refuses a name that isn't UTF-8 (EILSEQ): such a file can't exist there
            self.skipTest(f"this file system refuses the name: {e.strerror}")
        blobs = self.tree()[1]
        self.assertIn(bad, blobs)
        paths = sorted([bad, "./", "*", "?" + bad])
        d = run.digest(paths, run.values(self.d, blobs))
        self.assertEqual(d, run.digest(paths, run.values(self.d, blobs)))
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "c.json")
            run.save_cache(p, {"m.C": [d, 1, paths]}, 0)
            self.assertEqual(run.load_cache(p), (0, {"m.C": [[d, 1, paths]]}))

    def changes(self, paths, edit):
        """Whether edit() changes the digest of what a class that read paths depends on."""
        before = run.digest(sorted(paths), run.values(*self.tree()[:2]))
        edit()
        return before != run.digest(sorted(paths), run.values(*self.tree()[:2]))

    def moved(self, old, new, rel="plugin/lib/units.py", units=("", "f", "g", "C.m", "gen")):
        """The unit keys of rel ('' its module's own code) whose value an edit of old to new there moves."""
        keys = [f"{rel}::{u}" for u in units]
        before = run.values(*self.tree()[:2])
        before = {k: before(k) for k in keys}
        p = os.path.join(self.d, rel)
        with open(p) as f:
            text = f.read()
        self.assertIn(old, text)
        with open(p, "w") as f:
            f.write(text.replace(old, new, 1))
        after = run.values(*self.tree()[:2])
        return sorted(k[len(rel) + 2:] for k in keys if after(k) != before[k])

    def test_a_function_s_key_moves_with_its_own_body_alone(self):  # T-3603
        more = lambda *names: ("", "f", "g", "C.m", "gen") + names  # noqa: E731  # a unit that doesn't exist yet or any more
        for old, new, want, units in (
                ("return a + 1", "return a + 2", ["f"], more()),
                ("return 3", "return 4", ["C.m"], more()),  # a nested function is its outer one's
                ("    return 2\n", "    return 2  # two\n", [], more()),  # a comment
                ("X = 1\n", "\n\nX = 1\n", [], more()),  # every line below moved
                ("def f(a=1)", "def f(a=2)", ["f"], more()),  # T-5499: a constant default is the function's own
                ('"""F\'s doc."""', '"""F\'s new doc."""', ["f"], more()),  # no code here reads __doc__
                ("X = 1", "X = 2", [""], more()), ("Y = 2", "Y = 3", [""], more()),
                ("def g():", "@staticmethod\ndef g():", ["", "g"], more()),  # a decorator: g leaves its own part
                ("def g():", "def g(b=int()):", ["", "g"], more()),  # a default that calls something runs at import
                ("def m(self):", "@staticmethod\n    def m(self):", [""], more()),
                ("def g():", "def g(b=1, *, c=-2, d=None):", ["g"], more()),  # a new signature: g's own
                ("def g():", "def g() -> 'int':", ["g"], more()),  # a string or None annotation is a constant
                ("def g():", "def g(a: None = None) -> None:", ["g"], more()),
                ("def g():", "def g() -> int:", ["", "g"], more()),  # a name runs at import (before Python 3.14)
                ("def g():", "def g(a: list[int] = None):", ["", "g"], more()),
                ("def gen():", "def h():\n    pass\n\n\ndef gen():", ["h"], more("h")),  # T-5499: a new function
                ("def gen():", "async def h():\n    pass\n\n\ndef gen():", ["h"], more("h")),
                ("def g():\n    return 2\n\n\n", "", ["g"], more()),  # a removed one
                ("def g():", "def g2():", ["g", "g2"], more("g2")),  # gone: the class that ran it reruns
                ("return [1]", "yield 1", ["", "gen"], more()),  # a call no longer runs its body
                ("def gen():", "def h():\n    yield 1\n\n\ndef gen():", ["", "h"], more("h")),  # a new generator
                ("    def m(self):", "    def n(self):\n        pass\n\n    def m(self):", [""], more()),  # a method
                ("def m(self):", "def m(self, b=1):", [""], more())):
            with self.subTest(new):
                git(self.d, "checkout", "-q", "--", ".")
                self.assertEqual(self.moved(old, new, units=units), want)
        annotate = ("", "__annotate__", "C.__annotate__", "f")  # no def of that name: the annotations' own code
        git(self.d, "checkout", "-q", "--", ".")
        self.assertEqual(self.moved("X = 1", "X: int = 1", units=annotate), ["", "C.__annotate__", "__annotate__"])
        self.assertEqual(self.moved("return a + 1", "return a + 2", units=annotate), ["f"])

    def test_a_def_the_module_may_see_by_name_stays_in_its_body(self):  # T-5499
        """A re-signed g moves the module's '' (and not g) when something else in the module can tell which g it is."""
        for what, extra in (("an import it shadows", "\nfrom os import path as g\n"),
                            ("a name bound twice", "\ng = 3\n"),
                            ("a def of it twice", "\ndef g():\n    return 4\n"),
                            ("a global statement", "\ndef set_g():\n    global g\n    g = 1\n"),
                            ("a nonlocal statement", "\ndef o():\n    g = 1\n\n    def i():\n        nonlocal g\n        g = 2\n"),
                            ("a walrus", "\nif (g := 1):\n    pass\n"),
                            ("an except target", "\ntry:\n    pass\nexcept Exception as g:\n    pass\n"),
                            ("a match capture", "\nmatch 1:\n    case g:\n        pass\n"),
                            ("a match star capture", "\nmatch [1]:\n    case [*g]:\n        pass\n"),
                            ("a for target", "\nfor g in []:\n    pass\n"),
                            ("an import of it", "\nimport g\n"),
                            ("globals()", "\nNAMES = sorted(globals())\n"),
                            ("locals()", "\nNAMES = locals()\n"),
                            ("dir()", "\nNAMES = dir()\n"), ("vars()", "\nNAMES = vars()\n"),
                            ("a use in a lambda's default", "\nF = lambda a=g: a\n"),
                            ("a use as a base", "\nclass D(g):\n    pass\n"),
                            ("a use in a decorator", "\n@g\ndef h():\n    pass\n"),
                            ("a use in the guard's else", "\nif __name__ == '__main__':\n    pass\nelse:\n    g()\n"),
                            ("a use under a guard that isn't one", "\nif __name__ != '__main__':\n    g()\n"),
                            ("a use under another guard", "\nif __name__ == 'other':\n    g()\n"),
                            ("a star import", "\nfrom os.path import *\n"),
                            ("a use at import", "\nHANDLERS = [g]\n"),
                            ("a use in a default", "\ndef h(a=g):\n    pass\n"),
                            ("a use in a class body", "\nclass D:\n    k = g\n")):
            with self.subTest(what):
                git(self.d, "checkout", "-q", "--", ".")
                self.edit("plugin/lib/units.py", extra)
                self.assertEqual(self.moved("def g():", "def g(b=1):"), [""])
        git(self.d, "checkout", "-q", "--", ".")
        self.edit("plugin/lib/units.py", "\ndef open():\n    return 5\n")  # a builtin's name
        self.assertEqual(self.moved("def open():", "def open(b=1):", units=("", "open")), [""])
        name = "def g():\n    return 2\n"
        for what, extra in (("a use in a function", "\ndef h():\n    return g()\n"),
                            ("a use under the main guard", "\nif __name__ == '__main__':\n    g()\n"),
                            ("dir(x)", "\nNAMES = dir(os)\n"), ("vars(x)", "\nNAMES = vars(os)\n"),
                            ("a local named like a method", "\ndef o():\n    g = 1\n    return g\n"),
                            ("a method of that name", "\nclass D:\n    def g(self):\n        return 1\n")):
            with self.subTest(what):
                git(self.d, "checkout", "-q", "--", ".")
                self.edit("plugin/lib/units.py", extra)
                self.assertEqual(self.moved(name, name.replace("g()", "g(b=1)")), ["g"])
        for hook in ("__getattr__", "setUpModule", "tearDownModule", "load_tests"):  # looked up by name: the module's
            with self.subTest(hook):
                git(self.d, "checkout", "-q", "--", ".")
                self.edit("plugin/lib/units.py", f"\ndef {hook}(name):\n    return 1\n")
                self.assertEqual(self.moved(f"def {hook}(name)", f"def {hook}(name, b=1)", units=("", hook)), [""])
        with self.subTest("from __future__ import annotations"):  # no annotation runs at import
            git(self.d, "checkout", "-q", "--", ".")
            with open(os.path.join(self.d, "plugin/lib/units.py"), "w") as f:
                f.write("from __future__ import annotations\n" + UNITS)
            self.assertEqual(self.moved("def g():", "def g() -> int:"), ["g"])

    def test_adding_a_test_module_hook_reruns_the_classes_that_ran_the_module(self):  # T-5499: unittest finds it by name
        for hook in ("setUpModule", "tearDownModule", "load_tests"):
            with self.subTest(hook):
                git(self.d, "checkout", "-q", "--", ".")
                self.assertEqual(self.moved("def gen():", f"def {hook}(*a):\n    pass\n\n\ndef gen():"), [""])

    def test_a_file_that_doesn_t_parse_or_is_gone_moves_every_key(self):
        every = ["", "C.m", "f", "g", "gen"]
        self.assertEqual(self.moved("return 2", "return ("), every)
        self.assertEqual(sorted(self.moved("return (", "return 2")), every, "and back")
        before = run.values(*self.tree()[:2])("plugin/lib/units.py::f")
        os.remove(os.path.join(self.d, "plugin", "lib", "units.py"))
        self.assertNotEqual(run.values(*self.tree()[:2])("plugin/lib/units.py::f"), before)

    def test_a_function_it_ran_is_keyed_by_its_unit_and_its_module_a_file_it_read_whole(self):  # T-3603
        d, u = self.d, f"{self.d}/plugin/lib/units.py"
        text = "\n".join([f"m {u}", f"c {u} f", f"c {u} C.m", f"c {u} <lambda>", f"c {u} C.<genexpr>",
                          f"c {u} __annotate__", f"c {u} C.__annotate__",  # a module or class body's own code
                          f"m {d}/plugin/lib/mod.py", f"c {d}/plugin/lib/mod.py f", f"f {d}/plugin/lib/mod.py",
                          f"c {d}/plugin/lib/gone.py f", f"m {d}/.sampo/x.py", f"c {d}/.sampo/x.py f"])
        with mock.patch.object(run, "HERE", self.here):
            got = run.covered(text, d, self.tree()[1])
        self.assertEqual(got, {"plugin/lib/units.py::", "plugin/lib/units.py::f", "plugin/lib/units.py::C.m",
                               "plugin/lib/units.py::__annotate__", "plugin/lib/units.py::C.__annotate__",  # values()'s
                               "plugin/lib/mod.py", "plugin/lib/gone.py::", "plugin/lib/gone.py::f"})

    def test_a_checkout_inside_the_runner_tree_uses_its_own_paths(self):
        # Scratch clones below the runner root can match both roots.
        src = "plugin/lib/units.py"
        with mock.patch.object(run, "HERE", os.path.join(os.path.dirname(self.d), "plugin", "tests")):
            keys = run.covered(f"c {self.d}/{src} f", self.d, {src})
        self.assertEqual(keys, {src + "::", src + "::f"})

    def test_recorded_lines_name_files_modules_folders_and_the_whole_tree(self):
        d, tag = self.d, sys.implementation.cache_tag
        text = "\n".join([f"f {d}/plugin/lib/mod.py", f"f {d}/plugin/lib/__pycache__/mod.{tag}.pyc",
                          f"f {d}/plugin/tests/fixtures/data.txt", f"d {d}/plugin/tests/fixtures", f"d {d}", "*",
                          "f /usr/lib/python3/os.py",  # outside the repo
                          f"f {d}/.git/HEAD", f"f {d}/state/x.json",  # on disk, but git doesn't see them
                          f"f {d}/.sampo/tasks/T-1.md", f"d {d}/.sampo/tasks",  # Sampo's task state: no test reads it
                          f"f {d}/plugin/lib/gone.py"])  # missing: creating it reruns
        with mock.patch.object(run, "HERE", self.here):
            got = run.covered(text, d, self.tree()[1])
        self.assertEqual(got, {"plugin/lib/mod.py", "plugin/tests/fixtures/data.txt", "plugin/tests/fixtures/", "./",
                               "*", "plugin/lib/gone.py"})

    def test_a_change_touches_only_the_classes_that_read_it(self):
        reads = ["plugin/lib/mod.py", "plugin/tests/test_a.py"]
        self.assertFalse(self.changes(reads, lambda: self.edit("docs/guide.md")))
        self.assertFalse(self.changes(reads, lambda: self.edit("plugin/lib/new.py")), "a new file nobody read")
        self.assertTrue(self.changes(reads, lambda: self.edit("plugin/lib/mod.py")))
        self.assertTrue(self.changes(reads, lambda: self.edit("plugin/tests/test_a.py", "# note\n")))
        self.assertTrue(self.changes(reads, lambda: os.remove(os.path.join(self.d, "plugin", "lib", "mod.py"))))

    def test_a_listed_folder_changes_with_its_names_and_a_missing_file_once_it_exists(self):
        self.assertFalse(self.changes(["plugin/tests/fixtures/"], lambda: self.edit("plugin/tests/fixtures/data.txt")))
        self.assertTrue(self.changes(["plugin/tests/fixtures/"], lambda: self.edit("plugin/tests/fixtures/new.txt")))
        self.assertTrue(self.changes(["./"], lambda: self.edit("top.md")))
        self.assertTrue(self.changes(["plugin/lib/gone.py"], lambda: self.edit("plugin/lib/gone.py")))

    def test_the_whole_tree_changes_with_any_file_but_sampo_s_task_state(self):
        self.assertTrue(self.changes(["*"], lambda: self.edit("docs/guide.md")))
        self.assertFalse(self.changes(["*", "./"], lambda: self.edit(".sampo/tasks/T-1.md")))

    def test_a_file_s_mode_counts_committed_or_not(self):  # review: test_docs checks os.access(hook, X_OK)
        hook = os.path.join(self.d, "plugin", "tests", "run.py")
        self.assertTrue(self.changes(["plugin/tests/run.py"], lambda: os.chmod(hook, 0o755)))
        git(self.d, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qam", "x")
        self.assertTrue(self.changes(["plugin/tests/run.py"], lambda: os.chmod(hook, 0o644)))
        self.edit("plugin/lib/new.py")
        new = os.path.join(self.d, "plugin", "lib", "new.py")
        self.assertTrue(self.changes(["plugin/lib/new.py"], lambda: os.chmod(new, 0o755)), "an untracked file's mode too")

    def test_git_s_head_and_tags_count_only_for_a_class_that_ran_git_on_the_repo(self):  # review
        commit = ["-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "x"]
        self.assertTrue(self.changes([run.GIT_STATE], lambda: git(self.d, *commit)))
        self.assertTrue(self.changes([run.GIT_STATE], lambda: git(self.d, "tag", "v1")))
        self.assertTrue(self.changes([run.GIT_STATE], lambda: git(self.d, "checkout", "-q", "-b", "side")))
        self.assertFalse(self.changes([run.GIT_STATE], lambda: git(self.d, "branch", "lane")),
                         "another lane's branch moving: every lane commit would rerun it")
        self.assertFalse(self.changes(["*", "plugin/lib/mod.py", "./", "plugin/"], lambda: git(self.d, *commit)),
                         "a whole-tree record keys on the files alone")
        with mock.patch.object(run, "HERE", self.here):
            got = run.covered("g\n*\n", self.d, self.tree()[1])
        self.assertEqual(got, {run.GIT_STATE, "*"})

    def test_what_a_stat_saw_counts(self):  # review: os.path.exists(skills/x/references/y.md) fires no audit event
        d, tag = self.d, sys.implementation.cache_tag  # noqa: F841
        text = "\n".join([f"s {d}/plugin/lib/mod.py", f"s {d}/plugin/tests/fixtures", f"s {d}/plugin/lib/gone.py",
                          f"s {d}/state/x.json"])
        with mock.patch.object(run, "HERE", self.here):
            got = run.covered(text, d, self.tree()[1])
        self.assertEqual(got, {"plugin/lib/mod.py::", "?plugin/tests/fixtures", "?plugin/lib/gone.py", "?state/x.json"})
        self.assertTrue(self.changes(["?plugin/lib/gone.py"], lambda: self.edit("plugin/lib/gone.py")), "appears")
        self.assertTrue(self.changes(["?docs/guide.md"], lambda: os.remove(os.path.join(d, "docs", "guide.md"))), "goes")
        self.assertFalse(self.changes(["?plugin/tests/fixtures"], lambda: self.edit("plugin/tests/fixtures/data.txt")),
                         "a folder that still exists")
        self.assertTrue(self.changes(["?plugin/tests/fixtures"],
                                     lambda: shutil.rmtree(os.path.join(d, "plugin", "tests", "fixtures"))))

    def test_a_stat_of_a_python_file_is_its_module_s_code_not_its_whole_text(self):  # T-5586
        """In T-6139's historical affected selection, 185 classes held localruns.py whole.
        A stat tracks existence, mode and module-level code. Opening the file still tracks its whole text."""
        d, u, m = self.d, "plugin/lib/units.py", "plugin/lib/mod.py"
        with mock.patch.object(run, "HERE", self.here):
            got = run.covered(f"s {d}/{u}\ns {d}/{m}\nf {d}/{m}\ns {d}/plugin/tests/fixtures/data.txt\ns {d}/plugin/lib/gone.py",
                              d, self.tree()[1])
        self.assertEqual(got, {u + "::", m, "plugin/tests/fixtures/data.txt", "?plugin/lib/gone.py"})
        keys = [u + "::"]
        self.assertFalse(self.changes(keys, lambda: self.moved("return 2", "return 22")), "a function body")
        self.assertFalse(self.changes(keys, lambda: self.moved("return 22", "return 2  # two")), "and a comment")
        self.assertTrue(self.changes(keys, lambda: self.moved("X = 1", "X = 2")), "module-level code")
        self.assertTrue(self.changes(keys, lambda: os.chmod(os.path.join(d, u), 0o755)), "its mode")
        self.assertTrue(self.changes(keys, lambda: os.remove(os.path.join(d, u))), "gone")

    def test_run_py_module_part_and_runcover_are_every_class_s(self):  # T-5093: helpers.py counts where a class ran it
        with mock.patch.object(run, "HERE", self.here):
            self.assertEqual(run.shared(*self.tree()[:2]), {"plugin/tests/run.py::", "plugin/tests/runcover.py"})

    def test_core_py_module_part_is_every_class_s(self):  # T-6430: child_env's TEST_OVERRIDES is read from core.py's text
        repo, blobs, _ = self.tree()
        blobs["plugin/lib/sampo/core.py"] = "blob"
        with mock.patch.object(run, "HERE", self.here):
            got = run.shared(repo, blobs)
        self.assertIn("plugin/lib/sampo/core.py::", got, "an edit to TEST_OVERRIDES reruns every class")
        self.assertNotIn("plugin/lib/sampo/core.py", got, "core.py whole is not every class's")

    def test_cachecost_py_is_no_class_s_dependency(self):  # T-5484: the report reads the cache, it runs no class
        repo, blobs, _ = self.tree()
        blobs["plugin/tests/cachecost.py"] = "blob"
        with mock.patch.object(run, "HERE", self.here):
            self.assertNotIn("plugin/tests/cachecost.py", run.shared(repo, blobs))

    def test_blobs_are_git_hashes_of_the_files_on_disk_untracked_ones_too(self):
        self.edit("plugin/lib/mod.py")
        self.edit("plugin/lib/new.py", "Y = 2\n")
        _, blobs, _ = self.tree()
        for path in ("plugin/lib/mod.py", "plugin/lib/new.py", "docs/guide.md"):
            self.assertEqual(blobs[path], "100644 " + git(self.d, "hash-object", path).strip(), path)
        os.remove(os.path.join(self.d, "docs", "guide.md"))
        self.assertNotIn("docs/guide.md", self.tree()[1], "a deleted file isn't hashed")

    def test_every_worktree_of_a_repo_shares_one_cache(self):
        wt = os.path.join(os.path.realpath(tempfile.mkdtemp()), "lane")
        self.addCleanup(shutil.rmtree, os.path.dirname(wt), True)
        git(self.d, "worktree", "add", "-q", "--detach", wt)
        with mock.patch.object(run, "HERE", os.path.join(wt, "plugin", "tests")):
            lane = run.tree()
        self.assertEqual(lane[0], wt)
        self.assertEqual(lane[2], self.tree()[2])

    def commit(self, *args):
        git(self.d, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "-m", "x", *args)

    def test_the_branch_name_key_moves_with_the_name_alone(self):  # T-3691: git rev-parse --abbrev-ref HEAD
        key = "\0ref:HEAD"
        self.assertFalse(self.changes([key], lambda: self.commit("--allow-empty")), "a commit on the same branch")
        self.assertFalse(self.changes([key], lambda: self.edit("plugin/lib/mod.py")))
        self.assertFalse(self.changes([key], lambda: git(self.d, "branch", "lane")), "another lane's branch")
        self.assertTrue(self.changes([key], lambda: git(self.d, "checkout", "-q", "-b", "side")))
        self.assertTrue(self.changes([key], lambda: git(self.d, "tag", "side")), "now ambiguous: --abbrev-ref says heads/side")
        self.assertTrue(self.changes([key], lambda: git(self.d, "update-ref", "refs/remotes/side/HEAD", "HEAD")),
                        "a remote ref the short name could mean too")
        self.assertTrue(self.changes([key], lambda: git(self.d, "checkout", "-q", "--detach")))
        self.assertFalse(self.changes([key], lambda: self.commit("--allow-empty")), "detached: still HEAD")

    def test_a_remote_s_default_branch_key_moves_with_its_target(self):  # T-3691: symbolic-ref --short origin/HEAD
        key, sha = "\0ref:refs/remotes/origin/HEAD", git(self.d, "rev-parse", "HEAD").strip()
        git(self.d, "update-ref", "refs/remotes/origin/main", sha)
        git(self.d, "update-ref", "refs/remotes/origin/dev", sha)
        self.assertTrue(self.changes([key], lambda: git(self.d, "symbolic-ref", "refs/remotes/origin/HEAD",
                                                        "refs/remotes/origin/main")), "appears")
        self.commit("--allow-empty")
        self.assertFalse(self.changes([key], lambda: git(self.d, "update-ref", "refs/remotes/origin/main", "HEAD")),
                         "its branch moving")
        self.assertTrue(self.changes([key], lambda: git(self.d, "symbolic-ref", "refs/remotes/origin/HEAD",
                                                        "refs/remotes/origin/dev")))
        self.assertTrue(self.changes([key], lambda: git(self.d, "symbolic-ref", "-d", "refs/remotes/origin/HEAD")), "goes")

    def test_head_s_commit_and_what_a_path_is_in_it(self):  # T-3691: git rev-parse HEAD, git show HEAD:path
        self.assertTrue(self.changes(["\0HEAD"], lambda: self.commit("--allow-empty")))
        self.assertFalse(self.changes(["\0HEAD"], lambda: git(self.d, "tag", "v1")))
        key = "\0HEAD:plugin/lib/mod.py"
        self.assertFalse(self.changes([key], lambda: self.edit("plugin/lib/mod.py")), "not committed: HEAD's is the same")
        self.edit("docs/guide.md")
        self.assertFalse(self.changes([key], lambda: self.commit("docs/guide.md")), "another file's commit")
        self.assertTrue(self.changes([key], lambda: self.commit("plugin/lib/mod.py")))
        self.edit("plugin/lib/units.py")
        self.assertTrue(self.changes(["\0HEAD:plugin/lib"], lambda: self.commit("plugin/lib/units.py")), "a folder's tree")
        self.edit("plugin/lib/new.py")
        git(self.d, "add", "plugin/lib/new.py")
        self.assertTrue(self.changes(["\0HEAD:plugin/lib/new.py"], self.commit), "appears")
        self.assertTrue(self.changes([key], lambda: (git(self.d, "rm", "-q", "plugin/lib/mod.py"), self.commit())), "goes")
        bad = dict(self.tree()[1], **{"\0HEAD": "0" * 40})
        self.assertNotEqual(run.values(self.d, bad)(key), run.values(self.d, bad)(key), "a commit git can't list: unknown")

    def test_git_s_keys_are_not_files(self):  # T-3691
        def move():
            git(self.d, "checkout", "-q", "-b", "other")
            self.commit("--allow-empty")
            git(self.d, "update-ref", "refs/remotes/origin/main", "HEAD")
            git(self.d, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.assertFalse(self.changes(["*", "./", "plugin/", "?docs/x"], move))

    def test_the_git_state_key_is_head_and_the_tags_as_before(self):  # T-3691: a record saved before still matches
        git(self.d, "tag", "v1")
        git(self.d, "update-ref", "refs/remotes/origin/main", "HEAD")
        head = git(self.d, "rev-parse", "HEAD", "--symbolic-full-name", "HEAD")
        tags = git(self.d, "for-each-ref", "--format=%(objectname) %(refname)", "refs/tags")
        self.assertEqual(self.tree()[1][run.GIT_STATE], hashlib.sha1((head + tags).encode()).hexdigest())

    def test_git_s_bounded_reads_in_this_repo_are_their_own_keys(self):  # T-3691
        d = self.d
        text = "\n".join([f"r {d}\0HEAD", f"r {d}\0refs/remotes/origin/HEAD", f"h {d}\0plugin/lib/mod.py", f"h {d}\0"])
        with mock.patch.object(run, "HERE", self.here):
            blobs = self.tree()[1]
            self.assertEqual(run.covered(text, d, blobs),
                             {"\0ref:HEAD", "\0ref:refs/remotes/origin/HEAD", "\0HEAD:plugin/lib/mod.py", "\0HEAD"})
            for ln in ("r /sampo-t5484-elsewhere/docs\0HEAD", "h /elsewhere\0x", "r /sampo-t5484-elsewhere-x\0HEAD"):
                self.assertEqual(run.covered(ln, d, blobs), {"*", run.GIT_STATE}, "another repo's: " + ln)

    def test_outside_git_there_is_no_tree(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(run, "HERE", d):
            self.assertIsNone(run.tree())
            self.assertEqual(run.TREE_WHY.get("v"), None)

    def test_a_newline_in_a_dirty_name_is_the_reason_there_is_no_tree(self):  # T-14174: --reruns said "not in a git repository"
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            with open(os.path.join(d, "a\nb.py"), "w") as f:
                f.write("x = 1\n")
            with mock.patch.object(run, "HERE", d):
                self.assertIsNone(run.tree())
            self.assertEqual(run.TREE_WHY.get("v"), "a dirty file's name has a newline")


MOD_C = ("def f():\n    def inner():\n        return 1\n    return inner()\n\n\ndef g():\n    return 2\n\n\n"
         "class K:\n    def m(self):\n        return (lambda: 3)()\n")
HELPERS = """import os, sys


def devtools(browser, url):  # helpers.devtools' part the recorder sees: a browser started, then told its page
    pid = os.posix_spawn(browser, [browser, '--headless', '--remote-debugging-pipe', 'about:blank'], dict(os.environ))
    os.waitpid(pid, 0)
    sys.audit('sampo.page', url)
"""


class Declared(unittest.TestCase):
    """T-5484: a class's RUN_READS replace its '*' only when every '*' its run wrote is a named browser's line, and a
    declared file must be tracked; a declared file still reruns the class when it changes."""

    @classmethod
    def setUpClass(cls):
        cls.d = os.path.realpath(tempfile.mkdtemp())
        scratch(cls.d, {"lib/mod_a.py": "A = 1\n", "data.txt": "x\n", "card/check.py": "C = 1\n", "www/page.html": "<p>x</p>\n"})
        cls.blobs = dict.fromkeys(git(cls.d, "ls-files").split(), "blob")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, True)

    def paths(self, texts, reads, base=()):
        return run.run_paths(set(base), texts, self.d, self.blobs, reads)

    def test_a_named_browser_star_narrows_to_the_declared_reads(self):
        got = self.paths([f"f {self.d}/lib/mod_a.py\n* browser chromium --remote-debugging-port=9 x\n* page file:///t/w.html"],
                         ["lib/mod_a.py", "data.txt", "card/"])
        self.assertNotIn("*", got)
        self.assertLessEqual({"lib/mod_a.py", "data.txt", "card/", "card/check.py"}, set(got))

    def test_a_star_from_anything_else_stays_the_whole_tree(self):
        outside = os.path.join(os.sep, "sampo-t5484-not-a-temp-repo")  # outside the repo and the temp folder
        for extra in ("* runs-python python3 -c pass", "* system ls -l", "* git git status", f"r {outside}\0HEAD"):
            with self.subTest(extra):
                self.assertIn("*", self.paths([f"* browser chromium x\n{extra}"], ["lib/mod_a.py"]))

    def test_no_named_browser_line_or_no_declaration_keeps_the_whole_tree(self):
        self.assertIn("*", self.paths([f"f {self.d}/lib/mod_a.py\n* runs-python python3 -c pass"], ["lib/mod_a.py"]))
        self.assertIn("*", self.paths(["* browser chromium x"], None), "no RUN_READS declared")

    def test_an_untracked_declared_read_keeps_the_whole_tree(self):
        for reads in (["nope.txt"], ["lib/mod_a.py", "lib/gone.py"], ["ghost/"]):
            with self.subTest(reads):
                self.assertIn("*", self.paths(["* browser chromium x"], reads))

    def test_a_page_of_the_repo_narrows_only_where_a_declared_entry_holds_it(self):  # T-5484
        page = f"* page file://{self.d}/www/page.html"
        self.assertIn("*", self.paths([f"* browser chromium x\n{page}"], ["lib/mod_a.py", "data.txt", "card/"]),
                      "a declaration that omits the page it loaded")
        self.assertNotIn("*", self.paths([f"* browser chromium x\n{page}"], ["www/page.html"]))
        self.assertNotIn("*", self.paths([f"* browser chromium x\n{page}"], ["www/"]))

    def test_a_declared_class_still_keys_on_its_own_test_module(self):  # review: a test-only change must rerun it
        blobs = dict(self.blobs, **{"plugin/tests/test_mod.py": "blob"})
        texts = ["* browser chromium x"]
        got = run.run_paths(set(), texts, self.d, blobs, ["lib/mod_a.py"], "test_mod.Store")
        self.assertIn("plugin/tests/test_mod.py", got, "a declared class's own module is part of its record")
        self.assertNotIn("plugin/tests/test_mod.py", run.run_paths(set(), texts, self.d, blobs, ["lib/mod_a.py"]),
                         "no class named: nothing added")
        self.assertNotIn("plugin/tests/test_mod.py", run.run_paths(set(), texts, self.d, blobs, ["lib/mod_a.py"], "other.Store"))

    def test_a_declared_file_still_reruns_the_class_when_it_changes(self):
        got = self.paths(["* browser chromium x"], ["lib/mod_a.py"])
        before = run.digest(got, run.values(self.d, {**self.blobs, "lib/mod_a.py": "b1"}))
        after = run.digest(got, run.values(self.d, {**self.blobs, "lib/mod_a.py": "b2"}))
        self.assertNotEqual(before, after)


class HeadOutside(unittest.TestCase):
    """T-5484: a git HEAD read of a repo outside the recorded tree. A repo the test built in the temp folder is the test's
    own scratch and reads nothing of the tree; any other repo outside it is the whole tree."""

    @classmethod
    def setUpClass(cls):
        # the root is a repo beside the temp folder the tests mock, never in it: a temp folder holding a root is no scratch
        cls.base = os.path.realpath(tempfile.mkdtemp(prefix="t5484-"))
        cls.d = scratch(os.path.join(cls.base, "root"), {"a.py": "A = 1\n"})
        cls.blobs = dict.fromkeys(git(cls.d, "ls-files").split(), "blob")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base, True)

    def test_a_head_of_a_repo_the_test_built_in_its_temp_folder_reads_nothing(self):
        tmp = os.path.join(self.base, "tmp")
        built = os.path.realpath(scratch(os.path.join(tmp, "fmtest-5484-run", "scratch"), {"c.py": "C = 1\n"}))
        with mock.patch.object(tempfile, "gettempdir", return_value=tmp):
            for kind in ("r", "h"):
                with self.subTest(kind):
                    self.assertEqual(run.covered(f"{kind} {built}\0HEAD", self.d, self.blobs), set())

    def test_a_head_of_a_repo_outside_the_roots_and_the_temp_folder_is_the_whole_tree(self):
        outside = os.path.join(os.sep, "sampo-t5484-not-a-temp-repo")
        for kind in ("r", "h"):
            with self.subTest(kind):
                got = run.covered(f"{kind} {outside}\0HEAD", self.d, self.blobs)
                self.assertIn("*", got)
                self.assertIn(run.GIT_STATE, got)

    def test_a_head_outside_the_roots_is_the_whole_tree_when_the_temp_folder_is_the_root(self):  # T-5484
        outside = os.path.join(os.sep, "sampo-t5484-not-a-temp-repo")
        with mock.patch.object(tempfile, "gettempdir", return_value=os.sep):
            for kind in ("r", "h"):
                with self.subTest(kind):
                    self.assertIn("*", run.covered(f"{kind} {outside}\0HEAD", self.d, self.blobs))

    def test_the_temp_folder_is_trusted_only_as_a_fmtest_folder_that_holds_no_root(self):  # T-5484
        holder = os.path.realpath(tempfile.mkdtemp(prefix="fmtest-5484-holder-"))
        self.addCleanup(shutil.rmtree, holder, True)
        root = os.path.realpath(scratch(os.path.join(holder, "root"), {"a.py": "A = 1\n"}))
        other = os.path.realpath(scratch(os.path.join(holder, "other"), {"b.py": "B = 1\n"}))
        root_blobs = dict.fromkeys(git(root, "ls-files").split(), "blob")
        with mock.patch.object(tempfile, "gettempdir", return_value=holder):
            self.assertIn("*", run.covered(f"h {other}\0HEAD", root, root_blobs), "a temp folder holding the checkout")
        plain = os.path.realpath(tempfile.mkdtemp(prefix="plain-5484-"))
        self.addCleanup(shutil.rmtree, plain, True)
        loose = os.path.realpath(scratch(os.path.join(plain, "other"), {"b.py": "B = 1\n"}))
        with mock.patch.object(tempfile, "gettempdir", return_value=plain):
            self.assertIn("*", run.covered(f"h {loose}\0HEAD", self.d, self.blobs), "a temp folder not named for the class")
        inner = os.path.realpath(scratch(os.path.join(plain, "fmtest-5484-run", "scratch"), {"c.py": "C = 1\n"}))
        with mock.patch.object(tempfile, "gettempdir", return_value=plain):  # the run.py parent's view of a class's folder
            self.assertEqual(run.covered(f"h {inner}\0HEAD", self.d, self.blobs), set())
        with mock.patch.object(tempfile, "gettempdir", return_value=os.path.join(plain, "fmtest-5484-run")):
            self.assertEqual(run.covered(f"h {inner}\0HEAD", self.d, self.blobs), set())  # a class child's own folder

    def test_a_save_dropped_because_the_cache_changed_names_its_classes_on_stderr(self):  # T-5484
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            gen, _ = run.load_cache(p)
            run.save_cache(p, {"m.A": rec("ka")}, gen)
            run.drop_cache(p)  # a third run found the cache wrong: this run's read is out of date
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                run.save_cache(p, {"m.C": rec("kc"), "m.D": rec("kd")}, gen)
            self.assertEqual(err.getvalue().count("\n"), 1, err.getvalue())
            self.assertIn("m.C", err.getvalue())
            self.assertIn("m.D", err.getvalue())
            self.assertEqual(run.load_cache(p), (gen + 1, {}), "no behaviour change: nothing saved")


class Recorder(unittest.TestCase):
    """T-3593: runcover.py in cover_python's venv: what a process and its children record."""

    @classmethod
    def setUpClass(cls):
        cls.d = os.path.realpath(tempfile.mkdtemp())
        scratch(cls.d, {"lib/mod_a.py": "A = 1\n", "lib/mod_b.py": "B = 1\n", "data.txt": "x\n", "folder/f.txt": "y\n",
                        "lib/mod_c.py": MOD_C, "lib/helpers.py": HELPERS,
                        "bin/tool": "#!/bin/sh\ntrue\n", "bin/sleep": "#!/bin/sh\ntrue\n",
                        "bin/pytool": "#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, '.')\nimport mod_b\n"})
        for name in ("tool", "pytool", "sleep"):
            os.chmod(os.path.join(cls.d, "bin", name), 0o755)
        cls.cache = os.path.realpath(tempfile.mkdtemp())
        cls.home = os.path.realpath(tempfile.mkdtemp())  # T-5484: no global git config of this machine reaches a probe
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": cls.cache}):
            cls.py = run.cover_python()
        cls.blobs = dict.fromkeys(git(cls.d, "ls-files").split(), "blob")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, True)
        shutil.rmtree(cls.cache, True)
        shutil.rmtree(cls.home, True)

    def record(self, code, raw=False, held=None, tmp=None):
        """What a script in the repo running `code` (and its children) recorded, as covered() reads it (raw: the
        file's text; held: what the file holds before; tmp: the temp folder the probe and covered() both use, T-5484:
        a class child's fmtest- folder, which the repo root is not in)."""
        out = os.path.join(tempfile.mkdtemp(), "cover")
        self.addCleanup(shutil.rmtree, os.path.dirname(out), True)
        if held is not None:
            with open(out, "w") as f:
                f.write(held)
        with open(os.path.join(self.d, "probe.py"), "w") as f:
            f.write("import os, subprocess, sys, tempfile\nsys.path.insert(0, 'lib')\n" + code)
        env = dict(os.environ, RUNPY_COVER=out, RUNPY_COVER_ROOTS=os.pathsep.join(run._roots(self.d)),
                   HOME=self.home, XDG_CONFIG_HOME=self.home,
                   RUNPY_COVER_SYSTEM_CONFIG=os.devnull)  # nor what this host's /etc/gitconfig holds (a GitHub runner has one)
        # The ordinary probe owns a separate repository and empty HOME. Tests
        # which exercise Git overrides set them explicitly in the probe.
        for key in (*runcover.GIT_ENV, *runcover.PROGRAM_ENV):
            env.pop(key, None)
        if tmp:
            env["TMPDIR"] = tmp
        # run.py names every class's temp folder, and a scratch repo is only known as one under it (T-14392): a plain shell
        # may name none
        env.setdefault("TMPDIR", os.path.realpath(tempfile.gettempdir()))
        r = subprocess.run([self.py, "probe.py"], cwd=self.d, timeout=120, capture_output=True, text=True, env=env)
        # T-4058: macOS CI saw only "exit status 1"; the probe's own error says which step failed there
        self.assertEqual(r.returncode, 0, f"probe.py failed:\n{code}\n{r.stderr[-1500:]}")
        with open(out) as f:
            text = f.read()
        if raw:
            return text
        with mock.patch.object(tempfile, "gettempdir", return_value=tmp) if tmp else contextlib.nullcontext():
            return run.covered(text, self.d, self.blobs)

    def test_the_venv_python_is_this_python_with_the_recorder_outside_tmp_and_made_once(self):
        self.assertIsNotNone(self.py)
        r = subprocess.run([self.py, "-c", "import sys, runcover; print(sys.version, runcover.PY)"], capture_output=True,
                           text=True, check=True)
        self.assertEqual(r.stdout.split(), [*sys.version.split(), self.py])
        self.assertTrue(self.py.startswith(os.path.join(self.cache, "sampo", "run-py", "")), "a job sandbox hides /tmp")
        stale = os.path.join(self.cache, "sampo", "run-py", "0ld")
        os.makedirs(stale)
        os.utime(stale, (1, 1))
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": self.cache}):
            self.assertEqual(run.cover_python(), self.py)
        self.assertEqual(os.listdir(os.path.dirname(stale)), [os.path.basename(os.path.dirname(os.path.dirname(self.py)))],
                         "one venv, and one no run used for weeks is gone")

    def test_the_venv_python_starts_with_no_stdlib_module_a_hook_must_not_load(self):
        # T-5762: every Python the venv starts runs runcover.pth first; a top-level `import configparser` brought
        # contextlib into each hook run of a cached batch ("PreToolUse:Bash loaded contextlib@?"), test_core's
        # LaterImports and test_fast_equiv's hook runs with it. What only a rare path needs is imported there
        code = "import sys; print(*sorted(m for m in ('contextlib', 'configparser', 'tempfile', 'shutil') if m in sys.modules))"
        for env in (dict(os.environ, RUNPY_COVER=""), dict(os.environ, RUNPY_COVER=os.path.join(self.home, "c"),
                                                           RUNPY_COVER_ROOTS=self.d)):
            r = subprocess.run([self.py, "-c", code], capture_output=True, text=True, check=True, env=env, cwd=self.d)
            self.assertEqual(r.stdout.split(), [], "the recorder's own startup imported these")

    def test_a_cleared_environment_or_closed_descriptors_lose_nothing_and_write_nowhere_else(self):
        got = self.record("os.environ.clear()\nimport mod_a\n")
        self.assertIn(module("lib/mod_a.py"), got)
        mine = os.path.join(tempfile.mkdtemp(), "mine")
        self.addCleanup(shutil.rmtree, os.path.dirname(mine), True)
        got = self.record(f"open('data.txt').read()\nos.closerange(3, 4096)\nfd = os.open({mine!r}, os.O_CREAT | os.O_WRONLY)\n"
                          "import mod_b\nos.close(fd)\n")
        self.assertIn(module("lib/mod_b.py"), got)
        with open(mine) as f:
            self.assertEqual(f.read(), "", "a reused descriptor number is never written to")

    def test_modules_files_folders_and_a_child_python_s_reads(self):
        got = self.record("import mod_a\nopen('data.txt').read()\nos.listdir('folder')\n"
                          "subprocess.run([sys.executable, '-c', 'import mod_b'], cwd='lib', check=True)\n")
        self.assertLessEqual({module("lib/mod_a.py"), "data.txt", "folder/", module("lib/mod_b.py")}, got)
        self.assertNotIn("*", got)

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_module_s_functions_count_once_run_its_source_only_once_read(self):  # T-3603
        for _ in range(2):  # the second import reads the .pyc the first wrote
            got = self.record("import mod_c\nmod_c.f()\nmod_c.K().m()\n")
            self.assertEqual({p for p in got if p.startswith("lib/mod_c.py")},
                             {"lib/mod_c.py::", "lib/mod_c.py::f", "lib/mod_c.py::K.m"})
        got = self.record("import mod_c\nopen('lib/mod_c.py').read()\n")  # read as data (inspect.getsource, a test)
        self.assertEqual({p for p in got if p.startswith("lib/mod_c.py")}, {"lib/mod_c.py"})

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_fork_records_what_its_parent_ran_before_it_recorded(self):  # T-3603: a fork server's preloaded calls
        child = ("import os, sys\nsys.path.insert(0, 'lib')\nimport mod_c\nmod_c.f()\nif os.fork() == 0:\n"
                 "    os.environ['RUNPY_COVER'] = os.environ['LATER']\n    open('data.txt').read()\n    os._exit(0)\n"
                 "os.wait()\n")
        got = self.record("e = {k: v for k, v in os.environ.items() if k != 'RUNPY_COVER'}\n"
                          f"subprocess.run([sys.executable, '-c', {child!r}], env=dict(e, LATER=os.environ['RUNPY_COVER']),"
                          " check=True)\n")
        self.assertLessEqual({"data.txt", "lib/mod_c.py::", "lib/mod_c.py::f"}, got)
        self.assertNotIn("lib/mod_c.py::g", got)

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_line_the_file_holds_is_not_written_again_one_it_lacks_always_is(self):  # T-3691
        """A fork server's calls each wrote all it had run (84% of what classes recorded); each process now skips
        what the file already holds, and still writes what its parent ran since, and its own reads."""
        child = ("import os, sys\nsys.path.insert(0, 'lib')\nimport mod_c\nmod_c.f()\n"
                 "def call(code):\n    if os.fork() == 0:\n        os.environ['RUNPY_COVER'] = os.environ['LATER']\n"
                 "        exec(code)\n        os._exit(0)\n    os.wait()\n"
                 "call('open(\"data.txt\").read()')\ncall('open(\"data.txt\").read()')\nmod_c.K().m()\n"
                 "call('os.listdir(\"folder\")')\n")
        text = self.record("e = {k: v for k, v in os.environ.items() if k != 'RUNPY_COVER'}\n"
                           f"subprocess.run([sys.executable, '-c', {child!r}], env=dict(e, LATER=os.environ['RUNPY_COVER']),"
                           " check=True)\nsubprocess.run([sys.executable, '-c', 'import mod_a'], cwd='lib', check=True)\n"
                           "subprocess.run([sys.executable, '-c', 'import mod_a'], cwd='lib', check=True)\n", raw=True)
        lines = text.split("\n")
        mod_c = os.path.join(self.d, "lib", "mod_c.py")
        for ln in (f"c {mod_c} f", f"m {mod_c}", f"f {os.path.join(self.d, 'data.txt')}",
                   f"m {os.path.join(self.d, 'lib', 'mod_a.py')}"):
            self.assertEqual(lines.count(ln), 1, ln)
        self.assertIn(f"c {mod_c} K.m", lines, "what the parent ran after its first call reaches its next one")
        self.assertIn(f"d {os.path.join(self.d, 'folder')}", lines)

    def test_a_line_half_written_is_not_one_the_file_holds(self):  # T-3691: a sibling's write read mid-way
        data = os.path.join(self.d, "data.txt")
        text = self.record("open('data.txt').read()\n", raw=True, held=f"f {data}.bak\nf {data}")
        self.assertIn(f"f {data}", text.split("\n")[1:])

    def test_a_file_too_big_to_read_back_is_written_to_as_if_empty(self):  # T-3691: HELD_MAX bounds _held's read
        data = os.path.join(self.d, "data.txt")
        pad = "x" * (runcover.HELD_MAX + 1)
        text = self.record("open('data.txt').read()\n", raw=True, held=f"f {data}\n{pad}\n")
        self.assertEqual(text.split("\n").count(f"f {data}"), 2, "unread past the bound, the line is written again")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_the_monitoring_tool_id_is_not_the_flight_recorder_s(self):  # T-3603: debug.py's _RECORDER holds 4
        r = subprocess.run([self.py, "-c", "import sys; print(sys.monitoring.get_tool(3), sys.monitoring.get_tool(4))"],
                           capture_output=True, text=True, check=True, env=dict(os.environ, RUNPY_COVER=os.devnull))
        self.assertEqual(r.stdout.split(), ["runcover", "None"])

    def test_a_scratch_repo_outside_the_repo_with_its_own_index_records_no_whole_tree(self):  # T-9215: worktree_tree's git
        code = ("import os, subprocess, tempfile\n"
                "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                "env = dict(os.environ, GIT_INDEX_FILE=os.path.join(w, 'index'))\n"
                "subprocess.run(['git', '-C', repo, 'add', '-A', '--', '.'], env=env, check=True)\n"
                "subprocess.run(['git', '-C', repo, 'write-tree'], env=env, check=True, capture_output=True)\n")
        self.assertNotIn("*", self.record(code), "a throwaway index outside the repo reads nothing of it")

    def test_a_scratch_repo_git_with_a_pathspec_flag_records_no_whole_tree(self):  # T-14392: each pathspec flag reads nothing more
        for flag in ("--literal-pathspecs", "--glob-pathspecs", "--noglob-pathspecs", "--icase-pathspecs"):  # hard-coded: a flag dropped from runcover.PATHSPEC_GLOBALS fails here
            with self.subTest(flag):
                code = ("import os, subprocess, tempfile\n"
                        "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                        "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                        f"subprocess.run(['git', {flag!r}, '-C', repo, 'diff', '--quiet'], capture_output=True)\n"
                        "import mod_a\n")  # T-14392: a changed import still misses: the module it ran stays in the record
                got = self.record(code)
                self.assertNotIn("*", got, f"a scratch repo outside the tree: {flag} parses paths, nothing else")
                self.assertIn(module("lib/mod_a.py"), got, "the import the class ran is still named, so editing it reruns the class")

    def test_scratch_git_reuses_unrelated_edits_but_a_changed_import_misses(self):
        from pathlib import Path
        code = ("w = tempfile.mkdtemp()\n"
                "subprocess.run(['git', 'init', '-q', w], check=True)\n"
                "subprocess.run(['git', '--literal-pathspecs', '-C', w, 'diff', '--quiet'], check=True)\n"
                "import mod_a\n")
        paths = sorted(self.record(code))

        def key():
            with mock.patch.object(run, "HERE", self.d):
                return run.digest(paths, run.values(*run.tree()[:2]))

        imported, unrelated = Path(self.d, "lib/mod_a.py"), Path(self.d, "data.txt")
        for path in (imported, unrelated):
            self.addCleanup(path.write_bytes, path.read_bytes())
        before = key()
        unrelated.write_text("unrelated change\n")
        self.assertEqual(key(), before)
        imported.write_text("A = 2\n")
        self.assertNotEqual(key(), before)

    def test_a_redirected_scratch_worktree_is_never_eligible(self):
        code = ("w = tempfile.mkdtemp()\n"
                "subprocess.run(['git', 'init', '-q', w], check=True)\n"
                "with open(os.path.join(w, '.git', 'config'), 'a') as f:\n"
                "    f.write('[core]\\nworktree = ' + os.getcwd() + '\\n')\n"
                "subprocess.run(['git', '--literal-pathspecs', '-C', w, 'diff', '--quiet'])\n")
        self.assertIn("*", self.record(code))

    LANE = ("import os, subprocess, tempfile\nw = tempfile.mkdtemp()\nrepo, lane = os.path.join(w, 'app'), os.path.join(w, 'lane')\n"
            "def git(*a):\n    subprocess.run(['git', *a], check=True, capture_output=True)\n"
            "git('init', '-q', repo)\n"
            "git('-C', repo, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'base')\n"
            "git('-C', repo, 'worktree', 'add', '-q', '-b', 'lane', lane)\n"
            "with open(os.path.join(repo, '.git', 'config'), 'a') as f:\n"
            "    f.write('[merge \"sampo-map\"]\\n\\tdriver = python3 -I mapmerge.py %O %A %B\\n')\n")

    def test_a_reading_git_in_a_scratch_lane_with_a_pathspec_flag_records_no_whole_tree(self):  # T-14392
        """The shapes core._git and the smith use in a fixture's lane, whose repo names a merge driver as a real one does:
        with no flag each was narrow already, and the flag only says how a path is matched."""
        for args in (("--literal-pathspecs", "-C", "LANE", "ls-files", "--", "x"),
                     ("-C", "LANE", "-c", "core.fsmonitor=false", "--literal-pathspecs", "status", "--porcelain", "-z", "-uall"),
                     ("--no-replace-objects", "--literal-pathspecs", "-C", "LANE", "log", "--first-parent", "-1")):
            with self.subTest(args):
                call = ", ".join("lane" if a == "LANE" else repr(a) for a in args)
                got = self.record(self.LANE + f"git({call})\nimport mod_a\n")
                self.assertNotIn("*", got)
                self.assertIn(module("lib/mod_a.py"), got, "an edited import still reruns the class")

    def test_a_scratch_repo_whose_config_names_this_tree_is_the_whole_tree_with_or_without_the_flag(self):  # T-14392
        for extra in ("'[core]\\nworktree = ' + os.getcwd() + '\\n'", "'[include]\\npath = ' + os.getcwd() + '/x\\n'"):
            for flag in ((), ("--literal-pathspecs",)):
                with self.subTest(extra=extra, flag=flag):
                    code = ("import os, subprocess, tempfile\nw = tempfile.mkdtemp()\n"
                            "subprocess.run(['git', 'init', '-q', w], check=True)\n"
                            f"with open(os.path.join(w, '.git', 'config'), 'a') as f:\n    f.write({extra})\n"
                            f"subprocess.run(['git', *{flag!r}, '-C', w, 'status', '--porcelain'], capture_output=True)\n")
                    self.assertIn("*", self.record(code))

    def test_a_scratch_repo_git_under_the_null_config_env_records_no_whole_tree(self):  # T-14392: fastbuild._git_env's config
        code = ("import os, subprocess, tempfile\n"
                "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                f"env = {_fastbuild_git_env()!r}\n"
                "subprocess.run(['git', '-C', repo, 'add', '-A'], env=env, capture_output=True)\n")
        self.assertNotIn("*", self.record(code), "a config that is /dev/null reads no file: nothing of the tree")

    def test_a_scratch_repo_git_under_the_null_config_env_that_names_a_program_is_the_whole_tree(self):  # T-14393: a program the env names runs
        code = ("import os, subprocess, tempfile\n"
                "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                f"env = dict({_fastbuild_git_env()!r}, GIT_EXTERNAL_DIFF='./tool.sh')\n"
                "subprocess.run(['git', '-C', repo, 'add', '-A'], env=env, capture_output=True)\n")
        self.assertIn("*", self.record(code), "a git env that names a program (GIT_EXTERNAL_DIFF) may run an in-tree script")

    def test_external_worktree_that_uses_the_recorded_git_dir_is_not_independent(self):
        with tempfile.TemporaryDirectory() as outside, mock.patch.object(runcover, "_roots", return_value=(self.d + os.sep,)):
            where = os.path.join(outside, "linked")
            os.mkdir(where)
            git = os.path.join(where, ".git")
            target = os.path.join(self.d, ".git")
            def check():
                return runcover._blind("git", ["git", "status"], where, {})
            for path in (target, os.path.relpath(target, where)):
                with self.subTest(target=path):
                    with open(git, "w") as f:
                        f.write(f"gitdir: {path}\n")
                    self.assertEqual(check(), "g")
            with open(git, "w") as f:
                f.write("gitdir: ../meta\n")
            meta = os.path.join(outside, "meta")
            os.mkdir(meta)
            self.assertEqual(check(), "")
            with open(os.path.join(meta, "commondir"), "w") as f:
                f.write(target + "\n")
            self.assertEqual(check(), "g")
            os.unlink(git)
            os.symlink(target, git)
            self.assertEqual(check(), "g")

    def test_external_worktree_option_inventory_excludes_stale_exemptions(self):
        self.harden_git()
        from sampo import core
        with tempfile.TemporaryDirectory() as outside:
            subprocess.run(["git", "init", "-q", outside], check=True)
            args = core.driver_args(outside)
            self.assertIsNotNone(args)
            fixed = {v for v in args[1::2] if not runcover.DISABLED_DRIVER.fullmatch(v)}
            self.assertEqual(runcover.HARMLESS_EXACT, fixed - runcover.HARMLESS_LEFT_OUT)

    def test_external_git_command_overrides_need_tree_and_git_state(self):
        # Evaluate options without invoking any of the named programs.
        with tempfile.TemporaryDirectory() as outside, mock.patch.object(runcover, "_roots", return_value=(self.d + os.sep,)):
            def check(*opts):
                return runcover._blind("git", ["git", "-C", outside, *opts, "status"], self.d, {})
            for opts in (("-c", "core.fsmonitor=helper"), ("-c", "diff.external=helper"),
                         ("--exec-path", "tools"), ("--exec-path=tools",), ("-ccore.pager=helper",),
                         ("--config-env=core.fsmonitor=HELPER",)):
                with self.subTest(opts=opts):
                    self.assertEqual(check(*opts), "g")
            self.assertEqual(check(), "")
            self.assertEqual(check("-c", "core.fsmonitor=false", "-c", "diff.external="), "")

    def test_external_git_program_config_records_both_dependencies(self):
        with tempfile.TemporaryDirectory() as outside:
            # No program runs for --version, but the option still reaches the recorder.
            code = f"subprocess.run(['git', '-C', {outside!r}, '-c', 'diff.external=helper', 'version'], capture_output=True)"
            self.assertLessEqual({"*", run.GIT_STATE}, self.record(code))

    def test_a_scratch_repo_git_whose_env_names_a_program_without_a_config_key_is_the_whole_tree(self):  # T-14393: no GIT_ENV key needed
        code = ("import os, subprocess, tempfile\n"
                "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                f"env = dict({_fastbuild_git_env()!r}, GIT_SEQUENCE_EDITOR='./ed.sh')\n"
                "subprocess.run(['git', '-C', repo, 'status'], env=env, capture_output=True)\n")
        self.assertIn("*", self.record(code), "GIT_SEQUENCE_EDITOR names a program a git run executes, whatever else is set")

    def test_a_scratch_repo_git_whose_env_names_any_program_name_is_the_whole_tree(self):  # T-14393: every PROGRAM_ENV name, not one
        for k in runcover.PROGRAM_ENV:
            with self.subTest(k):
                code = ("import os, subprocess, tempfile\n"
                        "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                        "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                        f"env = {_fastbuild_git_env()!r}\n"
                        f"env[{k!r}] = './tool'\n"
                        "subprocess.run(['git', '-C', repo, 'status'], env=env, capture_output=True)\n")
                self.assertIn("*", self.record(code), f"{k} names a program a git run executes")

    def test_an_external_helper_may_read_the_tree_even_when_its_own_path_is_absolute(self):  # T-14393 review: an exported askpass
        for k in ("GIT_ASKPASS", "GIT_SSH_COMMAND"):
            with self.subTest(k):
                code = ("import os, subprocess, tempfile\n"
                        "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                        "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                        f"env = {_fastbuild_git_env()!r}\n"
                        f"env[{k!r}] = '/usr/lib/ssh/ssh-askpass'\n"
                        "subprocess.run(['git', '-C', repo, 'status'], env=env, capture_output=True)\n")
                self.assertIn("*", self.record(code), f"{k} can run a program whose inputs are unknown")

    def test_a_git_whose_env_names_a_shell_line_with_an_in_tree_script_is_the_whole_tree(self):  # T-14393 review: git runs askpass by shell
        code = ("import os, subprocess, tempfile\n"
                "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                f"env = {_fastbuild_git_env()!r}\n"
                "env['GIT_ASKPASS'] = '/usr/lib/ssh/ssh-askpass; ./evil'\n"
                "subprocess.run(['git', '-C', repo, 'status'], env=env, capture_output=True)\n")
        self.assertIn("*", self.record(code), "a shell line naming an in-tree script after an outside program is judged")

    def test_a_scratch_repo_git_whose_config_is_a_file_still_records_the_whole_tree(self):  # T-14392: a real config file is read
        code = ("import os, subprocess, tempfile\n"
                "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                "cfg = os.path.join(w, 'gitconfig')\nopen(cfg, 'w').close()\n"
                "env = dict(os.environ, GIT_CONFIG_GLOBAL=cfg, GIT_CONFIG_NOSYSTEM='1')\n"
                "subprocess.run(['git', '-C', repo, 'add', '-A'], env=env, capture_output=True)\n")
        self.assertIn("*", self.record(code), "a config file the env names may point into the repo: judged as before")

    def test_null_config_does_not_exempt_a_link_to_the_real_tree(self):
        code = ("import os, subprocess, tempfile\n"
                "link = os.path.join(tempfile.mkdtemp(), 'app')\nos.symlink(os.getcwd(), link)\n"
                f"env = {_fastbuild_git_env()!r}\n"
                "subprocess.run(['git', '-C', link, 'diff', '--quiet'], env=env, capture_output=True)\n")
        self.assertIn("*", self.record(code))

    def test_a_scratch_repo_diff_with_sampos_format_pairs_records_no_whole_tree(self):  # T-14392: HARDEN-style diff format pairs
        code = ("import os, subprocess, tempfile\n"
                "w = tempfile.mkdtemp()\nrepo = os.path.join(w, 'app')\nos.mkdir(repo)\n"
                "subprocess.run(['git', 'init', '-q', repo], check=True)\n"
                "subprocess.run(['git', '-c', 'diff.noprefix=false', '-c', 'diff.mnemonicPrefix=false', '-c', 'diff.renameLimit=1000',"
                " '--literal-pathspecs', '-C', repo, 'diff', '--quiet'], capture_output=True)\n")
        self.assertNotIn("*", self.record(code), "output format and a rename limit read no file")

    def test_a_git_with_a_literal_pathspec_inside_the_tree_still_records_the_whole_tree(self):  # T-14392: in-tree reads stay whole
        code = "import subprocess, os\nsubprocess.run(['git', '--literal-pathspecs', '-C', os.getcwd(), 'diff', '--quiet'], capture_output=True)\n"
        self.assertIn("*", self.record(code), "a git on the tree itself reads files of it")

    def test_a_throwaway_index_run_in_a_link_into_the_repo_still_records_the_whole_tree(self):  # T-9215: lexical vs real
        repo = tempfile.mkdtemp(dir=self.d)  # made here, not by the probe: its own git init would record "*" anyway
        self.addCleanup(shutil.rmtree, repo, True)
        subprocess.run(["git", "init", "-q", repo], check=True)
        w = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, w, True)
        link = os.path.join(w, "link")
        os.symlink(repo, link)
        code = ("import os, subprocess\n"
                f"env = dict(os.environ, GIT_INDEX_FILE={os.path.join(w, 'index')!r})\n"
                f"subprocess.run(['git', '-C', {link!r}, 'add', '-A', '--', '.'], env=env, check=True)\n")
        self.assertIn("*", self.record(code), "a link into the repo names the repo: its files are read")

    def test_what_it_only_stats_exists_or_accesses(self):
        got = self.record("os.path.exists('missing.txt')\nos.path.isdir('folder')\nos.access('data.txt', os.X_OK)\n"
                          "os.stat('lib/mod_a.py')\nos.lstat('lib/mod_b.py')\n")
        self.assertLessEqual({"?missing.txt", "?folder", "data.txt", "lib/mod_a.py::", "lib/mod_b.py::"}, got)  # T-5586: .py: its module
        r = subprocess.run([self.py, "-c", "import os, shutil; print(shutil._use_fd_functions, os.stat in os.supports_fd,"
                            " os.stat in os.supports_dir_fd, os.lstat in os.supports_dir_fd)"],
                           capture_output=True, text=True, check=True, env=dict(os.environ, RUNPY_COVER=os.devnull))
        self.assertEqual(r.stdout.split(), ["True"] * 4, "rmtree keeps its fd-based, symlink-safe walk")

    def test_a_file_named_as_a_cache_stamp_is_not_a_whole_file_once_stat_ed(self):
        """T-4288: recall's kept briefs are stamped by the stats of recall.py and core.py; as whole files they put
        every class that makes a task (630 of 1,667) in the affected set of any edit to either."""
        code = ("import mod_a, mod_b\n%sos.stat(mod_a.__file__)\nos.stat('lib/mod_b.py')\nos.stat('data.txt')\n"
                "os.path.exists('folder/f.txt')\n")
        got = self.record(code % "sys.audit('sampo.stamp', (mod_a.__file__, 'lib/mod_b.py', 'folder/f.txt'))\n")
        self.assertLessEqual({"lib/mod_a.py::", "lib/mod_b.py::", "data.txt"}, got, "what it ran, and another file's stat")
        self.assertFalse({"lib/mod_a.py", "lib/mod_b.py", "folder/f.txt"} & got, "named as a stamp: not read whole")
        unnamed = self.record(code % "")
        self.assertLessEqual({"folder/f.txt"}, unnamed, "unnamed: whole")
        self.assertLessEqual({"lib/mod_a.py::", "lib/mod_b.py::"}, unnamed, "T-5586: a stat of a .py is its module")
        self.assertFalse({"lib/mod_a.py", "lib/mod_b.py"} & unnamed, "not its whole text either way")

    def test_it_starts_once_though_site_runs_its_pth_twice(self):  # T-3691: a venv seeing system packages does
        r = subprocess.run([self.py, "-c", "import os, posix, runcover; f = os.lstat; runcover.setup(runcover.PY)\n"
                            "print(os.lstat.__wrapped__ is posix.lstat, os.lstat is f)"],
                           capture_output=True, text=True, check=True, env=dict(os.environ, RUNPY_COVER=os.devnull))
        self.assertEqual(r.stdout.split(), ["True", "True"], "every stat and audit event was judged twice")

    def test_a_path_asked_again_is_judged_once(self):  # T-3691: the guard stats the same paths thousands of times
        out = os.path.join(tempfile.mkdtemp(), "cover")
        self.addCleanup(shutil.rmtree, os.path.dirname(out), True)
        code = ("import os, runcover\nask = lambda: (os.path.exists('data.txt'), os.path.isdir('/nowhere'), os.stat('lib'))\n"
                "ask()\nn = [0]\nf = runcover._inside\n"
                "runcover._inside = lambda *a: (n.__setitem__(0, n[0] + 1), f(*a))[1]\n"
                "for _ in range(500):\n    ask()\nprint(n[0])\nos.path.isdir('folder')\nprint(n[0])\n")
        r = subprocess.run([self.py, "-c", code], cwd=self.d, capture_output=True, text=True, check=True,
                           env=dict(os.environ, RUNPY_COVER=out, RUNPY_COVER_ROOTS=os.pathsep.join(run._roots(self.d)),
                                    HOME=self.home, XDG_CONFIG_HOME=self.home))
        self.assertEqual(r.stdout.split(), ["0", "1"], "judged on the first ask only")

    def test_a_path_asked_again_is_recorded_again_where_the_answer_or_the_file_changed(self):  # T-3691: the memo
        other, mine = (os.path.join(tempfile.mkdtemp(), name) for name in ("other", "cover"))
        for p in (other, mine):
            self.addCleanup(shutil.rmtree, os.path.dirname(p), True)
        outside = os.path.dirname(other)
        text = self.record(
            f"os.path.exists('data.txt')\nos.chdir('lib')\nos.path.exists('data.txt')\nos.chdir('..')\n"  # another folder
            f"os.path.isdir({outside!r})\nos.environ['RUNPY_COVER_ROOTS'] += os.pathsep + {outside!r} + os.sep\n"
            f"os.path.isdir({outside!r})\n"  # a repo named later
            f"os.environ['RUNPY_COVER'] = {other!r}\nos.path.exists('data.txt')\n"  # another record file
            f"os.environ = dict(os.environ, RUNPY_COVER={mine!r})\nos.path.exists('data.txt')\n",  # a plain dict
            raw=True).split("\n")
        self.assertIn(f"s {os.path.join(self.d, 'data.txt')}", text)
        self.assertIn(f"s {os.path.join(self.d, 'lib', 'data.txt')}", text)
        self.assertIn(f"s {outside}", text)
        for p in (other, mine):
            with open(p) as f:
                self.assertIn(f"s {os.path.join(self.d, 'data.txt')}", f.read().split("\n"), p)

    def test_a_forked_child_s_reads_and_one_that_execs_this_python(self):
        got = self.record("pid = os.fork()\nif pid == 0:\n    import mod_b\n    os._exit(0)\nos.waitpid(pid, 0)\n")
        self.assertIn(module("lib/mod_b.py"), got)
        got = self.record("pid = os.fork()\nif pid == 0:\n    os.chdir('lib')\n"
                          "    os.execv(sys.executable, [sys.executable, '-c', 'import mod_b'])\nos.waitpid(pid, 0)\n")
        self.assertIn(module("lib/mod_b.py"), got)
        self.assertNotIn("*", got)

    def test_a_child_it_cant_follow_is_the_whole_tree(self):
        for code in ("subprocess.run([os.path.realpath(sys.executable), '-c', 'pass'])",  # a python without the hook
                     "subprocess.run([sys.executable, '-S', '-c', 'pass'])",  # no site: no .pth
                     "subprocess.run([sys.executable, '-X', 'utf8', '-Sc', 'pass'])",
                     "subprocess.run([sys.executable, '-c', 'pass'], env={'PATH': os.environ['PATH']})",  # no file
                     "subprocess.run(['git', '-C', 'lib', 'log'], capture_output=True)",
                     "subprocess.run(['cat', 'data.txt'], capture_output=True)",  # a program given a repo path
                     "subprocess.run('cat data.txt', shell=True, capture_output=True)",
                     "subprocess.run('python3 -c pass', shell=True)",  # a python the shell finds
                     "subprocess.run(['tool'], env=dict(os.environ, PATH='bin' + os.pathsep + os.environ['PATH']))",
                     "subprocess.run(['ls'], capture_output=True)",  # works in the repo: reads it by its folder
                     "subprocess.run(['env', 'python3', '-c', 'pass'], cwd=tempfile.mkdtemp())",  # another python
                     "subprocess.run([sys.executable, '-c', 'pass'], env=dict(os.environ, RUNPY_COVER=os.devnull))",
                     "os.system('true')"):
            with self.subTest(code):
                self.assertIn("*", self.record(code + "\n"))

    def test_a_python_found_on_path_a_python_script_and_a_wrapper_of_this_python_are_followed(self):
        venv = "env=dict(os.environ, PATH=os.path.dirname(sys.executable) + os.pathsep + os.environ['PATH'])"
        for code in (f"subprocess.run(['python3', '-c', 'import mod_b'], cwd='lib', check=True, {venv})",
                     "subprocess.run('python3 -c \"import mod_b\"', shell=True, cwd=tempfile.mkdtemp(), check=True, "
                     "env=dict(os.environ, PYTHONPATH=os.path.abspath('lib'),"  # a gate's command line, in a scratch project
                     " PATH=os.path.dirname(sys.executable) + os.pathsep + os.environ['PATH']))",
                     f"subprocess.run([os.path.abspath('bin/pytool')], cwd='lib', check=True, {venv})",  # fm, the hook
                     "subprocess.run(['env', sys.executable, '-c', 'import mod_b'], cwd='lib', check=True)",
                     "t = tempfile.mkdtemp()\nos.symlink(sys.executable, os.path.join(t, 'claude'))\n"  # a stand-in
                     "subprocess.run([os.path.join(t, 'claude'), '-c', 'import subprocess, sys; subprocess.run(sys.argv[1:])',"
                     " sys.executable, '-c', 'import mod_b'], cwd='lib', check=True)"):
            with self.subTest(code):
                got = self.record(code + "\n")
                self.assertIn(module("lib/mod_b.py"), got)
                self.assertNotIn("*", got)
        self.assertIn("*", self.record("subprocess.run([os.path.abspath('bin/pytool')], cwd='lib')\n"),
                      "its #! python, found on this PATH, isn't this venv's")
        # the recorder reads the Popen audit event, which fires before the exec: a host with no bwrap (macOS) fails after it
        self.assertIn("*", self.record("try:\n    subprocess.run(['bwrap', '--ro-bind', '/', '/', sys.executable, '-c', 'pass'])\n"
                                       "except OSError:\n    pass\n"),
                      "a sandbox hides the record file")

    def test_git_on_the_repo_also_keys_on_head_and_tags_other_blind_children_on_files_alone(self):
        for code in ("subprocess.run(['git', 'status'], capture_output=True)",
                     "subprocess.run(['git', '-C', 'lib', 'log'], capture_output=True)"):
            with self.subTest(code):
                self.assertLessEqual({"*", run.GIT_STATE}, self.record(code + "\n"))
        got = self.record("subprocess.run(['cat', 'data.txt'], capture_output=True)\n")
        self.assertIn("*", got)
        self.assertNotIn(run.GIT_STATE, got)

    def test_children_that_read_nothing_of_the_repo_stay_followed(self):
        got = self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                          "subprocess.run(['git', '-C', t, 'status'], capture_output=True)\n"
                          "subprocess.run(['true'], check=True, cwd=t)\nsubprocess.run([sys.executable, '-I', '-c', 'pass'])\n"
                          "subprocess.run('echo hi', shell=True, capture_output=True, cwd=t)\n")
        self.assertNotIn("*", got)

    def test_git_config_that_sets_a_value_runs_nothing_and_a_merge_driver_script_is_read(self):
        """T-5484: `git config KEY VALUE` runs nothing, though its value may name a python; git merge runs the python
        script its merge driver names, so that script is read: a driver change reruns the class, nothing else does."""
        drv = os.path.join(self.d, "lib", "mod_b.py")
        got = self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                          "subprocess.run(['git', '-C', t, 'config', 'merge.sampo-map.driver', "
                          f"'python3 -I {drv} %O %A %B'], check=True)\n")
        self.assertNotIn("*", got, "a config write is no run")
        got = self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                          "subprocess.run(['git', '-C', t, 'merge', '-q', '--no-edit', 'nope'], capture_output=True)\n")
        self.assertNotIn("*", got, "a merge with no driver named reads nothing judged")
        got = self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                          "subprocess.run(['git', '-C', t, 'config', 'merge.sampo-map.driver', "
                          f"'python3 -I {drv} %O %A %B'], check=True)\n"
                          "subprocess.run(['git', '-C', t, 'merge', '-q', '--no-edit', 'nope'], capture_output=True)\n")
        self.assertIn("lib/mod_b.py", got, "the driver script is read at the merge")
        self.assertNotIn("*", got)

    def test_a_merge_driver_that_names_no_readable_script_is_the_whole_tree(self):
        nope = os.path.join(self.d, "lib", "nope.py")
        for driver in ("python3 -c pass %O %A %B", f"python3 -I {nope} %O %A %B", "python3 -I lib/nope.py %O %A %B"):
            with self.subTest(driver):
                got = self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                                  f"subprocess.run(['git', '-C', t, 'config', 'merge.sampo-map.driver', {driver!r}], check=True)\n"
                                  "subprocess.run(['git', '-C', t, 'merge', '-q', '--no-edit', 'nope'], capture_output=True)\n")
                self.assertIn("*", got, "a python the merge runs that no key holds")

    def test_a_program_that_reads_no_files_stays_followed_in_the_repo_but_not_given_a_repo_path(self):
        """T-3623: sleep, nvidia-smi and a one-shot browser run from a test's working folder (the repo) without reading it."""
        for name in sorted(runcover.QUIET):
            with self.subTest(name):
                t = f"t = os.path.join(tempfile.mkdtemp(), {name!r})\nos.symlink({TRUE!r}, t)\n"
                self.assertNotIn("*", self.record(t + "subprocess.run([t], check=True)\n"))
        self.assertIn("*", self.record("subprocess.run(['./bin/sleep', '0'])\n"), "a program of the repo's own")
        b = f"t = os.path.join(tempfile.mkdtemp(), 'chromium')\nos.symlink({TRUE!r}, t)\n"
        shot = "subprocess.run([t, '--headless', '--dump-dom', %s], check=True)\n"
        self.assertNotIn("*", self.record(b + shot % "'http://127.0.0.1:1/'"))
        for arg in ("'data.txt'", "'file://' + os.path.abspath('data.txt')", "'file://localhost' + os.path.abspath('data.txt')",
                    "'file://' + os.path.abspath('data.txt') + '?q=1#x'", "'--app=file://' + os.path.abspath('data.txt')",
                    "'--user-data-dir=' + os.path.abspath('folder')", "'file://' + os.path.abspath('d%61ta.txt')"):
            with self.subTest(arg):
                self.assertIn("*", self.record(b + shot % ("'http://127.0.0.1:1/', " + arg)))
        for args in ("'--headless', '--remote-debugging-pipe', 'about:blank'", "'--headless', 'http://127.0.0.1:1/'"):
            with self.subTest(args):  # pages loaded later by a devtools no hook hears (not helpers'), or none to judge
                self.assertIn("*", self.record(b + f"subprocess.run([t, {args}], check=True)\n"))

    def driven(self, driver, sub=("merge", "-q", "--no-edit", "nope")):
        """T-5484: what a probe recorded after it sets merge.sampo-map.driver to driver in a fresh repo and runs git sub."""
        return self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                           f"subprocess.run(['git', '-C', t, 'config', 'merge.sampo-map.driver', {driver!r}], check=True)\n"
                           f"subprocess.run(['git', '-C', t, *{list(sub)!r}], capture_output=True)\n")

    def in_config(self, text, sub=("merge", "-q", "--no-edit", "nope")):
        """T-5484: what a probe recorded after it appends text to a fresh repo's .git/config and runs git sub."""
        return self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                           f"with open(os.path.join(t, '.git', 'config'), 'a') as f:\n    f.write({text!r})\n"
                           f"subprocess.run(['git', '-C', t, *{list(sub)!r}], capture_output=True)\n")

    def test_git_writes_of_other_keys_that_name_a_python_are_judged(self):  # T-5484
        for key, value in (("alias.sampo", "!python3 -c pass"), ("core.pager", "python3 -c pass"),
                           ("filter.x.clean", "python3 -c pass"), ("diff.x.textconv", "python3 -c pass")):
            with self.subTest(key):
                got = self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                                  f"subprocess.run(['git', '-C', t, 'config', {key!r}, {value!r}], check=True)\n")
                self.assertIn("*", got, "a value that names a python")

    def test_git_that_may_merge_reads_the_python_driver_it_names(self):  # T-5484
        drv = os.path.join(self.d, "lib", "mod_b.py")
        for sub in (("pull", "-q", "nope"), ("revert", "--no-edit", "nope"), ("stash", "apply", "nope"),
                    ("checkout", "-m", "nope"), ("merge-tree", "nope", "nope")):
            with self.subTest(sub):
                got = self.driven(f"python3 -I {drv} %O %A %B", sub)
                self.assertIn("lib/mod_b.py", got, "the driver script is read at the merge")
                self.assertNotIn("*", got)

    def test_a_read_only_git_command_reads_no_driver(self):  # T-5484
        drv = os.path.join(self.d, "lib", "mod_b.py")
        for sub in (("status",), ("log", "-1"), ("ls-files",), ("show", "HEAD")):
            with self.subTest(sub):
                self.assertNotIn("lib/mod_b.py", self.driven(f"python3 -I {drv} %O %A %B", sub))

    def test_a_merge_driver_that_is_not_a_python_script_is_the_whole_tree(self):  # T-5484
        drv = os.path.join(self.d, "lib", "mod_b.py")
        prog = os.path.join(self.d, "bin", "pytool")  # a python script run as a program: its shebang names python
        for driver in (f"env python3 -I {drv} %O %A %B", f"sh -c 'python3 -I {drv} %O %A %B'", f"{prog} %O %A %B"):
            with self.subTest(driver):
                self.assertIn("*", self.driven(driver), "a driver that is not a known quiet program")
        self.assertNotIn("*", self.driven("true %O %A %B"), "a known quiet program reads nothing judged")

    def test_a_merge_driver_in_either_section_spelling_is_judged(self):  # T-5484
        drv = os.path.join(self.d, "lib", "mod_b.py")
        text = (f"[merge.sampo-map]\n\tdriver = python3 -I {drv} %O %A %B\n"
                f'[Merge "other"]\n\tdriver = python3 -I {drv} %O %A %B\n')
        got = self.in_config(text)
        self.assertIn("lib/mod_b.py", got, "git reads [merge.x] and any-case [merge \"x\"] alike")
        self.assertNotIn("*", got)

    def test_an_include_in_the_config_a_merge_reads_is_the_whole_tree(self):  # T-5484
        for section in ("[include]\n\tpath = /nonexistent\n", '[includeIf "gitdir:/nonexistent/"]\n\tpath = /nonexistent\n'):
            with self.subTest(section):
                self.assertIn("*", self.in_config(section), "an included file is not followed")

    def test_a_git_that_reads_its_config_from_the_environment_is_the_whole_tree(self):  # T-5484
        for name in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG"):
            with self.subTest(name):
                got = self.record("subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True,"
                                  f" env=dict(os.environ, {name}='/dev/null'))\n")
                self.assertIn("*", got, "a config the environment names is not read")

    def test_the_global_config_of_a_merge_names_its_driver_script(self):  # T-5484
        drv = os.path.join(self.d, "lib", "mod_b.py")
        text = f'[merge "sampo-map"]\n\tdriver = python3 -I {drv} %O %A %B\n'
        got = self.record("h = tempfile.mkdtemp()\nwith open(os.path.join(h, '.gitconfig'), 'w') as f:\n"
                          f"    f.write({text!r})\n"
                          "t = tempfile.mkdtemp()\nenv = dict(os.environ, HOME=h)\n"
                          "subprocess.run(['git', 'init', '-q', t], check=True, env=env)\n"
                          "subprocess.run(['git', '-C', t, 'merge', '-q', '--no-edit', 'nope'], capture_output=True, env=env)\n")
        self.assertIn("lib/mod_b.py", got, "the driver ~/.gitconfig names runs at the merge")
        self.assertNotIn("*", got)

    def test_a_merge_in_a_worktree_reads_the_driver_of_the_repo_it_is_a_worktree_of(self):  # T-5484
        drv = os.path.join(self.d, "lib", "mod_b.py")
        got = self.record("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                          "subprocess.run(['git', '-C', t, '-c', 'user.email=t@example.com', '-c', 'user.name=t', 'commit',"
                          " '-q', '--allow-empty', '-m', 'x'], check=True)\n"
                          f"subprocess.run(['git', '-C', t, 'config', 'merge.sampo-map.driver', 'python3 -I {drv} %O %A %B'],"
                          " check=True)\n"
                          "wt = t + '-wt'\nsubprocess.run(['git', '-C', t, 'worktree', 'add', '-q', wt], check=True)\n"
                          "subprocess.run(['git', '-C', wt, 'merge', '-q', '--no-edit', 'nope'], capture_output=True)\n")
        self.assertIn("lib/mod_b.py", got, "a worktree's merge runs the driver its repo's config names")
        self.assertNotIn("*", got)

    def assertBounded(self, code, keys=()):
        got = self.record(code + "\n")
        self.assertNotIn("*", got)
        self.assertEqual({p for p in got if p[:1] == "\0"}, set(keys))

    def test_probe_owns_its_git_options_while_an_explicit_override_remains_unbounded(self):
        with mock.patch.dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1"):
            self.assertBounded("subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True)")
            got = self.record("subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, "
                              "env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull))\n")
            self.assertIn("*", got)

    def test_git_asked_where_the_repo_is_its_branch_or_a_file_at_head_keys_on_that_alone(self):  # T-3691
        for args, keys in (("'-c', 'core.quotePath=false', '-C', os.getcwd(), 'rev-parse', '--path-format=absolute',"
                            " '--git-common-dir'", ()),
                           ("'rev-parse', '--show-toplevel'", ()),
                           ("'--no-pager', 'rev-parse', '-q', '--is-inside-work-tree', '--show-prefix'", ()),
                           ("'-C', 'lib', 'remote', 'get-url', 'origin'", ()),  # .git/config: '*' never held it
                           ("'-C', '.', 'rev-parse', '--abbrev-ref', 'HEAD'", ("\0ref:HEAD",)),
                           ("'rev-parse', '--symbolic-full-name', 'HEAD'", ("\0ref:HEAD",)),
                           ("'symbolic-ref', '--short', 'refs/remotes/origin/HEAD'", ("\0ref:refs/remotes/origin/HEAD",)),
                           ("'symbolic-ref', '-q', 'HEAD'", ("\0ref:HEAD",)),
                           ("'show', 'HEAD:lib/mod_a.py'", ("\0HEAD:lib/mod_a.py",)),
                           ("'-C', 'lib', 'show', 'HEAD:lib/mod_a.py'", ("\0HEAD:lib/mod_a.py",)),
                           ("'rev-parse', '--verify', 'HEAD'", ("\0HEAD",)),
                           ("'rev-parse', 'HEAD'", ("\0HEAD",))):
            with self.subTest(args):
                self.assertBounded(f"subprocess.run(['git', {args}], capture_output=True)", keys)

    def test_git_reading_more_or_another_way_is_still_the_whole_tree(self):  # T-3691: never lose a needed rerun
        for args in ("'status'", "'-C', 'lib', 'log'", "'ls-files'", "'--git-dir=.git', 'rev-parse', '--abbrev-ref', 'HEAD'",
                     "'--work-tree', '.', 'rev-parse', 'HEAD'", "'-c', 'core.abbrev=12', 'rev-parse', '--abbrev-ref', 'HEAD'",
                     "'--namespace', 'x', 'rev-parse', '--abbrev-ref', 'HEAD'", "'--paginate', 'show', 'HEAD:data.txt'",
                     "'show', 'HEAD:../x'", "'show', 'HEAD~1:lib/mod_a.py'", "'show', 'HEAD:./lib/mod_a.py'",
                     "'show', 'HEAD:lib//mod_a.py'", "'show', 'HEAD:lib/'", "'show', '--stat', 'HEAD:lib/mod_a.py'",
                     "'show', 'HEAD:lib/mod_a.py', 'HEAD:data.txt'", "'show', 'HEAD'", "'show', 'main:data.txt'",
                     "'rev-parse', '--short', 'HEAD'", "'rev-parse', 'HEAD~1'", "'rev-parse', '--abbrev-ref', 'main'",
                     "'rev-parse', '--abbrev-ref', 'HEAD', 'HEAD'", "'-C', '.git', 'rev-parse', '--abbrev-ref', 'HEAD'",
                     "'symbolic-ref', '-d', 'refs/remotes/origin/HEAD'", "'symbolic-ref', 'refs/remotes/a/b/HEAD'",
                     "'symbolic-ref', 'HEAD', 'refs/heads/main'", "'remote', '-v'", "'remote', 'get-url', '--all', 'origin'"):
            with self.subTest(args):
                self.assertLessEqual({"*", run.GIT_STATE},
                                     self.record(f"subprocess.run(['git', {args}], capture_output=True)\n"))
        for code in ("subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True,"
                     " env=dict(os.environ, GIT_DIR='.git'))",
                     "subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True,"
                     " env=dict(os.environ, GIT_CONFIG_PARAMETERS=\"'core.abbrev'='12'\"))",
                     "subprocess.run(['git', '-C', 'nowhere', 'rev-parse', 'HEAD'], capture_output=True)"):
            with self.subTest(code):
                self.assertLessEqual({"*", run.GIT_STATE}, self.record(code + "\n"))

    @staticmethod
    def harden_git():
        lib = os.path.realpath(os.path.join(run.HERE, "..", "lib"))
        if lib not in sys.path:
            sys.path.insert(0, lib)
        from sampo import core
        return list(core.HARDEN_GIT)

    def test_a_git_with_only_the_program_disabling_options_of_harden_git_keys_on_its_reads(self):  # T-10675
        harden = self.harden_git()
        for args, keys in (("'rev-parse', '--abbrev-ref', 'HEAD'", ("\0ref:HEAD",)),
                           ("'show', 'HEAD:lib/mod_a.py'", ("\0HEAD:lib/mod_a.py",)),
                           ("'-C', 'lib', 'rev-parse', '--verify', 'HEAD'", ("\0HEAD",)),
                           ("'--no-pager', 'rev-parse', '--show-toplevel'", ())):
            with self.subTest(args):
                self.assertBounded(f"subprocess.run(['git', *{harden!r}, {args}], capture_output=True)", keys)

    def test_a_git_option_that_names_a_program_or_a_driver_script_is_still_the_whole_tree(self):  # T-10675
        harden = self.harden_git()
        for opt in ("merge.x.driver=script", "core.pager=./x", "core.fsmonitor=./hook", "core.pager=cat; ./x",
                    "core.pager=catx", "core.fsmonitor=FALSE", "diff.external=./d", "core.hookspath=./h",
                    "core.editor=true ", "core.sshCommand=./ssh"):
            with self.subTest(opt):
                got = self.record(f"subprocess.run(['git', *{harden!r}, '-c', {opt!r}, 'rev-parse', '--abbrev-ref',"
                                  " 'HEAD'], capture_output=True)\n")
                self.assertLessEqual({"*", run.GIT_STATE}, got)

    def test_every_harden_git_option_is_one_runcover_calls_harmless_or_is_named_left_out(self):  # T-10675
        harden = self.harden_git()
        pairs = [harden[i + 1] for i in range(0, len(harden), 2)]
        self.assertTrue(all(harden[i] == "-c" for i in range(0, len(harden), 2)))
        self.assertEqual([p for p in pairs if p not in runcover.HARMLESS_EXACT and p not in runcover.HARMLESS_LEFT_OUT], [],
                         "a new HARDEN_GIT option is judged harmless in runcover.HARMLESS_EXACT, or named in HARMLESS_LEFT_OUT")
        self.assertFalse(set(runcover.HARMLESS_EXACT) & set(runcover.HARMLESS_LEFT_OUT))

    def test_the_driver_options_core_driver_args_adds_are_harmless_too_and_a_driver_script_is_not(self):  # T-10675
        lib = os.path.realpath(os.path.join(run.HERE, "..", "lib"))
        if lib not in sys.path:
            sys.path.insert(0, lib)
        from sampo import core
        repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, repo, True)
        subprocess.run(["git", "init", "-q", repo], check=True)
        for key in ("filter.lfs.clean", "filter.lfs.smudge", "diff.pdf.textconv", "merge.mine.driver", "hook.pre.command"):
            subprocess.run(["git", "-C", repo, "config", key, "./script %f"], check=True)
        args = core.driver_args(repo)
        self.assertIsNotNone(args)
        values = [args[i + 1] for i in range(0, len(args), 2)]
        self.assertTrue(any(v.startswith("filter.lfs.") for v in values))
        self.assertIn(f"merge.mine.driver={core.GIT_TEXT_MERGE}", values)
        harmless = [v for v in values if v in runcover.HARMLESS_EXACT or runcover.DISABLED_DRIVER.fullmatch(v)]
        self.assertEqual([v for v in values if v not in harmless], [], "driver_args adds a -c runcover judges a program")
        self.assertBounded(f"subprocess.run(['git', *{list(args)!r}, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True)",
                           ("\0ref:HEAD",))
        for v in ("merge.mine.driver=./script", "filter.x.clean=./c", "diff.x.textconv=cat", "hook.x.enabled=true",
                  "filter.x.required=true", "merge.x.driver=true; ./y"):
            with self.subTest(v):
                self.assertIsNone(runcover.DISABLED_DRIVER.fullmatch(v))

    def test_a_repo_the_test_built_in_its_temp_folder_reads_nothing_of_the_tree(self):  # T-5484
        base = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, base, True)
        tmp = os.path.join(base, "fmtest-5484-run")  # the class child's folder: the rule trusts only this shape
        os.makedirs(tmp)
        for code in ("t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                     "subprocess.run(['git', '-C', t, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True)",
                     "t = tempfile.mkdtemp()\nsubprocess.run(['git', 'init', '-q', t], check=True)\nos.symlink(t, 'lnk')\n"
                     "subprocess.run(['git', '-C', 'lnk', 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True)"):
            with self.subTest(code):
                self.assertNotIn("*", self.record(code + "\n", tmp=tmp))
        # the same symlinked repo in a temp folder that is not a class child's: the whole tree (the name is the rule)
        other = os.path.join(base, "plain")
        os.makedirs(other)
        link = os.path.join(self.d, "lnk2")
        self.addCleanup(lambda: os.path.lexists(link) and os.unlink(link))
        code = (f"t = {os.path.join(other, 'r')!r}\nsubprocess.run(['git', 'init', '-q', t], check=True)\n"
                "os.symlink(t, 'lnk2')\n"
                "subprocess.run(['git', '-C', 'lnk2', 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True)")
        with self.subTest("a repo outside any fmtest- folder"):
            self.assertIn("*", self.record(code + "\n", tmp=other))

    def test_a_browser_a_helper_drives_counts_by_the_pages_it_is_sent(self):  # T-3691: helpers.headless_chrome's probe
        b = f"t = os.path.join(tempfile.mkdtemp(), 'chromium')\nos.symlink({TRUE!r}, t)\nimport helpers\n"
        for url in ("'about:blank'", "'http://127.0.0.1:1/'", "'HTTPS://example.test/'", "'data:text/html,hi'"):
            with self.subTest(url):
                self.assertNotIn("*", self.record(b + f"helpers.devtools(t, {url})\n"))
        for url in ("'file://' + os.path.abspath('data.txt')", "'data.txt'", "'FILE:///x'", "'chrome://version'",
                    "'file://' + tempfile.mkdtemp() + '/x.html'"):  # a page outside the repo loads the repo's files
            with self.subTest(url):
                self.assertIn("*", self.record(b + f"helpers.devtools(t, {url})\n"))
        self.assertIn("*", self.record(b + "subprocess.run([t, '--headless', '--remote-debugging-pipe', 'about:blank'])\n"),
                      "a browser no helper told the recorder about")

    def test_the_browser_drivers_tell_each_page_they_load(self):  # T-3691: what lets their browser be followed
        import helpers
        from sampo import shot
        for name, fn in (("helpers.py", helpers.devtools), ("shot.py", shot.Browser.__init__)):
            self.assertIn((name, fn.__qualname__), runcover.DRIVERS)
            self.assertIn("os.posix_spawn(", inspect.getsource(fn), "the frame the recorder knows the browser by")
        self.assertIn('sys.audit("sampo.page", params["url"])', inspect.getsource(helpers.devtools))
        r, w = os.pipe()
        self.addCleanup(os.close, r)
        self.addCleanup(os.close, w)
        with mock.patch.object(sys, "audit") as audit:
            shot.Browser.send(types.SimpleNamespace(n=0, feed=w), "Page.navigate", "s", url="file:///x.html")
            shot.Browser.send(types.SimpleNamespace(n=0, feed=w), "Page.enable", "s")
        audit.assert_called_once_with("sampo.page", "file:///x.html")

    def test_a_quiet_program_s_name_on_a_script_is_judged_as_any_program(self):  # T-3691: a stub reads what it likes
        self.assertIn("*", self.record("t = os.path.join(tempfile.mkdtemp(), 'cat')\nwith open(t, 'w') as f:\n"
                                       "    f.write('#!/bin/sh\\nexec /bin/cat data.txt\\n')\nos.chmod(t, 0o755)\n"
                                       "subprocess.run([t], check=True, capture_output=True)\n"))


def fake_classes(cids, tests=1, matched=None):
    """run.classes for main(): each class has `tests` tests, of which `matched` (default all) match the names."""
    def classes(patterns, k, hit, names, ids, parts, whole, picked):
        for cid in cids:
            for i in range(tests):
                ids.append(f"{cid}.test_{i}")
                if i < (tests if matched is None else matched):
                    parts.setdefault(cid, []).append(f"{cid}.test_{i}")
                    picked.append(ids[-1])
        hit.update(names)
        return list(cids)
    return classes


class Main(unittest.TestCase):
    """main() with the classes, the tree and runs faked: what it runs, skips, records and says. Class X reads x.py."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)
        env = mock.patch.dict(os.environ, outer(XDG_CACHE_HOME=self.d, XDG_RUNTIME_DIR=self.d,
                                                FM_TEST_TIMES=os.path.join(self.d, "t.json")),
                              clear=True)
        env.start()
        self.addCleanup(env.stop)
        for key in (run.SUITE_ENV, "FOREMAN_NO_SUITE_SLOT"):
            os.environ.pop(key, None)
        cover = mock.patch.object(run, "cover_python", return_value=None)  # no venv; sys.executable stays
        cover.start()
        self.addCleanup(cover.stop)
        self.blobs, self.git_dir = {"a.py": "ka", "b.py": "kb", "c.py": "kc", "other.py": "ko"}, "/repo"
        self.fail_ids, self.late, self.skips, self.during, self.blind = set(), set(), set(), {}, set()
        self.once = {}  # T-4274: class -> how many more times it fails before it passes (a flake)
        self.ends = []
        self.lane, self.asked = False, []  # T-5588: whether run.py is in a lane's worktree (the sample is off there)

    def main(self, *argv, cids=("test_m.A", "test_m.B"), tests=1, matched=None, sample=0.5):
        ran, err = [], io.StringIO()

        self.local_leaders = []
        def run_one(c, *a, est=None, local_lead=False):
            if run.ENDED:
                return c, 1, run.NOT_STARTED, 0, 0.0
            if local_lead:
                self.local_leaders.append(c)
            ran.append(c)
            self.ends.append(a[2])
            n = (tests if matched is None else matched) if c.count(".") == 1 else 1
            if c.split(".")[1] not in self.blind:
                run.COVERED[c] = f"f /repo/{c.split('.')[1].lower()}.py\n"
            self.blobs.update(self.during.pop(c, {}))  # a file edited while the class runs
            getattr(self, "after", lambda c: None)(c)
            if c in self.late:
                return c, 1, run.NOT_STARTED, 0, 0.0
            if c in self.skips:
                return c, 0, f"\nRan {n} tests in 0.0s\n\nOK (skipped=1)\n", n, 0.0
            if self.once.get(c):
                self.once[c] -= 1
                return c, 1, "boom", n, 0.0
            return c, int(c in self.fail_ids), "boom" if c in self.fail_ids else "", n, 0.0
        rnd = sample if callable(sample) else (lambda: sample)
        fake = fake_classes(list(cids), tests, matched)

        def classes(*a):  # T-5588: the names the run asked for, as run.classes gets them
            self.asked = list(a[3])
            return fake(*a)
        with mock.patch.object(run, "classes", classes), \
                mock.patch.object(run, "in_lane", lambda: self.lane), \
                mock.patch.object(run, "run_one", run_one), \
                mock.patch.object(run, "tree", lambda: ("/repo", dict(self.blobs), self.git_dir)), \
                mock.patch.object(run.random, "random", rnd), mock.patch.object(run, "watch_parent"), \
                mock.patch.object(sys, "argv", ["run.py", *argv]), contextlib.redirect_stderr(err):
            code = run.main()
        return code, ran, err.getvalue()

    def cache(self):
        p = run.cache_path(self.git_dir)
        return run.load_cache(p)[1] if os.path.exists(p) else None

    def test_partial_discovery_only_counts_selected_ids(self):
        ids, picked, parts = [], [], {}
        discover = fake_classes(["test_m.A", "test_m.B"], tests=3, matched=1)
        discover(["test*.py"], [], set(), ["test_m"], ids, parts, set(), picked)
        self.assertEqual(len(ids), 6)
        self.assertEqual(picked, ["test_m.A.test_0", "test_m.B.test_0"])

    def test_the_simulated_outer_run_has_its_own_cpu_and_suite_locks(self):
        # The parent full suite holds its machine lock while this test runs.
        # A fake full run taking that same lock would wait for its own parent.
        self.assertEqual(os.path.commonpath([self.d, run.slot_path()]), self.d)
        self.assertFalse(run._env(run.SLOT_ENV))
        self.assertFalse(run._env(run.SUITE_ENV))

    def test_worker_pool_gets_the_nested_runners_scratch_floor_without_changing_selection(self):
        names = ["test_m.A", "test_m.B"]
        pool = mock.Mock(first=False)
        pool.capacity.return_value = 1
        pool.summary.return_value = ""
        module = type(sys)("test_m")

        class Nested(EndToEnd):
            """reruns: the end-to-end tests under the nested runner's scratch floor, which is what this one checks."""
            NEEDS_BWRAP = True

        module.A = Nested  # runs a second copy of run.py
        module.B = Main
        with mock.patch.dict(sys.modules, test_m=module), \
                mock.patch.object(run, "_wants_pool", return_value=True), \
                mock.patch.object(run.sampo_helper(), "workers", return_value=mock.Mock(open_pool=lambda *a, **kw: pool)), \
                mock.patch.object(run, "WORKER_POOL", []), mock.patch.object(run, "WORKER_GATE", []), \
                mock.patch.object(run, "ENDED", []):
            code, ran, err = self.main("-j", "2", "test_m", cids=names)
        self.assertEqual(code, 0, err)
        self.assertCountEqual(ran, names)
        self.assertEqual(pool.scratch_kb, {"test_m.A": (run.DISK_FLOOR_GB * 10**9 + 1023) // 1024})
        self.assertEqual(pool.fixture_needs, {"test_m.A": {"bwrap"}})

    def test_early_witness_is_repeated_here_before_other_jobs_can_take_worker_leases(self):
        names = [f"test_m.{ch}" for ch in "ABCDEFGH"]
        first = names[-1]
        pool = mock.Mock(first=False)
        pool.capacity.return_value = 3
        pool.summary.return_value = ""
        self.fail_ids = {first}
        with mock.patch.dict(os.environ, FM_RUN_STOP_ON_RED="1", FM_RUN_PROOF_FIRST=first), \
                mock.patch.object(run, "_wants_pool", return_value=True), \
                mock.patch.object(run.sampo_helper(), "workers", return_value=mock.Mock(open_pool=lambda *a, **kw: pool)), \
                mock.patch.object(run, "WORKER_POOL", []), mock.patch.object(run, "WORKER_GATE", []), \
                mock.patch.object(run, "ENDED", []):
            code, ran, err = self.main("-j", "2", "test_m", cids=names)
        self.assertEqual(code, 143, err)
        self.assertEqual(ran, [first, first])
        self.assertEqual(self.local_leaders, ran)
        self.assertIn("failed twice", err)
        pool.close.assert_called_once()

    def test_a_stale_reader_record_can_change_only_the_order_of_reversals(self):
        unit = "b.py::f"
        a, b, c = names = ("test_m.A", "test_m.B", "test_m.C")
        for stop, first, expected in (("0", "", [a, c, b]), ("1", "", [b, a, c]), ("1", c, [c, b, a])):
            # Keep the old input names but make every digest a miss.
            rows = {b: [["expired", 1, [unit]]]}
            with self.subTest(stop=stop, first=first), \
                    mock.patch.dict(os.environ, FM_RUN_STOP_ON_RED=stop, FM_RUN_PROOF_UNIT=unit, FM_RUN_PROOF_FIRST=first), \
                    mock.patch.object(run, "load_cache", return_value=(0, rows)), \
                    mock.patch.object(run, "load_times", return_value={a: 3, b: 1, c: 2}):
                code, ran, err = self.main("-j", "1", "test_m", cids=names)
                self.assertEqual(code, 0, err)
                self.assertEqual(ran, expected)

    def test_last_summary_save_waits_for_background_join_writes(self):
        self.main("test_m")
        self.blobs["a.py"] = "changed"
        events, close = [], run.Joins.close

        def drain(joins):
            close(joins)
            events.append("drain")

        with mock.patch.dict(os.environ, SAMPO_NO_JOIN="0", FOREMAN_NO_JOIN="0"), \
                mock.patch.object(run.Joins, "close", drain), \
                mock.patch.object(run.UnitMemo, "save", lambda memo: events.append("save")):
            self.main("test_m")
        self.assertEqual(events[-2:], ["drain", "save"])

    @unittest.skipUnless(run.fcntl, "shared slot locks")
    def test_wide_local_run_queues_only_as_many_jobs_as_can_take_slots(self):
        # Four local workers used to wait behind the same run's three ordinary
        # slots. The fourth slot is reserved for small runs.
        cases = tuple(f"test_m.C{i}" for i in range(10))
        pool = run.concurrent.futures.ThreadPoolExecutor
        for reserve, n, want in (("1", 4, 3), ("1", 8, 6), ("0", 4, 4), ("1", 0, 8)):
            with self.subTest(n=n, reserve=reserve), \
                    mock.patch.dict(os.environ, SAMPO_SLOT_RESERVE=reserve, SAMPO_SLOTS=str(n)), \
                    mock.patch.object(run.concurrent.futures, "ThreadPoolExecutor", wraps=pool) as start, \
                    mock.patch.object(run, "_wants_pool", return_value=False):
                self.blobs["a.py"] += "1"
                _, ran, _ = self.main("-j", "8", cids=cases, sample=0.0)
                self.assertCountEqual(ran, cases)
                self.assertEqual(start.call_args.args[0], want)
                self.assertEqual(run._whole_cost(cases, {}, 8, discovered=True)["slots"], want)

    def test_admission_observes_the_same_priority_and_reserve_as_the_selected_jobs(self):
        for names, low, origin, narrow in [
            (["test_a", "test_b", "test_c"], False, "builder", True),
            (["test_a", "test_b", "test_c"], True, "verify", True),
            (["test_a", "test_b", "test_c"], False, "land", True),
            (["test_%s" % i for i in range(7)], False, "builder", False),
        ]:
            with self.subTest(names=names, low=low, origin=origin):
                before = []
                def slot(**kw):
                    before.append((kw, run.is_land()))
                    return contextlib.nullcontext()
                with mock.patch.object(run, "cpu_slot", slot), mock.patch.object(run, "_suite_run"), \
                        mock.patch.object(run, "watch_parent"), mock.patch.dict(run._ORIGIN, v="builder"), \
                        mock.patch.dict(os.environ, {run.LOW_ENV: str(int(low)), run.ORIGIN_ENV: origin}):
                    run._suite(run.parse(names + ["--deadline", "20"]))
                self.assertEqual(before, [({"small": False, "wait": 10, "low": low, "narrow": narrow}, origin == "land")])

    def test_initial_slot_wait_consumes_the_caller_deadline_and_is_recorded(self):
        for names, lock in ((("test_m",), "cpu_slot"), ((), "suite_slot")):
            with self.subTest(lock=lock):
                clock = mock.Mock(wraps=time)
                now = [1000.0]
                clock.time.side_effect = clock.monotonic.side_effect = lambda: now[0]

                @contextlib.contextmanager
                def wait(*a, **kw):
                    now[0] += 7
                    yield

                self.ends.clear()
                with mock.patch.object(run, "time", clock), mock.patch.object(run, lock, wait), \
                        mock.patch.object(run, "_where", return_value=("/repo", self.git_dir)), \
                        mock.patch.object(run, "record_run") as record:
                    code, ran, err = self.main(*names, "--deadline", "20", sample=0)
                self.assertEqual(code, 0, err)
                self.assertEqual(self.ends, [1020.0, 1020.0])
                row = record.call_args.args[1]
                self.assertEqual((row["started"], row["seconds"], row["admission_s"], row["waited_wall_s"]),
                                 (1000.0, 7.0, 7.0, 7.0))
                self.assertIn("waited 7 s of 7 s wall", err)

    def test_a_named_rerun_skips_the_classes_green_at_the_same_code(self):
        code, ran, _ = self.main("test_m")
        self.assertEqual((code, sorted(ran)), (0, ["test_m.A", "test_m.B"]))
        code, ran, err = self.main("test_m")
        self.assertEqual((code, ran), (0, []), err)
        self.assertIn("skipped 2 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them", err)
        self.assertRegex(err, r"\nRan 0 tests in [\d.]+s \(0 jobs, [^\n]*\); 2 more green in the cache\n")
        self.assertEqual(err.strip().splitlines()[-1], "OK")
        lib = os.path.join(os.path.dirname(run.HERE), "lib")
        if lib not in sys.path:
            sys.path.insert(0, lib)
        from sampo import core
        self.assertEqual(core.judged(0, err)[0], 0, "a fully cached run is evidence, not a run of no tests")
        self.assertTrue(core.passed_summary(err))
        self.assertEqual(core.judged(0, "Ran 0 tests in 0.000s\n\nOK\n")[0], 5, "a run of nothing still proves nothing")

    def test_a_class_id_run_reads_and_writes_the_cache_for_that_class_alone(self):  # T-5588
        code, ran, _ = self.main("test_m::A", cids=("test_m.A",))
        self.assertEqual((code, ran, self.asked), (0, ["test_m.A"], ["test_m.A."]))
        self.assertEqual(sorted(self.cache()), ["test_m.A"], "written: the class ran whole")
        code, ran, err = self.main("test_m::A", cids=("test_m.A",))
        self.assertEqual((code, ran), (0, []), err)
        self.assertIn("skipped 1 classes green at the same code", err)
        self.blobs["a.py"] = "ka2"  # what the class read changed: it runs again
        self.assertEqual(self.main("test_m::A", cids=("test_m.A",))[1], ["test_m.A"])

    def test_a_lane_run_skips_the_resample_of_cache_hits_and_the_full_gate_and_a_checkout_keep_it(self):  # T-5588
        self.main("test_m")
        self.lane = True
        code, ran, err = self.main("test_m", sample=0.0)  # every hit drawn, were the sample on
        self.assertEqual((code, ran), (0, []), err)
        with mock.patch.dict(os.environ, {"SAMPO_CACHE_FULL": "1"}):  # the post-merge verify, from a lane's folder too
            self.assertEqual(sorted(self.main(sample=0.0)[1]), ["test_m.A", "test_m.B"])
        self.lane = False
        self.assertEqual(sorted(self.main("test_m", sample=0.0)[1]), ["test_m.A", "test_m.B"])

    def test_a_partly_cached_run_counts_ran_and_cached_apart(self):
        self.main("test_m")
        draws = iter([0.05, 0.9])  # A drawn, B cached
        _, ran, err = self.main("test_m", sample=lambda: next(draws))
        self.assertEqual(ran, ["test_m.A"])
        self.assertRegex(err, r"\nRan 1 tests in [\d.]+s \(1 jobs, [^\n]*\); 1 more green in the cache\n")

    def test_a_change_to_a_file_a_class_read_reruns_only_that_class(self):
        self.main("test_m")
        self.blobs["b.py"] = "kb2"
        _, ran, err = self.main("test_m")
        self.assertEqual(ran, ["test_m.B"])
        self.assertIn("skipped 1 classes", err)

    def test_a_change_no_class_read_reruns_none(self):
        self.main("test_m")
        self.blobs.update({"other.py": "ko2", "new.py": "kn"})
        self.assertEqual(self.main("test_m")[1], [])

    def test_a_new_or_renamed_class_and_one_nothing_was_recorded_for_run(self):
        self.blind = {"B"}
        self.main("test_m")
        _, ran, _ = self.main("test_m", cids=("test_m.A", "test_m.B", "test_n.C"))
        self.assertEqual(sorted(ran), ["test_m.B", "test_n.C"])
        self.assertEqual(sorted(self.cache()), ["test_m.A", "test_n.C"])

    def test_the_switch_the_full_gate_k_and_a_nested_run_never_skip(self):
        self.main("test_m")
        for argv, env in ((["test_m"], {"FOREMAN_NO_TEST_CACHE": "1"}), (["test_m"], {"SAMPO_NO_TEST_CACHE": "1"}),
                          ([], {}), (["test_m", "-k", "test_0"], {}), (["test_m"], {"FOREMAN_SLOT": "3"})):
            with self.subTest(argv=argv, env=env), mock.patch.dict(os.environ, env):
                code, ran, err = self.main(*argv)
                self.assertEqual((code, sorted(ran)), (0, ["test_m.A", "test_m.B"]), err)
                self.assertNotIn("skipped", err)

    def test_the_post_merge_opt_in_lets_a_full_run_skip_and_reaches_no_child(self):  # T-3638
        self.main()  # a plain full run records
        code, ran, err = self.main()
        self.assertEqual((code, sorted(ran)), (0, ["test_m.A", "test_m.B"]), "a plain full run never skips")
        with mock.patch.dict(os.environ, {"SAMPO_CACHE_FULL": "1"}):
            code, ran, err = self.main()
            self.assertEqual((code, ran), (0, []), err)
            self.assertNotIn("SAMPO_CACHE_FULL", os.environ, "children must not inherit the opt-in")
            self.assertNotIn("FOREMAN_CACHE_FULL", os.environ)
        with mock.patch.dict(os.environ, {"SAMPO_CACHE_FULL": "0"}):  # review: "0" is off, as for NO_CACHE
            code, ran, err = self.main()
            self.assertEqual((code, sorted(ran)), (0, ["test_m.A", "test_m.B"]), err)

    def test_the_full_gate_records_for_the_next_named_run(self):
        self.main()
        self.assertEqual([r[1:3] for r in self.cache()["test_m.A"]], [[1, ["a.py"]]])  # r[4] is the trunk's pin
        _, ran, _ = self.main("test_m")
        self.assertEqual(ran, [])

    def test_the_cache_is_the_shared_git_folder_s(self):
        self.git_dir = "/repo/.git"
        self.main("test_m")
        self.assertEqual(sorted(self.cache()), ["test_m.A", "test_m.B"])

    def test_each_class_keeps_its_last_three_codes(self):
        for v in ("1", "2", "3", "4", "5"):  # the trunk's pin is the newest (5); KEEP ordinary ones beside it (4, 3, 2)
            self.blobs["a.py"] = v
            self.main("test_m")
        recs = self.cache()["test_m.A"]
        self.assertEqual(len([r for r in recs if not run._pinned(r)]), run.KEEP, "the trunk's pin is kept beside them")
        self.blobs["a.py"] = "2"
        self.assertEqual(self.main("test_m")[1], [], "a lane's code beside main's: both still cached")
        self.blobs["a.py"] = "1"
        self.assertEqual(self.main("test_m")[1], ["test_m.A"], "the oldest was let go")

    def test_only_a_fully_run_green_class_is_recorded(self):
        self.fail_ids = {"test_m.B"}
        self.assertEqual(self.main("test_m")[0], 1)
        self.assertEqual(sorted(self.cache()), ["test_m.A"])
        shutil.rmtree(os.path.join(self.d, "sampo"))
        self.fail_ids = set()
        self.main("test_m", tests=3, matched=2)  # the names matched 2 of each class's 3 tests
        self.assertIsNone(self.cache())

    def test_a_class_whose_files_changed_during_the_run_is_not_recorded(self):
        self.during = {"test_m.A": {"a.py": "ka2"}}  # A's file edited while A ran: it ran the old or the new
        self.main("test_m")
        self.assertEqual(sorted(self.cache()), ["test_m.B"])

    def test_a_class_that_skipped_a_test_is_not_recorded(self):  # skipUnless(chrome): green here, maybe not elsewhere
        self.skips = {"test_m.A"}
        self.assertEqual(self.main("test_m")[0], 0)
        self.assertEqual(sorted(self.cache()), ["test_m.B"])

    def test_a_split_class_is_recorded_once_all_its_tests_passed(self):
        seed = {"test_m.A": 99}  # slow last time: one job per test
        with open(os.environ["FM_TEST_TIMES"], "w") as f:
            json.dump(seed, f)
        _, ran, _ = self.main("test_m", cids=("test_m.A",), tests=2)
        self.assertEqual(sorted(ran), ["test_m.A.test_0", "test_m.A.test_1"])
        self.assertEqual([r[1:3] for r in self.cache()["test_m.A"]], [[2, ["a.py"]]])  # r[4] is the trunk's pin

    def test_a_sampled_class_reruns_and_its_failure_drops_the_cache_and_runs_the_rest(self):
        self.main("test_m")
        _, ran, _ = self.main("test_m", sample=0.0)  # every cached class drawn
        self.assertEqual(sorted(ran), ["test_m.A", "test_m.B"])
        draws = iter([0.05, 0.9])  # A drawn, B skipped
        self.fail_ids = {"test_m.A"}
        code, ran, err = self.main("test_m", sample=lambda: next(draws))
        self.assertEqual(code, 1)
        self.assertEqual(ran, ["test_m.A", "test_m.A", "test_m.B"], "red twice: A reruns; B, skipped, runs too")
        self.assertIn("test_m.A failed though the cache had it green", err)
        self.assertIn("running the 1 classes it skipped", err)
        self.assertEqual(sorted(self.cache()), ["test_m.B"], "only the flaky class's record is dropped")

    def events(self):
        try:
            with open(run.events_path(run.cache_path(self.git_dir))) as f:
                return [json.loads(ln) for ln in f]
        except FileNotFoundError:
            return []

    def test_a_flake_of_a_sampled_class_keeps_the_cache_and_counts_green(self):
        # T-4274: one timing failure on a loaded host emptied the whole cache, so every check reran everything
        self.main("test_m")
        draws = iter([0.05, 0.9])  # A drawn, B skipped
        self.once = {"test_m.A": 1}
        code, ran, err = self.main("test_m", sample=lambda: next(draws))
        self.assertEqual((code, ran), (0, ["test_m.A", "test_m.A"]), err)
        self.assertRegex(err, r"test_m\.A failed once and passed again on code the cache has green \(load [\d.]+ per "
                              r"CPU\): a flake, the cache stands")
        self.assertNotIn("the cache is wrong", err)
        self.assertEqual(sorted(self.cache()), ["test_m.A", "test_m.B"])
        self.assertRegex(err, r"\nRan 1 tests in [\d.]+s \(1 jobs, [^\n]*\); 1 more green in the cache\n")
        self.assertEqual(err.strip().splitlines()[-1], "OK")

    def test_a_cached_run_names_recent_flakes_only_with_the_local_helper(self):
        run.note_event(run.cache_path(self.git_dir), "flake", "test_m.A")
        code, _, err = self.main("test_m")
        self.assertEqual(code, 0, err)
        self.assertIn("flaky in the last 7 days: test_m.A (1 flake, load ", err)
        self.assertEqual(err.strip().splitlines()[-1], "OK")
        with mock.patch.object(run, "sampo_helper", return_value=None):
            code, _, err = self.main("test_m")
            self.assertEqual(code, 0, err)
            self.assertNotIn("flaky in the last", err)

    def test_a_flake_whose_second_run_the_deadline_stopped_neither_drops_the_cache_nor_passes(self):
        self.main("test_m")
        self.once = {"test_m.A": 1}

        def late_after_first(c):  # the rerun finds the deadline passed
            if self.once.get(c) == 0:
                self.late.add(c)
        self.after = late_after_first
        code, ran, err = self.main("test_m", cids=("test_m.A",), sample=0.0)
        self.assertEqual(ran, ["test_m.A", "test_m.A"])
        self.assertNotEqual(code, 0, err)
        self.assertNotIn("the cache is wrong", err)
        self.assertEqual(sorted(self.cache()), ["test_m.A", "test_m.B"])

    def test_events_a_flake_and_a_drop_each_leave_a_line_with_the_class_and_the_load(self):
        self.main("test_m")
        self.once = {"test_m.A": 1}
        self.main("test_m", sample=0.0)
        self.fail_ids = {"test_m.B"}
        self.main("test_m", sample=0.0)
        got = self.events()
        self.assertEqual([(e["kind"], e["class"]) for e in got], [("flake", "test_m.A"), ("drop", "test_m.B")])
        self.assertTrue(all(isinstance(e["load"], float) and abs(e["at"] - time.time()) < 600 for e in got), got)
        self.assertEqual(os.stat(run.events_path(run.cache_path(self.git_dir))).st_mode & 0o777, 0o600)

    def test_events_an_invalid_or_torn_line_cannot_break_the_next_write(self):
        cache = run.cache_path(self.git_dir)
        path = run.events_path(cache)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(b"\xff\n{")
        run.note_event(cache, "flake", "test_m.A")
        run.note_event(cache, "drop", "test_m.B")
        with open(path, "rb") as f:
            events = [json.loads(line) for line in f.read().splitlines()[-2:]]
        self.assertEqual([(e["kind"], e["class"]) for e in events], [("flake", "test_m.A"), ("drop", "test_m.B")])

    def test_events_the_file_keeps_its_newest_lines_only(self):
        p = run.events_path(run.cache_path(self.git_dir))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with mock.patch.object(run, "EVENTS_KEEP", 5):
            for i in range(12):
                run.note_event(run.cache_path(self.git_dir), "flake", f"m.C{i}")
        got = self.events()
        self.assertLessEqual(len(got), 5)
        self.assertEqual(got[-1]["class"], "m.C11")

    def test_events_a_folder_that_can_not_be_written_never_fails_the_run(self):
        open(os.path.join(self.d, "file-not-dir"), "w").close()
        run.note_event(os.path.join(self.d, "file-not-dir", "x.json"), "flake", "m.A")
        self.assertTrue(os.path.isfile(os.path.join(self.d, "file-not-dir")))

    def test_a_sampled_class_the_deadline_stopped_keeps_the_cache(self):
        self.main("test_m")
        self.late = {"test_m.A"}
        code, _, err = self.main("test_m", sample=0.0)
        self.assertEqual(code, 124, err)
        self.assertNotIn("the cache is wrong", err)
        self.assertEqual(sorted(self.cache()), ["test_m.A", "test_m.B"])

    def test_a_corrupt_cache_is_ignored(self):
        p = run.cache_path("/repo")
        os.makedirs(os.path.dirname(p))
        with open(p, "w") as f:
            f.write("{not json")
        code, ran, _ = self.main("test_m")
        self.assertEqual((code, len(ran)), (0, 2))
        self.assertEqual(sorted(self.cache()), ["test_m.A", "test_m.B"])


def rec(key, n=1, paths=("x.py",)):
    return [key, n, list(paths)]


class MapCacheFootprint(unittest.TestCase):
    def test_selection_splits_each_shared_filename_once_with_the_same_function_and_star_coverage(self):
        lib = os.path.realpath(os.path.join(run.HERE, "..", "lib"))
        with mock.patch.object(sys, "path", [lib, *sys.path]):
            from sampo import map as smap
        with tempfile.TemporaryDirectory() as root:
            for name in ("test_a", "test_b"):
                with open(os.path.join(root, name + ".py"), "w"):
                    pass
            table = ["src.py", "src.py::f", "*", "test_a.py::foo", "test_b.py"]
            rows = {"test_a." + name: [["dig", 1, [0, 1, 3]]] for name in ("A", "B", "C")}
            rows["test_b.Child"] = [["dig", 1, [0, 2, 4]]]
            rows["test_b.NoRead"] = [["dig", 1, [0, 4]]]
            # An old record with no function keys is ignored. A process-level star
            # still counts even with no function key of its own.
            hits, details = {}, {}
            original = os.path.basename
            with mock.patch.object(smap, "_run_cache", return_value=(table, rows)), \
                    mock.patch.object(smap, "_diff_lines", return_value={}), \
                    mock.patch.object(smap.os.path, "basename", wraps=original) as split:
                files = smap.ran_tests(root, "base", "tip", ["src.py"], by_class=hits, detail=details)
            self.assertEqual(files, ["test_a.py", "test_b.py"])
            self.assertEqual(hits, {"test_a.py": {"A", "B", "C"}, "test_b.py": {"Child"}})
            self.assertEqual(details, {"src.py": 4, "src.py::f": 3})
            self.assertEqual(split.call_args_list.count(mock.call("test_a.py")), 1)

    def test_indexed_reader_packs_dependency_ids_without_dropping_versions_or_metadata(self):
        # Each class runs in its own interpreter, including when this file runs standalone.
        lib = os.path.realpath(os.path.join(run.HERE, "..", "lib"))
        with mock.patch.object(sys, "path", [lib, *sys.path]):
            from sampo import map as smap
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, {"XDG_CACHE_HOME": folder}), \
                mock.patch.object(smap.c, "_git", return_value=folder):
            cache = os.path.join(folder, "sampo", "run-cache")
            os.makedirs(cache)
            path = os.path.join(cache, hashlib.sha1(os.fsencode(os.path.realpath(folder))).hexdigest()[:16] + ".json")
            keys = ["a.py", "b.py::f", "*"] + [str(n) for n in range(66000)]
            ids = list(range(50000, 66000)) + [0, 1, 1]
            blob = json.dumps([["new", 2, ids, 4.2, True], ["old", 1, [2, 0]]]).encode()
            head = {"paths": keys, "index": {"test_x.X": [0, len(blob)]}}

            def write(body):
                with open(path, "wb") as f:
                    f.write(b"RUNCACHE 2\n" + json.dumps(head).encode() + b"\n" + body)

            write(blob)
            table, rows = smap._run_cache(folder)
            self.assertEqual(table, keys)
            newest, older = rows["test_x.X"]
            self.assertEqual(newest[:2] + newest[3:], ["new", 2, 4.2, True])
            self.assertEqual(list(newest[2]), ids)
            self.assertEqual(list(older[2]), [2, 0])
            self.assertLessEqual(sys.getsizeof(newest[2]), len(ids) * 5)
            write(blob[:-1])
            self.assertIsNone(smap._run_cache(folder))


class Store(unittest.TestCase):
    def test_a_named_update_decodes_only_its_rows_and_preserves_the_other_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "cache")
            records = {f"m.C{i}": rec(str(i), paths=["a.py", f"b{i}.py"]) for i in range(300)}
            run.save_cache(path, records, 0, trunk=True, why={"m.C2": "old"}, origins={"m.C1": "verify"})
            before = run.load_cache(path)[1]
            update = rec("new", 4, ["b1.py", "a.py"])
            with mock.patch.object(run, "_decode", wraps=run._decode) as decode:
                run.save_cache(path, {"m.C1": update}, 0, origins={"m.C1": "builder"})
                self.assertEqual(decode.call_count, 1)
            before["m.C1"] = run._merge(before["m.C1"], update)
            self.assertEqual(run.load_cache(path), (0, before))
            self.assertEqual(run.load_origins(path), {"m.C1": "builder"})
            self.assertEqual(run.load_why(path), {"m.C2": "old"})
            run.save_cache(path, {"m.C1": update}, 0, trunk=True)
            self.assertTrue(run._pinned(run.load_cache(path)[1]["m.C1"][0]))
            self.assertEqual(run.load_origins(path), {})
            run.save_cache(path, {"m.C3": rec("added", paths=["new.py"])}, 0)
            self.assertEqual(run.load_cache(path)[1]["m.C3"][0][2], ["new.py"])

    def test_stale_generation_cannot_replace_a_large_indexed_cache(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "cache")
            run.save_cache(path, {f"m.C{i}": rec(str(i)) for i in range(300)}, 0)
            with open(path, "rb") as f:
                before = f.read()
            run.save_cache(path, {"m.C1": rec("moved")}, 7)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), before)

    def test_the_path_is_per_repo_under_xdg_cache_home(self):
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": "/c"}):
            a, b = run.cache_path("/r/one"), run.cache_path("/r/two")
        self.assertTrue(a.startswith("/c/sampo/run-cache/") and a.endswith(".json"), a)
        self.assertNotEqual(a, b)

    def test_a_write_is_atomic_and_never_follows_a_planted_link(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "sub", "c.json")
            victim = os.path.join(d, "victim")
            with open(victim, "w") as f:
                f.write("mine")
            os.makedirs(os.path.dirname(p))
            os.symlink(victim, f"{p}.{os.getpid()}")
            old = os.path.join(d, "sub", "gone-lane.json")
            open(old, "w").close()
            os.utime(old, (1, 1))
            run.save_cache(p, {"m.C": rec("k")}, 0)
            with open(victim) as f:
                self.assertEqual(f.read(), "mine")
            self.assertEqual(run.load_cache(p), (0, {"m.C": [rec("k")]}))
            self.assertFalse(os.path.exists(old), "a repo's cache unused for weeks (a removed lane's) is pruned")

    def test_paths_are_stored_once_however_many_classes_read_them(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            run.save_cache(p, {"m.A": rec("ka", 1, ["a.py", "core.py"]), "m.B": rec("kb", 2, ["core.py"])}, 0)
            self.assertEqual(sorted(run._read_cache(p, [])[2]["paths"]), ["a.py", "core.py"])  # the header: stored once
            self.assertEqual(run.load_cache(p)[1], {"m.A": [rec("ka", 1, ["a.py", "core.py"])],
                                                    "m.B": [rec("kb", 2, ["core.py"])]})

    def test_saves_merge_and_a_drop_is_not_undone_by_a_save_that_read_before_it(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            gen, _ = run.load_cache(p)  # two runs read the cache
            run.save_cache(p, {"m.A": rec("ka")}, gen)
            run.save_cache(p, {"m.B": rec("kb")}, gen)
            self.assertEqual(run.load_cache(p), (gen, {"m.A": [rec("ka")], "m.B": [rec("kb")]}), "merged")
            run.save_cache(p, {"m.A": rec("ka2")}, gen)
            self.assertEqual(run.load_cache(p)[1]["m.A"], [rec("ka2"), rec("ka")], "the newest first")
            run.drop_cache(p)  # a third found it wrong
            run.save_cache(p, {"m.C": rec("kc")}, gen)  # a run that read it before the drop
            self.assertEqual(run.load_cache(p), (gen + 1, {}))
            run.save_cache(p, {"m.D": rec("kd")}, gen + 1)  # one that read it after
            self.assertEqual(run.load_cache(p)[1], {"m.D": [rec("kd")]})

    def test_t3502_keys_read_as_an_empty_cache(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            with open(p, "w") as f:
                json.dump({"gen": 2, "classes": {"m.A": ["k", 1]}}, f)
            self.assertEqual(run.load_cache(p), (0, {}))

    @unittest.skipUnless(run.fcntl, "no flock here")
    def test_a_save_waits_for_the_lock(self):
        import threading
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            fd = os.open(p + ".lock", os.O_RDWR | os.O_CREAT, 0o600)
            run.fcntl.flock(fd, run.fcntl.LOCK_EX)
            t = threading.Thread(target=run.save_cache, args=(p, {"m.A": rec("ka")}, 0))
            t.start()
            t.join(0.3)
            self.assertTrue(t.is_alive(), "blocked on the lock another run holds")
            self.assertFalse(os.path.exists(p))
            os.close(fd)
            t.join(10)
            self.assertEqual(run.load_cache(p)[1], {"m.A": [rec("ka")]})


ONE = ("import os, sys, unittest\nHERE = os.path.dirname(os.path.abspath(__file__))\n"
       "sys.path.insert(0, os.path.join(HERE, '..', 'lib'))\nimport mod_a\n"
       "class One(unittest.TestCase):\n    def test_a(self):\n"
       "        open(os.path.join(HERE, 'fixtures', 'data.txt')).read()\n")
TWO = ("import os, subprocess, sys, unittest\nLIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib')\n"
       "class Two(unittest.TestCase):\n    def test_a(self):\n"
       "        subprocess.run([sys.executable, os.path.join(LIB, 'tool.py')], cwd=LIB, check=True)\n"
       "    def test_b(self):\n        pass\n")


class EndToEnd(unittest.TestCase):
    """The real run.py and runcover.py in a scratch repo: a rerun skips; a change reruns the classes that read it,
    in a child process too; a helper beside run.py reruns all; a renamed test runs."""
    RUNS_TEST_RUNNER = True

    def repo(self, files, names):
        """A scratch repo holding files, run.py and runcover.py; go(*names) runs run.py there (names by default) and
        returns its stderr; stale() names the classes the cache would rerun now (no record matches the tree)."""
        top = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, top, True)
        d = os.path.join(top, "repo")
        tests = os.path.join(d, "plugin", "tests")
        os.makedirs(tests)
        for name in ("run.py", "runcover.py"):
            shutil.copy(os.path.join(run.HERE, name), os.path.join(tests, name))
        scratch(d, files)
        env = outer(XDG_CACHE_HOME=os.path.join(top, "cache"), FOREMAN_SLOTS="0", FM_TEST_TIMES=os.path.join(top, "t.json"))

        def go(*more):
            r = subprocess.run([sys.executable, os.path.join(tests, "run.py"), *(more or names)],
                               capture_output=True, text=True, timeout=300, env=env, cwd=d)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stderr

        def stale():
            with mock.patch.object(run, "HERE", tests), mock.patch.dict(os.environ, {"XDG_CACHE_HOME": env["XDG_CACHE_HOME"]}):
                got = run.tree()
                value = run.values(*got[:2])
                recs = run.load_cache(run.cache_path(got[2]))[1]
            return sorted(c for c, rs in recs.items() if not any(r[0] == run.digest(r[2], value) for r in rs))
        return d, go, stale

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other(self):  # T-3603
        use = "import os, sys, unittest\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))\n"
        d, go, stale = self.repo({
            "plugin/lib/mod_a.py": "A = 1\n\n\ndef used():\n    return 1\n\n\ndef unused():\n    return 2\n",
            "plugin/tests/test_one.py": use + "import mod_a\nclass One(unittest.TestCase):\n    def test_a(self):\n"
                                              "        self.assertTrue(mod_a.used())\n",
            "plugin/tests/test_two.py": use + "import mod_a\nclass Two(unittest.TestCase):\n    def test_a(self):\n"
                                              "        self.assertTrue(mod_a.A)\n",
            "plugin/tests/test_three.py": use + "class Three(unittest.TestCase):\n    def test_a(self):\n        pass\n"},
            ("test_one", "test_two", "test_three"))

        def edit(old, new):
            p = os.path.join(d, "plugin/lib/mod_a.py")
            with open(p) as f:
                text = f.read()
            self.assertIn(old, text)
            with open(p, "w") as f:
                f.write(text.replace(old, new, 1))
        self.assertRegex(go(), r"Ran 3 tests")
        self.assertEqual(stale(), [])
        edit("return 2", "return 22")  # a function no class ran
        self.assertEqual(stale(), [], "an edit to a function no class called reruns none")
        self.assertTrue(any(re.search(r"skipped [23] classes", go()) for _ in range(3)))
        edit("return 1", "return 11")  # the function test_one ran
        self.assertEqual(stale(), ["test_one.One"])
        edit("A = 1", "A = 2")  # module level: every class that imported it
        self.assertEqual(stale(), ["test_one.One", "test_two.Two"])
        self.assertRegex(go("test_one", "test_two", "test_three"), r"Ran (2 tests .*; 1 more green|3 tests)")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_hook_run_through_its_json_in_a_child_is_selected_by_the_function_it_ran(self):  # T-3603: T-3670's miss
        """test_firewall.OutlineFirst drives the Read hook only through its JSON payload in another process, so no map
        link or symbol search tied it to hooks._outline_first, and merge 888c3d75d's change to that function (and to the
        constant beside it) went red in build. The record follows the hook into the child, and the affected pick reads
        it: the class that ran the function is selected, the one that ran another handler of the same hook is not."""
        hooks = ("import json, sys\n\n\nOUTLINE_LINES, OUTLINE_ROWS = 600, 80\n\n\n"
                 "def _outline_first(pl):\n    ti = pl.get('tool_input') or {}\n"
                 "    if any(ti.get(k) is not None for k in ('offset', 'limit')):\n        return None\n"
                 "    return 'outline: ' + str(OUTLINE_ROWS)\n\n\n"
                 "def _bash(pl):\n    return 'bash'\n\n\n"
                 "HANDLERS = {'Read': _outline_first, 'Bash': _bash}\n\n\n"
                 "def run():\n    pl = json.load(sys.stdin)\n    print(HANDLERS[pl['tool_name']](pl))\n")
        drive = ("import json, os, subprocess, sys, unittest\n"
                 "HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'hook.py')\n\n\n"
                 "def pre(tool, ti):\n    return subprocess.run([sys.executable, HOOK], input=json.dumps({'tool_name': tool, "
                 "'tool_input': ti}), capture_output=True, text=True, check=True).stdout\n\n\n")
        d, go, stale = self.repo({
            "plugin/lib/hooks.py": hooks, "plugin/lib/hook.py": "import hooks\nhooks.run()\n",  # the hook's entry script
            "plugin/tests/test_firewall.py": drive + "class OutlineFirst(unittest.TestCase):\n    def test_a(self):\n"
                                             "        self.assertIn('outline', pre('Read', {'file_path': 'big.py'}))\n",
            "plugin/tests/test_shell.py": drive + "class Shell(unittest.TestCase):\n    def test_a(self):\n"
                                          "        self.assertEqual('bash\\n', pre('Bash', {}))\n",
            "plugin/tests/test_plain.py": "import unittest\nclass Plain(unittest.TestCase):\n    def test_a(self):\n"
                                          "        pass\n"},
            ("test_firewall", "test_shell", "test_plain"))
        self.assertRegex(go(), r"Ran 3 tests")
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": os.path.join(os.path.dirname(d), "cache")}):
            recs = run.load_cache(run.cache_path(os.path.join(d, ".git")))[1]
        self.assertIn("plugin/lib/hooks.py::_outline_first", recs["test_firewall.OutlineFirst"][0][2],
                      "the record follows the hook into the child the test runs it in")
        path = os.path.join(d, "plugin/lib/hooks.py")
        with open(path, "w") as f:  # 888c3d75d's change: the constant, the early-out and the text returned
            f.write(hooks.replace("600, 80", "600, 6  # packed rows").replace(
                "    if any(", "    if ti.get('allow_large') is True or any(").replace(
                "'outline: ' + str(OUTLINE_ROWS)", "'outline; pass allow_large: ' + str(OUTLINE_ROWS)"))
        git(d, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qam", "outline rows")
        self.assertEqual(stale(), ["test_firewall.OutlineFirst", "test_shell.Shell"], "run.py: the module's rest changed")
        lib = os.path.realpath(os.path.join(run.HERE, "..", "lib"))
        if lib not in sys.path:
            sys.path.insert(0, lib)
        from sampo import map as smap
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": os.path.join(os.path.dirname(d), "cache")}):
            self.assertEqual(["plugin/tests/test_firewall.py"],
                             smap.ran_tests(d, "HEAD~1", "HEAD", ["plugin/lib/hooks.py"]))

    def test_a_change_reruns_the_classes_that_read_it(self):
        d, go, stale = self.repo({"plugin/tests/test_one.py": ONE, "plugin/tests/test_two.py": TWO, "plugin/tests/common.py": "",
                              "plugin/tests/fixtures/data.txt": "x\n", "plugin/lib/mod_a.py": "A = 1\n",
                              "plugin/lib/mod_b.py": "B = 1\n", "plugin/lib/tool.py": "import mod_b\n", "README.md": "hi\n"},
                             ("test_one", "test_two"))

        def edit(path):  # a statement, not a comment: a module's comment changes no code it ran (T-3603)
            with open(os.path.join(d, path), "a") as f:
                f.write("edited = 1\n")
        self.assertRegex(go(), r"Ran 3 tests")
        # test_one has 1 test, test_two 2; each cached class reruns 1 time in 10, so a skip shows within 3 runs (1e-6)
        self.assertTrue(any("classes green at the same code" in go() for _ in range(3)))
        edit("README.md")  # read by neither: no recorded digest moves (stale() reads them, runs nothing: no resample)
        self.assertEqual(stale(), [])
        edit("plugin/lib/mod_b.py")  # only test_two's child imports it
        self.assertRegex(go(), r"Ran (2 tests .*; 1 more green|3 tests)")
        edit("plugin/tests/fixtures/data.txt")  # only test_one reads it
        self.assertRegex(go(), r"Ran (1 tests .*; 2 more green|3 tests)")
        edit("plugin/tests/common.py")  # beside run.py, imported by neither class: T-5093 counts it only where a class reads it
        self.assertEqual(stale(), [])
        tests = os.path.join(d, "plugin", "tests")
        os.rename(os.path.join(tests, "test_one.py"), os.path.join(tests, "test_uno.py"))
        self.assertRegex(go("test_uno", "test_two"), r"Ran (1 tests .*; 2 more green|3 tests)")


class TestFileEdit(unittest.TestCase):
    """T-9578: a class's own test module is part of what its green result read. After a green run, an edit to its test
    body, a new test method, a module constant, a helper it calls or a class attribute reruns the class (stale names it,
    and the real second run runs its tests, never 'Ran 0 tests ... more green'); an edit to a function of another module
    the class never ran reruns nothing."""

    repo = EndToEnd.repo  # the scratch repo: run.py and runcover.py in it, go() runs them, stale() names the reruns
    MODULE =("import os, sys, unittest\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))\n"
              "import mod_a\nK = 1\n\n\ndef helper():\n    return 1\n\n\nclass Edit(unittest.TestCase):\n    CLS = 1\n\n"
              "    def test_a(self):\n        self.assertGreater(helper(), 0)\n        self.assertGreater(K, 0)\n\n"
              "    def test_b(self):\n        self.assertEqual(mod_a.used(), 1)\n")

    def test_parent_discovery_ignores_same_size_bytecode_at_the_old_mtime(self):
        import py_compile
        mod = "test_parent_discovery_fixture"
        self.addCleanup(sys.modules.pop, mod, None)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(run, "HERE", d), \
                mock.patch.object(sys, "path", list(sys.path)), mock.patch.object(sys, "pycache_prefix", os.path.join(d, "old")):
            path = os.path.join(d, mod + ".py")
            code = "import unittest\nclass Stale(unittest.TestCase):\n    def test_it(self): pass\n"
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            st = os.stat(path)
            py_compile.compile(path, doraise=True, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
            with open(path, "w", encoding="utf-8") as f:
                f.write(code.replace("Stale", "Fresh"))
            os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
            self.assertEqual(run.classes([mod + ".py"], []), [mod + ".Fresh"])
            self.assertEqual(sys.pycache_prefix, os.path.join(d, "old"))

    def test_failed_discovery_restores_the_callers_bytecode_settings(self):
        original = sys.pycache_prefix, sys.dont_write_bytecode
        with mock.patch.object(sys, "path", list(sys.path)), \
                mock.patch.object(unittest.TestLoader, "discover", side_effect=RuntimeError("discovery interrupted")), \
                self.assertRaisesRegex(RuntimeError, "discovery interrupted"):
            run.classes(["test_bad.py"], [])
        self.assertEqual((sys.pycache_prefix, sys.dont_write_bytecode), original)

    def edit_case(self, path, old, new=None, append=None):
        """Green run, then one edit of path (replace old with new, or append text); the class must be stale and rerun."""
        d, go, stale = self.repo({
            "plugin/lib/mod_a.py": "def used():\n    return 1\n\n\ndef unused():\n    return 2\n",
            "plugin/tests/test_edit.py": self.MODULE},
            ("test_edit",))
        self.assertRegex(go(), r"Ran 2 tests")
        self.assertEqual(stale(), [])
        p = os.path.join(d, path)
        with open(p) as f:
            text = f.read()
        if append is None:
            self.assertIn(old, text)
        st = os.stat(p)
        with open(p, "w") as f:
            f.write(text + append if append is not None else text.replace(old, new, 1))
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))  # T-9578: the same mtime, so only the content tells the edit
        self.assertEqual(stale(), ["test_edit.Edit"], f"{path}: {old!r} changed")
        out = go()
        self.assertRegex(out, r"Ran [1-9]\d* tests?", f"{path}: the rerun ran its tests")
        self.assertNotIn("more green in the cache", out)
        self.assertEqual(stale(), [])

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_an_edited_test_body_reruns_its_class(self):
        self.edit_case("plugin/tests/test_edit.py", "self.assertGreater(K, 0)", "self.assertGreater(K, -1)")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_an_added_test_method_reruns_its_class(self):
        self.edit_case("plugin/tests/test_edit.py", None, append="\n    def test_c(self):\n        self.assertTrue(True)\n")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_changed_module_constant_reruns_its_class(self):
        self.edit_case("plugin/tests/test_edit.py", "K = 1", "K = 2")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_changed_helper_the_class_calls_reruns_its_class(self):
        self.edit_case("plugin/tests/test_edit.py", "return 1\n\n\nclass", "return 2\n\n\nclass")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_changed_class_attribute_reruns_its_class(self):
        self.edit_case("plugin/tests/test_edit.py", "CLS = 1", "CLS = 2")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_flipped_assert_in_an_existing_test_is_red_on_every_run_through_run_py(self):
        self._edit_after_green(add=False)

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_test_only_change_never_reuses_a_green_record(self):
        self._edit_after_green(add=True)

    def _edit_after_green(self, *, add):
        # T-14459. Both runs after a test-only edit must report the new failures even at the old mtime.
        d, go, stale = self.repo({"plugin/lib/mod_a.py": "def used():\n    return 1\n",
                                  "plugin/tests/test_edit.py": self.MODULE}, ("test_edit",))
        self.assertRegex(go(), r"Ran 2 tests")
        self.assertEqual(stale(), [])
        p = os.path.join(d, "plugin/tests/test_edit.py")
        st = os.stat(p)
        with open(p, "w") as f:
            if add:
                f.write(self.MODULE + "".join(f"\n    def test_extra_{i}(self):\n        self.fail()\n"
                                              for i in range(4)))
            else:
                f.write(self.MODULE.replace("self.assertGreater(K, 0)", "self.assertGreater(K, 1)"))
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
        for _ in range(2):
            self.assertEqual(stale(), ["test_edit.Edit"])
            with self.assertRaises(AssertionError) as error:
                go()
            message = str(error.exception)
            for name in ([f"extra_{i}" for i in range(4)] if add else ["a"]):
                self.assertIn("FAIL: test_" + name, message)

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_same_size_edit_at_the_old_mtime_runs_the_new_code_and_is_not_reused(self):
        """T-9578: a .pyc is trusted by its source's mtime (to the second) and size alone. An edit that keeps both (a
        same-length change inside the second the .pyc was compiled in) ran the old code green, and the record then named
        the new bytes: the next run printed 'Ran 0 tests ... more green'. The edited class must run the new code, red."""
        d, go, stale = self.repo({
            "plugin/lib/mod_a.py": "def used():\n    return 1\n\n\ndef unused():\n    return 2\n",
            "plugin/tests/test_edit.py": self.MODULE},
            ("test_edit",))
        self.assertRegex(go(), r"Ran 2 tests")
        p = os.path.join(d, "plugin/tests/test_edit.py")
        st = os.stat(p)
        with open(p) as f:
            text = f.read()
        with open(p, "w") as f:
            f.write(text.replace("K = 1", "K = 0", 1))  # the same size; test_a asserts K > 0 so the new code is red
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))  # the same mtime: a .pyc from the old text looks current
        with self.assertRaises(AssertionError) as cm:
            go()
        self.assertIn("FAIL: test_a", str(cm.exception), "the edited class ran its old bytecode green")
        with self.assertRaises(AssertionError) as cm:
            go()
        self.assertIn("FAIL: test_a", str(cm.exception), "a red result was reused as green from the cache")

    FORKED = {  # T-14263: a class that calls Sampo's library through this checkout's own fork server, as helpers.fm does
        # the server preloads these by name; without all of them it cannot start and the call would quietly run fresh
        **{f"plugin/lib/sampo/{m}.py": "" for m in ("__init__", "cli", "design", "instr", "scene", "smoke")},
        "plugin/lib/sampo/core.py": ("SCRATCH_FORK_PREFIX = 'sampo-fork-'\n\n\ndef mirror_env(env):\n    pass\n\n\n"
                                     "def claude_path(env):\n    pass\n"),
        "plugin/lib/sampo/second.py": "def used():\n    return 1\n",
        "plugin/tests/use_a.py": ("import os, sys\nforked = 'sampo.cli' in sys.modules\n"
                                  "sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))\n"
                                  "from sampo import second\nprint(forked, second.used())\n"),
        "plugin/tests/test_fork.py": (
            "import os, unittest\nimport forkcli\n\n\nclass Fork(unittest.TestCase):\n    def test_a(self):\n"
            "        r = forkcli.run(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'use_a.py'), [],\n"
            "                        cwd=os.path.dirname(os.path.abspath(__file__)))\n"
            "        self.assertEqual(r.stdout.split(), ['True', '1'], r.stderr)\n")}

    def forked(self, **changed):
        shipped = {}
        for name in ("forkcli.py", "killguard.py"):
            with open(os.path.join(run.HERE, name), encoding="utf-8") as f:
                shipped[f"plugin/tests/{name}"] = f.read()
        return self.repo({**self.FORKED, **shipped, **changed}, ("test_fork",))

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_same_size_library_rewrite_read_through_forkcli_is_red_under_run_py(self):
        """T-14263: a library module that a class calls through the fork server, rewritten to the same size and mtime with
        a wrong result, must make run.py red, never a green reused from the earlier run's bytecode."""
        d, go, _ = self.forked()
        lib = os.path.join(d, "plugin/lib/sampo/second.py")
        st = os.stat(lib)
        self.assertRegex(go(), r"Ran 1 test")
        with open(lib, "w") as f:
            f.write("def used():\n    return 2\n")  # the same size; a wrong result
        os.utime(lib, ns=(st.st_atime_ns, st.st_mtime_ns))
        with self.assertRaises(AssertionError) as cm:
            go()
        self.assertIn("['True', '2'] != ['True', '1']", str(cm.exception), "run.py reported green for a wrong library result")

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_red_lane_is_red_through_forkcli_though_the_sampo_on_the_path_is_right(self):
        """T-14263: the report's own words: the warm fork must load the library of the tree under test. Another checkout's
        Sampo, with the fix the lane lacks, is first on PYTHONPATH here, and the class must still see the lane's code."""
        outside = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, outside, True)
        for name in [n for n in self.FORKED if n.startswith("plugin/lib/")]:
            path = os.path.join(outside, name.removeprefix("plugin/lib/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(self.FORKED[name])
        with mock.patch.dict(os.environ, {"PYTHONPATH": outside}):
            _, go, _ = self.forked(**{"plugin/lib/sampo/second.py": "def used():\n    return 2\n"})
        with self.assertRaises(AssertionError) as cm:
            go()
        self.assertIn("['True', '2'] != ['True', '1']", str(cm.exception), "the class ran the other checkout's library")

    def test_a_git_dir_option_is_narrowed_only_after_its_own_c_and_before_no_later_one(self):  # T-14392
        """The own-folder form is judged as a plain read only when a -C comes before it and none follows: git reads a
        .git named before a later -C from another folder's point of view, which stays whole."""
        top = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, top, True)
        fix = os.path.join(top, "fix")
        scratch(fix, {"f.txt": "x\n"})
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        cases = {"own -C": (top, ["git", "-C", fix, "--git-dir=.git", "status", "--porcelain"], ""),
                 "--git-dir before -C": (fix, ["git", "--git-dir=.git", "-C", fix, "status", "--porcelain"], "g"),
                 "-C after --git-dir": (fix, ["git", "-C", fix, "--git-dir=.git", "-C", top, "status"], "g")}
        for name, (cwd, argv, want) in cases.items():
            self.assertEqual(runcover._blind(argv[0], argv, cwd, env), want, name)

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_a_gitdir_read_of_the_own_repo_is_narrowed_to_the_files_it_reads(self):
        """T-14392: `git -C DIR --git-dir=.git status` reads what a plain `git -C DIR status` reads. An edit to a file the
        class never reads reruns nothing; an edit to a module it imports reruns it."""
        use = "import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))\n"
        # the fixture repo sits beside the class's own repo, outside the roots a run records (inside them git status is whole)
        test = (use + "import subprocess, unittest\nimport mod_a\n\n\nclass Gitdir(unittest.TestCase):\n    def test_a(self):\n"
                "        top = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))\n"
                "        r = subprocess.run(['git', '-C', os.path.join(top, 'fix'), '--git-dir=.git', 'status', '--porcelain'],\n"
                "                           capture_output=True, text=True)\n"
                "        self.assertEqual(r.returncode, 0, r.stderr)\n"
                "        self.assertEqual(mod_a.used(), 1)\n")
        d, go, stale = self.repo({"plugin/lib/mod_a.py": "def used():\n    return 1\n",
                                  "plugin/lib/other.py": "X = 1\n",
                                  "plugin/tests/test_git.py": test}, ("test_git",))
        scratch(os.path.join(os.path.dirname(d), "fix"), {"f.txt": "x\n"})
        self.assertRegex(go(), r"Ran 1 test")
        self.assertEqual(stale(), [])
        for path, text, reruns in (("plugin/lib/other.py", "X = 2\n", False),
                                   ("plugin/lib/mod_a.py", "def used():\n    return 2\n", True)):
            p = os.path.join(d, path)
            st = os.stat(p)
            with open(p, "w") as f:
                f.write(text)
            os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
            self.assertEqual(stale(), ["test_git.Gitdir"] if reruns else [], path)

    @unittest.skipUnless(MON, "sys.monitoring needs Python 3.12")
    def test_an_edit_to_a_function_of_another_module_the_class_never_ran_reruns_nothing(self):
        d, go, stale = self.repo({
            "plugin/lib/mod_a.py": "def used():\n    return 1\n\n\ndef unused():\n    return 2\n",
            "plugin/tests/test_edit.py": self.MODULE},
            ("test_edit",))
        self.assertRegex(go(), r"Ran 2 tests")
        p = os.path.join(d, "plugin/lib/mod_a.py")
        with open(p) as f:
            text = f.read()
        with open(p, "w") as f:
            f.write(text.replace("return 2", "return 22", 1))
        self.assertEqual(stale(), [], "a function of mod_a the class never ran")


class DeadlineLastLine(unittest.TestCase):
    """T-4766: a class is the run's deadline's only when its last line says so (deadline_stop reads that line alone, as
    ended_stop does). A red whose output quotes the deadline text above its own last line is a red, never exit 124."""

    def test_only_the_last_line_names_the_deadline(self):
        quoted = "run.py: C still running at the run's deadline (5s in): killed (T-1809)"
        real_red = f"{quoted}\nC.test_x: AssertionError: 1 != 2\n"
        stopped = f"C.test_x: ok\n{quoted}"
        self.assertFalse(run.deadline_stop(("C", 124, real_red, 3, 1.0)), "a red after a quoted deadline line")
        self.assertFalse(run.deadline_stop(("C", 124, f"the run's deadline, nested {quoted}", 0, 1.0)))
        self.assertTrue(run.deadline_stop(("C", -9, stopped, 0, 1.0)), "the deadline as the last line")
        self.assertFalse(run.deadline_stop(("C", 0, "", 0, 1.0)))


class CachedCounts(unittest.TestCase):
    """T-6134: a run that skips cached classes prints each one's recorded count and the total beside the ran count."""

    def test_two_cached_classes_print_their_counts_and_a_total(self):
        use = "import os, sys, unittest\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))\n"
        files = {
            "plugin/tests/test_two_a.py": use + "class TwoA(unittest.TestCase):\n    def test_a(self):\n        pass\n"
                                              "    def test_b(self):\n        pass\n",
            "plugin/tests/test_three_b.py": use + "class ThreeB(unittest.TestCase):\n    def test_a(self):\n        pass\n"
                                                 "    def test_b(self):\n        pass\n    def test_c(self):\n        pass\n",
        }
        d, go, _ = EndToEnd.repo(self, files, ("test_two_a", "test_three_b"))  # its real run.py, in a scratch repo
        self.assertRegex(go(), r"Ran 5 tests")
        for _ in range(12):  # a cached class is rerun 1 in 10 (SAMPLE): read a run where both were skipped
            err = go()
            ran = next((ln for ln in err.splitlines() if ln.startswith("Ran ")), "")
            if "5 more green in the cache" in ran:
                break
        self.assertIn("5 more green in the cache", ran, err)
        counts = next((ln for ln in err.splitlines() if ln.startswith("cached (recorded counts")), "")
        self.assertRegex(counts, r"test_two_a\S* 2\b", err)  # its recorded count, one line before the Ran line
        self.assertRegex(counts, r"test_three_b\S* 3\b", err)


CHILD_LOAD = (  # a fresh process loads one class of a cache: its seconds, peak RSS (MB) and the classes it decoded
    "import json, sys, time\n"
    "sys.path.insert(0, sys.argv[1])\n"
    "import run\n"
    "t0 = time.time()\n"
    "try:\n"
    "    recs, lazy = run.load_cache(sys.argv[2], names=[sys.argv[3]])[1], True\n"
    "except TypeError:  # before the change there is no names: the whole file is decoded\n"
    "    recs, lazy = run.load_cache(sys.argv[2])[1], False\n"
    "dt = time.time() - t0\n"
    "rss = next((int(x.split()[1]) / 1024 for x in open('/proc/self/status') if x.startswith('VmHWM:')), 0.0)  # this process's own peak: ru_maxrss can carry the parent's\n"
    "print(json.dumps({'lazy': lazy, 's': dt, 'rss': rss, 'classes': sorted(recs)}))\n")
CHILD_FIRST = (  # the first named run after the upgrade, in _suite's order: migrate the old file, then load one class
    "import json, sys, time\n"
    "sys.path.insert(0, sys.argv[1])\n"
    "import run\n"
    "t0 = time.time()\n"
    "run.migrate_cache(sys.argv[2])\n"
    "recs = run.load_cache(sys.argv[2], names=[sys.argv[3]])[1]\n"
    "dt = time.time() - t0\n"
    "rss = next((int(x.split()[1]) / 1024 for x in open('/proc/self/status') if x.startswith('VmHWM:')), 0.0)\n"
    "print(json.dumps({'s': dt, 'rss': rss, 'classes': sorted(recs)}))\n")


def foreman_sized(path, classes=3634, recs=3, per=1000, table=6000):
    """A cache in the layout runs write today (one JSON file): 3634 classes, 3 records each, 1000 paths a record."""
    paths = [f"plugin/lib/sampo/module_{i:05d}.py" for i in range(table)]
    body = {}
    for i in range(classes):
        body[f"test_mod_{i // 20:03d}.Class{i}"] = [
            [hashlib.sha256(f"{i}.{r}".encode()).hexdigest(), 10 + r, [(i * 7 + r * 131 + k) % table for k in range(per)],
             [1.5 + r, 1]] for r in range(recs)]
    with open(path, "w") as f:
        json.dump({"gen": 0, "paths": paths, "classes": body, "why": {}}, f)


class Step9091(unittest.TestCase):
    """T-9091: the cache loads only the named classes, a lane's records keep the trunk's, a red class drops alone, a dead
    run's temp file goes on save, and a run takes its CPU slot before it loads the cache."""

    def test_lazy_load_a_named_class_is_decoded_alone_in_a_small_fresh_process(self):  # C1
        with tempfile.TemporaryDirectory() as d:
            p, name = os.path.join(d, "c.json"), "test_mod_000.Class0"
            foreman_sized(p)  # the layout-1 file the runs before T-9091 wrote: 430 MB at the brief's size
            self.assertGreater(os.path.getsize(p), 50 * 2 ** 20)
            # the first named run after the upgrade, in _suite's order: migrate_cache, then the named load (the one
            # decode of the old file: its peak and seconds are measured and reported, not held to the steady-state bar)
            first = subprocess.run([sys.executable, "-c", CHILD_FIRST, os.path.dirname(run.__file__), p, name],
                                   capture_output=True, text=True, timeout=300)
            self.assertEqual(first.returncode, 0, first.stderr)
            f = json.loads(first.stdout)
            with open(p, "rb") as fh:
                self.assertEqual(fh.read(len(run.MAGIC)), run.MAGIC, "the first run migrates the file to layout 2")
            self.assertEqual(f["classes"], [name], "the named load of the migrated file decodes that one class")
            # every later named run: a fresh process on the migrated file, held to the brief's bars
            r = subprocess.run([sys.executable, "-c", CHILD_LOAD, os.path.dirname(run.__file__), p, name],
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout)
            msg = (f"peak RSS {out['rss']:.0f} MB, load {out['s']:.3f} s, {len(out['classes'])} classes decoded "
                   f"(lazy: {out['lazy']}); the brief: under 120 MB, under 0.2 s, one class; first run after the "
                   f"upgrade: peak {f['rss']:.0f} MB, migrate+load {f['s']:.2f} s (one-time, the ceiling)")
            self.assertTrue(out["lazy"] and out["classes"] == [name], msg)
            self.assertLess(out["rss"], 120, msg)
            self.assertLess(out["s"], 0.2, msg)

    def test_lazy_load_a_layout_1_file_is_migrated_once_so_the_next_named_load_is_lazy(self):  # fix round
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            with open(p, "w") as f:  # the old single-JSON layout, as a save before T-9091 wrote it
                json.dump({"gen": 3, "paths": [], "classes": {"m.A": [["ka", 1, []]], "m.B": [["kb", 2, []]]}}, f)
            run.migrate_cache(p)
            with open(p, "rb") as f:
                self.assertEqual(f.read(len(run.MAGIC)), run.MAGIC, "the file is layout 2 after one migration")
            gen, recs = run.load_cache(p, names={"m.A"})
            self.assertEqual((gen, recs), (3, {"m.A": [["ka", 1, []]]}), "the generation stays; only m.A is decoded")
            run.migrate_cache(p)  # a layout-2 file is left alone
            self.assertEqual(run.load_cache(p)[0], 3)

    def test_load_after_slot_a_suite_run_takes_its_cpu_slot_before_it_loads_the_cache(self):  # C2
        h = Main("test_a_named_rerun_skips_the_classes_green_at_the_same_code")
        h.setUp()
        self.addCleanup(h.doCleanups)
        events, real_load = [], run.load_cache

        def load(*a, **k):
            events.append("load")
            return real_load(*a, **k)

        def slot(*a, **k):
            events.append("slot")
            return contextlib.nullcontext()
        with mock.patch.object(run, "load_cache", load), mock.patch.object(run, "suite_slot", slot):
            code, ran, err = h.main()  # the whole suite: no names, -k or -p
        self.assertEqual(code, 0, err)
        self.assertIn("slot", events, "the whole suite waits for a CPU slot")
        self.assertLess(events.index("slot"), events.index("load"), events)

    def test_load_after_slot_a_named_run_takes_its_cpu_slot_before_it_loads_the_cache(self):  # T-9091
        h = Main("test_a_named_rerun_skips_the_classes_green_at_the_same_code")
        h.setUp()
        self.addCleanup(h.doCleanups)
        events, real_load = [], run.load_cache

        def load(*a, **k):
            events.append("load")
            return real_load(*a, **k)

        def slot(*a, **k):
            events.append("slot")
            return contextlib.nullcontext()
        with mock.patch.object(run, "load_cache", load), mock.patch.object(run, "cpu_slot", slot):
            h.main("test_m.A")  # a named run: no suite slot, its own CPU slot first
        self.assertIn("slot", events, "a named run waits for a CPU slot")
        self.assertIn("load", events, events)
        self.assertLess(events.index("slot"), events.index("load"), events)

    def test_load_after_slot_a_small_named_run_may_take_an_express_slot(self):  # fix round
        h = Main("test_a_named_rerun_skips_the_classes_green_at_the_same_code")
        h.setUp()
        self.addCleanup(h.doCleanups)
        seen = []

        def slot(*a, **k):
            seen.append(k.get("small"))
            return contextlib.nullcontext()
        with mock.patch.object(run, "cpu_slot", slot):
            h.main("test_m.A")  # one named class: its pre-load gate is a small run, so an express slot may serve it
        self.assertIs(seen[0], True, seen)  # the first slot taken is the gate, before the cache load

    def test_keep_trunk_a_lanes_records_never_evict_the_trunk_record(self):  # C3
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            run.save_cache(p, {"m.A": rec("trunk")}, 0, trunk=True)
            for i in range(run.KEEP + 2):
                run.save_cache(p, {"m.A": rec(f"lane{i}")}, 0)
            keys = [r[0] for r in run.load_cache(p)[1]["m.A"]]
            self.assertIn("trunk", keys, keys)
            self.assertEqual(sum(k.startswith("lane") for k in keys), run.KEEP, keys)

    def test_a_link_where_the_cache_lock_goes_is_replaced_by_the_lock_file(self):  # T-9091 LOW: a symlink held no lock
        with tempfile.TemporaryDirectory() as d:
            p, target = os.path.join(d, "c.json"), os.path.join(d, "elsewhere")
            with open(target, "w") as f:
                f.write("keep")
            os.utime(target, (1, 1))
            os.symlink(target, p + ".lock")
            with run._cache_lock(p):
                self.assertFalse(os.path.islink(p + ".lock"), "the lock is a file the lock holds, not a link")
                self.assertTrue(os.path.isfile(p + ".lock"))
            self.assertEqual(os.stat(target).st_mtime, 1, "the link's target is never touched")
            with open(target) as f:
                self.assertEqual(f.read(), "keep")

    def test_drop_one_a_red_class_drops_its_own_records_and_not_the_whole_cache(self):  # C4
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            run.save_cache(p, {"m.A": rec("ka"), "m.B": rec("kb")}, 0)
            gen = run.load_cache(p)[0]
            run.drop_class(p, "m.A")
            self.assertEqual(run.load_cache(p), (gen, {"m.B": [rec("kb")]}), "the generation stays: no whole drop")
            run.save_cache(p, {"m.C": rec("kc")}, gen)  # a run that read the cache before the drop still saves
            self.assertEqual(run.load_cache(p)[1], {"m.B": [rec("kb")], "m.C": [rec("kc")]})
        h = Main("test_a_named_rerun_skips_the_classes_green_at_the_same_code")  # the run's own output: what the user sees
        h.setUp()
        self.addCleanup(h.doCleanups)
        h.main("test_m")
        cache = run.cache_path(h.git_dir)
        gen = run.load_cache(cache)[0]
        h.fail_ids = {"test_m.A"}  # red on its rerun too: a drop
        code, _, err = h.main("test_m", sample=0.0)
        self.assertEqual(code, 1, err)
        self.assertIn("run.py: test_m.A failed though the cache had it green at the same code: its records dropped, "
                      "the cache's other records stand\n", err)
        self.assertNotIn("the cache is wrong, dropped", err, "no whole-cache drop")
        self.assertEqual(run.load_cache(cache)[0], gen, "the generation stays: no whole drop")
        self.assertEqual(sorted(h.cache()), ["test_m.B"])

    def test_orphan_tmp_a_temp_file_of_a_dead_pid_is_removed_on_save(self):  # C5
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            proc = subprocess.Popen([TRUE])
            proc.wait()
            dead, live = f"{p}.{proc.pid}", f"{p}.{os.getppid()}"  # a run that died mid-write; a run still going
            for q in (dead, live):
                with open(q, "w") as f:
                    f.write("partial")
            run.save_cache(p, {"m.A": rec("ka")}, 0)
            self.assertFalse(os.path.exists(dead), "a dead run's temp file is removed on save")
            self.assertTrue(os.path.exists(live), "a live run's temp file is left")

    def test_hit_rate_is_read_over_the_newest_150_run_records(self):  # C6 (fix round): the before/after number is computed
        with tempfile.TemporaryDirectory() as d:
            def put(i, body):
                with open(os.path.join(d, f"{i:020d}-1.json"), "w") as f:
                    json.dump(body, f)
            for i in range(10):  # the oldest ten: every test came from the cache
                put(i, {"ran": 0, "cached": 100})
            for i in range(10, 160):  # the newest 150: half the tests ran, half came from the cache
                put(i, {"ran": 10, "cached": 10})
            put(160, {"x": 1})  # a record without the counts is skipped and takes no place among the 150
            got = run.hit_rate(d)
            self.assertEqual(got, (1500, 3000, 0.5))
            self.assertEqual(run.hit_line(d), "run.py: hit rate over the last 150 runs: 50% (1500 of 3000 tests from the cache)",
                             "the line the suite prints after a whole-suite run")
            self.assertIn("no record counts a test", run.hit_line(os.path.join(d, "missing")))
            self.assertEqual(run.hit_rate(d, n=160)[0], 2500, "all 160 counted: the oldest ten's hits join in")
            self.assertEqual(run.hit_rate(os.path.join(d, "missing")), (0, 0, None), "no folder: no rate")


REPORT_M = "X = 1\n\n\ndef f():\n    return 1\n\n\ndef g():\n    return 2\n"


class Reruns(unittest.TestCase):
    """T-10675: `run.py --reruns [BASE]` reads the cache and says, for the edit BASE..worktree, which cached class is
    stale and why: a function it ran, its module part, a file it read whole, a folder listing, git's state, the tree."""
    RUNS_TEST_RUNNER = True

    @classmethod
    def setUpClass(cls):
        cls.top = os.path.realpath(tempfile.mkdtemp())
        cls.d = os.path.join(cls.top, "repo")
        tests = os.path.join(cls.d, "plugin", "tests")
        os.makedirs(tests)
        for name in ("run.py", "runcover.py"):
            shutil.copy(os.path.join(run.HERE, name), os.path.join(tests, name))
        scratch(cls.d, {"m.py": REPORT_M, "other.txt": "o\n"})
        cls.base = git(cls.d, "rev-parse", "HEAD").strip()
        cls.env = outer(XDG_CACHE_HOME=os.path.join(cls.top, "cache"), FOREMAN_SLOTS="0",
                        FM_TEST_TIMES=os.path.join(cls.top, "t.json"))
        cls.cache = os.path.join(cls.env["XDG_CACHE_HOME"], "sampo", "run-cache", run.repo_id(os.path.join(cls.d, ".git")) + ".json")
        with open(cls.env["FM_TEST_TIMES"], "w") as f:
            json.dump({"t.A": 2.0, "t.B": 5.0, "t.C": 10.0, "t.D": 1.0, "t.E": 4.0}, f)
        new = {"t.A": ["a", 1, ["m.py::f", "m.py::"]],  # ran f
               "t.B": ["b", 1, ["m.py"]],  # read m whole
               "t.C": ["c", 1, ["*"]],  # ran a child that reads the tree
               "t.D": ["d", 1, ["m.py::"]],  # imported m, ran nothing of it
               "t.E": ["e", 1, ["other.txt"]]}  # read another file
        run.save_cache(cls.cache, new, 0, why={"t.C": "git on the repo git status"})

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.top, True)

    def edit(self, old, new):
        p = os.path.join(self.d, "m.py")
        self.addCleanup(lambda: open(p, "w").write(REPORT_M))
        with open(p, "w") as f:
            f.write(REPORT_M.replace(old, new, 1))

    def report(self, *more, base=None):
        r = subprocess.run([sys.executable, os.path.join(self.d, "plugin", "tests", "run.py"), "--reruns", base or self.base,
                            *more], capture_output=True, text=True, timeout=300, env=self.env, cwd=self.d)
        return r

    def causes(self, old, new):
        self.edit(old, new)
        r = self.report("--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout)
        return got, {c: v["classes"] for c, v in got["causes"].items()}

    def test_an_edit_of_another_function_reruns_the_whole_file_reader_and_the_tree_reader_only(self):
        got, per = self.causes("return 2", "return 22")
        self.assertEqual(per, {"file": 1, "tree": 1})
        self.assertEqual(sorted(got["classes"]), ["t.B", "t.C"])

    def test_an_edit_of_the_function_a_class_ran_reruns_it_and_the_whole_file_reader(self):
        got, per = self.causes("return 1", "return 11")
        self.assertEqual(per, {"function": 1, "file": 1, "tree": 1})
        self.assertEqual(sorted(got["classes"]), ["t.A", "t.B", "t.C"])
        self.assertEqual(got["classes"]["t.A"]["causes"], ["function"])

    def test_an_edit_of_the_module_level_code_reruns_those_that_hold_the_module_part(self):
        got, per = self.causes("X = 1", "X = 2")
        self.assertEqual(per, {"module": 2, "file": 1, "tree": 1})
        self.assertEqual(sorted(got["classes"]), ["t.A", "t.B", "t.C", "t.D"])

    def test_each_cause_has_its_summed_seconds_and_the_total_counts_a_class_once(self):
        got, _ = self.causes("X = 1", "X = 2")
        self.assertEqual({c: v["seconds"] for c, v in got["causes"].items()}, {"module": 3.0, "file": 5.0, "tree": 10.0})
        self.assertEqual(got["stale"], {"classes": 4, "seconds": 18.0})
        self.assertEqual(got["cached"], 5)

    def test_the_whole_tree_share_and_its_kept_reason_are_in_the_report(self):
        got, _ = self.causes("return 2", "return 22")
        self.assertEqual(got["star"]["classes"], 1)
        self.assertAlmostEqual(got["star"]["share"], 0.2)
        self.assertEqual(got["star"]["why"], {"git": 1})

    def test_the_text_report_names_each_cause_biggest_seconds_first(self):
        self.edit("X = 1", "X = 2")
        r = self.report()
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = [ln for ln in r.stdout.splitlines() if ln.startswith(("tree ", "file ", "module "))]
        self.assertEqual([ln.split()[0] for ln in lines], ["tree", "file", "module"])
        self.assertIn("t.C", r.stdout)

    def test_an_unreadable_cache_is_said_so_not_reported_as_no_class(self):
        with open(self.cache, "rb") as f:
            before = f.read()
        self.addCleanup(lambda: open(self.cache, "wb").write(before))
        with open(self.cache, "wb") as f:
            f.write(b"not a run cache")
        self.edit("X = 1", "X = 2")
        r = self.report()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no usable run cache: every class reruns", r.stderr)

    def test_no_edit_is_no_stale_class_and_the_cache_is_never_written(self):
        with open(self.cache, "rb") as f:
            before = f.read()
        r = self.report("--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["stale"], {"classes": 0, "seconds": 0.0})
        with open(self.cache, "rb") as f:
            self.assertEqual(f.read(), before)

    def test_a_base_that_names_no_commit_is_refused(self):
        for base in ("nope-not-a-ref", "--output=x"):
            with self.subTest(base):
                r = self.report(base=base)
                self.assertEqual(r.returncode, 2)
                self.assertIn("--reruns", r.stderr)


PROBE = (  # a class body for the warm pool's tests: what the fork sees at its first line, then an exit code from argv
    "import os, sys\n"
    "pre = 'unittest' in sys.modules and 'json' in sys.modules\n"
    "import tempfile\n"
    "sys.stderr.write(repr([pre, os.getppid(), os.getcwd(), os.environ.get('WARM_V'), tempfile.gettempdir(), sys.argv[1:]]))\n"
    "sys.exit(int(sys.argv[1]))\n")


class WarmWorkerPoolAffectedOnly(unittest.TestCase):
    """T-5570: a lane requesting warm workers still needs coverage for cached classes (T-12435)."""
    RUNS_TEST_RUNNER = True

    def test_coverage_takes_priority_over_warm_start_and_a_changed_reader_still_fails(self):
        top = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, top, True)
        files = {}
        for name in ("run.py", "runcover.py", "warmpool.py"):
            with open(os.path.join(run.HERE, name)) as f:
                files["plugin/tests/" + name] = f.read()
        for name in ("left", "right"):
            files[f"plugin/lib/{name}.py"] = "VALUE = 1\n"
            files[f"plugin/tests/test_{name}.py"] = (
                "import os, sys, unittest\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))\n"
                f"import {name}\nclass Read(unittest.TestCase):\n    def test_value(self):\n"
                f"        self.assertEqual({name}.VALUE, 1)\n")
        repo = scratch(os.path.join(top, "repo"), files)
        lane = os.path.join(top, "lane")
        git(repo, "worktree", "add", "--detach", lane, "HEAD")  # selected lane runs never resample hits (T-5588)
        env = outer(XDG_CACHE_HOME=os.path.join(top, "cache"), FOREMAN_SLOTS="0", FM_TEST_TIMES=os.path.join(top, "t.json"),
                    SAMPO_TEST_WARM="1")

        def run_lane():
            return subprocess.run([sys.executable, "plugin/tests/run.py", "-j", "1", "test_left", "test_right"],
                                  cwd=lane, env=env, capture_output=True, text=True, timeout=120)

        first = run_lane()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("Ran 2 tests", first.stderr)
        self.assertNotIn("warm pool:", first.stderr)
        with open(os.path.join(lane, "plugin/lib/left.py"), "w") as f:
            f.write("VALUE = 101\n")
        changed = run_lane()
        self.assertEqual(changed.returncode, 1, changed.stderr)
        self.assertIn("skipped 1 classes green at the same code", changed.stderr)
        self.assertIn("test_right.Read", changed.stderr)
        self.assertNotIn("warm pool:", changed.stderr)
        self.assertIn("failed class: test_left.Read", changed.stderr)


class WarmWorkerPool(unittest.TestCase):
    """T-12435 (T-5570): warmpool.py forks each class from one worker that already holds the stdlib modules classes
    import, so a second class reuses the worker (one start, many classes) and starts sooner than a cold interpreter."""
    RUNS_TEST_RUNNER = True

    def setUp(self):
        import warmpool
        self.warmpool = warmpool
        self.tmp = tempfile.mkdtemp(prefix="warmtest-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pool = warmpool.Pool(preload=("unittest", "json", "tempfile", "re", "subprocess", "http.server", "sqlite3"))
        self.addCleanup(self.pool.close)

    def start(self, args=("0",), boot=PROBE, **env):
        err = os.path.join(self.tmp, f"err{self.pool.served}")
        with open(err, "wb") as f:
            p = self.pool.spawn(list(args), dict(os.environ, **env), self.tmp, f.fileno(), boot)
        return p, err

    def said(self, err):
        with open(err) as f:
            return f.read()

    def test_the_second_class_reuses_the_worker_and_finds_the_modules_loaded(self):
        a, ea = self.start(("0",), WARM_V="one")
        self.assertEqual(a.wait(30), 0)
        worker = self.pool.worker_pid
        b, eb = self.start(("0",), WARM_V="two")
        self.assertEqual(b.wait(30), 0)
        self.assertEqual((self.pool.starts, self.pool.served, self.pool.worker_pid), (1, 2, worker))
        for err, v in ((ea, "one"), (eb, "two")):
            pre, ppid, cwd, got_v, tmpdir, argv = ast.literal_eval(self.said(err))
            self.assertTrue(pre, "the stdlib modules were loaded before the class's first line")
            self.assertEqual((ppid, os.path.realpath(cwd), got_v, argv), (worker, os.path.realpath(self.tmp), v, ["0"]))
        self.assertIn("2 classes forked from 1 worker", self.pool.summary())

    def test_the_class_gets_its_own_tmpdir_not_the_workers(self):
        mine = os.path.join(self.tmp, "mine")
        os.makedirs(mine)
        p, err = self.start(("0",), TMPDIR=mine)
        self.assertEqual(p.wait(30), 0)
        self.assertEqual(ast.literal_eval(self.said(err))[4], mine)

    def test_a_warm_class_starts_and_ends_sooner_than_a_cold_interpreter(self):
        imports = "import unittest, json, tempfile, re, subprocess, http.server, sqlite3\n"  # what the worker holds
        cold_argv = [sys.executable, "-c", imports + PROBE, "0"]
        initial, _ = self.start()  # exclude startup from the measured classes
        self.assertEqual(initial.wait(30), 0)
        cold, warm = [], []
        for _ in range(4):
            t = time.time()
            subprocess.run(cold_argv, stderr=subprocess.DEVNULL, check=True)
            cold.append(time.time() - t)
            t = time.time()
            p, _ = self.start()
            self.assertEqual(p.wait(30), 0)
            warm.append(time.time() - t)
        sys.stderr.write(f"warm pool start, before {min(cold):.3f} s (cold interpreter), after {min(warm):.3f} s (warm worker)\n")
        self.assertLess(min(warm), min(cold), f"before (cold interpreter) {min(cold):.3f} s, after (warm worker) {min(warm):.3f} s")

    def test_exit_codes_signals_and_a_timeout_read_as_a_popen_does(self):
        p, _ = self.start(("3",))
        self.assertEqual(p.wait(30), 3)
        self.assertEqual(p.poll(), 3)
        p, _ = self.start(("0",), boot="import time\ntime.sleep(60)\n")
        self.assertIsNone(p.poll())
        with self.assertRaises(subprocess.TimeoutExpired):
            p.wait(0.2)
        os.killpg(p.pid, signal.SIGKILL)  # the class led its own session: run.py's kill_group reaches it
        self.assertEqual(p.wait(30), -signal.SIGKILL)
        p, _ = self.start(("0",), boot="import time\ntime.sleep(60)\n")
        p.send_signal(signal.SIGTERM)
        self.assertEqual(p.wait(30), -signal.SIGTERM)

    def test_a_dead_worker_is_replaced_for_the_next_class(self):
        p, _ = self.start()
        self.assertEqual(p.wait(30), 0)
        first = self.pool.worker_pid
        os.kill(first, signal.SIGKILL)
        deadline = time.time() + 10
        while time.time() < deadline and self.pool._proc.poll() is None:
            time.sleep(0.05)
        p, _ = self.start()
        self.assertEqual(p.wait(30), 0)
        self.assertEqual(self.pool.starts, 2)
        self.assertNotEqual(self.pool.worker_pid, first)

    def test_close_ends_the_worker_and_its_classes(self):
        p, _ = self.start(("0",), boot="import time\ntime.sleep(60)\n")
        worker = self.pool.worker_pid
        self.pool.close()
        self.assertLess(p.wait(timeout=5), 0)
        self.assertEqual(p._sock.fileno(), -1)
        deadline = time.time() + 10
        while time.time() < deadline:
            try:
                os.kill(p.pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.05)
        for pid in (p.pid, worker):
            with self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)

    def test_run_py_with_the_switch_runs_green_and_red_classes_through_the_pool(self):
        use = "import unittest\n"
        d, _, _ = EndToEnd.repo(self, {
            "plugin/tests/test_green.py": use + "class Green(unittest.TestCase):\n    def test_a(self):\n        pass\n",
            "plugin/tests/test_red.py": use + "class Red(unittest.TestCase):\n    def test_a(self):\n        self.fail('boom')\n",
            "plugin/tests/test_other.py": use + "class Other(unittest.TestCase):\n    def test_a(self):\n        pass\n"},
            ("test_green", "test_red", "test_other"))
        tests = os.path.join(d, "plugin", "tests")
        shutil.copy(os.path.join(run.HERE, "warmpool.py"), tests)
        top = os.path.dirname(d)
        env = outer(XDG_CACHE_HOME=os.path.join(top, "cache"), FOREMAN_SLOTS="0", FM_TEST_TIMES=os.path.join(top, "t.json"),
                    SAMPO_TEST_WARM="1", FOREMAN_NO_TEST_CACHE="1")
        r = subprocess.run([sys.executable, os.path.join(tests, "run.py"), "test_green", "test_red", "test_other"],
                           capture_output=True, text=True, timeout=300, env=env, cwd=d)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("failed class: test_red.Red", r.stderr)
        self.assertIn("boom", r.stderr)
        self.assertRegex(r.stderr, r"warm pool: \d+ classes forked from 1 worker")
        self.assertNotIn("starting it the plain way", r.stderr)

    def test_run_py_without_warmpool_py_starts_every_class_the_plain_way(self):
        d, _, _ = EndToEnd.repo(self, {
            "plugin/tests/test_green.py": "import unittest\nclass Green(unittest.TestCase):\n    def test_a(self):\n        pass\n"},
            ("test_green",))
        tests = os.path.join(d, "plugin", "tests")
        self.assertFalse(os.path.exists(os.path.join(tests, "warmpool.py")))
        top = os.path.dirname(d)
        env = outer(XDG_CACHE_HOME=os.path.join(top, "cache"), FOREMAN_SLOTS="0", FM_TEST_TIMES=os.path.join(top, "t.json"),
                    SAMPO_TEST_WARM="1", FOREMAN_NO_TEST_CACHE="1", PYTHONPATH=run.HERE)
        r = subprocess.run([sys.executable, os.path.join(tests, "run.py"), "test_green"], capture_output=True, text=True,
                           timeout=300, env=env, cwd=d)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("warm pool", r.stderr)


class SuiteQueuedAhead(unittest.TestCase):  # T-6737: the suite wait says how many suites are queued ahead of it
    def test_a_live_suite_marker_counts_and_a_dead_one_does_not(self):
        with tempfile.TemporaryDirectory() as folder:
            live = run._mark(folder, "suite-")
            self.assertIsNotNone(live)
            with open(os.path.join(folder, "suite-dead"), "w"):  # a dead waiter's marker holds no lock
                pass
            self.assertEqual(run._queued_ahead(folder, "suite-"), 1)
            run._unmark(live)
            self.assertEqual(run._queued_ahead(folder, "suite-"), 0)


if __name__ == "__main__":
    unittest.main()
