"""T-12175: commitments are kept, not captured. A turn-ending reply's promises (its closing Next: line and first-person
future sentences) become ledger rows, each bound to the task or job it names; the Stop hook asks once for a binding when
there is none; an open row past its deadline is broken and sampo next takes its task first; a FIX or PERF close with a
metric is measured again a day later and reopened when the number did not move. No test calls a model."""
import glob
import json
import os
import subprocess
import tempfile
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase

from test_hooks import parse

from sampo import concerns as cn
from sampo import core as c

T0 = "2026-12-09T10:00:00Z"


class DoneLog(unittest.TestCase):
    def test_the_done_log_pattern_is_built_on_first_use_and_still_matches_a_close_line(self):  # T-13007
        import re
        from sampo import commitments
        self.assertFalse(isinstance(commitments._DONE_LOG, re.Pattern))  # the lazy wrapper: nothing compiled at import
        self.assertIsNotNone(commitments._DONE_LOG.match("- T-1 done in HOST"))
        self.assertIsNone(commitments._DONE_LOG.match("- T-1 started"))


class Commitments(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("drive", "off")
        self.p = c.find_project(self.repo)

    def stop(self, msg, sid="sess-c", active=False, now=T0):
        proc = self.hook("Stop", {"stop_hook_active": active, "last_assistant_message": msg, "session_id": sid},
                         env={"FOREMAN_NOW": now})
        return parse(proc) or {}

    def blocked(self, msg, sid="sess-c", active=False, now=T0):
        out = self.stop(msg, sid=sid, active=active, now=now)
        return out.get("decision") == "block" and out.get("reason", "") or ""

    def task(self, title="fix the parser", focus=False):
        args = ["task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "tests pass :: true", "--step", "s",
                "--json"] + (["--focus"] if focus else [])
        return json.loads(self.fm(*args).stdout)["id"]

    def rows(self):
        out = []
        for f in glob.glob(os.path.join(self.home, "**", "commitments.jsonl"), recursive=True):
            with open(f, encoding="utf-8") as fh:
                out += [json.loads(line) for line in fh if line.strip()]
        return out

    def commitments(self, now=T0, *extra):
        return json.loads(self.fm("commitments", *extra, "--json", env={"FOREMAN_NOW": now}).stdout)

    def test_a_future_sentence_becomes_a_row_bound_to_the_task_it_names(self):
        tid = self.task()
        self.stop(f"Fixed the parser. I'll rerun {tid} after the review.")
        rows = [r for r in self.rows() if r.get("event") == "commitment"]
        self.assertEqual(len(rows), 1, rows)
        self.assertEqual(rows[0]["task"], tid)
        self.assertEqual(rows[0]["status"], "open")
        self.assertEqual(rows[0]["session"], "sess-c")

    def test_the_closing_next_line_is_a_commitment_too(self):
        tid = self.task()
        self.stop(f"Scored the fixtures.\n\nNext: finish {tid} once the suite is green")
        rows = [r for r in self.rows() if r.get("event") == "commitment"]
        self.assertEqual([r["task"] for r in rows], [tid])

    def test_a_next_line_followed_by_status_lines_or_blank_lines_still_records_the_promise(self):  # round 3 (b)
        tid = self.task()
        self.stop(f"Fixed the parser.\n\nNext: finish {tid} once the suite is green\n⚠ Needs you: the schema answer",
                  sid="s-warn")
        self.stop(f"Fixed the parser.\n\nNext: finish {tid} once the suite is green\n\n\n", sid="s-blank")
        self.stop(f"Fixed the parser.\n\nNext: finish {tid} once the suite is green\n✓ tests → pass\n⚑ Captured T-9\n"
                  "◆ Decided: keep it", sid="s-status")
        rows = [r for r in self.rows() if r.get("event") == "commitment"]
        self.assertEqual(sorted(r["task"] for r in rows), [tid, tid, tid], rows)

    def test_a_next_line_that_names_an_unregistered_job_is_refused_and_says_how_to_register_it(self):  # T-12175
        reason = self.blocked("Done.\n\nNext: check agent-7f3k when it reports")
        self.assertIn("sampo jobs add NAME --why WHY", reason)
        rows = [r for r in self.rows() if r.get("event") == "commitment"]
        self.assertTrue(rows)
        self.assertTrue(all("job" not in r and r.get("task") is None for r in rows), rows)

    def _job_end(self, jid, result, at):
        from sampo import jobsreg
        with mock.patch.object(jobsreg.time, "time", return_value=c.parse_ts(at).timestamp()):
            jobsreg.end(self.p, jid, result)

    def test_a_registered_running_job_binds_without_a_block_and_exit_0_keeps_the_promise(self):  # T-12175
        from sampo import jobsreg
        jid = jobsreg.add(self.p, "agent-7f3k", "watch the build")["id"]
        self.assertEqual(self.blocked("Fixed. I'll check agent-7f3k when it reports.", sid="s-job-ok"), "")
        rows = [r for r in self.rows() if r.get("event") == "commitment"]
        self.assertEqual([r.get("job") for r in rows], [jid], rows)
        self.assertEqual([r["status"] for r in self.commitments(now="2026-12-09T10:20:00Z")["commitments"]], ["open"])
        self._job_end(jid, "exit 0", "2026-12-09T10:10:00Z")
        got = self.commitments(now="2026-12-09T10:30:00Z")
        self.assertEqual([r["status"] for r in got["commitments"]], ["kept"], got)

    def test_a_registered_job_that_fails_breaks_the_promise_and_an_unknown_name_still_blocks(self):  # T-12175
        from sampo import jobsreg
        jid = jobsreg.add(self.p, "agent-7f3k", "watch the build")["id"]
        self.assertEqual(self.blocked("Fixed. I'll check agent-7f3k when it reports.", sid="s-job-bad"), "")
        self.assertIn("sampo jobs add", self.blocked("Done.\n\nNext: check agent-9z9z when it reports", sid="s-unknown"))
        self._job_end(jid, "exit 1", "2026-12-09T10:10:00Z")
        got = self.commitments(now="2026-12-09T10:30:00Z")
        self.assertEqual([(r["status"], r["why"]) for r in got["commitments"] if "agent-7f3k" in r["text"]],
                         [("broken", "job agent-7f3k ended exit 1")], got)

    def test_a_job_that_is_gone_waits_for_its_end_record_before_the_promise_is_judged(self):  # T-12175: settles on ended only
        from sampo import jobsreg
        sleeper = subprocess.Popen(["sleep", "30"])
        self.addCleanup(lambda: sleeper.poll() is None and sleeper.kill())
        jid = jobsreg.add(self.p, "agent-7f3k", "watch the build", pid=sleeper.pid)["id"]
        self.assertEqual(self.blocked("Fixed. I'll check agent-7f3k when it reports.", sid="s-job-gone"), "")
        sleeper.kill()  # the process is gone with no end record: not yet a broken promise
        sleeper.wait()
        self.assertEqual([r["status"] for r in self.commitments(now="2026-12-09T10:20:00Z")["commitments"]], ["open"])
        self._job_end(jid, "exit 0", "2026-12-09T10:10:00Z")
        got = self.commitments(now="2026-12-09T10:30:00Z")
        self.assertEqual([r["status"] for r in got["commitments"]], ["kept"], got)

    def test_a_promise_naming_job_dash_id_binds_the_registered_job(self):  # T-12175: registered ids are bare hex
        from sampo import commitments
        jobs = [{"id": "a1b2c3", "name": "watch", "state": "running"}]
        self.assertEqual(commitments.bind_job("I'll report when job-a1b2c3 ends", jobs), "a1b2c3")
        self.assertIsNone(commitments.bind_job("I'll report when job-a1b2c3 ends", [dict(jobs[0], state="ended")]))

    def test_an_unbound_commitment_blocks_the_stop_once_and_never_twice_for_the_same_text(self):
        msg = "Fixed. I'll rerun the flaky date test later."
        reason = self.blocked(msg)
        self.assertIn("Bind", reason)
        self.assertIn("--ac", reason)  # the way out: a task with criteria, or the running job by name
        self.assertEqual(self.blocked(msg), "")
        self.assertEqual(self.blocked(msg), "")

    def test_a_stop_hook_that_is_already_active_never_blocks_but_still_records(self):  # edge: a reply after a block is kept
        self.assertEqual(self.blocked("Fixed. I'll rerun the flaky date test later.", active=True), "")
        self.assertEqual([r["text"] for r in self.rows() if r.get("event") == "commitment"],
                         ["I'll rerun the flaky date test later"])

    def test_offers_conditionals_questions_and_code_blocks_are_no_commitment(self):
        for msg in ("If you want, I'll also add a test for the empty case.",
                    "Happy to help: I would also check the date parser next time.",
                    "Fixed. I'll ask before touching the schema.",
                    "Fixed.\n```\nI'll rerun it later\n```",
                    "Fixed. I'll note that the API is slow.",
                    "Gates running; I'll commit when the gates pass.",  # T-2032: a claim still to come, on a gate
                    "Answered.\n\nNext: nothing",
                    "Answered.\n\nNext: waiting on the user's answer about the schema"):
            self.assertEqual(self.blocked(msg, sid=f"s-{len(msg)}"), "", msg)
        self.assertEqual([r for r in self.rows() if r.get("event") == "commitment"], [], "no row for any of them")

    def test_the_deadline_is_two_hours_unless_the_text_names_a_time(self):
        self.stop("Fixed. I'll look at the logs later.", now=T0)
        self.stop("Fixed. I'll rerun the suite in 45 minutes.", sid="s2", now=T0)
        by_text = {r["text"]: r for r in self.rows() if r.get("event") == "commitment"}
        later = next(r for t, r in by_text.items() if "logs" in t)
        named = next(r for t, r in by_text.items() if "suite" in t)
        self.assertEqual(later["deadline"], "2026-12-09T12:00:00Z")
        self.assertEqual(named["deadline"], "2026-12-09T10:45:00Z")

    def test_a_deadline_by_a_clock_time_is_that_time_and_a_past_one_is_the_next_day(self):  # review: the untested branch
        from sampo import commitments
        created = c.parse_ts(T0)
        self.assertEqual(commitments.deadline("I'll finish it by 14:30 UTC", created), "2026-12-09T14:30:00Z")
        self.assertEqual(commitments.deadline("I'll finish it by 09:00 UTC", created), "2026-12-10T09:00:00Z")

    def test_a_named_time_past_a_day_is_clamped_to_a_day(self):  # review: MAX_S has no test
        from sampo import commitments
        self.assertEqual(commitments.deadline("I'll finish it in 90 hours", c.parse_ts(T0)), "2026-12-10T10:00:00Z")

    def mark_done(self, b, at, text="done"):
        """Closes b the way the close does: its Log line carries the close's time, and the save stamps 'updated' at at."""
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": at}):
            b.append_log(text, ts=at, close=True)
            b.meta["status"] = "done"
            c.save_brief(self.p, b)

    def test_a_genuine_close_before_its_deadline_survives_a_later_edit(self):
        from sampo import commitments
        tid = self.task()
        self.stop(f"Fixed. I'll finish {tid} next.")
        self.mark_done(c.find_brief(self.p, tid), "2026-12-09T10:10:00Z")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T13:00:00Z"}):
            c.save_brief(self.p, c.find_brief(self.p, tid))
            rows = commitments.settle(self.p, c.load_briefs(self.p))
        self.assertEqual([r["status"] for r in rows], ["kept"])

    def test_a_bound_task_done_before_the_deadline_is_kept(self):
        tid = self.task()
        self.stop(f"Fixed. I'll finish {tid} next.")
        self.mark_done(c.find_brief(self.p, tid), "2026-12-09T10:10:00Z")
        got = self.commitments(now="2026-12-09T10:30:00Z")
        self.assertEqual([r["status"] for r in got["commitments"]], ["kept"], got)

    def test_an_open_commitment_past_its_deadline_is_broken(self):
        tid = self.task()
        self.stop(f"Fixed. I'll finish {tid} next.")
        got = self.commitments(now="2026-12-09T13:00:00Z")
        self.assertEqual([r["status"] for r in got["commitments"]], ["broken"], got)
        self.assertEqual(got["counts"]["broken"], 1)

    def test_a_broken_commitments_task_is_the_first_line_of_sampo_next(self):
        first = self.task("first queued")
        promised = self.task("the promised one")
        self.stop(f"Fixed. I'll finish {promised} next.")
        self.assertEqual(json.loads(self.fm("next", "--json", env={"FOREMAN_NOW": T0}).stdout)["task"], first)
        got = json.loads(self.fm("next", "--json", env={"FOREMAN_NOW": "2026-12-09T13:00:00Z"}).stdout)
        self.assertEqual(got["task"], promised, got)
        self.assertTrue(got["concern"]["id"].startswith("C-"), got)

    def test_the_runner_takes_the_bound_task_before_other_queued_work(self):
        first = self.task("first queued")
        promised = self.task("the promised one")
        self.stop(f"Fixed. I'll finish {promised} next.")
        from sampo import commitments
        briefs = c.load_briefs(self.p)
        links = commitments.due_links(self.p, briefs, now=c.clock().replace(year=2026, month=12, day=9, hour=13))
        self.assertIn(promised, links)
        self.assertEqual(c.order_queue(briefs, concerns=links)[0][0].id, promised)
        self.assertNotEqual(c.order_queue(briefs)[0][0].id, promised)
        self.assertIn(first, [b.id for b in c.order_queue(briefs)[0]])

    def test_status_counts_the_kept_and_broken_commitments_of_seven_days(self):
        kept, broke = self.task("kept one"), self.task("broken one")
        self.stop(f"Fixed. I'll finish {kept} next.", sid="s-kept")
        self.stop(f"Fixed. I'll finish {broke} next.", sid="s-broke")
        self.mark_done(c.find_brief(self.p, kept), "2026-12-09T10:10:00Z")
        self.commitments(now="2026-12-09T10:30:00Z")
        self.commitments(now="2026-12-09T13:00:00Z")
        line = [ln for ln in self.fm("status", env={"FOREMAN_NOW": "2026-12-09T13:00:00Z"}).stdout.splitlines()
                if ln.startswith("commitments 7 d:")]
        self.assertEqual(line, ["commitments 7 d: 1 kept, 1 broken, 0 open"])

    def test_a_job_exit_event_keeps_no_promise_because_no_job_binding_exists(self):  # T-12239
        self.stop("Fixed. I'll check agent-7f3k when it reports.")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T10:20:00Z"}):
            c.log_event(self.p, "job_exit", data={"job": "agent-7f3k", "ok": True})
        got = self.commitments(now="2026-12-09T10:30:00Z")
        self.assertEqual([r["status"] for r in got["commitments"]], ["open"], got)

    def test_a_job_with_no_recorded_exit_expires_to_broken(self):  # a self-report is no source: no exit, no kept
        self.stop("Fixed. I'll check agent-7f3k when it reports.")
        got = self.commitments(now="2026-12-09T13:00:00Z")
        self.assertEqual([r["status"] for r in got["commitments"]], ["broken"], got)

    def test_the_job_self_report_verb_is_gone(self):
        self.stop("Fixed. I'll check agent-7f3k when it reports.")
        got = self.fm("commitments", "job", "agent-7f3k", "--green", check=False)
        self.assertNotEqual(got.returncode, 0, got.stdout)
        self.assertEqual(self.commitments(now="2026-12-09T13:00:00Z")["counts"]["kept"], 0)

    def test_two_texts_that_collide_on_the_id_are_both_kept(self):  # a 24-bit id collision never drops a promise
        from sampo import commitments
        sid, a, b = "sess-c", "I'll rerun the flaky date test later", "I'll rerun the parser test later"
        commitments._append(self.p, {"event": "commitment", "id": commitments._cid(sid, b, {}), "text": a,
                                     "session": sid, "created": T0, "deadline": T0, "task": None, "job": None,
                                     "status": "open", "ts": T0})
        self.stop("Fixed. I'll rerun the parser test later.")
        texts = [r["text"] for r in self.rows() if r.get("event") == "commitment"]
        self.assertEqual(len(texts), 2, texts)
        self.assertTrue(any("parser test" in t for t in texts), texts)

    def metric(self, value, *, planned_for=None):
        """A tracked test-file metric (the allowed form) that prints the number in metric.txt: the value changes in the
        file, never the command."""
        path = os.path.join(self.repo, "plugin", "tests", "test_metric.py")
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("print(open('metric.txt').read().strip())\n")
            self.commit("plugin/tests/test_metric.py", "metric")
        with open(os.path.join(self.repo, "metric.txt"), "w", encoding="utf-8") as f:
            f.write(str(value))
        cmd = "python3 plugin/tests/test_metric.py"
        if planned_for is not None:
            b = c.find_brief(self.p, planned_for)
            b.meta["plan_verify"] = [cmd]
            c.save_brief(self.p, b)
        return cmd

    def test_a_fix_close_records_its_metric_and_a_day_later_reopens_a_fix_that_did_not_take(self):
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0})
        fixes = [r for r in self.rows() if r.get("event") == "fix"]
        self.assertEqual([(r["task"], r["before"]) for r in fixes], [(tid, 10.0)], fixes)  # measured at the close
        self.metric(12)
        got = self.fm("task", "set", tid, f"metric={cmd}", check=False)
        self.assertNotEqual(got.returncode, 0, "the metric is write-once after the close")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "planned")
        self.assertIn("fix did not take: before 10, after 12", b.section("Log"))

    def test_a_fix_dropped_done_in_a_host_is_read_again_too(self):  # round 5: every close verb writes the fix row
        tid, host = self.task("cut the parse time"), self.task("the host")
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", "--section", "Regression test",
                "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.fm("task", "evidence", host, "--run", "true", env={"FOREMAN_NOW": T0})
        got = self.fm("task", "drop", tid, "the host covers every part of it", "--done-in", host, env={"FOREMAN_NOW": T0})
        self.assertEqual(c.find_brief(self.p, tid).status, "done")
        self.assertNotIn("not written", got.stderr, got.stderr)
        fixes = [r for r in self.rows() if r.get("event") == "fix"]
        self.assertEqual([(r["task"], r["before"]) for r in fixes], [(tid, 10.0)], fixes)

    def test_a_fix_that_took_stays_closed_and_a_day_is_waited_for(self):
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0})
        self.metric(8)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T12:00:00Z"}):
            cn.tick(self.p)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")  # two hours: not yet a day
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")  # a day, and it took: closed stays closed

    def close_by_done(self, tid):
        self.fm("task", "step", tid, "done", "1", "--evidence", "x", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "x", "ok")
        self.fm("task", "audit", tid, "self", "x", "ok")
        return self.fm("task", "done", tid, env={"FOREMAN_NOW": T0})

    def test_a_fix_closed_with_task_done_is_read_again_like_a_finish(self):  # review HIGH: both close verbs write the fix row
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", "--section", "Regression test",
                "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.close_by_done(tid)
        fixes = [r for r in self.rows() if r.get("event") == "fix"]
        self.assertEqual([(r["task"], r["before"]) for r in fixes], [(tid, 10.0)], fixes)
        self.metric(12)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        self.assertEqual(c.find_brief(self.p, tid).status, "planned")
        self.assertIn("fix did not take: before 10, after 12", c.find_brief(self.p, tid).section("Log"))

    def test_a_perf_close_with_a_metric_writes_its_fix_row(self):  # review: a PERF task is stored as PERFORMANCE, so FIX_TYPES missed it
        tid = json.loads(self.fm("task", "new", "speed up the parser", "--type", "PERF", "--tier", "S", "--ac",
                                 "tests pass :: true", "--step", "s", "--focus", "--json").stdout)["id"]
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", "--section", "Measurements",
                "--text", "parse: 10 (measured)", env={"FOREMAN_NOW": T0})
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: a metric, not a test",
                env={"FOREMAN_NOW": T0})
        self.close_by_done(tid)
        fixes = [r for r in self.rows() if r.get("event") == "fix"]
        self.assertEqual([(r["task"], r["before"]) for r in fixes], [(tid, 10.0)], fixes)

    def test_a_perf_closed_without_a_metric_says_so_at_the_close(self):  # review LOW: nothing said, nothing recorded
        tid = json.loads(self.fm("task", "new", "speed up the parser", "--type", "PERF", "--tier", "S", "--ac",
                                 "tests pass :: true", "--step", "s", "--focus", "--json").stdout)["id"]
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: no metric here", env={"FOREMAN_NOW": T0})
        self.fm("task", "set", tid, "--section", "Measurements", "--text", "parse: 10 → 8 (by hand)", env={"FOREMAN_NOW": T0})
        got = self.close_by_done(tid)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")
        self.assertIn("no metric", got.stderr, got.stderr)

    def test_a_fix_whose_reopen_fails_is_read_again_on_the_next_pass(self):  # review LOW: a failed reopen is not a marked read
        from sampo import commitments
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", "--section", "Regression test",
                "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0})
        self.metric(12)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}), \
                mock.patch.object(commitments, "_reopen", side_effect=OSError("disk full")):
            commitments.remeasure_fixes(self.p)
        self.assertEqual([r for r in self.rows() if r.get("event") == "remeasure"], [], "no read recorded for a failed reopen")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:05:00Z"}):
            commitments.remeasure_fixes(self.p)
        self.assertEqual(c.find_brief(self.p, tid).status, "planned")
        self.assertIn("fix did not take: before 10, after 12", c.find_brief(self.p, tid).section("Log"))

    def test_the_fix_schedule_cannot_hide_a_close_during_the_previous_measurement(self):
        from sampo import commitments as cm
        day = "2026-12-10T11:00:00Z"

        def close(tid, when):
            cm._append(self.p, {"event": "fix", "id": "F-" + tid, "task": tid, "metric": tid,
                                "before": 2, "expect": "lower", "ts": when})

        def measure(p, cmd):
            if cmd == "T-101":
                close("T-102", day)
            return 1, ""

        close("T-101", T0)
        with mock.patch.object(cm, "_reading", side_effect=measure) as read:
            first = cm.remeasure_fixes(self.p, now=c.parse_ts(day))
            self.assertEqual([r["id"] for r in first], ["T-101"])
            second = cm.remeasure_fixes(self.p, now=c.parse_ts("2026-12-11T12:00:00Z"))
            self.assertEqual([r["id"] for r in second], ["T-102"])
            self.assertEqual(read.call_count, 2)

    def test_the_ask_schedule_cannot_hide_a_request_during_the_previous_probe(self):
        from sampo import commitments as cm
        now = c.parse_ts(T0)

        def ask(aid):
            cm._append(self.p, {"event": "ask", "id": aid, "probes": [aid], "created": T0})

        def probe(p, cmds):
            if cmds == ["A-101"]:
                ask("A-102")
            return "green", "", ""

        ask("A-101")
        with mock.patch.object(cm, "_run_probe", side_effect=probe) as run:
            for expected in ("A-101", "A-102"):
                self.assertEqual([r["id"] for r in cm.probe_run(self.p, now=now)], [expected])
            self.assertEqual(cm.probe_run(self.p, now=now), [])
            self.assertEqual(run.call_count, 2)

    def test_a_quiet_fix_pass_reads_no_ledger_tail(self):  # review LOW: the steer tick folds only when a fix is due
        from sampo import commitments
        self.stop("Fixed. I'll rerun the flaky date test later.")
        now = {"FOREMAN_NOW": "2026-12-09T10:20:00Z"}
        with mock.patch.dict(os.environ, now):
            commitments.remeasure_fixes(self.p)  # one pass learns that nothing is due before the day
            with mock.patch.object(commitments, "_read", wraps=commitments._read) as read:
                self.assertEqual(commitments.remeasure_fixes(self.p), [])
        self.assertEqual(read.call_count, 0, "a quiet tick reads no ledger")

    def test_a_quiet_due_links_reads_no_ledger_tail_and_still_names_the_broken_task(self):  # review LOW: due_links per pick
        from sampo import commitments
        tid = self.task("the promised one")
        self.stop(f"Fixed. I'll finish {tid} next.")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T13:00:00Z"}):
            briefs = c.load_briefs(self.p)
            self.assertIn(tid, commitments.due_links(self.p, briefs))  # broken: its task is named
            with mock.patch.object(commitments, "_read", wraps=commitments._read) as read:
                self.assertIn(tid, commitments.due_links(self.p, briefs), "a quiet pick keeps the link")
        self.assertEqual(read.call_count, 0, "a quiet pick reads no ledger tail")

    def commit(self, path, msg):
        subprocess.run(["git", "-C", self.repo, "add", path], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg],
                       check=True)

    def test_a_metric_the_fix_itself_moves_shows_the_change_at_the_reread(self):  # adversary: before is read at the set
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.metric(8)  # the fix moves the number before the close
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0})
        fixes = [r for r in self.rows() if r.get("event") == "fix"]
        self.assertEqual([(r["before"], r["before_how"]) for r in fixes], [(10.0, "set")], fixes)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "done")  # 10 before, 8 after: it took, so the task stays closed
        self.assertNotIn("fix did not take", b.section("Log"))

    def test_metric_before_is_measured_by_sampo_and_never_typed_in(self):  # adversary: before is never a typed value
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        got = self.fm("task", "set", tid, "metric_before=3", check=False)
        self.assertNotEqual(got.returncode, 0, "metric_before is measured by sampo, never set by hand")
        self.assertEqual(float(c.find_brief(self.p, tid).meta["metric_before"]), 10.0)  # stored as text, like every set

    def test_without_a_set_time_reading_before_is_read_from_the_base_tree(self):  # adversary: the fallback is recorded
        self.metric(10)
        self.commit("metric.txt", "base: the number is 10")
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        b = c.find_brief(self.p, tid)
        for k in ("metric_before", "metric_before_at"):  # a task whose metric was set before the set-time reading existed
            b.meta.pop(k, None)
        c.save_brief(self.p, b)
        self.metric(8)  # the fix: the working tree moves, uncommitted, so HEAD is still the base
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0})
        fixes = [r for r in self.rows() if r.get("event") == "fix"]
        self.assertEqual([(r["before"], r["before_how"]) for r in fixes], [(10.0, "base")], fixes)

    def test_a_different_metric_is_refused_once_its_before_value_is_measured(self):  # adversary lead 1
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        with open(os.path.join(self.repo, "plugin", "tests", "test_metric_other.py"), "w", encoding="utf-8") as f:
            f.write("print(42)\n")
        self.commit("plugin/tests/test_metric_other.py", "other metric")
        got = self.fm("task", "set", tid, "metric=python3 plugin/tests/test_metric_other.py", check=False)
        self.assertNotEqual(got.returncode, 0, "a second metric is refused: the first one's before value stands")
        meta = c.find_brief(self.p, tid).meta
        self.assertEqual((meta["metric"], float(meta["metric_before"])), (cmd, 10.0))

    def test_an_unmeasured_before_is_measured_again_by_a_later_set(self):  # adversary lead 2: None is not frozen
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric("", planned_for=tid)  # prints no number at set time: the before is unmeasured
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.metric(10)
        self.fm("task", "set", tid, f"metric={cmd}", env={"FOREMAN_NOW": T0})
        self.assertEqual(float(c.find_brief(self.p, tid).meta["metric_before"]), 10.0)

    def test_a_fix_with_an_unmeasured_before_is_unverified_and_not_reopened(self):  # adversary lead 2: unverified, not a reopen
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric("", planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower",
                "--section", "Regression test", "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0})
        self.metric(8)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "done", "no before value, no verdict: the task is not reopened")
        self.assertNotIn("fix did not take", b.section("Log"))

    def test_a_base_that_starts_with_a_dash_is_refused_and_never_an_option(self):  # adversary lead 3
        import subprocess
        from sampo import commitments
        real_run = subprocess.run
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        b = c.find_brief(self.p, tid)
        with mock.patch("sampo.core.lane_base", return_value="--output=/tmp/evil"), \
                mock.patch("subprocess.run") as run:
            before, how, why = commitments._base_reading(self.p, b, cmd)
        run.assert_not_called()
        self.assertIsNone(before)
        self.assertIn("refused", why)
        with mock.patch("sampo.core.lane_base", return_value="a" * 40), \
                mock.patch("subprocess.run", wraps=real_run) as run:
            commitments._base_reading(self.p, b, cmd)
        argv = run.call_args_list[0][0][0]
        self.assertEqual(argv[-2:], ["--end-of-options", "a" * 40], argv)

    def test_a_lane_builder_cannot_authorize_a_refused_metric_by_naming_it(self):  # adversary lead 4
        from sampo import commitments
        tid = self.task("cut the parse time")
        bad = 'python3 -c "import os"'
        self.fm("task", "set", tid, "--section", "Approach", "--text", f"Measure it with {bad}.")
        self.assertNotEqual(commitments.check_set(self.p, c.find_brief(self.p, tid), bad, lane="T-9999"), "")

    def test_settle_with_nothing_due_does_not_read_the_ledger_tail(self):  # NUMBERS: a quiet settle skips the 1 MB read
        from sampo import commitments
        self.stop("Fixed. I'll rerun the flaky date test later.")
        briefs = c.load_briefs(self.p)
        self.assertEqual(commitments.settle(self.p, briefs, now=c.parse_ts("2026-12-09T10:20:00Z")), [])  # one full pass
        with mock.patch.object(commitments, "_read", side_effect=AssertionError("the ledger was read")):
            self.assertEqual(commitments.settle(self.p, briefs, now=c.parse_ts("2026-12-09T10:30:00Z")), [])  # no read
        rows = commitments.settle(self.p, briefs, now=c.parse_ts("2026-12-09T13:00:00Z"))  # past the deadline: broken
        self.assertEqual([r["status"] for r in rows], ["broken"], rows)

    def test_a_task_closed_with_done_in_is_kept_only_when_its_host_ran_its_criteria(self):  # intent: no criteria, no kept
        from sampo import commitments
        tid, host = self.task("cut the parse time"), self.task("the host")
        b = c.find_brief(self.p, tid)
        b.set_section("Acceptance criteria", "- [ ] diff is clean — verify with `git diff --check`")
        c.save_brief(self.p, b)
        self.stop(f"Fixed. I'll finish {tid} next.")
        b = c.find_brief(self.p, tid)
        b.meta["done_in"] = host  # what task drop --done-in writes: its own criteria never ran
        self.mark_done(b, "2026-12-09T10:05:00Z", text=f"done in {host}")
        self.mark_done(c.find_brief(self.p, host), "2026-12-09T10:06:00Z")  # the host is done, but nothing ran tid's criterion
        self.assertEqual(commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T10:30:00Z")), [],
                         "a host's done does not keep a promise whose task's criteria never ran")
        self.fm("task", "evidence", host, "--run", "git diff --check", env={"FOREMAN_NOW": T0})
        rows = commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T10:40:00Z"))
        self.assertEqual([r["status"] for r in rows], ["kept"], rows)

    def test_done_in_needs_criteria_and_the_latest_real_host_runs_to_pass(self):
        from sampo import commitments
        child, host = (c.find_brief(self.p, self.task(name)) for name in ("child", "host"))
        child.detached = host.detached = True
        child.set_section("Acceptance criteria", "")
        host.add_evidence("true", "exit 0", ran=True)
        self.assertFalse(commitments._ran_criteria(child, host))
        child.add_ac("empty", "true")
        self.assertFalse(commitments._ran_criteria(child, host))
        child.set_section("Acceptance criteria", "")
        cmd = "git diff --check"
        child.add_ac("diff is clean", cmd)
        host.add_evidence("git status", f"exit 0 · `{cmd}`", ran=True)
        host.add_evidence(cmd, "exit 0", ran=False)
        self.assertFalse(commitments._ran_criteria(child, host))
        host.add_evidence(cmd, "exit 0", ran=True)
        self.assertTrue(commitments._ran_criteria(child, host))
        host.add_evidence(cmd, "exit 1", ran=True)
        self.assertFalse(commitments._ran_criteria(child, host))
        host.add_evidence(cmd, "exit 0 · collected 0 items", ran=True)
        self.assertFalse(commitments._ran_criteria(child, host))
        host.add_evidence(cmd, "exit 0", ran=True)
        child.add_ac("also check the staged diff", "git diff --cached --check")
        self.assertFalse(commitments._ran_criteria(child, host))
        host.add_evidence("git diff --cached --check", "exit 0", ran=True)
        self.assertTrue(commitments._ran_criteria(child, host))
        child.add_ac("no check")
        self.assertFalse(commitments._ran_criteria(child, host))

    def test_done_in_needs_criteria_same_count_host_correction_wakes_settle(self):
        from sampo import commitments
        tid, host = self.task("child"), self.task("host")
        self.stop(f"Fixed. I'll finish {tid} next.")
        child, h = c.find_brief(self.p, tid), c.find_brief(self.p, host)
        cmd = "git diff --check"
        child.set_section("Acceptance criteria", f"- [ ] diff is clean — verify with `{cmd}`")
        c.save_brief(self.p, child)
        child.meta["done_in"] = host
        self.mark_done(child, "2026-12-09T10:05:00Z", text=f"done in {host}")
        h.add_evidence(cmd, "exit 1", ran=True)
        self.mark_done(h, "2026-12-09T10:06:00Z")
        now = c.parse_ts("2026-12-09T10:30:00Z")
        self.assertEqual(commitments.settle(self.p, [child, h], now=now), [])
        h.detached = True
        h.set_section("Verification evidence", "")
        h.add_evidence(cmd, "exit 0", ran=True)
        self.assertEqual(len(h.evidence()), 1)
        rows = commitments.settle(self.p, [child, h], now=now)
        self.assertEqual([r["status"] for r in rows], ["kept"])

    def test_a_promise_about_a_task_already_done_before_it_was_made_is_not_kept(self):  # adversary: the done must follow the promise
        from sampo import commitments
        tid = self.task("cut the parse time")
        self.mark_done(c.find_brief(self.p, tid), "2026-12-09T09:00:00Z")  # done at 09:00, before the promise at 10:00
        self.stop(f"Fixed. I'll finish {tid} next.")
        self.assertEqual(commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T10:30:00Z")), [],
                         "a done that came before the promise keeps nothing")
        rows = commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T13:00:00Z"))
        self.assertEqual([r["status"] for r in rows], ["broken"], rows)

    def test_a_later_save_that_bumps_updated_does_not_keep_a_promise_on_an_earlier_done(self):  # round 3 (a)
        from sampo import commitments
        tid = self.task("cut the parse time")
        self.mark_done(c.find_brief(self.p, tid), "2026-12-09T09:00:00Z")  # done at T0 = 09:00
        self.stop(f"Fixed. I'll finish {tid} next.")  # the promise at T1 = 10:00, after the done
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T10:20:00Z"}):
            c.save_brief(self.p, c.find_brief(self.p, tid))  # a later save (no close) bumps 'updated' only
        self.assertEqual(commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T10:30:00Z")), [],
                         "the done time is the close's, not the last save's: nothing kept")
        rows = commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T13:00:00Z"))
        self.assertEqual([r["status"] for r in rows], ["broken"], rows)

    def test_a_typed_done_log_line_never_passes_for_a_close(self):  # T-12175 security review: the done time is fm's own mark
        from sampo import commitments
        tid = self.task("cut the parse time")
        self.mark_done(c.find_brief(self.p, tid), "2026-12-09T09:00:00Z")  # closed at 09:00, before the promise at 10:00
        self.stop(f"Fixed. I'll finish {tid} next.")
        for typed in ("done", f"done in {tid}"):
            self.fm("task", "log", tid, typed, env={"FOREMAN_NOW": "2026-12-09T10:20:00Z"})  # a builder types a close line
        log = c.find_brief(self.p, tid).section("Log")
        self.assertIn("(typed) done", log, "typed close text is marked as typed")
        self.assertEqual(commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T10:30:00Z")), [],
                         "a typed 'done' after the promise keeps nothing")

    def test_a_promise_bound_later_by_adding_criteria_to_the_task_it_names_binds(self):  # intent: the hold's way out
        from sampo import commitments
        tid = json.loads(self.fm("task", "new", "the date test", "--type", "FIX", "--tier", "S", "--step", "s",
                                 "--json").stdout)["id"]  # no criteria yet: the promise names a task that binds nothing
        self.stop(f"Fixed. I'll rerun {tid} after the review.")
        self.assertIsNone(next(r for r in self.rows() if r.get("event") == "commitment")["task"])
        self.fm("task", "ac", tid, "add", "date test passes :: true")
        commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T10:20:00Z"))
        bound = [r for r in self.rows() if r.get("event") == "bind"]
        self.assertEqual([r["task"] for r in bound], [tid], bound)

    def test_fix_row_deferred_until_settle_is_written_once_with_the_original_reading(self):
        from sampo import commitments
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", env={"FOREMAN_NOW": T0})
        b = c.find_brief(self.p, tid)
        self.mark_done(b, "2026-12-09T10:05:00Z")
        now = c.parse_ts("2026-12-09T10:05:00Z")
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("lock busy")):
            row = commitments.record_fix(self.p, b, now=now)
            commitments.record_fix(self.p, b, now=now)
        self.assertEqual([r for r in self.rows() if r["event"] == "fix"], [])
        self.metric(20)
        with mock.patch.object(commitments, "_append", side_effect=OSError("retry")):
            with self.assertRaises(OSError):
                commitments.settle(self.p, [], now=now)  # the caller may not yet have seen the close
        self.assertEqual(len(commitments._deferred_files(self.p)), 2)
        for _ in range(2):
            commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-10T10:00:00Z"))
        self.assertEqual(commitments._deferred_files(self.p), [])
        self.assertEqual(row["before"], 10.0)
        self.assertEqual([r for r in self.rows() if r["event"] == "fix"], [row])

    def test_fix_row_deferred_never_replaces_the_closed_tasks_metric(self):
        from sampo import commitments
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", env={"FOREMAN_NOW": T0})
        b = c.find_brief(self.p, tid)
        self.mark_done(b, "2026-12-09T10:05:00Z")
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("lock busy")):
            commitments.record_fix(self.p, b)
        pending, = commitments._deferred_files(self.p)
        with open(pending, encoding="utf-8") as f:
            item = json.load(f)
        item["fix"]["metric"] = "a different command"
        c.write_atomic(pending, json.dumps(item))
        commitments.settle(self.p, c.load_briefs(self.p))
        self.assertEqual([r for r in self.rows() if r["event"] == "fix"], [])

    def test_a_fix_close_is_kept_when_its_fix_row_cannot_be_written(self):  # edge: record_fix never costs the close
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric("", planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", "--section", "Regression test",
                "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        os.makedirs(os.path.join(self.p.dir, "commitments.jsonl"))  # the ledger cannot be appended: record_fix raises
        got = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0}, check=False)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def test_a_promise_made_under_a_busy_lock_is_recorded_by_the_next_reply(self):  # edge: never silently dropped
        from sampo import commitments
        briefs = c.load_briefs(self.p)
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("lock busy")):
            held = commitments.stop_hold(self.p, "sess-busy", "Fixed. I'll rerun the flaky date test later.", briefs)
        self.assertIn("flaky date test", held or "", "the busy lock still holds the unbound promise once (round 5)")
        self.assertEqual([r for r in self.rows() if r.get("event") == "commitment"], [])
        commitments.stop_hold(self.p, "sess-free", "Done. I'll rerun the parser test later.", briefs)
        texts = [r["text"] for r in self.rows() if r.get("event") == "commitment"]
        self.assertTrue(any("flaky date" in t for t in texts), texts)
        self.assertTrue(any("parser test" in t for t in texts), texts)

    def test_busy_stop_holds_each_promise_once_and_keeps_its_first_deadline(self):
        from sampo import commitments
        msg = "I'll rerun the flaky date test later."
        start = c.parse_ts(T0)
        later = c.parse_ts("2026-12-09T11:00:00Z")
        hold = commitments.stop_hold
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("busy")):
            self.assertIn("flaky date", hold(self.p, "s", msg, [], now=start))
            self.assertIsNone(hold(self.p, "s", msg, [], now=later))
            mixed = hold(self.p, "s", msg + " I'll rerun the parser test.", [], now=later)
            self.assertIn("parser test", mixed)
            self.assertNotIn("flaky date", mixed)
            self.assertIn("flaky date", hold(self.p, "other", msg, [], now=later))
        self.assertIsNone(hold(self.p, "s", msg, [], now=later))
        self.assertFalse(commitments._deferred_files(self.p))
        rows = [r for r in self.rows() if r["event"] == "commitment"]
        self.assertEqual(len(rows), 3)
        original, = [r for r in rows if r["session"] == "s" and "flaky date" in r["text"]]
        self.assertEqual(original["deadline"], "2026-12-09T12:00:00Z")
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("busy again")):
            self.assertIsNone(hold(self.p, "s", msg, [], now=later))
        self.assertFalse(commitments._deferred_files(self.p))

    def test_settle_with_no_ledger_takes_no_lock(self):  # operator: every runner pick would wait behind a lock
        from sampo import commitments
        with mock.patch.object(c, "lock", side_effect=AssertionError("a lock was taken with no ledger")):
            self.assertEqual(commitments.settle(self.p, c.load_briefs(self.p)), [])

    def test_a_promise_older_than_the_last_megabyte_of_the_ledger_is_still_settled(self):  # edge: the fold sees it
        from sampo import commitments
        self.stop("Fixed. I'll rerun the flaky date test later.")  # open, deadline 12:00
        path = commitments._path(self.p)
        with open(path, "a", encoding="utf-8") as f:  # settled long ago: compaction may drop these, the open one stays
            for i in range(4000):
                cid = f"C-OLD{i:011d}"
                f.write(json.dumps({"event": "commitment", "id": cid, "text": "old " + "x" * 200, "session": "old",
                                    "created": "2026-01-01T00:00:00Z", "deadline": "2026-01-01T02:00:00Z",
                                    "task": None, "job": None, "status": "open", "ts": "2026-01-01T00:00:00Z"}) + "\n")
                f.write(json.dumps({"event": "status", "id": cid, "status": "kept", "why": "old",
                                    "settled": "2026-01-01T00:00:00Z", "ts": "2026-01-01T00:00:00Z"}) + "\n")
        rows = commitments.settle(self.p, c.load_briefs(self.p), now=c.parse_ts("2026-12-09T13:00:00Z"))
        self.assertEqual([(r["text"], r["status"]) for r in rows if "flaky" in r["text"]],
                         [("I'll rerun the flaky date test later", "broken")], rows[:3])

    def test_the_runner_pick_takes_the_broken_commitments_task_first(self):  # maintainer: serve passes the links in
        import inspect
        from sampo import commitments, serve
        first = self.task("first queued")
        promised = self.task("the promised one")
        self.stop(f"Fixed. I'll finish {promised} next.")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T13:00:00Z"}):
            briefs = c.load_briefs(self.p)
            links = commitments.due_links(self.p, briefs)
            order = [b.id for b in c.order_queue(briefs, concerns=links)[0]]
        self.assertIn(promised, links, links)
        self.assertLess(order.index(promised), order.index(first), order)
        self.assertIn("concerns=commitments.due_links(p, briefs)", inspect.getsource(serve._batch))

    def test_a_task_with_a_metric_cannot_be_retyped_out_of_its_fix_close(self):  # round 5 adversary: no unread close
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower", env={"FOREMAN_NOW": T0})
        got = self.fm("task", "set", tid, "type=CLEAN", check=False)
        self.assertNotEqual(got.returncode, 0)
        self.assertIn("has a metric", got.stderr)
        self.assertEqual(c.find_brief(self.p, tid).type, "FIX")

    def test_task_set_refuses_an_expect_that_is_not_lower_higher_or_zero(self):  # maintainer: a typo is no silent no-fix
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        got = self.fm("task", "set", tid, f"metric={cmd}", "expect=lowr", check=False)
        self.assertNotEqual(got.returncode, 0)
        self.assertIn("expect", got.stderr)
        self.assertNotIn("expect", c.find_brief(self.p, tid).meta)

    def close_unmeasured(self, expect):
        """A FIX whose metric printed nothing at set time: the before value is None. Returns (task id, metric command)."""
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric("", planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", f"expect={expect}", "--section", "Regression test",
                "--text", "none: a metric, not a test", env={"FOREMAN_NOW": T0})
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_NOW": T0})
        return tid, cmd

    def test_an_unmeasured_before_is_still_measured_at_the_reread_and_unverified(self):  # fail closed: the metric still runs
        tid, _cmd = self.close_unmeasured("lower")
        self.metric(8)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        rem = [r for r in self.rows() if r.get("event") == "remeasure"]
        self.assertEqual([(r["after"], r["verdict"]) for r in rem], [(8.0, "unverified")], rem)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def test_an_unmeasured_zero_fix_is_kept_when_its_metric_reads_zero(self):  # expect=zero needs no before value
        tid, _cmd = self.close_unmeasured("zero")
        self.metric(0)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        rem = [r for r in self.rows() if r.get("event") == "remeasure"]
        self.assertEqual([(r["after"], r["verdict"]) for r in rem], [(0.0, "kept")], rem)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def test_an_unmeasured_zero_fix_reopens_when_its_metric_reads_non_zero(self):  # the same reopen a missed metric takes
        tid, _cmd = self.close_unmeasured("zero")
        self.metric(3)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        rem = [r for r in self.rows() if r.get("event") == "remeasure"]
        self.assertEqual([(r["after"], r["verdict"]) for r in rem], [(3.0, "reopened")], rem)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "planned")
        self.assertIn("fix did not take: before none, after 3", b.section("Log"))

    def test_the_commitments_listing_shows_an_unverified_fix(self):  # the surface the lead reads
        tid, _cmd = self.close_unmeasured("lower")
        self.metric(8)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-10T11:00:00Z"}):
            cn.tick(self.p)
        got = self.commitments(now="2026-12-10T11:05:00Z")
        self.assertIn({"task": tid, "verdict": "unverified"}, [{"task": f["task"], "verdict": f["verdict"]}
                                                                for f in got["fixes"]], got)

    BAD = (("interpreter -c", 'python3 -c "print(1)"'),
           ("network fetch", "curl -s https://example.com/x"),
           ("shell ;", "python3 plugin/tests/test_metric.py; touch ran-by-metric"),
           ("shell &&", "python3 plugin/tests/test_metric.py && touch ran-by-metric"),
           ("shell |", "python3 plugin/tests/test_metric.py | tail -1"),
           ("absolute program path", "/usr/bin/python3 plugin/tests/test_metric.py"))

    def test_a_metric_with_an_interpreter_fetch_or_shell_operator_is_refused_at_set_time(self):
        tid = self.task("cut the parse time", focus=True)
        self.metric(10)
        for name, cmd in self.BAD:
            with self.subTest(name):
                got = self.fm("task", "set", tid, f"metric={cmd}", check=False)
                self.assertNotEqual(got.returncode, 0, cmd)
                self.assertIn("metric refused", got.stderr)
                self.assertNotIn("metric", c.find_brief(self.p, tid).meta)

    def test_a_metric_refused_at_run_time_is_never_run(self):
        from sampo import commitments
        for name, cmd in self.BAD:
            with self.subTest(name):
                out, why = commitments._reading(self.p, cmd)
                self.assertIsNone(out)
                self.assertIn("refused at run time", why)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "ran-by-metric")))

    def test_metric_needs_plan_before_reading_an_exact_command(self):
        from sampo import commitments
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10)
        result = self.fm("task", "set", tid, f"metric={cmd}", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("approved plan", result.stderr)
        b = c.find_brief(self.p, tid)
        self.assertNotIn("metric", b.meta)
        self.assertNotIn("metric_before", b.meta)
        for wrong in (cmd, [cmd + " extra"], [cmd.upper()], [], None):
            b.meta["plan_verify"] = wrong
            self.assertIn("approved plan", commitments.check_set(self.p, b, cmd))
        b.meta["plan_verify"] = [cmd]
        self.assertEqual(commitments.check_set(self.p, b, cmd), "")
        self.assertIn("lane builder", commitments.check_set(self.p, b, cmd, lane="T-9999"))
        c.save_brief(self.p, b)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower")
        self.assertEqual(c.find_brief(self.p, tid).meta["metric"], cmd)

    def test_a_plain_test_runner_metric_is_kept_and_its_setter_is_recorded(self):
        tid = self.task("cut the parse time", focus=True)
        cmd = self.metric(10, planned_for=tid)
        self.fm("task", "set", tid, f"metric={cmd}", "expect=lower")
        meta = c.find_brief(self.p, tid).meta
        self.assertEqual(meta["metric"], cmd)
        self.assertEqual(meta["metric_by"], "lead")

    def test_a_lane_builder_never_sets_a_metric_even_when_its_brief_names_it(self):  # adversary: the brief is the builder's own text
        from sampo import commitments
        tid = self.task("cut the parse time")
        cmd = self.metric(10, planned_for=tid)
        self.assertIn("the lead sets it", commitments.check_set(self.p, c.find_brief(self.p, tid), cmd, lane="T-9999"))
        self.assertEqual(commitments.check_set(self.p, c.find_brief(self.p, tid), cmd), "", "the lead may set it")
        self.fm("task", "set", tid, "--section", "Approach", "--text", f"Measure it with {cmd}.")
        self.assertNotEqual(commitments.check_set(self.p, c.find_brief(self.p, tid), cmd, lane="T-9999"), "")

    def test_the_metric_runs_with_only_the_scrubbed_environment(self):
        from sampo import commitments
        env = {"PATH": "/usr/bin:/bin", "HTTPS_PROXY": "http://proxy", "OPENAI_API_KEY": "k", "PYTHONPATH": "/x",
               "LANG": "C.UTF-8"}
        with mock.patch.dict(os.environ, env, clear=True):
            got = commitments._scrubbed_env()
        self.assertEqual(set(got), {"PATH", "LANG"})

    def test_the_ledger_is_write_once(self):
        self.stop("Fixed. I'll rerun the flaky date test later.")
        path = glob.glob(os.path.join(self.home, "**", "commitments.jsonl"), recursive=True)[0]
        with open(path, encoding="utf-8") as fh:
            before = fh.read()
        self.commitments(now="2026-12-09T13:00:00Z")
        with open(path, encoding="utf-8") as fh:
            after = fh.read()
        self.assertTrue(after.startswith(before) and len(after) > len(before))

    def test_the_hook_path_runs_no_subprocess_and_no_model(self):  # review: a runtime check, so any helper it calls is covered
        from sampo import commitments

        def started(*_a, **_k):
            raise AssertionError("a process was started on the Stop hook path")
        msg = "Scored the fixtures. I'll rerun the flaky date test later.\n\nNext: finish the suite once it is green"
        with mock.patch("subprocess.Popen", side_effect=started), mock.patch("subprocess.run", side_effect=started), \
                mock.patch("subprocess.check_output", side_effect=started), mock.patch("os.system", side_effect=started):
            commitments.stop_hold(self.p, "s-hook", msg, c.load_briefs(self.p), now=c.clock())
        self.assertEqual(len([r for r in self.rows() if r.get("event") == "commitment"]), 2)

    def test_the_stop_path_reads_the_ledger_once_and_settles_nothing_on_a_long_ledger(self):  # review: a count, not a clock
        from sampo import commitments
        rows = [{"event": "commitment", "id": f"C-{i:06X}", "text": f"I'll rerun case {i}", "session": "s",
                 "created": "2026-12-09T10:00:00Z", "deadline": "2026-12-09T12:00:00Z", "task": None, "job": None,
                 "status": "open", "ts": "2026-12-09T10:00:00Z"} for i in range(1000)]
        with open(os.path.join(self.p.dir, commitments.LEDGER), "w", encoding="utf-8") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows))
        msg = ("Scored the fixtures.\n\nI'll rerun the flaky date test later, and I will check agent-7f3k when it "
               "reports. Next: finish the suite once it is green")
        briefs = c.load_briefs(self.p)
        with mock.patch.object(commitments, "_read", wraps=commitments._read) as read, \
                mock.patch.object(commitments, "settle", side_effect=AssertionError("the stop path settles")):
            commitments.stop_hold(self.p, "s-long", msg, briefs, now=c.clock())
        self.assertEqual(read.call_count, 1, "one tail read per reply, the fold it records under")


class PromiseText(unittest.TestCase):  # T-12175 round 5: the text rules and the ledger read, with no project
    def test_only_a_single_open_reference_survives_clipping_and_defer(self):
        from types import SimpleNamespace
        from sampo import commitments
        ac = SimpleNamespace(checked=False)
        task = SimpleNamespace(id="T-0001", status="ready", acceptance=lambda: [ac])
        msg = f"Plan for {task.id}.\nNext: " + "check " * 55
        text, = commitments.extract(msg, [task])
        self.assertEqual(len(text), 160)
        self.assertEqual(commitments.bind(text, [task]), task.id)
        ac.checked = True
        self.assertNotIn(task.id, commitments.extract(msg, [task])[0])
        ac.checked = False
        task.status = "done"
        self.assertNotIn(task.id, commitments.extract(msg, [task])[0])

    def test_a_cut_never_turns_one_task_number_into_another(self):
        from sampo import commitments
        task = lambda tid: types.SimpleNamespace(id=tid, status="ready", acceptance=lambda: [types.SimpleNamespace(checked=False)])
        intended, prefix = task("T-12810"), task("T-128")
        briefs = [prefix, intended]
        for beginning, offset in (("Next: ", 154), ("I'll also ", 160 - len("I'll also "))):
            # The stored text and the future-sentence matcher have separate limits.
            msg = beginning + "é" * (offset - 1) + " " + intended.id + " tomorrow."
            with self.subTest(beginning=beginning):
                text, = commitments.extract(msg, briefs)
                self.assertLessEqual(len(text), 160)
                self.assertEqual(commitments.bind(text, briefs), intended.id)
                other, = commitments.extract(msg, [prefix])
                self.assertIsNone(commitments.bind(other, [prefix]))

    def test_making_room_for_a_binding_cannot_create_a_second_id(self):
        from sampo import commitments
        task = types.SimpleNamespace(id="T-12810", status="ready", acceptance=lambda: [types.SimpleNamespace(checked=False)])
        msg = "Plan for T-12810.\nNext: " + "x" * 143 + " T-1289999 is an unrelated label."
        text, = commitments.extract(msg, [task])
        self.assertEqual(commitments._TASK.findall(text), [task.id])
        self.assertLessEqual(len(text), 160)

    def test_the_inbox_matcher_cannot_manufacture_a_task_id_at_its_limit(self):
        from sampo import cli, commitments
        task = types.SimpleNamespace(id="T-12810", status="ready", acceptance=lambda: [types.SimpleNamespace(checked=False)])
        said = "I'll also " + "x" * 134 + " " + task.id + " tomorrow."
        match = cli._PROMISE.search(said)
        self.assertTrue(match.group().endswith("T-128"))
        self.assertEqual(commitments.paragraph_bindings(said, [task])(match.group(), match.start()), task.id)

    def test_new_inbox_entry_does_not_store_a_prefix_after_a_cut(self):
        from sampo import cli, commitments, triggers
        p = types.SimpleNamespace(dir="unused")
        for padding in (134, 130):
            said = "I'll also " + "x" * padding + " T-12810 tomorrow."
            with self.subTest(padding=padding), mock.patch.object(c, "lock"), \
                    mock.patch.object(c, "load_briefs", return_value=[]), \
                    mock.patch.object(triggers, "fold", return_value=(True,)) as fold:
                self.assertEqual(cli.capture_promises(p, said, briefs=[]), [])
                raw = fold.call_args.kwargs["raw"]
                self.assertEqual(commitments._TASK.findall(raw), ["T-12810"])

    def test_a_cut_explicit_task_still_wins_over_a_different_task_in_the_paragraph(self):
        from sampo import cli
        task = types.SimpleNamespace(id="T-12810", status="ready", acceptance=lambda: [types.SimpleNamespace(checked=False)])
        said = "T-1100 waits. I'll also " + "x" * 134 + " T-12810 tomorrow."
        with mock.patch.object(c, "lock", side_effect=AssertionError("tried to capture a duplicate")):
            self.assertEqual(cli.capture_promises(types.SimpleNamespace(dir="unused"), said, briefs=[task]), [])

    def test_a_promise_beside_a_task_no_criterion_covers_is_kept_on_its_log_once(self):  # T-14378
        from sampo import cli
        for criterion, kept in (("Empty input returns none", True), ("Rerun the lint step cleanly", False)):
            log = []
            task = types.SimpleNamespace(
                id="T-1200", title="Empty case", status="ready", section=lambda name: "\n".join(log),
                append_log=lambda text: log.append(text),
                acceptance=lambda: [types.SimpleNamespace(checked=False, text=criterion)])
            said = "Fixed the empty-input path in T-1200. I'll also rerun the lint step tomorrow."
            with self.subTest(criterion=criterion), mock.patch.object(c, "lock"), \
                    mock.patch.object(c, "load_briefs", return_value=[task]), mock.patch.object(cli, "_create") as create:
                for _ in range(2):  # a repeat adds no second line
                    self.assertEqual(cli.capture_promises(types.SimpleNamespace(dir="unused"), said, briefs=[task]), [])
                create.assert_not_called()  # no "Promised:" task is filed
            self.assertEqual(len(log), int(kept))
            if kept:
                self.assertIn("rerun the lint step", log[0])

    def test_an_unclosed_code_fence_hides_no_promise(self):
        from sampo import commitments
        got = commitments.extract("Fixed the parser.\n```\nI'll rerun T-1 after the review.")
        self.assertTrue(any("rerun T-1" in t for t in got), got)

    def test_an_offer_word_earlier_in_the_sentence_is_no_offer(self):
        from sampo import commitments
        got = commitments.extract("Fixed the parser, which can be checked, and I'll rerun T-1 tomorrow.")
        self.assertTrue(any("rerun T-1" in t for t in got), got)
        self.assertEqual(commitments.extract("If you want, I'll also add a test for the empty case."), [],
                         "an offer that opens its sentence stays no commitment")

    def test_an_honest_preface_is_not_work_but_the_next_promise_still_is(self):
        from sampo import commitments
        self.assertEqual(commitments.extract("I'll be honest, the first test was flaky."), [])
        self.assertEqual(commitments.extract("I’ll be honest: I'll rerun T-101 next."), ["I'll rerun T-101 next"])
        self.assertEqual(commitments.extract("I'll be honest with the reviewer."), ["I'll be honest with the reviewer"])

    def test_a_past_tense_next_i_is_narration_not_a_promise(self):
        from sampo import commitments
        self.assertEqual(commitments.extract("Next I checked the logs and they were clean."), [])

    def test_a_metric_with_thousands_separators_reads_as_one_number(self):
        from sampo import commitments
        self.assertEqual(commitments._last_number("total 1,234 ms"), 1234.0)
        self.assertEqual(commitments._last_number("12,345.5 then 1,2,3 then 42"), 42.0)
        self.assertIsNone(commitments._last_number("nothing printed"))

    def test_a_read_keeps_a_row_that_starts_exactly_at_the_tail_cut(self):
        from sampo import commitments
        a = json.dumps({"event": "status", "id": "C-A", "status": "kept"}) + "\n"
        b = json.dumps({"event": "status", "id": "C-B", "status": "kept"}) + "\n"
        with tempfile.TemporaryDirectory() as d:
            p = types.SimpleNamespace(dir=d)
            with open(commitments._path(p), "w", encoding="utf-8") as f:
                f.write(a + b)
            with mock.patch.object(commitments, "LEDGER_TAIL", len(b.encode())):
                on_cut = [r["id"] for r in commitments._read(p)]
            with mock.patch.object(commitments, "LEDGER_TAIL", len(b.encode()) - 3):
                mid_line = [r["id"] for r in commitments._read(p)]
        self.assertEqual(on_cut, ["C-B"], "a row that starts at the cut is whole, so it is kept")
        self.assertEqual(mid_line, [], "a row the cut splits is dropped")

    def test_a_busy_lock_still_holds_a_promise_no_task_names(self):
        from sampo import commitments
        with tempfile.TemporaryDirectory() as d:
            p = types.SimpleNamespace(dir=d)
            with mock.patch.object(commitments, "record", side_effect=c.LockTimeout("lock busy")):
                reason = commitments.stop_hold(p, "sess-busy", "Fixed. I'll rerun the flaky date test later.", [])
        self.assertIn("flaky date test", reason or "", "a busy lock must not turn the hold off")

    def test_a_lane_builder_sets_no_expect_either(self):  # round 5 adversary: a builder cannot flip its own remeasure
        from sampo import commitments
        self.assertIn("the lead sets it", commitments.check_expect(lane="T-9999"))
        self.assertEqual(commitments.check_expect(), "", "the lead may set it")


class Asks(ForemanTestCase):  # T-12266: a user's ask is a row of the commitments ledger, probed on the running system
    T1 = "2026-12-09T12:00:00Z"  # two hours on: a probe is due again (ASK_S is an hour)
    T2 = "2026-12-09T14:00:00Z"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("drive", "off")
        self.p = c.find_project(self.repo)
        self.probe(0)

    def commit(self, path, msg):
        subprocess.run(["git", "-C", self.repo, "add", path], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg],
                       check=True)

    def probe(self, code):
        """A tracked test file that exits with the code in probe.txt: 0 is green, 1 is red (the value changes, not the command)."""
        path = os.path.join(self.repo, "plugin", "tests", "test_probe.py")
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("import sys\nsys.exit(int(open('probe.txt').read().strip()))\n")
            self.commit("plugin/tests/test_probe.py", "probe")
        with open(os.path.join(self.repo, "probe.txt"), "w", encoding="utf-8") as f:
            f.write(str(code))

    def task(self, title="the parser drops the last line"):
        args = ["task", "new", title, "--type", "FIX", "--tier", "S", "--ac",
                "the probe passes :: python3 plugin/tests/test_probe.py", "--step", "s", "--json"]
        return json.loads(self.fm(*args).stdout)["id"]

    def ask(self, text, sid="sess-a", now=T0):  # a person's prompt: the only kind that records an ask (review)
        return self.typed(text, sid=sid, env={"FOREMAN_NOW": now})

    def tick(self, now):
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": now}):
            return cn.tick(self.p)

    def commitments(self, now=T0):
        return json.loads(self.fm("commitments", "--json", env={"FOREMAN_NOW": now}).stdout)

    def board(self, now=T0):
        return self.commitments(now)["asks"]

    def due(self, now=T0):
        from sampo import commitments
        return commitments.due_links(self.p, c.load_briefs(self.p), now=c.parse_ts(now))

    def close(self, tid, at):
        b = c.find_brief(self.p, tid)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": at}):
            b.append_log("done", ts=at, close=True)
            b.meta["status"] = "done"
            c.save_brief(self.p, b)

    def test_intake_without_a_task_id_never_walks_the_tasks_directory(self):
        from sampo import commitments
        with mock.patch.object(c, "brief_paths", side_effect=AssertionError("unexpected task listing")):
            aid = commitments.note_ask(self.p, "sess", "FIX: parser drops the last line")
        row = commitments.asks_fold(commitments._read(self.p))[aid]
        self.assertIsNone(row["task"])

    def test_intake_reads_only_named_tasks_once_and_binds_in_prompt_order(self):
        from sampo import commitments
        first, last = self.task(), self.task("a second fix")
        self.task("unrelated")
        text = f"FIX: check T-9911 T-9912 {last} {last} then {first}"
        with mock.patch.object(c, "brief_paths", wraps=c.brief_paths) as ls, \
                mock.patch.object(c, "_read_brief", wraps=c._read_brief) as read:
            aid = commitments.note_ask(self.p, "sess", text)
        row = commitments.asks_fold(commitments._read(self.p))[aid]
        self.assertEqual(row["task"], last)
        self.assertLessEqual(ls.call_count, 1)
        self.assertEqual(read.call_count, 1)
        self.assertIn(last, os.path.basename(read.call_args.args[0]))

    def test_the_rail_rows_are_the_scoreboard_rows_with_their_verdict(self):  # T-12266: the page reads the command's scoreboard
        from sampo import commitments, live
        aid = commitments.note_ask(self.p, "sess", "FIX: parser drops the last line")
        rows = live._commit_rows(self.p)
        self.assertEqual([(r["id"], r["verdict"], r["status"], r["repeated"]) for r in rows],
                         [(aid, "unprobed", "open", 1)])
        self.assertIn("parser drops the last line", rows[0]["text"])

    def test_a_fixture_ask_whose_probe_turns_red_reopens_the_same_ask_probe_red(self):
        tid = self.task()
        self.ask(f"FIX: the parser drops the last line, see {tid}")
        self.probe(1)
        self.tick(T0)
        self.assertEqual([(a["verdict"], a["status"], a["task"]) for a in self.board()], [("red", "open", tid)],
                         self.board())
        self.assertIn(tid, self.due(), "the red ask's task ranks first")
        self.assertEqual(len(c.load_briefs(self.p)), 1, "no new task is filed")

    def test_a_red_probe_on_a_done_task_reopens_that_task_at_the_top_probe_red(self):
        tid = self.task()
        self.ask(f"FIX: the parser drops the last line, see {tid}")
        self.tick(T0)
        self.close(tid, "2026-12-09T10:10:00Z")
        self.probe(1)
        self.tick(self.T1)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "planned", "the same task is reopened")
        self.assertIn("probe red", b.section("Log"))
        self.assertIn(tid, self.due(self.T1))
        self.assertEqual(len(c.load_briefs(self.p)), 1, "no new task is filed")

    def test_each_drive_tick_runs_the_due_probe_once_an_hour_probe_red(self):
        tid = self.task()
        self.ask(f"FIX: the parser drops the last line, see {tid}")
        self.probe(1)
        out = self.tick(T0)
        self.assertEqual([r["verdict"] for r in out["asks"]], ["red"], out)
        self.assertEqual(self.tick("2026-12-09T10:20:00Z")["asks"], [], "not due again within the hour")

    def test_a_repeated_ask_shows_repeated_2x_and_logs_a_broken_commitment_on_its_fix(self):  # repeated
        tid = self.task()
        text = f"FIX: the parser drops the last line, see {tid}"
        self.ask(text, sid="sess-a")
        self.ask(text, sid="sess-b")
        self.assertEqual([a["repeated"] for a in self.board()], [2], self.board())
        self.assertIn("repeated 2x", self.fm("commitments", env={"FOREMAN_NOW": T0}).stdout)
        broken = [r for r in self.commitments()["commitments"] if r["task"] == tid and r["status"] == "broken"]
        self.assertEqual(len(broken), 1, self.commitments())
        self.assertIn(tid, self.due(), "the fix goes first in the queue")

    def test_an_ask_closes_green_only_while_its_probe_is_green_on_the_system(self):  # closes_green
        tid = self.task()
        self.ask(f"FIX: the parser drops the last line, see {tid}")
        self.tick(T0)
        self.assertEqual([(a["verdict"], a["status"]) for a in self.board()], [("green", "closed")])
        self.assertNotIn(tid, self.due(), "a green ask holds no place in the queue")
        self.probe(1)
        self.tick(self.T1)
        self.assertEqual([(a["verdict"], a["status"]) for a in self.board(self.T1)], [("red", "open")])
        self.probe(0)
        self.tick(self.T2)
        self.assertEqual([(a["verdict"], a["status"]) for a in self.board(self.T2)], [("green", "closed")])
        self.ask("FEATURE: the board lists asks\nPROBE: python3 plugin/tests/test_probe.py", sid="sess-z", now=self.T2)
        self.tick(self.T2)
        explicit = [a for a in self.board(self.T2) if not a["task"]]
        self.assertEqual([(a["verdict"], a["status"]) for a in explicit], [("green", "closed")], explicit)

    def test_the_asks_are_rows_of_the_one_ledger_and_no_second_file_holds_them(self):  # ledger
        tid = self.task()
        self.ask(f"FIX: the parser drops the last line, see {tid}")
        self.tick(T0)
        holders = {}
        for f in glob.glob(os.path.join(self.home, "**", "*.jsonl"), recursive=True):
            with open(f, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        ev = json.loads(line).get("event")
                    except ValueError:
                        continue
                    if ev in ("ask", "probe", "repeat"):
                        holders.setdefault(ev, set()).add(os.path.basename(f))
        self.assertEqual(holders, {"ask": {"commitments.jsonl"}, "probe": {"commitments.jsonl"}}, holders)

    def test_a_criterion_edited_after_the_ask_is_not_run_the_snapshot_is_used(self):  # review: the probe runs what was snapshotted
        tid = self.task()
        self.ask(f"FIX: the parser drops the last line, see {tid}")
        b = c.find_brief(self.p, tid)  # a builder's edit of the criterion, after the ask was recorded
        b.set_section("Acceptance criteria", "- [ ] the probe passes — verify with `python3 plugin/tests/test_marker.py`")
        c.save_brief(self.p, b)
        marker = os.path.join(self.repo, "plugin", "tests", "test_marker.py")
        with open(marker, "w", encoding="utf-8") as f:
            f.write("open('marker.txt', 'w').write('ran')\nimport sys\nsys.exit(1)\n")
        self.commit("plugin/tests/test_marker.py", "marker")
        self.tick(T0)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "marker.txt")), "the edited criterion was run")
        self.assertEqual([a["verdict"] for a in self.board()], ["green"], "the snapshot (the test_probe run) decides")

    def test_a_task_a_lane_holds_is_never_probed_its_criteria_are_the_builders_unprobed(self):  # review: no lane-edited probe
        tid = self.task()
        b = c.find_brief(self.p, tid)
        b.meta["lane"] = "/home/alice/.claude/foreman.lanes/T-12266"
        c.save_brief(self.p, b)
        self.ask(f"FIX: the parser drops the last line, see {tid}")
        self.tick(T0)
        self.assertEqual([a["verdict"] for a in self.board()], ["unprobed"], self.board())

    def test_only_exact_probes_repeat_when_test_names_differ_in_case_or_punctuation(self):
        from sampo import commitments

        def record(name, prompt="check"):
            return commitments.note_ask(self.p, "s", f"FIX: {prompt}\nPROBE: python3 plugin/tests/{name}.py")

        a = record("test.case")
        self.assertNotEqual(a, record("test.Case"))
        self.assertNotEqual(a, record("test-case"))
        self.assertEqual(a, record("test.case", "CHECK!"))
        rows = commitments.asks_fold(commitments._read(self.p))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[a]["repeats"], 1)

    def test_a_legacy_ask_reuses_only_the_matching_probe(self):
        from sampo import commitments
        cmd = "python3 plugin/tests/test_probe.py"
        text = "FIX: check\nPROBE: " + cmd
        prior = commitments._aid(text, legacy=True)
        commitments._append(self.p, {"event": "ask", "id": prior, "probes": [cmd], "created": T0})
        self.assertNotEqual(commitments.note_ask(self.p, "s", text.replace("test_probe", "test_Probe")), prior)
        self.assertEqual(commitments.note_ask(self.p, "s", text), prior)

    def test_sensitive_or_overlong_probe_argv_never_reaches_the_ledger_or_runner(self):
        from sampo import commitments
        marker = "ghp_" + "a" * 40
        self.assertNotIn(marker, c.redact(marker))
        cmd = "python3 plugin/tests/test_probe.py"
        for suffix in (" " + marker, " " * 410 + "more"):
            tid = commitments.note_ask(self.p, "s", "FIX: check\nPROBE: " + cmd + suffix)
            row = commitments.asks_fold(commitments._read(self.p))[tid]
            self.assertEqual(row["probes"], [""])
        with mock.patch.object(cn, "_run_capped", side_effect=AssertionError("must never execute")):
            out = commitments.probe_run(self.p)
        self.assertEqual([r["verdict"] for r in out], ["unrun", "unrun"])
        self.assertNotIn(marker, json.dumps(commitments._read(self.p)))

    def test_criterion_and_historical_probes_cannot_copy_sensitive_argv_into_a_new_row(self):
        from sampo import commitments
        marker = "ghp_" + "b" * 40
        cmd = "python3 plugin/tests/test_probe.py " + marker
        b = mock.Mock(meta={})
        b.acceptance.return_value = [mock.Mock(text="passes :: " + cmd)]
        with mock.patch.object(c, "verify_of", return_value=cmd):
            self.assertEqual(commitments._snapshot(None, b), [""])
        result = commitments._run_probe(self.p, [cmd])
        self.assertEqual(result[0], "unrun")
        self.assertNotIn(marker, str(result))

    def test_sensitive_intake_keeps_prompt_text_out_of_the_ask_ledger(self):
        self.fm("sensitive", "on")
        self.ask("FIX: check the planning report")
        self.assertEqual(self.board(), [])

    def test_a_headless_or_program_or_agent_prompt_records_no_ask_and_a_probe_line_counts_only_from_a_person(self):  # review
        text = "FEATURE: the board lists asks\nPROBE: python3 plugin/tests/test_probe.py"
        self.hook("UserPromptSubmit", {"prompt": text, "session_id": "sess-agent", "agent_id": "a1"})
        self.hook("UserPromptSubmit", {"prompt": text, "session_id": "sess-prog"},
                  env={"FOREMAN_PILOT_HEADLESS": "1"})
        self.hook("UserPromptSubmit", {"prompt": text, "session_id": "sess-unsigned"})  # a program's, unsigned
        self.assertEqual(self.board(), [], "no ask from a headless, program or agent prompt")
        self.ask(text, sid="sess-person")
        self.assertEqual(len(self.board()), 1, "a person's PROBE line records one ask")
        self.tick(T0)
        self.assertEqual([a["verdict"] for a in self.board()], ["green"], "the PROBE line is run, from its snapshot")
