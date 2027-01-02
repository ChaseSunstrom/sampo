"""T-0167: fm run --parallel N runs independent queued tasks at once, each in its own lane (a fresh session, its own
files), then integrates them one by one: rebase on the main branch, gates, fast-forward, lane removed. Tasks that could
collide run one at a time, and a lane that can't be merged cleanly is kept with the reason. A stub claude stands in."""
import json
import os
import subprocess
import sys
import time
import unittest

from helpers import AS_LEAD, FM, ForemanTestCase, after, busy_factor, read_text


class Parallel(ForemanTestCase):
    def setUp(self):
        from unittest import mock
        from sampo import serve
        super().setUp()
        # Both direct pool calls run inside unittest. A cold checkout can trip the code watcher.
        # Keep these tests in process. test_serve.ReexecCase covers the handoff separately.
        self.enterContext(mock.patch.object(serve, "_reexec_due", return_value=False))
        self.uhome, self.bin, self.log = (os.path.join(self.tmp, x) for x in ("uhome", "bin", "sessions.log"))
        os.makedirs(self.uhome)
        os.makedirs(self.bin)
        self.finishing_stub()
        self.fm("init")

    def finishing_stub(self, wait="sleep 1"):
        fm = f"{sys.executable} {FM}"
        # a session that finishes its task in whatever checkout it was started in, slowly enough to overlap another
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" > "work-$t.txt"\n{wait}\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')

    def stub(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n" + body)
        os.chmod(path, 0o755)

    def env(self):
        return {"HOME": self.uhome, "PATH": self.bin + os.pathsep + os.environ["PATH"]}

    def task(self, title, scope):
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--scope", scope, "--ac", "ok :: true",
                "--step", "a")

    def sessions(self):
        return read_text(self.log).splitlines() if os.path.exists(self.log) else []

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout

    def overlapped(self):
        return [ln.split()[0] for ln in self.sessions()][:2] == ["start", "start"]

    def test_disjoint_tasks_run_together_and_are_merged(self):
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        out = self.fm("run", "--parallel", "2", env=self.env()).stdout
        self.assertTrue(self.overlapped(), self.sessions())
        self.assertTrue(all(".lanes/" in ln for ln in self.sessions() if ln.startswith("start")), "each in its lane")
        log = self.git("log", "--format=%s")
        self.assertIn("work T-0001", log)
        self.assertIn("work T-0002", log)
        rows = json.loads(self.fm("cost", "--by-role", "--json", env=self.env()).stdout)["by_role"]
        for role in ("build", "land"):
            self.assertEqual((rows[role]["runs"], rows[role]["finished"]), (2, 2))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "work-T-0002.txt")))
        self.assertEqual(self.git("worktree", "list").count("\n"), 1, "the lanes are removed")
        self.assertIn("merged", out)

    def test_parallel_commits_before_finish_reach_verified_delivery(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        c.write_atomic(os.path.join(p.dir, "run.require-proof"), "")
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f"""set -eu
t=$FOREMAN_DRIVE_TASK
{fm} focus "$t" >/dev/null
echo broken > "sample-$t"
cmd="grep -qx green sample-$t"
if {fm} task evidence "$t" --run "$cmd" >/dev/null; then exit 3; fi
echo green > "sample-$t"
git add -- "sample-$t"
git commit -qm "Fix $t" -- "sample-$t"
{AS_LEAD}{fm} task finish "$t" --run "$cmd" --audit "checked the value"
""")
        for tid in ("T-0001", "T-0002"):
            self.fm("task", "new", f"Repair {tid}", "--type", "FIX", "--tier", "S", "--scope", f"sample-{tid}",
                    "--ac", f"green :: grep -qx green sample-{tid}", "--step", "fix it")
        out = self.fm("run", "--parallel", "2", "--max", "2", env=self.env(), timeout=60).stdout
        self.assertIn("2 tasks done", out)
        self.assertNotIn("lane left", out)
        for tid in ("T-0001", "T-0002"):
            self.assertEqual(self.git("show", f"HEAD:sample-{tid}"), "green\n")
            rows = c.ledger_events(p, ["task_verifying", "lane_landed", "task_done"])
            self.assertEqual([r["event"] for r in rows if r["task"] == tid], ["task_verifying", "lane_landed", "task_done"])

    def serving(self):
        from sampo import core as c
        c.update_meta(c.find_project(self.repo), serve={"unit": "foreman-serve-x.service", "mode": None})

    def test_beside_a_serving_session_even_one_task_runs_in_a_lane(self):
        # T-6399: the Remote Control session owns the main checkout, so the runner works beside it only in lanes
        self.serving()
        self.task("one", "work-T-0001.txt")
        out = self.fm("run", env=self.env()).stdout
        starts = [ln for ln in self.sessions() if ln.startswith("start")]
        self.assertEqual(len(starts), 1, self.sessions())
        self.assertIn(".lanes/", starts[0], "never the main checkout the serving session works in")
        self.assertIn("work T-0001", self.git("log", "--format=%s"))
        self.assertIn("merged", out)

    def session(self, sid="sess-live"):
        from sampo import core as c
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, f"{sid}.seen"), "w") as f:
            f.write(f"4242 {c.find_project(self.repo).slug}")

    def test_beside_a_live_session_even_one_task_runs_in_a_lane(self):
        # T-11387: a run started in another project put its worker in the main checkout the person's session was working in
        self.session()
        self.task("one", "work-T-0001.txt")
        out = self.fm("run", env=self.env()).stdout
        starts = [ln for ln in self.sessions() if ln.startswith("start")]
        self.assertEqual(len(starts), 1, self.sessions())
        self.assertIn(".lanes/", starts[0], "never the main checkout the session works in")
        self.assertIn("a live session works in the main checkout", out)
        self.assertIn("work T-0001", self.git("log", "--format=%s"))

    def test_beside_a_live_session_the_active_task_a_run_names_starts_once_where_its_work_stands(self):  # T-11387
        self.session()
        self.task("one", "work-T-0001.txt")
        self.fm("focus", "T-0001")  # its files so far are in the main checkout, and a lane would start without them
        self.fm("run", "--task", "T-0001", env=self.env(), timeout=60)
        starts = [ln for ln in self.sessions() if ln.startswith("start")]
        self.assertEqual(len(starts), 1, self.sessions())
        self.assertNotIn(".lanes/", starts[0])

    def test_a_runs_own_worker_is_no_live_session_to_it(self):  # T-11387
        from sampo import core as c
        self.session("own-worker")
        slug = c.find_project(self.repo).slug
        self.assertIsNone(c.other_live_session({"own-worker"}, 30, slug=slug))
        self.assertEqual(c.other_live_session({"another"}, 30, slug=slug)[0], "own-worker")

    def test_beside_a_serving_session_a_measured_run_is_refused(self):
        self.serving()
        self.task("one", "work-T-0001.txt")
        p = self.fm("run", "--max-usd", "5", check=False, env=self.env())
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("lanes", p.stdout + p.stderr)
        self.assertEqual(self.sessions(), [], "a measured run works the main checkout, so none starts")

    def test_tasks_that_could_collide_run_one_at_a_time(self):
        self.task("one", "work-*")
        self.task("two", "work-*")  # the same files
        self.fm("run", "--parallel", "2", env=self.env())
        self.assertFalse(self.overlapped(), self.sessions())
        self.assertIn("work T-0002", self.git("log", "--format=%s"))

    def test_a_dirty_main_checkout_keeps_the_lanes(self):
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        with open(os.path.join(self.repo, "README.md"), "a") as f:
            f.write("my own edit\n")  # the user's uncommitted work
        out = self.fm("run", "--parallel", "2", env=self.env()).stdout
        self.assertNotIn("work T-0001", self.git("log", "--format=%s"))
        self.assertIn("kept", out)
        self.assertIn("uncommitted", out)
        self.assertEqual(self.git("worktree", "list").count("\n"), 3, "both lanes kept with their commits")

    def test_a_dependency_or_an_l_task_never_shares_a_batch(self):
        from sampo import core as c
        from sampo import serve
        self.task("base", "a.txt")                                                        # T-0001
        self.task("needs base", "b.txt")                                                  # T-0002
        self.fm("task", "set", "T-0002", "depends_on=T-0001")
        self.fm("task", "new", "big", "--type", "FEATURE", "--tier", "L", "--scope", "c.txt", "--ac", "ok :: true",
                "--step", "work in notes.md", "--interpretation", "Reading 1: a. Reading 2: b.", "--approach", "y")              # T-0003
        self.task("free", "d.txt")                                                        # T-0004
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b in serve._batch(p, c.find_brief(p, "T-0001"), set(), 3)], ["T-0001", "T-0004"])

    def test_same_group_never_batches(self):
        # T-0445: fm relate groups related tasks; two of one group in parallel lanes step on each other's work
        from sampo import core as c
        from sampo import serve
        for t, f in (("one", "a.txt"), ("two", "b.txt"), ("three", "c.txt")):
            self.task(t, f)
        p = c.find_project(self.repo)
        for t in ("T-0001", "T-0002"):
            b = c.find_brief(p, t)
            b.meta["group"] = "g1"
            c.save_brief(p, b)
        self.assertEqual([b.id for b in serve._batch(p, c.find_brief(p, "T-0001"), set(), 3)], ["T-0001", "T-0003"])

    def test_cochange_footprint_blocks_batch(self):
        # T-0445: files that nearly always change together (fm map's pairs): a task on one will touch the other
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for t, f in (("api", "src/api.py"), ("client", "src/client.py"), ("docs", "README.md")):
            self.task(t, f)
        p = c.find_project(self.repo)
        with mock.patch.object(serve, "_pairs", return_value={"src/api.py": ["src/client.py"]}, create=True):
            ids = [b.id for b in serve._batch(p, c.find_brief(p, "T-0001"), set(), 3)]
        self.assertEqual(ids, ["T-0001", "T-0003"])

    def test_scopes_are_compared_as_paths(self):
        from sampo import serve
        for a, b in (("./a.txt", "a.txt"), ("src//x.py", "src/x.py"), ("src/{a,b}.py", "src/a.py"), ("plugin/", "plugin/x")):
            self.assertTrue(serve._overlap(a, b), (a, b))  # review: the same file in another spelling
        self.assertFalse(serve._overlap("src/a.py", "lib/a.py"))

    def test_a_lane_that_cant_be_made_is_skipped_not_retried_forever(self):
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/T-0001",
                        os.path.join(self.tmp, "elsewhere")], check=True)  # its branch is checked out already
        out = self.fm("run", "--parallel", "2", env=self.env()).stdout  # returns (helpers time out at 30 s)
        self.assertIn("T-0001: no lane", out)
        self.assertIn("T-0002 done", out)

    def test_a_usage_limit_stops_new_lanes(self):
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        self.task("three", "work-T-0003.txt")
        body = read_text(os.path.join(self.bin, "claude")).split("\n", 1)[1]
        self.stub("claude", 'if [ "$FOREMAN_DRIVE_TASK" = T-0002 ]; then echo "You\'ve hit your limit"; exit 1; fi\n' + body)
        out = self.fm("run", "--parallel", "2", "--wait", "0", env=self.env(), check=False).stdout
        self.assertIn("usage limit hit", out)
        self.assertIn("T-0002 not finished in its lane", out)
        self.assertEqual(len([ln for ln in self.sessions() if ln.startswith("start")]), 2, "T-0003 ran alone, after")

    def timed_stub(self, naps):
        """The default session, but napping `naps[task]` seconds (default 1) so who ends first is fixed."""
        body = read_text(os.path.join(self.bin, "claude")).split("\n", 1)[1]
        cases = "".join(f"{t}) sleep {s};; " for t, s in naps.items())
        self.stub("claude", f'case $FOREMAN_DRIVE_TASK in {cases}*) sleep 1;; esac\n' + body)

    def test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends(self):
        # T-3294: not batches of N that wait for the slowest: T-0003 starts when T-0001 ends, T-0002 still running
        for i in (1, 2, 3):
            self.task(f"t{i}", f"work-T-000{i}.txt")
        self.timed_stub({"T-0001": 1, "T-0002": 6})
        out = self.fm("run", "--parallel", "2", env=self.env()).stdout
        marks = [(ln.split()[0], ln.split()[1]) for ln in self.sessions()]
        self.assertLess(marks.index(("start", "T-0003")), marks.index(("end", "T-0002")), marks)
        self.assertLess(marks.index(("end", "T-0001")), marks.index(("start", "T-0003")), marks)
        log = self.git("log", "--format=%s")
        for i in (1, 2, 3):
            self.assertIn(f"work T-000{i}", log, out)
        self.assertEqual(self.git("worktree", "list").count("\n"), 1, "every lane merged and removed")

    def four_together(self):
        # T-14714: sleeping before the start line can hide overlap under load. Wait after starting
        # for four distinct sessions. Keep a bound and the pool's output if a lane never starts.
        ids = [f"T-{i:04d}" for i in range(1, 5)]
        for i, tid in enumerate(ids, 1):
            self.task(f"t{i}", f"work-{tid}.txt")
        ready = " && ".join(f'-e "{self.tmp}/{tid}.ready"' for tid in ids)
        self.finishing_stub(f""": > "{self.tmp}/$t.ready"
for ((i = 0; i < 100; i++)); do
    [[ {ready} ]] && break
    sleep 0.1
done""")
        result = self.fm("run", "--parallel", "9", env=self.env())
        events = self.sessions()
        for event in ("start", "end"):
            self.assertCountEqual([ln.split()[1] for ln in events if ln.startswith(event + " ")],
                                  ids, result.stdout + result.stderr)
        return events

    def test_the_pool_is_capped_by_lane_max_not_three(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        self.assertEqual(serve._pool_cap(p), 3, "unchanged until the user raises it")
        self.fm("lane", "max", "4")
        self.assertEqual(serve._pool_cap(p), 4)
        events = self.four_together()
        self.assertEqual([ln.split()[0] for ln in events][:4], ["start"] * 4, "four lanes at once")

    def test_lane_max_reports_the_peak_the_harness_really_ran_at_once(self):  # T-3116
        """The cap is what the user allows; the peak is what a pool run measured: the most builders alive at one time."""
        first = json.loads(self.fm("lane", "max", "--json").stdout)
        self.assertEqual((first["builders"], first["peak"], first["running"]), (2, 0, 0), "nothing has run yet")
        self.fm("lane", "max", "4")
        events = self.four_together()
        alive = seen = 0
        for ln in events:  # the stub's own log: what really overlapped
            alive += 1 if ln.startswith("start") else -1 if ln.startswith("end") else 0
            seen = max(seen, alive)
        got = json.loads(self.fm("lane", "max", "--json").stdout)
        self.assertEqual(seen, 4, events)
        self.assertEqual((got["builders"], got["peak"], got["running"]), (4, seen, 0), got)

    def test_scopes_that_share_only_a_changelog_run_together(self):
        # T-3294: append-only hub files merge by union; any other shared file still keeps two tasks apart
        from sampo import core as c
        from sampo import serve
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("CHANGELOG.md merge=union\n")  # only then does git merge it for us
        for title, scopes in (("a", ("a.txt", "CHANGELOG.md")),("b", ("b.txt", "CHANGELOG.md")),
                              ("c", ("c.txt", "changelog.d/")), ("d", ("a.txt", "d.txt"))):
            self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", *[x for s in scopes for x in ("--scope", s)],
                    "--ac", "ok :: true", "--step", "a")
        p = c.find_project(self.repo)
        ids = [b.id for b in serve._batch(p, c.find_brief(p, "T-0001"), set(), 4)]
        self.assertEqual(ids, ["T-0001", "T-0002", "T-0003"], "T-0004 shares a.txt with T-0001")
        busy = [c.find_brief(p, "T-0001")]  # a pool pick against a lane already running
        self.assertEqual([b.id for b in serve._batch(p, c.find_brief(p, "T-0002"), set(), 3, busy)], ["T-0002", "T-0003"])
        self.assertEqual([b.id for b in serve._batch(p, c.find_brief(p, "T-0004"), set(), 3, busy)], ["T-0002", "T-0003"],
                         "a head that clashes with a running lane is passed over, not forced")
        every = {"T-0001", "T-0002", "T-0003"}
        self.assertEqual(serve._batch(p, c.find_brief(p, "T-0004"), every, 3, [c.find_brief(p, t) for t in every]), [])

    def test_wide_scope_never_holds_the_pool(self):
        # T-6412: a task scoping a whole big folder overlapped every queued task: one lane ran, five slots sat empty
        from sampo import core as c
        from sampo import serve
        os.makedirs(os.path.join(self.repo, "lib"))
        for i in range(serve.WIDE_ENTRIES + 1):
            open(os.path.join(self.repo, "lib", f"m{i}.py"), "w").close()
        for title, scope in (("wide", "lib"), ("a", "lib/m1.py"), ("b", "lib/m2.py"), ("c", "x.txt")):
            self.task(title, scope)
        p = c.find_project(self.repo)
        wide, a = c.find_brief(p, "T-0001"), c.find_brief(p, "T-0002")
        ids = lambda bs: [b.id for b in bs]
        self.assertEqual(ids(serve._batch(p, wide, set(), 3, [])), ["T-0002", "T-0003", "T-0004"],
                         "narrow tasks start first; a wide head waits")
        self.assertEqual(ids(serve._batch(p, a, set(), 3, [a])), ["T-0003", "T-0004"],
                         "a passed-over wide task never blocks the narrow ones after it")
        self.assertEqual(ids(serve._batch(p, wide, {"T-0002", "T-0003", "T-0004"}, 3, [])), ["T-0001"],
                         "with nothing running and nothing narrow left, the wide task starts alone")
        self.assertEqual(ids(serve._batch(p, a, set(), 3, [wide])), ["T-0004"], "a running wide lane still blocks what it covers")

    def wide_quiet_scenario(self):
        """T-6419: the shared setup — a lane running on the wide task's files, the wide task held behind it, a narrow
        task off its files, and a late one overlapping it that queues while the wide task waits. Each session edits
        a file inside its own scope (the default stub's work-$t.txt is outside these scopes, and the lanes are
        worktrees, so the wide folder is committed to be in them)."""
        from sampo import serve
        os.makedirs(os.path.join(self.repo, "lib"))
        for i in range(serve.WIDE_ENTRIES + 1):
            open(os.path.join(self.repo, "lib", f"m{i}.py"), "w").close()
        self.git("add", "lib")
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=test", "-c", "user.email=test@example.com",
                        "commit", "-qm", "the wide folder"], check=True)
        self.task("slow", "lib/m1.py")    # T-0001: the running lane, on the wide task's files
        self.task("wide", "lib")          # T-0002: the wide task, held behind it
        self.task("far", "x.txt")         # T-0003: narrow, off the wide task's files
        self.task("late", "lib/m3.py")    # T-0004: overlapping, queued while the wide task waits
        fm = f"{sys.executable} {FM}"
        cases = "".join(f"{t}) f={f}; n={s};; " for t, f, s in
                        (("T-0001", "lib/m1.py", 4), ("T-0002", "lib/m2.py", 1),
                         ("T-0003", "x.txt", 1), ("T-0004", "lib/m3.py", 1)))
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\n'
                            f'case $t in {cases}*) f=x.txt; n=1;; esac\n'
                            f'echo "start $t $PWD" >> {self.log}\n'
                            f'{fm} focus $t >/dev/null\n'
                            f'echo "$t" >> $f\n'
                            f'sleep $n\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')

    def check_quiet_slot(self, done, out):
        """T-6419: the quiet slot's shape: the off-files narrow task started, the wide one waited for its lane to
        drain, and the overlapping late one never started ahead of it."""
        marks = self.order()
        self.assertEqual(done, 4, out)
        at = lambda w, t: next(i for i, x in enumerate(marks) if x == (w, t))
        self.assertLess(at("start", "T-0003"), at("start", "T-0002"), marks)  # a narrow task off its files still starts
        self.assertGreater(at("start", "T-0002"), at("end", "T-0001"), marks)  # the wide task waits for its lanes to drain
        self.assertGreater(at("start", "T-0004"), at("start", "T-0002"), marks)  # the overlapping late one waits too

    def test_a_wide_task_held_past_its_wakeups_gets_a_quiet_slot_by_wakeups(self):
        # T-6419: narrow tasks keep arriving on a wide task's files; held past WIDE_HOLD_WAKEUPS traced pool passes
        # it is due a quiet slot: the overlapping ones are not started, and it runs once the overlapping lane ends
        from unittest import mock
        from sampo import serve
        self.wide_quiet_scenario()
        with mock.patch.object(serve, "WIDE_HOLD_WAKEUPS", 1), mock.patch.object(serve, "CODE_CHECK_S", 0.05):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=4)
        self.check_quiet_slot(done, out)

    def test_a_wide_task_held_past_wide_hold_s_gets_a_quiet_slot_by_minutes(self):
        # T-6419: the same quiet slot when the hold is measured in time: past WIDE_HOLD_S (patched to a fraction
        # of a second) the wide task is due even though the pool has barely woken, and the narrow task off its
        # files still starts
        from unittest import mock
        from sampo import serve
        self.wide_quiet_scenario()
        with mock.patch.object(serve, "WIDE_HOLD_S", 0.3), mock.patch.object(serve, "WIDE_HOLD_WAKEUPS", 9999), \
                mock.patch.object(serve, "CODE_CHECK_S", 0.05):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=4)
        self.check_quiet_slot(done, out)

    def test_changelog_is_a_hub_only_where_git_merges_it_by_union(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        self.assertEqual(serve._hubs(p), ("changelog.d",), "a user's repo without merge=union: two edits would conflict")
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("CHANGELOG.md merge=union\n")
        self.assertEqual(serve._hubs(p), ("changelog.d", "CHANGELOG.md"))

    def test_lane_max_up_to_100_sets_the_pool_cap(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        self.fm("lane", "max", "100")
        self.assertEqual(serve._pool_cap(p), 100)
        self.assertNotEqual(self.fm("lane", "max", "101", check=False).returncode, 0)
        self.assertEqual(serve._pool_cap(p), 100, "a refused number changes nothing")

    def run_pool(self, integrate, n=2, left=3, skip=None, new_lane=None, start_in_lane=None):
        """serve._run_pool in-process on the stub claude, with `integrate` standing in for the merge. (finished, out)"""
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        buf = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, cwd=None: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", integrate))
            if new_lane:
                st.enter_context(mock.patch.object(serve, "_new_lane", new_lane))
            if start_in_lane:
                st.enter_context(mock.patch.object(serve, "_start_in_lane", start_in_lane))
            st.enter_context(contextlib.redirect_stdout(buf))
            res = serve._run_pool(p, SimpleNamespace(timeout=1), {}, os.path.join(self.tmp, "run.log"),
                                  set() if skip is None else skip, set(), False, n, left)
        return res[0], buf.getvalue()

    def slow_merge(self, secs=2):
        import time

        def integrate(p, tid, path, timing=None):  # T-6851: the runner passes its phase timing
            time.sleep(secs)
            # the merge lands the lane's branch on main, then removes the lane: lane rm refuses a branch that isn't merged
            # (T-8276), so the stand-in merges it first, as _integrate_lane does
            branch = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                    text=True, check=True).stdout.strip()
            subprocess.run(["git", "-C", self.repo, "-c", "user.name=test", "-c", "user.email=test@example.com",
                            "merge", "--no-edit", branch], capture_output=True, text=True, check=True)
            self.fm("lane", "rm", tid, check=False)  # a merge removes the lane it landed (_integrate_lane)
            with open(self.log, "a") as f:
                f.write(f"merge-end {tid}\n")
            return "merged into main"
        return integrate

    def order(self):
        return [tuple(ln.split()[:2]) for ln in self.sessions()]

    def test_a_task_on_the_same_files_waits_for_the_pending_merge(self):
        # review: a lane waiting to merge still holds its files; the next task would start on a stale base and conflict
        self.task("one", "work-*")
        self.task("two", "work-*")
        done, out = self.run_pool(self.slow_merge())
        marks = self.order()
        self.assertLess(marks.index(("merge-end", "T-0001")), marks.index(("start", "T-0002")), marks)
        self.assertEqual(done, 2, out)

    def test_a_dependent_waits_for_the_merge_not_just_the_session(self):
        # review: done is not landed; a dependent started when its dependency's session finished, before it merged
        self.task("base", "work-T-0001.txt")
        self.task("needs base", "work-T-0002.txt")
        self.fm("task", "set", "T-0002", "depends_on=T-0001")
        done, out = self.run_pool(self.slow_merge())
        marks = self.order()
        self.assertLess(marks.index(("merge-end", "T-0001")), marks.index(("start", "T-0002")), marks)
        self.assertEqual(done, 2, out)

    def test_no_new_lane_while_the_unmerged_ones_are_at_the_cap(self):
        from unittest import mock
        from sampo import lanes as slanes
        for i in (1, 2, 3):
            self.task(f"t{i}", f"work-T-000{i}.txt")
        self.timed_stub({"T-0002": 6})
        with mock.patch.object(slanes, "UNMERGED_MAX", 1):
            self.run_pool(self.slow_merge(3), left=3)
        marks = self.order()
        self.assertLess(marks.index(("merge-end", "T-0001")), marks.index(("start", "T-0003")), marks)

    def test_a_loaded_host_delays_a_task_it_never_skips_it(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        refusals = []

        def new_lane(p, tid):
            if len(refusals) < 2:
                refusals.append(tid)
                return SimpleNamespace(returncode=1, stdout="", stderr="host is loaded: no new lane until it eases")
            return real(p, tid)
        real, skip = serve._new_lane, set()
        with mock.patch.object(serve, "LOAD_RETRY_S", 0.1):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=1, skip=skip, new_lane=new_lane)
        self.assertEqual((done, skip, len(refusals)), (1, set(), 2), out)

    def test_a_loaded_host_with_the_lane_gates_own_words_delays_a_task_it_never_skips_it(self):
        # T-12004: lanes._lift words the refusal 'no new lane until the load (work at nice 0) is lower than N per CPU';
        # the pool read only 'until it eases' as load, so T-11966 and T-11810 were held for the whole run (hours)
        from types import SimpleNamespace
        from unittest import mock
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        refusals = []
        said = ("sampo: refused: the host is loaded (39.5 from 62.5, 63% of the runnable threads at nice 0 with 16 CPUs): "
                "no new lane until the load (work at nice 0) is lower than 1.5 per CPU, 24 here; 2 builder(s) working")

        def new_lane(p, tid):
            if len(refusals) < 2:
                refusals.append(tid)
                return SimpleNamespace(returncode=1, stdout="", stderr=said)
            return real(p, tid)
        real, skip = serve._new_lane, set()
        with mock.patch.object(serve, "LOAD_RETRY_S", 0.1):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=1, skip=skip, new_lane=new_lane)
        self.assertEqual((done, skip, len(refusals)), (1, set(), 2), out)

    def test_a_host_that_stays_loaded_ends_the_run_with_the_task_still_queued(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        skip = set()
        busy = lambda p, tid: SimpleNamespace(returncode=1, stdout="", stderr="host is loaded: no new lane until it eases")
        with mock.patch.object(serve, "LOAD_RETRY_S", 0.05), mock.patch.object(serve, "LOAD_TRIES", 3):
            with self.assertRaises(SystemExit) as e:
                self.run_pool(self.slow_merge(0), skip=skip, new_lane=busy)
        self.assertIn("stayed loaded", str(e.exception))
        self.assertEqual(skip, set())

    def test_an_overdue_lane_start_gives_its_slot_to_the_next_task_and_still_starts(self):  # T-6410
        import threading
        from unittest import mock
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        real, second, seen = serve._new_lane, threading.Event(), []

        def new_lane(p, tid):
            if tid == "T-0001":
                seen.append(second.wait(20))  # the hang: it ends when the other task got the only slot
            else:
                second.set()
            return real(p, tid)
        with mock.patch.object(serve, "LANE_START_HANG_S", 0.3), mock.patch.object(serve, "CODE_CHECK_S", 0.1), \
                mock.patch.object(serve, "START_WORKERS", 4):
            done, out = self.run_pool(self.slow_merge(0), n=1, left=2, new_lane=new_lane)
        self.assertEqual(seen, [True], "the second task started while the first one's lane start hung")
        self.assertEqual(done, 2, out)

    def test_one_cause_that_holds_every_lane_start_never_runs_more_than_one_session_over_the_width(self):  # T-6410 review
        import threading
        from unittest import mock
        from sampo import serve
        self.finishing_stub(wait="sleep 2")  # long enough that sessions started together overlap
        for i in range(1, 6):
            self.task(f"t{i}", f"work-T-000{i}.txt")
        self.fm("lane", "max", "9")
        real, go, asked, held = serve._new_lane, threading.Event(), [], []

        def release():
            held.append(len(asked))
            go.set()

        def new_lane(p, tid):
            asked.append(tid)
            if len(asked) == 2:  # the first gave its slot; five more overdue rounds pass before the cause ends
                threading.Timer(1.5, release).start()
            go.wait(20)
            return real(p, tid)
        with mock.patch.object(serve, "LANE_START_HANG_S", 0.3), mock.patch.object(serve, "CODE_CHECK_S", 0.1), \
                mock.patch.object(serve, "START_WORKERS", 6):
            done, out = self.run_pool(self.slow_merge(0), n=1, left=5, new_lane=new_lane)
        live = peak = 0
        for line in self.sessions():
            live += {"start": 1, "end": -1}.get(line.split()[0], 0)
            peak = max(peak, live)
        self.assertEqual(held, [2], "one slot is given away, however long the cause lasts")
        self.assertLessEqual(peak, 2, self.sessions())
        self.assertEqual(done, 5, out)

    def test_a_lane_start_still_queued_behind_another_is_not_overdue(self):  # T-6410 review
        import time
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        real, slow = serve._new_lane, busy_factor()  # T-16034: the second lane's own start passed a fixed second under load

        def new_lane(p, tid):
            if tid == "T-0001":
                time.sleep(1.5 * slow)
            return real(p, tid)
        with mock.patch.object(serve, "LANE_START_HANG_S", slow), mock.patch.object(serve, "CODE_CHECK_S", 0.1), \
                mock.patch.object(serve, "START_WORKERS", 1), mock.patch.object(serve, "_start_in_lane", lambda *a: ("", "")):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=2, new_lane=new_lane)
        self.assertEqual(done, 2, out)
        rows = c.ledger_events(c.find_project(self.repo), ["run_start_overdue"])
        self.assertEqual([r["task"] for r in rows], ["T-0001"], "the second waited for the one start thread")

    def test_lock_busy_after_new_lane_retries_is_deferred_then_started_once(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import serve, core as c
        self.task("one", "work-T-0001.txt")
        calls = []
        real = serve._new_lane

        def retry(p, tid):
            calls.append(tid)
            if len(calls) <= 2:
                return SimpleNamespace(returncode=1, stdout="", stderr="lock busy, private text")
            return real(p, tid)

        with mock.patch.object(serve, "LOAD_RETRY_S", .05):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=1, new_lane=retry)
        self.assertEqual((done, len(calls)), (1, 3), out)
        self.assertEqual(len([ln for ln in self.sessions() if ln.startswith("start")]), 1)
        rows = c.ledger_events(c.find_project(self.repo), ["lane_start_deferred"])
        self.assertEqual([r["data"] for r in rows], [{"limit": "lock", "value": 1}])

    def test_a_busy_lane_start_is_asked_again_and_the_task_runs(self):
        # T-7244: a lane start that times out under load is the host's state, not the task's: no block, no session
        # spent on a lane the hook could not start, and the next ask runs it
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        calls = []

        def start_in_lane(p, tid, path):
            calls.append(tid)
            return ("busy", "did not finish in 120 s") if len(calls) == 1 else real(p, tid, path)
        real, skip = serve._start_in_lane, set()
        with mock.patch.object(serve, "LOAD_RETRY_S", 0.1):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=1, skip=skip, start_in_lane=start_in_lane)
        self.assertIn("T-0001: its lane start is busy (did not finish in 120 s); asked again shortly", out)
        rows = c.ledger_events(c.find_project(self.repo), ["lane_start_deferred"])
        self.assertEqual([r["data"] for r in rows], [{"limit": "timeout", "value": 120}])
        self.assertEqual((done, skip, len(calls)), (1, set(), 2), out)
        self.assertEqual([ln.split()[1] for ln in self.sessions() if ln.startswith("start")], ["T-0001"],
                         "one session, on the start that ran")
        self.assertNotEqual(c.find_brief(c.find_project(self.repo), "T-0001").status, "blocked", out)

    def test_a_head_no_lane_takes_yet_yields_its_slot_to_the_next_task(self):
        # T-7190: the queue's head waits on a blocked task; the pool used to start nothing behind it (with lanes running
        # it slept until one ended), though the task after it was free: 1-2 of 16 slots busy overnight
        from unittest import mock
        from sampo import serve
        self.task("needs base", "work-T-0001.txt")
        self.task("other", "work-T-0002.txt")
        self.task("base", "work-T-0003.txt")
        self.fm("task", "set", "T-0001", "depends_on=T-0003")
        self.fm("task", "block", "T-0003", "waits on a vendor fix")
        done, out = self.run_pool(self.slow_merge(0), n=2, left=3)
        self.assertEqual(done, 1, out)
        self.assertEqual([t for mark, t in self.order() if mark == "start"], ["T-0002"], out)

    def test_FreeFill_with_the_yields_spent_the_free_slots_still_fill_past_the_head(self):
        # T-7702: past PICK_SCAN_MAX yields (here 0) the pool started nothing though a queued task was free: a queue of
        # 32+ heads no lane takes yet left every slot empty until a lane ended
        from unittest import mock
        from sampo import serve
        self.task("needs base", "work-T-0001.txt")
        self.task("other", "work-T-0002.txt")
        self.task("base", "work-T-0003.txt")
        self.fm("task", "set", "T-0001", "depends_on=T-0003")
        self.fm("task", "block", "T-0003", "waits on a vendor fix")
        with mock.patch.object(serve, "PICK_SCAN_MAX", 0):
            done, out = self.run_pool(self.slow_merge(0), n=2, left=3)
        self.assertEqual(done, 1, out)
        self.assertIn("T-0001 can't start yet; starting 1 free task(s) past it: T-0002", out)
        self.assertEqual([t for mark, t in self.order() if mark == "start"], ["T-0002"], out)

    def test_serial_head_with_an_open_dependency_is_never_started(self):
        # T-7319: the serial path ran a head whose dependency is still open (here blocked, so never runnable) alone in
        # the main checkout: _batch with no running lanes returned [head] for any head it could not batch
        self.task("needs base", "work-T-0001.txt")
        self.task("base", "work-T-0002.txt")
        self.fm("task", "set", "T-0001", "depends_on=T-0002")
        self.fm("task", "block", "T-0002", "waits on a vendor fix")
        out = self.fm("run", env=self.env()).stdout
        self.assertEqual(self.sessions(), [], out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "work-T-0001.txt")), out)

    def test_a_free_slot_is_picked_again_on_a_timer_while_lanes_run(self):
        # T-7190: a land or a closed dependency outside the pool frees work no lane exit announces
        from sampo import serve
        self.assertEqual(serve._wait_timeout(True, True), serve.LOAD_RETRY_S)  # a loaded host asks again soon
        self.assertEqual(serve._wait_timeout(False, True), serve.REPICK_S)
        self.assertIsNone(serve._wait_timeout(False, False))  # every slot busy: a lane's end is the next event

    def test_failed_run_window_is_bounded_and_leaves_no_ownerless_lane(self):
        from unittest import mock
        from sampo import core as c
        from sampo import pilotsig, serve
        self.task("one", "work-T-0001.txt")
        skip = set()
        with mock.patch.object(pilotsig, "fix_window", return_value=False) as record, \
                mock.patch.object(serve, "LOAD_RETRY_S", 0.01), mock.patch.object(serve, "LOAD_TRIES", 5):
            done, out = self.run_pool(self.slow_merge(0), skip=skip)
        self.assertEqual((done, skip, self.sessions()), (0, {"T-0001"}, []), out)
        self.assertEqual(record.call_count, serve.BUSY_STARTS_MAX)
        p = c.find_project(self.repo)
        self.assertFalse(c.find_brief(p, "T-0001").meta.get("lane"))
        self.assertEqual(len(c.ledger_events(p, ["run_escalated"])), 1)

    def test_invalid_session_arguments_are_not_retried_as_load(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        skip = set()
        with mock.patch.object(serve, "_session_cmd", side_effect=TypeError("bad arguments")) as setup, \
                mock.patch.object(serve, "LOAD_RETRY_S", 0.01):
            done, out = self.run_pool(self.slow_merge(0), skip=skip)
        self.assertEqual((done, skip, self.sessions()), (0, {"T-0001"}, []), out)
        self.assertEqual(setup.call_count, 1)
        p = c.find_project(self.repo)
        event, = c.ledger_events(p, ["run_escalated"])
        self.assertEqual(event["data"]["reason"], "invalid session arguments")
        self.assertNotIn("bad arguments", str(event))
        self.assertFalse(c.find_brief(p, "T-0001").meta.get("lane"))

    def test_the_one_ready_task_a_loaded_pool_leaves_unstarted_is_the_one_it_says_so_of(self):
        """T-14714: four tasks, four free slots, three sessions. Load alone never drops a task: a start that finds the host busy is
        asked again, and only the third refusal holds it for this run (T-7244, escalated since 3d6a3656c9), in the output and
        the ledger. A pool that ends short of a task without this line has another fault."""
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        real, tries = serve._start_in_lane, {"T-0002": 1, "T-0003": serve.BUSY_STARTS_MAX}

        def loaded(p, tid, path):
            tries[tid] = left = tries.get(tid, 0) - 1
            return ("busy", "lock busy") if left >= 0 else real(p, tid, path)
        for i in range(1, 5):
            self.task(f"t{i}", f"work-T-000{i}.txt")
        self.fm("lane", "max", "4")
        with mock.patch.object(serve, "LOAD_RETRY_S", 0.05):
            _, out = self.run_pool(self.slow_merge(0), n=4, left=4, start_in_lane=loaded)
        self.assertEqual(sorted(ln.split()[1] for ln in self.sessions() if ln.startswith("start")), ["T-0001", "T-0002", "T-0004"], out)
        self.assertIn(f"T-0003: its lane start was busy {serve.BUSY_STARTS_MAX} times (lock busy); held this run", out)
        p = c.find_project(self.repo)
        self.assertEqual([(e["task"], e["data"]["reason"]) for e in c.ledger_events(p, ["run_escalated"])], [("T-0003", serve.HOLD_BUSY)])
        self.assertEqual(c.find_brief(p, "T-0003").status, "planned", "the next run takes it")

    def test_a_lane_start_that_stays_busy_is_held_this_run_never_blocked(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        calls = []

        def busy(p, tid, path):
            calls.append(tid)
            return "busy", "lock busy"
        skip = set()
        with mock.patch.object(serve, "LOAD_RETRY_S", 0.05):
            done, out = self.run_pool(self.slow_merge(0), skip=skip, start_in_lane=busy)
        self.assertIn(f"T-0001: its lane start was busy {serve.BUSY_STARTS_MAX} times (lock busy); held this run", out)
        self.assertEqual((done, skip, len(calls)), (0, {"T-0001"}, serve.BUSY_STARTS_MAX), out)
        self.assertFalse([ln for ln in self.sessions() if ln.startswith("start")], "no session on a lane that never started")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        self.assertEqual(b.status, "planned", out)
        self.assertFalse(b.meta.get("lane"), "the empty lane each busy start made is removed")

    def test_a_merge_that_raises_is_kept_and_the_others_go_on(self):
        # review: one bad merge must not kill every session; a task that waits on it is held, and only landed ones count
        for i, t in enumerate(("one", "two", "needs one"), 1):
            self.task(t, f"work-T-000{i}.txt")
        self.fm("task", "set", "T-0003", "depends_on=T-0001")
        good = self.slow_merge(0)

        def integrate(p, tid, path, timing=None):
            if tid == "T-0001":
                raise RuntimeError("boom")
            return good(p, tid, path)
        skip = set()
        done, out = self.run_pool(integrate, left=3, skip=skip)
        self.assertEqual(done, 1, out)
        self.assertIn("T-0001 done; kept in", out)
        self.assertIn("boom", out)
        self.assertNotIn("T-0003", skip, "T-8029: a kept lane holds its dependent through the unlanded set, not skip: it is released once the lane lands")
        self.assertNotIn(("start", "T-0003"), self.order())

    def test_a_head_blocked_by_a_running_lane_doesnt_starve_behind_a_later_task(self):
        # nit: T-0002 clashes with the running T-0001; T-0003 clashes with T-0002 only: T-0003 must not jump the queue
        from sampo import core as c
        from sampo import serve
        self.fm("task", "new", "a", "--type", "FEATURE", "--tier", "S", "--scope", "a.txt", "--ac", "ok :: true", "--step", "a")
        self.fm("task", "new", "ab", "--type", "FEATURE", "--tier", "S", "--scope", "a.txt", "--scope", "b.txt",
                "--ac", "ok :: true", "--step", "a")
        self.task("b", "b.txt")
        self.task("c", "c.txt")
        p = c.find_project(self.repo)
        ids = [b.id for b in serve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [c.find_brief(p, "T-0001")])]
        self.assertEqual(ids, ["T-0003", "T-0004"], "T-9398: T-0002 holds only its blocked a.txt; T-0003 on b.txt starts")

    def test_a_failure_mid_batch_stops_every_session_and_frees_its_tasks(self):
        # session audit: sessions run in their own process group, so an error or Ctrl-C while waiting left them
        # running unwatched, and the lanes kept holding their tasks
        from sampo import budget
        from sampo import core as c
        from sampo import serve
        from types import SimpleNamespace
        from unittest import mock
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        pids = os.path.join(self.tmp, "pids")
        # T-1201: on a loaded machine the slow session hadn't written its pid when the quick one ended the batch
        self.stub("quick", f"for i in $(seq 200); do [ -s {pids} ] && break; sleep 0.1; done\nsleep 1\n")
        self.stub("slow", f"echo $$ >> {pids}\nsleep 30\n")
        p = c.find_project(self.repo)
        pool = lambda log: serve._run_pool(p, SimpleNamespace(timeout=1), {}, log, set(), set(), False, 2, 2)  # T-3294
        lanes_freed = lambda: (self.assertEqual(self.git("worktree", "list").count("\n"), 1),
                               self.assertFalse([t for t in ("T-0001", "T-0002") if c.find_brief(p, t).meta.get("lane")]))
        # Simulate a stale runner even in a fresh checkout. Never replace unittest with a new process.
        self.enterContext(mock.patch.object(c, "code_changed", return_value=True))
        self.enterContext(mock.patch.object(serve, "_exec_ready", return_value=True))
        restart = self.enterContext(mock.patch.object(
            serve, "_exec_self", side_effect=AssertionError("pool tried to restart unittest")))
        with mock.patch.object(serve, "_claude_cmd", lambda *a, it=iter(["quick", "slow"]), cwd=None: [os.path.join(self.bin, next(it))]):
            with self.assertRaises(IsADirectoryError):  # the run log can't be written once the first session ends
                pool(self.tmp)
        pid = int(read_text(pids).split()[0])
        self.assertRaises(ProcessLookupError, os.kill, pid, 0)
        rows = [row for row in budget.ledger() if row["feature"] == "run.build"]
        self.assertCountEqual([row["task"] for row in rows], ["T-0001", "T-0002"])
        self.assertEqual(sum(row["pool_finished"] for row in rows), 1, "only the quick session finished")
        lanes_freed()
        with mock.patch.object(serve, "_claude_cmd", lambda *a, it=iter(["slow", "missing"]), cwd=None: [os.path.join(self.bin, next(it))]):
            with self.assertRaises(serve.StartFatal):  # claude can't be started for the second: the run stops (T-12441)
                pool(os.path.join(self.tmp, "run.log"))
        rows = [row for row in budget.ledger() if row["feature"] == "run.build"]
        self.assertEqual(len(rows), 3, "the slow builder launched, the missing binary did not")
        lanes_freed()
        restart.assert_not_called()

    def test_a_lane_with_no_progress_is_blocked(self):
        # T-0968: a lane session that changes nothing is quarantined like a single session (T-0955), not retried
        # by every later run
        from sampo import core as c
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        self.stub("claude", f'echo "start $FOREMAN_DRIVE_TASK $PWD" >> {self.log}\nsleep 1\n')  # does nothing
        self.fm("run", "--parallel", "2", env=self.env(), check=False)
        p = c.find_project(self.repo)
        for t in ("T-0001", "T-0002"):
            self.assertEqual(c.find_brief(p, t).status, "blocked", t)
            self.assertIn("no progress", c.find_brief(p, t).section("Log"))
        before = len(self.sessions())
        self.fm("run", "--parallel", "2", env=self.env(), check=False)
        self.assertEqual(len(self.sessions()), before, "the next run starts nothing")

    def test_a_lane_kept_with_work_is_resumed_in_the_same_worktree(self):
        # T-6442: a session that ends unfinished but leaves work (a timeout, a stall) is resumed once in its own lane by
        # the run, not left for a hand lane recover; the resumed session sees the earlier work and finishes
        from sampo import core as c
        self.task("one", "work-T-0001.txt")
        self.serving()  # one task runs in a lane only beside serve
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'if [ ! -e "work-$t.txt" ]; then echo half > "work-$t.txt"; exit 0; fi\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n')
        out = self.fm("run", "--parallel", "2", env=self.env(), check=False).stdout
        starts = [ln.split()[2] for ln in self.sessions() if ln.startswith("start T-0001")]
        self.assertEqual(len(starts), 2, out)
        self.assertEqual(starts[0], starts[1], "resumed in the same lane")
        self.assertIn("resumed in its lane", out)
        p = c.find_project(self.repo)
        self.assertEqual(c.find_brief(p, "T-0001").status, "done", out)
        self.assertIn("work T-0001", self.git("log", "--format=%s"))
        self.assertEqual(len(c.find_brief(p, "T-0001").meta.get("recoveries") or []), 1)

    def test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs(self):
        # T-6442: once per run, and a later run resumes a lane an earlier one kept; lanes.RESUME_CAP caps it (T-7797: the
        # resumes are RECOVERIES_MAX, then one on RESUME_MODEL and one on RESUME_TOP, T-11329)
        from sampo import core as c
        from sampo import lanes as slanes
        self.task("one", "work-T-0001.txt")
        self.serving()
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n'
                            f'{sys.executable} {FM} focus $t >/dev/null\necho more >> "work-$t.txt"\n')
        for _ in range(slanes.RESUME_CAP):
            self.fm("run", "--parallel", "2", env=self.env(), check=False)
        starts = [ln for ln in self.sessions() if ln.startswith("start T-0001")]
        self.assertEqual(len(starts), 1 + slanes.RESUME_CAP, starts)
        p = c.find_project(self.repo)
        self.assertEqual(len(c.find_brief(p, "T-0001").meta.get("recoveries") or []), slanes.RESUME_CAP)
        self.assertTrue(os.path.isdir(starts[0].split()[2]), "the lane and its work are kept")

    def test_a_lane_kept_before_run_kept_is_found_by_the_run_log(self):
        # T-6444: lanes an older run kept carry no run_kept; the run's own session log header names them
        from sampo import core as c
        self.task("one", "work-T-0001.txt")
        self.serving()
        path = json.loads(self.fm("lane", "new", "T-0001", "--json").stdout)["path"]
        with open(os.path.join(path, "work-T-0001.txt"), "w") as f:
            f.write("half\n")
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(c.state_dir(), "logs"), exist_ok=True)
        with open(os.path.join(c.state_dir(), "logs", f"run-{p.slug}.log"), "a") as f:
            f.write(f"== 2026-01-01T00:00:00Z T-0001 (lane {path}) exit None\nsession text\n")
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n')
        out = self.fm("run", "--parallel", "2", env=self.env(), check=False).stdout
        starts = [ln.split()[2] for ln in self.sessions() if ln.startswith("start T-0001")]
        self.assertTrue(starts and starts[0] == path, out)
        self.assertIn("resuming in its lane", out)

    def test_a_committed_mirror_doesnt_count_as_the_users_changes(self):
        # T-0174 review: fm keeps a tracked .sampo/ current from every lane session, in the main checkout
        self.fm("sync", "on")
        subprocess.run(["git", "-C", self.repo, "add", ".sampo"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "mirror"], check=True)
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        out = self.fm("run", "--parallel", "2", env=self.env()).stdout
        self.assertIn("work T-0002", self.git("log", "--format=%s"), out)

    def test_main_moving_during_the_gates_keeps_the_lane(self):
        # session audit: main was checked once, before a gate run of up to an hour; a branch switch meanwhile got the merge
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        path = json.loads(self.fm("lane", "new", "T-0001", "--json").stdout)["path"]
        with open(os.path.join(path, "work-T-0001.txt"), "w") as f:
            f.write("x\n")
        subprocess.run(["git", "-C", path, "add", "work-T-0001.txt"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", "work T-0001"], check=True)
        move = os.path.join(self.tmp, "move-main.sh")  # outside both trees: T-4033 points a lane's own main paths at the lane
        with open(move, "w") as f:
            f.write(f"git -C {self.repo} checkout -q -b other\n")
        self.fm("check", "add", f"sh {move}")
        how = serve._integrate_lane(c.find_project(self.repo), "T-0001", path)
        self.assertIn("kept", how)
        self.assertNotIn("work T-0001", self.git("log", "other", "--format=%s"))


class VerifiedHandoff(ForemanTestCase):
    """A worker committing before it calls finish hands its verified work to the ordinary integration gates."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        self.p = c.find_project(self.repo)
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        self.tid = "T-0001"
        self.check = "grep -qx green value.txt && test ! -f incompatible"
        self.fm("task", "new", "Repair the value", "--type", "FIX", "--tier", "S", "--scope", "value.txt",
                "--ac", "works :: " + self.check, "--step", "change value")
        self.path = json.loads(self.fm("lane", "new", self.tid, "--json").stdout)["path"]
        self.fm("focus", self.tid, cwd=self.path)
        with open(os.path.join(self.path, "value.txt"), "w") as f:
            f.write("broken\n")
        red = self.fm("task", "evidence", self.tid, "--run", self.check, cwd=self.path, check=False)
        self.assertNotEqual(red.returncode, 0)
        with open(os.path.join(self.path, "value.txt"), "w") as f:
            f.write("green\n")
        self.commit(self.path, "value.txt")
        self.fm("task", "finish", self.tid, "--run", self.check, "--audit", "reviewed value", cwd=self.path)
        self.assertEqual(c.find_brief(self.p, self.tid).status, "verifying")

    def commit(self, root, name):
        subprocess.run(["git", "add", "--", name], cwd=root, check=True)
        subprocess.run(["git", "commit", "-qm", "commit " + name], cwd=root, check=True)

    def test_rebased_criterion_fails_before_trunk_moves(self):
        from sampo import core as c
        from sampo import serve
        with open(os.path.join(self.repo, "incompatible"), "w") as f:
            f.write("later commit\n")
        self.commit(self.repo, "incompatible")
        how = serve._integrate_lane(self.p, self.tid, self.path)
        self.assertIn("kept in", how)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "value.txt")), how)
        self.assertTrue(os.path.exists(os.path.join(self.path, "value.txt")))
        self.assertEqual(c.find_brief(self.p, self.tid).status, "verifying")
        self.assertFalse(c.ledger_events(self.p, ["task_done"]))

    def test_configured_integration_waits_for_the_train(self):
        from sampo import core as c
        from sampo import serve
        c.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), "foreman/build")
        self.assertIn("integration train", serve._integrate(self.p, self.tid, self.path))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "value.txt")))
        self.assertTrue(c.find_brief(self.p, self.tid).meta.get("builder_returned"))
        self.assertFalse(c.ledger_events(self.p, ["task_done"]))

    def test_only_the_matching_verified_lane_is_eligible(self):
        from sampo import core as c
        from sampo import serve
        b = c.find_brief(self.p, self.tid)
        self.assertTrue(serve._awaiting_land(b, self.path))
        self.assertFalse(serve._awaiting_land(b, self.repo))
        b.meta["verified"] = "weak"
        self.assertFalse(serve._awaiting_land(b, self.path))

    def test_a_verified_lane_can_still_rebase_over_unrelated_work_before_publication(self):
        from sampo import core as c
        from sampo import serve
        with open(os.path.join(self.repo, "unrelated"), "w") as f:
            f.write("another lane\n")
        self.commit(self.repo, "unrelated")
        before = c._git_head(self.repo)
        how = serve._integrate_lane(self.p, self.tid, self.path)
        self.assertTrue(how.startswith("merged into"), how)
        self.assertEqual(c.find_brief(self.p, self.tid).status, "done")
        self.assertEqual(c.find_brief(self.p, self.tid).meta["base"], before)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "unrelated")))

    def test_rebased_delivery_never_overwrites_a_newer_start_point(self):
        from unittest import mock
        from sampo import core as c
        from sampo import lanes, serve
        with open(os.path.join(self.repo, "unrelated"), "w") as f:
            f.write("another lane\n")
        self.commit(self.repo, "unrelated")
        landed = lanes.log_landed

        def move(p, tid, before, tip):
            landed(p, tid, before, tip)
            b = c.find_brief(p, tid)
            b.meta["base"] = tip
            c.save_brief(p, b)

        with mock.patch.object(lanes, "log_landed", side_effect=move):
            how = serve._integrate_lane(self.p, self.tid, self.path)
        self.assertIn("delivery range needs rechecking", how)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.meta["base"], c._git_head(self.repo))
        self.assertEqual(b.status, "verifying")
        self.assertFalse(c.ledger_events(self.p, ["task_done"]))
        self.assertTrue(os.path.isdir(self.path))

    def test_busy_publication_keeps_the_verified_lane_and_never_credits_a_landing(self):
        from sampo import core as c
        from sampo import serve, train
        with train.publication_lock(self.p):
            how = serve._integrate_lane(self.p, self.tid, self.path)
        self.assertIn("trunk busy", how)
        self.assertEqual(c.find_brief(self.p, self.tid).status, "verifying")
        self.assertFalse(c.ledger_events(self.p, ["task_done", "lane_landed"]))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "value.txt")))
        self.assertTrue(os.path.exists(os.path.join(self.path, "value.txt")))

    def test_trunk_moving_during_publication_wait_keeps_the_verified_lane(self):
        import contextlib
        from unittest import mock
        from sampo import core as c
        from sampo import serve, train
        lock = train.publication_lock

        @contextlib.contextmanager
        def moved(p):
            with open(os.path.join(self.repo, "incompatible"), "w") as f:
                f.write("later commit\n")
            self.commit(self.repo, "incompatible")
            with lock(p):
                yield

        with mock.patch.object(train, "publication_lock", moved):
            how = serve._integrate_lane(self.p, self.tid, self.path)
        self.assertIn("trunk changed", how)
        self.assertEqual(c.find_brief(self.p, self.tid).status, "verifying")
        self.assertFalse(c.ledger_events(self.p, ["task_done", "lane_landed"]))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "value.txt")))

    def test_landing_rechecks_the_box_and_records_delivery_once(self):
        from sampo import core as c
        from sampo import serve
        how = serve._integrate_lane(self.p, self.tid, self.path)
        self.assertTrue(how.startswith("merged into"), how)
        self.assertNotIn("lane left", how)
        self.assertEqual(c.find_brief(self.p, self.tid).status, "done")
        rows = c.ledger_events(self.p, ["task_verifying", "lane_landed", "finish", "task_done"])
        self.assertEqual([r["event"] for r in rows], ["finish", "task_verifying", "lane_landed", "finish", "task_done"])
        self.assertGreater(rows[-2]["data"]["runs"], 0)


class IntegrateHolds(ForemanTestCase):
    """T-4785 (b): fm serve's integrate holds a lane the train would hold: an invented private term in its commits or
    files, a file the guard refuses, a git call or scan that fails, a term list that can't be read. A clean lane still lands."""
    TERM = "zorblat-private.example"  # invented: never a real term

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "one", "--type", "FEATURE", "--tier", "S", "--scope", "x.py", "--ac", "ok :: true", "--step", "a")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *args], capture_output=True, text=True).stdout

    def lane(self, name="x.py", text="A = 1\n"):
        path = json.loads(self.fm("lane", "new", "T-0001", "--json").stdout)["path"]
        os.makedirs(os.path.dirname(os.path.join(path, name)), exist_ok=True)
        with open(os.path.join(path, name), "w") as f:
            f.write(text)
        self.git("add", name, cwd=path)
        self.git("commit", "-qm", "work T-0001", cwd=path)
        self.stamp_review("T-0001")  # T-5968: reviewed at that tip (serve integrates only a lane its review covers)
        return path

    def integrate(self, path):
        from sampo import core as c
        from sampo import serve
        return serve._integrate_lane(c.find_project(self.repo), "T-0001", path)

    def held(self, how, path, name="x.py"):
        self.assertIn("kept in", how)
        self.assertNotIn("zorblat", how, "the term is never printed")
        self.assertFalse(os.path.exists(os.path.join(self.repo, name)), "nothing reached the trunk")
        self.assertTrue(os.path.isdir(path), "the lane is kept")

    def test_a_failed_git_log_keeps_the_lane(self):
        # adversary review: a git call that fails with empty stdout read as "nothing to merge" and removed the lane
        from sampo import core as c
        from sampo import serve
        path = self.lane()
        with open(os.path.join(path, ".git"), "w") as f:  # the lane's gitdir is gone: git log exits 128
            f.write("gitdir: /nonexistent/sampo-missing-gitdir\n")
        how = serve._integrate_lane(c.find_project(self.repo), "T-0001", path)
        self.assertIn("kept in", how)
        self.assertNotIn("nothing to merge", how)
        self.assertTrue(os.path.isdir(path), "the lane is kept, not removed")

    def test_a_clean_lane_still_lands(self):
        how = self.integrate(self.lane())
        self.assertIn("merged into", how)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "x.py")))

    def test_a_lane_with_no_review_at_its_tip_is_kept_not_landed(self):  # T-5968
        from sampo import core as c
        path = self.lane()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.pop("accepted_tip")  # the builder only returned
        c.save_brief(p, b)
        how = self.integrate(path)
        self.held(how, path)
        self.assertIn("not reviewed at this tip", how)
        with open(os.path.join(path, "more.py"), "w") as f:  # a tip that moved after the accept is held again
            f.write("B = 2\n")
        self.git("add", "more.py", cwd=path)
        self.git("commit", "-qm", "after the accept", cwd=path)
        b = c.find_brief(p, "T-0001")
        b.meta["accepted_tip"] = self.git("rev-parse", "HEAD~1", cwd=path).strip()
        c.save_brief(p, b)
        self.assertIn("not reviewed at this tip", self.integrate(path))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "more.py")))

    def test_a_commit_added_between_the_review_check_and_the_merge_is_held(self):
        # T-5968 review: the review was read on the pre-rebase tip; a commit added while the gates ran rode the merge
        path = self.lane()
        add = os.path.join(self.tmp, "add-commit.sh")  # outside both trees
        with open(add, "w") as f:
            f.write(f"echo 'EVIL = 1' > {path}/evil.py\ngit -C {path} add evil.py\ngit -C {path} commit -qm late\n")
        self.fm("check", "add", f"sh {add}")
        how = self.integrate(path)
        self.held(how, path)
        self.assertIn("not reviewed at this tip", how)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "evil.py")), "the late commit never reached the trunk")

    def test_a_merge_with_content_of_its_own_added_while_the_gates_ran_is_held(self):  # T-5968 security review 2
        path = self.lane()
        add = os.path.join(self.tmp, "add-merge.sh")
        with open(add, "w") as f:
            f.write(f"cd {path}\nme=$(git rev-parse --abbrev-ref HEAD)\ngit checkout -q -b side HEAD~1\n"
                    "echo S=1 > s.py\ngit add s.py\ngit commit -qm side\ngit checkout -q $me\n"
                    "git merge --no-ff --no-commit side\necho EVIL=1 > evil.py\ngit add evil.py\ngit commit -qm merge\n")
        self.fm("check", "add", f"sh {add}")
        how = self.integrate(path)
        self.held(how, path)
        self.assertIn("not reviewed at this tip", how)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "evil.py")), "the merge's own content never reached the trunk")

    def test_a_rebase_keeps_the_review_of_the_same_changes(self):
        # T-5968: main moved, the lane is rebased (every sha changes); the same patches stay reviewed and land
        path = self.lane()
        with open(os.path.join(self.repo, "other.txt"), "w") as f:
            f.write("o\n")
        self.git("add", "other.txt")
        self.git("commit", "-qm", "main moved")
        how = self.integrate(path)
        self.assertIn("merged into", how)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "x.py")))

    def test_a_lane_that_landed_is_reported_merged_when_removing_its_folder_raises(self):
        # T-4785 re-check: the fast-forward had landed, then `lane rm` raised and _integrate reported the lane "kept"
        from unittest import mock
        from sampo import serve
        path = self.lane()
        real = serve._fm

        def fm(cwd, *args, **k):
            if args[:2] == ("lane", "rm"):
                raise subprocess.TimeoutExpired("sampo lane rm", 600)
            return real(cwd, *args, **k)

        with mock.patch.object(serve, "_fm", fm):
            from sampo import core as c
            how = serve._integrate(c.find_project(self.repo), "T-0001", path)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "x.py")), "it landed")
        self.assertRegex(how, r"^merged into \S+ \(lane folder not removed: TimeoutExpired\)$")
        self.assertNotIn("kept in", how)

    def test_a_lane_carrying_a_private_term_is_held_naming_file_and_line(self):
        self.fm("private", "add", self.TERM)
        path = self.lane(text=f'A = 1\nHOST = "llm.{self.TERM}"\n')
        how = self.integrate(path)
        self.held(how, path)
        self.assertIn("private term", how)
        self.assertRegex(how, r"x\.py:2\b")

    def test_a_lane_whose_file_the_guard_refuses_is_held(self):
        # T-11020: `.git-credentials` is a sensitive path, so this lane is a security lane (T-6537): it needs the lane
        # pilot's adversary review at its tip before the guard's own refusal is reached. The review is recorded as the
        # pilot records it (marked [review] on the lane's tree); the hold itself is not weakened.
        from sampo import cli
        from sampo import core as c
        path = self.lane(".git-credentials", "https://invented-user:invented-token@example.test\n")
        # T-8891: a lane whose diff touches a sensitive path lands only on the lane pilot's [review] audit (T-6537), and that
        # hold runs before the guard's own refusal: review the tip so the refusal below is the guard's, not the review hold's
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.add_audit("adversary", "read the diff as an attacker", "ok", tree=c.worktree_id(cli.task_root(p, b)), review=True)
        c.save_brief(p, b)
        how = self.integrate(path)
        self.held(how, path, ".git-credentials")
        self.assertIn("the guard refuses .git-credentials", how)

    def test_a_failing_file_listing_holds_the_lane_not_lands_it_unchecked(self):
        from unittest import mock
        from sampo import serve
        path = self.lane()
        real = subprocess.run

        def run(cmd, *a, **k):
            if isinstance(cmd, list) and "--name-only" in cmd:
                return subprocess.CompletedProcess(cmd, 128, "", "boom: output text")
            return real(cmd, *a, **k)
        with mock.patch.object(serve.subprocess, "run", side_effect=run):
            how = self.integrate(path)
        self.held(how, path)
        self.assertNotIn("boom", how, "git's output is never quoted")

    def test_an_unreadable_term_list_holds_the_lane_and_says_so(self):
        from sampo import core as c
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            f.write("{not json")
        path = self.lane()
        how = self.integrate(path)
        self.held(how, path)
        self.assertIn("term list", how)
        self.assertNotIn(c.PRIVATE_TERMS, how, "no path in the line")

    def test_any_error_out_of_the_holds_keeps_the_lane_and_never_ends_the_serve_loop_or_lands(self):
        # T-4785 review: _integrate caught only OSError and SubprocessError; a PolicyError or UsageError out of the shared
        # holds (or any other error) would end fm serve's loop, so a hold that can't run is a hold, with the class named
        from unittest import mock
        from sampo import cli, core as c, lanes, serve
        path = self.lane()
        p = c.find_project(self.repo)
        for err in (c.PolicyError("boom: output text"), cli.UsageError("boom: output text"), ValueError("boom: output text"),
                    KeyError("boom")):
            with mock.patch.object(lanes, "land_holds", side_effect=err):
                how = serve._integrate(p, "T-0001", path)
            self.held(how, path)
            self.assertIn(type(err).__name__, how)
            self.assertNotIn("boom", how, "an error's text is never quoted into the line")
            self.assertEqual(self.git("status", "--porcelain", cwd=path).strip(), "", "the lane is not left half-rebased")


class IntegrateThroughPilot(ForemanTestCase):
    """T-6480: with the pilot on, a run's finished lane goes to sampo lane pilot (review, accept, land train), not to
    serve's own unreviewed hold and hour-long serial gate. Its outcome is what the run reports."""
    git, lane = IntegrateHolds.git, IntegrateHolds.lane  # its helpers, not its tests

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "one", "--type", "FEATURE", "--tier", "S", "--scope", "x.py", "--ac", "ok :: true", "--step", "a")

    def via_pilot(self, answer, rc=0):
        from unittest import mock
        from sampo import core as c
        from sampo import pilotsig, serve
        stub = os.path.join(self.repo, ".stub-pilot.py")
        with open(stub, "w") as f:
            f.write(f"import sys\nprint('log line')\nprint({json.dumps(json.dumps(answer))})\nsys.exit({rc})\n")
        path = self.lane()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.pop("accepted_tip", None)  # unreviewed: serve's own path would hold it
        c.save_brief(p, b)
        with mock.patch.dict(os.environ, {pilotsig.VERB_ENV: stub}), mock.patch.object(pilotsig, "_off", return_value=False):
            return serve._integrate(p, "T-0001", path), path

    def test_an_accepted_lane_is_queued_into_the_train(self):
        how, path = self.via_pilot({"tid": "T-0001", "outcome": "accepted", "rounds": 1, "why": ""})
        self.assertTrue(how.startswith("accepted"), how)
        self.assertIn("land train", how)
        self.assertNotIn("not reviewed", how)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "x.py")), "serve merges nothing itself: the train does")

    def test_the_runs_session_counts_as_its_builders_return_for_the_pilots_gate(self):
        """T-6490: only the SubagentStop hook stamps builder_returned; a run session has none, so the real pilot refused
        every run lane ('its builder has not returned'). The stubbed verb above hid it: this asks the real gate."""
        from sampo import core as c
        from sampo import lanepilot, lanes
        from unittest import mock
        p = c.find_project(self.repo)

        def lane_then_warm():  # T-6496: the run's loop reads finished lanes (a 60 s cache) while the session still works,
            path = json.loads(self.fm("lane", "new", "T-0001", "--json").stdout)["path"]  # before its commit; the
            self.assertNotIn("T-0001", lanes.awaiting_merge(p, c.load_briefs(p)))  # pilot then read that stale answer
            with open(os.path.join(path, "x.py"), "w") as f:
                f.write("A = 1\n")
            self.git("add", "x.py", cwd=path)
            self.git("commit", "-qm", "work T-0001", cwd=path)
            return path
        with mock.patch.dict(os.environ, {"FM_STALL_CACHE_S": "60"}), mock.patch.object(self, "lane", lane_then_warm):
            self.via_pilot({"tid": "T-0001", "outcome": "accepted", "rounds": 1, "why": ""})
            b = c.find_brief(p, "T-0001")
            self.assertTrue(lanes._builder_returned(b), b.meta)
            said = lanepilot.gate(p, b, self.repo)
        self.assertNotIn("has not returned", said)
        self.assertNotIn("not awaiting a merge", said)

    def test_changes_keep_the_lane_with_the_reason(self):
        how, path = self.via_pilot({"tid": "T-0001", "outcome": "changes", "rounds": 1, "why": "edge: off by one"})
        self.assertTrue(how.startswith("kept in"), how)
        self.assertIn("off by one", how)
        self.assertTrue(os.path.isdir(path))

    def test_an_exception_keeps_the_lane(self):
        how, path = self.via_pilot({"tid": "T-0001", "outcome": "exception", "rounds": 0, "why": "gate red"}, rc=1)
        self.assertTrue(how.startswith("kept in"), how)
        self.assertIn("gate red", how)

    def test_pilot_off_keeps_the_serial_path(self):
        from unittest import mock
        from sampo import core as c
        from sampo import pilotsig, serve
        path = self.lane()
        with mock.patch.object(pilotsig, "_off", return_value=True):
            how = serve._integrate(c.find_project(self.repo), "T-0001", path)
        self.assertIn("merged into", how)


class HeldBack(ForemanTestCase):
    """T-6487: an idle pool slot says why the queue fills none, one tally over every queued task."""

    def test_each_queued_task_is_counted_under_what_holds_it(self):
        from sampo import core as c
        from sampo import serve
        self.fm("init")
        self.fm("task", "new", "scoped", "--type", "FEATURE", "--tier", "S", "--scope", "a.py", "--ac", "ok :: true",
                "--step", "a")
        self.fm("task", "new", "unscoped", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "a")
        self.fm("task", "new", "big", "--type", "FEATURE", "--tier", "L", "--scope", "b.py", "--ac", "ok :: true",
                "--step", "work in notes.md")
        self.fm("task", "new", "same file", "--type", "FEATURE", "--tier", "S", "--scope", "a.py", "--ac", "ok :: true",
                "--step", "a")
        p = c.find_project(self.repo)
        running = [c.find_brief(p, "T-0001")]
        held = serve._held_back(p, set(), running)
        self.assertIn("1 no scope", held)
        self.assertIn("1 waits on you", held)  # T-7190: an L task is lane-able; unapproved, it waits on its plan's yes
        self.assertIn("1 files overlap a lane", held)
        self.assertNotIn("T-0001", held)
        self.assertIn("1 held this run", serve._held_back(p, {"T-0002"}, running))
        self.assertEqual(serve._held_back(p, set(), []).count("free"), 1, serve._held_back(p, set(), []))


class HeldReadmit(ForemanTestCase):
    """T-12250: a task the pool held (its session ended unfinished) is picked again once HELD_RETRY_S passed and trunk
    moved since the hold, at most HELD_READMITS times a run; a blocked task is never picked again from its hold."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        for name in ("one", "two"):
            self.fm("task", "new", name, "--type", "FEATURE", "--tier", "S", "--scope", f"{name}.py", "--ac", "ok :: true",
                    "--step", "a")

    def move_trunk(self):
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit",
                        "--allow-empty", "-q", "-m", "trunk moves"], check=True)

    def test_a_held_task_is_picked_again_once_its_time_passed_and_trunk_moved(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        skip = serve.Skip()
        serve._hold_unfinished(p, skip, "T-0001", now=0)
        due = serve.HELD_RETRY_S + 1
        self.assertEqual(serve._readmit_held(p, skip, now=due), [], "trunk has not moved: still held")
        self.move_trunk()
        self.assertEqual(serve._readmit_held(p, skip, now=serve.HELD_RETRY_S - 1), [], "not due yet")
        self.assertEqual(serve._readmit_held(p, skip, now=due), ["T-0001"])
        self.assertNotIn("T-0001", skip)
        self.assertEqual(serve._next_runnable(p, skip, set()).id, "T-0001", "picked again")

    def test_recovering_a_missing_trunk_tip_does_not_spend_a_retry(self):
        from sampo import core as c
        from sampo import serve
        p, tid = c.find_project(self.repo), "T-0001"
        skip = serve.Skip([tid], {tid: [0, "", 1, serve.HOLD_UNFINISHED]})
        due = serve.HELD_RETRY_S
        self.assertEqual(serve._readmit_held(p, skip, now=due), [])
        self.assertEqual(skip.holds[tid][1], serve._trunk_tip(p))
        self.assertEqual(serve._readmits(skip), 1)
        self.move_trunk()
        self.assertEqual(serve._readmit_held(p, skip, now=due + 1), [tid])
        self.assertEqual(serve._readmits(skip), 2)

    def test_a_blocked_task_is_never_picked_again_from_its_hold(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        skip = serve.Skip()
        serve._hold_unfinished(p, skip, "T-0002", now=0)
        self.fm("task", "block", "T-0002", "needs the user")
        self.move_trunk()
        self.assertEqual(serve._readmit_held(p, skip, now=serve.HELD_RETRY_S + 1), [])
        self.assertIn("T-0002", skip)

    def test_an_unblock_after_the_hold_lets_a_blocked_task_back_in_once(self):  # T-11403
        from sampo import core as c
        from sampo import serve
        p, tid, skip = c.find_project(self.repo), "T-0002", serve.Skip()
        self.fm("task", "block", tid, "needs the user")
        self.fm("task", "unblock", tid)
        serve._hold_out(p, skip, tid, serve.HOLD_BLOCKED, now=after(60))
        self.assertEqual(serve._readmit_held(p, skip, now=after(60)), [], "that unblock is older than the hold")
        skip.holds[tid] = (time.time() - 3600, *skip.holds[tid][1:])
        self.assertEqual(serve._readmit_held(p, skip), [tid])
        self.assertNotIn(tid, skip)
        self.assertNotIn(tid, skip.holds, "its counts start anew")
        serve._hold_out(p, skip, tid, serve.HOLD_BLOCKED, now=after(60))
        self.assertEqual(serve._readmit_held(p, skip, now=after(60)), [], "held again: the old unblock is used up")

    def test_three_failures_stop_readmission_even_after_another_hold(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        skip, now, got = serve.Skip(), 0, []
        for _ in range(4):
            serve._hold_unfinished(p, skip, "T-0001", now=now)
            now += serve.HELD_RETRY_S + 1
            self.move_trunk()
            got.append(serve._readmit_held(p, skip, now=now))
        self.assertEqual(got, [["T-0001"], ["T-0001"], [], []], got)
        self.assertIn("T-0001", skip)

    def test_different_failure_reasons_share_the_limit_across_handoffs(self):
        from sampo import core as c
        from sampo import serve
        p, tid, skip = c.find_project(self.repo), "T-0001", serve.Skip()
        for i, reason in enumerate((serve.HOLD_BUSY, serve.HOLD_UNFINISHED, serve.HOLD_REFUSED)):
            serve._hold_out(p, skip, tid, reason, now=0)
            skip = serve.Skip(sorted(skip), json.loads(json.dumps(skip.holds)))
            self.assertEqual(serve._readmits(skip), i)
            if reason == serve.HOLD_UNFINISHED:
                self.move_trunk()
            got = serve._readmit_held(p, skip, now=serve.HELD_RETRY_S)
            self.assertEqual(got, [tid] if i < 2 else [])
        self.assertEqual(serve._hold_reason(skip.holds[tid]), serve.HOLD_BLOCKED)
        self.assertEqual(serve._readmits(skip), 2)
        self.assertEqual(len(c.ledger_events(p, ["run_escalated"])), 1)

    def test_dependency_releases_count_for_the_metric_but_not_the_failure_limit(self):
        from sampo import core as c
        from sampo import serve
        p, tid = c.find_project(self.repo), "T-0001"
        skip = serve.Skip([tid], {tid: [0, "", 1, serve.HOLD_BUSY]})
        serve._hold_out(p, skip, tid, serve.HOLD_OPEN_DEP, now=0)
        skip = serve.Skip(sorted(skip), json.loads(json.dumps(skip.holds)))
        self.assertEqual(serve._readmit_held(p, skip, now=0), [tid])
        self.assertEqual(serve._readmits(skip), 2)
        serve._hold_out(p, skip, tid, serve.HOLD_REFUSED, now=0)
        skip = serve.Skip(sorted(skip), json.loads(json.dumps(skip.holds)))
        self.assertEqual(serve._readmit_held(p, skip, now=serve.HELD_RETRY_S), [tid])
        serve._hold_out(p, skip, tid, serve.HOLD_BUSY, now=0)
        self.assertEqual(serve._hold_reason(skip.holds[tid]), serve.HOLD_BLOCKED)
        self.assertEqual(serve._readmits(skip), 3)

    def handoff(self, p, skip, at, *, accepted=True):
        """Use the run's real handoff file and clock the writing and receiving images separately."""
        from types import SimpleNamespace
        from unittest import mock
        from sampo import serve
        with mock.patch.object(serve, "_exec_lib"), mock.patch.object(serve, "_exec_ready", return_value=True), \
                mock.patch.object(serve, "_exec_self", return_value=accepted), mock.patch.object(serve.time, "time", return_value=at - 1):
            self.assertIs(serve._hand_over(p, SimpleNamespace(), {}, skip, set(), 0, 0), accepted)
        if not accepted:
            self.assertFalse(os.path.exists(serve._handoff_path(p)))
            return
        with mock.patch.object(serve.time, "time", return_value=at):
            hand = serve._handoff_take(p)
            self.assertIsNone(serve._handoff_take(p))
        return serve.Skip(hand["skip"], hand["holds"])

    def test_handed_unfinished_holds_need_a_new_interval_and_a_new_move(self):
        from unittest import mock
        from sampo import core as c, serve
        p, skip = c.find_project(self.repo), serve.Skip()
        serve._hold_unfinished(p, skip, "T-0001", now=0)
        skip.add("T-0002")
        skip.holds["T-0002"] = skip.holds["T-0001"][:3]  # legacy unfinished hold
        self.fm("task", "block", "T-0002", "needs the user")
        self.move_trunk()
        at = serve.HELD_RETRY_S - 60
        with mock.patch.object(serve, "_trunk_tip", wraps=serve._trunk_tip) as tip:
            again = self.handoff(p, skip, at)
        due = at + serve.HELD_RETRY_S
        self.assertEqual(serve._readmit_held(p, again, now=serve.HELD_RETRY_S), [], "only a minute since adoption")
        tip.assert_called_once_with(p)
        self.assertEqual(again.holds["T-0002"], (at, serve._trunk_tip(p), 0))
        self.assertEqual(serve._readmit_held(p, again, now=due), [], "only the pre-exec move")
        self.move_trunk()
        self.assertEqual(serve._readmit_held(p, again, now=due + 1), ["T-0001"])
        self.assertEqual(again, {"T-0002"})

    def test_handoff_preserves_the_shared_three_failure_limit_and_readmit_total(self):
        from sampo import core as c, serve
        p, tid, at = c.find_project(self.repo), "T-0001", 100
        # A dependency release and one failure retry have already been counted.
        skip = serve.Skip([tid], {tid: (0, "old", 2, serve.HOLD_UNFINISHED, 1)})
        again = self.handoff(p, skip, at)
        self.assertEqual(again.holds[tid][2:], skip.holds[tid][2:])
        self.move_trunk()
        due = at + serve.HELD_RETRY_S
        self.assertEqual(serve._readmit_held(p, again, now=due - 1), [])
        self.assertEqual(serve._readmit_held(p, again, now=due), [tid])
        serve._hold_out(p, again, tid, serve.HOLD_REFUSED, now=due)
        third = self.handoff(p, again, due + 1)
        self.assertEqual(serve._hold_reason(third.holds[tid]), serve.HOLD_BLOCKED)
        self.assertEqual(serve._failure_retries(third.holds[tid]), 2)
        self.assertEqual(serve._readmits(third), 3)
        self.assertEqual(serve._readmit_held(p, third, now=due + serve.HELD_RETRY_S), [])
        self.assertEqual(len(c.ledger_events(p, ["run_escalated"])), 1)

    def test_other_clocks_history_exhaustion_and_refused_exec_do_not_restart(self):
        from unittest import mock
        from sampo import core as c, serve
        p, at = c.find_project(self.repo), serve.BUSY_RECHECK_S
        reasons = (serve.HOLD_BUSY, serve.HOLD_REFUSED, serve.HOLD_OPEN_DEP, serve.HOLD_PLAN_GAP, serve.HOLD_BLOCKED)
        holds = {f"T-{i:04d}": (0, "", 0, reason) for i, reason in enumerate(reasons, 1)}
        holds["T-0006"] = (0, "old", serve.HELD_READMITS)
        skip = serve.Skip(holds, holds)
        skip.holds["T-0007"] = (0, "old", 1)  # no longer in skip
        with mock.patch.object(serve, "_trunk_tip") as tip:
            again = self.handoff(p, skip, at)
            self.assertEqual(again.holds, skip.holds)
            self.assertEqual(serve._readmit_held(p, again, now=at), ["T-0001"])
            skip.add("T-0007")
            self.handoff(p, skip, at, accepted=False)
            tip.assert_not_called()
        self.assertEqual(skip.holds["T-0007"], (0, "old", 1))

    def test_unreadable_adoption_tip_needs_an_observed_move_after_recovery(self):
        from unittest import mock
        from sampo import core as c, serve
        p, tid, at = c.find_project(self.repo), "T-0001", 100
        skip = serve.Skip([tid], {tid: (0, "old", 1)})
        with mock.patch.object(serve, "_trunk_tip", return_value=""):
            again = self.handoff(p, skip, at)
        self.assertEqual(again.holds[tid], (at, "", 1))
        due = at + serve.HELD_RETRY_S
        self.assertEqual(serve._readmit_held(p, again, now=due), [])
        self.assertEqual(serve._readmits(again), 1)
        self.move_trunk()
        self.assertEqual(serve._readmit_held(p, again, now=due + 1), [tid])

    def test_interrupted_hold_adoption_keeps_the_handoff_for_recovery(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c, serve
        p = c.find_project(self.repo)
        skip = serve.Skip(["T-0001"], {"T-0001": (0, "old", 1)})
        with mock.patch.object(serve, "_exec_lib"), mock.patch.object(serve, "_exec_ready", return_value=True), \
                mock.patch.object(serve, "_exec_self", return_value=True):
            self.assertTrue(serve._hand_over(p, SimpleNamespace(), {}, skip, set(), 0, 0))
        with mock.patch.object(serve, "_trunk_tip", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                serve._handoff_take(p)
        restored = serve._handoff_take(p)
        self.assertEqual(restored["skip"], ["T-0001"])
        self.assertEqual(restored["holds"]["T-0001"][2], 1)
        self.assertIsNone(serve._handoff_take(p))

    def test_holds_survive_a_handoff(self):
        from sampo import serve
        skip = serve.Skip(["T-0001"], {"T-0001": (5.0, "abc", 2)})
        again = serve.Skip(sorted(skip), json.loads(json.dumps(skip.holds)))  # the handoff file is JSON
        self.assertEqual(again.holds, {"T-0001": (5.0, "abc", 2)})
        self.assertEqual(again, {"T-0001"})

    def test_the_run_metric_row_counts_the_readmits_so_far(self):  # T-12250: the row says how many re-admits the run made
        from sampo import serve
        skip = serve.Skip(["T-0001", "T-0002"], {"T-0001": (5.0, "abc", 2), "T-0002": (6.0, "abd", 1)})
        self.assertEqual(serve._readmits(skip), 3)
        self.assertEqual(serve._readmits(set()), 0)
        path = os.path.join(self.tmp, "run-x.jsonl")
        serve._MetricLog(path, clock=lambda: 0.0).row(1, 2, 3, {"no scope": 1}, readmit=serve._readmits(skip))
        with open(path, encoding="utf-8") as f:
            row = json.loads(f.read().splitlines()[-1])
        self.assertEqual((row["readmit"], row["held"], row["free"]), (3, {"no scope": 1}, 2), row)


class ModelSlots(unittest.TestCase):  # T-4251: a local server's parallel width is probed once, kept per server, dropped on a 429
    def setUp(self):
        import shutil
        import tempfile
        from unittest import mock
        from sampo import models
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        patch = mock.patch.object(models, "state_dir", return_value=self.tmp)
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_learned_width_is_kept_under_the_state_dir_per_endpoint(self):
        from sampo import models
        models._save_learned("127.0.0.1:11434", 4)
        self.assertEqual(models.learned_slots("http://127.0.0.1:11434/v1"), 4)
        self.assertEqual(models.learned_slots("http://127.0.0.1:11434/v1/chat"), 4, "one file per server")
        self.assertIsNone(models.learned_slots("http://127.0.0.1:8766/v1"), "another server has its own width")
        self.assertTrue(os.path.isfile(models._slots_path("127.0.0.1:11434")))
        self.assertTrue(models._slots_path("127.0.0.1:11434").startswith(self.tmp))

    def test_a_single_call_never_probes_only_a_bulk_job_that_asks_for_the_width_does(self):
        # sampo code asks one thing at a time: up to 15 streams of 250 tokens before its first answer bought it nothing
        from unittest import mock
        from sampo import models, shadow
        prof = {"name": "gpu", "kind": "openai", "base_url": "http://127.0.0.1:19870/v1", "model": "m"}
        with mock.patch.object(shadow, "loopback_admit", return_value=True), \
                mock.patch.object(shadow, "loopback_record"), \
                mock.patch.object(models, "_complete", return_value={"text": "hi"}) as sent, \
                mock.patch.object(models, "_probe_stream") as stream:
            self.assertEqual(models.complete(prof, [{"role": "user", "content": "x"}]), {"text": "hi"})
            self.assertEqual((sent.call_count, stream.call_count), (1, 0), "one call asked for, one call sent")
            self.assertGreaterEqual(models.parallel_width(prof), 1)
            self.assertGreater(stream.call_count, 0)

    def test_a_priced_or_keyed_profile_and_a_spent_share_are_never_probed(self):
        from unittest import mock
        from sampo import models, shadow
        prof = {"kind": "openai", "base_url": "http://127.0.0.1:19875/v1"}
        with mock.patch.object(shadow, "loopback_record") as record, mock.patch.object(models, "probe_slots") as probe:
            with mock.patch.object(shadow, "loopback_admit", return_value=True):
                for paid in ({"price": {"in": 1, "out": 2}}, {"key_env": "PROXY_KEY"}):
                    self.assertEqual(models.parallel_width({**prof, **paid}), 1, "a proxy may pass it on to a paid service")
            with mock.patch.object(shadow, "loopback_admit", return_value=False):
                self.assertEqual(models.parallel_width(prof), 1)
        self.assertEqual(models.parallel_width(None), 1)
        probe.assert_not_called()
        record.assert_not_called()

    def test_reusing_the_same_profile_does_not_recalibrate_until_a_429_invalidates_the_width(self):
        from unittest import mock
        from sampo import models, shadow
        prof = {"kind": "openai", "base_url": "http://127.0.0.1:19871/v1"}
        with mock.patch.object(shadow, "loopback_admit", return_value=True), \
                mock.patch.object(shadow, "loopback_record") as record, \
                mock.patch.object(models, "_probe_stream") as stream:
            wide = models.parallel_width(prof)
            first = stream.call_count
            self.assertGreater(first, 0)
            self.assertEqual(models.parallel_width(prof), wide)
            self.assertEqual(stream.call_count, first)
            models.forget_slots(prof["base_url"])
            models.parallel_width(prof)
            self.assertGreater(stream.call_count, first)
        self.assertEqual(record.call_count, 2, "each probe's time counts toward the loopback share")
        self.assertNotIn("slots", prof)

    def test_a_second_cold_caller_uses_the_server_without_starting_another_probe(self):
        from unittest import mock
        from sampo import models, shadow
        prof = {"kind": "openai", "base_url": "http://127.0.0.1:19872/v1"}
        second = []

        def simultaneous(p):
            if probe.call_count == 1:
                second.append(models.parallel_width(dict(p)))

        with mock.patch.object(shadow, "loopback_admit", return_value=True), \
                mock.patch.object(shadow, "loopback_record"), \
                mock.patch.object(models, "probe_slots", side_effect=simultaneous) as probe:
            self.assertEqual(models.parallel_width(prof), 1)
        probe.assert_called_once_with(prof)
        self.assertEqual(second, [1], "the second caller goes on at one stream, it does not wait")

    def test_a_width_published_just_before_the_lock_wins_and_an_explicit_width_skips_discovery(self):
        from unittest import mock
        from sampo import models, shadow
        prof = {"kind": "openai", "base_url": "http://127.0.0.1:19873/v1"}
        with mock.patch.object(shadow, "loopback_admit", return_value=True), \
                mock.patch.object(shadow, "loopback_record"), \
                mock.patch.object(models, "learned_slots", side_effect=[None, None, 2, 2]) as read, \
                mock.patch.object(models, "probe_slots") as probe:
            self.assertEqual(models.parallel_width(prof), 2)
            self.assertEqual(models.parallel_width(dict(prof, slots=3)), 3)
        self.assertEqual(read.call_count, 4)
        probe.assert_not_called()

    def test_a_read_only_width_store_skips_the_probe_and_runs_one_stream(self):
        from unittest import mock
        from sampo import models, shadow
        prof = {"kind": "openai", "base_url": "http://127.0.0.1:19874/v1"}
        with mock.patch.object(shadow, "loopback_admit", return_value=True), \
                mock.patch.object(shadow, "loopback_record"), \
                mock.patch("sampo.core.lock_hold", return_value=None), \
                mock.patch.object(models, "probe_slots") as probe:
            self.assertEqual(models.parallel_width(prof), 1)
        probe.assert_not_called()

    def test_probe_keeps_the_widest_width_that_ran_at_full_speed(self):
        import threading
        import time
        from unittest import mock
        from sampo import models
        prof = {"name": "gpu", "kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "m"}
        lock, inflight = threading.Lock(), [0]

        def server_refusing_above_four(p, *a, **k):  # 429 at a fifth stream at once; full speed up to four
            with lock:
                inflight[0] += 1
                n = inflight[0]
            try:
                if n > 4:
                    raise models.ModelError("HTTP 429", 429)
                time.sleep(0.3)
                return {}
            finally:
                with lock:
                    inflight[0] -= 1
        with mock.patch.object(models, "_complete", side_effect=server_refusing_above_four):
            self.assertEqual(models.probe_slots(prof), 4)
        self.assertEqual(models.learned_slots(prof["base_url"]), 4)
        with open(models._slots_path("127.0.0.1:11434"), encoding="utf-8") as f:  # T-6098: the measured table is kept
            table = json.load(f)["table"]
        self.assertEqual([r["streams"] for r in table], [1, 2, 4], "the refused width has no speed to record")
        self.assertTrue(all(0 < r["tokens_per_s"] <= models.SLOT_PROBE_TOKENS / 0.3 + 1 for r in table), table)

        def server_slowing_above_two(p, *a, **k):  # no 429, but four at once take far longer than one
            with lock:
                inflight[0] += 1
                n = inflight[0]
            try:
                time.sleep(0.3 if n <= 2 else 1.0)
                return {}
            finally:
                with lock:
                    inflight[0] -= 1
        models._SLOT_BACKOFF.clear()
        with mock.patch.object(models, "_complete", side_effect=server_slowing_above_two):
            self.assertEqual(models.probe_slots(prof), 2, "four at once ran past 1.5 times one stream: not kept")

    def test_an_explicit_slots_in_models_json_wins_and_cloud_profiles_are_never_probed(self):
        from unittest import mock
        from sampo import models
        models._save_learned("127.0.0.1:11434", 8)
        raw = {"kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "m"}
        self.assertEqual(models._profile("gpu", raw, "x")["slots"], 8, "a learned width is read into slots")
        self.assertEqual(models._profile("gpu", {**raw, "slots": 3}, "x")["slots"], 3, "models.json wins")
        cloud = {"name": "cloud", "kind": "openai", "base_url": "https://api.example.test/v1", "model": "m"}
        with mock.patch.object(models, "probe_slots") as probe:
            self.assertEqual(models.parallel_width(cloud), 1)
        probe.assert_not_called()

    def test_a_429_drops_the_learned_width_so_the_next_use_probes_again(self):
        import io
        import urllib.error
        from unittest import mock
        from sampo import models
        url = "http://127.0.0.1:11434/v1/chat/completions"
        models._save_learned("127.0.0.1:11434", 8)
        err = urllib.error.HTTPError(url, 429, "busy", {}, io.BytesIO(b"busy"))
        token = models._SINGLE_ATTEMPT.set(True)  # no 429 wait in this test
        try:
            with mock.patch.object(models, "_OPENER") as opener:
                opener.open.side_effect = err
                with self.assertRaises(models.ModelError):
                    models._post(url, {"model": "m"}, {}, 5, None)
        finally:
            models._SINGLE_ATTEMPT.reset(token)
        self.assertIsNone(models.learned_slots(url), "the width is gone, so the next use probes")


class OverdueStarts(unittest.TestCase):  # T-6410: a lane start blocked before its session is named once it is overdue
    def test_a_start_blocked_on_an_event_is_overdue_until_it_returns(self):
        import threading
        from concurrent.futures import ThreadPoolExecutor
        from types import SimpleNamespace
        from sampo import serve
        gate = threading.Event()
        pool = ThreadPoolExecutor(1)
        self.addCleanup(pool.shutdown, True)
        self.addCleanup(gate.set)  # runs first (LIFO), so the pool's thread is free to end
        b = SimpleNamespace(id="T-1")
        fut = pool.submit(gate.wait, 30)
        starting, since = {fut: (b, None)}, {fut: 0.0}
        self.assertEqual(serve._overdue_starts(since, starting, now=1.0, limit=5), [], "not yet past its limit")
        self.assertEqual(serve._overdue_starts(since, starting, now=10.0, limit=5), [b], "blocked past its limit")
        gate.set()
        fut.result(timeout=10)
        self.assertEqual(serve._overdue_starts(since, starting, now=10.0, limit=5), [], "a returned start is not overdue")


class SpendHoldBothStarts(unittest.TestCase):
    """T-6504: the runner's builder starts, the pool's and the single session's, hold when the group, project or period
    spend budget refuses, and say why. Only the helper runs; the two call sites are checked in the source."""

    def test_spend_hold_returns_the_budget_refusal_for_builders(self):
        from unittest import mock
        from sampo import budget, serve
        p = mock.Mock(spec=["slug"], slug="proj")  # a slug alone: no folder, so no contract
        with mock.patch.object(budget, "spend_refusal", return_value="budget: builder period cap") as sr:
            self.assertEqual(serve._spend_hold(p, "T-1"), "budget: builder period cap")
        self.assertEqual(sr.call_args[0][:2], ("builder", "proj"))
        with mock.patch.object(budget, "spend_refusal", return_value=""):
            self.assertEqual(serve._spend_hold(p, "T-1"), "")

    def test_pool_and_single_session_starts_both_consult_it(self):
        import ast
        from sampo import serve
        with open(serve.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        def calls_it(name):
            fn = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
            return bool(fn) and any(isinstance(x, ast.Call) and getattr(x.func, "id", "") == "_spend_hold" for x in ast.walk(fn[0]))
        self.assertTrue(calls_it("_run_pool"), "the pool's start checks the spend budgets before its launch")
        self.assertTrue(calls_it("_launch_serial"), "the single session's launch checks them under the project lock")


if __name__ == "__main__":
    unittest.main()
