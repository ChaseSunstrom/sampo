"""T-5087. A suite badge cannot replace unrelated checks on a release."""
# map-links: plugin/lib/sampo/release.py plugin/lib/sampo/lanes.py plugin/lib/sampo/cli.py
import json
import os
from pathlib import Path
from unittest import mock

from test_release import ShipRecordsCase
from sampo import core as c, lanes, release


class ShipChecks(ShipRecordsCase):
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.sha = self.rev("HEAD")
        self.tree = self.rev("HEAD^{tree}")
        self.base = self.rev("HEAD~4")
        self.file = Path(lanes._pm_dir(self.p), ".full.json")
        self.lint = Path(self.tmp, "lint-runs")
        self.checks = [self.suite, f"echo lint >> {self.lint}", "test -f d.txt"]
        c.update_meta(self.p, checks=self.checks)
        self.enterContext(mock.patch.dict(os.environ, self.env))

    def proof(self, checks=None, **kw):
        lanes.pm_full_pass(self.p, self.repo, self.sha, self.suite)
        row = dict(lanes.pm_full_passes(self.p)[-1], **kw)
        if checks is not None:
            row["checks"] = checks
        else:
            row.pop("checks", None)
        self.file.write_text(json.dumps([row]))

    def verify(self):
        return release._verified(self.p, self.repo, self.suite, self.base, "")[0]

    def train(self, tree=None, red=False, partial=0):
        rows = [{"cmd": cmd, "exit": 0} for cmd in self.checks]
        rows[partial]["affected"] = ["test_calc"]
        if red:
            rows[-1]["exit"] = 1
        c.log_event(self.p, "check_run", data={"env": c.env_id(), "tree": (tree or self.tree)[:12],
                    "code_tree": c.code_tree(self.repo, self.tree), "train": [self.tid], "results": rows})

    def test_partial_malformed_or_legacy_receipt_cannot_prove_a_second_gate_even_with_green_merge(self):
        self.rec("HEAD")
        for coverage in (None, self.checks[:2], self.checks[1:], " ".join(self.checks), ["ok", {}]):
            self.proof(coverage)
            with self.subTest(coverage=coverage):
                self.assertIsNone(self.verify())
                self.assertIsNone(release._verify_on_tree(self.p, self.repo, self.suite, self.tree))

    def test_incomplete_receipt_makes_ship_run_its_own_gate(self):
        self.proof(self.checks[:2])
        ship = self.ship()
        self.assertEqual(ship.returncode, 0, ship.stdout + ship.stderr)
        self.assertEqual(self.runs(), ["full"])
        self.assertEqual(self.main_log()[0], "add d")
        self.assertEqual(self.lint.read_text(), "lint\n")
        self.assertEqual(lanes.pm_full_passes(self.p)[-1]["checks"], self.checks)

    def test_a_red_extra_check_refuses_even_an_explicit_green_test(self):
        self.proof()
        c.update_meta(self.p, checks=[self.suite, "false"])
        before = self.main_log()
        ship = self.ship()
        self.assertNotEqual(ship.returncode, 0)
        self.assertEqual(self.runs(), ["full"])
        self.assertEqual(self.main_log(), before)
        self.assertEqual(len(lanes.pm_full_passes(self.p)), 1)

    def test_strict_receipt_still_needs_every_check_and_current_environment(self):
        Path(self.p.dir, "run.require-proof").touch()
        self.proof([self.suite])
        self.assertIsNone(self.verify())
        self.proof(list(reversed(self.checks)))
        self.assertEqual(self.verify(), self.sha)
        self.proof(self.checks, env="different")
        self.assertIsNone(self.verify())

    def test_train_covers_the_other_gates_only_on_the_exact_tree_and_only_while_green(self):
        self.proof()
        self.train(self.rev("HEAD~1^{tree}"))
        self.assertIsNone(self.verify())
        self.train(partial=2)
        self.assertIsNone(self.verify())
        self.train()
        self.assertEqual(self.verify(), self.sha)
        self.train(red=True)
        self.assertIsNone(self.verify())

    def test_config_change_invalidates_complete_proof_and_writer_names_only_actual_checks(self):
        lanes.pm_full_pass(self.p, self.repo, self.sha, self.suite)
        self.assertEqual(lanes.pm_full_passes(self.p)[-1]["checks"], [self.suite])
        lanes.pm_full_pass(self.p, self.repo, self.sha, self.suite, checks=self.checks[1:])
        self.assertEqual(self.verify(), self.sha)
        c.update_meta(self.p, checks=self.checks+["another gate"])
        self.assertIsNone(self.verify())

    def test_train_pass_does_not_complete_an_explicitly_partial_check_list(self):
        self.proof(self.checks[:2])
        self.train()
        self.assertIsNone(self.verify())
        self.proof(self.checks)
        self.assertEqual(self.verify(), self.sha)
