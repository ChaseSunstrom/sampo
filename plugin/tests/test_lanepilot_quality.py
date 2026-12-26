"""T-8683..T-8687 (quality round 2): the builder report's claims cite test nodes (a claim with no node, or a node that
does not exist, is refused at the return); the brief lists boundary rows for the signatures the task touches and a report
that skips one is refused; the brief lists the existing helpers for what the task builds and a near-copy is refused
without a reason; the brief carries each touched range's recent commit subjects; a command refused in a round is a dead
end every later round of the same lane is told about. The pure rules live in sampo.quality."""
import os
import shutil
import subprocess
import tempfile
import unittest
import unittest.mock
from types import SimpleNamespace

import helpers  # noqa: F401 (puts plugin/lib on sys.path)
from sampo import hooks
from sampo import quality as q


def git(root, *a):
    return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, check=True).stdout


class ClaimsCited(unittest.TestCase):
    """T-8683: every behavioural claim names the test node that shows it."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="quality-claims-")
        os.makedirs(os.path.join(self.root, "plugin", "tests"))
        with open(os.path.join(self.root, "plugin", "tests", "test_x.py"), "w") as f:
            f.write("class TestX:\n    def test_empty_case(self):\n        pass\n")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_claim_without_node_is_refused(self):
        report = "Claims:\n- handles the empty case\n- rejects None\n\nNoticed: none\n"
        bad = q.refused_claims(report, self.root)
        self.assertTrue(any("handles the empty case" in r for r in bad), bad)

    def test_claim_with_missing_node_is_refused(self):
        report = "Claims:\n- handles the empty case -> plugin/tests/test_x.py::TestX::test_gone\n"
        bad = q.refused_claims(report, self.root)
        self.assertTrue(any("test_gone" in r for r in bad), bad)

    def test_claim_with_existing_node_passes(self):
        report = "Claims:\n- handles the empty case -> plugin/tests/test_x.py::TestX::test_empty_case\n"
        self.assertEqual(q.refused_claims(report, self.root), [])

    def test_report_without_claims_block_is_not_refused(self):
        self.assertEqual(q.refused_claims("Done.\nNoticed: none\n", self.root), [])

    def test_a_builder_return_without_a_claims_block_is_refused(self):  # T-8683
        bad = q.refused_claims("Done.\nNoticed: none\n", self.root, required=True)
        self.assertEqual(len(bad), 1, bad)
        self.assertIn("no Claims block", bad[0])
        self.assertEqual(q.refused_claims("Claims:\n- ok -> plugin/tests/test_x.py::TestX::test_empty_case\n",
                                          self.root, required=True), [])


class FixLines(unittest.TestCase):
    """T-8667: a FIX return states its class, an edge line and a sibling line, or it is refused."""

    def test_a_fix_return_without_the_three_lines_is_refused(self):
        bad = q.return_refusals("", "", None, "", "Fixed it.\n", fix=True)
        self.assertEqual(len(bad), 3, bad)
        for word in ("`class:`", "`edge:", "`sibling:"):
            self.assertTrue(any(word in x for x in bad), (word, bad))

    def test_a_fix_return_with_the_three_lines_passes(self):
        good = ("class: pagination drops the last page\n"
                "edge: empty list -> plugin/tests/test_x.py::TestX::test_empty_case\n"
                "sibling: pkg/b.py:4 -> fixed\n")
        self.assertEqual(q.return_refusals("", "", None, "", good, fix=True), [])

    def test_a_sibling_marked_not_affected_passes(self):
        self.assertEqual(q.fix_refusals("class: x\nedge: a -> b\nsibling: pkg/b.py:4 -> not affected\n"), [])

    def test_the_lines_are_not_asked_of_a_non_fix_return(self):
        self.assertEqual(q.return_refusals("", "", None, "", "Done.\n"), [])

    def test_the_brief_asks_for_the_three_lines(self):
        text = "\n".join(q.fix_report_lines())
        for word in ("class:", "edge:", "sibling:"):
            self.assertIn(word, text)


class BoundaryRows(unittest.TestCase):
    """T-8684: a function named in the task gets its boundary inputs; each row needs its own answer: a test node that
    exists, or a waiver with its reason."""

    SRC = "def f(path: str, n: int):\n    return path * n\n"
    NODE = "plugin/tests/test_x.py::TestX::test_empty_case"
    ANSWERS = [f"f(path): empty -> {NODE}", "f(path): None waived: the caller never passes None",
               f"f(path): unicode -> {NODE}", f"f(n): zero -> {NODE}", f"f(n): negative -> {NODE}",
               "f(n): None waived: typed int at the call site"]

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="quality-rows-")
        os.makedirs(os.path.join(self.root, "plugin", "tests"))
        with open(os.path.join(self.root, "plugin", "tests", "test_x.py"), "w") as f:
            f.write("class TestX:\n    def test_empty_case(self):\n        pass\n")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_rows_for_str_and_int_params(self):
        rows = q.boundary_rows(self.SRC)
        words = {r.word for r in rows}
        for w in ("empty", "None", "negative", "unicode"):
            self.assertIn(w, words, rows)

    def test_report_that_skips_a_row_is_refused(self):
        rows = q.boundary_rows(self.SRC)
        missing = q.missing_rows("\n".join(self.ANSWERS[:-1]), rows, self.root)
        self.assertEqual(missing, ["f(n): None"])

    def test_report_that_answers_every_row_passes(self):
        rows = q.boundary_rows(self.SRC)
        self.assertEqual(q.missing_rows("\n".join(self.ANSWERS), rows, self.root), [])

    def test_bare_words_in_prose_answer_no_row(self):  # the old check passed any report that said the words
        rows = q.boundary_rows(self.SRC)
        report = "empty, None, zero, negative and unicode all covered by tests."
        self.assertEqual(len(q.missing_rows(report, rows, self.root)), 6)

    def test_an_answer_naming_a_missing_node_is_refused(self):
        rows = q.boundary_rows(self.SRC)
        report = "\n".join(self.ANSWERS[:-1] + ["f(n): None -> plugin/tests/test_x.py::TestX::test_gone"])
        self.assertEqual(q.missing_rows(report, rows, self.root), ["f(n): None"])

    def test_an_answer_that_names_another_function_does_not_count(self):
        rows = q.boundary_rows(self.SRC + "def g(s: str):\n    return s\n")
        report = "\n".join(self.ANSWERS)
        self.assertIn("g(s): empty", q.missing_rows(report, rows, self.root))


class ReuseInventory(unittest.TestCase):
    """T-8685: the helpers that already exist for the task's words are listed; a near-copy needs a reason."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="quality-reuse-")
        os.makedirs(os.path.join(self.root, "lib"))
        with open(os.path.join(self.root, "lib", "dur.py"), "w") as f:
            f.write("def parse_duration(text):\n    return int(text.rstrip('s'))\n\n"
                    "def format_size(n):\n    return str(n)\n")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_inventory_lists_the_existing_helper(self):
        lines = q.inventory(self.root, "a task about parsing durations")
        self.assertTrue(any("parse_duration" in x for x in lines), lines)
        self.assertFalse(any("format_size" in x for x in lines), lines)

    def test_inventory_names_top_level_functions_with_their_lines(self):
        # T-13806: a line scan, not ast.parse of every file: a method or a private helper is not listed
        with open(os.path.join(self.root, "zoo.py"), "w") as f:
            f.write("import os\n\nclass Pen:\n    def zebra_feed(self):\n        pass\n\n\n"
                    "def _zebra_hidden():\n    pass\n\n\ndef zebra_stripes(s):\n    return s\n")
        lines = q.inventory(self.root, "count the zebra stripes")
        self.assertIn("zoo.py:12 zebra_stripes", lines)
        self.assertFalse(any("zebra_feed" in x or "_zebra_hidden" in x for x in lines), lines)

    def test_named_helpers_beat_alphabetical_matches_even_with_a_small_limit(self):
        for file in ("a.py", "b.py"):
            with open(os.path.join(self.root, file), "w") as f:
                f.write("def parse_task(): pass\ndef parse_item(): pass\ndef parse_word(): pass\n")
        with open(os.path.join(self.root, "z.py"), "w") as f:
            f.write("def parse_duration(): pass\n\ndef parse_unit(): pass\n")
        lines = q.inventory(self.root, "Edit parse_duration and parse_unit to parse each item", limit=2,
                            preferred={"z.py"})
        self.assertEqual(set(lines), {"z.py:1 parse_duration", "z.py:3 parse_unit"})

    def test_short_explicit_async_name_is_not_stemmed_away(self):
        with open(os.path.join(self.root, "a.py"), "w") as f:
            f.write("async def go(): pass\n")
        self.assertEqual(q.inventory(self.root, "go()"), ["a.py:1 go"])

    def test_word_overlap_and_exact_helper_precede_generic_matches(self):
        with open(os.path.join(self.root, "a.py"), "w") as f:
            f.write("def parse_only(): pass\n")
        self.assertEqual(q.inventory(self.root, "Handle parsing durations", limit=1), ["lib/dur.py:1 parse_duration"])
        self.assertEqual(q.inventory(self.root, "Use format_size to parse durations", limit=1), ["lib/dur.py:4 format_size"])

    def test_near_copy_without_reason_is_refused(self):
        added = "def parse_length(text):\n    return int(text.rstrip('s'))\n"
        existing = "def parse_duration(text):\n    return int(text.rstrip('s'))\n"
        self.assertTrue(q.near_copies(added, existing, report="done"))

    def test_near_copy_with_a_reason_passes(self):
        added = "def parse_length(text):\n    return int(text.rstrip('s'))\n"
        existing = "def parse_duration(text):\n    return int(text.rstrip('s'))\n"
        self.assertEqual(q.near_copies(added, existing, report="reuse: parse_duration is for minutes only"), [])

    def test_each_comparison_parses_each_module_once_and_keeps_the_ratios(self):
        from unittest import mock
        added = "def pretty_a(): return 1234567890\ndef pretty_b(): return 1234567891"
        old = "def existing(): return 1234567890\ndef different(): return 'not alike'"
        with mock.patch.object(q.ast, "parse", wraps=q.ast.parse) as parse:
            self.assertEqual(q.near_copies(added, old), ["pretty_a ~ existing (1.00)", "pretty_b ~ existing (0.94)"])
        self.assertEqual(parse.call_count, 2)

    def test_pruning_keeps_every_match_at_the_exact_threshold(self):
        import difflib
        for a, b in (("abc", "abcd"), ("aaaa", "b"), ("a"*225, "a"*224 + "b"), ("雪", "晴"), ("x", "x")):
            left = "return " + repr(a)
            right = "return " + repr(b)
            ratio = difflib.SequenceMatcher(None, left, right).ratio()
            new, old = "def added(): " + left, "def prior(): " + right
            self.assertEqual(q.near_copies(new, old, threshold=ratio), [f"added ~ prior ({ratio:.2f})"])
            self.assertFalse(q.near_copies(new, old, threshold=ratio + .0001))

    def test_reuse_report_never_opens_the_tree_to_compare_other_functions(self):
        from unittest import mock
        with mock.patch.object(q, "_py_files", return_value=[]) as walk:
            q.return_refusals(self.root, "", None, "handle dates", "reuse: duration is different",
                              ["lib/dur.py"])
        walk.assert_not_called()

    def test_same_named_helper_in_another_file_is_a_near_copy(self):  # T-8685
        added = "def parse_duration(text):\n    return int(text.rstrip('s'))\n"
        existing = "def parse_duration(text):\n    return int(text.rstrip('s'))\n"
        self.assertEqual(q.near_copies(added, existing, report="done"), ["parse_duration ~ parse_duration (1.00)"])

    def test_inventory_line_carries_the_helpers_first_doc_line(self):  # T-8685
        with open(os.path.join(self.root, "lib", "dur.py"), "w") as f:
            f.write('def parse_duration(text):\n    """Parse a duration into seconds.\n\n    Details.\n    """\n'
                    "    return int(text.rstrip('s'))\n")
        self.assertEqual(q.inventory(self.root, "a task about parsing durations", limit=1),
                         ["lib/dur.py:1 parse_duration: Parse a duration into seconds."])

    def test_inventory_parses_each_row_file_once_not_once_per_matching_name(self):  # T-8685 review
        for n in range(3):  # 90 matching functions over three files: the rows name a few of them
            with open(os.path.join(self.root, "lib", f"many{n}.py"), "w") as f:
                f.write("".join(f"def parse_item_{n}_{k}(text):\n    \"\"\"Doc {k}.\"\"\"\n    return text\n\n"
                                for k in range(30)))
        real = q.ast.parse
        with unittest.mock.patch.object(q.ast, "parse", side_effect=real) as parse:
            rows = q.inventory(self.root, "parse items", limit=3)
        self.assertEqual(len(rows), 3, rows)
        self.assertLessEqual(parse.call_count, len({r.split(":")[0] for r in rows}), "one parse per file of the rows")
        self.assertTrue(all(": Doc " in r for r in rows), rows)

    def test_different_code_is_not_a_near_copy(self):
        added = "def render(items):\n    return [x * 2 for x in items if x]\n"
        existing = "def parse_duration(text):\n    return int(text.rstrip('s'))\n"
        self.assertEqual(q.near_copies(added, existing, report="done"), [])


class RangeHistory(unittest.TestCase):
    """T-8686: a range's recent commit subjects are in the brief."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="quality-history-")
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@example.invalid")
        git(self.root, "config", "user.name", "t")
        self.path = os.path.join(self.root, "mod.py")
        for i, subject in enumerate(("first change", "second change", "third change")):
            with open(self.path, "w") as f:
                f.write(f"def g():\n    return {i}\n")
            git(self.root, "add", "mod.py")
            git(self.root, "commit", "-q", "-m", subject)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_three_changes_show_three_subjects(self):
        text = "\n".join(q.range_history(self.root, ["mod.py"]))
        for subject in ("first change", "second change", "third change"):
            self.assertIn(subject, text)

    def test_a_function_span_skips_a_later_commit_to_other_lines(self):
        """T-8686: a function's history is git log -L on its lines, so a later edit to another function of the same file
        does not hide its own commits."""
        path = os.path.join(self.root, "two.py")
        versions = (("def f():\n    return 0\n\ndef g():\n    return 0\n", "make two"),
                    ("def f():\n    return 1\n\ndef g():\n    return 0\n", "change f"),
                    ("def f():\n    return 1\n\ndef g():\n    return 2\n", "unrelated g edit"))
        for src, subject in versions:
            with open(path, "w") as f:
                f.write(src)
            git(self.root, "add", "two.py")
            git(self.root, "commit", "-q", "-m", subject)
        with open(path) as f:
            spans = {"two.py": q.function_spans(f.read(), {"f"})}
        text = "\n".join(q.range_history(self.root, ["two.py"], spans=spans))
        self.assertIn("change f", text)
        self.assertNotIn("unrelated g edit", text)
        self.assertIn("unrelated g edit", "\n".join(q.range_history(self.root, ["two.py"])))


class HistoryCap(unittest.TestCase):
    """T-8686: git log -L costs about a second a function on a long history, so a brief reads it for three functions."""

    def test_a_brief_asks_for_at_most_three_function_spans(self):
        src = "".join(f"def f{i}(x):\n    return x\n\n" for i in range(5))
        with unittest.mock.patch.object(q, "range_history", return_value=[]) as rh:
            q.brief_block("/nonexistent-root", "T-1", "/nonexistent-dead", " ".join(f"f{i}" for i in range(5)),
                          {"m.py": src})
        self.assertEqual(sum(len(v) for v in rh.call_args.kwargs["spans"].values()), q._HISTORY_FNS)


class DeadEnds(unittest.TestCase):
    """T-8687: a command refused in one round is a dead end for the lane's later rounds."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quality-deadends-")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_refused_command_from_report_is_listed_for_the_next_round(self):
        report = "Refused: sampo task finish T-1 --audit x -> refused: the lock is held by another session\n"
        q.record_from_report(self.dir, "T-1", report)
        lines = q.dead_end_lines(self.dir, "T-1")
        self.assertTrue(any("sampo task finish T-1" in x and "lock is held" in x for x in lines), lines)

    def test_other_lane_does_not_see_it(self):
        q.record_from_report(self.dir, "T-1", "Refused: make build -> refused: no compiler\n")
        self.assertEqual(q.dead_end_lines(self.dir, "T-2"), [])

    def test_command_refused_twice_is_marked_not_to_retry(self):
        q.record_from_report(self.dir, "T-1", "Refused: make build -> refused: no compiler\n")
        q.record_from_report(self.dir, "T-1", "Refused: make build -> refused: no compiler\n")
        lines = q.dead_end_lines(self.dir, "T-1")
        self.assertTrue(any("do not retry" in x for x in lines), lines)


class ReturnHook(unittest.TestCase):
    """T-8683..T-8687 at the builder's return, through hooks._report_refusals on a real lane repo: an unsourced claim, an
    uncovered boundary row and a near-copy of a function elsewhere in the tree are each refused; a refused command is a
    dead end. The fixture round adds sum_all, the same body as total in pkg/util.py."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="quality-return-")
        self.dead = os.path.join(self.root, "project")
        os.makedirs(os.path.join(self.root, "lane", "pkg"))
        self.lane = os.path.join(self.root, "lane")
        os.makedirs(os.path.join(self.lane, "tests"))
        git(self.lane, "init", "-q")
        git(self.lane, "config", "user.email", "t@example.invalid")
        git(self.lane, "config", "user.name", "t")
        body = "def total(xs: list):\n    s = 0\n    for x in xs:\n        s += x\n    return s\n"
        self.write("pkg/util.py", body)
        self.write("pkg/mod.py", "def other(n: int):\n    return n\n")
        self.write("tests/test_mod.py", "class TestMod:\n    def test_sum_all(self):\n        pass\n")
        git(self.lane, "add", ".")
        git(self.lane, "commit", "-q", "-m", "base")
        self.base = git(self.lane, "rev-parse", "HEAD").strip()
        self.write("pkg/mod.py", "def other(n: int):\n    return n\n\n"
                   "def sum_all(xs: list):\n    s = 0\n    for x in xs:\n        s += x\n    return s\n")
        git(self.lane, "add", ".")
        git(self.lane, "commit", "-q", "-m", "add sum_all")
        self.p = SimpleNamespace(dir=self.dead)
        self.b = SimpleNamespace(id="T-1", title="add sum_all", type="FEATURE", meta={"base": self.base},
                                 steps=lambda: [])

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.lane, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def refusals(self, report):
        return hooks._report_refusals(self.p, self.b, self.lane, report)

    def test_unsourced_claim_uncovered_rows_and_a_near_copy_are_refused(self):
        bad = self.refusals("Claims:\n- sum_all adds the items -> tests/test_mod.py::TestMod::test_nope\n")
        text = "\n".join(bad)
        self.assertIn("sum_all adds the items", text, bad)
        self.assertIn("boundary rows not covered: sum_all(xs): empty, sum_all(xs): None", text, bad)
        self.assertIn("near-copy of an existing function", text, bad)
        self.assertIn("sum_all ~ total", text, bad)

    def test_a_report_that_covers_rows_cites_its_claim_and_gives_a_reuse_reason_passes(self):
        good = ("Claims:\n- sum_all adds the items -> tests/test_mod.py::TestMod::test_sum_all\n\n"
                "sum_all(xs): empty -> tests/test_mod.py::TestMod::test_sum_all\n"
                "sum_all(xs): None waived: the caller refuses None\n"
                "reuse: total in pkg/util.py is the same loop; kept for the item type\n")
        self.assertEqual(self.refusals(good), [])

    def test_a_refused_command_is_a_dead_end_for_the_lane(self):
        self.refusals("Refused: sampo task finish T-1 --audit x -> refused: the lock is held\n")
        lines = q.dead_end_lines(q.ledger_dir(self.dead), "T-1")
        self.assertTrue(any("sampo task finish T-1" in x and "lock is held" in x for x in lines), lines)

    def test_a_guard_refusal_since_the_last_return_is_a_dead_end_too(self):  # T-8687: the lane's own guard_block events
        from unittest import mock
        from sampo import core as c
        events = [{"event": "guard_block", "task": "T-1", "data": {"category": "git", "detail": "git push --force origin",
                                                                  "rule": "no force push"}},
                  {"event": "guard_block", "task": "T-1", "data": {"category": "rm", "detail": ""}}]
        with mock.patch.object(c, "ledger_events", return_value=events) as read:
            self.refusals("Done.\n")
        self.assertEqual(read.call_args.kwargs["task"], "T-1")
        self.assertEqual(read.call_args.kwargs["since"], "")  # no earlier return: the whole task's record
        lines = q.dead_end_lines(q.ledger_dir(self.dead), "T-1")
        self.assertTrue(any("git push --force origin" in x and "no force push" in x for x in lines), lines)
        self.assertFalse(any("already tried: rm" in x for x in lines), lines)  # an event with no command is no dead end
        with mock.patch.object(c, "ledger_events", return_value=events):
            self.refusals("Done.\n")  # a resumed builder reads the same events again: one dead end, not two
        self.assertFalse(any("do not retry" in x for x in q.dead_end_lines(q.ledger_dir(self.dead), "T-1")))


class FixPromptDeadEnds(unittest.TestCase):
    """T-8687: a fix round's prompt names what the lane already tried and was refused, as data."""

    def test_the_fix_prompt_lists_the_lanes_dead_ends(self):
        from unittest import mock
        from sampo import lanepilot
        dead = tempfile.mkdtemp(prefix="quality-fixprompt-")
        self.addCleanup(shutil.rmtree, dead, True)
        q.record(q.ledger_dir(dead), "T-1", "sampo task finish T-1 --audit x", "refused: the lock is held")
        p = SimpleNamespace(dir=dead)
        b = SimpleNamespace(id="T-1", title="t", meta={}, section=lambda name: "", acceptance=lambda: [], steps=lambda: [],
                            verify_cmds=lambda: [])
        with mock.patch("sampo.steer.task_steers", return_value=[]):
            text = lanepilot.fix_prompt(p, b, ["the parser drops empty input"], 1)
        self.assertIn("Already tried in this lane", text)
        self.assertIn("sampo task finish T-1 --audit x -> refused: the lock is held", text)


class BriefBlock(unittest.TestCase):
    """The brief's quality lines: the boundary rows of a named function, the history and the dead ends of the lane."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="quality-brief-")
        self.dead = os.path.join(self.root, "deadends")
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@example.invalid")
        git(self.root, "config", "user.name", "t")
        with open(os.path.join(self.root, "mod.py"), "w") as f:
            f.write("def f(path: str, n: int):\n    return path * n\n")
        git(self.root, "add", "mod.py")
        git(self.root, "commit", "-q", "-m", "add f")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_brief_lists_rows_history_and_the_claim_format(self):
        src = "def f(path: str, n: int):\n    return path * n\n"
        q.record(self.dead, "T-9", "make build", "no compiler")
        lines = q.brief_block(self.root, "T-9", self.dead, "fix f", {"mod.py": src})
        text = "\n".join(lines)
        self.assertIn("f(path): unicode", text)
        self.assertIn("mod.py: add f", text)
        self.assertIn("already tried: make build -> no compiler", text)
        self.assertIn("Claims", text)


if __name__ == "__main__":
    unittest.main()
