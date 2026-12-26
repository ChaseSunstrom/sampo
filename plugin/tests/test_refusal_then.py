"""T-12265: a refusal names the command that clears it.

Every construction of PolicyError (or a subclass) in plugin/lib/sampo should pass then=<the exact command>, which cli.main
prints as the Next: line. Filling every site at once is a sweep of about 950 raises, so this is a ratchet: BASELINE holds the
count of raises without then= per module as they stand, and a module may only go down. A new refusal without then= fails
here; a fixed one shrinks its count, and the test asks for the lower number so the ratchet keeps moving.
"""
import ast
from collections import Counter, defaultdict
import glob
import json
import os
import re
import shlex
import tempfile
import unittest

from helpers import ForemanTestCase

SAMPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo"))
ROOT_ERRORS = {"PolicyError"}

# {module file: raises without then=} on trunk when the sweep began (refusal_then_baseline.json, generated from trunk by
# counts()). Only a lower number is allowed; see the test.
BASELINE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refusal_then_baseline.json")
with open(BASELINE_FILE, encoding="utf-8") as _fh:
    BASELINE = json.load(_fh)


def _name(node):
    return node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", "")


def counts(root=SAMPO):
    """Count refusals without then=, keeping only inheritance edges and call counts between modules."""
    children = defaultdict(set)
    calls = {}
    for path in sorted(glob.glob(os.path.join(root, "**", "*.py"), recursive=True)):
        missing = Counter()
        with open(path, encoding="utf-8") as fh:
            for node in ast.walk(ast.parse(fh.read())):
                if isinstance(node, ast.ClassDef):
                    for base in node.bases:
                        children[_name(base)].add(node.name)
                # A refusal built inside a helper still counts, even without a direct raise.
                elif isinstance(node, ast.Call) and not any(k.arg == "then" for k in node.keywords):
                    missing[_name(node.func)] += 1
        calls[os.path.relpath(path, root)] = missing

    # A base may appear after its subclasses. Resolve once after reading the last file.
    errors = set(ROOT_ERRORS)
    pending = list(errors)
    while pending:
        for child in children.get(pending.pop(), ()):
            if child not in errors:
                errors.add(child)
                pending.append(child)
    return {path: n for path, missing in calls.items() if (n := sum(missing[name] for name in errors))}


class RefusalsNameTheirNextCommand(unittest.TestCase):
    def test_a_refusal_wrapped_in_a_helper_call_is_counted_too(self):
        # T-12265: `raise _batch_refusal(c.PolicyError(...))` is a refusal the walk must see, or a helper hides it from the ratchet
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "lib"))
            with open(os.path.join(root, "lib", "wrapped.py"), "w", encoding="utf-8") as fh:
                fh.write("class PolicyError(Exception):\n    pass\n"
                         "def go(x):\n    raise helper(PolicyError('no'))\n"
                         "    raise helper(PolicyError('no', then='sampo x'))\n")
            self.assertEqual(counts(os.path.join(root, "lib")), {"wrapped.py": 1})

    def test_a_later_module_can_supply_the_base_without_holding_earlier_syntax_trees(self):
        import weakref
        from unittest import mock
        parse, previous = ast.parse, []

        def one_at_a_time(source):
            if previous:
                self.assertIsNone(previous.pop()(), "the previous module tree should have been released")
            tree = parse(source)
            previous.append(weakref.ref(tree))
            return tree

        with tempfile.TemporaryDirectory() as root:
            for name, source in (
                    ("a.py", "class Leaf(m.Middle): pass\nraise helper(m.Leaf('one'))\nLeaf('two')\nLeaf('ok', then='do this')"),
                    ("b.py", "class Middle(Base): pass\nMiddle('three')\nOther('ok')"),
                    ("c.py", "class Base(Other, PolicyError): pass\nclass Other(Exception): pass")):
                with open(os.path.join(root, name), "w", encoding="utf-8") as fh:
                    fh.write(source)
            with mock.patch.object(ast, "parse", side_effect=one_at_a_time):
                self.assertEqual(counts(root), {"a.py": 2, "b.py": 1})

    def test_no_module_gains_a_refusal_without_then(self):
        now = counts()
        grew = {m: (BASELINE.get(m, 0), n) for m, n in now.items() if n > BASELINE.get(m, 0)}
        self.assertEqual(grew, {}, "refusals without then= (old, new count): add then=<the command that clears it> "
                                   "at each new raise")

    def test_baseline_is_current_so_the_ratchet_moves_down(self):
        now = counts()
        stale = {m: (BASELINE[m], now.get(m, 0)) for m in BASELINE if now.get(m, 0) < BASELINE[m]}
        self.assertEqual(stale, {}, "lower these BASELINE counts to the current numbers (old, new)")


def _texts(n):
    """The strings an expression can be, an f-string's holes as {}: a constant, an f-string, a + b, a if x else b, a or b."""
    if isinstance(n, ast.Constant):
        return [n.value] if isinstance(n.value, str) else []
    if isinstance(n, ast.JoinedStr):
        return ["".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values)]
    if isinstance(n, ast.IfExp):
        return _texts(n.body) + _texts(n.orelse)
    if isinstance(n, ast.BoolOp):
        return [t for v in n.values for t in _texts(v)]
    if isinstance(n, ast.BinOp):
        return [a + b for a in _texts(n.left) or [""] for b in _texts(n.right) or [""]]
    return []


def next_commands(root=SAMPO):
    """{command: "file:line"} of each Sampo command a refusal names as its next one (then= and .then =), holes filled in."""
    out = {}
    for path in sorted(glob.glob(os.path.join(root, "**", "*.py"), recursive=True)):
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            values = [k.value for k in node.keywords if k.arg == "then"] if isinstance(node, ast.Call) else (
                [node.value] if isinstance(node, ast.Assign) and any(isinstance(t, ast.Attribute) and t.attr == "then"
                                                                    for t in node.targets) else [])
            for text in (t for v in values for t in _texts(v)):
                text = text.rpartition("&& ")[2]
                if text.split()[:1] in (["sampo"], ["fm"]) and len(text.split()) > 1 and "task {} {}" not in text:  # a verb the caller typed
                    text = re.sub(r"(--(?:ac|step)|\bedit|\bmax) \{\}", r"\1 1", text.replace("--{} {}", "--ac 1"))
                    out.setdefault(text.replace("{}", "T-1"), f"{os.path.relpath(path, root)}:{node.lineno}")
    return out


class NextCommandsParse(ForemanTestCase):
    def test_every_next_command_a_refusal_names_parses(self):  # T-8662: no refusal sends its reader to a dead command
        import contextlib
        import io
        from sampo import cli
        named = {k: v for k, v in next_commands().items() if k != "sampo task finding "}  # its arguments are the caller's own
        self.assertGreater(len(named), 14, f"the walk reads the refusals: {sorted(named)}")
        parser = cli.build_parser()
        for text, where in sorted(named.items()):
            err = io.StringIO()
            with self.subTest(next=text, where=where), contextlib.redirect_stderr(err):
                try:
                    parser.parse_args(shlex.split(text)[1:])
                except SystemExit:
                    self.fail(err.getvalue()[-400:])

    def test_the_refusals_met_most_name_the_call_that_clears_them(self):  # T-8662: ranked over 14 days of the ledger
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Slow list", "--type", "FIX", "--tier", "M", "--ac", "fast :: true",
                                 "--step", "cache it", "--json").stdout)["id"]
        for argv, want in ((("focus", tid), "sampo task plan --file PLANS.json"),
                           (("task", "step", tid, "done", "1"), f'sampo task evidence {tid} --step 1 --run "<cmd>"'),
                           (("lane", "sync", tid), f"sampo lane list {tid}")):
            with self.subTest(argv=argv):
                r = self.fm(*argv, check=False)
                nexts = [ln for ln in r.stderr.splitlines() if ln.startswith("Next: ")]
                self.assertEqual(nexts, [f"Next: {want}"], r.stderr)

    def test_a_usage_refusal_with_no_example_names_the_verbs_help(self):
        from unittest import mock
        import contextlib
        import io
        from sampo import cli
        err = io.StringIO()
        self.fm("init")
        with mock.patch.object(cli, "_usage_line", return_value=""), contextlib.redirect_stderr(err), \
                contextlib.chdir(self.repo):
            self.assertEqual(cli.main(["task", "show", "T-9999"]), 1)
        self.assertEqual([ln for ln in err.getvalue().splitlines() if ln.startswith("Next: ")], ["Next: sampo task show --help"])

    def test_a_usage_refusal_with_an_example_and_a_missing_file_each_print_one_next_line(self):
        self.fm("init")
        for argv, eg in ((("task", "step", "T-9999", "edit", "1"), True), (("intake", "--file", "gone.md"), False)):
            with self.subTest(argv=argv):
                r = self.fm(*argv, check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout)
                lines = r.stderr.splitlines()
                if eg:
                    self.assertTrue([ln for ln in lines if ln.strip().startswith("e.g.: sampo ")], r.stderr)
                self.assertEqual(len([ln for ln in lines if ln.startswith("Next: sampo ")]), 1, r.stderr)


class MostMetRefusals(ForemanTestCase):
    """T-12265: the refusals met most in the ledger's refused_command rows (14,649 by 2026-12-22), each asked through the
    CLI: its last line is the command that clears it, never the generic `sampo next`."""

    def last(self, *args):
        r = self.fm(*args, check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        return r.stderr.strip().splitlines()[-1]

    def task(self, tier="S", **kw):
        return json.loads(self.fm("task", "new", "Print a line", "--type", "FIX", "--tier", tier, "--scope", "a.py",
                                  "--ac", "it prints :: false", "--step", "print it", "--json").stdout)["id"]

    def test_next_command_prints_what_clears_a_task_refusal(self):
        t = self.task()
        self.assertEqual(self.last("task", "ac", t, "check", "1"), f'Next: sampo task evidence {t} --ac 1 --run "<cmd>"')
        self.assertEqual(self.last("task", "unblock", t), f"Next: sampo task show {t}")
        self.assertEqual(self.last("focus", self.task("M")), "Next: sampo task plan --file PLANS.json")

    def test_next_command_close_names_the_close_itself(self):
        t = self.task()
        self.fm("focus", t)
        self.assertEqual(self.last("task", "done", t), f"Next: sampo task finish {t}")


class BuilderCapRefusalNamesItsClearingCommand(unittest.TestCase):
    def test_the_builder_cap_refusal_names_the_raise_that_clears_it(self):
        # T-12265: the most-met lane refusal (lane_refused builders_cap); below the hard max the clearing command is the raise
        from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)
        from sampo import lanes
        self.assertEqual(lanes._cap_refusal(["T-1"], 2).then, "sampo lane max 3")
        self.assertEqual(lanes._cap_refusal(["T-1"], lanes.BUILDERS_MAX).then, "sampo lane list")

    def test_a_running_land_refusal_names_the_queued_land(self):
        # T-12265: the most-turned refusal (a land is already running): --wait queues behind the running land (T-14056)
        from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)
        from sampo import train
        self.assertEqual(train._land_busy("lands these lanes too").then, "sampo lane land --wait")


if __name__ == "__main__":
    unittest.main()
