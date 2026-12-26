"""T-1155: fm away, the return-after-gap summary: what closed, blocked, was asked or was reverted since the user last
spoke, and one line of it at session start after a long gap only."""
import fcntl
import json
import os
import subprocess
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c


class Away(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.env_file = os.path.join(self.tmp, "claude_env")
        open(self.env_file, "w").close()

    def seed(self, rows):
        """rows: (hours ago, event, task, data); written raw, oldest first."""
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            for h, ev, task, data in rows:
                f.write(json.dumps({"ts": c.iso(time.time() - h * 3600), "event": ev, "task": task, "data": data or {}}) + "\n")

    def gap(self):
        self.seed([(30, "task_done", "T-0001", {}), (30, "task_block", "T-0002", {"reason": "old reason"}),
                   (29, "rollback", None, {"snapshot": "old-snap"}),
                   (10, "prompt", None, {"text": "go"}),
                   (8, "task_done", "T-0003", {}), (7, "task_block", "T-0004", {"reason": "needs the key"}),
                   (6, "ask_queued", "T-0004", {"n": 1, "q": "which db?", "default": "sqlite"}),
                   (5, "rollback", None, {"snapshot": "snap-new"}),
                   (4, "ask_queued", "T-0005", {"n": 2, "q": "answered one?", "default": "yes"})])
        meta = c.read_meta(self.p)
        meta["ask_digest"] = {"asks": [{"n": 1, "q": "which db?", "default": "sqlite"}], "deadline": "2099-01-01T00:00:00Z"}
        c.write_meta(self.p, meta)

    def test_lists_what_happened_after_the_gap_and_nothing_before(self):
        self.gap()
        text = self.fm("away").stdout
        for want in ("T-0003", "T-0004", "needs the key", "which db?", "snap-new"):
            self.assertIn(want, text)
        for gone in ("T-0001", "T-0002", "old reason", "old-snap", "answered one?"):
            self.assertNotIn(gone, text)

    def test_session_start_after_a_long_gap_carries_one_away_line(self):
        self.gap()
        ctx = json.loads(self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": self.env_file}).stdout
                         )["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(ctx.count("Away:"), 1)
        self.assertIn("T-0003", ctx)

    def test_a_short_gap_has_no_away_line(self):
        self.seed([(0.2, "prompt", None, {"text": "go"}), (0.1, "task_done", "T-0003", {})])
        ctx = json.loads(self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": self.env_file}).stdout
                         )["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("Away:", ctx)

    def prompt(self, text="back"):
        out = self.hook("UserPromptSubmit", {"prompt": text, "session_id": "s-away"}).stdout
        return (json.loads(out).get("hookSpecificOutput") or {}).get("additionalContext", "") if out.strip() else ""

    def test_the_away_line_rides_on_a_prompt(self):
        # T-2008: back after a silence mid-session (no new session start): the first prompt carries the summary
        self.gap()
        ctx = self.prompt()
        self.assertEqual(ctx.count("Away: 10 h since you last spoke"), 1, ctx)
        self.assertIn("T-0003", ctx)
        self.assertNotIn("Away:", self.prompt("and then"), "only the prompt that ends the silence")

    def test_a_short_gap_adds_nothing_on_a_prompt(self):
        self.seed([(0.2, "prompt", None, {"text": "go"}), (0.1, "task_done", "T-0003", {})])
        self.assertNotIn("Away:", self.prompt())

    def start(self, source):
        return json.loads(self.hook("SessionStart", {"source": source}, env={"CLAUDE_ENV_FILE": self.env_file}).stdout
                          )["hookSpecificOutput"]["additionalContext"]

    def test_a_new_sessions_first_prompt_leaves_the_line_to_its_start(self):
        self.gap()
        self.seed([(0, "session_start", None, {"source": "startup"})])
        self.assertNotIn("Away:", self.prompt(), "the session start already said it")

    def test_a_prompt_past_the_tail_reports_only_its_own_silence(self):
        from sampo import away
        self.seed([(30, "prompt", None, {}), (20, "prompt", None, {}), (19, "task_done", "T-0001", {}),
                   (1, "prompt", None, {}), (0.5, "task_done", "T-0003", {}), (0.4, "task_done", "T-0004", {}),
                   (0, "prompt", None, {})])
        self.assertEqual(away.returned(self.p, n=3), "", "the 19 h silence ended an hour before this prompt")
        self.seed([(-1, "task_done", "T-0005", {}), (-1, "task_done", "T-0006", {}), (-3, "prompt", None, {})])
        self.assertIn("Away: 3 h since you last spoke", away.returned(self.p, n=3))

    def test_a_compact_or_clear_start_after_a_gap_has_no_away_line(self):
        self.gap()
        for source in ("compact", "clear"):
            self.assertNotIn("Away:", self.start(source))

    def test_a_git_revert_after_the_gap_is_listed_under_reverted(self):
        import subprocess
        self.gap()
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", 'Revert "add thing (T-0009)"',
                        "-m", "This reverts commit abc123."], check=True)  # like git revert's: a body-less one is skipped by reverts()
        text = self.fm("away").stdout
        self.assertIn("T-0009", text)
        self.assertIn("Reverted:", text)

    def test_the_session_line_names_the_newest_ids(self):
        self.seed([(10, "prompt", None, {"text": "go"})] + [(9 - i * 0.1, "task_done", f"T-{i:04d}", {}) for i in range(1, 10)])
        ctx = self.start("startup")
        self.assertIn("T-0009", ctx)
        self.assertNotIn("T-0001", ctx)

    def test_since_finds_the_newest_silence_in_the_tail_without_scanning_every_ledger(self):
        # T-2025: every session start parsed every prompt in every ledger file to find the newest 2 h silence
        from sampo import away
        from unittest import mock
        self.seed([(30, "prompt", None, {})] + [(29, "note", None, {})] * 20 + [(10, "prompt", None, {}),
                                                                                (1, "prompt", None, {})])
        want = away.since(self.p)
        self.assertAlmostEqual(want[1], 9 * 3600, delta=5)
        with mock.patch.object(c, "ledger_events", side_effect=AssertionError("scanned every ledger")):
            self.assertEqual(away.since(self.p), want)

    def test_since_widens_the_tail_until_it_holds_a_silence(self):
        from sampo import away
        from unittest import mock
        self.seed([(30, "prompt", None, {})] + [(1.5, "note", None, {})] * 20 + [(1.5, "prompt", None, {}),
                                                                                 (1, "prompt", None, {})])
        with mock.patch.object(c, "ledger_events", side_effect=AssertionError("scanned every ledger")):
            got = away.since(self.p, tail=6)  # the 4x tail (24 lines) reaches the 30 h prompt
        self.assertAlmostEqual(got[1], 28.5 * 3600, delta=5, msg="the silence before the tail's first prompt")

    def test_since_falls_back_to_every_ledger_when_the_live_one_holds_no_silence(self):
        from sampo import away
        from unittest import mock
        self.seed([(1.5, "prompt", None, {}), (1, "prompt", None, {})])
        archived = [{"ts": c.iso(time.time() - 40 * 3600), "event": "prompt"}]
        with mock.patch.object(c, "ledger_events", return_value=archived + [{"ts": c.iso(time.time() - h * 3600),
                                                                            "event": "prompt"} for h in (1.5, 1)]):
            got = away.since(self.p)
        self.assertAlmostEqual(got[1], 38.5 * 3600, delta=5, msg="the silence between the archive and the live file")


class AwayKeepsWorking(ForemanTestCase):  # T-3355: away, the session picks up the next queued task with no check-in
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_away_now_reads_past_agent_rows_to_the_last_prompt(self):
        from sampo import away
        now = time.time()
        # the last prompt 3 h back, behind 400 agent rows: the widened read still finds the silence
        with mock.patch.object(c, "_tail_rows", return_value=[{"ts": c.iso(now - 3 * 3600), "event": "prompt"}]):
            self.assertTrue(away.away_now(self.p, now=now))
        with mock.patch.object(c, "_tail_rows", return_value=[{"ts": c.iso(now - 60), "event": "prompt"}]):
            self.assertFalse(away.away_now(self.p, now=now))

    def tasks(self, *extra):
        """T-0001 in hand, then one queued task per entry of extra (its own arguments)."""
        for n, more in enumerate((["--focus"], *extra), 1):
            self.fm("task", "new", f"Queued part {n}", "--type", "FEATURE", "--tier", "S", "--ac", "x :: true", "--step", "s", *more)

    def stop(self, hours, sid, msg="Which parser should I keep, the old or the new one?", root=None, **data):
        """The Stop hook's push, on the turn after the question nudge; the last prompt (in root's project) is hours old."""
        path = os.path.join((root or self.p).dir, "ledger.jsonl")
        with open(path, encoding="utf-8") as f:
            rows = [x for x in f if '"prompt"' not in x]
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"ts": c.iso(time.time() - hours * 3600), "event": "prompt", "data": {"text": "go", **data}}) + "\n" + "".join(rows))
        out = self.hook("Stop", {"stop_hook_active": True, "session_id": sid, "last_assistant_message": msg}).stdout
        return (json.loads(out) if out.strip() else {}).get("reason", "")

    def test_the_away_push_offers_only_what_can_start_and_leaves_a_runs_queue_alone(self):  # review of T-7657
        self.tasks(["--depends", "T-0001"], [])
        self.assertIn("sampo focus T-0003", self.stop(3, "s-1"), "T-0002 waits on T-0001")
        with open(os.path.join(self.p.dir, "run.lock"), "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)  # a live sampo run owns the queue
            self.assertNotIn("the user is away", self.stop(3, "s-2"))

    def test_the_away_push_counts_and_stops_at_the_drives_own_limit(self):  # review of T-7657
        from sampo import hooks
        self.tasks([])
        gate = os.path.join(self.p.dir, "gate.json")
        self.assertIn("the user is away", self.stop(3, "s-1"))
        with open(gate) as f:
            g = json.load(f)
        self.assertEqual(g["drive"]["s-1"]["count"], 1)
        self.assertIn("ledger", g["drive"]["s-1"]["marks"])
        g["drive"]["s-1"].update(said={}, marks=None, count=hooks.DRIVE_MAX)
        with open(gate, "w") as f:
            json.dump(g, f)
        self.assertNotIn("the user is away", self.stop(3, "s-1"))

    def test_an_ask_on_another_task_leaves_the_session_on_its_own(self):  # review of T-7657
        self.tasks([], [])

        def ask(tid):
            meta = c.read_meta(self.p)
            meta["pending_approvals"] = [{"task": tid, "allow": ["core"]}]
            c.write_meta(self.p, meta)
        ask("T-0002")
        said = self.stop(3, "s-1", "The parser is done.")
        self.assertIn("T-0001 step 1", said)
        self.assertNotIn("focus T-0003", said)
        self.assertEqual(self.stop(0.1, "s-2", "The parser is done."), "", "the user is here: the ask waits for them")
        ask("T-0001")
        self.assertIn("sampo checkpoint, then sampo focus T-0002", self.stop(3, "s-3", "The parser is done."))

    def test_a_prompt_in_any_project_is_the_user_being_here(self):  # review of T-7657
        self.tasks([])
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "init", "-q", other], check=True)
        self.fm("init", cwd=other)
        q = c.find_project(other)
        self.stop(3, "s-0", "The parser is done.")
        self.assertNotIn("the user is away", self.stop(0.1, "s-1", root=q))
        self.assertIn("the user is away", self.stop(0.1, "s-2", root=q, headless=True), "a program's prompt is nobody's presence")

    def test_a_question_does_not_stop_the_queue_while_the_user_is_away(self):  # T-7657: the Stop hook itself, no part mocked
        self.tasks([])
        stop = self.stop
        self.assertNotIn("T-0002", stop(0.1, "s-here"), "the user is here: the question waits for the answer")
        said = stop(3, "s-gone")
        self.assertIn("the user is away", said)
        self.assertIn("sampo checkpoint, then sampo focus T-0002", said)
        self.assertNotIn("the user is away", stop(3, "s-gone"), "said once")
        self.fm("drive", "off")
        self.assertNotIn("the user is away", stop(3, "s-off"), "drive off stays off")

