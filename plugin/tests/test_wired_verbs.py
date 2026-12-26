"""T-5236 (a child of T-4322, on T-5016's `sampo wired`): a verb no default path names is a row. The verbs are the top-level
add(name, ...) calls in plugin/lib/sampo/cli.py; a verb is named when `sampo VERB` or `fm VERB` (or one of its aliases)
appears in a plugin hook, a rule, a skill, an agent, a command, a monitor, a macro, a pane mod hook (mods/*/hooks) or code a
verb reaches. Text only in MASTER.md, docs/ or a --help string does not name it. A static scan: nothing runs, no network."""
import os
import re
import tempfile
import unittest

from helpers import SampoTestCase  # noqa: F401  (puts plugin/lib on sys.path, as test_wired does)

from sampo import core as c
from sampo import wired

CLI = (
    "def lazy(module, func):\n"                                              # 1
    "    return None\n"                                                     # 2
    "\n"                                                                    # 3
    "def add(name, fn, *, tier, **kw):\n"                                   # 4
    "    return None\n"                                                     # 5
    "\n"                                                                    # 6
    "def main(argv=None):\n"                                                # 7
    "    add('rulever', None, tier=('T', 1))\n"                             # 8
    "    add('hookverb', None, tier=('T', 1))\n"                            # 9
    "    add('modverb', None, tier=('T', 1))\n"                             # 10
    "    add('codeverb', lazy('sampo.feat', 'cmd_x'), tier=('T', 1))\n"     # 11
    "    add('aliasverb', None, tier=('T', 1), aliases=('av',))\n"          # 12
    "    add('skillverb', None, tier=('T', 1))\n"                           # 13
    "    add('agentverb', None, tier=('T', 1))\n"                           # 14
    "    add('cmdverb', None, tier=('T', 1))\n"                             # 15
    "    add('monitorverb', None, tier=('T', 1))\n"                         # 16
    "    add('macroverb', None, tier=('T', 1))\n"                           # 17
    "    add('masterverb', None, tier=('T', 1))\n"                          # 18
    "    add('docverb', None, tier=('T', 1))\n"                             # 19
    "    add('helpverb', None, tier=('T', 1), help='sampo helpnamed does it')\n"  # 20
    "    add('helpnamed', None, tier=('T', 1))\n"                           # 21
    "    add('deadverb', None, tier=('T', 1))\n"                            # 22
    "    add('plainverb', None, tier=('T', 1))\n"                           # 23
    "    add('prefixverb', None, tier=('T', 1))\n"                          # 24
    "    add('bareverb', None, tier=('T', 1))\n"                            # 25
    "    add('consthelpverb', None, tier=('T', 1))\n"                       # 26
    "\n"
    "START_HERE = 'sampo consthelpverb does it'\n"                          # help text bound to a module constant
)

FILES = {
    "plugin/lib/sampo/cli.py": CLI,
    "plugin/lib/sampo/feat.py": (
        "def cmd_x(args):\n"
        "    from sampo import cli  # reaches cli's module body, where START_HERE sits (T-5236)\n"
        "    return 'run sampo codeverb ran'\n"
        "\n"
        "def unused():\n"
        "    return 'sampo deadverb'\n"
    ),
    "plugin/bin/sampo": "#!/usr/bin/env python3\nfrom sampo import cli\ncli.main()\n",
    "plugin/rules/sampo.md": "Run sampo rulever first. Use fm av to reset. The plainverb word is prose. Also sampo prefixverbs.\n",
    "plugin/hooks/hooks.json": '{"command": "sampo hookverb"}\n',
    "plugin/skills/x/SKILL.md": "Call sampo skillverb.\n",
    "plugin/agents/a.md": "Ask with fm agentverb.\n",
    "plugin/commands/c.md": "Run sampo cmdverb.\n",
    "plugin/monitors/monitors.json": '[{"command": "fm monitorverb"}]\n',
    "plugin/macros/m.json": '{"steps": ["sampo macroverb"]}\n',
    "mods/x/hooks/a.ts": "const cmd = 'fm modverb';\n",
    "MASTER.md": "sampo masterverb and sampo helpverb\n",
    "docs/x.md": "sampo docverb\n",
}


def build(root, files):
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)


class WiredVerbs(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = os.path.realpath(self._tmp.name)
        self.plugin = os.path.join(self.root, "plugin")
        build(self.root, FILES)

    def rows(self):
        return wired.scan(self.plugin)

    def verbs(self):
        return {r["name"]: r for r in self.rows() if r["kind"] == "verb"}

    def test_a_verb_named_by_a_hook_or_mod_is_not_a_row(self):
        got = self.verbs()
        self.assertIn("bareverb", got)  # the control: a verb nothing names is a row, so the checks below can fail
        for named in ("hookverb", "modverb", "monitorverb"):
            self.assertNotIn(named, got, f"{named} is named by a default path")

    def test_a_verb_named_only_by_a_prompt_line_is_an_opt_in_row(self):
        # T-12261: a rule, skill, agent, command or macro is a prompt a model may follow, so the verb is opt-in, not wired
        got = self.verbs()
        for named in ("rulever", "aliasverb", "skillverb", "agentverb", "cmdverb", "macroverb"):
            self.assertIn(named, got, f"{named} is named only by a prompt line")
            self.assertEqual(got[named]["reach"], "opt-in", named)

    def test_a_verb_named_only_by_code_that_no_default_path_reaches_is_a_row(self):
        # codeverb's own cmd_x names it, and only codeverb's lazy pair reaches cmd_x: no default path names it
        got = self.verbs()
        self.assertEqual(got["codeverb"]["reach"], "none")

    def test_a_verb_named_only_in_master_docs_help_text_or_unreached_code_is_a_row(self):
        got = self.verbs()
        for row in ("masterverb", "docverb", "helpverb", "helpnamed", "deadverb"):
            self.assertIn(row, got, f"{row} is named only by text that does not count")

    def test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row(self):
        got = self.verbs()
        self.assertIn("bareverb", got)
        self.assertIn("consthelpverb", got, "START_HERE is help text, not a path that runs the verb")

    def test_a_bare_word_or_a_longer_word_does_not_name_a_verb(self):
        got = self.verbs()
        self.assertIn("plainverb", got)     # "The plainverb word" has no sampo or fm before it
        self.assertIn("prefixverb", got)    # "sampo prefixverbs" names another word
        self.assertIn("bareverb", got)      # named by nothing at all

    def test_a_verb_row_is_its_add_call_line_with_no_callers(self):
        r = self.verbs()["helpverb"]
        self.assertEqual(r["file"], "plugin/lib/sampo/cli.py")
        self.assertEqual(r["line"], CLI.split("\n").index("    add('helpverb', None, tier=('T', 1), help='sampo helpnamed does it')") + 1)
        self.assertEqual(r["callers"], [])
        self.assertEqual(r["module"], "cli")

    def test_a_verb_row_keeps_the_function_rows_as_they_were(self):
        got = {(r["module"], r["name"]): r for r in self.rows() if r["kind"] != "verb"}
        self.assertIn(("feat", "unused"), got)
        self.assertEqual(got[("feat", "cmd_x")]["reach"], "opt-in")  # reached only by codeverb, which no default path runs

    def test_only_an_unambiguous_registered_handler_can_share_a_capture(self):
        def matching():
            return next(r for r in self.rows() if r["module"] == "feat" and r["name"] == "cmd_x")

        self.assertEqual(matching().get("registered_verb"), "codeverb")
        shared = CLI.replace("    add('bareverb'", "    add('second', lazy('sampo.feat', 'cmd_x'))\n    add('bareverb'")
        build(self.root, {"plugin/lib/sampo/cli.py": shared})
        self.assertNotIn("registered_verb", matching())
        build(self.root, {"plugin/lib/sampo/cli.py": CLI.replace("lazy('sampo.feat'", "dynamic('sampo.feat'")})
        self.assertNotIn("registered_verb", matching())

    def test_the_plain_listing_names_each_verb_row_and_the_header_counts_them(self):
        rows = self.rows()
        text = wired.render(rows)
        self.assertIn("plugin/lib/sampo/cli.py:20 helpverb", text)
        self.assertIn("rulever (verb) no default path names it, a prompt line does", text)
        self.assertNotIn("hookverb", text)
        self.assertIn("verb", text.splitlines()[0])

    def test_the_real_tree_verb_rows_are_add_calls_in_cli_and_a_named_verb_is_not_one(self):
        verbs = [r for r in wired.scan(c.PLUGIN_ROOT) if r["kind"] == "verb"]
        with open(os.path.join(c.PLUGIN_ROOT, "lib", "sampo", "cli.py"), encoding="utf-8") as source:
            cli_lines = source.read().split("\n")
        self.assertGreater(len(verbs), 0)
        for r in verbs[:40]:
            self.assertEqual(r["file"], "plugin/lib/sampo/cli.py")
            self.assertRegex(cli_lines[r["line"] - 1], r"add\(\s*['\"]" + re.escape(r["name"]) + r"['\"]")
        self.assertNotIn("task", {r["name"] for r in verbs})  # plugin/rules/sampo.md names `sampo task new`


if __name__ == "__main__":
    unittest.main()
