"""T-10683: a porcelain for people. Four short top-level verbs over the existing handlers (make, review, land, undo) print one
line by default and the verbose output under --explain; ceremony comes from hitl.policy_for (a person is asked only where
the stage table says ask, and a confined process never loosens it); status, why and cost keep their default output and
gain a one-line --terse form; the rest of the ~200 verbs stay plumbing."""
import argparse
import io
import json
import os
from unittest import mock

from helpers import SampoTestCase, read_text

from sampo import automations
from sampo import core as c
from sampo import hitl, porcelain

CONFINED = {"FOREMAN_PILOT_HEADLESS": "1"}  # the lane pilot's marker: this process is a builder, confined


class Base(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def lines(self, r):
        return [x for x in r.stdout.splitlines() if x.strip()]

    def task(self):
        r = self.fm("task", "new", "a thing", "--type", "FEATURE", "--tier", "S", "--ac", "it works :: true",
                    "--step", "do it", "--json")
        return json.loads(r.stdout)["id"]


class OneLine(Base):
    def test_explain_keeps_both_streams_and_the_status(self):
        from sampo import porcelain
        args = argparse.Namespace(words=["fixture"], task="T-1", explain=True)
        for verb in (porcelain.cmd_make, porcelain.cmd_review, porcelain.cmd_land, porcelain.cmd_undo):
            for status in (0, 1):
                with self.subTest(verb=verb.__name__, status=status), \
                        mock.patch.object(porcelain, "project_of"), mock.patch.object(porcelain, "held", return_value=None), \
                        mock.patch.object(porcelain, "run_verb", return_value=(status, "details\n", "diagnostic\n")), \
                        mock.patch("sys.stdout", io.StringIO()) as out, mock.patch("sys.stderr", io.StringIO()) as err:
                    self.assertEqual(verb(args), status)
                    self.assertEqual((out.getvalue(), err.getvalue()), ("details\n", "diagnostic\n"))

    def test_terse_keeps_the_real_dispatch_module_for_genesis(self):
        from sampo import cli, porcelain
        self.assertEqual(porcelain.terse(cli.cmd_state, "state").module, "sampo.cli")
        handler = cli.lazy("sampo.watch", "cmd_ui")
        self.assertEqual(porcelain.terse(handler, "ui").module, "sampo.watch")

    def test_make_is_one_line_and_explain_is_the_long_form(self):
        r = self.fm("make", "add a retry to the mailer", check=False)
        self.assertEqual(len(self.lines(r)), 1, r.stdout)
        self.assertIn("filed T-", r.stdout, (r.stdout, r.stderr[-600:]))
        ex = self.fm("make", "add a second retry", "--explain", check=False)
        self.assertGreater(len(self.lines(ex)), 1, ex.stdout)

    def test_review_is_one_line_and_explain_is_the_long_form(self):
        r = self.fm("review", check=False)
        self.assertEqual(len(self.lines(r)), 1, (r.stdout, r.stderr[-600:]))
        ex = self.fm("review", "--explain", check=False)
        self.assertGreater(len(self.lines(ex)), 1, (ex.stdout, ex.stderr[-600:]))

    def test_land_and_undo_are_one_line_by_default(self):
        t = self.task()
        for verb in ("land", "undo"):
            r = self.fm(verb, t, check=False)
            self.assertEqual(len(self.lines(r)), 1, (verb, r.stdout))

    def test_land_never_says_a_bare_ok(self):
        r = self.fm("land", self.task(), check=False)
        self.assertNotEqual(r.stdout.strip(), "land: ok", r.stdout)
        self.assertRegex(r.stdout, r"^land: (ok|failed): \S", r.stdout)

    def test_status_terse_is_the_status_line(self):
        line = self.fm("status", "--line").stdout.strip()
        terse = self.fm("status", "--terse").stdout.strip()
        self.assertTrue(line and line in terse, (line, terse))

    def test_undo_previews_and_reverts_nothing(self):
        t = self.task()
        r = self.fm("undo", t, check=False)
        self.assertIn("nothing reverted", r.stdout, (r.stdout, r.stderr[-600:]))

    def test_terse_is_the_one_line_form_of_status_why_and_cost(self):
        for args in (("status",), ("cost",), ("why", "README.md")):
            t = self.fm(*args, "--terse", check=False)
            self.assertLessEqual(len(self.lines(t)), 1, (args, t.stdout))
            self.assertTrue(t.stdout.strip() or t.returncode, args)


class Ceremony(Base):
    def test_a_stage_on_ask_is_refused_without_a_person_at_a_terminal(self):
        self.fm("gate", "set", "land", "ask")
        t = self.task()
        r = self.fm("land", t, check=False)  # the test runs with no terminal: the ask can't be answered here
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertEqual(len(self.lines(r)), 1, r.stdout)
        self.assertIn("yes", r.stdout)

    def test_a_stage_on_auto_is_not_held_for_a_prompt(self):
        self.fm("gate", "set", "land", "auto")
        t = self.task()
        r = self.fm("land", t, check=False)
        self.assertNotIn("yes", r.stdout, r.stdout)

    def test_a_confined_process_is_never_loosened_by_the_porcelain(self):
        self.fm("gate", "set", "land", "ask")
        t = self.task()
        r = self.fm("land", t, "--explain", check=False, env=CONFINED)  # T-5870: refused before the stage is asked, whatever it says
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("refused in a headless run", r.stdout + r.stderr)
        with mock.patch.dict(os.environ, CONFINED):  # and past that refusal the stage holds it still
            self.assertIn("yes", porcelain.held(c.find_project(self.repo), "land", t, "land") or "")

    def test_the_stage_table_is_read_not_copied(self):
        from sampo import cli
        src = read_text(cli.__file__)
        self.assertNotIn("def policy_for", src)  # the porcelain asks hitl.policy_for; it holds no table of its own
        self.assertIn("land", hitl.STAGES)


class Project(Base):
    """T-13428 review: every porcelain verb resolves its project once, the way cli.resolve does (-p, then the cwd, then
    FOREMAN_PROJECT), and gates and acts on that same project; no project means refused, never a skipped gate."""

    def setUp(self):
        super().setUp()
        self.outside = os.path.join(self.tmp, "outside")
        os.makedirs(self.outside, exist_ok=True)
        self.slug = c.find_project(self.repo).slug

    def test_foreman_project_from_outside_is_gated_not_run(self):
        self.fm("gate", "set", "land", "ask")
        t = self.task()
        r = self.fm("land", t, check=False, cwd=self.outside, env={"FOREMAN_PROJECT": self.slug})
        self.assertNotEqual(r.returncode, 0, (r.stdout, r.stderr[-600:]))
        self.assertIn("yes", r.stdout, (r.stdout, r.stderr[-600:]))
        self.assertNotIn("Land:", r.stdout + r.stderr)  # the land itself never ran

    def test_no_project_resolvable_is_refused_not_skipped(self):
        self.fm("gate", "set", "land", "ask")
        t = self.task()
        r = self.fm("land", t, check=False, cwd=self.outside, env={"FOREMAN_PROJECT": ""})
        self.assertNotEqual(r.returncode, 0, (r.stdout, r.stderr[-600:]))
        self.assertNotIn("Land:", r.stdout + r.stderr)

    def test_minus_p_names_the_project_for_the_gate_and_the_action(self):
        self.fm("gate", "set", "land", "ask")
        t = self.task()
        r = self.fm("-p", self.slug, "land", t, check=False, cwd=self.outside)
        self.assertNotEqual(r.returncode, 0, (r.stdout, r.stderr[-600:]))
        self.assertIn("yes", r.stdout, (r.stdout, r.stderr[-600:]))

    def test_minus_p_reaches_undo(self):
        t = self.task()
        r = self.fm("-p", self.slug, "undo", t, check=False, cwd=self.outside)
        self.assertIn("nothing reverted", r.stdout, (r.stdout, r.stderr[-600:]))


class AgentGate(Base):
    """T-13430: a stage on ask is answered by a person at a terminal, never by an agent: a pty-wrapped yes from an agent
    session is refused, and outside an agent session the terminal prompt still answers."""

    def setUp(self):
        super().setUp()
        self.fm("gate", "set", "land", "ask")
        self.p = c.find_project(self.repo)

    def pty_yes(self):
        fake = io.StringIO("yes\n")
        fake.isatty = lambda: True  # a pty: script -c, or a person's terminal
        return fake

    def test_pty_wrapped_yes_from_an_agent_session_is_refused(self):
        with mock.patch.dict(os.environ, {"CLAUDECODE": "1"}), mock.patch("sys.stdin", self.pty_yes()):
            hold = hitl.stage_hold(self.p, "land", None, "land", "sampo lane land")
        self.assertIsNotNone(hold)
        self.assertIn("agent session", hold)
        self.assertIn("own terminal", hold)  # the user-only path is named

    def test_a_person_at_a_terminal_still_answers_outside_agent_sessions(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k not in automations.AGENT_ENV}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch("sys.stdin", self.pty_yes()), \
                mock.patch.object(automations, "_claude_above", return_value=False), \
                mock.patch.object(hitl, "confinement", return_value=""):
            self.assertIsNone(hitl.stage_hold(self.p, "land", None, "land", "sampo lane land"))

    def test_an_agent_with_piped_yes_and_no_terminal_is_held_by_the_porcelain(self):
        t = self.task()
        r = self.fm("land", t, check=False, env={"CLAUDECODE": "1"}, input="yes\n")
        self.assertNotEqual(r.returncode, 0, (r.stdout, r.stderr[-300:]))
        self.assertNotIn("Land:", r.stdout + r.stderr)  # the land itself never ran


class PlumbingAndGate(Base):
    def test_the_porcelain_names_are_new_and_the_old_verbs_stay(self):
        from sampo import cli
        ap = cli._build_parser()
        sub = next(a for a in ap._actions if isinstance(a, argparse._SubParsersAction))
        names = set(sub.choices)
        self.assertTrue({"make", "review", "land", "undo"} <= names, sorted(names))
        for old in ("do", "status", "why", "cost", "board", "ask"):  # taken names: unchanged, not replaced
            self.assertIn(old, names)

    def test_the_policy_the_porcelain_reads_exists_on_trunk(self):
        self.assertTrue(callable(hitl.policy_for))
