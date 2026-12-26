"""T-3542: fm ui --json keeps its JSON while its inputs stand still. The foreman-ui mod runs it on every 2 s poll a
tool call dirties; a rebuild costs ~0.7 s CPU, so a run whose project state, briefs and HEAD are unchanged prints the
stored view, and any of them moving rebuilds it."""
import fcntl
import json
import os
import shutil
import subprocess
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes
from sampo import watch

ON = {"FOREMAN_UI_CACHE_S": "60", "FOREMAN_NO_BACKGROUND": "1"}  # the suite runs with the cache off (helpers); these tests turn it on (no detached refresh)


class UiCache(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def hook_ms(self, *ms):
        """Hook timings in events.jsonl: the view's latency series shows them, and the cache key never reads them, so
        the series tells a rebuilt view from a kept one."""
        os.makedirs(c.state_dir(), exist_ok=True)
        with open(os.path.join(c.state_dir(), "events.jsonl"), "w") as f:
            f.writelines(json.dumps({"kind": "hook_ms", "event": "PreToolUse", "ms": m}) + "\n" for m in ms)

    def latency(self):
        return json.loads(self.fm("ui", "--json", env=ON).stdout)["latency"]

    def age(self):
        """Ages the kept view past FOREMAN_UI_CACHE_S (60 in ON): the next run builds it again."""
        path = os.path.join(self.p.dir, "cache", "ui.json")
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
        kept["at"] -= 61
        kept["done"] = kept.get("done", kept["at"] + 61) - 61  # T-13836: the age runs from the build's end
        c.write_atomic(path, json.dumps(kept))

    def test_the_age_runs_from_the_end_of_a_slow_build(self):
        # T-13836: an 8 s build under a 10 s age left its view 2 s to live, so busy moves rebuilt it back to back
        self.hook_ms(5)
        self.assertEqual(self.latency(), [5])
        path = os.path.join(self.p.dir, "cache", "ui.json")
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
        kept["at"] -= 61  # the build began longer ago than the age...
        kept["done"] = time.time()  # ...and ended just now
        c.write_atomic(path, json.dumps(kept))
        self.hook_ms(7)  # a busy move (the ledger)
        v = json.loads(self.fm("ui", "--json", env=ON).stdout)
        self.assertEqual((v["latency"], v.get("cached")), ([5], True), "answered from the view that just ended")

    def test_a_busy_move_12_s_after_the_build_ends_answers_the_kept_view_and_a_user_move_does_not(self):  # T-13836
        """FOREMAN_UI_MIN_BUILD_S (15 s) is the least a kept view stands after its build ends: with a 10 s TTL, a poll 12 s
        after the build still answers the kept view when only busy files moved; a state the user acts on rebuilds at once."""
        env = dict(ON, FOREMAN_UI_CACHE_S="10")
        self.hook_ms(5)
        self.assertEqual(json.loads(self.fm("ui", "--json", env=env).stdout)["latency"], [5])
        path = os.path.join(self.p.dir, "cache", "ui.json")
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
        kept["at"] = kept["done"] = time.time() - 12
        c.write_atomic(path, json.dumps(kept))
        self.hook_ms(7)  # a busy move (the ledger)
        v = json.loads(self.fm("ui", "--json", env=env).stdout)
        self.assertEqual((v["latency"], v.get("cached")), ([5], True), "a busy-only poll 12 s after the build: the kept view")
        with open(os.path.join(self.p.dir, "meta.json"), "a") as f:  # a state the user acts on
            f.write(" ")
        self.assertEqual(json.loads(self.fm("ui", "--json", env=env).stdout)["latency"], [7], "a user-facing move rebuilds")

    def test_busy_files_moving_inside_the_age_keep_the_view_and_the_states_the_user_acts_on_do_not(self):
        """T-5789: the tasks folder and the ledger move with every tool call; a move of those alone is served from the
        kept view until its age ends (one rebuild per TTL, not per pane poll). A user-facing state still rebuilds at once."""
        self.hook_ms(5)
        self.assertEqual(self.latency(), [5])
        self.hook_ms(7)
        os.makedirs(os.path.join(self.p.dir, "tasks"), exist_ok=True)
        with open(os.path.join(self.p.dir, "tasks", "churn.tmp"), "w") as f:  # a new file: the folder's mtime moves
            f.write("")
        self.assertEqual(self.latency(), [5], "a busy file moved inside the age: the kept view")
        meta = os.path.join(self.p.dir, "meta.json")
        with open(meta, "a") as f:
            f.write(" ")
        self.assertEqual(self.latency(), [7], "a state the user acts on rebuilds at once")

    def test_unchanged_inputs_print_the_kept_view_and_a_moved_one_rebuilds_it(self):
        self.fm("task", "new", "Tidy the parser", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.hook_ms(5)
        first = self.fm("ui", "--json", env=ON).stdout
        self.assertEqual(json.loads(first)["latency"], [5])
        self.hook_ms(7)
        self.assertNotIn("cached", json.loads(first))
        kept = json.loads(self.fm("ui", "--json", env=ON).stdout)
        self.assertEqual(kept, dict(json.loads(first), cached=True), "nothing it keys on moved: the kept view, marked")
        with open(os.path.join(self.p.dir, "map.json"), "w") as f:  # a file the key leaves to the age
            f.write("{}")
        self.assertEqual(self.latency(), [5])
        meta = os.path.join(self.p.dir, "meta.json")
        with open(meta, "a") as f:  # touched in place: the same inode, a new size and mtime
            f.write(" ")
        self.assertEqual(self.latency(), [7], "a touched state file rebuilds")
        self.hook_ms(9)
        self.assertEqual(self.latency(), [7])
        c.save_brief(self.p, c.find_brief(self.p, "T-0001"), touch=False)  # no ledger line: only the tasks folder moves
        self.assertEqual(self.latency(), [7], "a busy file moving inside the age is kept (T-5789)")
        self.age()
        self.assertEqual(self.latency(), [9], "a saved brief rebuilds once the kept view is old")

    def test_a_poll_that_finds_a_build_running_answers_from_the_kept_view_at_once(self):
        """T-13806: 216 fm ui runs in 15 min spent 38% of their wall time waiting on the build lock (flame report,
        2026-12-13). A poll that finds another build running, with only busy files moved, answers from the kept view
        (marked stale) instead of waiting for that build; the running build lands for the next poll."""
        import fcntl
        self.hook_ms(5)
        self.latency()
        self.age()  # past its TTL: a poll would build again
        self.hook_ms(7)
        path = os.path.join(self.p.dir, "cache", "ui.json")
        with open(path + ".lock", "a+") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)  # another build is running
            t0 = time.monotonic()
            v = json.loads(self.fm("ui", "--json", env=dict(ON, FOREMAN_UI_STALE_S="120")).stdout)
            took = time.monotonic() - t0
        self.assertEqual((v["latency"], v.get("stale")), ([5], True))
        self.assertLess(took, 10, "it did not wait out the 15 s build lock")

    def test_a_user_facing_change_still_waits_for_the_build(self):
        import fcntl
        self.hook_ms(5)
        self.latency()
        self.hook_ms(7)
        with open(os.path.join(self.p.dir, "meta.json"), "a") as f:  # a state the user acts on
            f.write(" ")
        path = os.path.join(self.p.dir, "cache", "ui.json")
        with open(path + ".lock", "a+") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            v = json.loads(self.fm("ui", "--json", env=ON).stdout)
        self.assertEqual(v["latency"], [7], "never the kept view for a user-facing change")
        self.assertNotIn("cached", v, "a fresh build, not the kept view served stale (T-12968: a cold heavy part is stale)")

    def test_the_trust_record_and_the_pause_flag_are_never_served_stale(self):
        self.hook_ms(5)
        self.latency()
        self.hook_ms(7)
        self.assertEqual(self.latency(), [5])
        with open(c.trust_path(), "w") as f:  # /fm-trust on: the mod writes it straight to disk
            json.dump({"on": True, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "via": "composer"}, f)
        v = json.loads(self.fm("ui", "--json", env=ON).stdout)
        self.assertEqual((v["latency"], v["mode"]["trust"]), ([7], True))
        self.hook_ms(9)
        with open(os.path.join(c.state_dir(), "PANIC"), "w") as f:  # sampo pause: autonomy reads as standard
            f.write("paused\n")
        self.assertEqual(self.latency(), [9], "a pause rebuilds")

    def test_an_old_view_is_rebuilt_and_off_never_keeps_one(self):
        self.hook_ms(5)
        self.latency()
        self.hook_ms(6)
        self.assertEqual(self.latency(), [5])
        path = os.path.join(self.p.dir, "cache", "ui.json")
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
        kept["at"] -= 61  # older than FOREMAN_UI_CACHE_S: clocks and unkeyed inputs are due
        kept["done"] = kept.get("done", kept["at"] + 61) - 61
        c.write_atomic(path, json.dumps(kept))
        self.hook_ms(7)
        self.assertEqual(self.latency(), [7])
        self.hook_ms(9)
        self.assertEqual(json.loads(self.fm("ui", "--json").stdout)["latency"], [9], "FOREMAN_UI_CACHE_S=0: no cache")

    def test_a_rebuild_never_moves_the_folder_the_mod_watches(self):
        self.latency()  # the first run makes cache/ and the kept band lines
        at = os.stat(self.p.dir).st_mtime_ns
        self.hook_ms(3)
        os.utime(os.path.join(self.p.dir, "ledger.jsonl"))  # a moved input: this run rebuilds and stores again
        self.age()  # T-5789: a busy file alone is kept inside the age, so the rebuild waits for the age to end
        self.assertEqual(self.latency(), [3])
        self.assertEqual(os.stat(self.p.dir).st_mtime_ns, at, "a write there would wake the mod's next poll")


class UiCadence(ForemanTestCase):
    """T-3580: the pane ran fm ui ~1,665 times an hour at ~0.5 s CPU: it watched files that move with every tool call,
    and each run started ~20 git processes and re-read the ledgers whole. fm ui now names what refreshes the pane at
    once apart from the busy files, keeps git's answers while the refs stand still and reads the ledger from where it
    stopped."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def view(self, env=None):
        return json.loads(self.fm("ui", "--json", env=env).stdout)

    def test_the_view_names_the_states_the_user_acts_on_apart_from_the_busy_files(self):
        self.fm("task", "new", "Tidy the parser", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus")
        v = self.view()
        brief = c.find_brief(self.p, "T-0001").path
        self.assertEqual(v["watch_now"], [os.path.join(self.p.dir, "meta.json"), os.path.join(self.p.dir, "asks.json"),
                                          c.trust_path(), os.path.join(c.state_dir(), "risk_off.json"),
                                          os.path.join(self.p.dir, "risk_off.json"),
                                          os.path.join(c.state_dir(), "PANIC"),
                                          os.path.join(c.state_dir(), "board-layout.json"),  # T-3739
                                          os.path.join(self.p.dir, "board-layout.json"), brief])
        self.assertNotIn(self.p.dir, v["watch"], "every derived file written there moved it: a rerun per tool call")
        self.assertIn(os.path.join(self.p.dir, "ledger.jsonl"), v["watch"])

    def git_log(self):
        """A git on PATH that logs each call: what a run of fm ui costs in processes."""
        shim, log = os.path.join(self.tmp, "shim"), os.path.join(self.tmp, "git.log")
        os.makedirs(shim, exist_ok=True)
        with open(os.path.join(shim, "git"), "w") as f:
            f.write(f'#!/bin/sh\necho "$*" >> "{log}"\nexec {shutil.which("git")} "$@"\n')
        os.chmod(os.path.join(shim, "git"), 0o755)

        def calls():
            if not os.path.exists(log):
                return 0
            with open(log) as f:
                return f.read().count("\n")
        # T-12968: no detached refresh in these runs (a background git would count in the calls); refresh() runs it here
        return {"PATH": shim + os.pathsep + os.environ.get("PATH", ""), "FOREMAN_NO_BACKGROUND": "1"}, calls

    def refresh(self, env):
        """T-12968: the heavy sections (worktrees, read by the git calls) are read now, as the detached refresh reads
        them; the poll (view) then answers from that read until it is stale."""
        self.fm("ui", "--json", env=dict(env, FOREMAN_UI_HEAVY_REFRESH="1"))

    def test_git_answers_are_kept_until_a_ref_moves(self):
        env, calls = self.git_log()
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/T-0009", lane], check=True)
        subprocess.run(["git", "-C", lane, "commit", "-q", "--allow-empty", "-m", "one"], check=True)

        def ahead(v):
            return next(w for w in v["worktrees"] if w["branch"] == "foreman/T-0009")["ahead"]
        self.refresh(env)
        self.assertEqual(ahead(self.view(env)), 1)
        first = calls()
        self.assertTrue(first, "the first run asks git")
        self.assertEqual(ahead(self.view(env)), 1)
        self.assertEqual(calls(), first, "nothing moved: the poll asks git nothing")
        subprocess.run(["git", "-C", lane, "commit", "-q", "--allow-empty", "-m", "two"], check=True)
        self.refresh(env)
        self.assertEqual(ahead(self.view(env)), 2, "a branch's commit moves its ref: asked again")
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--ff-only", "foreman/T-0009"], check=True)
        self.refresh(env)
        self.assertEqual(ahead(self.view(env)), 0, "and so does a move of the checked-out branch")

    def test_a_ref_only_in_packed_refs_and_worktrees_coming_and_going_are_asked_again(self):
        env, calls = self.git_log()
        lane, base = os.path.join(self.tmp, "lane"), c._git(self.repo, "rev-parse", "HEAD").strip()
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/T-0009", lane], check=True)
        subprocess.run(["git", "-C", lane, "commit", "-q", "--allow-empty", "-m", "one"], check=True)
        subprocess.run(["git", "-C", self.repo, "pack-refs", "--all"], check=True)  # the nested loose ref is packed

        def trees(v):
            return {w["branch"]: w["ahead"] for w in v["worktrees"]}
        self.refresh(env)
        self.assertEqual(trees(self.view(env))["foreman/T-0009"], 1)
        n = calls()
        self.assertEqual(trees(self.view(env))["foreman/T-0009"], 1)
        self.assertEqual(calls(), n)
        packed = os.path.join(self.repo, ".git", "packed-refs")
        with open(packed, encoding="utf-8") as f:
            text = f.read()
        tip = next(ln.split()[0] for ln in text.splitlines() if ln.endswith(" refs/heads/foreman/T-0009"))
        with open(packed, "w", encoding="utf-8") as f:  # the branch moves where only packed-refs holds it
            f.write(text.replace(f"{tip} refs/heads/foreman/T-0009", f"{base} refs/heads/foreman/T-0009"))
        self.refresh(env)
        self.assertEqual(trees(self.view(env))["foreman/T-0009"], 0)
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/T-0010", other], check=True)
        subprocess.run(["git", "-C", other, "commit", "-q", "--allow-empty", "-m", "x"], check=True)
        self.refresh(env)
        self.assertEqual(trees(self.view(env)).get("foreman/T-0010"), 1, "a new worktree is listed")
        subprocess.run(["git", "-C", self.repo, "worktree", "remove", "--force", other], check=True)
        self.refresh(env)
        self.assertNotIn("foreman/T-0010", trees(self.view(env)), "and a removed one is gone")

    def test_only_answers_are_kept_never_a_git_failure(self):
        bare = os.path.join(self.tmp, "not-a-repo")
        os.makedirs(bare)
        c.GIT_KEPT = {}
        try:
            c._git(self.repo, "rev-parse", "--verify", "-q", "refs/nope")  # exit 1, quiet: no such ref
            c._git(self.repo, "rev-parse", "--verify", "refs/nope")  # exit 128: Needed a single revision
            c._git(self.repo, "rev-list", "--count", "HEAD")
            c._git(bare, "rev-parse", "HEAD")  # exit 128: not a git repository
            kept = {k.split("\0", 1)[1]: v[0] for k, v in c.GIT_KEPT.items()}
        finally:
            c.GIT_KEPT = None
        self.assertEqual(kept, {"rev-parse\0--verify\0-q\0refs/nope": 1, "rev-parse\0--verify\0refs/nope": 128,
                                "rev-list\0--count\0HEAD": 0})

    def done(self, tid, ts):
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a") as f:
            f.write(json.dumps({"ts": ts, "project": self.p.slug, "task": tid, "event": "task_done", "data": {}}) + "\n")

    def test_closes_are_read_from_where_the_last_run_stopped_and_a_rolled_ledger_whole(self):
        today = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        for n in (1, 2):
            self.fm("task", "new", f"Task {n}", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
            b = c.find_brief(self.p, f"T-000{n}")
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
        self.done("T-0001", today)
        self.assertEqual(self.view()["today_done"], 1)
        with open(os.path.join(self.p.dir, "cache", "closes.json"), encoding="utf-8") as f:
            kept = json.load(f)
        ledger = os.path.join(self.p.dir, "ledger.jsonl")
        self.assertEqual(kept[ledger]["at"], os.path.getsize(ledger), "how far it read, kept")
        self.done("T-0002", today)
        self.assertEqual(self.view()["today_done"], 2, "an appended close counts")
        with open(ledger, "w") as f:  # fm tidy rolled the month out: a shorter file in its place
            f.write("")
        self.done("T-0002", today)
        self.assertEqual(self.view()["today_done"], 1, "a rewritten ledger is read again whole")

    def lines(self, *tids, pad=True):
        """Ledger lines of one length each: a task_done names its task in the first bytes, a pad line is a note."""
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        return "".join(json.dumps({"task": t, "ts": ts, "event": "task_done" if t != "pad" else "note",
                                   "data": {"pad": "x" * 80}}) + "\n" for t in tids)

    def test_a_ledger_rolled_and_grown_back_past_the_offset_is_read_whole(self):
        self.fm("task", "new", "Task 1", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.fm("task", "new", "Task 2", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        b = c.find_brief(self.p, "T-0002")
        b.meta["status"] = "done"  # only T-0002's close counts
        c.save_brief(self.p, b)
        ledger = os.path.join(self.p.dir, "ledger.jsonl")
        with open(ledger, "w") as f:
            f.write(self.lines("T-0001", "pad"))
        self.assertEqual(self.view()["today_done"], 0)
        with open(ledger, "w") as f:  # rolled in place and grown back: the same inode and last-read bytes, a new head
            f.write(self.lines("T-0002", "pad", "pad"))
        self.assertEqual(self.view()["today_done"], 1, "the first bytes changed: read whole")
        with open(ledger, "w") as f:
            f.write(self.lines("pad", "T-0001", "pad"))
        self.assertEqual(self.view()["today_done"], 0)
        c.write_atomic(ledger, self.lines("pad", "T-0002", "pad", "pad"))  # the same first and last-read bytes
        self.assertEqual(self.view()["today_done"], 1, "another inode: read whole")

    def test_rows_older_than_the_window_are_not_kept(self):
        self.fm("task", "new", "Task 1", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.done("T-0001", "2020-01-01T00:00:00Z")
        self.done("T-0001", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        self.view()
        with open(os.path.join(self.p.dir, "cache", "closes.json"), encoding="utf-8") as f:
            kept = json.load(f)
        self.assertEqual(kept[os.path.join(self.p.dir, "ledger.jsonl")]["rows"],
                         [[time.strftime("%Y-%m-%d", time.gmtime()), "T-0001"]])

    def test_the_slow_band_lines_stand_longer_than_the_pane_polls(self):
        os.makedirs(os.path.join(self.p.dir, "cache"), exist_ok=True)
        with open(os.path.join(self.p.dir, "cache", "learned-line.json"), "w") as f:  # ~2.5 s CPU to count a week
            json.dump({"at": time.time() - 300, "value": "kept: 3 lessons this week"}, f)
        self.assertEqual(self.view()["learned"], "kept: 3 lessons this week")

    def test_a_next_run_asks_git_less_than_the_run_before_it(self):
        """T-5789: fm next's recovery line (stop_causes) asked git ~49 times a run; the ref-only answers are kept now
        the way fm ui keeps them, so a second run with nothing moved asks fewer."""
        env, calls = self.git_log()
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/T-0009", lane], check=True)
        subprocess.run(["git", "-C", lane, "commit", "-q", "--allow-empty", "-m", "one"], check=True)
        self.fm("next", env=env)
        first = calls()
        self.assertTrue(first, "the first run asks git")
        self.fm("next", env=env)
        self.assertLess(calls() - first, first, "the second run keeps the ref answers the first one asked")


ON_ENV = ON
SLOW_LANE_S = 0.01  # T-12968: the pane's 705 lane folders each cost a read; the fake charges 10 ms per folder


class UiStaleHeavy(ForemanTestCase):
    """T-12968: fm ui --json took 209 s on a box with 705 lane folders and a 280 MB ledger. The heavy sections (the
    worktree read, which asks lanes.stopped once per open lane) must not hold the poll: the poll answers within 5 s
    with the heavy part kept and marked stale, and a caller that finds a build running hands back the kept view at once."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        # the fixture the criterion names: 705 lane folders to scan and a 20000-line ledger tail (real files, not a count)
        self.lane_root = os.path.join(self.p.dir, "fixture-lanes")
        for i in range(705):
            os.makedirs(os.path.join(self.lane_root, f"lane-{i:04d}"), exist_ok=True)
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.writelines(json.dumps({"kind": "hook_ms", "event": "PreToolUse", "ms": i % 50}) + "\n" for i in range(20000))

    def build(self, stopped=None, background=False):
        """One in-process _cached_view under the kept-view TTL; `stopped` stands in for lanes.stopped (the lane scan).
        `background`: the detached refresh is on (no NO_BACKGROUND switch); the spawn is stubbed and counted in
        self.refresh (a Popen patch would also catch git's own subprocess calls)."""
        with mock.patch.dict(os.environ, ON_ENV), \
                mock.patch.object(lanes, "stopped", stopped or (lambda p, briefs=None, relaunch=True: [])), \
                mock.patch.object(watch, "_board_extras", return_value={}), \
                mock.patch.object(watch, "_start_heavy_refresh") as refresh:
            if background:  # patch.dict only adds keys: the switch the suite sets is popped here, restored on exit
                os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            self.refresh = refresh
            t0 = time.monotonic()
            got = json.loads(watch._cached_view(self.p))
            return got, time.monotonic() - t0

    def age_kept(self):
        """Ages the kept view past the TTL, so the next call must build again."""
        path = os.path.join(self.p.dir, "cache", "ui.json")
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
        for k in ("at", "done"):  # T-13836: the age runs from the build's end ("done"), so both move
            if isinstance(kept.get(k), (int, float)):
                kept[k] -= 61
        c.write_atomic(path, json.dumps(kept))

    def slow_lanes(self, p, briefs=None, relaunch=True):
        """The lane scan stand-in: one read per lane folder of setUp's 705, at SLOW_LANE_S each (about 7 s in this run,
        ~200 s on the real box under load)."""
        for _ in os.listdir(self.lane_root):
            time.sleep(SLOW_LANE_S)
        return []

    def test_a_poll_answers_within_five_seconds_with_the_heavy_part_kept_not_built_under_705_lanes(self):
        """T-12968 criterion 1, as its text names it: fm ui --json answers in under 5 s with the heavy sections kept. The
        lane scan (slow_lanes, a stand-in for the 705 folders) is not run inside the poll: the kept answer is served."""
        self.write_heavy(age_s=10, sections={"worktrees": [], "next": "kept"})
        got, took = self.build(stopped=self.slow_lanes)
        self.assertLess(took, 5, f"the poll waited {took:.1f} s for the heavy part")
        self.assertIsNot(got.get("stale"), True, "a kept heavy answer inside its age is not stale")
        self.assertEqual(got.get("next"), "kept")

    def test_a_cold_heavy_part_under_the_no_background_switch_is_read_once_inline_then_kept(self):
        """T-14265 pilot (operator, edge): with FOREMAN_NO_BACKGROUND nothing writes cache/ui-heavy.json, so the pane said
        'refreshing' forever. Under the switch the first poll reads the heavy part itself, once, and keeps it."""
        got, _ = self.build(stopped=lambda p, briefs=None, relaunch=True: [])
        self.assertIsNot(got.get("stale"), True, "the inline read fills the sections: nothing is left refreshing")
        self.assertIn("worktrees", got)
        self.assertTrue(os.path.exists(os.path.join(self.p.dir, "cache", "ui-heavy.json")), "the answer is kept on disk")
        self.refresh.assert_not_called()  # the read was inline: no detached refresh was asked for

    def test_no_background_rebuilds_expired_sections_once_and_then_reuses_them(self):
        self.write_heavy(age_s=3600, sections={"worktrees": [], "next": "obsolete"})
        scans = mock.Mock(return_value=[])
        got, _ = self.build(stopped=scans)
        self.assertNotEqual(got["next"], "obsolete")
        self.assertFalse(got.get("stale"))
        self.refresh.assert_not_called()
        self.age_kept()
        self.build(stopped=scans)
        self.assertEqual(scans.call_count, 1)

    def test_a_cold_heavy_view_has_no_next_or_unproven_yet_so_the_pane_does_not_say_the_queue_is_empty(self):  # T-14312
        got, _ = self.build(background=True)
        self.assertTrue(got.get("stale"))
        self.assertIsNone(got.get("next"), "null is not read yet, where \"\" would say the queue is empty")
        self.assertIsNone(got.get("unproven"), "null is not read yet, where {n: 0} would say nothing is unproven")
        self.refresh.assert_called_once()  # the detached read is what fills both

    def test_a_different_lane_cannot_supply_next_even_for_a_fresh_cache(self):
        self.write_heavy(age_s=1, sections={"worktrees": [], "next": "other lane"})
        path = watch._heavy_path(self.p)
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
        kept["key"] = ["/elsewhere", "T-9999"]
        c.write_atomic(path, json.dumps(kept))
        got, _ = self.build(background=True)
        self.assertNotEqual(got["next"], "other lane")
        self.assertTrue(got["stale"])
        self.refresh.assert_called_once()

    def test_disabling_cache_also_bypasses_the_heavy_part(self):
        self.write_heavy(age_s=1, sections={"worktrees": [], "next": "obsolete"})
        with mock.patch.dict(os.environ, {"FOREMAN_UI_CACHE_S": "0"}), \
                mock.patch.object(lanes, "stopped", return_value=[]) as scans:
            got = json.loads(watch._cached_view(self.p))
        self.assertNotEqual(got["next"], "obsolete")
        self.assertEqual(scans.call_count, 1)

    def test_a_busy_build_lock_hands_back_an_old_kept_view_stale_at_once(self):
        """T-14265 pilot (intent, MEDIUM): AC2 says a caller that finds the build lock held gets the kept view at once,
        marked stale. A view older than the stale window used to fall through to a blocking build; now a busy-only move
        is answered from it at any age (a user-facing move still waits for the build, see the test above)."""
        self.build()  # keeps a view
        self.age_kept()  # past the stale window (FOREMAN_UI_STALE_S) and past the TTL
        ledger = os.path.join(self.p.dir, "ledger.jsonl")
        with open(ledger, "a", encoding="utf-8") as f:  # only a busy file moves
            f.write(" ")
        lock = os.path.join(self.p.dir, "cache", "ui.json.lock")
        with open(lock, "a+", encoding="utf-8") as held:
            fcntl.flock(held.fileno(), fcntl.LOCK_EX)  # another fm ui is building
            got, took = self.build()
        self.assertLess(took, 2, f"the caller waited {took:.1f} s for the lock")
        self.assertIs(got.get("stale"), True)

    def test_a_busy_build_lock_hands_back_the_kept_view_stale_at_once(self):
        """T-12968 criterion 2: a caller that finds another build holding the lock returns the kept view now, marked stale,
        never an empty one and never after the 15 s lock wait."""
        self.build()  # keeps a view
        ledger = os.path.join(self.p.dir, "ledger.jsonl")  # a busy file (T-5789): it moves with every tool call
        with open(ledger, "a", encoding="utf-8") as f:  # a rebuild would be due; a user-facing move waits (T-13806)
            f.write(" ")
        lock = os.path.join(self.p.dir, "cache", "ui.json.lock")
        os.makedirs(os.path.dirname(lock), exist_ok=True)
        with open(lock, "a+", encoding="utf-8") as held:
            fcntl.flock(held.fileno(), fcntl.LOCK_EX)  # another fm ui is building
            got, took = self.build()
        self.assertLess(took, 2, f"the caller waited {took:.1f} s for the lock")
        self.assertIs(got.get("stale"), True)
        self.assertEqual(got.get("project"), self.p.slug, "the kept view names the project: never 'not a Sampo project'")

    def test_a_slow_heavy_rebuild_after_the_age_is_served_stale_and_the_poll_is_not_held(self):
        """T-12968 criterion 2: an old kept view and an old heavy answer with a slow lane scan behind it: the poll returns
        the old answer marked stale, in under 5 s, and its project never reads null. The refresh is spawned (detached)."""
        self.build()  # keeps a view
        self.write_heavy(age_s=3600, sections={"worktrees": [{"branch": "foreman/T-0001"}], "next": "kept"})
        self.age_kept()
        got, took = self.build(stopped=self.slow_lanes, background=True)
        self.assertLess(took, 5, f"the poll waited {took:.1f} s for a slow rebuild")
        self.assertIs(got.get("stale"), True)
        self.assertEqual(got.get("next"), "kept", "the heavy part is the kept answer, not a fresh read")
        self.assertEqual(got.get("project"), self.p.slug)
        self.assertEqual(self.refresh.call_count, 1, "the detached refresh is asked for once")

    def test_infinite_age_limit_cannot_keep_old_lanes_fresh_forever(self):
        self.write_heavy(age_s=3600, sections={"next": "old"})
        with mock.patch.dict(os.environ, FOREMAN_UI_HEAVY_S="inf"):
            got, _ = self.build(background=True)
        self.assertEqual(got["next"], "old")
        self.assertTrue(got["stale"])
        self.refresh.assert_called_once_with(self.p)

    def test_finished_refresh_is_visible_before_the_view_ttl_expires(self):
        self.write_heavy(age_s=3600, sections={"next": "old"})
        first, _ = self.build(background=True)
        self.assertTrue(first["stale"])
        self.write_heavy(age_s=1, sections={"next": "ready"})
        got, _ = self.build(background=True)
        self.assertEqual(got["next"], "ready")
        self.assertFalse(got["stale"])
        self.refresh.assert_not_called()

    def test_a_failed_heavy_refresh_keeps_its_mark_so_the_polls_do_not_respawn_it(self):
        """T-12968 review: a refresh that fails leaves its .building mark standing, so the polls wait out HEAVY_BUILD_S
        instead of starting one refresh each."""
        mark = os.path.join(self.p.dir, "cache", "ui-heavy.json.building")
        os.makedirs(os.path.dirname(mark), exist_ok=True)
        open(mark, "w", encoding="utf-8").close()
        with mock.patch.object(watch, "view", side_effect=RuntimeError("boom")), \
                mock.patch.object(os, "nice"), self.assertRaises(RuntimeError):  # T-14265 pilot: the test never niced the runner
            watch.heavy_cache(self.p)
        self.assertTrue(os.path.exists(mark), "the mark went, so the next poll would start a refresh again")

    def test_a_refresh_whose_spawn_fails_clears_its_mark_so_the_next_poll_retries(self):
        """T-14265 pilot (edge, LOW): the mark was written before Popen; a failed spawn left it standing for HEAVY_BUILD_S
        with no refresh behind it. A failed spawn now removes its mark, so the next poll tries again."""
        with mock.patch.dict(os.environ), mock.patch.object(subprocess, "Popen", side_effect=OSError("no fm")):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            watch._start_heavy_refresh(self.p)
        self.assertFalse(os.path.exists(watch._heavy_path(self.p) + ".building"))

    def test_a_refresh_is_spawned_once_while_its_mark_is_fresh_and_again_once_the_mark_ages(self):
        """T-12968 review: the respawn throttle (the .building mark) and its Popen, which the suite's no-background env
        skips. Polls inside HEAVY_BUILD_S start one detached refresh; a mark older than that starts the next."""
        with mock.patch.dict(os.environ), mock.patch.object(subprocess, "Popen") as popen:
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)  # the detached path, as a real poll takes it
            watch._start_heavy_refresh(self.p)
            watch._start_heavy_refresh(self.p)
            self.assertEqual(popen.call_count, 1, "the second poll finds the mark fresh: no second refresh")
            self.assertEqual(popen.call_args.kwargs["env"].get("FOREMAN_UI_HEAVY_REFRESH"), "1")
            mark = watch._heavy_path(self.p) + ".building"
            old = time.time() - watch.HEAVY_BUILD_S - 5
            os.utime(mark, (old, old))  # a refresh that never finished: its mark is past HEAVY_BUILD_S
            watch._start_heavy_refresh(self.p)
            self.assertEqual(popen.call_count, 2, "a stale mark respawns the refresh")

    def test_a_nan_or_zero_heavy_age_is_the_default_so_a_fresh_answer_is_not_stale(self):
        """T-13662 review: FOREMAN_UI_HEAVY_S of nan or 0 must not make every fresh heavy answer stale (every poll would
        start a full detached build)."""
        self.build()  # keeps a view with no heavy answer yet
        self.write_heavy(age_s=1, sections={"next": "kept"})
        for bad in ("nan", "0"):
            self.age_kept()
            with mock.patch.dict(os.environ, {"FOREMAN_UI_HEAVY_S": bad}):
                got, _ = self.build()
            self.assertIs(got.get("stale"), False, f"FOREMAN_UI_HEAVY_S={bad}: a 1 s old answer is stale")
            self.assertEqual(got.get("next"), "kept")

    def write_heavy(self, age_s, sections):
        """A kept heavy answer `age_s` old (cache/ui-heavy.json, as heavy_cache writes it)."""
        c.write_atomic(os.path.join(self.p.dir, "cache", "ui-heavy.json"),
                       json.dumps({"key": watch._ui_key(self.p, watch._watch_now(self.p)),
                                   "at": time.time() - age_s, "sections": sections}))


class BuildLockNoFollow(ForemanTestCase):  # T-6980: a symlink planted at the lock path is never followed
    def test_a_symlink_at_the_lock_path_is_not_followed_and_the_build_runs(self):
        import tempfile
        d = tempfile.mkdtemp()
        target, lock = os.path.join(d, "target"), os.path.join(d, "ui-build.lock")
        os.symlink(target, lock)
        with watch._build_lock(lock, wait_s=0) as ok:
            self.assertTrue(ok, "no lock to wait on: the build runs")
        self.assertFalse(os.path.exists(target), "the link's target is never created")
        self.assertTrue(os.path.islink(lock))
