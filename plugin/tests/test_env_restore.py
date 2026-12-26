"""T-7696 (T-6736 review): a helper that sets a name for a while and puts the environment back must restore only the names the
caller set. A caller that set FOREMAN_X alone must get FOREMAN_X back and must not find a SAMPO_X written by the restore."""
# map-links: plugin/lib/sampo/hooks.py plugin/lib/sampo/callcards.py
import os
import sys
import unittest
from unittest import mock

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(PLUGIN, "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from sampo import callcards, hooks  # noqa: E402


class EnvRestoreSampoName(unittest.TestCase):
    def test_sampo_name_is_not_written_when_the_caller_set_only_foreman_lock_wait(self):
        seen = {}

        def fake_main(argv):
            seen["during"] = os.environ.get("SAMPO_LOCK_WAIT")
            return 0

        with mock.patch.dict(os.environ, {"FOREMAN_LOCK_WAIT": "5"}), mock.patch("sampo.cli.main", side_effect=fake_main), \
                mock.patch("os.chdir"):
            os.environ.pop("SAMPO_LOCK_WAIT", None)
            hooks._fm_inline(os.getcwd(), "sid", "x")
            self.assertNotIn("SAMPO_LOCK_WAIT", os.environ, "restore wrote a SAMPO_ name the caller never set")
            self.assertEqual(os.environ.get("FOREMAN_LOCK_WAIT"), "5")
        self.assertEqual(float(seen["during"]), 1.0)  # the helper did set its own name while it ran

    def test_sampo_name_is_not_written_by_bench_one_when_the_caller_set_only_foreman_cards(self):
        with mock.patch.dict(os.environ, {"FOREMAN_CARDS": "smith", "FOREMAN_CARD_ORIGIN": "user"}), \
                mock.patch("sampo.louhi._smith_arm", side_effect=RuntimeError("stop")):
            os.environ.pop("SAMPO_CARDS", None)
            os.environ.pop("SAMPO_CARD_ORIGIN", None)
            with self.assertRaises(RuntimeError):
                callcards._bench_one("base", {}, "model", "arm")
            self.assertNotIn("SAMPO_CARDS", os.environ, "restore wrote a SAMPO_ name the caller never set")
            self.assertNotIn("SAMPO_CARD_ORIGIN", os.environ)
            self.assertEqual(os.environ.get("FOREMAN_CARDS"), "smith")
            self.assertEqual(os.environ.get("FOREMAN_CARD_ORIGIN"), "user")

    def test_a_sampo_name_the_caller_set_is_put_back_as_it_was(self):
        with mock.patch.dict(os.environ, {"SAMPO_CARDS": "keep"}), \
                mock.patch("sampo.louhi._smith_arm", side_effect=RuntimeError("stop")):
            with self.assertRaises(RuntimeError):
                callcards._bench_one("base", {}, "model", "arm")
            self.assertEqual(os.environ.get("SAMPO_CARDS"), "keep")


if __name__ == "__main__":
    unittest.main()
