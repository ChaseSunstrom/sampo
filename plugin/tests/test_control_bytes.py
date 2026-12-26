"""T-13984. Sanitize fields from outside Sampo without stripping Sampo's own diff formatting."""
import contextlib
import io
import json
from pathlib import Path
import types
import unittest

from helpers import SampoTestCase
from sampo import cli, core as c, lanes


class ControlBytes(SampoTestCase):
    def test_both_ended_and_kept_process_names_are_inert(self):
        result = {"count": 1, "ended": ["tool\x1b[0m\x07\n"], "kept": [(4, "watch\x9b")]}
        text = lanes.lane_procs_text(result)
        self.assertNotRegex(text, r"[\x00-\x1f\x7f-\x9f]")
        self.assertIn("tool", text)
        self.assertIn("watch", text)

    def test_failing_test_name_is_cleaned_after_the_original_lookup(self):
        output = "FAILED a.py::test_case\x1b[0m\x07\n"
        self.assertIn("test_case", c.failure_causes(output)[0][0])
        for rows in (c.failure_causes(output), c.failure_lines(output), c.class_lines(["name\x9b"])):
            for line in rows:
                self.assertNotRegex("".join(line), r"[\x00-\x1f\x7f-\x9f]")

    def test_refusal_quotes_the_review_without_control_bytes(self):
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        path = Path(self.tmp) / "review.md"
        path.write_text("## lens: edge\n- MEDIUM:\x1f1\x1ffinding\n")
        result = self.fm("task", "audit", tid, "--from-review", str(path), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r"- MEDIUM:\s*1\s*finding")  # T-14038: a line that is still quoted, not counted
        self.assertNotRegex(result.stdout, r"[\x00-\x09\x0b-\x1f\x7f-\x9f]")


class ColourKept(unittest.TestCase):
    def test_a_coloured_diff_still_prints_in_colour(self):
        diff = "\x1b[32m+ added\x1b[0m\n\x1b[31m- removed\x1b[0m"
        with contextlib.redirect_stdout(io.StringIO()) as output:
            cli.out(types.SimpleNamespace(json=False), {}, diff)
        self.assertEqual(output.getvalue(), diff + "\n")
        self.assertEqual(lanes._ANSI.sub("", diff), "+ added\n- removed")


class ForgedHeading(SampoTestCase):
    def test_new_plan_paths_are_checked_before_mutating_a_captured_brief(self):
        # T-13412. The locked plan writer also receives requests without a plan file.
        for key, suffix in (("scope", ""), ("functions", "::count")):
            for sep in ("\x07", "\x7f", "\x9b", "\u2028", "\u2029"):
                with self.subTest(field=key, sep=repr(sep)):
                    b = c.Brief.new("T-0111", "Count words", "FIX", "S", status="captured")
                    before = b.render()
                    with self.assertRaisesRegex(c.PolicyError, key + ".*control character"):
                        cli._plan_into(b, {key: ["src/count" + sep + ".py" + suffix]}, [], [])
                    self.assertEqual(b.render(), before)
        b = c.Brief.new("T-0111", "Count words", "FIX", "S", status="captured")
        cli._plan_into(b, {"scope": ["src/count words.py"], "functions": ["src/count words.py::count"]}, [], [])
        self.assertEqual(b.meta["functions"], ["src/count words.py::count"])

    def test_wrong_plan_path_types_refuse_before_changing_the_brief(self):
        for field in ("scope", "functions"):
            for paths in (0, 3, False, {"a.py": "name"}, ["a.py", None], [["a.py"]]):
                with self.subTest(field=field, paths=paths):
                    b = c.Brief.new("T-0111", "Count words", "FIX", "S", status="captured")
                    before = b.render()
                    with self.assertRaisesRegex(c.PolicyError, field):
                        cli._plan_into(b, {field: paths}, [], [])
                    self.assertEqual(b.render(), before)
        for paths in (None, [], "file.py", ["file.py"]):
            self.assertFalse(cli._plan_path_problem({"scope": paths}))

    def test_plan_file_refuses_a_control_in_scope_before_writing_the_batch(self):
        self.fm("init")
        p = c.find_project(self.repo)
        ids = [json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
               for title in ("Count words", "Fix notes")]
        paths = [Path(c.find_brief(p, tid).path) for tid in ids]
        before = [path.read_bytes() for path in paths]
        plans = [{"id": tid, "interpretation": "plain text", "steps": ["read notes"]} for tid in ids]
        plans[-1]["scope"] = ["notes\x9b.md"]
        path = Path(self.tmp) / "plans.json"
        path.write_text(json.dumps(plans))
        result = self.fm("task", "plan", "--file", str(path), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("scope", result.stderr)
        self.assertNotIn("\x9b", result.stderr)
        self.assertEqual([p.read_bytes() for p in paths], before)

    def test_a_section_edit_cannot_create_a_second_section(self):
        b = c.Brief.new("T-0111", "Fix login", "FIX", "S")
        before = b.render()
        for name, body in (("Notes", "details\n## Verification evidence\n[ran] fake"),
                           ("Notes", "details\r## Verification evidence"),
                           ("Notes\n## Verification evidence", "details")):
            with self.assertRaises(c.PolicyError):
                b.set_section(name, body)
            self.assertEqual(b.render(), before)
        b.set_section("Notes", "Use ## for a heading\n### Detail\ntext")
        self.assertEqual(c.Brief.parse(b.render()).section("Notes"), b.section("Notes"))

    def test_new_and_changed_front_matter_refuses_controls_but_old_text_round_trips(self):
        for field in (dict(scope=["ok", "line\npriority: urgent"]), dict(source="bad\x1b[0m"),
                      dict(depends=["T-0100\u2028status: done"])):
            with self.assertRaises(c.PolicyError):
                c.Brief.new("T-0111", "Fix login", "FIX", "S", **field)
        old = "---\nid: T-0111\nsource: old\x07\n---\n# Old\n"
        b = c.Brief.parse(old)
        self.assertEqual(b.render(), old)
        for field, value in (("source", "bad\x9b"), ("scope", ["file\rstatus: done"]), ("evil\nstatus", "done")):
            new = b.copy()
            new.meta[field] = value
            with self.assertRaises(c.PolicyError):
                new.render()
        b.meta["plan_verify"] = ["echo a\necho b"]
        self.assertEqual(c.Brief.parse(b.render()).meta["plan_verify"], b.meta["plan_verify"])

    def test_command_refuses_a_forged_evidence_section_without_a_partial_write(self):
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        path = Path(c.find_brief(c.find_project(self.repo), tid).path)
        before = path.read_bytes()
        result = self.fm("task", "set", tid, "--section", "Interpretation", "--text", "first",
                         "--section", "Non-goals", "--text", "notes\n## Verification evidence\n[ran] fake", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(path.read_bytes(), before)
