"""T-8616: a plan gate refusal names its fix with a filled example. The example for an empty Interpretation or Approach is
text that passes the same gate when set on the task, the PLANS.json skeleton carries it in each TODO mark, and a
plan written from the skeleton passes the gate first time."""
import json
import re

import helpers  # noqa: F401
from helpers import ForemanTestCase

from sampo import core as c

AP = "Approach (options → choice → why)"
TODO_EXAMPLE = re.compile(r"<TODO:[^<>]*?\| example: ([^<>]*)>")


def new_task(t, **kw):
    args = ["task", "new", "Plan in one round", "--type", "FIX", "--tier", "M", "--raw", "plan in one round"]
    for k, v in kw.items():
        args += [f"--{k}", v]
    return json.loads(t.fm(*args, "--json").stdout)["id"]


class Example(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.tid = new_task(self, ac="it works :: true", step="edit calc.py: do it")
        self.p = c.find_project(self.repo)

    def brief(self):
        return c.find_brief(self.p, self.tid)

    def shape_gaps(self):
        """The Interpretation and Approach gaps now (never the criteria, steps or rival ones)."""
        return [g for g in c.plan_gaps(self.brief(), "standard") if c.gap_field(g) in ("interpretation", "approach")]

    def lane_refusal(self):
        r = self.fm("lane", "brief", self.tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        return r.stderr + r.stdout

    def focus_refusal(self):
        r = self.fm("focus", self.tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        return r.stderr + r.stdout

    def set_example(self):
        self.fm("task", "set", self.tid, "--section", "Interpretation", "--text", c.PLAN_EXAMPLE["interpretation"])
        self.fm("task", "set", self.tid, "--section", AP, "--text", c.PLAN_EXAMPLE["approach"])

    def test_the_example_set_on_an_empty_plan_leaves_no_interpretation_or_approach_gap(self):
        self.assertEqual(len(self.shape_gaps()), 2, "empty: both are named")
        self.set_example()
        self.assertEqual(self.shape_gaps(), [])

    def test_the_example_is_a_chosen_and_a_ruled_out_reading_and_a_choice_over_the_race_bar(self):
        ex = c.PLAN_EXAMPLE
        self.assertIn("chosen", ex["interpretation"])
        self.assertIn("ruled out", ex["interpretation"])
        self.assertGreaterEqual(c.stated_confidence(ex["approach"]), c.RACE_BAR, "no cold rival read is asked for it")
        self.assertNotIn("<", ex["interpretation"] + ex["approach"], "a TODO mark ends at its first '>'")
        self.assertNotIn(">", ex["interpretation"] + ex["approach"])

    def test_the_focus_refusal_for_an_empty_plan_carries_the_example(self):
        text = self.focus_refusal()
        self.assertIn(c.PLAN_EXAMPLE["interpretation"], text)
        self.assertIn(c.PLAN_EXAMPLE["approach"], text)

    def test_the_lane_brief_refusal_for_an_empty_plan_carries_the_example(self):
        text = self.lane_refusal()
        self.assertIn(c.PLAN_EXAMPLE["interpretation"], text)
        self.assertIn(c.PLAN_EXAMPLE["approach"], text)
        self.assertTrue(all(len(ln) < 120 for ln in text.splitlines() if ln.startswith("- ")), "a gap line stays short")

    def test_a_thin_plan_is_refused_with_the_example_at_focus_and_at_lane_brief(self):
        self.fm("task", "set", self.tid, "--section", "Interpretation", "--text", "just one reading")
        self.fm("task", "set", self.tid, "--section", AP, "--text", "do the thing")
        for text in (self.focus_refusal(), self.lane_refusal()):
            self.assertIn(c.PLAN_EXAMPLE["interpretation"], text)
            self.assertIn(c.PLAN_EXAMPLE["approach"], text)

    def test_the_top_gap_line_shows_the_chosen_and_ruled_out_form(self):
        line = c.gap_line(c.plan_gaps(self.brief(), "standard")[0])
        self.assertTrue(line.startswith("Interpretation"), line)
        self.assertIn("2+ readings", line)
        self.assertIn("chosen", line)
        self.assertIn("ruled out", line)
        self.assertLess(len(line), 117)

    def test_the_skeleton_filled_with_each_marks_example_passes_the_gate_first_time(self):
        text = self.lane_refusal()
        path = re.search(r"(\S*PLANS\.json)", text).group(1)
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        marks = TODO_EXAMPLE.findall(raw)
        self.assertEqual(sorted(m.strip() for m in marks),
                         sorted([c.PLAN_EXAMPLE["interpretation"], c.PLAN_EXAMPLE["approach"]]),
                         "the Interpretation and Approach marks each carry their example")
        data = json.loads(TODO_EXAMPLE.sub(lambda m: m.group(1).strip(), raw))
        e = data[0]
        self.assertNotIn(c.TODO_MARK, json.dumps(e), "only the criteria and steps marks are left to the writer")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        r = self.fm("task", "plan", "--file", path, check=False)  # a file still holding no mark: written
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.shape_gaps(), [], "the filled example leaves no content gap")
        self.assertEqual(c.plan_gaps(self.brief(), "standard"), [])
        self.assertNotIn("isn't planned enough", self.fm("lane", "brief", self.tid, check=False).stderr)

    def test_the_ledger_event_keeps_the_field_kinds_and_where(self):
        self.focus_refusal()
        self.lane_refusal()
        ev = c.ledger_events(self.p, ("plan_gate_refused",))
        by = {e["data"]["where"]: e["data"]["kinds"] for e in ev if e.get("task") == self.tid}
        self.assertIn("interpretation", by.get("focus", []))
        self.assertIn("approach", by.get("focus", []))
        self.assertIn("interpretation", by.get("lane", []))
