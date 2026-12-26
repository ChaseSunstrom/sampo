"""T-1068: lanes claim the files and symbols they will change up front; an overlapping claim is refused naming the
holder and its task."""
# map-links: plugin/agents/builder.md
import json
import os
import re
import subprocess
import time
import unittest
from unittest import mock

from helpers import read_text
from test_bus import Base, linked_lane

from sampo import core as c

A = {"CLAUDE_CODE_SESSION_ID": "sess-a"}
B = {"CLAUDE_CODE_SESSION_ID": "sess-b"}


def builder_tag(rel):
    """T-7912: a focus move drops the lead's own takes under the task it leaves, so a lease that must outlive a refocus
    is a builder's, tagged as a lane's (BUILDER_TAGS), as a lane's scope and edits are."""
    from sampo import bus
    data = bus._leases()
    for v in data.values():
        if v["file"] == rel:
            v["by"] = "lane"
    bus._write_leases(data)


class LeaseLiveness(unittest.TestCase):
    """T-8458. Owner continuity after a term, safe takeover and protection of an exact lock inode."""

    def setUp(self):
        from sampo import bus
        self.bus = bus
        self.snap = {"claude_pid": 4123, "claude_start": "87654"}
        for patch in (mock.patch.object(bus, "_snapshot", return_value=self.snap),
                      mock.patch.object(bus, "host_id", return_value="fixture-host"),
                      mock.patch.object(bus, "_boot", return_value="fixture-boot"),
                      mock.patch.object(c, "proc_ticks", return_value=87654)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_explicit_lease_survives_a_long_running_holder_but_not_pid_reuse_or_a_reboot(self):
        import tempfile
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.bus, "_dir", return_value=folder), \
                mock.patch.object(self.bus.time, "time", return_value=1000) as now:
            leases, project = {}, SimpleNamespace(slug="fixture")
            for name, tag in (("explicit", "take"), ("activity", "edit")):
                self.bus._claim(leases, project, "owner", "T-1", name, "*", 50, by=tag)
            self.bus._write_leases(leases)
            now.return_value = 2000
            self.assertEqual(self.bus._lease_remaining(next(iter(self.bus._leases().values()))), "holder still active")
            self.assertEqual([row["file"] for row in self.bus._leases().values()], ["explicit"])
            with mock.patch.object(c, "proc_ticks", return_value=99999):
                self.assertEqual(self.bus._leases(), {})
            with mock.patch.object(self.bus, "_boot", return_value="another-boot"):
                self.assertEqual(self.bus._leases(), {})
            with mock.patch.object(c, "proc_ticks", return_value=0), mock.patch.object(c, "_alive", return_value=False):
                self.assertEqual(self.bus._leases(), {})

    def test_a_scope_lease_outlasts_its_term_while_its_builder_session_lives(self):  # T-6737: as a lane take does
        import tempfile
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.bus, "_dir", return_value=folder), \
                mock.patch.object(self.bus.time, "time", return_value=1000) as now:
            leases, project = {}, SimpleNamespace(slug="fixture")
            self.bus._claim(leases, project, "owner", "T-1", "scoped", "*", 50, by="scope")
            self.bus._write_leases(leases)
            now.return_value = 2000
            self.assertEqual([row["file"] for row in self.bus._leases().values()], ["scoped"])
            with mock.patch.object(c, "proc_ticks", return_value=99999):
                self.assertEqual(self.bus._leases(), {}, "a builder session that is gone frees its scope")

    def test_unknown_ticks_preserve_a_live_pid_and_no_legacy_session_is_attributed_to_the_caller(self):
        holder = self.bus.session_holder("owner")
        with mock.patch.object(c, "proc_ticks", return_value=0), mock.patch.object(c, "_alive", return_value=True), \
                mock.patch.object(c, "_zombie", return_value=False):
            self.assertTrue(self.bus.holder_live(holder))
        self.snap.clear()
        self.assertIsNone(self.bus.session_holder("owner"))

    def test_fleet_claim_checks_the_recorded_owner_after_slack_without_publishing_its_pid_or_host(self):
        from types import SimpleNamespace
        from sampo import claims
        client = object.__new__(claims.Claims)
        client.me, client.parts = {"id": "me", "named": False}, {}
        client.clone, client.host, client.session, client.slug = "one", "h", "owner", "fixture"
        client.remote = "fixture-remote"
        client._git = mock.Mock(return_value=SimpleNamespace(returncode=0, stdout="abc"))
        client._commit("T-1", 10000)
        body = json.loads(client._git.call_args.args[-1])
        self.assertIn("holder", body)
        self.assertFalse({"pid", "start", "boot"} & body.keys())
        self.assertNotIn("fixture-host", json.dumps(body))
        late = 10000 + claims.TTL + claims.SLACK + 1
        client.clone, client.session = "two", "another"
        client._remote_refs = mock.Mock(return_value={client.ref("T-1"): "abc"})
        client._body = mock.Mock(return_value=body)
        client._push = mock.Mock(return_value="ok")
        self.assertFalse(client.list(now=late)[0]["expired"])
        self.assertEqual(client.take("T-1", now=late)["result"], "held")
        client._push.assert_not_called()
        with mock.patch.object(self.bus, "host_id", return_value="different-host"):
            self.assertTrue(claims.expired(body, late))
        with mock.patch.object(c, "proc_ticks", return_value=87655):
            self.assertFalse(claims.expired(body, late - 1))
            self.assertTrue(client.list(now=late)[0]["expired"])
            self.assertEqual(client.take("T-1", now=late)["result"], "taken")
            client._push.assert_called_once_with([(client.ref("T-1"), "abc", "abc")])

    def test_old_index_lock_open_under_an_alias_is_retained_and_unreadable_probes_never_allow_removal(self):
        import tempfile
        from pathlib import Path
        from sampo import recover
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp, "index.lock")
            lock.touch()
            fd = Path(tmp, "987", "fd")
            fd.mkdir(parents=True)
            os.link(lock, fd / "4")
            st = lock.stat()
            Path(tmp, "self").mkdir()
            with mock.patch("sampo.lanes.PROC", tmp):
                self.assertTrue(recover._index_open(lock, st, [(987, "/", "git")]))
                with mock.patch.object(os, "scandir", side_effect=PermissionError):
                    self.assertIsNone(recover._index_open(lock, st, [(987, "/", "git")]))
            rep = {"left": [], "locks": []}
            with mock.patch("sampo.lanes.git_pids", return_value=[]), mock.patch.object(recover, "_index_open", return_value=None):
                self.assertFalse(recover._clear_old_index(str(lock), {str(lock): (tmp, st)}, rep))
            self.assertTrue(lock.exists())
            self.assertEqual(rep["locks"], [])
            self.assertTrue(rep["left"])


class Claims(Base):
    def test_a_second_claim_on_the_same_symbol_fails_naming_the_holder(self):
        first = self.fm("lease", "take", "a.py::f", env=A)
        self.assertEqual(first.returncode, 0, first.stderr)
        r = self.fm("lease", "take", "a.py::f", env=B, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sess-a", r.stderr + r.stdout)
        self.assertIn("T-", r.stderr + r.stdout, "names its task")
        self.assertEqual(self.fm("lease", "take", "a.py::g", env=B).returncode, 0, "another symbol is free")

    def test_a_file_wide_claim_overlaps_any_symbol_and_warn_takes_it(self):
        self.fm("lease", "take", "a.py", env=A)
        r = self.fm("lease", "take", "a.py::f", "b.py::h", env=B, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("b.py", self.fm("lease", "list").stdout, "a refused claim takes none of its targets")
        r = self.fm("lease", "take", "a.py::f", "--warn", env=B)
        self.assertIn("overlaps", r.stdout + r.stderr)
        self.assertIn("a.py::f", self.fm("lease", "list").stdout)

    def test_a_refused_take_is_logged_with_the_target_and_its_holder(self):  # T-14585
        self.fm("lease", "take", "a.py", env=A)
        self.assertNotEqual(self.fm("lease", "take", "a.py::f", env=B, check=False).returncode, 0)
        events = c.ledger_events(self.project(), kinds=["lease_take_refused"])
        self.assertEqual([e["data"]["what"] for e in events], ["a.py::f"])
        self.assertTrue(events[0]["data"]["holder"])

    def test_a_bare_drop_keeps_another_tasks_leases_in_the_same_session(self):
        # T-1216: builder lanes share the main session's id; a builder's bare drop released the main thread's leases
        self.fm("task", "new", "One", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus", env=A)
        self.fm("lease", "take", "a.py", env=A)
        builder_tag("a.py")  # a lane's lease: the focus move keeps it
        self.fm("task", "new", "Two", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus", env=A)
        self.fm("lease", "take", "b.py", env=A)
        self.assertIn("Dropped 1 lease(s)", self.fm("lease", "drop", env=A).stdout)
        held = self.fm("lease", "list").stdout
        self.assertIn("a.py", held, "the first task's lease stays")
        self.assertNotIn("b.py", held)

    def test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases(self):
        # T-2870: T-2868's builder, between steps, dropped 16 leases of the shared session, the main thread's included
        one = self.fm_json("task", "new", "One", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s",
                           "--focus", env=A)["id"]
        self.fm("lease", "take", "a.py", env=A)
        builder_tag("a.py")  # a lane's lease: the focus move keeps it
        two = self.fm_json("task", "new", "Two", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s",
                           "--focus", env=A)["id"]
        self.fm("lease", "take", "b.py", env=A)
        self.fm("task", "block", two, "waits", env=A)  # nothing active now
        self.assertIn("Dropped 0 lease(s)", self.fm("lease", "drop", env=A).stdout, "open tasks keep theirs")
        held = self.fm("lease", "list").stdout
        self.assertIn("a.py", held)
        self.assertIn("b.py", held)
        self.fm("task", "drop", one, "not needed", env=A)
        self.fm("lease", "drop", env=A)
        held = self.fm("lease", "list").stdout
        self.assertNotIn("a.py", held, "a closed task's lease is freed")
        self.assertIn("b.py", held)

    def test_a_file_named_drop_keeps_another_tasks_leases_in_the_same_session(self):
        # T-1416: a builder lane's `fm lease drop plugin/lib/fmcode.py` freed two other lanes' leases on that file
        self.fm("task", "new", "One", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus", env=A)
        self.fm("lease", "take", "a.py::f", env=A)
        builder_tag("a.py")  # a lane's lease: the focus move keeps it
        self.fm("task", "new", "Two", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus", env=A)
        self.fm("lease", "take", "a.py::g", env=A)
        self.assertIn("Dropped 1 lease(s)", self.fm("lease", "drop", "a.py", env=A).stdout)
        held = self.fm("lease", "list").stdout
        self.assertIn("a.py::f", held, "the first task's lease stays")
        self.assertNotIn("a.py::g", held)

    def test_another_task_of_the_same_session_is_refused_and_warn_keeps_both(self):
        # T-1588: builder lanes share the main session's id; T-1510's take handed T-1509's live lease to itself
        one = self.fm_json("task", "new", "One", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s",
                           env=A)["id"]
        self.fm("focus", one, env=A)
        self.fm("lease", "take", "a.py", env=A)
        builder_tag("a.py")  # a lane's lease: the focus move keeps it
        self.fm("task", "new", "Two", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus", env=A)
        r = self.fm("lease", "take", "a.py", env=A, check=False)
        self.assertNotEqual(r.returncode, 0, "another task's lease isn't mine because the session is")
        self.assertIn(one, r.stderr + r.stdout)
        self.fm("lease", "take", "a.py", "--warn", env=A)
        rows = self.fm_json("lease", "list")["leases"]
        self.assertEqual(len([v for v in rows if v["file"] == "a.py"]), 2, "both tasks' claims stay")
        self.assertEqual(self.fm("lease", "take", "b.py", env=A).returncode, 0)
        self.assertEqual(self.fm("lease", "take", "b.py", env=A).returncode, 0, "a task retakes its own lease")
        from sampo import bus
        bus.release(self.project(), one)  # the lane is removed: its task's leases go with it
        self.assertEqual(len([v for v in self.fm_json("lease", "list")["leases"] if v["file"] == "a.py"]), 1)

    def test_drop_releases_only_the_callers_leases_and_force_names_a_foreign_one(self):
        # T-3371: a lane's drop took leases of tasks it couldn't see; another lane's bare drop said "Dropped 0"
        from sampo import bus
        self.fm("task", "new", "One", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus", env=A)
        self.fm("lease", "take", "a.py", env=A)
        bus.preclaim(self.project(), self.fm_json("status")["active"]["id"], ["pre.py"])
        self.fm("lease", "take", "b.py", env=B)
        out = self.fm("lease", "drop", env=A).stdout
        self.assertIn("Dropped 1 lease(s)", out, "its own take only")
        held = self.fm("lease", "list").stdout
        self.assertIn("b.py", held, "another session's lease stays")
        self.assertIn("pre.py", held, "the main checkout never drops the lane's pre-claim")
        named = self.fm("lease", "drop", "b.py", env=A)
        self.assertIn("Dropped 0 lease(s)", named.stdout)
        self.assertIn("--force", named.stderr)
        self.assertIn("Dropped 1 lease(s)", self.fm("lease", "drop", "b.py", "--force", env=A).stdout)
        self.assertIn("lease.forced_drop", read_text(os.path.join(self.project().dir, "ledger.jsonl")))
        self.assertIn("dropped with --force", read_text(os.path.join(bus._dir(), "mail.jsonl")), "the holder is told")
        for bad in (["drop", "--force"], ["list", "--force"], ["take", "c.py", "--force"]):
            self.assertNotEqual(self.fm("lease", *bad, env=A, check=False).returncode, 0)

    def test_a_bare_drop_with_no_active_task_keeps_a_lease_of_a_task_it_cannot_see(self):
        from sampo import bus
        data = bus._leases()
        bus._claim(data, self.project(), "sess-a", "T-9999", "z.py", "*", 600)
        bus._write_leases(data)
        self.fm("lease", "take", "q.py", env=A)
        self.assertIn("Dropped 1 lease(s)", self.fm("lease", "drop", env=A).stdout)
        self.assertIn("z.py", self.fm("lease", "list").stdout)

    def test_dropping_a_file_releases_its_symbol_leases(self):
        self.fm("lease", "take", "a.py::f", "a.py::g", "c.py::h", env=A)
        self.assertIn("Dropped 2 lease(s)", self.fm("lease", "drop", "a.py", env=A).stdout)
        held = self.fm("lease", "list").stdout
        self.assertNotIn("a.py", held)
        self.assertIn("c.py::h", held)

    def test_drop_and_expiry_free_the_claim(self):
        self.fm("lease", "take", "a.py::f", env=A)
        self.fm("lease", "drop", "a.py::f", env=A)
        self.assertEqual(self.fm("lease", "take", "a.py::f", env=B).returncode, 0)
        self.fm("lease", "take", "c.py", "--minutes", "1", env=A)
        self.assertNotEqual(self.fm("lease", "take", "c.py", env=B, check=False).returncode, 0, "held")
        path = os.path.join(self.home, "state", "bus", "leases.json")
        with open(path) as f:
            rows = json.load(f)
        for lease in rows.values():  # T-13907 takes no --minutes under zero: the lease's own time runs out instead
            lease["until"] = time.time() - 1
        with open(path, "w") as f:
            json.dump(rows, f)
        self.assertEqual(self.fm("lease", "take", "c.py", env=B).returncode, 0, "expired")

    def test_a_bare_drop_releases_every_lease_this_session_holds(self):
        # T-1134: the brief says "fm lease drop when done"; five builders ran it bare and got only usage
        self.fm("lease", "take", "a.py::f", "b.py", env=A)
        self.fm("lease", "take", "c.py", env=B)
        r = self.fm("lease", "drop", env=A)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Dropped 2 lease(s)", r.stdout)  # T-1205: not just "No leases held."
        self.assertIn("Dropped 0 lease(s)", self.fm("lease", "drop", "z.py", env=A).stdout)
        held = self.fm("lease", "list").stdout
        self.assertNotIn("a.py", held)
        self.assertNotIn("b.py", held)
        self.assertIn("c.py", held, "another session's lease stays")

    def test_a_root_relative_path_from_a_subdirectory_is_leased_as_itself(self):
        # T-1148: from mods/ui, 'fm lease take mods/ui/x.tsx' was recorded doubled
        sub = os.path.join(self.repo, "mods", "ui")
        os.makedirs(sub)
        for f in (os.path.join(sub, "x.tsx"), os.path.join(sub, "y.tsx")):
            open(f, "w").close()
        self.fm("lease", "take", "mods/ui/x.tsx", cwd=sub, env=A)
        self.fm("lease", "take", "y.tsx", "new.tsx", cwd=sub, env=A)
        held = self.fm("lease", "list").stdout
        self.assertIn("mods/ui/x.tsx::*", held)
        self.assertNotIn("mods/ui/mods", held)
        self.assertIn("mods/ui/y.tsx::*", held, "cwd-relative as before")
        self.assertIn("mods/ui/new.tsx::*", held, "a new file keeps the cwd meaning")

    def test_a_lane_brief_preclaims_its_concrete_scope_and_names_the_command(self):
        tid = self.task(title="Lane work", tier="S", focus=False, scope=["x.py", "lib/*.py"])
        path = json.loads(self.fm("lane", "brief", tid, "--json").stdout)["path"]
        with open(path) as f:
            self.assertNotIn("sampo lane start", f.read())  # T-6158: Sampo starts the lane at the builder's first call
        agent = read_text(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "agents", "builder.md"))
        self.assertRegex(agent, r"first edit of one of its symbols takes that symbol's lease")  # T-2855, T-6158: the edit takes the lease, no verb
        out = self.fm("lease", "list").stdout
        self.assertIn("x.py::*", out)
        self.assertIn(tid, out)
        self.assertNotIn("lib/*.py", out, "a glob isn't claimed")
        r = self.fm("lease", "take", "x.py::f", env=B, check=False)
        self.assertEqual(r.returncode, 0, "a lane's pre-claim is advisory: the take notes it (T-3283)")
        self.assertIn(tid, r.stderr + r.stdout)

    def test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease(self):
        # T-5720: parallel builders share the lead's session id, so a sibling lane's hold reads as the same session and
        # stalled T-5591, T-5709 and T-5712 at a take that refused; another session's hold still refuses
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/lane", lane], check=True)
        self.fm("task", "new", "One", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus", env=A)
        self.assertEqual(self.fm("lease", "take", "a.py::f", env=A).returncode, 0)
        self.fm("task", "new", "Two", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus",
                env=A, cwd=lane)
        r = self.fm("lease", "take", "a.py", env=A, cwd=lane, check=False)  # file-wide: overlaps the main task's a.py::f
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Took 1 lease(s)", r.stdout)
        self.assertIn("sibling lane", r.stderr, "the take names the sibling's hold it went over")
        self.assertEqual(len([v for v in self.fm_json("lease", "list")["leases"] if v["file"] == "a.py"]), 2,
                         "both tasks' claims stay: the main checkout's a.py::f and the lane's a.py::*")
        self.fm("lease", "drop", "a.py::f", env=A)  # only the lane's take holds a.py now
        with open(os.path.join(self.repo, "a.py"), "w") as f:
            f.write("def f():\n    return 1\n")
        _, out = self.note("sess-b", "Edit", {"file_path": os.path.join(self.repo, "a.py"),
                                              "old_string": "return 1", "new_string": "return 2"})
        self.assertEqual(out.get("permissionDecision"), "deny", "the sibling's take is a real hold, not advisory")
        r = self.fm("lease", "take", "a.py::f", env=B, cwd=lane, check=False)
        self.assertEqual(r.returncode, 1, "another session's explicit hold still refuses")
        holder = next(v["task"] for v in self.fm_json("lease", "list")["leases"] if v["file"] == "a.py")
        self.assertRegex(holder, r"^T-\d{4,}$", "the hold's task is on the lease")
        self.assertIn(f"overlaps task {holder} (session sess-a)", r.stderr)  # T-5519: the refusal names task and session


class ClaimsReview(Base):
    def lane_task(self, scope):
        return self.task(title="Lane work", tier="S", focus=False, scope=scope)

    def test_a_brief_never_displaces_a_live_lease_and_says_so(self):
        path = os.path.join(self.repo, "a.py")
        with open(path, "w") as f:
            f.write("def f():\n    return 1\n")
        self.fm("lease", "take", "a.py", env=A)
        tid = self.lane_task(["a.py"])
        res = json.loads(self.fm("lane", "brief", tid, "--json").stdout)
        with open(res["path"]) as f:
            self.assertIn("a.py", f.read().split("## Claims")[1].split("## Your contract")[0])
        _, out = self.note("sess-a", "Edit", {"file_path": path, "old_string": "return 1", "new_string": "return 2"})
        self.assertNotEqual(out.get("permissionDecision"), "deny", "the holder keeps its lease")

    def test_warn_coexists_with_the_other_lease(self):
        path = os.path.join(self.repo, "a.py")
        with open(path, "w") as f:
            f.write("def f():\n    return 1\n")
        self.fm("lease", "take", "a.py::f", env=A)
        r = self.fm("lease", "take", "a.py::f", "--warn", env=B)
        self.assertIn("overlaps", r.stderr)
        self.assertEqual(r.stdout.count("overlaps"), 0, "warnings go to stderr")
        _, out = self.note("sess-a", "Edit", {"file_path": path, "old_string": "return 1", "new_string": "return 2"})
        self.assertNotEqual(out.get("permissionDecision"), "deny", "A's claim survived B's --warn")

    def test_release_frees_a_lane_claim_and_the_full_id_is_printed(self):
        from sampo import bus
        p = self.project()
        bus.preclaim(p, "T-1068", ["x.py"])
        r = self.fm("lease", "take", "x.py", env=B, check=False)
        self.assertIn("lane-T-1068", r.stderr + r.stdout)
        bus.release(p, "T-1068")
        self.assertEqual(self.fm("lease", "take", "x.py", env=B).returncode, 0)

    def test_no_lease_means_no_brief_load(self):
        from sampo import bus
        p = self.project()

        def boom(*a, **k):
            raise AssertionError("loaded briefs")
        real, c.load_briefs = c.load_briefs, boom
        try:
            self.assertIsNone(bus.conflict({"session_id": "s", "tool_name": "Edit", "tool_input": {}}, p,
                                             os.path.join(p.root, "free.py")))
        finally:
            c.load_briefs = real

    def test_json_refusal_is_structured_and_paths_are_normalised(self):
        self.fm("lease", "take", "new.py", env=A)
        r = self.fm("lease", "take", "./new.py::f", "--json", env=B, check=False)
        self.assertNotEqual(r.returncode, 0)
        refused = json.loads(r.stdout)["refused"]
        self.assertEqual(refused[0]["target"], "new.py::f")
        self.assertEqual(refused[0]["session"], "sess-a")
        self.assertIn("task", refused[0])
        r = self.fm("lease", "take", os.path.join(self.repo, "new.py"), env=B, check=False)
        self.assertNotEqual(r.returncode, 0, "an absolute path is the same file")

    def test_an_edits_lease_leaves_another_sessions_lease_intact(self):
        from sampo import bus
        p = self.project()
        path = os.path.join(self.repo, "a.py")
        with open(path, "w") as f:
            f.write("def f():\n    return 2\n")
        self.fm("lease", "take", "a.py::f", env=B)
        bus.after_edit({"session_id": "sess-a", "tool_name": "Write", "tool_input": {}}, p, path)
        held = {(v["session"], v["symbol"]) for v in bus._leases().values() if v["file"] == "a.py"}
        self.assertEqual(held, {("sess-b", "f"), ("sess-a", "*")})

    def test_a_lane_preclaim_never_denies_another_worktrees_edit(self):
        # T-1138: lane-T-1135's file-wide pre-claim of fmcli.py stalled T-1137's builder in its own worktree; lanes
        # edit separate checkouts and the merge settles overlaps, so a pre-claim is advisory (fm lease list shows it)
        from sampo import bus
        p = self.project()
        act = c.active_brief(c.load_briefs(p), p.lane)
        path = os.path.join(self.repo, "x.py")
        with open(path, "w") as f:
            f.write("x = 1\n")
        pl = {"session_id": "s", "tool_name": "Edit", "tool_input": {"old_string": "x = 1", "new_string": "x = 2"}}
        bus.preclaim(p, "T-9999", ["x.py"])
        self.assertIsNone(bus.conflict(pl, p, path), "another lane's pre-claim is advisory")
        self.assertIn("lane-T-9999", self.fm("lease", "list").stdout, "and still listed")
        bus.release(p, "T-9999")
        bus.preclaim(p, act.id, ["x.py"])
        self.assertIsNone(bus.conflict(pl, p, path), "the lane's own task edits its claim")


class LeaseDropScope(Base):  # T-4208, T-4244, T-4475: a bare drop frees only the caller's own leases, says what it kept;
    # a path drop says which paths were already gone

    def lane_task(self, lane, status="active"):
        tid = self.task(title="Lane work", tier="S", focus=False)
        b = c.find_brief(self.project(), tid)
        b.meta["lane"], b.meta["status"] = lane, status
        c.save_brief(self.project(), b)
        return tid

    def test_t4208_a_lane_bare_drop_frees_its_own_three_and_not_another_tasks_same_symbols(self):
        from sampo import bus
        three = ["smith.py::guided_profile", "smith.py::phase", "smith.py::loop_break"]
        one = self.task(title="One", focus=True)
        self.fm("lease", "take", *three, env=A)
        lane = linked_lane(self.repo, "t4208-active")
        self.lane_task(lane)
        self.fm("lease", "take", *three, env=A, cwd=lane)
        out = self.fm("lease", "drop", env=A, cwd=lane).stdout
        self.assertIn("Dropped 3 lease(s)", out)
        left = [v["task"] for v in bus._leases().values()]
        self.assertEqual(left, [one] * 3, "the lead's three under the other task stay")

    def test_t4208_a_lane_with_no_active_task_drops_none_of_the_sessions_leases(self):
        from sampo import bus
        one = self.task(title="One", focus=True)
        self.fm("lease", "take", "smith.py::phase", env=A)
        data = bus._leases()
        bus._claim(data, self.project(), "sess-a", None, "smith.py", "loop_break", 600)  # a taskless lease of the session
        bus._write_leases(data)
        lane = linked_lane(self.repo, "t4208-idle")
        self.lane_task(lane, status="captured")  # no active task in the lane: the bare drop frees nothing it doesn't own
        self.assertIn("Dropped 0 lease(s)", self.fm("lease", "drop", env=A, cwd=lane).stdout)
        held = sorted((str(v["task"]), v["symbol"]) for v in bus._leases().values())
        self.assertEqual(held, [("None", "loop_break"), (one, "phase")])

    def test_t4244_a_bare_drop_says_what_it_kept_of_the_session(self):
        one = self.task(title="One", focus=True)
        self.fm("lease", "take", "a.py", env=A)
        self.task(title="Two", focus=True)
        self.fm("lease", "take", "b.py", env=A)
        out = self.fm("lease", "drop", env=A).stdout
        self.assertIn("Dropped 1 lease(s)", out)
        self.assertIn("kept 1 lease(s) of this session", out, "the drop says why a lease stays")
        self.assertIn(f"a.py::* ({one})", out, "and names the task that holds it")

    def test_t4475_a_path_drop_says_already_gone_when_no_lease_holds_the_path(self):
        self.fm("lease", "take", "a.py::f", env=A)
        self.assertIn("Dropped 1 lease(s)", self.fm("lease", "drop", "a.py::f", env=A).stdout)
        again = self.fm("lease", "drop", "a.py::f", env=A).stdout
        self.assertIn("Dropped 0 lease(s)", again)
        self.assertIn("already gone: a.py::f", again, "zero is not read as a miss")

    def test_t4475_a_symbol_path_drop_releases_the_callers_own_whole_file_lease(self):
        self.fm("lease", "take", "a.py", env=A)
        out = self.fm("lease", "drop", "a.py::f", env=A).stdout
        self.assertIn("Dropped 1 lease(s)", out, "the file-wide lease covers f: dropping f frees it")
        self.assertEqual(self.fm_json("lease", "list")["leases"], [])

    def test_t4475_a_forced_symbol_drop_leaves_another_holders_whole_file_lease(self):  # review: the file-wide match took it
        B = {"CLAUDE_CODE_SESSION_ID": "sess-b"}
        self.task(title="One", focus=True)
        self.fm("lease", "take", "a.py", env=A)
        self.fm("lease", "drop", "a.py::f", "--force", env=B)
        left = self.fm_json("lease", "list")["leases"]
        self.assertEqual([v["symbol"] for v in left], ["*"], "a forced drop of f doesn't take A's whole-file claim")

    def test_t4208_a_lane_whose_own_task_is_closed_still_frees_its_leases(self):  # review: the fix dropped this case
        from sampo import bus
        lane = linked_lane(self.repo, "t4208-closed")
        tid = self.lane_task(lane)
        self.fm("lease", "take", "smith.py::phase", env=A, cwd=lane)
        b = c.find_brief(self.project(), tid)
        b.meta["status"] = "done"
        c.save_brief(self.project(), b)
        self.assertIn("Dropped 1 lease(s)", self.fm("lease", "drop", env=A, cwd=lane).stdout)
        self.assertEqual(bus._leases(), {}, "the lane's own closed task's lease is its to free")


class ShallowClaim(unittest.TestCase):  # T-14052: a shallow clone takes no claim; a full clone is not refused
    def test_a_shallow_clone_is_refused_and_a_full_clone_is_not(self):
        import tempfile
        from sampo import claims
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, FOREMAN_STATE=d):
            src, shallow, full = (os.path.join(d, n) for n in ("src", "shallow", "full"))
            env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                       GIT_COMMITTER_EMAIL="t@t")
            subprocess.run(["git", "init", "-q", src], check=True, env=env)
            for i in range(2):
                subprocess.run(["git", "-C", src, "commit", "-q", "--allow-empty", "-m", f"c{i}"], check=True, env=env)
            subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + src, shallow], check=True, env=env)
            subprocess.run(["git", "clone", "-q", src, full], check=True, env=env)
            self.assertEqual(claims.Claims(shallow).take("T-1")["result"], "refused")
            holder = claims.Claims(full, session="full")
            self.assertEqual(holder.take("T-1")["result"], "taken")
            # T-9295: the full clone's claim named the slug, so the shallow clone shares it and sees who holds what
            late = claims.Claims(shallow, session="shallow")
            self.assertEqual((late.slug, late.unshared), (holder.slug, ""))
            self.assertEqual(late.take("T-1")["result"], "held")
            self.assertEqual(late.take("T-2")["result"], "taken")
            # a second slug under the same address is none: never a claim under the wrong one
            subprocess.run(["git", "-C", src, "update-ref", f"{holder._identity()}/{'0' * 16}", "HEAD"], check=True, env=env)
            self.assertEqual(claims.Claims(shallow, session="shallow").take("T-3")["result"], "refused")

    def test_one_address_is_one_identity_however_it_is_written(self):  # T-9295
        from sampo import claims
        client = object.__new__(claims.Claims)
        seen = {}
        for url in ("git@Example.com:team/app.git", "ssh://git@example.com/team/app", "https://example.com/team/app.git/",
                    "https://user@example.com:8443/team/app", "https://example.com/team/other", "/srv/app.git", "file:///srv/app"):
            with mock.patch.object(client, "_git", return_value=subprocess.CompletedProcess([], 0, url + "\n", ""), create=True):
                seen[url] = client._identity()
        self.assertEqual([len(set(list(seen.values())[:4])), len(set(seen.values()))], [1, 3])
        self.assertTrue(all(re.fullmatch(r"refs/sampo-id/[0-9a-f]{32}", v) for v in seen.values()))
