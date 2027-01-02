"""T-5769: the keeper in `sampo keeper` (the refresh of the lead sessions): what each pane state gets, and the 30-minute
limit per pane. The rig (a fake tmux that answers capture-pane from a file) is test_keeper's."""
# map-links: plugin/lib/sampo/session.py plugin/lib/sampo/verbs/sessions.py
import json
import os
import subprocess
import threading
import unittest

import test_claims_remote as tcr
from helpers import SampoTestCase
from test_hooks import HookCase
from test_keeper import KeeperRig

from sampo import claims

SESSIONS = 6


class ManyClones(tcr.ClaimsCase):
    """T-3320: any number of sessions, each in its own clone (or machine), take a task between them with no duplicate:
    the remote's compare-and-swap picks one holder however many race, and the rest see who it is."""

    def together(self, fns):
        """Every fn at once behind one barrier; their answers by index."""
        out, gate = {}, threading.Barrier(len(fns))

        def run(i, fn):
            gate.wait()
            out[i] = fn()
        ts = [threading.Thread(target=run, args=(i, f)) for i, f in enumerate(fns)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        return out

    def test_n_clones_racing_for_one_task_give_exactly_one_holder(self):
        rs = [self.clone(f"n{i}") for i in range(SESSIONS)]
        for n in range(3):
            key = f"T-30{n}"
            out = self.together([lambda r=r: r.take(key, now=tcr.T0) for r in rs])
            won = [i for i, x in out.items() if x["result"] == "taken"]
            self.assertEqual(len(won), 1, out)
            self.assertTrue(all(x["result"] in ("held", "lost") for i, x in out.items() if i not in won), out)
            self.assertEqual([r.release(key)["result"] for i, r in enumerate(rs) if i not in won], ["held"] * (SESSIONS - 1),
                             "only the holder may let go")
            self.assertEqual(rs[won[0]].release(key)["result"], "released")

    def test_different_tasks_taken_at_once_all_land_and_every_clone_sees_them_all(self):
        rs = [self.clone(f"m{i}") for i in range(SESSIONS)]
        out = self.together([lambda i=i, r=r: r.take(f"T-40{i}", now=tcr.T0) for i, r in enumerate(rs)])
        self.assertEqual([x["result"] for x in out.values()], ["taken"] * SESSIONS, out)
        for r in rs:
            self.assertEqual(sorted(x["key"] for x in r.list(now=tcr.T0)), [f"T-40{i}" for i in range(SESSIONS)])


class OneRepo(SampoTestCase):
    """T-3320 and T-3323: sessions on one repo share durable state, not memory: tasks, plans (criteria and steps) and
    decisions are files under the project's state folder, so concurrent sessions never duplicate a task id and a later
    session reads what an earlier one wrote; `sampo sync on` mirrors them into the repo's .sampo, which another clone
    (or machine) imports once it has the commit."""

    def new(self, title, cwd=None, env=None):
        r = self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "it holds :: true", "--step", "do it",
                    "--json", cwd=cwd, env=env)
        return json.loads(r.stdout)["id"]

    def test_sessions_creating_tasks_at_once_never_share_an_id(self):
        ids, gate = [], threading.Barrier(SESSIONS)

        def run(i):
            gate.wait()
            ids.append(self.new(f"parallel task {i}", env={"CLAUDE_CODE_SESSION_ID": f"sess-{i}"}))
        ts = [threading.Thread(target=run, args=(i,)) for i in range(SESSIONS)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(len(ids), SESSIONS)
        self.assertEqual(len(set(ids)), SESSIONS, ids)
        shown = self.fm("task", "show", *sorted(ids), "--json").stdout
        for i in range(SESSIONS):
            self.assertIn(f"parallel task {i}", shown)

    def test_a_later_session_reads_the_plan_and_decision_an_earlier_one_wrote(self):
        tid = self.new("shared work", env={"CLAUDE_CODE_SESSION_ID": "first"})
        self.fm("decide", "use the shared store", "--why", "two sessions must agree", "--task", tid,
                env={"CLAUDE_CODE_SESSION_ID": "first"})
        self.fm("task", "ac", tid, "check", "1", "--evidence", "true", "exit 0", env={"CLAUDE_CODE_SESSION_ID": "first"})
        shown = self.fm("task", "show", tid, "--json", env={"CLAUDE_CODE_SESSION_ID": "second"}).stdout
        self.assertEqual([x["checked"] for x in json.loads(shown)["criteria"]], [True], "the first session's proof status")
        self.assertIn("it holds", shown, "the plan's criteria")
        self.assertIn("do it", shown, "the plan's steps")
        self.assertIn("use the shared store", self.fm("decide", "--list", env={"CLAUDE_CODE_SESSION_ID": "second"}).stdout)

    def test_another_clone_imports_the_mirror_the_first_committed(self):
        tid = self.new("shared work")
        self.fm("decide", "use the shared store", "--why", "two sessions must agree", "--task", tid)
        self.fm("sync", "on")
        mirror = os.path.join(self.repo, ".sampo")
        self.assertTrue(os.path.isdir(os.path.join(mirror, "tasks")), os.listdir(self.repo))
        with open(os.path.join(mirror, "decisions.md"), encoding="utf-8") as f:
            self.assertIn("use the shared store", f.read())
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run([*git, "add", "-f", ".sampo"], cwd=self.repo, check=True)
        subprocess.run([*git, "commit", "-qm", "mirror"], cwd=self.repo, check=True, capture_output=True)
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "clone", "-q", self.repo, other], check=True, capture_output=True)
        env = {"FOREMAN_HOME": os.path.join(self.tmp, "other-home")}
        os.makedirs(env["FOREMAN_HOME"])
        self.fm("init", cwd=other, env=env)
        self.fm("sync", "import", cwd=other, env=env)
        shown = self.fm("task", "show", tid, "--json", cwd=other, env=env).stdout
        self.assertIn("it holds", shown)
        self.assertIn("do it", shown)


class KeeperPaneStates(KeeperRig, HookCase):
    PROMPTS = {
        "idle": ("❯ \n  ? for shortcuts\n", "sent"),
        "idle in a box": ("╭──────╮\n│ >    │\n╰──────╯\n  ? for shortcuts\n", "sent"),
        "typed": ("❯ fix the thing\n  ? for shortcuts\n", "typed"),
        "dialog": ("Allow this edit?\n ❯ 1. Yes\n   2. No\n Esc to cancel\n", "dialog"),
        "busy": ("✻ Thinking… (3s · esc to interrupt)\n❯ \n", "busy"),
        "no prompt": ("$ ls\nfile\n", "not a Claude Code screen"),  # T-5769 review: a shell, not Claude Code
    }

    def test_keeper_each_pane_state_gets_what_it_should(self):
        self.queued()
        for name, (screen, want) in self.PROMPTS.items():
            with self.subTest(name):
                import os
                for f in (self.log, self.state_path()):
                    if os.path.exists(f):
                        os.unlink(f)
                self.show_raw(screen)
                self.snap()
                row = self.keep()["sessions"][0]
                self.assertEqual(row["action"] if want == "sent" else row["why"], want, row)
                self.assertEqual(len(self.keys()), 2 if want == "sent" else 0)

    def test_keeper_thirty_minutes_per_pane_not_per_machine(self):
        self.queued()
        self.snap(sid="a", pane="%7")
        self.snap(sid="b", pane="%8")
        self.assertEqual([r["action"] for r in self.keep()["sessions"]], ["sent", "sent"])
        self.assertEqual(len(self.keys()), 4)
        self.assertEqual([r["action"] for r in self.keep()["sessions"]], ["skipped", "skipped"])
        self.assertEqual(len(self.keys()), 4)

    def test_keeper_a_dry_run_types_nothing_and_records_nothing(self):
        import os
        self.queued()
        self.snap()
        row = self.keep("--dry")["sessions"][0]
        self.assertEqual(row["action"], "would send")
        self.assertEqual(self.keys(), [])
        self.assertFalse(os.path.exists(self.state_path()))


class Refresh(KeeperRig, HookCase):
    SID = "lead-1"

    def setUp(self):
        super().setUp()
        import time
        from unittest import mock
        from sampo import bus, core, hooks, session
        self.mock, self.bus, self.c, self.hooks, self.mod = mock, bus, core, hooks, session
        self.p = core.find_project(self.repo)
        self.owner = f"{bus.host_id()}|{self.proc.pid}|{self.start}"
        for patch in (mock.patch.dict(os.environ, dict(self.env, TMUX_PANE=self.PANE)),
                      mock.patch.object(bus, "claude_proc", return_value=self.owner)):
            patch.start()
            self.addCleanup(patch.stop)
        hooks._write_gate(self.p, {"drive": {self.SID: {"turn_at": time.time() - 30}}, "evidence": []})
        self.beat()
        self.stop_at([])

    def beat(self, model="Sonnet", **kw):
        self.snap(project=self.p.slug, model=model, version="2.1.100", **kw)

    def stop_at(self, tasks):
        self.mod.record_stop({"session_id": self.SID, "background_tasks": tasks}, True)

    def apply_refresh(self):
        return self.mod.refresh(self.p, self.SID, apply=True)

    def test_refresh_preview_by_default_and_one_explicit_target(self):
        rows = self.mod.refresh(self.p)
        self.assertEqual(rows[0]["action"], "preview", rows)
        self.assertEqual(rows[0]["command"], "/model claude-opus-5-6")
        self.assertFalse(os.path.exists(self.mod._refresh_path(self.SID, "refresh")))
        for given in (None, "../wrong", "a b"):
            with self.assertRaises(ValueError):
                self.mod.refresh(self.p, given, apply=True)
        self.assertEqual(self.mod.refresh(self.p, "other", apply=True), [])
        self.assertEqual(self.keys(), [])

    def test_refresh_waits_for_a_helpers_running_job(self):
        # T-14547: the refresh would cut off a background run that a subagent of this session started
        job = {"session_id": self.SID, "id": "child"}
        self.hooks._event(dict(job, kind="bg_start", job_owner="sub1"))
        self.assertEqual(self.apply_refresh()[0]["why"], "work started or running")
        self.assertEqual(self.keys(), [])
        self.hooks._event(dict(job, kind="bg_done"))
        self.assertEqual(self.apply_refresh()[0]["action"], "sent")

    def test_refresh_cannot_type_over_the_designated_lead_even_if_selected(self):
        with self.mock.patch.dict(os.environ, {"SAMPO_LEAD_SID": self.SID}):
            row, = self.apply_refresh()
            self.assertEqual(row["action"], "skipped")
            self.assertIn("lead", row["why"])
            self.assertEqual(self.keys(), [])

    def test_refresh_cli_refuses_apply_without_selection(self):
        self.assertNotEqual(self.fm("sessions", "refresh", "--apply", env=self.env, check=False).returncode, 0)
        rows = self.fm_json("sessions", "refresh", env=self.env)["sessions"]
        self.assertEqual(rows[0]["session"], self.SID)
        self.assertNotEqual(rows[0]["action"], "sent")
        self.assertEqual(self.keys(), [])

    def test_refresh_model_then_effort_only_on_fresh_matching_snapshot(self):
        self.assertEqual(self.apply_refresh()[0]["action"], "sent")
        self.apply_refresh()
        self.beat(age_s=3)
        self.apply_refresh()
        self.assertEqual(self.keys(), ["send-keys -t %7 -l /model claude-opus-5-6", "send-keys -t %7 Enter"])
        self.beat("Opus 5.6", age_s=1)
        self.assertEqual(self.apply_refresh()[0]["action"], "sent")
        self.assertEqual(self.keys()[-2:], ["send-keys -t %7 -l /effort high", "send-keys -t %7 Enter"])
        self.beat("Opus 5.6", age_s=0)
        self.apply_refresh()
        self.assertEqual(len(self.keys()), 4)

    def test_refresh_opus_5_5_is_moved_and_near_miss_names_are_not_done(self):
        # T-15531: a session still on Opus 5.5 is not done; a name that only resembles 5.6 is not that model either
        for shown in ("Opus 5.5", "claude-opus-5-5", "Opus 5.60", "Opus 5.6-preview", "Opus 5.6x", "Sonnet 5.6"):
            with self.subTest(shown=shown):
                record = self.mod._refresh_path(self.SID, "refresh")
                if os.path.exists(record):
                    os.remove(record)  # the previous delivery to this owner would otherwise read as already sent
                self.beat(shown, age_s=0)
                before = len(self.keys())
                row, = self.apply_refresh()
                self.assertEqual(row["action"], "sent", row)
                self.assertEqual(row["command"], "/model claude-opus-5-6", row)
                self.assertEqual(self.keys()[before:], ["send-keys -t %7 -l /model claude-opus-5-6", "send-keys -t %7 Enter"])

    def test_refresh_sampo_effort_is_xhigh(self):
        self.beat("Claude Opus 5.6")
        with self.mock.patch.object(self.c, "foreman_home", return_value=self.repo), \
                self.mock.patch.object(self.c, "state_dir", return_value=os.path.dirname(self.sessions)):
            self.assertEqual(self.apply_refresh()[0]["command"], "/effort xhigh")
        self.assertIn("send-keys -t %7 -l /effort xhigh", self.keys())

    def test_refresh_restart_only_for_a_confirmed_native_update_and_only_once(self):
        self.show_raw("❯ \n  ? for shortcuts\nUpdate installed · /restart")
        versions = os.path.join(self.bin, "versions")
        os.mkdir(versions)
        path = os.path.join(self.bin, "claude")
        for version in ("2.1.100", "2.1.101"):
            target = os.path.join(versions, version)
            with open(target, "w") as f:
                f.write("#!/bin/sh\nexit 1\n")
            os.chmod(target, 0o700)
            if os.path.islink(path):
                os.unlink(path)
            os.symlink(target, path)
            self.apply_refresh()
            if version == "2.1.100":
                self.assertEqual(self.keys(), [])
        self.beat(age_s=2)
        self.apply_refresh()
        self.assertEqual(self.keys(), ["send-keys -t %7 -l /restart", "send-keys -t %7 Enter"])

    def test_refresh_never_types_into_busy_typed_dialog_or_foreign_panes(self):
        for name, (body, _) in KeeperPaneStates.PROMPTS.items():
            if not name.startswith("idle"):
                self.show_raw(body)
                self.apply_refresh()
        self.show_raw("❯ \n  ? for shortcuts · 2 background tasks")
        self.apply_refresh()
        self.show()
        self.runs("bash")
        self.apply_refresh()
        self.runs("claude", pid=99999999)
        self.apply_refresh()
        self.assertEqual(self.keys(), [])

    def test_refresh_rejects_unknown_busy_or_stale_stop_and_new_turn(self):
        import time
        for tasks in (None, [{}], "unknown"):
            self.stop_at(tasks)
            self.apply_refresh()
        with self.mock.patch.object(self.mod.time, "time", return_value=time.time() - 350):
            self.stop_at([])
        self.apply_refresh()
        self.stop_at([])
        with self.mock.patch.object(self.hooks, "_running", return_value=["job"]):
            self.apply_refresh()
        self.hooks._write_gate(self.p, {"drive": {self.SID: {"turn_at": time.time() + 1}}, "evidence": []})
        self.apply_refresh()
        self.assertEqual(self.keys(), [])

    def test_refresh_no_foreign_owner_even_with_a_reused_pane_or_changed_project(self):
        with self.mock.patch.object(self.bus, "claude_proc", return_value="unrelated"):
            self.stop_at([])
        self.apply_refresh()
        self.stop_at([])
        self.beat(cwd=self.tmp)
        self.apply_refresh()
        self.beat(age_s=301)
        self.apply_refresh()
        self.beat()
        self.beat(sid="another")
        self.apply_refresh()
        self.assertEqual(self.keys(), [])

    def test_refresh_asks_tmuxpane_ready(self):  # T-5453: a refusal by the shared check sends nothing, even on an idle screen
        from sampo import tmuxpane
        self.show()  # an empty input box: the screen alone would let the refresh type
        with self.mock.patch.object(tmuxpane, "ready", return_value=(False, "typed")) as ready, \
                self.mock.patch.object(tmuxpane, "send", return_value=True) as send:
            rows = self.apply_refresh()
        ready.assert_called_once()
        self.assertEqual(ready.call_args[0][0], self.PANE)
        self.assertTrue(ready.call_args[1].get("selected"), "the explicit refresh may target a pane the automatic callers may not")
        send.assert_not_called()
        self.assertEqual(rows[0]["action"], "skipped", rows)
        self.assertEqual(self.keys(), [])

    def test_refresh_rechecks_late_ownership_change_failed_send_is_never_repeated(self):
        from sampo import tmuxpane
        with self.mock.patch.object(tmuxpane, "ready", side_effect=[(True, ""), (False, "typed")]):
            self.assertEqual(self.apply_refresh()[0]["action"], "skipped")
        self.assertEqual(self.keys(), [])
        with self.mock.patch.object(tmuxpane, "send", return_value=False) as send:
            self.assertEqual(self.apply_refresh()[0]["action"], "skipped")
            self.beat(age_s=2)
            self.apply_refresh()
            send.assert_called_once()

    def test_refresh_declines_untrusted_or_active_projects(self):
        with self.mock.patch.object(self.c, "consent_overridden", return_value=True):
            self.apply_refresh()
        with self.mock.patch.object(self.c, "active_brief_fast", return_value=True):
            self.apply_refresh()
        with self.mock.patch.object(self.c, "panicked", return_value=True):
            self.apply_refresh()
        with self.mock.patch.object(self.c, "read_meta", return_value={"paused": True}):
            self.apply_refresh()
        self.assertEqual(self.keys(), [])

    def test_refresh_turn_or_pane_changes_during_the_reservation(self):
        from sampo import tmuxpane
        with self.mock.patch.object(tmuxpane, "ready", side_effect=[(True, ""), (True, ""), (False, "typed")]):
            self.assertEqual(self.apply_refresh()[0]["action"], "skipped")
        self.assertEqual(self.keys(), [])

    def test_refresh_stop_hook_withdraws_idle_permission_on_a_hold(self):
        h = self.hooks
        with self.mock.patch.object(h, "_oneoff", return_value=False), \
                self.mock.patch.object(h, "_headless", return_value=False), \
                self.mock.patch("sampo.sessum.spawn_detached"), self.mock.patch("sampo.keeper.after_stop", return_value=""), \
                self.mock.patch("sampo.modelup.after_stop"), \
                self.mock.patch.object(h, "_stop", side_effect=[{"decision": "block"}, {}]):
            payload = {"session_id": self.SID, "cwd": self.repo, "background_tasks": []}
            h.stop(payload)
            self.apply_refresh()
            self.assertEqual(self.keys(), [])
            h.stop(payload)
            self.assertEqual(self.apply_refresh()[0]["action"], "sent")


class Panes(unittest.TestCase):  # T-14201: `sampo panes` with a fake tmux listing and fake screens
    def run_panes(self, listing, screens, now):
        import contextlib
        import io
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from sampo import tmuxpane
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        buf = io.StringIO()
        with mock.patch.object(tmuxpane, "_panes_listing", return_value=listing), \
                mock.patch.object(tmuxpane, "screen", side_effect=lambda pane: screens.get(pane)), \
                mock.patch("sampo.core.state_dir", return_value=tmp.name), mock.patch("time.time", return_value=now), \
                contextlib.redirect_stdout(buf):
            tmuxpane.cmd_panes(SimpleNamespace(json=True))
        return json.loads(buf.getvalue())

    IDLE, BUSY = "? for shortcuts\n> ", "? for shortcuts\nesc to interrupt"
    LISTING = [("%1", "claude", "/a"), ("%2", "node", "/b"), ("%3", "bash", "/c")]

    def test_two_agent_panes_are_listed_and_the_shell_is_not(self):
        out = self.run_panes(self.LISTING, {"%1": self.IDLE, "%2": self.BUSY, "%3": "$ ls"}, 1000)
        self.assertEqual([(r["pane"], r["state"]) for r in out["panes"]], [("%1", "idle"), ("%2", "busy")])

    def cmd_panes_row(self, root, listing, screen_text, now):
        """T-14201: one `sampo panes --json` pass over `listing` with `screen_text` on every pane; its first row."""
        from unittest import mock
        from sampo import tmuxpane
        from types import SimpleNamespace
        import contextlib
        import io
        buf = io.StringIO()
        with mock.patch.object(tmuxpane, "_panes_listing", return_value=listing), \
                mock.patch.object(tmuxpane, "screen", return_value=screen_text), \
                mock.patch("sampo.core.state_dir", return_value=root), mock.patch("time.time", return_value=now), \
                contextlib.redirect_stdout(buf):
            tmuxpane.cmd_panes(SimpleNamespace(json=True))
        return json.loads(buf.getvalue())["panes"][0]

    def test_since_holds_across_an_unchanged_run_and_moves_on_a_change(self):
        import tempfile
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        def run(screen_text, now):
            return self.cmd_panes_row(tmp.name, [("%1", "claude", "/a")], screen_text, now)["since"]
        self.assertEqual(run(self.IDLE, 1000), 1000)
        self.assertEqual(run(self.IDLE, 1060), 1000, "an unchanged state keeps its since")
        self.assertEqual(run(self.BUSY, 1100), 1100, "a change moves since")
        self.assertEqual(run(self.BUSY, 1130), 1100)

    def test_a_codex_panes_since_holds_across_two_passes_and_it_reports_busy(self):  # T-14201 step 4
        import tempfile
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        codex_busy, codex_idle = "• Working (12s • esc to interrupt)\n› ", "› Ask Codex to do anything\n  gpt-5.5 · /repo"

        def run(screen_text, now):
            return self.cmd_panes_row(tmp.name, [("%2", "codex", "/r")], screen_text, now)
        first, second = run(codex_busy, 1000), run(codex_busy, 1030)
        self.assertEqual((first["cli"], first["state"]), ("codex", "busy"))
        self.assertEqual((first["since"], second["since"]), (1000, 1000), "two passes in one state keep since")
        self.assertEqual(run(codex_idle, 1060)["since"], 1060, "a change resets since")

    def test_a_screen_with_no_claude_marker_shows_as_unknown(self):
        out = self.run_panes([("%4", "claude", "/d")], {"%4": "$ ls\nfile.txt"}, 1000)
        self.assertEqual(out["panes"][0]["state"], "unknown")

    def test_another_agent_clis_pane_is_listed_with_its_own_state(self):  # T-7395
        screens = {"%1": "› Ask Codex to do anything\n  gpt-5.5 · /repo", "%2": "• Working (12s • esc to interrupt)\n› ",
                   "%3": "Allow command?\n› 1. Yes, proceed\n  2. No, tell Codex what to do", "%4": "⠏ Thinking (esc to cancel, 5s)\n> ",
                   "%5": "main.py\nApply edit? (Y)es/(N)o [y/n]", "%6": "loading", "%7": "? for shortcuts\n> "}
        names = {"%1": "codex", "%2": "codex", "%3": "codex", "%4": "gemini", "%5": "aider", "%6": "opencode", "%7": "claude", "%8": "bash"}
        out = self.run_panes([(p, n, "/r") for p, n in names.items()], screens, 1000)
        self.assertEqual({r["pane"]: (r["cli"], r["state"]) for r in out["panes"]}, {
            "%1": ("codex", "idle"), "%2": ("codex", "busy"), "%3": ("codex", "dialog"), "%4": ("gemini", "busy"),
            "%5": ("aider", "dialog"), "%6": ("opencode", "unknown"), "%7": ("claude", "idle")})
        from unittest import mock
        from sampo import tmuxpane
        with mock.patch.object(tmuxpane, "screen", side_effect=lambda p: screens.get(p)):
            self.assertEqual(tmuxpane.state("%1", strict=True), "foreign", "what types into panes still takes it for no Claude Code")

    @unittest.skipUnless(os.path.isdir("/proc/self"), "no /proc here: a pane keeps the name tmux gives it")
    def test_an_agent_cli_that_an_interpreter_runs_is_named_by_its_script(self):  # T-7395: npm's gemini, pip's aider
        import subprocess
        import sys
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from sampo import tmuxpane
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        pids = []
        for name in ("aider", "server.py"):
            with open(os.path.join(tmp.name, name), "w", encoding="utf-8") as f:
                f.write("print('up', flush=True)\ninput()\n")
            proc = subprocess.Popen([sys.executable, "-B", f.name], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    start_new_session=True)
            self.addCleanup(proc.communicate, b"\n")
            proc.stdout.readline()
            pids.append(proc.pid)
        listed = SimpleNamespace(returncode=0, stdout=f"%1\tpython3.13\t{pids[0]}\t/a\n%2\tpython3\t{pids[1]}\t/b\n%3\tclaude\t1\t/c\n")
        with mock.patch.object(tmuxpane.subprocess, "run", return_value=listed):
            got = tmuxpane._panes_listing()
        self.assertEqual(got, [("%1", "aider", "/a"), ("%2", "python3", "/b"), ("%3", "claude", "/c")])

    def test_no_tmux_says_so_plainly(self):
        self.assertEqual(self.run_panes(None, {}, 1000), {"panes": [], "tmux": False})


if __name__ == "__main__":
    unittest.main()
