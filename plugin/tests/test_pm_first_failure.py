"""T-5095: behind verification retains the first failed test and exception across later diagnostic reruns."""
# map-links: plugin/lib/sampo/lanes.py
import os
from unittest import mock

from test_postmerge import PmCase

from sampo import core as c
from sampo import lanes


class FirstFailure(PmCase):
    def setUp(self):
        super().setUp()
        self.tid = self.task()
        self.lane("one")
        self.env(FM_POSTMERGE_CMD="python3 plugin/tests/run.py")
        self.sha = self.merge("one", self.tid)
        self.runs = []

    def check(self, expected, rerun=0, parent=0, wrong=False):
        # The scratch checkout is real. Only the test commands and their run.py --last record are stand-ins.
        def execute(root, cmd, *a, **kw):
            self.runs.append((cmd, kw.get("run_id")))
            code = [1, rerun, parent][len(self.runs) - 1]
            return code, "FAIL: test_t (test_demo.Some.test_t)\n" if code else "OK"
        def read(root, cmd, run_id):
            self.assertTrue(run_id)
            self.assertEqual((cmd, run_id), self.runs[0])
            return dict(ok=False, run_id="other" if wrong else run_id,
                        failed=[dict(**{"class": "test_demo.Some"}, test="test_t", first="AssertionError: expected four"),
                                dict(**{"class": "test_demo.Some"}, test="test_u", first="ValueError: unexpected input")])
        with mock.patch.object(c, "run_command", side_effect=execute), mock.patch.object(c, "run_record", side_effect=read) as calls, \
                mock.patch.object(lanes, "pm_shape_cmd", return_value=""), \
                mock.patch.object(lanes, "pm_rerun_cmd", return_value="only the failed tests"), \
                mock.patch.object(lanes, "_pm_trunk_red_culprit", return_value=(None, 0, "fixture")):
            lanes.pm_verify(self.p, self.repo, self.sha)
        self.assertEqual(len(self.runs), 3 if rerun else 2, self.runs)
        self.assertEqual(self.rec(self.sha)["state"], expected)
        self.assertEqual(calls.call_count, 1)
        return self.rec(self.sha)

    def names(self, rec):
        self.assertEqual(rec.get("first_run_id"), self.runs[0][1])
        self.assertTrue(rec["first_run_id"])
        log = c.find_brief(self.p, self.tid).section("Log")
        for line in ("test_t: AssertionError: expected four", "test_u: ValueError: unexpected input"):
            self.assertIn(line, log)
            self.assertIn(line, str(rec["first_failures"]))

    def test_flaky(self):
        self.names(self.check("green"))

    def test_inherited(self):
        self.names(self.check("inherited", 1, 1))

    def test_kept_and_taken_back_by_a_person(self):
        self.names(self.check("kept", 1))
        self.assertIn("expected four", c.find_brief(self.p, self.rec(self.sha)["fix"]).section("Raw request"), "its fix says what failed")
        with mock.patch("sampo.hitl.agent_session", return_value=""), mock.patch.object(lanes.sys, "stdin", mock.Mock(isatty=lambda: True)):
            lanes.pm_revert_asked(self.p, self.repo, self.sha)
        self.assertIn("expected four", self.rec(self.sha)["note"])
        self.assertIn("expected four", lanes.recovery_after(self.p, c.find_brief(self.p, self.tid)))

    def test_different_run_id_is_never_borrowed(self):
        rec = self.check("green", wrong=True)
        self.assertFalse(rec.get("first_failures"))
        self.assertNotIn("expected four", c.find_brief(self.p, self.tid).section("Log"))

    def test_omitted_check_and_conflict_probe_keep_their_own_evidence(self):
        cmd = "python3 plugin/tests/run.py test_extra"
        c.update_meta(self.p, checks=[cmd])
        def read(root, command, stamp):
            self.assertEqual(command, cmd)
            self.assertTrue(stamp)
            self.assertEqual(ran.call_args.kwargs.get("run_id"), stamp)
            return {"run_id": stamp, "ok": False, "failed": [
                {"class": "test_extra.Case", "test": "test_m", "first": "ValueError: extra\nlater"}]}
        with mock.patch.object(c, "run_command", return_value=(1, "truncated")) as ran, \
                mock.patch.object(c, "run_record", side_effect=read) as lookup:
            _, red = lanes._pm_behind_run(self.p, self.repo, [cmd], initial=self.sha)
            self.assertEqual(red, (cmd, 1, "truncated"))
            first = c.ledger_events(self.p, ("postmerge_first_failure",))[-1]["data"]
            self.assertEqual(first["first_failures"], ["test_extra.Case.test_m: ValueError: extra"])
            other = {}
            self.assertEqual(lanes._pm_cmd_at(self.repo, self.sha, cmd, first=other), (1, "truncated"))
            self.assertEqual(other["first_failures"], first["first_failures"])
            self.assertNotEqual(other["first_run_id"], first["first_run_id"])
            self.assertEqual((ran.call_count, lookup.call_count), (2, 2))

    def test_legacy_runner_never_reexecutes_a_suite_to_read_missing_metadata(self):
        path = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "run.py"), "w") as f:
            f.write(f"open({self.mark!r}, 'w').write('full')\n")
        self.assertIsNone(c.run_record(self.repo, "python3 plugin/tests/run.py", "missing"))
        self.assertFalse(os.path.exists(self.mark), "a runner without a record reader repeated the suite")

    def test_batch_reads_the_actual_id_before_the_rerun(self):
        path = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "run.py"), "w") as f:
            f.write(f"""import json, os, sys
if '--last' in sys.argv:
    with open('red.json') as row:
        data = json.load(row)
    assert sys.argv[1:] == ['--last', '--json', '--run-id', data['run_id']]
    print(json.dumps(data))
else:
    with open({self.mark!r}, 'a') as mark:
        print('full', file=mark)
    with open('red.json', 'w') as row:
        json.dump(dict(ok=False, run_id=os.environ['SAMPO_TEST_RUN_ID'],
                       failed=[None, {{'class': 'test_demo.Some', 'test': 'test_t',
                                         'first': 'AssertionError: expected four\\nsecond line'}}]), row)
    print('FAIL: test_t (test_demo.Some.test_t)')
    sys.exit(1)
""")
        self.git("add", "plugin/tests/run.py")
        self.git("commit", "-qm", "install demo test")
        head = self.git("rev-parse", "HEAD")
        lanes.pm_record(self.p, head, self.task("second"), self.repo, spawn=False)
        self.env(FM_POSTMERGE_RERUN=f"echo diagnostic >> {self.mark}", FM_POSTMERGE_SHAPE="true")
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["full", "diagnostic"])
        row = self.rec(head)
        self.assertTrue(row["first_run_id"])
        self.assertEqual(row["first_failures"], ["test_demo.Some.test_t: AssertionError: expected four"])
        self.assertEqual(self.rec(self.sha)["first_run_id"], row["first_run_id"])
        self.assertIn("expected four", c.find_brief(self.p, self.tid).section("Log"))
