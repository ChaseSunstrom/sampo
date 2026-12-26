"""T-12999: a SessionStart asks git and lists the repo once per question, not once per probe.

Each test counts the subprocess.run calls one in-process session_start makes on a warm repo (one start first, so the
kept git answers and the cards' caches exist). Round 4 cut the repeats: the ship probe's ref answers ride the kept
cache, and the leads count shares find's listing."""
import subprocess
import unittest
import unittest.mock

from test_hooks import HookCase

REF_ONLY = {"rev-parse", "rev-list", "merge-base", "cherry"}


class SessionStartSpawns(HookCase):
    def start(self, sid):
        from sampo import hooks
        with unittest.mock.patch.object(subprocess, "run", wraps=subprocess.run) as run:
            hooks.session_start({"session_id": sid, "cwd": self.repo, "source": "startup"})
        return [list(x.args[0]) for x in run.call_args_list if x.args]

    def test_a_repeat_start_asks_git_no_ref_question_again(self):
        # cuts 2 and 3: ship_waiting and the per-call probes (worked_in, round held, next_for) read the kept ref answers
        self.fm("init")
        self.start("s1201")
        again = self.start("s1202")
        asked = [a for a in again if set(a) & REF_ONLY]
        self.assertEqual(asked, [], "a ref answer the stamp still holds is kept, not asked of git again")

    def test_one_tracked_and_one_untracked_listing_per_start(self):
        # cut 4: the leads count and find's scan share one listing of the repo; find alone asked two (-c and -o)
        self.fm("init")
        self.start("s1203")
        again = self.start("s1204")
        # only the repo listings (-z, no --cached: callcards' own --cached --others listings are not counted)
        listings = [a for a in again if "ls-files" in a and "-z" in a and "--cached" not in a]
        self.assertEqual(len(listings), 2, listings)
