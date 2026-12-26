"""T-5210. Never run an outward command. The only disposable folder is empty."""
# map-links: plugin/lib/sampo/council.py plugin/lib/sampo/councilrisk.py plugin/lib/sampo/smith.py
from pathlib import Path
from unittest.mock import Mock, patch

from test_code import FIX, CodeCase, call, plan
from test_council import reply
from test_council_smith import MARK
from sampo import core, council, smith


class Steps(CodeCase):
    def act(self, *votes):
        (Path(self.repo) / "scratch").mkdir()
        small = self.serve("openai", call("run", cmd="pwd"), call("run", cmd="rm -r scratch"), *FIX, name="small")
        big = self.serve("openai", plan(), name="big")
        big.asides[MARK] = list(votes)
        self.code("fix add", "--model", "small", "--planner", "big")
        checks = [e["data"] for e in core.ledger_events(core.find_project(self.repo), ("council",))]
        self.assertEqual([d["point"] for d in checks], ["plan", "step", "done"])
        self.assertIn("rm -r scratch", str(big.asked[MARK][0]))
        return small.said(2), checks[1]

    def test_split_blocks_execution_and_tells_actor_why(self):
        message, row = self.act(reply(False, "protect workspace"), reply(False))
        self.assertIn("protect workspace", message)
        self.assertEqual(row["decision"], "refuse")
        self.assertTrue((Path(self.repo) / "scratch").is_dir())

    def test_agreement_allows_the_exact_guard_approved_action(self):
        message, row = self.act(reply(True))
        self.assertEqual(row["decision"], "agree")
        self.assertIn("exit 0", message)
        self.assertFalse((Path(self.repo) / "scratch").exists())

    def test_guard_denial_is_final_and_outward_split_cannot_launch(self):
        run = Mock(spec=smith.Run)
        run.review_pair = ("a", "b")
        run.review_author = {"name": "a"}
        run.request = "publish"
        run.guard.return_value = "blocked"
        with patch.object(smith, "run_bounded") as launch:
            self.assertIn("guard", smith.Run.run_cmd(run, "git push origin tmp"))
            run.opinion.assert_not_called()
            run.guard.return_value = None
            run.opinion.return_value = {"decision": "refuse"}
            run.objection.return_value = "not reviewed"
            self.assertIn("not reviewed", smith.Run.run_cmd(run, "git push origin tmp"))
            launch.assert_not_called()
            self.assertEqual(run.opinion.call_args.args[1]["name"], "a")
        self.assertEqual(council.risky("git push origin tmp"), "outward")

    def test_with_no_seat_a_risky_command_does_not_run_and_says_how_to_seat_one(self):  # T-5210
        run = Mock(spec=smith.Run)
        run.review_pair, run.guard.return_value, run.root, run.watching, run.cap = (), None, "/tmp", None, 1
        run.run_job.side_effect = lambda cmd, reap=False: smith.run_bounded(cmd, run.root, 1)  # T-3231: run_cmd's one way out
        with patch.object(smith, "run_bounded", return_value=(0, "")) as launch:
            got = smith.Run.run_cmd(run, "rm -r scratch")
            self.assertIn("--council NAME", got)
            launch.assert_not_called()
            self.assertIn("exit 0", smith.Run.run_cmd(run, "pwd"))  # a plain command asks nobody
            launch.assert_called_once()
