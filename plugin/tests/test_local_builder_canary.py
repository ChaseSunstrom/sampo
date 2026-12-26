"""Real local S lanes on disposable repos. Only this test's scripted loopback server can answer."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest import mock

import helpers
import test_code as code
from sampo import core as c, lanes, localruns, pilotsig


# The model must be enabled in the fresh CLI interpreters. Refuse every other network
# destination there, including the playbook lookup's automatic loopback discovery.
# Record the real child argv and cwd without substituting a fake builder.
AUDIT = """
import json, os, sys

def offline(event, args):
    if event == "socket.getaddrinfo":
        target = args[:2]
    elif event == "socket.connect" and isinstance(args[1], tuple):
        target = args[1]
    else:
        return
    if target != {address!r}:
        raise PermissionError("canary permits only its fake model")

sys.addaudithook(offline)
if sys.argv[1:2] == ["code"]:
    with open({log!r}, "a") as out:
        print(json.dumps([os.getcwd(), sys.argv[1:], os.environ.get("FOREMAN_LOCAL_ONLY")]), file=out)
"""


class LocalBuilderCanary(helpers.SampoTestCase):
    repo_seed = ("two independent red checks", (
        ("calc.py", "def add(a, b):\n    return a - b\n"),
        ("test_calc.py", "from calc import add\nassert add(2, 3) == 5\n"),
        ("scale.py", "def double(n):\n    return n + 2\n"),
        ("test_scale.py", "from scale import double\nassert double(3) == 6\n")))

    def setUp(self):
        super().setUp()
        self.fm("init")
        helpers.stub_corpus_replay(self.repo)
        self.fm("lane", "max", "4")
        self.project = c.find_project(self.repo)
        self.base = self.git(self.repo, "rev-parse", "HEAD")
        self.model = code.Fake("openai", [])
        self.addCleanup(self.model.close)
        self.probes = []

        def metadata(handler):
            self.probes.append(handler.path)
            data = b'{"data":[{"id":"canary"}]}'
            handler.send_response(200)
            handler.send_header("Content-Length", str(len(data)))
            handler.end_headers()
            handler.wfile.write(data)

        # Fake creates its own request handler class per server.
        self.model.srv.RequestHandlerClass.do_GET = metadata
        self.profile = dict(kind="openai", base_url=self.model.url, model="canary", tools=True, purposes=["code"])
        self.configure(self.profile)
        self.audit = Path(self.tmp, "audit")
        self.audit.mkdir()
        self.log = self.audit / "children.jsonl"
        (self.audit / "sitecustomize.py").write_text(AUDIT.format(address=self.model.srv.server_address, log=str(self.log)))

    def configure(self, profile):
        config = {"default": "priced", "profiles": {
            "priced": dict(self.profile, price={"in": 1, "out": 1}),
            "writer": dict(self.profile, purposes=["text"]),
            "basalt": profile}}
        Path(self.home, "models.json").write_text(json.dumps(config))

    @staticmethod
    def git(root, *args):
        return subprocess.check_output(["git", *args], cwd=root, timeout=10, text=True).strip()

    def task(self, module="calc"):
        return self.fm_json("task", "new", f"Fix arithmetic in {module}", "--type", "FEATURE", "--tier", "S",
                            "--step", f"Correct the operator in {module}.py", "--scope", f"{module}.py",
                            "--ac", f"{module} works :: python3 test_{module}.py")["id"]

    def lane(self, *args, legacy=False):
        env = dict(os.environ, PYTHONPATH=str(self.audit), SAMPO_HOME=self.home, FOREMAN_HOME=self.home,
                   SAMPO_LOCAL_ONLY="0" if legacy else "1", FOREMAN_LOCAL_ONLY="1" if legacy else "0",
                   SAMPO_NO_LOCAL_MODELS="", FOREMAN_NO_LOCAL_MODELS="", FOREMAN_BRIEF_VERIFY="on",
                   FOREMAN_NO_BACKGROUND="1", SAMPO_NO_BACKGROUND="1")
        self._isolate_state(env)
        return subprocess.run([sys.executable, os.path.join(helpers.PLUGIN, "bin", "sampo"), "lane", *args],
                              cwd=self.repo, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=60 * helpers.busy_factor())

    def brief(self, tid, legacy=False):
        localruns._stamp_warm("basalt", time.time())  # the fake server is up. Skip a detached warm-up.
        self.probes.clear()
        result = self.lane("brief", tid, "--json", legacy=legacy)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        route = json.loads(result.stdout)
        self.assertIn("/v1/models", self.probes)
        self.assertEqual((route["model"], route["profile"], route["launch"]), ("local", "basalt", f"sampo lane local {tid}"))
        self.assertEqual(route["red"], [1])
        return route["runs"].split()[1:]

    def refused(self, tid):
        result = self.lane("local", tid, "--foreground")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("local-only", result.stderr)
        self.assertFalse(self.log.exists(), "the stale brief already launched a code child")
        self.assertEqual(self.model.seen, [])
        self.assertFalse(c.find_brief(self.project, tid).meta.get("lane"))
        self.assertFalse(any(e["event"] == "local_start" for e in c.ledger_tail(self.project, 100) if e.get("task") == tid))

    def test_m_plan_cannot_reuse_an_s_brief(self):
        tid = self.task()
        self.brief(tid)
        readings, approach = helpers.valid_m_plan()
        self.fm("task", "set", tid, "tier=M", "--section", "Interpretation", "--text", readings)
        self.fm("task", "set", tid, "--section", "Approach", "--text", approach)
        self.assertEqual(c.find_brief(self.project, tid).tier, "M")
        self.refused(tid)

    def test_wider_scope_needs_another_brief(self):
        tid = self.task()
        self.brief(tid)
        self.fm("task", "set", tid, "scope+=scale.py")
        self.assertEqual(c.find_brief(self.project, tid).meta["scope"], ["calc.py", "scale.py"])
        self.refused(tid)

    def test_an_extra_criterion_needs_another_brief(self):
        tid = self.task()
        self.brief(tid)
        self.fm("task", "ac", tid, "add", "Keep scale working too", "--verify", "python3 test_scale.py")
        self.assertEqual(c.verify_of(c.find_brief(self.project, tid).acceptance()[1].text), "python3 test_scale.py")
        self.refused(tid)

    def test_the_selected_profile_cannot_become_paid(self):
        tid = self.task()
        self.brief(tid)
        self.configure(dict(self.profile, price={"in": 1, "out": 1}))
        self.refused(tid)

    def test_two_independent_s_lanes_stop_at_review(self):
        cases = [(self.task(), "calc", "a - b", "a + b"), (self.task("scale"), "scale", "n + 2", "n * 2")]
        tips = {}
        for n, (tid, module, old, new) in enumerate(cases):
            with self.subTest(task=tid):
                file = f"{module}.py"
                expected = self.brief(tid, legacy=bool(n))
                start = len(self.model.seen)
                self.model.script.extend([code.call("edit", file=file, old=old, new=new),
                                          code.call("done", summary=f"Corrected {module}")])
                result = self.lane("local", tid, "--foreground", legacy=bool(n))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual([req["model"] for req in self.model.seen[start:]], ["canary", "canary"])
                self.assertIn(file, self.model.said(start))
                b = c.find_brief(self.project, tid)
                self.assertTrue(b.meta.get("builder_returned"))
                self.assertNotIn(b.status, c.CLOSED)
                lane, tip = b.meta["lane"], b.meta["returned_tip"]
                children = [json.loads(row) for row in self.log.read_text().splitlines()]
                self.assertEqual(len(children), n + 1)
                self.assertEqual(children[-1], [os.path.realpath(lane), expected, "1"])
                self.assertEqual(self.git(lane, "rev-parse", "HEAD"), tip)
                self.assertEqual(self.git(lane, "rev-parse", "HEAD^"), self.base)
                self.assertEqual(self.git(lane, "diff", "--name-only", self.base, tip), file)
                self.assertIn(new, self.git(lane, "show", f"{tip}:{file}"))
                self.assertEqual(json.loads(b.meta["lane_passed"]),
                                 {"tree": self.git(lane, "rev-parse", "HEAD^{tree}"), "cmds": [f"python3 test_{module}.py"]})
                events = [e for e in c.ledger_tail(self.project, 100) if e.get("task") == tid]
                self.assertEqual([e["event"] for e in events if e["event"].startswith("local_")],
                                 ["local_start", "local_return"])
                self.assertTrue(lanes.review_hold(b, tip).startswith(lanes.REVIEW_HELD))
                self.assertFalse(b.meta.get("pilot_pid"))
                self.assertEqual(self.git(self.repo, "rev-parse", "HEAD"), self.base)
                self.assertEqual(self.git(self.repo, "status", "--porcelain"), "")
                tips[tid] = tip
        self.assertEqual(len(set(tips.values())), 2)
        for tid, tip in tips.items():
            self.assertEqual(c.find_brief(self.project, tid).meta["returned_tip"], tip)
        # Test the gate independently of the harness's blanket background ban. Never launch a pilot.
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="", SAMPO_NO_BACKGROUND="",
                             FOREMAN_LOCAL_ONLY="0", SAMPO_LOCAL_ONLY="0", SAMPO_LANE_PILOT="on"):
            self.assertFalse(pilotsig._off(self.project))
            os.environ["SAMPO_LOCAL_ONLY"] = "1"
            self.assertTrue(pilotsig._off(self.project))
