"""T-5774: lanes.lane_fn_overlap (T-5725) unpacked _defs as three values after T-5682 made it return four, so `sampo lane
brief` raised ValueError for any task with a code scope. A scoped Python file plus another lane changing one of its defs
gives the warning line."""
# map-links: plugin/lib/sampo/lanes.py
import contextlib
import glob
import io
import json
import os
import re
import shlex
import subprocess
import time
import types
import unittest
from unittest import mock

from helpers import PLUGIN, ForemanTestCase, read_text
from test_big_run import Base as BigBase
from test_lane_land import LandCase
from test_lane_train import first

from sampo import big
from sampo import core as c
from sampo import lanes

G = ["git", "-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "commit.gpgsign=false"]


class FnOverlap(ForemanTestCase):
    def git(self, cwd, *a):
        return subprocess.run(G + list(a), cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()

    def test_fn_overlap_warns_for_a_def_another_lane_changes_instead_of_raising(self):
        main = os.path.join(self.tmp, "main")
        os.makedirs(main)
        self.git(main, "init", "-q")
        with open(os.path.join(main, "a.py"), "w") as f:
            f.write("def keep():\n    return 1\n\n\ndef frobnicate():\n    return 2\n")
        self.git(main, "add", "-A")
        self.git(main, "commit", "-qm", "base")
        base = self.git(main, "rev-parse", "HEAD")
        lane = os.path.join(self.tmp, "lane")
        self.git(main, "worktree", "add", "-q", "-b", "other", lane)
        with open(os.path.join(lane, "a.py"), "w") as f:
            f.write("def keep():\n    return 1\n\n\ndef frobnicate():\n    return 3\n")
        self.git(lane, "commit", "-qam", "change frobnicate")
        step = types.SimpleNamespace(text="make `frobnicate` faster")
        mine = types.SimpleNamespace(id="T-1", title="Speed up frobnicate", meta={"scope": ["a.py"]}, steps=lambda: [step])
        other = types.SimpleNamespace(id="T-2", title="Other work", status="active", meta={"lane": lane})
        out = lanes.lane_fn_overlap(None, mine, main, base, [mine, other])
        self.assertEqual(len(out), 1, out)
        self.assertIn("frobnicate in a.py", out[0])
        self.assertIn("T-2", out[0])


def real(n):
    """A verify command that names test_real_N with -k, so the T-6361 gate reads a selected test, and that prints a canned
    "Ran N tests" line (python3 -c ignores -k; it proves nothing about the run). AlreadyTrue.encode commits test_real_N
    so the test is real in the repo (T-6361: a run naming no test encodes no change, so it is briefed, never closed)."""
    return f"python3 -c 'print(\"Ran {n} tests in 0.1s\"); print(\"OK\")' -k test_real_{n}"


RED = "python3 -c 'import sys; sys.exit(3)'"


class AlreadyTrue(ForemanTestCase):
    """T-6063: before a brief is written, each criterion's verify runs on a clean checkout of trunk's HEAD. All of them
    real test runs that passed: the task closes with those runs as its evidence and no builder is launched. A mix: the
    brief lists only the criteria not proven. A run that measured nothing (zero tests, a -k that matched nothing, `true`,
    `test -f`, grep, echo) or timed out is never green."""

    ON = {"FOREMAN_BRIEF_VERIFY": "on"}

    def setUp(self):
        super().setUp()
        self.fm("init")

    def task(self, *verifies, tier="S"):
        acs = []
        for i, v in enumerate(verifies, 1):
            acs += ["--ac", f"criterion {i} holds :: {v}"]
        tid = json.loads(self.fm("task", "new", "Already true work", "--type", "FEATURE", "--tier", tier, *acs,
                                 "--step", "build it", "--json").stdout)["id"]
        self.encode(*verifies)
        return tid

    def encode(self, *verifies):
        """T-6361: a green verify closes a task only when its test was added after the task was created. Commit each
        test_real_N that a verify selects now, dated a minute ahead so its commit is after the task's created stamp."""
        for n in sorted({int(m) for v in verifies for m in re.findall(r"-k test_real_(\d+)", v)}):
            name = f"test_real_{n}.py"
            if os.path.exists(os.path.join(self.repo, name)):  # committed for an earlier task of this test
                continue
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(f"def test_real_{n}():\n    pass\n")
            when = f"{int(time.time()) + 60} +0000"
            env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
            subprocess.run(G + ["add", name], cwd=self.repo, check=True, env=env)
            subprocess.run(G + ["commit", "-qm", f"{name}: the criterion's test (T-6361)"], cwd=self.repo, check=True, env=env)

    def brief(self, tid, env=None, *flags):
        r = self.fm("lane", "brief", tid, *flags, "--json", env={**self.ON, **(env or {})}, check=False)
        return r, (json.loads(r.stdout) if r.stdout.strip().startswith("{") else {})

    def stored(self, tid):
        return c.find_brief(c.find_project(self.repo), tid)

    def test_every_criterion_green_closes_the_task_with_the_runs_as_evidence_and_no_builder(self):
        tid = self.task(real(1), real(2))
        r, out = self.brief(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(out.get("closed"), out)
        self.assertFalse(out.get("path"), out)  # no brief file, no Agent call
        b = self.stored(tid)
        self.assertEqual(b.status, "done", r.stderr)
        ev = b.evidence()
        for n in (1, 2):  # each criterion's own run, fm's (never typed), green
            mine = [l for l in ev if l.startswith(f"- (ac {n}) `{real(n)}` → exit 0")]
            self.assertTrue(mine and "[ran]" in mine[0] and "✗" not in mine[0], ev)
        self.assertFalse([l for l in ev if "✗" in l], ev)
        self.assertTrue(all(a.checked for a in b.acceptance()))

    def test_the_close_says_what_happened_no_change_and_the_runs_on_head(self):
        tid = self.task(real(1))
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=self.repo, capture_output=True,
                             text=True).stdout.strip()
        r, out = self.brief(tid)
        self.assertTrue(out.get("closed"), (r.stderr, out))
        text = " ".join(self.fm("task", "show", tid).stdout.split())
        self.assertIn("no change was made", text)
        self.assertIn(f"verified on HEAD {sha}", text)

    def test_a_plan_gap_refuses_the_brief_before_the_criteria_run_on_head(self):  # T-7835: three briefs ran ~5 min, then refused
        """T-7835: the cheap plan gate runs before the criteria are run on HEAD. A task with no step (a plan gap) whose
        criteria are green is refused, not closed as already true: the verify never decided it, and the task stays planned."""
        self.encode(real(1))
        tid = json.loads(self.fm("task", "new", "Gapped work", "--type", "FEATURE", "--tier", "S",
                                 "--ac", f"criterion 1 holds :: {real(1)}", "--json").stdout)["id"]
        r, out = self.brief(tid)
        self.assertNotEqual(r.returncode, 0, (r.stdout, r.stderr))
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(self.stored(tid).status, "planned")
        self.assertIn("step", r.stdout + r.stderr)

    def test_a_mixed_list_briefs_only_the_red_criteria(self):
        tid = self.task(real(1), RED)
        r, out = self.brief(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(out.get("red"), [2], out)
        self.assertEqual(out.get("green"), [1], out)
        with open(out["path"]) as f:
            text = f.read()
        crit = text.split("## Acceptance criteria", 1)[1].split("\n## ", 1)[0]
        self.assertIn("sys.exit(3)", crit)
        self.assertNotIn("Ran 1 tests", crit)  # the green criterion is not listed...
        self.assertIn("Criteria 1 already pass on HEAD", crit)  # ...and the brief says so
        b = self.stored(tid)
        self.assertEqual(b.status, "planned")
        self.assertFalse(any(a.checked for a in b.acceptance()))  # nothing is ticked: the builder's close re-runs them
        ev = b.evidence()  # T-6158: the red criterion's brief-time run is recorded as evidence, the green one is not
        self.assertEqual(len(ev), 1, ev)
        self.assertIn("(ac 2)", ev[0], ev)

    def test_a_red_criterion_that_exits_0_without_a_real_run_still_records_its_brief_run(self):  # T-6670 (T-6158)
        tid = self.task("true")  # exit 0 with no test run: red on HEAD, its result carries no ✗ of its own
        r, out = self.brief(tid)
        self.assertEqual(out.get("red"), [1], out)
        ev = self.stored(tid).evidence()
        self.assertEqual(len(ev), 1, ev)
        self.assertIn("✗ red on HEAD", ev[0], ev)  # T-8485: a red run is recorded as red, whatever its exit code

    def test_the_criteria_filter_lists_all_when_nothing_passes(self):
        tid = self.task(RED, "python3 -c 'import sys; sys.exit(4)'")
        r, out = self.brief(tid)
        self.assertEqual(out.get("red"), [1, 2], out)
        with open(out["path"]) as f:
            crit = f.read().split("## Acceptance criteria", 1)[1].split("\n## ", 1)[0]
        self.assertIn("sys.exit(3)", crit)
        self.assertIn("sys.exit(4)", crit)
        self.assertNotIn("already pass on HEAD", crit)

    def test_a_run_that_ran_zero_tests_is_red(self):
        tid = self.task("echo 'Ran 0 tests in 0.000s'; echo OK")
        r, out = self.brief(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(out.get("red"), [1], out)
        self.assertEqual(self.stored(tid).status, "planned")

    def test_a_k_filter_that_matched_nothing_is_red(self):
        tid = self.task("echo 'run.py: no test matches test_x -k Nothing'; exit 1", "echo 'no tests ran in 0.01s'")
        r, out = self.brief(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(out.get("red"), [1, 2], out)

    def test_a_timeout_is_red(self):
        tid = self.task("sleep 30")
        r, out = self.brief(tid, env={"FOREMAN_BRIEF_VERIFY_S": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(out.get("red"), [1], out)
        self.assertEqual(self.stored(tid).status, "planned")

    def test_a_vacuous_verify_never_closes_a_task(self):
        self.fm("lane", "max", "20")  # each brief takes a builder slot
        for cmd in ("true", "test -f README.md", "grep -q . README.md", "echo hello", "echo 'Ran 4 tests in 0.1s'"):
            with self.subTest(cmd=cmd):
                tid = self.task(cmd)
                r, out = self.brief(tid)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertFalse(out.get("closed"), out)
                self.assertEqual(out.get("red"), [1], out)
                self.assertEqual(self.stored(tid).status, "planned")

    def test_a_vacuous_criterion_beside_a_real_one_stays_in_the_brief(self):
        tid = self.task(real(1), "true")
        r, out = self.brief(tid)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual((out.get("green"), out.get("red")), ([1], [2]), out)

    def test_an_m_task_all_green_closes_too(self):
        extra = ["--interpretation", "Reading 1: a. Reading 2: b.", "--approach",
                 "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a"]
        tid = json.loads(self.fm("task", "new", "Already true M", "--type", "FEATURE", "--tier", "M", "--ac",
                                 f"it holds :: {real(1)}", "--step", "build it", *extra, "--json").stdout)["id"]
        self.encode(real(1))
        r, out = self.brief(tid)
        self.assertTrue(out.get("closed"), (r.stderr, out))
        self.assertEqual(self.stored(tid).status, "done")

    def test_the_verifies_run_in_a_clean_checkout_of_head_not_the_main_one(self):
        """An untracked file in the main checkout is not HEAD: a verify that needs it is red."""
        with open(os.path.join(self.repo, "untracked.txt"), "w") as f:
            f.write("x\n")
        tid = self.task("python3 -c 'import os; assert os.path.exists(\"untracked.txt\"); print(\"Ran 2 tests in 0.1s\")'")
        r, out = self.brief(tid)
        self.assertFalse(out.get("closed"), (r.stderr, out))
        self.assertEqual(out.get("red"), [1], out)

    def test_a_changed_tracked_file_in_main_is_not_head_either(self):
        with open(os.path.join(self.repo, "README.md"), "a") as f:
            f.write("changed-in-the-working-tree\n")
        tid = self.task("python3 -c 'assert \"changed-in-the-working-tree\" in open(\"README.md\").read(); print(\"Ran 2 tests in 0.1s\")'")
        r, out = self.brief(tid)
        self.assertFalse(out.get("closed"), (r.stderr, out))
        self.assertTrue(out.get("path"), (r.stderr, out))
        self.assertEqual(out.get("red"), [1], out)

    def test_a_file_a_verify_creates_turns_nothing_red_and_leaves_no_trace(self):
        tid = self.task(f"touch made_by_verify.txt; {real(1)}", real(2))
        r, out = self.brief(tid)
        self.assertTrue(out.get("closed"), (r.stderr, out))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "made_by_verify.txt")))
        wts = subprocess.run(["git", "worktree", "list"], cwd=self.repo, capture_output=True, text=True).stdout.splitlines()
        self.assertEqual(len(wts), 1, wts)  # the scratch checkout of HEAD is removed

    def test_a_skipped_check_says_why_on_stderr(self):
        a, b = self.task(real(1)), self.task(real(2))
        host = json.loads(self.fm("batch", a, b, "--json").stdout)["id"]
        for tid, word in ((host, "batch"), (a, "batch")):
            r, out = self.brief(tid)
            self.assertFalse(out.get("closed"), out)
            self.assertIn("not run on HEAD", r.stderr, (tid, r.stderr))
            self.assertIn(word, r.stderr)

    def test_a_plain_s_task_is_checked(self):
        tid = self.task(real(1))
        r, out = self.brief(tid)
        self.assertNotIn("not run on HEAD", r.stderr)
        self.assertTrue(out.get("closed"), out)

    def test_brief_ready_closes_the_true_one_and_briefs_the_other(self):
        done = self.task(real(1))
        todo = self.task(RED)
        r = self.fm("lane", "brief", "--ready", "--no-batch", "--json", env=self.ON)
        out = json.loads(r.stdout)
        self.assertEqual(out["closed"], [done], out)
        self.assertEqual([x["id"] for x in out["briefed"]], [todo], out)
        self.assertEqual(self.stored(done).status, "done")

    def test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked(self):
        slow = self.task(f"sleep 3; {real(1)}")
        late = self.task(real(2))
        r = self.fm("lane", "brief", "--ready", "--no-batch", "--json", env={**self.ON, "FOREMAN_BRIEF_SWEEP_S": "1"})
        out = json.loads(r.stdout)
        self.assertEqual(out["unchecked"], [late], out)  # the first one spent the sweep's time; the second is briefed as is
        self.assertEqual(sorted(x["id"] for x in out["briefed"]), sorted([slow, late]), out)
        self.assertEqual(out["closed"], [], out)
        self.assertEqual(self.stored(late).status, "planned")
        self.assertIn(late, r.stdout)

    def test_the_check_is_off_with_the_env_switch_and_with_no_verify(self):
        tid = self.task(real(1))
        r, out = self.brief(tid, env={"FOREMAN_BRIEF_VERIFY": "off"})
        self.assertFalse(out.get("closed"), out)
        self.assertTrue(out.get("path"), out)
        self.assertEqual(self.stored(tid).status, "planned")
        tid2 = self.task(real(1))
        r, out = self.brief(tid2, None, "--no-verify")
        self.assertFalse(out.get("closed"), (r.stderr, out))
        self.assertTrue(out.get("path"), out)

    def test_a_race_is_never_closed_as_already_true(self):
        """lane race briefs every side through builder_brief: a side that closed would leave the race without a brief."""
        tid = self.task(real(1), "test -f win.txt")  # a race wants a check that fails now; the green one is what a close would have used
        r = self.fm("lane", "race", tid, "--json", env=self.ON)
        out = json.loads(r.stdout)
        self.assertEqual(self.stored(tid).status, "planned", (r.stdout, r.stderr))
        self.assertEqual(self.stored(out["race"]).status, "planned")
        for t in (tid, out["race"]):  # each side has its brief file: a builder can be launched
            self.assertTrue(os.path.exists(out["briefs"][t]), out)

    def big(self, *verifies):
        """A task whose criteria are ~1.3k chars each, so eight of them are past the size cap (T-6047)."""
        args = ["task", "new", "Big already true", "--type", "FEATURE", "--tier", "S", "--step", "build it", "--json"]
        for i, v in enumerate(verifies, 1):
            args += ["--ac", f"criterion {i} " + "word " * 250 + f":: {v}"]
        tid = json.loads(self.fm(*args).stdout)["id"]
        self.encode(*verifies)
        return tid

    def test_an_all_green_task_past_the_size_cap_closes_and_is_never_size_checked(self):
        tid = self.big(*[real(n) for n in range(1, 9)])
        r, out = self.brief(tid)
        self.assertTrue(out.get("closed"), (r.stderr, out))
        self.assertEqual(self.stored(tid).status, "done")

    def test_the_size_cap_reads_the_reduced_brief_of_a_mixed_task(self):
        tid = self.big(*[real(n) for n in range(1, 8)], RED)  # ~10k chars whole, ~1.4k once the 7 green ones are dropped
        r, out = self.brief(tid)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(out.get("red"), [8], out)
        self.assertTrue(os.path.exists(out["path"]), out)

    def test_a_mixed_task_still_past_the_size_cap_after_the_reduction_is_refused(self):
        tid = self.big(real(1), *[RED] * 7)  # one green one dropped: seven red are still ~9k chars
        r, out = self.brief(tid)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("--oversize", r.stderr)
        self.assertEqual(self.stored(tid).status, "planned")

    def test_a_resume_that_finds_no_branch_briefs_anew_and_is_never_closed_as_already_true(self):
        tid = self.task(real(1))
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        from sampo import bus
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["builder"] = c.now()
        b.meta["builder_proc"] = f"{bus.host_id()}|999999999|1"
        c.save_brief(p, b)
        git = lambda *a, cwd=self.repo: subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True, check=True)
        branch = git("rev-parse", "--abbrev-ref", "HEAD", cwd=path).stdout.strip()
        git("worktree", "remove", "--force", path)
        git("branch", "-D", branch)  # no lane, no branch: resume briefs from HEAD, as for a new task
        r = self.fm("lane", "resume", tid, "--json", env=self.ON)
        self.assertNotEqual(self.stored(tid).status, "done", (r.stdout, r.stderr))
        self.assertNotIn("already true", r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(p.dir, "audits", f"{tid}.builder.md")), (r.stdout, r.stderr))


class SizeCap(ForemanTestCase):
    """T-6047: a builder brief whose task-owned text is past the cap is refused at plan time, with the split printed."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    TITLE = 'Cap "probe" $HOME it\'s `x`'  # what a printed command must quote

    def mk(self, n_ac, width, title=None, steps=3):
        args = ["task", "new", title or self.TITLE, "--type", "FEATURE", "--tier", "S", "--json"]
        for i in range(steps):
            args += ["--step", f"do part {i + 1}"]
        for i in range(n_ac):
            args += ["--ac", f"criterion {i + 1} " + "word " * width + ":: true"]
        return json.loads(self.fm(*args).stdout)["id"]

    def project(self):
        return c.find_project(self.repo)

    def brief_path(self, tid):
        return os.path.join(self.project().dir, "audits", f"{tid}.builder.md")

    def refused(self, tid, *more):
        r = self.fm("lane", "brief", tid, *more, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(self.brief_path(tid)), "a refused brief is not written")
        return r.stdout + r.stderr

    def test_over_the_cap_is_refused_with_the_split_and_the_measured_reason(self):
        tid = self.mk(8, 250)  # eight criteria of ~1.3k chars: ~10k of the task's own text
        out = self.refused(tid)
        self.assertIn("93%", out)
        self.assertIn("48%", out)
        self.assertIn("part 1/", out)
        self.assertIn("part 2/", out)
        self.assertIn("--depends", out, "the parts are chained")
        self.assertIn("--oversize", out, "the override is named")
        self.assertTrue(int(re.findall(r"part \d+/(\d+)", out)[0]) >= 2, out)
        for size in re.findall(r"~(\d+) chars", out):
            self.assertLessEqual(int(size), lanes.OWN_CAP, out)

    def test_the_printed_script_runs_and_makes_chained_parts_that_each_fit(self):
        tid = self.mk(8, 250)
        out = self.refused(tid)
        script = re.search(r"sh (\S+)", out).group(1).strip("'")
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1", FOREMAN_DOCTOR_BENCH="0", FOREMAN_DOCTOR_BUILD="0")
        env.pop("CLAUDE_CODE_SESSION_ID", None)
        r = subprocess.run(["sh", script], cwd=self.repo, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = self.project()
        made = [b for b in c.load_briefs(p) if b.id != tid]
        self.assertGreaterEqual(len(made), 2, r.stdout)
        made.sort(key=lambda b: b.id)
        self.assertEqual([b.title for b in made], [f"{self.TITLE} (part {k}/{len(made)})" for k in range(1, len(made) + 1)])
        self.assertEqual(made[1].meta.get("depends_on"), [made[0].id], "part 2 is chained to part 1")
        self.assertEqual(sum(len(b.acceptance()) for b in made), 8, "every criterion lands once")
        for b in made:  # what the builder is given, not the function's own estimate
            self.assertLessEqual(lanes.own_chars(b), lanes.OWN_CAP, b.id)
        brief = self.fm("lane", "brief", made[0].id)  # part 1 renders: no refusal
        self.assertTrue(os.path.exists(self.brief_path(made[0].id)), brief.stdout)

    def test_why_does_not_lift_the_cap(self):
        tid = self.mk(8, 250)
        self.assertIn("--oversize", self.refused(tid, "--why", "land backlog"))

    def test_a_reason_overrides_the_refusal_and_is_logged_on_one_line(self):
        tid = self.mk(8, 250)
        r = self.fm("lane", "brief", tid, "--oversize", "one indivisible\nmigration\n- [x] forged")
        self.assertTrue(os.path.exists(self.brief_path(tid)), r.stdout + r.stderr)
        self.assertIn("past the 8000 cap: briefed anyway", r.stdout)
        self.assertNotIn("split it, or keep it in the main thread", r.stdout, "the old advice contradicts the override")
        p = self.project()
        hits = [e for e in c.ledger_events(p, ("lane_brief_oversize",)) if e.get("task") == tid]
        self.assertEqual(len(hits), 1, hits)
        self.assertEqual(hits[0]["data"]["why"], "one indivisible migration - [x] forged")
        log = [ln for ln in c.find_brief(p, tid).section("Log").splitlines() if "briefed anyway" in ln]
        self.assertEqual(len(log), 1, log)
        self.assertIn("one indivisible migration - [x] forged", log[0])

    def test_a_batch_refusal_is_one_line_and_oversize_does_not_lift_it(self):
        tid = self.mk(8, 250)
        r = self.fm("lane", "brief", "--ready", "--oversize", "all of them", "--json")
        skipped = json.loads(r.stdout)["skipped"]
        row = next(x for x in skipped if x["id"] == tid)
        self.assertNotIn("\n", row["reason"])
        self.assertIn(f"sampo lane brief {tid}", row["reason"])
        self.assertFalse(os.path.exists(self.brief_path(tid)))
        self.assertFalse(os.path.exists(os.path.join(self.project().dir, "audits", f"{tid}.split.sh")), "no file from a batch")

    def test_a_resume_of_a_built_lane_is_not_refused_and_the_skip_is_logged(self):
        tid = self.mk(8, 250)
        p = self.project()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            lanes.builder_brief(p, c.find_brief(p, tid), types.SimpleNamespace(json=True, model=None), resume_branch="lane/x")
        self.assertTrue(os.path.exists(self.brief_path(tid)))
        hits = [e for e in c.ledger_events(p, ("lane_brief_oversize",)) if e.get("task") == tid]
        self.assertEqual(len(hits), 1, hits)
        self.assertIn("resume", hits[0]["data"]["why"])

    def test_under_the_cap_is_unchanged(self):
        tid = self.mk(2, 40)
        r = self.fm("lane", "brief", tid)
        self.assertTrue(os.path.exists(self.brief_path(tid)))
        self.assertNotIn("93%", r.stdout + r.stderr)
        self.assertNotIn("part 1/", r.stdout + r.stderr)
        self.assertEqual(c.ledger_events(self.project(), ("lane_brief_oversize",)), [])

    def test_the_split_packs_criteria_and_steps_in_order_each_part_under_the_cap(self):
        tid = self.mk(8, 250, steps=5)
        parts = lanes.split_criteria(c.find_brief(self.project(), tid), lanes.OWN_CAP)
        self.assertGreaterEqual(len(parts), 2)
        self.assertEqual([a.n for g in parts for a in g["acs"]], list(range(1, 9)), "every criterion once, in order")
        self.assertEqual([s.n for g in parts for s in g["steps"]], list(range(1, 6)), "every step once, in order")
        for g in parts:
            self.assertLessEqual(g["chars"], lanes.OWN_CAP)

    def test_no_split_names_what_is_too_big(self):
        one = self.mk(1, 1700)  # one criterion of ~8.5k chars: nothing to split by
        self.assertIn("nothing to split by", self.refused(one))
        shared = self.mk(3, 250, title="Shared heavy")
        self.fm("task", "set", shared, "--section", "Interpretation", "--text", "reading " * 1000)
        out = self.refused(shared)
        self.assertIn("every part repeats them", out)
        self.assertNotIn("nothing to split by", out)


class SplitScriptQuoting(ForemanTestCase):
    """T-6074: the split script quotes already-redacted values and is never redacted again: brief text never runs as shell,
    and a secret next to a quote is still redacted (a pattern run over the quoted script misses password='x')."""

    SECRET = "hunter2hunter2"
    TOKEN = "ghp_" + "Ab1" * 8  # a made-up token shape

    def brief(self):
        sec = {"Raw request": f"don't leak password='{self.SECRET}' or $(touch PWN_RAW)\nsecond line `touch PWN_BT`; touch PWN_SEMI",
               "Interpretation": f"token: \"{self.TOKEN}\" it's \\ done", "Approach (options → choice → why)": "x'; touch PWN_APP; '"}
        return types.SimpleNamespace(
            id="T-9001", title="Fix $(touch PWN_TITLE) `touch PWN_T2`; touch PWN_T3 it's", type="FIX", tier="S",
            meta={"scope": ["a b;touch PWN_SC", "c'd"], "depends_on": ["T-1; touch PWN_DEP"]}, section=lambda name: sec.get(name, ""))

    def parts(self):
        t = types.SimpleNamespace
        key = "-----BEGIN PRIVATE KEY-----"
        return [{"acs": [t(text=f"ac1 password='{self.SECRET}'"), t(text=key), t(text="between $(touch PWN_AC) `touch PWN_AC2`; x"),
                         t(text="-----END PRIVATE KEY-----")], "steps": [t(text="step '; touch PWN_ST; ' \"q\"")]},
                {"acs": [t(text="://u:p'w$(touch PWN_URL)@host and 'tail")], "steps": [t(text="plain step")]}]

    def written(self):
        stub = os.path.join(self.tmp, "plug", "bin")
        os.makedirs(stub)
        log = os.path.join(self.tmp, "argv.log")
        with open(os.path.join(stub, "sampo"), "w") as f:
            f.write(f'#!/bin/sh\nprintf "%s\\0" "$@" >> {log}\nprintf "\\001" >> {log}\n'
                    f'echo x >> {log}.n\necho "T-90$(wc -l < {log}.n | tr -d " ") made"\n')
        os.chmod(os.path.join(stub, "sampo"), 0o755)
        p = types.SimpleNamespace(slug="proj", dir=os.path.join(self.tmp, "pdir"))
        with mock.patch.object(c, "PLUGIN_ROOT", os.path.join(self.tmp, "plug")):
            return lanes._split_script(p, self.brief(), self.parts()), log

    def test_values_are_redacted_then_quoted_and_the_script_runs_none_of_them(self):
        path, log = self.written()
        with open(path) as f:
            script = f.read()
        self.assertNotIn(self.SECRET, script, "the secret next to a quote is redacted")
        self.assertNotIn(self.TOKEN, script)
        self.assertIn("[REDACTED]", script)
        work = os.path.join(self.tmp, "work")
        os.makedirs(work)
        r = subprocess.run(["sh", path], cwd=work, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([x for x in os.listdir(work) if x.startswith("PWN")], [], "brief text ran as shell")
        self.assertEqual([x for x in os.listdir(self.tmp) if x.startswith("PWN")], [])
        with open(log, "rb") as f:
            calls = [x.decode().split("\0")[:-1] for x in f.read().split(b"\x01")[:-1]]
        self.assertEqual(len(calls), 2, calls)
        flat = "\n".join("\0".join(x) for x in calls)
        self.assertNotIn(self.SECRET, flat)
        self.assertNotIn(self.TOKEN, flat)
        b, parts = self.brief(), self.parts()
        red = c.redact
        first = calls[0]
        self.assertEqual(first[:5], ["-p", "proj", "task", "new", red(f"{b.title} (part 1/2)")])
        self.assertEqual(first[first.index("--scope") + 1], red("a b;touch PWN_SC"))
        self.assertEqual(first[first.index("--depends") + 1], "T-1; touch PWN_DEP", "part 1 keeps the task's own depends")
        self.assertEqual(first[first.index("--raw") + 1], red(b.section("Raw request").strip()))
        self.assertEqual(first[first.index("--approach") + 1], "x'; touch PWN_APP; '")
        acs = [first[i + 1] for i, x in enumerate(first) if x == "--ac"]
        self.assertEqual(acs, [red(a.text) for a in parts[0]["acs"]], "each field alone: no pattern ran across two of them")
        self.assertEqual([first[i + 1] for i, x in enumerate(first) if x == "--step"], [parts[0]["steps"][0].text])
        second = calls[1]
        self.assertEqual(second[second.index("--depends") + 1], "T-901", "part 2 follows the id part 1 printed")
        self.assertEqual([second[i + 1] for i, x in enumerate(second) if x == "--scope"], ["a b;touch PWN_SC", "c'd"])
        self.assertEqual([second[i + 1] for i, x in enumerate(second) if x == "--ac"], [red(parts[1]["acs"][0].text)])

    def test_every_command_line_reads_back_with_shlex_and_a_misquoted_value_is_never_written(self):
        path, _ = self.written()
        with open(path) as f:
            script = f.read()
        words = shlex.split(script, comments=True)  # raises on an unbalanced quote anywhere
        self.assertIn("exit", words)
        self.assertEqual(script.count("\nO1=$("), 1)
        other = os.path.join(self.tmp, "pdir2")
        p = types.SimpleNamespace(slug="proj", dir=other)
        with mock.patch.object(lanes.shlex, "quote", lambda v: v), self.assertRaises(c.PolicyError):
            lanes._split_script(p, self.brief(), self.parts())
        self.assertFalse(os.path.exists(os.path.join(other, "audits", "T-9001.split.sh")))


MOD_PY = ("def alpha(x):\n    return x + 1\n\n\ndef beta(y):\n    return alpha(y) * 2\n\n\nclass Gamma:\n"
          "    def run(self):\n        return beta(1)\n")
TEST_MOD_PY = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_beta(self):\n        self.assertEqual(1, 1)\n"
LOCAL_STUB = {"name": "stub-local", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "sessions": 2}


class WorkingSet(ForemanTestCase):
    """T-6062: `sampo lane brief` has a cheap explorer write a working-set note (files, symbols with line ranges, tests):
    the local model first (one of its session slots), Haiku when the endpoint is down or out of slots, a static note
    last. Every path, symbol and test is checked against the base before the note is embedded at the start of the
    builder brief; a note that fails is left out, never repaired and never replaced."""

    repo_seed = ("seed", (("pkg/mod.py", MOD_PY), ("tests/test_mod.py", TEST_MOD_PY)))
    GOOD = {"ranges": [{"path": "pkg/mod.py", "symbol": "beta"}], "tests": ["python3 tests/test_mod.py"]}
    DOWN = ValueError("no local model answered: connection refused")

    def setUp(self):
        super().setUp()
        from sampo import callcards, ideas, louhi, models, workset
        self.workset = workset
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Tweak beta", "--type", "FEATURE", "--tier", "S", "--scope",
                                      "pkg/mod.py", "--step", "change `beta` in pkg/mod.py", "--ac",
                                      "beta doubles :: python3 tests/test_mod.py", "--json").stdout)["id"]
        self.p = c.find_project(self.repo)
        env = mock.patch.dict(os.environ, {"FOREMAN_WORKSET": "on",
                                           "SAMPO_SESSION_SLOTS_DIR": os.path.join(self.tmp, "slots")})
        env.start()
        self.addCleanup(env.stop)
        self.prompts, self.local = [], dict(self.GOOD)  # self.local: the dict the stub model answers, or an exception
        self.haiku = {"text": json.dumps(self.GOOD), "model": "haiku", "usage": {"input": 900, "output": 60}}
        self.haiku_calls = []

        def ask(card, prompt):
            self.prompts.append(prompt)
            if isinstance(self.local, BaseException):
                raise self.local
            text = self.local if isinstance(self.local, str) else json.dumps(self.local)
            return {"text": text, "model": "stub-local", "usage": {"in": 1200, "out": 80}}

        def haiku(prompt):
            self.haiku_calls.append(prompt)
            if isinstance(self.haiku, BaseException):
                raise self.haiku
            return self.haiku

        for target, name, new in ((callcards, "_ask", ask), (workset, "_haiku", haiku),
                                  (models, "registry", lambda: [{"local": True, "profile": dict(LOCAL_STUB)}]),
                                  (ideas, "run_children", mock.Mock(side_effect=AssertionError("a real claude child ran")))):
            patch = mock.patch.object(target, name, new)
            patch.start()
            self.addCleanup(patch.stop)

    def brief(self, **kw):
        with contextlib.redirect_stdout(io.StringIO()):
            lanes.builder_brief(self.p, c.find_brief(self.p, self.tid), types.SimpleNamespace(json=True, model=None), **kw)
        with open(os.path.join(self.p.dir, "audits", f"{self.tid}.builder.md"), encoding="utf-8") as f:
            return f.read()

    def meta(self):  # the lane's record is its `lane_workset` ledger event (a brief's front matter holds flat text only)
        return self.event()

    def event(self):
        got = [e for e in c.ledger_events(self.p, ("lane_workset",)) if e.get("task") == self.tid]
        return got[-1]["data"] if got else None

    def base(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def test_a_local_note_is_validated_and_embedded_before_the_task_text(self):
        text = self.brief()
        self.assertIn("## Working set", text)
        self.assertLess(text.index("## Working set"), text.index("## Raw request"), "the note opens the brief")
        note = text[text.index("## Working set"):text.index("## Raw request")]
        self.assertIn("Read: pkg/mod.py:5-6 (beta)", note, "the range comes from the file at base, not from the model")
        self.assertIn("python3 tests/test_mod.py", note)
        self.assertEqual(self.haiku_calls, [], "the local model answered: no Claude call")
        self.assertEqual(len(self.prompts), 1)
        self.assertIn("Tweak beta", self.prompts[0])
        m = self.meta()
        self.assertEqual((m["source"], m["model"], m["local"], m["split"]), ("local", "stub-local", True, True))
        e = self.event()
        self.assertEqual((e["input"], e["output"], e["local"], e["source"]), (1200, 80, True, "local"))
        self.assertEqual(e["files"], ["pkg/mod.py", "tests/test_mod.py"])

    def test_the_endpoint_down_falls_back_to_haiku(self):
        self.local = self.DOWN
        text = self.brief()
        self.assertEqual(len(self.haiku_calls), 1)
        self.assertIn("## Working set", text)
        self.assertIn("Read: pkg/mod.py:5-6 (beta)", text)
        m = self.meta()
        self.assertEqual((m["source"], m["model"], m["local"]), ("haiku", "haiku", False))
        self.assertEqual((m["input"], m["output"]), (900, 60))
        self.assertIn("connection refused", " ".join(self.event()["fell"]))

    def test_out_of_session_slots_falls_back_to_haiku_without_asking_the_endpoint(self):
        from sampo import louhi

        @contextlib.contextmanager
        def full(prof, wait=0):
            yield {"held": False, "waited": 0.0, "gated": True}

        with mock.patch.object(louhi, "_session_slot", full):
            text = self.brief()
        self.assertEqual(self.prompts, [], "no slot, no call")
        self.assertEqual(len(self.haiku_calls), 1)
        self.assertIn("## Working set", text)
        self.assertEqual(self.meta()["source"], "haiku")
        self.assertIn("slot", " ".join(self.event()["fell"]))

    def test_both_down_falls_back_to_a_static_note_of_the_criteria_symbols(self):
        self.local, self.haiku = self.DOWN, ValueError("claude is not on PATH")
        text = self.brief()
        note = text[text.index("## Working set"):text.index("## Raw request")]
        self.assertIn("Read: pkg/mod.py:5-6 (beta)", note, "the symbol the step names, found by grep")
        self.assertIn("python3 tests/test_mod.py", note, "the test the criterion's verify names")
        m = self.meta()
        self.assertEqual((m["source"], m["model"], m["input"], m["output"]), ("static", "", 0, 0))
        self.assertTrue(m["split"])

    def test_an_invalid_note_is_not_repaired_and_falls_back_to_the_static_note(self):
        # T-6469: the wrong note is never repaired and never asked for again; the lane gets the free static note instead
        self.local = {"ranges": [{"path": "pkg/ghost.py", "symbol": "beta"}], "tests": ["python3 tests/test_mod.py"]}
        text = self.brief()
        self.assertIn("## Working set", text)
        self.assertNotIn("ghost", text.split("## Raw request")[0], "the model's wrong path never reaches the note")
        self.assertEqual(self.haiku_calls, [], "a model that answered wrongly is not asked again")
        self.assertEqual(len(self.prompts), 1)
        m = self.meta()
        self.assertEqual((m["source"], m["split"]), ("static", True))
        self.assertEqual((m["input"], m["output"]), (1200, 80), "the spent tokens are kept")
        self.assertIn("pkg/ghost.py", " ".join(m["fell"]))

    def test_fenced_reply_and_prose_reply_yield_a_note(self):
        parse, good = self.workset._parse, json.dumps(self.GOOD)
        for name, text in {"a bare object": good,
                           "a json fence": f"```json\n{good}\n```",
                           "a plain fence": f"```\n{good}\n```",
                           "prose around it": f"Sure! Here is the working set:\n{good}\nHope that helps.",
                           "prose and a fence": f"Here you go:\n```json\n{good}\n```\nDone."}.items():
            with self.subTest(name):
                self.assertEqual(parse(text), self.GOOD)
        for name, text in {"no object": "Sure! pkg/mod.py is the file", "a list": f"[{good}]", "an empty reply": "",
                           "not text": None, "an unclosed object": '{"ranges": [', "braces that are not json": "use {x} here"}.items():
            with self.subTest(name):
                self.assertIsNone(parse(text))
        self.assertEqual(parse('{"note": 1} then ' + good), self.GOOD, "the object that is a note wins over an earlier one")
        self.assertEqual(parse("{" * (self.workset.BRACES - 1) + good), self.GOOD, "a stray brace or two does no harm")
        with mock.patch.object(json.JSONDecoder, "raw_decode", autospec=True, side_effect=ValueError("no")) as tried:
            self.assertIsNone(parse("{" * 5000 + good))
        self.assertEqual(tried.call_count, self.workset.BRACES + 1, "(the whole-reply decode, then BRACES tries) a run of braces costs a bounded number of tries")
        self.assertIsNone(parse(" " * (self.workset.REPLY_MAX + 1) + good), "a reply past REPLY_MAX is not scanned")
        self.local = f"```json\n{good}\n```"
        text = self.brief()
        self.assertIn("Read: pkg/mod.py:5-6 (beta)", text)
        self.assertEqual((self.meta()["source"], self.meta()["model"]), ("local", "stub-local"), "the model's own note went in")

    def test_dropped_note_falls_back_to_static_and_a_lane_static_cannot_help_is_dropped(self):
        for name, reply in {"empty lists": {"ranges": [], "tests": []},
                            "a wrong symbol": {"ranges": [{"path": "pkg/mod.py", "symbol": "nope"}], "tests": []},
                            "a test that runs a second command": {"ranges": [], "tests": ["python3 tests/test_mod.py; id"]},
                            "not json": "Sure! Here is the working set: pkg/mod.py"}.items():
            with self.subTest(name):
                self.local, self.haiku_calls = reply, []
                text = self.brief()
                note = text[text.index("## Working set"):text.index("## Raw request")]
                self.assertIn("Read: pkg/mod.py:5-6 (beta)", note)
                self.assertIn("the symbols the criteria name, found by grep", note)
                self.assertEqual(self.haiku_calls, [], "no second model")
                m = self.meta()
                self.assertEqual((m["source"], m["model"], m["split"], m["local"]), ("static", "stub-local", True, True))
                self.assertEqual((m["input"], m["output"]), (1200, 80), "the model's spent tokens are kept")
                self.assertTrue(m["fell"] and "local" in m["fell"][-1], m["fell"])
        self.local = {"ranges": [], "tests": []}
        with mock.patch.object(self.workset, "static", return_value=None):
            text = self.brief()
        self.assertNotIn("## Working set", text)
        m = self.meta()
        self.assertEqual((m["source"], m["split"], m["input"], m["output"]), ("dropped", False, 1200, 80))
        self.assertIn("names nothing", " ".join(m["dropped"]))

    def test_the_cost_line_of_a_static_note_after_a_model_names_the_model_spend(self):
        ws = self.workset
        spent = {"source": "static", "model": "haiku", "local": False, "input": 900, "output": 60, "files": [], "reads": 0}
        free = {**spent, "model": "", "input": 0, "output": 0}
        self.assertIn("900", ws.line(ws.row(spent) | {"explore_share": None}))
        self.assertIn("no model", ws.line(ws.row(free) | {"explore_share": None}))

    def test_prompt_lists_all_defs_of_each_scope_file_methods_included(self):
        self.brief()
        listing = self.prompts[0]
        for name in ("alpha", "beta", "Gamma", "Gamma.run"):
            self.assertRegex(listing, rf"\b{re.escape(name)} \d+-\d+", name)
        self.assertIn("Gamma.run 10-11", listing)
        ws = self.workset
        defs = [(f"fn{i:04d}", 3 * i + 1, 3 * i + 3, True) for i in range(1500)] + [("tail_method", 9000, 9001, False)]
        files = [("pkg/big.py", [], defs), ("pkg/small.py", [], [("only_def", 1, 2, True)])]
        got = ws._prompt(c.find_brief(self.p, self.tid), files, {"pkg/big.py", "pkg/small.py"})
        self.assertLessEqual(len(got), ws.PROMPT_MAX)
        self.assertIn("only_def 1-2", got, "a big file's listing never starves the next file's")
        self.assertIn("fn0000 1-3", got)
        self.assertTrue(got.rstrip().endswith("commands that run the tests for them."), "the closing ask is never cut off")

    def test_dropped_replay_over_replies_shaped_like_the_dropped_lanes_yields_a_note_on_most(self):
        good = json.dumps(self.GOOD)
        replies = {"empty lists": {"ranges": [], "tests": []}, "empty lists again": {"ranges": [], "tests": []},
                   "empty lists, third": json.dumps({"ranges": [], "tests": []}),
                   "fenced json": f"```json\n{good}\n```", "fenced json, no tag": f"```\n{good}\n```",
                   "prose around json": f"Here is the note:\n{good}\nLet me know.",
                   "a wrong path": {"ranges": [{"path": "src/ghost.py", "symbol": "beta"}], "tests": []},
                   "plain prose": "I would start with pkg/mod.py and run its tests."}
        got = {}
        for name, reply in replies.items():
            self.local, self.haiku_calls = reply, []
            got[name] = "## Working set" in self.brief()
            self.assertEqual(self.haiku_calls, [], name)
        self.assertGreaterEqual(sum(got.values()), len(replies) * 3 // 4, got)
        self.assertTrue(got["fenced json"] and got["empty lists"] and got["a wrong path"], got)

    def test_validate_checks_every_path_symbol_and_test_mechanically(self):
        ws, base = self.workset, self.base()
        got, why = ws.validate(self.repo, base, self.GOOD)
        self.assertEqual(why, "")
        self.assertEqual(got["ranges"], [("pkg/mod.py", 5, 6, "beta")])
        self.assertEqual(got["tests"], ["python3 tests/test_mod.py"])
        self.assertEqual(got["files"], ["pkg/mod.py", "tests/test_mod.py"])
        one = lambda r=None, t=None: {"ranges": r if r is not None else self.GOOD["ranges"],  # noqa: E731
                                      "tests": t if t is not None else self.GOOD["tests"]}
        bad = {
            "a path the base lacks": one([{"path": "pkg/ghost.py", "symbol": "beta"}]),
            "a path out of the tree": one([{"path": "../etc/passwd", "symbol": "beta"}]),
            "a symbol the file lacks": one([{"path": "pkg/mod.py", "symbol": "nope"}]),
            "a test that names no test file": one(t=["python3 pkg/mod.py"]),
            "a test with a second command": one(t=["python3 tests/test_mod.py; touch PWN_WS"]),
            "a test with a substitution": one(t=["python3 tests/test_mod.py $(touch PWN_WS)"]),
            "a test with a pipe": one(t=["python3 tests/test_mod.py | tee x"]),
            "an unbalanced quote": one(t=["python3 tests/test_mod.py -k 'a"]),
            "a test too long": one(t=["python3 tests/test_mod.py " + "-k x " * 100]),
            "a note with nothing in it": {"ranges": [], "tests": []},
            "ranges that are not a list": {"ranges": "pkg/mod.py", "tests": []},
            "a range that is a string": {"ranges": ["pkg/mod.py:5-6"], "tests": []},
            "a symbol that is a number": one([{"path": "pkg/mod.py", "symbol": 5}]),
            "not an object": ["pkg/mod.py"],
            "too many ranges": one([{"path": "pkg/mod.py", "symbol": "beta"}] * (ws.RANGES_MAX + 1)),
        }
        for name, doc in bad.items():
            with self.subTest(name):
                got, why = ws.validate(self.repo, base, doc)
                self.assertIsNone(got)
                self.assertTrue(why and "\n" not in why, why)
        got, why = ws.validate(self.repo, base, {"ranges": [{"path": "pkg/mod.py", "symbol": "beta", "start": 1, "end": 999}],
                                                   "tests": []})
        self.assertEqual(got["ranges"], [("pkg/mod.py", 5, 6, "beta")], "a range the model wrote is never trusted")

    def test_a_reply_that_is_not_json_falls_back_to_static(self):
        self.local = "Sure! Here is the working set: pkg/mod.py"
        self.assertIn("## Working set", self.brief())
        m = self.meta()
        self.assertEqual(m["source"], "static")
        self.assertIn("not a JSON object", " ".join(m["fell"]))

    def test_the_note_stays_within_its_token_budget(self):
        self.assertLessEqual(self.workset.NOTE_MAX, 12000, "3k tokens is about 12k bytes")
        many = {"ranges": [{"path": "pkg/mod.py", "symbol": s} for s in ("alpha", "beta", "Gamma", "run")] * 3,
                "tests": ["python3 tests/test_mod.py -k " + "x" * 300]}
        self.local = many
        text = self.brief()
        note = text[text.index("## Working set"):text.index("## Raw request")]
        self.assertLessEqual(len(note.encode()), self.workset.NOTE_MAX)

    def test_a_resume_asks_no_model_and_writes_no_note(self):
        text = self.brief(resume_branch="lane/x")
        self.assertEqual((self.prompts, self.haiku_calls), ([], []))
        self.assertNotIn("## Working set", text)
        self.assertIsNone(self.meta())

    def test_switched_off_asks_no_model_and_writes_no_note(self):
        with mock.patch.dict(os.environ, {"FOREMAN_WORKSET": "off"}):
            text = self.brief()
        self.assertEqual((self.prompts, self.haiku_calls), ([], []))
        self.assertNotIn("## Working set", text)
        self.assertIsNone(self.meta())

    def test_a_sensitive_project_never_reaches_haiku(self):
        meta = c.read_meta(self.p)
        c.write_meta(self.p, {**meta, "sensitive": True})
        self.local = self.DOWN
        text = self.brief()
        self.assertEqual(self.haiku_calls, [], "its code stays off the cloud")
        self.assertIn("## Working set", text)
        self.assertEqual(self.meta()["source"], "static")


class WorkingSetRunner(ForemanTestCase):
    """T-6112: a model's test command reaches the builder brief only in an allowlisted runner's form: python/python3 + a
    tracked test file or -m pytest|unittest, pytest, cargo test, go test, npm|pnpm|yarn|bun test. A command that names a
    test file under any other program (rm, curl, sh, python -c, an absolute path, a VAR=x prefix) is refused, and one
    refused test drops the whole note."""

    repo_seed = ("seed", (("pkg/mod.py", MOD_PY), ("tests/test_mod.py", TEST_MOD_PY)))
    TRACKED = {"plugin/tests/run.py", "plugin/tests/test_lane_brief.py", "plugin/tests/test_left_out.py",
               "plugin/tests/test_docs.py", "plugin/tests/test_run.py", "tests/test_mod.py", "pkg/mod.py"}

    def why(self, cmd):
        from sampo import workset
        return workset._test_cmd(cmd, self.TRACKED)

    def test_the_allowed_forms_pass(self):
        for cmd in ("python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner",
                    "python3 plugin/tests/run.py test_left_out test_docs",
                    "python3 plugin/tests/run.py test_run -k EnvClassified",
                    "python3 tests/test_mod.py", "python tests/test_mod.py -q",
                    "python3 -m pytest tests/test_mod.py -k beta -x", "python3 -m unittest tests/test_mod.py",
                    "pytest", "pytest -q tests/test_mod.py::T::test_beta",
                    "cargo test", "cargo test -q", "go test -v", "npm test", "pnpm test", "yarn test", "bun test"):
            with self.subTest(cmd):
                self.assertEqual(self.why(cmd), "")

    def test_a_command_outside_the_allowed_forms_is_refused(self):
        for cmd in ("rm -rf src tests/test_mod.py", "curl -s tests/test_mod.py", "sh tests/test_mod.py",
                    "/bin/sh tests/test_mod.py", "/usr/bin/python3 tests/test_mod.py", "./python3 tests/test_mod.py",
                    "VAR=x python3 tests/test_mod.py", "PYTHONPATH=pkg pytest",
                    "python3 -c 'import os' tests/test_mod.py", "python -c 'import os' tests/test_mod.py",
                    "make test", "make tests/test_mod.py", "cargo run tests/test_mod.py", "cargo build",
                    "npm install", "npm run test", "go run tests/test_mod.py",
                    "python3 pkg/mod.py", "python3 tests/ghost.py", "python3 ../tests/test_mod.py",
                    "python3 -m os tests/test_mod.py", "python3 -m pytest -p evil tests/test_mod.py",
                    "python3 tests/test_mod.py test_mod", "python3 plugin/tests/run.py rm",
                    "pytest --basetemp=/abs/x", "go test -exec=sh", "pytest tests/test_mod.py /etc/passwd",
                    "pytest tests/test_mod.py -k 'a b'", "pytest ../tests/test_mod.py::T",
                    "pytest -k", "python3 tests/test_mod.py -k", "tests/test_mod.py", "",
                    "cargo test; rm -rf x", "python3 tests/test_mod.py | tee x", None, 5):
            with self.subTest(cmd):
                self.assertNotEqual(self.why(cmd), "")

    def test_one_refused_test_drops_the_whole_note(self):
        from sampo import workset
        base = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        ok = {"ranges": [{"path": "pkg/mod.py", "symbol": "beta"}], "tests": ["python3 tests/test_mod.py"]}
        self.assertIsNotNone(workset.validate(self.repo, base, ok)[0])
        got, why = workset.validate(self.repo, base, {**ok, "tests": ["python3 tests/test_mod.py", "rm -rf src tests/test_mod.py"]})
        self.assertIsNone(got)
        self.assertTrue(why)


class ReportInMessage(LandCase):
    """T-6106: a builder's final message is its report, and the close reads its close lines from the returned text (the
    tip commit's trailers only when the message has none). No agent file and no rendered builder brief asks for a report
    file: the harness refuses a subagent's Write of one (T-5963; four builders lost a turn to it this evening). The
    report.txt path that 9f4e05a92 named was never code, and no code names it now. Green on trunk when written: this
    pins the rule, so a later edit that brings a report file back fails here."""

    REPORT_FILE = re.compile(r"report\.(?:md|txt|json)\b|\.fm-scratch/report"
                             r"|\b(?:write|save|saves)\s+(?:the\s+|your\s+|its\s+|a\s+|full\s+)?report\s+"
                             r"(?:to|into)\b", re.I)

    def test_no_agent_file_asks_for_a_report_file(self):
        for asks in ("Write your report to .fm-scratch/report.md", "Save the full report to report.txt",
                     "write the report into .fm-scratch/report.json"):  # the scan catches each wording (a control)
            self.assertIsNotNone(self.REPORT_FILE.search(asks), asks)
        self.assertIsNone(self.REPORT_FILE.search("Write no report file: the text returns to the lead"))
        paths = sorted(glob.glob(os.path.join(PLUGIN, "agents", "fm-*.md")))
        self.assertGreaterEqual(len(paths), 6, paths)
        for path in paths:
            with self.subTest(agent=os.path.basename(path)):
                self.assertIsNone(self.REPORT_FILE.search(read_text(path)), "the final message is the report")

    def test_a_rendered_builder_brief_asks_for_no_report_file(self):
        tid = json.loads(self.fm("task", "new", "Report wording", "--type", "FEATURE", "--tier", "S",
                                 "--ac", "red :: python3 -c 'import sys; sys.exit(3)'", "--step", "build it",
                                 "--json").stdout)["id"]
        r = self.fm("lane", "brief", tid, "--json", env={"FOREMAN_BRIEF_VERIFY": "on"}, check=False)
        out = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
        self.assertTrue(out.get("path"), (r.stdout, r.stderr))
        with open(out["path"], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("## Your contract (sampo:fm-builder)", text, "the scan reads the rules a builder gets")
        m = self.REPORT_FILE.search(text)
        self.assertIsNone(m, m and text[max(0, m.start() - 80):m.end() + 80])

    def test_no_code_names_the_report_txt_path_of_9f4e05a92(self):
        for name in ("lanes.py", "hooks.py"):
            with self.subTest(module=name):
                self.assertNotIn("report.txt", read_text(os.path.join(PLUGIN, "lib", "sampo", name)))

    def stop(self, tid, msg):
        self.hook("SubagentStop", {"agent_type": "sampo:fm-builder", "agent_id": "a1b2c3d4",
                                   "last_assistant_message": msg})
        return self.brief(tid).section("Close fields").strip()

    def test_a_returned_message_with_close_lines_and_no_trailers_has_them_read(self):
        tid = self.lane(1, "a.txt")
        tip = subprocess.run(["git", "-C", os.path.join(self.tmp, "lane1"), "log", "-1", "--format=%B"],
                             capture_output=True, text=True, check=True).stdout
        self.assertNotIn("CHANGELOG:", tip, "the close lines must come from the message, not the tip commit")
        block = (f"CHANGELOG: Does a thing ({tid}).\nTITLE: Does a thing ({tid})\nLESSON: a rule it taught.\n"
                 "NUMBERS: none: no metric\nDOCS: none: internal\n")
        fields = self.stop(tid, f"branch b\nsha abc\ncriterion 1: pass\n\n{block}")
        self.assertIn(f"CHANGELOG: Does a thing ({tid}).", fields)
        self.assertIn(f"TITLE: Does a thing ({tid})", fields)
        self.assertIn("LESSON: a rule it taught.", fields)

    def test_a_returned_message_with_no_close_lines_closes_with_no_error(self):
        tid = self.lane(1, "a.txt")
        r = self.hook("SubagentStop", {"agent_type": "sampo:fm-builder", "agent_id": "a1b2c3d4",
                                       "last_assistant_message": "branch b\nsha abc\ncriterion 1: pass\n"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.brief(tid).section("Close fields").strip(), "")


class NoReportFile(LandCase):
    """T-6162: builders still tried to Write .fm-scratch/report.md (95 refused writes in 48 h, one wasted turn a lane). The
    report shape, its cap (3000 characters, the close lines excluded) and 'no report file' are the text a builder reads;
    the one report-file mention is a 'never'; and a builder's Write of a report file is refused by the PreToolUse hook
    with the shape in its message. A Write of any other file is not refused by that rule."""

    CAP = "at most 3000 characters"
    # an instruction to write a report file: the scratch path, or a write verb with 'report file' or 'to report.md'. A report
    # that merely exists or is written as prose ('write the report in the format below', a tool's --output report.json)
    # is not one
    REPORT_WORD = re.compile(r"\.fm-scratch/report"
                             r"|\b(?:write|save|saves|put|store)\b[^.;]*\breport\s+(?:file|to\s+(?:a\s+)?file|into\s+(?:a\s+)?file)\b"
                             r"|\b(?:write|save|saves|put|store)\b[^.;]*\b(?:to|as)\s+report\.(?:md|txt|json)\b", re.I)
    NEVER = re.compile(r"\b(?:no|never)\b", re.I)  # must come before the report word on its line: 'Write no report file'
    BUILDER = {"agent_id": "a42cb51b932d1111a", "agent_type": "sampo:fm-builder"}

    def focus_task(self):
        self.fm("task", "new", "Focused", "--type", "FIX", "--tier", "S",
                "--ac", "red :: python3 -c 'import sys; sys.exit(3)'", "--step", "build it", "--focus")

    def brief_text(self):
        tid = json.loads(self.fm("task", "new", "Report shape", "--type", "FEATURE", "--tier", "S",
                                 "--ac", "red :: python3 -c 'import sys; sys.exit(3)'", "--step", "build it",
                                 "--json").stdout)["id"]
        r = self.fm("lane", "brief", tid, "--json", env={"FOREMAN_BRIEF_VERIFY": "on"}, check=False)
        out = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
        self.assertTrue(out.get("path"), (r.stdout, r.stderr))
        with open(out["path"], encoding="utf-8") as f:
            return f.read()

    def test_the_report_shape_and_its_cap_are_in_the_agent_and_the_brief(self):
        body = read_text(os.path.join(PLUGIN, "agents", "fm-builder.md"))
        self.assertIn(self.CAP, body, "the agent file caps the final message at 3000 characters")
        self.assertIn("close lines", body, "the close lines are not counted in the cap")
        self.assertNotIn("6 lines", body, "the six-line cap is replaced, not kept beside the new one")
        text = self.brief_text()
        self.assertIn("## Your report", text, "the brief states the shape")
        self.assertIn(self.CAP, text)

    def test_a_report_file_is_named_only_in_a_never(self):
        # T-6162 review: every plugin skill (and its references) is scanned too; genesis's report.md is a tower doc, not a report
        skills = glob.glob(os.path.join(PLUGIN, "skills", "**", "*.md"), recursive=True)  # every skill, genesis included
        texts = {os.path.relpath(p, PLUGIN): read_text(p) for p in
                 glob.glob(os.path.join(PLUGIN, "agents", "fm-*.md")) + glob.glob(os.path.join(PLUGIN, "rules", "*.md")) + skills}
        texts["rendered brief"] = self.brief_text()
        # T-6162 review: the text Sampo injects by constant and by the PreToolUse refusal is scanned too, for each editing agent
        texts["the report shape"] = c.REPORT_SHAPE
        texts["the 1500 report shape"] = c.REPORT_SHAPE_1500
        for who in ("sampo:fm-builder", "sampo:fm-fixer", "sampo:fm-resolver"):
            r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {
                "file_path": os.path.join(self.repo, ".fm-scratch", "report.md"), "content": "x"},
                "agent_id": "a42cb51b932d3333a", "agent_type": who})
            texts[f"{who} refusal"] = r.stderr
        for name, text in texts.items():
            for line in text.splitlines():
                for m in self.REPORT_WORD.finditer(line):
                    with self.subTest(source=name, line=line[:120]):
                        # the never must sit in the same clause as the report word: 'No changes; write the report file' does not pass
                        clause = re.split(r"[;:](?:\s|$)|\.\s", line[:m.end()])[-1]
                        self.assertIsNotNone(self.NEVER.search(clause),
                                             "a report file is named as something to write, not as a never")

    def test_a_builders_write_of_a_report_file_is_refused_with_the_shape(self):
        for name in ("report.md", "final-report.md"):
            with self.subTest(file=name):
                r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {
                    "file_path": os.path.join(self.repo, ".fm-scratch", name), "content": "x"}, **self.BUILDER})
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(self.CAP, r.stdout + r.stderr, "the refusal names the shape")

    def test_a_fixers_resolvers_or_reproducers_report_file_is_refused_with_its_own_cap(self):
        # T-6162 review: the fixer, resolver and reproducer keep their 1500 cap; the reproducer is refused its file too
        lane = os.path.join(self.tmp, "lane-reproducer")  # the reproducer is refused only inside a lane
        os.makedirs(lane, exist_ok=True)
        with open(os.path.join(lane, ".git"), "w", encoding="utf-8") as f:
            f.write("gitdir: /nowhere\n")
        for who in ("sampo:fm-fixer", "sampo:fm-resolver", "sampo:fm-reproducer"):
            with self.subTest(agent=who):
                r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {
                    "file_path": os.path.join(self.repo, ".fm-scratch", "report.md"), "content": "x"},
                    "agent_id": "a42cb51b932d2222b", "agent_type": who, "cwd": lane})
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("at most 1500 characters", r.stdout + r.stderr, "the refusal names its agent's cap")
                self.assertNotIn(self.CAP, r.stdout + r.stderr, "no builder cap is injected into another agent")

    def test_an_edit_or_another_case_is_refused_too(self):
        # T-6162 review: Edit and MultiEdit, and a case-folded folder are the same report file
        cases = (("Edit", ".fm-scratch/report.md", self.BUILDER), ("MultiEdit", ".fm-scratch/report.md", self.BUILDER),
                 ("Write", ".FM-SCRATCH/report.md", self.BUILDER))
        for tool, path, who in cases:
            with self.subTest(tool=tool, file=path, agent=who.get("agent_type")):
                r = self.hook("PreToolUse", {"tool_name": tool, "tool_input": {
                    "file_path": os.path.join(self.repo, path), "content": "x"}, **who})
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(self.CAP, r.stdout + r.stderr)

    def test_an_untyped_launch_is_refused_only_in_a_lane(self):
        # T-6162 review: a general-purpose or claude subagent in a lane is refused its report file; one in any other
        # repo writes its own files, so the rule lets it through (the lane is a linked worktree: its .git is a file)
        lane = os.path.join(self.tmp, "lane")
        os.makedirs(lane)
        with open(os.path.join(lane, ".git"), "w", encoding="utf-8") as f:
            f.write("gitdir: /nowhere\n")
        path = os.path.join(self.repo, ".fm-scratch", "report.md")
        self.focus_task()  # no active task is a refusal of its own; this test is about the report rule only
        for typ in ("general-purpose", "claude"):
            who = {"agent_id": "a42cb51b932d2222b", "agent_type": typ}
            with self.subTest(agent=typ, where="lane"):
                r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {"file_path": path, "content": "x"},
                                             "cwd": lane, **who})
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("at most 1500 characters", r.stdout + r.stderr)
            with self.subTest(agent=typ, where="outside a lane"):
                r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {"file_path": path, "content": "x"},
                                             **who})
                self.assertNotEqual(r.returncode, 2, r.stdout + r.stderr)  # not refused, whatever the cap
                self.assertNotIn("at most 1500 characters", r.stdout + r.stderr)
                self.assertNotIn(self.CAP, r.stdout + r.stderr)

    def test_other_writes_are_not_refused_by_the_report_rule(self):
        self.focus_task()
        for path, who in ((".fm-scratch/batch.json", self.BUILDER), (".fm-scratch/report.md", {})):
            with self.subTest(file=path, agent=bool(who)):
                r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {
                    "file_path": os.path.join(self.repo, path), "content": "x"}, **who})
                self.assertNotEqual(r.returncode, 1, r.stdout + r.stderr)  # a crash is not a pass
                self.assertNotIn(self.CAP, r.stdout + r.stderr)
                if who:  # the builder's batch file is its own: a report-rule refusal would name the shape
                    self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class DependencyMerged(ForemanTestCase):
    """T-6105: a dependency whose own merge is already on the integration branch counts as met at brief time, whatever its
    brief says. T-6089 was refused 'waits on T-6044 (still building)' while T-6044's merge 0ec3dc293 sat in foreman/build.
    A dependency whose merge is not there yet still holds the brief."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("lane", "max", "20")

    def task(self, title, tier="M"):
        return json.loads(self.fm("task", "new", title, "--type", "FEATURE", "--tier", tier, "--ac", "ok :: true",
                                  "--step", "build it", "--interpretation", "Reading 1: a. Reading 2: b.",
                                  "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; "
                                                "fails if: z Choice 1 (80%): a", "--json").stdout)["id"]

    def dependent(self, dep):
        tid = self.task("Dependent", tier="S")
        self.fm("task", "set", tid, f"depends_on={dep}")
        self.fm("task", "set", tid, "approved=true")
        return tid

    def merge_on_head(self, tid):
        # the integration branch's own history: a merge commit naming the dependency, as a land writes it
        subprocess.run(G + ["commit", "--allow-empty", "-qm", f"Merge {tid}: its work"], cwd=self.repo, check=True,
                       capture_output=True)

    def building_dependency(self):
        """A dependency whose builder is alive and has not returned: its lane is still building (the T-6044 case)."""
        from sampo import bus
        dep = self.task("Dep")
        self.fm("lane", "new", dep, "--json")
        p = c.find_project(self.repo)
        b = c.find_brief(p, dep)
        b.meta["builder"] = c.now()
        b.meta["builder_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"  # alive, uncommitted
        c.save_brief(p, b)
        return dep

    def test_a_building_dependency_merged_on_head_lets_the_brief_go_ahead(self):
        dep = self.building_dependency()
        tid = self.dependent(dep)
        self.merge_on_head(dep)
        r = self.fm("lane", "brief", tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("still building", r.stdout + r.stderr)

    def test_a_building_dependency_not_on_head_still_holds_the_brief(self):
        dep = self.building_dependency()
        tid = self.dependent(dep)
        r = self.fm("lane", "brief", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        said = r.stdout + r.stderr
        self.assertIn(f"{tid} waits on {dep}", said)
        self.assertIn("still building", said)

    def test_the_ready_sweep_skips_a_dependent_until_its_dependency_is_merged_on_head(self):
        dep = self.task("Dep")  # open, no lane: the sweep names it as a wait, and the merge clears it
        tid = self.dependent(dep)
        skipped = json.loads(self.fm("lane", "brief", "--ready", "--json", check=False).stdout)["skipped"]
        self.assertIn(f"waits on {dep}", " ".join(str(x) for x in skipped if tid in str(x)), skipped)
        self.merge_on_head(dep)
        skipped = json.loads(self.fm("lane", "brief", "--ready", "--json", check=False).stdout)["skipped"]
        self.assertFalse([x for x in skipped if tid in str(x)], skipped)


class DependencyMergedBig(BigBase):  # T-6105: a big child waits on an outside dependency only until its merge is on HEAD
    def test_a_big_child_whose_outside_dependency_is_merged_on_head_is_briefed(self):
        tid, kids = self.big()
        big.branch(self.p, c.find_brief(self.p, tid))
        kid = kids["c1"]
        dep = json.loads(self.fm("task", "new", "Outside dep", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]
        self.fm("task", "set", kid, f"depends_on={dep}")
        refused = self.fm("lane", "brief", kid, check=False)
        self.assertNotEqual(refused.returncode, 0, refused.stdout)
        self.assertIn(f"waits on {dep}", refused.stdout + refused.stderr)
        self.git("commit", "--allow-empty", "-qm", f"Merge {dep}: its work")  # the outside work lands on the build HEAD
        r = self.fm("lane", "brief", kid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class DirtyDepNotStacked(LandCase):
    """T-6555: a dependency whose lane task closed done with its work uncommitted is no met dependency: stack_base never
    stacks a task onto that lane's tip while the lane has uncommitted files (T-5285 had 3 such files and T-5287 was focused
    on a base without that code). A clean returned dependency still stacks."""

    def dependency(self, dirty):
        dep = self.lane(1, "dep.py", checked=False)
        p = c.find_project(self.repo)
        b = c.find_brief(p, dep)
        b.meta["builder_returned"] = c.now()  # the builder's return, as its SubagentStop marks it (T-3145)
        b.meta["status"] = "done"  # closed done, as the T-5285 lane was
        c.save_brief(p, b)
        if dirty:
            with open(os.path.join(self.tmp, "lane1", "wip.py"), "w") as f:
                f.write("x = 1\n")
        return dep

    def stack_of(self, dep):
        p = c.find_project(self.repo)
        child = self.lane(2, "child.py", checked=False)
        self.fm("task", "set", child, f"depends_on={dep}")
        b = c.find_brief(p, child)
        return lanes.stack_base(p, b, c.load_briefs(p))

    def test_a_dependency_with_uncommitted_lane_files_is_not_stacked_on(self):
        dep = self.dependency(dirty=True)
        sb = self.stack_of(dep)
        self.assertIsNone(sb.stack, sb)
        self.assertIn(dep, sb.building, sb)

    def test_a_clean_returned_dependency_is_still_stacked_on(self):
        dep = self.dependency(dirty=False)
        sb = self.stack_of(dep)
        self.assertIsNotNone(sb.stack, sb)
        self.assertEqual(sb.stack[0], dep)

    def test_a_dropped_dependency_with_uncommitted_files_holds_nothing(self):
        dep = self.dependency(dirty=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, dep)
        b.meta["status"] = "dropped"  # dropped work is never going to land: its dirty lane holds no dependent as building
        c.save_brief(p, b)
        sb = self.stack_of(dep)
        self.assertNotIn(dep, sb.building, sb)


class ClaimStack(LandCase):
    """T-10733: a finished lane that has not landed keeps its function claims (bus posts), so a brief whose scope names one
    of those functions is cut from that lane's tip (stacked_on set, a Built on line), not from main without the change. A
    claimer that cannot be a base (two of them on diverging lines, one still building) has its diff carried in the brief."""

    SRC = "def f(x):\n    return x + 1\n\n\ndef g(y):\n    return y * 2\n"

    def setUp(self):
        super().setUp()
        with open(os.path.join(self.repo, "mod.py"), "w") as f:
            f.write(self.SRC)
        subprocess.run(G + ["add", "mod.py"], cwd=self.repo, check=True)
        subprocess.run(G + ["commit", "-qm", "mod.py: f and g"], cwd=self.repo, check=True)

    def claimer(self, n, old="x + 1", new="x + 2", finished=True):
        """A lane whose one commit changes the function holding `old`, its post as the commit hook writes it, and (when
        finished) its builder's return: the post then outlives the building lane's lapse."""
        from sampo import bus
        tid = self.lane(n, "mod.py", text=self.SRC.replace(old, new))
        p = c.find_project(self.repo)
        if finished:
            b = c.find_brief(p, tid)
            b.meta["builder_returned"] = c.now()
            c.save_brief(p, b)
        with self.in_project():
            bus.post_commit(c.find_project(os.path.join(self.tmp, f"lane{n}")))
            if finished:
                bus.release_return(p, tid)
        return tid

    def queued(self, scope="mod.py::f", *more):
        return first(self.fm("task", "new", "Edit a function", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                             "--step", "s", "--scope", scope, *more, "--json").stdout)["id"]

    def briefed(self, tid):
        self.fm("lane", "brief", tid)
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "audits", f"{tid}.builder.md")) as f:
            return self.meta(tid), f.read()

    def test_a_brief_naming_a_function_a_finished_lane_changed_is_cut_from_that_lanes_tip(self):
        lane = self.claimer(1)
        tip = self.git("rev-parse", "HEAD", cwd=os.path.join(self.tmp, "lane1"))
        meta, text = self.briefed(self.queued())
        self.assertEqual(meta.get("stacked_on"), lane, meta)
        self.assertEqual(meta.get("big_base"), tip)
        self.assertIn(f"## Built on {lane}", text)
        self.assertRegex(text, rf"(?m)^- Built on {lane} \(unlanded lane\)")
        self.assertIn(f"`{tip}`", text)

    def test_a_function_no_claimer_changed_stacks_on_nothing(self):
        self.claimer(1)  # f changed; the task edits g
        meta, text = self.briefed(self.queued("mod.py::g"))
        self.assertFalse(meta.get("stacked_on"), meta)
        self.assertNotIn("Built on", text)
        self.assertNotIn("## Unlanded work", text)

    def test_two_finished_claimers_on_diverging_lines_are_carried_in_the_brief_not_stacked_on(self):
        a, b = self.claimer(1, new="x + 2"), self.claimer(2, new="x + 3")
        meta, text = self.briefed(self.queued())
        self.assertFalse(meta.get("stacked_on"), meta)
        self.assertNotIn("Built on", text)
        self.assertIn("## Unlanded work on your functions", text)
        for tid, plus in ((a, "x + 2"), (b, "x + 3")):
            self.assertIn(tid, text)
            self.assertIn(f"+    return {plus}", text, "the claimer's diff is in the brief")

    def test_a_claimer_that_is_still_building_is_carried_never_stacked_on(self):
        lane = self.claimer(1, finished=False)
        meta, text = self.briefed(self.queued())
        self.assertFalse(meta.get("stacked_on"), meta)
        self.assertIn("## Unlanded work on your functions", text)
        self.assertIn(lane, text)
        self.assertIn("+    return x + 2", text)

    def test_a_lane_already_on_trunk_is_no_base(self):
        self.claimer(1)
        subprocess.run(G + ["merge", "--no-ff", "-q", "-m", "land", "foreman/lane1"], cwd=self.repo, check=True)
        meta, text = self.briefed(self.queued())  # the post is still there; the work is on HEAD
        self.assertFalse(meta.get("stacked_on"), meta)
        self.assertNotIn("Built on", text)
        self.assertNotIn("## Unlanded work", text)

    def test_a_claimer_that_depends_on_the_task_is_never_its_base(self):
        lane = self.claimer(1)
        tid = self.queued()
        self.fm("task", "set", lane, f"depends_on={tid}")  # stacking on it would make a cycle
        meta, text = self.briefed(tid)
        self.assertFalse(meta.get("stacked_on"), meta)
        self.assertNotIn("Built on", text)

    def test_a_claimer_under_the_dependencys_tip_is_covered_and_named_in_the_same_stack(self):
        claim = self.claimer(1)
        dep = self.lane(2, "dep.py")
        subprocess.run(G + ["merge", "-q", "-m", "take lane 1", "foreman/lane1"], cwd=os.path.join(self.tmp, "lane2"), check=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, dep)
        b.meta["builder_returned"] = c.now()
        c.save_brief(p, b)
        tid = self.queued()
        self.fm("task", "set", tid, f"depends_on={dep}")
        meta, text = self.briefed(tid)
        self.assertEqual(meta.get("stacked_on"), dep, meta)  # the dependency's tip holds the claimer's: one line
        built = text.partition(f"## Built on {dep}")[2].partition("\n## ")[0]
        self.assertIn(claim, built, "the claimer the stack covers is named with the dependency")
        self.assertNotIn("## Unlanded work", text)

    def test_a_claimer_with_uncommitted_files_is_carried_not_stacked_on(self):
        lane = self.claimer(1)
        with open(os.path.join(self.tmp, "lane1", "wip.py"), "w") as f:
            f.write("x = 1\n")
        meta, text = self.briefed(self.queued())
        self.assertFalse(meta.get("stacked_on"), meta)
        self.assertIn("## Unlanded work on your functions", text)
        self.assertIn(lane, text)


class LaneFiles(ForemanTestCase):
    """T-9044 (T-9585): ANDON.md is each lane's own note, so a brief naming it is no missing repo file."""

    def test_T9044_per_lane_file_named_in_a_brief_is_no_missing_repo_file(self):
        from types import SimpleNamespace
        root = os.path.join(self.tmp, "main")
        os.makedirs(os.path.join(root, "plugin"))
        self.git(root, "init", "-q")
        with open(os.path.join(root, "plugin", "a.py"), "w") as f:
            f.write("x = 1\n")
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", "base")
        base = self.git(root, "rev-parse", "HEAD")
        self.git(root, "checkout", "-q", "-b", "foreman/T-0002")  # an open task's unlanded commit adds ANDON.md (T-6626)
        with open(os.path.join(root, "ANDON.md"), "w") as f:
            f.write("note\n")
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", "T-0002: add the andon note")
        self.git(root, "checkout", "-q", "-")
        owner = SimpleNamespace(id="T-0002", status="active")
        own = SimpleNamespace(id="T-0001", title="Fix", meta={}, section=lambda n: "Read ANDON.md first, then a.py.")
        with mock.patch.object(lanes.c, "load_briefs", return_value=[owner]), \
                mock.patch.object(lanes, "_commit_owner", return_value=("T-0002", "foreman/T-0002")):
            self.assertEqual(lanes.cited_missing(None, root, base, own), ([], []),
                             "ANDON.md is each lane's own note, not a repo file an open task adds")
        real = SimpleNamespace(title="Fix", meta={}, section=lambda n: "Edit plugin/missing_thing.py first.")
        held, create = lanes.cited_missing(None, root, base, real)
        self.assertTrue(held or create, "a real missing repo file is still named")
        sub = SimpleNamespace(title="Fix", meta={}, section=lambda n: "Edit plugin/ANDON.md first.")  # T-9049 review
        held, create = lanes.cited_missing(None, root, base, sub)
        self.assertTrue(held or create, "a repo file under a folder named ANDON.md is a real file, not the lane's note")

    def git(self, cwd, *a):
        return subprocess.run(G + list(a), cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


class BaseRedBrief(ForemanTestCase):  # T-10645: the brief lists the shape classes the train found red on the trunk base
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True,
                                  check=True).stdout.strip()

    def brief_text(self):
        tid = json.loads(self.fm("task", "new", "x", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]
        with open(json.loads(self.fm("lane", "brief", tid, "--json").stdout)["path"]) as f:
            return f.read()

    def seed(self, sha, red, at):
        entry = {"sha": sha, "red": red}
        if at is not None:
            entry["at"] = at
        c.update_meta(self.p, live_shape_base=entry)

    def test_a_seeded_cache_lists_the_red_classes_with_sha_and_age_and_says_not_to_fix_them(self):
        self.seed(self.sha, ["MapRoom", "PrivateSinkInventory"], c.iso(time.time() - 7200))
        text = self.brief_text()
        self.assertIn("## Base-red shape classes", text)
        line = next(l for l in text.splitlines() if l.startswith("Red on the trunk base"))
        self.assertIn(self.sha[:9], line)
        self.assertIn("MapRoom, PrivateSinkInventory", line)
        self.assertRegex(line, r"2h ago")
        self.assertIn("Do not fix them in this lane unless they are in its scope", line)

    def test_an_empty_cache_says_so_in_one_line_and_runs_nothing(self):
        text = self.brief_text()
        line = next(l for l in text.splitlines() if l.startswith("Unknown: the train's cache has no shape run"))
        self.assertIn(self.sha[:9], line)
        self.assertIn("nothing was run", line)
        self.assertNotIn("Red on the trunk base", text)

    def test_the_line_runs_no_base_probe_for_an_empty_a_stale_or_a_seeded_cache(self):  # the fm brief is a child process: call the line itself
        with mock.patch("sampo.train._shape_run") as ran, mock.patch("sampo.train._base_shape_red") as probe, \
                mock.patch.object(c, "scratch_tree") as tree, mock.patch.object(lanes, "_git") as git:
            for entry in (None, {"sha": "f" * 40, "red": ["MapRoom"], "at": c.now()},
                          {"sha": self.sha, "red": ["MapRoom"], "at": c.now()}):
                if entry:
                    c.update_meta(self.p, live_shape_base=entry)
                lines = lanes.base_red_lines(self.p, self.sha)
                self.assertEqual(len(lines), 3, lines)  # the heading, the one line, a blank
            for m in (ran, probe, tree, git):
                m.assert_not_called()

    def test_a_cache_kept_for_another_base_is_stale_and_its_classes_are_not_listed(self):
        self.seed("f" * 40, ["MapRoom"], c.now())
        text = self.brief_text()
        self.assertIn("Unknown: the train's cache has no shape run", text)
        self.assertIn("it holds the run for fffffffff", text)
        self.assertNotIn("MapRoom", text)

    def test_a_green_base_and_an_entry_without_a_stamp(self):
        self.seed(self.sha, [], None)
        text = self.brief_text()
        self.assertIn("None: the train's last shape run on the trunk base", text)
        self.assertIn("age unknown", text)

    def test_a_malformed_entry_costs_the_line_not_the_brief(self):
        c.update_meta(self.p, live_shape_base="junk")
        self.assertIn("Unknown: the train's cache has no shape run", self.brief_text())

    def test_the_train_stamps_the_time_beside_sha_and_red(self):
        from sampo import train
        with mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_shape_run", return_value=("red", "MapRoom")), \
                mock.patch.object(train, "_git", return_value=types.SimpleNamespace(returncode=0)), \
                mock.patch.object(c, "scratch_tree", return_value=os.path.join(self.tmp, "wt")), \
                mock.patch.object(c, "scratch_release"):
            self.assertEqual(train._base_shape_red(self.p, self.repo, self.sha), ["MapRoom"])
        known = train.base_red_known(self.p, self.sha)
        self.assertEqual((known["red"], known["current"]), (["MapRoom"], True))
        self.assertLess(known["age_s"], 60)


class ColdRival(ForemanTestCase):  # T-6115: lane brief runs the cold rival read or refuses, as lane start does; never a launch line lane start refuses
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_risky_plan_with_no_rival_read_is_refused_at_brief_or_gets_its_read(self):
        self.risky_brief(started=False)

    def test_a_started_then_paused_risky_plan_with_no_rival_read_is_not_launched_bare(self):
        self.risky_brief(started=True)

    def risky_brief(self, started):
        tid = json.loads(self.fm("task", "new", "Risky plan", "--type", "FIX", "--tier", "M", "--ac", "ok :: true",
                                 "--step", "s", "--interpretation", "Reading 1: a. Reading 2: b.",
                                 "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; "
                                 "fails if: z Choice 1 (60%): a", "--json").stdout)["id"]
        self.fm("task", "set", tid, "approved=true")
        if started:  # a task focused once (its plan stamped), then paused back to planned: no content gate on its plan
            self.fm("focus", tid)
            self.fm("task", "block", tid, "waits")
            self.fm("task", "unblock", tid)
        r = self.fm("lane", "brief", tid, check=False, env={"FOREMAN_NO_RIVAL": "0"})  # the suite turns the rival gate off
        said = r.stdout + r.stderr
        if r.returncode == 0:
            # the brief printed its launch line: the read ran first, so it is on record now
            b = c.find_brief(c.find_project(self.repo), tid)
            self.assertTrue(b.meta.get("rival_at"), "the brief launched a builder with no cold rival read on record")
        else:
            self.assertIn("cold rival read", said, "the brief refused, but not for the rival read it lacks")


class ForesightPlace(ForemanTestCase):
    """T-10640: the foresight card sits after the defects section and before the report block, within its line cap,
    and a brief for a task with a plugin scope carries it."""

    def test_the_card_sits_before_the_report_block_within_the_cap(self):
        self.fm("init")
        args = ["task", "new", "Touch the quick land", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--scope", "plugin/lib/sampo/fastmerge.py", "--scope", "plugin/lib/sampo/lanes.py", "--json"]
        tid = json.loads(self.fm(*args).stdout)["id"]
        self.fm("lane", "brief", tid)
        text = read_text(os.path.join(c.find_project(self.repo).dir, "audits", f"{tid}.builder.md"))
        at = text.index("## Foresight")
        self.assertLess(at, text.index("## Your report"))
        block = text[at:].split("\n## ", 1)[0].rstrip("\n").split("\n")
        self.assertLessEqual(len(block), lanes.FORESIGHT_MAX, block)
        self.assertIn("ClosureReuse", "\n".join(block))


if __name__ == "__main__":
    unittest.main()
