"""T-5094: what a focus reads of the playbooks and the library cards. recall._books stats and reads every playbook file
and recall.py (the kept playbook index), and a card lookup stats the cards folder, so each test class that makes or
focuses a task depends on all of them and re-runs on any edit to a playbook or a card. The tests' default turns the
playbook notes off (FOREMAN_NO_BOOK_CARDS=1, set in helpers; the modules that test recall, playbooks and cards turn it
back on), and under the switch the focus path reads no playbook; the card half needs no switch, the focus reads none."""
import os
import subprocess
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import lib as slib
from sampo import recall

TEXT = "re-run the checks that recently finished tasks passed and report which ones fail now"
TOP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class BookCardsSwitch(ForemanTestCase):
    def setUp(self):
        super().setUp()
        # the marker run.py puts in every class's environment (SAMPO_SLOT, read as FOREMAN_SLOT once core mirrors it)
        patch = mock.patch.dict(os.environ, {"FOREMAN_SLOT": "none"})
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_tests_default_has_the_switch_on(self):
        self.assertEqual("1", os.environ.get("FOREMAN_NO_BOOK_CARDS"), "helpers sets it for every test")

    def test_a_session_outside_the_test_runner_reads_the_playbooks_whatever_the_switch(self):
        os.environ.pop("FOREMAN_SLOT")  # the switch is honoured only under run.py's marker, never in a real session
        self.assertTrue(recall._books(self.tmp), "a real session keeps its playbook notes")

    def test_under_the_switch_the_playbook_notes_are_empty(self):
        self.assertEqual([], recall._books(self.tmp))

    def test_the_modules_that_test_them_turn_the_switch_back_on(self):
        os.environ.pop("FOREMAN_NO_BOOK_CARDS", None)
        self.assertTrue(recall._books(self.tmp))
        self.assertTrue(slib.cards())


class FocusReads(ForemanTestCase):
    def test_making_and_focusing_a_task_reads_no_playbook_or_card(self):
        """The tripwire: a playbook file or library card read on the path of task new --focus or focus fails here, by
        name, before it makes every test class that focuses a task depend on all 113 playbooks and every card again."""
        import run
        py = run.cover_python()
        if not py:
            self.skipTest("no recording python here (run.cover_python)")
        out = os.path.join(self.tmp, "cover")
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1", FOREMAN_SLOT="none", RUNPY_COVER=out,
                   RUNPY_COVER_ROOTS=os.pathsep.join(run._roots(TOP)))
        env.pop("CLAUDE_CODE_SESSION_ID", None)
        fm = os.path.join(TOP, "plugin", "bin", "fm")
        for args in (["init"],
                     ["task", "new", TEXT, "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus"],
                     ["focus", "T-0001"]):
            r = subprocess.run([py, fm, *args], cwd=self.repo, env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(0, r.returncode, f"fm {' '.join(args)}: {r.stderr[-800:]}")
        with open(out) as f:
            lines = f.read().splitlines()
        books, cards = os.path.realpath(recall.PLAYBOOKS), os.path.realpath(slib.CARDS)
        read = sorted({x[2:] for x in lines if x[:2] in ("s ", "f ", "c ", "d ")
                       and (x[2:].startswith(books + os.sep) or x[2:].startswith(cards + os.sep))})
        self.assertEqual([], read, "a playbook or card read on the focus path: every such class depends on it")


if __name__ == "__main__":
    unittest.main()
