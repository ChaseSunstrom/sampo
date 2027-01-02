"""T-15513: sampo exam papers. Made-up papers whose answers are computed, so a quick reader gets no mark and the key gets them all."""
import argparse
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401 - puts plugin/lib on the path
from sampo import cli, fence, papersexam as px


class Run(unittest.TestCase):
    def test_no_model_is_asked_where_no_sandbox_can_start(self):
        with mock.patch.object(fence, "status", return_value=(False, "no user namespaces", True)), self.assertRaisesRegex(cli.UsageError, "no user namespaces"):
            px.cmd(None, argparse.Namespace(run="run", model="own", n=1, seed=0))


class Papers(unittest.TestCase):
    def test_the_marks_hold_on_forty_folders(self):
        for seed in range(40):
            with self.subTest(seed):
                self.assertEqual(px.check(px.papers(seed)), dict(right=True, wrong=[]))

    def test_the_same_seed_gives_the_same_papers_and_another_seed_others(self):
        self.assertEqual(px.papers(3), px.papers(3))
        self.assertNotEqual(px.papers(3)["files"], px.papers(4)["files"])

    def test_each_paper_an_answer_needs_is_in_the_folder(self):
        made = px.papers(1)
        self.assertEqual([x for q in made["ask"] for x in q["needs"] if x not in made["files"]], [])

    def test_no_file_says_which_answers_are_right(self):
        self.assertEqual([name for name in px.papers(1)["files"] if re.search("key|answer|truth", name)], [])

    def test_two_overlapping_outages_share_their_minutes(self):
        at = lambda m: px.dt.datetime(2031, 1, 1) + px.dt.timedelta(minutes=m)
        self.assertEqual(px.covered([(at(0), at(60)), (at(30), at(90)), (at(40), at(50)), (at(200), at(210))]), 100)


class Marks(unittest.TestCase):
    def test_an_answer_counts_however_it_is_written(self):
        for given, right in ((1200, 1200), ("1,200", 1200), ("1200.0", 1200), ("ana  abel", "Ana Abel"), ("2031-02-03T04:05Z", "2031-02-03T04:05"), ("Not in the papers.", px.NONE)):
            self.assertTrue(px.same(given, right), given)
        for given, right in ((1201, 1200), (None, 1200), (True, 1), ("about 1200", 1200), ("", "Ana Abel"), (0, px.NONE), ("Ana", "Ana Abel")):
            self.assertFalse(px.same(given, right), given)

    def test_an_answer_without_its_papers_is_right_but_not_sourced(self):
        made = px.papers(1)
        answers = px.key(made)
        answers["1"]["from"] = []
        answers["2"]["from"] = list(made["files"])
        marks = px.grade(made, answers)
        self.assertEqual((marks[1], marks[2], marks[3]), ("papers", "papers", "right"))

    def test_a_broken_answer_file_is_no_answer(self):
        for text in (None, "", "{", "[1]", "3"):
            self.assertEqual(px.told(text), {})
        self.assertEqual(px.told('{"1": 5, "2": {"answer": 6, "from": ["/repo/rules/a.md", "./b"]}, "3": {"from": "x"}}'),
                         {"1": {"answer": 5, "from": []}, "2": {"answer": 6, "from": ["rules/a.md", "b"]}, "3": {"answer": None, "from": []}})

    def test_the_letter_is_marked_by_its_facts(self):
        made = px.papers(2)
        good = px.sample(made)
        date = px.dt.date.fromisoformat(made["letter"]["first"])
        self.assertEqual(px.read(made, good.replace(str(date), f"{date.day} {date:%B %Y}")), [])
        self.assertEqual(px.read(made, good.replace(str(date), f"{date:%B} {date.day}, {date.year}")), [])
        self.assertEqual(px.read(made, ""), ["no letter"])
        self.assertIn("a number from nowhere: 987654", px.read(made, good + "987654"))
        self.assertTrue(any("words" in x for x in px.read(made, good + "and so on " * 60)))
        self.assertTrue(any("first sentence" in x for x in px.read(made, good.replace("Our prices", "We write to you today. Our prices"))))


class Work(unittest.TestCase):
    def test_what_two_rounds_differ_in_is_settled_and_then_the_letter_is_written(self):
        made, asked = px.papers(5), []
        right = px.key(made)
        slip = {**right, "3": {"answer": 1, "from": []}}

        def put(path, content):
            return dict(reply="", calls=[dict(name="write", arguments=json.dumps(dict(path=path, content=content)))], input_tokens=1, output_tokens=1)
        done = dict(reply="DONE", input_tokens=1, output_tokens=1)
        script = [put("answers.json", json.dumps(slip)), done, put("answers.json", json.dumps(right)), done, put("answers.json", json.dumps(right)), done,
                  put("letter.txt", px.sample(made)), done]

        def ask(messages, seconds, **kw):
            asked.append(messages[1]["content"])
            return script[len(asked) - 1]
        with tempfile.TemporaryDirectory() as d:
            first, last, letter, ended, differ = px.work(made, Path(d), ask, lambda row: None)
        self.assertEqual((px.grade(made, first)[3], px.grade(made, last)[3]), ("wrong", "right"))
        self.assertEqual((differ, ended, px.read(made, letter)), (1, "done done done done", []))
        self.assertIn("3. What is the total", asked[4])
        self.assertNotIn("4. What is the right", asked[4])


if __name__ == "__main__":
    unittest.main()
