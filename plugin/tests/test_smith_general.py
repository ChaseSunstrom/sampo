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
    "UserPromptSubmit": ("the request Smith is given is not run through the intake, 'never X' veto and concern "
                         "import the prompt hook does", "T-10654"),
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
        self.assertEqual(len(moves), 2, self.pushed())
        ref = moves[0][0]
        self.assertRegex(ref, r"^refs/sampo/[0-9a-f]+/claim/T-0001$")
        self.assertEqual(moves, [(ref, True, False), (ref, False, True)], "taken at task new, then deleted at the close")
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


if __name__ == "__main__":
    unittest.main()
