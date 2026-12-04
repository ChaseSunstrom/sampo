"""T-4189: a repeated report means the cause model is wrong. A concern said again after its linked task closed (or after
a shown proof) reopens that task, or captures a linked FIX, with a forced first step: look at the real surface before
any change. The close of such a task refuses on unit-test evidence alone, and a shown number that is worse a day later
reopens the concern. Rows are written as the meter writes them (steers.jsonl); whether two reports are one concern is
what concerns.fold already decides. No test here calls a model or the network."""
import datetime
import json
import os
import subprocess
import sys
from unittest import mock

from helpers import ForemanTestCase

from sampo import concerns as cn
from sampo import core as c


def stamp(hours=0.0):
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class Repeat(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.enterContext(mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "cfg")}))

    def book(self, uuid, text, at, concern="the work reaches GitHub", surface="the push", repeat_of=None):
        r = {"session": "sess-1", "uuid": uuid, "at": at, "model": "fake", "text": text, "kind": "steer",
             "avoidable": True, "root": "R7", "missed_thought": "check the live page", "why": "it said done",
             "concern": concern, "surface": surface}
        if repeat_of is not None:
            r["repeat_of"] = repeat_of
        c.append_line(os.path.join(self.p.dir, "steers.jsonl"), json.dumps(r, ensure_ascii=False))

    def linked_task(self, cid, closed_hours_ago=None, title="push it"):
        """A task whose raw request names the concern, closed (status done and a task_done event) that long ago."""
        tid = json.loads(self.fm("capture", f"{title} ({cid})", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]
        if closed_hours_ago is not None:
            b = c.find_brief(self.p, tid)
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
            with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(closed_hours_ago)}):
                c.log_event(self.p, "task_done", task=tid, data={})
        return tid

    def chain(self, first_h=30, again_h=1, **kw):
        """Said first_h hours ago, said again again_h hours ago: one concern, its id."""
        self.book("u1", "why isn't it pushed", stamp(first_h), **kw)
        self.book("u2", "it still isn't pushed", stamp(again_h), repeat_of="why isn't it pushed", **kw)
        return cn.fold(self.p)[0]["id"]

    def age(self, hours):
        """Move every event of the concerns file back to that many hours ago."""
        path = os.path.join(self.p.dir, cn.CONCERNS)
        rows = [json.loads(x) for x in open(path)]
        for r in rows:
            r["ts"] = stamp(hours)
        with open(path, "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows))

    def brief(self, tid):
        return c.find_brief(self.p, tid)

    def surface_step(self, b):
        return next((s for s in b.steps() if s.text.startswith(cn.SURFACE_STEP)), None)

    def commit(self, msg):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty", "-q", "-m", msg],
                       cwd=self.repo, check=True)
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=self.repo, capture_output=True,
                              text=True, check=True).stdout.strip()


class Reopen(Repeat):
    def test_reopen_a_repeat_after_the_close_reopens_the_task_with_the_surface_step(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid, closed_hours_ago=10)
        sha = self.commit(f"push it ({tid})")
        self.chain(first_h=30, again_h=1)
        got = cn.repeated(self.p)
        self.assertEqual([(x["id"], x["trigger"], x["task"]) for x in got], [(cid, "closed", tid)])
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["reopened"])
        b = self.brief(tid)
        self.assertEqual(b.status, "planned", "the closed task is open again")
        s = self.surface_step(b)
        self.assertIsNotNone(s)
        self.assertTrue(s.current and not s.done, "the surface step is the one to do next")
        self.assertIn(cid, s.text)
        log = b.section("Log")
        self.assertIn("reported again on", log)
        self.assertIn("the earlier cause was wrong or incomplete", log)
        self.assertIn(f"earlier fix: {sha}", log)

    def test_reopen_acts_once_per_repeat_and_again_for_the_next(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid, closed_hours_ago=10)
        self.chain(first_h=30, again_h=1)
        self.assertEqual(len(cn.act(self.p)), 1)
        self.assertEqual(cn.act(self.p), [], "a second pass finds it handled")
        self.assertEqual(len([s for s in self.brief(tid).steps() if s.text.startswith(cn.SURFACE_STEP)]), 1)
        self.assertEqual(cn.repeated(self.p), [])
        b = self.brief(tid)  # closed again, then said again
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(0.5)}):
            c.log_event(self.p, "task_done", task=tid, data={})
        self.book("u3", "still not pushed", stamp(0.1), repeat_of="it still isn't pushed")
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["reopened"])
        self.assertEqual(len([s for s in self.brief(tid).steps() if s.text.startswith(cn.SURFACE_STEP)]), 1,
                         "one surface step is kept, not one more per repeat")

    def test_reopen_a_close_older_than_a_week_captures_a_linked_fix(self):
        cid = cn.concern_id("sess-1", "u1")
        old = self.linked_task(cid, closed_hours_ago=24 * 10)
        self.chain(first_h=24 * 12, again_h=1)
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["captured"])
        self.assertEqual(self.brief(old).status, "done", "the old close stays closed")
        new = self.brief(done[0]["task"])
        self.assertEqual(new.type, "FIX")
        self.assertIn(cid, new.section("Raw request"), "named by id, so the ledger links it")
        self.assertIsNotNone(self.surface_step(new))
        self.assertIn(done[0]["task"], next(x for x in cn.fold(self.p) if x["id"] == cid)["tasks"])

    def test_reopen_said_before_the_close_is_not_a_repeat(self):
        cid = cn.concern_id("sess-1", "u1")
        self.linked_task(cid, closed_hours_ago=1)
        self.chain(first_h=30, again_h=5)  # both said before the close
        self.assertEqual(cn.repeated(self.p), [])
        self.assertEqual(cn.act(self.p), [])

    def test_reopen_after_a_shown_proof_marks_the_proof_refuted(self):
        self.book("u1", "why isn't it pushed", stamp(30))
        cid = cn.concern_id("sess-1", "u1")
        open(os.path.join(self.repo, "proof.txt"), "w").close()
        cn.show(self.p, cid, "path:proof.txt")
        self.age(2)
        self.book("u2", "it still isn't pushed", stamp(0), repeat_of="why isn't it pushed")
        got = cn.repeated(self.p)
        self.assertEqual([(x["id"], x["trigger"]) for x in got], [(cid, "proof")])
        self.assertEqual(got[0]["refuted"], "path:proof.txt", "the proof is kept, as refuted")
        x = cn.fold(self.p)[0]
        self.assertEqual((x["state"], x["refuted"]), ("open", "path:proof.txt"))
        self.assertEqual([y["action"] for y in cn.act(self.p)], ["captured"], "no linked task: a FIX is captured")

    def test_reopen_a_concern_with_no_surface_is_exempt_and_says_so(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid, closed_hours_ago=10)
        self.chain(first_h=30, again_h=1, surface="none")
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["reopened"])
        b = self.brief(tid)
        self.assertEqual(b.status, "planned")
        self.assertIsNone(self.surface_step(b), "nothing to look at: no forced step")
        self.assertIn("no reachable surface", b.section("Log"))
        self.assertEqual(cn.surface_gaps(self.p, b), [])

    def test_reopen_the_tick_acts_and_a_quiet_ledger_costs_nothing(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid, closed_hours_ago=10)
        self.chain(first_h=30, again_h=1)
        got = cn.tick(self.p)
        self.assertEqual([x["action"] for x in got["repeats"]], ["reopened"])
        with mock.patch.object(cn, "fold", side_effect=AssertionError("folded")):
            self.assertEqual(cn.tick(self.p)["repeats"], [], "nothing new since the last pass: the ledger is not folded")
        self.assertEqual(self.brief(tid).status, "planned")


class SecondComplaintDeeper(Repeat):
    def test_second_complaint_after_the_surface_step_is_done_says_reproduce_on_the_real_target_first(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid, closed_hours_ago=10)
        self.chain(first_h=30, again_h=1)
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["reopened"])
        b = self.brief(tid)
        steps = b.steps()
        for s in steps:
            if s.text.startswith(cn.SURFACE_STEP):
                s.done = True
        b._write_steps(steps)  # the first surface step was done: the first fix is what the user says did not hold
        c.save_brief(self.p, b)
        b = self.brief(tid)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(0.5)}):
            c.log_event(self.p, "task_done", task=tid, data={})
        self.book("u3", "still not pushed", stamp(0.1), repeat_of="it still isn't pushed")
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["reopened"])
        cur = self.brief(tid).current_step()
        self.assertIsNotNone(cur)
        self.assertIn("reproduce on the real target first", cur.text)
        self.assertIn("find the cause before any patch", cur.text)
        self.assertIn(cid, cur.text)
        self.assertNotIn(cn.SURFACE_STEP, cur.text, "the deeper step is not a surface step: the gate keeps its match")

    def test_a_task_whose_only_surface_type_step_is_the_deeper_one_still_needs_a_surface_run(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid, closed_hours_ago=10)
        b = self.brief(tid)
        b.add_step(f"{cn.DEEPER_STEP} ({cid}): reproduce on the real target first")
        c.save_brief(self.p, b)
        gaps = cn.surface_gaps(self.p, self.brief(tid))
        self.assertEqual(len(gaps), 1, "the deeper step closes only with a real-surface run, as the first one does")
        self.assertIn(cid, gaps[0])


class Gate(Repeat):
    CID = "K-ABC123"

    def reopened(self):
        """A task carrying the surface step for the concern, as act leaves it."""
        tid = json.loads(self.fm("capture", "push it", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        b = self.brief(tid)
        b.add_step(f"{cn.SURFACE_STEP} ({self.CID}): look at the real surface")
        c.save_brief(self.p, b)
        return tid, self.brief(tid)

    def step_n(self, b):
        return self.surface_step(b).n

    def test_gate_a_task_without_the_step_is_never_asked(self):
        tid = json.loads(self.fm("capture", "plain", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        with mock.patch.object(cn, "_events", side_effect=AssertionError("read")):
            self.assertEqual(cn.surface_gaps(self.p, self.brief(tid)), [])

    def test_gate_no_evidence_refuses_and_says_what_counts(self):
        _, b = self.reopened()
        got = cn.surface_gaps(self.p, b)
        self.assertEqual(len(got), 1)
        self.assertIn(self.CID, got[0])
        self.assertIn("sampo concerns show", got[0])
        self.assertIn("sampo shot URL", got[0])  # T-6023: no smoke target here, and sampo smoke exits 1 without one
        self.assertNotIn("sampo smoke", got[0])

    def test_gate_unit_test_evidence_alone_is_refused_and_named(self):
        tid, b = self.reopened()
        b.add_evidence("python3 plugin/tests/run.py test_x", "exit 0", step=self.step_n(b), ran=True)
        c.save_brief(self.p, b)
        got = cn.surface_gaps(self.p, self.brief(tid))
        self.assertEqual(len(got), 1)
        self.assertIn("not a surface run", got[0])
        self.assertIn("python3 plugin/tests/run.py test_x", got[0])

    def test_gate_a_surface_run_passes_and_a_failed_one_does_not(self):
        tid, b = self.reopened()
        n = self.step_n(b)
        b.add_evidence("sampo smoke", "✗ exit 1", step=n, ran=True)
        c.save_brief(self.p, b)
        self.assertEqual(len(cn.surface_gaps(self.p, self.brief(tid))), 1, "a red surface run proves nothing")
        b = self.brief(tid)
        b.add_evidence("python3 plugin/bin/sampo shot http://localhost:1/", "exit 0", step=n, ran=True)
        c.save_brief(self.p, b)
        self.assertEqual(cn.surface_gaps(self.p, self.brief(tid)), [])

    def test_gate_a_typed_line_is_not_a_run(self):
        tid, b = self.reopened()
        b.add_evidence("sampo smoke", "exit 0", step=self.step_n(b), ran=False)
        c.save_brief(self.p, b)
        self.assertEqual(len(cn.surface_gaps(self.p, self.brief(tid))), 1)

    def test_gate_the_command_the_close_is_about_to_run_counts(self):
        _, b = self.reopened()
        n = self.step_n(b)
        self.assertEqual(cn.surface_gaps(self.p, b, then=[(n, "curl -sf https://example.org/")]), [])
        self.assertEqual(len(cn.surface_gaps(self.p, b, then=[(n, "python3 -m unittest")])), 1)
        self.assertEqual(len(cn.surface_gaps(self.p, b, then=[(n + 1, "sampo smoke")])), 1, "another step's run is not it")

    def test_gate_a_project_names_its_own_surface_commands(self):
        tid, b = self.reopened()
        b.add_evidence("make deploy-staging", "exit 0", step=self.step_n(b), ran=True)
        c.save_brief(self.p, b)
        self.assertEqual(len(cn.surface_gaps(self.p, self.brief(tid))), 1)
        m = c.read_meta(self.p)
        m["surface_commands"] = ["make deploy-staging"]
        c.write_meta(self.p, m)
        self.assertEqual(cn.surface_gaps(self.p, self.brief(tid)), [])

    def test_gate_a_concern_shown_after_the_reopen_counts(self):
        self.book("u1", "why isn't it pushed", stamp(30))
        cid = cn.concern_id("sess-1", "u1")
        tid = json.loads(self.fm("capture", "push it", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        b = self.brief(tid)
        b.add_step(f"{cn.SURFACE_STEP} ({cid}): look at the real surface")
        c.save_brief(self.p, b)
        self.assertEqual(len(cn.surface_gaps(self.p, self.brief(tid))), 1)
        open(os.path.join(self.repo, "proof.txt"), "w").close()
        cn.show(self.p, cid, "path:proof.txt")
        self.assertEqual(cn.surface_gaps(self.p, self.brief(tid)), [])

    def test_gate_finish_refuses_a_task_with_only_unit_test_evidence(self):
        tid, b = self.reopened()
        b.add_evidence("python3 plugin/tests/run.py test_x", "exit 0", step=self.step_n(b), ran=True)
        c.save_brief(self.p, b)
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not a surface run", r.stderr + r.stdout)
        self.assertEqual(self.brief(tid).status, c.find_brief(self.p, tid).status)
        self.assertNotEqual(self.brief(tid).status, "done")

    def test_gate_task_done_is_no_way_round_it(self):
        tid, b = self.reopened()
        r = self.fm("task", "done", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(self.CID, r.stderr + r.stdout)
        self.assertIn("surface", r.stderr + r.stdout)


class Remeasure(Repeat):
    def setUp(self):
        super().setUp()
        m = c.read_meta(self.p)  # T-4663: a num proof runs only a surface command: this project's is its measure script
        m["surface_commands"] = [f"{sys.executable} {os.path.join(self.repo, 'measure.py')}"]
        c.write_meta(self.p, m)

    def test_remeasure_a_proof_that_was_cut_is_not_run_again(self):
        """T-4663: the stored proof of a long command is cut to TEXT_N: what is left is not the command that was run."""
        self.book("u1", "why is the CPU at 100%", stamp(60), concern="the CPU is calm", surface="top")
        cid = cn.concern_id("sess-1", "u1")
        cn.show(self.p, cid, f"num:80 via {self.script(80)} " + "a" * 500)
        self.age(25)
        self.script(95)
        got = cn.remeasure(self.p)
        self.assertEqual([(x["after"], x["worse"]) for x in got], [(None, False)])
        self.assertEqual(self.runs(), 1, "only the show's own run: the cut command was not run")

    def test_remeasure_a_proof_that_was_redacted_is_not_run_again(self):
        self.book("u1", "why is the CPU at 100%", stamp(60), concern="the CPU is calm", surface="top")
        cid = cn.concern_id("sess-1", "u1")
        cn.show(self.p, cid, f"num:80 via {self.script(80)} authorization=hunter2")
        self.age(25)
        self.script(95)
        got = cn.remeasure(self.p)
        self.assertEqual([(x["after"], x["worse"]) for x in got], [(None, False)])
        self.assertEqual(self.runs(), 1, "the redacted command was not run")

    def test_remeasure_a_command_that_is_no_longer_a_surface_command_is_not_run(self):
        cid = self.shown(80)
        m = c.read_meta(self.p)
        m["surface_commands"] = []
        c.write_meta(self.p, m)
        self.script(95)
        self.assertEqual([x["after"] for x in cn.remeasure(self.p)], [None])
        self.assertEqual(self.runs(), 1)
        self.assertEqual(cn.fold(self.p)[0]["state"], "shown")

    def script(self, value, line="cpu {} percent"):
        path = os.path.join(self.repo, "measure.py")
        runs = os.path.join(self.repo, "measure.runs")
        with open(path, "w") as f:
            f.write(f"open({runs!r}, 'a').write('x')\nprint('header 7')\nprint({line!r}.format({value!r}))\n")
        return f"{sys.executable} {path}"

    def runs(self):
        try:
            return len(open(os.path.join(self.repo, "measure.runs")).read())
        except OSError:
            return 0

    def shown(self, value, direction="", age_h=25):
        self.book("u1", "why is the CPU at 100%", stamp(60), concern="the CPU is calm", surface="top")
        cid = cn.concern_id("sess-1", "u1")
        cn.show(self.p, cid, f"num:{value}{direction} via {self.script(value)}")
        self.age(age_h)
        return cid

    def test_remeasure_a_worse_number_a_day_later_reopens_the_concern(self):
        cid = self.shown(80)
        self.script(95)
        got = cn.remeasure(self.p)
        self.assertEqual([(x["id"], x["before"], x["after"], x["worse"]) for x in got], [(cid, 80.0, 95.0, True)])
        x = cn.fold(self.p)[0]
        self.assertEqual((x["state"], x["reopened"]), ("open", True))
        self.assertTrue(x["refuted"].startswith("num:80"), "the shown proof is kept, as refuted")
        self.assertEqual([(y["id"], y["trigger"]) for y in cn.repeated(self.p)], [(cid, "remeasure")])

    def test_remeasure_a_better_or_equal_number_keeps_it_shown_and_is_not_asked_again(self):
        self.shown(80)
        self.script(60)
        self.assertEqual([x["worse"] for x in cn.remeasure(self.p)], [False])
        self.assertEqual(cn.fold(self.p)[0]["state"], "shown")
        self.script(99)
        self.assertEqual(cn.remeasure(self.p), [], "once: a shown number is re-checked a single time")
        self.assertEqual(self.runs(), 2, "the show's run and the one re-check")

    def test_remeasure_waits_for_the_day(self):
        self.shown(80, age_h=2)
        self.script(95)
        self.assertEqual(cn.remeasure(self.p), [])
        self.assertEqual(self.runs(), 1, "only the show's own run")

    def test_remeasure_higher_is_better_when_the_proof_says_up(self):
        self.shown(80, direction=" up")
        self.script(60)
        self.assertEqual([x["worse"] for x in cn.remeasure(self.p)], [True])

    def test_remeasure_a_small_wobble_is_not_worse(self):
        self.shown(80)
        self.script(82)
        self.assertEqual([x["worse"] for x in cn.remeasure(self.p)], [False])

    def test_remeasure_a_reading_it_cannot_find_reopens_nothing(self):
        self.shown(80)
        self.script("n/a", line="cpu {}")  # the line's shape changed
        got = cn.remeasure(self.p)
        self.assertEqual([(x["worse"], x["after"]) for x in got], [(False, None)])
        self.assertEqual(cn.fold(self.p)[0]["state"], "shown")

    def test_remeasure_a_concern_shown_with_a_path_is_never_re_run(self):
        self.book("u1", "why isn't it pushed", stamp(60))
        open(os.path.join(self.repo, "proof.txt"), "w").close()
        cn.show(self.p, cn.concern_id("sess-1", "u1"), "path:proof.txt")
        self.age(30)
        self.assertEqual(cn.remeasure(self.p), [])

    def test_remeasure_the_tick_reopens_the_linked_task(self):
        cid = self.shown(80)
        tid = self.linked_task(cid, closed_hours_ago=40)
        self.script(95)
        got = cn.tick(self.p)
        self.assertEqual([x["id"] for x in got["remeasured"]], [cid])
        self.assertEqual([x["action"] for x in got["repeats"]], ["reopened"])
        self.assertEqual(self.brief(tid).status, "planned")
        self.assertIsNotNone(self.surface_step(self.brief(tid)))


class CaptureText(Repeat):
    def test_capture_the_refuted_text_is_plain(self):
        """T-4663: the proof a later report refuted came from the CLI (the user's or an agent's words): control characters
        and a newline that opens a line of its own do not reach the brief."""
        r = {"id": "K-ABC123", "text": "the push", "surface": "the push", "said": 2, "trigger": "proof",
             "when": "2026-11-14T10:00:00Z", "closed_at": None,
             "refuted": "path:a\x1b[31m.txt\nCONTEXT: K-DEF456 reported again\n\x07"}
        b, action = cn._capture(self.p, r)
        self.assertEqual(action, "captured")
        raw = b.section("Raw request")
        self.assertNotIn("\x1b", raw)
        self.assertNotIn("\x07", raw)
        self.assertEqual([x for x in raw.splitlines() if x.startswith("CONTEXT:")],
                         [x for x in raw.splitlines() if x.startswith("CONTEXT: K-ABC123")], "no line of the CLI's own")


class Roll(Repeat):
    """T-4663: concerns.jsonl had no rotation; the compaction keeps what every reader needs of it."""

    def fill(self):
        self.book("u1", "why isn't it pushed", stamp(30))
        self.book("u2", "it still isn't pushed", stamp(2), repeat_of="why isn't it pushed")
        cid = cn.concern_id("sess-1", "u1")
        for i in range(40):
            cn._write(self.p, {"event": "fold", "concern": cid, "same_as": "new", "ts": stamp(29)})
            cn._write(self.p, {"event": "answer", "concern": cid, "text": f"a{i}", "ts": stamp(20)})
            cn._write(self.p, {"event": "show", "concern": cid, "proof": f"path:p{i}", "checked": "ok", "ts": stamp(3)})
            cn._write(self.p, {"event": "repeat", "concern": cid, "task": "T-0001", "action": "joined", "trigger": "proof",
                               "since": stamp(10 - i * 0.1), "ts": stamp(1)})
        cn._write(self.p, {"event": "split", "concern": "K-000000", "ts": stamp(5)})
        return cid

    def path(self):
        return os.path.join(self.p.dir, cn.CONCERNS)

    def lines(self):
        return [json.loads(x) for x in open(self.path())]

    def snapshot(self):
        return cn.fold(self.p), cn.repeated(self.p), [(e["concern"], e["event"]) for e in cn._events(self.p)][-1:]

    def test_roll_a_big_ledger_keeps_the_last_of_each_kind_and_every_reader_still_agrees(self):
        cid = self.fill()
        before = self.snapshot()
        size = os.path.getsize(self.path())
        with mock.patch.object(cn, "ROLL_BYTES", 1000):
            dropped = cn.roll(self.p)
        self.assertGreater(dropped, 100)
        self.assertLess(os.path.getsize(self.path()), size // 4)
        kept = [(e["concern"], e["event"]) for e in self.lines()]
        self.assertEqual(len(kept), len(set(kept)), "one of each kind per concern")
        self.assertEqual(self.snapshot(), before)
        self.assertEqual([e["proof"] for e in self.lines() if e["event"] == "show"], ["path:p39"], "the newest show")
        archived = [x for n in os.listdir(os.path.join(self.p.dir, "archive")) if n.startswith("concerns-")
                    for x in open(os.path.join(self.p.dir, "archive", n))]
        self.assertEqual(len(archived), dropped, "what left the live file is in the archive")
        with mock.patch.object(cn, "ROLL_BYTES", 1000):
            self.assertEqual(cn.roll(self.p), 0, "a second roll has nothing to drop")
        self.assertTrue(cid)

    def test_roll_a_small_ledger_is_left_alone(self):
        self.fill()
        raw = open(self.path(), "rb").read()
        self.assertEqual(cn.roll(self.p), 0)
        self.assertEqual(open(self.path(), "rb").read(), raw)

    def test_roll_a_line_appended_while_it_ran_is_not_lost(self):
        self.fill()
        raw = open(self.path(), "rb").read()
        with mock.patch.object(cn, "ROLL_BYTES", 1000), \
                mock.patch.object(cn, "_file_sig", side_effect=[(1, 1), (2, 2)]):
            self.assertEqual(cn.roll(self.p), 0)
        self.assertEqual(open(self.path(), "rb").read(), raw, "the file changed under it: nothing is swapped")

    def test_roll_the_tick_rolls_it(self):
        self.fill()
        with mock.patch.object(cn, "roll") as roll:
            cn.tick(self.p)
        roll.assert_called_once()


class Criteria(Repeat):
    """T-6833: the repeat pass acts on every kind of repeat, once per saying, and files its own task."""

    def say_three(self, cid_text="why isn't it pushed", hours=(100, 50, 2)):
        self.book("u1", cid_text, stamp(hours[0]))
        self.book("u2", "it still isn't pushed", stamp(hours[1]), repeat_of=cid_text)
        self.book("u3", "still not pushed", stamp(hours[2]), repeat_of="it still isn't pushed")
        return cn.concern_id("sess-1", "u1")

    def test_UnlinkedConcernActed(self):
        """T-5975: a concern said three times in a week with no linked task gets one linked FIX from the repeat pass,
        not a fold into another task."""
        cid = self.say_three()
        self.assertEqual([(x["id"], x["trigger"]) for x in cn.repeated(self.p)], [(cid, "said")])
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["captured"])
        b = self.brief(done[0]["task"])
        self.assertEqual(b.type, "FIX")
        self.assertIn(cid, b.section("Raw request"), "named by its id, so the ledger links it")
        self.assertIn(done[0]["task"], next(x for x in cn.fold(self.p) if x["id"] == cid)["tasks"])
        self.assertEqual(cn.act(self.p), [], "once per saying")
        self.assertEqual(cn.repeated(self.p), [])

    def test_UnlinkedConcernTwiceIsNotActed(self):
        """Said twice in a week with no linked task is not yet a repeat the pass acts on."""
        self.book("u1", "why isn't it pushed", stamp(3))
        self.book("u2", "it still isn't pushed", stamp(1), repeat_of="why isn't it pushed")
        self.assertEqual(cn.repeated(self.p), [])
        self.assertEqual(cn.act(self.p), [])

    def test_OpenTaskRepeatRaised(self):
        """T-5976: a concern said again while its linked task is open is raised on that task, recorded as a repeat
        event, once per saying."""
        self.book("u1", "why isn't it pushed", stamp(3))
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid)
        b = self.brief(tid)
        b.meta["created"] = stamp(2)
        c.save_brief(self.p, b)
        self.book("u2", "it still isn't pushed", stamp(1), repeat_of="why isn't it pushed")
        self.assertEqual([(x["id"], x["trigger"], x["task"]) for x in cn.repeated(self.p)], [(cid, "open", tid)])
        done = cn.act(self.p)
        self.assertEqual([(x["action"], x["task"]) for x in done], [("raised", tid)])
        b = self.brief(tid)
        self.assertNotIn(b.status, c.CLOSED, "the open task stays open")
        self.assertIn("reported again on", b.section("Log"))
        self.assertIsNotNone(self.surface_step(b))
        reps = [e for e in cn._events(self.p) if e["event"] == "repeat"]
        self.assertEqual([(e["concern"], e["task"], e["action"]) for e in reps], [(cid, tid, "raised")])
        self.assertEqual(cn.act(self.p), [], "once per saying")
        self.book("u3", "still not pushed", stamp(0.5), repeat_of="it still isn't pushed")
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"], "the next saying is raised again")

    def test_OpenTaskRepeatKeepsItsCurrentStep(self):
        """T-6833 review: a repeat raised on an open task leaves its in-progress current step as it is."""
        self.book("u1", "why isn't it pushed", stamp(3))
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid)
        b = self.brief(tid)
        b.meta["created"] = stamp(2)
        b.set_current(b.add_step("write the push fix"))
        c.save_brief(self.p, b)
        self.book("u2", "it still isn't pushed", stamp(1), repeat_of="why isn't it pushed")
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"])
        self.assertEqual(self.brief(tid).current_step().text, "write the push fix")

    def test_OpenTaskSayingBeforeItWasOpenIsNoRepeat(self):
        """A saying that came before the open task existed is not said again while it is open."""
        self.book("u1", "why isn't it pushed", stamp(3))
        self.book("u2", "it still isn't pushed", stamp(2), repeat_of="why isn't it pushed")
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid)  # created now, after both sayings
        self.assertEqual(cn.repeated(self.p), [])
        self.assertEqual(cn.act(self.p), [])
        self.assertNotIn(self.brief(tid).status, c.CLOSED)

    def test_OlderCloseCapturesFix(self):
        """T-6170: a repeat whose linked task closed more than REPEAT_DAYS ago captures a linked FIX, as act() does,
        and the old task is not reopened."""
        cid = cn.concern_id("sess-1", "u1")
        old = self.linked_task(cid, closed_hours_ago=24 * 10)
        self.chain(first_h=24 * 12, again_h=1)
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["captured"])
        self.assertEqual(self.brief(old).status, "done", "the old close is not reopened")
        self.assertNotEqual(done[0]["task"], old)
        self.assertEqual(cn.act(self.p), [])

    def test_FailedActRetried(self):
        """T-6402: a repeat whose act() capture fails is not written as handled, so the next pass acts on it again."""
        cid = self.say_three()
        with mock.patch.object(cn, "_capture", side_effect=OSError("capture refused")):
            cn.safe_tick(self.p)
        self.assertEqual([e for e in cn._events(self.p) if e["event"] == "repeat"], [], "not written as handled")
        got = cn.safe_tick(self.p)
        self.assertEqual([(x["id"], x["action"]) for x in got["repeats"]], [(cid, "captured")])

    def test_SaidOftenIgnoresUnparseableStamp(self):
        """T-6833 review: a saying with an unparseable `at` is not a repeat and does not raise inside act()."""
        self.assertFalse(cn._said_often({"said_at": ["2026-02-30T00:00:00Z", stamp(50), stamp(2)]}))

    def test_RepeatFilesOwnTaskPastOpenRule(self):
        """T-6833 review: new=True files its own brief even when an open auto rule with the same title is open."""
        from sampo import eco
        first, _ = eco.capture_once(self.p, "the push (T-1234)", "FIX", "discovered", new=True)
        second, new = eco.capture_once(self.p, "the push (T-1235)", "FIX", "discovered", new=True)
        self.assertTrue(new)
        self.assertNotEqual(first.id, second.id)

    def test_RepeatMutedTriggerFilesWhenNew(self):
        """T-6833 review: a muted trigger does not fold a new=True repeat into another concern's capture; it files its own."""
        from sampo import eco, triggers
        held, _ = eco.capture_once(self.p, "an open discovered thing", "FIX", "discovered", trigger="said")
        with mock.patch.object(triggers, "row", return_value={"route": "muted", "budget": 1, "burst": 0}):
            b, new = eco.capture_once(self.p, "the push", "FIX", "discovered", trigger="said", new=True)
        self.assertNotEqual(b.id, held.id)
        self.assertTrue(new)
        self.assertNotIn("fired again", self.brief(held.id).section("Log"))

    def test_RepeatFilesOwnTask(self):
        """T-6586: a repeat captured by act() files its own task (the --new path), and does not fold into another
        open task's follow-ups when the trigger is past its allowance."""
        from sampo import eco, triggers
        other = eco.capture_once(self.p, "an open discovered thing", "FIX", "discovered", trigger="discovered")[0]
        r = {"id": "K-ABC123", "text": "the push", "surface": "the push", "said": 3, "trigger": "said",
             "when": stamp(2), "closed_at": None, "refuted": None}
        with mock.patch.object(triggers, "row", return_value={"route": "inbox", "budget": 1, "burst": 0}), \
                mock.patch.object(triggers, "over_budget", return_value="daily allowance spent"):
            b, action = cn._capture(self.p, r)
        self.assertEqual(action, "captured")
        self.assertNotEqual(b.id, other.id)
        self.assertNotIn("fired again", self.brief(other.id).section("Log"))


class StaleOpen(Repeat):
    """T-8624: a concern said again and again while its only linked open task sat unstarted is filed a FIX of its own,
    not raised on a task nobody works."""

    def setUp(self):
        super().setUp()
        self.cid = cn.concern_id("sess-1", "u1")

    def linked(self, status="captured", created_h=60, title="push it"):
        tid = self.linked_task(self.cid, title=title)
        b = self.brief(tid)
        b.meta["created"] = stamp(created_h)
        b.meta["status"] = status
        c.save_brief(self.p, b)
        return tid

    def say(self, hours):
        """The concern said once per entry of hours (hours ago), the first one being the concern's own id."""
        for i, h in enumerate(hours, 1):
            self.book(f"u{i}", f"still not pushed {i}", stamp(h), repeat_of=None if i == 1 else "still not pushed 1")

    def test_StaleOpenRepeat(self):
        """The K-25C87E shape: three sayings after an unrelated captured task was linked: one linked FIX with the
        surface step, once per saying; the next saying is raised on that FIX."""
        tid = self.linked()
        self.say((40, 20, 2))
        self.assertEqual([(x["id"], x["trigger"], x["task"]) for x in cn.repeated(self.p)], [(self.cid, "stale", tid)])
        done = cn.act(self.p)
        self.assertEqual([(x["action"], x["trigger"]) for x in done], [("captured", "stale")])
        new = done[0]["task"]
        self.assertNotEqual(new, tid)
        b = self.brief(new)
        self.assertEqual(b.type, "FIX")
        self.assertIn(self.cid, b.section("Raw request"))
        self.assertIn("while its linked task sat unstarted", b.section("Raw request"))
        self.assertIsNotNone(self.surface_step(b))
        self.assertEqual(self.brief(tid).status, "captured", "the old task is not touched")
        self.assertEqual(cn.act(self.p), [], "once per saying")
        b.meta["created"] = stamp(1)  # the clock here is real: the FIX was filed an hour before the next saying
        c.save_brief(self.p, b)
        self.book("u4", "still not pushed 4", stamp(0.5), repeat_of="still not pushed 1")
        self.assertEqual([(x["action"], x["task"]) for x in cn.act(self.p)], [("raised", new)])

    def test_StaleOpenKeepsRaise(self):
        """A planned or active linked task, or fewer than UNLINKED_N sayings since it was created, is raised on that
        task, never re-filed."""
        tid = self.linked(status="planned")
        self.say((40, 20, 2))
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", tid)])
        self.assertEqual([(x["action"], x["task"]) for x in cn.act(self.p)], [("raised", tid)])

    def test_StaleOpenKeepsRaiseActive(self):
        tid = self.linked(status="active")
        self.say((40, 20, 2))
        self.assertEqual([(x["action"], x["task"]) for x in cn.act(self.p)], [("raised", tid)])

    def test_StaleOpenKeepsRaiseFewSayings(self):
        """Only two sayings after the captured task was created (the first came before it): raised."""
        tid = self.linked(created_h=30)
        self.say((40, 20, 2))
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", tid)])
        self.assertEqual([(x["action"], x["task"]) for x in cn.act(self.p)], [("raised", tid)])

    def test_StaleOpenKeepsRaiseOneRunnableAmongOpen(self):
        """One runnable linked task is enough: a captured one beside it does not make the concern stale."""
        self.linked(created_h=60)
        run = self.linked(status="planned", created_h=59, title="watch the host")
        self.say((40, 20, 2))
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", run)])
