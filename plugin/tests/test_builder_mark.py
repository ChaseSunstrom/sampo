"""T-3609: a builder's start/stop mark lands while another process holds the project lock: the brief is found outside
the lock, the lock covers one brief's re-read and save, a timeout is retried, and contention is one counted line in
hooks.log, never a traceback (a lost mark left builder_returned unset: the cap counted a returned builder as live)."""
import os
import subprocess
import sys
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import hooks

AGENT = "a1b2c3d4e5f6"  # a builder's lane is .claude/worktrees/agent-<its agent id>
HOLD = r"""import fcntl, os, sys, time
fd = os.open(sys.argv[1], os.O_CREAT | os.O_RDWR, 0o600)
fcntl.flock(fd, fcntl.LOCK_EX)
print("held", flush=True)
time.sleep(float(sys.argv[2]))
"""


class BuilderMark(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Build it", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)
        b = c.find_brief(self.p, "T-0001")
        b.meta["lane"] = os.path.join(self.tmp, "worktrees", f"agent-{AGENT}")
        c.save_brief(self.p, b)
        tip = mock.patch("sampo.lanes.return_tip", return_value="a" * 40)  # these lanes are names only, with no git to read
        tip.start()
        self.addCleanup(tip.stop)
        self.tip = tip
        self.pl = {"agent_type": "sampo:builder", "agent_id": AGENT, "cwd": self.repo}

    def returned(self):
        return c.find_brief(self.p, "T-0001").meta.get("builder_returned")

    def log(self):
        try:
            with open(os.path.join(c.state_dir(), "logs", "hooks.log"), encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return ""

    def test_the_return_stamps_the_lane_tip_it_returned_at_and_a_resume_clears_it(self):
        # T-6305 round 3: the return records the lane's tip; the pilot's later commits are judged from it by ancestry
        self.tip.stop()
        lane = c.find_brief(self.p, "T-0001").meta["lane"]
        subprocess.run(["git", "init", "-q", lane], check=True)
        subprocess.run(["git", "-C", lane, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty",
                        "-m", "the builder's work"], check=True)
        head = subprocess.run(["git", "-C", lane, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        hooks._mark_builder(self.pl, True)
        self.assertEqual(c.find_brief(self.p, "T-0001").meta.get("returned_tip"), head)
        hooks._mark_builder(dict(self.pl), False)  # a resumed builder: the return's stamps go with it
        self.assertIsNone(c.find_brief(self.p, "T-0001").meta.get("returned_tip"))

    def test_a_return_whose_head_does_not_read_is_left_pending_with_its_checks_kept(self):  # T-14444
        self.tip.stop()
        lane = c.find_brief(self.p, "T-0001").meta["lane"]
        subprocess.run(["git", "init", "-q", lane], check=True)  # no commit: git can't name a HEAD
        hooks._mark_builder(dict(self.pl, last_assistant_message="Done. Nothing to claim."), True)
        meta = c.find_brief(self.p, "T-0001").meta
        self.assertIsNone(meta.get("builder_returned"), "a return with no commit gives the review nothing to judge")
        self.assertIsNone(meta.get("returned_tip"))
        self.assertTrue(meta.get("report_refusals"), "what the report was refused for is not lost with the stamp")
        self.assertIn("T-0001: the lane's HEAD can't be read", self.log())

    def test_a_pending_return_keeps_its_leases_and_one_failed_read_is_retried(self):  # T-14444
        from sampo import bus
        with c.lock(bus._dir()):
            data = bus._leases()
            bus._claim(data, self.p, "builder-session", "T-0001", "edited.py", "*", 600, by="edit")
            bus._write_leases(data)
        with mock.patch("sampo.lanes.return_tip", return_value=""):
            hooks._mark_builder(self.pl, True)
        self.assertIsNone(self.returned())
        self.assertEqual([v["file"] for v in bus._leases().values()], ["edited.py"], "the lane is not handed on yet")
        with mock.patch("sampo.lanes.return_tip", side_effect=["", "b" * 40]):
            hooks._mark_builder(self.pl, True)
        self.assertTrue(self.returned())
        self.assertEqual(bus._leases(), {})

    def test_a_stopped_builder_stays_stopped_until_somebody_resumes_it(self):  # T-6947
        def seen(kind, **more):
            hooks._event({"kind": kind, "session_id": "s-1", "agent_id": AGENT, **more})
            running, stopped = {}, set()
            hooks._running("s-1", builders=running, stopped=stopped)
            return AGENT in running, AGENT in stopped
        self.assertEqual(seen("subagent_start", agent_type="sampo:builder"), (True, False))
        self.assertEqual(seen("subagent_stop"), (False, True))
        hooks._event({"kind": "bg_start", "session_id": "s-1", "id": "shell1"})  # another job of its session starts
        self.assertEqual(seen("subagent_stop"), (False, True))
        self.assertEqual(seen("bg_start", agent=True), (True, False), "SendMessage to it is a real resume")

    def test_a_restart_is_labelled_in_the_ledger_and_a_first_start_is_not(self):  # T-8825: 1 of 2 counts read it as no return
        for returned in (False, True, False):
            hooks._mark_builder(dict(self.pl), returned)
        rows = [e["data"] for e in c.ledger_events(self.p, ("builder_mark",))]
        self.assertEqual([(r["returned"], r.get("restart", False)) for r in rows],
                         [(False, False), (True, False), (False, True)])

    def test_a_report_claim_with_no_test_node_is_refused_at_the_return_and_a_resume_clears_it(self):
        # T-8683: the return reads the builder's last message; an uncited claim is a refusal kept on the task (verify_gaps
        # reaches the next prompt, report_refusals names it), and a resume drops it with the other return stamps
        lane = c.find_brief(self.p, "T-0001").meta["lane"]
        subprocess.run(["git", "init", "-q", lane], check=True)
        subprocess.run(["git", "-C", lane, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty",
                        "-m", "the builder's work"], check=True)
        pl = dict(self.pl, last_assistant_message="Done.\nClaims:\n- the parser accepts an empty string ->\n")
        hooks._mark_builder(pl, True)
        meta = c.find_brief(self.p, "T-0001").meta
        self.assertTrue(meta.get("report_refusals"), "an uncited claim is refused")
        self.assertTrue(any(x.startswith("report :: ") for x in meta.get("verify_gaps") or []), meta.get("verify_gaps"))
        hooks._mark_builder(dict(self.pl), False)
        self.assertIsNone(c.find_brief(self.p, "T-0001").meta.get("report_refusals"))

    def test_a_return_with_no_claims_block_is_refused_but_still_returns(self):  # T-8683: every brief asks for one
        lane = c.find_brief(self.p, "T-0001").meta["lane"]
        subprocess.run(["git", "init", "-q", lane], check=True)
        hooks._mark_builder(dict(self.pl, last_assistant_message="Done. Nothing to claim."), True)
        meta = c.find_brief(self.p, "T-0001").meta
        refusals = meta.get("report_refusals") or []  # this task is a FIX, so its class, edge and sibling lines are due too
        self.assertTrue(any("no Claims block" in x for x in refusals), refusals)
        self.assertTrue(self.returned())

    def test_the_mark_lands_while_another_process_holds_the_lock(self):
        holder = subprocess.Popen([sys.executable, "-c", HOLD, os.path.join(self.p.dir, ".lock"), "2"],
                                  stdout=subprocess.PIPE, text=True)
        self.addCleanup(holder.stdout.close)
        self.addCleanup(holder.wait)
        self.assertEqual(holder.stdout.readline().strip(), "held")
        hooks._mark_builder(self.pl, True)
        self.assertTrue(self.returned(), "the builder's stop was lost to a busy lock")
        self.assertNotIn("Traceback", self.log())

    def test_a_timeout_is_retried_and_noted_in_one_line(self):
        real, calls = cli.mutate, []

        def busy_twice(*a, **kw):
            calls.append(1)
            if len(calls) < 3:
                raise c.LockTimeout("lock busy")
            return real(*a, **kw)
        with mock.patch.object(cli, "mutate", busy_twice):
            hooks._mark_builder(self.pl, True)
        self.assertTrue(self.returned())
        with mock.patch.object(cli, "mutate", side_effect=c.LockTimeout("lock busy")):
            hooks._mark_builder(dict(self.pl), False)  # never lands: one line says so
        self.assertTrue(self.returned(), "the busy start changed nothing")
        lines = [ln for ln in self.log().splitlines() if "builder mark" in ln]
        self.assertEqual(len(lines), 2, lines)
        self.assertIn("busy 2x", lines[0])
        self.assertIn("busy 3x", lines[1])
        self.assertNotIn("Traceback", self.log())

    def test_briefs_are_parsed_outside_the_lock_and_a_no_op_takes_none(self):
        seen, real = [], c.load_briefs

        def spy(*a, **kw):
            seen.append(os.path.exists(os.path.join(self.p.dir, ".lock")) and self.locked())
            return real(*a, **kw)
        with mock.patch.object(c, "load_briefs", spy):
            hooks._mark_builder(self.pl, True)
        self.assertTrue(self.returned())
        self.assertTrue(seen)
        self.assertFalse(any(seen), "every brief parsed under the project lock")
        with mock.patch.object(cli, "mutate", side_effect=AssertionError("locked for a no-op")):
            hooks._mark_builder(self.pl, True)  # already marked: nothing to write

    def test_a_fixers_start_and_stop_mark_its_lane_task_too(self):  # T-5681 review: the editing set, not builder alone
        fixer = dict(self.pl, agent_type="sampo:fixer")
        hooks._mark_builder(fixer, True)
        self.assertTrue(self.returned())
        hooks._mark_builder(fixer, False)
        self.assertFalse(self.returned())

    def test_a_returned_builder_drops_every_lease_of_its_task(self):  # T-5594; T-6238: scope, edit and explicit alike
        from sampo import bus
        with c.lock(bus._dir()):
            data = bus._leases()
            bus._claim(data, self.p, "builder-session", "T-0001", "scope.py", "*", 600, by="scope")  # taken by lane start
            bus._claim(data, self.p, "builder-session", "T-0001", "edited.py", "*", 600, by="edit")  # taken by an edit
            bus._claim(data, self.p, "lane-T-0001", "T-0001", "pre.py", "*", 600)  # the brief's pre-claim
            bus._claim(data, self.p, "builder-session", "T-0002", "other.py", "*", 600, by="scope")  # another task's
            bus._write_leases(data)
        hooks._mark_builder(self.pl, True)
        self.assertTrue(self.returned())
        left = sorted((v["session"], v["file"]) for v in bus._leases().values())
        self.assertEqual(left, [("builder-session", "other.py"), ("lane-T-0001", "pre.py")])
        self.assertNotIn("Traceback", self.log())

    def test_the_main_sessions_take_on_the_task_stays_past_the_return(self):  # T-6238: a person's take is theirs
        from sampo import bus
        with c.lock(bus._dir()):
            data = bus._leases()
            bus._claim(data, self.p, "builder-session", "T-0001", "scope.py", "*", 600, by="scope")
            bus._claim(data, self.p, "main-sess", "T-0001", "mid_edit.py", "*", 600)  # fm lease take: no "by" tag
            bus._write_leases(data)
        hooks._mark_builder(self.pl, True)
        self.assertTrue(self.returned())
        left = sorted((v["session"], v["file"]) for v in bus._leases().values())
        self.assertEqual(left, [("main-sess", "mid_edit.py")])
        self.assertNotIn("Traceback", self.log())

    def test_a_lead_holding_a_builders_lease_is_not_a_builder_by_its_leases(self):  # T-6238: adversary
        from sampo import bus
        with c.lock(bus._dir()):
            data = bus._leases()
            bus._claim(data, self.p, "lead-sess", "T-0001", "mod.py", "f", 600, by="scope")  # the builder's lease, shared id
            bus._write_leases(data)
        briefs = c.load_briefs(self.p)
        self.assertFalse(bus._builder_caller(self.p, briefs), "the session's leases never make the caller a builder")  # the lead's take

    def test_a_busy_bus_lock_at_the_return_is_retried_once_with_a_longer_wait(self):  # T-6238
        from sampo import bus
        waits, real = [], bus.release

        def busy_once(p, tid, preclaim=True, by=None, wait=5.0):
            waits.append(wait)
            if len(waits) == 1:
                raise c.LockTimeout("bus lock busy")
            return real(p, tid, preclaim=preclaim, by=by, wait=wait)
        with mock.patch.object(bus, "release", busy_once):
            hooks._mark_builder(self.pl, True)
        self.assertEqual(waits, [5.0, 15.0])
        self.assertNotIn("builder release", self.log(), "a retry that lands is not a loss")

    def test_a_second_busy_bus_lock_at_the_return_is_logged(self):  # T-6238: a lost release is said, not swallowed
        from sampo import bus
        waits = []

        def busy(p, tid, preclaim=True, by=None, wait=5.0):
            waits.append(wait)
            raise c.LockTimeout("bus lock busy")
        with mock.patch.object(bus, "release", busy):
            hooks._mark_builder(self.pl, True)
        self.assertEqual(waits, [5.0, 15.0])
        self.assertIn("builder release", self.log())

    def locked(self):
        import fcntl
        fd = os.open(os.path.join(self.p.dir, ".lock"), os.O_RDWR)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
        except BlockingIOError:
            return True
        finally:
            os.close(fd)
