"""T-4590: a Smith fix run wrote four regression tests for three defects, three of which pass on the unfixed source, and
every criterion's verify went from red (the class did not exist) to green, so the run said done. Now a criterion whose plan
names proof files (the files the run writes and the verify needs) is also run on the before-work copy of the tree with only
those files laid over it: a pass there means the proof does not reproduce the defect. It is told to the worker at the step's
end, and at the close the criterion is not proven (every criterion not proven: not done). A proof that fails there passes the
check; a criterion with no proof files is untouched. The fake model answers from a script; the repo is a real git repo."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/models.py plugin/lib/sampo/cli.py plugin/lib/sampo/core.py
# map-links: plugin/lib/sampo/edit.py plugin/lib/sampo/killsafe.py plugin/lib/sampo/prove.py plugin/lib/sampo/budget.py
# map-links: plugin/lib/sampo/serve.py plugin/lib/sampo/smallcards.py plugin/lib/sampo/vsearch.py plugin/bin/fm plugin/bin/sampo
import json
import os
import subprocess
import sys
import time
from unittest import mock

from helpers import FM, read_text
from test_code import HANG, PLAN, CodeCase, call, plan
from test_smith_record import events, sent

from sampo import smith

PROOF = "proof_add.py"
WEAK = "import calc\nassert calc.add(2, 0) == 2, calc.add(2, 0)\nprint('ok')\n"  # 2 - 0 is 2: passes on the unfixed code
STRONG = "import calc\nassert calc.add(2, 3) == 5, calc.add(2, 3)\nprint('ok')\n"  # 2 - 3 is -1: fails there
ASKED = "calc.add adds when the second number is not zero"


def one(proof=(PROOF,), **kw):
    """A plan whose one criterion is the proof file's run; proof: the files it names (none: the key is left out)."""
    cr = {"text": ASKED, "verify": f"python3 {PROOF}"}
    if proof is not None:
        cr["proof"] = list(proof)
    return dict(PLAN, criteria=[cr], steps=["write the proof, then fix calc.add"], **kw)


def write(content):
    return call("write", file=PROOF, content=content)


FIX_CALC = call("edit", file="calc.py", old="a - b", new="a + b")  # the same size: a stale .pyc would hide the change
DONE = call("done", summary="proof written and calc.add fixed")
# T-6158: a verify that never ran on the start tree is no red, so a FIX's finish asks for its regression test (T-2937)
GAP = {"text": json.dumps({"regression": "test_calc.py failed before the fix and passes now"})}
LENS = {"text": json.dumps({"adversary": "tried a file name from outside in the call: the list is fixed and no shell reads it"})}


class Unit(CodeCase):
    def test_replacing_or_removing_a_proof_cannot_inherit_its_old_red(self):
        from types import SimpleNamespace
        old, new = (1, "cmd", "old"), (1, "cmd", "new")
        run = SimpleNamespace(proof_current={1: old}, proof_memo={old: "red", new: "passes"},
                              proof_ran={old: True, new: False}, read_only=False, worker=None, root=self.repo)
        self.assertEqual(smith._current_red(run), [1])
        run.proof_current[1] = new
        self.assertEqual(smith._current_red(run), [])
        run.proof_current[1] = old
        self.assertEqual(smith.Run.proof_run(run, 1, one()["criteria"][0]), "missing")
        self.assertEqual(smith._current_red(run), [])

    def test_no_collection_and_broken_test_syntax_are_not_regressions(self):
        for output in ("no tests ran", "Ran 0 tests", "collected 0 items", "SyntaxError: invalid syntax",
                       "ERROR: file or directory not found: tests/test_extra.py"):
            self.assertFalse(smith._proof_ran(output), output)

    def test_strict_proof_needs_a_test_failure_on_the_before_copy(self):
        from types import SimpleNamespace
        run = smith.Run(SimpleNamespace(), self.repo, self.tmp)
        run.proof_base, why = smith._proof_base(self.repo)
        self.assertTrue(run.proof_base, why)
        run.plan = one()
        run.plan["criteria"][0]["verify"] = "python3 -m pytest proof_add.py tests/test_extra.py"
        with open(os.path.join(self.repo, PROOF), "w") as f:
            f.write(STRONG)
        with open(os.path.join(smith.core.find_project(self.repo).dir, "run.require-proof"), "w"):
            pass
        for code, out in ((4, "ERROR: file or directory not found: tests/test_extra.py"),
                          (1, "_____ ERROR at setup of test_extra _____\nAssertionError: 1 != 2"),
                          (None, "F\nAssertionError: 5 != -1"), (5, "no tests ran in 0.01s")):
            with self.subTest(code=code), mock.patch.object(smith, "run_bounded", return_value=(code, out)) as check:
                run.proof_memo.clear()
                with self.assertRaisesRegex(smith.Blocked, "no test failure reproduced"):
                    smith._proof_end(run)
                check.assert_called_once()
                self.assertEqual(smith._current_red(run), [])
        run.proof_memo.clear()
        with mock.patch.object(smith, "run_bounded", return_value=(1, "F\nAssertionError: 5 != -1")):
            smith._proof_end(run)
        self.assertEqual(smith._current_red(run), [1])

    def test_declared_proof_outputs_reach_the_filed_steps_without_losing_or_guessing_paths(self):
        from types import SimpleNamespace
        run = SimpleNamespace(root=self.repo, jdir=self.tmp)
        v = one()
        steps = list(v["steps"])
        v["criteria"].append({"text": "unrelated check", "verify": "python3 undeclared.py"})
        fitted, _ = smith.fit_plan(run, v)
        self.assertEqual(v["steps"], steps)
        self.assertEqual(len(fitted["steps"]), len(steps))
        self.assertIn(PROOF, fitted["steps"][0])
        self.assertNotIn("undeclared.py", fitted["steps"][0])
        self.assertEqual(smith.fit_plan(run, fitted)[0], fitted, "replaying the plan must not grow it")
        for other in (one(proof=None), one(proof=["../bad.py"]), one(proof=["wrong.py"])):
            self.assertEqual(smith.fit_plan(run, other)[0]["steps"], steps)

    def test_prompt_asks_for_proof_files_in_plain_meaning(self):
        self.assertIn('"proof"', smith.PLAN_PROMPT)
        self.assertRegex(smith.PLAN_PROMPT, r"(?i)files? (?:the run|you) writes?")

    def test_a_plan_without_proof_is_accepted_and_unchanged(self):
        self.assertIsNone(smith.check_plan(PLAN))
        self.assertEqual(smith.fit_proof(PLAN), (PLAN, None))

    def test_fit_proof_keeps_repo_relative_files_and_drops_the_rest(self):
        v = dict(PLAN, criteria=[
            {"text": "a", "verify": "x", "proof": ["tests/test_a.py", "/etc/passwd", "../out.py", "t/../../x.py", 7, "",
                                                   "tests/test_a.py", "./tests/test_b.py", "dir/"]},
            {"text": "b", "verify": "y", "proof": "only.py"},
            {"text": "c", "verify": "z", "proof": 5},
            {"text": "d", "verify": "w", "proof": []}])
        got, _ = smith.fit_proof(v)
        self.assertEqual([cr.get("proof") for cr in got["criteria"]],
                         [["tests/test_a.py", "tests/test_b.py"], ["only.py"], None, None])
        self.assertEqual(v["criteria"][0]["proof"][1], "/etc/passwd", "the reply itself is never changed")

    def test_fit_proof_is_bounded(self):
        v = dict(PLAN, criteria=[{"text": "a", "verify": "x", "proof": [f"t{i}.py" for i in range(40)]}])
        got, _ = smith.fit_proof(v)
        self.assertEqual(len(got["criteria"][0]["proof"]), smith.PROOF_FILES)

    def test_check_plan_accepts_a_plan_that_names_proof_files(self):
        self.assertIsNone(smith.check_plan(one()))


class Run(CodeCase):
    def go(self, p, *script, tmp=None):
        f = self.serve("openai", plan(p), *script)
        r = self.code("fix add", "--model", "fake", "--json", check=False, env={"TMPDIR": tmp} if tmp else None)
        return f, r

    def notes(self, r):
        return [e for e in events(r) if e["event"] == "note" and e.get("proof")]

    def test_a_proof_that_passes_on_the_unfixed_code_is_told_to_the_worker_at_the_steps_end(self):
        f, r = self.go(one(), write(WEAK), FIX_CALC, DONE, write(STRONG), DONE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(f.script, [], "every scripted reply was asked for: the done was sent back once")
        told = sent(f, len(f.seen) - 2)  # the request after the first done
        self.assertIn("passes on the code as it was before your work", told)
        self.assertIn(PROOF, told)
        self.assertIn("not done", told.lower())
        self.assertEqual(self.task()["status"], "done")
        self.assertNotIn("not proven", events(r)[-1]["text"], "the mended proof is proven")

    def test_a_proof_that_fails_on_the_unfixed_code_passes_the_check(self):
        f, r = self.go(one(), write(STRONG), FIX_CALC, DONE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(f.script, [])
        self.assertNotIn("before your work", "\n".join(sent(f, i) for i in range(len(f.seen))))
        self.assertEqual(self.task()["status"], "done")
        self.assertEqual({n["proof"] for n in self.notes(r)}, {"red"}, "run on the before copy, it failed: accepted")

    def test_a_proof_never_mended_closes_not_proven_and_not_done(self):
        f, r = self.go(one(), write(WEAK), FIX_CALC, DONE, DONE, DONE)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        last = events(r)[-1]
        self.assertEqual(last["event"], "blocked", r.stdout[-600:])
        self.assertIn("not proven", last["reason"])
        self.assertIn(ASKED, last["reason"])
        self.assertIn("passes on the code as it was before", last["reason"])
        self.assertNotEqual(self.task()["status"], "done")
        self.assertIn("a + b", self.calc(), "the work stays in the tree")

    def test_one_proof_unproven_beside_a_proven_criterion_closes_and_says_not_proven(self):
        p = one()
        p["criteria"].append({"text": "the project's own test passes", "verify": "python3 test_calc.py"})
        f, r = self.go(p, write(WEAK), FIX_CALC, DONE, DONE, DONE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        last = events(r)[-1]
        self.assertEqual(last["event"], "closed")
        self.assertIn(f"not proven: {ASKED}", last["text"])
        self.assertNotIn("not proven: the project's own test", last["text"], "a criterion with no proof files is untouched")
        self.assertTrue(any(x.startswith("not proven: " + ASKED) for x in last["unproven"]), last["unproven"])

    def strict(self):
        p = smith.core.find_project(self.repo)
        smith.core.write_atomic(os.path.join(p.dir, "run.require-proof"), "")

    def test_strict_close_blocks_a_weak_proof_even_beside_a_passing_criterion(self):
        self.strict()
        p = one()
        p["criteria"].append({"text": "the project's own test passes", "verify": "python3 test_calc.py"})
        _, r = self.go(p, write(WEAK), FIX_CALC, DONE, DONE, DONE)
        self.assertEqual(events(r)[-1]["event"], "blocked", r.stdout[-650:])
        self.assertIn("not proven", events(r)[-1]["reason"])
        self.assertNotEqual(self.task()["status"], "done")

    def test_strict_close_accepts_a_check_that_reproduces_the_bug_then_passes(self):
        self.strict()
        _, r = self.go(one(), write(STRONG), FIX_CALC, DONE)
        self.assertEqual(r.returncode, 0, r.stdout[-650:] + r.stderr)
        self.assertEqual(self.task()["status"], "done")

    def test_a_process_timeout_cannot_supply_the_regression_failure(self):
        self.strict()
        bad = "import calc, sys\nif calc.add(2, 3) != 5:\n    print('deadline exceeded')\n    sys.exit(124)\n"
        _, r = self.go(one(), write(bad), FIX_CALC, DONE)
        self.assertEqual(events(r)[-1]["event"], "blocked", r.stdout[-650:])
        self.assertIn("not proven", events(r)[-1]["reason"])
        self.assertNotEqual(self.task()["status"], "done")

    def test_a_criterion_with_no_proof_files_is_never_run_on_the_before_copy(self):
        p = dict(one(proof=None), steps=[f"write {PROOF} and fix calc.add"])
        f, r = self.go(p, write(WEAK), FIX_CALC, DONE, GAP)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.notes(r), [])
        self.assertNotIn("not proven", events(r)[-1]["text"])

    def test_the_before_copy_is_the_start_state_whatever_the_edit_that_changed_it(self):
        fix = call("run", cmd="printf 'def add(a, b):\\n    return a + b\\n' > calc.py")  # a shell edit, no edit tool
        f, r = self.go(one(), write(WEAK), fix, DONE, write(STRONG), DONE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("passes on the code as it was before your work", sent(f, len(f.seen) - 2),
                      "calc.py was restored from git, not from what the edit tool saw")

    def test_the_working_tree_is_never_touched_and_the_scratch_copy_is_removed(self):
        tmp = os.path.join(self.tmp, "scratch")
        os.makedirs(tmp)
        f, r = self.go(one(), write(WEAK), FIX_CALC, DONE, write(STRONG), DONE, tmp=tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(read_text(os.path.join(self.repo, PROOF)), STRONG)
        self.assertIn("return a + b", self.calc(), "the fix is in the tree the run ends with")
        self.assertEqual([x for x in os.listdir(tmp) if "proof" in x], [], "no scratch copy is left")

    def test_the_overlay_names_only_the_declared_files(self):
        """A file omitted from the proof list is not laid over: its test file fails there as the old tree does."""
        other = call("write", file="extra_note.py", content="X = 1\n")
        p = dict(one(proof=("extra_note.py",)), steps=[f"write {PROOF} and extra_note.py and fix calc.add"])
        f, r = self.go(p, write(WEAK), FIX_CALC, other, DONE, GAP)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual({n["proof"] for n in self.notes(r)}, {"red"},
                         "proof_add.py was not named, so the copy lacks it and its verify fails there: not a pass")

    def test_a_proof_file_not_written_yet_is_not_checked(self):
        f, r = self.go(one(), FIX_CALC, call("done", summary="fixed"), write(STRONG), DONE)
        self.assertEqual(f.script, [], str(events(r)[-1]))
        self.assertEqual(self.task()["status"], "done")
        self.assertNotIn("before your work", sent(f, 2))

    def test_a_check_that_cannot_run_is_no_pass(self):
        """The verify fails on the before copy for its own reasons (the file imports a module the fix adds): accepted."""
        needs = "import helper_new\nassert helper_new.ok() == 5\n"
        mk = call("write", file="helper_new.py", content="def ok():\n    return 5\n")
        f, r = self.go(one(), mk, write(needs), DONE, GAP)  # T-6869: no test ran there, so the finish asks for the regression test
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(f.script, [])
        self.assertEqual(self.task()["status"], "done")

    def test_a_red_that_is_an_import_error_and_no_test_is_no_regression_proof(self):
        """T-6869: the proof fails on the before copy with an ImportError, which says no test ran: it is not red, so the
        finish does not count it as the regression test and asks for one (no GAP reply here: the finish is not done)."""
        self.assertFalse(smith._proof_ran("Traceback (most recent call last):\nImportError: add is not fixed\n"))
        self.assertTrue(smith._proof_ran("F\nAssertionError: 5 != -1\n"), "a test that ran and failed is red")
        bad = "import calc\nif calc.add(2, 3) != 5:\n    raise ImportError('add is not fixed')\n"
        f, r = self.go(one(), write(bad), FIX_CALC, DONE)
        self.assertNotEqual(self.task()["status"], "done", str(events(r)[-1]))  # the old code closed this one as done


TOOL = "#!/bin/sh\npython3 -c 'import calc; assert calc.add(2, 0) == 2'\n"  # a weak proof as a script: passes on the old code
CHMOD = call("run", cmd="chmod +x proof_check.sh")


class Review(CodeCase):
    """T-4590 review: the holes found in the first cut."""
    go, notes = Run.go, Run.notes

    def test_only_a_tests_own_failure_is_a_red_regression_proof(self):  # T-6869 review
        """A timeout (no exit code), a missing file (exit 2) or an empty output named no test: none is a red proof."""
        self.assertFalse(smith._proof_ran("python3: can't open file 'x.py': [Errno 2] No such file\n"))
        self.assertFalse(smith._proof_ran(""), "empty output says no test ran")
        self.assertTrue(smith._proof_ran("F\nAssertionError: 5 != -1\n"), "a test that ran and failed is red")

    def test_a_proof_file_never_written_is_not_proven_at_the_close(self):
        p = dict(one(), criteria=[{"text": ASKED, "verify": "python3 test_calc.py", "proof": [PROOF]}])
        f, r = self.go(p, FIX_CALC, DONE)
        last = events(r)[-1]
        self.assertEqual(last["event"], "blocked", r.stdout[-600:])
        self.assertIn("not proven", last["reason"])
        self.assertIn(ASKED, last["reason"])
        self.assertIn("never written", last["reason"])
        self.assertNotEqual(self.task()["status"], "done")

    def test_one_of_two_named_proof_files_never_written_is_not_proven_beside_a_proven_criterion(self):
        p = dict(one(), criteria=[{"text": ASKED, "verify": f"python3 {PROOF}", "proof": [PROOF, "proof_two.py"]},
                                  {"text": "the project's own test passes", "verify": "python3 test_calc.py"}])
        f, r = self.go(p, write(STRONG), FIX_CALC, DONE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        last = events(r)[-1]
        self.assertEqual(last["event"], "closed")
        self.assertIn(f"not proven: {ASKED}", last["text"])
        self.assertNotIn("not proven: the project's own test", last["text"])

    def test_an_executable_proof_script_keeps_its_mode_on_the_before_copy(self):
        """Without the mode the copy's ./proof_check.sh exits 126, reads as red, and the weak proof goes through."""
        caller = call("write", file=PROOF, content="import subprocess, sys\nsys.exit(subprocess.call(['./proof_check.sh']))\n")
        sh = call("write", file="proof_check.sh", content=TOOL)
        strong = call("run", cmd="printf '#!/bin/sh\\npython3 -c \"import calc; assert calc.add(2, 3) == 5\"\\n' > proof_check.sh")
        p = dict(one(), criteria=[{"text": ASKED, "verify": f"python3 {PROOF}", "proof": [PROOF, "proof_check.sh"]}])
        f, r = self.go(p, caller, sh, CHMOD, FIX_CALC, DONE, strong, DONE, LENS)  # the proof starts a program, so the close asks the adversary question
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("passes on the code as it was before your work", sent(f, len(f.seen) - 3))

    def test_an_executable_file_restored_from_git_keeps_its_mode(self):
        """tool.sh is tracked and executable; the work edits it, so the before copy gets the HEAD blob and its mode."""
        body = "#!/bin/sh\npython3 -c 'import calc; assert calc.add(2, 3) == 5'\n"
        tool = os.path.join(self.repo, "tool.sh")
        with open(tool, "w") as fh:
            fh.write(body)
        os.chmod(tool, 0o755)
        for a in (("add", "tool.sh"), ("commit", "-q", "-m", "tool")):
            subprocess.run(["git", "-C", self.repo, *a], check=True)
        p = dict(one(), criteria=[{"text": ASKED, "verify": "./tool.sh", "proof": [PROOF]}])
        edit = call("run", cmd="echo '# edited' >> tool.sh")  # in place: the mode stays in the working tree
        f, r = self.go(p, write(WEAK), edit, FIX_CALC, DONE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual({n["proof"] for n in self.notes(r)}, {"red"},
                         "./tool.sh ran in the copy (and failed on the old calc): not a 126, not skipped")

    def test_a_verify_that_cannot_run_on_the_before_copy_is_skipped_with_a_note(self):
        """The verify runs a script the work made and the proof did not name: 127 there is no proof failing."""
        mk = call("write", file="newtool.sh", content="#!/bin/sh\npython3 -c 'import calc'\n")
        mod = call("run", cmd="chmod +x newtool.sh")
        p = dict(one(), steps=["write the proof and newtool.sh and fix calc.add"],
                 criteria=[{"text": ASKED, "verify": f"python3 {PROOF} && ./newtool.sh", "proof": [PROOF]}])
        f, r = self.go(p, write(WEAK), mk, mod, FIX_CALC, DONE, GAP)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        got = self.notes(r)
        self.assertEqual({n["proof"] for n in got}, {"skipped"}, got)
        self.assertIn("could not run", " ".join(n.get("why", "") for n in got))
        self.assertNotIn("not proven", events(r)[-1]["text"])

    def test_a_verify_naming_the_trees_absolute_path_is_skipped_with_a_note(self):
        """The copy would run the fixed tree: a pass there proves nothing, so the criterion is not checked."""
        p = dict(one(), criteria=[{"text": ASKED, "verify": f"python3 {self.repo}/{PROOF}", "proof": [PROOF]}])
        f, r = self.go(p, write(WEAK), FIX_CALC, DONE, GAP)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        got = self.notes(r)
        self.assertEqual({n["proof"] for n in got}, {"skipped"}, got)
        self.assertIn("path"," ".join(n.get("why", "") for n in got))
        self.assertNotIn("before your work", "\n".join(sent(f, i) for i in range(len(f.seen))))
        self.assertNotIn("not proven", events(r)[-1]["text"])


class Resume(CodeCase):
    def kill_after(self, p, *script):
        """A run that did its work and hangs at the next request, then killed."""
        first = self.serve("openai", plan(p), *script, HANG)
        proc = subprocess.Popen([sys.executable, FM, "code", "fix add", "--model", "fake"], cwd=self.repo, env=self.env(),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        deadline = time.monotonic() + 60
        hung = False
        try:
            while proc.poll() is None and time.monotonic() < deadline:
                if first.hung.wait(.1):
                    hung = True
                    break
        finally:
            if proc.poll() is None:
                proc.kill()
            out, err = proc.communicate(timeout=30)
        self.assertTrue(hung, f"fm code never reached the hanging request (exit {proc.returncode}) {(out + err)[-800:]}")
        self.assertEqual(self.task()["status"], "active")

    def test_a_refusal_is_reported_without_waiting_for_an_impossible_hang(self):
        first = mock.Mock()
        first.hung.wait.return_value = False
        proc = mock.Mock(returncode=1)
        proc.poll.return_value = 1
        proc.communicate.return_value = ("", "task refused")
        with mock.patch.object(self, "serve", return_value=first), mock.patch.object(subprocess, "Popen", return_value=proc):
            with self.assertRaisesRegex(AssertionError, "task refused"):
                self.kill_after(one())
        first.hung.wait.assert_not_called()
        proc.kill.assert_not_called()

    def journal_path(self):
        return os.path.join(os.path.dirname(os.path.dirname(self.task()["path"])), "code", "T-0001.jsonl")

    def drop_base(self, replace=None):
        path = self.journal_path()
        kept = []
        for x in read_text(path).splitlines():
            if x.strip() and json.loads(x).get("kind") == "proof_base":
                if replace:
                    kept.append(json.dumps(replace))
                continue
            if x.strip():
                kept.append(x)
        with open(path, "w") as fh:
            fh.write("\n".join(kept) + "\n")

    def test_the_base_is_journalled_at_the_start(self):
        self.kill_after(one(), write(WEAK), FIX_CALC)
        recs = [json.loads(x) for x in read_text(self.journal_path()).splitlines() if x.strip()]
        got = [x for x in recs if x.get("kind") == "proof_base"]
        self.assertEqual(len(got), 1, got)
        self.assertIsInstance(got[0]["dirty"], dict)
        self.assertEqual(len(got[0]["head"]), 2)

    def test_a_resumed_run_still_tells_a_proof_that_passes_before_the_work(self):
        self.kill_after(one(), write(WEAK), FIX_CALC)
        f = self.serve("openai", DONE, write(STRONG), DONE)
        r = self.code("--resume", "--model", "fake", "--json", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(f.script, [])
        self.assertIn("passes on the code as it was before your work", sent(f, len(f.seen) - 2))
        self.assertEqual(self.task()["status"], "done")

    def test_a_resumed_run_with_a_weak_proof_never_mended_closes_not_proven(self):
        self.kill_after(one(), write(WEAK), FIX_CALC)
        self.serve("openai", DONE, DONE, DONE)
        r = self.code("--resume", "--model", "fake", "--json", check=False)
        last = events(r)[-1]
        self.assertEqual(last["event"], "blocked", r.stdout[-600:])
        self.assertIn("not proven", last["reason"])
        self.assertNotEqual(self.task()["status"], "done")

    def test_a_resume_that_cannot_restore_the_base_says_the_check_is_off_and_proves_nothing(self):
        self.kill_after(one(), write(WEAK), FIX_CALC)
        self.drop_base()  # a journal that holds no base (lost, or too large to keep)
        self.serve("openai", DONE)
        r = self.code("--resume", "--model", "fake", "--json", check=False)
        notes = [e for e in events(r) if e["event"] == "note" and e.get("proof") == "off"]
        self.assertEqual(len(notes), 1, r.stdout[-800:])
        last = events(r)[-1]
        self.assertEqual(last["event"], "blocked", r.stdout[-600:])
        self.assertIn("not proven", last["reason"])
        self.assertNotEqual(self.task()["status"], "done")

    def test_a_resume_of_a_run_whose_check_was_off_from_the_start_is_not_made_unproven(self):
        self.kill_after(one(), write(WEAK), FIX_CALC)
        self.drop_base({"kind": "proof_base", "off": "the folder is not the top of a git tree"})
        self.serve("openai", DONE, GAP)
        r = self.code("--resume", "--model", "fake", "--json", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("not proven", events(r)[-1]["text"])
        self.assertEqual(self.task()["status"], "done")

    def test_a_unproven_criterion_is_replayed_from_the_journal(self):
        from test_code import journal_text
        f = self.serve("openai", plan(dict(one(), criteria=[
            {"text": ASKED, "verify": f"python3 {PROOF}", "proof": [PROOF]},
            {"text": "the project's own test passes", "verify": "python3 test_calc.py"}])),
            write(WEAK), FIX_CALC, DONE, DONE, DONE)
        self.code("fix add", "--model", "fake", "--json")
        recs = [json.loads(x) for x in journal_text(self).splitlines() if x.strip()]
        got = [r for r in recs if r.get("kind") == "proof_unproven"]
        self.assertEqual(len(got), 1, got)
        self.assertEqual(got[0]["items"][0]["text"], ASKED)
