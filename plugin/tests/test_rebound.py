"""T-5989: a lint for a local name that a function rebinds after a closure (a nested def or lambda) reads it. The closure
reads whatever the name holds when it runs, so the later rebinding changes what it reads: the T-5984 shape, where
train._land_trains' `mine` was rebound over the one a waiting closure read, so the land stopped waiting for the checks
it started. Each lane was green alone: only the reading of the whole function shows it."""
import unittest

from helpers import ForemanTestCase  # noqa: F401 — puts plugin/lib on the path, as the other modules do
from sampo import rebound

FLAGGED = ("def land(xs):\n    mine = xs[0]\n    def wait():\n        return mine\n    mine = xs[1]\n    return wait\n")
LAMBDA = "def land(xs):\n    k = 1\n    f = lambda: k\n    k = 2\n    return f\n"
QUIET = "def land(xs):\n    mine = xs[0]\n    def wait():\n        return mine\n    return wait\n"  # never rebound
NOT_READ = "def land(xs):\n    mine = xs[0]\n    mine = xs[1]\n    return mine\n"  # rebound, but no closure reads it
SHADOWED = "def land(xs):\n    mine = 1\n    def wait(mine):\n        return mine\n    mine = 2\n    return wait\n"  # the closure's own name
BEFORE = "def land(xs):\n    mine = xs[0]\n    mine = xs[1]\n    def wait():\n        return mine\n    return wait\n"  # rebound first
LOOP = "def land(xs):\n    cbs = []\n    for it in xs:\n        cbs.append(lambda: it)\n    return cbs\n"  # T-7215: the next pass rebinds it
LOOP_BODY = "def land(xs):\n    cbs = []\n    for x in xs:\n        y = x\n        cbs.append(lambda: y)\n    return cbs\n"  # a body store, loop-carried
LOOP_OUTSIDE = "def land(xs):\n    k = 1\n    cbs = []\n    for x in xs:\n        cbs.append(lambda: k)\n    return cbs\n"  # bound once, before the loop
IMPORT = "def land(xs):\n    g = lambda: json.dumps(xs)\n    import json\n    return g\n"  # T-7215: rebinding by import
EXCEPT_AS = "def land(xs):\n    g = lambda: e\n    try:\n        pass\n    except ValueError as e:\n        pass\n    return g\n"  # T-7215: except-as
NESTED_DEF = "def land(xs):\n    def a():\n        return b()\n    def b():\n        return 1\n    return a\n"  # T-7215: a nested def rebinds the name


class ReboundClosureRead(unittest.TestCase):
    def test_a_name_rebound_after_a_nested_def_reads_it_is_flagged(self):
        got = rebound.flagged(FLAGGED)
        self.assertEqual([name for name, *_ in got], ["mine"], got)
        name, closure_line, rebound_line = got[0][:3]
        self.assertEqual((closure_line, rebound_line), (3, 5), got)

    def test_a_name_rebound_after_a_lambda_reads_it_is_flagged(self):
        self.assertEqual([name for name, *_ in rebound.flagged(LAMBDA)], ["k"])

    def test_a_closure_reading_a_name_that_is_never_rebound_is_not_flagged(self):
        self.assertEqual(rebound.flagged(QUIET), [])

    def test_a_rebound_name_no_closure_reads_is_not_flagged(self):
        self.assertEqual(rebound.flagged(NOT_READ), [])

    def test_a_name_rebound_only_before_the_closure_is_not_flagged(self):
        self.assertEqual(rebound.flagged(BEFORE), [])

    def test_the_closures_own_parameter_of_the_same_name_is_not_flagged(self):
        self.assertEqual(rebound.flagged(SHADOWED), [])

    def test_a_loop_target_a_closure_in_the_loop_reads_is_flagged(self):  # T-7215: the next pass rebinds it
        self.assertEqual([name for name, *_ in rebound.flagged(LOOP)], ["it"])

    def test_a_loop_body_store_a_closure_in_the_loop_reads_is_flagged(self):  # T-7215: loop-carried
        self.assertEqual([name for name, *_ in rebound.flagged(LOOP_BODY)], ["y"])

    def test_a_name_bound_once_before_the_loop_is_not_flagged(self):  # T-7215: the loop does not rebind it
        self.assertEqual(rebound.flagged(LOOP_OUTSIDE), [])

    def test_a_name_rebound_by_import_after_a_closure_reads_it_is_flagged(self):  # T-7215
        self.assertEqual([name for name, *_ in rebound.flagged(IMPORT)], ["json"])

    def test_a_name_rebound_by_except_as_after_a_closure_reads_it_is_flagged(self):  # T-7215
        self.assertEqual([name for name, *_ in rebound.flagged(EXCEPT_AS)], ["e"])

    def test_a_name_rebound_by_a_nested_def_after_a_closure_reads_it_is_flagged(self):  # T-7215
        self.assertEqual([name for name, *_ in rebound.flagged(NESTED_DEF)], ["b"])

    def test_loop_else_is_not_iterated_and_default_arguments_capture_immediately(self):
        text = ("def land(xs):\n    for x in xs:\n        save(lambda x=x: x)\n"
                "    else:\n        save(lambda: x)\n")
        self.assertEqual(rebound.flagged(text), [])

    def test_async_nested_loop_keeps_the_outer_capture_but_respects_inner_parameters(self):
        text = ("async def land(xs):\n    async for x in xs:\n        for y in x:\n"
                "            save(lambda: (x, y))\n"
                "        def f(x):\n            return lambda: x\n")
        self.assertEqual(rebound.flagged(text), [("x", 4, 2), ("y", 4, 3)])

    def test_while_body_import_alias_and_local_shadowing(self):
        text = ("def land():\n    while active():\n        import pkg.child\n"
                "        from pkg import part as x\n        save(lambda: (pkg, x))\n"
                "        def wait():\n            import pkg\n            return pkg\n")
        self.assertEqual(rebound.flagged(text), [("pkg", 5, 3), ("x", 5, 4)])

    def test_a_comprehensions_own_name_is_no_read_of_the_outer_one(self):  # T-14966
        text = ("def land(xs):\n    b = 1\n    def ids():\n        return [b.id for b in xs if b] + [b for b in b.rest]\n"
                "    b = 2\n    return ids\n")
        self.assertEqual(rebound.flagged(text), [("b", 3, 5)], "the last iterable reads the outer b")
        self.assertEqual(rebound.flagged(text.replace("b.rest", "xs")), [])

    def test_late_keeps_only_a_closure_that_can_run_after_the_change(self):  # T-14966
        head = "def land(xs):\n    k = 1\n"
        for name, body, want in (
                ("run at once", "    ys = sorted(xs, key=lambda x: k)\n    k = 2\n    return ys, k\n", []),
                ("called before the change", "    def f():\n        return k\n    y = f()\n    k = 2\n    return y, k\n", []),
                ("called after it", "    def f():\n        return k\n    k = 2\n    return f()\n", ["k"]),
                ("handed on", "    save(lambda: k)\n    k = 2\n", ["k"]),
                ("called by another closure", "    def f():\n        return k\n    g = lambda: f()\n    k = 2\n    return g\n", ["k"])):
            with self.subTest(name):
                self.assertEqual([row[0] for row in rebound.late(head + body)], want)
        self.assertEqual([row[0] for row in rebound.late(LOOP)], ["it"])
        used_now = "def land(xs):\n    for x in xs:\n        def f(n):\n            return f(n - 1) if n else x\n        print(f(2))\n"
        self.assertEqual(rebound.late(used_now), [], "made anew each pass, called in it, and by itself")
        self.assertEqual([row[0] for row in rebound.late("def land(xs):\n    f = None\n    for x in xs:\n        if f:\n            f()\n"
                                                        "        def f():\n            return x\n")], ["x"], "last pass's closure, this pass's x")
        self.assertEqual(rebound.late(NESTED_DEF), [], "a name bound once has no other value to show")

    def test_no_closure_of_the_two_biggest_files_reads_a_value_changed_behind_its_back(self):  # T-14966: the gate
        import os
        lib = os.path.dirname(os.path.abspath(rebound.__file__))
        for file in ("train.py", "cli.py"):
            with open(os.path.join(lib, file), encoding="utf-8") as f:
                source = f.read()
            self.assertEqual(rebound.unmeant(file, source), [])
            here = {row[:2] for row in rebound._late(source)}
            self.assertEqual(rebound.MEANT[file] - here, set(), "a mark whose read is gone: take it out of MEANT")

    def test_scan_reports_the_file_and_the_line_of_the_closure(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "land.py")
            with open(path, "w") as f:
                f.write(FLAGGED)
            got = rebound.scan([path])
        self.assertEqual(len(got), 1, got)
        self.assertIn("land.py:3", got[0])
        self.assertIn("mine", got[0])

    def test_scan_names_a_file_with_a_nul_byte_and_goes_on_to_the_rest(self):  # review: ValueError aborted the scan
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            bad, good = os.path.join(d, "bad.py"), os.path.join(d, "land.py")
            with open(bad, "wb") as f:
                f.write(b"x = 1\x00\n")
            with open(good, "w") as f:
                f.write(FLAGGED)
            got = rebound.scan([bad, good])
        self.assertTrue(any(line.startswith(bad) and "cannot be read" in line for line in got), got)
        self.assertTrue(any("land.py:3" in line for line in got), got)


if __name__ == "__main__":
    unittest.main()
