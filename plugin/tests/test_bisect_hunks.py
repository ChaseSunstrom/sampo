"""sampo bisect --hunks (T-3269): the first bad commit's hunks, each reverted alone in a throwaway worktree, name the hunks
whose revert makes the check pass (file and line range). The user's tree and worktree list stay as they were, and without
--hunks the output is the one bisect always printed. A hunk whose file name git quotes is counted, not dropped; a check's
children die with it at the deadline."""
import json
import os
import shutil
import subprocess
import time

from helpers import ForemanTestCase
from sampo import bisecthunk, killsafe

GOOD_CALC = "def f():\n    return 1\n\n\ndef g():\n    return 1\n"
BAD_CALC = "def f():\n    return 2\n\n\ndef g():\n    return 1\n"  # f: the culprit hunk; same size as the good line
GOOD_OTHER = "K = 1\n\n\ndef k():\n    return K\n"
BAD_OTHER = "K = 2\n\n\ndef k():\n    return K\n"  # an innocent hunk of the same commit, in a second file
QUOTED = 'q"x.txt'  # git C-quotes this name in diff headers, so its hunk can't be parsed
F_ONLY = "python3 -c 'import calc; assert calc.f() == 1'"  # other.py's change doesn't matter to this check
BOTH = "python3 -c 'import calc, other; assert calc.f() == 1 and other.K == 1'"  # needs both hunks back


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def read(path):
    with open(path) as f:
        return f.read()


class Hunks(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("calc.py", GOOD_CALC)
        self.write("other.py", GOOD_OTHER)
        self.good = self.commit("good")
        self.write("n.txt", "1\n")
        self.commit("unrelated")
        self.write("calc.py", BAD_CALC)
        self.write("other.py", BAD_OTHER)
        self.write(QUOTED, "1\n")
        self.bad = self.commit("break f and K")
        self.write("m.txt", "2\n")
        self.commit("later")

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def commit(self, msg):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", msg)
        return git(self.repo, "rev-parse", "HEAD").strip()

    def bisect(self, check, *extra):
        return self.fm("bisect", "--run", check, "--good", self.good, *extra)

    def test_a_script_the_check_names_is_judged_as_each_commit_has_it(self):
        # T-15737 (SECURITY): judged once, in the working tree, a script harmless today ran as an older commit had it
        marker, keep = os.path.join(self.tmp, "old-ran"), os.path.join(self.home, "keep")
        os.makedirs(keep)
        self.write("calc.py", GOOD_CALC)
        self.write("probe.sh", F_ONLY + "\n")
        good = self.commit("a good start")
        self.write("probe.sh", f"touch {marker}\nrm -rf ~/keep\n")  # ~ is this test's own home
        self.commit("the script as it was for a while")
        self.write("probe.sh", F_ONLY + "\n")
        self.write("calc.py", BAD_CALC)
        self.commit("f breaks")
        res = self.fm("bisect", "--run", "bash probe.sh", "--good", good, check=False)
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("won't run the stored command", res.stdout + res.stderr)
        self.assertFalse(os.path.exists(marker), "the older script ran")
        self.assertTrue(os.path.isdir(keep))
        self.assertEqual(git(self.repo, "worktree", "list", "--porcelain").count("worktree "), 1, "the scratch worktree is gone")

    def test_a_commit_that_cant_be_tested_is_skipped(self):  # exit 125, as git bisect run reads it
        self.write("calc.py", GOOD_CALC)
        good = self.commit("good again")
        for i in range(4):  # the second can't be tested; the ones after it can, so git still names one commit
            self.write("n.txt", f"step {i}\n")
            if i == 1:
                self.write("broken.txt", "x\n")
            elif i == 2:
                os.remove(os.path.join(self.repo, "broken.txt"))
            self.commit(f"step {i}")
        self.write("calc.py", BAD_CALC)
        bad = self.commit("f breaks")
        self.write("m.txt", "3\n")
        self.commit("later")
        out = self.fm("bisect", "--run", f"test ! -f broken.txt || exit 125; {F_ONLY}", "--good", good).stdout
        self.assertIn(f"First bad commit: {bad[:10]}", out)

    def test_a_commit_where_the_check_times_out_or_dies_is_never_blamed(self):
        # T-15737: git bisect run stops at 128 and above; the one commit between the two ends gives no verdict, so none is named
        self.write("calc.py", GOOD_CALC)
        self.write("mode.sh", "true\n")
        good = self.commit("a good start")
        for mode in ("sleep 60", "exit 130", "kill -9 $$"):
            with self.subTest(mode=mode):
                git(self.repo, "reset", "-q", "--hard", good)
                self.write("mode.sh", mode + "\n")
                innocent = self.commit("only the machine's trouble")
                self.write("mode.sh", "true\n")
                self.write("calc.py", BAD_CALC)
                self.commit("f breaks")
                check = bisecthunk.command_predicate(self.project(), f'sh mode.sh || exit $?; {F_ONLY}')
                with bisecthunk.scratch_worktree(self.repo, "HEAD", "t-") as wt:
                    self.assertIsNone(bisecthunk.bisect_predicate(wt, check, good, git(self.repo, "rev-parse", "HEAD").strip(), 8))
                # at the bad end it is no failure either, so the commit before it is not searched
                with bisecthunk.scratch_worktree(self.repo, innocent, "t-") as wt:
                    self.assertIsNone(check(wt, 2 if mode.startswith("sleep") else 30))
                    self.assertIsNone(bisecthunk.bisect_predicate(wt, check, good, innocent, 2 if mode.startswith("sleep") else 30))

    def test_a_refusal_on_one_reverted_tree_keeps_the_others(self):
        # T-15737: the script the check names, as it was before the commit, is one the guard refuses
        from sampo import core as c

        def check(wt, timeout):
            if read(os.path.join(wt, "other.py")) == GOOD_OTHER:
                raise c.PolicyError("refused as it was")
            return subprocess.run(["sh", "-c", F_ONLY], cwd=wt, capture_output=True, timeout=60).returncode == 0
        found = bisecthunk.culprit_hunks(self.repo, self.bad, check, 30)
        self.assertEqual([h["file"] for h in found["hunks"]], ["calc.py"])
        self.assertEqual(found["refused"], 1)
        self.assertIn("1 hunk(s) not tested: the guard refuses the check with them put back", bisecthunk.report(found))

    def project(self):
        from sampo import core as c
        return c.find_project(self.repo)

    def checker(self):
        from pathlib import Path
        from sampo import callcards
        if not callcards.confinement()[0]:
            self.skipTest("card predicates require confinement")
        cards = Path(self.tmp, "cards")
        d = cards / "calc-check"
        d.mkdir(parents=True)
        schema = {"type": "object", "required": ["path", "expected"],
                  "properties": {"path": {"type": "string", "format": "path"}, "expected": {"type": "integer"}}}
        (d / "card.json").write_text(json.dumps(dict(name=d.name, kind="py", purpose="Read a constant",
                                                    examples=["check calc"], inputs=schema, files=["$path"],
                                                    read=True, deterministic=True)))
        (d / "gen.py").write_text('import json, sys\np = json.load(sys.stdin)["inputs"]["path"]\n'
                                  'print(open(p).read().split("return ")[1].splitlines()[0])\n')
        (d / "check.py").write_text('import json, sys\nr = json.load(sys.stdin)\n'
                                    'sys.exit(r["facts"] != r["inputs"]["expected"])\n')
        return {"SAMPO_CALLCARDS": str(cards)}

    def test_card_predicate_finds_the_same_commit_and_hunk_without_touching_the_worktree(self):
        env = self.checker()
        before = git(self.repo, "worktree", "list"), git(self.repo, "status", "--porcelain")
        args = ["bisect", "--card", "calc-check", "path=calc.py", "expected=1", "--good", self.good, "--hunks", "--json"]
        by_card = json.loads(self.fm(*args, env=env).stdout)
        self.assertEqual(by_card["sha"], self.bad)
        self.assertEqual(by_card, json.loads(self.bisect(F_ONLY, "--hunks", "--json").stdout))
        self.assertEqual(before, (git(self.repo, "worktree", "list"), git(self.repo, "status", "--porcelain")))

    def test_card_predicate_rejects_invalid_requests_and_inconclusive_checks(self):
        env = self.checker()
        args = ["bisect", "--good", self.good, "--json", "--card", "calc-check", "path=calc.py", "expected=1"]
        for extra in (["--run", F_ONLY], ["missing-equals"], ["expected=2"]):
            self.assertNotEqual(self.fm(*args, *extra, env=env, check=False).returncode, 0)
        for expected in ("expected=0", "expected=2"):
            self.assertIsNone(json.loads(self.fm(*args[:-1], expected, env=env).stdout)["sha"])
        self.write("calc.py", "invalid\n")
        self.commit("generator cannot decide")
        fail = self.fm(*args, env=env, check=False)
        self.assertNotEqual(fail.returncode, 0)
        self.assertIn("generator_failed", fail.stderr)
        self.assertEqual(git(self.repo, "worktree", "list").count("\n"), 1)

    def test_card_predicate_pins_the_checker_and_refuses_writers(self):
        from pathlib import Path
        from unittest import mock
        from sampo import cli
        env = self.checker()
        folder = Path(env["SAMPO_CALLCARDS"], "calc-check")
        with mock.patch.dict(os.environ, env):
            predicate = bisecthunk.card_predicate(self.repo, folder.name, ["path=calc.py", "expected=1"])
            (folder / "check.py").write_text("raise SystemExit(0)\n")
            with self.assertRaisesRegex(cli.UsageError, "changed"):
                predicate(self.repo, 3)
            path = folder / "card.json"
            path.write_text(json.dumps(dict(json.loads(path.read_text()), read=False)))
            with self.assertRaisesRegex(cli.UsageError, "read-only"):
                bisecthunk.card_predicate(self.repo, folder.name, [])

    def test_the_hunk_whose_revert_passes_is_named(self):
        res = json.loads(self.bisect(F_ONLY, "--hunks", "--json").stdout)
        self.assertEqual(res["sha"], self.bad)
        self.assertEqual([(h["file"], h["lines"]) for h in res["hunks"]], [("calc.py", "2")])
        self.assertIn("return 2", res["hunks"][0]["text"])
        self.assertIn("calc.py:2", self.bisect(F_ONLY, "--hunks").stdout)
        self.assertEqual(json.loads(self.bisect(F_ONLY, "--hunks", "--json").stdout), res)  # a second run agrees

    def test_no_single_hunk_is_named_when_two_are_needed(self):
        res = json.loads(self.bisect(BOTH, "--hunks", "--json").stdout)
        self.assertEqual(res["sha"], self.bad)
        self.assertEqual(res["hunks"], [])
        self.assertIn("no single hunk", self.bisect(BOTH, "--hunks").stdout)

    def test_a_hunk_git_quotes_is_counted_not_dropped(self):
        res = json.loads(self.bisect(F_ONLY, "--hunks", "--json").stdout)
        self.assertEqual(res["hunks_skipped"], 1)
        self.assertIn("not tested", self.bisect(F_ONLY, "--hunks").stdout)

    def test_the_json_carries_the_outcome_fields(self):
        res = json.loads(self.bisect(F_ONLY, "--hunks", "--json").stdout)
        self.assertEqual((res["passes_at_sha"], res["unreverted"], res["fails_at_parent"], res["error"]),
                         (False, 0, False, ""))

    def test_the_tree_worktrees_and_a_failing_run_leave_the_user_alone(self):
        stale = os.path.join(self.tmp, "stale")
        git(self.repo, "worktree", "add", "--detach", "-q", stale, self.good)
        shutil.rmtree(stale)  # a stale worktree record: a whole-repo prune would drop it

        def state():
            files = [read(os.path.join(self.repo, f)) for f in ("calc.py", "other.py", "m.txt")]
            return (git(self.repo, "rev-parse", "HEAD"), git(self.repo, "status", "--porcelain"),
                    git(self.repo, "worktree", "list", "--porcelain"), files)
        before = state()
        self.bisect(F_ONLY, "--hunks")
        self.assertEqual(state(), before)
        res = bisecthunk.culprit_hunks(self.repo, "0" * 40, F_ONLY, 1)  # a sha that doesn't exist: the failure path
        self.assertNotEqual(res["error"], "")
        self.assertEqual(state(), before)

    def test_a_check_that_forks_loses_its_children_at_the_deadline(self):
        note = os.path.join(self.tmp, "child")
        bisecthunk._passes(f"sleep 57.3 & echo $! > '{note}'; wait", self.repo, 1)
        child = int(read(note))  # its own pid: no other run's sleep is taken for it, and a node's image has no ps
        deadline = time.time() + 2
        while time.time() < deadline:
            if not killsafe.alive(child):
                return
            time.sleep(0.1)
        self.fail("the check's background sleep outlived its deadline")

    def test_a_timed_out_run_reports_no_result(self):
        rc, _ = bisecthunk.run_group(["sh", "-c", "sleep 30"], self.repo, 0.5)
        self.assertIsNone(rc)

    def test_T_7460_a_setsid_child_of_a_timed_out_check_is_killed_too(self):
        # a child in its own session is in no group of the run's: the tree walk while the check is still alive reaches it
        pidfile = os.path.join(self.repo, "setsid-child.pid")
        rc, _ = bisecthunk.run_group(["sh", "-c", f"setsid sleep 120 & echo $! > {pidfile}; sleep 120"], self.repo, 1.5)
        self.assertIsNone(rc)
        with open(pidfile) as f:
            pid = int(f.read().strip())
        deadline = time.time() + 3
        while time.time() < deadline:
            try:
                with open(f"/proc/{pid}/stat") as f:
                    if f.read().rsplit(")", 1)[-1].split()[0] == "Z":  # a zombie is dead: init has not reaped it yet
                        return
            except OSError:
                return
            time.sleep(0.1)
        self.fail(f"the setsid child {pid} of the timed-out check outlived it")

    def test_a_hunk_is_never_put_back_through_a_link(self):
        """T-15131: the bad commit makes calc.py a link to a file outside the repository."""
        outside = os.path.join(self.tmp, "outside.py")
        with open(outside, "w") as f:
            f.write(BAD_CALC)
        os.remove(os.path.join(self.repo, "calc.py"))
        os.symlink(outside, os.path.join(self.repo, "calc.py"))
        res = bisecthunk.culprit_hunks(self.repo, self.commit("link"), F_ONLY, 5)
        self.assertEqual(read(outside), BAD_CALC)
        self.assertEqual((res["hunks"], res["unreverted"]), ([], res["tested"]), res)
        self.assertIn("or the file is a link", bisecthunk.report(res))

    def test_a_check_that_also_fails_at_the_parent_names_nothing(self):
        res = bisecthunk.culprit_hunks(self.repo, self.bad, "false", 1)
        self.assertEqual(res["hunks"], [])
        self.assertTrue(res["fails_at_parent"])
        self.assertEqual(res["tested"], 2)
        self.assertEqual(res["error"], "")

    def test_without_the_flag_the_output_is_unchanged(self):
        res = json.loads(self.bisect(F_ONLY, "--json").stdout)
        self.assertEqual(sorted(res), ["files", "sha", "subject"])
        self.assertEqual(res["sha"], self.bad)
