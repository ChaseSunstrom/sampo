"""T-15519: sampo exam plan. A plan is marked by the rules it keeps and the hour it ends, both computed."""
import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401 - puts plugin/lib on the path
from sampo import cli, fence, planexam as pe

JOBS = {"J1": dict(skill="wiring", room="hall", hours=3, after=[]), "J2": dict(skill="painting", room="hall", hours=2, after=["J1"]),
        "J3": dict(skill="wiring", room="loft", hours=4, after=[])}
CREW = {"Ana": dict(skills=["wiring"], away=[[3, 5]]), "Bo": dict(skills=["painting", "wiring"], away=[])}


def plan(**jobs):
    return {j: dict(who=w, start=s) for j, (w, s) in jobs.items()}


class Marks(unittest.TestCase):
    def test_the_marks_hold_on_sixty_refits(self):
        for seed in range(60):
            with self.subTest(seed):
                self.assertEqual(pe.check(pe.drawn(seed)), dict(right=True, wrong=[]))

    def test_each_rule_is_seen_when_it_is_broken(self):
        self.assertEqual(pe.broken(JOBS, CREW, plan(J1=("Ana", 0), J2=("Bo", 4), J3=("Bo", 0))), [])
        for bad, word in ((plan(J1=("Ana", 0), J2=("Ana", 5), J3=("Bo", 0)), "can't do"), (plan(J1=("Ana", 1), J2=("Bo", 4), J3=("Bo", 0)), "away"),
                          (plan(J1=("Ana", 0), J2=("Bo", 2), J3=("Bo", 4)), "before J1 ends"), (plan(J1=("Bo", 0), J2=("Bo", 3), J3=("Bo", 1)), "at once"),
                          (plan(J1=("Ana", 0), J2=("Bo", 1), J3=("Bo", 9)), "share the hall"), (plan(J1=("Ana", 0), J2=("Bo", 4)), "J3 has no person"),
                          (plan(J1=("Ana", 0), J2=("Bo", 4), J3=("Bo", 0), J9=("Bo", 9)), "not to be done"), ({"J1": dict(who="Ana", start="0")}, "J1 has no person"),
                          (None, "no plan"), ([], "no plan"), ({"J1": dict(who=["Ana"], start=0)}, "J1 has no person")):
            self.assertTrue(any(word in x for x in pe.broken(JOBS, CREW, bad)), (bad, word))

    def test_the_search_finds_the_earliest_plan_of_a_small_refit(self):
        got, end = pe.search(JOBS, CREW, 200)
        self.assertEqual((end, pe.broken(JOBS, CREW, got), pe.floor(JOBS)), (6, [], 5))

    def test_the_papers_say_what_the_marks_use(self):
        made = pe.drawn(1)
        notes = "\n".join(text for name, text in made["files"].items() if name.startswith("notes/"))
        gone, = set(made["before"]["jobs"]) - set(made["jobs"])
        self.assertIn(made["before"]["jobs"][gone]["what"].casefold(), notes.casefold())
        for j, x in made["jobs"].items():
            if x["hours"] != made["before"]["jobs"][j]["hours"]:
                self.assertIn(f"{x['hours']} hour", notes)
        self.assertEqual(len({x["what"] for x in made["before"]["jobs"].values()}), 14)


class Run(unittest.TestCase):
    def test_no_model_is_asked_where_no_sandbox_can_start(self):
        with mock.patch.object(fence, "status", return_value=(False, "no user namespaces", True)), self.assertRaisesRegex(cli.UsageError, "no user namespaces"):
            pe.cmd(None, argparse.Namespace(run="run", model="own", n=1, seed=0))


class Work(unittest.TestCase):
    def test_the_file_the_model_wrote_is_its_plan(self):
        made, said = pe.drawn(2), []
        best, _ = pe.search(made["jobs"], made["crew"], 50)
        call = dict(name="write", arguments=json.dumps(dict(path="plan.json", content=json.dumps(best))))
        script = [dict(reply="", calls=[call], input_tokens=1, output_tokens=1), dict(reply="DONE", input_tokens=1, output_tokens=1)]

        def ask(messages, seconds, **kw):
            said.append(messages)
            return script[len(said) - 1]
        with tempfile.TemporaryDirectory() as d:
            got, ended = pe.work(made, Path(d), ask, lambda row: None)
        self.assertEqual((got, ended, pe.broken(made["jobs"], made["crew"], got)), (best, "done", []))


if __name__ == "__main__":
    unittest.main()
