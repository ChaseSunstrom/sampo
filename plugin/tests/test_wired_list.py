"""T-6731 #16. The listing and its default graph include scheduled commands without running the scheduler."""
# map-links: plugin/lib/sampo/wired.py plugin/lib/sampo/night.py
import contextlib
import io
import json
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from test_wired import build
from sampo import core as c, wired


class Scheduled(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.plugin = os.path.join(tmp.name, "plugin")
        self.names = ("dawn", "dusk", "weekly", "manual", "example")
        self.cli = "def main():\n" + "".join(
            f"    add('{n}', lazy('sampo.tasks', 'cmd_{n}'), aliases=['alias{n}'])\n" for n in self.names)
        build(self.plugin, {
            "lib/sampo/cli.py": self.cli,
            "lib/sampo/tasks.py": "".join(f"def cmd_{n}(): pass\n" for n in self.names),
            "lib/sampo/night.py": (
                "def jobs(p):\n"
                "    p.check_night_budget()\n"
                "    meta, out = {}, [('first', ['dawn', '--check'], 0)]\n"
                "    out.append(('next', ['aliasdusk'] + flags, 0))\n"
                "    out += [(v, [v], 0) for v in fits.due(p, [], 0)]\n"
                "    return out\n"
                "def unused():\n"
                "    out.append(('ignored', ['example'], 0))\n"),
            "lib/sampo/fits.py": "READ_ONLY = ('weekly',)\n",
            "rules/guide.md": "sampo manual\n",
            "docs/ref.md": "sampo example\n"})

    def test_explicit_module_parse_failure_is_not_an_empty_success(self):
        build(self.plugin, {"lib/sampo/broken.py": "def oops(:\n", "lib/sampo/empty.py": ""})
        with mock.patch.object(c, "PLUGIN_ROOT", self.plugin):
            for name, as_json in (("broken", False), ("broken.py", True)):
                with self.subTest(name=name):
                    stdout, stderr = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                        with self.assertRaises(SystemExit) as exc:
                            wired.cmd_wired(SimpleNamespace(module=name, json=as_json, dead=True))
                    self.assertEqual(exc.exception.code, 1)
                    self.assertIn("plugin/lib/sampo/broken.py", stderr.getvalue())
                    self.assertIn("syntax error", stderr.getvalue())
                    if as_json:
                        report = json.loads(stdout.getvalue())
                        self.assertIsNone(report["count"])
                        self.assertEqual(report["rows"], [])
                        self.assertIn("syntax error", report["error"])
                        self.assertEqual(report["skipped"][0]["file"], "plugin/lib/sampo/broken.py")
                    else:
                        self.assertEqual(stdout.getvalue(), "")
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                wired.cmd_wired(SimpleNamespace(module="empty", json=True))
            report = json.loads(stdout.getvalue())
            self.assertEqual(report["count"], 0)
            self.assertEqual(report["skipped"][0]["file"], "plugin/lib/sampo/broken.py")

    def test_cli_rows_keep_real_lines_and_distinguish_reference_prompt_and_job(self):
        output = io.StringIO()
        with mock.patch.object(c, "PLUGIN_ROOT", self.plugin), contextlib.redirect_stdout(output):
            wired.cmd_wired(SimpleNamespace(json=True))
        rows = json.loads(output.getvalue())["rows"]
        verbs = {r["name"]: r for r in rows if r["kind"] == "verb"}
        self.assertEqual(set(verbs), {"manual", "example"})
        self.assertEqual((verbs["example"]["reach"], verbs["manual"]["reach"]), ("none", "opt-in"))
        for name, row in verbs.items():
            self.assertEqual(row["file"], "plugin/lib/sampo/cli.py")
            self.assertIn("add('" + name + "'", self.cli.splitlines()[row["line"] - 1])

    def test_dead_keeps_verbs_mentioned_in_rule_prose_but_honors_commands_and_aliases(self):
        with mock.patch.object(c, "PLUGIN_ROOT", self.plugin):
            for rule, dead in (
                ("This rule mentions sampo manual in passing.", True),
                ("The `sampo manual` command has a long history.", True),
                ("sampo manual is the subject of this note.", True),
                ("`fm aliasmanual` was documented here.", True),
                ('A note about "fm aliasmanual" and sampo manual.', True),
                ("Do not run sampo manual.", True),
                ("Do not, under any circumstances, run `sampo manual`.", True),
                ("Never, even here, use `fm aliasmanual`.", True),
                ("Do not edit the generated file, then use `sampo manual` to regenerate.", False),
                ("Do not edit the generated file then use `sampo manual` to regenerate.", False),
                ("Never edit this file THEN fm aliasmanual list.", False),
                ("Do not edit this file then do not use `sampo manual`.", True),
                ("Do not then use `sampo manual`.", True),
                ("Never then run sampo manual.", True),
                ("Do not run sampo example and then use `sampo manual`.", True),
                ("Never edit the file, FINALLY, fm aliasmanual list.", False),
                ("Do not change the file, and invoke sampo manual.", False),
                ("Don't edit generated files, or try `fm aliasmanual`.", False),
                ("Do not run sampo example or use `sampo manual`.", True),
                ("Never, then again never, invoke `sampo manual`.", True),
                ("Don't edit this file, then don't use `sampo manual`.", True),
                ("Do not, ordinarily, run `sampo manual`.", True),
                ("Do not run sampo manual. Then `sampo manual` records it.", False),
                ("Then `sampo manual` records it.", False),
                ("Next `fm aliasmanual` writes the entry.", False),
                ("Finally, sampo manual runs.", False),
                ("Do not run fm example; sampo manual list", False),
                ("- Run sampo manual before starting.", False),
                ("Use `fm aliasmanual` for this.", False),
                ("Request → `sampo manual`", False),
                ("$ fm aliasmanual", False),
                ("sampo manual list --json", False),
                ("1. `sampo manual`", False),
                ("This mentions sampo manual. Run fm aliasmanual.", False),
            ):
                with self.subTest(rule=rule):
                    build(self.plugin, {"rules/guide.md": rule + "\n"})
                    with contextlib.redirect_stdout(io.StringIO()) as stdout:
                        wired.cmd_wired(SimpleNamespace(dead=True, json=True))
                    rows = json.loads(stdout.getvalue())["rows"]
                    self.assertEqual({r["name"] for r in rows if r["kind"] == "verb"},
                                     {"manual", "example"} if dead else {"example"})
                    self.assertNotIn("cmd_manual", {r["name"] for r in rows})

    def test_other_prompt_directories_still_treat_a_named_verb_as_opt_in(self):
        build(self.plugin, {"skills/demo/SKILL.md": "This skill mentions sampo manual in passing.\n"})
        verbs = {r["name"]: r["reach"] for r in wired.scan(self.plugin) if r["kind"] == "verb"}
        self.assertEqual(verbs["manual"], "opt-in")

    def test_handlers_have_the_same_default_path_in_the_full_and_candidate_graphs(self):
        expected = {("tasks", "cmd_" + n, False) for n in self.names[:3]}
        for census in (True, False):
            states = wired.status(self.plugin, census=census)
            self.assertEqual({n for n, reach in states.items() if reach == "wired" and n.startswith("tasks.")},
                             {"tasks." + n for _, n, _ in expected})
        with mock.patch.object(wired, "_scan", wraps=wired._scan) as full:
            self.assertEqual(wired.scan_full(self.plugin, candidates=expected), ([], []))
            full.assert_not_called()

    def test_deleting_the_nightly_call_removes_its_reach(self):
        build(self.plugin, {"lib/sampo/night.py": "def jobs(p): return []\n"})
        self.assertEqual(wired.status(self.plugin)["tasks.cmd_dusk"], "opt-in")
        build(self.plugin, {"hooks/sync": "#!/bin/sh\nfm aliasdusk\n"})
        self.assertEqual(wired.status(self.plugin)["tasks.cmd_dusk"], "wired")


class DeadReach(unittest.TestCase):
    """T-14738. Follow the real --dead parser, graph and formatter over a disposable plugin."""
    def setUp(self):
        from sampo import cli
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.plugin = os.path.join(tmp.name, "plugin")
        self.parser = cli._build_parser(only="wired")
        build(self.plugin, {
            "lib/sampo/cli.py": "def main(): pass\n",
            "lib/sampo/start.py": "from sampo import chain\ndef root(): return chain.middle()\n",
            "lib/sampo/chain.py": (
                "def middle(): return leaf()\n"
                "def leaf(): return 3\n"
                "def left(n): return right(n - 1) if n else 0\n"
                "def right(n): return left(n - 1) if n else 0\n")})

    def listing(self, *flags):
        args = self.parser.parse_args(["wired", *flags])
        with mock.patch.object(c, "PLUGIN_ROOT", self.plugin), contextlib.redirect_stdout(io.StringIO()) as stdout:
            args.fn(args)
        return json.loads(stdout.getvalue()) if args.json else stdout.getvalue()

    def test_dead_help_explains_unreachable_callers(self):
        with contextlib.redirect_stdout(io.StringIO()) as stdout, self.assertRaises(SystemExit) as exc:
            self.parser.parse_args(["wired", "--help"])
        self.assertEqual(exc.exception.code, 0)
        self.assertIn("dead chains and cycles", " ".join(stdout.getvalue().split()))

    def test_dead_includes_transitive_callees_and_unreachable_cycles(self):
        report = self.listing("--dead", "--json")
        self.assertEqual({r["name"]: r["callers"] for r in report["rows"]}, {
            "root": [], "middle": ["start.root"], "leaf": ["chain.middle"],
            "left": ["chain.right"], "right": ["chain.left"]})
        self.assertEqual(report["count"], 5)
        self.assertTrue(all(r["reach"] == "none" for r in report["rows"]))

    def test_module_filter_preserves_outside_callers_and_an_honest_header(self):
        text = self.listing("--module", "chain", "--dead")
        self.assertIn("4 public functions", text.splitlines()[0])
        self.assertIn("0 with no caller at all", text.splitlines()[0])
        self.assertIn("middle called only by start.root", text)
        self.assertIn("leaf called only by chain.middle", text)
        self.assertIn("left called only by chain.right", text)
        self.assertIn("right called only by chain.left", text)

    def test_an_optional_command_and_a_hook_revive_their_entire_components(self):
        build(self.plugin, {"lib/sampo/cli.py": "def main(): add('manual', lazy('sampo.start', 'root'))\n"})
        scoped = ["--module", "chain.py", "--json"]
        self.assertCountEqual([r["name"] for r in self.listing("--dead", *scoped)["rows"]], ["left", "right"])
        build(self.plugin, {"hooks/use": "#!/usr/bin/env python3\nfrom sampo import chain\nchain.left(3)\n"})
        self.assertEqual(self.listing("--dead", *scoped)["count"], 0)
        self.assertEqual({r["name"]: r["reach"] for r in self.listing(*scoped)["rows"]},
                         {"middle": "opt-in", "leaf": "opt-in"})
