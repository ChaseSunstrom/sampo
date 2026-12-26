"""T-10554: the ship stage through release._push_main, the one place ship and release push from: a yes by an ask's id covers the
change of exactly the commit that is pushed onto exactly the main the remote has, and a push that did nothing gives it back."""
# map-links: plugin/lib/sampo/release.py plugin/lib/sampo/hitl.py
import os
import subprocess
import time
from unittest import mock

from test_hitl_waits import Waits

from sampo import cli, hitl, release
from sampo import core as c


class ShipStage(Waits):
    def setUp(self):
        super().setUp()
        self.origin = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", self.origin], check=True)
        self.git("remote", "add", "origin", self.origin)
        self.main = self.commit("base", "1")
        self.git("push", "-q", "origin", f"{self.main}:refs/heads/main")
        self.enterContext(mock.patch.object(hitl, "agent_session", return_value="an agent"))
        self.enterContext(mock.patch.object(release, "_scan_hold"))
        self.project(ship="ask")
        self.head = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, name, text, onto=None):
        """A commit on top of onto (the main) that no branch holds: the checkout and its HEAD stay where they are."""
        if onto:
            self.git("checkout", "-q", "--detach", onto)
        with open(os.path.join(self.repo, name), "w", encoding="utf-8") as f:
            f.write(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", f"{name} {text}")
        sha = self.git("rev-parse", "HEAD")
        if onto:
            self.git("checkout", "-q", "--detach", self.main)
        return sha

    def push(self, sha):
        """"" when the push went through, else what held or refused it."""
        try:
            release._push_main(self.p, c.STANDING_SHIP, sha, "origin", "fm ship")
        except cli.UsageError as e:
            return str(e)
        except c.PolicyError as e:
            return str(e)
        return ""

    def remote(self):
        return subprocess.run(["git", "-C", self.origin, "rev-parse", "refs/heads/main"], capture_output=True, text=True).stdout.strip()

    def say_yes(self):
        self.typed(f"yes {hitl.pending_asks(self.p)[0]['id']}")

    def test_a_yes_to_one_commit_is_none_to_another_while_head_stands_still(self):
        one, other = self.commit("feature", "a", self.main), self.commit("feature", "b", self.main)
        head = self.git("rev-parse", "HEAD")
        self.assertIn("held:", self.push(one))
        self.say_yes()
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertIn("held:", self.push(other))
        self.assertEqual(self.remote(), self.main, "nothing went out")
        self.assertEqual(self.push(one), "", "the one they said yes to goes out")
        self.assertEqual(self.remote(), one)

    def test_the_yes_is_about_the_remotes_own_main_and_not_what_was_fetched_last(self):
        one = self.commit("feature", "a", self.main)
        self.assertIn("held:", self.push(one))
        self.git("branch", "-f", "theirs", one)
        self.git("fetch", "-q", ".", "theirs")  # somebody's fetch moves FETCH_HEAD
        self.say_yes()
        self.assertEqual(self.push(one), "")
        self.assertEqual(self.remote(), one)

    def test_a_main_that_moves_before_the_push_refuses_it_and_gives_the_yes_back(self):
        one, theirs = self.commit("feature", "a", self.main), self.commit("other", "x", self.main)
        self.push(one)
        self.say_yes()
        spend = release._spend

        def moves(*args):  # another writer lands between the question and the push
            self.git("push", "-q", "origin", f"{theirs}:refs/heads/main")
            return spend(*args)
        with mock.patch.object(release, "_spend", side_effect=moves):
            self.assertTrue(release._MOVED.search(self.push(one)), "sampo ship knows this refusal and picks onto the new main")
        self.assertEqual(self.remote(), theirs)
        again = self.commit("feature", "a", theirs)
        self.assertEqual(self.push(again), "", "the same change onto the main that moved elsewhere: the yes stands")
        self.assertEqual(self.remote(), again)
        self.assertIn("held:", self.push(self.commit("feature", "c", again)), "it was one yes")

    def test_a_no_to_a_push_stands_over_a_timers_yes_to_it_under_another_task(self):
        self.project(ship={"mode": "ask", "timeout": 600, "on_timeout": "proceed"})
        tid = cli._create(self.p, "Ship it", "FIX", "S", "planned", raw="Ship it").id
        one = self.commit("feature", "a", self.main)

        def times_out():
            with c.lock(self.p.dir):
                meta = c.read_meta(self.p)
                meta["pending_asks"][-1].update(told=True, kept=None, late=None, expires=time.time() - 1)
                c.write_meta(self.p, meta)
            hitl._settle(self.p)

        def refuse():
            self.assertIn("held:", hitl.stage_hold(self.p, "ship", [tid], "fm release", "x", pushed=one, base=self.main))
            self.typed(f"no {hitl.pending_asks(self.p)[-1]['id']}")
        for first, then in ((refuse, times_out), (times_out, refuse)):  # before the time is over, and after
            with self.subTest(first=first.__name__):
                c.update_meta(self.p, pending_asks=[], stage_answers=[])
                if first is refuse:
                    refuse()
                self.assertIn("held:", self.push(one))
                times_out()
                if then is refuse:
                    refuse()
                self.assertIn("held:", self.push(one))
                self.assertEqual(self.remote(), self.main)
        c.update_meta(self.p, pending_asks=[], stage_answers=[])
        self.push(one)
        times_out()
        self.assertEqual((self.push(one), self.remote()), ("", one), "with no no, it goes on as set")

    def test_a_push_that_failed_gives_no_yes_back_over_a_newer_no(self):
        one = self.commit("feature", "a", self.main)
        self.push(one)
        self.say_yes()

        def fails(*args):
            with mock.patch.dict(hitl._SPENT, clear=True), mock.patch.object(release, "_spend"):  # another ship of the same change
                self.assertIn("held:", self.push(one))
            self.typed(f"no {hitl.pending_asks(self.p)[0]['id']}")
            raise cli.UsageError("the publish grant was already spent")
        with mock.patch.object(release, "_spend", side_effect=fails):
            self.assertIn("already spent", self.push(one))
        self.assertIn("you said no", self.push(one))
        self.assertEqual(self.remote(), self.main)

    def test_no_push_is_ever_forced(self):
        old = self.main
        ahead = self.commit("feature", "a", self.main)
        self.git("push", "-q", "origin", f"{ahead}:refs/heads/main")
        side = self.commit("feature", "z", old)
        with mock.patch.object(hitl, "agent_session", return_value=""), mock.patch.object(hitl, "_terminal_yes", return_value=True):
            self.assertIn("rejected", self.push(side))
        self.assertEqual(self.remote(), ahead)

    def test_a_stage_that_asks_nothing_asks_no_remote_and_pushes_as_before(self):
        self.project()
        one = self.commit("feature", "a", self.main)
        with mock.patch.object(release, "_main_at", side_effect=AssertionError("the remote was asked")):
            self.assertEqual(self.push(one), "")
        self.assertEqual(self.remote(), one)
