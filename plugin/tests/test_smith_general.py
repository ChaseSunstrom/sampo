"""T-10346: Smith (fm code, the harness-run task loop) is as general as the features around it. Every Claude Code hook
event Sampo wires is either dispatched by Smith or a named gap with a reason and a task; a whole Smith run takes, holds
and frees the task's fleet claim (the multi-machine path) and stays off without a remote or in a sensitive project; and
every task-state or fleet verb Smith depends on has a route or a reason. The organization rows belong to T-6501."""
import json
import os
import re
import stat
import subprocess
import unittest

from helpers import PLUGIN
from test_code import CodeCase, Fake, call, plan

from sampo import claims, cli, core as c, fleet

ROOT = os.path.dirname(PLUGIN)
SMITH = os.path.join(PLUGIN, "lib", "sampo", "smith.py")
HOOKS_JSON = os.path.join(PLUGIN, "hooks", "hooks.json")
ZERO = "0" * 40
OTHER = "0ther0machine"


def _real_tasks():
    """The project's tasks folder in the user's own state, read before a test points FOREMAN_HOME at its own folder;
    None where there is none (CI, a bare checkout): the ids are then only checked for their shape."""
    try:
        p = c.find_project(ROOT)
    except Exception:
        return None
    d = os.path.join(p.dir, "tasks") if p else None
    return d if d and os.path.isdir(d) else None


REAL_TASKS = _real_tasks()

# Hook events Smith does not dispatch: why, and the task that owns the decision. A real gap names its own task; an
# event with nothing to do in a harness-run loop names T-10346 (this matrix is where that was decided).
GAPS = {
    "SessionStart": ("no Claude Code session to open: Smith builds each prompt from the task itself", "T-10346"),
    "SessionEnd": ("no session marker to release: the run's lane and claim are freed by task finish or block", "T-10346"),
    "UserPromptSubmit": ("the request Smith is given is not run through the intake; a recorded 'never X' it names is "
                         "shown to the planner (T-10654), never stored", "T-10346"),
    "Interrupt": ("Claude Code holds its session until the next prompt. Smith unwinds an interrupted run in cmd_code.",
                  "T-10346"),
    "Stop": ("Smith ends a run itself: the task's evidence and finish gates stand where the Stop hold would", "T-10346"),
    "TaskCompleted": ("a step closes through fm task evidence, the same evidence check the hook asks for", "T-10346"),
    "PreCompact": ("Smith cuts its own window (test_code_window); there is no Claude context to compact", "T-10346"),
    "PostModelSwitch": ("Claude Code's model switch only; Smith's profile and escalation are its own", "T-10346"),
    "PreModelSwitch": ("Claude Code's model switch only; Smith's profile and escalation are its own", "T-10346"),
    "SubagentStart": ("Smith starts no subagents: a worker CLI is one unattended turn, not a Claude subagent", "T-10346"),
    "SubagentStop": ("Smith starts no subagents: a worker CLI is one unattended turn, not a Claude subagent", "T-10346"),
    "MessageDisplay": ("Smith redacts its own events before they print (Run.emit), T-4366", "T-4366"),
    "Notification": ("a Claude Code terminal bell; Smith has no attention request to show", "T-10346"),
    "PermissionRequest": ("Smith has no permission dialog: an ask from the guard is a refusal", "T-10346"),
    "PreSkillShellCommand": ("Claude Code fires it when a skill or command loads with an injected !` shell command; "
                             "Smith has no skill-loading point, and its guard runs on the loop's own tool calls", "T-10346"),
}

# The verbs a Smith run depends on. route "harness": Smith's own fm call (a string the source holds); "run": the
# model's run action, which goes through the PreToolUse Bash guard like any command; reason: why there is no
# Smith route. claim and drift have no verb of their own: focus takes the claim and fleet shows the drift.
VERBS = {
    "task new": ("harness", r'"task",\s*"new"', "the plan's task, made with --focus (the claim is taken there)"),
    "task evidence": ("harness", r'"task",\s*"evidence"', "each criterion's verify, run as evidence"),
    "task block": ("harness", r'"task",\s*"block"', "a run that cannot finish frees its claim"),
    "task drop": ("harness", r'"task",\s*"drop"', "a plan the gate refused frees its claim"),
    "task finish": ("harness", r'"task",\s*"finish"', "the close, which frees the claim"),
    "focus": ("harness", r'fm\("focus"', "a restart or a re-plan takes the claim again"),
    "check": ("run", None, "the model may run the project's gates; Smith's own proof is each criterion's verify"),
    "fleet": ("run", None, "who holds which claim and whether the drift fingerprint matches: read-only, via run"),
    "machine": ("run", None, "names this machine in the refusal other machines read: a person's, via run"),
    "mandate": ("run", None, "the drift parts a claim carries; focus reads them, nothing in Smith writes them"),
}


def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def _sub(parser, path):
    """The parser's subparser for a verb path ('task new'), or None."""
    node = parser
    for word in path.split():
        nxt = None
        for a in node._actions:
            ch = getattr(a, "choices", None)
            if isinstance(ch, dict) and word in ch:
                nxt = ch[word]
                break
        if nxt is None:
            return None
        node = nxt
    return node


class HookEventMatrix(unittest.TestCase):
    def events(self):
        with open(HOOKS_JSON, encoding="utf-8") as f:
            return set(json.load(f)["hooks"])

    def dispatched(self):
        with open(SMITH, encoding="utf-8") as f:
            return set(re.findall(r'self\.hook\(\s*"(\w+)"', f.read()))

    def test_every_event_is_dispatched_or_listed_as_a_gap_and_never_both(self):
        events, sent = self.events(), self.dispatched()
        self.assertEqual(sent - events, set(), "Smith dispatches an event hooks.json does not wire")
        self.assertEqual(events - sent - set(GAPS), set(), "an event in neither: dispatch it or add a GAPS row")
        self.assertEqual(sent & set(GAPS), set(), "dispatched, so not a gap: drop the GAPS row")
        self.assertEqual(set(GAPS) - events, set(), "a GAPS row for an event hooks.json does not wire")

    def test_each_gap_has_a_reason_and_a_task_that_exists(self):
        for event, (why, tid) in GAPS.items():
            self.assertGreater(len(why.strip()), 20, event)
            self.assertNotIn("\n", why, event)
            self.assertRegex(tid, r"^T-\d{4,}$", event)
            if REAL_TASKS:
                self.assertTrue([f for f in os.listdir(REAL_TASKS) if f.startswith(tid + "-")],
                                f"{event}: {tid} is no task in the project's tasks folder")

    def test_the_three_tool_events_are_the_ones_smith_sends(self):
        self.assertEqual(self.dispatched(), {"PreToolUse", "PostToolUse", "PostToolUseFailure"})


class VerbRoutes(unittest.TestCase):
    def test_every_verb_exists_in_the_parser_and_has_a_route_or_a_reason(self):
        with open(SMITH, encoding="utf-8") as f:
            src = f.read()
        parser = cli.build_parser()
        for verb, (route, pattern, why) in VERBS.items():
            self.assertIsNotNone(_sub(parser, verb), f"{verb} is no sampo verb")
            self.assertIn(route, ("harness", "run"), verb)
            self.assertGreater(len(why.strip()), 15, verb)
            if route == "harness":
                self.assertRegex(src, pattern, f"{verb}: Smith never calls it")
            else:
                self.assertIsNone(pattern, verb)

    def test_a_verb_that_does_not_exist_is_found_out(self):
        self.assertIsNone(_sub(cli.build_parser(), "task claim"))
        self.assertIsNone(_sub(cli.build_parser(), "drift"))
        self.assertIsNotNone(_sub(cli.build_parser(), "task evidence"))

    def test_claim_and_drift_have_no_verb_and_are_reached_through_the_listed_ones(self):
        parser = cli.build_parser()
        for gone in ("claim", "drift"):
            self.assertIsNone(_sub(parser, gone), f"{gone} became a verb: give it a VERBS row")
        self.assertIn("claim", VERBS["task new"][2])


class SmithFleet(CodeCase):
    """Whole Smith runs (fake model) on a repo whose fleet remote is a file:// bare repo."""

    def setUp(self):
        super().setUp()
        self.bare = os.path.join(self.tmp, "remote.git")
        git("init", "-q", "--bare", self.bare)
        self.url = "file://" + self.bare
        self.pushes = os.path.join(self.tmp, "pushes.log")
        hook = os.path.join(self.bare, "hooks", "update")  # every ref change the remote takes: ref old new
        with open(hook, "w") as f:
            f.write(f'#!/bin/sh\necho "$1 $2 $3" >> "{self.pushes}"\nexit 0\n')
        os.chmod(hook, os.stat(hook).st_mode | stat.S_IXUSR)

    def refs(self):
        return git("--git-dir", self.bare, "for-each-ref", "refs/sampo")

    def pushed(self):
        if not os.path.exists(self.pushes):
            return []
        with open(self.pushes) as f:
            return [ln.split() for ln in f.read().splitlines()]

    def fix(self, *extra):
        return self.serve("openai", plan(), call("run", cmd="python3 test_calc.py"),
                          call("edit", file="calc.py", old="a - b", new="a + b"),
                          call("run", cmd="python3 test_calc.py"), *extra)

    def go(self, env, **kw):
        return self.code("make calc.add add instead of subtract", "--model", "fake", "--no-commit", env=env, **kw)


class FleetRun(SmithFleet):
    def test_a_run_takes_the_claim_at_task_new_and_frees_it_when_the_task_closes(self):
        self.fix()
        self.go({"FOREMAN_CLAIMS_REMOTE": self.url})
        self.assertEqual(self.task()["status"], "done")
        moves = [(r[0], r[1] == ZERO, r[2] == ZERO) for r in self.pushed() if r[0].endswith("/claim/T-0001")]
        self.assertGreaterEqual(len(moves), 2, self.pushed())
        ref = moves[0][0]
        self.assertRegex(ref, r"^refs/sampo/[0-9a-f]+/claim/T-0001$")
        # between the two the holder may renew its own claim: a run in a lane focuses the task again at its start
        self.assertEqual(moves, [(ref, True, False), *[(ref, False, False)] * (len(moves) - 2), (ref, False, True)],
                         "taken once at task new, then deleted at the close")
        self.assertNotIn("/claim/", self.refs(), "the claim is gone from the remote after the close")

    def test_another_machine_holding_the_claim_refuses_the_edit_and_names_the_holder(self):
        takeover = self.takeover

        class Rival(Fake):
            def reply(self, step):
                if step.get("rival"):
                    step["rival"]()
                return Fake.reply(self, step)
        script = [plan(), {"rival": takeover, "calls": [("edit", {"file": "calc.py", "old": "a - b", "new": "a + b"})]}]
        f = Rival("openai", script)
        self.fakes.append(f)
        conf = os.path.join(self.home, "models.json")
        with open(conf, "w") as fh:
            json.dump({"profiles": {"fake": {"kind": "openai", "base_url": f.url, "model": "m1", "tools": True}}}, fh)
        self.go({"FOREMAN_CLAIMS_REMOTE": self.url}, check=False)
        self.assertIn("a - b", self.calc(), "the edit never ran")
        seen = f.said(2) if len(f.seen) > 2 else ""
        self.assertIn("claimed by machine rival-box", seen, "the model was told who holds the task")
        self.assertIn("refs/sampo", self.refs(), "the other machine's claim is still on the remote")
        self.assertIn("rival-box", self.holder_body())

    def holder_body(self):
        ref = next(r for r in self.refs().split() if r.endswith("/claim/T-0001"))
        return git("--git-dir", self.bare, "log", "-1", "--format=%B", ref)

    def takeover(self):
        """Another machine takes T-0001 after our claim is gone (a lapsed lease), and our cache learns it."""
        mine = claims.Claims(self.repo, remote=self.url)
        git("push", "-q", self.url, f":{mine.ref('T-0001')}", cwd=self.repo)
        other = claims.Claims(self.repo, remote=self.url, session="elsewhere")
        other.me = dict(other.me, id=OTHER, name="rival-box", named=True)
        self.assertEqual(other.take("T-0001")["result"], "taken")
        self.assertEqual(fleet.refresh(c.find_project(self.repo), "T-0001", remote=self.url), "held")


class FleetOff(SmithFleet):
    def test_no_remote_makes_no_claim_and_no_note(self):
        self.fix()
        r = self.go({"FOREMAN_CLAIMS_REMOTE": ""})
        self.assertEqual(self.task()["status"], "done")
        self.assertEqual((self.pushed(), self.refs()), ([], ""))
        self.assertNotIn("claim", r.stdout + r.stderr)
        self.assertNotIn("T-0001", fleet._read(c.find_project(self.repo)))

    def test_a_sensitive_project_makes_no_claim_even_with_a_remote(self):
        self.fm("sensitive", "on")
        self.fix()
        self.go({"FOREMAN_CLAIMS_REMOTE": self.url})
        self.assertEqual(self.task()["status"], "done")
        self.assertEqual((self.pushed(), self.refs()), ([], ""))
        self.assertNotIn("T-0001", fleet._read(c.find_project(self.repo)))

    def test_a_sensitive_project_gets_no_tower_claims_layer_either(self):
        from unittest import mock
        from sampo import kalevala
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, {"FOREMAN_CLAIMS_REMOTE": self.url}):
            self.assertIsNotNone(kalevala._claims(p))
            self.fm("sensitive", "on")
            self.assertIsNone(kalevala._claims(p))


class RequestVetoes(CodeCase):  # T-10654: a recorded "never X" that a fm code request names reaches the planner
    def test_a_matching_request_shows_the_no_and_the_planner_sees_it_an_unrelated_one_does_not(self):
        from sampo import smith
        p = c.find_project(self.repo)
        c.add_veto(p, "never push to main")
        stored = c.vetoes(p)

        class Run:  # the parts of smith.Run that the request's veto check and the planner's note read
            context, vetoes = "", None

            def __init__(self, request, root):
                self.request, self.root, self.shown = request, root, []

            def emit(self, event, text, **kw):
                self.shown.append(text)

            def fence(self, text):
                return f"<<{text}>>"
        hit = Run("push the fix to main now", self.repo)
        hits = smith._request_vetoes(p, hit)
        self.assertEqual(len(hits), 1)
        self.assertTrue(any("never push to main" in s for s in hit.shown), hit.shown)
        hit.vetoes = hits
        self.assertIn("never push to main", smith._context_note(hit))
        miss = Run("fix the add function in calc.py", self.repo)
        self.assertEqual(smith._request_vetoes(p, miss), [])
        self.assertEqual(miss.shown, [])
        self.assertNotIn("Recorded noes", smith._context_note(miss))
        self.assertEqual(c.vetoes(p), stored, "a request stores no new veto")

    def test_a_code_run_sends_the_no_to_the_planner_and_marks_the_plan_the_request_names(self):  # the command itself
        from sampo import concerns
        self.fm("init")
        p = c.find_project(self.repo)
        c.add_veto(p, "never push to main")
        with open(os.path.join(self.repo, "PLAN.md"), "w") as f:
            f.write("# Plan\n\n## Phase 0: add\nadd adds\n\n## Phase 1: sub\nsub subtracts\n")
        f = self.serve("openai", plan())
        r = self.code("push the calc fix to main as PLAN.md says", "--model", "fake", "--dry-plan")
        self.assertIn("a recorded no matches this request: never push to main", r.stdout + r.stderr)
        self.assertIn("never push to main", f.said(0), "the planner's own prompt carries the user's no")
        with open(os.path.join(p.dir, concerns.PLANS)) as fh:
            self.assertEqual([x["doc"] for x in json.load(fh)["plans"]], ["PLAN.md"])


class PromptWording(unittest.TestCase):  # T-12666: no prompt asks the model for its thinking, a context dump or a transcript
    ASKS = re.compile(r"your thinking|chain[ -]of[ -]thought|full transcript|context dump|dump (?:the|your) context|"
                      r"show your (?:reasoning|work)", re.I)

    def test_no_prompt_in_the_library_agents_or_skills_asks_for_thinking_or_a_dump(self):
        found = []
        for folder, ext in ((os.path.join(PLUGIN, "lib", "sampo"), ".py"), (os.path.join(PLUGIN, "agents"), ".md"),
                            (os.path.join(PLUGIN, "skills"), ".md")):
            for dirpath, _, names in os.walk(folder):
                for name in names:
                    if name.endswith(ext):
                        path = os.path.join(dirpath, name)
                        with open(path, encoding="utf-8", errors="replace") as f:
                            found += [f"{os.path.relpath(path, PLUGIN)}: {m.group(0)!r}" for m in self.ASKS.finditer(f.read())]
        self.assertEqual(found, [], "a prompt asks for thinking or a dump; ask for a short record of the next step instead")


class SmallStepOneReading(unittest.TestCase):  # T-13972: one context reading for both fits, a runner's record said when lost
    def test_a_runner_whose_record_cannot_be_written_is_said_once_and_the_run_goes_on(self):
        import contextlib
        import io
        from unittest import mock
        from sampo import smith
        err = io.StringIO()
        with mock.patch.object(c, "write_atomic", side_effect=OSError(28, "No space left on device")), \
                contextlib.redirect_stderr(err):
            smith._register(os.getpid())  # alive, so its missing record is a loss worth a line
        self.assertEqual(err.getvalue().count("\n"), 1, err.getvalue())
        self.assertIn("not on record", err.getvalue())

    def test_the_fits_read_one_context_size_for_a_model(self):
        from sampo import models
        self.assertEqual(models.context_size({"served": 4096, "context": 8192}), 4096)
        self.assertEqual(models.context_size({"context": 8192}), 8192)
        self.assertEqual(models.context_size({}), 0)
        self.assertLessEqual(models.fit_output({"served": 4096}, [{"role": "user", "content": "x"}], None, 10 ** 6), 4096)

    def test_smith_and_models_cut_a_prompt_to_one_window(self):  # T-13972: one arithmetic, read by both
        from unittest import mock
        import types
        from sampo import models, smith
        local = {"kind": "openai", "name": "l", "base_url": "http://127.0.0.1:1/v1", "context": 4096}
        self.assertEqual(models.prompt_window(local, 8000), (4096, 3072), "the reserve is a quarter of the context at most")
        self.assertEqual(models.prompt_window(local, 100, [{"a": "b" * 396}])[1], 4096 - 100 - models.tool_tokens([{"a": "b" * 396}]))
        self.assertEqual(models.prompt_window(dict(local, base_url="https://api.example.com"), 100), (0, 0))
        long = [{"role": "user", "content": "## Log\n" + "word " * 4000 + "\n## Steps\nkeep"}]
        run = types.SimpleNamespace(root="", fence=lambda t: t, emit=lambda *a, **k: None)
        with mock.patch.object(models, "prompt_window", return_value=(0, 0)) as window:
            self.assertIs(models.clamp(local, long, 100), long)
            self.assertIs(smith.fit(run, local, long), long)
        self.assertEqual(window.call_count, 2)
        self.assertLessEqual(models.prompt_tokens(models.clamp(local, long, 100)), models.prompt_window(local, 100)[1])

    def test_the_small_step_verb_is_named_in_the_intake_procedure(self):
        with open(os.path.join(PLUGIN, "skills", "intake", "references", "delegate.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("sampo code --task ID", text)
        step = next(x for x in text.splitlines() if x.startswith("1. `sampo lane brief ID`"))
        self.assertIn("sampo code --task ID", step, "T-10806: the lane-brief step names it where a session decides who builds")
        with open(os.path.join(PLUGIN, "data", "features.json"), encoding="utf-8") as f:
            feature = json.load(f)["features"]["smith"]  # the row for sampo code (Smith)
        self.assertNotIn("name `sampo code`", feature.get("action", ""), "that open action is done: the procedure names the verb")


if __name__ == "__main__":
    unittest.main()
