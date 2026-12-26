# run-cache: plugin/lib/sampo/cli.py plugin/tests/run.py plugin/tests/runcover.py
"""T-5098: cli's _build_parser is keyed per verb. A class that ran one verb records its segment (`_build_parser@VERB`:
the code before the first add() plus the verb's own statements), not the whole builder, so a flag on one verb reruns
only the classes that parsed that verb; a class that built every verb still reaches all of them."""
import ast
import hashlib
import re
import shutil
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLI = os.path.join("plugin", "lib", "sampo", "cli.py")  # repo-relative, as run.py keys it

BUILDER = '''def _build_parser(only=None):
    prog = _prog()
    ap = _Parser(prog=prog)
    tiered = []

    def add(name, fn, *, tier, **kw):
        tiered.append((tier[1], tier[0], name))
        if only is not None and only != name:
            return _Skip()
        s = sp.add_parser(name, **kw)
        return s

    s = add("help", cmd_help, tier=("Finding your way", 200), help="every command")
    s.add_argument("--json", action="store_true")
    s = add("status", cmd_status, tier=("Every task", 1), help="the state")
    s.add_argument("--all", action="store_true")
    return ap
'''

CHILD = '''
import json, os, sys
sys.path[:0] = [os.environ["TESTS"], os.environ["LIB"]]
import runcover
seen = []
sys.addaudithook(lambda ev, args: seen.append(list(args)) if ev == "sampo.parser" else None)
runcover.setup(sys.executable)
from sampo import cli
cli._build_parser(only=os.environ["ONLY"] or None)
print(json.dumps(seen))
'''


def units_of(text):
    funcs, _rest = run.units(text)
    return {k: v for k, v in funcs.items() if "@" in k}


class SegmentsOfTheBuilder(unittest.TestCase):
    def test_units_split_the_builder_at_each_add_call(self):
        got = units_of(BUILDER)
        self.assertEqual(sorted(got), ["_build_parser@", "_build_parser@help", "_build_parser@status"])

    def test_a_flag_on_one_verb_moves_only_that_verb(self):
        before = units_of(BUILDER)
        after = units_of(BUILDER.replace('s.add_argument("--all", action="store_true")',
                                         's.add_argument("--every", action="store_true")'))
        self.assertEqual(before["_build_parser@help"], after["_build_parser@help"])
        self.assertNotEqual(before["_build_parser@status"], after["_build_parser@status"])

    def test_code_before_the_first_add_moves_every_verb(self):
        before = units_of(BUILDER)
        after = units_of(BUILDER.replace('prog = _prog()', 'prog = _prog() or "x"'))
        for verb in before:
            self.assertNotEqual(before[verb], after[verb], verb)

    def test_a_verb_added_between_two_moves_neither_neighbour(self):
        before = units_of(BUILDER)
        more = BUILDER.replace('    s = add("status"', '    s = add("extra", cmd_extra, tier=("Every task", 2))\n'
                                                       '    s = add("status"')
        after = units_of(more)
        self.assertEqual(sorted(after), ["_build_parser@", "_build_parser@extra", "_build_parser@help",
                                         "_build_parser@status"])
        for verb in ("_build_parser@help", "_build_parser@status"):
            self.assertEqual(before[verb], after[verb], verb)

    def test_a_verb_registered_by_a_loop_takes_the_shared_part(self):
        # cli's own builder registers its tool verbs in a loop over a table: no verb of its own, so it's shared
        loop = BUILDER.replace('    s = add("help", cmd_help, tier=("Finding your way", 200), help="every command")\n',
                               '    for name in TOOLS:\n        s = add(name, cmd_help, tier=("Finding your way", 200))\n')
        got = units_of(loop)
        self.assertEqual(sorted(got), ["_build_parser@", "_build_parser@status"])
        edited = loop.replace('s = add(name, cmd_help, tier=("Finding your way", 200))',
                              's = add(name, cmd_help, tier=("Finding your way", 201))')
        after = units_of(edited)
        self.assertNotEqual(got["_build_parser@"], after["_build_parser@"])
        self.assertNotEqual(got["_build_parser@status"], after["_build_parser@status"])

    def test_a_statement_that_does_not_touch_the_verbs_parser_is_shared(self):
        # review: an import after a verb's add() that a later tool loop reads must move the shared part, not the verb's
        src = BUILDER.replace('    s = add("status"', '    from sampo import instr\n    s = add("status"')
        before = units_of(src)
        after = units_of(src.replace("from sampo import instr", "from sampo import instr2 as instr"))
        for verb in before:  # shared: a verb the code didn't split out, and each split one, all read it
            self.assertNotEqual(before[verb], after[verb], verb)

    def test_a_name_bound_under_one_verb_and_read_by_a_later_one_is_every_verbs(self):  # T-14174
        # group is help's (bound on help's parser); extra's registration reads it, so a change to its binding moves both
        src = BUILDER.replace('    s.add_argument("--json", action="store_true")\n',
                              '    s.add_argument("--json", action="store_true")\n'
                              '    group = s.add_argument_group("json options")\n')
        src = src.replace('    return ap', '    add("extra", cmd_status, tier=("Every task", 2), help="x", parents=[group])\n'
                                              '    return ap')
        before = units_of(src)
        after = units_of(src.replace('"json options"', '"json flags"'))
        for verb in ("_build_parser@help", "_build_parser@extra"):
            self.assertNotEqual(before[verb], after[verb], verb)

    def test_a_flag_after_a_bare_add_stays_on_the_verb_it_belongs_to(self):
        # review: a bare add("extra") resets the verb; a later s.add_argument on the status parser is still status's
        src = BUILDER.replace('    s.add_argument("--all", action="store_true")\n',
                              '    s.add_argument("--all", action="store_true")\n'
                              '    add("extra", cmd_status, tier=("Every task", 2), help="x")\n'
                              '    s.add_argument("--more", action="store_true")\n')
        before = units_of(src)
        after = units_of(src.replace('"--more"', '"--other"'))
        self.assertNotEqual(before["_build_parser@status"], after["_build_parser@status"])
        # the flag is status's own: the bare add's verb, help, and the shared part must not move (review: a misfiled
        # shared flag moved them all while the status check above still passed)
        for verb in ("_build_parser@", "_build_parser@help", "_build_parser@extra"):
            self.assertEqual(before[verb], after[verb], verb)

    def test_a_statement_on_a_derived_parser_is_its_verbs_part(self):
        # cli's `task` registers its subcommands on tsp and t, not s: a flag on one moves that verb's digest only
        src = BUILDER.replace('    return ap', '    tsp = s.add_subparsers(dest="x")\n'
                                              '    t = tsp.add_parser("plan")\n'
                                              '    t.add_argument("--file")\n'
                                              '    return ap')
        edited = src.replace('t.add_argument("--file")', 't.add_argument("--files")')
        self.assertEqual(digest_of(src, "help"), digest_of(edited, "help"))
        self.assertNotEqual(digest_of(src, "status"), digest_of(edited, "status"))

    def test_a_helper_that_registers_a_verb_is_that_verbs_part(self):
        # review: `t = tadd("plan")` registers plan, not the verb added before it: a flag on t moves plan's part only
        src = BUILDER.replace('    s = add("help"', '    def tadd(name):\n'
                                                   '        return add(name, cmd_plan, tier=("Every task", 3))\n\n'
                                                   '    s = add("help"')
        src = src.replace("    return ap", '    t = tadd("plan")\n    t.add_argument("--file")\n    return ap')
        edited = src.replace('t.add_argument("--file")', 't.add_argument("--files")')
        self.assertEqual(digest_of(src, "help"), digest_of(edited, "help"))
        self.assertEqual(digest_of(src, "status"), digest_of(edited, "status"))
        self.assertNotEqual(digest_of(src, "plan"), digest_of(edited, "plan"))

    def test_a_helper_that_only_adds_subcommands_stays_with_its_parent(self):
        # cli's tadd adds subcommands to a parent's subparsers and calls no add(): `t = tadd("plan")` is the parent verb's
        # part (the run cache records the parent only), so a flag on t moves that verb's digest
        src = BUILDER.replace('    s = add("help"', '    def tadd(name):\n'
                                                   '        return sp.add_parser(name)\n\n'
                                                   '    s = add("help"')
        src = src.replace("    return ap", '    t = tadd("plan")\n    t.add_argument("--file")\n    return ap')
        edited = src.replace('t.add_argument("--file")', 't.add_argument("--files")')
        self.assertEqual(digest_of(src, "help"), digest_of(edited, "help"))
        self.assertNotEqual(digest_of(src, "status"), digest_of(edited, "status"))

    def test_a_verb_the_builder_does_not_name_takes_the_shared_part(self):
        # a verb that no direct add() names (cli registers its tool verbs from a table) takes the shared part only:
        # a flag on a split verb moves none of it, and the shared code moves it
        edited = BUILDER.replace('s.add_argument("--all", action="store_true")',
                                 's.add_argument("--every", action="store_true")')
        shared = BUILDER.replace('prog = _prog()', 'prog = _prog() or "x"')
        self.assertEqual(digest_of(BUILDER, "nosuch"), digest_of(BUILDER, ""))
        self.assertEqual(digest_of(BUILDER, "nosuch"), digest_of(edited, "nosuch"))
        self.assertNotEqual(digest_of(BUILDER, "nosuch"), digest_of(shared, "nosuch"))


class TheRealLaneFlags(unittest.TestCase):  # T-11672: --keep, --until, --then-train and --at are the lane verb's own flags
    def test_editing_a_land_flag_s_help_changes_only_the_lane_unit(self):
        with open(os.path.join(ROOT, CLI)) as f:
            src = f.read()
        before = units_of(src)
        for flag, text in (("--keep", 'help="land: stay up as lanes finish: a lane'), ("--until", 'help="land --keep: stop at'),
                           ("--then-train", 'help="land: these finished lanes'), ("--at", 'help="land --then-train: the lanes')):
            with self.subTest(flag):
                self.assertEqual(src.count(text), 1, "the flag's own help, once in the file")
                at = src.index(text)
                self.assertIn(f's.add_argument("{flag}"', src[at - 120:at])
                after = units_of(src[:at] + text.replace("land", "edited land", 1) + src[at + len(text):])
                self.assertEqual({k for k in before if before[k] != after.get(k)}, {"_build_parser@lane"})


class TheRealBuilder(unittest.TestCase):
    def test_cli_builder_splits_per_verb_and_names_its_shared_part(self):
        with open(os.path.join(ROOT, CLI)) as f:
            got = units_of(f.read())
        self.assertIn("_build_parser@state", got)  # a direct registration
        self.assertIn("_build_parser@", got)  # the table loop's verbs share it
        self.assertGreater(len(got), 100)


def digest_of(text, verb):
    """run.values() of one builder part over a scratch file the way run.py reads it (its blob: git's sha of the bytes)."""
    data = text.encode("utf-8")
    sha = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.dirname(os.path.join(d, CLI)), exist_ok=True)
        with open(os.path.join(d, CLI), "wb") as f:
            f.write(data)
        blobs = {CLI: f"100644 {sha}"}
        return run.values(d, blobs)(f"{CLI}::_build_parser@{verb}")


class SegmentDigests(unittest.TestCase):
    def test_a_flag_changes_the_digest_of_its_verb_only(self):
        edited = BUILDER.replace('s.add_argument("--all", action="store_true")',
                                 's.add_argument("--every", action="store_true")')
        self.assertEqual(digest_of(BUILDER, "help"), digest_of(edited, "help"))
        self.assertNotEqual(digest_of(BUILDER, "status"), digest_of(edited, "status"))


def recorded(only):
    """The lines a child process that ran _build_parser(only=ONLY) under runcover wrote, and the sampo.parser events
    it raised."""
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "cover.txt")
        env = dict(os.environ, RUNPY_COVER=out, RUNPY_COVER_ROOTS=ROOT + os.sep, ONLY=only or "",
                   TESTS=os.path.dirname(os.path.abspath(__file__)), LIB=os.path.join(ROOT, "plugin", "lib"))
        got = subprocess.run([sys.executable, "-c", CHILD], env=env, cwd=ROOT, capture_output=True, text=True,
                             timeout=300)
        if got.returncode:
            raise AssertionError(got.stderr[-2000:])
        with open(out) as f:
            lines = set(f.read().split("\n"))
        return lines, json.loads(got.stdout.strip().splitlines()[-1])


class WhatAChildRecords(unittest.TestCase):
    def test_a_class_that_ran_one_verb_records_its_segment_not_the_builder(self):
        lines, events = recorded("state")  # a real verb of cli
        self.assertEqual(events, [["state"]])
        cli = os.path.join(ROOT, CLI)
        self.assertIn(f"c {cli} _build_parser@state", lines)
        self.assertNotIn(f"c {cli} _build_parser", lines)

    def test_a_class_that_built_every_verb_records_each_segment(self):
        lines, events = recorded("")
        names = sorted(e[0] for e in events)
        self.assertIn("help", names)
        self.assertIn("state", names)
        cli = os.path.join(ROOT, CLI)
        for name in names:
            self.assertIn(f"c {cli} _build_parser@{name}", lines)
        self.assertNotIn(f"c {cli} _build_parser", lines)


class NoVerbNamed(unittest.TestCase):
    def test_a_class_that_named_no_verb_records_every_segment(self):
        # review: only= a verb no registration names used to record nothing, so a builder edit reached no such class
        lines, events = recorded("nosuch")
        names = sorted(e[0] for e in events)
        self.assertIn("help", names)
        self.assertIn("state", names)
        cli = os.path.join(ROOT, CLI)
        for name in names:
            self.assertIn(f"c {cli} _build_parser@{name}", lines)
        self.assertNotIn(f"c {cli} _build_parser", lines)


# T-5100: the map side of the same segments (map.ran_tests names the verb a changed line falls in)
# map-links: plugin/lib/sampo/map.py
import helpers  # noqa: E402,F401  (puts the plugin lib on the path)
from sampo import map as smap  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REAL_CLI = os.path.join(os.path.dirname(HERE), "lib", "sampo", "cli.py")
FILE = "plugin/lib/sampo/cli.py"

MAP_BUILDER = '''"""A module."""
import os


def _build_parser():
    """The builder."""
    import argparse
    names = ["x", "y"]

    def add(name, **kw):
        return name

    a = add("alpha")
    a.add_argument("--first")
    a.add_argument("--second")
    # a comment between verbs
    b = add("beta")
    b.add_argument("--third")
    for n in names:
        add(n)
    return a
'''


def seg(old, new):
    """The segments the change from old to new reaches: lines of each source that differ, as a -U0 diff would give them."""
    a, b = old.splitlines(), new.splitlines()
    lo = [i + 1 for i, x in enumerate(a) if i >= len(b) or x != b[i]]
    ln = [i + 1 for i, x in enumerate(b) if i >= len(a) or x != a[i]]
    return smap.parser_segments(old, new, lo, ln)


class Segments(unittest.TestCase):
    def test_a_line_of_one_verb_reaches_that_verb_only(self):
        self.assertEqual(seg(MAP_BUILDER, MAP_BUILDER.replace('"--first"', '"--first", help="x"')), {"alpha"})
        self.assertEqual(seg(MAP_BUILDER, MAP_BUILDER.replace('"--third"', '"--third", help="x"')), {"beta"})

    def test_a_shared_statement_on_the_same_line_keeps_every_segment(self):
        mixed = MAP_BUILDER.replace('a.add_argument("--first")', 'a.add_argument("--first"); shared = 1')
        self.assertIsNone(seg(mixed, mixed.replace("shared = 1", "shared = 2")))

    def test_renaming_a_parser_target_can_make_unchanged_arguments_shared(self):
        self.assertIsNone(seg(MAP_BUILDER, MAP_BUILDER.replace('a = add("alpha")', 'x = add("alpha")')))

    def test_two_verbs_changed_together_reach_both(self):
        new = MAP_BUILDER.replace('"--first"', '"--f"').replace('"--third"', '"--t"')
        self.assertEqual(seg(MAP_BUILDER, new), {"alpha", "beta"})

    def test_a_line_before_the_first_verb_or_a_shared_statement_reaches_every_segment(self):
        self.assertIsNone(seg(MAP_BUILDER, MAP_BUILDER.replace("import argparse", "import argparse, os")))
        self.assertIsNone(seg(MAP_BUILDER, MAP_BUILDER.replace('["x", "y"]', '["x", "z"]')))
        self.assertIsNone(seg(MAP_BUILDER, MAP_BUILDER.replace("    for n in names:\n        add(n)", "    for n in names:\n        add(n + 'q')")),
                          "a verb registered by name is every verb's")

    def test_a_change_outside_the_builder_reaches_every_segment(self):
        self.assertIsNone(seg(MAP_BUILDER, MAP_BUILDER.replace("import os", "import os, sys")))

    def test_a_comment_or_blank_line_reaches_none(self):
        self.assertEqual(seg(MAP_BUILDER, MAP_BUILDER.replace("# a comment between verbs", "# another comment")), set())

    def test_a_source_that_does_not_parse_reaches_every_segment(self):
        self.assertIsNone(smap.parser_segments(MAP_BUILDER, "def (:\n", [], [1]))


class RanTests(unittest.TestCase):
    """ran_tests over a run cache holding `_build_parser@VERB` keys: a flag of one verb selects the class that ran it."""

    def run_map(self, new):
        d = tempfile.mkdtemp(prefix="segments-")
        self.addCleanup(shutil.rmtree, d, True)
        for t in ("a", "b", "c", "d"):
            os.makedirs(os.path.join(d, "tests"), exist_ok=True)
            open(os.path.join(d, "tests", f"test_{t}.py"), "w").close()
        table = [f"{FILE}::_build_parser@alpha", f"{FILE}::_build_parser@beta", f"{FILE}::_build_parser@",
                 f"{FILE}::_build_parser", "tests/test_a.py", "tests/test_b.py", "tests/test_c.py", "tests/test_d.py"]
        classes = {"test_a.A": [["d", 1, [0, 4]]], "test_b.B": [["d", 1, [1, 5]]], "test_c.C": [["d", 1, [3, 6]]],
                   "test_d.D": [["d", 1, [2, 7]]]}
        a, b = MAP_BUILDER.splitlines(), new.splitlines()
        lines = {FILE: (MAP_BUILDER, new, [i + 1 for i, x in enumerate(a) if x != b[i]], [i + 1 for i, x in enumerate(b) if x != a[i]])}
        with mock.patch.object(smap, "_run_cache", return_value=(table, classes)), \
                mock.patch.object(smap, "_diff_lines", return_value=lines):
            return smap.ran_tests(d, "B", "T", [FILE])

    def test_a_new_flag_on_one_verb_selects_its_class_and_the_whole_builders(self):
        got = self.run_map(MAP_BUILDER.replace('"--first"', '"--first", help="x"'))
        self.assertEqual(got, ["tests/test_a.py", "tests/test_c.py"], "alpha's class and the one that built every verb")

    def test_a_change_before_the_first_verb_selects_every_class_that_ran_the_builder(self):
        got = self.run_map(MAP_BUILDER.replace("import argparse", "import argparse, os"))
        self.assertEqual(got, ["tests/test_a.py", "tests/test_b.py", "tests/test_c.py", "tests/test_d.py"])


class SameRuleAsRun(unittest.TestCase):
    """The rule is written in run.py (which imports no sampo module) and in map.py: on the real cli.py both split the builder
    into the same segments, held here statement by statement."""

    @classmethod
    def setUpClass(cls):
        with open(REAL_CLI, encoding="utf-8") as f:
            cls.src = f.read()
        cls.tree = ast.parse(cls.src)
        cls.fn = next(n for n in cls.tree.body if isinstance(n, ast.FunctionDef) and n.name == "_build_parser")

    def test_each_statements_label_decides_which_run_keys_its_edit_changes(self):
        base = run._verb_units(self.tree)
        labels = smap.parser_labels(self.fn)
        self.assertEqual(len(labels), len(self.fn.body))
        # Mutate a statement in the parsed tree. Text substitution could silently skip multiline
        # calls, keywords and empty argument lists, leaving too few samples as the CLI grew.
        checked = shared = 0
        pairs = [(s, label) for s, label in zip(self.fn.body, labels)
                 if isinstance(s, (ast.Expr, ast.Assign)) and isinstance(s.value, ast.Call)
                 and not (isinstance(s.value.func, ast.Name) and s.value.func.id in {"add", "tadd"})]
        owned = [pair for pair in pairs if pair[1]]
        sample = owned[::max(1, len(owned) // 8)][:8] + [x for x in pairs if not x[1]][:3]
        for s, label in sample:
            arg = ast.copy_location(ast.Constant("__selection_probe__"), s.value)
            s.value.args.append(arg)
            try:
                got = run._verb_units(self.tree)
            finally:
                s.value.args.pop()
            moved = {k for k in base if got.get(k) != base[k]}
            if label:
                self.assertEqual(moved, {f"_build_parser@{label}"}, (s.lineno, label))
                checked += 1
            else:
                self.assertEqual(moved, set(base), (s.lineno, label))
                shared += 1
        self.assertGreater(checked, 5)
        self.assertGreater(shared, 0)

    def test_the_two_cover_the_same_verbs(self):
        verbs = {k.partition("@")[2] for k in run._verb_units(self.tree) if k.partition("@")[2]}
        labelled = {x for x in smap.parser_labels(self.fn) if x}
        self.assertEqual(verbs, labelled)


if __name__ == "__main__":
    unittest.main()
