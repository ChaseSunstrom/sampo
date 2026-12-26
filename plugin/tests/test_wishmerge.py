"""B05-2: a small clash that no helper settles is written down, a local reader joins both wishes on the side, and once the real
merge is there both are compared. A record only: the merge goes on as it does today."""
import os
import subprocess
import sys
from unittest import mock

from helpers import ForemanTestCase

import sampo
from sampo import core as c
from sampo import models, moonscale, shadow, train, wishmerge

BASE = "import os\n\nJOBS = {'a': 1}\n\n\ndef total():\n    return sum(JOBS.values())\n"
LOAD = BASE.replace("{'a': 1}", "{'a': 1, 'load': 2}")
JOBS = BASE.replace("{'a': 1}", "{'a': 1, 'jobs': 3}")
BOTH = "JOBS = {'a': 1, 'load': 2, 'jobs': 3}"


class Wish(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.main = self.git("branch", "--show-current")
        self.asked = []

    def git(self, *a, check=True):
        return subprocess.run(["git", "-C", self.repo, *a], check=check, capture_output=True, text=True).stdout.strip()

    def put(self, text, say):
        with open(os.path.join(self.repo, "work.py"), "w", encoding="utf-8") as f:
            f.write(text)
        self.git("add", "work.py")
        self.git("commit", "-qm", say)
        return self.git("rev-parse", "HEAD")

    def clash(self, ours=LOAD, theirs=JOBS, base=BASE):
        """Both sides change `base`; the lane is merged into the trunk by the train's own step. Returns (trunk, lane, the log)."""
        self.put(base, "base")
        self.git("checkout", "-qb", "lane")
        tip = self.put(theirs, "lane")
        self.git("checkout", "-q", self.main)
        before = self.put(ours, "trunk")
        log = []
        brief = mock.Mock(id="T-0001", title="the lane", meta={}, spec_set=["id", "title", "meta"])
        with mock.patch.object(train, "_merge_msg", return_value="Merge T-0001"), mock.patch.object(train, "_lease_clashed", return_value=False):
            self.assertIsNone(train._merge_in(self.repo, brief, tip, log, kept={}, moved={}, p=self.p))
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("status", "--porcelain", "-uno")), (before, ""), "the tree is as it was")
        return before, tip, log

    def ask(self, *replies):
        left = list(replies)

        def one(question):
            self.asked.append(question)
            return left.pop(0)
        return one

    def settle(self, text):
        """The merge as somebody really made it."""
        self.git("merge", "-q", "--no-ff", "lane", "-m", "Merge T-0001", check=False)
        self.put(text, "Merge T-0001")

    def graded(self):
        return [e["data"]["equal"] for e in c.ledger_events(self.p, ("wish_merge",))]

    def test_two_keys_on_one_line_are_joined_and_compared_with_the_real_merge(self):
        _, _, log = self.clash()
        self.assertIn("conflicts with an earlier lane", log[-1][1], "the lane is left out as before")
        wishmerge.tick(self.p, self.ask(f"<merged>{BOTH}</merged>"))
        self.assertEqual(len(self.asked), 1)
        for word in ("'load': 2", "'jobs': 3", "the lane"):
            self.assertIn(word, self.asked[0])
        self.assertEqual(self.graded(), [], "nothing to compare with yet")
        self.settle(BASE.replace("JOBS = {'a': 1}", BOTH))
        wishmerge.tick(self.p, self.ask())
        wishmerge.tick(self.p, self.ask())
        self.assertEqual(self.graded(), [True], "compared once, asked once")

    def test_a_lost_wish_counts_as_wrong(self):
        self.clash()
        wishmerge.tick(self.p, self.ask("<merged>JOBS = {'a': 1, 'load': 2}</merged>"))
        self.settle(BASE.replace("JOBS = {'a': 1}", BOTH))
        wishmerge.tick(self.p, self.ask())
        self.assertEqual(self.graded(), [False])

    def test_a_deleted_function_the_other_side_changed_is_handed_back_unasked(self):
        base = BASE + "\n\ndef old():\n    return 1\n"
        self.clash(ours=BASE, theirs=base.replace("return 1", "return 2"), base=base)
        wishmerge.tick(self.p, self.ask())
        self.assertEqual((self.asked, wishmerge.rows(self.p)[-1]["back"]), ([], "one side is empty"))

    def test_one_argument_under_two_names_is_never_kept_twice(self):
        base = "def f(a):\n    return a\n"
        sides = [base.replace("(a)", "(a, limit=1)"), base.replace("(a)", "(a, cap=1)")]
        for n, (reply, why) in enumerate((("HAND BACK", "handed back"), ("<merged>def f(a, limit=1, limit=1):</merged>", "does not compile"))):
            with self.subTest(reply=reply):
                if n:
                    self.setUp()
                self.clash(*sides, base=base)
                wishmerge.tick(self.p, self.ask(reply))
                self.assertIn("never both", self.asked[-1])
                self.assertEqual(wishmerge.rows(self.p)[-1]["back"], why)

    def test_without_a_reader_the_clash_waits_and_a_reader_that_fails_is_asked_again(self):
        self.clash()
        with mock.patch.object(wishmerge, "reader", return_value=None):
            wishmerge.tick(self.p)
        with mock.patch.object(wishmerge, "reader", return_value=mock.Mock(side_effect=OSError("down"))):
            wishmerge.tick(self.p)
        self.assertEqual(len(wishmerge.rows(self.p)), 1)
        wishmerge.tick(self.p, self.ask(f"<merged>{BOTH}</merged>"))
        self.assertEqual(len(wishmerge.rows(self.p)), 2)

    def test_a_sensitive_projects_clash_waits_when_only_the_lan_server_has_room(self):
        gpu = {"name": "gpu", "kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "m", "key_env": None}
        jarvis = {"name": "jarvis", "kind": "openai", "base_url": "https://lan-box.test/v1", "model": "m", "key_env": None, "own": True}
        self.clash()
        for sensitive, sent, written in ((True, 0, 1), (False, 1, 2)):
            c.update_meta(self.p, sensitive=sensitive)
            with self.subTest(sensitive=sensitive), mock.patch.object(moonscale, "local_for", return_value=gpu), \
                    mock.patch.object(shadow, "loopback_admit", return_value=False), mock.patch.object(models, "_lan_twin", return_value=jarvis), \
                    mock.patch.object(models, "_complete", return_value={"text": f"<merged>{BOTH}</merged>"}) as call:
                wishmerge.tick(self.p)
                self.assertEqual((call.call_count, len(wishmerge.rows(self.p))), (sent, written))

    def test_a_merge_goes_on_when_the_record_is_taken_out_under_it(self):
        with mock.patch.dict(sys.modules, {"sampo.wishmerge": None}), mock.patch.object(sampo, "wishmerge"):
            del sampo.wishmerge  # as after its file was deleted while a train runs
            self.assertIn("conflicts with an earlier lane", self.clash()[2][-1][1])
        self.assertEqual(wishmerge.rows(self.p), [])

    def test_a_record_that_cannot_be_written_costs_the_merge_nothing_and_the_file_stays_small(self):
        with mock.patch.object(c, "append_line", side_effect=OSError("full")):
            self.assertIn("conflicts with an earlier lane", self.clash()[2][-1][1])
        with mock.patch.object(wishmerge, "BYTES", 0):
            wishmerge.note(self.p, "T-0001", "a" * 40, "b" * 40, ["work.py"])
            wishmerge.note(self.p, "T-0001", "a" * 40, "b" * 40, ["work.py"])
        self.assertEqual(len(wishmerge.rows(self.p)), 1)
