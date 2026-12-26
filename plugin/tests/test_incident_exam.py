"""K08 (recurrence batch 6): an exam of the failure matcher on frozen real output (plugin/tests/fixtures/incidents.json).

Each incident is a real error text, frozen as it was printed. The exam asks three things of recall's matcher: every
incident gets a signature; the file the error names is the one it should; and an incident whose line numbers and clock
times move (the same obstacle, run again) keeps its signature. A matcher change that breaks one turns this red before
the change is adopted, the way an instruction change is replayed against past failures.
"""
import json
import os
import re

from helpers import ForemanTestCase

from sampo import recall

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "incidents.json")


def incidents():
    with open(FIXTURE, encoding="utf-8") as f:
        return json.load(f)


def moved(text):
    """The same obstacle on another run or in another checkout (a lane is a worktree at its own path): line numbers,
    clock times and the folder the code sits in change, the words do not."""
    text = re.sub(r"line \d+", "line 9999", text)
    text = re.sub(r"\b\d{2}:\d{2}:\d{2}\b", "00:00:00", text)
    return re.sub(r"(?<![\w/])(?:[\w.~-]+/)*plugin/", "/elsewhere/worktree/plugin/", text)


class IncidentExam(ForemanTestCase):
    def test_every_frozen_incident_gets_a_signature(self):
        for inc in incidents():
            with self.subTest(incident=inc["id"]):
                self.assertTrue(recall.failure_signature(inc["output"]), "a real failure must be matched, not skipped")

    def test_the_file_the_error_names_is_the_one_it_should_be(self):
        for inc in incidents():
            with self.subTest(incident=inc["id"]):
                self.assertEqual(recall.failing_file(inc["output"]), inc["file"])

    def test_the_same_obstacle_on_another_run_keeps_its_signature(self):
        for inc in incidents():
            with self.subTest(incident=inc["id"]):
                self.assertEqual(recall.failure_signature(moved(inc["output"])),
                                 recall.failure_signature(inc["output"]))

    def test_two_different_obstacles_never_share_a_signature(self):
        sigs = [recall.failure_signature(inc["output"]) for inc in incidents()]
        self.assertEqual(len(set(sigs)), len(sigs), sigs)
