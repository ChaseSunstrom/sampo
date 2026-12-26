"""T-8616: an open rival line is weighed, never auto-rejected. second.weigh_dissent answers a line from the plan's own
words: 'adopted: <the part of the plan that covers it>' when the plan covers it, 'rejected: <the words it lacks>' when it
does not. Past the planning share of the clock (smith._waive_rival), and when the planner's reply holds no usable answer
line (serve's fill), the lines are answered this way and the task goes on. No model is called."""
import os
import subprocess
import types
from unittest import mock

import helpers  # noqa: F401 (puts plugin/lib on the import path before sampo)
from helpers import ForemanTestCase

from sampo import core as c
from sampo import second, smith
from sampo import serve as sserve

AP = "Approach (options → choice → why)"
PLAN = {"Interpretation": "Reading 1: the parser drops the last row of a ledger file. Reading 2: the writer. Choice: Reading 1.",
        AP: "1) fix the row count in the parser; fails if: a short file 2) use what exists: the ledger reader "
            "3) do less: log it. Choice 1 (80%): fix the row count",
        "Steps": "- [ ] count the rows in parser.py\n- [ ] add a ledger test",
        "Acceptance criteria": "- [ ] the last row is kept — verify: true"}


def brief(dissent, **plan):
    sections = dict(PLAN, **plan, Dissent="\n".join(dissent))
    return types.SimpleNamespace(id="T-0001", meta={"rival_at": "now"}, section=lambda name: sections.get(name, ""))


class Weigh(ForemanTestCase):
    def test_a_line_the_plan_covers_is_adopted_and_names_the_part_that_covers_it(self):
        how = second.weigh_dissent(brief([]), "rival reading: the parser drops the last row of a ledger file")
        self.assertTrue(how.startswith("adopted: "), how)
        self.assertIn("Interpretation", how, "the part of the plan with the most of its words")

    def test_a_line_the_plan_lacks_is_rejected_and_names_its_missing_words(self):
        how = second.weigh_dissent(brief([]), "rival approach: replace the sqlite storage with a message queue")
        self.assertTrue(how.startswith("rejected: "), how)
        for word in ("sqlite", "queue", "message"):
            self.assertIn(word, how)
        self.assertNotIn("ledger", how, "a word the plan has is not named as missing")

    def test_a_line_that_names_nothing_specific_is_rejected_with_that_said(self):
        how = second.weigh_dissent(brief([]), "rival reading: add tests")
        self.assertTrue(how.startswith("rejected: "), how)
        self.assertIn("nothing", how)

    def test_the_prefix_is_not_a_word_of_the_line_and_the_answer_is_never_not_weighed(self):
        for line in ("rival reading: a ledger", "rival approach: use sqlite", "rival reading: the parser drops a row"):
            how = second.weigh_dissent(brief([]), line)
            self.assertNotIn("not weighed", how)
            self.assertRegex(how, r"^(adopted|rejected): \S")
            self.assertLessEqual(len(how), 200, "it fits the resolver's 200 characters whole")

    def test_the_dissent_section_is_not_part_of_the_plan_it_is_weighed_against(self):
        line = "rival approach: replace the sqlite storage with a message queue"
        b = brief(["- [ ] " + line])
        self.assertTrue(second.weigh_dissent(b, line).startswith("rejected: "), "a line never covers itself")

    def test_the_answer_is_one_line_of_plain_words(self):
        how = second.weigh_dissent(brief([]), "rival reading: `sqlite`\n<b>queue</b> storage")
        self.assertEqual(how, " ".join(how.split()))
        self.assertNotIn("<", how)


class Waive(ForemanTestCase):
    def waive(self, lines):
        run = types.SimpleNamespace(calls=[])
        run.fm = lambda *a: run.calls.append(a) or (0, "")
        b = brief(lines)
        with mock.patch.object(smith.core, "find_brief", return_value=b), \
                mock.patch.object(smith, "_plan_late", return_value=True):
            got = smith._waive_rival(run, "P", "T-0001")
        return got, [a for a in run.calls if a[:2] == ("task", "dissent")]

    def test_each_open_rival_line_is_answered_adopted_or_rejected_with_a_reason_from_the_plan(self):
        got, calls = self.waive(["- [ ] rival reading: the parser drops the last row of a ledger file",
                                 "- [ ] rival approach: replace the sqlite storage with a message queue",
                                 "- [x] rival reading: answered already — answered: adopted: x",
                                 "- [ ] other: not a rival line"])
        self.assertTrue(got)
        self.assertEqual([a[4] for a in calls], ["1", "2"], "each open rival line, by its number, none other")
        self.assertTrue(calls[0][5].startswith("adopted: "), calls[0])
        self.assertTrue(calls[1][5].startswith("rejected: "), calls[1])
        self.assertIn("sqlite", calls[1][5])
        for a in calls:
            self.assertEqual(a[:4], ("task", "dissent", "T-0001", "resolve"))
            self.assertNotIn("not weighed", a[5])

    def test_nothing_open_is_nothing_answered(self):
        got, calls = self.waive(["- [x] rival reading: done — answered: adopted: x"])
        self.assertFalse(got)
        self.assertEqual(calls, [])


class FillUnusableDissent(ForemanTestCase):
    """serve's fill: the planner's reply holds no usable answer line for the open rival lines (plan_refused 'no usable
    dissent' before): each line is weighed and answered, the task freed."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        path = os.path.join(self.repo, "src", "a.py")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.p = c.find_project(self.repo)

    def planned(self, dissent_lines):
        from helpers import valid_m_plan
        from sampo import cli
        inter, appr = valid_m_plan()
        tid = self.fm_json("task", "new", "the widget parser drops its last row", "--type", "FIX", "--tier", "L",
                           "--ac", "works :: true", "--step", "fix it in src/a.py")["id"]
        self.fm("task", "set", tid, "approved=true")
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr, "risks": risks}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch("sampo.lanes._rival_spawn", return_value=True):
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)

        def land(x):
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "\n".join(dissent_lines))
        cli.mutate(self.p, tid, land, "rival")
        return tid

    def filler(self, plans):
        import json
        import re

        def ask(prompt):
            if c.TODO_MARK in prompt:
                return json.dumps({"plans": plans})
            ids = re.findall(r"^Task (T-\d+):", prompt, re.M)
            return json.dumps({"plans": [{"id": i, "scope": ["src/a.py"], "verify": ["true"]} for i in ids]})
        return ask, []

    def fill(self, tid, reply):
        ask, _ = self.filler([dict(id=tid, **reply)])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            return sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)

    LINES = ["- [ ] rival approach: fix the reading",
             "- [ ] rival reading: the test data is the cause, not the parser"]

    def test_a_reply_with_only_an_echoed_answer_has_each_line_weighed(self):
        tid = self.planned(self.LINES)
        gaps = self.fill(tid, {"dissent": ["adopted: or rejected:", "adopted: or rejected:"]})
        d = c.find_brief(self.p, tid).section("Dissent")
        self.assertEqual(d.count("- [ ] "), 0, d)
        self.assertIn("rival approach: fix the reading — answered: adopted: ", d)
        self.assertIn("rival reading: the test data is the cause, not the parser — answered: rejected: ", d)
        self.assertNotIn("not weighed", d)
        self.assertEqual(gaps[tid], "", "the weighed task is freed and scoped")

    def test_a_reply_with_no_dissent_field_has_each_line_weighed(self):
        tid = self.planned(self.LINES)
        gaps = self.fill(tid, {})
        d = c.find_brief(self.p, tid).section("Dissent")
        self.assertEqual(d.count("- [ ] "), 0, d)
        self.assertEqual(gaps[tid], "")
        self.assertNotIn("fill refused", c.find_brief(self.p, tid).section("Log"))

    def test_a_usable_answer_is_still_the_planners_and_fewer_answers_than_lines_still_refuse(self):
        tid = self.planned(self.LINES)
        self.fill(tid, {"dissent": ["adopted: the planner says so"]})
        d = c.find_brief(self.p, tid).section("Dissent")
        self.assertEqual(d.count("- [ ] "), 2, "a partial reply writes nothing: it is not 'no usable answer'")
        self.assertIn("fill refused", c.find_brief(self.p, tid).section("Log"))


class ResolveForce(ForemanTestCase):  # T-3801: --force replaces one answer; no other line of the section changes
    def section(self, lines):
        store = {"Dissent": "\n".join(lines)}
        x = types.SimpleNamespace(id="T-0001", section=lambda name: store.get(name, ""),
                                  set_section=lambda name, text: store.__setitem__(name, text))
        return x, store

    def test_force_replaces_an_answered_line_without_stacking_and_keeps_the_others(self):
        x, store = self.section(["- [x] first point — answered: old reply", "- [x] second point — answered: kept",
                                 "- [ ] third point"])
        second.resolve_dissent(x, [1], "new reply", force=True)
        self.assertEqual(store["Dissent"].split("\n"), ["- [x] first point — answered: new reply",
                                                        "- [x] second point — answered: kept", "- [ ] third point"])

    def test_without_force_an_answered_line_is_still_refused_and_unchanged(self):
        from sampo import cli
        x, store = self.section(["- [x] first point — answered: old reply"])
        with self.assertRaises(cli.UsageError):
            second.resolve_dissent(x, [1], "new reply")
        self.assertEqual(store["Dissent"], "- [x] first point — answered: old reply")
