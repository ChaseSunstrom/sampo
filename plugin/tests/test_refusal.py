"""T-6389 (and the refused_command batch, T-8310): a refusal that costs the lead a turn names the one next call."""
from helpers import ForemanTestCase


class RefusalNextCall(ForemanTestCase):
    def test_no_verb_refusal_names_the_next_call(self):
        # T-6389: `sampo --json` names no verb, so the refusal gave no next call and the lead spent a turn on a guess
        p = self.fm("--json", check=False)
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertIn("the following arguments are required: <command>", p.stderr)
        self.assertIn("Next: sampo next", p.stderr, p.stderr)

    def test_unknown_flag_refusal_still_names_the_verb_example_not_sampo_next(self):
        # a refusal that names a verb keeps its own e.g. line; only the verb-less refusal gets the generic next call
        p = self.fm("task", "ac", "--bogus", check=False)
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertNotIn("Next: sampo next", p.stderr, p.stderr)


class RefusalLaneVerbs(ForemanTestCase):
    def test_inspection_never_imports_mirrors_or_folds_tasks(self):
        from unittest import mock
        from sampo import cli
        with mock.patch.object(cli, "_sync_in") as sync, mock.patch.object(cli, "_fold_trunk_red") as fold, \
                mock.patch("sampo.lanes.cmd_lane", return_value=0):
            self.assertEqual(cli.main(["lane", "status", "--no-preview"]), 0)
        sync.assert_not_called()
        fold.assert_not_called()

    def test_inspection_alias_refuses_action_flags_instead_of_discarding_them(self):
        self.fm("init")
        for args in (["--now"], ["--retry"], ["--shadow"], ["--audit", "l", "h", "r"], ["--no-land"],
                     ["--batch", "0"], ["--why", "because"]):
            with self.subTest(flag=args[0]):
                p = self.fm("lane", "status", *args, check=False)
                self.assertNotEqual(p.returncode, 0)
                self.assertIn(args[0], p.stderr)

    def test_lane_show_runs_as_lane_list(self):
        # T-7367: `sampo lane show T-1` (26 such refusals a week) named `lane new`, which creates a lane; the call that
        # shows the lanes is `lane list`. T-14360: the word now runs as `lane list` (quietly), so no turn is lost to it
        p = self.fm("lane", "show", "T-1", check=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("ran `fm lane list`", p.stdout + p.stderr, "show is answered by the list call, not a new lane")
        self.assertIn("No lane for T-1", p.stdout)
