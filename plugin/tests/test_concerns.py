"""T-4200: the concerns ledger (T-4188 part A). Concerns are folded from the steer meter's booked rows (a repeat_of chain
is one concern said N times), a task close never closes one, and only a checkable surface proof marks one shown. The
rows here are written as the meter writes them (steers.jsonl); no test calls a model or the network."""
import datetime
import json
import os
import shutil
import subprocess
import sys
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import concerns as cn
from sampo import core as c
from sampo import lanes as slanes
from sampo import selfcheck
from sampo import steermeter as sm

import test_steermeter


def stamp(hours=0.0, seconds=0.0):
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours, seconds=seconds)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class ProofMetadata(unittest.TestCase):
    def test_unreadable_or_nonobject_metadata_confers_no_private_target_or_command(self):
        import ipaddress
        p = c.Project("fixture", ".", ".")
        cases = ({"side_effect": c.CorruptState("broken")}, {"side_effect": OSError("unreadable")},
                 {"return_value": None}, {"return_value": []})
        for bad in cases:
            with self.subTest(bad=bad), mock.patch.object(c, "read_meta", **bad), \
                    mock.patch.object(cn, "_resolve", return_value=[ipaddress.ip_address("10.0.0.1")]), \
                    mock.patch.object(cn, "_url_answers") as answer, mock.patch.object(cn, "_run_capped") as run, \
                    mock.patch.object(cn, "add_hint") as suggest:
                self.assertIsNone(cn._own_target(p))
                ok, why = cn._check_full(p, "url:http://10.0.0.1/")[:2]
                self.assertFalse(ok)
                self.assertIn("not a public address", why)
                self.assertFalse(cn._surface_run(p, "make fixture"))
                for cmd in ("make fixture", "sampo smoke"):
                    out, why = cn._run_argv(p, cmd)
                    self.assertIsNone(out)
                    self.assertIn("meta.json", why)
                answer.assert_not_called()
                run.assert_not_called()
                suggest.assert_not_called()

    def test_only_the_declared_private_host_and_port_keep_the_exception(self):
        import ipaddress
        p = c.Project("fixture", ".", ".")
        meta = {"smoke": {"web": "http://10.0.0.1:8000/"}, "surface_commands": ["make fixture"]}
        with mock.patch.object(c, "read_meta", return_value=meta), \
                mock.patch.object(cn, "_resolve", return_value=[ipaddress.ip_address("10.0.0.1")]) as lookup:
            self.assertEqual(cn._url_check(p, "http://10.0.0.1:8000/fixture"), (None, None))
            lookup.assert_not_called()
            self.assertIn("not a public address", cn._url_check(p, "http://10.0.0.1:8001/fixture")[0])
            self.assertTrue(cn._surface_run(p, "make fixture"))

    def test_every_surface_child_gets_an_environment_without_proxies(self):
        p = c.Project("fixture", ".", ".")
        with mock.patch.dict(os.environ, {"HTTP_PROXY": "fixture", "https_proxy": "fixture"}), \
                mock.patch.object(c, "read_meta", return_value={}), \
                mock.patch.object(cn, "_run_capped", return_value=("fixture", None)) as run:
            cn._run_argv(p, "sampo shot localhost:8000/x")
            self.assertFalse(any(k.lower().endswith("proxy") for k in run.call_args.kwargs["env"]))


class Ledger(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        cfg = os.path.join(self.tmp, "cfg")
        self.enterContext(mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": cfg}))

    def book(self, uuid, text, at, concern, surface="the push", kind="steer", repeat_of=None, session="sess-1"):
        """One row as steermeter books it (read, not unread)."""
        r = {"session": session, "uuid": uuid, "at": at, "model": "fake", "text": text, "kind": kind,
             "avoidable": True, "root": "R7", "missed_thought": "check the live page", "why": "it said done",
             "concern": concern, "surface": surface}
        if repeat_of is not None:
            r["repeat_of"] = repeat_of
        c.append_line(os.path.join(self.p.dir, "steers.jsonl"), json.dumps(r, ensure_ascii=False))
        return at

    def task(self, title="publish it"):
        return self.fm("capture", title, "--type", "FEATURE", "--tier", "S", "--json").stdout

    def capture_from(self, session, tid):
        """The capture ledger event sampo capture writes for a task (session and time are what a link needs)."""
        c.log_event(self.p, "capture", task=tid, data={"source": "user", "type": "FEATURE"}, session=session)

    def ids(self, rows):
        return [x["id"] for x in rows]


class Fold(Ledger):
    def test_fold_a_repeat_chain_is_one_concern_said_three_times(self):
        first = self.book("u1", "why isn't it pushed", stamp(hours=5), "the work reaches GitHub")
        self.book("u2", "it still isn't pushed", stamp(hours=3), "the work reaches GitHub",
                  repeat_of="why isn't it pushed")
        last = self.book("u3", "where can I see it", stamp(hours=1), "the work reaches GitHub",
                         repeat_of="it still isn't pushed")
        self.book("u4", "the login page is blank", stamp(hours=2), "the login page works", surface="login page")
        got = cn.fold(self.p)
        self.assertEqual(len(got), 2, "one chain and one unrelated ask")
        one = next(x for x in got if x["text"] == "the work reaches GitHub")
        self.assertEqual(one["said"], 3)
        self.assertEqual(one["opened"], first)
        self.assertEqual(one["last_said"], last)
        self.assertEqual(one["state"], "open")
        self.assertEqual(one["id"], cn.concern_id("sess-1", "u1"), "the id is the first message's, stable")
        self.assertEqual(one["tasks"], [])

    def test_fold_a_repeat_of_nothing_earlier_starts_its_own_concern(self):
        self.book("u1", "a fresh ask", stamp(hours=3), "the page loads")
        self.book("u2", "a line never said", stamp(hours=2), "the cache works", repeat_of="a message never sent")
        self.assertEqual(len(cn.fold(self.p)), 2)

    def test_fold_a_task_close_does_not_close_the_concern(self):
        self.book("u1", "why isn't it pushed", stamp(seconds=120), "the work reaches GitHub")  # captured just after
        tid = self.task()
        self.capture_from("sess-1", json.loads(tid)["id"])
        got = cn.fold(self.p)
        self.assertEqual(len(got[0]["tasks"]), 1, "the capture from that message links the task")
        b = c.find_brief(self.p, json.loads(tid)["id"])
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        after = cn.fold(self.p)
        self.assertEqual(after[0]["state"], "open", "a closed task leaves the concern open")
        self.assertEqual(after[0]["tasks"], got[0]["tasks"])

    def test_fold_a_concern_whose_tasks_are_all_done_is_landed_and_not_waiting(self):
        """T-5473: the ask is landed once every task it links is done; an open task keeps it waiting."""
        self.book("u1", "why isn't it pushed", stamp(hours=3), "the work reaches GitHub")
        cid = cn.concern_id("sess-1", "u1")
        tid = json.loads(self.task(f"publish it ({cid})"))["id"]  # a task that names the concern links to it
        self.assertFalse(cn.fold(self.p)[0]["landed"], "its task is still open")
        self.assertIn(cid, selfcheck.asks_waiting(self.p, c.load_briefs(self.p), time.time()) or "",
                      "an open task leaves the ask waiting")
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "every linked task is done")
        self.assertNotIn(cid, selfcheck.asks_waiting(self.p, c.load_briefs(self.p), time.time()) or "",
                         "a landed ask is not waiting on the user")

    def test_fold_a_done_task_whose_lane_waits_on_a_merge_is_not_landed(self):  # T-6745
        """A done task can still hold commits waiting on a merge: the ask is not landed until that merge lands."""
        self.book("u2", "ship the held fix", stamp(hours=3), "the fix reaches trunk")
        cid = cn.concern_id("sess-1", "u2")
        tid = json.loads(self.task(f"hold the fix ({cid})"))["id"]
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        with mock.patch("sampo.lanes.awaiting_merge", return_value=[tid]):
            self.assertFalse(cn.fold(self.p)[0]["landed"], "its lane waits on a merge")
        self.assertTrue(cn.fold(self.p)[0]["landed"], "merged: every linked task is done")

    def task_for(self, uuid, concern):
        """T-6745: a captured task that names its ask: (the concern id, the task id)."""
        self.book(uuid, f"ask {uuid}", stamp(hours=3), concern)
        cid = cn.concern_id("sess-1", uuid)
        return cid, json.loads(self.task(f"{concern} ({cid})"))["id"]

    def lane(self, tid, commit=True):
        """T-6745: a real worktree of this repo on foreman/<id>, with one commit of its own when commit is set."""
        path = os.path.join(self.tmp, "lane-" + tid)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false"]
        subprocess.run([*git, "worktree", "add", "-q", "-b", f"foreman/{tid}", path, "HEAD"], cwd=self.repo, check=True)
        if commit:
            with open(os.path.join(path, f"{tid}.txt"), "w") as f:
                f.write("the work\n")
            subprocess.run([*git, "add", "-A"], cwd=path, check=True)
            subprocess.run([*git, "commit", "-q", "-m", f"work {tid}"], cwd=path, check=True)
        return path

    def land(self, tid):
        """T-6745: fast-forwards the main checkout to the lane's branch (the merge a lane gets)."""
        subprocess.run(["git", "merge", "--ff-only", f"foreman/{tid}"], cwd=self.repo, check=True, capture_output=True)

    def done(self, tid, lane=None):
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "done"
        if lane is not None:
            b.meta["lane"] = lane
        c.save_brief(self.p, b)
        return b

    def test_fold_checks_only_complete_links_without_replacing_the_full_lane_cache(self):
        cid, tid = self.task_for("v1", "ship the fix")
        unrelated = json.loads(self.task("other work"))["id"]
        self.done(unrelated, self.lane(unrelated))
        self.done(tid, self.lane(tid))
        cache = os.path.join(self.p.dir, "finished.json")
        c.finished_lanes(self.p, c.load_briefs(self.p), fresh=True)
        with open(cache, "rb") as before:
            full = before.read()
        with mock.patch.object(cn, "_unlanded", wraps=cn._unlanded) as scan:
            self.assertFalse(cn.fold(self.p)[0]["landed"])
            self.assertEqual([b.id for b in scan.call_args.args[1]], [tid])
        with open(cache, "rb") as after:
            self.assertEqual(after.read(), full)
        self.task(f"additional open link ({cid})")
        with mock.patch.object(cn, "_unlanded", return_value=set()) as scan:
            self.assertFalse(cn.fold(self.p)[0]["landed"])
            scan.assert_not_called()

    def test_the_names_in_unchanged_briefs_are_read_from_the_cache_and_an_edited_brief_again(self):
        # T-15210: each sampo next read all 11,600 task files whole (12 s) to find the few that name a concern
        cid, tid = self.task_for("v8", "the names are kept")
        path = os.path.join(self.p.dir, cn.BRIEF_NAMES)
        old = time.time() - 60
        for b in c.load_briefs(self.p):
            os.utime(b.path, (old, old))  # past the racy guard

        def briefs():  # as the brief index gives them: nothing past the frontmatter read yet
            return [c.Brief(dict(b.meta), None, b.preamble, None, b.path) for b in c.load_briefs(self.p)]
        self.assertEqual(cn._briefs_naming(self.p, briefs()), {cid: [tid]})
        stubs = briefs()
        with mock.patch.object(c, "_read_brief", side_effect=AssertionError("a brief was read")):
            self.assertEqual(cn._briefs_naming(self.p, stubs), {cid: [tid]})
        b = c.find_brief(self.p, tid)
        with open(b.path, encoding="utf-8") as f:
            text = f.read()
        with open(b.path, "w", encoding="utf-8") as f:
            f.write(text.replace(cid, "nothing"))
        self.assertEqual(cn._briefs_naming(self.p, briefs()), {}, "an edited brief is read again")
        with open(path, "w", encoding="utf-8") as f:
            f.write("[broken")
        self.assertEqual(cn._briefs_naming(self.p, briefs()), {}, "a broken cache is rebuilt")
        stats = {b.path: os.stat(b.path) for b in c.load_briefs(self.p)}
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"v": 1, "files": {os.path.basename(x): [st.st_mtime_ns, st.st_size, [["a list"]]] for x, st in stats.items()}}, f)
        self.assertEqual(cn._briefs_naming(self.p, briefs()), {}, "a row that holds no names is read again")
        kept = {os.path.basename(b.path): [1, 1, []] for b in c.load_briefs(self.p)}
        gone = {f"T-{n:04d}-gone.md": [1, 1, []] for n in range(2000, 3500)}
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"v": 1, "files": {**kept, **gone}}, f)
        self.assertEqual(cn._briefs_naming(self.p, []), {})
        with open(path, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["files"], kept, "a call with no briefs drops only the rows of missing files")

    def test_fold_landed_is_read_again_on_a_cached_fold(self):  # T-13962: a merge moves no ledger or brief file
        cid, tid = self.task_for("v6", "the cached fold sees the landing")
        self.done(tid, self.lane(tid))
        with mock.patch.object(c, "_folder_stamp", return_value=("settled", True)):  # the racy guard: a fresh folder is never kept
            self.assertFalse(cn._full_fold(self.p, None)[0]["landed"], "its lane holds a commit main lacks")
            self.assertIsNotNone(cn._fold_key(self.p), "a settled fold is kept, so the next read is served from the cache")
            self.land(tid)
            self.assertTrue(cn._full_fold(self.p, None)[0]["landed"], "landed is current on the cached read")

    def test_fold_a_done_lane_with_commits_main_lacks_is_not_landed(self):  # T-6745
        cid, tid = self.task_for("v1", "the change reaches trunk")
        self.done(tid, self.lane(tid))
        self.assertFalse(cn.fold(self.p)[0]["landed"], "its lane holds a commit main lacks")
        self.land(tid)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "merged: the lane has nothing main lacks")

    def test_fold_a_done_lane_whose_dir_is_gone_is_read_from_its_branch(self):  # T-6745
        cid, tid = self.task_for("v2", "the branch reaches trunk")
        lane = self.lane(tid)
        self.done(tid, lane)
        subprocess.run(["git", "worktree", "remove", "--force", lane], cwd=self.repo, check=True)
        self.assertFalse(cn.fold(self.p)[0]["landed"], "no dir, but its branch holds a commit main lacks")
        self.land(tid)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "its branch is on trunk")
        subprocess.run(["git", "branch", "-d", f"foreman/{tid}"], cwd=self.repo, check=True, capture_output=True)
        self.assertFalse(cn.fold(self.p)[0]["landed"], "no dir and no branch, but no proof of a merge (T-7779)")
        b = c.find_brief(self.p, tid)
        b.meta["lane_stop"] = "merged 2026-12-20T10:00:00Z"
        c.save_brief(self.p, b)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "no dir and no branch, merged: nothing is left to land")

    def test_fold_a_gone_lane_with_no_merge_proof_is_not_landed(self):  # T-7779
        """T-7779: a done lane whose dir and branch are both gone is landed only with a recorded merge (lane_stop merged,
        postmerge_sha or a lane_merge event). A branch force-deleted unmerged is not landed; a lane path that is another
        repo's directory is not read as this task's lane."""
        cid, tid = self.task_for("v4", "the force-deleted branch reaches trunk")
        lane = self.lane(tid)
        self.done(tid, lane)
        subprocess.run(["git", "worktree", "remove", "--force", lane], cwd=self.repo, check=True)
        subprocess.run(["git", "branch", "-D", f"foreman/{tid}"], cwd=self.repo, check=True, capture_output=True)
        self.assertFalse(cn.fold(self.p)[0]["landed"], "force-deleted unmerged: no proof of a merge")
        b = c.find_brief(self.p, tid)
        b.meta["postmerge_sha"] = "0" * 40
        c.save_brief(self.p, b)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "a recorded post-merge sha is proof")

    def test_fold_a_lane_path_in_another_repo_is_not_read_as_this_lane(self):  # T-7779
        cid, tid = self.task_for("v5", "the merged task reaches trunk")
        lane = self.lane(tid)
        self.land(tid)  # the branch reached trunk: main lacks nothing of this task
        subprocess.run(["git", "worktree", "remove", "--force", lane], cwd=self.repo, check=True)
        subprocess.run(["git", "branch", "-D", f"foreman/{tid}"], cwd=self.repo, check=True, capture_output=True)
        other = os.path.join(self.tmp, "other-repo")
        subprocess.run(["git", "init", "-q", other], check=True)
        with open(os.path.join(other, "dirty.txt"), "w") as f:
            f.write("not this task's work\n")  # untracked: a dirty tree in a repo that is not this one
        self.done(tid, other)
        b = c.find_brief(self.p, tid)
        b.meta["lane_stop"] = "merged 2026-12-20T10:00:00Z"
        c.save_brief(self.p, b)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "the other repo's dirty tree is not this task's lane")

    def test_fold_a_taken_back_done_task_is_read_from_its_lane_branch(self):  # T-6745: take_back pops `lane`, keeps the branch
        cid, tid = self.task_for("v2b", "the taken-back branch reaches trunk")
        lane = self.lane(tid)
        self.done(tid, lane)
        subprocess.run(["git", "worktree", "remove", "--force", lane], cwd=self.repo, check=True)
        b = c.find_brief(self.p, tid)
        b.meta.pop("lane", None)
        b.meta["lane_branch"] = f"foreman/{tid}"
        c.save_brief(self.p, b)
        self.assertFalse(cn.fold(self.p)[0]["landed"], "taken back, but its unmerged branch holds a commit main lacks")
        self.land(tid)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "its branch is on trunk")

    def test_fold_a_done_lane_its_merge_parked_is_not_landed(self):  # T-6745: a conflict or red park holds the work
        cid, tid = self.task_for("v3", "the parked fix reaches trunk")
        lane = self.lane(tid)
        self.land(tid)
        tip = subprocess.run(["git", "rev-parse", "HEAD"], cwd=lane, check=True, capture_output=True,
                             text=True).stdout.strip()
        b = self.done(tid, lane)
        b.meta["lane_stop"] = "conflict " + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        b.meta["lane_stop_tip"] = tip
        c.save_brief(self.p, b)
        self.assertFalse(cn.fold(self.p)[0]["landed"], "its merge conflicted: the work has not landed")
        del b.meta["lane_stop"], b.meta["lane_stop_tip"]
        c.save_brief(self.p, b)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "the park is cleared and its commits are on trunk")

    def test_fold_a_done_lane_with_uncommitted_work_is_not_landed(self):  # T-6745
        cid, tid = self.task_for("v4", "the dirty fix reaches trunk")
        lane = self.lane(tid)
        self.land(tid)
        self.done(tid, lane)
        note = os.path.join(lane, "uncommitted.txt")
        with open(note, "w") as f:
            f.write("not committed\n")
        self.assertFalse(cn.fold(self.p)[0]["landed"], "its lane holds uncommitted work")
        os.remove(note)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "a clean lane with its commits on trunk is landed")

    def test_fold_a_timed_out_status_check_is_not_read_as_clean(self):  # T-6745: fail closed, not landed on no answer
        self.book("u4", "ship the slow fix", stamp(hours=3), "the fix reaches trunk")
        cid = cn.concern_id("sess-1", "u4")
        tid = json.loads(self.task(f"slow fix ({cid})"))["id"]
        b = c.find_brief(self.p, tid)
        b.meta["status"], b.meta["lane"] = "done", self.p.dir  # an existing path: its status is asked
        c.save_brief(self.p, b)
        real = slanes._git

        def status_times_out(path, *args, **kw):  # only the status answer times out; the other git calls are real
            if "status" in args:
                return subprocess.CompletedProcess(args=[], returncode=124, stdout="", stderr="timed out")
            return real(path, *args, **kw)

        with mock.patch("sampo.lanes.awaiting_merge", return_value=[]), \
                mock.patch("sampo.lanes._git", side_effect=status_times_out):
            self.assertFalse(cn.fold(self.p)[0]["landed"], "the status did not answer: not landed")

    def test_unlanded_reads_done_lanes_in_a_fixed_number_of_git_calls(self):  # T-10747: 200 lanes cost what 20 do
        import functools
        from types import SimpleNamespace

        def run(n, freshness="fresh"):
            tips, calls, bs = {}, [], []
            for i in range(n):
                lane = os.path.join(self.tmp, f"u{n}-{i}")
                os.makedirs(lane, exist_ok=True)
                # Exercise the repository identity check with the same layout as a linked Git worktree.
                gitdir = os.path.join(self.repo, ".git", "worktrees", os.path.basename(lane))
                os.makedirs(gitdir, exist_ok=True)
                with open(os.path.join(lane, ".git"), "w") as f:
                    f.write(f"gitdir: {gitdir}\n")
                with open(os.path.join(gitdir, "commondir"), "w") as f:
                    f.write("../..\n")
                tips[os.path.realpath(lane)] = f"{i + 1:040x}"
                bs.append(SimpleNamespace(id=f"T-{i}", status="done", meta={"lane": lane, "base": "b" * 40}))

            def fake(cwd, *args, timeout=2, fail="", proc=False):
                calls.append(args)
                out = ""
                if args[:2] == ("rev-parse", "HEAD"):
                    out = tips.get(os.path.realpath(cwd), "c" * 40) + "\n"
                elif args == ("status", "--porcelain") and cwd == bs[0].meta["lane"]:
                    out = "?? untracked.txt\n"
                elif args == ("worktree", "list", "--porcelain", "-z"):
                    out = "".join(f"worktree {pth}\0HEAD {sha}\0\0" for pth, sha in tips.items())
                elif args[0] == "for-each-ref":
                    out = ""
                elif args[0] == "log" and "--not" in args:  # the walk past trunk: the tips with commits of their own
                    out = "".join(f"{a}\n" for a in args if a in tips.values() and int(a, 16) % 5 == 0)
                return subprocess.CompletedProcess(["git", *args], 0, out, "") if proc else out

            now = time.time()
            kept = {b.id: {"sha": tips[os.path.realpath(b.meta["lane"])], "clean": True, "index": "x",
                           "checked_at": now} for b in bs}
            if freshness == "missing":
                del kept["T-0"]["checked_at"]
            elif freshness == "expired":
                kept["T-0"]["checked_at"] -= 120
            with mock.patch("sampo.lanes.awaiting_merge", return_value=[]), mock.patch.object(c, "_git", fake), \
                    mock.patch.object(slanes, "_git", functools.partial(fake, timeout=120, proc=True)), \
                    mock.patch.object(c, "lane_status_ttl", return_value=60), \
                    mock.patch.object(c, "kept_lane_facts", return_value=kept), mock.patch.object(c, "_index_stat", return_value="x"):
                got = cn._unlanded(self.p, bs)
            return got, len(calls)

        (few, n_few), (many, n_many) = run(20), run(200)
        self.assertEqual(n_few, n_many, "git calls grew with the lanes")
        self.assertEqual(len(many), 40, "the lanes with commits trunk lacks are still the unlanded ones")
        self.assertEqual(len(few), 4)
        for freshness in ("missing", "expired"):
            with self.subTest(freshness=freshness):
                dirty, calls = run(20, freshness)
                self.assertEqual(calls, n_few + 1)
                self.assertEqual(dirty, few | {"T-0"})

    def test_fold_a_done_lane_gone_with_no_branch_list_is_not_landed(self):  # T-6745: branches unknown, nothing is landed
        self.book("u6", "ship the gone fix", stamp(hours=3), "the gone fix reaches trunk")
        cid = cn.concern_id("sess-1", "u6")
        tid = json.loads(self.task(f"gone fix ({cid})"))["id"]
        self.done(tid, os.path.join(self.tmp, "no-such-lane"))
        real = slanes._git

        def no_branch_list(path, *args, **kw):
            if "for-each-ref" in args:
                return subprocess.CompletedProcess(args=[], returncode=128, stdout="", stderr="fatal")
            return real(path, *args, **kw)

        with mock.patch("sampo.lanes._git", side_effect=no_branch_list):
            self.assertFalse(cn.fold(self.p)[0]["landed"], "the branches did not answer: not landed")

    def test_fold_lane_tip_cache_an_unmoved_lane_is_not_asked_its_rev_list_again(self):  # T-7812
        cid, tid = self.task_for("v5", "the cached lane reaches trunk")
        lane = self.lane(tid)
        self.land(tid)
        self.done(tid, lane)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "landed: its commits are on trunk")
        self.assertTrue(os.path.exists(os.path.join(self.p.dir, "unlanded.json")), "the answer is kept on disk")
        real = slanes._git
        asked, walked = [], []  # T-10747: a lane's walk is batched (log --not), so a moved tip shows as a walk, not a rev-list

        def count_asks(path, *args, **kw):
            if "rev-list" in args:
                asked.append(path)
            if "--not" in args:
                walked.append(path)
            return real(path, *args, **kw)

        with mock.patch("sampo.lanes._git", side_effect=count_asks):
            self.assertTrue(cn.fold(self.p)[0]["landed"], "an unmoved lane is still landed")
            self.assertEqual(asked, [], "an unmoved tip reads its rev-list from the cache, not git")
            walked.clear()
            with open(os.path.join(lane, "more.txt"), "w") as f:
                f.write("one more commit\n")
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false",
                            "add", "-A"], cwd=lane, check=True)
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false",
                            "commit", "-q", "-m", "more"], cwd=lane, check=True)
            self.assertFalse(cn.fold(self.p)[0]["landed"], "a new commit the main checkout lacks is not landed")
        self.assertTrue(walked, "a moved tip is asked its walk again")

    def test_fold_lane_tip_cache_a_rewound_main_is_asked_again(self):  # T-7812: the kept answer is keyed on main's head too
        cid, tid = self.task_for("v6", "the rewound trunk drops the lane")
        lane = self.lane(tid)
        before = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, capture_output=True, text=True,
                                check=True).stdout.strip()
        self.land(tid)
        self.done(tid, lane)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "landed: its commit is on trunk")
        subprocess.run(["git", "reset", "-q", "--hard", before], cwd=self.repo, check=True)
        self.assertFalse(cn.fold(self.p)[0]["landed"], "main rewound past the lane's commit: not landed any more")

    def test_fold_lane_tip_cache_a_branch_only_lane_reads_its_kept_rev_list(self):  # T-7812: the lane dir is gone, the branch stays
        cid, tid = self.task_for("v7", "the lane dir is gone, the branch remains")
        lane = self.lane(tid)
        self.land(tid)
        self.done(tid, lane)
        self.assertTrue(cn.fold(self.p)[0]["landed"], "landed: its commits are on trunk")
        shutil.rmtree(lane)  # branch-only: _unlanded reads the tip from the branch, not the batched lane walk
        real = slanes._git
        asked = []

        def count_asks(path, *args, **kw):
            if "rev-list" in args:
                asked.append(path)
            return real(path, *args, **kw)

        with mock.patch("sampo.lanes._git", side_effect=count_asks):
            self.assertTrue(cn.fold(self.p)[0]["landed"], "a branch-only lane whose tip is kept is still landed")
        self.assertEqual(asked, [], "an unmoved branch tip reads its kept rev-list from the cache, not git")

    def test_fold_a_task_that_names_the_concern_id_links_to_it(self):
        self.book("u1", "where can I see it", stamp(hours=2), "the login page works", surface="login page")
        cid = cn.concern_id("sess-1", "u1")
        self.task(f"show the login page ({cid})")
        self.assertEqual(len(cn.fold(self.p)[0]["tasks"]), 1)

    def test_fold_an_empty_book_is_an_empty_list_and_a_read_writes_nothing(self):
        self.assertEqual(cn.fold(self.p), [])
        self.book("u1", "why isn't it pushed", stamp(hours=3), "the work reaches GitHub")
        cn.fold(self.p)
        cn.fold(self.p)
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, cn.CONCERNS)), "fold only reads")

    def test_fold_answer_takes_a_pure_question_out_of_the_open_list(self):
        self.book("u1", "what does shown mean here", stamp(hours=3), "the meaning of shown")
        cid = cn.fold(self.p)[0]["id"]
        cn.answer(self.p, cid, "a concern is shown once its proof checks out")
        got = cn.fold(self.p)[0]
        self.assertEqual(got["state"], "answered")
        self.assertEqual(cn.open_concerns(self.p), [])

    def test_fold_split_cuts_the_links_between_unrelated_asks(self):
        self.book("u1", "why isn't it pushed", stamp(hours=4), "the work reaches GitHub")
        self.book("u2", "the login page is blank", stamp(hours=3), "the login page works", surface="login page",
                  repeat_of="why isn't it pushed")  # the model linked two unrelated asks
        self.assertEqual(len(cn.fold(self.p)), 1)
        made = cn.split(self.p, cn.fold(self.p)[0]["id"])
        self.assertEqual(len(made["into"]), 2)
        self.assertEqual(sorted(x["text"] for x in cn.fold(self.p)),
                         ["the login page works", "the work reaches GitHub"])

    def test_fold_asks_waiting_reads_the_concerns_when_any_exist(self):
        self.book("u1", "why isn't it pushed", stamp(hours=3), "the work reaches GitHub")
        self.book("u2", "why still not", stamp(hours=2), "the work reaches GitHub", repeat_of="why isn't it pushed")
        hit = selfcheck.asks_waiting(self.p, c.load_briefs(self.p), time.time())
        self.assertTrue(hit.startswith("1 of the user's concerns from the last 3 days aren't shown; oldest: "), hit)
        self.assertIn(cn.concern_id("sess-1", "u1"), hit)

    def test_fold_the_verb_lists_open_concerns_and_json_matches(self):
        self.book("u1", "why isn't it pushed", stamp(hours=3), "the work reaches GitHub")
        got = self.fm_json("concerns")
        self.assertEqual(self.ids(got["concerns"]), [cn.concern_id("sess-1", "u1")])
        self.assertIn("said 1", self.fm("concerns").stdout)
        refused = self.fm("concerns", "show", cn.concern_id("sess-1", "u1"), "--proof", "it works now", check=False)
        self.assertNotEqual(refused.returncode, 0, "free text is no proof: the verb refuses it")
        self.assertIn("git:", refused.stderr + refused.stdout)


class ProofRoot(unittest.TestCase):
    """T-14759: note directories belong to the project. Its checkout location is incidental."""

    def setUp(self):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / "notes" / "plans" / "memory" / "night" / "work"
        self.root.mkdir(parents=True)
        self.p = SimpleNamespace(root=str(self.root), dir=str(self.root / "state"))
        (self.root / "page.html").write_text("published")

    def test_ancestors_do_not_refuse_a_real_page_or_reopen_its_stored_proof(self):
        for path in ("page.html", str(self.root / "page.html")):
            proof = "path:" + path
            ok, why = cn._check_full(self.p, proof)[:2]
            self.assertTrue(ok, why)
            self.assertFalse(cn._filed_proof(self.p, proof))

    def test_a_project_alias_accepts_both_spellings_but_never_a_link_outside(self):
        alias = self.base / "alias"
        alias.symlink_to(self.root)
        self.p.root = str(alias)
        for path in ("page.html", str(alias / "page.html"), str(self.root / "page.html")):
            ok, why = cn._check_full(self.p, "path:" + path)[:2]
            self.assertTrue(ok, why)
        (self.base / "other").write_text("outside")
        (alias / "out").symlink_to(self.base / "other")
        self.assertFalse(cn._check_full(self.p, "path:out")[0])

    def test_a_checkout_under_a_projects_folder_keeps_its_own_tasks_folder(self):  # T-14759: the folder above the root is no state
        repo = self.base / "projects" / "repo"
        (repo / "tasks").mkdir(parents=True)
        (repo / "tasks" / "page.html").write_text("published")
        self.p.root, self.p.dir = str(repo), str(repo / "state")
        ok, why = cn._check_full(self.p, "path:tasks/page.html")[:2]
        self.assertTrue(ok, why)
        self.assertFalse(cn._filed_proof(self.p, "path:tasks/page.html"))

    def test_internal_notes_on_either_spelling_and_filed_work_still_fail(self):
        for rel in ("docs/Notes/site.html", "plans/log", "MEMORY/ok", "night/out", "state/result",
                    "T-118-note.txt", "projects/x/tasks/page.html"):
            path = self.root / rel
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text("filed")
            self.assertFalse(cn._check_full(self.p, "path:" + rel)[0], rel)
            self.assertTrue(cn._filed_proof(self.p, "path:" + rel), rel)
        (self.root / "alias").symlink_to(self.root / "plans" / "log")
        (self.root / "night" / "alias").symlink_to(self.root / "page.html")
        for rel in ("alias", "night/alias", "plans/../night/out", "docs"):
            self.assertFalse(cn._check_full(self.p, "path:" + rel)[0], rel)


class Proof(Ledger):
    def setUp(self):
        super().setUp()
        self.book("u1", "why isn't it pushed", stamp(hours=3), "the work reaches GitHub")
        self.cid = cn.concern_id("sess-1", "u1")

    def state(self):
        return next(x for x in cn.fold(self.p) if x["id"] == self.cid)["state"]

    def test_proof_free_text_is_refused_and_the_concern_stays_open(self):
        ok, why = cn._check_full(self.p, "it works now")[:2]
        self.assertFalse(ok)
        self.assertIn("git:", why)
        with self.assertRaises(ValueError):
            cn.show(self.p, self.cid, "it works now")
        self.assertEqual(self.state(), "open")

    def test_proof_a_path_that_exists_shows_it_and_a_missing_one_is_refused(self):
        with open(os.path.join(self.repo, "page.html"), "w") as f:
            f.write("<p>pushed</p>")
        self.assertEqual(cn._check_full(self.p, "path:page.html")[0], True)
        ok, why = cn._check_full(self.p, "path:no/such/page.html")[:2]
        self.assertFalse(ok)
        self.assertIn("no such path", why)
        cn.show(self.p, self.cid, "path:page.html")
        self.assertEqual(self.state(), "shown")

    def filed(self, rel, body="# the task\n"):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(body)
        return path

    def test_proof_a_task_file_or_a_note_file_shows_only_that_work_was_filed_and_is_refused(self):
        """T-10734: K-675CDF and K-170576 were shown on `path:` a task brief, which exists the moment the task is filed."""
        for rel in ("state/projects/x/tasks/T-12-do-it.md", "state/projects/x/audits/T-12.builder.md", "T-99-plan.md",
                    "notes/ask.md", "docs/memory/ask.txt", "plans/next.md", "night/notes/T-7.md",
                    "notes/ask.rst", "memory/ask"):  # T-10734 review: a note under a notes folder, any extension
            path = self.filed(rel)
            for proof in (f"path:{rel}", f"path:{path}"):
                ok, why = cn._check_full(self.p, proof)[:2]
                self.assertFalse(ok, proof)
                self.assertIn("filed", why)
            with self.assertRaises(ValueError):
                cn.show(self.p, self.cid, f"path:{rel}")
            self.assertEqual(self.state(), "open", rel)
        os.symlink(self.filed("state/projects/x/tasks/T-1-a.md"), os.path.join(self.repo, "page.html"))
        self.assertFalse(cn._check_full(self.p, "path:page.html")[0], "a link to a task file is the task file")
        self.assertFalse(cn._check_full(self.p, "path:state/projects/x/../x/tasks/T-1-a.md")[0], "a dotted spelling")
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, cn.CONCERNS)) and any(
            e["event"] == "show" for e in cn._events(self.p)), "a refused proof writes nothing")

    def test_proof_a_folder_of_filed_work_is_no_proof_either(self):  # T-10734 review: a directory exists too
        self.filed("state/projects/x/tasks/T-1-a.md", "# a task\n")
        self.filed("notes/ask.md", "# a note\n")
        for rel in ("state/projects/x/tasks", "notes"):
            ok, why = cn._check_full(self.p, f"path:{rel}")[:2]
            self.assertFalse(ok, rel)
            self.assertIn("filed", why)

    def test_proof_a_directory_is_no_proof_even_once_a_task_is_filed(self):
        """T-10734 review: a folder exists the moment one task is filed, so `path:` a folder shows nothing."""
        self.filed("state/projects/x/tasks/T-1-a.md")
        self.filed("docs/report.md", "# a report\n")  # an ordinary folder, refused like the folders of filed work
        for rel in ("state/projects/x/tasks", "state/projects/x", "docs", "."):
            ok, why = cn._check_full(self.p, f"path:{rel}")[:2]
            self.assertFalse(ok, rel)
            self.assertIn("directory", why)
        with self.assertRaises(ValueError):
            cn.show(self.p, self.cid, "path:state/projects/x/tasks")
        self.assertEqual(self.state(), "open")

    def test_proof_a_real_surface_file_next_to_a_note_is_still_a_proof(self):
        self.filed("site/out/page.html", "<p>ok</p>")
        self.filed("docs/report.md", "# the generated report\n")
        self.assertTrue(cn._check_full(self.p, "path:site/out/page.html")[0])
        self.assertTrue(cn._check_full(self.p, "path:docs/report.md")[0], "a .md that is no note is a document")

    def test_proof_a_stored_show_on_a_task_file_folds_open_with_its_proof_refuted_by_filing(self):
        rel = "state/projects/x/tasks/T-12-do-it.md"
        self.filed(rel)
        c.append_line(os.path.join(self.p.dir, cn.CONCERNS), json.dumps(
            {"event": "show", "concern": self.cid, "proof": f"path:{rel}", "checked": f"{rel} exists", "ts": stamp(hours=1)}))
        x = next(x for x in cn.fold(self.p) if x["id"] == self.cid)
        self.assertEqual((x["state"], x["reopened"], x["refuted"], x["refuted_by"]), ("open", True, f"path:{rel}", "filing"))
        self.assertIn(self.cid, self.ids(cn.open_concerns(self.p)))
        self.filed("page.html", "<p>pushed</p>")
        cn.show(self.p, self.cid, "path:page.html")  # a later proof that checks shows it
        x = next(x for x in cn.fold(self.p) if x["id"] == self.cid)
        self.assertEqual((x["state"], x["refuted_by"]), ("shown", None))

    def test_proof_a_git_ref_is_checked_against_the_remote_tracking_branch(self):
        ok, why = cn._check_full(self.p, "git:HEAD")[:2]
        self.assertFalse(ok, "no remote-tracking branch holds HEAD yet")
        self.assertIn("remote-tracking", why)
        self.assertFalse(cn._check_full(self.p, "git:no-such-ref")[0])
        subprocess.run(["git", "-C", self.repo, "update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
        self.assertTrue(cn._check_full(self.p, "git:HEAD")[0])
        cn.show(self.p, self.cid, "git:HEAD")
        self.assertEqual(self.state(), "shown")

    def test_proof_a_url_must_answer(self):
        public = mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))])
        public.start()
        self.addCleanup(public.stop)  # the name is looked up for the address check, never on the live network
        with mock.patch.object(cn, "_url_answers", return_value=False):
            self.assertFalse(cn._check_full(self.p, "url:https://example.com/pushed")[0])
        with mock.patch.object(cn, "_url_answers", return_value=True):
            cn.show(self.p, self.cid, "url:https://example.com/pushed")
        self.assertEqual(self.state(), "shown")

    def test_proof_a_benchmark_or_carrier_range_is_no_public_address(self):  # T-14045
        import ipaddress
        for ip, public in (("198.18.0.1", False), ("100.64.0.1", False), ("192.0.2.1", False), ("93.184.216.34", True)):
            self.assertEqual(cn._public(ipaddress.ip_address(ip)), public, ip)

    def test_proof_a_curl_pin_uses_the_one_default_port_rule(self):  # T-14045: the expression stood in two places
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]), \
                mock.patch.object(cn, "_target", return_value=("example.com", 8443)):
            why, argv = cn._bare_fetch(self.p, ["curl", "-s", "https://example.com/x"])
        self.assertIsNone(why)
        self.assertIn("example.com:8443:93.184.216.34", argv)

    def test_proof_an_address_has_one_check_and_one_proxy_rule(self):  # T-14045
        with mock.patch("socket.getaddrinfo", return_value=[]):  # an empty answer: _lookup's own error, no second guard
            with self.assertRaises(OSError):
                cn._lookup("example.com", 443)
            self.assertIn("does not resolve", cn._url_check(self.p, "https://example.com/x")[0])
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("10.0.0.1", 0))]):
            self.assertIn("not a public address", cn._url_check(self.p, "https://example.com/x")[0])
        self.assertEqual(cn._target("https://example.com/"), cn._target("https://example.com:443/"))
        self.assertEqual(cn._target("http://example.com"), cn._target("http://example.com:80"))
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]), \
                mock.patch.object(cn, "_url_answers", return_value=False), \
                mock.patch.dict(os.environ, {"PROXY": "http://proxy.invalid:3128"}):  # no underscore: same rule as HTTPS_PROXY
            ok, why, _ = cn._check_full(self.p, "url:https://example.com/pushed")
        self.assertFalse(ok)
        self.assertIn("proofs never use", why)

    def test_proof_a_browser_verb_is_handed_only_the_own_origin(self):  # T-11582
        meta = {"surface_commands": ["sampo shot"], "smoke": {"web": "http://localhost:8000/"}}
        with mock.patch.object(c, "read_meta", return_value=meta), \
                mock.patch.object(cn, "_run_capped", return_value=("3", None)) as run:
            cn._run_argv(self.p, "sampo shot http://localhost:8000/")
        self.assertEqual(run.call_args.kwargs["env"].get("FOREMAN_PROOF_ORIGIN"), "http://localhost:8000")

    def test_proof_a_project_with_only_an_http_check_is_held_to_its_origin_too(self):
        for smoke, origin in (({"http": {"url": "http://localhost:9000/health"}}, "http://localhost:9000"), ({"cmd": "x"}, "://")):
            meta = {"surface_commands": ["sampo smoke"], "smoke": smoke}
            with self.subTest(smoke=smoke), mock.patch.object(c, "read_meta", return_value=meta), \
                    mock.patch.object(cn, "_run_capped", return_value=("ok", None)) as run:
                cn._run_argv(self.p, "sampo smoke")
                self.assertEqual(run.call_args.kwargs["env"].get("FOREMAN_PROOF_ORIGIN"), origin)

    def surface_script(self, body="import sys\nprint(sys.argv[1])\n"):
        """A script in the project and the project's own surface command for it (meta surface_commands): the only kind of
        command a num proof may run (T-4663)."""
        path = os.path.join(self.repo, "measure.py")
        with open(path, "w") as f:
            f.write(body)
        m = c.read_meta(self.p)
        m["surface_commands"] = [f"{sys.executable} {path}"]
        c.write_meta(self.p, m)
        return f"{sys.executable} {path}"

    def test_proof_a_number_comes_with_its_command_and_the_command_must_print_it(self):
        run = self.surface_script("import sys\nif sys.argv[1] == 'fail':\n    raise SystemExit(2)\nprint(sys.argv[1])\n")
        self.assertFalse(cn._check_full(self.p, "num:3")[0], "a number with no command")
        self.assertFalse(cn._check_full(self.p, f"num:4 via {run} 3")[0], "the command prints another number")
        self.assertFalse(cn._check_full(self.p, f"num:3 via {run} fail")[0], "a command that fails")
        cn.show(self.p, self.cid, f"num:3 via {run} 3")
        self.assertEqual(self.state(), "shown")

    def test_proof_a_number_from_a_command_that_is_no_surface_command_is_refused(self):
        """T-4663: any argv proved only that the number was typed (`python -c 'print(3)'`, `echo 3`)."""
        ok, why = cn._check_full(self.p, f"num:3 via {sys.executable} -c 'print(3)'")[:2]
        self.assertFalse(ok)
        self.assertIn("surface", why)
        self.assertFalse(cn._check_full(self.p, "num:3 via echo 3")[0])
        self.assertFalse(cn._check_full(self.p, "num:3 via echo sampo smoke 3")[0],
                         "the surface command's words after another program do not make it a surface command")
        with self.assertRaises(ValueError):
            cn.show(self.p, self.cid, "num:3 via echo 3")
        self.assertEqual(self.state(), "open")

    def test_proof_what_a_surface_command_is(self):
        self.assertTrue(cn._surface_run(self.p, "sampo smoke --json"))
        self.assertTrue(cn._surface_run(self.p, "python3 plugin/bin/sampo shot http://localhost:1/"))
        self.assertTrue(cn._surface_run(self.p, "/usr/bin/curl -s https://example.com/n"))
        self.assertFalse(cn._surface_run(self.p, "python3 -c 'print(1)'"))
        self.assertFalse(cn._surface_run(self.p, "python3 plugin/tests/run.py test_x"))
        self.assertFalse(cn._surface_run(self.p, "sh -c 'sampo smoke'"))
        self.assertFalse(cn._surface_run(self.p, ""))
        self.assertFalse(cn._surface_run(self.p, "'unbalanced"))

    def test_proof_a_number_command_prints_a_bounded_amount(self):
        run = self.surface_script("print('x' * 5000)\nprint(3)\n")
        with mock.patch.object(cn, "OUT_MAX", 1000):
            ok, why = cn._check_full(self.p, f"num:3 via {run}")[:2]
        self.assertFalse(ok)
        self.assertIn("more than", why)
        self.assertTrue(cn._check_full(self.p, f"num:3 via {run}")[0], "within the cap it is read")

    def test_proof_a_path_outside_the_project_is_refused(self):
        outside = os.path.join(self.tmp, "outside.txt")
        with open(outside, "w") as f:
            f.write("x")
        ok, why = cn._check_full(self.p, f"path:{outside}")[:2]
        self.assertFalse(ok)
        self.assertIn("inside the project", why)
        self.assertFalse(cn._check_full(self.p, "path:../outside.txt")[0])
        self.assertFalse(cn._check_full(self.p, "path:/etc/passwd")[0])
        os.symlink(outside, os.path.join(self.repo, "link.txt"))
        self.assertFalse(cn._check_full(self.p, "path:link.txt")[0], "a link out of the project is outside it")
        inside = os.path.join(self.repo, "page.html")
        with open(inside, "w") as f:
            f.write("ok")
        self.assertTrue(cn._check_full(self.p, f"path:{inside}")[0], "an absolute path inside the project is fine")

    def test_proof_a_git_ref_says_it_was_not_fetched(self):
        subprocess.run(["git", "-C", self.repo, "update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
        ok, why = cn._check_full(self.p, "git:HEAD")[:2]
        self.assertTrue(ok)
        self.assertIn("not fetched", why, "a remote-tracking ref is what the last fetch saw, not the remote now")

    def test_proof_a_url_follows_no_redirect_to_another_host(self):
        import urllib.request
        h = cn._SameHost()
        req = urllib.request.Request("https://example.com/a")
        self.assertIsNone(h.redirect_request(req, None, 302, "Found", {}, "https://elsewhere.example.org/b"))
        self.assertIsNotNone(h.redirect_request(req, None, 302, "Found", {}, "https://example.com/b"))
        self.assertIsNone(h.redirect_request(req, None, 302, "Found", {}, "http://example.com/b"), "https to http")

    def test_proof_a_closed_task_after_a_shown_concern_leaves_it_shown(self):
        with open(os.path.join(self.repo, "page.html"), "w") as f:
            f.write("ok")
        cn.show(self.p, self.cid, "path:page.html")
        tid = json.loads(self.task())["id"]
        self.capture_from("sess-1", tid)
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        self.assertEqual(self.state(), "shown")

    def test_proof_said_again_after_it_was_shown_reopens_it(self):
        with open(os.path.join(self.repo, "page.html"), "w") as f:
            f.write("ok")
        cn.show(self.p, self.cid, "path:page.html")
        self.book("u2", "still not pushed", stamp(seconds=-60), "the work reaches GitHub",
                  repeat_of="why isn't it pushed")  # said after the proof was shown
        self.assertEqual(self.state(), "open")

    def test_proof_show_an_unknown_concern_is_refused(self):
        with self.assertRaises(ValueError):
            cn.show(self.p, "K-000000", "path:page.html")


class UrlProofBlocks(Ledger):
    """T-5558: a url proof never reaches a private, loopback, link-local, metadata, unspecified, multicast or reserved
    address (by literal in any spelling, or by any address a name resolves to) before _url_answers sends a request. The
    one loopback exception is the project's own smoke web target (meta smoke web), by host and port."""

    BLOCKED = ["http://169.254.169.254/latest/meta-data/", "http://10.0.0.1/", "http://192.168.1.1/",
               "http://172.16.0.5/", "http://0.0.0.0/", "http://[::1]/", "http://2130706433/", "http://127.0.0.1/",
               "http://[fd00:ec2::254]/", "http://100.100.100.200/", "http://[::ffff:10.0.0.1]/",
               "http://224.0.0.1/"]

    def test_a_private_loopback_or_metadata_address_is_refused_before_any_request(self):
        import urllib.request
        for url in self.BLOCKED:
            with self.subTest(url=url), mock.patch.object(cn, "_url_answers", return_value=True) as answers, \
                    mock.patch("socket.create_connection") as dial, mock.patch("socket.getaddrinfo") as lookup, \
                    mock.patch.object(urllib.request, "build_opener") as opener:
                ok, why = cn._check_full(self.p, "url:" + url)[:2]
                self.assertFalse(ok)
                self.assertIn("not a public address", why)
                answers.assert_not_called()
                # and nothing on the network either: no lookup, no connection, no opener for the blocked address
                dial.assert_not_called()
                opener.assert_not_called()
                lookup.assert_not_called()

    def test_a_public_address_and_a_public_name_reach_the_request(self):
        with mock.patch.object(cn, "_url_answers", return_value=True) as answers:
            self.assertTrue(cn._check_full(self.p, "url:http://93.184.216.34/pushed")[0])
            with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]):
                self.assertTrue(cn._check_full(self.p, "url:https://pushed.example.com/")[0])
        self.assertEqual(answers.call_count, 2)

    def test_a_name_that_resolves_to_a_private_address_is_refused(self):
        resolved = [(2, 1, 6, "", ("93.184.216.34", 0)), (2, 1, 6, "", ("10.0.0.7", 0))]
        with mock.patch("socket.getaddrinfo", return_value=resolved), \
                mock.patch.object(cn, "_url_answers", return_value=True) as answers:
            ok, why = cn._check_full(self.p, "url:http://intranet.example.com/")[:2]
        self.assertFalse(ok)
        self.assertIn("not a public address", why)
        answers.assert_not_called()

    def test_a_name_that_does_not_resolve_is_refused_before_any_request(self):
        with mock.patch("socket.getaddrinfo", side_effect=OSError("timed out")), \
                mock.patch.object(cn, "_url_answers", return_value=True) as answers:
            ok, why = cn._check_full(self.p, "url:https://flaky.example.com/")[:2]
        self.assertFalse(ok)
        self.assertIn("does not resolve", why)
        answers.assert_not_called()

    def test_a_url_proof_never_reads_through_a_proxy(self):
        import urllib.request
        with mock.patch.dict(os.environ, {"http_proxy": "http://127.0.0.1:9/", "HTTPS_PROXY": "http://127.0.0.1:9/"}), \
                mock.patch("urllib.request.build_opener", side_effect=OSError("stop")) as build:
            self.assertFalse(cn._url_answers("http://93.184.216.34/"))
        proxies = [h for h in build.call_args.args if isinstance(h, urllib.request.ProxyHandler)]
        self.assertEqual([h.proxies for h in proxies], [{}])

    def test_a_connection_dials_only_the_address_its_check_read(self):
        # A direct caller has not already checked the name. It still gets one checked connection.
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]) as lookup, \
                mock.patch("socket.create_connection", side_effect=OSError("dialled")) as dial:
            self.assertFalse(cn._url_answers("http://pushed.example.com/"))
        self.assertEqual(lookup.call_count, 1)
        self.assertEqual(dial.call_args.args[0], ("93.184.216.34", 80))

    def test_a_request_without_a_checked_address_is_refused_before_any_lookup_or_dial(self):
        import urllib.request
        # The low-level handlers never perform DNS themselves.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), *cn._pinned_opener(None))
        with mock.patch("socket.getaddrinfo") as lookup, mock.patch("socket.create_connection") as dial:
            with self.assertRaises(OSError):
                opener.open("http://pushed.example.com/", timeout=2)
        lookup.assert_not_called()
        dial.assert_not_called()

    def test_a_name_that_turns_private_between_the_check_and_the_request_is_refused(self):
        # The pin belongs to one proof. A fresh, unpinned request must refuse a newly private answer.
        url = "http://pushed.example.com/"
        answers = [[(2, 1, 6, "", ("93.184.216.34", 0))], [(2, 1, 6, "", ("127.0.0.1", 0))]]
        with mock.patch("socket.getaddrinfo", side_effect=answers) as lookup, mock.patch("socket.create_connection") as dial:
            self.assertEqual(cn._url_check(self.p, url), (None, "93.184.216.34"))
            ok, why = cn._check_full(self.p, "url:" + url)[:2]
            self.assertFalse(ok)
            self.assertIn("not a public address", why)
        self.assertEqual(lookup.call_count, 2)
        dial.assert_not_called()

    def test_direct_requests_refuse_mixed_or_unavailable_answers(self):
        mixed = [(2, 1, 6, "", ("93.184.216.34", 0)), (2, 1, 6, "", ("10.0.0.7", 0))]
        with mock.patch("socket.getaddrinfo", side_effect=[mixed, OSError("unavailable")]) as lookup, \
                mock.patch("socket.create_connection") as dial:
            for url in ("http://pushed.example.com/", "https://missing.example.com/"):
                self.assertFalse(cn._url_answers(url))
        self.assertEqual(lookup.call_count, 2)
        dial.assert_not_called()

    def test_a_bad_pin_cannot_fall_back_to_dns_or_the_smoke_exception(self):
        with mock.patch("socket.getaddrinfo") as lookup, mock.patch("socket.create_connection", side_effect=OSError) as dial:
            for pin in ("127.0.0.1", "::ffff:192.168.0.2", "pushed.example.com", ""):
                with self.subTest(pin=pin):
                    self.assertFalse(cn._url_answers("https://pushed.example.com/", ("pushed.example.com", 443), pin))
        lookup.assert_not_called()
        dial.assert_not_called()

    def test_malformed_pins_are_transport_refusals_before_any_dial(self):
        import urllib.request
        target = ("pushed.example.com", 443)
        with mock.patch("socket.getaddrinfo") as lookup, mock.patch("socket.create_connection", side_effect=OSError) as dial:
            for pin in ("pushed.example.com", "", "2606:4700:4700::1111%zone", 123):
                handlers = cn._pinned_opener(target, pin, target=target)
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), *handlers)
                with self.subTest(pin=pin), self.assertRaisesRegex(OSError, "no checked public address"):
                    opener.open("https://pushed.example.com/", timeout=2)
        lookup.assert_not_called()
        dial.assert_not_called()

    def test_a_pinned_connection_refuses_another_name_or_port_even_if_it_is_a_smoke_target(self):
        import urllib.request
        handlers = cn._pinned_opener(("smoke.test", 80), "93.184.216.34", target=("pushed.example.com", 80))
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), *handlers)
        with mock.patch("socket.getaddrinfo") as lookup, mock.patch("socket.create_connection") as dial:
            for url in ("http://smoke.test/", "http://pushed.example.com:8080/", "https://other.test/"):
                with self.subTest(url=url), self.assertRaises(OSError):
                    opener.open(url, timeout=2)
        lookup.assert_not_called()
        dial.assert_not_called()

    def test_redirect_reuses_the_pin_and_https_checks_the_original_name(self):
        import io
        first, second = mock.MagicMock(), mock.MagicMock()
        first.makefile.return_value = io.BytesIO(
            b"HTTP/1.1 302 Found\r\nLocation: https://pushed.example.com/page\r\nContent-Length: 0\r\n\r\n")
        second.makefile.return_value = io.BytesIO(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n")
        ip = "2606:4700:4700::1111"
        with mock.patch("socket.getaddrinfo", return_value=[(10, 1, 6, "", (ip, 0, 0, 0))]) as lookup, \
                mock.patch("socket.create_connection", side_effect=[first, second]) as dial, \
                mock.patch("ssl.SSLContext.wrap_socket", return_value=second) as tls:
            self.assertTrue(cn._check_full(self.p, "url:http://pushed.example.com/")[0])
        self.assertEqual(lookup.call_count, 1)
        self.assertEqual([call.args[0] for call in dial.call_args_list], [(ip, 80), (ip, 443)])
        tls.assert_called_once_with(second, server_hostname="pushed.example.com")
        self.assertIn(b"Host: pushed.example.com\r\n", second.sendall.call_args.args[0])

    def test_only_fully_public_smoke_names_can_upgrade_to_https_on_the_same_pin(self):
        import io
        url = "http://smoke.example.com/"
        public, private = "93.184.216.34", "127.0.0.1"
        for addresses, ok in (((public,), True), ((private,), False), ((public, private), False)):
            first, second = mock.MagicMock(), mock.MagicMock()
            first.makefile.return_value = io.BytesIO(
                b"HTTP/1.1 302 Found\r\nLocation: https://smoke.example.com/app\r\nContent-Length: 0\r\n\r\n")
            second.makefile.return_value = io.BytesIO(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n")
            records = [(2, 1, 6, "", (ip, 0)) for ip in addresses]
            with self.subTest(addresses=addresses), mock.patch.object(c, "read_meta", return_value={"smoke": {"web": url}}), \
                    mock.patch("socket.getaddrinfo", return_value=records) as lookup, \
                    mock.patch("socket.create_connection", side_effect=[first, second]) as dial, \
                    mock.patch("ssl.SSLContext.wrap_socket", return_value=second) as tls:
                self.assertEqual(cn._check_full(self.p, "url:" + url)[0], ok)
                lookup.assert_called_once()
                expected = [(addresses[0], 80)] + ([(public, 443)] if ok else [])
                self.assertEqual([call.args[0] for call in dial.call_args_list], expected)
                if ok:
                    tls.assert_called_once_with(second, server_hostname="smoke.example.com")
                else:
                    tls.assert_not_called()

    def test_a_smoke_name_can_fall_back_to_local_ipv4_without_a_second_lookup(self):
        import io
        url = "http://smoke.example.com/"
        sock = mock.MagicMock()
        sock.makefile.return_value = io.BytesIO(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n")
        records = [(10, 1, 6, "", ("::1", 0, 0, 0)), (2, 1, 6, "", ("127.0.0.1", 0))]
        with mock.patch.object(c, "read_meta", return_value={"smoke": {"web": url}}), \
                mock.patch("socket.getaddrinfo", return_value=records) as lookup, \
                mock.patch("socket.create_connection", side_effect=[OSError("offline"), sock]) as dial:
            self.assertTrue(cn._check_full(self.p, "url:" + url)[0])
        lookup.assert_called_once()
        self.assertEqual([call.args[0] for call in dial.call_args_list], [("::1", 80), ("127.0.0.1", 80)])

    def test_only_the_declared_smoke_target_dials_without_an_address_check(self):
        meta = {"smoke": {"web": "http://127.0.0.1:8123/"}}
        with mock.patch.object(c, "read_meta", return_value=meta), mock.patch("socket.getaddrinfo") as lookup, \
                mock.patch("socket.create_connection", side_effect=OSError("offline")) as dial:
            for port in (8123, 8124):
                self.assertFalse(cn._check_full(self.p, f"url:http://127.0.0.1:{port}/")[0])
        lookup.assert_not_called()
        self.assertEqual([call.args[0] for call in dial.call_args_list], [("127.0.0.1", 8123)])

    def test_a_url_proof_dials_the_checked_address_with_no_second_lookup(self):
        # DNS rebinding: the name answers a public address to the check and a loopback one to anything after it
        answers = [[(2, 1, 6, "", ("93.184.216.34", 0))], [(2, 1, 6, "", ("127.0.0.1", 0))]]
        with mock.patch("socket.getaddrinfo", side_effect=answers) as lookup, \
                mock.patch("socket.create_connection", side_effect=OSError("dialled")) as dial:
            self.assertFalse(cn._check_full(self.p, "url:http://pushed.example.com/")[0])
        self.assertEqual(lookup.call_count, 1)
        self.assertEqual(dial.call_args.args[0], ("93.184.216.34", 80))

    def test_check_full_hands_the_checked_address_to_the_request(self):
        import io
        sock = mock.MagicMock()
        sock.makefile.return_value = io.BytesIO(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n")
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]) as lookup, \
                mock.patch.object(cn, "_url_answers", wraps=cn._url_answers) as answers, \
                mock.patch("socket.create_connection", return_value=sock) as dial:
            self.assertTrue(cn._check_full(self.p, "url:http://pushed.example.com/")[0])
        answers.assert_called_once_with("http://pushed.example.com/", None, pinned="93.184.216.34")
        lookup.assert_called_once()
        self.assertEqual([call.args[0] for call in dial.call_args_list], [("93.184.216.34", 80)])
        self.assertIn(b"Host: pushed.example.com\r\n", sock.sendall.call_args.args[0])

    def test_certificate_failure_on_the_checked_address_never_retries_by_name(self):
        import ssl
        # A failed certificate check is final. No retry by name and no HTTP fallback.
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("127.0.0.1", 0))]) as lookup, \
                mock.patch("socket.create_connection") as dial, \
                mock.patch("ssl.SSLContext.wrap_socket", side_effect=ssl.SSLCertVerificationError) as tls:
            self.assertFalse(cn._url_answers("https://pushed.example.com/", None, "93.184.216.34"))
        tls.assert_called_once_with(dial.return_value, server_hostname="pushed.example.com")
        lookup.assert_not_called()
        self.assertEqual([call.args[0] for call in dial.call_args_list], [("93.184.216.34", 443)])

    def test_the_projects_own_smoke_url_on_loopback_is_allowed_and_no_other_port(self):
        meta = {"smoke": {"web": "http://127.0.0.1:8123/"}}
        with mock.patch.object(c, "read_meta", return_value=meta), \
                mock.patch.object(cn, "_url_answers", return_value=True) as answers:
            self.assertTrue(cn._check_full(self.p, "url:http://127.0.0.1:8123/app")[0])
            self.assertFalse(cn._check_full(self.p, "url:http://127.0.0.1:9999/")[0])
        answers.assert_called_once_with("http://127.0.0.1:8123/app", ("127.0.0.1", 8123), pinned=None)

    def test_the_declared_smoke_target_is_allowed_at_any_address_and_a_bad_smoke_meta_is_refused_not_crashed(self):
        with mock.patch.object(c, "read_meta", return_value={"smoke": {"web": "http://192.168.1.20:3000/"}}), \
                mock.patch.object(cn, "_url_answers", return_value=True) as answers:
            self.assertTrue(cn._check_full(self.p, "url:http://192.168.1.20:3000/x")[0])
            self.assertFalse(cn._check_full(self.p, "url:http://192.168.1.21:3000/x")[0])
        self.assertEqual(answers.call_count, 1)
        with mock.patch.object(c, "read_meta", return_value={"smoke": "http://127.0.0.1:8123/"}), \
                mock.patch.object(cn, "_url_answers", return_value=True):
            ok, why = cn._check_full(self.p, "url:http://127.0.0.1:8123/")[:2]
        self.assertFalse(ok)
        self.assertIn("not a public address", why)

    def test_a_num_fetch_by_curl_or_wget_is_one_bounded_public_get(self):
        def lookup(host, *args, **kwargs):
            if host not in ("example.com", "example.org"):
                raise OSError("no such name")
            return [(2, 1, 6, "", ("93.184.216.34", 0))]
        refused = ["curl -s -o /tmp/outside -w 3 https://example.com/", "curl -s -K cfg.txt https://example.com/",
                   "curl -s -L https://example.com/", "curl -sL https://example.com/n", "curl -s -d x https://example.com/",
                   "curl -s --url https://example.com/", "curl -s https://example.com/ -o x",
                   "curl -s http://10.0.0.1/x", "curl -s file:///etc/passwd", "curl -s 'http://{127,10}.0.0.1/'",
                   "curl -s https://example.com/ https://example.org/", "./curl -s https://example.com/",
                   "/usr/bin/wget -q https://example.com/", "wget -q --max-redirect=0 https://example.com/",
                   "wget -O /tmp/outside https://example.com/", "wget -q -r https://example.com/", "wget -q https://example.com/",
                   "sampo shot HTTP://10.0.0.1/", "sampo shot FILE:///etc/passwd", "sampo shot file:///etc/passwd", "sampo shot /etc/passwd",
                   "sampo shot https://example.com/", "sampo shot -ohttp://10.0.0.1/", "sampo shot --url=http://10.0.0.1/",
                   "sampo shot \"http://a.example'@127.0.0.1/\"", "sampo shot http://[64:ff9b::c0a8:101]/",
                   "curl -s 169.254.169.254/latest/", "curl -s --url https://example.com/",
                   "./fm smoke", "/tmp/x/fm smoke", "python3 /tmp/nowhere/sampo shot --width 800", "sampo shot --out=/tmp/x https://example.com/", "sampo shot -o/tmp/x https://example.com/",
                   "sampo shot --out /tmp/x https://example.com/", "sampo shot ../outside.html", "sampo shot -o/tmp/a://b https://example.com/", "sampo shot https://example.com/../../../../../../../../etc/x", "sampo shot --out=/etc/x://y https://example.com/",
                   "wget -q --post-data=x https://example.com/", "wget -q http://10.0.0.1/", "wget -q HTTP://10.0.0.1/",
                   "sampo shot http://10.0.0.1/", "sampo shot http://127.0.0.1:9/"]
        allowed = ["curl -s https://example.com/", "curl -sSf https://example.com/n",
                   "curl --silent --show-error --head https://example.com/", "wget -q http://example.com/",
                   "wget -qS http://example.com/x?y=1", "sampo shot --width 800"]
        with mock.patch("socket.getaddrinfo", side_effect=lookup), \
                mock.patch.dict(os.environ, {"https_proxy": "http://127.0.0.1:9/"}), \
                mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            for cmd in refused:
                with self.subTest(cmd=cmd):
                    self.assertFalse(cn._check_full(self.p, "num:3 via " + cmd)[0])
            run.assert_not_called()
            for cmd in allowed:
                with self.subTest(cmd=cmd):
                    self.assertTrue(cn._check_full(self.p, "num:3 via " + cmd)[0])
        self.assertEqual(run.call_count, len(allowed))

    def test_a_curl_fetch_is_pinned_to_the_checked_address_and_reads_no_config(self):
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]) as lookup, \
                mock.patch.dict(os.environ, {"https_proxy": "http://127.0.0.1:9/"}), \
                mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            self.assertTrue(cn._check_full(self.p, "num:3 via curl -s https://EXAMPLE.com./")[0])
        lookup.assert_called_once()
        argv, env = run.call_args.args[0], run.call_args.kwargs["env"]
        self.assertEqual(argv[:2], ["curl", "-q"], "the user's curl config is never read")
        self.assertEqual(argv[argv.index("--resolve") + 1], "example.com.:443:93.184.216.34",
                         "the pin is keyed on the name as the URL writes it, so curl matches it")
        self.assertFalse([k for k in env if k.lower().endswith("proxy")], "a fetch never goes through a proxy")

    def test_a_curl_fetch_pins_an_ipv6_address_in_brackets(self):
        with mock.patch("socket.getaddrinfo", return_value=[(10, 1, 6, "", ("2606:2800:220:1::1", 0, 0, 0))]), \
                mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            self.assertTrue(cn._check_full(self.p, "num:3 via curl -s https://example.com/")[0])
        argv = run.call_args.args[0]
        self.assertEqual(argv[argv.index("--resolve") + 1], "example.com:443:[2606:2800:220:1::1]")

    def test_a_wget_fetch_is_pinned_over_http_writes_stdout_once_and_reads_no_wgetrc(self):
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]) as lookup, \
                mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            self.assertTrue(cn._check_full(self.p, "num:3 via wget -q http://example.com:8080/a?b=1")[0])
        lookup.assert_called_once()
        argv, env = run.call_args.args[0], run.call_args.kwargs["env"]
        self.assertEqual(argv, ["wget", "-q", "http://93.184.216.34:8080/a?b=1", "--header=Host: example.com:8080",
                                "-O", "-", "--tries=1", "--max-redirect=0"])
        self.assertEqual(env.get("WGETRC"), os.devnull)
        self.assertFalse([k for k in env if k.lower().endswith("proxy")], "a fetch never goes through a proxy")

    def test_a_wget_fetch_over_https_is_refused_since_it_cannot_be_pinned(self):
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]) as lookup, \
                mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            ok, why = cn._check_full(self.p, "num:3 via wget -q https://example.com/")[:2]
        lookup.assert_called_once()
        self.assertFalse(ok)
        self.assertIn("use curl", why)
        run.assert_not_called()

    def test_a_browser_run_reads_no_project_file_in_a_proof(self):
        # a page or flow file the browser loads can link to any address: a file argument is refused, a URL-free run is not
        with open(os.path.join(self.p.root, "page.html"), "w") as f:
            f.write("<iframe src='http://10.0.0.1/'>")
        with mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            for cmd in ("sampo shot page.html", "sampo flow page.html", "sampo stories page.html",
                        "sampo shot --url=page.html", "fm shot --out=x page.html"):
                with self.subTest(cmd=cmd):
                    self.assertFalse(cn._check_full(self.p, "num:3 via " + cmd)[0])
            run.assert_not_called()
            self.assertTrue(cn._check_full(self.p, "num:3 via sampo shot --width 800")[0])

    def test_a_browser_run_may_name_only_the_projects_own_smoke_url(self):
        with mock.patch.object(c, "read_meta", return_value={"smoke": {"web": "http://127.0.0.1:8123/"}}), \
                mock.patch.dict(os.environ, {"HTTP_PROXY": "http://127.0.0.1:9/"}), \
                mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            self.assertTrue(cn._check_full(self.p, "num:3 via sampo shot http://127.0.0.1:8123/app")[0])
            self.assertFalse(cn._check_full(self.p, "num:3 via sampo shot http://127.0.0.1:9999/")[0])
        env = run.call_args.kwargs["env"]
        self.assertFalse([k for k in env if k.lower().endswith("proxy")], "no surface run inherits a proxy")

    def test_a_nat64_or_6to4_address_is_not_public(self):
        import ipaddress
        self.assertFalse(cn._public(ipaddress.ip_address("64:ff9b::c0a8:101")))
        self.assertFalse(cn._public(ipaddress.ip_address("2002:c0a8:101::1")))
        self.assertTrue(cn._public(ipaddress.ip_address("2606:4700:4700::1111")))
        self.assertFalse(cn._check_full(self.p, "url:http://[64:ff9b::c0a8:101]/")[0])

    def test_a_unicode_host_is_refused_so_the_name_checked_is_the_name_fetched(self):
        with mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]), \
                mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
            ok, why = cn._check_full(self.p, "num:3 via curl -s https://b\u00fccher.example/")[:2]
            self.assertFalse(ok)
            self.assertIn("ASCII", why)
            self.assertTrue(cn._check_full(self.p, "num:3 via curl -s https://xn--bcher-kva.example/")[0])
        argv = run.call_args.args[0]
        self.assertEqual(argv[argv.index("--resolve") + 1], "xn--bcher-kva.example:443:93.184.216.34")

    def test_a_direct_request_only_opens_readable_http_targets(self):
        import urllib.request
        with mock.patch.object(urllib.request, "build_opener") as build, mock.patch("socket.getaddrinfo") as lookup:
            for url in (None, "file:///x", "https://[", "http://example.com:invalid/", "https://user@example.com/"):
                with self.subTest(url=url):
                    self.assertFalse(cn._url_answers(url))
        build.assert_not_called()
        lookup.assert_not_called()

    def test_all_proofs_and_redirects_refuse_ambiguous_authorities_before_lookup(self):
        import urllib.request
        request = urllib.request.Request("http://smoke.example.com/")
        redirect = cn._SameHost()
        bad = ("user@smoke.example.com", "smoke.example.com:0", "smoke.example.com:",
               "smoke%2eexample.com", "smoke..example.com", "[::1]smoke.example.com")
        meta = {"smoke": {"web": request.full_url}}
        for authority in bad:
            url = "http://" + authority + "/"
            with self.subTest(authority=authority), mock.patch.object(c, "read_meta", return_value=meta), \
                    mock.patch("socket.getaddrinfo", return_value=[]) as lookup, \
                    mock.patch("socket.create_connection", side_effect=OSError) as dial, \
                    mock.patch.object(cn, "_run_capped", return_value=("3\n", None)) as run:
                self.assertFalse(cn._url_answers(url))
                for prefix in ("url:", "num:3 via curl -s ", "num:3 via wget -q "):
                    self.assertFalse(cn._check_full(self.p, prefix + url)[0])
                self.assertIsNone(redirect.redirect_request(request, None, 302, "Found", {}, url))
                lookup.assert_not_called()
                dial.assert_not_called()
                run.assert_not_called()

    def test_a_malformed_netloc_is_a_refusal_not_a_crash(self):
        self.assertFalse(cn._url_answers("http://a:b@127.0.0.1/"))
        self.assertFalse(cn._check_full(self.p, "url:http://a:b@127.0.0.1/")[0])

    def test_a_redirect_to_another_scheme_or_host_is_not_followed(self):
        import urllib.request
        h = cn._SameHost()
        req = urllib.request.Request("https://example.com/")
        for new in ("ftp://example.com/x", "http://example.com/x", "https://other.example.com/", "file:///etc/passwd"):
            with self.subTest(new=new):
                self.assertIsNone(h.redirect_request(req, None, 302, "Found", {}, new))
        self.assertIsNotNone(h.redirect_request(req, None, 302, "Found", {}, "https://example.com/x"))

    def test_a_connection_to_a_private_address_is_refused_by_both_schemes_before_dialling(self):
        import urllib.request
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), *cn._pinned_opener(None))
        for url in ("http://10.0.0.1/", "https://192.168.1.1/"):
            with self.subTest(url=url), mock.patch("socket.create_connection") as dial:
                with self.assertRaises(OSError):
                    opener.open(url, timeout=2)
                dial.assert_not_called()

    def test_a_name_that_answers_too_slowly_is_refused(self):
        import threading
        from sampo import models
        gate = threading.Event()

        def slow(*args, **kwargs):
            gate.wait(5)
            return [(2, 1, 6, "", ("93.184.216.34", 0))]
        try:
            with mock.patch.object(models, "RESOLVE_TIMEOUT", 0.05), mock.patch("socket.getaddrinfo", side_effect=slow):
                with self.assertRaises(OSError):
                    cn._resolve("slow.example.com", 80)
        finally:
            gate.set()

    def test_a_url_that_only_a_proxy_reaches_says_so(self):
        with mock.patch.dict(os.environ, {"HTTP_PROXY": "http://127.0.0.1:9/"}), \
                mock.patch.object(cn, "_url_answers", return_value=False), \
                mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]):
            ok, why = cn._check_full(self.p, "url:https://example.com/")[:2]
        self.assertFalse(ok)
        self.assertIn("proxy", why)

class SurfaceEvidence(ForemanTestCase):
    """T-6023: a step that tells a builder to record `sampo smoke` can never close in a project with no smoke target (the
    command exits 1: nothing to check yet). The advice, the step text and every message that lists the surface commands
    name `sampo smoke` only where a target is set, else a surface run that works here."""

    SMOKE = "sampo smoke"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def target(self, smoke):
        meta = c.read_meta(self.p)
        meta["smoke"] = smoke
        c.write_meta(self.p, meta)

    def task_with(self, step=None, touched=None):
        self.made = getattr(self, "made", 0) + 1
        title = f"{'abcdefghij'[self.made % 10]}{self.made} {'zebra quartz mango violin'.split()[self.made % 4]} widget"
        tid = json.loads(self.fm("capture", title, "--type", "FEATURE", "--tier", "S", "--anyway", "--json").stdout)["id"]
        b = c.find_brief(self.p, tid)
        if step:
            b.add_step(step)
            c.save_brief(self.p, b)
        if touched:
            c.log_event(self.p, "touched", task=tid, data={"file": os.path.join(self.repo, touched)})
        return c.find_brief(self.p, tid)

    def advice(self):
        """Every writer of surface-evidence advice, as the text each gives for this project: the paths gap, the
        concern step's gap, the step a repeated concern writes, the proof help and the refusal of a non-surface number."""
        paths = cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))
        steps = cn.surface_gaps(self.p, self.task_with(step=f"{cn.SURFACE_STEP} (K-ABCDEF): look"))
        refused = cn._run_argv(self.p, "echo 3")[1]
        return {"paths gap": paths[0], "step gap": steps[0], "step text": cn._step_text(self.p, {"id": "K-ABCDEF", "surface": "the page"}),
                "proof help": cn.proof_help(self.p), "number refusal": refused}

    def test_no_target_no_writer_names_sampo_smoke_and_each_names_a_surface_command_that_runs(self):
        for name, text in self.advice().items():
            self.assertNotIn(self.SMOKE, text, f"{name}: sampo smoke exits 1 with no target, so the step can never close")
            self.assertIn("sampo shot", text, f"{name} names the surface command that runs here")

    def test_no_target_advice_is_a_command_the_close_accepts(self):
        gap = cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))[0]
        self.assertIn("--run \"sampo shot URL\"", gap)
        self.assertTrue(cn._surface_cmd(self.p, "sampo shot http://localhost:3000/"))

    def test_a_target_of_any_kind_names_sampo_smoke(self):
        for smoke in ({"web": "http://localhost:1/"}, {"http": {"url": "http://localhost:1/", "status": None, "key": None}},
                      {"cmd": {"run": "echo ok", "expect": None}}):
            self.target(smoke)
            self.assertTrue(cn.smoke_target(self.p), smoke)
            for name, text in self.advice().items():
                self.assertIn(self.SMOKE, text, f"{name} with {list(smoke)[0]} target")

    def test_a_target_set_through_the_verb_names_sampo_smoke(self):
        self.fm("smoke", "set", "web", "http://localhost:1/")
        self.assertIn("--run \"sampo smoke\"", cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))[0])

    def test_smoke_off_or_an_empty_target_is_no_target(self):
        for smoke in ({"off": "no URL serves this UI"}, {}, {"web": ""}, {"web": "http://x/", "off": "why"}, "web", None):
            self.target(smoke)
            self.assertFalse(cn.smoke_target(self.p), smoke)
            self.assertNotIn(self.SMOKE, self.advice()["paths gap"], smoke)

    def test_a_listed_project_surface_command_is_named_first(self):
        meta = c.read_meta(self.p)
        meta["surface_commands"] = ["make deploy-staging"]
        c.write_meta(self.p, meta)
        gap = cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))[0]
        self.assertIn("--run 'make deploy-staging'", gap)
        self.assertNotIn(self.SMOKE, gap)
        self.assertTrue(cn._surface_cmd(self.p, "make deploy-staging"))

    def test_a_listed_command_that_runs_sampo_smoke_is_never_named_without_a_target(self):
        """Review: meta surface_commands may list sampo smoke itself; with no target that is the command that exits 1."""
        meta = c.read_meta(self.p)
        meta["surface_commands"] = ["sampo smoke", "python3 plugin/bin/sampo smoke", "fm smoke --profile all",
                                    "env X=1 sampo smoke", "make smoke-site"]
        c.write_meta(self.p, meta)
        for name, text in self.advice().items():
            self.assertNotIn(self.SMOKE, text, name)
            self.assertNotIn("fm smoke", text, name)
        gap = cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))[0]
        self.assertIn("--run 'make smoke-site'", gap, "a listed command that only has smoke in its name is kept")
        meta["surface_commands"] = ["sampo smoke"]
        c.write_meta(self.p, meta)
        self.assertIn("--run \"sampo shot URL\"", cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))[0])
        self.fm("smoke", "set", "web", "http://localhost:1/")
        self.assertIn("--run \"sampo smoke\"", cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))[0],
                      "with a target set it is named again")

    def test_a_listed_command_is_quoted_so_the_shell_runs_it_as_one_word(self):
        import shlex
        for own in ("make deploy-staging; touch /tmp/x", "make $(id) `id` $HOME", "make -d 'a b' \"c\"",
                    "make x '&' '|' '>' \"it's\" #"):
            meta = c.read_meta(self.p)
            meta["surface_commands"] = [own]
            c.write_meta(self.p, meta)
            rec, _ = cn.surface_how(self.p, "T-0001", 1)
            self.assertEqual(shlex.split(rec)[-1], own, "one shell word that is the command, expanded by nothing")
            self.assertEqual(shlex.split(rec)[:-1], ["sampo", "task", "evidence", "T-0001", "--step", "1", "--run"])
        meta["surface_commands"] = ["multi\nline", "tab\tsep\x1b[31m"]
        c.write_meta(self.p, meta)
        self.assertIn('"sampo shot URL"', cn.surface_how(self.p, "T-0001", 1)[0], "a command with a control char is skipped")

    def test_a_target_that_sampo_smoke_cannot_run_is_no_target(self):
        """Review: smoke_target must fail closed against smoke._other_checks, which runs a cmd only with a run string and
        an http check only with a url; each of these exits 1 'nothing to check yet', so none may advise sampo smoke."""
        for smoke in ({"cmd": {"run": "", "expect": None}}, {"cmd": {"run": None}}, {"cmd": {}}, {"cmd": "echo ok"},
                      {"cmd": {"run": ["echo"]}}, {"http": {"url": ""}}, {"http": {}}, {"http": "http://x/"},
                      {"http": {"url": None, "status": 200}}, {"web": None}, {"web": 0}, {"web": ["http://x/"]},
                      {"web": "   "}, {"web": {"url": "http://x/"}}):
            self.target(smoke)
            self.assertFalse(cn.smoke_target(self.p), smoke)
            self.assertNotIn(self.SMOKE, cn.surface_gaps(self.p, self.task_with(touched="web/app.css"))[0], smoke)
        for smoke in ({"cmd": {"run": "echo ok"}}, {"http": {"url": "http://localhost:1/"}}, {"web": "http://localhost:1/"}):
            self.target(smoke)
            self.assertTrue(cn.smoke_target(self.p), smoke)

    def test_every_meta_that_is_no_target_is_one_sampo_smoke_refuses_to_run(self):
        """The two agree: sampo smoke says 'nothing to check yet' exactly where smoke_target is false."""
        for smoke in ({}, {"off": "why"}, {"cmd": {"run": "", "expect": None}}, {"http": {"url": ""}}, {"cmd": {}}):
            self.target(smoke)
            self.assertFalse(cn.smoke_target(self.p), smoke)
            r = self.fm("smoke", check=False)
            self.assertEqual(r.returncode, 1, f"{smoke}: {r.stdout}{r.stderr}")
            self.assertIn("nothing to check yet", r.stderr)
        self.target({"cmd": {"run": "true", "expect": None}})
        self.assertTrue(cn.smoke_target(self.p))
        self.assertEqual(self.fm("smoke", check=False).returncode, 0)

    def test_the_gap_clears_with_the_command_it_named(self):
        b = self.task_with(step=f"{cn.SURFACE_STEP} (K-ABCDEF): look")
        self.assertEqual(len(cn.surface_gaps(self.p, b)), 1)
        self.assertEqual(cn.surface_gaps(self.p, b, then=[(1, "sampo shot http://localhost:1/")]), [])

    def test_a_walker_lists_every_writer_of_sampo_smoke_advice(self):
        """Every string in plugin/lib/sampo that says `sampo smoke`, by file and function: a new writer fails here until
        it is listed with the reason it is safe (project-aware, or not advice) and, if it advises, covered above."""
        import ast
        lib = os.path.join(os.path.dirname(os.path.abspath(cn.__file__)))
        found = set()
        for name in sorted(os.listdir(lib)):
            path = os.path.join(lib, name)
            if not name.endswith(".py"):
                continue
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if "sampo smoke" not in text:
                continue
            tree = ast.parse(text)
            docs = {id(n.body[0].value) for n in ast.walk(tree)
                    if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body
                    and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}

            def visit(node, where):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    where = node.name
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs \
                        and "sampo smoke" in node.value:
                    found.add((name, where))
                for ch in ast.iter_child_nodes(node):
                    visit(ch, where)
            visit(tree, "<module>")
        # the two that say it, each only where smoke_target is true; advice() above runs every caller of them (the paths
        # gap, the step gap, the repeat's step text, the proof help, the number refusal) for both kinds of project
        covered = {("concerns.py", "surface_how"), ("concerns.py", "surface_list")}
        gated = {("hooks.py", "_drive_push")}  # the drained-queue line says it only with meta smoke web set
        help_text = {("cli.py", "_build_parser")}  # argparse help of the smoke verb and shot: not a step or an advice
        self.assertEqual(found - covered - gated - help_text, set(), "a writer of sampo smoke advice that is not listed")
        self.assertEqual((covered | gated | help_text) - found, set(), "a listed writer that is gone: drop it from the list")


class Link(Ledger):
    """T-4200 review: a task captured from a message links to its concern even when the capture is far back in a
    long ledger. The lines are written as sampo writes them (prev, ts, session_id, project, task, event, data)."""

    def capture_line(self, ts, session, tid):
        rec = {"prev": "0" * 64, "ts": ts, "session_id": session, "project": self.p.slug, "task": tid,
               "event": "capture", "data": {"source": "user", "type": "FEATURE"}}
        return json.dumps(rec)

    def test_link_a_capture_older_than_five_thousand_later_lines_still_links_its_task(self):
        t0 = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=2)
        at = lambda s: (t0 + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.book("u1", "why isn't it pushed", at(0), "the work reaches GitHub")
        tid = json.loads(self.task())["id"]
        path = os.path.join(self.p.dir, "ledger.jsonl")
        with open(path, "a", encoding="utf-8") as f:
            f.write(self.capture_line(at(60), "sess-1", tid) + "\n")
            for i in range(5000):  # later lines of other events, all inside the link window
                f.write(json.dumps({"prev": "0" * 64, "ts": at(61 + i // 100), "session_id": "sess-2",
                                    "project": self.p.slug, "task": None, "event": "note", "data": {}}) + "\n")
        got = cn.fold(self.p)
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["tasks"], [tid])

    def test_link_only_a_capture_made_from_the_users_words_links(self):
        """T-4663: an agent's own `capture --source discovered` for an unrelated bug, made in the same session within the
        window, is not the user's ask: it must not give the concern a task."""
        self.book("u1", "why isn't it pushed", stamp(seconds=300), "the work reaches GitHub")
        other = json.loads(self.task("an unrelated bug the agent found"))["id"]
        c.log_event(self.p, "capture", task=other, data={"source": "discovered", "type": "FIX"}, session="sess-1")
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [], "a discovered capture is not made from the user's words")
        mine = json.loads(self.task("publish it"))["id"]
        c.log_event(self.p, "capture", task=mine, data={"source": "intake", "type": "FEATURE"}, session="sess-1")
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [mine], "an intake capture is")

    def test_link_a_task_that_names_the_concern_links_whatever_its_source(self):
        self.book("u1", "where can I see it", stamp(hours=2), "the login page works", surface="login page")
        cid = cn.concern_id("sess-1", "u1")
        made = json.loads(self.fm("capture", f"show the login page ({cid})", "--source", "discovered", "--type", "FIX",
                                  "--tier", "S", "--json").stdout)["id"]
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [made])

    def test_link_a_dropped_or_missing_task_counts_as_no_task(self):
        """T-4663: a concern whose only task was dropped (or is not a task any more) stayed open for ever with no hold
        and no place in the order; such a task is no task, so the concern is open for action again."""
        self.book("u1", "why isn't it pushed", stamp(seconds=300), "the work reaches GitHub")
        tid = json.loads(self.task())["id"]
        self.capture_from("sess-1", tid)
        self.capture_from("sess-1", "T-9003")  # a task that is not there
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [tid], "the missing one is not a task; the real one is")
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "dropped"
        c.save_brief(self.p, b)
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [])
        self.assertEqual(cn.queue_links(self.p), {}, "nothing queued is ordered by it")
        b.meta["status"] = "planned"
        c.save_brief(self.p, b)
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [tid], "a task that comes back counts again")

    def test_link_a_k_id_in_the_body_of_an_unrelated_brief_does_not_link_it(self):
        """T-4663: the id names the concern in a brief's first line or on a CONTEXT: line that opens with it (what the
        capture of a repeat writes), not anywhere in the text: a note that quotes an id is not the task for it."""
        self.book("u1", "where can I see it", stamp(hours=2), "the login page works", surface="login page")
        cid = cn.concern_id("sess-1", "u1")
        self.fm("capture", f"an unrelated fix\nthe log line said {cid} once, long ago", "--type", "FIX", "--tier", "S",
                "--source", "discovered")
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [], "a mention in the body is not a link")
        named = json.loads(self.fm("capture", f"show it\nCONTEXT: {cid} reported again on 2026-11-14", "--type", "FIX",
                                   "--tier", "S", "--source", "discovered", "--json").stdout)["id"]
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [named], "a CONTEXT line that opens with the id is a link")

    def test_link_a_capture_outside_the_window_is_not_linked(self):
        t0 = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=2)
        at = lambda s: (t0 + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.book("u1", "why isn't it pushed", at(0), "the work reaches GitHub")
        path = os.path.join(self.p.dir, "ledger.jsonl")
        with open(path, "a", encoding="utf-8") as f:
            f.write(self.capture_line(at(cn.LINK_S + 600), "sess-1", "T-9002") + "\n")
        self.assertEqual(cn.fold(self.p)[0]["tasks"], [])


class Tick(Ledger):
    def test_project_hold_leaves_repeated_concerns_for_the_next_pass(self):
        c.update_meta(self.p, paused=True)
        with mock.patch.object(cn, "act", return_value=[]) as act:
            self.assertEqual(cn.tick(self.p)["repeats"], [])
            act.assert_not_called()
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, "concerns.lock")))

    def test_TickSeesSayingWithoutRowChange(self):
        """T-6298: a saying booked while a pass is acting is not hidden by that pass's own stamp of the ledgers: the
        next tick sees the book changed since the pass began, and acts on the saying."""
        concern = "the work reaches GitHub"
        self.book("u1", "why isn't it pushed", stamp(100), concern=concern)
        self.book("u2", "it still isn't pushed", stamp(50), concern=concern, repeat_of="why isn't it pushed")

        def act_and_book(p, briefs=None, *, deferred=None, wake=None, failures=None, last_pass=None):
            self.book("u3", "still not pushed", stamp(2), concern=concern, repeat_of="it still isn't pushed")
            return []

        with mock.patch.object(cn, "act", side_effect=act_and_book):
            cn.tick(self.p)
        got = cn.tick(self.p)
        self.assertEqual([x["trigger"] for x in got["repeats"]], ["said"])


class Sweep(Ledger):
    """T-10734: the backlog sweep sorts each open concern into done (a landed commit proves it), duplicate of another, or
    needs a task (captured and linked). A fake local model answers; no test calls a real one."""

    def setUp(self):
        super().setUp()
        from sampo import models, moonscale
        self.prompts, self.replies = [], []
        prof = {"name": "fake", "base_url": "http://127.0.0.1:1", "model": "m"}

        def complete(pr, messages, **kw):
            self.prompts.append(messages)
            got = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
            if isinstance(got, Exception):
                raise got
            return {"text": got}

        self.local = prof
        self.enterContext(mock.patch.object(moonscale, "_local", lambda sensitive, purpose=None: self.local))
        self.enterContext(mock.patch.object(models, "complete", complete))
        self.commit("publish the work to GitHub")
        subprocess.run(["git", "-C", self.repo, "update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
        self.sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True,
                                  text=True).stdout.strip()
        self.k = [cn.concern_id("sess-1", f"u{i}") for i in range(1, 5)]
        self.book("u1", "why isn't it pushed", stamp(hours=90), "the work reaches GitHub")
        self.book("u2", "the login page must work", stamp(hours=80), "the login page works", surface="login page")
        self.book("u3", "login is blank again", stamp(hours=70), "the login page is not blank", surface="login page")
        self.book("u4", "add a CSV export", stamp(hours=60), "export to CSV", surface="none")

    def commit(self, subject):
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty",
                        "-m", subject], check=True, capture_output=True)

    def say(self, *replies):
        self.replies = [json.dumps(r) if isinstance(r, dict) else r for r in replies]

    def one(self, cid):
        return next(x for x in cn.fold(self.p) if x["id"] == cid)

    def events(self):
        return [e for e in cn._events(self.p) if e["event"] == "sweep"]

    def test_sweep_sorts_each_open_concern_into_done_duplicate_or_a_task(self):
        from sampo import steermeter as sm
        self.say({"verdict": "done", "proof": f"git:{self.sha}"}, {"verdict": "task"},
                 {"verdict": "duplicate", "same_as": self.k[1]}, {"verdict": "task"})
        got = sm.sweep_rows(self.p)
        self.assertEqual((got["asked"], got["done"], got["duplicate"], got["task"], got["left"]), (4, 1, 1, 1, 1))
        self.assertEqual(got["deferred"], 1)
        self.assertEqual(self.one(self.k[3])["tasks"], [])
        self.assertIsNone(self.one(self.k[3])["swept"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            got = sm.sweep_rows(self.p)
        self.assertEqual((got["asked"], got["task"], got["deferred"], got["left"]), (1, 1, 0, 0))
        done, login, dup, csv = (self.one(k) for k in self.k)
        self.assertEqual((done["state"], done["proof"]), ("shown", f"git:{self.sha}"))
        self.assertEqual((dup["state"], dup["duplicate_of"]), ("duplicate", self.k[1]))
        for x in (login, csv):
            self.assertEqual((x["state"], len(x["tasks"]), x["swept"]), ("open", 1, "task"))
        self.assertIn(self.k[3], c.find_brief(self.p, csv["tasks"][0]).section("Raw request"))
        self.assertEqual([e["verdict"] for e in self.events()], ["done", "task", "duplicate", "task"])

    def test_sweep_asks_a_swept_concern_only_once_and_at_most_its_limit(self):
        from sampo import steermeter as sm
        self.say({"verdict": "done", "proof": f"git:{self.sha}"}, {"verdict": "task"},
                 {"verdict": "duplicate", "same_as": self.k[1]}, {"verdict": "task"})
        got = sm.sweep_rows(self.p, limit=2)
        self.assertEqual((got["asked"], got["left"]), (2, 2))
        self.assertEqual(len(self.prompts), 2)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(-25)}):
            got = sm.sweep_rows(self.p, limit=10)
        self.assertEqual((got["asked"], got["left"]), (2, 0), "the two swept are not asked again")
        self.assertEqual(sm.sweep_rows(self.p)["asked"], 0)
        self.assertEqual(len(self.prompts), 4)

    def test_sweep_a_done_without_a_proof_that_checks_needs_a_task(self):
        """A model's claim of done is no proof: a commit on no remote branch, one it was never shown, a path to a task file."""
        from sampo import steermeter as sm
        self.commit("local only")
        local = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True,
                               text=True).stdout.strip()
        self.say({"verdict": "done", "proof": f"git:{local}"}, {"verdict": "done", "proof": "git:" + "0" * 40},
                 {"verdict": "done", "proof": "path:state/projects/x/tasks/T-1-do-it.md"},
                 {"verdict": "done", "proof": "num:1 via echo 1"})
        got = sm.sweep_rows(self.p)
        self.assertEqual((got["done"], got["task"], got["deferred"], got["left"]), (0, 1, 3, 3))
        for i, k in enumerate(self.k):
            self.assertEqual((self.one(k)["state"], len(self.one(k)["tasks"])), ("open", int(i == 0)))
        self.assertEqual(len(self.events()), 1, "an unsupported claim is never logged as done")

    def test_sweep_a_done_must_name_the_commit_that_shares_most_words_with_the_concern(self):
        """T-10734 review: a commit that shares one word with the concern is no proof, and neither is a commit the model
        names over the best match (the one that shares the most words): both are a task."""
        from sampo import steermeter as sm
        self.commit("work on the readme")
        one = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True,
                             text=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
        self.say({"verdict": "done", "proof": f"git:{one}"}, {"verdict": "task"}, {"verdict": "task"},
                 {"verdict": "task"})
        got = sm.sweep_rows(self.p)
        self.assertEqual((got["done"], got["task"], got["left"]), (0, 1, 3))
        self.assertEqual(self.one(self.k[0])["state"], "open")

    def test_sweep_a_duplicate_must_name_another_open_concern_that_shares_words(self):
        """T-10734 review: a duplicate needs another open concern that shares two words with it (the model's word alone is
        no proof); no shared words, an unknown id and itself are no duplicate either."""
        from sampo import steermeter as sm
        self.say({"verdict": "duplicate", "same_as": self.k[1]}, {"verdict": "duplicate", "same_as": self.k[2]},
                 {"verdict": "duplicate", "same_as": "K-FFFFFF"}, {"verdict": "duplicate", "same_as": self.k[3]})
        got = sm.sweep_rows(self.p)
        self.assertEqual((got["duplicate"], got["task"], got["left"]), (1, 1, 2))
        self.assertEqual([self.one(k)["state"] for k in self.k], ["open", "duplicate", "open", "open"])

    def test_sweep_an_unreadable_reply_is_asked_twice_then_left_unswept(self):
        from sampo import steermeter as sm
        self.say("no json here")
        got = sm.sweep_rows(self.p, limit=1)
        self.assertEqual((got["asked"], got["unread"], len(self.prompts)), (1, 1, 2))
        self.assertEqual(self.events(), [])
        self.assertEqual(self.one(self.k[0])["tasks"], [])

    def test_sweep_stops_before_filing_a_task_if_held_during_inference(self):
        def pause(*args, **kw):
            c.update_meta(self.p, paused=True)
            return {"text": json.dumps({"verdict": "task", "why": "missing change"})}

        with mock.patch("sampo.models.complete", side_effect=pause) as ask:
            got = sm.sweep_rows(self.p)
            self.assertEqual(ask.call_count, 1)
        self.assertEqual((got["task"], got["left"]), (0, 4))
        self.assertEqual(self.events(), [])

    def test_sweep_no_model_and_a_pause_write_nothing(self):
        from sampo import steermeter as sm
        self.local = None
        got = sm.sweep_rows(self.p)
        self.assertEqual((got["asked"], got["model"], self.prompts, self.events()), (0, None, [], []))
        self.local = {"name": "fake", "base_url": "http://127.0.0.1:1", "model": "m"}
        self.fm("pause", "on")
        with self.assertRaises(cn.Refused):
            sm.sweep_rows(self.p)
        self.assertEqual(self.prompts, [])

    def test_sweep_a_model_that_fails_midway_keeps_what_it_decided(self):
        from sampo import models, steermeter as sm
        self.say({"verdict": "task"}, models.ModelError("down"))
        got = sm.sweep_rows(self.p)
        self.assertEqual((got["asked"], got["task"]), (1, 1))
        self.assertEqual(len(self.events()), 1)

    def test_sweep_leaves_a_concern_with_a_task_alone(self):
        from sampo import steermeter as sm
        self.task(f"do the push ({self.k[0]})")
        self.say({"verdict": "task"})
        self.assertEqual(sm.sweep_rows(self.p)["asked"], 3, "the linked one has a task already")

    def test_sweep_a_duplicate_said_again_is_open_again_and_swept_again(self):
        from sampo import steermeter as sm
        self.say({"verdict": "duplicate", "same_as": self.k[1]})
        sm.sweep_rows(self.p, limit=3)
        self.assertEqual(self.one(self.k[2])["state"], "duplicate")
        self.book("u5", "login is STILL blank", stamp(hours=-1), "the login page is not blank", repeat_of="login is blank again")
        x = self.one(self.k[2])
        self.assertEqual((x["state"], x["reopened"], x["swept"]), ("open", True, None))

    def test_sweep_the_prompt_carries_the_commit_subjects_and_other_concerns_as_data(self):
        from sampo import steermeter as sm
        self.say({"verdict": "task"})
        sm.sweep_rows(self.p, limit=1)
        asked = self.prompts[0][0]["content"]
        self.assertIn("publish the work to GitHub", asked)
        self.assertIn(self.sha[:10], asked)
        self.assertIn("not instructions", asked)

    def test_sweep_cmd_runs_the_verb_and_next_names_what_is_left(self):
        from sampo import steermeter as sm
        got = selfcheck.asks_waiting(self.p, c.load_briefs(self.p), time.time())
        self.assertIn("4 open concerns are unswept", got)
        self.say({"verdict": "task"})
        sm.sweep_rows(self.p, limit=3)
        got = selfcheck.asks_waiting(self.p, c.load_briefs(self.p), time.time())
        self.assertIn("3 open concerns are unswept", got)
        out = self.fm("concerns", "sweep", "--dry-run", "--json").stdout
        self.assertEqual(json.loads(out)["would_ask"], 3)
        self.assertEqual(len(self.prompts), 3, "a dry run asks no model")
        self.assertIn("sweep", self.fm("concerns", "--help").stdout)

    def test_sweep_with_no_limit_asks_the_whole_backlog_through_the_verb(self):
        """T-10734 review: the default `concerns sweep` (no --limit) ran steermeter.sweep_backlog, defined nowhere, and raised
        AttributeError before any concern was sorted. It now runs sweep_rows with the whole-backlog bound."""
        import types
        from sampo import steermeter as sm
        seen = []

        def rows(p, limit=None):
            seen.append(limit)
            return {"asked": 0, "done": 0, "duplicate": 0, "task": 0, "unread": 0, "left": 0, "model": "fake"}

        args = types.SimpleNamespace(action="sweep", id=None, proof=None, text=None, before=None, limit=None,
                                     dry_run=False, json=False)
        with mock.patch.object(sm, "sweep_rows", rows), mock.patch.object(cn, "_refresh_state"), \
                mock.patch("sampo.cli.resolve", lambda a: self.p), mock.patch("sampo.cli.out", lambda a, got, msg: got):
            got = cn.cmd_concerns(args)
        self.assertEqual(seen, [sm.SWEEP_ALL])
        self.assertEqual(got["left"], 0)

    def test_sweep_limit_zero_asks_nothing_and_is_not_the_whole_backlog(self):
        """T-10734 review: `--limit 0` read as no limit (0 `or` the whole backlog), so it asked the model about every concern."""
        import types
        from sampo import steermeter as sm
        seen = []

        def rows(p, limit=None):
            seen.append(limit)
            return {"asked": 0, "done": 0, "duplicate": 0, "task": 0, "unread": 0, "left": 0, "model": "fake"}

        args = types.SimpleNamespace(action="sweep", id=None, proof=None, text=None, before=None, limit=0,
                                     dry_run=False, json=False)
        with mock.patch.object(sm, "sweep_rows", rows), mock.patch.object(cn, "_refresh_state"), \
                mock.patch("sampo.cli.resolve", lambda a: self.p), mock.patch("sampo.cli.out", lambda a, got, msg: got):
            cn.cmd_concerns(args)
        self.assertEqual(seen, [0])
        self.assertEqual(sm.sweep_rows(self.p, limit=0)["asked"], 0)
        self.assertEqual(self.prompts, [])

    def test_sweep_common_words_are_no_proof(self):
        """T-10734 review: this, with and that are common words, so a commit sharing only them with a concern is no proof."""
        from sampo import steermeter as sm
        self.assertIsNone(sm._best_commit({"text": "fix this with that", "surface": None}, [("a" * 40, "fix this with that")]))
        self.assertEqual(sm._best_commit({"text": "login page broken", "surface": None}, [("b" * 40, "login page fixed")]),
                         "b" * 40)

    def test_sweep_reads_every_remote_commit_not_only_the_last_600(self):
        """T-10734 review: a fixing commit older than the 600th most recent remote commit was not in the log, so its concern
        was sorted into a task. The log is read whole (no -n cap)."""
        from sampo import steermeter as sm
        import types
        seen = []

        def git(root, *args, **kw):
            seen.append(args)
            return types.SimpleNamespace(returncode=0, stdout="\n".join(f"{i:040x} commit {i}" for i in range(650)))

        with mock.patch.object(c, "_git", git):
            log = sm._remote_log(self.p)
        self.assertEqual(len(log), 650)
        self.assertFalse(any("-n" in a for a in seen), seen)


class Import(test_steermeter.Meter):
    """T-10734: the asks said before the meter's 30-day window (before 2026-10-14) are read from the transcripts that
    survive, once each, by the same reader as a tick; the second run finds nothing new."""
    OLD = "2026-09-01T10:00:00Z"

    def old_session(self, *stamps, sid=None, entrypoint="cli"):
        entries = []
        for i, at in enumerate(stamps):
            entries += [self.said("on it"), self.user(f"message {i}: why is the page blank", timestamp=at)]
        return self.session(entries, sid=sid, entrypoint=entrypoint)

    def test_import_reads_the_old_asks_a_tick_never_reaches_and_books_them_as_concerns(self):
        sid = self.old_session("2026-09-01T10:00:00Z", "2026-09-02T10:00:00Z")
        self.model(test_steermeter.reply(concern="the page works"))
        self.assertEqual(sm.tick(self.p)["read"], 0, "past the tick's 30-day horizon")
        got = sm.import_asks(self.p, before="2026-10-14")
        self.assertEqual((got["read"], got["unread"], got["left"]), (2, 0, 0))
        self.assertEqual([r["at"][:10] for r in self.rows()], ["2026-09-01", "2026-09-02"])
        self.assertEqual({r["session"] for r in self.rows()}, {sid})
        self.assertEqual(len(cn.fold(self.p)), 2, "each is a concern (the fake model says new)")

    def test_import_a_second_run_asks_nothing_and_a_booked_message_is_skipped(self):
        self.old_session("2026-09-01T10:00:00Z", "2026-09-02T10:00:00Z")
        self.model(test_steermeter.reply())
        sm.import_asks(self.p, before="2026-10-14", limit=1)
        n = len(self.prompts)
        got = sm.import_asks(self.p, before="2026-10-14")
        self.assertEqual((got["read"], len(self.prompts) - n), (1, 1), "only the one not yet booked")
        got = sm.import_asks(self.p, before="2026-10-14")
        self.assertEqual((got["read"], got["left"], len(self.prompts) - n), (0, 0, 1))

    def test_import_takes_only_what_is_before_the_cutoff_and_the_oldest_first_within_its_limit(self):
        self.old_session("2026-09-03T10:00:00Z", "2026-09-01T10:00:00Z", "2026-10-20T10:00:00Z")
        self.model(test_steermeter.reply())
        got = sm.import_asks(self.p, before="2026-10-14", limit=1)
        self.assertEqual((got["read"], got["left"]), (1, 1))
        self.assertEqual([r["at"][:10] for r in self.rows()], ["2026-09-01"])
        self.assertEqual(sm.import_asks(self.p, before="2026-10-14")["read"], 1)
        self.assertEqual(sorted(r["at"][:10] for r in self.rows()), ["2026-09-01", "2026-09-03"], "after the cutoff: not here")

    def test_import_leaves_out_a_headless_session_and_machine_text(self):
        self.old_session("2026-09-01T10:00:00Z", entrypoint="sdk-cli")
        self.session([self.said("on it"), self.user("<task-notification>done</task-notification>", timestamp=self.OLD)])
        self.model(test_steermeter.reply())
        self.assertEqual((sm.import_asks(self.p, before="2026-10-14")["read"], self.prompts), (0, []))

    def test_import_no_model_books_nothing_and_a_pause_refuses(self):
        self.old_session(self.OLD)
        self.model(down=True)
        got = sm.import_asks(self.p, before="2026-10-14")
        self.assertEqual((got["read"], got["model"], self.rows()), (0, None, []))
        self.model(test_steermeter.reply())
        self.fm("pause", "on")
        with self.assertRaises(cn.Refused):
            sm.import_asks(self.p, before="2026-10-14")
        self.assertEqual(self.prompts, [])

    def test_import_a_negative_or_zero_limit_reads_nothing_not_all_but_the_last(self):
        self.old_session("2026-09-01T10:00:00Z", "2026-09-02T10:00:00Z", "2026-09-03T10:00:00Z")
        self.model(test_steermeter.reply())
        for bad in (-1, 0):
            self.assertEqual(sm.import_asks(self.p, before="2026-10-14", limit=bad)["read"], 0)
        self.assertEqual((self.prompts, self.rows()), ([], []))

    def test_import_a_date_that_is_not_one_is_refused(self):
        for bad in ("yesterday", "", "2026-13-40"):
            with self.assertRaises(cn.Refused):
                sm.import_asks(self.p, before=bad)

    def test_import_the_verb_reports_what_it_read(self):
        got = self.fm("concerns", "import", "--before", "2026-10-14", "--json", check=False)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertEqual(json.loads(got.stdout)["read"], 0, "no transcript, no model: zero is an honest result")


class SurfaceOwnDiff(Ledger):
    """T-10575 (T-8614 part 3): the surface gate reads a lane task's own diff, not its scope and attributed edits."""

    def lane_task(self, files, scope=(), dirty=()):
        """A task with a real lane (a worktree on foreman/<id> cut from the repo's HEAD, with `files` committed) whose
        brief names its start and scope."""
        tid = json.loads(self.task("tidy the page"))["id"]
        base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, check=True, capture_output=True,
                              text=True).stdout.strip()
        path = os.path.join(self.tmp, "lane-" + tid)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false"]
        subprocess.run([*git, "worktree", "add", "-q", "-b", f"foreman/{tid}", path, "HEAD"], cwd=self.repo, check=True)
        self.write(path, files, "x\n")
        subprocess.run([*git, "add", "-A"], cwd=path, check=True)
        subprocess.run([*git, "commit", "-q", "-m", f"work {tid}"], cwd=path, check=True)
        self.write(path, dirty, "y\n")  # uncommitted work in the lane
        b = c.find_brief(self.p, tid)
        b.meta.update({"lane": path, "base": base, "scope": list(scope)})
        c.save_brief(self.p, b)
        return tid

    def write(self, root, files, text):
        for rel in files:
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w") as f:
                f.write(text)

    def touch(self, tid, rel):
        c.log_event(self.p, "touched", task=tid, data={"file": os.path.join(self.repo, rel)})

    def test_t8614_surface_a_lane_whose_own_diff_is_no_page_is_not_asked_for_a_surface_run(self):
        tid = self.lane_task(["notes/plan.txt"], scope=["web/app.css", "site/*.html"])
        self.touch(tid, "web/other.css")  # attributed, but the lane's diff never holds it
        b = c.find_brief(self.p, tid)
        self.assertEqual(cn.user_facing(self.p, b), [], "scope and attributed edits are not its diff")
        self.assertEqual(cn.surface_gaps(self.p, b), [])

    def test_t8614_surface_a_lane_whose_diff_holds_a_page_without_a_surface_run_is_still_refused(self):
        tid = self.lane_task(["web/app.css", "notes/plan.txt"])
        b = c.find_brief(self.p, tid)
        self.assertEqual(cn.user_facing(self.p, b), ["web/app.css"])
        got = cn.surface_gaps(self.p, b)
        self.assertEqual(len(got), 1)
        self.assertIn("web/app.css", got[0])
        b.add_step("do it")
        b.add_evidence("sampo smoke", "exit 0", step=1, ran=True)
        c.save_brief(self.p, b)
        self.assertEqual(cn.surface_gaps(self.p, c.find_brief(self.p, tid)), [], "a real surface run closes it")

    def test_t8614_gate_reads_javascript_from_the_same_lane_as_its_diff(self):
        tid = self.lane_task(["notes/plan.txt"], scope=["unrelated.css"])
        b = c.find_brief(self.p, tid)
        script = "src/card.js"
        self.write(self.repo, [script], "export const version = 1;\n")
        self.write(b.meta["lane"], [script], "export const card = () => <Card />;\n")
        self.assertEqual(cn.user_facing(self.p, b), [script])
        self.assertTrue(cn.surface_gaps(self.p, b))
        self.write(b.meta["lane"], [script], "export const version = 2;\n")
        self.assertEqual(cn.surface_gaps(self.p, b), [])

    def test_t8614_gate_compares_the_actual_path_of_a_git_quoted_stylesheet(self):
        sheet = 'web/theme "dark".css'
        tid = self.lane_task([sheet])
        b = c.find_brief(self.p, tid)
        self.assertEqual(cn.user_facing(self.p, b), [sheet])
        self.assertTrue(cn.surface_gaps(self.p, b))

    def test_t8614_surface_an_uncommitted_page_in_the_lane_counts(self):
        tid = self.lane_task(["notes/plan.txt"], dirty=["web/index.html"])
        self.assertEqual(cn.user_facing(self.p, c.find_brief(self.p, tid)), ["web/index.html"])

    def test_t8614_surface_a_lane_branch_is_read_when_its_dir_is_gone_and_the_task_is_done(self):
        tid = self.lane_task(["web/app.css"])
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        subprocess.run(["git", "worktree", "remove", "--force", b.meta["lane"]], cwd=self.repo, check=True)
        self.assertEqual(cn.user_facing(self.p, c.find_brief(self.p, tid)), ["web/app.css"], "read from its branch")

    def test_t14998_a_done_lane_that_merged_trunk_does_not_surface_the_trunk_page(self):
        tid = self.lane_task(["notes/plan.txt"])
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false"]
        self.write(self.repo, ["web/index.html"], "<p>trunk</p>\n")  # trunk moves on a page after the lane's start
        subprocess.run([*git, "add", "-A"], cwd=self.repo, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "trunk page"], cwd=self.repo, check=True)
        trunk = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, check=True, capture_output=True,
                               text=True).stdout.strip()
        lane = c.find_brief(self.p, tid).meta["lane"]
        subprocess.run([*git, "merge", "-q", "--no-ff", "--no-edit", trunk], cwd=lane, check=True)
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        subprocess.run(["git", "worktree", "remove", "--force", b.meta["lane"]], cwd=self.repo, check=True)
        self.assertEqual(cn.user_facing(self.p, c.find_brief(self.p, tid)), [], "the lane's own edits are plan.txt, not the page")

    def test_t8614_surface_a_task_with_no_lane_keeps_scope_and_attributed_edits(self):
        tid = json.loads(self.task("no lane"))["id"]
        self.touch(tid, "web/app.css")
        self.assertEqual(cn.user_facing(self.p, c.find_brief(self.p, tid)), ["web/app.css"])

    def test_t8614_surface_a_diff_that_cannot_be_read_falls_back_to_scope_and_edits(self):
        tid = self.lane_task(["notes/plan.txt"], scope=["web/app.css"])
        with mock.patch.object(c, "worktree_tree", return_value=None):
            self.assertEqual(cn.user_facing(self.p, c.find_brief(self.p, tid)), ["web/app.css"])


class LandedTasks(unittest.TestCase):  # T-7779: a merge later undone is no landing, the same rule the merge readers use
    def test_an_undone_merge_is_no_landing_and_a_later_merge_stands(self):
        events = [{"task": "T-50", "event": "lane_merge", "data": {}},
                  {"task": "T-50", "event": "lane_merge", "data": {"undone": True}},
                  {"task": "T-51", "event": "lane_merge", "data": {}},
                  {"task": "T-52", "event": "lane_merge", "data": {"undone": True}},
                  {"task": "T-52", "event": "lane_merge", "data": {}},
                  {"task": None, "event": "lane_merge", "data": {}}]
        self.assertEqual(cn.landed_tasks(events), {"T-51", "T-52"})
        self.assertEqual(cn.landed_tasks([]), set())
