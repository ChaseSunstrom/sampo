"""T-3836. Replaying booked corrections and close outcomes never contacts a session."""
# map-links: plugin/lib/sampo/steerrecur.py, plugin/lib/sampo/verbs/oversee.py
import json
import os
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core as c, steerrecur  # noqa: E402


class Oversight(unittest.TestCase):
    now = 1800000000

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home = Path(t.name)
        self.p = SimpleNamespace(slug="fixture", dir=str(self.home / "state" / "projects" / "fixture"))
        Path(self.p.dir).mkdir(parents=True)
        self.ledger = Path(self.p.dir, "ledger.jsonl")
        self.steers = Path(self.p.dir, "steers.jsonl")

    def event(self, age, kind, sid="private-1", **data):
        return dict(ts=c.iso(self.now - age), project=self.p.slug, session_id=sid, task="T-1",
                    event=kind, data=data)

    def steer(self, key, age, **changes):
        row = dict(at=c.iso(self.now - age), session="private-1", uuid=key, root="R7", avoidable=True,
                   text=f"private correction {key}")
        return {**row, **changes}

    def put(self, path, *rows):
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))

    def test_one_check_per_session_and_only_distinct_booked_steers_suggest_a_rule(self):
        self.put(self.ledger, self.event(120, "guard_block", category="publish", detail="private target"),
                 self.event(100, "guard_block", category="credentials", fixed=True),
                 self.event(100, "guard_block", category="private category"),
                 self.event(86401, "guard_block", category="credentials"),
                 self.event(-1, "guard_block", category="credentials"),
                 dict(self.event(30, "guard_block", category="credentials"), project="elsewhere"))
        one = self.steer("a", 300)
        self.put(self.steers, one, one, self.steer("b", 299, text=one["text"]),
                 self.steer("c", 10, unread=True), self.steer("d", 5, avoidable=False),
                 self.steer("e", 86401), self.steer("f", -10), self.steer("g", 1, root=[]),
                 self.steer("h", 2, root="private"), self.steer("i", 3, project="elsewhere"))
        first = steerrecur.oversight(self.p, self.now)
        session, = first["sessions"]
        self.assertEqual(session["signals"], {"publish": 1, "R7": 1})
        self.assertTrue(session["check"])
        self.assertEqual(first["proposed_rules"], [])
        self.put(self.steers, one, self.steer("j", 10, session="private-2"))
        second = steerrecur.oversight(self.p, self.now)
        self.assertEqual(len(second["sessions"]), 2)
        proposal, = second["proposed_rules"]
        self.assertEqual((proposal["root"], proposal["times"]), ("R7", 2))
        self.assertTrue(proposal["check"])
        self.assertTrue(proposal["rule"])
        self.assertNotIn("private", json.dumps(second) + steerrecur.render_oversight(second))

    def test_steer_reaches_only_live_sessions_once_a_day_and_files_a_recurring_rule_once(self):  # T-3836
        from sampo import bus, eco
        self.put(self.ledger, self.event(120, "guard_block", category="publish", sid="private-1"),
                 self.event(100, "guard_block", category="credentials", sid="private-3"))  # private-3 is gone
        self.put(self.steers, self.steer("a", 300), self.steer("b", 10, session="private-2"))
        ledger, log, sends, filed = [], [], [], []

        def record(p, event, task=None, data=None, session=None, **kw):
            ledger.append(dict(event=event, data=data or {}))
            return True

        def events(p, kinds=None, since=None, **kw):
            return [e for e in ledger if kinds is None or e["event"] in kinds]

        def capture(p, text, type_, source, key=None, **kw):
            new = key not in log
            log.append(key)
            if new:
                filed.append(text)
            return SimpleNamespace(id=f"T-{len(log)}"), new

        live = [{"session_id": "private-1"}, {"session_id": "private-2"}]
        with mock.patch.object(bus, "live", return_value=live), \
                mock.patch.object(bus, "send", side_effect=lambda to, text, kind, sender=None: sends.append((to, text))), \
                mock.patch.object(c, "log_event", side_effect=record), \
                mock.patch.object(c, "ledger_events", side_effect=events), \
                mock.patch.object(eco, "capture_once", side_effect=capture):
            result, ids = steerrecur._oversight(self.p, self.now)
            self.assertEqual(ids, ["private-1", "private-2", "private-3"])
            first = steerrecur._steer(self.p, self.now, result, ids)
            check = steerrecur._OVERSIGHT_CHECKS
            self.assertEqual(sends, [("private-1", f"Sampo oversight: {check['publish']} {check['R7']}"),
                                     ("private-2", f"Sampo oversight: {check['R7']}")],
                             "one message to each live session with the check of each signal; the gone session gets nothing")
            self.assertEqual(first["sent"], 3)
            self.assertEqual(len(first["filed"]), 1, "the recurring rule R7 files one task")
            again = steerrecur._steer(self.p, self.now, result, ids)
            self.assertEqual(again["sent"], 0, "a repeat the same day is not sent again")
            self.assertEqual(len(sends), 2)
            self.assertEqual(again["filed"], [], "and the rule's open task is not filed twice")
            tomorrow = steerrecur._steer(self.p, self.now + 86400, result, ids)
            self.assertEqual(tomorrow["sent"], 3, "once more the next day, one per session and signal")
            self.assertNotIn("private-", steerrecur.render_oversight(result) + json.dumps(result))  # no session id shown

    def test_reopen_is_attributed_to_the_close_and_reclose_clears_it(self):
        closed = self.event(500, "task_done", lesson="private lesson")
        reopened = self.event(300, "task_set", "other", changes={"status": "planned"})
        self.put(self.ledger, reopened, self.event(400, "task_set", changes={"priority": "high"}), closed)
        self.put(self.steers, self.steer("a", 200))
        report = steerrecur.oversight(self.p, self.now)
        self.assertEqual(report["direct_closes"], 1)
        row, = report["sessions"]
        self.assertEqual(row["signals"], {"reopened": 1, "R7": 1})
        self.assertFalse(report["proposed_rules"])
        self.put(self.ledger, closed, reopened, self.event(100, "task_done", "other"))
        self.put(self.steers)
        self.assertEqual(steerrecur.oversight(self.p, self.now)["sessions"], [])

    def test_bounded_regular_inputs_only_and_unavailable_sources_are_visible(self):
        self.ledger.symlink_to(self.steers)
        self.assertEqual(steerrecur.oversight(self.p, self.now)["sources"], {"ledger": "unavailable", "steers": "missing"})
        self.ledger.unlink()
        os.mkfifo(self.ledger)
        self.assertEqual(steerrecur.oversight(self.p, self.now)["sources"]["ledger"], "unavailable")
        self.ledger.unlink()
        event = self.event(2, "guard_block", category="git-destructive")
        self.ledger.write_text("x" * 500 + "\n" + json.dumps(event) + "\n" + '{"torn":')
        with mock.patch.object(steerrecur, "_OVERSIGHT_BYTES", 400):
            report = steerrecur.oversight(self.p, self.now)
        self.assertEqual(report["sources"]["ledger"], "partial")
        self.assertIn("partial", steerrecur.render_oversight(report))
        self.assertEqual(report["sessions"][0]["signals"], {"git-destructive": 1})

    def test_command_is_read_only_and_has_no_action_option(self):
        import contextlib
        import io
        import socket
        from sampo import cli, killsafe, proccpu
        self.put(Path(self.p.dir, "meta.json"), {"path": str(self.home)})
        self.put(self.ledger, self.event(10, "guard_block", category="credentials"))
        self.put(self.steers, self.steer("a", 300), self.steer("b", 10))

        def snapshot():
            return {x: x.read_bytes() if x.is_file() else None for x in self.home.rglob("*")}

        def invoke(*argv):
            with mock.patch.object(sys, "argv", ["sampo", *argv]):
                return cli.main()

        saved = snapshot()
        output = io.StringIO()
        state = str(self.home / "state")
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.dict(os.environ, FOREMAN_STATE=state, SAMPO_STATE=state))
            stack.enter_context(mock.patch.object(c, "clock", return_value=c.parse_ts(c.iso(self.now))))
            stack.enter_context(contextlib.redirect_stdout(output))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            traps = [stack.enter_context(mock.patch.object(owner, name, side_effect=AssertionError))
                     for owner, name in ((cli, "_sync_in"), (cli, "_fold_trunk_red"), (c, "log_event"),
                                         (cli, "_enable_call_log"),
                                         (c, "append_line"), (c, "log_turn_waste"), (proccpu, "append"),
                                         (killsafe.subprocess, "Popen"), (socket.socket, "connect"))]
            self.assertEqual(invoke("oversee", "-p", self.p.slug, "--json"), 0)
            self.assertEqual(len(json.loads(output.getvalue())["sessions"]), 1)
            for command in (["oversee"], ["-p", self.p.slug, "oversee"], ["--project=" + self.p.slug, "oversee"]):
                for flag, code in (("--help", 0), ("--apply", 2)):
                    with self.assertRaises(SystemExit) as exit_:
                        invoke(*command, flag)
                    self.assertEqual(exit_.exception.code, code)
            for trap in traps:
                trap.assert_not_called()
        self.assertEqual(snapshot(), saved)
