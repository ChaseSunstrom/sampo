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
from sampo import triggers


def stamp(hours=0.0):
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class RepeatCase(ForemanTestCase):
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

    def linked_task(self, cid, closed_hours_ago=None, title="push it", kind="FEATURE"):
        """A task whose raw request names the concern, closed (status done and a task_done event) that long ago."""
        tid = json.loads(self.fm("capture", f"{title} ({cid})", "--type", kind, "--tier", "S", "--json").stdout)["id"]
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


class Repeat(RepeatCase):
    def test_repeat_capture_event_names_concern_trigger(self):
        """T-15719: a repeat's capture event and its brief both name trigger concern at normal priority, under a
        trigger whose precision is under the low bar (the K-1342DF shape: said 3x, no task linked)."""
        self.book("u1", "why isn't it pushed", stamp(3))
        self.book("u2", "it still isn't pushed", stamp(2), repeat_of="why isn't it pushed")
        self.book("u3", "still not pushed", stamp(1), repeat_of="why isn't it pushed")
        r = {"id": cn.fold(self.p)[0]["id"], "text": "the push", "surface": "the push", "said": 3, "trigger": "said",
             "when": stamp(2), "closed_at": None, "refuted": None}
        with mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            b, action = cn._capture(self.p, r)
        self.assertEqual(action, "captured")
        events = [e for e in c.ledger_events(self.p, ("capture",)) if e.get("task") == b.id]
        self.assertEqual([e["data"]["trigger"] for e in events], ["concern"])
        self.assertEqual(b.meta.get("trigger"), "concern")
        self.assertEqual(b.priority, "normal")
        self.assertNotIn("Filed at low priority", b.section("Raw request"))


class Reopen(RepeatCase):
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


class ArchivedTask(RepeatCase):
    def archive(self, tid):
        """Move a closed task's brief where tidy puts it."""
        b = self.brief(tid)
        folder = os.path.join(self.p.dir, "archive", "2026-11")
        os.makedirs(folder, exist_ok=True)
        os.replace(b.path, os.path.join(folder, os.path.basename(b.path)))
        self.assertIsNone(self.brief(tid))

    def test_a_done_task_stays_done_for_every_reader_once_it_is_archived(self):  # T-14997
        self.book("u1", "why isn't it pushed", stamp(70))
        cid = cn.concern_id("sess-1", "u1")
        done = self.linked_task(cid, closed_hours_ago=30)
        dropped = self.linked_task(cid, title="another way")
        b = self.brief(dropped)
        b.meta["status"] = "dropped"
        c.save_brief(self.p, b)

        def reads():
            full = c.load_briefs(self.p, include_archive=True)
            return [[(x["tasks"], x["landed"]) for x in rows] for rows in (
                cn.fold(self.p), cn.fold(self.p, c.load_briefs(self.p)), cn.fold(self.p, full), cn._full_fold(self.p, None),
                cn._full_fold(self.p, None))]
        before = reads()
        self.archive(done)
        self.archive(dropped)
        self.assertEqual(before, [[([done], True)]] * 5)
        self.assertEqual(reads(), before)
        self.assertEqual(reads(), before)  # from the kept index

    def test_said_again_after_its_archived_task_closed_files_a_new_fix(self):  # T-14997
        self.book("u1", "why isn't it pushed", stamp(70))
        cid = cn.concern_id("sess-1", "u1")
        done = self.linked_task(cid, closed_hours_ago=30)
        self.archive(done)
        self.assertEqual(cn.repeated(self.p), [])
        self.book("u2", "it still isn't pushed", stamp(1), repeat_of="why isn't it pushed")
        self.assertEqual([(r["trigger"], r["task"]) for r in cn.repeated(self.p)], [("closed", done)])
        got = cn.act(self.p)
        self.assertEqual([(r["action"], r["trigger"]) for r in got], [("captured", "closed")])
        self.assertNotEqual(got[0]["task"], done)
        self.assertEqual(cn.act(self.p), [], "once for that saying")
        self.assertIn(cid, self.brief(got[0]["task"]).section("Raw request"))
        self.assertIsNone(self.brief(done))  # the archived brief is left where it is


class SecondComplaintDeeper(RepeatCase):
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


class SixSayingsWeek(RepeatCase):
    """T-14132 (K-23E980: six avoidable steers in seven days, 2026-12-09 to 12-11): the concern's sayings, as steers.jsonl
    holds them, run through the repeat pass at the time of each. From the third saying on, every saying is acted on, and
    the concern keeps one FIX rather than one per saying."""
    SAYINGS = [("u1", "2026-12-09T21:50:33Z"), ("u2", "2026-12-10T15:26:41Z"), ("u3", "2026-12-10T18:56:07Z"),
               ("u4", "2026-12-10T19:05:20Z"), ("u5", "2026-12-10T22:14:51Z"), ("u6", "2026-12-11T14:42:23Z")]

    def test_six_sayings_in_a_week_are_each_acted_on_and_keep_one_fix(self):
        cid = cn.concern_id("sess-1", "u1")
        text = "why is it still not done"
        acted = []
        for i, (uuid, at) in enumerate(self.SAYINGS):
            self.book(uuid, text, at, repeat_of=text if i else None)
            with mock.patch.dict(os.environ, {"FOREMAN_NOW": at}):
                acted.append([x["action"] for x in cn.act(self.p)])
        self.assertEqual(acted[:2], [[], []], "two sayings are not yet a repeat")
        for i in range(2, len(self.SAYINGS)):
            self.assertTrue(acted[i], f"saying {i + 1} is acted on, not left to the next pass")
        tasks = next(x for x in cn.fold(self.p) if x["id"] == cid)["tasks"]
        self.assertEqual(len(tasks), 1, "one FIX for the concern, not one per saying")


class Gate(RepeatCase):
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


class Remeasure(RepeatCase):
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


class CaptureText(RepeatCase):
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


class Roll(RepeatCase):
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


class Criteria(RepeatCase):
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

    def test_FourSayingsOneAction(self):  # T-7141: four sayings in a week file one FIX, not one per saying
        self.book("u1", "why isn't it pushed", stamp(100))
        self.book("u2", "it still isn't pushed", stamp(60), repeat_of="why isn't it pushed")
        self.book("u3", "still not pushed", stamp(30), repeat_of="it still isn't pushed")
        cid = cn.concern_id("sess-1", "u1")
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["captured"])
        fix = self.brief(done[0]["task"])
        fix.meta["created"] = stamp(1)  # the FIX was filed an hour ago: the fourth saying comes after it
        c.save_brief(self.p, fix)
        self.book("u4", "not pushed yet", stamp(0.5), repeat_of="still not pushed")
        self.assertEqual([(x["action"], x["task"]) for x in cn.act(self.p)], [("raised", fix.id)],
                         "the fourth saying is one action on the FIX already filed")
        tasks = next(x for x in cn.fold(self.p) if x["id"] == cid)["tasks"]
        self.assertEqual(tasks, [fix.id], "one FIX for the concern, not one per saying")
        self.assertEqual(cn.act(self.p), [], "once per saying")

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

    def test_a_full_capture_pass_still_reopens_a_recent_close(self):
        self.say_three()
        cid = cn.concern_id("sess-1", "u4")
        tid = self.linked_task(cid, closed_hours_ago=10)
        self.book("u4", "where is the release", stamp(30), concern="release")
        self.book("u5", "still no release", stamp(1), concern="release", repeat_of=cid)
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["captured", "reopened"])
        self.assertEqual(done[1]["task"], tid)
        self.assertEqual(cn.repeated(self.p), [])

    def test_failed_capture_cannot_starve_a_later_reopen_or_claim_its_success(self):
        failed = self.say_three()
        cid = cn.concern_id("sess-1", "u4")
        tid = self.linked_task(cid, closed_hours_ago=10)
        self.book("u4", "where is the release", stamp(30), concern="release")
        self.book("u5", "still no release", stamp(1), concern="release", repeat_of=cid)
        with mock.patch.object(cn, "_capture", side_effect=OSError("private details")):
            got = cn.safe_tick(self.p)
        self.assertEqual([(x["id"], x["action"]) for x in got["repeats"]], [(cid, "reopened")])
        self.assertEqual(got["deferred"], [failed])
        self.assertEqual(self.brief(tid).status, "planned")
        self.assertEqual([e["concern"] for e in cn._events(self.p) if e["event"] == "repeat"], [cid])
        self.assertEqual(list(c.ledger_events(self.p, ["repeat_deferred"])), [], "no rate limit was hit")
        event, = c.ledger_events(self.p, ["repeat_failed"])
        self.assertEqual(event["data"]["concern"], failed)
        self.assertNotIn("private details", json.dumps(event))
        self.assertEqual([x["id"] for x in cn.safe_tick(self.p)["repeats"]], [failed])

    def test_repeat_retry_backs_off_and_stops_until_a_fresh_report(self):
        cid = self.say_three()
        with mock.patch.object(cn, "_capture", side_effect=OSError("private details")) as capture:
            for _ in range(3):
                self.assertEqual(cn.tick(self.p)["deferred"], [cid])
            self.assertEqual(capture.call_count, 2, "the second failure sets a deadline")
            with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-2)}):
                self.assertEqual(cn.tick(self.p)["deferred"], [cid])
                self.book("u9", "unrelated", stamp(-1), concern="other request")
                self.assertEqual(cn.tick(self.p)["deferred"], [cid])
                self.assertEqual(capture.call_count, 3, "unrelated activity cannot reset a held report")
        events = [e["data"] for e in c.ledger_events(self.p, ["repeat_failed"])]
        self.assertEqual([(e["attempts"], e["held"]) for e in events], [(1, False), (2, False), (3, True)])
        with open(os.path.join(self.p.dir, "concerns.tick"), encoding="utf-8") as f:
            self.assertNotIn("private details", f.read())
        self.book("u4", "still pending", stamp(0.5), repeat_of=cid)
        self.assertEqual([x["id"] for x in cn.tick(self.p)["repeats"]], [cid])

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

    def test_repeat_filing_not_demoted(self):
        """T-14583: a repeat concern filing (new=True, keep_priority=True) on a trigger whose precision is under the low
        bar is captured at normal priority with no low-priority note. The concerns pass acted on that repeat; demoting
        it hid the work."""
        from sampo import eco, triggers
        with mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            b, new = eco.capture_once(self.p, "the push", "FIX", "discovered", trigger="said", new=True,
                                      keep_priority=True)
        self.assertTrue(new)
        self.assertEqual(b.priority, "normal")
        self.assertNotIn("Filed at low priority", b.section("Raw request"))

    def test_new_filing_elsewhere_under_low_precision_is_still_demoted(self):
        """Failure case for test_repeat_filing_not_demoted: new=True alone (a review finding, a secscan finding) is not
        a concern's repeat, so its trigger's low precision still demotes it, as before T-14583."""
        from sampo import eco, triggers
        with mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            b, new = eco.capture_once(self.p, "the push", "FIX", "discovered", trigger="said", new=True)
        self.assertTrue(new)
        self.assertEqual(b.priority, "low")
        self.assertIn("Filed at low priority", b.section("Raw request"))

    def test_concern_capture_repeat_filing_not_demoted(self):
        """T-14583: the real caller, concerns._capture, files a repeat at normal priority when its trigger (the specific
        concern trigger since T-14578) is under the low bar. K-829B62's FIX was filed low for exactly that reason."""
        from sampo import triggers
        r = {"id": "K-ABC123", "text": "the push", "surface": "the push", "said": 3, "trigger": "said",
             "when": stamp(2), "closed_at": None, "refuted": None}
        with mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            b, action = cn._capture(self.p, r)
        self.assertEqual(action, "captured")
        self.assertEqual(b.priority, "normal")
        self.assertEqual(b.meta.get("source"), "discovered")
        self.assertEqual(b.meta.get("trigger"), "concern")
        self.assertIsNone(b.meta.get("trigger_key"))
        self.assertNotIn("Filed at low priority", b.section("Raw request"))

    def test_non_repeat_filing_under_low_precision_is_demoted(self):
        """Control for test_repeat_filing_not_demoted: the same trigger and precision, filed without new=True, is still
        demoted, so the mock does reach the low-priority path."""
        from sampo import eco, triggers
        with mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            b, new = eco.capture_once(self.p, "the push", "FIX", "discovered", trigger="said")
        self.assertTrue(new)
        self.assertEqual(b.priority, "low")
        self.assertIn("Filed at low priority", b.section("Raw request"))


class StaleOpen(RepeatCase):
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

    def test_repeated_unstarted_capture_promotes_one_fix_before_the_day_timer(self):
        tid = self.linked(created_h=6)
        self.say((5, 4, 3))
        first, = cn.act(self.p)
        self.assertEqual((first["action"], first["trigger"]), ("captured", "stale"))
        fix = self.brief(first["task"])
        self.assertEqual(fix.priority, "urgent")
        self.assertIn(fix.id, self.brief(tid).section("Log"))
        self.assertEqual(self.brief(tid).status, "captured")
        self.assertEqual(cn.act(self.p), [])
        fix.meta["created"] = stamp(2)
        c.save_brief(self.p, fix)
        for i, h in enumerate((1.5, 1, 0.5), 4):
            self.book(f"u{i}", f"still not pushed {i}", stamp(h), repeat_of="still not pushed 1")
        again, = cn.act(self.p)
        self.assertEqual((again["action"], again["task"]), ("joined", fix.id))
        self.assertEqual(self.brief(fix.id).priority, "urgent")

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
        """Only two sayings after the captured task was created (the first came before it): raised, while the task is
        not yet IDLE_CAPTURED_H old at the latest saying (T-10279: a day-old captured one is filed a FIX at one)."""
        tid = self.linked(created_h=10)
        self.say((40, 9, 2))
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", tid)])
        self.assertEqual([(x["action"], x["task"]) for x in cn.act(self.p)], [("raised", tid)])

    def test_StaleOpenKeepsRaiseOneRunnableAmongOpen(self):
        """One runnable linked task is enough: a captured one beside it does not make the concern stale."""
        self.linked(created_h=60)
        run = self.linked(status="planned", created_h=59, title="watch the host")
        self.say((40, 20, 2))
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", run)])


class RepeatWriter(RepeatCase):
    """Worker writes can land between the concern fold and its action on a linked task."""

    def test_reopen_keeps_the_workers_latest_edits_to_the_closed_brief(self):
        cid = self.chain()
        tid = self.linked_task(cid, closed_hours_ago=10)
        snapshot = c.load_briefs(self.p)
        task = self.brief(tid)
        task.meta["builder"] = "new worker"
        task.add_step("verify delivery")
        c.save_brief(self.p, task)
        self.assertEqual([x["action"] for x in cn.act(self.p, briefs=snapshot)], ["reopened"])
        now = self.brief(tid)
        self.assertEqual(now.meta["builder"], "new worker")
        self.assertIn("verify delivery", [s.text for s in now.steps()])
        self.assertEqual(now.current_step().text, self.surface_step(now).text)

    def test_raise_keeps_the_workers_latest_claim_and_progress(self):
        cid = self.chain()
        tid = self.linked_task(cid)
        task = self.brief(tid)
        task.meta.update(created=stamp(10), status="active", builder="first")
        c.save_brief(self.p, task)
        snapshot = c.load_briefs(self.p)
        task.meta.update(builder="new worker")
        task.set_current(task.add_step("verify delivery"))
        c.save_brief(self.p, task)
        self.assertEqual([r["action"] for r in cn.act(self.p, briefs=snapshot)], ["raised"])
        now = self.brief(tid)
        self.assertEqual(now.meta["builder"], "new worker")
        self.assertEqual(now.current_step().text, "verify delivery")
        self.assertIsNotNone(self.surface_step(now))

    def test_worker_adding_a_step_to_a_new_fix_keeps_its_current_step(self):
        from sampo import eco
        capture = eco.capture_once

        def assign(*args, **kwargs):
            brief, new = capture(*args, **kwargs)
            task = self.brief(brief.id)
            task.meta["builder"] = "planner"
            task.add_step("check the assigned plan")
            c.save_brief(self.p, task)
            return brief, new

        self.chain()
        self.book("u3", "still pending", stamp(0.5), repeat_of="it still isn't pushed")
        with mock.patch.object(eco, "capture_once", side_effect=assign):
            result, = cn.act(self.p)
        task = self.brief(result["task"])
        self.assertEqual(task.meta["builder"], "planner")
        self.assertEqual(task.current_step().text, "check the assigned plan")
        self.assertIsNotNone(self.surface_step(task))

    def test_worker_writing_during_raise_keeps_both_writes_and_just_one_report(self):
        cid = self.chain()
        tid = self.linked_task(cid)
        task = self.brief(tid)
        task.meta.update(created=stamp(10), status="active")
        c.save_brief(self.p, task)
        stage = c.stage_write

        def save_first(path, text, **kwargs):
            tmp = stage(path, text, **kwargs)
            if path == task.path and "builder" not in task.meta:
                task.meta["builder"] = "worker"
                task.add_step("verify delivery")
                c.save_brief(self.p, task)
            return tmp

        with mock.patch.object(c, "stage_write", side_effect=save_first):
            self.assertEqual([r["action"] for r in cn.act(self.p)], ["raised"])
        now = self.brief(tid)
        self.assertEqual(now.meta["builder"], "worker")
        self.assertEqual(now.current_step().text, "verify delivery")
        self.assertEqual(now.section("Log").count("reported again on"), 1)
        self.assertIsNotNone(self.surface_step(now))

    def test_raise_cannot_restore_a_task_closed_after_the_fold(self):
        cid = self.chain()
        tid = self.linked_task(cid)
        task = self.brief(tid)
        task.meta.update(created=stamp(10), status="active")
        c.save_brief(self.p, task)
        snapshot = c.load_briefs(self.p)
        task.meta.update(status="done")
        c.save_brief(self.p, task)
        c.log_event(self.p, "task_done", task=tid, data={})
        self.assertEqual(cn.act(self.p, briefs=snapshot), [])
        self.assertEqual(self.brief(tid).status, "done")
        self.assertIsNone(self.surface_step(self.brief(tid)))
        self.assertFalse([e for e in cn._events(self.p) if e["event"] == "repeat"])

    def test_reopen_cannot_replan_work_already_reassigned_after_the_fold(self):
        cid = self.chain()
        tid = self.linked_task(cid, closed_hours_ago=10)
        snapshot = c.load_briefs(self.p)
        task = self.brief(tid)
        task.meta.update(status="active", created=stamp(20), builder="new worker")
        task.set_current(task.add_step("verify delivery"))
        c.save_brief(self.p, task)
        wake, deferred = [], set()
        self.assertEqual(cn.act(self.p, briefs=snapshot, deferred=deferred, wake=wake), [])
        self.assertEqual(deferred, {cid})
        self.assertLessEqual(min(wake), c.clock().timestamp() + 60)
        self.assertEqual(self.brief(tid).status, "active")
        self.assertEqual(self.brief(tid).current_step().text, "verify delivery")
        self.assertFalse([e for e in cn._events(self.p) if e["event"] == "repeat"])
        self.assertEqual([r["action"] for r in cn.act(self.p)], ["raised"])


class IdleTaskRepeat(RepeatCase):
    """T-10279: a linked task still captured a day after its creation is not work under way: the repeat is captured as
    a linked FIX, not raised as a log line on a task nobody started."""

    def said_over(self, created_h, status=None):
        """A concern said 3 h before the task was linked, again 1 h ago; its one linked task created created_h hours
        ago (status as given, else as captured). (concern id, task id)."""
        self.book("u1", "why isn't it pushed", stamp(created_h + 3))
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid)
        b = self.brief(tid)
        b.meta["created"] = stamp(created_h)
        if status:
            b.meta["status"] = status
        c.save_brief(self.p, b)
        self.book("u2", "it still isn't pushed", stamp(1), repeat_of="why isn't it pushed")
        return cid, tid

    def test_IdleCapturedTaskGetsLinkedFix(self):
        """A second report past the idle threshold files one urgent FIX without waiting for three reports."""
        cid, tid = self.said_over(40)
        self.assertEqual(self.brief(tid).status, "captured")
        self.assertEqual([(x["id"], x["trigger"], x["task"]) for x in cn.repeated(self.p)], [(cid, "idle", tid)])
        done = cn.act(self.p)
        self.assertEqual([(x["action"], x["trigger"]) for x in done], [("captured", "idle")])
        fix = self.brief(done[0]["task"])
        self.assertNotEqual(fix.id, tid)
        self.assertEqual(fix.type, "FIX")
        self.assertEqual(fix.priority, "urgent")
        self.assertIn(f"CONTEXT: {cid} reported again", fix.section("Raw request"))
        self.assertIn("sat unstarted", fix.section("Raw request"))
        self.assertTrue(fix.current_step().text.startswith(cn.SURFACE_STEP))
        self.assertIn(fix.id, self.brief(tid).section("Log"))
        self.assertEqual(self.brief(tid).status, "captured", "the idle task is left as it is")
        self.assertEqual(cn.act(self.p), [], "once per saying")
        self.assertEqual([e["action"] for e in cn._events(self.p) if e["event"] == "repeat"], ["captured"])

    def test_an_answered_or_shown_wish_gets_no_fix_for_its_idle_task(self):  # S-B2 review 3
        cid, tid = self.said_over(40)
        cn.answer(self.p, cid, "it is next in line")
        self.assertEqual(cn.act(self.p), [])
        for n, h in ((3, -1), (4, -2)):  # said again after the answer, and often enough to be stale
            self.book(f"u{n}", f"still not pushed {n}", stamp(h), repeat_of="why isn't it pushed")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-3)}):
            self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("stale", tid)])
            open(os.path.join(self.repo, "proof.txt"), "w").close()
            cn.show(self.p, cid, "path:proof.txt")
            self.assertEqual(cn.act(self.p), [])

    def test_a_prior_stale_hold_or_backoff_survives_the_distinct_idle_trigger(self):
        cid, tid = self.said_over(40)
        report, = cn.repeated(self.p)
        self.assertEqual(report["trigger"], "idle")
        previous = [report["when"], "stale", tid, report["said"]]
        for attempts, due in ((2, c.clock().timestamp() + 600), (3, None)):
            with self.subTest(attempts=attempts), mock.patch.object(cn, "_capture") as capture:
                failures = {cid: dict(report=previous, attempts=attempts, due=due, held=attempts == 3)}
                deferred = set()
                self.assertEqual(cn.act(self.p, failures=failures, deferred=deferred), [])
                capture.assert_not_called()
                self.assertEqual(deferred, {cid})
                self.assertEqual(failures[cid]["attempts"], attempts)
        # A different report is not held by an old failure of the same concern.
        failures = {cid: dict(report=[stamp(5), "stale", tid, report["said"]], attempts=3, due=None, held=True)}
        done, = cn.act(self.p, failures=failures)
        self.assertEqual((done["action"], done["trigger"]), ("captured", "idle"))
        self.assertEqual(failures, {})
        self.assertEqual([e["trigger"] for e in cn._events(self.p) if e["event"] == "repeat"], ["idle"])
        self.assertEqual(cn.act(self.p), [])

    def test_a_wish_repeated_inside_a_blocked_batch_starts_an_urgent_fix(self):  # T-15086 (K-0B61CE)
        cid = self.chain(first_h=30, again_h=1)
        tid = self.linked_task(cid)
        host = self.linked_task("K-FFAA11", title="other batch")
        b = self.brief(tid)
        b.meta.update(created=stamp(5), batched_in=host)  # new enough not to be idle by its age
        c.save_brief(self.p, b)
        for status, trigger in (("planned", "open"), ("blocked", "idle"), ("deferred", "idle")):
            with self.subTest(host=status):
                h = self.brief(host)
                h.meta["status"] = status
                c.save_brief(self.p, h)
                self.assertEqual([(r["trigger"], r["task"]) for r in cn.repeated(self.p)], [(trigger, tid)])
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "spent", "said": 1}))
        with mock.patch.object(cn, "_by_the_user", return_value=False):
            self.assertEqual(cn.act(self.p), [], "somebody else's words wait for the day's slot")
        with mock.patch.object(cn, "_by_the_user", return_value=True):
            got, = cn.act(self.p)
        self.assertEqual((got["action"], got["trigger"]), ("captured", "idle"))
        fix = self.brief(got["task"])
        self.assertEqual(fix.priority, "urgent")
        self.assertIn(f"{tid} waits in the batch {host}", fix.section("Raw request"))
        self.assertIn(fix.id, self.brief(tid).section("Log"))
        self.assertEqual(cn.act(self.p), [])  # once a report

    def test_idle_age_at_the_report_is_inclusive_and_separate_from_later_clock_wakes(self):
        _, tid = self.said_over(40)
        report, = cn.repeated(self.p)
        said_at = c.parse_ts(report["when"])
        b = self.brief(tid)
        with mock.patch.object(c, "clock", return_value=said_at):
            for offset, expected in ((1, "open"), (0, "idle")):
                with self.subTest(seconds_short=offset):
                    b.meta["created"] = c.iso(said_at.timestamp() - cn.IDLE_CAPTURED_H * 3600 + offset)
                    c.save_brief(self.p, b)
                    row, = cn.repeated(self.p)
                    self.assertEqual((row["trigger"], row["task"]), (expected, tid))

    def test_old_stale_success_is_never_replayed_as_idle(self):
        from sampo import steerrecur
        cid, tid = self.said_over(40)
        row, = cn.repeated(self.p)
        cn._write(self.p, dict(event="repeat", concern=cid, task=tid, action="joined",
                               trigger="stale", since=row["when"], ts=c.now()))
        self.assertEqual(cn.repeated(self.p), [])
        self.assertEqual(cn.tick(self.p)["repeats"], [])
        saved, = steerrecur.pass_firings(self.p, cid)
        self.assertEqual(saved["data"], dict(action="joined", trigger="stale", since=row["when"]))

    def test_tick_honors_persisted_stale_retry_then_holds_idle_until_a_new_report(self):
        from sampo import steerrecur
        cid, tid = self.said_over(40)
        row, = cn.repeated(self.p)
        path = os.path.join(self.p.dir, "concerns.tick")
        due = c.clock().timestamp() + 600
        old = dict(report=[row["when"], "stale", tid, row["said"]], attempts=2,
                   due=due, error="OSError", held=False)
        # Force a refold before the deadline, as an unrelated steer would.
        with open(path, "w", encoding="utf-8") as stream:
            json.dump(dict(sig=[None, None], due=due, waiting=[cid], failures={cid: old}), stream)

        def saved():
            with open(path, encoding="utf-8") as stream:
                return json.load(stream)

        with mock.patch.object(cn, "_capture", side_effect=OSError("fixture")) as capture:
            self.assertEqual(cn.tick(self.p)["deferred"], [cid])
            capture.assert_not_called()
            self.assertEqual(saved()["due"], due)
            self.assertEqual(saved()["failures"][cid], old)
            with mock.patch.dict(os.environ, {"FOREMAN_NOW": c.iso(due + 1)}):
                self.assertEqual(cn.tick(self.p)["deferred"], [cid])
                self.assertEqual(cn.tick(self.p)["deferred"], [cid])
            capture.assert_called_once()
        held = saved()["failures"][cid]
        self.assertEqual(held["report"], [row["when"], "idle", tid, row["said"]])
        self.assertEqual((held["attempts"], held["held"], held["due"]), (3, True, None))
        self.assertEqual(steerrecur.pass_firings(self.p, cid), [])

        # Two reports since creation still fall below the three-report frequency threshold.
        self.book("u3", "still not pushed", stamp(0.5), repeat_of="it still isn't pushed")
        done, = cn.tick(self.p)["repeats"]
        self.assertEqual((done["id"], done["trigger"], done["action"]), (cid, "idle", "captured"))
        self.assertEqual(self.brief(done["task"]).priority, "urgent")
        self.assertEqual(saved()["failures"], {})
        self.assertEqual(cn.tick(self.p)["repeats"], [])
        event, = steerrecur.pass_firings(self.p, cid)
        self.assertEqual(event["data"]["trigger"], "idle")

    def test_NextSayingJoinsTheSameFix(self):
        """A later saying over the concern's own FIX, itself untouched for a day, reuses it (eco.capture_once dedupe),
        not a second; the FIX stays urgent and is not logged about itself."""
        cid, tid = self.said_over(40)
        first = cn.act(self.p)[0]["task"]
        b = self.brief(first)
        b.meta["created"] = stamp(30)
        c.save_brief(self.p, b)
        self.book("u3", "still not pushed", stamp(0.5), repeat_of="it still isn't pushed")
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("idle", first)])
        again = cn.act(self.p)
        self.assertEqual([(x["action"], x["task"]) for x in again], [("joined", first)])
        self.assertEqual(self.brief(first).priority, "urgent")
        self.assertNotIn(f"{first} is filed", self.brief(first).section("Log"))

    def test_FreshFixIsUnderWay(self):
        """Right after the pass filed its FIX, a next saying is raised on that FIX (new, so work under way), not filed
        again."""
        cid, tid = self.said_over(40)
        first = cn.act(self.p)[0]["task"]
        b = self.brief(first)
        b.meta["created"] = stamp(0.8)
        c.save_brief(self.p, b)
        self.book("u3", "still not pushed", stamp(0.5), repeat_of="it still isn't pushed")
        self.assertEqual([(x["action"], x["task"]) for x in cn.act(self.p)], [("raised", first)])

    def test_PlannedTaskStillRaised(self):
        cid, tid = self.said_over(40, status="planned")
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", tid)])
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"])

    def test_RecentCapturedTaskStillRaised(self):
        cid, tid = self.said_over(2)
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", tid)])
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"])

    def test_LiveTaskBesideIdleOneStillRaised(self):
        """One live link is work under way: the idle one beside it does not turn the repeat into a capture."""
        cid, tid = self.said_over(40)
        live = self.linked_task(cid, title="rotate the signing keys")
        b = self.brief(live)
        b.meta["created"] = stamp(3)
        b.meta["status"] = "planned"
        c.save_brief(self.p, b)
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", live)])


    def test_quiet_tick_revisits_a_raised_task_only_when_it_turns_idle(self):
        cid, tid = self.said_over(23)
        self.assertEqual([r["action"] for r in cn.tick(self.p)["repeats"]], ["raised"])
        with mock.patch.object(cn, "act", side_effect=AssertionError("quiet tick reopened the ledger")):
            self.assertFalse(cn.tick(self.p)["repeats"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-2)}):
            done = cn.tick(self.p)["repeats"]
            self.assertEqual([(r["id"], r["action"]) for r in done], [(cid, "captured")])
            self.assertEqual(self.brief(done[0]["task"]).priority, "urgent")
            self.assertFalse(cn.tick(self.p)["repeats"])
        events = [e for e in cn._events(self.p) if e["event"] == "repeat"]
        self.assertEqual(events[-1]["since"], events[0]["since"], "no new report was made")

    def test_a_task_planned_before_the_idle_deadline_does_not_get_an_extra_fix(self):
        cid, tid = self.said_over(23)
        self.assertEqual([r["action"] for r in cn.tick(self.p)["repeats"]], ["raised"])
        task = self.brief(tid)
        task.meta["status"] = "planned"
        c.save_brief(self.p, task)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-2)}):
            self.assertEqual(cn.tick(self.p)["repeats"], [])
        self.assertEqual(len(c.load_briefs(self.p)), 1)


class RaisedThenIdle(RepeatCase):
    """T-12106: a concern said while its linked captured task was young is raised on it; the task then sat captured past
    its idle line with no new saying, and the pass never filed the FIX (the repeat event's since is the saying, so
    nothing re-read it). The idle line is a time, not a saying: once it passes, the concern is stale from that line."""

    def test_raised_while_young_then_filed_once_idle_with_no_new_saying(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid)
        b = self.brief(tid)
        b.meta["created"] = stamp(23)  # young at both sayings (21 h and 22 h old), idle one hour from now
        c.save_brief(self.p, b)
        self.book("u1", "why isn't it pushed", stamp(3))
        self.book("u2", "it still isn't pushed", stamp(2), repeat_of="why isn't it pushed")
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", tid)])
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"])
        self.assertEqual(cn.act(self.p), [], "once per saying: nothing new has been said")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-2)}):  # two hours later: the task is 25 h old
            self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("stale", tid)])
            done = cn.act(self.p)
            self.assertEqual([(x["action"], x["trigger"]) for x in done], [("captured", "stale")])
            self.assertEqual(cn.act(self.p), [])
        fix = self.brief(done[0]["task"])
        self.assertEqual((fix.type, fix.priority), ("FIX", "urgent"))
        self.assertIn(cid, fix.section("Raw request"))

    def test_still_young_is_not_yet_stale(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid)
        b = self.brief(tid)
        b.meta["created"] = stamp(23)
        c.save_brief(self.p, b)
        self.book("u1", "why isn't it pushed", stamp(3))
        self.book("u2", "it still isn't pushed", stamp(2), repeat_of="why isn't it pushed")
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-0.5)}):  # 23.5 h old: still under its idle line
            self.assertEqual(cn.repeated(self.p), [])
            self.assertEqual(cn.act(self.p), [])
        self.assertEqual(self.brief(tid).status, "captured")


class BatchClosedRepeat(RepeatCase):
    """T-8874: a batch host closes its member with task_done_in and no task_done. A concern said again after that
    close is a closed repeat like any other: it reopens the member once, with its surface step."""

    def batch_closed(self, cid, hours_ago, title="push it"):
        """A linked task closed the way a batch host closes it: status done and a task_done_in event, no task_done."""
        tid = self.linked_task(cid, title=title)
        b = self.brief(tid)
        b.meta["status"], b.meta["done_in"] = "done", "T-9999"
        c.save_brief(self.p, b)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours_ago)}):
            c.log_event(self.p, "task_done_in", task=tid, data={"host": "T-9999", "reason": "batch"})
        return tid

    def test_said_again_after_a_batch_close_is_a_closed_repeat(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.batch_closed(cid, hours_ago=10)
        self.chain(first_h=30, again_h=1)
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("closed", tid)])

    def test_batch_closed_repeat_acts_once_and_reopens_the_member(self):
        cid = cn.concern_id("sess-1", "u1")
        tid = self.batch_closed(cid, hours_ago=10)
        self.chain(first_h=30, again_h=1)
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["reopened"])
        self.assertEqual(cn.act(self.p), [], "a second pass finds it handled")
        steps = [s for s in self.brief(tid).steps() if s.text.startswith(cn.SURFACE_STEP)]
        self.assertEqual(len(steps), 1)
        b = self.brief(tid)
        self.assertEqual(b.status, "planned")
        self.assertIsNone(b.meta.get("done_in"), "reopened: no longer done in its host, so a later close counts")


class RaiseCaptured(RepeatCase):
    """A repeat raised on a linked task that is still captured says it has not started, not that the work goes on
    (that is for a task under way). A planned task keeps the work-goes-on line."""

    def said_young(self, status=None):
        """A concern said 5 h ago and again 1 h ago, its one linked task created 2 h ago (young, not idle)."""
        self.book("u1", "why isn't it pushed", stamp(5))
        cid = cn.concern_id("sess-1", "u1")
        tid = self.linked_task(cid)
        b = self.brief(tid)
        b.meta["created"] = stamp(2)
        if status:
            b.meta["status"] = status
        c.save_brief(self.p, b)
        self.book("u2", "it still isn't pushed", stamp(1), repeat_of="why isn't it pushed")
        return cid, tid

    def test_RaiseCapturedSaysItHasNotStarted(self):
        cid, tid = self.said_young()
        self.assertEqual([(x["trigger"], x["task"]) for x in cn.repeated(self.p)], [("open", tid)])
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"])
        b = self.brief(tid)
        self.assertEqual(b.status, "captured", "the task's status is not touched")
        log = b.section("Log")
        self.assertIn("has not started", log)
        self.assertNotIn("the work goes on", log)

    def test_RaiseCapturedFailureCasePlannedTaskStillSaysWorkGoesOn(self):
        cid, tid = self.said_young(status="planned")
        self.assertEqual([x["action"] for x in cn.act(self.p)], ["raised"])
        log = self.brief(tid).section("Log")
        self.assertIn("the work goes on", log)
        self.assertNotIn("has not started", log)


class ConcernTrigger(RepeatCase):
    """A concern's own filings (its repeat and its sweep FIX) file under the concern trigger, never the pooled
    'discovered' one: a noisy discovered record must not demote them, and the concern trigger is urgent (never muted,
    budgeted or demoted), as the red-build triggers are."""

    def noisy_discovered(self, n=20):
        """n closed discovered captures, all dropped: the pooled discovered trigger's record, precision 0.00."""
        for i in range(n):
            b = self.brief(triggers.file_item(self.p, {"text": f"FIX: discovered noise number {i} of its own",
                                                        "type": "FIX", "source": "discovered", "tier": "S"}))
            b.meta["plan0_at"] = stamp(1)  # Only a worked drop counts against a trigger (T-14579).
            b.meta["status"] = "dropped"
            c.save_brief(self.p, b, touch=False)
        self.assertIsNotNone(triggers.noisy(self.p, "discovered"), "precondition: the pooled trigger is demoted")

    def said_often(self):
        """Said three times within a week with no task linked: the 'said' repeat (UNLINKED_N), one concern."""
        self.book("u1", "why isn't it pushed", stamp(3))
        self.book("u2", "it still isn't pushed", stamp(2), repeat_of="why isn't it pushed")
        self.book("u3", "still not pushed", stamp(1), repeat_of="why isn't it pushed")
        return cn.fold(self.p)[0]["id"]

    def assert_no_self_fix_trial(self, b):
        """T-14657: the key used to find a concern again must never signal failure of its own FIX."""
        from sampo import trials
        self.assertEqual(b.meta.get("trigger"), "concern")
        self.assertTrue(b.meta.get("capture_key"))
        self.assertIsNone(b.meta.get("trigger_key"))
        self.assertFalse(any(e["data"].get("trigger") == "concern"
                             for e in c.ledger_events(self.p, ("trigger_seen",))))
        self.assertIsNone(trials.register_fix(self.p, b))
        b.meta["trigger_key"] = "old-key"
        self.assertIsNone(trials.register_fix(self.p, b), "even an older brief carrying a key is exempt")

    def test_concern_capture_not_demoted(self):
        """The repeat's FIX is filed at normal priority with no low-priority line, though discovered is noisy."""
        self.noisy_discovered()
        self.said_often()
        done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["captured"])
        b = self.brief(done[0]["task"])
        self.assertNotEqual(b.meta.get("priority"), "low")
        self.assertNotIn("Filed at low priority", b.section("Raw request"))
        self.assert_no_self_fix_trial(b)

    def test_concern_sweep_fix_not_demoted(self):
        """The sweep's FIX for an unlinked concern is not demoted either: same trigger, same record."""
        self.noisy_discovered()
        cid = self.said_often()
        tid = cn.sweep_task(self.p, next(x for x in cn.fold(self.p) if x["id"] == cid))
        b = self.brief(tid)
        self.assertNotEqual(b.meta.get("priority"), "low")
        self.assertNotIn("Filed at low priority", b.section("Raw request"))
        self.assert_no_self_fix_trial(b)

    def test_said_filing_names_concern_trigger(self):
        """T-15715: a repeat concern FIX filed through act() is captured at normal priority with no low-priority note,
        and its brief names trigger concern, under a trigger whose precision is under the low bar."""
        self.said_often()
        with mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            done = cn.act(self.p)
        self.assertEqual([x["action"] for x in done], ["captured"])
        b = self.brief(done[0]["task"])
        self.assertEqual(b.meta.get("trigger"), "concern")
        self.assertEqual(b.priority, "normal")
        self.assertNotIn("Filed at low priority", b.section("Raw request"))

    def test_repeat_filing_not_demoted_on_every_concern_path(self):
        """T-15715: every concern-said filing reaches eco.capture_once with trigger 'concern' and keep_priority, both the
        repeat pass (act) and the sweep (sweep_task at concerns.py sweep). Failure case: a sweep or repeat call that
        drops keep_priority is demoted under the noisy trigger and fails the priority check."""
        from sampo import eco
        self.said_often()
        real = eco.capture_once
        calls = []

        def spy(*args, **kwargs):
            calls.append(kwargs)  # the call's keyword arguments, as concerns passes them
            return real(*args, **kwargs)

        with mock.patch.object(eco, "capture_once", side_effect=spy), \
                mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            done = cn.act(self.p)  # today's one slot goes to the repeat
            with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):  # the sweep runs the next local day
                swept = cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "one report", "said": 1})
        self.assertEqual(len(calls), 2, "one repeat filing and one sweep filing reach capture_once")
        for kwargs in calls:
            self.assertEqual(kwargs.get("trigger"), "concern", kwargs)
            self.assertIs(kwargs.get("keep_priority"), True, kwargs)
            self.assertIs(kwargs.get("daily_fix"), True, kwargs)
        for tid in (done[0]["task"], swept):
            b = self.brief(tid)
            self.assertEqual(b.priority, "normal")
            self.assertNotIn("Filed at low priority", b.section("Raw request"))

    def test_act_files_a_linked_normal_fix_for_an_unlinked_repeat_under_low_precision(self):
        """T-15721: a concern said 3 times in 7 days with no task, under a trigger at precision 0.00, gets one linked FIX at
        normal priority with no low-priority note, from act(). A second unlinked concern the same local day is reported as
        deferred in act()'s deferred set, not dropped."""
        first = self.say_three("f", "why isn't the push out", "the push")
        second = self.say_three("s", "where is the release", "the release")
        waiting = set()
        with mock.patch.object(triggers, "noisy", return_value=(0.0, 20)):
            done = cn.act(self.p, deferred=waiting)
        self.assertEqual([(x["id"], x["action"]) for x in done], [(first, "captured")])
        b = self.brief(done[0]["task"])
        self.assertEqual(b.priority, "normal")
        self.assertEqual(b.meta.get("trigger"), "concern")
        self.assertNotIn("Filed at low priority", b.section("Raw request"))
        self.assertIn(f"CONTEXT: {first} reported again", b.section("Raw request"))
        self.assertEqual(waiting, {second})

    def say_three(self, tag, text, concern):
        """Concern `tag`: said three times within REPEAT_DAYS with no task linked; its id."""
        self.book(f"{tag}1", text, stamp(100), concern=concern)
        self.book(f"{tag}2", text + " again", stamp(50), concern=concern, repeat_of=text)
        self.book(f"{tag}3", text + " still", stamp(2), concern=concern, repeat_of=text + " again")
        return cn.concern_id("sess-1", f"{tag}1")

    def test_concern_trigger_is_urgent(self):
        """Never muted, budgeted or bursted, whatever the user sets: the urgent rules hold for the concern trigger."""
        self.assertIn("concern", triggers.URGENT)
        self.fm("triggers", "set", "concern", "--route", "muted")
        self.fm("triggers", "set", "concern", "--budget", "1")
        r = triggers.row(self.p, "concern")
        self.assertNotEqual(r["route"], "muted", "an urgent trigger is never muted")
        self.assertIsNone(r.get("budget"), "an urgent trigger has no budget")
        self.assertIsNone(triggers.allowance(self.p, "concern"))
        self.assertIsNone(triggers.over_budget(self.p, "concern", r))

    def test_concern_trigger_never_flagged_demote_candidate(self):
        """Failure case: MIN_NEVER concern FIXes stay open (never acted). The pooled rule marks such a trigger 'demote
        candidate' in fm triggers; the concern trigger is urgent, so its row must not carry that flag. A non-urgent
        trigger with the same record still carries it, so the check is not vacuous."""
        from sampo import eco
        for i in range(triggers.MIN_NEVER):
            eco.capture_once(self.p, f"FIX: concern filing number {i} qzx", "FIX", "discovered", trigger="concern", new=True)
            eco.capture_once(self.p, f"FIX: silent filing number {i} qzx", "FIX", "discovered", trigger="silent", new=True)
        rows = {x.split()[0]: x for x in self.fm("triggers").stdout.splitlines() if x.split()}
        self.assertIn("never acted", rows["silent"], "precondition: a non-urgent trigger is flagged")
        self.assertNotIn("demote candidate", rows["concern"])
        self.assertNotIn("never acted", rows["concern"], "an urgent trigger is never named a demote candidate")

    def test_concern_trigger_is_urgent_failure_case(self):
        """Failure case: the filing path that applies mute and budget (not new) files every concern capture under a
        muted, zero-budget user row: none is held or joined to the first."""
        from sampo import eco
        self.fm("triggers", "set", "concern", "--route", "muted")
        self.fm("triggers", "set", "concern", "--budget", "0")
        got = [eco.capture_once(self.p, f"FIX: concern filing number {i} qzx", "FIX", "concern", trigger="concern")[1]
               for i in range(3)]
        self.assertEqual(got, [True, True, True], "a muted, zero-budget concern trigger files each capture, none joined")


class OneFilingADay(RepeatCase):
    """K-48E6EA: the repeat pass files one new FIX a local day. A second concern said again that day files nothing and
    waits (no repeat event is written, so it stays due); the next local day files it. Reopen and raise are not limited."""

    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp()}))  # one fixed clock: no run crosses midnight

    def said_three(self, tag, text, concern, hours=(100, 50, 2)):
        """Concern `tag` said three times within REPEAT_DAYS with no task linked; its id."""
        self.book(f"{tag}1", text, stamp(hours[0]), concern=concern)
        self.book(f"{tag}2", text + " again", stamp(hours[1]), concern=concern, repeat_of=text)
        self.book(f"{tag}3", text + " still", stamp(hours[2]), concern=concern, repeat_of=text + " again")
        return cn.concern_id("sess-1", f"{tag}1")

    def fix_count(self):
        return len([b for b in c.load_briefs(self.p) if b.type == "FIX"])

    def test_the_daily_limit_survives_an_archive_move_even_when_no_key_was_supplied(self):
        from sampo import eco

        tid = cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "one report", "said": 1})
        first = c.find_brief(self.p, tid)
        first.meta["status"] = "done"
        c.save_brief(self.p, first)
        folder = os.path.join(self.p.dir, "archive", "earlier")
        os.makedirs(folder)
        os.rename(first.path, os.path.join(folder, os.path.basename(first.path)))
        self.assertEqual(eco.capture_once(self.p, "independent report", "FIX", "steer-recur", daily_fix=True),
                         (None, False))
        self.assertEqual(self.fix_count(), 0)

    def test_a_rolling_limit_join_records_the_new_sighting_but_a_waiting_fix_does_not(self):
        from sampo import eco, trials

        first, new = eco.capture_once(self.p, "one report", "FIX", "steer-recur", key="one", daily_fix=True)
        self.assertTrue(new)
        self.assertEqual(eco.capture_once(self.p, "waiting report", "FIX", "steer-recur", key="later",
                                          daily_fix=True), (None, False))
        joined, new = eco.capture_once(self.p, "rolling limit", "FIX", "steer-recur", key="two", one_per_day=True)
        self.assertEqual((joined.id, new), (first.id, False))
        self.assertEqual([e["data"]["key"] for e in c.ledger_events(self.p, ("trigger_seen",))],
                         [trials.key_hash("one"), trials.key_hash("two")])

    def test_sweep_counts_a_waiting_task_and_keeps_it_available_as_a_duplicate_target(self):
        from types import SimpleNamespace
        from sampo import cli, moonscale, steermeter as sm

        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "spent", "said": 1}))
        rows = [dict(id=cid, text="exporter column headers", surface="report", opened=i, state="open",
                     tasks=[], swept=None, said=1) for i, cid in enumerate(("K-BBBBBB", "K-CCCCCC"))]
        answers = [{"verdict": "task"}, {"verdict": "duplicate", "same_as": rows[0]["id"]}]
        with (mock.patch.object(cli, "resolve", return_value=self.p),
              mock.patch.object(cli, "out") as out, mock.patch.object(cn, "_refresh_state"),
              mock.patch.object(cn, "fold", return_value=rows),
              mock.patch.object(moonscale, "local_for", return_value={"name": "fixture"}),
              mock.patch.object(sm, "_remote_log", return_value=[]),
              mock.patch.object(sm, "_sweep_reply", side_effect=answers)):
            cn.cmd_concerns(SimpleNamespace(action="sweep", limit=2))
        _, got, text = out.call_args.args
        self.assertEqual([got[k] for k in ("asked", "task", "duplicate", "deferred", "left")], [2, 0, 1, 1, 1])
        self.assertIn("0 filed, 1 waiting for tomorrow", text)
        self.assertEqual([(r["concern"], r["verdict"]) for r in cn._events(self.p) if r["event"] == "sweep"],
                         [(rows[1]["id"], "duplicate")])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            self.assertEqual(sm._sweep_one(self.p, rows[0], {"verdict": "task"}, [], []), "task")
        self.assertEqual(self.fix_count(), 2)

    def test_deferred_unlinked_repeat_gets_its_fix(self):
        """T-15724: an unlinked concern said 18 times, turned away because another concern already holds today's one FIX
        slot, is kept as waiting and files its linked FIX on the next pass once the slot frees (the next local day).
        Failure case: a deferred concern dropped from the waiting set never files, and the second pass fails."""
        self.said_three("h", "why is the release late", "release")
        self.assertEqual(len(cn.act(self.p)), 1, "precondition: the other concern takes today's one slot")
        text = "why isn't the docs page live"
        for i in range(18):
            self.book(f"d{i}", text if i == 0 else f"{text} again {i}", stamp(90 - i), concern="docs page",
                      repeat_of=None if i == 0 else text)
        cid = cn.concern_id("sess-1", "d0")
        waiting = set()
        self.assertEqual([x for x in cn.act(self.p, deferred=waiting) if x["id"] == cid], [])
        self.assertIn(cid, waiting, "precondition: the slot turned the concern away and it is waiting")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):  # the next local day: the slot is free
            done = cn.act(self.p)
        filed = [x for x in done if x["id"] == cid]
        self.assertEqual([x["action"] for x in filed], ["captured"])
        self.assertIn(f"CONTEXT: {cid} reported again", self.brief(filed[0]["task"]).section("Raw request"))

    def test_deferred_ledger_reports_the_limit_that_a_repeat_burst_observed(self):
        ids = [self.said_three(tag, text, concern) for tag, text, concern in (
            ("a", "why is the push late", "push"), ("b", "release still absent", "release"),
            ("c", "where is my document", "documentation"), ("d", "missing chart", "chart"))]
        waiting = set()
        filed = cn.act(self.p, deferred=waiting)
        self.assertEqual(len(filed), 1)
        self.assertEqual(waiting, set(ids) - {filed[0]["id"]})
        event, = c.ledger_events(self.p, ("repeat_deferred",))
        self.assertEqual(event["data"], {"count": len(waiting), "cap": len(filed)})
        self.assertEqual(self.fix_count(), 1)

    def test_a_sweep_prepares_a_single_key_pattern_for_the_whole_duplicate_scan(self):
        from sampo import eco

        for i in range(3):
            eco.capture_once(self.p, f"unrelated filing {i}", "FIX", "discovered", new=True)
        item = {"id": "K-ABCDEF", "text": "another report", "said": 1}
        key = eco.re.escape("CONTEXT: K-ABCDEF swept:")
        with mock.patch.object(eco.re, "compile", wraps=eco.re.compile) as compile_pattern:
            self.assertIsNotNone(cn.sweep_task(self.p, item))
        patterns = [call.args[0] for call in compile_pattern.call_args_list
                    if call.args and isinstance(call.args[0], str) and key in call.args[0]]
        self.assertLessEqual(len(patterns), 1, "preparing a second matcher duplicates the key scan setup")

    def test_a_capture_waiting_for_the_write_lock_uses_the_new_local_date(self):
        from sampo import eco

        tomorrow = c.clock().astimezone().date() + datetime.timedelta(days=1)
        midnight = datetime.datetime.combine(tomorrow, datetime.time()).astimezone()
        before = (midnight - datetime.timedelta(minutes=1)).isoformat()
        after = (midnight + datetime.timedelta(minutes=1)).isoformat()
        lock = c.lock

        def crossing(path, **kw):
            if path == self.p.dir:
                os.environ["FOREMAN_NOW"] = after
            return lock(path, **kw)

        with mock.patch.dict(os.environ, {"FOREMAN_NOW": before}):
            self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "one report", "said": 1}))
            with mock.patch.object(c, "lock", crossing):
                b, new = eco.capture_once(self.p, "second report", "FIX", "steer-recur", key="two", daily_fix=True)
            self.assertTrue(new)
            self.assertEqual(c.parse_ts(b.meta["created"]).astimezone().date(), tomorrow)
            self.assertIsNone(cn.sweep_task(self.p, {"id": "K-B0B0B0", "text": "third report", "said": 1}))
            self.assertEqual(self.fix_count(), 2)

    def test_sweep_repeat_and_recurring_steers_share_one_slot_user_and_safety_do_not(self):
        from sampo import eco, steerrecur
        cid = self.said_three("a", "why isn't it pushed", "the work reaches GitHub")
        self.assertTrue(eco.capture_once(self.p, "repair the ticket", "FIX", "user")[1])
        other = {"id": "K-A0A0A0", "text": "unlinked report", "said": 1}
        tid = cn.sweep_task(self.p, other)
        self.assertIsNotNone(tid)
        self.assertEqual(cn.sweep_task(self.p, other), tid)
        self.assertEqual(cn.act(self.p), [])
        self.assertEqual([r["id"] for r in cn.repeated(self.p)], [cid])
        self.assertEqual(steerrecur.tick(self.p), [])
        self.assertEqual(self.fix_count(), 2)
        self.assertTrue(eco.capture_once(self.p, "user requests another fix", "FIX", "user")[1])
        self.assertTrue(eco.capture_once(self.p, "a breaker tripped", "FIX", "discovered", trigger="breaker",
                                         budget=False)[1])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            self.assertEqual([r["group"] for r in steerrecur.tick(self.p)], ["R7"])
            self.assertEqual(cn.act(self.p), [])
            self.assertIsNone(cn.sweep_task(self.p, dict(other, id="K-ABCDEF")))

    def test_interruption_after_first_save_cannot_create_a_second_fix(self):
        """The first durable copy must prove which concern and date spent the slot, even without a ledger event."""
        from sampo import cli, trials
        other = {"id": "K-A0A0A0", "text": "unlinked report", "said": 1}
        create = cli._create

        def interrupt(*args, **kwargs):
            create(*args, **kwargs)
            raise OSError("interrupted after first save")

        with mock.patch.object(cli, "_create", side_effect=interrupt), self.assertRaisesRegex(OSError, "interrupted"):
            cn.sweep_task(self.p, other)
        self.assertIsNone(cn.sweep_task(self.p, dict(other, id="K-ABCDEF")), "the first write spent today's slot")
        b, = c.load_briefs(self.p)
        self.assertEqual(cn.sweep_task(self.p, other), b.id)
        self.assertEqual(b.meta["trigger"], "concern")
        self.assertEqual(b.meta["capture_key"], trials.key_hash("capture:CONTEXT: K-A0A0A0 swept:"))
        self.assertNotIn("trigger_key", b.meta)

    def test_steering_capture_persists_identity_and_routing_in_one_write(self):
        from sampo import eco, trials
        key = "CONTEXT: steer-recur R7 2026-W47"
        with mock.patch.object(triggers, "lane_only", return_value=True), \
                mock.patch.object(c, "save_brief", wraps=c.save_brief) as save:
            b, new = eco.capture_once(self.p, "repair a missed check", "FIX", "steer-recur", key=key, daily_fix=True)
        self.assertTrue(new)
        self.assertEqual(save.call_count, 1)
        stored = c.find_brief(self.p, b.id)
        self.assertEqual(stored.meta["trigger_key"], trials.key_hash(key))
        self.assertEqual(stored.meta["capture_key"], trials.key_hash("capture:" + key))
        self.assertTrue(stored.meta["lane_only"])

    def test_a_concurrent_filer_after_the_snapshot_spends_the_slot_under_lock(self):
        from sampo import eco
        cid = self.said_three("a", "why isn't it pushed", "the work reaches GitHub")
        snapshot = eco._capture_snapshot

        def race(*args):
            seen = snapshot(*args)
            with mock.patch.object(eco, "_capture_snapshot", snapshot):
                self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "report", "said": 1}))
            return seen

        with mock.patch.object(eco, "_capture_snapshot", race):
            self.assertEqual(cn.act(self.p), [])
        self.assertEqual([r["id"] for r in cn.repeated(self.p)], [cid])
        self.assertEqual(self.fix_count(), 1)

    def test_local_midnight_replenishes_a_slot_even_after_an_archived_drop(self):
        # Two minutes pass. Both timestamps can be the same UTC date.
        tomorrow = c.clock().astimezone().date() + datetime.timedelta(days=1)
        midnight = datetime.datetime.combine(tomorrow, datetime.time()).astimezone()
        before = (midnight - datetime.timedelta(minutes=1)).isoformat()
        after = (midnight + datetime.timedelta(minutes=1)).isoformat()
        other = {"id": "K-ABCDEF", "text": "another report", "said": 1}
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": before}):
            tid = cn.sweep_task(self.p, dict(other, id="K-A0A0A0"))
            b = c.find_brief(self.p, tid)
            b.meta["status"] = "dropped"
            c.save_brief(self.p, b)
            dest = os.path.join(self.p.dir, "archive", "old")
            os.makedirs(dest)
            os.rename(b.path, os.path.join(dest, os.path.basename(b.path)))
            self.assertIsNone(cn.sweep_task(self.p, other))
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": after}):
            self.assertIsNotNone(cn.sweep_task(self.p, other))

    def test_one_repeat_filing_a_day(self):
        first = self.said_three("a", "why isn't it pushed", "the work reaches GitHub")
        second = self.said_three("b", "where is the release", "release", hours=(90, 40, 1))
        self.assertEqual(sorted(x["id"] for x in cn.repeated(self.p)), sorted([first, second]))
        self.assertEqual([(x["id"], x["action"]) for x in cn.act(self.p)], [(first, "captured")],
                         "the older concern is filed; the second waits for the day after")
        self.assertEqual(cn.act(self.p), [], "the same day: the second files no FIX")
        self.assertEqual([x["id"] for x in cn.repeated(self.p)], [second], "still due: no repeat event was written for it")
        self.assertEqual(self.fix_count(), 1)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):  # 25 hours on: past the next local midnight
            tomorrow = cn.act(self.p)
        self.assertEqual([(x["id"], x["action"]) for x in tomorrow], [(second, "captured")])
        self.assertEqual(self.fix_count(), 2)

    def closed_and_said_again(self, n, said_h):
        """A wish whose done task closed ten days ago and is archived, said again said_h hours ago: its id, and the prompt event
        the hook signed for those words."""
        words = f"wish number {n} still open"
        self.book(f"w{n}", f"wish number {n}", stamp(300), concern=f"subject {n}")
        cid = cn.concern_id("sess-1", f"w{n}")
        b = c.find_brief(self.p, self.linked_task(cid, closed_hours_ago=240, title=f"task {n}"))
        folder = os.path.join(self.p.dir, "archive", "2026-11")
        os.makedirs(folder, exist_ok=True)
        os.replace(b.path, os.path.join(folder, os.path.basename(b.path)))
        self.book(f"v{n}", words, stamp(said_h), concern=f"subject {n}", repeat_of=f"wish number {n}")
        return cid, {"event": "prompt", "ts": stamp(said_h), "session_id": "sess-1", "data": {"text": words, "headless": False}}

    def filed(self, prompts, checked=True, **kw):
        """act with these signed prompts of the user's own on record; checked: the hook looked at who typed them."""
        from sampo import hooks
        with mock.patch.object(c, "genuine_prompts", return_value=prompts), \
                mock.patch.object(hooks, "_could_be_quoted", return_value=checked):
            return [(x["id"], x["trigger"]) for x in cn.act(self.p, **kw)]

    def test_a_backlog_of_seven_files_one_and_lists_the_rest(self):  # the user's setting: one self-filed task a day
        from sampo import hooks, selfcheck
        got = [self.closed_and_said_again(n, 30 + n) for n in range(7)]
        with mock.patch.object(c, "genuine_prompts", return_value=[e for _, e in got]), \
                mock.patch.object(hooks, "_could_be_quoted", return_value=True):
            tick = cn.tick(self.p)
        self.assertEqual((len(tick["repeats"]), self.fix_count()), (1, 1))
        waiting = {cid for cid, _ in got} - {tick["repeats"][0]["id"]}
        self.assertEqual(set(tick["deferred"]), waiting)
        listed = {ln.split()[0]: ln for ln in self.fm("concerns").stdout.splitlines()}
        for cid in waiting:
            self.assertIn("its FIX waits for a day's slot", listed[cid])
        self.assertNotIn("waits for", listed[tick["repeats"][0]["id"]])
        said = str(selfcheck.asks_waiting(self.p, c.load_briefs(self.p), c.clock().timestamp()))
        self.assertIn("6 repeated wish(es) wait for a day's slot", said)
        self.assertIn(sorted(waiting)[0], said)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            self.assertEqual(len(cn.tick(self.p)["repeats"]), 1, "the next day the next one")

    def test_a_wish_answered_or_shown_while_it_waits_gets_no_fix_later(self):  # S-B2 review 3
        answered, shown, left = (self.closed_and_said_again(n, 30 + n)[0] for n in range(3))
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "spent", "said": 1}))
        self.assertEqual(cn.tick(self.p)["deferred"], sorted([answered, shown, left]))
        cn.answer(self.p, answered, "it went out with the release")
        open(os.path.join(self.repo, "proof.txt"), "w").close()
        cn.show(self.p, shown, "path:proof.txt")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            got = cn.tick(self.p)
        self.assertEqual(([x["id"] for x in got["repeats"]], got.get("deferred")), ([left], None))
        self.book("again", "wish number 0 is not done", stamp(-26), concern="subject 0", repeat_of="wish number 0")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-50)}):
            self.assertEqual([(x["id"], x["trigger"]) for x in cn.tick(self.p)["repeats"]], [(answered, "closed")], "said once more")

    def test_a_filing_that_failed_three_times_is_named_apart_from_the_wait_for_a_slot(self):  # S-B2 review 3
        from sampo import selfcheck
        broken, slow = (self.closed_and_said_again(n, 30 + n)[0] for n in range(2))

        def capture(p, r, last_pass=None):
            if r["id"] == broken:
                raise OSError("fixture")
            return None, "deferred"

        def told():
            listed = {ln.split()[0]: ln for ln in self.fm("concerns").stdout.splitlines()}
            return listed, str(selfcheck.asks_waiting(self.p, c.load_briefs(self.p), c.clock().timestamp()))
        with mock.patch.object(cn, "_capture", side_effect=capture):
            cn.tick(self.p)
            listed, said = told()
            self.assertNotIn("failed three times", listed[broken] + said, "it is tried again")
            for later in (-1, -2):
                with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(later)}):
                    cn.tick(self.p)
        listed, said = told()
        self.assertIn("filing failed three times, do it by hand", listed[broken])
        self.assertNotIn("waits for", listed[broken])
        self.assertIn("its FIX waits for a day's slot", listed[slow])
        self.assertNotIn("failed", listed[slow])
        self.assertIn(f"get a FIX: {slow} → do one now", said)
        self.assertIn(f"1 repeated wish(es) got no FIX, filing failed three times, do it by hand: {broken}", said)
        got = {x["id"]: (x["waits"], x["filing_failed"]) for x in json.loads(self.fm("concerns", "--json").stdout)["concerns"]}
        self.assertEqual((got[broken], got[slow]), ((False, True), (True, False)))

    def test_a_wish_said_again_today_after_its_task_closed_is_filed_past_the_slot_and_spends_none(self):
        cid, prompt = self.closed_and_said_again(1, 2)
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "spent", "said": 1}))
        self.assertEqual(self.filed([prompt]), [(cid, "closed")])
        self.assertEqual(self.filed([prompt]), [], "once")

    def test_a_wish_filed_past_the_slot_leaves_it_to_the_machine(self):
        self.assertEqual(len(self.filed([self.closed_and_said_again(1, 2)[1]])), 1)
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "a sweep's find", "said": 1}))

    def test_only_the_users_words_since_the_last_pass_go_past_the_slot(self):
        cid, prompt = self.closed_and_said_again(1, 30)
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "spent", "said": 1}))
        now = c.clock().timestamp()
        late = now - 40 * 3600  # no pass for forty hours: what was said meanwhile is new
        self.assertEqual(self.filed([prompt]), [], "said thirty hours ago: old backlog")
        self.assertEqual(self.filed([prompt], last_pass=now - 60), [], "a pass has seen it")
        self.assertEqual(self.filed([], last_pass=late), [], "no signed prompt: an agent or a schedule can have typed it")
        self.assertEqual(self.filed([prompt], checked=False, last_pass=late), [], "nobody looked at who typed it")
        self.assertEqual(self.filed([dict(prompt, session_id="sess-2")], last_pass=late), [], "said in another session")
        self.assertEqual(self.filed([dict(prompt, data={"text": "something else"})], last_pass=late), [])
        self.assertEqual(self.filed([dict(prompt, ts=stamp(200))], last_pass=late), [], "the same words of last week")
        self.assertEqual(self.filed([prompt], last_pass=late), [(cid, "closed")])

    def test_one_repeat_filing_a_day_the_wait_is_a_tick_deadline(self):
        """The waiting concern does not make every pass fold the ledger: the quiet stamp is due at the next local
        midnight, so the tick reads it again then and not before."""
        first = self.said_three("a", "why isn't it pushed", "the work reaches GitHub")
        second = self.said_three("b", "where is the release", "release", hours=(90, 40, 1))
        got = cn.tick(self.p)
        self.assertEqual([x["id"] for x in got["repeats"]], [first])
        self.assertEqual(got.get("deferred"), [second])
        tomorrow = datetime.datetime.now().astimezone().date() + datetime.timedelta(days=1)
        due = datetime.datetime.combine(tomorrow, datetime.time()).astimezone().timestamp()
        with open(os.path.join(self.p.dir, "concerns.tick"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["due"], due)
        with mock.patch.object(cn, "fold", side_effect=AssertionError("folded")):
            quiet = cn.tick(self.p)
        self.assertEqual(quiet["repeats"], [], "the same day: a quiet tick does not fold the ledger")
        self.assertEqual(quiet.get("deferred"), [second],
                         "still the repeat pass's: steerrecur must not file a meta-task for the waiting concern")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            self.assertEqual([x["id"] for x in cn.tick(self.p)["repeats"]], [second], "the next day: the wait ends")

    def test_one_repeat_filing_a_day_reopen_is_not_limited(self):
        """A recent close is still reopened on a day a FIX was already filed: only new filings wait."""
        first = self.said_three("a", "why isn't it pushed", "the work reaches GitHub")
        cid = self.said_three("b", "where is the release", "release", hours=(90, 40, 1))
        tid = self.linked_task(cid, closed_hours_ago=10)
        self.book("b4", "still no release", stamp(0.5), concern="release", repeat_of="where is the release still")
        got = cn.act(self.p)
        self.assertEqual([(x["id"], x["action"]) for x in got], [(first, "captured"), (cid, "reopened")])
        self.assertEqual(got[1]["task"], tid)

    def test_midline_and_longer_keys_do_not_bypass_a_spent_slot(self):
        from sampo import eco
        cid = self.said_three("a", "where is the release", "release")
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-ABCDEF", "text": "another report", "said": 1}))
        key = f"CONTEXT: {cid} reported again"
        for raw in (f"see {key} here", key + "2", key + "_x"):
            b, _ = eco.capture_once(self.p, "quoted report\n" + raw, "FIX", "discovered", new=True,
                                    key="unrelated " + raw)
            b.meta["status"] = "dropped"
            c.save_brief(self.p, b)
        self.assertEqual(cn.act(self.p), [])
        self.assertEqual([r["id"] for r in cn.repeated(self.p)], [cid])
        self.assertEqual(self.fix_count(), 4, "no false join and no extra filing")

    def test_a_different_capture_key_is_not_reopened_by_a_quoted_repeat_line(self):
        from sampo import eco
        cid = self.said_three("a", "where is the release", "release")
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-ABCDEF", "text": "another report", "said": 1}))
        raw = f"quoted report\nCONTEXT: {cid} reported again on Tuesday"
        other, _ = eco.capture_once(self.p, raw, "FIX", "discovered", key="another capture", new=True)
        other.meta["status"] = "dropped"
        c.save_brief(self.p, other)
        self.assertEqual(cn.act(self.p), [])
        self.assertEqual(c.find_brief(self.p, other.id).status, "dropped")
        self.assertEqual([r["id"] for r in cn.repeated(self.p)], [cid])

    def archived_match(self, legacy):
        from sampo import eco
        cid = self.said_three("a", "where is the release", "release")
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-ABCDEF", "text": "another report", "said": 1}))
        key = f"CONTEXT: {cid} reported again"
        raw = "old filing\n" + key + " on Tuesday" if legacy else "edited, only its hash remains"
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(240)}):
            b, _ = eco.capture_once(self.p, raw, "FIX", "discovered", key=key, trigger="concern", new=True)
            if legacy:
                b.meta.pop("capture_key")
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
            dest = os.path.join(self.p.dir, "archive", "older")
            os.makedirs(dest)
            os.rename(b.path, os.path.join(dest, os.path.basename(b.path)))
        self.assertIsNone(c.find_brief(self.p, b.id))
        got = cn.act(self.p)
        self.assertEqual([(x["id"], x["action"], x["task"]) for x in got], [(cid, "reopened", b.id)])
        self.assertIsNotNone(c.find_brief(self.p, b.id), "a reopened task must be visible to the queue")
        self.assertEqual(c.find_brief(self.p, b.id).status, "planned")
        self.assertNotIn(b.id, c.archived_ids(self.p))
        self.assertEqual(self.fix_count(), 2)
        self.assertEqual(cn.act(self.p), [])

    def test_stored_capture_keys_need_no_legacy_pattern(self):
        from sampo import eco

        key = "sameCaptureOnEverySweep"
        first, new = eco.capture_once(self.p, "first report", "FIX", "steer-recur", key=key, daily_fix=True)
        self.assertTrue(new)
        with mock.patch.object(eco.re, "compile", wraps=eco.re.compile) as compile_re:
            again, new = eco.capture_once(self.p, "later report", "FIX", "steer-recur", key=key, daily_fix=True)
        self.assertEqual((again.id, new), (first.id, False))
        self.assertFalse(any(key in str(call.args[0]) for call in compile_re.call_args_list))

    def test_legacy_archived_key_line_reopens_on_a_full_day(self):
        self.archived_match(legacy=True)

    def test_archived_capture_hash_reopens_on_a_full_day(self):
        self.archived_match(legacy=False)

    def test_deferred_idle_fix_does_not_spend_the_slot_on_an_owned_capture(self):
        older = self.said_three("a", "where is the release", "release")
        idle = self.said_three("b", "fix the crash", "the crash persists", hours=(96, 40, 1))
        tid = self.linked_task(idle, title="app startup")
        host = self.linked_task("K-FFAA11", title="other batch")
        b = c.find_brief(self.p, tid)
        b.meta.update(created=stamp(50), batched_in=host)
        c.save_brief(self.p, b)
        self.assertEqual([(r["id"], r["trigger"]) for r in cn.repeated(self.p)], [(older, "said"), (idle, "idle")])
        got = cn.tick(self.p)
        self.assertEqual([r["id"] for r in got["repeats"]], [older])
        self.assertEqual(got["deferred"], [idle])
        self.assertNotIn("still captured and untouched", c.find_brief(self.p, tid).section("Log"))
        owner = c.find_brief(self.p, host)
        owner.meta["status"] = "done"
        c.save_brief(self.p, owner)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            due = cn.tick(self.p)
            self.assertEqual([r["id"] for r in due["repeats"]], [idle])
            self.assertEqual(c.find_brief(self.p, due["repeats"][0]["task"]).priority, "urgent")
            self.assertFalse(cn.tick(self.p)["repeats"])

    def test_deferred_idle_fix_waits_for_dependencies_and_rechecks_the_current_owner(self):
        idle = self.said_three("b", "fix the crash", "the crash persists", hours=(96, 40, 1))
        tid = self.linked_task(idle, title="app startup")
        dep = self.linked_task("K-FFAA11", title="reproducer")
        b = c.find_brief(self.p, tid)
        b.meta.update(created=stamp(50), depends_on=[dep])
        c.save_brief(self.p, b)
        deferred = set()
        self.assertEqual(cn.act(self.p, deferred=deferred), [])
        self.assertEqual(deferred, {idle})
        b.meta.update(depends_on=[])
        c.save_brief(self.p, b)
        snapshot = c.load_briefs(self.p)
        for fields in ({"builder": stamp(1)}, {"lead_claim": "lead"}, {"lane": self.tmp}):
            with self.subTest(field=next(iter(fields))):
                fresh = c.find_brief(self.p, tid)
                fresh.meta.update(fields)
                c.save_brief(self.p, fresh)
                deferred.clear()
                self.assertEqual(cn.act(self.p, briefs=snapshot, deferred=deferred), [])
                self.assertEqual(deferred, {idle})
                self.assertEqual(c.find_brief(self.p, tid).meta.get(next(iter(fields))), next(iter(fields.values())))
                fresh.meta.pop(next(iter(fields)))
                c.save_brief(self.p, fresh)
        self.assertEqual([x["id"] for x in cn.act(self.p)], [idle])

    def idle_linked_after_a_spent_slot(self, title="app startup"):
        """Today's one FIX is spent on another concern; then concern b, said over an idle linked task (captured, created
        40 h ago), is repeated. Its id, and the linked task's id."""
        first = self.said_three("a", "why isn't it pushed", "the work reaches GitHub")
        self.assertEqual([(x["id"], x["action"]) for x in cn.act(self.p)], [(first, "captured")])
        idle = self.said_three("b", "fix the crash", "the crash persists", hours=(96, 40, 1))
        tid = self.linked_task(idle, title=title, kind="FIX")  # the FIX the repeat linked, captured and never started
        b = c.find_brief(self.p, tid)
        b.meta["created"] = stamp(40)
        c.save_brief(self.p, b)
        self.assertEqual([(x["id"], x["trigger"]) for x in cn.repeated(self.p)], [(idle, "idle")])
        return idle, tid

    def test_an_idle_linked_task_is_prodded_in_the_same_pass_when_todays_fix_slot_is_spent(self):  # T-15626 (K-7B3B89)
        idle, tid = self.idle_linked_after_a_spent_slot()
        before, deferred = self.fix_count(), set()
        got = cn.act(self.p, deferred=deferred)
        self.assertEqual([(x["id"], x["task"], x["action"]) for x in got], [(idle, tid, "prodded")],
                         "the idle task is the FIX for this report: prodded now, not left for a later day")
        self.assertEqual(deferred, set())
        self.assertEqual(self.brief(tid).priority, "urgent")
        self.assertEqual(self.brief(tid).status, "captured", "prodded, not started")
        self.assertEqual(self.fix_count(), before, "no new FIX is filed while the slot is spent: the linked one is prodded")
        self.assertEqual([e["action"] for e in cn._events(self.p) if e["event"] == "repeat"], ["captured", "prodded"])
        self.assertIn(idle, self.brief(tid).section("Log"))
        self.assertEqual(cn.act(self.p), [], "once per saying")

    def test_a_held_idle_task_is_logged_once_and_not_reprioritised_when_the_slot_is_spent(self):  # T-15626
        idle, tid = self.idle_linked_after_a_spent_slot()
        b = self.brief(tid)
        b.meta.update(lead_claim="lead")  # held by the lead: not free to start, so no FIX and no reprioritising
        c.save_brief(self.p, b)
        deferred = set()
        self.assertEqual(cn.act(self.p, deferred=deferred), [])
        self.assertEqual(deferred, {idle}, "it still waits for a day's slot")
        self.assertNotEqual(self.brief(tid).priority, "urgent")
        self.assertEqual(self.brief(tid).section("Log").count(f"({idle})"), 1, "the report is named once in its log")
        self.assertEqual(cn.act(self.p, deferred=set()), [])
        self.assertEqual(self.brief(tid).section("Log").count(f"({idle})"), 1, "a repeat pass names it no second time")

    def test_an_idle_linked_fix_is_prodded_not_duplicated_when_todays_slot_is_free(self):  # T-15626 (K-7B3B89)
        idle = self.said_three("b", "fix the crash", "the crash persists", hours=(96, 40, 1))
        tid = self.linked_task(idle, title="app startup", kind="FIX")  # the linked FIX, captured and never started
        b = c.find_brief(self.p, tid)
        b.meta["created"] = stamp(40)
        c.save_brief(self.p, b)
        before = self.fix_count()
        got = cn.act(self.p)
        self.assertEqual([(x["id"], x["task"], x["action"]) for x in got], [(idle, tid, "prodded")],
                         "the criterion: the linked FIX itself is prodded in this pass")
        self.assertEqual(self.fix_count(), before, "no duplicate FIX is filed beside the idle one")
        self.assertEqual(self.brief(tid).priority, "urgent")
        self.assertEqual(self.brief(tid).status, "captured", "prodded, not started")

    def test_a_failed_prod_of_the_idle_fix_files_no_duplicate_and_is_retried_next_pass(self):  # T-15626 failure case
        idle = self.said_three("b", "fix the crash", "the crash persists", hours=(96, 40, 1))
        tid = self.linked_task(idle, title="app startup", kind="FIX")
        b = c.find_brief(self.p, tid)
        b.meta["created"] = stamp(40)
        c.save_brief(self.p, b)
        before, deferred = self.fix_count(), set()
        wake = []
        with mock.patch.object(cn, "_prod_linked_fix", return_value=False):
            self.assertEqual(cn.act(self.p, deferred=deferred, wake=wake), [])
        self.assertEqual(deferred, {idle}, "the prod did not land: the report waits for the next pass")
        self.assertTrue(any(at <= c.clock().timestamp() + 60 for at in wake),
                        "a changed link is retried within a minute, as a raise or a reopen is, not at midnight")
        self.assertEqual(self.fix_count(), before, "no duplicate FIX beside the linked one")
        self.assertNotEqual(self.brief(tid).priority, "urgent")
        got = cn.act(self.p, deferred=set())
        self.assertEqual([(x["id"], x["task"], x["action"]) for x in got], [(idle, tid, "prodded")])
        self.assertEqual(self.brief(tid).priority, "urgent")

    def test_an_idle_fix_held_by_a_stopped_batch_still_gets_a_fix_that_can_run(self):  # T-15626
        idle = self.said_three("b", "fix the crash", "the crash persists", hours=(96, 40, 1))
        tid = self.linked_task(idle, title="app startup", kind="FIX")
        host = json.loads(self.fm("capture", "batch host", "--type", "FEATURE", "--tier", "M", "--json").stdout)["id"]
        h = c.find_brief(self.p, host)
        h.meta["status"] = "blocked"
        c.save_brief(self.p, h)
        b = c.find_brief(self.p, tid)
        b.meta.update(created=stamp(40), batched_in=host)
        c.save_brief(self.p, b)
        before = self.fix_count()
        got = cn.act(self.p)
        self.assertEqual([(x["id"], x["action"]) for x in got], [(idle, "captured")],
                         "urgent on a member of a stopped batch starts nothing: a FIX of its own is filed")
        self.assertNotEqual(got[0]["task"], tid)
        self.assertEqual(self.fix_count(), before + 1)
        self.assertEqual(self.brief(got[0]["task"]).priority, "urgent")

    def test_unreadable_idle_owner_cannot_spend_the_slot_or_block_another_filing(self):
        first = self.said_three("a", "fix the crash", "the crash persists")
        later = self.said_three("b", "where is the release", "release", hours=(96, 40, 1))
        tid = self.linked_task(first, title="app startup")
        task = c.find_brief(self.p, tid)
        task.meta["created"] = stamp(50)
        c.save_brief(self.p, task)
        check, log = c.intake_assigned, c.log_event

        def unreadable(b):
            if b.id == tid:
                raise ValueError("bad owner")
            return check(b)

        def unavailable(p, event, *args, **kwargs):
            if event == "repeat_failed":
                raise OSError("unavailable")
            return log(p, event, *args, **kwargs)

        with mock.patch.object(c, "intake_assigned", side_effect=unreadable), \
                mock.patch.object(c, "log_event", side_effect=unavailable):
            got = cn.tick(self.p)
        self.assertEqual([r["id"] for r in got["repeats"]], [later])
        self.assertEqual(got["deferred"], [first])
        self.assertEqual(self.fix_count(), 1)
        self.assertEqual([r["id"] for r in cn.repeated(self.p)], [first])
        with open(os.path.join(self.p.dir, "concerns.tick"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["failures"][first]["error"], "ValueError")

    def test_deferred_idle_fix_goes_before_an_older_said_only_concern(self):
        older = self.said_three("a", "where is the release", "release")
        idle = self.said_three("b", "fix the crash", "the crash persists", hours=(96, 40, 1))
        tid = self.linked_task(idle, title="app startup")
        b = c.find_brief(self.p, tid)
        b.meta["created"] = stamp(50)
        c.save_brief(self.p, b)
        self.assertEqual([(r["id"], r["trigger"]) for r in cn.repeated(self.p)], [(older, "said"), (idle, "idle")])
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-ABCDEF", "text": "another report", "said": 1}))
        self.assertCountEqual(cn.tick(self.p)["deferred"], [older, idle])
        self.assertEqual([x for x in cn._events(self.p) if x["event"] == "repeat"], [])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            got = cn.tick(self.p)
            self.assertEqual([r["id"] for r in got["repeats"]], [idle])
            self.assertEqual(got["deferred"], [older])
            fix = c.find_brief(self.p, got["repeats"][0]["task"])
            self.assertEqual(fix.priority, "urgent")
            self.assertIn(fix.id, c.find_brief(self.p, tid).section("Log"))
            self.assertEqual(cn.tick(self.p)["repeats"], [])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-50)}):
            self.assertEqual([r["id"] for r in cn.tick(self.p)["repeats"]], [older])

    def test_archived_key_never_overwrites_a_different_live_brief_with_the_same_id(self):
        from sampo import eco
        cid = self.said_three("a", "where is the release", "release")
        key = f"CONTEXT: {cid} reported again"
        b, _ = eco.capture_once(self.p, "edited request", "FIX", "discovered", key=key)
        dest = os.path.join(self.p.dir, "archive", "older")
        os.makedirs(dest)
        os.rename(b.path, os.path.join(dest, os.path.basename(b.path)))
        b.meta.pop("capture_key")
        b.meta["status"] = "active"
        c.save_brief(self.p, b)
        with self.assertRaises(c.PolicyError):
            cn.act(self.p)
        self.assertEqual(c.find_brief(self.p, b.id).status, "active")
        self.assertIn(b.id, c.archived_ids(self.p))
        self.assertEqual([r["id"] for r in cn.repeated(self.p)], [cid])
