"""T-4961. Classify every evidence flag and check which values the guard reads as commands."""
import argparse

from helpers import ForemanTestCase

from sampo import cli, core as c, hooks


class TypedVerifyNoVerify(ForemanTestCase):
    def brief(self):
        return c.find_brief(c.find_project(self.repo), "T-0001")

    def test_typed_verify_no_verify(self):
        # T-4960: `task new --ac 'TEXT :: typed: CHECK'` keeps the check as words, with no verify command for finish to run
        self.fm("task", "new", "A", "--type", "FIX", "--tier", "S", "--ac", "the screen reads well :: typed: screenshot review")
        b = self.brief()
        self.assertEqual(b.verify_cmds(), [(1, None)])
        self.assertIn("the screen reads well", b.section("Acceptance criteria"))
        self.assertIn("screenshot review", b.section("Acceptance criteria"))
        self.assertNotIn("`typed:", b.section("Acceptance criteria"))
        # ac add stores the same way; ac edit too: a typed check is never a verify command
        self.fm("task", "ac", "T-0001", "add", "second :: typed: manual check")
        self.assertEqual(self.brief().verify_cmds(), [(1, None), (2, None)])
        self.fm("task", "ac", "T-0001", "edit", "2", "--verify", "typed: other check")
        self.assertEqual(self.brief().verify_cmds(), [(1, None), (2, None)])
        # T-6682 review: a typed check edited to a command loses its typed note, not keeps it beside the command
        self.fm("task", "ac", "T-0001", "edit", "2", "--verify", "true")
        self.assertEqual(self.brief().verify_cmds(), [(1, None), (2, "true")])
        self.assertIn("- [ ] second — verify with `true`", self.brief().section("Acceptance criteria"))

    def test_a_verify_whose_runs_all_exited_127_is_replaced_by_an_edit(self):
        # T-4909: a verify whose own runs all exited 127 (the command is not there) can be replaced, not left to refuse
        self.fm("task", "new", "A", "--type", "FIX", "--tier", "S", "--ac", "it works :: true")
        self.fm("task", "evidence", "T-0001", "--ac", "1", "--run", "nosuch_t6682_cmd", check=False)
        self.assertIn("127", "\n".join(self.brief().evidence()), "the run really exited 127")
        p = self.fm("task", "ac", "T-0001", "edit", "1", "--verify", "true", check=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.brief().verify_cmds(), [(1, "true")])

    def test_legacy_manual_checks_and_section_inputs_never_become_commands(self):
        self.assertIsNone(c.verify_of("appearance — verify with `typed: check screenshot`"))
        self.assertEqual(cli._task_new_forms("Acceptance criteria", "appearance :: typed: inspect"),
                         "- [ ] appearance (typed check: inspect)")
        self.fm("task", "new", "A", "--type", "FIX", "--tier", "S", "--ac", "look :: typed: compare (both)")
        self.fm("task", "ac", "T-0001", "edit", "1", "--text", "look again")
        self.assertIn("look again (typed check: compare (both))", self.brief().section("Acceptance criteria"))
        self.assertEqual(self.brief().verify_cmds(), [(1, None)])
        self.assertFalse(self.brief().acceptance()[0].checked)

    def test_typed_note_cannot_replace_a_failed_check(self):
        self.fm("task", "new", "A", "--type", "FIX", "--tier", "S", "--ac", "works :: false")
        self.fm("task", "evidence", "T-0001", "--ac", "1", "--run", "false", check=False)
        edit = self.fm("task", "ac", "T-0001", "edit", "1", "--verify", "typed: ok", check=False)
        self.assertNotEqual(edit.returncode, 0)
        self.assertEqual(self.brief().verify_cmds(), [(1, "false")])


def _task_verb_options(verb):
    """T-4961: {option string: dest} of `sampo task VERB`, reached as the CLI reaches it."""
    parser = cli.build_parser()
    for name in ("task", verb):
        sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
        parser = sub.choices[name]
    return {flag: action.dest for action in parser._actions for flag in action.option_strings}


class EvidenceFlagsTripwire(ForemanTestCase):
    # The options of `sampo task evidence` that hand a value to bash: the guard must read each before it runs.
    RUNS = ("run", "bench", "same", "run_file")
    # every option string of `sampo task evidence` (-h included), as the guard has classified it
    CLASSIFIED = ("--ac", "--background", "--bench", "--expect-fail", "--help", "--inconclusive", "--json", "--keep", "--repeat",
                  "--run", "--run-file", "--step", "--timeout", "--under", "-h",
                  "--bg-launch", "--smith-check", "--smith-receipt")  # receipt id and mode flags, not command values

    def test_evidence_flags_tripwire(self):
        # T-4961: a new command-running flag on `task evidence` must reach hooks._evidence_commands (the guard reads
        # the command before it runs), and every flag the guard reads must be a real option of the verb
        options = _task_verb_options("evidence")
        # T-6682 review: classify every option string, so a new flag fails here whatever its dest is (--exec, say)
        unclassified = sorted(set(options) - set(self.CLASSIFIED))
        self.assertEqual(unclassified, [], "a new option of task evidence: classify it in CLASSIFIED, and teach "
                         "hooks._evidence_commands to read it when it runs a command")
        self.assertEqual(sorted(set(self.CLASSIFIED) - set(options)), [], "a removed option: drop it from CLASSIFIED")
        runners = sorted(f for f, dest in options.items() if dest in self.RUNS)
        self.assertEqual(runners, ["--bench", "--run", "--run-file"],
                         "a new command-running flag on task evidence: teach hooks._evidence_commands to read it")
        for flag in runners:
            with self.subTest(flag=flag):
                spaced = hooks._evidence_commands([flag, "echo t6682"], cwd=self.repo)
                joined = hooks._evidence_commands([f"{flag}=echo t6682"], cwd=self.repo)
                if options[flag] == "run_file":  # a script: the guard reads its text, or stands for the wide check
                    self.assertEqual(len(spaced), 1)
                    self.assertEqual(len(joined), 1)
                else:
                    self.assertEqual(spaced, ["echo t6682"], f"{flag} VALUE hands its value to bash")
                    self.assertEqual(joined, ["echo t6682"], f"{flag}=VALUE (the = spelling) hands its value to bash")
        # the guard reads --same for the verbs that share its path (_task_verb_tail): prove takes it, evidence need not
        prove = _task_verb_options("prove")
        for flag in ("--run", "--bench", "--same", "--run-file"):
            with self.subTest(read=flag):
                self.assertIn(flag, options if flag != "--same" else prove,
                              f"hooks reads {flag} as a command-running flag of task evidence/prove")
