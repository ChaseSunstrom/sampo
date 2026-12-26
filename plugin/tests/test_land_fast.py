"""T-10630: the quick land is the default way lanes land (T-13167 built the route in train._quick_land); this holds what
that route still owed. A lane that changes a hook or the guard's judge goes to the train with the hook bench (BenchLane); the
quick land has an off switch, SAMPO_FAST_LAND=0 or the project's `fast_land` meta (Fallback); lanes it refuses with no lane to
blame go back to the train alone, so prefix halving runs only on them (Refused); each land_train row says whether the batch
landed the quick way, and the measures read lanes per train-hour and the post-merge red rate by path (Rate).

Toy repos, as test_fastmerge: the affected tests are unittest files."""
# map-links: plugin/lib/sampo/train.py
import os
import unittest
from unittest import mock

from test_fastmerge import TEST, FastBase

from sampo import cli
from sampo import core as c
from sampo import fastmerge, lanes, measure, train


class Route(FastBase):
    def test_shape_pass_expires_if_trunk_moves_before_the_merge_lock(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        before = self.git("rev-parse", "HEAD")

        def pass_then_move(main, tip, trunk, tid, strict):
            self.assertTrue(strict)
            self.assertEqual(trunk, before)
            self.git("commit", "--allow-empty", "-qm", "another land")
            self.assertNotEqual(self.git("rev-parse", "HEAD"), trunk)
            return ""

        with c.git_seen(), mock.patch.object(lanes, "_return_shape", side_effect=pass_then_move):
            self.assertEqual(train._git(self.repo, "rev-parse", "HEAD").stdout.strip(), before)
            got = train._quick_land(self.p, self.repo, [a])
        self.assertEqual(got["merged"], [])
        self.assertIn("trunk moved", dict(got["left_out"])[a])
        self.assertEqual(self.git("log", "-1", "--format=%s"), "another land")
        self.assertEqual(train._quick_land(self.p, self.repo, [a])["merged"], [a])

    def test_unreadable_base_defers_to_train_before_checking_the_shape(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        git = train._git
        for rc, out in ((0, ""), (0, "HEAD"), (0, "b" * 39), (124, "b" * 40)):
            def unreadable(main, *args, **kw):
                if args == ("rev-parse", "HEAD"):
                    return mock.Mock(returncode=rc, stdout=out)
                return git(main, *args, **kw)

            with self.subTest(rc=rc, out=out), mock.patch.object(train, "_git", side_effect=unreadable), \
                    mock.patch.object(lanes, "_return_shape", return_value="") as shape, \
                    mock.patch.object(fastmerge, "merge_now", return_value={"merged": [], "refused": {}}) as merge:
                self.assertIsNone(train._quick_land(self.p, self.repo, [a]))
                shape.assert_not_called()
                merge.assert_not_called()

    def test_late_lanes_do_not_pay_for_checks_before_their_own_gate(self):
        from sampo import hitl
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        with mock.patch.object(hitl, "_LAND_SCOPE", set()), \
                mock.patch.object(lanes, "_return_shape", return_value="") as shape, \
                mock.patch.object(fastmerge, "merge_now") as merge:
            got = train._quick_land(self.p, self.repo, [a, b])
            shape.assert_not_called()
            merge.assert_not_called()
            self.assertEqual(got["merged"], [])
            self.assertEqual(got["left_out"], [], "no rejection or park against an unjudged lane")
            self.assertEqual(got["outside_scope"], [a, b])
            train._train_times(self.p, "land-1", 1, got, {}, 0.2)
            row = c.ledger_tail(self.p, 5, ["land_train"])[-1]["data"]
            self.assertEqual(row["outside_scope"], [a, b])
            self.assertEqual(hitl.land_scope(), set())

    def test_only_covered_lanes_run_and_the_next_land_can_still_take_the_rest(self):
        from sampo import hitl
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        with mock.patch.object(hitl, "_LAND_SCOPE", {a}), \
                mock.patch.object(lanes, "_return_shape", wraps=lanes._return_shape) as shape:
            got = train._quick_land(self.p, self.repo, [b, a])
            self.assertEqual([x.args[3] for x in shape.call_args_list], [a])
            self.assertEqual(got["merged"], [a])
            self.assertEqual(got["outside_scope"], [b])
            self.assertEqual(hitl.land_scope(), {a})
            train._train_times(self.p, "land-1", 1, got, {a: cli.need_brief(self.p, a)}, 1.0)
            self.assertEqual(c.ledger_tail(self.p, 5, ["land_train"])[-1]["data"]["outside_scope"], [b])
        with mock.patch.object(hitl, "_LAND_SCOPE", {b}):
            self.assertEqual(train._quick_land(self.p, self.repo, [b])["merged"], [b])

    def test_a_quick_landed_batch_writes_a_land_train_row_with_fast_true_and_a_trained_one_false(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        got = train._quick_land(self.p, self.repo, [a])
        self.assertTrue(got["quick"], got)
        by = {a: cli.need_brief(self.p, a)}
        train._train_times(self.p, "land-1", 1, got, by, 30.0)
        train._train_times(self.p, "land-1", 2, {"merged": ["T-9"], "left_out": []}, {}, 30.0)
        rows = [e["data"] for e in c.ledger_tail(self.p, 50, ["land_train"])]
        self.assertEqual([(r["train"], r["fast"]) for r in rows], [(1, True), (2, False)])

    def test_a_batch_that_landed_nothing_is_recorded_with_its_path_too(self):
        train._train_times(self.p, "land-1", 1, {"merged": [], "left_out": [("T-1", "held")], "quick": True}, {}, 5.0)
        self.assertIs([e["data"] for e in c.ledger_tail(self.p, 5, ["land_train"])][-1]["fast"], True)


class BenchLane(FastBase):
    def test_a_lane_that_changes_a_hook_or_the_guard_goes_to_the_train_with_the_hook_bench(self):
        for n, f in enumerate(("plugin/hooks/hooks.json", "plugin/settings.json", "plugin/lib/sampo/hooks.py",
                               "plugin/lib/sampo/selfgate.py", "plugin/lib/sampo/replay.py"), 1):
            a = self.lane(n, f, "# changed\n")
            self.assertIsNone(train._quick_land(self.p, self.repo, [a]), f)
            self.assertTrue(train.hook_lane(self.repo, train._lane_tip(self.repo, cli.need_brief(self.p, a))) or
                            train.pipeline_lane(self.repo, train._lane_tip(self.repo, cli.need_brief(self.p, a))), f)

    def test_a_lane_that_changes_only_other_plugin_files_lands_the_quick_way(self):
        a = self.lane(1, "plugin/lib/sampo/zz_other.py", "X = 1\n")
        with mock.patch.object(train, "train", side_effect=AssertionError("a train ran")):
            got = train._quick_land(self.p, self.repo, [a])
        self.assertEqual(got["merged"], [a], got)
        self.assertFalse(train.hook_lane(self.repo, train._lane_tip(self.repo, cli.need_brief(self.p, a))))

    def test_one_hook_lane_in_a_batch_sends_the_whole_batch_to_the_train(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "plugin/settings.json", "{}\n")
        with mock.patch.object(fastmerge, "merge_now", side_effect=AssertionError("merged the quick way")):
            self.assertIsNone(train._quick_land(self.p, self.repo, [a, b]))


class Fallback(FastBase):
    def test_the_env_switch_leaves_the_land_on_the_train(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        for off in ("0", "off"):
            with mock.patch.dict(os.environ, {"SAMPO_FAST_LAND": off}):
                self.assertIsNone(train._quick_land(self.p, self.repo, [a]), off)
        with mock.patch.dict(os.environ, {"FOREMAN_FAST_LAND": "0"}):
            self.assertIsNone(train._quick_land(self.p, self.repo, [a]), "the FOREMAN_ twin")
        with mock.patch.dict(os.environ, {"SAMPO_FAST_LAND": "1"}), \
                mock.patch.object(train, "train", side_effect=AssertionError("a train ran")):
            self.assertEqual(train._quick_land(self.p, self.repo, [a])["merged"], [a])

    def test_the_project_meta_switch_leaves_the_land_on_the_train(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        c.update_meta(self.p, fast_land=False)
        self.assertIsNone(train._quick_land(self.p, self.repo, [a]))
        c.update_meta(self.p, fast_land=None)
        self.assertEqual(train._quick_land(self.p, self.repo, [a])["merged"], [a])

    def test_no_affected_command_or_a_paused_project_leaves_the_land_on_the_train(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        c.update_meta(self.p, paused=True)
        self.assertIsNone(train._quick_land(self.p, self.repo, [a]))
        c.update_meta(self.p, paused=None, affected=None)
        self.assertIsNone(train._quick_land(self.p, self.repo, [a]))


class Refused(FastBase):
    def test_a_refusal_that_names_no_lane_is_an_unblamed_reason_and_a_named_one_is_not(self):
        a = self.lane(1, "test_x.py", TEST.format("X", "not __import__('os').path.exists('y.flag')"))
        b = self.lane(2, "y.flag", "1\n")
        got = fastmerge.merge_now(self.p, [a, b], "test", default=True)
        self.assertEqual(got["merged"], [])
        self.assertTrue(all(isinstance(w, fastmerge.Unblamed) for w in got["refused"].values()), got["refused"])
        self.assertIn("together", got["refused"][a])
        data = [e["data"] for e in c.ledger_tail(self.p, 20, ["fast_merge"])][-1]
        self.assertIs(type(data["refused"][a]), str, "the ledger keeps plain text")

    def test_the_lanes_the_quick_land_could_not_blame_go_to_the_train_alone(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        d = self.lane(3, "test_d.py", TEST.format("D", "True"))
        quick = {"merged": [a], "refused": {b: fastmerge.Unblamed("together red"), d: "red alone: it turns D red"}}
        trained = []

        def fake_train(p, main, ids, **kw):
            trained.append(list(ids))
            return {"merged": list(ids), "left_out": []}
        with mock.patch.object(fastmerge, "merge_now", return_value=quick), mock.patch.object(train, "train", fake_train):
            got = train._quick_land(self.p, self.repo, [a, b, d])
        self.assertEqual(trained, [[b]], "only the lane no lane was blamed for goes to the train")
        self.assertEqual(got["merged"], [a, b])
        self.assertEqual([i for i, _ in got["left_out"]], [d], "a lane the judge named stays parked with its reason")
        self.assertTrue(got["quick"])

    def test_a_train_that_cannot_run_leaves_those_lanes_parked_and_the_quick_merges_standing(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        quick = {"merged": [a], "refused": {b: fastmerge.Unblamed("together red")}}
        for err in (c.PolicyError("a red base"), c.LockTimeout("busy")):
            with mock.patch.object(fastmerge, "merge_now", return_value=quick), \
                    mock.patch.object(train, "train", side_effect=err):
                got = train._quick_land(self.p, self.repo, [a, b])
            self.assertEqual(got["merged"], [a], "the lane the quick land merged is not lost")
            self.assertEqual([i for i, _ in got["left_out"]], [b])
            self.assertIn("train", dict(got["left_out"])[b])

    def test_nothing_unblamed_means_no_train(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with mock.patch.object(train, "train", side_effect=AssertionError("a train ran")):
            self.assertEqual(train._quick_land(self.p, self.repo, [a])["merged"], [a])


class Rate(FastBase):
    def rows(self, *rows):
        for n, (lanes_, secs, fast) in enumerate(rows, 1):
            c.log_event(self.p, "land_train", data={"land": "L", "train": n, "lanes": lanes_, "seconds": secs,
                                                    "gate_s": 0, "wait_s": 0, "at": 1.0, "accepted": {}, **(
                                                        {"fast": fast} if fast is not None else {})})

    def test_lanes_per_train_hour_overall_and_by_path(self):
        self.rows((["T-1", "T-2"], 360.0, True), (["T-3"], 3600.0, False), (["T-4", "T-5", "T-6"], 7200.0, None), ([], 600.0, True))
        evs = c.ledger_tail(self.p, 50, ["land_train"])
        got = measure.lanes_per_train_hour(evs, 0.0)
        # a train that landed nothing counts: its hour was spent
        self.assertEqual(got, {"all": {"trains": 4, "lanes": 6, "hours": 3.27, "per_hour": 1.84},
                               "fast": {"trains": 2, "lanes": 2, "hours": 0.27, "per_hour": 7.5},
                               "train": {"trains": 2, "lanes": 4, "hours": 3.0, "per_hour": 1.33}})
        self.assertEqual(sorted(measure.MEASURES["lanes-per-train-hour"](evs, 0.0)), [0.0, 1.0, 1.5, 20.0],
                         "the measure's readers give one rate per train, so its median is read like the others")
        self.assertEqual(sorted(measure.MEASURES["lanes-per-train-hour-fast"](evs, 0.0)), [0.0, 20.0])
        self.assertIn("lanes-per-train-hour", measure.NAMES)

    def test_a_window_with_no_trains_reads_nothing(self):
        self.assertEqual(measure.MEASURES["lanes-per-train-hour"]([], 0.0), [])
        self.assertEqual(measure.lanes_per_train_hour([], 0.0)["all"]["per_hour"], None)

    def test_the_post_merge_red_rate_is_reds_per_merged_lane_split_by_path(self):
        recs = {"a1": ("green", True), "a2": ("red", True), "a3": ("green", True), "a4": ("pending", True),
                "b1": ("green", False), "b2": ("conflict", False), "b3": ("red", False), "b4": ("green", False)}
        fake = {sha: {"sha": sha, "state": st, "fast_merge": fast, "n": i} for i, (sha, (st, fast)) in enumerate(recs.items())}
        with mock.patch.object(lanes, "pm_records", return_value=fake):
            got = measure.post_merge_red_rate(self.p)
        self.assertEqual(got["fast"], {"merged": 4, "judged": 3, "red": 1, "rate": 0.33})
        self.assertEqual(got["train"], {"merged": 4, "judged": 4, "red": 2, "rate": 0.5})
        self.assertEqual(got["all"], {"merged": 8, "judged": 7, "red": 3, "rate": 0.43})

    def test_no_verdicts_yet_is_no_rate(self):
        with mock.patch.object(lanes, "pm_records", return_value={}):
            self.assertIsNone(measure.post_merge_red_rate(self.p)["all"]["rate"])

    def test_a_skipped_or_superseded_verify_cannot_dilute_the_rate_and_an_automatic_revert_preserves_the_red(self):
        rows = [{"state": s} for s in ("pending", "running", "unverified", "timeout", "unknown")]
        rows.extend([dict(state="reverted", note="reverted by hand"), dict(state="green", covered_by="later", narrowed=False),
                     dict(state="green", reused_from="prior"), dict(state="green", partial=True),
                     dict(state="green", receipt_pending={"token": "unfinished"})])
        records = {str(i): dict(row, sha=str(i), fast_merge=True) for i, row in enumerate(rows)}
        with mock.patch.object(lanes, "pm_records", return_value=records):
            self.assertEqual(measure.post_merge_red_rate(self.p)["fast"], dict(merged=10, judged=0, red=0, rate=None))
            records["failed"] = dict(state="reverted", sha="failed", fast_merge=True, note="red after merge: a check failed")
            records["tip"] = dict(state="green", sha="tip", covered_by="tip", narrowed=False)
            got = measure.post_merge_red_rate(self.p)
        self.assertEqual(got["fast"], dict(merged=11, judged=1, red=1, rate=1))
        self.assertEqual(got["all"], dict(merged=12, judged=2, red=1, rate=0.5))


if __name__ == "__main__":
    unittest.main()
