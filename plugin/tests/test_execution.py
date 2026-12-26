"""T-0695 (Intelligence — steps and execution craft): steps with expected output, diff files checked against steps,
repeated failing commands noticed, a preflight at focus, a resume that re-runs the last green check, and debug
scaffolding caught at the close."""
import os
import subprocess

from helpers import ForemanTestCase, read_text

from sampo import core as c


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def task(self, *steps, scope=None, focus=True):
        self.fm("task", "new", "Parser", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                *[a for s in steps or ["s"] for a in ("--step", s)], *(["--scope", scope] if scope else []),
                *(["--focus"] if focus else []))
        return "T-0001"

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def evidence(self, cmd, step="1"):
        r = self.fm("task", "evidence", "T-0001", "--step", step, "--run", cmd, check=False)
        return r.stdout + r.stderr


class Expect(Base):
    def test_a_steps_expected_output_is_compared_with_the_run(self):
        self.task("Count the rows (expect: 3 rows)")
        self.assertIn("expected \"3 rows\"", self.evidence("echo 2 rows"))
        self.assertIn("expect missed", c.find_brief(self.p, "T-0001").section("Verification evidence"))
        self.evidence("echo 3 rows")
        self.assertIn("expect ✓", c.find_brief(self.p, "T-0001").section("Verification evidence"))


class PlanCheck(Base):
    def test_audit_prep_maps_changed_files_to_the_steps_that_name_them(self):
        self.task("Edit parser.py to read headers")
        self.write("parser.py", "X = 1\n")
        self.write("other.py", "Y = 1\n")
        self.fm("audit", "prep", "T-0001")
        brief = read_text(os.path.join(self.p.dir, "audits", "T-0001.review.md"))
        self.assertIn("## Files vs steps", brief)
        self.assertIn("parser.py — step 1", brief)
        self.assertIn("other.py — no step names it", brief)


class Tried(Base):
    def test_a_third_identical_failing_command_is_noticed_and_resume_lists_it(self):
        self.task()
        self.evidence("sh -c 'exit 1'")
        self.evidence("sh -c 'exit 1'")
        self.assertIn("failed 3 times", self.evidence("sh -c 'exit 1'"))
        self.assertRegex(self.fm("resume", "--no-check").stdout, r"Tried on step 1: .*sh -c 'exit 1' ×3")


class RepeatBoundary(Base):
    def test_smith_recovers_a_saved_stop_without_issuing_another_receipt(self):
        import json
        from unittest import mock
        from sampo import smith
        tid = self.task()
        cmd = "test -f parser.py"
        args = ("task", "evidence", tid, "--ac", "1", "--run", cmd, "--smith-receipt")
        for held in (False, False, True):
            r = self.fm(*args, check=False)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIs(json.loads(r.stdout)["repeat_hold"], held)
        before = c.find_brief(self.p, tid).evidence()
        r = self.fm(*args, check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout), dict(id=tid, ac=1, refused="repeat_hold"))
        owner = mock.Mock(tid=tid, redact=lambda text: text)
        owner.fm.return_value = r.returncode, r.stdout + r.stderr
        with self.assertRaisesRegex(smith.Blocked, "No new check ran"):
            smith.Run._criterion_evidence(owner, 1, cmd)
        owner.log.assert_called_once_with(kind="verify_stalled", action="block", source="prior_evidence",
                                          criterion=1, count=3)
        self.assertEqual(c.find_brief(self.p, tid).evidence(), before)
        self.write("parser.py", "ready = True\n")
        fresh = json.loads(self.fm(*args).stdout)
        self.assertEqual(fresh["exit"], 0)
        self.assertIs(fresh["repeat_hold"], False)

    def test_incomplete_attempts_cannot_lock_out_a_corrected_check(self):
        from sampo import cli
        self.task()
        brief = c.find_brief(self.p, "T-0001")
        tree, world = "123456789abc", "1122334455"
        for index, result in enumerate((
                "✗ exit 124 (timed out after 3s) · deadline",
                "✗ exit 125 · unconfirmed failure",
                "✗ exit 127 · missing command",
                "✗ exit 1 (never ran: missing test module) · import failed",
                "✗ exit 143 · stopped",
                "✗ exit 1 · inconclusive"), 1):
            with self.subTest(result=result):
                for _ in range(3):
                    brief.add_evidence("check", result, ran=True, tree=tree, world=world,
                                       inconclusive=result.endswith("inconclusive"), ac=index)
                self.assertIsNone(cli._evidence_repeat(brief, None, index, "check", (tree, world)))

    def test_unchanged_fourth_attempt_stops_across_restarts_and_a_changed_tree_can_run(self):
        self.task()
        cmd = "test -f parser.py"
        for _ in range(3):
            self.evidence(cmd)
        brief = c.find_brief(self.p, "T-0001")
        self.assertEqual(len(brief.evidence()), 3)
        self.assertIn("3 matching failures", brief.section("Log"))
        self.assertTrue(any(cmd in row and "3 matching failures" in row for row in c.ruled_out(self.p, brief)))
        for option in ([], ["--background"]):
            result = self.fm("task", "evidence", "T-0001", "--step", "1", "--run", cmd, *option, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("3 matching failures", result.stderr)
            self.assertIn("probe", result.stderr)
        self.assertEqual(c.find_brief(self.p, "T-0001").evidence(), brief.evidence())
        self.write("parser.py", "ready = True\n")
        self.assertIn("exit 0", self.evidence(cmd))

    def test_script_criterion_cannot_restart_unchanged_failures_in_the_background(self):
        self.task()
        self.write("criterion.sh", "test -f parser.py\n")
        args = ("task", "evidence", "T-0001", "--ac", "1", "--run-file", "criterion.sh")
        for _ in range(3):
            self.assertNotEqual(self.fm(*args, check=False).returncode, 0)
        result = self.fm(*args, "--background", check=False)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("criterion 1: 3 matching failures", result.stderr)
        self.write("criterion.sh", "test -f criterion.sh\n")
        self.assertIn("exit 0", self.fm(*args).stdout)

    def test_same_command_different_outcomes_are_not_the_same_failure(self):
        from sampo import cli
        self.task("first", "next")
        brief = c.find_brief(self.p, "T-0001")
        tree, world = "123456789abc", "1122334455"
        def record(result, **kw):
            brief.add_evidence("check", result, ran=True, tree=tree, world=world, **kw)
        def held(step=1, ac=None, launch=(tree, world)):
            return cli._evidence_repeat(brief, step, ac, "check", launch)
        def fail(seconds):
            return f"✗ exit 1 · Ran 4 tests in {seconds}s (1 jobs, cpu {seconds} s) / FAILED (1 classes: test_x.Sample)"
        for result in (fail(1), fail(2), "✗ exit 1 · missing card"):
            record(result, step=1)
        self.assertFalse(held())
        for duration in (4, 8, 12):
            record(fail(duration), step=1)
        self.assertTrue(held())
        self.assertFalse(held(step=2))
        self.assertFalse(held(launch=("other", world)))
        self.assertFalse(held(launch=(tree, "different")))
        self.assertFalse(held(launch=(None, world)))
        self.assertFalse(held(step=None, ac=1))
        record("exit 0 · pass", step=1)
        self.assertFalse(held())
        for _ in range(3):
            record("✗ exit 1 · red", ac=1)
        self.assertTrue(held(step=None, ac=1))
        self.assertFalse(held())
        record("✗ exit 1 · different", ac=1)
        self.assertFalse(held(step=None, ac=1))


class Preflight(Base):
    def test_first_focus_reports_missing_scope_and_no_gate_baseline(self):
        self.task(scope="lib/missing.py", focus=False)
        out = self.fm("focus", "T-0001").stdout
        self.assertIn("Preflight", out)
        self.assertIn("lib/missing.py doesn't exist", out)
        self.assertIn("no sampo check on this tree", out)


class ResumeCheck(Base):
    def test_resume_reruns_the_last_green_check_and_reports_drift(self):
        self.write("a.txt", "ok\n")
        self.task()
        self.evidence("test -f a.txt")
        self.assertIn("still passes", self.fm("resume").stdout)
        os.remove(os.path.join(self.repo, "a.txt"))
        self.assertIn("now fails", self.fm("resume").stdout)


class Scaffold(Base):
    def test_debug_scaffolding_in_added_lines_warns_at_close(self):
        self.write("x.py", "def f():\n    return 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "x"], check=True)
        self.task()
        self.write("x.py", "def f():\n    breakpoint()\n    print('ok')\n    msg = 'left a breakpoint() in'\n    print('DEBUG rows', 3)\n    return 1\n")
        from sampo import cli
        warns = cli._close_warnings(self.p, c.find_brief(self.p, "T-0001"), ["x.py"])
        hit = [w for w in warns if "debug scaffolding" in w]
        self.assertTrue(hit and "x.py:2" in hit[0], warns)
        self.assertNotIn("x.py:3", hit[0])
        self.assertNotIn("x.py:4", hit[0])
        self.assertIn("x.py:5", hit[0])

    def test_prose_files_that_mention_debug_calls_stay_quiet(self):
        self.write("NOTES.md", "# notes\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "notes"], check=True)
        self.task()
        self.write("NOTES.md", "# notes\n- warns about `breakpoint()` and `console.log` left in code\n")
        from sampo import cli
        warns = cli._close_warnings(self.p, c.find_brief(self.p, "T-0001"), ["NOTES.md"])
        self.assertFalse([w for w in warns if "debug scaffolding" in w], warns)


class BoardClose(Base):
    # T-0956: one verdict line before the close warnings, a Landed line last, conflict markers caught
    def committed(self, rel, text):
        self.write(rel, text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)

    def finish(self, *extra):
        return self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true", *extra)

    def test_conflict_markers_and_debug_lines_in_changed_files_warn(self):
        self.committed("x.py", "A = 1\n")
        self.committed("app.js", "let a = 1;\n")
        self.task()
        self.write("x.py", "<" * 7 + " HEAD\nA = 1\n" + "=" * 7 + "\nA = 2\n" + ">" * 7 + " theirs\n")
        self.write("app.js", "let a = 1;\ndebugger;\nconsole.log(a);\n  debugger\n")
        from sampo import cli
        warns = cli._close_warnings(self.p, c.find_brief(self.p, "T-0001"), ["x.py", "app.js"])
        conflict = [w for w in warns if "conflict marker" in w]
        self.assertTrue(conflict and all(f"x.py:{n}" in conflict[0] for n in (1, 3, 5)), warns)
        debug = [w for w in warns if "debug scaffolding" in w]
        self.assertTrue(debug and all(f"app.js:{n}" in debug[0] for n in (2, 3, 4)), warns)  # with or without ;

    def test_finish_prints_one_verdict_line_before_the_warnings(self):
        self.committed("x.py", "A = 1\n")
        self.task()
        self.write("x.py", "A = 1\nbreakpoint()\n" + ">" * 7 + " theirs\n")
        err = self.finish().stderr.splitlines()
        warns = [i for i, ln in enumerate(err) if ln.startswith("sampo: warning: ")]
        verdict = [i for i, ln in enumerate(err) if ln.startswith(f"sampo: {len(warns)} warnings: ")]
        self.assertTrue(warns and verdict and verdict[0] < warns[0], err)
        self.assertIn("debug scaffolding", err[verdict[0]])
        self.assertIn("conflict marker", err[verdict[0]])

    def test_a_fetched_ticket_s_close_names_the_post_back_command(self):  # T-1870: outward only when asked
        from sampo import cli
        self.committed("x.py", "A = 1\n")
        self.task()
        cli.mutate(self.p, "T-0001", lambda x: x.set_section("Raw request", "> Parser\n> CONTEXT: ticket jira "
                                                               "PROJ-12 0123456789ab, fetched by fm inbox ticket"), "t")
        self.write("x.py", "A = 2\n")
        out = self.finish("--commit", "Parser").stdout.strip().splitlines()
        self.assertEqual((out[-2], out[-1][:18]), ("Post it back (outward, only when wanted, once pushed): sampo inbox ticket --post "
                                                   "T-0001 — one comment on jira PROJ-12", "Landed: committed "))

    def test_finish_ends_with_a_landed_line(self):
        self.committed("x.py", "A = 1\n")
        self.task()
        self.write("x.py", "A = 2\n")
        self.assertEqual(self.finish().stdout.strip().splitlines()[-1], "Landed: not committed (1 file uncommitted)")
        self.fm("task", "new", "Again", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus")
        self.write("x.py", "A = 3\n")
        last = self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true", "--commit", "Again",
                       "--with", "x.py").stdout.strip().splitlines()[-1]  # T-1169: x.py was left dirty at focus
        sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True).stdout.strip()
        self.assertEqual(last, f"Landed: committed {sha} · not pushed")
        remote = os.path.join(self.tmp, "remote.git")
        subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
        subprocess.run(["git", "-C", self.repo, "push", "-q", remote, "HEAD:refs/heads/main"], check=True)
        subprocess.run(["git", "-C", self.repo, "fetch", "-q", remote, "main:refs/remotes/origin/main"], check=True)
        from sampo import cli
        # T-14283: the commit was made by the finish above, not by this process's close, so it reads as work already committed
        self.assertEqual(cli._landed(self.p, c.find_brief(self.p, "T-0002")), f"Landed: nothing to commit; its work is {sha} · pushed")

    def test_landed_leaves_out_an_untracked_pyc_as_the_commit_does(self):  # T-4014: a check's bytecode isn't work
        self.committed("x.py", "A = 1\n")
        self.task()
        self.write("x.py", "A = 2\n")
        self.write("__pycache__/x.cpython-313.pyc", "\x00bytecode")
        last = self.finish("--commit", "Two").stdout.strip().splitlines()[-1]
        sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True).stdout.strip()
        self.assertEqual(last, f"Landed: committed {sha} · not pushed")

    def test_landed_counts_only_this_tasks_files_and_shows_on_a_commit_retry(self):
        self.committed("x.py", "A = 1\n")
        self.committed("y.py", "B = 1\n")
        self.task()
        self.write("x.py", "A = 2\n")
        self.write("y.py", "B = 2\n")  # another task's edit, still uncommitted
        c.log_event(self.p, "touched", task="T-0009", data={"file": os.path.join(self.repo, "y.py")})
        out = self.finish("--commit", "x").stdout
        sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True).stdout.strip()
        self.assertEqual(out.strip().splitlines()[-1], f"Landed: committed {sha} · not pushed")
        self.assertIn("Landed: nothing to commit; its work is", self.fm("task", "finish", "T-0001", "--commit", "again").stdout)

    def test_landed_names_the_repair_even_when_another_task_later_touched_the_same_file(self):
        from sampo import cli

        self.committed("x.py", "A = 1\n")
        self.task()
        for subject in ("T-0001 Correct the value", "T-0002 Add a second field"):
            self.write("x.py", "A = 2\n" + ("B = 3\n" if "0002" in subject else ""))
            subprocess.run(["git", "-C", self.repo, "commit", "-qam", subject], check=True)
        sha = c._git(self.repo, "rev-parse", "--short", "HEAD^").strip()
        b = c.find_brief(self.p, "T-0001")
        self.assertEqual(cli._landed(self.p, b), f"Landed: nothing to commit; its work is {sha} · not pushed")  # T-14283: by hand, not this close
        self.write("x.py", "A = 4\n")
        self.assertIn("not committed", cli._landed(self.p, b))

    def test_landed_lists_files_an_open_task_holds(self):  # T-2260
        self.committed("x.py", "A = 1\n")
        self.committed("y.py", "B = 1\n")
        self.task()
        self.fm("task", "new", "Other", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.write("x.py", "A = 2\n")
        self.write("y.py", "B = 2\n")
        c.log_event(self.p, "touched", task="T-0002", data={"file": os.path.join(self.repo, "y.py")})
        last = self.finish("--commit", "x").stdout.strip().splitlines()[-1]
        sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True).stdout.strip()
        self.assertEqual(last, f"Landed: committed {sha} · not pushed (+1 held for T-0002)")

    def test_landed_does_not_claim_a_merge_s_commit_as_its_own(self):  # T-2260
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True)
        self.committed("x.py", "A = 1\n")
        self.task()
        git("checkout", "-qb", "side")
        self.write("x.py", "A = 2\n")
        git("commit", "-qam", "side")
        git("checkout", "-q", "-")
        git("merge", "-q", "--no-ff", "-m", "merge side", "side")
        from sampo import cli
        last = cli._landed(self.p, c.find_brief(self.p, "T-0001"))
        sha = subprocess.run(["git", "-C", self.repo, "log", "-1", "--format=%h", "--", "x.py"], capture_output=True,
                             text=True).stdout.strip()  # the commit git says last changed it (the side's)
        self.assertEqual(last, f"Landed: files already in {sha} (not this task's commit)")

    def test_landed_claims_a_lane_merge_that_names_the_task(self):  # T-2260
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True)
        self.committed("x.py", "A = 1\n")
        self.task()
        git("checkout", "-qb", "side")
        self.write("x.py", "A = 2\n")
        git("commit", "-qam", "the work (T-0001)")
        git("checkout", "-q", "-")
        git("merge", "-q", "--no-ff", "-m", "Merge T-0001: the work", "side")
        from sampo import cli
        self.assertRegex(cli._landed(self.p, c.find_brief(self.p, "T-0001")), r"^Landed: nothing to commit; its work is [0-9a-f]+ · ")

    def test_a_merged_task_closed_after_another_task_commits_its_file_says_nothing_to_commit(self):  # T-14283
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True, text=True).stdout
        self.committed("x.py", "A = 1\n")
        self.task()
        git("checkout", "-qb", "side")
        self.write("x.py", "A = 2\n")
        git("commit", "-qam", "the work (T-0001)")
        git("checkout", "-q", "-")
        git("merge", "-q", "--no-ff", "-m", "Merge T-0001: the work", "side")
        self.fm("task", "new", "Two", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        self.write("x.py", "A = 3\n")
        self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true", "--commit", "Two", "--with", "x.py")
        from sampo import cli
        line = cli._landed(self.p, c.find_brief(self.p, "T-0001"))
        shas = {git("rev-parse", "--short", r).strip() for r in ("side", "HEAD^")}  # its commit, or the merge that holds it
        self.assertIn(line, {f"Landed: nothing to commit; its work is {s} · not pushed" for s in shas}, line)

    def test_a_close_in_its_own_lane_commits_what_it_wrote(self):
        # T-4049: four lane closes on 2026-11-09 left their CHANGELOG line uncommitted, each needing a hand commit
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True,  # noqa: E731
                                        check=True).stdout
        self.committed("x.py", "A = 1\n")
        self.task()
        git("checkout", "-qb", "foreman/T-0001")
        self.write("x.py", "A = 2\n")
        self.finish("--changelog", "x is 2")
        self.assertEqual(git("status", "--porcelain", "--", "x.py"), "")
        self.assertEqual(git("log", "-1", "--format=%s").strip(), "T-0001: close")
        git("checkout", "-q", "-")  # off its lane branch, a close without --commit still commits nothing
        self.fm("task", "new", "Two", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        self.write("y.py", "B = 1\n")
        self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true")
        self.assertIn("y.py", git("status", "--porcelain"))

    def test_a_line_that_says_nothing_changed_is_no_release_note(self):  # T-13726
        from types import SimpleNamespace
        from sampo import cli
        path = os.path.join(self.repo, "CHANGELOG.md")
        text = "# Log\n\n## Unreleased\n\n"

        def after(tid, said):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            cli._changelog_line(self.p, SimpleNamespace(id=tid, meta={}), {"changelog": f"{said} ({tid})."})
            with open(path, encoding="utf-8") as f:
                return f.read()
        for said in ("No user-visible change: the queue is already advanced (no code changed)", "no code change", "none: a check only"):
            self.assertEqual(after("T-9001", said), text, said)
        self.assertIn("No change of a lane is lost", after("T-9002", "No change of a lane is lost at a stop"))

    def test_a_lane_close_takes_its_changelog_line_or_is_refused(self):
        # T-4054: T-4037, T-4045 and T-4051 closed in their lanes with no CHANGELOG line; the land refused them later
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True,  # noqa: E731
                                        check=True).stdout
        self.committed("CHANGELOG.md", "# Log\n\n## Unreleased\n\n")
        self.task()
        git("checkout", "-qb", "foreman/T-0001")
        self.write("x.py", "A = 2\n")
        p = self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("--changelog", p.stderr)
        self.assertNotEqual(self.fm_json("task", "show", "T-0001")["status"], "done")
        self.finish("--changelog", "Parsers parse")
        with open(os.path.join(self.repo, "CHANGELOG.md"), encoding="utf-8") as f:
            self.assertIn("- Parsers parse (T-0001).\n", f.read())
        self.assertEqual(git("status", "--porcelain"), "")

    def test_a_doc_the_finish_names_is_committed_though_another_task_touched_it(self):  # T-2251
        self.committed("CHANGELOG.md", "# Log\n")
        self.task()
        self.write("CHANGELOG.md", "# Log\n- shell edit\n")  # no touched record for this task
        c.log_event(self.p, "touched", task="T-0009", data={"file": os.path.join(self.repo, "CHANGELOG.md")})
        out = self.finish("--docs", "CHANGELOG.md", "--commit", "x").stdout
        shown = subprocess.run(["git", "-C", self.repo, "show", "--name-only", "--format=", "HEAD"],
                               capture_output=True, text=True).stdout
        self.assertIn("CHANGELOG.md", shown)
        self.assertRegex(out.strip().splitlines()[-1], r"^Landed: committed ")
        self.assertEqual(subprocess.run(["git", "-C", self.repo, "status", "--porcelain", "--", "CHANGELOG.md"],
                                        capture_output=True, text=True).stdout, "")

    def test_proposed_docs_outside_scope_refuse_both_preview_and_finish_before_verifying(self):
        # T-14639: the saved Docs impact first claimed these files after verification, in task done.
        self.committed("docs/LANE_REVIEW.md", "old\n")
        self.committed("REPORT.md", "old\n")
        tid = self.task(scope="src/**")
        for rel in ("docs/LANE_REVIEW.md", "REPORT.md"):
            self.write(rel, "new\n")
            c.log_event(self.p, "touched", task="T-0009", data={"file": os.path.join(self.repo, rel)})
        marker = os.path.join(self.tmp, "ran")
        cmd = ["task", "finish", tid, "--docs", "docs/LANE_REVIEW.md and REPORT.md", "--audit", "self",
               "--run", f"touch {marker}"]
        prior = read_text(c.find_brief(self.p, tid).path)
        with self.subTest("preview"):
            preview = self.fm(*cmd, "--dry", "--json", check=False)
            self.assertEqual(preview.returncode, 1, preview.stdout + preview.stderr)
            self.assertIn('"kind": "scope"', preview.stdout)
            self.assertIn("docs/LANE_REVIEW.md", preview.stdout)
            self.assertIn("REPORT.md", preview.stdout)
            self.assertEqual(read_text(c.find_brief(self.p, tid).path), prior)
        with self.subTest("finish"):
            refused = self.fm(*cmd, check=False)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("edited outside scope [src/**]", refused.stderr)
            self.assertIn("nothing ran", refused.stderr)
            self.assertFalse(os.path.exists(marker))
            b = c.find_brief(self.p, tid)
            self.assertEqual(b.meta["scope"], ["src/**"])
            self.assertFalse(b.evidence())
            self.assertFalse(b.section("Docs impact").strip())
        self.fm("task", "set", tid, "scope+=docs/LANE_REVIEW.md,REPORT.md")
        self.fm(*cmd)
        self.assertTrue(os.path.isfile(marker))
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def test_report_docs_on_a_landed_task_are_checked_in_the_preflight(self):
        from sampo import cli, lanes
        self.committed("REPORT.md", "old\n")
        tid = self.task(scope="src/**")
        self.write("src/app.py", "n = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src/app.py"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", f"Change app ({tid})"], check=True)
        self.committed("REPORT.md", "new\n")  # separate from the task's named commit
        cli.mutate(self.p, tid, lambda x: x.set_section(lanes.CLOSE_FIELDS, "DOCS: REPORT.md"), "test")
        self.assertNotIn("REPORT.md", cli._task_view(self.p, c.find_brief(self.p, tid))[0])
        result = self.fm("task", "finish", tid, "--dry", "--audit", "self", check=False)
        self.assertIn("edited outside scope [src/**]: REPORT.md", result.stdout)
        self.assertFalse(c.find_brief(self.p, tid).section("Docs impact").strip())

    def test_proposed_none_cannot_hide_an_existing_docs_claim(self):
        from sampo import cli
        self.committed("REPORT.md", "old\n")
        tid = self.task(scope="src/**")
        self.write("REPORT.md", "new\n")
        c.log_event(self.p, "touched", task="T-0009", data={"file": os.path.join(self.repo, "REPORT.md")})
        cli.mutate(self.p, tid, lambda x: x.set_section("Docs impact", "REPORT.md"), "test")
        preview = self.fm("task", "finish", tid, "--dry", "--docs", "none: internal", "--audit", "self", check=False)
        self.assertIn("edited outside scope [src/**]: REPORT.md", preview.stdout)

    def test_proposed_docs_leave_another_open_tasks_file_alone(self):
        self.committed("REPORT.md", "old\n")
        tid = self.task(scope="src/**")
        self.fm("task", "new", "Other", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.write("REPORT.md", "another task's work\n")
        c.log_event(self.p, "touched", task="T-0002", data={"file": os.path.join(self.repo, "REPORT.md")})
        self.finish("--docs", "REPORT.md", "--dry")
        self.finish("--docs", "REPORT.md")
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def named(self, docs, other_open=False, rel="CHANGELOG.md"):  # T-2251: what _claimed takes from a Docs impact
        from sampo import cli
        self.committed(rel, "a\n")
        self.task()
        self.write(rel, "b\n")
        if other_open:
            self.fm("task", "new", "Other", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        c.log_event(self.p, "touched", task="T-0002" if other_open else "T-0009",
                    data={"file": os.path.join(self.repo, rel)})
        cli.mutate(self.p, "T-0001", lambda x: x.set_section("Docs impact", docs), "test")
        b = c.find_brief(self.p, "T-0001")
        return cli._claimed(self.p, b, cli._others(self.p, b))

    def test_a_doc_another_open_task_is_editing_is_not_claimed(self):
        self.assertNotIn("CHANGELOG.md", self.named("CHANGELOG.md", other_open=True))

    def test_docs_paths_keep_their_leading_dot(self):
        self.assertIn(".github/x.yml", self.named("./.github/x.yml updated.", rel=".github/x.yml"))

    def test_a_none_docs_impact_claims_nothing(self):
        self.assertEqual(self.named("none: CHANGELOG.md untouched"), set())

    def test_docs_paths_outside_the_repo_or_in_foreman_state_claim_nothing(self):
        self.assertEqual(self.named("../CHANGELOG.md /etc/passwd .foreman/x .sampo/x"), set())

    def test_tier_drift_has_a_short_kind_in_the_verdict(self):
        from sampo import cli
        self.assertEqual(cli._warning_kind("T-0956 was planned S, but its diff is M-sized (3 files, 90 lines): x"),
                         "tier drift")
        self.assertEqual(cli._warning_kind("debug scaffolding in added lines: a.py:3"), "debug scaffolding")


class CommitChangelog(Base):  # T-6539: a close without --commit commits the CHANGELOG line it wrote, and only that
    def git(self, *a):
        return subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True, check=True).stdout

    def committed(self, rel, text):
        self.write(rel, text)
        self.git("add", "-A")
        self.git("commit", "-qm", "base")

    def finish(self, *extra):
        return self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true", *extra)

    def test_a_close_without_commit_commits_its_changelog_line_only(self):
        self.committed("CHANGELOG.md", "# Log\n\n## Unreleased\n\n")
        self.task()
        self.write("x.py", "A = 2\n")  # the task's own work stays uncommitted
        before = self.git("rev-parse", "HEAD")
        self.finish("--changelog", "Parsers parse")
        self.assertNotEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual(self.git("log", "-1", "--format=%s").strip(), "T-0001: CHANGELOG line")
        self.assertEqual(self.git("show", "--name-only", "--format=", "HEAD").split(), ["CHANGELOG.md"])
        self.assertIn("- Parsers parse (T-0001).", self.git("show", "HEAD:CHANGELOG.md"))
        self.assertIn("x.py", self.git("status", "--porcelain"))
        self.assertEqual(self.git("status", "--porcelain", "--", "CHANGELOG.md"), "")

    def test_a_changelog_with_other_edits_gets_the_line_but_no_commit(self):
        self.committed("CHANGELOG.md", "# Log\n\n## Unreleased\n\n")
        self.task()
        self.write("CHANGELOG.md", "# Log\n\n## Unreleased\n\nsomeone's draft\n\n")  # another edit, not this task's
        before = self.git("rev-parse", "HEAD")
        self.finish("--changelog", "Parsers parse")
        with open(os.path.join(self.repo, "CHANGELOG.md"), encoding="utf-8") as f:
            self.assertIn("- Parsers parse (T-0001).\n", f.read())
        self.assertEqual(self.git("rev-parse", "HEAD"), before, "the other edit is not committed by the close")
        self.assertIn("CHANGELOG.md", self.git("status", "--porcelain"))

    def test_a_changelog_with_other_edits_says_why_it_was_not_committed(self):
        self.committed("CHANGELOG.md", "# Log\n\n## Unreleased\n\n")
        self.task()
        self.write("CHANGELOG.md", "# Log\n\n## Unreleased\n\nsomeone's draft\n\n")
        r = self.finish("--changelog", "Parsers parse")
        self.assertIn("written but not committed: CHANGELOG.md already had other edits", r.stderr)

    def commit_line(self, leaks=None, turn_error=None):
        """Runs _commit_changelog_line in this process on a CHANGELOG.md that holds the task's line, uncommitted; returns
        (HEAD moved, stderr)."""
        import contextlib
        import io
        from unittest import mock
        from sampo import cli
        self.committed("CHANGELOG.md", "# Log\n\n## Unreleased\n\n")
        self.task()
        self.write("CHANGELOG.md", "# Log\n\n## Unreleased\n\n- Parsers parse (T-0001).\n")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        before = self.git("rev-parse", "HEAD")
        err = io.StringIO()
        patches = [mock.patch.object(cli, "_dry_leaks", return_value=leaks)] if leaks != "scan" else []
        if turn_error:
            patches.append(mock.patch.object(cli, "_trunk_turn", side_effect=cli.UsageError(turn_error)))
        with contextlib.ExitStack() as st, contextlib.redirect_stderr(err):
            for pt in patches:
                st.enter_context(pt)
            cli._commit_changelog_line(p, b)
        return self.git("rev-parse", "HEAD") != before, err.getvalue()

    def test_a_credential_in_the_line_is_not_committed_and_is_said(self):
        moved, err = self.commit_line(leaks=["CHANGELOG.md: a token"])
        self.assertFalse(moved)
        self.assertIn("credential scan of CHANGELOG.md did not pass", err)

    def test_a_scan_git_could_not_make_is_not_a_commit(self):
        moved, err = self.commit_line(leaks=None)
        self.assertFalse(moved)
        self.assertIn("did not pass", err)

    def test_a_skipped_scan_is_not_a_commit(self):
        moved, err = self.commit_line(leaks="skip")
        self.assertFalse(moved)
        self.assertIn("did not pass", err)

    def test_a_train_holding_the_trunk_leaves_the_line_uncommitted_and_the_close_says_so(self):
        moved, err = self.commit_line(leaks=[], turn_error="a merge train holds the trunk")
        self.assertFalse(moved)
        self.assertIn("written but not committed: a merge train holds the trunk", err)

    def test_a_clean_scan_commits_the_line(self):
        moved, err = self.commit_line(leaks=[])
        self.assertTrue(moved, err)
        self.assertEqual(err, "")
