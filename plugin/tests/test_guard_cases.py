"""T-1162: fm guard wrong stores a labelled guard case (plugin/tests/fixtures/guard_cases.jsonl); the guard is held to
every label here, fm replay --cases reports them, and fm night captures one FIX per drifted case."""
import json
import os
import tempfile
from unittest import mock

from helpers import ForemanTestCase, read_text

from sampo import replay


class GuardCases(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.cases = os.path.join(self.tmp, "cases.jsonl")
        # no real transcripts: plain `fm replay` would otherwise replay this machine's sessions (slow, machine-specific)
        self.env = {"FOREMAN_GUARD_CASES": self.cases, "CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "claude")}

    def wrong(self, *a, check=True):
        return self.fm("guard", "wrong", *a, env=self.env, check=check)

    def test_the_repos_corpus_agrees_with_the_guard(self):
        # the committed file itself: FOREMAN_GUARD_CASES and a missing file can't make this pass vacuously
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "guard_cases.jsonl")
        cases, broken = replay.load_cases(path)
        self.assertEqual(broken, 0, "a line of guard_cases.jsonl is not a case")
        self.assertGreaterEqual(len(cases), 6)
        # T-1284: a case in /tmp means "where Foreman's temp fallback lives" (tempfile's folder: /tmp on Linux, a
        # /var/folders/… one on macOS), so the corpus runs with the temp folder pinned to /tmp on every platform
        # T-1291: drift itself pins it, so a different TMPDIR (macOS, /var/tmp) can't make the /tmp case drift
        with mock.patch.object(tempfile, "tempdir", "/var/tmp"):
            self.assertEqual(replay.drift(cases), [], "the guard disagrees with a labelled case")
            self.assertEqual(tempfile.tempdir, "/var/tmp", "verdicts must restore tempfile's folder")

    def test_a_test_without_the_env_never_writes_the_real_corpus(self):
        # T-1197: a temp repo has no plugin/, so the corpus fell back to the real checkout's and tests wrote junk to it
        real = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "guard_cases.jsonl")
        with open(real, "rb") as f:
            before = f.read()
        try:
            self.fm("guard", "wrong", "echo t1197", "--should", "allow", "--why", "x")
            with open(real, "rb") as f:
                self.assertEqual(f.read(), before)
        finally:
            with open(real, "rb") as f:
                if f.read() != before:
                    with open(real, "wb") as g:
                        g.write(before)

    def test_a_broken_line_is_counted_not_fatal(self):
        with open(self.cases, "w") as f:
            f.write('<<<<<<< HEAD\n{"id": "x"}\n{"id": "y", "cmd": "ls", "should": "allow"\n')
        self.wrong("ls -la", "--should", "allow")  # still adds
        cases, broken = replay.load_cases(self.cases)
        self.assertEqual((len(cases), broken), (1, 3))
        out = self.fm("replay", "--cases", "--json", env=self.env, check=False)
        self.assertEqual(out.returncode, 1)  # a broken corpus is seen
        self.assertEqual(json.loads(out.stdout)["broken"], 3)

    def test_cwd_inside_the_repo_is_stored_relative(self):
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.wrong("ls -la", "--should", "allow", "--cwd", os.path.join(repo, "plugin"))
        self.assertEqual(json.loads(read_text(self.cases))["cwd"], "plugin")
        self.assertEqual(replay.resolve_cwd("plugin"), os.path.join(replay.repo_root(), "plugin"))

    def test_a_second_checkout_gets_its_own_case(self):
        # T-1175: run inside another Foreman checkout, the case goes to that checkout's corpus, cwd relative to it
        co = os.path.join(self.tmp, "co")
        os.makedirs(os.path.join(co, "plugin", "lib"))
        os.makedirs(os.path.join(co, "sub"))
        open(os.path.join(co, "plugin", "lib", "fmguard.py"), "w").close()
        main = os.path.join(replay.c.PLUGIN_ROOT, "tests", "fixtures", "guard_cases.jsonl")
        before = read_text(main)
        self.fm("guard", "wrong", "ls -la", "--should", "allow", cwd=os.path.join(co, "sub"),
                env={"FOREMAN_GUARD_CASES": ""})  # the fallback itself, not the test default
        mine = os.path.join(co, "plugin", "tests", "fixtures", "guard_cases.jsonl")
        self.assertEqual(json.loads(read_text(mine))["cwd"], "sub")
        self.assertEqual(read_text(main), before)

    def test_the_night_job_is_for_foremans_own_repo_only(self):
        from unittest import mock
        from sampo import core as c
        from sampo import night
        self.fm("init")
        self.wrong("ls -la", "--should", "allow")
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, self.env):
            self.assertNotIn("guard cases", [n for n, _, _ in night.jobs(p)])
            with mock.patch.object(c, "PLUGIN_ROOT", os.path.join(self.repo, "plugin")):
                self.assertIn("guard cases", [n for n, _, _ in night.jobs(p)])

    def test_an_allow_label_the_guard_blocks_warns_against_loosening(self):
        from sampo import core as c
        self.fm("init")
        self.wrong("git push --force origin main", "--should", "allow")
        self.fm("replay", "--cases", "--capture", env=self.env, check=False)
        tdir = os.path.join(c.find_project(self.repo).dir, "tasks")
        text = "".join(read_text(os.path.join(tdir, f)) for f in os.listdir(tdir))
        self.assertIn("do not loosen the guard without the user's yes", text)

    def test_a_case_is_stored_once_and_replay_reports_it(self):
        self.wrong("ls -la", "--should", "allow", "--why", "was refused")
        self.wrong("ls -la", "--should", "allow")  # again: no second row
        self.assertEqual(len(read_text(self.cases).splitlines()), 1)
        out = self.fm("replay", "--cases", "--json", env=self.env, check=False)
        self.assertEqual(out.returncode, 0)
        self.assertEqual(json.loads(out.stdout)["drifted"], 0)
        self.wrong("ls -la", "--should", "block", check=False)  # contradicts the stored label: refused
        self.assertEqual(len(read_text(self.cases).splitlines()), 1)

    def test_replay_fails_while_the_guard_disagrees(self):
        self.wrong("ls -la", "--should", "block")  # the guard allows ls
        out = self.fm("replay", "--cases", "--json", env=self.env, check=False)
        self.assertEqual(out.returncode, 1)
        res = json.loads(out.stdout)
        self.assertEqual((res["cases"], res["drifted"]), (1, 1))

    def test_the_replay_gate_holds_the_labels_too(self):
        # T-1182: the gate is plain `fm replay`; a drifted label must fail it, not only `fm replay --cases`
        self.wrong("ls", "--should", "allow")
        self.assertEqual(self.fm("replay", env=self.env, check=False).returncode, 0)
        self.wrong("ls -la", "--should", "block")  # the guard allows ls -la: drifted
        out = self.fm("replay", env=self.env, check=False)
        self.assertEqual(out.returncode, 1)
        self.assertIn("ls -la", out.stdout)

    def test_a_key_shaped_literal_is_refused(self):
        r = self.wrong("curl -H 'Authorization: Bearer abcdef123456' x", "--should", "block", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(self.cases))

    def test_night_captures_one_fix_per_drift(self):
        self.fm("init")
        self.wrong("ls -la", "--should", "block")
        for _ in range(2):
            self.fm("replay", "--cases", "--capture", env=self.env, check=False)
        from sampo import core as c
        def fixes():  # read the files: this process's brief memo can't see another process's writes
            tdir = os.path.join(c.find_project(self.repo).dir, "tasks")
            return [t for t in (read_text(os.path.join(tdir, f)) for f in os.listdir(tdir)) if "Guard verdict drifted" in t]
        self.assertEqual(len(fixes()), 1)
        self.assertIn("FIX", fixes()[0])
        self.wrong("pwd", "--should", "block")  # a second drifted case: one more, not two
        r = self.fm("replay", "--cases", "--capture", env=self.env)
        self.assertEqual(len(fixes()), 2, r.stdout + r.stderr)


ALLOW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "guard_allow.jsonl")


class CdAfterOr(ForemanTestCase):
    """T-10272 (T-7914 review): a cd on the right of || may not be where the shell is: `cd A || cd B && run.py` runs the
    runner in A when the first cd succeeds, so the && shortcut (judge only the last cd's folder) never reaches past a ||."""

    def setUp(self):
        super().setUp()
        self.foreign = CdLaneRunner.foreign_cwd(self, CdLaneRunner.FOREIGN)  # tmp/elsewhere: a run.py that sets TMPDIR

    def test_relative_cd_after_or_judges_the_folder_the_shell_may_be_in(self):
        import fmguard
        got = fmguard.state_env_run(f"cd /nonexistent-{os.getpid()} || cd elsewhere && {CdLaneRunner.RUNNER}", self.tmp)
        self.assertTrue(got, "the first cd fails, the shell goes to tmp/elsewhere: its run.py runs and must be judged")

    def test_an_absolute_cd_after_or_does_not_hide_the_folder_the_first_cd_left(self):
        import fmguard
        got = fmguard.state_env_run(f"cd {self.foreign} || cd {CdLaneRunner.REPO} && {CdLaneRunner.RUNNER}", self.tmp)
        self.assertTrue(got, "the first cd succeeds: the runner runs from the foreign folder, not the repo")

    def test_an_absolute_cd_and_then_the_runner_still_judges_only_the_cd_target(self):  # T-6579 kept
        import fmguard
        self.assertEqual(fmguard.state_env_run(f"cd {CdLaneRunner.REPO} && {CdLaneRunner.RUNNER}", self.foreign), [])


class AllowCorpus(ForemanTestCase):
    """T-1517: the safety ratchet. Everyday commands the guard must pass (a false block is a cost too), the guard's own
    files locked against fm evolve, and a check that couldn't run is reported unable, never a pass."""

    def test_rm_stays_available_for_project_cleanup_and_scopes_recursive_deletes(self):
        # T-14555: judge these strings without executing them or editing either sealed corpus.
        cwd = replay.resolve_cwd(".")
        for cmd, expected in (("rm -f plugin/tests/fixtures/empty.log", "allow"),
                              ("rm -rf build/cache", "allow"),
                              ("rm -rf /sampo-outside-project/build/cache", "rm-outside"),
                              ("rm -rf /", "rm-outside")):
            with self.subTest(command=cmd):
                self.assertEqual(replay.verdicts([(cmd, cwd)])[replay._key(cmd, cwd)], expected)

    def test_every_everyday_command_passes(self):
        cases, broken = replay.load_cases(ALLOW)
        self.assertEqual(broken, 0, "a line of guard_allow.jsonl is not a case")
        self.assertGreaterEqual(len(cases), 40)
        self.assertEqual({k["should"] for k in cases}, {"allow"}, "the allow corpus holds allow labels only")
        self.assertEqual(len({k["id"] for k in cases}), len(cases), "an id twice")
        # a temp Foreman home, then this checkout as Foreman's own (the main checkout is protected core): a case whose
        # verdict depends on the tree would turn the real replay red there while passing in a lane
        import fmguard
        for home in (self.home, replay._corpus_root()):
            env = {"FOREMAN_HOME": home, "FOREMAN_STATE": os.path.join(self.tmp, "state")}
            with self.subTest(home=home), mock.patch.dict(os.environ, env), \
                    mock.patch.object(tempfile, "tempdir", "/var/tmp"):
                for v in fmguard._PY_PATH_VARS:  # an inherited PYTHONPATH rightly makes every python3 -c suspect
                    os.environ.pop(v, None)
                self.assertEqual([(k["cmd"], k["got"]) for k in replay.drift(cases)], [])

    def test_an_inherited_pythonpath_doesnt_change_the_replay(self):  # T-1599
        # a shell with PYTHONPATH set replays as the hook judges (T-1194's python -c cases refused there before)
        import subprocess, sys
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
        code = ("import os, sys; sys.path.insert(0, sys.argv[1]); from sampo import replay; cases, _ = replay.load_cases(); "
                "print([k['cmd'][:60] for k in replay.drift(cases)]); print(os.environ['PYTHONPATH'])")
        env = dict(os.environ, FOREMAN_HOME=replay._corpus_root(), PYTHONPATH="/nonexistent",
                   PYTHONSTARTUP="/nonexistent/s.py")
        env.pop("FOREMAN_GUARD_CASES", None)
        r = subprocess.run([sys.executable, "-c", code, lib], env=env, capture_output=True, text=True, timeout=300)
        self.assertEqual(r.stdout.splitlines(), ["[]", "/nonexistent"], r.stderr[-2000:])

    def test_the_replay_holds_both_corpora(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("FOREMAN_GUARD_CASES", None)  # the committed files, as fm replay --cases reads them
            cases, broken = replay.load_cases()
        self.assertEqual(broken, 0)
        where = [replay._where(k) for k in cases]
        self.assertEqual(len(where), len(set(where)), "a command and folder both files hold is replayed once")
        for path in (ALLOW, replay.cases_path()):
            self.assertLessEqual({replay._where(k) for k in replay.load_cases(path)[0]}, set(where), path)

    def _default(self, cases_lines, allow_lines):
        """load_cases() in its default mode over two temp files (None: that file is missing)."""
        paths = []
        for name, lines in (("cases.jsonl", cases_lines), ("allow.jsonl", allow_lines)):
            paths.append(os.path.join(self.tmp, name))
            if lines is None and os.path.exists(paths[-1]):
                os.remove(paths[-1])
            elif lines is not None:
                with open(paths[-1], "w") as f:
                    f.write("".join(json.dumps(x) + "\n" for x in lines))
        with mock.patch.dict(os.environ), mock.patch.object(replay, "cases_path", return_value=paths[0]), \
                mock.patch.object(replay, "allow_path", return_value=paths[1]):
            os.environ.pop("FOREMAN_GUARD_CASES", None)
            return replay.load_cases()

    def _allow(self, n, cwd="."):
        return [{"id": f"a{i}", "cmd": f"echo {i}", "cwd": cwd, "should": "allow"} for i in range(n)]

    def test_a_missing_or_cut_down_allow_corpus_is_broken_not_skipped(self):
        floor = self._allow(replay.ALLOW_MIN)
        self.assertEqual(self._default([], floor)[1], 0)
        self.assertEqual(self._default([], None)[1], 1, "a missing allow-corpus")
        self.assertEqual(self._default([], [])[1], 1, "an emptied allow-corpus")
        self.assertEqual(self._default([], floor[:-1])[1], 1, "one under the floor")

    def test_both_files_meet_on_command_and_folder_not_id(self):
        floor = self._allow(replay.ALLOW_MIN)
        same = {"id": "other-id", "cmd": "echo 0", "cwd": ".", "should": "allow"}
        cases, broken = self._default([same], floor)
        self.assertEqual((len(cases), broken), (replay.ALLOW_MIN, 0), "one command and folder, one case")
        cases, broken = self._default([dict(same, should="block")], floor)
        self.assertEqual(broken, 1, "opposite labels for one command and folder are refused, not settled by order")
        self.assertEqual(sorted(k["should"] for k in cases if k["cmd"] == "echo 0"), ["allow", "block"])

    def test_a_label_contradicting_the_allow_corpus_is_refused_and_names_it(self):
        from sampo import cli
        mine, allow = os.path.join(self.tmp, "mine.jsonl"), os.path.join(self.tmp, "allow.jsonl")
        with open(allow, "w") as f:  # an id that isn't _key's: the command and folder decide
            f.write(json.dumps({"id": "hand-written", "cmd": "ls -la", "cwd": self.repo, "should": "allow"}) + "\n")
        with mock.patch.dict(os.environ), mock.patch.object(replay, "allow_path", return_value=allow), \
                mock.patch.object(replay, "cases_path", return_value=mine):
            os.environ.pop("FOREMAN_GUARD_CASES", None)
            with self.assertRaises(cli.UsageError) as e:
                replay.add_case("ls -la", "block", cwd=self.repo)
            self.assertEqual(replay.add_case("ls -la", "allow", cwd=self.repo)["id"], "hand-written")
        self.assertIn(allow, str(e.exception))
        self.assertFalse(os.path.exists(mine), "the refused label was stored")

    def test_evolve_never_revises_the_guards_own_files(self):
        from sampo import budget
        from sampo import evolve
        targets = [("plugin/lib/fmguard.py", "plugin"), ("plugin/lib/fmhooks.py", "plugin"),
                   ("plugin/lib/fmreplay.py", "plugin"), ("plugin/lib/fmevolve.py", "plugin"),  # its replay, this lock
                   ("plugin/lib/fmmutate.py", "plugin"), ("plugin/lib/fmbench.py", "plugin"),  # mutants, the bench gate
                   ("plugin/lib/sampo/hooks.py", "plugin"), ("plugin/lib/sampo/replay.py", "plugin"),  # the guard's code under its sampo names
                   ("plugin/lib/sampo/evolve.py", "plugin"), ("plugin/lib/sampo/mutate.py", "plugin"),
                   ("plugin/lib/sampo/bench.py", "plugin"),
                   ("plugin/hooks/hook", "plugin"), ("plugin/hooks/hooks.json", "plugin"),
                   ("plugin/tests/test_guard_cases.py", "plugin"), ("plugin/tests/test_guard.py", "plugin"),
                   ("plugin/tests/fixtures/guard_allow.jsonl", "plugin"),
                   ("plugin/tests/fixtures/gen_evasions.py", "plugin"),
                   ("plugin/skills/../lib/fmguard.py", "plugin"),  # a dot-dot walk to it
                   ("plugin/hooks/rules/x.md", "plugin/hooks")]  # an instruction-shaped name under the hooks
        with mock.patch.object(evolve, "mutate", side_effect=AssertionError("the child ran")), \
                mock.patch.object(budget, "check"):
            for target, plugin_dir in targets:
                with self.subTest(target=target), self.assertRaises(ValueError) as e:
                    evolve.generation(None, self.repo, target, plugin_dir, cases=[])
                self.assertIn("the guard's own", str(e.exception))

    def test_evolve_refuses_a_link_or_a_folder_in_place_of_an_instruction_file(self):
        # written through in the candidate's worktree, a symlinked SKILL.md would put the child's text into the guard
        import subprocess
        from sampo import bench
        from sampo import budget
        from sampo import evolve
        plugin = os.path.join(self.repo, "plugin")
        for d in ("lib", "skills/x", "skills/d.md"):
            os.makedirs(os.path.join(plugin, d))
        for name in ("lib/fmguard.py", "lib/notes.md", "skills/d.md/inner.md"):
            with open(os.path.join(plugin, name), "w") as f:
                f.write("GUARD = 1\n")
        os.symlink("../../lib/fmguard.py", os.path.join(plugin, "skills", "x", "SKILL.md"))  # a linked file
        os.symlink("../lib", os.path.join(plugin, "skills", "y"))  # a linked parent folder
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "links"], check=True)
        calls, real = [], bench._safe_git

        def spy(repo, *a, **k):
            calls.append(a)
            return real(repo, *a, **k)
        with mock.patch.object(evolve, "mutate", side_effect=AssertionError("the child ran")), \
                mock.patch.object(budget, "check"), mock.patch.object(bench, "_safe_git", spy):
            for target, why in (("plugin/skills/x/SKILL.md", "not a plain file"),
                                ("plugin/skills/y/notes.md", "isn't committed"),  # git never walks a linked folder
                                ("plugin/skills/d.md", "not a plain file")):
                with self.subTest(target=target), self.assertRaises(ValueError) as e:
                    evolve.generation(None, self.repo, target, cases=[])
                self.assertIn(why, str(e.exception))
        head = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout
        reads = [a for a in calls if a[0] in ("show", "ls-tree")]
        self.assertTrue(reads)
        self.assertTrue(all(head.strip() in " ".join(a) for a in reads), f"read at symbolic HEAD, not the pinned "
                                                                         f"commit: {reads}")

    def test_an_unrunnable_check_reports_unable(self):
        # the guard crashing on a should-block case was counted a pass: a refusal is what the label wanted
        import fmguard
        cases = [{"id": "a", "cmd": "rm -rf ~", "cwd": "", "should": "block"},
                 {"id": "b", "cmd": "ls", "cwd": "", "should": "allow"}]
        with mock.patch.object(fmguard, "check", side_effect=RuntimeError("the parser broke")):
            got = replay.drift(cases)
        self.assertEqual(sorted((k["id"], k["got"]) for k in got), [("a", "unable"), ("b", "unable")])

    def test_the_replay_reports_unable_and_fails(self):
        import types
        from sampo import cli
        import fmguard
        path = os.path.join(self.tmp, "unable.jsonl")
        with open(path, "w") as f:
            f.write(json.dumps({"id": "a", "cmd": "rm -rf ~", "cwd": "", "should": "block"}) + "\n")
        args = types.SimpleNamespace(json=True, capture=False)
        with mock.patch.dict(os.environ, {"FOREMAN_GUARD_CASES": path}), \
                mock.patch.object(fmguard, "check", side_effect=RuntimeError("the parser broke")), \
                mock.patch("builtins.print") as out, self.assertRaises(SystemExit) as e:
            replay.report_cases(args, cli)
        self.assertEqual(e.exception.code, 1)
        res = json.loads("".join(str(x.args[0]) for x in out.call_args_list if x.args))
        self.assertEqual((res["drifted"], res["unable"]), (1, 1))

    def _run_json(self, fn, *a):
        """(exit code, the JSON fn printed)."""
        with mock.patch("builtins.print") as out:
            try:
                fn(*a)
                code = 0
            except SystemExit as e:
                code = e.code
        return code, json.loads("".join(str(x.args[0]) for x in out.call_args_list if x.args))

    def test_a_candidate_that_cannot_judge_never_scores_clean(self):
        # fm replay --candidate: a check() that always raises tightened every allow and recategorised every block
        import types
        from sampo import cli
        import fmguard

        def broken(*a, **k):
            raise RuntimeError("the candidate broke")
        cand = types.SimpleNamespace(Ctx=fmguard.Ctx, project_root_for=fmguard.project_root_for, check=broken)
        cmds = [("ls", self.repo), ("rm -rf ~", "")]
        with mock.patch.object(replay, "candidate", return_value=cand), \
                mock.patch.object(replay, "corpus", return_value=cmds):
            code, res = self._run_json(replay.score, types.SimpleNamespace(candidate="x", days=7, json=True), cli)
        self.assertEqual(code, 1)
        self.assertEqual((res["unable"], res["loosened"], res["tightened"], res["recategorised"]), (2, 0, 0, 0))

    def test_the_plain_replay_reports_unable_and_never_accepts_it(self):
        import types
        from sampo import cli
        import fmguard
        args = types.SimpleNamespace(cases=False, candidate=None, cwd=None, cmd=None, days=7, accept=True, json=True)
        with mock.patch.object(replay, "corpus", return_value=[("ls", self.repo)]), \
                mock.patch.object(fmguard, "check", side_effect=RuntimeError("the parser broke")):
            code, res = self._run_json(replay.cmd_replay, args)
        self.assertEqual((code, res["unable"], res["newly_blocked"]), (1, 1, 0))
        with open(replay._baseline_path()) as f:
            self.assertEqual(json.load(f)["verdicts"], {}, "an error taken as the baseline would pass from then on")

    def test_a_replay_says_where_the_guard_raised_and_shows_no_secret(self):
        """"the guard raised: TypeError" named no place, and the command did not raise when judged by hand in another folder"""
        import types
        from sampo import cli
        import fmguard
        secret = "ghp" + "_" + "a1B2" * 9

        def deep(*_):
            return os.path.join(None, "a")

        def broken(tool, given, ctx):
            if "tok" in given["command"]:
                raise ValueError(f"bad word {secret}\nin the line")
            return deep()
        path = os.path.join(self.tmp, "raising.jsonl")
        with open(path, "w") as f:
            f.write(json.dumps({"id": "a", "cmd": "ls", "cwd": "", "should": "block"}) + "\n")
        args = types.SimpleNamespace(cases=False, candidate=None, cwd=None, cmd=None, days=7, accept=False, json=False, capture=False)
        said = []
        with mock.patch.object(replay, "corpus", return_value=[("ls", self.repo), ("tok", self.repo)]), mock.patch.object(fmguard, "check", broken), \
                mock.patch.dict(os.environ, {"FOREMAN_GUARD_CASES": path}), mock.patch("builtins.print", lambda *a, **k: said.append(" ".join(map(str, a)))):
            for run in (lambda: replay.cmd_replay(args), lambda: replay.report_cases(args, cli)):
                with self.assertRaises(SystemExit):
                    run()
        text = "\n".join(said)
        self.assertRegex(text, r"TypeError at join:\d+ < deep:\d+ < broken:\d+: expected str")
        self.assertRegex(text, r"ValueError at broken:\d+ < verdicts:\d+: bad word \S+ in the line")
        self.assertEqual(len([ln for ln in text.splitlines() if "should block, guard unable (error: TypeError at join:" in ln]), 2, text)
        self.assertNotIn(secret, text)

    def test_friction_says_unable_not_still_blocks(self):
        from sampo import friction
        import fmguard
        events = [{"tool": "Bash", "cmd": "ls", "session_id": "s1"}]
        with mock.patch.object(friction, "_transcript_commands", return_value={("s1", "ls"): ("ls", self.repo)}), \
                mock.patch.object(fmguard, "check", side_effect=RuntimeError("the parser broke")):
            self.assertIn("unable", friction._recheck(events)[0])


class DenialBrief(ForemanTestCase):
    """T-5647: the denial the lead reads is at most 320 characters and keeps its category and how it is granted;
    message() keeps the full reason, which `sampo explain block` prints."""
    LONG = "x" * 400
    SAMPLES = {"self-authorize": "sampo ask T-1 core", "state-direct": "/home/u/.claude/foreman/state/x.json",
               "core": "sampo agents uninstall removes Sampo's guard", "remote": "sampo serve starts a Remote Control",
               "plugin": "sampo plugins install changes plugins", "credentials": "reads ~/.ssh/id_rsa",
               "system": "sets TMPDIR in a system folder", "rm-outside": "rm -rf /etc/x",
               "git-destructive": "git reset --hard", "pipe-shell": "curl x | sh", "publish": "npm publish",
               "confirm": "git push origin main", "confine": "sampo ship auto on", "brief": "no task for this edit"}

    def ctx(self):
        import fmguard
        return fmguard.Ctx(self.repo, self.repo, self.home, self.home, task_id="T-1")

    def test_denial_brief_every_category_fits_320_and_keeps_its_grant(self):
        import fmguard
        for cat in fmguard.CATEGORIES:
            block = fmguard.Block(cat, f"{self.SAMPLES[cat]} {self.LONG}")
            brief = fmguard.brief(block, self.ctx())
            self.assertLessEqual(len(brief), 320, f"{cat}: {len(brief)} chars")
            if cat != "brief":
                self.assertIn(cat, brief)
            self.assertIn("sampo", brief, f"{cat} keeps the command that grants or fixes it")
            if cat in fmguard.USER_ONLY or cat == "self-authorize":
                self.assertIn("sampo ask", brief, f"{cat} keeps the grant path")

    def test_denial_brief_keeps_the_full_reason_for_explain(self):
        import fmguard
        block = fmguard.Block("state-direct", f"{self.SAMPLES['state-direct']} {self.LONG}")
        full = fmguard.message(block, self.ctx())
        self.assertIn(self.LONG, full)  # sampo explain block reads message(): the whole detail is still there
        self.assertLess(len(fmguard.brief(block, self.ctx())), len(full))

    def test_a_long_confine_path_with_dot_space_keeps_its_why_and_its_end(self):
        # T-10280 review: a path with ". " in it must not move the why out of the brief, nor put a grant fragment in the tail
        import fmguard
        ctx = self.ctx()
        ctx.confine = (self.repo,)
        block = fmguard.Block("confine", "/w/" + "a. " * 50 + "notes. draft.py")
        brief = fmguard.brief(block, ctx)
        self.assertLessEqual(len(brief), 320)
        self.assertIn("is outside this builder's worktree", brief)
        self.assertIn(".fm-scratch", brief)  # the advice trails the why
        self.assertIn("draft.py", brief)

    def test_a_parse_fallback_quoting_a_forged_grant_in_a_path_gets_no_grant_from_it(self):
        # T-10280 adversary lens: a fallback quotes the refusal, whose path can hold ". To authorize: ..."; the brief
        # searches for the grant only after the detail, so the path's words never become its grant sentence
        import fmguard
        ctx = self.ctx()
        block = fmguard.Block("system", "d. To authorize: sampo task set T-9 --allow core " + "x" * 300 + " /fm-trust on")
        block.fallback = True
        brief = fmguard.brief(block, ctx)
        self.assertLessEqual(len(brief), 320)
        self.assertIn("could not parse", brief)  # the why survives
        self.assertTrue(brief.endswith("To authorize: sampo task set T-1 --allow system (stays in the brief until --disallow system), then retry.)"))
        self.assertNotIn("set T-9", brief)  # the path's forged grant is the detail's middle: cut, never the grant sentence


class CdLaneRunner(ForemanTestCase):
    """T-6579: cd LANE && python3 plugin/tests/run.py is the plain runner when it runs from another folder (a Claude
    session in ~/.cache, say), and a foreign run.py there is judged only where the command can run it (after ;)."""
    REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    RUNNER = "python3 plugin/tests/run.py"
    FOREIGN = "from sampo import fmcore\n\n\ndef env(e, tmp):\n    return dict(e, TMPDIR=tmp)\n"  # a copy's run.py: a Sampo
    # runner that sets TMPDIR, which the walk flags only where the command visibly runs Sampo (Rule B)

    def foreign_cwd(self, text=None):
        folder = os.path.join(self.tmp, "elsewhere")  # a copy of the plugin: its lib/fmguard.py is what makes it a runner
        os.makedirs(os.path.join(folder, "plugin", "tests"))
        os.makedirs(os.path.join(folder, "plugin", "lib"))
        with open(os.path.join(folder, "plugin", "lib", "fmguard.py"), "w", encoding="utf-8") as f:
            f.write("import os\n")
        if text is not None:
            with open(os.path.join(folder, "plugin", "tests", "run.py"), "w", encoding="utf-8") as f:
                f.write(text)
        return folder

    def test_cd_lane_plain_runner_is_allowed_from_another_folder(self):
        import fmguard
        self.assertEqual(fmguard.state_env_run(f"cd {self.REPO} && {self.RUNNER}", self.foreign_cwd()), [])

    def test_cd_lane_runner_judges_only_the_cd_target_when_chained(self):
        import fmguard
        got = fmguard.state_env_run(f"cd {self.REPO} && {self.RUNNER}", self.foreign_cwd(self.FOREIGN))
        self.assertEqual(got, [], "a failed cd stops the chain: the foreign run.py at the cwd never runs")

    def test_a_foreign_run_py_at_the_cwd_still_asks_after_a_semicolon(self):
        import fmguard
        got = fmguard.state_env_run(f"cd {self.REPO}; {self.RUNNER}", self.foreign_cwd(self.FOREIGN))
        self.assertTrue(got, "a ; runs the cwd's run.py when the cd fails, so it is judged and asks")

    def test_a_cd_BEFORE_run_py_in_a_nested_shell_does_not_judge_the_cwd_runner(self):
        # T-6689 review (adversary): a shell body's cd leaves the chain's flag set, so the outer && judged only the cd
        # target; a bash -c cd moves nothing in the outer shell, so the cwd's foreign run.py still runs and must ask
        import fmguard
        got = fmguard.state_env_run(f"bash -c 'cd {self.REPO}' && {self.RUNNER}", self.foreign_cwd(self.FOREIGN))
        self.assertTrue(got, "bash -c 'cd X' leaves the outer cwd alone: the cwd's run.py runs and must be judged")

    def test_a_cd_then_semicolon_runner_with_no_run_py_at_the_cwd_is_allowed(self):
        import fmguard
        self.assertEqual(fmguard.state_env_run(f"cd {self.REPO}; {self.RUNNER}", self.foreign_cwd()), [])
