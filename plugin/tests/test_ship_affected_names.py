"""T-5096 (child c3 of T-4309, Tests cost what changed): a ship stopped by its affected stage names up to three failing tests
with their exception lines, from the stage's own record (its tests/run.py run is stamped with a run id), as the full run's
refusal does (T-5046): nobody reruns the affected tests to learn which failed. No record: the output's FAIL:/ERROR: blocks.
The slot-cut retry is its own run with its own id."""
# map-links: plugin/lib/sampo/release.py, plugin/lib/sampo/core.py
import contextlib
import types
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)
from sampo import breaker, cli, release
from sampo import core as c

RUN = "python3 plugin/tests/run.py test_a test_b"
OUT = ("FAIL: test_one (test_a.A.test_one)\n----------\nAssertionError: 7 != 8\n\nERROR: test_two (test_b.B.test_two)\n"
       "----------\nValueError: bad value\n\nRan 2 tests in 1.0s\n\nFAILED (2 classes)\n  failed class: test_a.A\n"
       "  failed class: test_b.B\n")


class _Deadline:
    def remaining(self):
        return 900

    def expired(self):
        return False

    def stop(self, why):
        raise AssertionError(why)


@contextlib.contextmanager
def _stage(p, name, *a, **k):
    yield _Deadline()


class AffectedNames(unittest.TestCase):
    def run_stage(self, runs, records=None, cmd=RUN):
        """_affected_first with every run red: `runs` is the (code, output) each c.run_command gives in turn, `records`
        {run id seen in the env: a run.py record}; returns (the refusal the stage raised, the env run ids it stamped)."""
        ids, calls = [], iter(runs)

        def run_command(wt, command, limit, **kw):
            ids.append(kw["env"].get(c.RUN_ID_ENV))
            return next(calls)

        def record(root, command, run_id=None):
            return (records or {}).get(run_id)

        p = types.SimpleNamespace(slug="s", dir="/d", lane=None)
        with mock.patch.object(cli, "affected", return_value=(cmd, ["plugin/tests/test_a.py"], None)), \
                mock.patch.object(release, "_run_times", return_value=({}, "", 1)), \
                mock.patch.object(release, "_affected_limit", return_value=(600, "")), \
                mock.patch.object(cli, "_venv_env", side_effect=lambda root, env, cmd=None: (env, None)), \
                mock.patch.object(breaker, "stage", _stage), \
                mock.patch.object(c, "run_command", side_effect=run_command), \
                mock.patch.object(c, "run_record", side_effect=record), \
                mock.patch.object(c, "wait_for_load", lambda *a, **k: None), \
                mock.patch.object(release, "_rerun_red", return_value=None), \
                mock.patch("builtins.print"):
            with self.assertRaises(cli.UsageError) as cx:
                release._affected_first(p, "/wt", "base", {})
        return str(cx.exception), ids

    def test_it_names_the_failing_tests_with_their_exception_lines_from_the_stage_record(self):
        rec = {"ok": False, "failed": [{"class": "test_a.A", "test": "test_one", "first": "AssertionError: from the record"},
                                       {"class": "test_b.B", "test": "test_two", "first": "ValueError: bad value"}]}

        msg, ids = self.run_stage([(1, OUT)], records=None)
        self.assertIn("test_a.A.test_one: AssertionError: 7 != 8", msg, "no record: the output's blocks name them")
        self.assertIn("test_b.B.test_two: ValueError: bad value", msg)
        self.assertEqual(len(ids), 1)
        self.assertTrue(ids[0], "the run is stamped with a run id")
        rid = ids[0]
        with mock.patch.object(c, "new_run_id", return_value="fixedid"):
            msg, ids = self.run_stage([(1, "cut output with no names\n")], records={"fixedid": rec})
        self.assertEqual(ids, ["fixedid"])
        self.assertIn("test_a.A.test_one: AssertionError: from the record", msg)
        self.assertIn("nothing was pushed", msg)
        self.assertTrue(rid)

    def test_at_most_three_tests_then_a_count(self):
        rec = {"ok": False, "failed": [{"class": f"test_m{i}.M{i}", "test": "t", "first": f"E{i}: x"} for i in range(5)]}
        with mock.patch.object(c, "new_run_id", return_value="rid"):
            msg, _ = self.run_stage([(1, OUT)], records={"rid": rec})
        self.assertIn("first failures: ", msg)
        self.assertEqual(sum(f"test_m{i}.M{i}.t" in msg for i in range(5)), 3, msg)
        self.assertIn("(+2 more)", msg)

    def test_a_command_that_is_not_run_py_is_not_stamped(self):
        msg, ids = self.run_stage([(1, OUT)], cmd="python3 -m unittest test_a")
        self.assertEqual(ids, [None])
        self.assertIn("test_a.A.test_one", msg, "the output's blocks still name the test")

    def test_the_slot_cut_retry_is_its_own_run_with_its_own_id_and_its_record(self):
        cut = "  not run class: test_c.C\nran out of time\n"
        recs = {"id1": {"ok": False, "failed": [{"class": "x.X", "test": "t", "first": "E: wrong record"}]},
                "id2": {"ok": False, "failed": [{"class": "test_c.C", "test": "t", "first": "AssertionError: retry"}]}}
        with mock.patch.object(c, "new_run_id", side_effect=["id1", "id2"]), \
                mock.patch.object(release, "_cut_only", side_effect=[["test_c.C"], []]), \
                mock.patch("sampo.lanes.pm_rerun_cmd", return_value=RUN):
            msg, ids = self.run_stage([(124, cut), (1, OUT)], records=recs)
        self.assertEqual(ids, ["id1", "id2"])
        self.assertIn("test_c.C.t: AssertionError: retry", msg)
        self.assertNotIn("wrong record", msg)


if __name__ == "__main__":
    unittest.main()
