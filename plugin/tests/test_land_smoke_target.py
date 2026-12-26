#!/usr/bin/env python3
# T-7044: a hand close from an unset smoke target. land.log had 433 'left for a hand close' lines whose only red record was
# `sampo smoke` answering "nothing to check yet" in a repo with no smoke target: a check that can never pass there is not
# applicable, so its lane closes; a red test beside it, or a target that really fails, still refuses the close.
import json
import os
from unittest import mock

from helpers import ForemanTestCase, PLUGIN  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import core as c


class SmokeTarget(ForemanTestCase):
    def setUp(self):
        super().setUp()
        # Evidence and finish both execute the stored command. Use this checkout's CLI on a clean machine.
        self.enterContext(mock.patch.dict(os.environ, PATH=os.path.join(PLUGIN, "bin") + os.pathsep + os.environ["PATH"]))
        self.fm("init")
        self.p = c.find_project(self.repo)

    def task(self, *steps):
        args = ["task", "new", "Close without a smoke target", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true"]
        for s in steps:
            args += ["--step", s]
        tid = json.loads(self.fm(*args, "--json").stdout)["id"]
        self.fm("focus", tid)
        return tid

    def test_a_smoke_run_that_found_no_target_is_not_applicable_and_the_close_goes_through(self):
        tid = self.task("the product is checked")
        r = self.fm("task", "evidence", tid, "--step", "1", "--run", "sampo smoke", check=False)
        self.assertNotEqual(r.returncode, 0, "the recorded run is red: nothing to check yet")
        r = self.fm("task", "finish", tid, "--audit", "self check", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")
        self.assertIn("no smoke target", r.stdout + r.stderr)  # logged with its reason, never silent

    def test_a_smoke_target_that_really_fails_still_refuses_the_close(self):
        tid = self.task("the product is checked")
        self.fm("smoke", "set", "cmd", "false")  # a target now: its red run is a defect, not a missing target
        self.fm("task", "evidence", tid, "--step", "1", "--run", "sampo smoke", check=False)
        r = self.fm("task", "finish", tid, "--audit", "self check", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("failing (recorded)", r.stdout + r.stderr)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_a_red_test_beside_the_smoke_run_still_refuses_the_close(self):
        tid = self.task("the tests pass", "the product is checked")
        self.fm("task", "evidence", tid, "--step", "1", "--run", "false", check=False)
        self.fm("task", "evidence", tid, "--step", "2", "--run", "sampo smoke", check=False)
        r = self.fm("task", "finish", tid, "--audit", "self check", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("step 1", r.stdout + r.stderr)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_a_red_infra_or_migration_check_beside_a_no_target_smoke_run_is_never_excused(self):
        # the appended finals (infra, migration, data) are judged with the rest: a no-target smoke run excuses nothing else
        from sampo import cli
        results = [("final", None, "sampo smoke", 1, "nothing to check yet"),
                   ("final", None, "fm prove --infra", 1, "fail: schema")]
        self.assertEqual(cli._no_target_smoke(self.p, results, {}), {})
        self.assertEqual(set(cli._no_target_smoke(self.p, results[:1], {})), {("final", None)})

    def test_sampo_smoke_off_is_not_a_check_to_excuse(self):
        from sampo import smoke
        self.assertFalse(smoke.is_check("sampo smoke off"))
        self.assertTrue(smoke.is_check("sampo smoke"))

    def test_a_newline_or_a_compound_is_never_a_plain_check_to_excuse(self):
        from sampo import smoke
        self.assertFalse(smoke.is_check("sampo smoke\nfalse"), "a second line is a second command")
        self.assertFalse(smoke.is_check("sampo smoke && echo ok"))
        self.assertTrue(smoke.runs_smoke("sampo smoke && echo ok"), "a compound still runs the check: judged at brief time")
        self.assertTrue(smoke.runs_smoke("false; fm smoke"))
        self.assertFalse(smoke.runs_smoke("sampo smoke set cmd false"))
        self.assertFalse(smoke.runs_smoke("sampo smokers"))

    def test_a_refusal_cached_under_older_code_for_a_no_target_run_does_not_hold_the_land(self):
        # the land's own gate (close_landed -> _close -> _refused_before), not only the CLI finish
        import time
        from unittest import mock
        from sampo import train
        tid = self.task("the product is checked")
        b = c.find_brief(self.p, tid)
        b.append_log("land: close refused: sampo smoke: nothing to check yet @ "
                     f"{train._brief_hash(b)} abc1234 oldcode", ts=c.iso(time.time() - 60))
        c.save_brief(self.p, b)
        with mock.patch.object(train, "_code_id", lambda: "newcode"):
            self.assertIsNone(train._refused_before(c.find_brief(self.p, tid), "abc1234"))


if __name__ == "__main__":
    import unittest
    unittest.main()
