"""T-3484: the exam loop. Each round runs the smith arm on unseen holdout scenarios per local profile, the failure taxonomy
over those answers, and appends one row per failure class to research/local-loop.jsonl. The arm is a stub that writes the
event logs a Smith run would leave; the answers, grade and taxonomy are the real ones."""
import argparse
import fcntl
import json
import os
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)

from sampo import core as c, louhi, models, moonscale

LOOP = [{"event": "action", "action": "edit", "target": "a", "result": "ok"},
        {"event": "error", "text": "fm code: stopped: the model used all 40 turns (--max-steps) before step:2 was done"}]
TIMEOUT = [{"event": "timeout", "text": "no end after 900 s"}]


def stub(events_by_id, calls):
    """Stands in for louhi._smith_arm: records the scenario, writes its event log, returns an answer with no findings."""
    def arm(base, key, work, model, request, events, planner=None, reason=None, small=False, search=None):
        calls.append(key["id"])
        with open(events, "w", encoding="utf-8") as f:
            f.write("".join(json.dumps(e) + "\n" for e in events_by_id.get(key["id"], [])))
        return {"findings": [], "notes": [], "done": False, "cost": 0, "tokens": 0, "error": None,
                "model": model, "planner": None, "reason": reason}
    return arm


class ExamLoop(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.run = self.fm_json("exam", "gen", "--seed", "3", "--per-kind", "6", "--lang", "python", "--kind", "bug")["run"]
        self.held = [s["id"] for s in louhi.load(self.p, self.run)["scenarios"] if s["split"] == "holdout"]
        self.assertEqual(len(self.held), 2, "per-kind 6 holds out two scenarios")

    def rows(self):
        with open(os.path.join(self.p.root, "research", "local-loop.jsonl"), encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]

    def test_what_a_failed_command_printed_is_no_malformed_call(self):
        said = {"event": "action", "result": "error", "detail": "exit 2: build.sh needs X as its first argument"}
        self.assertEqual(louhi.failure_classes([dict(said, action="run")]), {})
        self.assertEqual(louhi.failure_classes([dict(said, action="edit")]), {"malformed": 1})

    def test_two_rounds_append_rows_whose_counts_match_the_failure_classes(self):
        evs, calls = {self.held[0]: LOOP, self.held[1]: TIMEOUT}, []
        with mock.patch.object(models, "resolve", lambda m: {"name": m}), \
                mock.patch.object(louhi, "_smith_arm", stub(evs, calls)):
            louhi.exam_loop(self.p, profiles=["fake"], rounds=3, n=1, run=self.run)
        self.assertEqual(calls, self.held, "each round answers the next unseen holdout scenario")
        rows = self.rows()
        for rd, sid in ((1, self.held[0]), (2, self.held[1])):
            got = [r for r in rows if r.get("round") == rd]
            want = {k: louhi.failure_classes(evs[sid]).get(k, 0) for k in louhi.FAILURE_CLASSES}
            self.assertEqual({r["class"]: r["count"] for r in got}, want, f"round {rd}")
            self.assertEqual({r["class"]: r["rate"] for r in got}, {k: float(want[k]) for k in want}, f"round {rd} rates")
            self.assertTrue(all(r["model"] == "fake" and r["ids"] == [sid] and r["n"] == 1 for r in got))
        third = [r for r in rows if r.get("round") == 3]
        self.assertEqual(len(third), 1, "a round with no unseen holdout left is one skipped row")
        self.assertEqual((third[0]["model"], "unseen" in third[0]["skipped"]), ("fake", True))

    def test_an_uplift_benches_under_the_exam_lock_it_holds(self):  # T-8399: the round took the same lock again and was refused
        from sampo import moonscale, rune, smallcards
        rune.exam_line(self.p, {"agent": "foreman", "run": self.run, "gen": 1, "model": "sonnet",
                                "closed": {"train": [], "holdout": []}})
        calls, answer = [], stub({self.held[0]: LOOP}, [])

        def arm(base, key, *a, **kw):
            with self.assertRaises(louhi.ExamBusy), louhi._exam_lock(self.p):  # the bench is still alone on the project
                pass
            calls.append(key["id"])
            return answer(base, key, *a, **kw)
        with mock.patch.object(models, "resolve", lambda m: {"name": m}), mock.patch.object(louhi, "_smith_arm", arm), \
                mock.patch.object(moonscale, "_locals", return_value=[{"name": "fake"}]), \
                mock.patch.object(rune, "_measure_gap", return_value="no reference here"), \
                mock.patch.object(smallcards, "coverage", return_value={"total": 1, "filled": 1, "grid": 1}):
            row = rune.uplift(self.p, 1)
        self.assertNotIn("skipped", row)
        self.assertEqual((calls, row["profiles"]), (self.held, ["fake"]))
        self.assertTrue(all("skipped" not in r for r in self.rows()), self.rows())

    def test_a_held_exam_lock_skips_the_round_with_a_row_saying_why(self):  # T-3495: the exam lock, not the moons funnel lock
        calls = []
        fd = os.open(os.path.join(self.p.dir, louhi.EXAM_LOCK), os.O_CREAT | os.O_RDWR, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            with mock.patch.object(models, "resolve", lambda m: {"name": m}), \
                    mock.patch.object(louhi, "_smith_arm", stub({}, calls)):
                louhi.exam_loop(self.p, profiles=["fake"], rounds=1, n=1, run=self.run)
        finally:
            os.close(fd)  # the flock goes with the descriptor
        self.assertEqual(calls, [], "a skipped round answers nothing")
        rows = self.rows()
        self.assertEqual([(r["round"], r["model"]) for r in rows], [(1, "*")])
        self.assertIn("exam", rows[0]["skipped"])
        with mock.patch.object(models, "resolve", lambda m: {"name": m}), \
                mock.patch.object(louhi, "_smith_arm", stub({}, calls)):
            louhi.exam_loop(self.p, profiles=["fake"], rounds=1, n=1, run=self.run)
        self.assertEqual(calls, self.held[:1], "the next round runs once the store is free, under the next round number")
        self.assertEqual({r["round"] for r in self.rows() if "ids" in r}, {2})

    def test_a_profile_that_errors_leaves_its_scenarios_unseen(self):
        calls, down = [], {"bad": True}

        def resolve(m):
            if m == "bad" and down["bad"]:
                raise ValueError("no such profile")
            return {"name": m}
        with mock.patch.object(models, "resolve", resolve), mock.patch.object(louhi, "_smith_arm", stub({}, calls)):
            louhi.exam_loop(self.p, profiles=["bad"], rounds=1, n=1, run=self.run)
            down["bad"] = False
            louhi.exam_loop(self.p, profiles=["bad"], rounds=1, n=1, run=self.run)
        rows = self.rows()
        self.assertEqual(("skipped" in rows[0], rows[0]["model"]), (True, "bad"))
        self.assertEqual(calls, self.held[:1], "the failed round's scenario is answered again, not counted as seen")
        self.assertEqual({r["round"] for r in rows if "ids" in r}, {2})


class SmithFindingsThinkingBudget(ForemanTestCase):
    """T-6744 (T-4347): the findings call is one tool-less ask capped at 1024 tokens with its thinking off (T-4427), so a
    reasoning-default profile cannot spend the whole cap thinking. Pinned so neither the cap nor the off switch drifts."""

    def test_smith_findings_thinking_budget(self):
        work = os.path.join(self.tmp, "work")
        os.makedirs(work)
        with open(os.path.join(work, "a.py"), "w", encoding="utf-8") as f:
            f.write("x = 1\n")
        evs = [{"event": "action", "action": "edit", "target": "a.py", "result": "ok"},
               {"event": "closed", "text": "fixed a.py"}]
        reply = '{"findings": [], "done": true}'
        with mock.patch.object(models, "complete", return_value={"text": reply}) as complete:
            louhi._smith_findings({"name": "fake"}, work, evs, work)
        self.assertEqual(complete.call_count, 1, "one call")
        kw = complete.call_args.kwargs
        self.assertEqual((kw.get("max_tokens"), kw.get("think")), (1024, False))


class CompleteRetryingCost(ForemanTestCase):
    """T-6744 (T-4361): a retry re-bills the prompt, so no retry of a model call starts once the run has spent its
    --max-usd (the first try is _ask's check, as before)."""

    def test_complete_retrying_cost_stops_a_retry_past_the_cap(self):
        from sampo import smith
        run = smith.Run(argparse.Namespace(max_usd=1.0), self.tmp, self.tmp)
        run.usd = 1.0  # spent to the cap by earlier calls
        profile = {"name": "cloud", "kind": "openai", "model": "m", "base_url": "http://127.0.0.1:9"}
        calls = []

        def flaky(prof, messages, **kw):
            calls.append(kw)
            raise models.ModelError("timed out", transient=True)
        with mock.patch.object(models, "complete", side_effect=flaky), mock.patch.object(models, "profile_local",
                                                                                         return_value=False), \
                mock.patch.object(smith, "_wait"):
            with self.assertRaises(smith.CodeError) as cm:
                smith.complete_retrying(run, profile, [{"role": "user", "content": "findings?"}])
        self.assertEqual(len(calls), 1, "the first try runs; the retry does not start past the cap")
        self.assertIn("before a retry of the model call", str(cm.exception))

    def test_complete_retrying_retries_while_under_the_cap(self):
        from sampo import smith
        run = smith.Run(argparse.Namespace(max_usd=1.0), self.tmp, self.tmp)
        run.usd = 0.2
        profile = {"name": "cloud", "kind": "openai", "model": "m", "base_url": "http://127.0.0.1:9"}
        answers = [models.ModelError("timed out", transient=True), {"text": "ok", "usage": {"in": 1, "out": 1}}]

        def flaky(prof, messages, **kw):
            got = answers.pop(0)
            if isinstance(got, Exception):
                raise got
            return got
        with mock.patch.object(models, "complete", side_effect=flaky), mock.patch.object(models, "profile_local",
                                                                                         return_value=False), \
                mock.patch.object(smith, "_wait"):
            got = smith.complete_retrying(run, profile, [{"role": "user", "content": "findings?"}])
        self.assertEqual(got["text"], "ok", "a retry under the cap still happens")


if __name__ == "__main__":
    import unittest
    unittest.main()
