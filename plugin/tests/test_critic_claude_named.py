"""T-14498. A UI change needing a fresh verdict must name a missing Claude CLI."""
# map-links: plugin/lib/sampo/critic.py plugin/lib/sampo/doctor.py
import os
import shutil
import tempfile
import unittest
from unittest import mock

import test_close_gates as gates
from sampo import core as c, critic, doctor, ideas, train


class CriticAvailability(unittest.TestCase):
    def test_missing_cli_refuses_before_start_and_doctor_names_the_same_gap(self):
        with tempfile.TemporaryDirectory() as empty, mock.patch.dict(os.environ, PATH=empty), \
                mock.patch.object(ideas, "run_children", return_value=[]) as launch:
            with self.assertRaisesRegex(critic.CriticUnavailable, "claude.*PATH") as error:
                critic.ask("opus", "review", [], "fixture", "T-0001", "design_critic")
            launch.assert_not_called()
            result = doctor.check_design_critic()
            self.assertEqual(result.status, "WARN")
            self.assertIn("design critic", result.name)
            self.assertIn(str(error.exception), result.detail)

    def test_present_cli_preserves_model_and_does_not_probe_it_in_doctor(self):
        with mock.patch.object(shutil, "which", return_value="/fixture/claude"), \
                mock.patch.object(ideas, "run_children", return_value=[("reply", None)]) as launch:
            self.assertEqual(doctor.check_design_critic().status, "PASS")
            launch.assert_not_called()
            model = critic.pick_model("opus")
            self.assertEqual(critic.ask(model, "review", [], "fixture", "T-0001", "design_critic"), "reply")
            argv = launch.call_args.args[0][0][0]
            self.assertEqual(argv[argv.index("--model") + 1], model)


class MissingOnClose(gates.CloseSetup):
    ui_task, write_shot, reshoot = gates.DesignCritic.ui_task, gates.DesignCritic.write_shot, gates.DesignCritic.reshoot

    def test_ui_close_refuses_by_name_without_spending_a_round_or_starting_a_child(self):
        tid = self.ui_task()
        brief = c.find_brief(self.p, tid)
        which = shutil.which

        def missing(name, *args, **kw):
            return None if name == "claude" else which(name, *args, **kw)

        with mock.patch.object(shutil, "which", side_effect=missing), \
                mock.patch.object(critic, "missing_views", return_value=[]), \
                mock.patch.object(ideas, "run_children", return_value=[]) as launch:
            gaps = [g for g in train._close_refusals(self.p, brief, self.repo) if "design critic" in g]
        self.assertEqual(len(gaps), 1)
        self.assertIn("claude", gaps[0])
        self.assertIn("PATH", gaps[0])
        self.assertIn("sampo task finish", gaps[0])
        self.assertEqual(critic._rounds(self.p, tid), 0)
        launch.assert_not_called()
