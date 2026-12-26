"""T-1231: the duel's transcripts showed Foreman's extra turns going to its own commands: a lost task id, an action on
the wrong side of the id, drop --reason, a broken check that could only be fixed by dropping the task, and steps that
needed evidence of their own on a small task whose criteria already prove it."""
import json
import os

from helpers import ForemanTestCase, future_revisit

from sampo import core as c


class _TaskRepo(ForemanTestCase):
    """setUp, task() and brief(); no tests of its own (T-3815), so SplitVerify shares them without rerunning
    TaskErgonomics' tests."""
    def setUp(self):
        super().setUp()
        self.fm("init")

    def task(self, *extra, ac="works :: true"):
        tid = json.loads(self.fm("task", "new", "Small change", "--type", "FIX", "--tier", "S", "--ac", ac,
                                 "--step", "change it", "--json", *extra).stdout)["id"]
        self.fm("focus", tid)
        return tid

    def brief(self, tid):
        return c.find_brief(c.find_project(self.repo), tid)


class TaskSetNoChange(_TaskRepo):
    def test_repeating_normalized_fields_keeps_the_brief_and_ledger_and_json(self):
        tid = self.task()
        self.fm("task", "set", tid, "scope=a.py", "priority=urgent")
        p = c.find_project(self.repo)
        before = self.brief(tid).render()
        rows = c.ledger_events(p, ["task_set"])
        result = self.fm("task", "set", tid, "scope+=a.py", "tier=s", "priority=urgent", "--json")
        self.assertEqual(json.loads(result.stdout)["id"], tid)
        self.assertIn("no change", result.stderr)
        self.assertNotIn("a.py", result.stderr)
        self.assertEqual(self.brief(tid).render(), before)
        self.assertEqual(c.ledger_events(p, ["task_set"]), rows)

    def test_no_write_mirror_or_view_refresh_for_three_identical_updates(self):
        import contextlib
        import io
        from unittest import mock
        from sampo import cli
        tid = self.task()
        p = c.find_project(self.repo)
        args = cli.build_parser().parse_args(["task", "set", tid, "tier=S"])
        with mock.patch.object(c, "save_brief") as save, mock.patch.object(c, "regen_views") as views, \
                mock.patch.object(c, "export_mirror") as mirror, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            for _ in range(3):
                cli.task_set(p, args)
            self.assertEqual((save.call_count, views.call_count, mirror.call_count), (0, 0, 0))
            self.assertEqual(err.getvalue().count("no change"), 3)

    def test_a_complete_capture_still_moves_to_planned(self):
        tid = self.fm_json("task", "new", "Ready", "--type", "FIX", "--tier", "S",
                           "--ac", "works :: true", "--step", "change it", "--json")["id"]
        self.fm("task", "set", tid, "status=captured")
        self.assertEqual(self.brief(tid).status, "captured")
        self.fm("task", "set", tid, "tier=s")
        self.assertEqual(self.brief(tid).status, "planned")

    def test_a_note_section_or_real_field_change_still_applies(self):
        tid = self.task()
        self.fm("task", "set", tid, "tier=S", "--log", "new information")
        self.assertIn("new information", self.brief(tid).section("Log"))
        self.fm("task", "set", tid, "tier=S", "--section", "Regression test", "--text", "checked twice")
        self.assertIn("checked twice", self.brief(tid).section("Regression test"))
        result = self.fm("task", "set", tid, "tier=S", "priority=urgent")
        self.assertIn("updated", result.stdout)
        self.assertEqual(self.brief(tid).meta["priority"], "urgent")


class TaskErgonomics(_TaskRepo):

    def test_a_task_command_without_an_id_means_the_active_task(self):
        tid = self.task()
        r = self.fm("task", "evidence", "--step", "1", "--run", "true")
        self.assertIn(tid, r.stdout + r.stderr, "says which task it used")
        self.assertTrue(self.brief(tid).has_evidence(step=1))
        self.assertIn(tid, self.fm("task", "show").stdout)
        self.fm("task", "log", "a note")
        self.assertIn("a note", self.brief(tid).section("Log"))

    def test_with_no_active_task_the_id_is_still_required(self):
        r = self.fm("task", "show", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("id", r.stderr)

    def test_ac_and_step_take_their_action_on_either_side_of_the_id(self):
        tid = self.task()
        self.fm("task", "ac", "add", tid, "second :: true")
        self.fm("task", "ac", tid, "third :: true")  # no action: add
        self.fm("task", "step", "add", tid, "another step")
        b = self.brief(tid)
        self.assertEqual([a.text.split(" — ")[0] for a in b.acceptance()][1:], ["second", "third"])
        self.assertEqual(len(b.steps()), 2)

    def test_ac_list_rm_and_bare_verbs_T3372(self):
        tid = self.task()
        self.fm("task", "ac", tid, "second :: true")
        self.assertIn("second", self.fm("task", "ac", tid, "list").stdout)
        for word in ("list", "show", "frobnicate"):
            if word == "frobnicate":
                r = self.fm("task", "ac", tid, word, check=False)
                self.assertNotEqual(r.returncode, 0)
        self.assertEqual(len(self.brief(tid).acceptance()), 2, "no criterion named list/frobnicate")
        r = self.fm("task", "ac", tid, "rm", "9", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.fm("task", "evidence", tid, "--ac", "1", "--run", "true")
        r = self.fm("task", "ac", tid, "rm", "1", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(len(self.brief(tid).acceptance()), 2)
        self.fm("task", "ac", tid, "rm", "2")
        self.assertEqual(len(self.brief(tid).acceptance()), 1)

    def test_a_dropped_task_with_every_criterion_ticked_is_named_until_its_log_says_why(self):  # T-8165
        from sampo import doctor
        tid = self.task()
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.set_section("Acceptance criteria", "- [x] it works — verify with `true`\n- [x] it is fast — verify with `true`\n")
        c.save_brief(p, b)
        out = self.fm("task", "drop", tid, "cleaning up", "--force").stdout
        self.assertIn("All 2 of its criteria are ticked", out)
        got = doctor.check_dropped(p)
        self.assertEqual((got.status, tid in got.detail), ("WARN", True), got.detail)
        self.fm("task", "log", tid, "dropped: rebuilt as T-9000")
        self.assertEqual(doctor.check_dropped(p).status, "PASS")
        other = self.task()
        self.assertNotIn("criteria are ticked", self.fm("task", "drop", other, "cleaning up", "--force").stdout, "not finished: no word")
        self.assertEqual(doctor.check_dropped(p).status, "PASS")

    def test_drop_block_and_defer_take_reason_as_an_option_too(self):
        tid = self.task()
        self.fm("task", "drop", tid, "--reason", "not needed", "--force")
        self.assertEqual(self.brief(tid).status, "dropped")
        self.assertIn("not needed", self.brief(tid).section("Log"))

    def test_a_check_that_couldnt_import_its_test_module_can_be_corrected(self):
        os.makedirs(os.path.join(self.repo, "tests"))
        with open(os.path.join(self.repo, "tests", "test_x.py"), "w") as f:
            f.write("import unittest\nimport helpers_that_only_exist_on_tests_path\n\n\nclass X(unittest.TestCase):\n"
                    "    def test_x(self):\n        pass\n")
        with open(os.path.join(self.repo, "tests", "helpers_that_only_exist_on_tests_path.py"), "w") as f:
            f.write("")  # it exists in the repo; run from the root, it isn't on the path
        tid = self.task(ac="works :: python3 -m unittest tests.test_x")
        self.fm("task", "evidence", tid, "--ac", "1", "--run", "python3 -m unittest tests.test_x", check=False)
        self.fm("task", "ac", tid, "edit", "1", "--verify", "true")
        self.assertIn("verify with `true`", self.brief(tid).section("Acceptance criteria"))
        self.assertIn("criterion 1 verify", self.brief(tid).section("Log"), "the change is logged")

    def test_a_check_that_ran_and_failed_still_cant_be_edited(self):
        tid = self.task(ac="works :: false")
        self.fm("task", "evidence", tid, "--ac", "1", "--run", "false", check=False)
        r = self.fm("task", "ac", tid, "edit", "1", "--verify", "true", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("already has evidence", r.stderr)

    def test_ac_text_edit_of_a_checked_criterion_keeps_its_check(self):
        # T-3823: the T-3699 builder couldn't correct "six panels" to nine; the check stays, so the words may change
        tid = self.task(ac="six panels :: true")
        self.fm("task", "evidence", tid, "--ac", "1", "--run", "true")
        self.fm("task", "ac", tid, "edit", "1", "--text", "nine panels")
        self.assertIn("nine panels — verify with `true`", self.brief(tid).section("Acceptance criteria"))
        self.assertIn("criterion 1 text: six panels → nine panels", self.brief(tid).section("Log"))
        for change in (["--text", "nine panels :: false"], ["--verify", "false"]):
            r = self.fm("task", "ac", tid, "edit", "1", *change, check=False)
            self.assertNotEqual(r.returncode, 0, change)
            self.assertIn("already has evidence", r.stderr)
        self.assertIn("verify with `true`", self.brief(tid).section("Acceptance criteria"))

    def test_a_small_tasks_steps_close_on_its_passing_criteria(self):
        tid = json.loads(self.fm("task", "new", "Small change", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                 "--step", "write the test", "--step", "change it", "--json").stdout)["id"]
        self.fm("focus", tid)
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "covered by the criterion's check")
        r = self.fm("task", "finish", tid, "--audit", "self: small, criteria prove it", check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.brief(tid).status, "done")

    def test_an_id_in_any_case_or_after_an_option_is_still_the_task_named(self):
        # review: `fm task defer --until … T-5` and `fm task drop t-5` acted on the active task instead
        other = json.loads(self.fm("task", "new", "Other", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step",
                                   "s", "--json").stdout)["id"]
        tid = self.task()
        self.fm("task", "defer", "--until", future_revisit(), other)
        self.assertEqual(self.brief(tid).status, "active")
        self.fm("task", "drop", other.lower(), "dup")
        self.assertEqual(self.brief(other).status, "dropped")
        self.assertEqual(self.brief(tid).status, "active")

    def test_a_one_word_typo_is_not_added_as_a_criterion_or_step(self):
        tid = self.task()
        self.assertNotEqual(self.fm("task", "step", tid, "3", check=False).returncode, 0)
        self.assertEqual(len(self.brief(tid).steps()), 1)

    def test_a_broken_module_under_test_keeps_its_check_locked(self):
        # review: renaming the function a test imports is a real failure, not a check that never ran
        os.makedirs(os.path.join(self.repo, "tests"))
        with open(os.path.join(self.repo, "app.py"), "w") as f:
            f.write("def renamed():\n    return 1\n")
        with open(os.path.join(self.repo, "tests", "test_y.py"), "w") as f:
            f.write("import unittest\nfrom app import parse_duration\n\n\nclass Y(unittest.TestCase):\n"
                    "    def test_y(self):\n        self.assertEqual(parse_duration('1'), 1)\n")
        tid = self.task(ac="works :: python3 -m unittest tests.test_y")
        self.fm("task", "evidence", tid, "--ac", "1", "--run", "python3 -m unittest tests.test_y", check=False)
        r = self.fm("task", "ac", tid, "edit", "1", "--verify", "true", check=False)
        self.assertNotEqual(r.returncode, 0, "a module the change broke is a failing check")

    def test_an_import_gap_doesnt_mask_another_modules_real_failure(self):
        os.makedirs(os.path.join(self.repo, "tests"))
        with open(os.path.join(self.repo, "tests", "test_x.py"), "w") as f:
            f.write("import unittest\nimport helpers_that_only_exist_on_tests_path\n\n\nclass X(unittest.TestCase):\n"
                    "    def test_x(self):\n        pass\n")
        with open(os.path.join(self.repo, "tests", "helpers_that_only_exist_on_tests_path.py"), "w") as f:
            f.write("")
        with open(os.path.join(self.repo, "tests", "test_z.py"), "w") as f:
            f.write("import unittest\nclass Z(unittest.TestCase):\n    def test_z(self):\n        self.fail('real')\n")
        cmd = "python3 -m unittest tests.test_x tests.test_z"
        tid = self.task(ac=f"works :: {cmd}")
        self.fm("task", "evidence", tid, "--ac", "1", "--run", cmd, check=False)
        self.assertNotEqual(self.fm("task", "ac", tid, "edit", "1", "--verify", "true", check=False).returncode, 0)

    def test_only_whole_words_make_a_path_security_sensitive(self):
        # T-1231: kit/tokenbucket.py needed an adversary audit; the duel's agent spent five turns and a reviewer on it
        for path in ("kit/tokenbucket.py", "app/tokenizer.py", "lib/oracle.py", "src/sessionless_cache.py"):
            self.assertEqual(c.sensitive([path]), [], path)
        for path in ("src/auth/token.py", "access_token.py", "plugin/lib/fmguard.py", "api/session.py",
                     "src/login_form.tsx", "db/acl.py", "lib/crypto_utils.py", "app/oauth2.py", "PasswordReset.java",
                     # review: acronym camelCase, run-on words, and web-security names
                     "APIToken.ts", "HTTPSession.ts", "ACLManager.java", "usertoken.py", "sessionmanager.go",
                     "userpermissions.py", "codesigning.py", "csrf.py", "xss_filter.js", "sanitize_html.py"):
            self.assertEqual(c.sensitive([path]), [path], path)

    def test_the_adversary_refusal_says_how_to_record_it_in_the_close(self):
        tid = self.task()
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")  # T-1906: asked first
        with open(os.path.join(self.repo, "auth.py"), "w") as f:
            f.write("x = 1\n")
        r = self.fm("task", "finish", tid, "--audit", "self: x", "--run", "true", check=False)
        self.assertIn('--lens "adversary:', r.stderr)

    def test_the_adversary_refusal_comes_before_any_check_runs(self):  # T-1907: it came after them
        tid = self.task()
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        with open(os.path.join(self.repo, "auth.py"), "w") as f:
            f.write("x = 1\n")
        r = self.fm("task", "finish", tid, "--audit", "self: x", check=False)
        self.assertIn("nothing ran", r.stderr)
        self.assertIn('--lens "adversary:', r.stderr)
        self.assertEqual(self.brief(tid).evidence(), [])


class ExpectFail(ForemanTestCase):
    """T-1486: a failing-test step's red run had no way in except fm task prove; --expect-fail records it."""
    task, brief = TaskErgonomics.task, TaskErgonomics.brief

    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_red_run_is_recorded_as_expected(self):
        tid = self.task()
        r = self.fm("task", "evidence", tid, "--step", "1", "--run", "exit 3", "--expect-fail")
        self.assertEqual(r.returncode, 0, r.stderr)
        ev = "\n".join(self.brief(tid).evidence())
        self.assertIn("red as expected (exit 3)", ev)
        self.assertNotIn("✗ exit", ev, "not read as a failed run by the red-step scans")
        self.assertTrue(self.brief(tid).has_evidence(step=1))

    def test_the_red_run_then_a_pass_is_red_to_green_proof(self):
        # T-1893: fm task finish refused every test-first FIX recorded this way: red_green_cmd read only "✗ exit"
        tid = self.task("--step", "make it pass")
        self.fm("task", "evidence", tid, "--step", "1", "--run", "test -e ok", "--expect-fail")
        self.assertIsNone(self.brief(tid).red_green_cmd(), "no pass yet")
        open(os.path.join(self.repo, "ok"), "w").close()
        self.fm("task", "evidence", tid, "--step", "2", "--run", "test -e ok")
        self.assertEqual(self.brief(tid).red_green_cmd(), "test -e ok")

    def test_a_passing_run_is_refused_and_nothing_recorded(self):
        tid = self.task()
        r = self.fm("task", "evidence", tid, "--step", "1", "--run", "true", "--expect-fail", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("expected", r.stderr)
        self.assertFalse(self.brief(tid).has_evidence(step=1))

    def test_a_criterion_never_takes_it(self):
        tid = self.task()
        r = self.fm("task", "evidence", tid, "--ac", "1", "--run", "false", "--expect-fail", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.brief(tid).has_evidence(ac=1))

    def test_setup_error_cannot_be_recorded_as_the_expected_failure(self):
        tid = self.task()
        with open(os.path.join(self.repo, "test_before.py"), "w") as f:
            f.write("import unittest\nclass Before(unittest.TestCase):\n"
                    "    def setUp(self): self.absent()\n    def test_app(self): pass\n")
        r = self.fm("task", "evidence", tid, "--step", "1", "--run", "python3 -m unittest test_before",
                    "--expect-fail", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertFalse(self.brief(tid).has_evidence(step=1))

    def test_a_later_pass_does_not_turn_a_crashed_fixture_into_a_regression(self):
        tid = self.task()
        command = "python3 -m unittest test_before"
        path = os.path.join(self.repo, "test_before.py")
        for broken in (True, False):
            with open(path, "w") as f:
                f.write("import unittest\nclass Before(unittest.TestCase):\n"
                        f"    def setUp(self): {'self.absent()' if broken else 'pass'}\n"
                        "    def test_app(self): self.assertTrue(True)\n")
            r = self.fm("task", "evidence", tid, "--step", "1", "--run", command, check=False)
            self.assertEqual(bool(r.returncode), broken, r.stdout + r.stderr)
        b = self.brief(tid)
        self.assertIn("✗ exit 1", "\n".join(b.evidence()))
        self.assertIsNone(b.red_green_cmd())

    def test_pytest_diagnostics_survive_a_long_footer(self):
        command = "python3 -m pytest test_before.py"
        for problem in ("ERROR collecting test_before.py", "ERROR at setup of Before.test_app",
                        "ERROR at teardown of Before.test_app"):
            text = "________ " + problem + " ________\n" + "other output\n" * 200 + "1 error in 2s\n"
            self.assertTrue(c.incomplete_check(command, 1, text))
            self.assertIn("(test fixture error)", c.run_result(1, text, command))
        real = "AssertionError: 'ERROR at setup of Before.test_app'\n1 failed in 2s\n"
        self.assertFalse(c.incomplete_check(command, 1, real))
        self.assertNotIn("(test fixture error)", c.run_result(1, real, command))


class ScopeWords(ForemanTestCase):
    """T-1564: --scope 'a b c' was stored as one path, so every file it named read as outside the task's scope."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_space_or_comma_separated_scope_is_several_paths(self):
        tid = json.loads(self.fm("task", "new", "Two files", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "do", "--scope", "a.py b.py, c.py", "--scope", "d.py", "--json").stdout)["id"]
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).meta["scope"], ["a.py", "b.py", "c.py", "d.py"])
        cid = self.fm("capture", "fix e and f", "--scope", "e.py f.py").stdout.split()[2]
        self.assertEqual(c.find_brief(c.find_project(self.repo), cid).meta["scope"], ["e.py", "f.py"])

    def test_a_scope_path_the_repo_lacks_is_named_when_the_task_is_filed(self):  # T-7764
        open(os.path.join(self.repo, "real.py"), "w").close()
        r = self.fm("task", "new", "Two files", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                    "--step", "do", "--scope", "real.py ghost.py")
        self.assertIn("scope ghost.py isn't in the repo", r.stderr)
        self.assertNotIn("scope real.py", r.stderr)


class SplitVerify(_TaskRepo):
    """T-2789: one core.split_verify; every entry point takes 'TEXT :: CMD' and 'TEXT — verify with `CMD`', last ' :: '."""

    def test_split_verify(self):
        self.assertEqual(c.split_verify("a :: b :: true"), ("a :: b", "true"))
        self.assertEqual(c.split_verify("a — verify with `true`"), ("a", "true"))
        self.assertEqual(c.split_verify("plain"), ("plain", None))
        self.assertEqual(c.split_verify("a ::  "), ("a", None))

    def test_the_runner_note_stays_with_the_criterion_in_new_and_stored_briefs(self):
        # T-10504, T-10732 and T-7570. The writer could append a second closing tick after the prose.
        for cmd, note in (("python3 plugin/tests/run.py test_a test_b", "(new file tests/test_a.py, like test_b's)"),
                          ("python3 plugin/tests/run.py test_x test_y.Union", "(covers `_union_proof`)"),
                          ("python3 plugin/tests/run.py test_x -k no_finding", "(no pytest here; its runner is run.py)")):
            for last in ("", "`"):
                raw = f"works — verify with `{cmd}` {note}{last}"
                with self.subTest(raw=raw):
                    self.assertEqual(c.split_verify(raw), ("works " + note, cmd))
                    self.assertEqual(c.verify_of(raw), cmd)
                    self.assertEqual(c.strip_verify(raw), "works " + note)
                    b = c.Brief({"id": "T-0001"}, [], "", [])
                    b._append_line("Acceptance criteria", "- [ ] " + raw)
                    self.assertEqual(b.verify_cmds(), [(1, cmd)])
                    self.assertIn(note, c.brief_detail(b)["criteria"][0]["text"])

    def test_the_runner_note_rule_never_discards_a_command_or_steals_shell_quotes(self):
        for cmd in ("python3 plugin/tests/run.py test_x && python3 check.py", "test $(grep -c '`[a-z]' src) -ge 8",
                    "echo `date` (ignored)", "python3 plugin/tests/run.py test_x` (note) && false",
                    "python3 plugin/tests/run.py test_x` (note && false)"):
            raw = f"works — verify with `{cmd}`"
            self.assertEqual(c.verify_of(raw), cmd)
            self.assertEqual(c.split_verify(raw), ("works", cmd))

    def test_a_criterion_quoting_the_dash_form_runs_its_trailing_command(self):
        # T-2839: T-2789's own criterion quoted "— verify with `CMD`" and ran 'CMD`... python3' (exit 127)
        stored = "parses 'TEXT — verify with `CMD`' at every entry point — verify with `python3 run.py test_x`"
        self.assertEqual(c.verify_of(stored), "python3 run.py test_x")
        self.assertEqual(c.strip_verify(stored), "parses 'TEXT — verify with `CMD`' at every entry point")

    def acs(self, tid):
        return self.brief(tid).section("Acceptance criteria")

    def test_every_entry_point_takes_both_forms(self):
        tid = self.task(ac="one — verify with `true`")
        self.assertIn("one — verify with `true`", self.acs(tid))
        self.fm("task", "ac", "add", tid, "two a :: two b :: true")
        self.fm("task", "ac", "add", tid, "three — verify with `true`")
        self.fm("task", "ac", tid, "edit", "1", "--text", "uno — verify with `true`")
        self.fm("task", "ac", tid, "edit", "2", "--text", "dos a :: dos b :: true")
        self.fm("task", "set", tid, "--section", "Acceptance criteria",
                "--text", "four — verify with `true`\nfive :: x :: true\n")
        s = self.acs(tid)
        for want in ("- [ ] four — verify with `true`", "- [ ] five :: x — verify with `true`"):
            self.assertIn(want, s)
