"""T-10636: the red events of a train (lane_train_red, lane_train_shape_cull, trunk_red_shape) carry the lane's changed files
(at most 40), the failing test's file and line when it can be found, and the rule id when the red class is indexed
(plugin/data/escape-gaps.json's class patterns), so a backtest reads where a red came from without joining other rows. The
keys are additive: an event written before them still parses, and the existing keys keep their values."""
# map-links: plugin/lib/sampo/train.py
import os
import textwrap
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import eco
from sampo import escapegap as eg
from sampo import train

DEMO = textwrap.dedent('''\
    import unittest


    class Plain(unittest.TestCase):
        def test_one(self):
            pass

        def test_two(self):
            pass


    class MapShards(unittest.TestCase):
        def test_budget(self):
            pass
    ''')


class Fields(ForemanTestCase):
    """The helper: files, sites and rules from a root, a diff and the failing names."""

    def setUp(self):
        super().setUp()
        self.root = self.enterContext(__import__("tempfile").TemporaryDirectory())
        os.makedirs(os.path.join(self.root, "plugin", "tests"))
        with open(os.path.join(self.root, "plugin", "tests", "test_demo.py"), "w", encoding="utf-8") as f:
            f.write(DEMO)

    def test_files_are_capped_at_40_and_the_rest_is_counted(self):
        got = train._red_fields(self.root, {f"src/f{n:03d}.py" for n in range(55)}, [])
        self.assertEqual(len(got["files"]), 40)
        self.assertEqual(got["files"], sorted(got["files"]))
        self.assertEqual(got["files_more"], 15)

    def test_a_short_diff_names_every_file_and_no_more_count(self):
        got = train._red_fields(self.root, ["a.py", "b.py"], [])
        self.assertEqual(got["files"], ["a.py", "b.py"])
        self.assertNotIn("files_more", got)

    def test_the_site_is_the_test_files_path_and_the_line_of_the_failing_test(self):
        got = train._red_fields(self.root, ["plugin/tests/test_demo.py"], ["test_demo.Plain.test_two", "test_demo.MapShards"])
        self.assertEqual(got["sites"], ["plugin/tests/test_demo.py:8", "plugin/tests/test_demo.py:12"])

    def test_a_module_alone_or_an_unknown_test_gets_the_path_and_the_class_line_never_a_made_up_line(self):
        got = train._red_fields(self.root, [], ["test_demo", "test_demo.Plain.test_gone", "test_demo.Gone.test_x"])
        self.assertEqual(got["sites"], ["plugin/tests/test_demo.py", "plugin/tests/test_demo.py:4", "plugin/tests/test_demo.py"])

    def test_a_name_with_no_file_or_a_path_shaped_name_gives_no_site_and_no_error(self):
        got = train._red_fields(self.root, [], ["test_nowhere.K.test_x", "../../etc/passwd", "a/b.C.d", ""])
        self.assertEqual(got["sites"], [])

    def test_a_test_file_that_is_a_symlink_out_of_the_root_is_not_read(self):
        out = self.enterContext(__import__("tempfile").TemporaryDirectory())
        with open(os.path.join(out, "test_far.py"), "w", encoding="utf-8") as f:
            f.write(DEMO)
        os.symlink(os.path.join(out, "test_far.py"), os.path.join(self.root, "plugin", "tests", "test_far.py"))
        self.assertEqual(train._red_fields(self.root, [], ["test_far.Plain.test_one"])["sites"], [])

    def test_T13312_a_red_no_pattern_indexes_is_named_unclassified_in_rules_and_is_not_dropped(self):
        got = train._red_fields(self.root, [], ["test_demo.Plain.test_one", "test_demo.MapShards.test_budget"])
        self.assertEqual(got["rules"], {"test_demo.MapShards.test_budget": "stale-hand-typed-list"})
        self.assertEqual(got["unclassified"], ["test_demo.Plain.test_one"], "kept by name, not dropped")
        self.assertEqual(got["rule"], "stale-hand-typed-list")
        only = train._red_fields(self.root, [], ["test_demo.Plain.test_one"])
        self.assertEqual((only["rules"], only["unclassified"]), ({}, ["test_demo.Plain.test_one"]))
        self.assertNotIn("rule", only)

    def test_the_rule_id_is_the_gap_class_the_red_names_pattern_indexes_and_absent_otherwise(self):
        got = train._red_fields(self.root, [], ["test_demo.MapShards.test_budget"])
        self.assertEqual(got["rule"], "stale-hand-typed-list")
        self.assertEqual(got["rules"], {"test_demo.MapShards.test_budget": "stale-hand-typed-list"})
        none = train._red_fields(self.root, [], ["test_demo.Plain.test_one"])
        self.assertNotIn("rule", none)
        self.assertEqual(none["rules"], {})

    def test_a_helper_that_fails_gives_no_fields_never_an_error(self):
        with mock.patch.object(train, "_red_site", side_effect=RuntimeError("boom")):
            self.assertEqual(train._red_fields(self.root, ["a.py"], ["test_demo.Plain.test_one"]), {})


class Ledger(ForemanTestCase):
    """A fake cull: the train's own emitters write the rows, the ledger gives them back."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "test_demo.py"), "w", encoding="utf-8") as f:
            f.write(DEMO)
        self.lane = eco.capture_once(self.p, "Lane task about something", "FEATURE", "test")[0].id

    def rows(self, kind):
        return [e for e in c.ledger_events(self.p, kinds=[kind])]

    def test_a_shape_cull_writes_the_red_row_and_the_cull_row_with_the_files_the_site_and_the_rule(self):
        files = {f"plugin/lib/sampo/m{n}.py" for n in range(45)} | {"plugin/tests/test_demo.py"}
        train._log_left_out(self.p, self.lane, "shape red", "repo-shape", ["test_demo.MapShards"], "shape bisection",
                            self.repo, files)
        train._log_shape_cull(self.p, {self.lane: files}, [], ["test_demo.MapShards"], 3, self.repo)
        (red,) = self.rows("lane_train_red")
        d = red["data"]
        self.assertEqual((d["cmd"], d["failing"], d["blamed"]), ("repo-shape", ["test_demo.MapShards"], "shape bisection"))
        self.assertEqual(len(d["files"]), 40)
        self.assertEqual(d["files_more"], 6)
        self.assertEqual(d["sites"], ["plugin/tests/test_demo.py:12"])
        self.assertEqual(d["rule"], "stale-hand-typed-list")
        (cull,) = self.rows("lane_train_shape_cull")
        d = cull["data"]
        self.assertEqual((d["parked"], d["kept"], d["classes"], d["trees"]), ([self.lane], [], "test_demo.MapShards", 3))
        self.assertEqual(len(d["files"]), 40)
        self.assertEqual(d["sites"], ["plugin/tests/test_demo.py:12"])
        self.assertEqual(d["rule"], "stale-hand-typed-list")

    def test_a_gate_red_row_keeps_its_old_keys_and_gains_the_fields(self):
        train._log_left_out(self.p, self.lane, "its merge turns the gates red", "python3 plugin/tests/run.py x",
                            ["test_demo.Plain.test_one"], "it changed plugin/tests/test_demo.py, the failing test",
                            self.repo, ["plugin/tests/test_demo.py"])
        (red,) = self.rows("lane_train_red")
        d = red["data"]
        self.assertEqual(d["cmd"], "python3 plugin/tests/run.py x")
        self.assertEqual(d["failing"], ["test_demo.Plain.test_one"])
        self.assertEqual(d["files"], ["plugin/tests/test_demo.py"])
        self.assertEqual(d["sites"], ["plugin/tests/test_demo.py:5"])
        self.assertNotIn("rule", d)
        self.assertIn("left out of a merge train: its merge turns the gates red", c.find_brief(self.p, self.lane).section("Log"))

    def test_the_trunk_red_row_carries_the_site_and_the_rule_and_no_lane_files(self):
        b = eco.capture_once(self.p, "Trunk red placeholder", "FIX", "test")[0]
        with mock.patch.object(eco, "trunk_red_file", return_value=(b, True)):
            train._trunk_red_capture(self.p, "a" * 40, ["test_demo.MapShards"])
        (row,) = self.rows("trunk_red_shape")
        d = row["data"]
        self.assertEqual(d["classes"], ["test_demo.MapShards"])
        self.assertEqual(d["left_out"], 0)
        self.assertEqual(d["files"], ["(could not be read)"], "T-14145: no such commit: said, never shown as no file")
        self.assertEqual(d["sites"], ["plugin/tests/test_demo.py:12"])
        self.assertEqual(d["rule"], "stale-hand-typed-list")

    def test_an_event_written_before_the_fields_still_parses_and_new_ones_do_not_break_the_escape_reader(self):
        c.log_event(self.p, "lane_train_red", task=self.lane,
                    data={"cmd": "repo-shape", "failing": ["test_demo.MapShards"], "blamed": "shape bisection"})
        train._log_left_out(self.p, self.lane, "w", "repo-shape", ["test_demo.MapShards"], "shape bisection", self.repo, ["a.py"])
        old, new = self.rows("lane_train_red")
        self.assertEqual(old["data"].get("files", []), [])
        self.assertEqual(old["data"].get("sites", []), [])
        self.assertEqual(new["data"]["files"], ["a.py"])
        train._log_shape_cull(self.p, {self.lane: ["a.py"]}, [], ["test_demo.MapShards"], 1, self.repo)
        got = eg._red_rows(self.p, "")  # the escape pass reads the cull's classes and the red rows' failing list
        self.assertEqual([(r["kind"], r["task"], r["class"]) for r in got],
                         [("lane_train_shape_cull", self.lane, "test_demo.MapShards")])


class ShapeCullLoad(unittest.TestCase):
    """T-10646: the cull event carries the host's 1-minute load per CPU, so a cull under load can be told from one on a quiet host."""

    def cull(self, host):
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": host}), mock.patch.object(c, "log_event") as log:
            train._log_shape_cull(None, {"T-1": ["plugin/lib/sampo/x.py"]}, ["T-2"], ["test_x.Y"], 1, "/nonexistent")
        return log.call_args.kwargs["data"]

    def test_the_cull_event_carries_load_per_cpu(self):
        self.assertEqual(self.cull("load=3,cpus=4")["load_per_cpu"], 0.75)

    def test_a_host_with_no_cpus_gives_no_load_per_cpu(self):
        self.assertIsNone(self.cull("load=3,cpus=0")["load_per_cpu"])
