"""T-11931: a session whose last turn ended in an API error (a timeout, a refused connection, an overload) sits idle with
drive on, because the Stop hook never runs for that stop. apiretry reads the transcript tail: a session whose last turn
is a transient API error, older than the backoff and quiet as long as it, gets one short continue; never a busy session,
never a second continue for the same error, spaced out while the API stays down, at most MAX_NUDGES in a day, and never
into another project's session."""
# map-links: plugin/lib/sampo/apiretry.py, plugin/lib/sampo/watchdog.py
import json
import os
import shutil
import tempfile
import time
import types
import unittest
import unittest.mock

import helpers  # noqa: F401  (puts the plugin's lib on sys.path)

from sampo import apiretry

T0 = 1786000000  # a fixed epoch for the error's time
BACKOFF = apiretry.BACKOFF_S
PROJ = types.SimpleNamespace(slug="proj")


def stamp(ts):
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(ts))


def turn(kind, ts, text="work", error=False, uuid=None):
    rec = {"type": kind, "timestamp": stamp(ts), "uuid": uuid or f"u-{int(ts)}-{kind}",
           "sessionId": "s", "message": {"content": [{"type": "text", "text": text}]}}
    if error:
        rec["isApiErrorMessage"] = True
    return rec


class APIRetry(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="apiretry-")
        self.path = os.path.join(self.dir, "s.jsonl")
        self.calls = []

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, records, mtime):
        with open(self.path, "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")
        os.utime(self.path, (mtime, mtime))

    def nudge(self, ok=True):
        def send(sid):
            self.calls.append(sid)
            return ok
        return send

    def sweep(self, now, state, ok=True):
        return apiretry.sweep(now, state, [("s", self.path)], self.nudge(ok))

    def stalled(self, mtime=None):
        self.write([turn("user", T0 - 100, "fix it"), turn("assistant", T0 - 50, "on it"),
                    turn("assistant", T0, "API Error: Request timed out.", error=True, uuid="err-1")],
                   T0 if mtime is None else mtime)

    def storm(self, state, n):
        """n errors, each answered by a continue that failed: returns the time after the last sweep."""
        now = T0
        for k in range(n):
            ts = now + 60  # the error comes a minute after the refused continue
            self.write([turn("user", ts - 10, "go"), turn("assistant", ts, "API Error: 529", error=True, uuid=f"e{k}")], ts)
            now = ts + BACKOFF * 2 ** k + BACKOFF  # quiet long enough, and the gap doubled
            self.sweep(now, state, ok=True)
        return now

    def test_a_tail_ending_in_an_api_error_gets_one_continue_once_idle_past_the_backoff(self):
        self.stalled()
        state = {}
        self.assertEqual(self.sweep(T0 + BACKOFF + 60, state), ["s"])
        self.assertEqual(self.calls, ["s"])

    def test_inside_the_backoff_or_with_a_recent_write_nothing_is_sent(self):
        self.stalled()
        self.assertEqual(self.sweep(T0 + BACKOFF - 60, {}), [], "the error is younger than the backoff")
        self.stalled(mtime=T0 + BACKOFF)  # the file was written just now: a busy or recently active session
        self.assertEqual(self.sweep(T0 + BACKOFF + 60, {}), [], "a busy session gets none")
        self.assertEqual(self.calls, [])

    def test_a_later_turn_means_the_session_is_not_stalled(self):
        self.write([turn("user", T0 - 100, "fix it"), turn("assistant", T0, "API Error: 529", error=True, uuid="e"),
                    turn("user", T0 + 700, "carry on")], T0 + 700)
        self.assertEqual(self.sweep(T0 + 2 * BACKOFF, {}), [], "a turn after the error answers it")
        self.assertEqual(self.calls, [])

    def test_a_second_tick_sends_no_second_continue_for_the_same_error(self):
        self.stalled()
        state = {}
        self.assertEqual(self.sweep(T0 + BACKOFF + 60, state), ["s"])
        self.assertEqual(self.sweep(T0 + 2 * BACKOFF + 60, state), [], "the same error, a later tick")
        self.assertEqual(self.calls, ["s"])

    def test_a_refused_continue_is_tried_again_on_the_next_tick(self):
        self.stalled()
        state = {}
        self.assertEqual(self.sweep(T0 + BACKOFF + 60, state, ok=False), [], "the pane was not ready")
        self.assertEqual(self.sweep(T0 + BACKOFF + 3600, state), ["s"])

    def test_an_outage_gets_spaced_tries_and_a_day_holds_at_most_max_nudges(self):
        state = {}
        self.storm(state, apiretry.MAX_NUDGES + 1)  # all inside one day: the ceiling holds
        self.assertEqual(len(self.calls), apiretry.MAX_NUDGES, "the day's ceiling")

    def test_each_continue_waits_twice_as_long_as_the_gap_before_it(self):
        state, recs = {}, [turn("user", T0 - 10, "go")]
        def fail(ts, uuid):  # the continue went in and the API failed again at ts
            recs.extend([turn("user", ts - 5, "continue"),
                         turn("assistant", ts, "API Error: 529", error=True, uuid=uuid)])
            self.write(recs, ts)
        recs.append(turn("assistant", T0, "API Error: 529", error=True, uuid="a"))
        self.write(recs, T0)
        self.assertEqual(self.sweep(T0 + BACKOFF + 60, state), ["s"], "the first continue")  # at 660
        fail(T0 + 1000, "b")
        self.assertEqual(self.sweep(T0 + 1660, state), ["s"], "one BACKOFF after the first")  # at 1660
        fail(T0 + 1710, "c")
        self.assertEqual(self.sweep(T0 + 2370, state), [], "the gap is now two BACKOFFs: 1200 s, not 710")
        self.assertEqual(self.sweep(T0 + 1660 + 2 * BACKOFF, state), ["s"])

    def test_an_answer_after_the_continues_starts_the_count_again(self):
        state = {}
        now = self.storm(state, apiretry.MAX_NUDGES)
        self.assertEqual(len(self.calls), apiretry.MAX_NUDGES)
        self.write([turn("user", now - 10, "go"), turn("assistant", now + 30, "all good"),
                    turn("user", now + 60, "go"), turn("assistant", now + 100, "API Error: 529", error=True,
                                                       uuid="fresh")], now + 100)
        self.assertEqual(self.sweep(now + 100 + BACKOFF + 60, state), ["s"],
                         "an answer after the last continue resets the count")

    def test_a_permanent_error_is_never_retried(self):
        self.write([turn("user", T0 - 10, "go"),
                    turn("assistant", T0, "Prompt is too long", error=True, uuid="long")], T0)
        self.assertEqual(self.sweep(T0 + 9 * BACKOFF, {}), [], "a prompt too long does not clear by waiting")
        self.assertEqual(self.calls, [])

    def test_a_missing_or_unreadable_transcript_is_skipped_and_its_entries_kept(self):
        state = {"s": [["old", T0]]}
        self.assertEqual(apiretry.sweep(T0 + 60, state, [("s", os.path.join(self.dir, "gone.jsonl"))], self.nudge()), [])
        self.assertEqual(state, {"s": [["old", T0]]}, "not read this pass: kept until it ages out")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("not json\n")
        self.assertEqual(apiretry.sweep(T0 + 9999, {}, [("s", self.path)], self.nudge()), [])
        self.assertEqual(self.calls, [])

    def test_a_sid_missing_from_this_pass_ages_out_only(self):
        state = {"gone": [["k", T0]]}
        apiretry.sweep(T0 + 60, state, [], self.nudge())
        self.assertEqual(state, {"gone": [["k", T0]]})
        apiretry.sweep(T0 + apiretry.DAY_S + 1, state, [], self.nudge())
        self.assertEqual(state, {}, "a day later it is gone")

    def test_drive_off_or_paused_sends_nothing(self):
        self.stalled()
        for meta in ({"drive": False}, {"paused": True}):
            with unittest.mock.patch("sampo.core.read_meta", return_value=meta):
                self.assertEqual(apiretry.tick(PROJ, T0 + BACKOFF + 60, {}, self.nudge()), [], meta)
        self.assertEqual(self.calls, [])

    def snapshot_world(self, sessions):
        """Sampo's state dir with one snapshot per (sid, project, pane), and each sid's transcript stalled on an error."""
        state_dir, cfg = os.path.join(self.dir, "state"), os.path.join(self.dir, "cfg")
        os.makedirs(os.path.join(state_dir, "sessions"))
        os.makedirs(os.path.join(cfg, "projects", "-x"))
        for sid, project, pane in sessions:
            tr = os.path.join(cfg, "projects", "-x", f"{sid}.jsonl")
            with open(tr, "w", encoding="utf-8") as f:
                f.write(json.dumps(turn("assistant", T0, "API Error: 529", error=True, uuid=f"e-{sid}")) + "\n")
            os.utime(tr, (T0, T0))
            with open(os.path.join(state_dir, "sessions", f"{sid}.json"), "w", encoding="utf-8") as f:
                json.dump({"session_id": sid, "project": project, "tmux_pane": pane, "ts": stamp(T0)}, f)
        return state_dir, cfg

    def test_only_this_projects_sessions_with_a_snapshot_are_read_and_nudged(self):
        mine = "3f2a9c1e-0000-4000-8000-000000000001"
        other = "3f2a9c1e-0000-4000-8000-000000000002"
        unknown = "3f2a9c1e-0000-4000-8000-000000000003"  # a transcript with no snapshot: a session Sampo does not know
        state_dir, cfg = self.snapshot_world([(mine, "proj", "%4"), (other, "elsewhere", "%5")])
        tr = os.path.join(cfg, "projects", "-x", f"{unknown}.jsonl")
        with open(tr, "w", encoding="utf-8") as f:
            f.write(json.dumps(turn("assistant", T0, "API Error: 529", error=True, uuid="u")) + "\n")
        os.utime(tr, (T0, T0))
        with unittest.mock.patch("sampo.core.state_dir", return_value=state_dir), \
                unittest.mock.patch("sampo.claude.config_dir", return_value=cfg), \
                unittest.mock.patch("sampo.core.read_meta", return_value={}):
            self.assertEqual(apiretry.tick(PROJ, T0 + BACKOFF + 60, {}, self.nudge()), [mine])
        self.assertEqual(self.calls, [mine], "another project's session and an unknown one are never typed into")

    def test_the_pane_moved_on_when_a_later_snapshot_names_it(self):
        state_dir, _ = self.snapshot_world([])
        def snap(sid, ts, pane="%4"):
            with open(os.path.join(state_dir, "sessions", f"{sid}.json"), "w", encoding="utf-8") as f:
                json.dump({"session_id": sid, "tmux_pane": pane, "ts": ts}, f)
        snap("s", "2026-12-09T05:00:00Z")
        snap("o", "2026-12-09T06:00:00Z")
        with unittest.mock.patch("sampo.core.state_dir", return_value=state_dir):
            self.assertTrue(apiretry._pane_claimed_elsewhere("s", "%4", "2026-12-09T05:00:00Z"),
                            "a later session holds the pane")
            self.assertFalse(apiretry._pane_claimed_elsewhere("o", "%4", "2026-12-09T06:00:00Z"),
                             "the newest snapshot is the pane's own")
            self.assertFalse(apiretry._pane_claimed_elsewhere("s", "%9", "2026-12-09T05:00:00Z"), "another pane")

    def test_the_pane_gets_the_continue_only_when_ready_and_held_by_no_later_session(self):
        snap = {"session_id": "s", "tmux_pane": "%4", "ts": "2026-12-09T05:00:00Z"}
        with unittest.mock.patch("sampo.bus._snapshot", return_value=snap), \
                unittest.mock.patch("sampo.tmuxpane.ready", return_value=(False, "typed")), \
                unittest.mock.patch("sampo.tmuxpane.send", return_value=True) as send:
            self.assertFalse(apiretry._pane_nudge("s"))
            send.assert_not_called()
        with unittest.mock.patch("sampo.bus._snapshot", return_value=snap), \
                unittest.mock.patch("sampo.tmuxpane.ready", return_value=(True, "")), \
                unittest.mock.patch("sampo.tmuxpane.send", return_value=True) as send, \
                unittest.mock.patch("sampo.apiretry._pane_claimed_elsewhere", return_value=True):
            self.assertFalse(apiretry._pane_nudge("s"), "the pane moved on to another session")
            send.assert_not_called()
        with unittest.mock.patch("sampo.bus._snapshot", return_value=snap), \
                unittest.mock.patch("sampo.tmuxpane.ready", return_value=(True, "")), \
                unittest.mock.patch("sampo.tmuxpane.send", return_value=True) as send, \
                unittest.mock.patch("sampo.apiretry._pane_claimed_elsewhere", return_value=False):
            self.assertTrue(apiretry._pane_nudge("s"))
            send.assert_called_once_with("%4", "continue")


if __name__ == "__main__":
    unittest.main()
