"""T-5227: a blocked task is freed within minutes of its last dependency closing. The review records each kept task's open
waits; due() then reads the ledger since the review and says so at once when a waited-on task closes or a task is
blocked, instead of waiting out the hour. An unchanged block keeps the hourly cadence and asks no model again. The
model is replaced by a stub here: blocked._ask is the one place a model is asked."""
import os
import subprocess
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import blocked
from sampo import core as c
from sampo import lanepilot, lanes, night, serve, train

T0 = "2026-11-01T00:00:00Z"  # when the blocks are written
REVIEW = "2026-11-01T02:00:00Z"  # the review that records the waits
SOON = "2026-11-01T02:20:00Z"  # 20 minutes on: well inside the hour


class Stub:
    """blocked._ask's stand-in: answers a block's reason with `holds`, and counts the questions."""

    def __init__(self, holds):
        self.holds, self.asked = holds, []

    def __call__(self, p, kind, prompt, choices, **kw):
        self.asked.append(kind)
        if kind != "block-holds":
            return None
        return {"choice": self.holds, "probability": 0.9, "cleared": True}


class BlockFixture(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for t in ("Build the parser", "Wire the parser in", "Ship the docs", "Ask about the key"):
            self.fm("task", "new", t, "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)
        self.fm("task", "set", "T-0002", "depends_on+=T-0001")
        old = c.find_brief(self.p, "T-0002")  # legacy reasonless block, held only by T-0001
        old.meta["status"] = "blocked"
        old.append_log("blocked", ts=T0)
        c.save_brief(self.p, old)

    def at(self, now, *args):
        return self.fm(*args, env={"FOREMAN_NOW": now})

    def review(self, now, stub=None):
        with mock.patch.object(blocked, "_ask", stub or Stub("tasks")), mock.patch.dict(os.environ, {"FOREMAN_NOW": now}):
            return blocked.review(self.p)

    def due(self, now):
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": now}):
            return blocked.due(self.p)

    def status(self, tid):
        return c.find_brief(self.p, tid).status


class BlockedSoon(BlockFixture):
    def test_the_review_records_each_kept_tasks_open_waits(self):
        self.review(REVIEW)
        self.assertEqual(blocked.load(self.p)["waits"], {"T-0002": ["T-0001"]})

    def test_closing_the_waited_task_makes_the_review_due_at_once(self):
        self.review(REVIEW)
        self.assertFalse(self.due(SOON))  # nothing has happened: the hourly cadence stands
        self.at("2026-11-01T02:21:00Z", "task", "drop", "T-0001", "done elsewhere")
        self.assertTrue(self.due("2026-11-01T02:22:00Z"))  # the waited-on task closed: due now, not at 03:00
        res = self.review("2026-11-01T02:22:00Z")
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0002"])
        self.assertEqual(self.status("T-0002"), "planned")

    def test_the_sweep_tick_frees_the_task_as_soon_as_its_wait_closes(self):
        self.review(REVIEW)
        self.at("2026-11-01T02:21:00Z", "task", "drop", "T-0001", "done elsewhere")
        with mock.patch.object(blocked, "_ask", Stub("tasks")), \
                mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-01T02:22:00Z"}):
            res = night.tick(self.p, fetch_ci=False)
        self.assertEqual(res.get("unblocked"), ["T-0002"])
        self.assertEqual(self.status("T-0002"), "planned")

    def test_closing_an_unrelated_task_keeps_the_hourly_cadence(self):
        self.review(REVIEW)
        self.at(SOON, "task", "drop", "T-0004", "not needed")
        self.assertFalse(self.due("2026-11-01T02:21:00Z"))

    def test_a_new_block_makes_the_review_due_at_once(self):
        self.review(REVIEW)
        self.at(SOON, "task", "block", "T-0003", "waits for the user's API key")
        self.assertTrue(self.due("2026-11-01T02:21:00Z"))

    def test_a_task_done_in_another_task_counts_as_a_close(self):
        self.review(REVIEW)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": SOON}):  # sampo task drop --done-in writes this event
            c.log_event(self.p, "task_done_in", task="T-0001", data={"host": "T-0003", "reason": ""})
        self.assertTrue(self.due("2026-11-01T02:21:00Z"))

    def test_an_unchanged_block_asks_no_model_again(self):
        self.at(T0, "task", "block", "T-0003", "waits for T-0001 to land")
        first = Stub("tasks")
        self.review(REVIEW, first)
        self.assertEqual(first.asked, ["block-holds"])  # the reason is read once, and kept
        self.assertFalse(self.due("2026-11-01T02:30:00Z"))
        self.at("2026-11-01T02:31:00Z", "task", "drop", "T-0001", "done elsewhere")
        second = Stub("tasks")
        res = self.review("2026-11-01T02:32:00Z", second)
        self.assertEqual(sorted(x["id"] for x in res["freed"]), ["T-0002", "T-0003"])
        self.assertEqual(second.asked, [])  # the cached verdict frees it: no model asked again


class LandedWait(BlockFixture):
    """T-12151: the blocker can stay open after the work lands."""

    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def land(self, tid="T-0001", trunk="main"):
        self.git("switch", "-qc", "foreman/" + tid)
        with open(os.path.join(self.repo, tid), "w") as f:
            f.write("the change\n")
        self.git("add", tid)
        self.git("commit", "-qm", tid + ": implemented")
        b = c.find_brief(self.p, tid)
        b.meta.update(reviewed_tip=self.git("rev-parse", "HEAD"), status="verifying")
        c.save_brief(self.p, b)
        self.git("switch", "-q", trunk)
        self.git("merge", "--no-ff", "-qm", "Merge " + tid + ": implemented", "foreman/" + tid)

    def event(self, tids, kind="lane_landed"):
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": REVIEW}):
            c.log_event(self.p, kind, task=tids, data={"tasks": tids.split(",")})

    def test_same_second_batch_landing_wakes_only_a_recorded_wait(self):
        self.review(REVIEW)
        self.event("T-0003,T-0004")
        self.assertFalse(self.due(SOON))
        self.event("T-0003,T-0001")
        self.assertTrue(self.due(SOON))
        self.assertFalse(self.review(REVIEW)["freed"])  # an event is a cue, never the evidence
        self.assertFalse(self.due(SOON))
        self.event("T-0001", "lane_verified")
        self.assertTrue(self.due(SOON))

    def test_review_releases_explicit_wait_without_closing_or_verifying_the_blocker(self):
        self.land()
        self.assertEqual([x["id"] for x in self.review(SOON)["freed"]], ["T-0002"])
        by_id = {b.id: b for b in c.load_briefs(self.p)}
        self.assertEqual(by_id["T-0002"].status, "planned")
        self.assertEqual(c.open_deps(by_id["T-0002"], by_id), ["T-0001"])
        self.assertEqual(by_id["T-0001"].status, "verifying")
        self.assertNotIn("lane_verified", by_id["T-0001"].meta)

    def test_a_reverted_merge_or_only_a_feature_branch_is_not_a_landing(self):
        self.git("switch", "-qc", "feature")
        self.land(trunk="feature")
        self.assertFalse(self.review(SOON)["freed"])
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--ff-only", "feature")
        self.git("revert", "--no-edit", "-m", "1", "HEAD")
        self.assertFalse(self.review(SOON)["freed"])

    def test_a_configured_integration_branch_needs_its_normal_proof(self):
        self.land()
        for name, value in (("run.integration-branch", "main"), ("run.require-proof", "1")):
            with open(os.path.join(self.p.dir, name), "w") as f:
                f.write(value)
        self.assertFalse(self.review(SOON)["freed"])

    def tick(self, *, runner=False, start=None):
        with mock.patch.object(blocked, "review") as review, mock.patch.object(blocked, "_ask") as ask, \
                mock.patch.object(lanes, "collect_builder_spend"), mock.patch.object(lanepilot, "_awaiting") as waiting, \
                mock.patch.object(train, "_start_pilot_sweep") as launch:
            waiting.return_value = []
            if start:
                waiting.side_effect = [[("T-0004", "tip")], []]
                launch.side_effect = start
            if runner:
                result = serve._pilot_sweep_tick(self.p, self.repo, now=1000.)
                self.assertEqual(result, bool(start))
            else:
                self.assertEqual(lanepilot._sweep(self.p, self.repo, None), [])
            ask.assert_not_called()
            review.assert_not_called()

    def change(self, line=None, **meta):
        b = c.find_brief(self.p, "T-0002")
        b.meta.update(meta)
        if line:
            b.append_log(line)
        c.save_brief(self.p, b)

    def test_idle_runner_releases_an_explicit_wait_once_without_a_nightly_review(self):
        self.land()
        self.tick(runner=True)
        self.assertEqual(self.status("T-0002"), "planned")
        self.tick()
        self.assertEqual([e["task"] for e in c.ledger_events(self.p, ["task_unblock"])], ["T-0002"])
        self.assertFalse(blocked.load(self.p))  # do not move the hourly review's watermark

    def test_pilot_waits_for_the_last_sibling_in_prose_and_checks_a_shared_sweep_only_once(self):
        self.change("blocked: after siblings not built: HTTP server (T-0001) and runners (T-0003) are active")
        self.land()
        self.tick()
        self.assertEqual(self.status("T-0002"), "blocked")
        self.land("T-0003")

        def sweep(p):
            self.assertEqual(self.status("T-0002"), "blocked")
            self.assertEqual(lanepilot._sweep(p, self.repo, None), [])
            return True

        with mock.patch.object(lanes, "landed", wraps=lanes.landed) as landed:
            self.tick(runner=True, start=sweep)
        self.assertEqual(landed.call_count, 2)
        self.assertEqual(self.status("T-0002"), "planned")

    def test_dry_sweep_and_paused_pilot_or_runner_do_not_touch_a_wait(self):
        self.land()
        with mock.patch.object(lanepilot, "_awaiting", return_value=[]), mock.patch("sampo.cli.out"):
            lanepilot.cmd(self.p, SimpleNamespace(id=None, all=True, dry=True), self.repo)
        self.assertEqual(self.status("T-0002"), "blocked")
        c.update_meta(self.p, paused=True)
        self.tick()
        self.tick(runner=True)
        self.assertEqual(self.status("T-0002"), "blocked")
        c.update_meta(self.p, paused=False)
        self.tick()
        self.assertEqual(self.status("T-0002"), "planned")

    def test_later_block_or_pause_wins_during_the_landing_check(self):
        self.land()
        original = lanes.landed

        def change(main, b):
            self.change("blocked: needs the user's permission")
            return original(main, b)

        with mock.patch.object(lanes, "landed", side_effect=change) as check:
            self.tick()
            check.assert_called_once()
        self.assertEqual(self.status("T-0002"), "blocked")
        self.change("blocked: waits for T-0001 to land")

        def pause(main, b):
            c.update_meta(self.p, paused=True)
            return original(main, b)

        with mock.patch.object(lanes, "landed", side_effect=pause) as check:
            self.tick()
            check.assert_called_once()
        self.assertEqual(self.status("T-0002"), "blocked")

    def test_no_tick_release_for_manual_scheduled_assigned_or_unresolved_blocks(self):
        self.land()
        for line in ("set status=blocked", "blocked: waits for T-0001 and user approval",
                     "blocked: waits for T-0001 and T-0099", "blocked: needs access"):
            self.change(line)
            self.tick()
            self.assertEqual(self.status("T-0002"), "blocked", line)
        self.change("blocked: waits for T-0001")
        for field in ("lane", "run_kept", "builder", "batched_in", "parked_tip", "revisit", "review_freed"):
            value = {"revisit": "2099-11-15", "review_freed": c.now()}.get(field, "held")
            self.change(**{field: value})
            self.tick()
            self.assertEqual(self.status("T-0002"), "blocked", field)
            self.change(**{field: None})
        self.tick()
        self.assertEqual(self.status("T-0002"), "planned")

    def test_landing_wake_does_not_release_an_unrelated_manual_condition(self):
        self.change("blocked: waits for T-0001 and user approval")
        self.review(REVIEW, Stub("real"))
        self.land()
        self.event("T-0001")
        self.assertTrue(self.due(SOON))
        self.assertFalse(self.review(SOON, Stub("real"))["freed"])

    def test_live_worker_and_hand_review_claims_are_kept(self):
        self.land()
        self.change(worker_proc="busy")
        self.tick()
        self.assertEqual(self.status("T-0002"), "blocked")
        self.change(worker_proc=None)
        with mock.patch("sampo.pilotsig.reviewing", return_value=True):
            self.tick()
        self.assertEqual(self.status("T-0002"), "blocked")

    def test_recent_landing_takes_the_probe_slot_ahead_of_an_unrelated_unmerged_lane(self):
        b = c.find_brief(self.p, "T-0001")
        b.meta["reviewed_tip"] = self.git("rev-parse", "HEAD")
        c.save_brief(self.p, b)
        other = c.find_brief(self.p, "T-0004")
        other.meta["status"] = "blocked"
        other.append_log("blocked: waits for T-0003")
        c.save_brief(self.p, other)
        self.land("T-0003")
        self.event("T-0003")
        with mock.patch.object(blocked, "_TICK_LIMIT", 1), mock.patch.object(lanes, "landed", wraps=lanes.landed) as probe:
            self.tick()
            probe.assert_called_once()
        self.assertEqual(self.status("T-0004"), "planned")
        self.assertEqual(self.status("T-0002"), "blocked")

    def test_an_already_running_real_sweep_owns_the_runner_pass(self):
        self.land()
        with c.lock(os.path.join(self.p.dir, lanepilot.SWEEP_DIR)), mock.patch.object(lanes, "landed") as probe:
            self.tick(runner=True)
            probe.assert_not_called()
        self.tick()
        self.assertEqual(self.status("T-0002"), "planned")

    def test_two_sibling_titles_cannot_hide_an_extra_condition(self):
        self.land()
        self.land("T-0003")
        self.change("blocked: waits for T-0001 and T-0003, the parser and the docs and user approval")
        self.tick()
        self.assertEqual(self.status("T-0002"), "blocked")
