"""T-5093: what every class's cache record counts as shared is the runner's own code a class process runs, not every file
beside run.py. runcover.py and forkcli.py whole; run.py's module part (BOOT, the constants) and the defs its bootstrap,
child_env and its record-reading and judging code call, by name. A body edit to scheduling, slot, join or report code
keeps every class's digest; a bootstrap, child_env or record-reading edit changes them all; the scripts beside run.py
(bench_*.py, perf_bench.py, speed_promises.py) count only where a class imports them, through its recorded lines."""
import ast
import hashlib
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
REL = os.path.relpath(HERE, REPO).replace(os.sep, "/")
RUN_PY = os.path.join(HERE, "run.py")

# the scheduling, slot, join and report code: none of it is a class's input (a change keeps every digest)
SCHEDULING = ("run_one", "_run_one", "_suite", "main", "suite_slot", "classes", "plan", "summary_notes", "record_run",
              "load_room", "burn", "parse", "end_run", "sweep", "kill_orphans", "cover_python", "record_cpu")


def _tree():
    with open(RUN_PY, encoding="utf-8") as f:
        return ast.parse(f.read())


def _defs(tree):
    return {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def _blobs():
    """a tree holding the runner's files and the scripts beside it. A file that exists gets its real git blob sha (the
    run reads run.py's bytes and checks them against it); a missing one gets a stand-in (presence only)."""
    names = ["run.py", "runcover.py", "forkcli.py", "helpers.py", "killguard.py", "bench_hooks.py", "bench_playbooks.py",
             "perf_bench.py", "speed_promises.py", "cachecost.py", "test_run_shared_reads.py"]
    out = {}
    for n in names:
        path = os.path.join(HERE, n)
        if os.path.exists(path):
            with open(path, "rb") as f:
                data = f.read()
            out[f"{REL}/{n}"] = "100644 " + hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        else:
            out[f"{REL}/{n}"] = f"100644 {n.encode().hex()[:8]}"
    return out


class SharedUnits(unittest.TestCase):
    def test_runcover_and_forkcli_whole(self):
        got = run.shared(REPO, _blobs())
        self.assertIn(f"{REL}/runcover.py", got)  # the recorder: an edit reruns every class
        self.assertIn(f"{REL}/forkcli.py", got)  # its server runs a class's fm calls where no class record sees them

    def test_run_module_part_and_seeds(self):
        got = run.shared(REPO, _blobs())
        self.assertIn(f"{REL}/run.py::", got)  # BOOT and the constants
        for name in run.SHARED_SEEDS:
            self.assertIn(f"{REL}/run.py::{name}", got, name)

    def test_bootstrap_and_child_env_calls_are_shared(self):
        # independent of the runner's own closure: the defs child_env calls, transitively, by name
        defs, todo, called = _defs(_tree()), ["child_env"], set()
        while todo:
            name = todo.pop()
            if name in defs and name not in called:
                called.add(name)
                todo += [n.func.id for n in ast.walk(defs[name]) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        self.assertIn("override_prefixes", called)  # the test guards the walk itself: child_env calls it
        got = run.shared(REPO, _blobs())
        missing = sorted(n for n in called if f"{REL}/run.py::{n}" not in got)
        self.assertEqual(missing, [], "defs child_env calls that a class's record would not count")

    def test_record_code_seeds_reach_their_callees(self):
        got = run.shared(REPO, _blobs())
        for callee in ("covered", "_roots", "_in_temp", "_page_rel", "_units", "units"):  # run_paths and values reach them
            self.assertIn(f"{REL}/run.py::{callee}", got, callee)

    def test_judging_methods_reached_on_self_are_shared(self):
        # T-11534: Joins._good is the judging code, reached only as self._good: an edit to it must move the digest
        got = run.shared(REPO, _blobs())
        for method in ("__init__", "_bucket", "lookup", "remember", "save"):
            self.assertIn(f"{REL}/run.py::UnitMemo.{method}", got)
        self.assertIn(f"{REL}/run.py::Joins._good", got)
        self.assertIn(f"{REL}/run.py::Joins._fit", got)
        self.assertIn(f"{REL}/run.py::_finite", got)

    def test_scheduling_defs_are_not_shared(self):
        defs = _defs(_tree())
        present = [n for n in SCHEDULING if n in defs]
        self.assertEqual(sorted(present), sorted(SCHEDULING), "the names this test pins must exist in run.py")
        got = run.shared(REPO, _blobs())
        leaked = sorted(n for n in SCHEDULING if f"{REL}/run.py::{n}" in got)
        self.assertEqual(leaked, [], "scheduling code is not a class's input")

    def test_scripts_beside_run_are_not_whole_shared(self):
        got = run.shared(REPO, _blobs())
        for name in ("bench_hooks.py", "bench_playbooks.py", "perf_bench.py", "speed_promises.py", "helpers.py",
                     "cachecost.py", "killguard.py"):
            self.assertNotIn(f"{REL}/{name}", got, name)
            self.assertFalse(any(u.startswith(f"{REL}/{name}::") for u in got), name)

    def test_unknown_run_bytes_count_run_py_whole(self):
        # bytes that match neither the disk nor git: run.py counts whole (over-counts, never under-counts)
        blobs = _blobs()
        blobs[f"{REL}/run.py"] = "100644 " + "0" * 40
        got = run.shared(REPO, blobs)
        self.assertIn(f"{REL}/run.py", got)
        self.assertFalse(any(u.startswith(f"{REL}/run.py::") for u in got))

    def test_unparseable_run_bytes_count_run_py_whole(self):
        # committed conflict markers, a null byte: the bytes parse as no Python, so run.py counts whole, no raise
        for junk in (b"<<<<<<< HEAD\nx = 1\n=======\nx = 2\n>>>>>>> main\n", b"x = 1\x00\n"):
            blobs = _blobs()
            sha = hashlib.sha1(b"blob %d\0" % len(junk) + junk).hexdigest()
            blobs[f"{REL}/run.py"] = "100644 " + sha
            with mock.patch.object(run, "_blob_bytes", return_value=junk):
                got = run.shared(REPO, blobs)
            self.assertIn(f"{REL}/run.py", got, junk)
            self.assertFalse(any(u.startswith(f"{REL}/run.py::") for u in got), junk)

    def test_symlinked_run_py_counts_whole(self):
        # a run.py committed as a symlink: its link text ('real.py') parses as Python with no defs, so it must not
        # pass for run.py's defs (an empty set would let an edit to the file it points to leave classes cached green)
        link = b"real.py"
        sha = hashlib.sha1(b"blob %d\0" % len(link) + link).hexdigest()
        blobs = _blobs()
        blobs[f"{REL}/run.py"] = "120000 " + sha
        with mock.patch.object(run, "_blob_bytes", return_value=link):
            got = run.shared(REPO, blobs)
        self.assertIn(f"{REL}/run.py", got)
        self.assertFalse(any(u.startswith(f"{REL}/run.py::") for u in got))

    def test_missing_files_add_nothing(self):
        self.assertEqual(run.shared(REPO, {}), set())


class EditsMoveDigests(unittest.TestCase):
    """the units a digest takes (run.units): a body edit to scheduling code moves no shared unit, a body edit to a
    shared def moves exactly that unit, a signature edit moves the module part."""

    def setUp(self):
        with open(RUN_PY, encoding="utf-8") as f:
            self.src = f.read()
        self.funcs, self.rest = run.units(self.src)
        self.shared = {u.split("::", 1)[1] for u in run.shared(REPO, _blobs()) if "::" in u and u.startswith(f"{REL}/run.py::")}

    def edited(self, old, new):
        self.assertEqual(self.src.count(old), 1, old)
        return run.units(self.src.replace(old, new, 1))

    def body_edited(self, name):
        """The units with one line more at the top of the body of the module's function `name`, whatever its signature is today."""
        (node,) = [n for n in ast.parse(self.src).body if isinstance(n, ast.FunctionDef) and n.name == name]
        lines, first = self.src.splitlines(keepends=True), node.body[0]
        self.assertGreater(first.lineno, node.lineno, name)
        lines.insert(first.lineno - 1, " " * first.col_offset + "_probe_t5093 = 1\n")
        return run.units("".join(lines))

    def test_scheduling_body_edit_keeps_shared_units(self):
        funcs, rest = self.body_edited("_suite")
        self.assertNotEqual(funcs["_suite"], self.funcs["_suite"])  # the edit is seen ...
        self.assertEqual(rest, self.rest)  # ... and it is a body, not the module part
        for name in self.shared:
            self.assertEqual(funcs.get(name), self.funcs.get(name), name)

    def test_part_adder_edit_moves_its_unit(self):  # T-14229: the judging and the scheduling add a class's parts one way
        self.assertIn("add_part", self.shared)
        funcs, rest = self.body_edited("add_part")
        self.assertNotEqual(funcs["add_part"], self.funcs["add_part"])
        self.assertEqual(rest, self.rest)

    def test_owner_edit_moves_its_unit(self):
        # the judging map: a job's class, read by whole_green and red_inputs, so an edit to it reruns every class
        self.assertIn("_owner_of", self.shared)
        funcs, rest = self.body_edited("_owner_of")
        self.assertNotEqual(funcs["_owner_of"], self.funcs["_owner_of"])
        self.assertEqual(rest, self.rest)

    def test_shared_def_body_edit_moves_its_unit(self):
        funcs, rest = self.body_edited("covered")
        self.assertNotEqual(funcs["covered"], self.funcs["covered"])
        self.assertEqual(rest, self.rest)

    def test_module_part_edit_moves_rest(self):
        funcs, rest = self.edited('OPERATOR_SWITCHES.add("CARGO_CAP_BYTES")', 'OPERATOR_SWITCHES.add("CARGO_CAP_BYTES_T5093")')
        self.assertNotEqual(rest, self.rest)


class JudgingIsOneFunction(unittest.TestCase):
    def owner(self, job):
        return job.rsplit(".", 1)[0]

    def test_green_whole_class_is_recorded(self):
        ids = ["m.C.t1", "m.C.t2"]
        parts = {"m.C": ["m.C.t1", "m.C.t2"]}
        results = [("m.C.t1", 0, "", 1, 0.1), ("m.C.t2", 0, "", 1, 0.1)]
        with mock.patch.dict(run.COVERED, {"m.C.t1": "f x", "m.C.t2": "f y"}):
            new, cov = run.whole_green(results, self.owner, ids, parts)
        self.assertEqual(new, {"m.C": 2})
        self.assertEqual(cov["m.C"], ["f x", "f y"])  # what each job recorded, in order

    def test_skip_or_red_or_unrecorded_is_not_recorded(self):
        ids = ["m.C.t1", "m.C.t2"]
        parts = {"m.C": ["m.C.t1", "m.C.t2"]}
        with mock.patch.dict(run.COVERED, {"m.C.t1": "x", "m.C.t2": "y"}):
            skipped = [("m.C.t1", 0, "", 1, 0.1), ("m.C.t2", 0, "skipped=1", 0, 0.1)]
            red = [("m.C.t1", 0, "", 1, 0.1), ("m.C.t2", 1, "", 1, 0.1)]
            self.assertEqual(run.whole_green(skipped, self.owner, ids, parts)[0], {})
            self.assertEqual(run.whole_green(red, self.owner, ids, parts)[0], {})
        with mock.patch.dict(run.COVERED, {"m.C.t1": "x"}, clear=True):
            green = [("m.C.t1", 0, "", 1, 0.1), ("m.C.t2", 0, "", 1, 0.1)]
            self.assertEqual(run.whole_green(green, self.owner, ids, parts)[0], {})  # t2 recorded nothing

    def test_class_run_on_a_worker_is_not_recorded(self):  # T-11091 (trunk): a worker's pass is never cached
        ids = ["m.C.t1", "m.C.t2"]
        parts = {"m.C": ["m.C.t1", "m.C.t2"]}
        results = [("m.C.t1", 0, "", 1, 0.1), ("m.C.t2", 0, "", 1, 0.1)]
        with mock.patch.dict(run.COVERED, {"m.C.t1": "f x", "m.C.t2": "f y"}), \
                mock.patch.object(run, "REMOTE_RAN", {"m.C.t1"}):  # a job a worker ran: its class is not cached
            self.assertEqual(run.whole_green(results, self.owner, ids, parts)[0], {})


if __name__ == "__main__":
    unittest.main()
