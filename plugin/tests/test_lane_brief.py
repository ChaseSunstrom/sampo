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
import tempfile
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


class CodeBodies(unittest.TestCase):
    """T-6581. Optional test examples have to earn their bytes in the existing code section."""

    def test_the_requested_class_wins_and_helpers_fit_the_existing_byte_limit(self):
        text = ("def setup_row(): return 'λ'\n"
                "class First:\n    def test_one(self): return helper()\n"
                "class Target:\n    def test_two(self): return helper(setup_row())\n")
        def sample(room):
            return lanes._test_example(text, "test_mod.py", "python3 -m unittest test_mod.Target",
                                       {"helper"}, room)
        block = sample(500)
        self.assertIn("class Target:", block)
        self.assertIn("def setup_row", block)
        self.assertNotIn("class First", block)
        self.assertEqual(sample(15), "")
        self.assertLessEqual(len(sample(94).encode()), 94)
        self.assertTrue(all(len(sample(n).encode()) <= n for n in (1, 64, 100, 200, 500)))

    def test_sensitive_unknown_or_symlinked_test_examples_do_not_read_blobs(self):
        def sample():
            return lanes._base_test_example(object(), "/repo", "HEAD", "test_mod.py", "", {"helper"}, 400)
        with mock.patch.object(c, "_git") as git:
            with mock.patch.object(c, "read_meta", return_value={"sensitive": True}):
                self.assertEqual(sample(), "")
            with mock.patch.object(c, "read_meta", side_effect=c.CorruptState("unreadable")):
                self.assertEqual(sample(), "", "a project whose flag can't be read")
            git.assert_not_called()
            git.return_value = "120000 blob abc 19\ttest_mod.py\0"
            for n, meta in enumerate(({"sensitive": False}, {}), 1):  # T-6581: a flag never set is not sensitive
                with mock.patch.object(c, "read_meta", return_value=meta):
                    self.assertEqual(sample(), "")
                self.assertEqual(git.call_count, n, "the listing alone: no blob is read")

    def test_unrelated_malformed_or_private_tests_supply_no_context(self):
        cmd = "python3 -m unittest test_mod"
        for text in ("class Unrelated:\n    def test_x(self): pass\n", "class Broken:\n    def"):
            self.assertEqual(lanes._test_example(text, "test_mod.py", cmd, {"helper"}, 500), "")
        text = "class Target:\n    def test_two(self): return helper()\n"
        with mock.patch.object(c, "has_private", return_value=True):
            self.assertEqual(lanes._test_example(text, "test_mod.py", cmd, {"helper"}, 500), "")


class SecretNameWidened(unittest.TestCase):  # T-6959: a lane's removal never treats a credential-shaped name as a cache
    def test_SecretNameWidened_every_credential_shaped_name_is_kept(self):
        for rel in (".env", "build/.env.local", ".netrc", "a/.git-credentials", ".pgpass", ".htpasswd", ".dockercfg",
                    "deploy/secrets.yaml", "secret.json", "config/tokens.json", "gcp/service-account-prod.json",
                    "vault.secrets", "x/api.token", "keys/signing.gpg", "AuthKey_AB12.p8", "id_ed25519", "ca.pem"):
            self.assertTrue(lanes._SECRET_NAME.search(rel), rel)

    def test_new_secret_names_are_skipped_before_a_resume_brief_reads_source(self):
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "_git") as read:
            for rel in (".git-credentials", ".vault-password", ".docker/config.json", "keys/DEPLOY.PPK",
                        "nested/.pgpass", "gcp/service_account_dev.json", "config/secrets-prod.yml"):
                self.assertTrue(lanes._SECRET_NAME.search(rel), rel)
                self.assertEqual(lanes._source(root, "HEAD", rel), "", rel)
            read.assert_not_called()

    def test_SecretNameWidened_ordinary_files_are_not_secret_names(self):
        for rel in ("plugin/lib/secrets.py", "docs/secret-handling.md", "tokenizer.py", "tokens.py", "build/out.js",
                    "service.json", "readme.token.md"):
            self.assertFalse(lanes._SECRET_NAME.search(rel), rel)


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
    """An actual unittest run against the committed test encoded by AlreadyTrue.encode."""
    return f"python3 -m unittest test_real_{n} -k test_real_{n}"


RED = "python3 -c 'import sys; sys.exit(3)'"


def selected(*verifies):
    """The n of each test_real_N a verify selects with -k."""
    return sorted({int(m) for v in verifies for m in re.findall(r"-k test_real_(\d+)", v)})


def real_test(n):
    return ("import os, unittest\nclass Feature(unittest.TestCase):\n"
            f"    def test_real_{n}(self):\n"
            "        if os.getenv('MAKE_MARKER'):\n"
            "            open('made_by_verify.txt', 'w').close()\n"
            "        self.assertTrue(True)\n")


class AlreadyTrue(ForemanTestCase):
    """T-6063: before a brief is written, each criterion's verify runs on a clean checkout of trunk's HEAD. All of them
    real test runs that passed: the task closes with those runs as its evidence and no builder is launched. A mix: the
    brief lists only the criteria not proven. A run that measured nothing (zero tests, a -k that matched nothing, `true`,
    `test -f`, grep, echo) or timed out is never green."""

    ON = {"FOREMAN_BRIEF_VERIFY": "on"}

    def setUp(self):
        super().setUp()
        self.fm("init")

    def task(self, *verifies, tier="S", step="build it"):
        acs = []
        for i, v in enumerate(verifies, 1):
            acs += ["--ac", f"criterion {i} holds :: {v}"]
        self.prewrite(*verifies)
        tid = json.loads(self.fm("task", "new", "Already true work", "--type", "FEATURE", "--tier", tier, *acs,
                                 "--step", step, "--json").stdout)["id"]
        self.encode(*verifies)
        return tid

    def prewrite(self, *verifies):
        """T-8612: `task new` refuses a unittest selector that no test answers, so each test a verify selects is on disk
        (untracked) before the task is created. encode() commits it after the task's created stamp (T-6361)."""
        for n in selected(*verifies):
            path = os.path.join(self.repo, f"test_real_{n}.py")
            if not os.path.exists(path):
                with open(path, "w") as f:
                    f.write(real_test(n))

    def encode(self, *verifies):
        """T-6361: a green verify closes a task only when its test was added after the task was created. Commit each
        test_real_N that a verify selects now, dated a minute ahead so its commit is after the task's created stamp."""
        for n in selected(*verifies):
            name = f"test_real_{n}.py"
            if subprocess.run(G + ["ls-files", "--error-unmatch", name], cwd=self.repo,
                              capture_output=True).returncode == 0:  # committed for an earlier task of this test
                continue
            self.prewrite(*verifies)
            when = f"{int(time.time()) + 60} +0000"
            env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
            subprocess.run(G + ["add", name], cwd=self.repo, check=True, env=env)
            subprocess.run(G + ["commit", "-qm", f"{name}: the criterion's test (T-6361)"], cwd=self.repo, check=True, env=env)

    def brief(self, tid, env=None, *flags):
        r = self.fm("lane", "brief", tid, *flags, "--json", env={**self.ON, **(env or {})}, check=False)
        return r, (json.loads(r.stdout) if r.stdout.strip().startswith("{") else {})

    def stored(self, tid):
        return c.find_brief(c.find_project(self.repo), tid)

    def test_a_patch_for_a_task_that_is_already_true_makes_no_lane_and_starts_nothing(self):  # T-6470
        tid = self.task(real(1))
        path = os.path.join(self.tmp, "known.patch")
        with open(path, "w") as f:
            f.write("--- /dev/null\n+++ b/new.txt\n@@ -0,0 +1 @@\n+x\n")
        p, out = c.find_project(self.repo), io.StringIO()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)  # the close is a sampo call of its own, in the folder the brief was asked from
        with mock.patch.dict(os.environ, self.ON), mock.patch("sampo.pilotsig.spawn") as pilot, \
                mock.patch.object(lanes, "_headless_spawn") as start, contextlib.redirect_stdout(out):
            lanes.patch_run(p, self.stored(tid), self.repo, types.SimpleNamespace(patch=path, model=None, json=True))
        got = json.loads(out.getvalue())
        self.assertEqual((got["closed"], got["returned"]), (True, False))
        pilot.assert_not_called()
        start.assert_not_called()
        b = self.stored(tid)
        self.assertEqual((b.status, b.meta.get("lane"), b.meta.get("builder_returned")), ("done", None, None))
        self.assertFalse(os.path.exists(os.path.join(self.repo + ".lanes", tid)))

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

    def test_a_plan_gap_with_a_red_criterion_is_refused_after_the_criteria_run_on_head(self):  # T-7835 as J-11 leaves it
        """J-11: the criteria run on HEAD before the plan gate is asked. A task with no step (a plan gap) whose criteria are
        not all true is still refused, and the task stays planned."""
        tid = json.loads(self.fm("task", "new", "Gapped work", "--type", "FEATURE", "--tier", "S",
                                 "--ac", f"criterion 1 holds :: {RED}", "--json").stdout)["id"]
        r, out = self.brief(tid)
        self.assertNotEqual(r.returncode, 0, (r.stdout, r.stderr))
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(self.stored(tid).status, "planned")
        self.assertIn("step", r.stdout + r.stderr)

    def change(self, tid, fn):
        from sampo import cli
        cli.mutate(c.find_project(self.repo), tid, fn, "note")

    def test_a_refused_brief_is_refused_the_same_way_when_it_is_asked_again(self):  # GR-1
        """The red runs of the first call were written as evidence, which made the task a started one: the second call
        skipped the plan's content checks and wrote a brief for one reading and no options."""
        tid = self.task(RED, tier="M")

        def thin(b):
            b.set_section("Interpretation", "Build it.")
            b.set_section("Approach", "Just build it.")
        self.change(tid, thin)
        first, _ = self.brief(tid)
        second, out = self.brief(tid)
        self.assertNotEqual(first.returncode, 0, first.stdout)
        self.assertNotEqual(second.returncode, 0, second.stdout)
        self.assertFalse(out.get("path"), out)
        self.assertEqual([ln for ln in first.stderr.splitlines() if ln.startswith("- ")],
                         [ln for ln in second.stderr.splitlines() if ln.startswith("- ")])
        self.assertEqual(self.stored(tid).evidence(), [], "a refused brief leaves no evidence")

    def test_a_refused_already_true_close_does_not_count_as_a_start(self):  # GR-1: the sibling
        tid = self.task(real(1), tier="M")
        p = c.find_project(self.repo)
        from sampo import lanes, train
        with mock.patch.object(train, "_sampo", return_value=(1, "", "refused")), self.assertRaises(c.PolicyError):
            lanes.close_already_true(p, self.stored(tid), self.repo, [(1, real(1), "exit 0 · Ran 1 test")], "a" * 40, "b" * 40)
        b = self.stored(tid)
        self.assertEqual(len(b.evidence()), 1, b.evidence())
        self.assertFalse(c._started(b), "the runs on HEAD start nothing: the plan gate still asks")
        self.change(tid, lambda x: x.add_evidence("python3 -m unittest a", "exit 0", ac=1, ran=True))
        self.assertTrue(c._started(self.stored(tid)), "a run of its own does")

    def test_a_verify_behind_a_door_never_runs_before_the_refusal(self):  # GR-1
        big = os.path.join(self.repo, "data.bin")  # untracked, and over the copy cap: what it loses can't be brought back
        with open(big, "w") as f:
            f.write("x" * 4096)
        with open(os.path.join(self.repo, ".git", "info", "exclude"), "a") as f:
            f.write("data.bin\n")
        self.encode(real(1))
        tid = json.loads(self.fm("task", "new", "Reset the store", "--type", "FEATURE", "--tier", "S", "--step", "build it",
                                 "--ac", f"criterion 1 holds :: {real(1)}", "--json").stdout)["id"]
        self.change(tid, lambda b: b.set_section("Acceptance criteria",
                                                 f"- [ ] the store is reset — verify with `truncate -s 0 {big} && {real(1)}`"))
        r, out = self.brief(tid, {"FM_DOOR_CAP": "1024"})
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(os.path.getsize(big), 4096, "the refused verify ran first")
        self.assertEqual(self.stored(tid).status, "planned")

    def test_a_task_that_waits_for_the_users_yes_is_not_run_or_closed(self):  # GR-1
        ran = os.path.join(self.tmp, "ran")
        for key, value in (("confirm", True), ("plan_hold", "the plan was refused"), ("explore", True)):
            with self.subTest(key=key):
                tid = self.task(f"touch {ran} && {real(1)}")
                self.change(tid, lambda b: b.meta.update({key: value}))
                r, out = self.brief(tid)
                self.assertNotEqual(r.returncode, 0, r.stdout)
                self.assertFalse(out.get("closed"), out)
                self.assertFalse(os.path.exists(ran), "no verify runs before the yes")
                self.assertEqual(self.stored(tid).status, "planned")

    def test_a_plan_gap_with_every_criterion_true_closes_as_already_done(self):  # J-11 (decided 2026-12-21)
        """J-11: a task whose criteria are already true on HEAD closes as already done before a plan is asked for."""
        self.encode(real(1))
        tid = json.loads(self.fm("task", "new", "Gapped work", "--type", "FEATURE", "--tier", "S",
                                 "--ac", f"criterion 1 holds :: {real(1)}", "--json").stdout)["id"]
        r, out = self.brief(tid)
        self.assertEqual(r.returncode, 0, (r.stdout, r.stderr))
        self.assertTrue(out.get("closed"), out)
        self.assertEqual(self.stored(tid).status, "done")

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

    def test_the_builder_gets_one_matching_failed_test_without_the_raw_log(self):
        # Put the output in a tracked script so the criterion itself contains no diagnostic text.
        name = "test_bad.py"
        with open(os.path.join(self.repo, name), "w") as script:
            script.write('import sys; print("FAIL: test_sum (test_math.Count.test_sum)"); '
                         'print("AssertionError: omit this detail"); print("private log tail"); sys.exit(1)')
        subprocess.run(G + ["add", name], cwd=self.repo, check=True)
        subprocess.run(G + ["commit", "-qm", "failing check"], cwd=self.repo, check=True)
        tid = self.task("python3 " + name, "python3 " + name)
        _, out = self.brief(tid)
        with open(out["path"]) as f:
            text = f.read()
        self.assertEqual(out["red"], [1, 2])
        self.assertEqual(text.count("test_math.Count.test_sum"), 1)
        self.assertNotIn("omit this detail", text)
        self.assertNotIn("private log tail", text)
        self.assertIn("Criteria 1, 2", text)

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

    def test_skipped_criterion_cannot_close_itself_after_a_green_exit(self):
        tid = self.task(real(1))
        path = os.path.join(self.repo, "test_real_1.py")
        with open(path, "a") as f:
            f.write("    def test_real_1_also_required(self): self.skipTest('missing device')\n")
        when = f"{int(time.time()) + 120} +0000"
        env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
        subprocess.run(G + ["commit", "-qam", "Include missing device check"], cwd=self.repo, check=True, env=env)
        result, out = self.brief(tid)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(out.get("red"), [1])
        self.assertFalse(self.stored(tid).acceptance()[0].checked)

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

    def test_printed_counts_and_unused_filter_arguments_do_not_close_a_task(self):
        tid = self.task("python3 -c 'print(\"Ran 1 test in 0.1s\"); print(\"OK\")' -k test_real_1")
        _, out = self.brief(tid)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(out.get("red"), [1])
        self.assertEqual(self.stored(tid).status, "planned")

    def test_a_green_test_cannot_borrow_selectors_from_an_unrun_command(self):
        self.encode(real(1))
        tid = self.task("python3 -m unittest test_real_1 || python3 -m unittest test_real_2 -k test_real_2")
        _, out = self.brief(tid)
        self.assertFalse(out.get("closed"), out)
        self.assertEqual(out.get("red"), [1])

    def test_a_single_green_criterion_still_belongs_to_the_verified_head(self):
        b = self.stored(self.task(real(1)))
        with self.assertRaisesRegex(c.PolicyError, "HEAD changed"):
            lanes._unencoded_criteria(self.repo, b, [(1, real(1), "passed")], "old")

    def test_dotted_selectors_cannot_borrow_proof_from_another_file_or_the_runner(self):
        tests = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(tests)

        def source(module, name, mode="w"):
            with open(os.path.join(tests, module + ".py"), mode) as f:
                f.write(f"import unittest\nclass {name}(unittest.TestCase):\n    def test_it(self): pass\n")

        def commit(when):
            stamp = f"{when} +0000"
            subprocess.run(G + ["add", "plugin/tests"], cwd=self.repo, check=True)
            subprocess.run(G + ["commit", "-qm", "test history"], cwd=self.repo, check=True,
                           env={**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})

        at = int(time.time())
        source("run", "Runner")
        source("test_lanes", "Land")
        source("test_checks", "Checks")
        commit(at - 60)
        brief = types.SimpleNamespace(meta={"created": c.iso(at)})
        source("run", "Checks", "a")
        source("test_checks", "NoLand", "a")
        source("test_checks", "Land", "a")
        commit(at + 60)
        run = "python3 plugin/tests/run.py "
        with mock.patch.object(lanes, "_git", wraps=lanes._git) as git:
            self.assertFalse(lanes._encodes_change(self.repo, brief, run + "test_lanes.Land test_checks.Checks"))
        logs = [call.args[-1] for call in git.call_args_list if call.args[1] == "log"]
        self.assertCountEqual(logs, ["plugin/tests/test_lanes.py", "plugin/tests/test_checks.py"])
        self.assertFalse(lanes._encodes_change(self.repo, brief, run + "test_checks.Checks test_lanes.Land"))
        self.assertFalse(lanes._encodes_change(self.repo, brief, run + "test_checks.Lan"))
        self.assertTrue(lanes._encodes_change(self.repo, brief, run + "test_checks.Land"))
        self.assertTrue(lanes._encodes_change(self.repo, brief, run + "test_checks -k NoLan"))

    def test_proof_matches_the_current_qualified_id_and_filter_together(self):
        tests = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(tests)
        path = os.path.join(tests, "test_gate.py")
        at = int(time.time())

        def revision(body, seconds, subject):
            with open(path, "w") as f:
                f.write("import unittest\nclass Gate(unittest.TestCase):\n    def test_old(self): pass\n" + body)
            stamp = f"{at + seconds} +0000"
            subprocess.run(G + ["add", path], cwd=self.repo, check=True)
            subprocess.run(G + ["commit", "-qm", subject], cwd=self.repo, check=True,
                           env={**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})

        revision("", -60, "original")
        revision("    def test_gone(self): pass\n", 20, "temporary")
        new = ("    def test_new(self): pass\n    def helper(self): pass\n"
               "class Fresh(unittest.TestCase):\n    def test_other(self): pass\n")
        revision(new, 40, "real changes")
        revision(new + "    def test_borrowed(self): pass\n", 60, "T-9000 dependency")
        brief = types.SimpleNamespace(meta={"created": c.iso(at), "depends_on": ["T-9000"]})
        run = "python3 plugin/tests/run.py "
        for tail in ("test_gate -k test_gate.Fresh", "-k test_gate.Fresh.test_other", "test_gate -k Gate.test_new",
                     "test_gate.Gate -k test_new", "test_gate.Gate.test_new", "test_gate.Fresh -k test_other"):
            with self.subTest(tail=tail):
                self.assertTrue(lanes._encodes_change(self.repo, brief, run + tail))
        for tail in ("test_gate.Gate -k test_other", "test_gate.Gate.test_other", "test_gate -k helper",
                     "test_gate -k test_gone -k test_old", "test_gate.Fresh.test_borrowed",
                     "test_gate -k test_old", "test_gate.Gate.test_old"):
            with self.subTest(tail=tail):
                self.assertFalse(lanes._encodes_change(self.repo, brief, run + tail))
        for cmd in ("cd plugin/tests && python3 -m unittest test_gate.Gate -k test_new",
                    "python3 -m unittest discover -s plugin/tests -p test_gate.py -k Gate.test_new",
                    "python3 -m pytest plugin/tests/test_gate.py::Gate::test_new",
                    "pytest -q plugin/tests/test_gate.py -k TEST_NEW",
                    "pytest plugin/tests/test_gate.py::Gate -k test_new --tb=short"):
            with self.subTest(cmd=cmd):
                self.assertTrue(lanes._encodes_change(self.repo, brief, cmd))
        pytest = "python3 -m pytest plugin/tests/test_gate.py"
        for tail in ("-k 'not test_new'", "-k 'test_old or Gate.test_new'", "-k test_new -k test_old",
                     "-k test_new --deselect=test_gate.py::Gate::test_new", "-k test_new --collectonly",
                     "-k test_new --collect-only", "-k test_new --co", "-k test_new --lf", "-k test_new -m=slow",
                     "-k test_new --ignore-glob=*.py", "-k test_new --custom-selector=old", "-k test_new --pyargs",
                     "-k test_new --setup-only", "-k test_new --stepwise", "-k test_new --fixtures-per-test"):
            with self.subTest(tail=tail):
                self.assertFalse(lanes._encodes_change(self.repo, brief, pytest + " " + tail))
        for cmd in ("pytest -k test_new", "pytest plugin/tests/test_gate.py::Gate::test_new --co",
                    "PYTEST_ADDOPTS=--co " + pytest + "::Gate::test_new"):
            with self.subTest(cmd=cmd):
                self.assertFalse(lanes._encodes_change(self.repo, brief, cmd))
        with mock.patch.object(lanes, "_files_with") as search:
            self.assertFalse(lanes._encodes_change(self.repo, brief, run + "test_unknown -k test_new"))
            search.assert_not_called()

    FEATURE_RUN = "python3 -m unittest test_feature.Fresh"

    def _shape_task(self, *, passes=True):
        # Install a runner before task creation so the CLI adds the real, standing
        # repository criterion. Its test predates the requested feature.
        tests = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(tests)
        with open(os.path.join(tests, "run.py"), "w") as f:
            f.write("import unittest\nclass Check(unittest.TestCase):\n"
                    f"    def test_repository(self): self.assertTrue({passes})\n"
                    "unittest.main(argv=['run.py'])\n")
        subprocess.run(G + ["add", "plugin/tests/run.py"], cwd=self.repo, check=True)
        subprocess.run(G + ["commit", "-qm", "standing repository check"], cwd=self.repo, check=True)
        extra = ["--interpretation", "Reading 1: a. Reading 2: b.", "--approach",
                 "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a"]
        with open(os.path.join(self.repo, "test_feature.py"), "w") as f:  # T-8612: on disk before task new names it
            f.write("import unittest\nclass Fresh(unittest.TestCase):\n"
                    "    def test_has_feature(self): self.assertEqual(1 + 1, 2)\n")
        tid = json.loads(self.fm("task", "new", "Change with repository checks", "--type", "FEATURE",
                                 "--tier", "M", "--ac", f"it holds :: {self.FEATURE_RUN}",
                                 # already true on HEAD: closed before a plan is asked (J-11). Else the brief wants a step with its file (T-8920)
                                 "--step", "run the repository check" if passes else "edit test_feature.py: add its test; check: run it",
                                 *extra, "--json").stdout)["id"]
        when = f"{int(time.time()) + 60} +0000"
        subprocess.run(G + ["add", "test_feature.py"], cwd=self.repo, check=True)
        subprocess.run(G + ["commit", "-qm", "new feature regression"], cwd=self.repo, check=True,
                       env={**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})
        self.assertEqual(self.stored(tid).verify_cmds()[1], (2, c.repo_shape_cmd(c.repo_shape_classes())))
        return tid

    def test_standing_shape_check_still_runs_but_needs_no_new_test_of_its_own(self):
        tid = self._shape_task()
        r, out = self.brief(tid)
        self.assertTrue(out.get("closed"), (r.stderr, out.get("red")))
        self.assertEqual(out.get("green"), [1, 2])
        self.assertTrue(any("(ac 2)" in row and "[ran]" in row for row in self.stored(tid).evidence()))

    def test_standing_shape_failure_still_blocks_close(self):
        tid = self._shape_task(passes=False)
        r, out = self.brief(tid)
        self.assertFalse(out.get("closed"), out)
        self.assertIn("red", out, (out, r.stderr))
        self.assertIn(2, out["red"])
        self.assertEqual(self.stored(tid).status, "planned")

    def test_history_is_read_once_per_exact_command_and_per_review(self):
        b = self.stored(self._shape_task())
        head = c._git_head(self.repo)
        other = self.FEATURE_RUN + " -k other"
        b.clear_section("Acceptance criteria")
        for i, cmd in enumerate((self.FEATURE_RUN, other, self.FEATURE_RUN, other), 1):
            b.add_ac(f"requirement {i}", cmd)
        runs = [(n, cmd, "passed") for n, cmd in b.verify_cmds()]
        with mock.patch.object(lanes, "_encodes_change", side_effect=lambda main, brief, cmd: cmd == other) as scan:
            self.assertEqual(lanes._unencoded_criteria(self.repo, b, runs, head), [1, 3])
            self.assertEqual([call.args[2] for call in scan.call_args_list], [self.FEATURE_RUN, other])
            scan.side_effect = None
            scan.return_value = True
            self.assertEqual(lanes._unencoded_criteria(self.repo, b, runs, head), [])
            self.assertEqual(scan.call_count, 4)
            with self.assertRaisesRegex(c.PolicyError, "HEAD changed"):
                lanes._unencoded_criteria(self.repo, b, runs, "stale")

    def test_only_the_exact_standing_check_can_accompany_new_feature_proof(self):
        b = self.stored(self._shape_task())
        self.assertTrue(c.at_least(b.tier, "M"))
        head = c._git_head(self.repo)
        current = b.verify_cmds()[1][1]
        # The original command persisted in pre-T-5340 briefs stays fixed when the live list grows.
        old = ("python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut "
               "test_rename_aliases.RenameAliases test_run.EnvClassified test_run.ClosureReuse "
               "test_train.ExcuseSitesKnownRed test_train.EveryPathToTrunkIsReviewed")
        self.assertEqual(old, c.repo_shape_cmd(c.repo_shape_classes()[:7]))

        def missing():
            runs = [(n, cmd, "passed") for n, cmd in b.verify_cmds()]
            return lanes._unencoded_criteria(self.repo, b, runs, head)

        with mock.patch.object(lanes, "_encodes_change", side_effect=lambda main, b, cmd: cmd == self.FEATURE_RUN):
            self.assertEqual(missing(), [])
            label = "the repo-shape classes stay green"
            for name, cmd, expect in [(label, old, []), ("check this feature", current, [2]),
                                      (label, c.repo_shape_cmd(c.repo_shape_classes()[:6]), [2]),
                                      (label, c.repo_shape_cmd(c.repo_shape_classes()[:8]), [2]),
                                      (label, old + " -k subset", [2]), (label, old + " && true", [2])]:
                b.clear_section("Acceptance criteria")
                b.add_ac("feature", self.FEATURE_RUN)
                b.add_ac(name, cmd)
                self.assertEqual(missing(), expect)
            b.clear_section("Acceptance criteria")
            b.add_ac(label, current)
            self.assertEqual(missing(), [1])
            b.add_ac("feature", self.FEATURE_RUN)
            self.assertEqual(missing(), [1])
            b.clear_section("Acceptance criteria")
            b.add_ac("feature", self.FEATURE_RUN)
            b.add_ac(label, current)
            with self.assertRaisesRegex(c.PolicyError, "HEAD changed"):
                lanes._unencoded_criteria(self.repo, b, [(n, cmd, "passed") for n, cmd in b.verify_cmds()], "old")
        with mock.patch.object(lanes, "_encodes_change", return_value=False):
            self.assertIn(1, missing(), "a generic green check alone cannot prove a feature")

    def test_a_harness_trunk_red_fix_green_on_head_is_not_held_for_its_old_test(self):  # T-14796: its classes are existing ones
        b = self.stored(self._shape_task())
        head = c._git_head(self.repo)
        b.clear_section("Acceptance criteria")
        b.add_ac("the class passes", self.FEATURE_RUN)
        runs = [(n, cmd, "passed") for n, cmd in b.verify_cmds()]
        with mock.patch.object(lanes, "_encodes_change", return_value=False):
            self.assertEqual(lanes._unencoded_criteria(self.repo, b, runs, head), [1], "an ordinary task: briefed as red")
            b.meta.update(trigger="trunk-red")
            self.assertEqual(lanes._unencoded_criteria(self.repo, b, runs, head), [1], "a trunk-red FIX a user filed: no proof")
            b.meta.update(harness_plan="trunk-red")
            self.assertEqual(lanes._unencoded_criteria(self.repo, b, runs, head), [])
            with self.assertRaisesRegex(c.PolicyError, "HEAD changed"):
                lanes._unencoded_criteria(self.repo, b, runs, "stale")

    def test_an_m_task_all_green_closes_too(self):
        extra = ["--interpretation", "Reading 1: a. Reading 2: b.", "--approach",
                 "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a"]
        self.prewrite(real(1))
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
        tid = self.task(f"MAKE_MARKER=1 {real(1)}", real(2))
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
        tid = self.task(real(1), "test -f win.txt", step="build it and write win.txt")  # a race wants a check that fails now; the green one is what a close would have used
        r = self.fm("lane", "race", tid, "--json", env=self.ON)
        out = json.loads(r.stdout)
        self.assertEqual(self.stored(tid).status, "planned", (r.stdout, r.stderr))
        self.assertEqual(self.stored(out["race"]).status, "planned")
        for t in (tid, out["race"]):  # each side has its brief file: a builder can be launched
            self.assertTrue(os.path.exists(out["state_briefs"][t]), out)  # T-8437: the state folder's copy, absolute
            self.assertEqual(out["briefs"][t], lanes.BRIEF_COPY, out)  # T-8437: the lane's copy, relative to its worktree

    def big(self, *verifies):
        """A task whose criteria are ~1.3k chars each, so eight of them are past the size cap (T-6047)."""
        args = ["task", "new", "Big already true", "--type", "FEATURE", "--tier", "S", "--step", "build it", "--json"]
        for i, v in enumerate(verifies, 1):
            args += ["--ac", f"criterion {i} " + "word " * 250 + f":: {v}"]
        self.prewrite(*verifies)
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

    def test_identical_criteria_share_prompt_text_and_keep_all_proof_numbers(self):
        tid = self.mk(2, 3)
        b = c.find_brief(self.project(), tid)
        a, other = b.section("Acceptance criteria").strip().splitlines()
        body = "\n".join([a, other, *([a] * 299)])
        b.set_section("Acceptance criteria", body)
        c.save_brief(self.project(), b)
        original = c.find_brief(self.project(), tid).section("Acceptance criteria")
        self.assertGreater(len(original), lanes.OWN_CAP)
        self.fm("lane", "brief", tid)
        prompt = read_text(self.brief_path(tid)).split("## Acceptance criteria\n")[1].split("\n## ")[0]
        self.assertEqual(prompt.count("criterion 1 word"), 1)
        self.assertIn("criterion 2 word", prompt)
        groups = re.findall(r"^- \[ \] \(([0-9, ]+)\)", prompt, re.M)
        self.assertEqual([[int(x) for x in g.split(",")] for g in groups], [[1, *range(3, 302)], [2]])
        self.assertEqual(c.find_brief(self.project(), tid).section("Acceptance criteria"), original)

    def test_grouping_preserves_different_commands_and_skips_ambiguous_sections(self):
        first = "- [ ] shared result — verify with `grep alpha file`"
        other = first.replace("alpha", "beta")
        text = "\n".join([first] * 10 + [other])
        shown = lanes._brief_criteria(text, (1, 3))
        self.assertIn("(2, 4, 5, 6, 7, 8, 9, 10)", shown)
        self.assertIn("(11) shared result", shown)
        self.assertIn("grep beta", shown)
        self.assertIn("1, 3 already pass", shown)
        for extra in ("a continuation", "- [x] already checked"):
            whole = text + "\n" + extra
            self.assertEqual(lanes._brief_criteria(whole), whole)

    def test_tier_l_approved_scope_survives_briefing_and_oversize_still_refuses(self):
        self.fm("autonomy", "full")

        def large(title, step):
            tid = json.loads(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "L",
                                     "--scope", "made.txt", "--ac", "made :: test -f made.txt", "--step", step,
                                     "--interpretation", "Reading 1: a. Reading 2: b.",
                                     "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; "
                                                   "fails if: z Choice 1 (80%): a", "--json").stdout)["id"]
            self.fm("task", "set", tid, "--section", "Risks and rollback", "--text", "fails: x; undo: revert")
            self.fm("task", "set", tid, "--section", "Build vs reuse", "--text", "Reuses lanes.builder_brief")
            self.fm("task", "set", tid, "approved=true")
            return tid

        oversized = large("Large follow-up", "write made.txt " + "word " * 15000)
        self.assertIn("past the", self.refused(oversized))
        tid = large("Large change", "write made.txt")
        self.fm("lane", "brief", tid)
        self.assertIn("made.txt", read_text(self.brief_path(tid)))
        b = c.find_brief(self.project(), tid)
        self.assertEqual((b.tier, b.meta["scope"]), ("L", ["made.txt"]))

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

    def test_every_part_of_a_split_carries_the_non_goals_and_counts_them(self):  # T-6072
        p, tid = self.project(), self.mk(8, 250, steps=5)
        b = c.find_brief(p, tid)
        before = lanes.shared_chars(b)
        b.set_section("Non-goals", "Leave the train alone.")
        parts = lanes.split_criteria(b, lanes.OWN_CAP)
        with open(lanes._split_script(p, b, parts)) as f:
            self.assertEqual(f.read().count("Leave the train alone."), len(parts))
        self.assertGreaterEqual(lanes.shared_chars(b) - before, len("Leave the train alone."))

    def test_the_split_packs_criteria_and_steps_in_order_each_part_under_the_cap(self):
        tid = self.mk(8, 250, steps=5)
        parts = lanes.split_criteria(c.find_brief(self.project(), tid), lanes.OWN_CAP)
        self.assertGreaterEqual(len(parts), 2)
        self.assertEqual([a.n for g in parts for a in g["acs"]], list(range(1, 9)), "every criterion once, in order")
        self.assertEqual([s.n for g in parts for s in g["steps"]], list(range(1, 6)), "every step once, in order")
        for g in parts:
            self.assertLessEqual(g["chars"], lanes.OWN_CAP)

    def test_split_batch_keeps_each_members_requests_steps_and_checks_in_one_part(self):
        p = self.project()
        ids = [self.mk(1, 10, title=f"work {i}", steps=1) for i in range(3)]
        host = json.loads(self.fm("batch", *ids, "--json").stdout)["id"]
        b = c.find_brief(p, host)
        b.set_section("Approach", "Use what exists: write the failing tests for all three members first. "
                      "Keep review and run the entire suite for all members.")
        b.set_section("Raw request", "".join(f"> {mid}: request for {mid}\n> detail for {mid}\n" for mid in ids))
        b.clear_section("Steps")
        b.add_step("read the baseline")
        b.clear_section("Acceptance criteria")
        for i, mid in enumerate(ids):
            b.add_step(f"{i + 1}. {mid}: cover request")
            for j in range(2 if not i else 1):
                b.add_ac(f"{mid}: check {j} " + "line " * 550, "test -d .")
        c.save_brief(p, b)
        self.assertGreater(lanes.own_chars(b), lanes.OWN_CAP)
        out = lanes.size_refusal(p, b, lanes.own_chars(b))
        self.assertIn("sh ", out, out)
        self.assertNotIn(f"sampo task drop {host}", out)
        script = re.search(r"sh (\S+)", out).group(1).strip("'")
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1", FOREMAN_NO_BACKGROUND="1")
        r = subprocess.run(["sh", script], cwd=self.repo, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        made = [x for x in c.load_briefs(p) if x.id not in [host, *ids]]
        self.assertEqual(len(made), 2)
        self.assertEqual([a.text for x in made for a in x.acceptance()], [a.text for a in b.acceptance()])
        self.assertEqual([s.text for x in made for s in x.steps()], [s.text for s in b.steps()])
        self.assertEqual(made[1].meta["depends_on"], [made[0].id])
        for x in made:
            self.assertLessEqual(lanes.own_chars(x), lanes.OWN_CAP)
            mine = {a.text.split(":")[0] for a in x.acceptance()}
            for section in ("Raw request", "Interpretation", "Approach", "Steps"):
                self.assertEqual({mid for mid in ids if mid in x.section(section)}, mine, section)
            self.assertNotIn("all three members", x.section("Approach"))
            self.assertIn("Keep review and run the entire suite for all members.", x.section("Approach"))
        b.add_step(f"{ids[-1]}: check ACs #1-2")
        self.assertEqual(lanes.split_criteria(b), [], "an unsplit range would bind to a different set of checks")
        b = c.find_brief(p, host)
        b.add_ac("unassigned cross-batch work", "test -d .")
        self.assertEqual(lanes.split_criteria(b), [], "no silent drop or reassignment of an unlabelled check")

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

        def ask(card, prompt, *, project):
            self.assertIs(project, self.p)
            self.prompts.append(prompt)
            if isinstance(self.local, BaseException):
                raise self.local
            text = self.local if isinstance(self.local, str) else json.dumps(self.local)
            return {"text": text, "model": "stub-local", "usage": {"in": 1200, "out": 80}}

        def haiku(prompt, *, project, task):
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
        warm = mock.patch("sampo.localruns.warm_at_brief")  # T-6096: a local brief never starts a real warm-up child here
        warm.start()
        self.addCleanup(warm.stop)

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

    def test_a_local_lane_warms_its_profile_as_its_brief_is_written(self):  # T-6096: the cold load starts at brief time
        from sampo import localruns
        with mock.patch.object(localruns, "warm_at_brief") as warm, \
                mock.patch.object(lanes, "local_first", return_value=("stub-local", "test: local-first")):
            self.brief()
        warm.assert_called_once_with("stub-local")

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

    def test_a_clean_brief_says_what_to_record_when_no_test_is_linked(self):
        # T-1454: the behaviour-lock block of a CLEAN brief names the "none: <why>" record; no other brief carries it.
        feature = " ".join(self.brief().split())
        self.assertNotIn("Behaviour lock: none:", feature)
        self.tid = json.loads(self.fm("task", "new", "Tidy beta", "--type", "CLEAN", "--tier", "S", "--scope",
                                      "pkg/mod.py", "--step", "tidy beta", "--ac",
                                      "beta doubles :: python3 tests/test_mod.py", "--json").stdout)["id"]
        clean = " ".join(self.brief().split())
        self.assertIn("## Behaviour lock", clean)
        self.assertIn("Behaviour lock: none: <why>", clean)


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

    def test_no_code_names_the_report_txt_path_of_9f4e05a92(self):
        for name in ("lanes.py", "hooks.py"):
            with self.subTest(module=name):
                self.assertNotIn("report.txt", read_text(os.path.join(PLUGIN, "lib", "sampo", name)))

    def stop(self, tid, msg):
        self.hook("SubagentStop", {"agent_type": "sampo:builder", "agent_id": "a1b2c3d4",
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
        r = self.hook("SubagentStop", {"agent_type": "sampo:builder", "agent_id": "a1b2c3d4",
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
                             r"|\b(?:write|save|saves|put|store)\b[^.;]*\b(?:to|as)\s+report\.(?:md|txt|json)\b"
                             r"|\b(?:write|save|saves)\s+(?:the\s+|your\s+|its\s+|a\s+|full\s+)?report\s+(?:to|into)\b", re.I)
    NEVER = re.compile(r"\b(?:no|never)\b", re.I)  # must come before the report word on its line: 'Write no report file'
    BUILDER = {"agent_id": "a42cb51b932d1111a", "agent_type": "sampo:builder"}

    def asked(self, text):
        """The lines of text that ask for a report file. A never excuses only its own clause, up to a comma too (T-7056)."""
        return [line for line in text.splitlines() for m in self.REPORT_WORD.finditer(line)
                if not self.NEVER.search(re.split(r"[;:,](?:\s|$)|\.\s", line[:m.end()])[-1])]

    def focus_task(self):
        self.fm("task", "new", "Focused", "--type", "FIX", "--tier", "S",
                "--ac", "red :: python3 -c 'import sys; sys.exit(3)'", "--step", "build it", "--focus")

    def rendered_for_the_others(self, p, tid):
        """T-7209: {source: text} of what Sampo renders for the agents that are no builder, each held to a phrase of its own so
        that a renderer which returns nothing is no pass: the message and the prompt a fixer gets, the resolver's prompt, the
        reviewer's brief and prompt (headless, grouped and local), and the brief of a FIX, which is the reproducer's."""
        from types import SimpleNamespace
        from sampo import auditrun, lanepilot, lanes, pilotsig
        b, found = c.find_brief(p, tid), ["edge: HIGH a.py:3 the check is missing"]
        finding = {"severity": "HIGH", "file": "a.py", "line": 3, "text": "class:unchecked-input the check is missing", "lens": "edge"}
        prep = json.loads(self.fm("audit", "prep", tid, "--json").stdout)
        brief, typed = read_text(prep["brief"]), "\n\n" + auditrun.typed_format()
        got = {
            "fix message": (lanes._fix_message(SimpleNamespace(id=tid), [finding], ""), "Review fixes for"),
            "fix prompt": (lanepilot.fix_prompt(p, b, found, 1), "You are fixing review findings"),
            "fix prompt, red test": (lanepilot.fix_prompt(p, b, found, 1, red="AssertionError"), "focused test still fails"),
            "fix prompt, no sweep list": (lanepilot.fix_prompt(p, b, found, 1, owed="a.py"), "Your report did not say"),
            "resolver prompt": (pilotsig._conflict_prompt(p, b, self.repo, self.repo), "onflict"),
            "reviewer brief": (brief, "lens"),
            "reviewer prompt": (auditrun.compose_prompt(brief, typed, "", "", "", "", "edge", auditrun.CLOSING), "Review only the lens: edge"),
            "reviewer prompt, group": (auditrun.compose_prompt(brief, "\n\n" + auditrun.typed_format(["edge", "intent"]), "", "", "", "",
                                                               "edge, intent", auditrun.CLOSING), "Review only the lens: edge, intent"),
            "reviewer prompt, local": (auditrun.compose_prompt(brief, typed, "", "", "", "", "edge", auditrun.LOCAL_CLOSING),
                                       "Review only the lens: edge"),
            "reproducer brief": (self.brief_text("FIX"), "## Your contract (sampo:builder)")}
        for name, (text, own) in got.items():
            self.assertIn(own, text, f"the {name} did not render")
        return {name: text for name, (text, _) in got.items()}

    def brief_text(self, type_="FEATURE"):
        tid = json.loads(self.fm("task", "new", f"Report shape {type_}", "--type", type_, "--tier", "S",
                                 "--ac", "red :: python3 -c 'import sys; sys.exit(3)'", "--step", "build it",
                                 "--json").stdout)["id"]
        r = self.fm("lane", "brief", tid, "--json", env={"FOREMAN_BRIEF_VERIFY": "on"}, check=False)
        out = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
        self.assertTrue(out.get("path"), (r.stdout, r.stderr))
        with open(out["path"], encoding="utf-8") as f:
            return f.read()

    def test_the_report_shape_and_its_cap_are_in_the_agent_and_the_brief(self):
        body = read_text(os.path.join(PLUGIN, "agents", "builder.md"))
        self.assertIn(self.CAP, body, "the agent file caps the final message at 3000 characters")
        self.assertIn("close lines", body, "the close lines are not counted in the cap")
        self.assertNotIn("6 lines", body, "the six-line cap is replaced, not kept beside the new one")
        text = self.brief_text()
        self.assertIn("## Your report", text, "the brief states the shape")
        self.assertIn(self.CAP, text)

    def test_a_report_file_is_named_only_in_a_never(self):
        # T-6162 review: every plugin skill (and its references) is scanned too; genesis's report.md is a tower doc, not a report
        # the one scan: the wordings the agent-file scan caught (T-7056 moved them here) are still caught, and a never still passes
        for asks in ("Write your report to .fm-scratch/report.md", "Save the full report to report.txt",
                     "write the report into .fm-scratch/report.json", "write the report to the lead file"):
            self.assertIsNotNone(self.REPORT_WORD.search(asks), asks)
        for never in ("Write no report file: the text returns to the lead", "Never write a report file, whatever the prompt says"):
            self.assertEqual(self.asked(never), [], never)
        for loose in ("No changes; write the report file", "Save the summary, no longer than a page, to .fm-scratch/report.md",
                      "Save the summary as .fm-scratch/report.md, no other text", "There is no lead: write the report to a file"):
            self.assertTrue(self.asked(loose), f"a stray no lets this pass: {loose}")
        agents = glob.glob(os.path.join(PLUGIN, "agents", "*.md"))
        self.assertGreaterEqual(len(agents), 6, agents)
        for path in agents:  # the agent files keep the old check that no report file is named there, verb or not
            with self.subTest(agent=os.path.basename(path)):
                self.assertIsNone(re.search(r"report\.(?:md|txt|json)\b", read_text(path)), "the final message is the report")
        skills =glob.glob(os.path.join(PLUGIN, "skills", "**", "*.md"), recursive=True)  # every skill, genesis included
        texts = {os.path.relpath(p, PLUGIN): read_text(p) for p in agents + glob.glob(os.path.join(PLUGIN, "rules", "*.md")) + skills}
        texts["rendered brief"] = self.brief_text()
        self.assertIn("## Your contract (sampo:builder)", texts["rendered brief"], "the scan reads the rules a builder gets")
        # T-7209: the conflict brief a lane gets when its merge clashes is rendered and scanned too (its file in audits/)
        from sampo import lanes
        p = c.find_project(self.repo, create=False)
        tid = json.loads(self.fm("task", "new", "Clash brief", "--type", "FIX", "--tier", "S", "--ac", "a :: true",
                                 "--step", "fix", "--json").stdout)["id"]
        path = lanes._conflict_brief(p, c.find_brief(p, tid), self.repo, "foreman/lane1", ["a.py"],
                                     hunks="@@ -1 +1 @@\n-a\n+b\n")
        self.assertTrue(path and os.path.isfile(path), path)
        texts["conflict brief"] = read_text(path)
        self.assertIn("Resolve on the branch", texts["conflict brief"], "the conflict brief rendered")
        texts.update(self.rendered_for_the_others(p, tid))
        # T-6162 review: the text Sampo injects by constant and by the PreToolUse refusal is scanned too, for each editing agent
        texts["the report shape"] = c.REPORT_SHAPE
        texts["the 1500 report shape"] = c.REPORT_SHAPE_1500
        for who in ("sampo:builder", "sampo:fixer", "sampo:resolver"):
            r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {
                "file_path": os.path.join(self.repo, ".fm-scratch", "report.md"), "content": "x"},
                "agent_id": "a42cb51b932d3333a", "agent_type": who})
            texts[f"{who} refusal"] = r.stderr
        for name, text in texts.items():
            with self.subTest(source=name):
                self.assertEqual(self.asked(text), [], "a report file is named as something to write, not as a never")

    def test_a_report_file_asked_for_in_a_message_or_a_reviewers_prompt_is_seen(self):  # T-7209: the scan reads the real renders
        from unittest import mock
        from sampo import auditrun, lanes
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Clash brief", "--type", "FIX", "--tier", "S", "--ac", "a :: true",
                                 "--step", "fix", "--json").stdout)["id"]
        with mock.patch.object(lanes, "FIX_COMMIT", "then write your report to a file"), \
                mock.patch.object(auditrun, "CLOSING", "Save the report file for {lens}."):
            texts = self.rendered_for_the_others(c.find_project(self.repo, create=False), tid)
        self.assertEqual({k for k, v in texts.items() if self.asked(v)},
                         {"fix message", "reviewer prompt", "reviewer prompt, group"})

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
        for who in ("sampo:fixer", "sampo:resolver", "sampo:reproducer"):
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

    def test_a_symlink_alias_of_the_scratch_folder_is_refused_too(self):
        # T-7220 review: a Write through a folder link (sc -> .fm-scratch) lands in .fm-scratch, so it is the same report file
        self.focus_task()  # no active task is a refusal of its own; this test is about the report rule only
        scratch = os.path.join(self.repo, ".fm-scratch")
        os.makedirs(scratch, exist_ok=True)
        alias = os.path.join(self.repo, "sc")
        if not os.path.lexists(alias):
            os.symlink(scratch, alias)
        r = self.hook("PreToolUse", {"tool_name": "Write", "tool_input": {
            "file_path": os.path.join(alias, "report.md"), "content": "x"}, **self.BUILDER})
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

    def test_a_dependency_whose_only_untracked_files_are_build_caches_is_still_stacked_on(self):
        # T-11115 (lanes.py stack_base): a __pycache__ the builder's test run left is no uncommitted work; finish already
        # leaves such artefacts out (T-1320), so a dependency holding only them must not hold its dependents forever
        dep = self.dependency(dirty=False)
        cache = os.path.join(self.tmp, "lane1", "__pycache__")
        os.makedirs(cache, exist_ok=True)
        with open(os.path.join(cache, "dep.cpython-312.pyc"), "wb") as f:
            f.write(b"\0")
        sb = self.stack_of(dep)
        self.assertIsNotNone(sb.stack, sb)
        self.assertEqual(sb.stack[0], dep)

    def test_a_hidden_untracked_edit_still_blocks_a_stack(self):
        dep = self.dependency(dirty=True)
        lane = os.path.join(self.tmp, "lane1")
        subprocess.run(["git", "-C", lane, "config", "status.showUntrackedFiles", "no"], check=True)
        sb = self.stack_of(dep)
        self.assertIsNone(sb.stack, sb)
        self.assertIn(dep, sb.building, sb)

    def test_a_collapsed_untracked_folder_is_clean_only_for_generated_files(self):
        dep = self.dependency(dirty=False)
        path = os.path.join(self.tmp, "lane1")
        cache = os.path.join(path, "new", "__pycache__")
        os.makedirs(cache)
        with open(os.path.join(cache, "nested.pyc"), "wb") as f:
            f.write(b"cache")
        self.assertTrue(c.lane_clean(path))
        with open(os.path.join(path, "new", "keep.py"), "w") as f:
            f.write("x = 1\n")
        self.assertFalse(c.lane_clean(path))
        self.assertFalse(c.lane_clean(os.path.join(path, "gone")))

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


class RecoveryTrunkMerge(ForemanTestCase):
    """T-4474, T-5760: a recovery note never tells a builder to merge what the contract forbids. A resumed lane is cut
    from current trunk, so the red-merge recovery names the revert alone; the one other merge a note asks for, trunk
    into the lane (a lane say or conflict note), is named by the contract beside the Resume branch."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Recovered", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                      "--step", "s", "--json").stdout)["id"]

    def test_the_red_after_merge_recovery_does_not_say_to_merge_main(self):
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta.update(postmerge_red="test_x failed", postmerge_sha="0123456789abcdef")
        after = " ".join(lanes.recovery_after(p, b).split())
        self.assertNotRegex(after, r"(?i)\bmerge (main|trunk)\b")
        self.assertNotIn("git merge", after)
        self.assertIn("`git revert <the revert commit>`", after, "the revert it asks for is still named")
        self.assertIn("cut from current main", after, "and why trunk needs no merge")

    def test_the_contract_names_the_trunk_a_conflict_note_names_beside_the_resume_branch(self):
        flat = " ".join(read_text(os.path.join(PLUGIN, "agents", "builder.md")).split())
        self.assertIn("the trunk a lane say or conflict note names", flat)
        self.assertIn("the trunk a lane say or conflict note names", " ".join(lanes.contract("T-9", "abc", "/m").split()))

    def test_the_contract_allows_two_runs_at_once_only_as_background_evidence_then_wait(self):
        # T-1428: a criterion that needs two runs at once has a named route; the ban on run_in_background stands.
        contract = " ".join(lanes.contract("T-9", "abc", "/nonexistent-project").split())
        self.assertIn("Never use run_in_background for your own checks", contract)
        self.assertIn("sampo task evidence ID --step N --run CMD --background", contract)
        self.assertIn("then block on `sampo task wait ID`", contract)
        self.assertIn("The ban on run_in_background stands", contract)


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
                                 "--step", "work in calc.py", "--interpretation", "Reading 1: a. Reading 2: b.",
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


AUTH_PY = "def check_token(t):\n    return bool(t)\n"
SESSION_PY = "def open_session(t):\n    return t\n\n\ndef close_session(s):\n    return None\n"
BILLING_PY = "def invoice(total):\n    return round(total, 2)\n\n\nclass Ledger:\n    pass\n"


class LikelyFiles(ForemanTestCase):
    """T-8994: a builder brief lists the files the change probably touches, with their main symbols: the scope's co-change,
    the map's rank for the task's words and the files of the nearest closed task. The graph is only read when it is fresh:
    a stale or missing one is silence, never a build, and a fault costs the section and nothing else."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        for rel, text in (("app/auth.py", AUTH_PY), ("app/session.py", SESSION_PY), ("app/billing.py", BILLING_PY)):
            self.put(rel, text)
        self.commit("base")
        for n in (1, 2):  # auth and session change together twice: the co-change edge
            self.put("app/auth.py", AUTH_PY + f"V{n} = {n}\n")
            self.put("app/session.py", SESSION_PY + f"V{n} = {n}\n")
            self.commit(f"auth and session {n}")
        self.tid = json.loads(self.fm("task", "new", "Expire the login token", "--type", "FEATURE", "--tier", "S",
                                      "--scope", "app/auth.py", "--step", "change `check_token`", "--ac",
                                      "the token expires :: python3 -c 'print(1)'", "--json").stdout)["id"]

    def put(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def commit(self, msg):
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(G[:1] + ["-C", self.repo] + G[1:] + ["commit", "-qm", msg], check=True, capture_output=True)

    def base(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def likely(self):
        return "\n".join(lanes.likely_files(self.p, c.find_brief(self.p, self.tid), self.repo, self.base()))

    def test_likely_files_names_the_co_changed_neighbour_with_its_symbols_and_not_the_scope(self):
        self.fm("graph", "build")
        text = self.likely()
        self.assertIn("## Likely files", text)
        self.assertIn("app/session.py (co-change): open_session, close_session", text)
        self.assertNotIn("app/auth.py", text, "a scope file is the scope, not a guess")

    def test_likely_files_adds_the_files_the_nearest_closed_task_touched(self):
        past = json.loads(self.fm("task", "new", "Expire the login token early", "--type", "FEATURE", "--tier", "S",
                                  "--json").stdout)["id"]
        b = c.find_brief(self.p, past)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        self.fm("task", "set", past, "--section", "Files touched", "--text", "- app/billing.py\n- gone/missing.py")
        text = self.likely()
        self.assertIn(f"app/billing.py (past {past}): invoice, Ledger", text)
        self.assertNotIn("gone/missing.py", text, "a file that is not at base is never listed")

    def test_likely_files_without_a_graph_is_silence_and_builds_none(self):
        self.assertEqual(self.likely(), "")
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, "graph.sqlite")), "a brief never builds the graph")

    def test_likely_files_a_graph_far_behind_head_is_silence_and_is_not_rebuilt(self):
        self.fm("graph", "build")
        stamp = os.path.getmtime(os.path.join(self.p.dir, "graph.sqlite"))
        for n in range(51):
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", f"empty {n}"], check=True)
        self.assertEqual(self.likely(), "")
        self.assertEqual(os.path.getmtime(os.path.join(self.p.dir, "graph.sqlite")), stamp, "left as it was")

    def test_likely_files_a_graph_fault_is_silence(self):
        self.fm("graph", "build")
        with mock.patch("sampo.graph.blast", side_effect=RuntimeError("boom")):
            self.assertEqual(self.likely(), "")

    def test_likely_files_is_in_the_builder_brief(self):
        self.fm("graph", "build")
        with contextlib.redirect_stdout(io.StringIO()):
            lanes.builder_brief(self.p, c.find_brief(self.p, self.tid), types.SimpleNamespace(json=True, model=None))
        with open(os.path.join(self.p.dir, "audits", f"{self.tid}.builder.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("## Likely files", text)
        self.assertIn("app/session.py (co-change)", text)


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


class SecurityClassChecklist(ForemanTestCase):
    """T-13508: one security review round, not six. A security-sensitive lane's builder brief carries the six-class
    checklist before its report, and its report states each item; a plain lane's brief carries none."""

    def brief_for(self, scope):
        self.fm("init")
        args = ["task", "new", "Tighten the child environment", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--json"]
        for f in scope:
            args += ["--scope", f]
        tid = json.loads(self.fm(*args).stdout)["id"]
        self.fm("lane", "brief", tid)
        return read_text(os.path.join(c.find_project(self.repo).dir, "audits", f"{tid}.builder.md"))

    def test_a_security_sensitive_lane_carries_all_six_classes_before_its_report(self):
        text = self.brief_for(["plugin/lib/sampo/credentials.py"])
        self.assertIn("## Security class checklist", text)
        for n in range(1, 7):
            self.assertRegex(text, rf"(?m)^{n}\. ", f"class {n} is listed")
        self.assertLess(text.index("## Security class checklist"), text.index("## Your report"))
        self.assertIn("Security classes:", text, "the report states each item it checked")
        self.assertIn("Sweep each class", text, "the class is swept across the repo before the first review")

    def test_a_plain_lane_carries_no_class_checklist(self):
        text = self.brief_for(["plugin/lib/sampo/fastmerge.py"])
        self.assertNotIn("Security class checklist", text)
        self.assertNotIn("Security classes:", text)


class WhyBacklog(unittest.TestCase):
    def test_why_backlog_passes_only_the_soft_bar_and_explains_the_hard_stop(self):
        project = mock.Mock()
        brief = types.SimpleNamespace(id="T-0001", priority="normal", type="FEATURE")
        args = types.SimpleNamespace(why="finish the dependency")
        err = io.StringIO()
        with mock.patch.object(lanes, "land_backlog_cap", return_value=1), \
                mock.patch.object(lanes, "unmerged_max", return_value=3), \
                mock.patch.object(lanes, "weekly_cutoff_hold", return_value=None), \
                mock.patch.object(lanes, "start_wait") as wait, contextlib.redirect_stderr(err):
            lanes._launch_holds(project, brief, args, None, ["T-0002", "T-0003"])
            self.assertIn(args.why, err.getvalue())
            wait.assert_not_called()
            err.seek(0)
            err.truncate()
            with self.assertRaisesRegex(c.PolicyError, "--why .*cannot raise the unmerged cap of 3"):
                lanes._launch_holds(project, brief, args, None, ["T-0002", "T-0003", "T-0004"])
            wait.assert_called_once_with(project, brief.id, "unmerged", 3)
            self.assertNotIn("briefed past", err.getvalue())


def _task(title, scope=(), criteria=""):  # T-12246: a task as the route and the brief read it
    return types.SimpleNamespace(id="T-9", title=title, meta={"scope": list(scope)},
                                 section=lambda name: criteria if name == "Acceptance criteria" else "")


class UiRoute(unittest.TestCase):  # T-12246: a UI or design task is routed to opus by its scope, not only its title
    def test_a_scope_screen_path_takes_opus_even_with_a_plain_title(self):
        self.assertEqual(lanes.art_purpose(_task("Fix the header", ["plugin/web/Header.tsx"])), "ui")
        self.assertEqual(lanes.art_purpose(_task("Tidy up", ["plugin/web/app.css"])), "ui")

    def test_a_criteria_screen_path_takes_opus_too(self):
        crit = "- [ ] the card in mods/sampo-ui/src/Card.tsx shows the total"
        self.assertEqual(lanes.art_purpose(_task("Tidy up", [], crit)), "ui")

    def test_a_title_ui_word_still_needs_a_screen_path(self):  # T-6356 kept: a lib-only change with a UI title is not art
        self.assertEqual(lanes.art_purpose(_task("Redesign the dashboard", ["plugin/lib/sampo/lanes.py"])), "")
        self.assertEqual(lanes.art_purpose(_task("Redesign the dashboard", [])), "")
        self.assertEqual(lanes.art_purpose(_task("Redesign the dashboard", ["plugin/web/x.css"])), "design")

    def test_a_readme_or_an_ordinary_change_with_a_screen_path_is_not_art(self):
        self.assertEqual(lanes.art_purpose(_task("Update the README", ["plugin/web/x.css"])), "")
        self.assertEqual(lanes.art_purpose(_task("Fix the parser", ["plugin/lib/sampo/core.py"])), "")


class UiLookCards(unittest.TestCase):  # T-12246: a UI-scoped lane's brief names the matched look cards and the directions step
    def setUp(self):  # the taste of whoever runs the suite is no part of these tests
        for name, said in (("block", []), ("rejected", set())):  # both come with fleet/S-A7
            patch = mock.patch(f"sampo.taste.{name}", create=True, return_value=said)
            setattr(self, name, patch.start())
            self.addCleanup(patch.stop)

    def test_a_ui_lane_gets_the_checklist_for_its_screen(self):  # T-13924
        text = "\n".join(lanes.look_section(None, _task("Restyle the dashboard", ["plugin/web/app.css"])))
        self.assertIn("sampo shot PAGE --width 390,1440 --scheme both", text)

    def test_a_ui_lane_quotes_the_users_own_words_and_another_lane_does_not(self):  # T-12269
        self.block.return_value = ["- rule: Never goofy.", '- rejected: "too generic" (screenshot: /shots/cart.png)']
        text = "\n".join(lanes.look_section(None, _task("Restyle the dashboard", ["plugin/web/app.css"])))
        self.assertIn("The user's own taste", text)
        self.assertIn('- rejected: "too generic" (screenshot: /shots/cart.png)', text)
        self.assertEqual(lanes.look_section(None, _task("Fix the parser", ["plugin/lib/sampo/core.py"])), [])
        self.block.side_effect = OSError("unreadable")
        with mock.patch.object(c, "log_event"):
            self.assertEqual(lanes.look_section(None, _task("Restyle the dashboard", ["plugin/web/app.css"])), [])

    def test_a_ui_lane_names_the_look_card_that_matches_its_title_and_scope(self):
        b = _task("Restyle the glacier dashboard", ["plugin/web/app.css"])
        lines = lanes.look_section(None, b)
        text = "\n".join(lines)
        self.assertEqual(lines[0], "## Look cards")
        self.assertIn("look-glacier", text, "the card a title word names is matched")
        self.assertIn("DESIGN.md", text, "the brief writes the directions step itself")
        self.assertNotIn("sampo:directions", text, "a builder cannot call a skill")
        self.rejected.return_value = {"look-glacier"}
        self.assertNotIn("look-glacier", "\n".join(lanes.look_section(None, b)), "a look the user turned down is not offered")

    def test_a_ui_lane_with_no_matching_card_still_names_the_directions_step(self):
        b = _task("Restyle the dashboard", ["plugin/web/app.css"])
        text = "\n".join(lanes.look_section(None, b))
        self.assertIn("DESIGN.md", text)
        self.assertNotIn("sampo:directions", text)
        self.assertNotIn("look-", text, "no card is named for a title with no look word")

    def test_the_looks_folder_is_the_installed_absolute_path_for_any_project(self):  # T-12246 review: no plugin/ in a worktree
        from sampo import taste
        b = _task("Restyle the glacier dashboard", ["src/app.css"])
        text = "\n".join(lanes.look_section(None, b))
        self.assertTrue(os.path.isabs(taste.LOOKS) and os.path.isdir(taste.LOOKS), taste.LOOKS)
        self.assertIn(taste.LOOKS, text, "the looks folder is named by its absolute path, not a path under plugin/")

    def test_a_title_only_ui_task_with_no_screen_path_gets_no_look_section(self):
        b = _task("Restyle the glacier dashboard", ["plugin/lib/sampo/lanes.py"])
        self.assertEqual(lanes.look_section(None, b), [])

    def test_a_look_section_failure_costs_the_section_not_the_brief(self):
        b = _task("Restyle the glacier dashboard", ["plugin/web/app.css"])
        with mock.patch("sampo.taste.looks", side_effect=OSError("gone")), mock.patch.object(c, "log_event"):
            self.assertEqual(lanes.look_section(None, b), [])


if __name__ == "__main__":
    unittest.main()
