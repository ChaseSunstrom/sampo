"""T-5015: sampo steward stall flags tasks and sessions whose silence since their last event is far beyond their usual
gap (per-event-kind median and MAD of the gaps), with built-in floors when the history is thin."""
import datetime
import json
import os
import time
import unittest.mock
from types import SimpleNamespace

from helpers import ForemanTestCase

from sampo import core as c
from sampo import steward_stall as ss

T0 = datetime.datetime(2026, 11, 1, 8, 0, 0, tzinfo=datetime.timezone.utc)
NOW = T0 + datetime.timedelta(days=1)


def stamp(seconds):
    return (T0 + datetime.timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


class StewardStall(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)
        self.ledger = os.path.join(self.p.dir, "ledger.jsonl")
        self.events = os.path.join(c.state_dir(), "events.jsonl")
        self.args = SimpleNamespace(top=20, json=False)
        self._now = os.environ.get("FOREMAN_NOW")
        self.addCleanup(self.restore_now)
        self.at(NOW)

    def restore_now(self):
        if self._now is None:
            os.environ.pop("FOREMAN_NOW", None)
        else:
            os.environ["FOREMAN_NOW"] = self._now

    def mark_live(self, sid):
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, sid + ".seen"), "w") as f:
            f.write("1 x")

    def at(self, when):
        os.environ["FOREMAN_NOW"] = when.strftime("%Y-%m-%dT%H:%M:%SZ")

    def put(self, path, rows):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    def task_events(self, task, kind, start, gap, count, session="s-1"):
        """count ledger events of one task, gap seconds apart from start seconds after T0; returns the last offset."""
        rows = [{"ts": stamp(start + i * gap), "session_id": session, "project": self.p.slug, "task": task,
                 "event": kind, "data": {}} for i in range(count)]
        self.put(self.ledger, rows)
        return start + (count - 1) * gap

    def test_a_long_silence_after_normal_gaps_is_flagged(self):
        # task T-1 works every 10 minutes for 20 events, then goes quiet; T-2 works the same, then once more just now
        end = self.task_events("T-1", "touched", 0, 600, 20)
        self.task_events("T-2", "touched", 0, 600, 20)
        self.at(T0 + datetime.timedelta(seconds=end + 3 * 3600))  # 3 hours after T-1's last touch
        self.task_events("T-2", "touched", end + 3 * 3600 - 300, 600, 1)
        rows = ss.stalled(self.p, self.args)
        names = [(r["kind_of"], r["id"]) for r in rows]
        self.assertIn(("task", "T-1"), names)
        self.assertNotIn(("task", "T-2"), names)
        row = next(r for r in rows if r["id"] == "T-1")
        self.assertEqual(row["last_event"], "touched")
        self.assertEqual(row["basis"], "history")
        self.assertEqual(row["usual_s"], 600)
        self.assertGreaterEqual(row["silent_s"], 3 * 3600)
        self.assertGreater(row["silent_s"], row["threshold_s"])

    def test_a_silence_within_the_usual_gap_is_not_flagged(self):
        end = self.task_events("T-1", "touched", 0, 600, 20)
        self.at(T0 + datetime.timedelta(seconds=end + 700))
        self.assertEqual(ss.stalled(self.p, self.args), [])

    def test_a_slow_kind_of_work_is_not_flagged_at_a_fast_kinds_threshold(self):
        # evidence lands every 2 hours; 3 hours of quiet after one is normal for that kind, 3 hours after a touch is not
        end = self.task_events("T-1", "evidence", 0, 7200, 12)
        self.task_events("T-2", "touched", 0, 600, 20)
        self.at(T0 + datetime.timedelta(seconds=end + 3 * 3600))
        ids = {r["id"] for r in ss.stalled(self.p, self.args)}
        self.assertNotIn("T-1", ids)
        self.assertIn("T-2", ids)

    def test_an_empty_history_uses_the_defaults(self):
        self.assertEqual(ss.stalled(self.p, self.args), [])  # no files at all: nothing to flag, and no error
        self.task_events("T-9", "task_set", 0, 60, 2)  # two events: thin history, a default threshold
        self.at(T0 + datetime.timedelta(seconds=60 + ss.DEFAULT_S // 2))
        self.assertEqual(ss.stalled(self.p, self.args), [])
        self.at(T0 + datetime.timedelta(seconds=60 + ss.DEFAULT_S + 60))
        rows = ss.stalled(self.p, self.args)
        self.assertEqual([(r["id"], r["basis"], r["threshold_s"]) for r in rows], [("T-9", "default", ss.DEFAULT_S)])

    def test_a_closed_task_and_a_dormant_one_are_not_stalled(self):
        self.task_events("T-1", "touched", 0, 60, 3)
        self.task_events("T-1", "task_done", 200, 60, 1)  # finished: silence is the point
        self.task_events("T-3", "touched", -4 * 86400, 60, 3)  # quiet for days: dormant, not a stall in progress
        self.at(T0 + datetime.timedelta(seconds=3 * 3600))
        self.assertEqual(ss.stalled(self.p, self.args), [])

    def test_sessions_come_from_the_global_stream_and_other_projects_are_left_out(self):
        rows = [{"ts": stamp(i * 30), "session_id": "sess-a", "kind": "tool", "tool": "Bash", "ms": 5,
                 "project": self.p.slug} for i in range(30)]
        rows += [{"ts": stamp(i * 30), "session_id": "sess-b", "kind": "tool", "project": "other-000000"} for i in range(30)]
        rows += [{"ts": stamp(10), "kind": "hook_ms", "event": "PreToolUse", "ms": 3.0}]  # no session: not an entity
        self.put(self.events, rows)
        self.mark_live("sess-a")
        self.mark_live("sess-b")
        self.at(T0 + datetime.timedelta(seconds=29 * 30 + 3600))
        found = ss.stalled(self.p, self.args)
        self.assertEqual([(r["kind_of"], r["id"], r["last_event"]) for r in found], [("session", "sess-a", "tool")])

    def quiet_sessions(self):
        return [(r["id"], r["last_event"]) for r in ss.stalled(self.p, self.args) if r["kind_of"] == "session"]

    def test_events_without_a_project_belong_to_the_project_of_their_session(self):  # T-15008
        self.put(self.events, [
            {"ts": stamp(0), "session_id": "sess-a", "kind": "bg_start"},  # before the first stamped event
            {"ts": stamp(30), "session_id": "sess-a", "kind": "tool", "project": self.p.slug},
            {"ts": stamp(60), "session_id": "sess-a", "kind": "subagent_stop"},  # its helper ended, nobody went on
            {"ts": stamp(30), "session_id": "sess-b", "kind": "tool", "project": "other-000000"},
            {"ts": stamp(60), "session_id": "sess-b", "kind": "subagent_stop"},
            {"ts": stamp(60), "session_id": "bad\0id", "kind": "bg_start"}])
        for sid in ("sess-a", "sess-b"):
            self.mark_live(sid)
        self.at(T0 + datetime.timedelta(seconds=60 + ss.DEFAULT_S - 5))  # the tool event alone would be past the limit
        self.assertEqual(self.quiet_sessions(), [])
        self.at(T0 + datetime.timedelta(seconds=60 + ss.DEFAULT_S + 5))
        self.assertEqual(self.quiet_sessions(), [("sess-a", "subagent_stop")])

    def test_a_session_without_one_stamped_event_is_placed_by_its_marker(self):  # T-15008
        self.put(self.events, [{"ts": stamp(0), "session_id": s, "kind": "bg_start"} for s in ("sess-a", "sess-b", "sess-c")])
        for sid, slug in (("sess-a", self.p.slug), ("sess-b", "other-000000")):
            self.marker(sid, f"1 {slug}")
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S + 5))
        self.assertEqual(self.quiet_sessions(), [("sess-a", "bg_start")])

    def test_a_session_behind_twenty_thousand_newer_events_is_still_named(self):  # T-14061: read by window, not count
        quiet = [{"ts": stamp(s), "session_id": "sess-a", "kind": "tool", "project": self.p.slug} for s in (0, 30, 60)]
        busy = [{"ts": stamp(100 + i), "session_id": "sess-b", "kind": "tool", "project": self.p.slug} for i in range(20001)]
        self.put(self.events, quiet + busy)
        self.mark_live("sess-a")
        self.mark_live("sess-b")
        self.at(T0 + datetime.timedelta(seconds=100 + 20000 + 1))
        found = {r["id"] for r in ss.stalled(self.p, self.args) if r["kind_of"] == "session"}
        self.assertIn("sess-a", found)
        self.assertNotIn("sess-b", found)

    def test_the_window_reads_whole_records_back_from_the_end(self):  # T-14061: small chunks cut lines; the cap drops a partial
        rows = [{"ts": stamp(i), "i": i} for i in range(50)]
        self.put(self.events, rows)
        with unittest.mock.patch.object(ss, "READ_CHUNK", 7):
            self.assertEqual([r["i"] for r in ss._window(self.events, T0.timestamp())], list(range(50)))
            cut = ss._window(self.events, T0.timestamp(), cap=200)
        self.assertTrue(cut and all(r["i"] == 50 - len(cut) + k for k, r in enumerate(cut)), cut)  # a suffix, whole lines
        self.assertEqual([r["i"] for r in ss._window(self.events, T0.timestamp() + 45)], list(range(45, 50)))

    def test_a_session_that_ended_is_not_named(self):  # T-14061: the session_end event closes its stream
        rows = [{"ts": stamp(s), "session_id": "sess-a", "kind": "tool", "project": self.p.slug} for s in (0, 30, 60)]
        rows.append({"ts": stamp(61), "session_id": "sess-a", "kind": "session_end", "project": self.p.slug})
        self.put(self.events, rows)
        self.mark_live("sess-a")
        self.at(T0 + datetime.timedelta(seconds=60 + 3 * ss.DEFAULT_S))
        self.assertEqual([r for r in ss.stalled(self.p, self.args) if r["kind_of"] == "session"], [])

    def test_the_session_end_hook_itself_closes_the_stream(self):  # the writer, not a row made here
        self.put(self.events, [{"ts": stamp(s), "session_id": "sess-a", "kind": "tool", "project": self.p.slug} for s in (0, 30, 60)])
        late = T0 + datetime.timedelta(seconds=60 + 3 * ss.DEFAULT_S)

        def named():
            self.at(late)
            self.mark_live("sess-a")
            return [r["id"] for r in ss.stalled(self.p, self.args) if r["kind_of"] == "session"]
        self.assertEqual(named(), ["sess-a"], "quiet and not ended")
        self.at(T0 + datetime.timedelta(seconds=61))
        self.assertEqual(self.hook("SessionEnd", {"session_id": "sess-a", "reason": "exit"}).returncode, 0)
        self.assertEqual(named(), [])

    def test_damaged_lines_and_odd_stamps_are_skipped(self):
        os.makedirs(os.path.dirname(self.events), exist_ok=True)
        with open(self.events, "w", encoding="utf-8") as f:
            f.write("not json\n[1, 2]\n" + json.dumps({"ts": "garbage", "session_id": "s", "kind": "tool"}) + "\n")
            f.write(json.dumps({"ts": stamp(0), "session_id": "s", "kind": "tool", "project": self.p.slug}) + "\n")
        self.mark_live("s")
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S * 2))
        self.assertEqual([r["id"] for r in ss.stalled(self.p, self.args)], ["s"])

    def test_the_worst_stall_comes_first_and_top_bounds_the_rows(self):
        for i in range(5):
            self.task_events(f"T-{i}", "touched", 0, 600, 3 + i)
        self.at(T0 + datetime.timedelta(seconds=40000))
        rows = ss.stalled(self.p, self.args)
        self.assertEqual(len(rows), 5)
        self.assertEqual([r["id"] for r in rows], ["T-0", "T-1", "T-2", "T-3", "T-4"])  # longest silence first
        self.args.top = 2
        self.assertEqual(len(ss.stalled(self.p, self.args)), 2)

    def test_top_none_means_the_default_twenty_rows(self):
        self.put(self.events, [{"ts": stamp(i * 60), "session_id": f"s-{i}", "kind": "tool", "project": self.p.slug}
                               for i in range(25)])
        for i in range(25):
            self.mark_live(f"s-{i}")
        self.at(T0 + datetime.timedelta(seconds=3 * 3600))
        self.assertEqual(len(ss.stalled(self.p, SimpleNamespace(top=None))), 20)  # the docstring's default, not zero rows

    def test_stats_are_a_median_and_a_mad(self):
        self.assertEqual(ss.median([5, 1, 3]), 3)
        self.assertEqual(ss.median([1, 2, 3, 4]), 2.5)
        self.assertEqual(ss.mad([1, 1, 2, 2, 4, 6, 9]), 1)  # median 2; deviations 1,1,0,0,2,4,7: median 1
        self.assertEqual(ss.mad([4]), 0)

    def test_a_big_stream_is_read_in_milliseconds(self):
        rows = [{"ts": stamp(i * 5), "session_id": f"s-{i % 50}", "kind": "tool", "project": self.p.slug}
                for i in range(20000)]
        self.put(self.events, rows)
        self.at(T0 + datetime.timedelta(seconds=20000 * 5 + 3600))
        t, w = time.process_time(), time.monotonic()
        ss.stalled(self.p, self.args)
        self.assertLess(time.process_time() - t, 1.5)  # CPU: the work itself
        self.assertLess(time.monotonic() - w, 5)  # wall: a loaded host (16 cores, ~100 agents) still returns in seconds

    def test_parked_and_merged_tasks_are_not_stalled(self):
        for i, kind in enumerate(("task_block", "task_done_in", "lane_merge", "lane_rm", "task_unblock")):
            self.task_events(f"T-{i}", "touched", 0, 60, 3)
            self.task_events(f"T-{i}", kind, 200, 60, 1)
        self.at(T0 + datetime.timedelta(seconds=3 * 3600))
        self.assertEqual([r["id"] for r in ss.stalled(self.p, self.args)], ["T-4"])  # unblocked: back in flight
        self.assertNotIn("finish", ss.ENDS)
        self.assertIn("session_end", ss.ENDS)  # T-14061: a session that ended is not silent

    def test_quiet_tasks_use_current_status_and_keep_parked_work_visible(self):
        statuses = ["done", "dropped", "blocked", "planned", "captured", "active", "verifying", "active"]
        for i, status in enumerate(statuses):
            tid = f"T-{i+1:04d}"
            path = os.path.join(self.p.dir, "tasks", f"{tid}-sample.md")
            c.write_atomic(path, f"---\nid: {tid}\nstatus: {status}\n---\n# Sample\n")
            # A later comment after close is not a new start. A parked worker owes a separate pickup.
            self.task_events(tid, "resume_park" if i == 7 else "note", 0, 60, 1)
        self.at(T0 + datetime.timedelta(seconds=7200))
        out = json.loads(self.fm("steward", "stall", "--json").stdout)
        self.assertEqual([r["id"] for r in out["rows"]], ["T-0006", "T-0007"])
        self.assertEqual(out["excluded"], dict(done=1, dropped=1, blocked=1, planned=1, captured=1, parked=1))
        self.assertIn("parked 1", self.fm("steward", "stall").stdout)

    def test_parked_work_becomes_eligible_on_resumption(self):
        self.task_events("T-1", "resume_park", 0, 60, 1)
        self.task_events("T-2", "capture", 0, 60, 1)
        self.at(T0 + datetime.timedelta(seconds=7200))
        self.assertEqual(ss.stalled(self.p, self.args), [])
        self.task_events("T-1", "run_session", 1800, 60, 1)
        self.assertEqual([r["id"] for r in ss.stalled(self.p, self.args)], ["T-1"])

    def test_a_session_without_a_live_marker_is_not_named(self):
        self.put(self.events, [{"ts": stamp(0), "session_id": "gone", "kind": "tool", "project": self.p.slug}])
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S * 2))
        self.assertEqual(ss.stalled(self.p, self.args), [])
        self.mark_live("gone")
        self.assertEqual([r["id"] for r in ss.stalled(self.p, self.args)], ["gone"])
        self.assertIn("quiet", ss.render(ss.stalled(self.p, self.args)))

    def test_run_prints_the_rows(self):
        import contextlib
        import io
        self.task_events("T-9", "task_set", 0, 60, 2)
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S * 3))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(ss.run(self.p, self.args), 0)
        self.assertIn("T-9", buf.getvalue())

    def marker(self, sid, text="1 x", age_s=0):
        self.mark_live(sid)
        path = os.path.join(c.state_dir(), "sessions", sid + ".seen")
        with open(path, "w") as f:
            f.write(text)
        if age_s:
            old = time.time() - age_s
            os.utime(path, (old, old))

    def test_a_new_process_with_a_reused_pid_cannot_keep_an_old_session_alive(self):
        from unittest import mock
        self.marker("reused", f"{os.getpid()} x", age_s=120)
        with mock.patch("sampo.live._started", return_value=time.time() - 15):
            self.assertFalse(ss.live_session("reused"))
        with mock.patch("sampo.live._started", return_value=None):
            self.assertTrue(ss.live_session("reused"))

    def test_a_marker_a_day_old_or_of_a_dead_process_is_not_a_live_session(self):
        import subprocess
        import sys
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        self.assertFalse(ss.live_session("none"))  # no marker
        self.marker("fresh", "1 x")
        self.assertTrue(ss.live_session("fresh"))  # pid unknown (1 is no claude): the marker's age decides
        self.marker("mine", f"{os.getpid()} x")
        self.assertTrue(ss.live_session("mine"))  # its process runs
        self.marker("dead", f"{gone.pid} x")
        self.assertFalse(ss.live_session("dead"))  # its process ended: a marker left behind is no session
        self.marker("old", f"{os.getpid()} x", age_s=2 * 86400)
        self.assertFalse(ss.live_session("old"))  # past the day markers are pruned after: not yet pruned is not alive
        self.marker("junk", "not-a-pid x")
        self.assertTrue(ss.live_session("junk"))  # an unreadable pid is unknown, not dead
        self.marker("super", "² x")
        self.assertTrue(ss.live_session("super"))  # a digit int() cannot read is unknown too, not an error
        self.marker("huge", "9" * 40 + " x")
        self.assertTrue(ss.live_session("huge"))  # a pid no kernel has: unknown
        os.mkfifo(os.path.join(c.state_dir(), "sessions", "pipe.seen"))
        self.assertFalse(ss.live_session("pipe"))  # not a regular file: never opened

    def test_a_session_whose_process_ended_is_not_named(self):
        import subprocess
        import sys
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        self.put(self.events, [{"ts": stamp(0), "session_id": "ended", "kind": "tool", "project": self.p.slug}])
        self.marker("ended", f"{gone.pid} x")
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S * 2))
        self.assertEqual(ss.stalled(self.p, self.args), [])

    def test_monitor_is_visible_on_the_existing_stall_command(self):
        self.put(self.ledger, [{"ts": c.iso(NOW.timestamp() - 4000), "event": "accepted", "task": "T-1234"}])
        out = json.loads(self.fm("steward", "stall", "--json").stdout)
        self.assertEqual([r["task"] for r in out["pipeline"]], ["T-1234"])
        self.assertIn("stalled land", self.fm("steward", "stall").stdout)
        self.assertEqual(json.loads(self.fm("steward", "stall", "--top", "0", "--json").stdout)["pipeline"], [])

    def test_the_steward_verb_has_a_stall_action(self):
        self.task_events("T-9", "task_set", 0, 60, 2)
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S * 3))
        r = self.fm("steward", "stall", "--json")
        rows = json.loads(r.stdout)["rows"]
        self.assertEqual([(x["kind_of"], x["id"], x["basis"]) for x in rows], [("task", "T-9", "default")])
        self.assertIn("T-9", self.fm("steward", "stall").stdout)
        self.assertEqual(len(json.loads(self.fm("steward", "stall", "--top", "0", "--json").stdout)["rows"]), 0)

    def test_the_steward_verb_still_runs_dup(self):
        r = self.fm("steward", "dup", "--json")
        self.assertIn("rows", json.loads(r.stdout))

    def test_render_says_when_nothing_is_stalled(self):
        self.assertIn("no stalled", ss.render([]))
        self.task_events("T-9", "task_set", 0, 60, 2)
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S * 3))
        text = ss.render(ss.stalled(self.p, self.args))
        self.assertIn("T-9", text)
        self.assertIn("task_set", text)

    def test_an_event_kind_from_the_stream_renders_without_control_characters(self):
        self.task_events("T-9", "task\x1b[31m_set", 0, 60, 2)
        self.at(T0 + datetime.timedelta(seconds=ss.DEFAULT_S * 3))
        text = ss.render(ss.stalled(self.p, self.args))
        self.assertIn("T-9", text)
        self.assertNotIn("\x1b", text)
