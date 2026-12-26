"""T-5794: modelup's switch-back types `/model best` into the session's tmux pane, so it asks what the keeper asks first: the
pane runs the Claude Code the snapshot names (tmuxpane.claude_here) and its screen is Claude Code's own and idle (state
strict). A fake tmux logs every call; nothing here touches a real pane."""
import json
import os
import tempfile
import time
import unittest
from unittest import mock

from test_hooks import HookCase
from test_keeper import KeeperRig, live_child

from sampo import accounts, modelup, setup

OPUS5, FABLE = "claude-opus-5", "claude-fable-5-1"


class Rig(unittest.TestCase):
    """A throwaway HOME and FOREMAN_HOME: settings.json, models.json and the per-session records are the test's own."""
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = os.path.join(self._tmp.name, "home")
        self.fh = os.path.join(self._tmp.name, "fh")
        os.makedirs(os.path.join(self.home, ".claude"))
        os.makedirs(self.fh)
        env = {"HOME": self.home, "FOREMAN_HOME": self.fh}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        for k in ("FOREMAN_STATE", "CLAUDE_CODE_ENTRYPOINT"):
            os.environ.pop(k, None)
        self.settings = os.path.join(self.home, ".claude", "settings.json")

    def write_settings(self, **s):
        with open(self.settings, "w", encoding="utf-8") as f:
            json.dump(s, f)

    def read_settings(self):
        with open(self.settings, encoding="utf-8") as f:
            return json.load(f)


class LocalGauge(Rig):
    now = 1800000000

    def setUp(self):
        super().setUp()
        self.path = os.path.join(self.fh, "calls.jsonl")
        os.environ["FOREMAN_CALLS"] = self.path

    def call(self, age, to="server", source="ahead rank", where="remote", path=None):
        with open(path or self.path, "a") as f:
            print(json.dumps({"ts": modelup.c.iso(self.now - age), "to": to, "from": source, "where": where}), file=f)

    def test_status_counts_rotated_calls_once_and_distinguishes_origin_from_backend(self):
        self.call(3599, path=self.path + ".1")
        self.call(3600)
        self.call(-1)
        self.call(0, source="steers")
        self.call(10, to="local-model", where="local")
        with open(self.path, "ab") as f:
            f.write(b'null\n\xff\n{"ts":')
        with mock.patch.object(modelup.c, "find_project", return_value=None), mock.patch("builtins.print") as show, \
                mock.patch.object(modelup.time, "time", return_value=self.now):
            modelup.cmd_models(mock.Mock(words=["status"]))
        gauge, = [str(args[0]) for args, _ in show.call_args_list if "calls last hour" in str(args[0])]
        self.assertIn("3 (server 2, loopback 1)", gauge)
        self.assertIn("by command ahead 2, steers 1", gauge)
        self.assertIn("shadow builds unavailable", gauge)
        self.assertNotIn("local-model", gauge)

    def test_no_history_is_different_from_idle_and_profiles_are_plain(self):
        with mock.patch.object(modelup.c, "find_project", return_value=None):
            self.assertIn("calls last hour unavailable", modelup.local_gauge(self.now))
            self.call(3900)
            self.assertIn("calls last hour 0 (loopback 0)", modelup.local_gauge(self.now))
            self.call(1, to="https://hidden.invalid/key", source="\x1b[31mhidden")
            gauge = modelup.local_gauge(self.now)
            self.assertNotIn("hidden", gauge)
            self.assertNotIn("\x1b", gauge)
            self.assertIn("other 1", gauge)

    def test_shadow_proof_needs_measured_agreement_and_nonzero_inference(self):
        def event(tokens=20, **kw):
            data = dict({"model": {"family": "small"}, "tokens": tokens, "graded": True, "claude_pass": True,
                         "tests_pass": True}, **kw)
            return {"data": data, "ts": modelup.c.iso(self.now - 1)}
        rows = [event(), event(tests_pass=False), event(0), event(graded=False), event(model={}),
                event(tokens="oops"), event(model=None), {"data": "bad"}]
        with mock.patch.object(modelup.c, "find_project", return_value=mock.Mock(dir=self.fh)), \
                mock.patch.object(modelup.c, "ledger_events", return_value=rows) as events:
            gauge = modelup.local_gauge(self.now)
        self.assertIn("shadow builds 3 ran, 3 not run, 1 matched of 2 graded", gauge)
        self.assertIn("last ran " + modelup.c.iso(self.now - 1)[:10], gauge)
        self.assertIn("2 invalid", gauge)
        self.assertEqual(events.call_args.kwargs["kinds"], ["local_build_parity"])

    def test_new_status_process_reads_only_appends_and_rebuilds_after_edits(self):
        path = os.path.join(self.fh, "ledger.jsonl")
        cache = os.path.join(self.fh, "cache", "shadow-totals.json")
        row = dict(event="local_build_parity", data=dict(tokens=3, model={"family": "small"}, tests_pass=True,
                                                           claude_pass=True, graded=True))
        prefix = '{}\n' * 90000
        last = '{"event":"other"}\n'
        with open(path, "w") as f:
            f.write(prefix + json.dumps(row) + "\n" + last)
        def gauge():
            modelup.c._LEDGER_MEMO.clear()
            return modelup.local_gauge(self.now)
        with mock.patch.object(modelup.c, "find_project", return_value=mock.Mock(dir=self.fh)):
            self.assertIn("1 ran, 0 not run, 1 matched", gauge())
            self.assertTrue(os.path.isfile(cache))
            with open(path, "a") as f:
                f.write(json.dumps(row))
            with mock.patch.object(modelup.c, "_keeper", wraps=modelup.c._keeper) as keeper:
                self.assertIn("1 ran, 0 not run", gauge())
                keeper.assert_not_called()
            with open(path, "a") as f:
                f.write("\n")
            self.assertIn("2 ran, 0 not run", gauge())
            with open(path, "r+") as f:
                raw = f.read()
                f.seek(0)
                f.write(raw.replace('"tokens": 3', '"tokens": 0', 1))
            self.assertIn("1 ran, 1 not run, 1 matched", gauge())
            with open(cache, "w") as f:
                f.write("broken")
            self.assertIn("1 ran, 1 not run", gauge())
            os.mkdir(os.path.join(self.fh, "archive"))
            os.rename(path, os.path.join(self.fh, "archive", "ledger-2026-11.jsonl"))
            with open(path, "w") as f:
                f.write(json.dumps(row) + "\n")
            self.assertIn("2 ran, 1 not run", gauge())

    def test_no_events_cannot_imply_a_match(self):
        with mock.patch.object(modelup.c, "find_project", return_value=mock.Mock(dir=self.fh)), \
                mock.patch.object(modelup.c, "ledger_events", return_value=[]):
            self.assertIn("shadow builds 0 ran, 0 not run, 0 matched of 0 graded", modelup.local_gauge(self.now))


class Adoption(Rig):
    """T-3741: with the setting on, settings.json keeps the `best` alias, which Claude Code resolves to the newest model
    each session, so a release is adopted with no Sampo release; off or pinned, nothing moves."""

    def test_a_pinned_full_id_moves_to_the_alias_and_a_second_run_changes_nothing(self):
        self.write_settings(model="claude-opus-4-8", theme="dark")
        self.assertIn("model = 'best'", setup.fix_model())
        self.assertEqual(self.read_settings(), {"model": "best", "theme": "dark", "switchModelsOnFlag": True})
        self.assertEqual(setup.fix_model(), "", "settled: nothing to rewrite")

    def test_off_and_a_pin_leave_the_model_where_the_user_put_it(self):
        self.write_settings(model="claude-opus-4-8")
        modelup.set_newest(False)
        self.assertEqual(setup.fix_model(), "")
        self.assertEqual(self.read_settings(), {"model": "claude-opus-4-8"})
        modelup.set_newest(True)
        modelup.set_pin("claude-opus-4-1")
        setup.fix_model()
        self.assertEqual(self.read_settings()["model"], "claude-opus-4-1")

    def test_a_deliberate_family_choice_is_never_overridden(self):
        self.write_settings(model="sonnet")
        setup.fix_model()
        self.assertEqual(self.read_settings()["model"], "sonnet")


class Downgrade(Rig):
    """T-3741: a refusal fallback to a lower model is reverted once, after the refusal's own turn; the user's own choice
    and a repeat refusal are not fought (the hooks' wiring is test_hooks' SwitchBack)."""

    def stop(self, n=1):
        for _ in range(n):
            modelup.after_stop({"session_id": "s1"})

    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.fh, "state", "models"), exist_ok=True)
        p = mock.patch.object(modelup, "_send", return_value="tmux")
        self.sent = p.start()
        self.addCleanup(p.stop)
        with open(modelup._file("s1"), "w", encoding="utf-8") as f:
            f.write("{}")

    def test_a_fallback_is_reverted_after_the_first_stop_and_only_once(self):
        # T-12984: the refusal's own turn ends at its first Stop; the way back is not held for a second one
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        self.assertEqual([r["to"] for r in modelup.downgraded()], [OPUS5])
        self.stop()
        self.sent.assert_called_once_with("s1")
        self.stop(3)
        self.sent.assert_called_once_with("s1")

    def test_a_repeated_record_of_the_same_fallback_keeps_the_way_back_it_made(self):
        # T-12984: the switch hook records the same fallback again; that reset stops and sent, so the way back never came
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        self.stop(1)
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        d = modelup._load("s1")["down"]
        self.assertEqual((d["stops"], d["sent"] is not None), (1, True))
        self.sent.assert_called_once_with("s1")

    def test_a_way_back_that_cannot_be_sent_is_named_in_the_log(self):
        # T-12984: no SDK inbox or a pane not ready sends nothing, and the Stop left no trace of why
        self.sent.return_value = None
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        self.stop(1)
        self.assertIsNone(modelup._load("s1")["down"]["sent"])
        with open(os.path.join(modelup.c.state_dir(), "logs", "modelup.log"), encoding="utf-8") as f:
            self.assertIn("way back not sent", f.read())

    def test_the_log_keeps_its_newest_half_once_it_grows_past_its_cap(self):
        # T-12984 review: modelup.log has no unbounded growth: past LOG_MAX its older half goes, the new line stays
        path = os.path.join(modelup.c.state_dir(), "logs", "modelup.log")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("old line\n" * (modelup.LOG_MAX // 9 + 1000))
        self.assertGreater(os.path.getsize(path), modelup.LOG_MAX)
        modelup._note("s1", "fresh line")
        self.assertLessEqual(os.path.getsize(path), modelup.LOG_MAX)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(text.endswith("fresh line\n"), text[-80:])
        self.assertTrue(all(ln.endswith("old line") or ln.endswith("fresh line") for ln in text.splitlines()), "no cut line")

    def test_a_switch_the_user_made_is_not_reverted(self):
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        modelup.on_switch({"session_id": "s1", "from_model": OPUS5, "to_model": "claude-sonnet-5", "source": "command"})
        self.assertEqual(modelup.downgraded(), [])
        self.stop(3)
        self.sent.assert_not_called()

    def test_a_refusal_again_after_the_switch_back_ends_the_attempts(self):
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        self.stop(2)
        modelup.on_switch({"session_id": "s1", "from_model": OPUS5, "to_model": FABLE, "source": "command"})
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        self.stop(4)
        self.sent.assert_called_once_with("s1")
        self.assertTrue(modelup.downgraded()[0]["gave_up"])

    def test_nothing_is_reverted_when_the_setting_is_off(self):
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        modelup.set_newest(False)
        self.stop(3)
        self.sent.assert_not_called()

    def test_real_stops_with_a_transcript_count_and_send_the_way_back(self):
        transcript = os.path.join(self.fh, "transcript.jsonl")
        with open(transcript, "w", encoding="utf-8") as f:
            f.write('{"type":"assistant"}\n')
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        pl = {"session_id": "s1", "transcript_path": transcript}
        modelup.after_stop(pl)
        modelup.after_stop(pl)
        d = modelup._load("s1")["down"]
        self.assertEqual(d["stops"], 2)
        self.assertIsNotNone(d["sent"])
        self.sent.assert_called_once_with("s1")

    def test_a_stop_payload_without_session_id_still_counts_on_the_transcripts_session(self):
        # T-12984: the lead's record sat at stops 0 for hours while the Stop hook ran its modelup mark; a payload whose
        # session_id is missing returned before the record was read, so the way back never came
        transcript = os.path.join(self.fh, "s1.jsonl")
        with open(transcript, "w", encoding="utf-8") as f:
            f.write('{"type":"assistant"}\n')
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        modelup.after_stop({"transcript_path": transcript})
        self.assertEqual(modelup._load("s1")["down"]["stops"], 1)


SUSPENDED = ('Please run /login · API Error: 403 model: "claude-opus-5-5" is suspended for this organization until '
             '2026-12-10T07:24:36Z. The suspension is temporary.')


class ErrorFailover(Rig):
    """T-12984 step 2: a Stop whose last turn is an API error (a 403 suspension, a usage limit, a credit balance) does not
    send the way back into the same error: a suspended model is pinned to the fallback, a limit or no credit hands the
    run to the second account (accounts' pool)."""

    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.fh, "state", "models"), exist_ok=True)
        p = mock.patch.object(modelup, "_send", return_value="tmux")
        self.sent = p.start()
        self.addCleanup(p.stop)
        self.transcript = os.path.join(self.fh, "s1.jsonl")
        with open(modelup._file("s1"), "w", encoding="utf-8") as f:
            f.write("{}")

    def turn(self, text):
        """The transcript: an earlier good turn, then the API error as the session's last assistant entry."""
        rows = [{"type": "assistant", "message": {"model": "claude-fable-5-1", "content": [{"type": "text", "text": "ok"}]}},
                {"type": "assistant", "isApiErrorMessage": True,
                 "message": {"model": "<synthetic>", "content": [{"type": "text", "text": text}]}}]
        with open(self.transcript, "w", encoding="utf-8") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows))

    def stop(self, n=1):
        for _ in range(n):
            modelup.after_stop({"session_id": "s1", "transcript_path": self.transcript})

    def test_a_403_suspension_switches_only_this_session_and_writes_no_machine_pin(self):
        # T-12984: the live session is switched to its fallback once, the way back is never sent into the suspension, and
        # models.json is not written: a suspension is one session's, so no other session's start moves to the fallback
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.turn(SUSPENDED)
        self.stop(3)
        self.sent.assert_called_once_with("s1", "claude-opus-4-8")
        self.assertIsNone(modelup.pinned())
        self.assertIsNotNone(modelup._load("s1")["error"]["sent"])

    def test_a_switch_that_cannot_be_sent_is_named_in_the_log_and_sent_at_the_next_stop(self):
        # T-12984 review: a failed send is logged, never a silent skip, and the next Stop tries again while the error stands
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.sent.return_value = None
        self.turn(SUSPENDED)
        self.stop(1)
        self.assertIsNone(modelup._load("s1")["error"]["sent"])
        with open(os.path.join(modelup.c.state_dir(), "logs", "modelup.log"), encoding="utf-8") as f:
            self.assertIn("switch to claude-opus-4-8 not sent", f.read())
        self.sent.return_value = "tmux"
        self.stop(1)
        self.sent.assert_called_with("s1", "claude-opus-4-8")
        self.assertIsNotNone(modelup._load("s1")["error"]["sent"])

    def test_a_credit_error_keeps_its_account_out_a_day_not_the_five_hour_guess(self):
        # T-12984 review: a credit balance has no reset time, so the account returns after a day, not in five hours
        self.turn("Credit balance is too low to access the Anthropic API. Please go to Plans & Billing.")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}) as fo:
            self.stop(1)
        self.assertGreaterEqual(fo.call_args.kwargs["until"], time.time() + 23 * 3600)

    def test_drive_is_blocked_for_a_limit_and_for_an_unswitched_suspension_only(self):
        # T-12984 review: the drive pushes nothing into a limit (the account is out) or a 403 not yet switched; a 403
        # whose switch was sent may continue on the fallback
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.turn("You've hit your limit · resets 3am (UTC)")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}):
            self.stop(1)
        self.assertTrue(modelup.drive_blocked("s1", self.transcript))
        self.turn(SUSPENDED)
        self.sent.return_value = None
        self.stop(1)
        self.assertTrue(modelup.drive_blocked("s1", self.transcript), "not switched: the drive waits")
        self.sent.return_value = "tmux"
        self.stop(1)
        self.assertFalse(modelup.drive_blocked("s1", self.transcript), "switched: the drive may continue on the fallback")
        self.assertFalse(modelup.drive_blocked(None, self.transcript), "no session_id: the transcript's name decides")
        self.write([{"type": "assistant", "message": {"model": "claude-opus-4-8", "content": [{"type": "text", "text": "ok"}]}}])
        self.assertFalse(modelup.drive_blocked("s1", self.transcript), "a clean turn")

    def test_a_limit_whose_recorded_reset_has_passed_resumes_the_drive(self):  # T-14059
        self.turn("You've hit your limit · resets 3am (UTC)")
        with mock.patch.object(accounts, "reset_passed", return_value=False):
            self.assertTrue(modelup.drive_blocked("s1", self.transcript), "the limit still stands: the drive waits")
        with mock.patch.object(accounts, "reset_passed", return_value=True):
            self.assertFalse(modelup.drive_blocked("s1", self.transcript), "reset passed: the drive resumes")

    def test_newest_off_writes_no_note_on_each_stop(self):
        # T-12984 review: the per-Stop 'newest is off' line is gone; the log keeps what was done, not each Stop
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        modelup.set_newest(False)
        self.stop(3)
        path = os.path.join(modelup.c.state_dir(), "logs", "modelup.log")
        self.assertFalse(os.path.exists(path) and "newest is off" in open(path, encoding="utf-8").read())
        self.sent.assert_not_called()

    def test_a_suspension_without_the_quotes_or_the_colon_is_classified(self):
        # T-12984: the error the user reported reads 'model claude-opus-5-5 is suspended', with no colon and no quotes
        self.turn("API Error: 403 model claude-opus-5-5 is suspended for this organization")
        self.assertEqual(modelup.transcript_api_error(self.transcript)[:2], ("suspended", "claude-opus-5-5"))

    def test_a_usage_limit_still_marks_the_account_out_with_newest_off(self):
        # T-12984: newest off returned before the error was read, so a limit never marked the account out
        modelup.set_newest(False)
        self.turn("You've hit your limit · resets 3am (UTC)")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}) as fo:
            self.stop(1)
        fo.assert_called_once()
        self.sent.assert_not_called()

    def test_a_usage_limit_hands_the_run_to_the_second_account(self):
        self.turn("You've hit your limit · resets 3am (UTC)")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}) as fo:
            self.stop(1)
        fo.assert_called_once()
        self.sent.assert_not_called()

    def test_a_credit_balance_error_hands_the_run_to_the_second_account(self):
        self.turn("Credit balance is too low to access the Anthropic API. Please go to Plans & Billing.")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}) as fo:
            self.stop(1)
        fo.assert_called_once()
        self.sent.assert_not_called()

    def write(self, rows):
        with open(self.transcript, "w", encoding="utf-8") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows))

    def test_a_quoted_403_in_an_ordinary_reply_is_not_an_error(self):
        # the review finding: an ordinary reply that quotes the 403 (a log, a test, a discussion) is no API error
        self.write([{"type": "assistant", "message": {"model": "claude-fable-5-1",
                                                       "content": [{"type": "text", "text": "Quoting: " + SUSPENDED}]}}])
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.assertIsNone(modelup.transcript_api_error(self.transcript))
        self.stop(3)
        self.assertIsNone(modelup.pinned())
        self.sent.assert_called_once_with("s1")

    def test_a_real_api_error_entry_still_classifies_as_a_suspension(self):
        self.turn(SUSPENDED)
        self.assertEqual(modelup.transcript_api_error(self.transcript)[:2], ("suspended", "claude-opus-5-5"))

    def test_a_model_name_with_other_characters_is_refused_and_pins_nothing(self):
        self.turn('Please run /login · API Error: 403 model: "claude-opus-5-5; x" is suspended for this organization')
        self.assertIsNone(modelup.transcript_api_error(self.transcript))
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.stop(1)
        self.assertIsNone(modelup.pinned())

    def test_a_suspension_of_a_model_the_session_was_not_moved_from_takes_the_family_below(self):
        # the session's fallback is for another model: this one's family below is the working model it switches to
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.turn(SUSPENDED.replace("claude-opus-5-5", "claude-sonnet-5"))
        self.stop(1)
        self.sent.assert_called_once_with("s1", "haiku")
        self.assertIsNone(modelup.pinned())

    def test_downgraded_shows_the_suspension_and_the_switch_it_made(self):
        # T-12984 step 3: the band and models status name what was done about the error, not only the drop
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.turn(SUSPENDED)
        self.stop(1)
        rows = modelup.downgraded()
        self.assertEqual(len(rows), 1, rows)
        self.assertEqual(rows[0]["error"], "suspended")
        self.assertIn("switched to claude-opus-4-8", rows[0]["did"])
        self.assertIn(modelup.WAY_BACK, rows[0]["way_back"])

    def test_downgraded_shows_a_limit_with_the_second_account_it_moved_to(self):
        # a limit leaves no fallback record, so the row is an error-only row (from and to are None)
        self.turn("You've hit your limit · resets 3am (UTC)")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}):
            self.stop(1)
        rows = modelup.downgraded()
        self.assertEqual(len(rows), 1, rows)
        self.assertEqual(rows[0]["error"], "limit")
        self.assertIn("marked out; the next start uses b", rows[0]["did"])
        self.assertIn(modelup.WAY_BACK, rows[0]["way_back"])

    def test_the_status_band_names_the_error_and_the_way_back(self):
        # T-12984 step 3: the watch band (watch._signals) shows an error-only row with what was done and the way back
        from sampo import watch
        self.turn("You've hit your limit · resets 3am (UTC)")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}):
            self.stop(1)
        texts = [s["text"] for s in watch._signals({}, {}, None)]  # p=None: no project reads, the band row is all it needs
        band = [t for t in texts if t.startswith("session s1")]
        self.assertEqual(len(band), 1, texts)
        self.assertIn("limit", band[0])
        self.assertIn("marked out; the next start uses b", band[0])
        self.assertIn(modelup.WAY_BACK, band[0])

    def test_a_403_in_one_session_leaves_another_sessions_record_and_way_back_alone(self):
        # T-12984 review item 1: s1's 403 touches s1's record; s2's down record and its way back are its own. This test
        # passes before the change as well: a stop of s1 never wrote s2's record, and the guard keeps it that way.
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        other = os.path.join(self.fh, "s2.jsonl")
        with open(other, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "message": {"model": "claude-fable-5-1",
                                                                  "content": [{"type": "text", "text": "ok"}]}}) + "\n")
        with open(modelup._file("s2"), "w", encoding="utf-8") as f:
            json.dump({"down": {"from": "claude-opus-5-5", "to": "claude-opus-4-8", "source": "auto", "ts": time.time(),
                                "stops": 0, "compacted": False, "sent": None}}, f)
        self.turn(SUSPENDED)
        self.stop(1)
        for _ in range(2):
            modelup.after_stop({"session_id": "s2", "transcript_path": other})
        st2 = modelup._load("s2")
        self.assertNotIn("error", st2)
        self.assertEqual(st2["down"]["to"], "claude-opus-4-8")
        self.sent.assert_any_call("s2")  # s1's suspension also switches s1 (its own call), never s2

    def test_a_clean_turn_after_the_switch_clears_the_error_and_sends_the_way_back(self):
        # the switched session's next clean turn clears its error record, and the way back to best follows that turn
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.turn(SUSPENDED)
        self.stop(1)
        self.sent.assert_called_once_with("s1", "claude-opus-4-8")
        self.write([{"type": "assistant", "message": {"model": "claude-opus-4-8",
                                                       "content": [{"type": "text", "text": "back to work"}]}}])
        self.stop(1)
        self.assertNotIn("error", modelup._load("s1"))
        self.sent.assert_called_with("s1")

    def test_a_suspension_after_a_way_back_ends_the_attempts(self):
        # refused again after the way back: the switch to the fallback stands, and no second way back is tried
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.stop(1)
        self.sent.assert_called_once_with("s1")
        self.turn(SUSPENDED)
        self.stop(1)
        self.assertTrue(modelup._load("s1")["gave_up"])
        self.sent.assert_called_with("s1", "claude-opus-4-8")
        self.stop(2)
        self.assertEqual(self.sent.call_count, 2)

    def test_a_users_own_pin_is_neither_overwritten_nor_cleared(self):
        # review item 1: `sampo models pin` is the user's; a 403 neither replaces it nor clears it
        modelup.set_pin("claude-user-pick")
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        self.turn(SUSPENDED)
        self.stop(1)
        self.assertEqual(modelup.pinned(), "claude-user-pick")
        self.assertIn("switched to claude-opus-4-8", modelup._load("s1")["error"]["did"])
        self.write([{"type": "assistant", "message": {"model": "claude-fable-5-1",
                                                       "content": [{"type": "text", "text": "back to work"}]}}])
        self.stop(1)
        self.assertEqual(modelup.pinned(), "claude-user-pick")

    def test_no_fallback_recorded_switches_to_the_family_below(self):
        # a 403 with no fallback on record switches the session to the family below the suspended model: never nothing
        self.turn(SUSPENDED)
        self.stop(1)
        rows = modelup.downgraded()
        self.assertEqual(len(rows), 1, rows)
        self.assertEqual(rows[0]["did"], "switched to sonnet")
        self.assertIsNone(modelup.pinned())
        self.sent.assert_called_once_with("s1", "sonnet")

    def test_the_way_back_wording_follows_the_kind_of_error(self):
        # review item 6: a limit resets, credit is added; the rest keep "once it works again"
        self.turn("You've hit your limit · resets 3am (UTC)")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}):
            self.stop(1)
        self.assertEqual(modelup.downgraded()[0]["way_back"], modelup.WAY_BACK + " after the limit resets")
        self.turn("Credit balance is too low to access the Anthropic API. Please go to Plans & Billing.")
        with mock.patch.object(accounts, "fail_over_dir", return_value={"name": "b"}):
            self.stop(1)
        self.assertEqual(modelup.downgraded()[0]["way_back"], modelup.WAY_BACK + " after credit is added")

    def test_an_oversized_last_entry_is_read_whole_so_an_older_403_is_not_the_current_error(self):
        # T-12984 review: an older 403, then an "ok" entry bigger than SCAN_BYTES: the window is cut before any whole
        # assistant entry, so the tail is read longer and the last entry decides (a clean reply), never the older 403
        big = {"type": "assistant", "message": {"model": "claude-fable-5-1",
                                                 "content": [{"type": "text", "text": "x" * (modelup.SCAN_BYTES + 4096)}]}}
        self.write([{"type": "assistant", "isApiErrorMessage": True,
                     "message": {"model": "<synthetic>", "content": [{"type": "text", "text": SUSPENDED}]}}, big])
        self.assertIsNone(modelup.transcript_api_error(self.transcript))
        self.stop(1)
        self.assertNotIn("error", modelup._load("s1"))
        self.sent.assert_not_called()

    def test_a_stop_without_a_transcript_keeps_the_recorded_error(self):
        # review item 5: a missing transcript is "unknown", so the record stays and the guard still sees its kind
        self.turn(SUSPENDED)
        self.stop(1)
        self.assertEqual(modelup._load("s1")["error"]["kind"], "suspended")
        modelup.after_stop({"session_id": "s1"})
        self.assertEqual(modelup._load("s1")["error"]["kind"], "suspended")
        self.assertEqual(modelup.error_kind("s1", None), "suspended")

    def test_one_stop_opens_the_transcript_once(self):
        # review item 3: the Stop reads the transcript once and shares the window with the refusal scan
        self.turn(SUSPENDED)
        real_open, seen = open, []

        def spy(path, *a, **k):
            if os.path.abspath(str(path)) == os.path.abspath(self.transcript):
                seen.append(path)
            return real_open(path, *a, **k)

        with mock.patch.object(modelup, "open", spy, create=True):
            self.stop(1)
        self.assertEqual(len(seen), 1, seen)


class Headless(Rig):
    """T-12984 review: a headless session is switched and sent back through its SDK inbox, one set_model request each, with
    the real _send (no mock): the channel the criterion names is exercised, not only the call to it."""
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.fh, "state", "models"), exist_ok=True)
        self.inbox = os.path.join(modelup._dir(), "sdk", "s1.jsonl")
        os.makedirs(os.path.dirname(self.inbox), exist_ok=True)
        open(self.inbox, "w", encoding="utf-8").close()
        self.transcript = os.path.join(self.fh, "s1.jsonl")
        env = mock.patch.dict(os.environ, {"CLAUDE_CODE_ENTRYPOINT": "sdk-cli"})
        env.start()
        self.addCleanup(env.stop)

    def requests(self):
        with open(self.inbox, encoding="utf-8") as f:
            return [json.loads(ln)["request"] for ln in f if ln.strip()]

    def test_a_suspension_switches_the_headless_session_through_its_inbox(self):
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        with open(self.transcript, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "isApiErrorMessage": True,
                                "message": {"model": "<synthetic>", "content": [{"type": "text", "text": SUSPENDED}]}}) + "\n")
        modelup.after_stop({"session_id": "s1", "transcript_path": self.transcript})
        modelup.after_stop({"session_id": "s1", "transcript_path": self.transcript})
        self.assertEqual(self.requests(), [{"subtype": "set_model", "model": "claude-opus-4-8"}])

    def test_the_way_back_is_a_set_model_to_best_through_the_same_inbox(self):
        modelup.on_switch({"session_id": "s1", "from_model": "claude-opus-5-5", "to_model": "claude-opus-4-8",
                           "source": "auto"})
        modelup.after_stop({"session_id": "s1"})
        self.assertEqual(self.requests(), [{"subtype": "set_model", "model": "best"}])


class SwitchBack(KeeperRig, HookCase):
    def switch(self, model=None):
        """modelup._send in this process, its state and tmux the fake's; the channel it used (None: none)."""
        env = {"FOREMAN_HOME": self.home, "PATH": self.env["PATH"]}
        with mock.patch.dict(os.environ, env):
            for k in ("FOREMAN_STATE", "FOREMAN_DRIVE_TASK", "CLAUDE_CODE_ENTRYPOINT"):
                os.environ.pop(k, None)
            return modelup._send("lead-1") if model is None else modelup._send("lead-1", model)

    def test_a_switch_to_a_named_model_types_that_model_into_the_live_pane(self):
        # a suspension's switch names its fallback; the way back names best (the test above)
        self.snap()
        self.assertEqual(self.switch("claude-opus-4-8"), "tmux")
        keys = self.keys()
        self.assertIn("/model claude-opus-4-8", keys[0])

    def test_the_switch_back_types_only_into_the_live_claude_pane_claude_here(self):
        self.snap()
        self.assertEqual(self.switch(), "tmux")
        keys = self.keys()
        self.assertEqual(len(keys), 2, keys)
        self.assertIn(modelup.WAY_BACK, keys[0])

    def test_the_switch_back_types_nothing_into_a_bash_pane_claude_here(self):
        self.snap()
        self.runs("bash")
        self.assertIsNone(self.switch())
        self.assertEqual(self.keys(), [])

    def test_the_switch_back_types_nothing_on_a_pid_mismatch_claude_here(self):
        other, _ = live_child(self)  # alive, but neither the snapshot's claude nor its parent
        self.snap()
        self.runs("claude", pid=other.pid)
        self.assertIsNone(self.switch())
        self.assertEqual(self.keys(), [])

    def test_the_switch_back_types_nothing_on_a_reused_pid_claude_here(self):
        self.snap(claude_start="1")
        self.assertIsNone(self.switch())
        self.assertEqual(self.keys(), [])

    def test_the_switch_back_types_nothing_without_a_claude_pid_claude_here(self):
        self.snap(pid=None)
        self.assertIsNone(self.switch())
        self.assertEqual(self.keys(), [])

    def test_the_switch_back_types_nothing_into_a_screen_that_is_no_claude_code_claude_here(self):
        self.snap()
        for screen in ("user@host:~$ \n", "some output\n\n❯ \n", "some output\n\n❯ half typed\n  ? for shortcuts\n",
                       "Do you want to proceed?\n  1. Yes\n  2. No\n  esc to cancel\n"):
            self.show_raw(screen)  # a shell, a bare prompt glyph, typed text, a dialog
            self.assertIsNone(self.switch(), screen)
        self.assertEqual(self.keys(), [])


class CodexFollowsStop(Rig):
    """T-3741: the Stop hook moves Codex to its newest listed version in the chosen family, before any early return for a session or transcript."""
    def setUp(self):
        super().setUp()
        os.environ.pop("CODEX_HOME", None)  # use the fixture HOME even inside Codex
        self.codex = os.path.join(self.home, ".codex")
        os.makedirs(self.codex)
        self.cfg = os.path.join(self.codex, "config.toml")
        self.cache = os.path.join(self.codex, "models_cache.json")
        with open(self.cache, "w", encoding="utf-8") as f:
            json.dump({"models": [{"slug": "gpt-6", "priority": 0},
                                  {"slug": "gpt-6-mini", "priority": 1},
                                  {"slug": "gpt-5-mini", "priority": 9}]}, f)

    def write_cfg(self, text):
        with open(self.cfg, "w", encoding="utf-8") as f:
            f.write(text)

    def read_cfg(self):
        with open(self.cfg, encoding="utf-8") as f:
            return f.read()

    def test_codex_follows_newest_at_stop(self):
        self.write_cfg('model = "gpt-5-mini"\n')
        self.assertIsNone(modelup.after_stop({"session_id": "sid-codex"}))  # no session file, no transcript
        self.assertEqual(self.read_cfg(), 'model = "gpt-6-mini"\n')

    def test_pinned_codex_stays_and_a_stop_without_session_is_quiet(self):
        self.write_cfg('model = "gpt-5-mini"\n')
        modelup.set_pin("gpt-5-mini", codex=True)
        modelup.after_stop({"session_id": "sid-codex"})
        self.assertEqual(self.read_cfg(), 'model = "gpt-5-mini"\n')

    def test_unreadable_cache_does_not_break_the_stop(self):
        self.write_cfg('model = "gpt-5-mini"\n')
        with open(self.cache, "w", encoding="utf-8") as f:
            f.write("{not json")
        self.assertIsNone(modelup.after_stop({}))
        self.assertEqual(self.read_cfg(), 'model = "gpt-5-mini"\n')


class ModelNameShape(Rig):
    """T-13706: a model name that is not one word (a space, control or shell text) reaches neither a pane nor an inbox,
    and a note keeps to one log line."""
    def setUp(self):
        super().setUp()
        self.sid = "sid-shape"
        self.inbox = os.path.join(modelup._dir(), "sdk", self.sid + ".jsonl")
        os.makedirs(os.path.dirname(self.inbox), exist_ok=True)
        open(self.inbox, "w").close()
        self.enterContext(mock.patch.object(modelup.c, "headless", return_value=True))

    def switch(self, to):
        modelup.on_switch({"session_id": self.sid, "from_model": "claude-sonnet-4-6", "to_model": to, "source": "auto"})
        return modelup._load(self.sid).get("down")

    def test_a_fallback_with_extra_text_is_not_recorded_and_a_valid_one_is(self):
        self.assertIsNone(self.switch("claude-haiku-4-5 extra text"))
        self.assertEqual((self.switch("claude-haiku-4-5") or {}).get("to"), "claude-haiku-4-5")

    def test_send_reaches_the_inbox_only_for_one_word(self):
        self.assertIsNone(modelup._send(self.sid, "best extra"))
        with open(self.inbox, encoding="utf-8") as f:
            self.assertEqual(f.read(), "")
        self.assertEqual(modelup._send(self.sid, "claude-haiku-4-5"), "sdk")
        with open(self.inbox, encoding="utf-8") as f:
            self.assertEqual(len(f.read().splitlines()), 1)

    def test_a_note_with_a_newline_writes_one_log_line(self):
        log = os.path.join(modelup.c.state_dir(), "logs", "modelup.log")
        modelup._note("sid\nwith newline", "first\nsecond")
        with open(log, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertTrue(lines[-1].endswith("with newline first second"), lines[-1])
