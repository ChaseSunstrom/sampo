"""T-13192: the MCP server's write tools. They stand for one shell command each, are served only with SAMPO_MCP_WRITES=1 and
only while the PreToolUse hook reads them as that command, and pass the guard the shell path has."""
# map-links: plugin/lib/sampo/mcp.py plugin/lib/sampo/hooks.py
import json
import os
import shlex
from unittest import mock

from test_mcp import _Mcp, _text

from sampo import core as c
from sampo import hooks, mcp


def covered():
    """The state in which the hook covers the write tools and marks what it judged, whatever is true now."""
    return mock.patch.multiple(mcp, hook_sees=mock.Mock(return_value=True), HOOK_MARKS=True)


class Off(_Mcp):
    """The switch in a real process: importing sampo moves SAMPO_X to FOREMAN_X, so a read of the SAMPO_ name found nothing."""

    def served(self, *before, **env):
        code = "; ".join(("import sys", f"sys.path.insert(0, {os.path.join(c.PLUGIN_ROOT, 'lib')!r})", "from sampo import cli, mcp",
                          *before, "cli.main(['mcp'])"))
        out, p = self.talk({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, argv=("-c", code), env=env)
        self.assertTrue(out, p.stderr)
        return {t["name"] for t in out[0]["result"]["tools"]} & {t[0] for t in mcp.WRITES}

    def test_a_started_server_serves_no_write_until_the_hook_marks_what_it_judged(self):
        self.fm("init")
        out, p = self.talk({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, self.call(2, "task_log", id="T-0001", text="a"),
                           env={mcp.WRITES_ENV: "1"})
        self.assertFalse({t["name"] for t in out[0]["result"]["tools"]} & {t[0] for t in mcp.WRITES})
        self.assertIn("no such tool", _text(out[1]))
        self.assertEqual(self.served("mcp.hook_sees = lambda: True", **{mcp.WRITES_ENV: "1"}), set(), "covered is not enough")

    def test_the_switch_reaches_a_started_server(self):
        self.fm("init")
        ready = ("mcp.HOOK_MARKS = True", "mcp.hook_sees = lambda: True")
        self.assertEqual(self.served(*ready, **{mcp.WRITES_ENV: "1"}), {t[0] for t in mcp.WRITES})
        self.assertEqual(self.served(*ready), set())
        self.assertEqual(self.served(*ready, **{mcp.WRITES_ENV: "0"}), set())


class Shape(_Mcp):  # no project, no process: what each call stands for
    def argv(self, name, **args):
        return shlex.split(mcp.shell_form(name, args))

    def test_each_tool_stands_for_its_cli_verb_and_a_value_is_never_a_flag(self):
        for name, args, want in (
                ("task_new", dict(title="Fix it", type="FIX", tier="s", ac=["ok :: true"], step=["one", "--focus"], focus=True),
                 ["task", "new", "Fix it", "--type=FIX", "--tier=s", "--ac=ok :: true", "--step=one", "--step=--focus", "--focus"]),
                ("task_log", dict(id="T-0001", text="a note"), ["task", "log", "T-0001", "a note"]),
                ("task_set", dict(id="T-0001", values={"priority": "urgent", "scope+": "a.py"}, log="why"),
                 ["task", "set", "T-0001", "priority=urgent", "scope+=a.py", "--log=why"]),
                ("task_ac", dict(id="T-0001", action="add", text="it works", verify="true"),
                 ["task", "ac", "T-0001", "add", "it works", "--verify=true"]),
                ("task_ac", dict(id="T-0001", action="check", n=2), ["task", "ac", "T-0001", "check", "2"]),
                ("task_evidence", dict(id="T-0001", step=1, run="pytest -k 'a b'"),
                 ["task", "evidence", "T-0001", "--step=1", "--run=pytest -k 'a b'"]),
                ("task_finish", dict(id="T-0001", audit="read it", lens=["edge: ok"], dry=True),
                 ["task", "finish", "T-0001", "--audit=read it", "--lens=edge: ok", "--dry"]),
                ("capture", dict(text="line one\nline two", type="FIX"), ["capture", "line one\nline two", "--type=FIX"]),
                ("intake", dict(text="FIX: a\nFEATURE: b"), ["intake", "FIX: a\nFEATURE: b"]),
                ("lane", dict(action="brief", id="T-0001"), ["lane", "brief", "T-0001"])):
            with self.subTest(name=name, args=args):
                self.assertEqual(self.argv(name, **args), ["sampo", *want])

    def test_a_grant_an_approval_a_flag_and_an_unknown_key_are_refused(self):
        row = {t[0]: t for t in mcp.WRITES}
        for name, args in (("task_set", dict(id="T-0001", values={"allow": "core"})), ("task_set", dict(id="T-0001", values={"allow+": "core"})),
                           ("task_set", dict(id="T-0001", values={"approved": "true"})), ("task_set", dict(id="T-0001", values={"--allow": "core"})),
                           ("task_log", dict(id="T-0001", text="--help")), ("task_log", dict(id="T-0001 --x", text="a")),
                           ("capture", dict(text="--from-file=/etc/passwd")), ("lane", dict(action="land", id="T-0001")),
                           ("task_ac", dict(id="T-0001", action="edit", text="x")), ("task_new", dict(title="a", type="FIX", tier="S", allow="core"))):
            with self.subTest(name=name, args=args), self.assertRaises(mcp._Bad):
                mcp._write_argv(row[name], args, None)
        self.assertIsNone(mcp.shell_form("task_show", {"id": "T-0001"}), "a read stands for no command")
        self.assertEqual(self.argv("task_set", id="T-0001", values={"allow": "core"}), ["sampo", "task", "set"])

    def test_they_are_served_only_with_the_switch_and_a_hook_that_covers_every_one(self):
        with mock.patch.dict(os.environ, {mcp.WRITES_ENV: "1"}):
            with covered():
                self.assertEqual(mcp.writes(), mcp.WRITES)
                with mock.patch.dict(os.environ, {mcp.WRITES_ENV: "0"}):
                    self.assertEqual(mcp.writes(), [])
            path = os.path.join(self.tmp, "hooks.json")
            for matcher, known, want in (("mcp__plugin_sampo_sampo__.*", True, True), ("mcp__plugin_sampo_sampo__.*", False, False),
                                         ("mcp__plugin_sampo_sampo__task_.*", True, False), ("Bash", True, False)):
                with open(path, "w") as f:
                    json.dump({"hooks": {"PreToolUse": [{"matcher": matcher, "hooks": []}]}}, f)
                with self.subTest(matcher=matcher, known=known), \
                        mock.patch.object(hooks, "mcp_write_as_bash", (lambda pl: None) if known else None, create=True):
                    self.assertEqual(mcp.hook_sees(path), want)
            self.assertFalse(mcp.hook_sees(os.path.join(self.tmp, "none.json")))


class Verbs(_Mcp):  # the writes themselves, in process, against a real project
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        for patch in (mock.patch.dict(os.environ, {mcp.WRITES_ENV: "1", "FOREMAN_HOME": self.home}), covered()):
            patch.start()
            self.addCleanup(patch.stop)

    def ask(self, name, **args):
        got = mcp._answer(self.p, self.call(1, name, **args))
        return _text(got), got["result"]["isError"]

    def test_the_lead_verbs_do_what_the_cli_does_and_an_exit_comes_back(self):
        listed = {t["name"] for t in mcp._answer(self.p, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]}
        self.assertLessEqual({t[0] for t in mcp.WRITES}, listed)
        text, err = self.ask("task_new", title="Fix the importer", type="FIX", tier="S", ac=["ok :: true"], step=["do it"], focus=True)
        self.assertFalse(err, text)
        tid = next(b.id for b in c.load_briefs(self.p) if b.title == "Fix the importer")
        text, err = self.ask("task_log", id=tid, text="steer: dates only; it's `fine`")
        self.assertFalse(err, text)
        text, err = self.ask("task_evidence", id=tid, step=1, run="true")
        self.assertFalse(err, text)
        b = c.find_brief(self.p, tid)
        self.assertIn("dates only; it's `fine`", b.section("Log"), "no quoting is lost on the way")
        self.assertTrue(b.has_evidence(step=1))
        text, err = self.ask("task_log", id="T-0999", text="to a task that is not there")
        self.assertTrue(err)
        self.assertIn("[exit ", text)

    def test_the_guard_refuses_here_what_it_refuses_typed(self):
        tid = json.loads(self.fm("capture", "Parse dates", "--json").stdout)["id"]
        with mock.patch.object(mcp.subprocess, "run", side_effect=AssertionError("ran")):
            for run in ("rm -rf /", f"echo x >> {c.state_dir()}/budget.json", "sampo approve-reads on"):
                with self.subTest(run=run):
                    text, err = self.ask("task_evidence", id=tid, step=1, run=run)
                    self.assertTrue(err)
                    self.assertIn("sampo won't run", text)
            c.update_meta(self.p, sensitive=True)
            self.assertIn("sensitive project", self.ask("task_log", id=tid, text="a")[0])

    def test_batch_never_writes(self):
        text, err = self.ask("batch", calls=[{"name": "task_log", "arguments": {"id": "T-0001", "text": "a"}}])
        self.assertTrue(err)
        self.assertIn("no such tool", text)
