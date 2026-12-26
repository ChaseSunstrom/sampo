"""T-8461 / T-8199: the SessionStart cuts keep their behaviour. A sweep runs once a window, not at each start; the card
digest hashes LIB once per pass and must still equal the digest a card gets read alone."""
import os
import sys
import time
import unittest

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import callcards, hooks  # noqa: E402


class DueEvery(SampoTestCase):
    def setUp(self):
        super().setUp()
        os.makedirs(hooks.c.state_dir(), exist_ok=True)  # a real state dir exists by the time a hook runs

    def test_a_stamp_makes_a_sweep_due_once_per_window(self):
        self.assertTrue(hooks._due_every("t8461-sweep.stamp", 60), "first call: never run, so due")
        self.assertFalse(hooks._due_every("t8461-sweep.stamp", 60), "inside the window: not due")

    def test_a_stamp_older_than_the_window_is_due_again(self):
        path = os.path.join(hooks.c.state_dir(), "t8461-old.stamp")
        self.assertTrue(hooks._due_every("t8461-old.stamp", 60))
        old = time.time() - 3600
        os.utime(path, (old, old))
        self.assertTrue(hooks._due_every("t8461-old.stamp", 60), "an hour since the last run: due")


class CardDigestHoist(unittest.TestCase):
    def test_a_card_read_alone_has_the_digest_the_shared_pass_gave_it(self):
        found, _broken = callcards.cards()
        self.assertTrue(found, "the repo ships cards")
        for name, card in sorted(found.items())[:8]:
            alone = callcards._load(card["dir"])
            self.assertEqual(alone["digest"], card["digest"], name)


if __name__ == "__main__":
    unittest.main()
