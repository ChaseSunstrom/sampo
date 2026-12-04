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

from sampo import modelup, setup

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

    def test_a_fallback_is_reverted_on_the_second_stop_and_only_once(self):
        modelup.on_switch({"session_id": "s1", "from_model": FABLE, "to_model": OPUS5, "source": "auto"})
        self.assertEqual([r["to"] for r in modelup.downgraded()], [OPUS5])
        self.stop()
        self.sent.assert_not_called()
        self.stop(3)
        self.sent.assert_called_once_with("s1")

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


class SwitchBack(KeeperRig, HookCase):
    def switch(self):
        """modelup._send in this process, its state and tmux the fake's; the channel it used (None: none)."""
        env = {"FOREMAN_HOME": self.home, "PATH": self.env["PATH"]}
        with mock.patch.dict(os.environ, env):
            for k in ("FOREMAN_STATE", "FOREMAN_DRIVE_TASK", "CLAUDE_CODE_ENTRYPOINT"):
                os.environ.pop(k, None)
            return modelup._send("lead-1")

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
