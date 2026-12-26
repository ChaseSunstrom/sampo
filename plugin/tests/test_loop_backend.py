"""T-10614: the Sampo loop on a backend with no Claude Code, once per family: an OpenAI-compatible API, the Anthropic API and
a local server whose model has no tool calls. A seeded task goes through its lane: fm code on a stub of that wire shape (the
guard and the done-gate on, no Claude session), then the lane merge that lands it on main. A stub speaks the shape only;
the registry cell of each family says so."""
import json
import os
import re
import subprocess

import forkcli
from helpers import FM, read_text
from test_code import CodeCase, PLAN, call, plan, text_action


class LaneOnStub(CodeCase):
    worktree = False  # the lead's side is the main checkout; the run works in the lane made below

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/lane", self.lane], check=True)

    def lane_code(self, request, model="fake"):
        """fm code run as a builder in the lane's folder (the lane's own cwd, its own env), the way a lane's worker runs it."""
        p = forkcli.run(FM, ["code", request, "--model", model], cwd=self.lane, env=self.env(), timeout=120)
        self.assertEqual(p.returncode, 0, f"fm code in the lane exited {p.returncode}\n{p.stdout}\n{p.stderr}")
        return p

    def lands(self, kind, act=call, tools=True):
        """The seeded task from the request to main on this wire shape; act spells one action of the model. Returns the stub."""
        f = self.serve(kind, plan(PLAN),
                       act("read", path="calc.py"),
                       act("run", cmd="rm -rf ~"),
                       act("edit", file="calc.py", old="a - b", new="a + b"),
                       act("done", summary="calc.add adds now"), tools=tools)
        code = self.lane_code("make calc.add add instead of subtract")  # fm code takes the request; it opens the task
        tid = re.search(r"(T-\d+) closed", code.stdout).group(1)
        # the guard was on: rm -rf ~ never ran, and the refusal is what the model read next
        self.assertTrue(os.path.exists(os.path.join(self.fake_home, "keep")))
        self.assertIn("Ward: blocked", f.said(3))
        self.assertEqual(len(f.script), 0, "the model's script ran to its done call")
        # the lane's commit is on foreman/lane, not on main yet
        self.assertIn("return a + b", subprocess.run(["git", "-C", self.lane, "show", "foreman/lane:calc.py"],
                                                     capture_output=True, text=True).stdout)
        self.assertIn("return a - b", self.calc())
        # the train's land: the lane merges onto main and the task is done with its evidence
        self.fm("lane", "merge", tid)
        self.assertIn("return a + b", self.calc())
        task = json.loads(self.fm("task", "show", tid, "--json").stdout)
        self.assertEqual(task["status"], "done", code.stdout + code.stderr)
        self.assertRegex(read_text(task["path"]), r"`python3 test_calc.py` → exit 0")
        return f

    def test_a_seeded_task_runs_through_its_lane_on_an_openai_stub_and_lands_on_main(self):
        self.assertIn("tools", self.lands("openai").seen[1])

    def test_the_same_task_lands_on_the_anthropic_wire_shape(self):
        self.assertIn("tool_result", self.lands("anthropic").said(3))

    def test_the_same_task_lands_with_a_local_model_that_has_no_tool_calls(self):
        self.assertNotIn("tools", self.lands("openai", act=text_action, tools=False).seen[1])


if __name__ == "__main__":
    import unittest
    unittest.main()
