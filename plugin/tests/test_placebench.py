"""T-5247: the capture-place bench reads what happened to each capture (merge or duplicate under a host, child of a big
task, join with its step kept, new on its own), scores the rule and a model on the same rows, and adopt writes
model-live or model-shadow for the capture-place use. Planted ledger events and briefs; no model is asked."""
import json
import os
import re
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import models
from sampo import placebench as pb

RUN = "m20261125-171500123"  # an exam run id in the form adopt takes
CAPTURE_AT = "2026-06-01T00:00:00Z"  # when the planted captures land: after the 2020 closes, before the 2999 ones


def placed(new, text, rule, model=None, cleared=True):
    """A capture's placement record: place_capture's answer, the rule's own answer and a model's (or None)."""
    return {"new": new, "text": text,
            "place": {"where": rule, "target": None, "reason": "planted", "backend": "rule", "probability": 0.7,
                      "rule": {"where": rule, "target": None},
                      "model": None if model is None else {"choice": model, "probability": 0.9,
                                                           "backend": "local-a", "cleared": cleared}}}


def joined(text, step, target_rule="join"):
    """A join's record: no new brief; the step it added on the event's task (the target)."""
    return {"text": text, "step": step,
            "place": {"where": "join", "target": None, "backend": "rule", "rule": {"where": target_rule},
                      "model": None}}


def row(rule, model, truth):
    return pb.Row("planted", rule, model, truth, "2026-11-25T10:00:00Z")


class ChildRowsScoredApart(ForemanTestCase):  # T-6478: no placer outputs a child by the rule, so a child is never a miss
    def test_child_rows_are_not_misses_for_the_rule_or_the_model(self):
        rs = [row("merge", "merge", "merge")] * 6 + [row("new", "new", "child")] * 6
        s = pb.score(rs)
        self.assertEqual((s["n"], s["model_n"], s["model_hits"], s["rule_hits"]), (6, 6, 6, 6))  # the children stay out
        self.assertEqual((s["child_n"], s["child_model_hits"], s["child_rule_hits"]), (6, 0, 0))  # scored apart

    def test_child_rows_leave_the_rates_the_live_decision_reads_alone(self):
        base = [row("merge", "merge", "merge")] * 6 + [row("merge", "new", "merge")] * 6
        with_children = base + [row("new", "new", "child")] * 40
        self.assertEqual(pb.score(with_children)["lower"], pb.score(base)["lower"])
        self.assertEqual(pb.score(with_children)["model_n"], pb.score(base)["model_n"])
        self.assertEqual(pb.score(with_children)["rule_hits"], pb.score(base)["rule_hits"])


class Placebench(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.plant_run(RUN, backend="local-a")
        self.open_host = self.mk("Add the parser cache layer")
        self.done_host = self.mk("Render the settings dialog")
        self.big = self.mk("Refactor the importer")
        self.target = self.mk("Fix the importer retry loop", type_="FIX", step="joined: Rename the export headers")
        self.close(self.done_host, "2020-01-01T00:00:00Z")  # T-6477: a close is a done line, not the updated stamp
        self.edit(self.target, status="done", updated="2020-01-02T00:00:00Z")

    def mk(self, title, type_="FEATURE", step="do it"):
        out = self.fm("task", "new", title, "--type", type_, "--tier", "S", "--ac", "works :: true", "--step", step)
        return re.search(r"T-\d{4}", out.stdout).group(0)

    def edit(self, tid, **meta):
        b = c.find_brief(self.p, tid)
        b.meta.update(meta)
        c.save_brief(self.p, b, touch=False)

    def close(self, tid, ts):
        b = c.find_brief(self.p, tid)
        b.append_log("done", ts=ts, close=True)
        b.meta.update(status="done")
        c.save_brief(self.p, b, touch=False)
        self.stage(tid, "done", ts)  # what a close writes to the ledger (cli mutate: a stage event per status change)

    def stage(self, tid, to, ts):
        c.log_event(self.p, "stage", task=tid, data={"from": "executing", "to": to}, ts=ts)

    def plant_run(self, run, **row):
        """an exam run the bench saved: one row carrying its id (graded when a decision row answered n briefs)."""
        path = c.bench_path(self.p)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c.append_line(path, json.dumps({"run": run, "at": c.now(), "use": pb.USE, "arm": "decision", "n": 12,
                                        **row}) + "\n")

    def log(self, task, placed_rec, at=CAPTURE_AT):
        c.log_event(self.p, "capture", task=task, data={"source": "user", "type": "FEATURE", "placed": placed_rec}, ts=at)

    def test_truth_comes_from_what_happened_to_each_capture(self):
        merge = self.mk("Merge one")
        self.edit(merge, status="done", done_in=self.open_host)  # host open at the capture
        dup = self.mk("Dup one")
        self.edit(dup, status="done", done_in=self.done_host)  # host closed in 2020, before the capture
        late = self.mk("Late one")
        host_late = self.mk("Late host")
        self.close(host_late, "2999-01-01T00:00:00Z")  # host closed after the capture: open then
        self.edit(late, status="done", done_in=host_late)
        child = self.mk("Child one")
        self.edit(child, status="dropped", folded_into=self.big)
        new = self.mk("New one")
        self.edit(new, status="done")
        open_work = self.mk("Open one")  # open work: no row
        hostless = self.mk("Hostless drop")
        self.edit(hostless, status="dropped")  # a drop with no host: no row
        self.log(merge, placed(merge, "merge one", "merge"))
        self.log(dup, placed(dup, "dup one", "merge"))
        self.log(late, placed(late, "late one", "new"))
        self.log(child, placed(child, "child one", "new"))
        self.log(new, placed(new, "new one", "new"))
        self.log(open_work, placed(open_work, "open one", "new"))
        self.log(hostless, placed(hostless, "hostless", "new"))
        self.log(self.target, joined("join one", "joined: Rename the export headers"))
        self.log(self.target, joined("join gone", "joined: a step that was removed"))  # not on the target: no row
        got = {r.text: r for r in pb.rows(self.p)}
        self.assertEqual(set(got), {"merge one", "dup one", "late one", "child one", "new one", "join one"})
        self.assertEqual((got["merge one"].truth, got["merge one"].rule), ("merge", "merge"))
        self.assertEqual((got["dup one"].truth, got["dup one"].rule), ("duplicate", "merge"))
        self.assertEqual(got["late one"].truth, "merge")
        self.assertEqual((got["child one"].truth, got["child one"].rule), ("child", "new"))
        self.assertEqual(got["new one"].truth, "new")
        self.assertEqual((got["join one"].truth, got["join one"].rule), ("join", "join"))

    def test_a_child_verdict_can_hit_a_child_row(self):
        s = pb.score([row("new", "child", "child"), row("new", "new", "child")])
        self.assertEqual((s["child_n"], s["child_model_hits"], s["child_rule_hits"]), (2, 1, 0))  # the verb the rule never yields
        self.assertEqual((s["model_n"], s["model_hits"], s["rule_hits"]), (0, 0, 0))  # and not in the main score

    def test_an_event_without_a_placed_record_is_no_row(self):
        c.log_event(self.p, "capture", task=self.open_host, data={"source": "user", "type": "FEATURE"})
        self.assertEqual(pb.rows(self.p), [])

    def test_the_model_answer_is_read_from_the_record(self):
        new = self.mk("Model one")
        self.edit(new, status="done")
        self.log(new, placed(new, "model one", "merge", model="new"))
        (r,) = pb.rows(self.p)
        self.assertEqual((r.rule, r.model, r.truth), ("merge", "new", "new"))

    def test_score_counts_the_model_on_the_rows_it_answered(self):
        rs = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6 + [row("new", None, "new")] * 4
        s = pb.score(rs)
        self.assertEqual((s["n"], s["model_n"], s["model_hits"], s["rule_hits"]), (16, 12, 12, 6))  # rule on the same 12
        self.assertGreater(s["lower"], 0.5)  # 12 of 12, bound 0.82: the rule's 6 of 12 is below it

    def test_an_uncleared_model_answer_is_not_scored(self):
        new = self.mk("Uncleared one")
        self.edit(new, status="done")
        self.log(new, placed(new, "uncleared one", "merge", model="new", cleared=False))
        (r,) = pb.rows(self.p)
        self.assertEqual((r.rule, r.model, r.truth), ("merge", None, "new"))  # the rule still scores; the model does not

    def test_a_thin_live_use_stays_live(self):
        good = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        thin = [row("merge", "new", "merge")] * (models.LIVE_MIN - 1)  # the model looks bad, but too few rows to demote
        self.assertEqual(self.adopt(good, RUN)[0], "live")
        self.assertEqual(self.adopt(thin, RUN)[0], "live")
        self.assertTrue(models.live(self.p, pb.USE))

    def test_malformed_records_are_skipped_not_fatal(self):
        self.log(self.open_host, "not a record")  # placed is a string
        c.log_event(self.p, "capture", task=self.open_host, data="not a dict")
        new = self.mk("Odd shape")
        self.edit(new, status="done")
        odd = placed(new, "odd shape", "merge")
        odd["place"]["rule"] = "a string"  # the rule's answer is not a dict
        self.log(new, odd)
        (r,) = pb.rows(self.p)
        self.assertEqual((r.rule, r.truth), ("merge", "new"))  # the rule-backend fallback to the record's own where

    def test_a_capture_whose_brief_is_not_done_is_no_row(self):
        late = self.mk("Not done yet")
        self.edit(late, done_in=self.done_host)  # done_in without status done: no truth
        self.log(late, placed(late, "not done yet", "merge"))
        self.assertEqual(pb.rows(self.p), [])

    def test_a_host_closed_again_after_the_capture_was_done_at_the_capture(self):
        host = self.mk("Reclosed host")
        self.close(host, "2020-01-03T00:00:00Z")  # closed before the capture
        self.close(host, "2999-01-01T00:00:00Z")  # closed again after it: the first close was in force then
        new = self.mk("Reclosed dup")
        self.edit(new, status="done", done_in=host)
        self.log(new, placed(new, "reclosed dup", "merge"))
        (r,) = pb.rows(self.p)
        self.assertEqual(r.truth, "duplicate")  # the last done line is 2999; the close in force at the capture is 2020

    def test_rows_compares_times_numerically(self):
        host = self.mk("Offset host")
        self.close(host, "2026-11-28T11:30:00+02:00")  # 09:30Z: before the capture, though its text sorts after it
        new = self.mk("Offset dup")
        self.edit(new, status="done", done_in=host)
        fake = [{"ts": "2026-11-28T10:00:00Z", "task": self.open_host,
                 "data": {"placed": placed(new, "offset dup", "merge")}}]
        real = c.ledger_events  # the captures are planted; the host's stage events are the real ones the close wrote

        def events(p, kinds=None, since=""):
            return fake if kinds == ("capture",) else real(p, kinds=kinds, since=since)
        with mock.patch.object(c, "ledger_events", side_effect=events):
            (r,) = pb.rows(self.p)
        self.assertEqual(r.truth, "duplicate")

    def test_done_at_no_log_line_not_meta_updated(self):
        host = self.mk("Updated only host")
        self.edit(host, status="done", updated="2020-01-01T00:00:00Z")  # no done line: no close to compare
        new = self.mk("Updated only dup")
        self.edit(new, status="done", done_in=host)
        self.log(new, placed(new, "updated only dup", "merge"))
        self.assertEqual(pb.rows(self.p), [])

    def test_an_event_with_no_timestamp_is_no_row(self):
        fake = [{"ts": "", "task": self.open_host, "data": {"placed": placed(self.open_host, "no ts", "merge")}}]
        with mock.patch.object(c, "ledger_events", return_value=fake):
            self.assertEqual(pb.rows(self.p), [])

    def test_adopt_writes_live_when_the_model_beats_the_rule(self):
        rs = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        state, why = self.adopt(rs, RUN)
        self.assertEqual(state, "live")
        self.assertIn(RUN, why)
        self.assertTrue(models.live(self.p, pb.USE))

    def test_adopt_keeps_shadow_when_the_model_does_not_beat_the_rule(self):
        rs = [row("merge", "merge", "merge")] * 6 + [row("merge", "new", "merge")] * 6  # 6 of 12, the rule's 12 of 12
        state, _ = self.adopt(rs, RUN)
        self.assertEqual(state, "shadow")
        self.assertFalse(models.live(self.p, pb.USE))

    def test_too_few_rows_never_go_live(self):
        rs = [row("new", "merge", "merge")] * (models.LIVE_MIN - 1)  # a perfect model, but under LIVE_MIN rows
        state, _ = self.adopt(rs, RUN)
        self.assertEqual(state, "shadow")
        self.assertFalse(models.live(self.p, pb.USE))

    def test_a_live_use_that_stops_beating_the_rule_is_demoted(self):
        good = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        bad = [row("merge", "new", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        self.assertEqual(self.adopt(good, RUN)[0], "live")
        self.assertEqual(self.adopt(bad, RUN)[0], "shadow")
        self.assertFalse(models.live(self.p, pb.USE))

    def test_adopt_a_second_time_writes_nothing(self):
        good = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        self.adopt(good, RUN)
        before = self.decision_rows()
        self.adopt(good, RUN)
        self.assertEqual(self.decision_rows(), before)

    def test_adopt_needs_an_exam_run_id(self):
        for run in ("", None, "s21-013", "m2026-1125"):
            with self.assertRaises(ValueError):
                self.adopt([], run)

    def test_adopt_reads_its_rows_from_the_ledger_not_a_caller(self):
        # adopt has no rows parameter: it scores what rows(p) reads, so the only way in is the ledger
        with mock.patch.object(pb, "rows", return_value=[]) as rows_mock:
            pb.adopt(self.p, RUN)
        rows_mock.assert_called_once_with(self.p)

    def test_a_backdated_log_line_cannot_flip_a_capture(self):
        # T-7021: the host really closed after the capture (its stage event); a hand-written Log line dates a close before it
        host = self.mk("Backdated host")
        self.close(host, "2999-01-01T00:00:00Z")
        b = c.find_brief(self.p, host)
        b.append_log("done", ts="2020-01-01T00:00:00Z", close=True)
        c.save_brief(self.p, b, touch=False)
        cap = self.mk("Backdated one")
        self.edit(cap, status="done", done_in=host)
        self.log(cap, placed(cap, "backdated one", "merge"))
        (r,) = pb.rows(self.p)
        self.assertEqual(r.truth, "merge")  # open at the capture: not a duplicate

    def test_a_host_reopened_before_the_capture_is_open_at_it(self):
        # T-7021 edge: closed in 2020, reopened before the capture (no Log line), closed again after it
        host = self.mk("Reopened host")
        self.close(host, "2020-01-01T00:00:00Z")
        self.edit(host, status="planned")
        self.stage(host, "ready", "2020-06-01T00:00:00Z")
        self.close(host, "2999-01-01T00:00:00Z")
        cap = self.mk("Reopened one")
        self.edit(cap, status="done", done_in=host)
        self.log(cap, placed(cap, "reopened one", "merge"))
        (r,) = pb.rows(self.p)
        self.assertEqual(r.truth, "merge")

    def adopt(self, rs, run):
        """adopt over planted rows: rows(p) is patched to return rs, the path a real ledger read takes."""
        with mock.patch.object(pb, "rows", return_value=list(rs)):
            return pb.adopt(self.p, run)

    def decision_rows(self):
        return [r for r in c._decision_rows(self.p) if "capture-place" in r[2]]


class AdoptRefusesUnknownRun(ForemanTestCase):  # T-7021: adopt cites only an exam run the bench saved and graded
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_adopt_refuses_a_run_that_does_not_exist(self):
        rows_that_win = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        self.plant_run(RUN)  # another run is saved; the one adopt is given is not
        with mock.patch.object(pb, "rows", return_value=rows_that_win), self.assertRaises(ValueError):
            pb.adopt(self.p, "m20991231-235959999")
        self.assertFalse(models.live(self.p, pb.USE))

    def test_adopt_refuses_a_run_that_was_not_graded(self):
        rows_that_win = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        self.plant_run(RUN, arm="skipped", n=0)  # a busy or cut row: the run exists but answered nothing
        with mock.patch.object(pb, "rows", return_value=rows_that_win), self.assertRaises(ValueError):
            pb.adopt(self.p, RUN)
        self.assertFalse(models.live(self.p, pb.USE))

    def test_adopt_refuses_a_run_whose_only_rows_are_the_no_model_baselines(self):
        rows_that_win = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        self.plant_run(RUN, backend="majority")  # written before any model was asked: a skipped model leaves only these
        self.plant_run(RUN, backend="orchestrator")
        with mock.patch.object(pb, "rows", return_value=rows_that_win), self.assertRaises(ValueError):
            pb.adopt(self.p, RUN)
        self.assertFalse(models.live(self.p, pb.USE))

    def test_adopt_refuses_a_graded_run_saved_for_another_use(self):  # T-7021 review: an intake-type exam is no capture-place evidence
        rows_that_win = [row("new", "merge", "merge")] * 6 + [row("merge", "merge", "merge")] * 6
        self.plant_run(RUN, use="intake-type")  # graded, a model answered, but for another decision
        with mock.patch.object(pb, "rows", return_value=rows_that_win), self.assertRaises(ValueError):
            pb.adopt(self.p, RUN)
        self.assertFalse(models.live(self.p, pb.USE))

    def plant_run(self, run, **row_):
        path = c.bench_path(self.p)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c.append_line(path, json.dumps({"run": run, "at": c.now(), "use": pb.USE, "arm": "decision", "n": 12,
                                        **row_}) + "\n")
