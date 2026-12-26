"""T-5476: a session's start and a builder's return run the repo's own trusted entries for that point of the loop."""
# map-links: plugin/lib/sampo/hooks.py plugin/lib/sampo/automations.py
import contextlib
import io
import os
import subprocess
import sys
from unittest import mock

from test_automations import Base, entry

from sampo import automations as au
from sampo import core as c
from sampo import hooks


class LoopEvents(Base):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        if not hasattr(au, "changed_scripts"):  # fleet/S-B6's, tested there: here every script is as it was trusted
            patch = mock.patch.object(au, "changed_scripts", lambda root, e: "", create=True)
            patch.start()
            self.addCleanup(patch.stop)

    def ran(self, name):
        return os.path.exists(os.path.join(self.tmp, name))

    def event(self, name, p=None, **env):
        """The command _loop_event starts for the lead's session in the main checkout, run to its end here; its environment,
        or None when it starts none."""
        env = {"FOREMAN_NO_BACKGROUND": "", "CLAUDE_PROJECT_DIR": self.repo, **env}
        with mock.patch.dict(os.environ, env), mock.patch.object(hooks, "_headless", return_value=False), \
                mock.patch.object(hooks.subprocess, "Popen") as popen:
            hooks._loop_event(p or self.p, name)
        if not popen.called:
            return None
        kw = popen.call_args.kwargs
        self.assertTrue(kw["start_new_session"], "no hook waits for it")
        _, _, flag, code, *args = popen.call_args.args[0]
        self.assertEqual((flag, kw["cwd"], args[1]), ("-c", self.repo, self.repo), "the main checkout's entries, run there")
        with mock.patch.object(sys, "argv", ["-c", *args]), mock.patch.object(sys, "path", list(sys.path)):
            exec(code, {})  # here, since a process of its own trusts no file under a test's moved state (consent_overridden)
        return kw["env"]

    def test_a_trusted_entry_runs_in_a_process_of_its_own_and_an_untrusted_one_does_not_run(self):
        run = f"touch {self.tmp}/started"
        self.assertIsNone(self.event("session_start"), "a repo with no profile starts nothing")
        self.put(entry("begin", "session_start", run=run), trust=False)
        self.assertIsNone(self.event("session_start"), "nobody trusted the file")
        self.put(entry("begin", "session_start", run=run))
        self.assertIsNone(self.event("builder_returned"), "another point's entry")
        self.assertIsNotNone(self.event("session_start"))
        self.assertTrue(self.ran("started"))

    def test_what_a_builder_changes_in_its_lane_never_runs(self):
        """The trust covers the profile's words, so the script a trusted entry names is the builder's to change in its lane."""
        self.write_file("up.sh", f"touch {self.tmp}/of-main\n")
        self.put(entry("back", "builder_returned", run="sh up.sh"), entry("begin", "session_start", run="sh up.sh"))
        for args in (("add", "-A"), ("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "profile"),
                     ("worktree", "add", "-q", "-b", "lane-x", os.path.join(self.tmp, "lane"))):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)
        lane = os.path.join(self.tmp, "lane")
        self.write_file("up.sh", f"touch {self.tmp}/of-lane\n", root=lane)
        p = c.find_project(lane)
        self.assertEqual((p.root, p.lane), (lane, lane), "a call made in a lane has the lane as its project's folder")
        self.assertTrue(au.trusted(lane), "the lane's profile reads as trusted")
        for name, env in (("a session opened in the lane", {"CLAUDE_PROJECT_DIR": lane}), ("no session folder", {"CLAUDE_PROJECT_DIR": ""}),
                          ("a pilot's builder", {c.PILOT_LANE_ENV: lane}), ("a worker", {"FOREMAN_WORKER_OF": "T-0001"})):
            with self.subTest(name):
                self.assertIsNone(self.event("builder_returned", p, **env))
        self.assertIsNotNone(self.event("builder_returned", p), "the lead's session, told of the return")
        self.assertEqual((self.ran("of-main"), self.ran("of-lane")), (True, False))
        with mock.patch.object(au, "main_root", return_value=None):
            self.assertIsNone(self.event("builder_returned", p), "a main checkout that can't be told")

    def test_an_event_gets_no_secret_and_starts_no_event_of_its_own(self):
        self.put(entry("begin", "session_start", run="true"))
        env = self.event("session_start", CLOUD_API_KEY="k-1", GITHUB_TOKEN="t-1", ANTHROPIC_BASE_URL="http://u:p@h")
        self.assertEqual({"CLOUD_API_KEY", "GITHUB_TOKEN", "ANTHROPIC_BASE_URL"} & set(env), set())
        self.assertEqual(env["PATH"], os.environ["PATH"])
        self.assertNotIn(hooks.LOOP_EVENT_ENV, env, "run_event sets it for its entries, and runs nothing where it is set")
        self.assertIn(hooks.LOOP_HOOK_ENV, env)
        for mark in (hooks.LOOP_HOOK_ENV, hooks.LOOP_EVENT_ENV):
            self.assertIsNone(self.event("session_start", **{mark: "session_start"}), "a session that an entry starts")

    def test_nothing_starts_for_a_changed_script_or_a_paused_project(self):
        self.put(entry("begin", "session_start", run="true"))
        self.assertIsNotNone(self.event("session_start"))
        with mock.patch.object(au, "changed_scripts", return_value="up.sh changed since it was trusted"):
            self.assertIsNone(self.event("session_start"))
        with mock.patch.object(au, "changed_scripts", None):
            self.assertIsNone(self.event("session_start"), "nothing here can vouch for a script")
        with mock.patch.object(c, "project_hold", return_value=True):
            self.assertIsNone(self.event("session_start"), "the user's own pause")

    def test_a_second_run_of_the_same_event_leaves_while_the_first_one_runs(self):
        self.put(entry("back", "builder_returned", run=f"touch {self.tmp}/back"), entry("begin", "session_start", run=f"touch {self.tmp}/begin"))
        with c.lock_hold(os.path.join(au._dir(self.repo), "event-builder_returned.lock"), blocking=False):
            self.assertIsNotNone(self.event("builder_returned"))
            self.assertFalse(self.ran("back"))
            self.event("session_start")
            self.assertTrue(self.ran("begin"), "another event is another lock")
        self.event("builder_returned")
        self.assertTrue(self.ran("back"))

    def test_a_return_hook_started_in_the_builders_worktree_counts_only_from_claude_code_itself(self):
        self.put(entry("back", "builder_returned", run="true"), entry("begin", "session_start", run="true"))
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x"], check=True)
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "lane-y", lane], check=True, capture_output=True)
        p = c.find_project(lane)
        with mock.patch.object(os, "getcwd", return_value=lane):
            with mock.patch.object(hooks, "_hook_claude", return_value=(4242, "99", ["claude"])):
                self.assertIsNotNone(self.event("builder_returned", p))
                self.assertIsNone(self.event("session_start", p), "that one starts where its session is")
                self.assertIsNone(self.event("builder_returned", p, CLAUDE_PROJECT_DIR=lane), "a session of the lane")
                self.assertIsNone(self.event("builder_returned", p, FOREMAN_DRIVE_TASK="T-0001"), "a run's worker")
            with mock.patch.object(hooks, "_hook_claude", return_value=None):
                self.assertIsNone(self.event("builder_returned", p), "the hook typed by hand in a lane, whatever folder it names")

    def test_a_sessions_start_and_a_builders_return_are_the_two_points(self):
        with mock.patch.object(hooks, "_loop_event") as event, contextlib.redirect_stdout(io.StringIO()):
            hooks.session_start({"source": "startup", "cwd": self.repo, "session_id": "s1"})
            hooks.session_start({"source": "compact", "cwd": self.repo, "session_id": "s1"})
            hooks.subagent_stop({"agent_type": "sampo:fm-scout", "agent_id": "a1", "cwd": self.repo, "session_id": "s1"})
            self.assertEqual([x.args[1] for x in event.call_args_list], ["session_start"], "not after a compaction, nor for a scout")
            hooks.subagent_stop({"agent_type": "sampo:fm-builder", "agent_id": "a2", "cwd": self.repo, "session_id": "s1"})
        self.assertEqual([x.args[1] for x in event.call_args_list], ["session_start", "builder_returned"])
