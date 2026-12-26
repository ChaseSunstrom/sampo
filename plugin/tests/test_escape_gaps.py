"""T-10629: every escape gets an automatic why-not-caught and one fix per class of gap. A train that leaves a lane out, a
post-merge verify gone red, a reverted merge, a FIX that names a finished task: Sampo compares the red class with what the
task's own evidence ran (ledger rows only), names the gap (plugin/data/escape-gaps.json) and files one FIX per gap class,
not per lane. The clock is pinned (FOREMAN_NOW) so the week and the lookback window are exact."""
import datetime
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import eco
from sampo import escapegap as eg

T0 = datetime.datetime(2026, 12, 3, 12, 0, 0, tzinfo=datetime.timezone.utc)
RUN = "python3 plugin/tests/run.py "


def at(days=0.0, hours=0.0):
    return (T0 + datetime.timedelta(days=days, hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)
        self.enterContext(mock.patch.dict(os.environ, {"FOREMAN_NOW": at()}))
        self.n = 0

    def pin(self, days=0.0):
        return mock.patch.dict(os.environ, {"FOREMAN_NOW": at(days=days)})

    def lane(self, *cmds, status="active"):
        """A task whose evidence ran these commands (what its builder and accept ran)."""
        self.n += 1
        b, _ = eco.capture_once(self.p, f"Lane task number {self.n} about something", "FEATURE", "test")
        b = next(x for x in c.load_briefs(self.p) if x.id == b.id)
        for i, cmd in enumerate(cmds):
            b.add_evidence(cmd, "exit 0", step=i + 1, ran=True)
        b.meta["status"] = status
        c.save_brief(self.p, b)
        return b.id

    def cull(self, lanes, classes, hours=-1.0):
        """The train's own rows: one lane_train_red per parked lane and the lane_train_shape_cull that closes the search."""
        for i in lanes:
            c.log_event(self.p, "lane_train_red", task=i, ts=at(hours=hours - 0.01),
                        data={"cmd": "repo-shape", "failing": list(classes), "blamed": "shape bisection"})
        c.log_event(self.p, "lane_train_shape_cull", ts=at(hours=hours),
                    data={"parked": sorted(lanes), "kept": [], "classes": ", ".join(classes), "trees": 3})

    def gap_of(self, rows, gap=None):
        got = sorted({r["gap"] for r in rows})
        return got if gap is None else gap in got


class Classify(Base):
    def test_a_red_module_no_evidence_cmd_names_is_criterion_missed_class(self):
        t = self.lane(RUN + "test_other -k Alpha", RUN + "test_more")
        self.cull([t], ["test_run.ClosureReuse"])
        rows = eg.escapes(self.p)
        self.assertEqual([(r["task"], r["class"], r["gap"]) for r in rows],
                         [(t, "test_run.ClosureReuse", "criterion-missed-class")])

    def test_a_module_run_under_k_that_leaves_the_class_out_is_gate_narrower_than_the_train(self):
        t = self.lane(RUN + "test_run -k Alpha")
        self.cull([t], ["test_run.ClosureReuse"])
        self.assertEqual([r["gap"] for r in eg.escapes(self.p)], ["gate-narrower-than-train"])

    def test_a_module_run_under_k_that_names_the_class_is_not_narrower(self):
        t = self.lane(RUN + "test_run -k 'Alpha or ClosureReuse'")
        self.cull([t], ["test_run.ClosureReuse"])
        self.assertEqual([r["gap"] for r in eg.escapes(self.p)], ["unclassified"])

    def test_a_module_run_whole_is_never_narrower(self):
        t = self.lane(RUN + "test_run -k Alpha", RUN + "test_run")
        self.cull([t], ["test_run.ClosureReuse"])
        self.assertEqual([r["gap"] for r in eg.escapes(self.p)], ["unclassified"])

    def test_the_lanes_own_classes_come_from_its_red_row_not_the_whole_cull(self):
        a, b = self.lane(RUN + "test_x"), self.lane(RUN + "test_x")
        c.log_event(self.p, "lane_train_red", task=a, ts=at(hours=-1.1),
                    data={"cmd": "repo-shape", "failing": ["test_run.ClosureReuse"], "blamed": "shape bisection"})
        c.log_event(self.p, "lane_train_red", task=b, ts=at(hours=-1.1),
                    data={"cmd": "repo-shape", "failing": ["test_y.Other"], "blamed": "shape bisection"})
        c.log_event(self.p, "lane_train_shape_cull", ts=at(hours=-1.0),
                    data={"parked": sorted([a, b]), "kept": [], "classes": "test_run.ClosureReuse, test_y.Other", "trees": 3})
        self.assertEqual(sorted((r["task"], r["class"]) for r in eg.escapes(self.p)),
                         sorted([(a, "test_run.ClosureReuse"), (b, "test_y.Other")]))

    def test_a_cull_with_no_red_row_for_a_lane_blames_it_for_every_class_of_the_cull(self):
        t = self.lane(RUN + "test_x")
        c.log_event(self.p, "lane_train_shape_cull", ts=at(hours=-1.0),
                    data={"parked": [t], "kept": [], "classes": "test_run.ClosureReuse, test_y.Other", "trees": 3})
        self.assertEqual(sorted(r["class"] for r in eg.escapes(self.p)), ["test_run.ClosureReuse", "test_y.Other"])

    def test_a_lane_with_no_task_to_read_is_unclassified_not_dropped(self):
        self.cull(["T-99999"], ["test_run.ClosureReuse"])
        self.assertEqual([r["gap"] for r in eg.escapes(self.p)], ["unclassified"])

    def test_T13312_a_cull_older_than_a_week_is_still_read_over_the_whole_ledger_window(self):
        t = self.lane(RUN + "test_x")
        self.cull([t], ["test_run.ClosureReuse"], hours=-24.0 * 45)  # the old LOOKBACK_D (7 days) dropped this
        self.assertEqual([(r["task"], r["gap"]) for r in eg.escapes(self.p)], [(t, "criterion-missed-class")])

    def test_T13312_a_name_no_pattern_matches_is_unclassified_by_rule_of_and_never_empty(self):
        self.assertEqual(eg.rule_of("test_weird.Thing"), "unclassified")
        self.assertEqual(eg.rule_of("test_docs.MapShards"), "stale-hand-typed-list")

    def test_the_class_name_pattern_of_a_hand_typed_list_and_a_rule_in_a_message(self):
        t = self.lane(RUN + "test_docs")
        self.cull([t], ["test_docs.MapShards", "test_policy.Standing"])
        got = {r["class"]: r["gap"] for r in eg.escapes(self.p)}
        self.assertEqual(got, {"test_docs.MapShards": "stale-hand-typed-list", "test_policy.Standing": "rule-in-test-message-only"})

    def test_the_2026_12_03_instance_T_10590_ClosureReuse_is_a_criterion_that_missed_the_class(self):
        t = self.lane(RUN + "test_train -k Land")
        self.cull([t], ["test_run.ClosureReuse"])
        self.assertEqual(self.gap_of(eg.escapes(self.p)), ["criterion-missed-class"])


class Sweep(Base):
    def test_an_affected_cmd_and_a_red_text_sweep_module_is_affected_missed_text_sweep(self):
        t = self.lane(c.AFFECTED_LABEL + RUN + "test_train")
        self.cull([t], ["test_left_out.NoCut"])
        self.assertEqual([r["gap"] for r in eg.escapes(self.p)], ["affected-missed-text-sweep"])

    def test_a_red_module_that_is_not_in_the_text_sweep_list_is_only_a_missed_criterion(self):
        t = self.lane(c.AFFECTED_LABEL + RUN + "test_train")
        self.cull([t], ["test_other.Land"])
        self.assertEqual([r["gap"] for r in eg.escapes(self.p)], ["criterion-missed-class"])

    def test_a_text_sweep_module_with_no_affected_cmd_is_a_missed_criterion(self):
        t = self.lane(RUN + "test_train")
        self.cull([t], ["test_left_out.NoCut"])
        self.assertEqual([r["gap"] for r in eg.escapes(self.p)], ["criterion-missed-class"])

    def test_a_red_class_no_rule_matches_files_under_unclassified_and_is_never_dropped(self):
        t = self.lane(RUN + "test_train")
        self.cull([t], ["test_train.Land"])
        c.log_event(self.p, "lane_train_shape_all_red", ts=at(hours=-0.5),
                    data={"class": "test_weird.Thing", "lanes": 4, "base_rerun": "red", "kind": "base red"})
        got = {r["class"]: r["gap"] for r in eg.escapes(self.p)}
        self.assertEqual(got["test_weird.Thing"], "unclassified")
        self.assertIn("test_train.Land", got)
        out = eg.tick(self.p)
        self.assertIn("unclassified", [x["gap"] for x in out])

    def test_known_shape_failures_are_named_even_without_a_lane_or_a_command(self):
        groups = {
            "card-contract": ["test_callcards.ModelStep", "test_callcards.RankWords"],
            "fixture-isolation": ["test_run.EnvClassified", "test_suite_hygiene.SuiteHygiene"],
            "runner-recovery": ["test_serve.PoolUrgentReserve", "test_serve.StalledLaneResumed", "test_serve.ReexecDrain"],
            "ship-accounting": ["test_land_ship.Behind", "test_land_ship.Sha", "test_land_ship.Times"],
            "trunk-review-coverage": ["test_train.EveryPathToTrunkIsReviewed"],
        }
        for gap, classes in groups.items():
            for name in classes:
                self.assertEqual(eg.rule_of(name), gap, name)
                self.assertEqual(eg.classify(name + ".test_case", None), gap)
                self.assertEqual(eg.classify(name, [RUN + name.split(".")[0]]), gap)
                self.assertEqual(eg.rule_of(name + "Extra"), "unclassified")
        self.assertEqual(eg.rule_of("other_test_run.EnvClassified"), "unclassified")
        c.log_event(self.p, "lane_train_shape_all_red", ts=at(hours=-0.5),
                    data={"class": ["test_serve.PoolUrgentReserve", "test_serve.Unrelated"]})
        self.assertEqual({r["class"]: r["gap"] for r in eg.escapes(self.p)},
                         {"test_serve.PoolUrgentReserve": "runner-recovery", "test_serve.Unrelated": "unclassified"})

    def test_every_gap_class_of_the_data_file_names_its_rule_and_its_check(self):
        gaps = eg.gap_classes()
        self.assertEqual(set(gaps), {"criterion-missed-class", "gate-narrower-than-train", "affected-missed-text-sweep",
                                     "rule-in-test-message-only", "stale-hand-typed-list", "unclassified",
                                     "card-contract", "fixture-isolation", "runner-recovery", "ship-accounting",
                                     "trunk-review-coverage"})
        for g, d in gaps.items():
            self.assertTrue(d["rule"] and d["check"] and d["short"], g)


class Sources(Base):
    def test_a_post_merge_red_is_read_from_its_why_and_a_cut_class_is_not_trusted(self):
        t = self.lane(RUN + "test_x")
        why = "the full suite is red: test_run.ClosureReuse, test_y.Other, 3 left out (--all)"
        c.log_event(self.p, "pm_done", task=t, ts=at(hours=-1), data={"sha": "abc", "outcome": "exception", "why": why})
        self.assertEqual(sorted(r["class"] for r in eg.escapes(self.p)), ["test_run.ClosureReuse", "test_y.Other"])
        cut = "the full suite is red: " + "test_a.B, " * 40 + "test_run.Clos"
        c.log_event(self.p, "pm_done", task=t, ts=at(hours=-1), data={"sha": "abd", "outcome": "exception", "why": cut[:300]})
        self.assertNotIn("test_run.Clos", [r["class"] for r in eg.escapes(self.p)])

    def test_a_green_verify_and_a_conflict_with_no_classes_are_no_escape(self):
        t = self.lane(RUN + "test_x")
        c.log_event(self.p, "pm_done", task=t, ts=at(hours=-1), data={"sha": "a", "outcome": "green", "why": ""})
        c.log_event(self.p, "pm_done", task=t, ts=at(hours=-1),
                    data={"sha": "b", "outcome": "exception", "why": "the verify conflicts: CONFLICT in a.py"})
        c.log_event(self.p, "lane_revert_conflict", task=t, ts=at(hours=-1), data={"sha": "b", "reverts": ["x"]})
        self.assertEqual(eg.escapes(self.p), [])

    def test_a_reverted_merge_names_its_classes(self):
        t = self.lane(RUN + "test_x")
        c.log_event(self.p, "lane_revert_conflict", task=t, ts=at(hours=-1), data={"sha": "b", "classes": ["test_z.Zed"]})
        self.assertEqual([(r["task"], r["class"]) for r in eg.escapes(self.p)], [(t, "test_z.Zed")])

    def test_a_fix_that_names_a_finished_task_is_read_for_the_classes_in_its_title(self):
        t = self.lane(RUN + "test_x", status="done")
        c.log_event(self.p, "escape", task=t, ts=at(hours=-1),
                    data={"by": "T-9", "type": "FIX", "title": "Trunk red: test_run.ClosureReuse after T-1", "lenses": []})
        c.log_event(self.p, "escape", task=t, ts=at(hours=-1),
                    data={"by": "T-8", "type": "FIX", "title": "A typo in the help text", "lenses": []})
        self.assertEqual([(r["task"], r["class"]) for r in eg.escapes(self.p)], [(t, "test_run.ClosureReuse")])


class Tick(Base):

    def test_each_pass_reads_the_active_and_archived_filings_once_across_all_gaps(self):
        gaps = list(eg.gap_classes())
        self.assertGreaterEqual(len(gaps), 3)
        groups = {g: [dict(task=None, kind="escape", **{"class": "test_run.Red"}, at=at(hours=-1))] for g in gaps}
        folder = os.path.join(self.p.dir, "archive", "prior")
        os.makedirs(folder)
        for gap in gaps:
            key = f"{eg.KEY} {gap} {eg.week(T0)}"
            b, _ = eco.capture_once(self.p, f"Report {gap}\n{key}: original", "FIX", "escape-gap", key=key,
                                    budget=False)
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
            os.rename(b.path, os.path.join(folder, os.path.basename(b.path)))
        with mock.patch.object(eg, "groups", return_value=groups), mock.patch.object(
                c, "load_briefs", wraps=c.load_briefs) as reads:
            self.assertEqual(eg.tick(self.p), [])
        self.assertEqual([call.kwargs.get("include_archive", False) for call in reads.call_args_list], [False, True])

    def test_all_live_gaps_skip_archive_and_hold_only_until_the_next_tick(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        self.cull([self.lane(RUN + "test_run -k Alpha")], ["test_run.ClosureReuse"])
        first = eg.tick(self.p)
        self.assertEqual(len(first), 2)
        with mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as reads:
            self.assertEqual(eg.tick(self.p), [dict(hit, new=False) for hit in first])
        self.assertEqual([call.kwargs.get("include_archive", False) for call in reads.call_args_list], [False, False])
        b = c.find_brief(self.p, first[0]["task"])
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        self.assertEqual(eg.tick(self.p), [dict(first[1], new=False)])


    def test_an_edited_keyed_capture_keeps_ownership_across_weeks_and_archival(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        first, = eg.tick(self.p)
        b = c.find_brief(self.p, first["task"])
        self.assertTrue(b.meta.get("capture_key"))
        b.set_section("Raw request", "updated plan\n")
        c.save_brief(self.p, b)
        with self.pin(days=4):
            self.assertEqual(eg.tick(self.p), [dict(first, new=False)])
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
            folder = os.path.join(self.p.dir, "archive", "prior")
            os.makedirs(folder)
            os.rename(b.path, os.path.join(folder, os.path.basename(b.path)))
            self.assertEqual(eg.tick(self.p), [])
            self.cull([self.lane(RUN + "test_y")], ["test_run.ClosureReuse"], hours=85)
            again, = eg.tick(self.p)
            self.assertTrue(again["new"])
            self.assertNotEqual(again["task"], first["task"])

    def test_a_quotation_or_different_capture_key_cannot_own_a_gap(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        key = f"{eg.KEY} criterion-missed-class {eg.week(T0)}"
        user, _ = eco.capture_once(self.p, "Quoted report\n" + key, "FIX", "user")
        other, _ = eco.capture_once(self.p, "Other report\n" + key, "FIX", "escape-gap", key="other")
        row, = eg.tick(self.p)
        self.assertTrue(row["new"])
        self.assertNotIn(row["task"], (user.id, other.id))

    def test_a_legacy_unkeyed_gap_still_owns_its_filing(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        key = f"{eg.KEY} criterion-missed-class 2026-W47"
        original, _ = eco.capture_once(self.p, "Old report\n" + key, "FIX", "escape-gap")
        row, = eg.tick(self.p)
        self.assertEqual((row["task"], row["new"]), (original.id, False))

    def test_a_keyed_filing_can_cross_the_sunday_boundary(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        key = f"{eg.KEY} criterion-missed-class 2026-W48"
        original, _ = eco.capture_once(self.p, "Prior report\n" + key, "FIX", "escape-gap", key=key)
        row, = eg.tick(self.p)
        self.assertEqual((row["task"], row["new"]), (original.id, False))

    def test_three_culled_lanes_of_one_class_make_one_task_with_the_rule_and_the_check(self):
        lanes = [self.lane(RUN + "test_x") for _ in range(3)]
        self.cull(lanes, ["test_run.ClosureReuse"])
        out = eg.tick(self.p)
        self.assertEqual([(x["gap"], x["new"]) for x in out], [("criterion-missed-class", True)])
        self.assertEqual(sorted(out[0]["lanes"]), sorted(lanes))
        b = next(x for x in c.load_briefs(self.p) if x.id == out[0]["task"])
        self.assertEqual(b.type, "FIX")
        raw = b.section("Raw request")
        spec = eg.gap_classes()["criterion-missed-class"]
        self.assertIn(spec["rule"], raw)
        self.assertIn(spec["check"], raw)
        self.assertIn("test_run.ClosureReuse", raw)
        for i in lanes:
            self.assertIn(i, raw)
        self.assertIn(f"{eg.KEY} criterion-missed-class 2026-W49", raw)

    def test_two_classes_of_gap_file_two_tasks(self):
        a, b = self.lane(RUN + "test_x"), self.lane(RUN + "test_run -k Alpha")
        self.cull([a], ["test_run.ClosureReuse"])
        self.cull([b], ["test_run.ClosureReuse"], hours=-0.5)
        out = eg.tick(self.p)
        self.assertEqual(sorted(x["gap"] for x in out), ["criterion-missed-class", "gate-narrower-than-train"])
        self.assertEqual(len({x["task"] for x in out}), 2)

    def test_a_second_run_in_the_week_files_no_second_task(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        first = eg.tick(self.p)
        again = eg.tick(self.p)
        self.assertEqual([x["new"] for x in again], [False])
        self.assertEqual(again[0]["task"], first[0]["task"])
        self.assertEqual(len([b for b in c.load_briefs(self.p) if eg.KEY in b.section("Raw request")]), 1)

    def test_while_one_is_open_the_next_week_files_no_second_and_once_closed_only_new_rows_file_again(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        first = eg.tick(self.p)[0]
        with self.pin(days=4):  # Monday of the next ISO week
            self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"], hours=-1.0 + 24 * 4)
            held = eg.tick(self.p)
            self.assertEqual([(x["task"], x["new"]) for x in held], [(first["task"], False)])
            b = next(x for x in c.load_briefs(self.p) if x.id == first["task"])
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
            again = eg.tick(self.p)
            self.assertEqual([x["new"] for x in again], [True])  # the second cull is after the first filing
        with self.pin(days=11):  # a week on: no new row since the second filing; its open FIX is held, not filed again
            self.assertEqual([(x["task"], x["new"]) for x in eg.tick(self.p)], [(again[0]["task"], False)])

    def test_a_row_the_last_filing_already_stood_for_files_nothing_after_it_is_closed(self):
        self.cull([self.lane(RUN + "test_x")], ["test_run.ClosureReuse"])
        first = eg.tick(self.p)[0]
        b = next(x for x in c.load_briefs(self.p) if x.id == first["task"])
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        with self.pin(days=4):
            self.assertEqual(eg.tick(self.p), [])

    def test_the_task_text_is_redacted_and_cut(self):
        token = "ghp_" + "A" * 36  # pragma: allowlist secret
        row = {"kind": "escape", "task": "T-1", "class": f"test_run.{token}", "at": at()}  # the ledger redacts on write: this is the second line
        text = eg._text("unclassified", eg.gap_classes()["unclassified"], [row], "2026-W49")
        self.assertNotIn(token, text)
        self.assertIn("T-1", text)
        self.assertLess(max(len(x) for x in text.splitlines()), 900)
        t = self.lane(RUN + "test_x")
        self.cull([t], [f"test_run.{token}"])  # and a name the ledger redacted is no class: it is dropped, not filed whole
        self.assertEqual([r["class"] for r in eg.escapes(self.p)], [])


class Safe(Base):
    def test_a_failing_tick_is_logged_and_returns_nothing(self):
        with mock.patch.object(eg, "tick", side_effect=RuntimeError("boom")):
            self.assertEqual(eg.safe_tick(self.p), [])
        with open(os.path.join(c.state_dir(), "logs", "hooks.log"), encoding="utf-8") as f:
            self.assertIn("escapegap.tick", f.read())

    def test_a_torn_ledger_line_and_a_missing_data_file_stop_nothing(self):
        t = self.lane(RUN + "test_x")
        self.cull([t], ["test_run.ClosureReuse"])
        c.append_line(os.path.join(self.p.dir, "ledger.jsonl"), '{"event": "lane_train_shape_cull", "data": ')
        with mock.patch.object(eg, "_DATA", "/nonexistent/none.json"):
            self.assertEqual(eg.safe_tick(self.p), [])  # no gap table: nothing is filed, nothing raises
        self.assertEqual(len(eg.safe_tick(self.p)), 1)

    def test_the_pass_reads_ledger_rows_and_briefs_only(self):
        t = self.lane(RUN + "test_x")
        self.cull([t], ["test_run.ClosureReuse"])
        with mock.patch("subprocess.run", side_effect=AssertionError("no process")), \
                mock.patch("subprocess.Popen", side_effect=AssertionError("no process")):
            self.assertEqual(len(eg.escapes(self.p)), 1)

    def test_the_steer_meters_tick_lists_it_under_its_own_key(self):
        t = self.lane(RUN + "test_x")
        self.cull([t], ["test_run.ClosureReuse"])
        got = json.loads(self.fm("steers", "--tick", "--json").stdout)
        self.assertEqual([x["gap"] for x in got["escape_gaps"]], ["criterion-missed-class"])
        self.assertTrue(got["escape_gaps"][0]["task"].startswith("T-"))
        again = json.loads(self.fm("steers", "--tick", "--json").stdout)
        self.assertEqual(again["escape_gaps"], [])  # only the tasks this tick filed, as `recurring` is
        self.assertIn("0 escape gaps filed", self.fm("steers", "--tick").stdout)
