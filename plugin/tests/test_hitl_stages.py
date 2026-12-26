"""T-10554: a ship stage set to ask holds the push before anything is spent or pushed; under auto it goes on."""
import unittest
from unittest import mock

from helpers import SampoTestCase  # noqa: F401  (puts plugin/lib on the path, as the other hitl tests do)

from sampo import cli
from sampo import core as c
from sampo import release


class ShipStageHold(unittest.TestCase):
    def test_ask_holds_the_push_and_names_the_stage(self):
        line = "fm ship: held: the ship stage asks (project); a person answers yes at a terminal, nothing ran"
        with mock.patch("sampo.hitl.stage_hold", return_value=line), \
                mock.patch.object(release, "_spend") as spend:
            with self.assertRaises(cli.UsageError) as e:
                release._ship_stage_hold(object(), "T-1", "fm ship")
        self.assertIn("the ship stage asks", str(e.exception))
        self.assertIn("nothing was pushed", str(e.exception))
        spend.assert_not_called()

    def test_auto_lets_the_push_go_on_for_a_task_and_the_standing_ship(self):
        with mock.patch("sampo.hitl.stage_hold", return_value=None) as sh:
            release._ship_stage_hold("P", "T-1", "fm ship")
            release._ship_stage_hold("P", c.STANDING_SHIP, "fm ship")
        self.assertEqual([m.args for m in sh.call_args_list],
                         [("P", "ship", ["T-1"], "fm ship", "sampo fm ship"),
                          ("P", "ship", [None], "fm ship", "sampo fm ship")])


if __name__ == "__main__":
    unittest.main()
