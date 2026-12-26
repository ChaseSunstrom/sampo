"""T-7341: a lease on a relative .fm-scratch path is keyed on its own worktree. .fm-scratch is git-ignored and per
worktree, so two lanes' report.txt are two files; a bare relative key made the second lane's take collide with the first."""
import os
import subprocess
import time
import unittest

from unittest import mock

from helpers import after
from test_bus import MOD, Base, linked_lane

from sampo import bus
from sampo import core as c


class ScratchLease(Base):
    def test_T7341_a_scratch_file_in_each_lane_takes_its_own_lease_and_is_not_refused_by_the_other(self):
        lanes = {}
        for name, sid in (("agent-a", "sess-a"), ("agent-b", "sess-b")):
            lane = linked_lane(self.repo, name)
            os.makedirs(os.path.join(lane, ".fm-scratch"), exist_ok=True)
            with open(os.path.join(lane, ".fm-scratch", "report.txt"), "w") as f:
                f.write("report\n")
            lanes[sid] = lane
        for sid, lane in lanes.items():
            r = self.fm("lease", "take", ".fm-scratch/report.txt", cwd=lane, check=False,
                        env={"CLAUDE_CODE_SESSION_ID": sid})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        files = sorted(v["file"] for v in bus._leases().values())
        self.assertEqual(len(files), 2, files)
        for lane in lanes.values():
            self.assertTrue(any(f.startswith(os.path.realpath(lane) + os.sep) and f.endswith(".fm-scratch/report.txt")
                                for f in files), (lane, files))

    def test_T7341_an_edit_in_scratch_is_keyed_by_its_worktree_path_not_the_bare_relative_one(self):
        p = self.project()
        lane = linked_lane(self.repo, "agent-c")
        path = os.path.join(lane, ".fm-scratch", "note.md")
        self.assertEqual(bus._lease_rel(p, path), os.path.realpath(path),
                         "a scratch file's key is the resolved path in its own worktree")
        self.assertEqual(bus._lease_rel(p, os.path.join(p.root, "mod.py")), "mod.py", "tracked files keep their relative key")
        alias = os.path.join(lane, "alias")
        os.symlink(os.path.join(lane, ".fm-scratch"), alias)
        self.assertEqual(bus._lease_rel(p, os.path.join(alias, "note.md")), bus._lease_rel(p, path),
                         "a symlink to the scratch folder keys the same file as the folder itself")

    def test_T7341_a_denied_edit_refuses_the_other_lanes_scratch_file_and_never_its_own(self):
        p = self.project()
        lanes = {}
        for name, sid in (("agent-a", "sess-a"), ("agent-b", "sess-b")):
            lane = linked_lane(self.repo, name)
            os.makedirs(os.path.join(lane, ".fm-scratch"), exist_ok=True)
            with open(os.path.join(lane, ".fm-scratch", "report.txt"), "w") as f:
                f.write("report\n")
            lanes[sid] = lane
            r = self.fm("lease", "take", ".fm-scratch/report.txt", cwd=lane, check=False,
                        env={"CLAUDE_CODE_SESSION_ID": sid})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a_file = os.path.join(lanes["sess-a"], ".fm-scratch", "report.txt")
        b_file = os.path.join(lanes["sess-b"], ".fm-scratch", "report.txt")
        pl = {"session_id": "sess-b", "tool_name": "Edit"}
        self.assertIsNone(bus.conflict(pl, p, b_file), "a lane's own scratch file is not refused")
        self.assertIsNotNone(bus.conflict(pl, p, a_file), "the other lane's scratch file is refused")


class LaneStartScope(unittest.TestCase):  # T-8261: lane start catches only a lock or an OS error around its scope take
    def test_only_a_lock_or_os_error_is_a_note_around_the_scope_take(self):
        # Releasing stale leases is best effort. A fault from the subsequent take that is neither a busy lock
        # nor an unwritable folder must fail the start, not pass as "leases not taken".
        import ast
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo", "lanes.py")
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        start = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_start")
        guards = []
        for node in ast.walk(start):
            takes = any(isinstance(x, ast.Attribute) and x.attr == "take_scope" for s in node.body for x in ast.walk(s)) \
                if isinstance(node, ast.Try) else False
            if takes:
                for h in node.handlers:
                    elts = h.type.elts if isinstance(h.type, ast.Tuple) else [h.type]
                    guards.append({e.attr if isinstance(e, ast.Attribute) else getattr(e, "id", None) for e in elts})
        self.assertEqual(guards, [{"LockTimeout", "OSError"}], "the scope take's handler must name only the two errors")


class LaneStartHandoff(Base):
    def setUp(self):
        super().setUp()
        self.tid = self.task(focus=False)
        self.lane = c.find_project(linked_lane(self.repo, "handoff"))
        b = c.find_brief(self.lane, self.tid)
        b.meta.update(lane=self.lane.root, scope=["mine.py", "busy.py"])
        c.save_brief(self.lane, b)

    def start(self, error):
        from types import SimpleNamespace
        from sampo import lanes, cli
        with mock.patch.object(cli, "cmd_focus"), mock.patch.object(cli, "out", side_effect=lambda args, data, text: data), \
                mock.patch.object(bus, "release_own", side_effect=error) as release:
            result = lanes._start(self.lane, SimpleNamespace(id=self.tid, json=True))
        release.assert_called_once_with(self.lane, [self.tid], takes=False)
        return result

    def test_release_error_does_not_skip_scope_or_steal_busy_files(self):
        bus.take_scope(self.lane, "T-9999", [("busy.py", "*")], me="peer")
        result = self.start(RuntimeError("private payload"))
        self.assertEqual(result["leases"], ["mine.py"])
        self.assertEqual([row["file"] for row in result["leases_held"]], ["busy.py"])
        self.assertIsNone(result["leases_error"])
        self.assertIn("RuntimeError", str(result["notes"]))
        self.assertNotIn("private payload", str(result))
        self.assertEqual({v["file"]: v["task"] for v in bus._leases().values()},
                         {"mine.py": self.tid, "busy.py": "T-9999"})

    def test_take_fault_still_refuses_after_release_failure(self):
        with mock.patch.object(bus, "take_scope", side_effect=RuntimeError("take failed")):
            with self.assertRaisesRegex(RuntimeError, "take failed"):
                self.start(OSError("release failed"))
        self.assertFalse(c.find_brief(self.lane, self.tid).meta.get("lane_started"))

    def test_policy_refusal_during_release_is_not_a_cleanup_note(self):
        with mock.patch.object(bus, "take_scope") as take:
            with self.assertRaises(c.PolicyError):
                self.start(c.PolicyError("refused"))
            take.assert_not_called()


class LeftScope(Base):
    """T-6737: a builder shares its lead's session, so past its term a builder's lease needs its lane at work too: a
    builder that died without a return blocked its files for as long as the lead's session lived. A process that is gone
    is proof; while it lives, a still lane is not: that takes six hours of it, a transcript as old, and two waking hours
    since another builder first asked."""

    def setUp(self):
        super().setUp()
        self.tid, self.other = self.task(focus=False), self.task("Other work", focus=False)
        self.lane = c.find_project(linked_lane(self.repo, "agent-left"))
        start = str(c.proc_ticks(os.getpid()))
        self.live, self.dead = (f"{bus.host_id()}|{os.getpid()}|{s}" for s in (start, "1"))
        self.meta(lane=self.lane.root, builder_proc=self.live)  # an Agent-tool builder records its lead's process
        me = {"pid": os.getpid(), "start": start, "host": bus.host_id(), "boot": bus._boot()}
        holder = mock.patch.object(bus, "session_holder", return_value=me)  # the lead's session: alive throughout
        holder.start()
        self.addCleanup(holder.stop)
        self.assertEqual(bus.take_scope(self.lane, self.tid, [("mod.py", "*")], me="lead"), (["mod.py"], []))

    def meta(self, **kw):
        b = c.find_brief(self.lane, self.tid)
        b.meta.update(kw)
        c.save_brief(self.lane, b)

    def take(self, minutes, awake=0):
        """What another builder of the same lead gets for the file: `minutes` on by the clock, `awake` of them with the
        machine running."""
        with mock.patch.object(bus.time, "time", return_value=time.time() + minutes * 60), \
                mock.patch.object(bus, "_awake", return_value=awake * 60.0, create=True):
            taken, held = bus.take_scope(self.project(), self.other, [("mod.py", "*")], me="lead")
        return "taken" if taken else "held"

    def transcript(self, minutes):
        """The builder's transcript, last written that many minutes on."""
        from sampo import cost
        folder = os.path.join(cost.transcripts_dir(self.repo), "lead", "subagents")
        self.assertTrue(folder.startswith(self.tmp), "never the real transcripts")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "agent-left.jsonl")
        with open(path, "a") as f:
            f.write("{}\n")
        os.utime(path, (time.time() + minutes * 60,) * 2)

    def test_a_live_process_with_a_long_still_lane_yields_after_two_waking_hours(self):
        self.transcript(1)
        self.assertEqual(self.take(420, 420), "held", "the first ask only notes how still it is")
        self.assertEqual(self.take(500, 500), "held", "80 minutes on")
        self.assertEqual(self.take(545, 545), "taken", "over two hours on, and nothing moved")

    def test_a_long_test_started_elsewhere_keeps_the_lease(self):
        self.transcript(1)
        for minutes in (60, 200, 340):
            self.assertEqual(self.take(minutes, minutes), "held", minutes)
        self.transcript(345)  # the test ended and the builder went on, with no file of its lane touched
        for minutes in (420, 600, 700):
            self.assertEqual(self.take(minutes, minutes), "held", minutes)

    def test_a_builder_waiting_out_a_usage_limit_keeps_the_lease(self):
        from sampo import lanes
        with mock.patch.object(lanes, "_usage_wall", return_value="05:00"):
            for minutes in (420, 600, 3000):
                self.assertEqual(self.take(minutes, minutes), "held", minutes)
        self.assertEqual(self.take(3010, 3010), "held", "the window is new: the builder has two waking hours to go on")
        self.assertEqual(self.take(3140, 3140), "taken")

    def test_a_machine_that_slept_or_a_clock_that_jumped_keeps_the_lease(self):
        self.assertEqual(self.take(600, 5), "held", "ten hours by the clock, five minutes awake")
        self.assertEqual(self.take(660, 65), "held")
        self.transcript(661)  # awake again, the builder goes on
        self.assertEqual(self.take(800, 205), "held", "its transcript is new")
        self.assertEqual(self.take(5000, 210), "held", "a second jump starts the two hours again")
        self.assertEqual(self.take(5100, 310), "held")

    def test_a_dead_builder_process_holds_its_scope_only_while_its_lane_is_at_work(self):
        self.meta(builder_proc=self.dead)
        self.assertEqual(self.take(5), "held", "in its term")
        self.assertEqual(self.take(25), "held", "past its term, its lane touched within the half hour")
        run = subprocess.Popen(["sleep", "600"], cwd=self.lane.root)  # its long test run
        self.addCleanup(run.wait)
        self.addCleanup(run.kill)
        self.assertEqual(self.take(120), "held", "a process works in the lane")
        run.kill()
        run.wait()
        self.assertEqual(self.take(120), "taken", "nothing in the lane, nothing new there")
        self.assertEqual({v["task"] for v in bus._leases().values()}, {self.other})
        self.assertEqual([e["task"] for e in c.ledger_events(self.project(), ["lease.expired"])], [self.tid])

    def test_a_returned_builder_holds_nothing_past_the_term(self):
        self.meta(builder_returned=c.now())
        self.assertEqual(self.take(5), "held", "a lease in its term stands: the return itself drops it")
        self.assertEqual(self.take(25), "taken")

    def test_a_removed_lane_holds_nothing_and_a_task_nobody_can_see_holds(self):
        self.meta(lane=self.lane.root + "-gone")
        with mock.patch.object(bus, "_briefs_now", return_value=[]), mock.patch.object(c, "find_brief", return_value=None):
            self.assertEqual(self.take(120), "held", "an unread task is not known to be gone")
        self.assertEqual(self.take(25), "taken")

    def test_an_edit_and_a_take_pass_a_left_lease_and_a_persons_take_holds(self):
        self.meta(builder_proc=self.dead)
        path = os.path.join(self.repo, "mod.py")
        pl = {"session_id": "peer", "tool_name": "Edit", "tool_input": {"file_path": path, "old_string": "a", "new_string": "b"}}
        with mock.patch.object(bus.time, "time", return_value=after(25 * 60)):
            self.assertIn("is leased by", bus.conflict(pl, self.project(), path) or "")
        with mock.patch.object(bus.time, "time", return_value=after(7200)):
            self.assertIsNone(bus.conflict(pl, self.project(), path))
            self.assertEqual(bus._leases(), {})
            data = {}
            bus._claim(data, self.project(), "lead", self.tid, "mod.py", "*", 1, by="scope")
            bus._claim(data, self.project(), "lead", self.tid, "notes.md", "*", 1, by="take")
        with mock.patch.object(bus.time, "time", return_value=after(14400)):
            bus._write_leases(data)
            self.assertEqual([v["file"] for v in bus.drop_left(self.project(), {"mod.py", "notes.md"})], ["mod.py"])
            self.assertEqual([v["file"] for v in bus._leases().values()], ["notes.md"], "a person's take lives with its session")


class LaneLocalLease(Base):
    """T-8615: a lane's own ANDON.md is git-ignored and per worktree, so it keys by its worktree as .fm-scratch does, and a
    lease of this session under a closed task or a gone lane is the caller's to drop, with no --force."""

    def lane_task(self, lane, status="active"):
        tid = self.task(title="Lane work", tier="S", focus=False)
        b = c.find_brief(self.project(), tid)
        b.meta["lane"], b.meta["status"] = lane, status
        c.save_brief(self.project(), b)
        return tid

    def two_lanes(self):
        out = {}
        for name, sid in (("t8615-a", "sess-a"), ("t8615-b", "sess-b")):
            lane = linked_lane(self.repo, name)
            with open(os.path.join(lane, "ANDON.md"), "w") as f:
                f.write("question\n")
            out[sid] = (lane, self.lane_task(lane))
        return out

    def test_T8615_two_lanes_own_andon_md_each_take_and_keep_a_lease_keyed_by_the_worktree(self):
        p = self.project()
        lanes = self.two_lanes()
        for sid, (lane, _) in lanes.items():
            r = self.fm("lease", "take", "ANDON.md", cwd=lane, check=False, env={"CLAUDE_CODE_SESSION_ID": sid})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        files = sorted(v["file"] for v in bus._leases().values())
        for lane, _ in lanes.values():
            self.assertIn(os.path.join(os.path.realpath(lane), "ANDON.md"), files, "the key shows the worktree path")
        self.assertEqual(bus._lease_rel(p, os.path.join(p.root, "ANDON.md")), os.path.join(os.path.realpath(p.root), "ANDON.md"))
        self.assertEqual(bus._lease_rel(p, os.path.join(p.root, "sub", "ANDON.md")), os.path.join("sub", "ANDON.md"),
                         "only the root note is lane-local")
        # the edit hook, as a lane runs it (its project's root is the lane): each Write of its own ANDON.md leases it
        for sid, (lane, _) in lanes.items():
            lp = c.find_project(lane)
            pl = {"session_id": sid, "tool_name": "Write", "tool_input": {}}
            path = os.path.join(lane, "ANDON.md")
            self.assertIsNone(bus.conflict(pl, lp, path), (sid, "own ANDON.md is never refused"))
            bus.after_edit(pl, lp, path)
        held = [v for v in bus._leases().values() if v["file"].endswith("ANDON.md")]
        self.assertEqual(len(held), 2, held)
        self.assertTrue(all(os.path.isabs(v["file"]) for v in held), held)
        a = os.path.join(lanes["sess-a"][0], "ANDON.md")
        self.assertIsNotNone(bus.conflict({"session_id": "sess-b", "tool_name": "Write"}, p, a), "the other lane's file holds")

    def test_T6384_every_lane_root_file_git_ignores_is_keyed_by_its_own_lane(self):
        lanes = [lane for lane, _ in self.two_lanes().values()]
        for pattern in c.SCRATCH_EXCLUDES:
            if pattern == "/.claude/worktrees/":
                continue  # the lanes themselves
            name = pattern.strip("/") + ("/note.txt" if pattern.endswith("/") else "")
            keys = {bus._lease_rel(c.find_project(lane), os.path.join(lane, name)) for lane in lanes}
            self.assertEqual(len(keys), 2, f"{name}: one lane's file would hold the other's: {keys}")

    def test_T8615_a_real_clash_on_a_tracked_file_in_the_shared_tree_still_blocks(self):
        p = self.project()
        self.assertEqual(bus._lease_rel(p, os.path.join(p.root, "mod.py")), "mod.py")
        self.assertEqual(self.fm("lease", "take", "mod.py", env={"CLAUDE_CODE_SESSION_ID": "sess-a"}).returncode, 0)
        pl = {"session_id": "sess-b", "tool_name": "Write", "tool_input": {}}
        self.assertIsNotNone(bus.conflict(pl, p, os.path.join(p.root, "mod.py")))
        self.assertIsNone(bus.conflict(dict(pl, session_id="sess-a"), p, os.path.join(p.root, "mod.py")))

    def test_T8615_block_a_bare_andon_md_lease_never_holds_against_a_lane_editing_its_own(self):
        p = self.project()
        lanes = self.two_lanes()
        data = bus._leases()
        bus._claim(data, p, "sess-a", lanes["sess-a"][1], "ANDON.md", "*", 600)  # a lease keyed bare, as before the fix
        bus._write_leases(data)
        lane, _ = lanes["sess-b"]
        lp = c.find_project(lane)
        self.assertEqual(lp.root, lane, "a lane's project is rooted at the lane, where a bare key is every lane's")
        pl = {"session_id": "sess-b", "tool_name": "Write", "tool_input": {}}
        self.assertIsNone(bus.conflict(pl, lp, os.path.join(lane, "ANDON.md")))
        self.assertEqual(c.ledger_events(p, kinds=["lease_block"]), [], "no lease_block is logged")
        bus.after_edit(pl, lp, os.path.join(lane, "ANDON.md"))
        self.assertEqual(c.ledger_events(p, kinds=["lease_block"]), [])

    def test_T8615_block_the_scratch_file_of_a_lane_is_not_held_by_a_bare_name(self):
        p = self.project()
        lane = linked_lane(self.repo, "t8615-scratch")
        os.makedirs(os.path.join(lane, ".fm-scratch"))
        data = bus._leases()
        bus._claim(data, p, "sess-a", None, ".fm-scratch/x.txt", "*", 600)
        bus._write_leases(data)
        pl = {"session_id": "sess-b", "tool_name": "Write", "tool_input": {}}
        self.assertIsNone(bus.conflict(pl, c.find_project(lane), os.path.join(lane, ".fm-scratch", "x.txt")))
        self.assertEqual(c.ledger_events(p, kinds=["lease_block"]), [])

    def forced(self):
        return c.ledger_events(self.project(), kinds=["lease.forced_drop"])

    def test_T8615_mine_a_leftover_lease_of_a_closed_task_is_the_callers_in_the_main_checkout(self):
        A = {"CLAUDE_CODE_SESSION_ID": "sess-a"}
        one = self.task(title="One", focus=True)
        self.fm("lease", "take", "a.py", env=A)
        self.task(title="Two", focus=True)  # One is parked
        self.fm("task", "drop", one, "not needed", env=A)
        data = bus._leases()
        bus._claim(data, self.project(), "sess-a", one, "a.py", "*", 600)  # a leftover: the drop released its own
        bus._write_leases(data)
        out = self.fm("lease", "drop", "a.py", env=A, check=False)
        self.assertIn("Dropped 1 lease(s)", out.stdout, out.stdout + out.stderr)
        self.assertEqual(bus._leases(), {})

    def test_T8615_mine_a_lease_under_a_task_whose_lane_is_gone_is_the_callers(self):
        A = {"CLAUDE_CODE_SESSION_ID": "sess-a"}
        self.task(title="One", focus=True)
        gone = self.lane_task(os.path.join(self.repo, ".claude", "worktrees", "t8615-gone"), status="blocked")
        data = bus._leases()
        bus._claim(data, self.project(), "sess-a", gone, "b.py", "*", 600)
        bus._write_leases(data)
        out = self.fm("lease", "drop", "b.py", env=A, check=False)
        self.assertIn("Dropped 1 lease(s)", out.stdout, out.stdout + out.stderr)

    def test_T8615_forced_own_and_closed_own_task_drops_log_no_forced_drop_and_a_live_sibling_still_needs_force(self):
        A = {"CLAUDE_CODE_SESSION_ID": "sess-a"}
        lane = linked_lane(self.repo, "t8615-own")
        own = self.lane_task(lane)
        sib_lane = linked_lane(self.repo, "t8615-sib")
        sib = self.lane_task(sib_lane)
        self.fm("lease", "take", "a.py", env=A, cwd=lane)  # the lane's own task
        data = bus._leases()
        bus._claim(data, self.project(), "sess-a", sib, "s.py", "*", 600)  # a live sibling's, under the shared session id
        old = self.task(title="Old", focus=False)
        b = c.find_brief(self.project(), old)
        b.meta["lane"], b.meta["status"] = lane, "done"
        c.save_brief(self.project(), b)
        bus._claim(data, self.project(), "sess-a", old, "o.py", "*", 600)  # a leftover of its closed task
        bus._write_leases(data)
        r = self.fm("lease", "drop", "a.py", "o.py", env=A, cwd=lane)
        self.assertIn("Dropped 2 lease(s)", r.stdout, r.stdout + r.stderr)
        self.assertEqual(self.forced(), [], "no forced drop for the lane's own task or its closed one")
        kept = self.fm("lease", "drop", "s.py", env=A, cwd=lane)
        self.assertIn("Dropped 0 lease(s)", kept.stdout)
        self.assertIn("--force", kept.stderr, "a live sibling's lease is kept")
        self.assertEqual(self.forced(), [])
        self.fm("lease", "drop", "s.py", "--force", env=A, cwd=lane)
        self.assertEqual([e["data"]["file"] for e in self.forced()], ["s.py"], "a forced drop of a sibling's is logged")
        self.assertTrue(own and sib)


class FinishedClaims(Base):
    """T-10733: a builder's return keeps its lane's function post for the land, not for the 40 minutes of a building lane's
    post: a brief written while the lane waits to land still sees the functions it changed. The lane's land or removal drops it."""

    def posted(self):
        p = self.project()
        tid = self.task(focus=False)
        bus.post_intent(p, tid, [("mod.py", "f"), ("mod.py", "g"), ("other.py", "*")])
        return p, tid

    def later(self, seconds):
        from unittest import mock
        return mock.patch("sampo.bus.time.time", return_value=time.time() + seconds)

    def test_T10733_a_building_lanes_post_lapses_after_INTENT_S(self):
        p, tid = self.posted()
        with self.later(bus.INTENT_S + 60):
            self.assertEqual([v for v in bus.live_intents(p) if v["task"] == tid], [])

    def test_T10733_a_finished_lanes_claim_outlives_the_post_lapse_and_a_building_pass_skips_it(self):
        p, tid = self.posted()
        self.assertTrue(bus.release_return(p, tid))
        with self.later(bus.INTENT_S + 60):
            posts = [v for v in bus.live_intents(p) if v["task"] == tid]
            self.assertEqual(len(posts), 1, "the finished post is live past INTENT_S")
            self.assertTrue(posts[0].get("finished"))
            self.assertEqual(bus.intent_claims(p, "T-9999", ["mod.py::f"]), [("mod.py::f", tid)])
            self.assertEqual(bus.intent_claims(p, "T-9999", ["mod.py::f"], building=True), [],
                             "a queued task waits for a building peer only")
        with self.later(bus.FINISHED_S + 60):
            self.assertEqual([v for v in bus.live_intents(p) if v["task"] == tid], [], "a finished post lapses too, in the end")

    def test_T10733_a_building_peer_still_claims_in_the_building_pass(self):
        p, tid = self.posted()
        self.assertEqual(bus.intent_claims(p, "T-9999", ["mod.py::f"], building=True), [("mod.py::f", tid)])

    def test_T10733_the_land_or_the_removal_drops_a_finished_claim(self):
        p, tid = self.posted()
        bus.release_return(p, tid)
        bus.release(p, tid, preclaim=False, by=bus.BUILDER_TAGS)
        self.assertEqual(len(bus.live_intents(p)), 1, "a second return leaves the finished post")
        bus.release(p, tid)
        self.assertEqual(bus.live_intents(p), [])

    def test_T10733_a_return_with_no_post_makes_none(self):
        p = self.project()
        tid = self.task(focus=False)
        self.assertTrue(bus.release_return(p, tid))
        self.assertEqual(bus.live_intents(p), [])

    def test_T10733_a_builder_commit_after_the_return_makes_the_post_a_building_one_again(self):
        p, tid = self.posted()
        bus.release_return(p, tid)
        bus.post_intent(p, tid, [("mod.py", "f")])  # the lane resumed and starts again
        self.assertEqual(bus.intent_claims(p, "T-9999", ["mod.py::f"], building=True), [("mod.py::f", tid)])
        with self.later(bus.INTENT_S + 60):
            self.assertEqual([v for v in bus.live_intents(p) if v["task"] == tid], [], "and lapses like a building one")


class UnionLease(Base):  # T-9041: a lease on a union-merged file (CHANGELOG.md) parks no lane; an ordinary file still does
    def test_T9041_a_builder_lease_on_a_union_file_never_parks_another_lane(self):
        from types import SimpleNamespace
        from sampo import lanes as slanes
        p = self.project()
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("CHANGELOG.md merge=union\n")
        data = {}
        bus._claim(data, p, "sess-a", "T-0001", "CHANGELOG.md", "*", 600, by="lane")
        bus._claim(data, p, "sess-a", "T-0001", "mod.py", "*", 600, by="lane")
        bus._write_leases(data)
        other = SimpleNamespace(id="T-0002")
        self.assertEqual(slanes._lease_clashes(p, other, ["CHANGELOG.md"], {}), [],
                         "a union file's lease never refuses or parks another lane")
        self.assertEqual(len(slanes._lease_clashes(p, other, ["mod.py"], {})), 1,
                         "an ordinary file's builder lease still parks another lane")

    def test_a_builder_lease_on_a_merge_driver_file_never_parks_another_lane(self):
        """2026-12-04: a builder's MASTER.md::* lease held 2 accepted lanes out of a fast merge; MASTER.md merges by the
        sampo-map driver, so it keeps no two lanes apart."""
        from types import SimpleNamespace
        from sampo import lanes as slanes
        p = self.project()
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("MASTER.md merge=sampo-map\n")
        with open(os.path.join(self.repo, ".git", "config"), "a") as f:
            f.write('[merge "sampo-map"]\n\tdriver = true %O %A %B\n')
        data = {}
        bus._claim(data, p, "sess-a", "T-0001", "MASTER.md", "*", 600, by="lane")
        bus._write_leases(data)
        self.assertEqual(slanes._lease_clashes(p, SimpleNamespace(id="T-0002"), ["MASTER.md"], {}), [])


class AcceptedLaneLease(Base):  # T-10713: a finished, accepted lane lands; the builder holding the lease merges trunk later
    def test_an_accepted_lane_is_never_held_by_another_builders_function_lease(self):
        """2026-12-04 13:05: three accepted lanes in a row were refused because builders started an hour earlier leased
        the functions they change (fm5 lost three the same way at 10:21). Landing first: the accepted lane merges, and
        the builder that holds the lease merges trunk on its return as for any moved base."""
        from types import SimpleNamespace
        from sampo import lanes as slanes
        p = self.project()
        data = {}
        bus._claim(data, p, "sess-a", "T-0001", "mod.py", "*", 600, by="lane")
        bus._write_leases(data)
        accepted = SimpleNamespace(id="T-0002", meta={"accepted_at": "1796400000.0"})
        building = SimpleNamespace(id="T-0003", meta={})
        self.assertEqual(slanes._lease_clashes(p, accepted, ["mod.py"], {}), [], "an accepted lane is never held")
        self.assertEqual(len(slanes._lease_clashes(p, building, ["mod.py"], {})), 1, "a lane not yet accepted still is")




# T-7912: a task's leases drop when its focus moves or its work passes to a lane, so a lead's whole-file lease never
# outlives its focus and blocks the runner workers; a session's own drop releases its leases without --force.
# map-links: plugin/lib/sampo/bus.py
A = {"CLAUDE_CODE_SESSION_ID": "sess-a"}
B = {"CLAUDE_CODE_SESSION_ID": "sess-b"}


class LeaseDropsWithFocus(Base):
    def new_task(self, title, focus=True):
        args = ["task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s"]
        if focus:
            args.append("--focus")
        return self.fm_json(*args, env=A)["id"]

    def test_a_refocus_drops_the_leaving_tasks_whole_file_lease(self):
        # the lead's Write leases a.py whole under One; focusing Two must not leave that lease to block a runner worker
        self.new_task("One")
        self.fm("lease", "take", "a.py", env=A)
        self.assertIn("a.py", self.fm("lease", "list").stdout)
        self.new_task("Two")
        self.assertNotIn("a.py", self.fm("lease", "list").stdout, "the focus that left One released its lease")

    def test_a_session_own_drop_after_refocus_needs_no_force(self):
        one = self.new_task("One")
        self.fm("lease", "take", "a.py", env=A)
        two = self.new_task("Two")
        self.fm("focus", two, env=A)
        r = self.fm("lease", "drop", "a.py", env=A, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("--force", r.stdout + r.stderr, "the session's own lease is not held by another session")
        self.assertNotIn("a.py", self.fm("lease", "list").stdout)
        self.assertTrue(one)

    def test_T6384_a_named_drop_frees_my_take_under_an_open_task_with_no_lane_and_keeps_a_builders(self):
        self.new_task("One")
        self.fm("lease", "take", "a.py", env=A)
        self.fm("lease", "take", "b.py", env=A)
        two = self.new_task("Two", focus=False)  # open, no lane, not the active task: no builder can hold its leases
        data = bus._leases()
        for v in data.values():
            v["task"] = two
            if v["file"] == "b.py":
                v["by"] = "lane"  # a builder's lease, as its lane's take leaves it: a live builder's lease stays
        bus._write_leases(data)
        r = self.fm("lease", "drop", "a.py", env=A, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("a.py", self.fm("lease", "list").stdout, "my own take under an idle open task is freed")
        r = self.fm("lease", "drop", "b.py", env=A, check=False)
        self.assertIn("b.py", self.fm("lease", "list").stdout, "a builder's lease under an open task stays without --force")

    def test_release_own_drops_only_the_named_tasks_takes_of_the_session(self):
        # a lane handoff: the lead's own takes under the handed task drop; a builder's tagged leases stay with the lane
        one = self.new_task("One")
        self.fm("lease", "take", "a.py", env=A)
        self.fm("lease", "take", "b.py", env=A)
        p = self.project()
        b_lease = bus._leases()
        for v in b_lease.values():
            if v["file"] == "b.py":
                v["by"] = "scope"  # a builder's tag, as a lane start's scope take leaves it
        bus._write_leases(b_lease)
        dropped = bus.release_own(p, [one], "sess-a")
        self.assertEqual([v["file"] for v in dropped], ["a.py"], "the lead's own take drops")
        held = self.fm("lease", "list").stdout
        self.assertNotIn("a.py", held)
        self.assertIn("b.py", held, "a builder-tagged lease stays with its lane")
        self.assertEqual(bus.release_own(p, [one], "sess-b"), [], "another session's leases are not touched")

    def test_a_builder_lane_handoff_keeps_the_leads_takes(self):
        # builder lanes share the lead's session id: a lane start (takes=False) drops no person-tagged take under the task
        one = self.new_task("One")
        self.fm("lease", "take", "a.py", env=A)
        p = self.project()
        self.assertEqual(bus.release_own(p, [one], "sess-a", takes=False), [], "the lead's take survives a lane handoff")
        self.assertIn("a.py", self.fm("lease", "list").stdout)


class SameTaskRunWorker(Base):  # T-11386: a fm code run's worker is not refused by a lease on the task it works, whoever took it
    def test_a_runs_worker_is_not_refused_by_a_lead_scope_lease_on_its_own_task(self):
        p = self.project()
        path = os.path.join(self.repo, "mod.py")
        with open(path, "w") as f:
            f.write(MOD)
        tid = self.task(title="Scope task", tier="S", focus=True)
        with c.lock(bus._dir()):
            data = bus._leases()
            bus._claim(data, p, "lead-sid", tid, "mod.py", "*", 600, by="scope")  # the lead's scope lease, under the task
            bus._write_leases(data)
        pl = {"tool_name": "Edit", "tool_input": {"file_path": path, "old_string": "a = x + 1", "new_string": "a = x + 2"},
              "session_id": "worker-turn-1"}
        bus.record_run(p.slug, tid, os.getpid())  # T-12358: the worker needs a run record in its chain, not the variable alone
        with mock.patch.dict(os.environ, {"FOREMAN_WORKER_OF": f"fm-code-{tid}"}):
            self.assertIsNone(bus.conflict(pl, p, path), "the run's own task's lease does not refuse its worker")
        with mock.patch.dict(os.environ, {"FOREMAN_WORKER_OF": "fm-code-T-9999"}):
            self.assertIsNotNone(bus.conflict(pl, p, path), "a run on another task is still refused")
        with c.lock(bus._dir()):  # a person's explicit take on the same task still holds against the run's worker
            data = bus._leases()
            bus._claim(data, p, "person-sid", tid, "mod.py", "*", 600, by="take")
            bus._write_leases(data)
        with mock.patch.dict(os.environ, {"FOREMAN_WORKER_OF": f"fm-code-{tid}"}):
            self.assertIsNotNone(bus.conflict(pl, p, path), "a person's take holds against the run's worker")
        plain = {k: v for k, v in os.environ.items() if k != "FOREMAN_WORKER_OF"}
        with mock.patch.dict(os.environ, plain, clear=True):
            self.assertIsNotNone(bus.conflict(dict(pl, session_id="someone-else"), p, path),
                                 "a session that is no run is still refused")


class LeaseDenialText(Base):  # T-7926, T-7927, T-8591: the denial names the clock time and says not to retry; a huge lease caps
    def test_the_denial_names_the_clock_time_and_says_not_to_retry(self):
        p = self.project()
        path = os.path.join(self.repo, "mod.py")
        data = {}
        bus._claim(data, p, "sess-a", "T-0001", "mod.py", "*", 600, by="take")
        bus._write_leases(data)
        pl = {"session_id": "someone-else", "tool_name": "Edit", "tool_input": {"file_path": path}}
        msg = bus.conflict(pl, p, path)
        self.assertIn(" until ", msg)
        self.assertIn("Do not retry this edit", msg)
        self.assertNotIn("more min", msg)

    def test_until_clock_is_a_time_today_a_date_later_and_never_for_an_unwritable_time(self):
        import re
        self.assertTrue(re.fullmatch(r"\d{2}:\d{2}", bus.until_clock(time.time())))  # today: the clock time alone
        self.assertTrue(re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", bus.until_clock(after(3 * 86400))))
        self.assertEqual(bus.until_clock(1e300), "never")  # an absurd lease reads as never, not an exception

    def test_the_lease_listing_names_the_clock_time_the_denial_does(self):  # T-14944
        until = 1_900_000_000.0
        self.assertEqual(bus._lease_remaining({"until": until, "holder": "h"}), f"until {bus.until_clock(until)}")
        self.assertEqual(bus._lease_remaining({"until": time.time() - 5, "holder": "h"}), "holder still active")

class NonTextEdit(Base):  # T-14019: an edit whose old or new text is not a string is refused where a lease holds
    def test_a_non_text_edit_field_is_refused_under_a_lease(self):
        p = self.project()
        self.assertEqual(self.fm("lease", "take", "mod.py", env={"CLAUDE_CODE_SESSION_ID": "sess-a"}).returncode, 0)
        pl = {"session_id": "sess-b", "tool_name": "Edit", "tool_input": {"old_string": ["x"], "new_string": "y"}}
        path = os.path.join(p.root, "mod.py")
        why = bus.conflict(pl, p, path)
        self.assertIsNotNone(why)
        self.assertIn("not a string", why)
        self.assertIsNone(bus.conflict(dict(pl, session_id="sess-a"), p, path), "the holder's own edit is not refused")
