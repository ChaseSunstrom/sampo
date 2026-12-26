"""T-4601: Sampo has two pauses, and `sampo pause off` lifted only one. The machine-wide flag (state/PANIC) stops every
project; a project's own flag (meta paused) is set by a user message that is only a pause word and was cleared only by a
message that is only "resume". The user typed `sampo pause off` twice, read "Pause lifted", and the state still said
PAUSED with the drive off. Now `sampo pause off` lifts the project flag in every project that has it and names them
(with -p, only that project's); bare `sampo pause` reports them; `sampo state` and the session start say which pause it
is. Two fixture projects, each test in its own FOREMAN_HOME; nothing here touches the real state."""
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from helpers import LIB, ForemanTestCase, git_repo
from test_guard import GuardCase

from sampo import core as c

# T-13638: a fresh interpreter asks the launch gate about a project; prints refused or launches (no session starts)
LAUNCH_GATE = (
    "import sys\n"
    "from sampo import core as c\n"
    "p = c.find_project(sys.argv[1])\n"
    "try:\n"
    "    c.refuse_if_paused(p)\n"
    "except c.PolicyError:\n"
    "    print('refused')\n"
    "else:\n"
    "    print('launches')\n"
)


class _Clock:
    """A fake clock for serve._watch: time only moves when the fake process waits."""

    def __init__(self):
        self.t = 1000.0

    def monotonic(self):
        return self.t

    def time(self):
        return self.t + 1.7e9


class _Proc:
    """A fake session: it ends with code 0 at exit_at on the fake clock, else every wait runs out its timeout."""

    def __init__(self, clock, exit_at=None):
        self.clock, self.exit_at, self.pid = clock, exit_at, 4242

    def wait(self, timeout=None):
        if self.exit_at is not None and self.clock.t >= self.exit_at:
            return 0
        self.clock.t += timeout or 0
        raise subprocess.TimeoutExpired("fake-session", timeout)


class BothPauses(ForemanTestCase):
    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)  # the process environment only, never Sampo state
        for k in ("CLAUDE_CODE_SESSION_ID", "FOREMAN_SESSION_ID"):
            os.environ.pop(k, None)
        self.fm("init")
        self.other = git_repo(self.tmp, "other")
        self.fm("init", cwd=self.other)
        self.a = c.find_project(self.repo)
        self.b = c.find_project(self.other)

    def own_pause(self, repo):
        """The user's word: a message that is only "pause" (the prompt hook's PAUSE override)."""
        self.hook("UserPromptSubmit", {"prompt": "pause", "cwd": repo})

    def paused(self, p):
        return bool(c.read_meta(p).get("paused"))

    def both_paused(self):
        self.own_pause(self.repo)
        self.own_pause(self.other)
        self.assertTrue(self.paused(self.a) and self.paused(self.b), "the fixture: both projects hold their own pause")

    def test_the_user_s_word_sets_the_project_s_own_flag_not_the_machine_one(self):
        self.own_pause(self.repo)
        self.assertTrue(self.paused(self.a))
        self.assertFalse(self.paused(self.b))
        self.assertFalse(c.panicked())

    # ---- sampo pause off

    def test_pause_off_lifts_every_project_s_own_pause_and_names_them(self):
        self.both_paused()
        r = self.fm("pause", "off")
        self.assertFalse(self.paused(self.a))
        self.assertFalse(self.paused(self.b))
        self.assertIn(self.a.slug, r.stdout)
        self.assertIn(self.b.slug, r.stdout)
        self.assertIn("Pause lifted", r.stdout)

    def test_pause_off_lifts_the_machine_pause_and_the_project_pause_together(self):
        self.both_paused()
        self.fm("pause", "on")
        self.assertTrue(c.panicked())
        r = self.fm("pause", "off")
        self.assertFalse(c.panicked())
        self.assertFalse(self.paused(self.a) or self.paused(self.b))
        self.assertIn(self.a.slug, r.stdout)

    def test_pause_off_names_only_the_projects_that_had_one(self):
        self.own_pause(self.other)
        r = self.fm("pause", "off")
        self.assertIn(self.b.slug, r.stdout)
        self.assertNotIn(self.a.slug, r.stdout)

    def test_pause_off_with_nothing_paused_says_so_and_does_not_claim_a_lift(self):
        r = self.fm("pause", "off")
        self.assertIn("Nothing was paused", r.stdout)
        self.assertNotIn("Pause lifted", r.stdout)

    def test_pause_off_with_p_lifts_only_that_project_s_flag_and_leaves_the_machine_pause(self):
        self.both_paused()
        self.fm("pause", "on")
        r = self.fm("-p", self.b.slug, "pause", "off")
        self.assertFalse(self.paused(self.b))
        self.assertTrue(self.paused(self.a), "the other project keeps its own pause")
        self.assertTrue(c.panicked(), "-p names a project: the machine-wide pause stays, and the output says so")
        self.assertIn(self.b.slug, r.stdout)
        self.assertNotIn(self.a.slug, r.stdout)
        self.assertIn("still", r.stdout)

    def test_pause_off_json_lists_the_projects_it_lifted(self):
        self.both_paused()
        d = json.loads(self.fm("pause", "off", "--json").stdout)
        self.assertEqual(sorted(d["projects"]), sorted([self.a.slug, self.b.slug]))

    def test_a_second_pause_off_changes_nothing(self):
        self.both_paused()
        self.fm("pause", "off")
        r = self.fm("pause", "off")
        self.assertIn("Nothing was paused", r.stdout)

    def test_a_session_s_own_pause_off_leaves_the_user_s_project_pause(self):
        # the stamp the PreToolUse hook writes marks a session's own tool call; the user's word is not that session's to lift
        self.both_paused()
        cmd = "sampo pause on"
        self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, "session_id": "sess-1"})
        self.fm("pause", "on", env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertEqual(c.pause_info()["by"], "agent")
        cmd = "sampo pause off"
        self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, "session_id": "sess-1"})
        r = self.fm("pause", "off", env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertFalse(c.panicked())
        self.assertTrue(self.paused(self.a) and self.paused(self.b))
        self.assertIn("user's", r.stdout)

    def test_a_session_s_own_pause_off_with_p_leaves_that_project_s_pause_too(self):
        # the caller is told the same way with -p: a stamped call is the session's own, never the user's (no machine-wide
        # pause here: with one, the guard refuses the call before it runs)
        self.own_pause(self.other)
        cmd = f"sampo -p {self.b.slug} pause off"
        h = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, "session_id": "sess-1"})
        self.assertEqual(h.returncode, 2, "the guard refuses a session's own pause off of the user's project pause")
        c.stamp_pause("sess-1")  # and were a stamped call ever to reach the verb, it lifts nothing of the user's
        r = self.fm("-p", self.b.slug, "pause", "off", env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertTrue(self.paused(self.b), r.stdout)
        self.assertIn("user's", r.stdout)

    # ---- T-13638: sampo pause on -p holds one project, and it reaches the launches and the running sessions of that project

    def launch_gate(self, repo):
        e = dict(os.environ, FOREMAN_HOME=self.home, PYTHONPATH=LIB)
        r = subprocess.run([sys.executable, "-c", LAUNCH_GATE, repo], env=e, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_pause_on_p_is_refused_and_sets_no_hold_until_every_launcher_reads_it(self):
        # Exercise the rollback setting in a fresh interpreter without changing this process's launch policy.
        env = dict(os.environ, FOREMAN_HOME=self.home, PYTHONPATH=LIB)
        code = "import sys; from sampo import cli; cli.PROJECT_HOLD_LIVE = False; sys.exit(cli.main(sys.argv[1:]))"
        r = subprocess.run([sys.executable, "-c", code, "-p", self.a.slug, "pause", "on"],
                           cwd=self.repo, env=env, capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0, f"no success for a hold nothing enforces: {r.stdout}{r.stderr}")
        self.assertIn("not available yet", r.stdout + r.stderr)
        self.assertFalse(self.paused(self.a), "a refused -p on sets no hold")
        self.assertFalse(c.panicked(), "and sets no machine-wide pause")

    def test_pause_on_p_holds_only_that_project(self):
        self.fm("-p", self.a.slug, "pause", "on")
        self.assertTrue(self.paused(self.a))
        self.assertFalse(self.paused(self.b))
        self.assertFalse(c.panicked(), "-p holds one project: the machine-wide flag stays off")
        self.assertEqual(c.projects_paused(), [self.a.slug])
        c.refuse_if_paused(self.b)  # B still launches
        with self.assertRaises(c.PolicyError):
            c.refuse_if_paused(self.a)

    def test_project_commands_refuse_in_a_fresh_process(self):
        c.set_project_pause(self.a, True)
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w") as f:
            f.write("Example pack.\n")
        for argv in (("ideas", "--pack", pack), ("research", "ask", "question"), ("bench", "run"), ("relate",),
                     ("oracle", "question"), ("session", "start", "--cwd", self.repo, "message")):
            with self.subTest(argv=argv):
                got = self.fm("-p", self.a.slug, *argv, cwd=self.other, check=False)
                self.assertNotEqual(got.returncode, 0)
                self.assertIn("paused in this project", got.stderr)

    def test_scratch_workers_check_the_explicit_owner_at_launch(self):
        from sampo import auditrun, bench, ideas, models, research, yardrun
        c.set_project_pause(self.a, True)
        with mock.patch.object(ideas, "_popen", side_effect=AssertionError("held child launched")), \
                mock.patch.object(models, "complete", side_effect=AssertionError("held model called")):
            for fn, argv, kw in (
                (ideas.child_cmd, ("haiku", "test"), {"project": self.a.slug}),
                (ideas.run_children, ([(["true"], "", "")], 1, "test"), {"project": self.a.slug}),
                (research._child, ("haiku", "", "test"), {"project": self.a}),
                (bench._turn, (self.other, {}, [], "", "", 0, 1), {"project": self.a}),
                (bench._session, (self.other, {}, [], "", "", 0, 1), {"project": self.a, "nudges": 1}),
                (models.planner_reply, ({}, []), dict(project=self.a.slug, tasks=[], feature="workset", role="test",
                                                       cap=1, timeout=1, estimate=0)),
                (yardrun.run, (self.a, "local"), {}),
                (auditrun.run, (self.a, None), {}),
            ):
                with self.subTest(fn=fn), self.assertRaisesRegex(c.PolicyError, "paused in this project"):
                    fn(*argv, **kw)
        self.assertTrue(ideas.child_cmd("haiku", "test", project=self.b.slug))
        self.assertTrue(research._child("haiku", "", "test", project=self.b))

    def test_project_hold_stops_train_and_relate_background_launches(self):
        from sampo import relate, train
        c.set_project_pause(self.a, True)
        with mock.patch("subprocess.Popen", side_effect=AssertionError("held process launched")), \
                mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""):
            self.assertIsNone(relate.spawn(self.a))
            self.assertIsNone(train.spawn_land(self.a, self.repo, approved=False))
            self.assertIsNone(train._spawn_check(self.a, None, self.repo, tip="", since="", tries=1))
            self.assertIsNone(train._spawn_hold(self.a, None, self.repo, ""))
        self.assertFalse(c.launch_paused(self.b))

    def test_cards_use_the_target_checkout_and_recheck_before_each_model(self):
        from sampo import callcards, carddiff, models
        c.set_project_pause(self.a, True)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        with mock.patch.object(models, "complete", return_value={"text": "ok"}) as complete, \
                mock.patch.object(models, "resolve", return_value={}) as resolve:
            for fn, argv, kw in (
                (carddiff.write, ({}, "local"), {}),
                (carddiff.run, ({}, "local"), {}),
                (callcards._ask, ({}, "test"), {}),
                (callcards._answering, (["local"],), {"held_project": self.a}),
                (callcards._answering, (["local"],), {"project": self.a.slug}),
            ):
                with self.subTest(fn=fn), self.assertRaisesRegex(c.PolicyError, "paused in this project"):
                    fn(*argv, **kw)
            resolve.assert_not_called()
            complete.assert_not_called()
            self.assertEqual(callcards._answering(["local"], project=self.b), ("local", []))
            complete.assert_called_once()

    def test_a_project_hold_refuses_its_launches_in_a_new_process(self):
        c.set_project_pause(self.a, True)
        self.assertFalse(c.panicked())
        self.assertEqual(self.launch_gate(self.repo), "refused", "a new process reads A's hold from its meta")
        self.assertEqual(self.launch_gate(self.other), "launches", "B's launches are not held")

    def test_an_unregistered_detached_target_never_inherits_the_runners_hold(self):
        from sampo import session
        c.set_project_pause(self.a, True)
        with mock.patch.object(c, "launch_target", return_value=self.a) as ambient:
            self.assertTrue(session.argv("claude", "test", None, None, [], project=None))
            ambient.assert_not_called()
            with self.assertRaises(c.PolicyError):
                session.argv("claude", "test", None, None, [])
        with mock.patch.object(c, "panicked", return_value=True), self.assertRaises(c.PolicyError):
            session.argv("claude", "test", None, None, [], project=None)

    def test_session_start_send_and_dequeue_follow_the_target_project(self):
        from sampo import session
        with mock.patch.object(session, "_spawn") as spawn:
            sid = session.start("claude", self.repo, "first")["id"]
            c.set_project_pause(self.a, True)
            with self.assertRaises(c.PolicyError):
                session.start("claude", self.repo, "blocked")
            with self.assertRaises(c.PolicyError):
                session.send(sid, "blocked")
            with mock.patch.object(session, "_turn", side_effect=AssertionError("a held turn ran")):
                self.assertEqual(session.run(sid), 0)
            self.assertEqual(len(session._pending(sid)), 1, "a hold must not consume the pending message")
            self.assertEqual(session.start("claude", self.other, "second")["project"], self.b.slug)
            self.assertEqual(spawn.call_count, 2)

    def test_late_launch_refusal_keeps_both_messages_in_order_and_stops(self):
        from sampo import session
        with mock.patch.object(session, "_spawn"):
            sid = session.start("claude", self.repo, "first")["id"]
            session.send(sid, "second")
        names = session._pending(sid)
        with mock.patch.object(session, "argv", side_effect=[c.PolicyError(c.PAUSED_PROJECT),
                                                           AssertionError("retried a refused launch")]) as build:
            self.assertEqual(session.run(sid), 0)
        self.assertEqual(build.call_count, 1)
        self.assertEqual(session._pending(sid), names)
        self.assertEqual(session.read_meta(sid)["status"], "stopped")
        self.assertEqual(session.read_meta(sid)["turns"], 0)
        queued = []
        for name in names:
            with open(os.path.join(session._dir(sid), "pending", name)) as f:
                queued.append(f.read())
        self.assertEqual(queued, ["first", "second"])

    def test_slug_and_checkout_launch_checks_do_not_apply_the_callers_project(self):
        from sampo import session
        c.set_project_pause(self.a, True)
        with self.assertRaisesRegex(c.PolicyError, "paused in this project"):
            c.refuse_if_paused(self.a.slug)
        c.refuse_if_paused(self.b.slug)
        with self.assertRaises(c.PolicyError):
            session.argv("claude", "test", None, None, [], project=self.a)
        self.assertTrue(session.argv("claude", "test", None, None, [], project=self.b))
        with self.assertRaises(c.PolicyError):
            session.codex_review_argv(project=self.a)
        self.assertTrue(session.codex_review_argv(project=self.b))

    def test_new_lane_and_local_builder_respect_their_own_hold(self):
        from sampo import lanes
        tid = self.fm_json("task", "new", "Fix page", "--type", "FEATURE", "--tier", "S", "--ac", "check :: true",
                           "--step", "s", "--scope", "page.html")["id"]
        c.set_project_pause(self.a, True)
        r = self.fm("lane", "new", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("paused in this project", r.stderr)
        b = c.find_brief(self.a, tid)
        self.assertFalse(b.meta.get("lane"))
        with self.assertRaisesRegex(c.PolicyError, "paused in this project"):
            lanes.local_launch(self.a, b)

    def test_a_project_hold_stops_its_running_session_and_not_the_others(self):
        from sampo import serve
        clock = _Clock()
        c.set_project_pause(self.a, True)
        a_proc, b_proc = _Proc(clock), _Proc(clock, exit_at=clock.t + 30)
        with mock.patch.object(serve, "time", clock), mock.patch.object(serve, "_transcript_mark", return_value=None):
            start = clock.t
            got_a = serve._watch(a_proc, self.repo, clock.t + 600, 60, halt=lambda: c.project_hold(self.a))
            took = clock.t - start
            got_b = serve._watch(b_proc, self.other, clock.t + 600, 60, halt=lambda: c.project_hold(self.b))
        self.assertEqual(got_a, (None, "paused"), "A's running session stops")
        self.assertLessEqual(took, 2.0, "within 2 s of the hold, on the fake clock")
        self.assertEqual(got_b, (0, None), "B's session runs to its own end")

    def test_a_hold_blocks_real_serve_and_planning_entries_before_launch(self):
        from sampo import lanes, models, serve
        c.set_project_pause(self.a, True)
        pool = mock.Mock()
        with mock.patch.object(serve, "_systemctl", side_effect=AssertionError("service changed")), \
                mock.patch.object(serve, "_run_active", return_value=True), \
                mock.patch("subprocess.Popen", side_effect=AssertionError("process launched")), \
                mock.patch.object(models, "planner_profile", return_value=None), \
                mock.patch.object(serve, "_plan_check"), mock.patch.object(serve, "_PLAN_HALT", {}):
            for fn, argv in ((serve.start, (self.a,)), (serve._launch_session, (self.a, "T-0001", [])),
                             (lanes.start, (self.a, None)), (serve._plan_worker, (self.a, "T-0001", "test"))):
                with self.subTest(fn=fn), self.assertRaisesRegex(c.PolicyError, "paused in this project"):
                    fn(*argv)
            self.assertFalse(serve._plan_start(self.a, pool, {}, "T-0001", "test"))
            pool.submit.assert_not_called()
            self.assertTrue(serve._plan_start(self.b, pool, {}, "T-0001", "test"))
            pool.submit.assert_called_once()
            self.assertEqual(serve._start_in_lane(self.a, "T-0001", self.repo)[0], "busy")

    def test_pause_off_p_lifts_only_that_project_and_scoped_flags_are_refused(self):
        self.both_paused()
        r = self.fm("-p", self.b.slug, "pause", "off")
        self.assertFalse(self.paused(self.b))
        self.assertTrue(self.paused(self.a))
        self.assertIn(self.b.slug, r.stdout)
        self.assertNotIn(self.a.slug, r.stdout)
        for extra in (("--now",), ("--until", "+30m")):
            r = self.fm("-p", self.a.slug, "pause", "on", *extra, check=False)
            self.assertNotEqual(r.returncode, 0, f"-p with {extra[0]} is refused: {r.stdout}{r.stderr}")
            self.assertTrue(self.paused(self.a), "a refused call changes nothing")
            self.assertFalse(c.panicked(), "and sets no machine-wide pause")

    # ---- T-13638 (security review, MEDIUM): a project pause records its owner the way set_panic does; an agent never
    # downgrades or overwrites the user's project pause, and the user's off lifts any owner's

    def as_agent(self, p, on=True):
        """a session's own sampo call: the PreToolUse stamp, then the project write under the session's id"""
        with mock.patch.object(c, "session_id", return_value="sess-1"):
            c.stamp_pause("sess-1")
            c.set_project_pause(p, on)

    def test_an_agents_project_pause_records_the_agent_and_its_session_as_owner(self):
        self.as_agent(self.a)
        self.assertTrue(self.paused(self.a))
        owner = c.project_pause_owner(self.a)
        self.assertEqual((owner["by"], owner["session"]), ("agent", "sess-1"), "the owner is stored in the project's meta")

    def test_an_agents_project_pause_on_never_overwrites_the_users_project_pause(self):
        self.own_pause(self.repo)  # the user's word: A holds its own pause, and it is theirs
        self.as_agent(self.a)
        self.assertEqual(c.project_pause_owner(self.a)["by"], "user", "an agent's stamped on keeps the user's owner")

    def test_the_users_project_pause_on_takes_the_owner_from_an_agent(self):
        self.as_agent(self.a)
        c.set_project_pause(self.a, True)  # unstamped: the user's own call
        self.assertEqual(c.project_pause_owner(self.a)["by"], "user", "the user's call is the user's hold")

    def test_the_users_bare_pause_word_over_an_agents_hold_takes_the_owner(self):
        # T-13638 (B): the user's word is the user's hold; an agent's owner must not survive it, or the agent's `-p off`
        # could lift the user's pause
        self.as_agent(self.a)
        self.own_pause(self.repo)
        self.assertEqual(c.project_pause_owner(self.a)["by"], "user", "the user's word makes the hold the user's")
        r = self.fm("-p", self.a.slug, "pause", "off", check=False, env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertTrue(self.paused(self.a), f"an agent's off never lifts the user's word: {r.stdout}{r.stderr}")

    def test_an_agents_pause_off_lifts_its_own_project_hold(self):
        self.as_agent(self.a)
        c.stamp_pause("sess-1")
        r = self.fm("-p", self.a.slug, "pause", "off", env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertFalse(self.paused(self.a), r.stdout)
        self.assertIn(self.a.slug, r.stdout)

    def test_an_agents_pause_off_with_p_never_lifts_the_users_project_hold(self):
        c.set_project_pause(self.a, True)  # unstamped: the user's hold, owner user
        c.stamp_pause("sess-1")
        r = self.fm("-p", self.a.slug, "pause", "off", env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertTrue(self.paused(self.a), "a user-owned project hold is the user's to lift")
        self.assertIn("user's", r.stdout)
        self.assertNotIn("Nothing was paused", r.stdout)
        self.assertIn("terminal outside", r.stdout)

    def test_a_prompt_resume_clears_only_its_project_owner(self):
        self.own_pause(self.repo)
        self.own_pause(self.other)
        self.fm("pause", "on")
        self.hook("UserPromptSubmit", {"prompt": "resume", "cwd": self.repo})
        self.assertFalse(self.paused(self.a))
        self.assertNotIn("pause_owner", c.read_meta(self.a))
        self.assertTrue(self.paused(self.b))
        self.assertTrue(c.panicked())

    def test_the_pause_status_names_what_is_armed_held_and_dead_on_this_machine(self):  # K50 (T-14453)
        import subprocess
        from sampo import serve
        self.assertEqual(serve.armed_line(), "", "no unit installed: not a word")
        self.assertNotIn("unattended:", self.fm("pause").stdout)
        os.makedirs(serve.unit_dir())
        states = {"sampo-run-app.service": ("failed", "enabled"), "sampo-live.service": ("active", "enabled"),
                  "foreman-tick-app.timer": ("active", "enabled"), "foreman-tick-app.service": ("inactive", "static"),
                  "sampo-watch.service": ("inactive", "enabled"), "sampo-old.service": ("inactive", "disabled"),
                  "sampo-other.timer": ("active", "enabled")}
        for name in states:
            with open(os.path.join(serve.unit_dir(), name), "w"):
                pass
        said = "\n\n".join(f"Id={n}\nActiveState={a}\nUnitFileState={u}" for n, (a, u) in states.items()) + "\n"
        with mock.patch.object(serve, "_systemctl", return_value=subprocess.CompletedProcess([], 0, said, "")) as asked:
            line = serve.armed_line()
            self.assertIn("running: sampo-live; armed: foreman-tick-app, sampo-other; ", line)
            self.assertIn("dead: sampo-run-app (failed), sampo-watch (enabled, not running)", line)
            self.assertNotIn("sampo-old", line)
            self.assertIn("running: sampo-live; holding: foreman-tick-app; armed: sampo-other; ", serve.armed_line(paused=True),
                          "a pause holds the timer whose job refuses; a running service runs on")
            self.assertLessEqual(asked.call_args.kwargs["timeout"], 5, "a hung user bus never holds the pause's answer long")
        with mock.patch.object(serve, "_systemctl", return_value=subprocess.CompletedProcess([], 1, "", "no bus")):
            self.assertIn("cannot tell what is armed", serve.armed_line())

    def test_every_answer_to_a_resume_or_an_off_says_that_the_machine_wide_pause_stays(self):  # T-11810
        self.own_pause(self.repo)
        self.fm("pause", "on")
        self.assertIn('"resume" only this project\'s, the machine-wide one stays', self.notes(self.repo))
        self.assertIn("which leaves the machine-wide pause on", self.fm("pause").stdout)
        self.hook("UserPromptSubmit", {"prompt": "resume", "cwd": self.repo})
        self.assertIn('"resume" does not', self.notes(self.repo))
        refused = self.fm("pause", "off", env={"CLAUDE_CODE_SESSION_ID": "s-1"}, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("The machine-wide pause stays on", refused.stderr)

    def test_a_users_pause_off_with_p_lifts_an_agents_project_hold(self):
        self.as_agent(self.a)
        r = self.fm("-p", self.a.slug, "pause", "off")
        self.assertFalse(self.paused(self.a), r.stdout)

    def test_an_agent_context_pause_off_with_p_and_no_stamp_never_lifts_the_users_project_hold(self):
        # T-13638 (security review, MEDIUM): a missing stamp is not proof the user made the call. The session is set and no
        # fresh stamp came from the PreToolUse hook (a form it does not stamp, or one already spent): an agent's call
        self.own_pause(self.other)  # the user's word: B holds its own pause, owner user
        r = self.fm("-p", self.b.slug, "pause", "off", check=False, env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertTrue(self.paused(self.b), f"no stamp, no proof of the user's call: {r.stdout}{r.stderr}")
        self.assertIn("user's", r.stdout + r.stderr)

    def test_session_release_needs_the_exact_registered_project(self):
        self.as_agent(self.a)
        prefix = self.a.slug[:-1]
        result = self.fm("-p", prefix, "pause", "off", check=False, env={"CLAUDE_CODE_SESSION_ID": "worker"})
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(self.paused(self.a))
        self.assertIn("exact", result.stderr)
        self.fm("-p", prefix, "pause", "off")  # operator shorthand is still valid
        self.assertFalse(self.paused(self.a))

    def test_one_stamp_covers_every_pause_off_of_its_own_bash_call(self):
        # T-13638 (security review, MEDIUM): one Bash call runs two pause offs (sampo -p A pause off; sampo -p B pause off).
        # The stamp covers the whole call: the first off does not spend it, so the second is still the agent's own
        self.own_pause(self.other)  # B: the user's hold
        self.as_agent(self.a)  # A: the agent's hold
        c.stamp_pause("sess-1")  # the PreToolUse stamp for this one Bash call
        env = {"CLAUDE_CODE_SESSION_ID": "sess-1"}
        self.fm("-p", self.a.slug, "pause", "off", env=env)
        r = self.fm("-p", self.b.slug, "pause", "off", check=False, env=env)
        self.assertFalse(self.paused(self.a), "the agent lifts its own hold")
        self.assertTrue(self.paused(self.b), f"the second off of the same call is still the agent's: {r.stdout}{r.stderr}")

    def test_two_machine_wide_pause_offs_under_one_stamp_never_lift_the_users_project_pause(self):
        # T-13638 (security review, HIGH): a stamp spent by the first machine-wide off makes the second, in the same Bash
        # call, read as the user's; the stamp must cover the whole call and the user's project pause must survive
        self.own_pause(self.other)  # B: the user's own project pause
        c.stamp_pause("sess-1")  # the one PreToolUse stamp for this Bash call
        env = {"CLAUDE_CODE_SESSION_ID": "sess-1"}
        self.fm("pause", "off", check=False, env=env)
        r = self.fm("pause", "off", check=False, env=env)
        self.assertTrue(self.paused(self.b), f"the user's project pause survives both: {r.stdout}{r.stderr}")

    def test_a_session_machine_wide_off_with_no_stamp_is_refused_over_the_users_pause(self):
        # T-13638 (E)(1): the authorization runs before the action. An unstamped session call over the user's machine-wide
        # pause is refused, and the PANIC file is left byte-identical (set_panic must not remove it first)
        self.fm("pause", "on")  # the user's machine-wide pause: no session, no stamp
        panic = os.path.join(c.state_dir(), "PANIC")
        with open(panic, "rb") as f:
            before = f.read()
        r = self.fm("pause", "off", check=False, env={"CLAUDE_CODE_SESSION_ID": "sess-1"})
        self.assertNotEqual(r.returncode, 0, f"an agent's off never lifts the user's pause: {r.stdout}{r.stderr}")
        self.assertIn("user's", r.stdout + r.stderr)
        with open(panic, "rb") as f:
            self.assertEqual(f.read(), before, "the refused off leaves the flag as it was")
        self.assertTrue(c.panicked(), "and the machine-wide pause still holds")

    def test_a_stamp_spent_by_a_pause_on_makes_a_second_on_in_the_same_call_no_weaker(self):
        # T-13638 (E)(2): the stamp is spent by the write that uses it. The first on (stamped) is the agent's; a second
        # on in the same call finds the stamp spent, so it cannot be weaker than the first: it is the user's, not the agent's
        c.stamp_pause("sess-1")
        with mock.patch.object(c, "session_id", return_value="sess-1"):
            first = c.set_panic(True)
            second = c.set_panic(True)
        self.assertEqual(first["by"], "agent", "the stamped on is the agent's")
        self.assertEqual(second["by"], "user", "the spent stamp never makes a later on the agent's")

    # ---- sampo pause, no argument

    def test_bare_pause_reports_the_projects_paused_on_their_own_and_how_to_lift_them(self):
        self.own_pause(self.other)
        r = self.fm("pause")
        self.assertIn(self.b.slug, r.stdout)
        self.assertNotIn(self.a.slug, r.stdout)
        self.assertNotIn("Not paused", r.stdout)
        self.assertIn("sampo pause off", r.stdout)
        self.assertTrue(self.paused(self.b), "a status check lifts nothing")
        self.assertFalse(c.panicked(), "and pauses nothing")

    def test_bare_pause_with_nothing_paused_still_says_not_paused(self):
        self.assertIn("Not paused", self.fm("pause").stdout)

    def test_bare_pause_json_has_the_projects(self):
        self.own_pause(self.repo)
        d = json.loads(self.fm("pause", "--json").stdout)
        self.assertEqual(d["projects"], [self.a.slug])
        self.assertFalse(d["paused"])

    # ---- the state line and the session start say which pause it is

    def notes(self, repo):
        text = self.fm("state", cwd=repo).stdout
        return [ln for ln in text.splitlines() if "Drive:" in ln][0]

    def test_state_says_the_pause_is_this_project_s(self):
        self.own_pause(self.repo)
        line = self.notes(self.repo)
        self.assertIn("PAUSED in this project", line)
        self.assertNotIn("everywhere", line)
        self.assertNotIn("PAUSED", self.notes(self.other))

    def test_state_says_the_pause_is_everywhere(self):
        self.fm("pause", "on")
        self.assertIn("PAUSED everywhere", self.notes(self.repo))

    def test_state_says_both_when_both_are_on(self):
        self.own_pause(self.repo)
        self.fm("pause", "on")
        line = self.notes(self.repo)
        self.assertIn("PAUSED everywhere", line)
        self.assertIn("this project", line)

    def test_the_session_start_line_says_the_pause_is_this_project_s(self):
        self.own_pause(self.repo)
        r = self.hook("SessionStart", {"source": "startup"}, env={"CLAUDE_ENV_FILE": os.path.join(self.tmp, "env")})
        ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("paused in this project", ctx)


class GuardPauseOff(GuardCase):
    """T-13638 (C)(b) and (D)(2): the guard lets `pause off -p X` through only over X's own agent-owned hold, read from
    X's meta by hand (never through Sampo); the machine-wide agent flag does not exempt a user's project hold; and a pause
    command that unsets or sets the session id is the user's to type."""
    def project_meta(self, owner, paused=True):
        d = os.path.join(self.fhome, "state", "projects", "x", "meta.json")
        rec = {"paused": paused, "path": self.repo}
        if owner is not None:
            rec["pause_owner"] = {"by": owner, "session": "sess-1", "at": "2026-12-17T10:00:00+00:00"}
        with open(d, "w", encoding="utf-8") as f:
            json.dump(rec, f)
        return d

    def machine_wide(self, by):
        path = os.path.join(self.fhome, "state", "PANIC")
        with open(path, "w", encoding="utf-8") as f:
            f.write("2026-12-17T10:00:00+00:00\n" + json.dumps({"by": by, "session": "sess-1",
                                                                  "at": "2026-12-17T10:00:00+00:00"}) + "\n")
        return path

    def test_pause_off_p_is_the_agents_only_over_its_own_agent_hold(self):
        self.project_meta("agent")
        self.assertIsNone(self.bash("sampo -p x pause off"), "the agent's own hold on x: the agent may lift it")
        self.project_meta("user")
        self.assertBlocked(self.bash("sampo -p x pause off"), "self-authorize", "a user-owned hold is the user's")
        self.project_meta(None)
        self.assertBlocked(self.bash("sampo -p x pause off"), "self-authorize", "a hold with no owner is the user's")
        self.project_meta("agent")
        self.assertBlocked(self.bash("sampo -p x -p x pause off"), "self-authorize",
                           "two project words: the guard can't tell which hold, so it refuses")

    def test_an_orphan_owner_record_is_not_a_registered_project(self):
        meta = self.project_meta("agent")
        with open(meta, "w", encoding="utf-8") as f:
            json.dump({"paused": True, "pause_owner": {"by": "agent"}}, f)
        self.assertBlocked(self.bash("sampo -p x pause off"), "self-authorize")

    def test_an_agent_machine_wide_pause_does_not_exempt_a_user_project_hold(self):
        self.project_meta("user")
        path = self.machine_wide("agent")
        try:
            self.assertBlocked(self.bash("sampo -p x pause off"), "self-authorize",
                               "the machine-wide flag's owner is not the project's")
            self.assertIsNone(self.bash("sampo pause off"), "without -p the machine-wide flag keeps its own rule")
        finally:
            os.remove(path)

    def test_a_pause_command_that_unsets_or_sets_the_session_id_is_refused(self):
        self.assertIsNone(self.bash("sampo pause on"), "a plain pause on is the agent's to run")
        for cmd in ("CLAUDE_CODE_SESSION_ID=other sampo pause on", "unset CLAUDE_CODE_SESSION_ID; sampo pause off",
                    "env -u CLAUDE_CODE_SESSION_ID sampo pause off", "env -i sampo pause off",
                    "FOREMAN_SESSION_ID= sampo -p x pause off"):
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", "the session id is the caller's: the user types it")

    def test_an_agent_owned_flag_permits_only_a_direct_release(self):
        path = self.machine_wide("agent")
        try:
            for line in ("sampo pause off", "fm pause off", "sampo pause off --json"):
                with self.subTest(line=line):
                    self.assertIsNone(self.bash(line))
            for line in ("env --ignore-environment sampo pause off", "env --unset=CLAUDE_CODE_SESSION_ID fm pause off",
                         "sh -c 'sampo pause off'", "true && sampo pause off"):
                with self.subTest(line=line):
                    self.assertBlocked(self.bash(line), "self-authorize")
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
