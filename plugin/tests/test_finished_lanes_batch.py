"""T-3585: finished_lanes asked git three questions per lane (~257 processes at 83 lanes, ~2.5 s of git CPU) each time
its 60 s cache expired. One worktree list and one log walk now answer every lane, a lane's answer is kept on its tip and
main's, and a clean tree on its tip and index: the same ids as the per-lane version, and an unchanged lane costs no git
process."""
import os
import subprocess
import tempfile
import time
import types
import unittest
from unittest import mock

import helpers  # noqa: F401 (puts plugin/lib on sys.path)

from sampo import core as c

OLD = {"GIT_AUTHOR_DATE": "2026-01-01T00:00:00", "GIT_COMMITTER_DATE": "2026-01-01T00:00:00"}


def git(cwd, *args, env=None):
    return subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True, text=True,
                          env={**os.environ, **(env or {})}).stdout


def per_lane(p, briefs, quiet_min):
    """finished_lanes before T-3585, uncached: three git calls per lane."""
    base = c._git(c.main_worktree(p.root) or p.root, "rev-parse", "HEAD").strip()
    out = []
    for b in briefs:
        path = b.meta["lane"]
        last = c._git(path, "log", "-1", "--format=%ct").strip()
        if last.isdigit() and time.time() - int(last) >= quiet_min * 60 \
                and c._git(path, "rev-list", "--count", "HEAD", "--not", base).strip() not in ("", "0") \
                and not c._git(path, "status", "--porcelain", fail="?").strip():
            out.append(b.id)
    return out


class FinishedLanesBatch(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())  # git names real paths (macOS: /var is /private/var)
        self.addCleanup(subprocess.run, ["rm", "-rf", self.tmp])
        os.environ["FM_STALL_CACHE_S"] = "60"
        self.addCleanup(os.environ.pop, "FM_STALL_CACHE_S", None)
        main = self.main = os.path.join(self.tmp, "main")
        os.makedirs(main)
        git(main, "init", "-q", "-b", "main")
        for k, v in (("user.email", "alice@devbox.example.test"), ("user.name", "alice")):
            git(main, "config", k, v)
        git(main, "commit", "-q", "--allow-empty", "-m", "root", env=OLD)
        self.paths = {}

        def lane(name, when=OLD, detach=False):
            path = self.paths[name] = os.path.join(self.tmp, "lanes", name)
            git(main, "worktree", "add", "-q", *(["--detach", path] if detach else ["-b", f"lane/{name}", path]))
            if when is not None:
                with open(os.path.join(path, f"{name}.py"), "w") as f:
                    f.write("x = 1\n")
                git(path, "add", "-A")
                git(path, "commit", "-q", "-m", name, env=when)
            return path

        lane("done")
        with open(os.path.join(lane("dirty"), "wip.py"), "w") as f:
            f.write("y = 2\n")
        lane("young", when={})
        lane("merged")
        git(main, "merge", "-q", "--no-ff", "-m", "merge", "lane/merged", env=OLD)
        lane("empty", when=None)
        with open(os.path.join(lane("staged"), "staged.py"), "w") as f:
            f.write("z = 3\n")
        git(self.paths["staged"], "add", "staged.py")
        lane("detached", detach=True)
        clone = self.paths["clone"] = os.path.join(self.tmp, "clone")  # not in main's worktree list: asked directly
        git(self.tmp, "clone", "-q", main, clone)
        for k, v in (("user.email", "alice@devbox.example.test"), ("user.name", "alice")):
            git(clone, "config", k, v)
        git(clone, "commit", "-q", "--allow-empty", "-m", "clone work", env=OLD)
        self.paths = {k: os.path.realpath(v) for k, v in self.paths.items()}
        state = os.path.join(self.tmp, "state")
        os.makedirs(state)
        self.p = types.SimpleNamespace(lane=None, root=main, dir=state)
        self.briefs = [types.SimpleNamespace(id=k, status="active", meta={"lane": v}) for k, v in self.paths.items()]

    def calls(self, quiet_min=30):
        """(ids, [(git subcommand, -C dir)]) of one finished_lanes call."""
        seen, real = [], subprocess.run

        def run(cmd, *a, **k):
            if cmd[:1] == ["git"]:
                rest, i = cmd[cmd.index("-C") + 2:], 0
                while rest[i] == "-c":  # T-5707: a lane's calls carry `-c driver.x=` overrides before the subcommand
                    i += 2
                if rest[i] != "config":  # and the `config --list` that names a lane's drivers first: it reads no lane state
                    seen.append((rest[i], os.path.realpath(cmd[cmd.index("-C") + 1])))
            return real(cmd, *a, **k)
        with mock.patch("subprocess.run", run):
            return sorted(c.finished_lanes(self.p, self.briefs, quiet_min=quiet_min)), seen

    def expire(self):
        old = time.time() - 3600
        os.utime(os.path.join(self.p.dir, "finished.json"), (old, old))

    def test_the_same_ids_as_the_per_lane_calls(self):
        os.environ["FM_STALL_CACHE_S"] = "0"
        for quiet in (30, 0):
            want = sorted(per_lane(self.p, self.briefs, quiet))
            self.assertEqual(self.calls(quiet)[0], want, f"quiet_min={quiet}")
        self.assertEqual(sorted(per_lane(self.p, self.briefs, 30)), ["clone", "detached", "done"])
        self.assertEqual(sorted(per_lane(self.p, self.briefs, 0)), ["clone", "detached", "done", "young"])

    def test_a_refresh_asks_git_nothing_about_an_unchanged_lane(self):
        ids, cold = self.calls()
        self.assertEqual(ids, ["clone", "detached", "done"])
        listed = [x for x in cold if x[1] != self.paths["clone"]]
        # T-11715: one git call for the whole cold scan (the ticket's wanted behaviour: 1 git call, not 3)
        # (status and ls-files are each lane's own tree, read while its index is new: T-6980 keeps the flagged files)
        self.assertEqual(sum(1 for cmd, _ in listed if cmd not in ("status", "ls-files")), 1, "one git call for the cold scan")
        trees = [path for cmd, path in listed if cmd == "ls-files"]
        self.assertEqual(len(trees), len(set(trees)), "at most one ls-files per lane")
        self.expire()
        ids, warm = self.calls()
        self.assertEqual(ids, ["clone", "detached", "done"])
        self.assertEqual(sorted(x for x in warm if x[1] != self.paths["clone"]),
                         sorted([("status", self.paths["dirty"]), ("status", self.paths["staged"])]),
                         "only a dirty lane's tree is read again (T-11715: the one-call scan holds main's answer, so none)")
        self.assertEqual(self.calls(0)[0], ["clone", "detached", "done", "young"], "the cache holds for any quiet_min")

    def test_a_file_hidden_from_status_after_the_facts_were_kept_is_listed_at_the_next_refresh(self):  # T-6980
        lane = self.paths["done"]
        self.calls()
        self.assertEqual(c.kept_lane_facts(self.p)["done"]["hidden"], [])
        name = git(lane, "ls-files").split()[0]
        git(lane, "update-index", "--skip-worktree", name)  # another index at the same tip, and status stays clean
        self.expire()
        self.calls()
        facts = c.kept_lane_facts(self.p)["done"]
        self.assertTrue(facts["clean"])
        self.assertEqual(facts["hidden"], [f"S {name}"])

    def test_the_slot_count_asks_git_only_about_lanes_whose_builder_has_not_returned(self):  # T-14325
        """The Stop hook counts builder slots at each stop. A returned builder's lane waits on a merge whatever its tree
        says and a lane with no builder holds no slot, so neither is worth a git status; the shared answer stays whole."""
        from sampo import lanes
        c.finished_lanes(self.p, self.briefs)
        shared = os.path.join(self.p.dir, "finished.json")
        with open(shared) as f:
            before = f.read()
        self.expire()
        out = {"builder": "2026-01-01T00:00:00Z", "updated": c.now()}
        for b in self.briefs:
            b.meta.update({"done": out, "dirty": out, "young": {**out, "builder_returned": "2026-01-02T00:00:00Z"}}.get(b.id, {}))
        asked, real = [], c.lane_clean
        with mock.patch.object(c, "lane_clean", lambda path, *a, **k: asked.append(os.path.realpath(path)) or real(path, *a, **k)):
            working, waiting, _ = lanes._slots(self.p, self.briefs)
        self.assertEqual((working, sorted(waiting)), (["dirty"], ["done", "young"]))
        self.assertEqual(sorted(asked), sorted([self.paths["done"], self.paths["dirty"]]))
        with open(shared) as f:
            self.assertEqual(f.read(), before, "the slot count evicted the shared lane set")

    def test_a_clone_outside_the_worktree_list_is_done_at_its_reviewed_tip(self):  # T-5362 (1): its tip is read directly
        os.environ["FM_STALL_CACHE_S"] = "0"
        clone = self.paths["clone"]
        git(clone, "commit", "-q", "--allow-empty", "-m", "just now")
        tip = git(clone, "rev-parse", "HEAD").strip()
        self.assertNotIn("clone", self.calls(quiet_min=30)[0], "a commit just now is not quiet yet")
        next(b for b in self.briefs if b.id == "clone").meta["reviewed_tip"] = tip
        self.assertIn("clone", self.calls(quiet_min=30)[0], "the review of its tip is its return")

    def test_a_cached_answer_for_a_clone_outside_the_worktree_list_whose_tip_moved_is_not_kept(self):  # T-6659 (edge)
        # the clone is not in main's worktree list, so it has no live tip there: its cached answer must still be checked
        # against its own HEAD, or a commit made just now would still read as a finished lane inside the cache window
        self.assertIn("clone", self.calls(30)[0], "quiet and cached as done")
        git(self.paths["clone"], "commit", "-q", "--allow-empty", "-m", "now")
        ids, seen = self.calls(30)
        self.assertNotIn("clone", ids, "its tip moved since the cached answer: not done until the walk runs again")
        self.assertEqual([x for x in seen if x[0] == "log"], [], "the cache holds: no lane is walked again inside the window")

    def test_a_merged_tip_with_old_clean_facts_cannot_expire_every_other_lane(self):
        self.assertIn("done", self.calls()[0])
        git(self.main, "merge", "-q", "--no-ff", "-m", "finish done", "lane/done", env=OLD)
        # The next rebuild sees no work on this branch. Its old clean result is now irrelevant.
        self.assertNotIn("done", self.calls()[0])
        start = time.time()
        with mock.patch.object(time, "time", return_value=start + 61):
            ids, _ = self.calls()
            self.assertNotIn("done", ids)
            # Match the file's real write time to the simulated clock for the hot read.
            os.utime(os.path.join(self.p.dir, "finished.json"), (start + 61, start + 61))
            again, calls = self.calls()
        self.assertEqual(ids, again)
        self.assertEqual([entry for entry in calls if entry[0] == "status"], [])

        # A new tip must still pass the usual clean check before it can appear.
        git(self.paths["done"], "commit", "-q", "--allow-empty", "-m", "follow-up", env=OLD)
        with open(os.path.join(self.paths["done"], "pending.py"), "w") as f:
            f.write("x = 1\n")
        self.assertNotIn("done", c.finished_lanes(self.p, self.briefs, fresh=True))

    def test_stop_cause_reads_cannot_extend_clean_status_after_an_untracked_edit(self):
        from sampo import lanes
        path = self.paths["done"]
        b = next(b for b in self.briefs if b.id == "done")
        tip = git(path, "rev-parse", "HEAD").strip()
        start = time.time()
        self.assertIn(b.id, self.calls()[0])
        reader = lanes._LaneReads(self.p, self.briefs)
        self.assertTrue(reader.clean(b, tip))
        with open(os.path.join(path, "untracked.py"), "w") as f:
            f.write("x = 1\n")
        with mock.patch.object(time, "time", return_value=start + 120):
            self.assertIsNone(reader.clean(b, tip))
            self.assertIn("untracked.py", reader(path, "status", "--porcelain").stdout)
        with mock.patch.dict(os.environ, FM_STALL_CACHE_S="0"):
            self.assertIsNone(lanes._LaneReads(self.p, self.briefs).clean(b, tip))

    def test_a_new_untracked_edit_expires_even_if_the_clean_index_did_not_move(self):
        self.assertIn("done", self.calls()[0])
        with open(os.path.join(self.paths["done"], "keep.py"), "w") as f:
            f.write("x = 1\n")
        start = time.time()
        with mock.patch.object(time, "time", return_value=start + 30):
            # A refresh of the candidate set cannot renew an old status it did not check.
            c.finished_lanes(self.p, self.briefs, fresh=True)
        with mock.patch.object(time, "time", return_value=start + 61):
            ids, calls = self.calls()
        self.assertNotIn("done", ids)
        self.assertIn(("status", self.paths["done"]), calls)

    def test_a_new_tip_main_or_index_is_read_again(self):
        self.calls()
        with open(os.path.join(self.paths["done"], "more.py"), "w") as f:
            f.write("w = 4\n")
        git(self.paths["done"], "add", "more.py")  # the index changes, the tip doesn't
        self.expire()
        self.assertEqual(self.calls()[0], ["clone", "detached"], "a staged file: the clean answer went with the index")
        git(self.paths["detached"], "commit", "-q", "--allow-empty", "-m", "now")
        self.expire()
        self.assertEqual(self.calls()[0], ["clone"], "a new tip, committed just now: not quiet yet")
        git(self.main, "merge", "-q", "--no-ff", "-m", "merge", "lane/young", env=OLD)
        self.assertEqual(self.calls(0)[0], ["detached"], "main moved: the merged lane waits on nothing (nor the clone, "
                                                         "which lacks main's new commit)")
        self.assertEqual(self.calls(0)[0], sorted(per_lane(self.p, self.briefs, 0)))

    def test_fresh_a_commit_inside_the_cache_window_counts_for_a_caller_that_asks_fresh(self):
        # T-4265: accept (and a land's --first) had just seen the lane's fix; the answer cached seconds before it said
        # "not a finished lane", three times in one night
        self.assertNotIn("empty", self.calls(0)[0])
        with open(os.path.join(self.paths["empty"], "fix.py"), "w") as f:
            f.write("v = 5\n")
        git(self.paths["empty"], "add", "-A")
        git(self.paths["empty"], "commit", "-q", "-m", "the fix")
        self.assertNotIn("empty", self.calls(0)[0], "the pane's 2 s asks keep the cached answer")
        self.assertIn("empty", c.finished_lanes(self.p, self.briefs, quiet_min=0, fresh=True))
        self.assertIn("empty", self.calls(0)[0], "the fresh read is what the cache now holds")

    def test_a_cached_answer_for_a_lane_whose_tip_moved_is_not_kept(self):  # T-5362: a commit after an accept
        # the lane reads done (quiet, its last commit old) and the answer is cached; a new commit moves its tip inside
        # the window: a 2 s ask must not still say done for it, while the cached walk of the other lanes holds
        self.assertIn("done", self.calls(30)[0])
        with open(os.path.join(self.paths["done"], "after.py"), "w") as f:
            f.write("z = 9\n")
        git(self.paths["done"], "add", "-A")
        git(self.paths["done"], "commit", "-q", "-m", "after the answer")
        ids, seen = self.calls(30)
        self.assertNotIn("done", ids, "its tip moved since the cached answer: not done until the walk runs again")
        self.assertIn("clone", ids, "lanes whose tips did not move keep their cached answers")
        self.assertEqual([x for x in seen if x[0] == "log"], [], "the cache holds: no lane is walked again inside the window")

    def test_accepted_a_lane_accepted_at_or_after_its_last_commit_is_finished_with_no_quiet_wait(self):
        # T-4365: a lane the main session made itself has no builder_returned; accepted at its new tip, the land's
        # --first called it "not a finished lane waiting on a merge" for 30 minutes and a train left without it
        young = next(b for b in self.briefs if b.id == "young")
        self.assertNotIn("young", c.finished_lanes(self.p, self.briefs, quiet_min=30, fresh=True))
        young.meta["accepted_at"] = round(time.time() - 3600, 1)  # accepted an hour before its last commit: it waits
        self.assertNotIn("young", c.finished_lanes(self.p, self.briefs, quiet_min=30, fresh=True))
        young.meta["accepted_at"] = round(time.time() + 1, 1)
        self.assertIn("young", c.finished_lanes(self.p, self.briefs, quiet_min=30, fresh=True))
        young.meta["accepted_at"] = "not a time"  # a damaged stamp is no acceptance, and no crash
        self.assertNotIn("young", c.finished_lanes(self.p, self.briefs, quiet_min=30, fresh=True))

    def test_accepted_old_stamps_cannot_finish_a_new_commit_in_the_same_second(self):
        young = next(b for b in self.briefs if b.id == "young")
        path = young.meta["lane"]
        old, ct = git(path, "log", "-1", "--format=%H %ct").split()
        young.meta.update(accepted_at=int(ct) + .9, accepted_tip=old, reviewed_tip=old,
                          builder_returned=c.iso(int(ct)), returned_tip=old)
        self.assertIn("young", self.finished())
        git(path, "commit", "-q", "--allow-empty", "-m", "second", env={"GIT_COMMITTER_DATE": f"@{ct} +0000"})
        tip, same = git(path, "log", "-1", "--format=%H %ct").split()
        self.assertEqual(same, ct)
        self.assertNotEqual(tip, old)
        self.assertNotIn("young", self.finished())
        self.assertNotIn("young", c.finished_lanes(self.p, self.briefs))
        young.meta["returned_tip"] = tip
        self.assertIn("young", c.finished_lanes(self.p, self.briefs))
        young.meta.pop("builder_returned")
        self.assertNotIn("young", self.finished())
        young.meta["accepted_tip"] = tip
        self.assertIn("young", self.finished())
        young.meta.pop("accepted_tip")
        self.assertNotIn("young", self.finished(), "the review names the old tip")
        young.meta["reviewed_tip"] = tip
        self.assertIn("young", self.finished())

    def test_accepted_a_lane_whose_builder_proc_is_alive_is_finished_by_its_accept_alone(self):
        # T-5344: a workflow agent's lane has builder_proc = the launching session, alive for days, and no
        # builder_returned: seven lanes sat "still building" after their accept (2026-11-19)
        from sampo import bus
        alive = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        self.assertEqual(bus.proc_state(alive), "alive")
        young, done = (next(b for b in self.briefs if b.id == i) for i in ("young", "done"))
        for b in (young, done):
            b.meta["builder_proc"] = alive
        ask = lambda: c.finished_lanes(self.p, self.briefs, quiet_min=30, fresh=True)  # noqa: E731
        self.assertNotIn("done", ask(), "a live builder and no accept: it waits, quiet or not")
        self.assertNotIn("young", ask())
        young.meta["accepted_at"] = round(time.time() - 3600, 1)  # accepted before its last commit: it waits
        self.assertNotIn("young", ask())
        done.meta["accepted_at"] = round(time.time(), 1)  # accepted after its last commit, clean tree: finished
        self.assertIn("done", ask())
        young.meta["accepted_at"] = round(time.time() + 1, 1)
        self.assertIn("young", ask(), "no quiet wait either")
        dirty = next(b for b in self.briefs if b.id == "dirty")
        dirty.meta.update(builder_proc=alive, accepted_at=round(time.time() + 1, 1))
        self.assertNotIn("dirty", ask(), "an uncommitted tree is still work in hand")

    def returned_young(self, **meta):
        """T-7510: the young lane's builder returned 10 min before the lane's tip was made: the trailers' amend
        (T-6158) commits after the return and _restamp_return points returned_tip at that commit."""
        young = next(b for b in self.briefs if b.id == "young")
        young.meta.update(builder_returned=c.iso(time.time() - 600), **meta)
        return young

    def finished(self):
        return c.finished_lanes(self.p, self.briefs, quiet_min=30, fresh=True)

    def test_ReturnedTip_a_lane_at_its_returned_tip_amended_after_the_return_is_finished_at_once(self):
        self.returned_young()
        self.assertNotIn("young", self.finished(), "control: by time alone the amended tip postdates the return")
        self.returned_young(returned_tip=git(self.paths["young"], "rev-parse", "HEAD").strip())
        self.assertIn("young", self.finished(), "its tip is the one its return stamped: no 30 min quiet wait")

    def test_ReturnedTip_another_tip_still_waits_its_quiet(self):
        self.returned_young(returned_tip="0" * 40)
        self.assertNotIn("young", self.finished())

    def test_ReturnedTip_a_dirty_tree_at_its_returned_tip_still_waits(self):
        with open(os.path.join(self.paths["young"], "wip.py"), "w") as f:
            f.write("w = 1\n")
        self.returned_young(returned_tip=git(self.paths["young"], "rev-parse", "HEAD").strip())
        self.assertNotIn("young", self.finished(), "an uncommitted file is work in hand")

    def test_ReturnedTip_a_task_closed_in_its_lane_is_finished_at_once(self):
        young = next(b for b in self.briefs if b.id == "young")
        self.assertNotIn("young", self.finished(), "control: a young open lane waits its quiet")
        young.status = "done"  # sampo task finish in the lane: the close is its return, nothing more comes
        self.assertIn("young", self.finished())

    def test_fresh_awaiting_merge_hands_it_on(self):
        from sampo import lanes
        with mock.patch.object(c, "finished_lanes", return_value=[]) as asked:
            lanes.awaiting_merge(self.p, self.briefs, 0, fresh=True)
            lanes.awaiting_merge(self.p, self.briefs)
        self.assertEqual([k.kwargs.get("fresh", False) for k in asked.call_args_list], [True, False])

    def test_fresh_accept_and_the_lands_first_ask_fresh(self):
        import inspect
        from sampo import train
        asks = [ln for ln in inspect.getsource(train).splitlines() if "awaiting_merge(" in ln and ", 0" in ln]
        self.assertGreaterEqual(len(asks), 2, asks)  # accept, the land's late --first lookup, and any later such ask
        self.assertTrue(all("fresh=True" in ln for ln in asks), asks)


if __name__ == "__main__":
    unittest.main()
