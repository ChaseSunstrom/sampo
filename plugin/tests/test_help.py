"""T-0094: fm help lists every command once, in tiers (the everyday ones first); fm alone prints it."""
import argparse
import re
import os
import sys
import unittest

from helpers import ForemanTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))


class Help(ForemanTestCase):
    def test_every_command_once_in_tiers_everyday_first(self):
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        out = self.fm("help").stdout
        tiers = out.split("\nSampo names")[0]  # T-2775: the Sampo-names block lists aliases, not commands
        lines = [ln.split()[0] for ln in tiers.splitlines() if ln.startswith("  ")]
        self.assertEqual(sorted(lines), sorted(sub.choices), "every command, each once (a new one needs a tier)")
        self.assertTrue(out.startswith("Every task"), out[:80])
        self.assertLess(out.index("  next "), out.index("  sentinel "))
        self.assertEqual(self.fm().stdout, out, "fm alone prints it")

    # the registration checks (tiers, one position each) live in test_cli.HelpRegistrations (T-1776)

    def test_a_verb_added_to_the_registration_tuple_shows_in_help(self):  # T-5756: added in the tuple, not in the body
        from unittest import mock
        from sampo import cli

        def _reg_probe(add):
            add("zzprobe", cli.cmd_help, tier=("Every task", 999), help="a probe verb")
        with mock.patch.object(cli, "_REGISTRATIONS", cli._REGISTRATIONS + (_reg_probe,)), \
                mock.patch.object(cli, "HELP_TIERS", []):
            sub = next(a for a in cli._build_parser()._actions if isinstance(a, argparse._SubParsersAction))
            listed = [n for _, names in cli.HELP_TIERS for n in names.split()]
        self.assertIn("zzprobe", sub.choices)
        self.assertIn("zzprobe", listed)

    def test_help_text_carries_no_ticket_ids(self):
        # T-0873 (round 4): "(T-0594)" in help reads as noise to anyone who isn't Foreman's maintainer
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        texts = {"fm help --all": self.fm("help", "--all").stdout, "fm --help": self.fm("--help").stdout}
        texts.update({f"fm {name} -h": p.format_help() for name, p in sub.choices.items()})
        leaks = {where: re.findall(r"\bT-\d{3,4}\b", t) for where, t in texts.items() if re.search(r"\bT-\d{3,4}\b", t)}
        self.assertEqual(leaks, {})

    def test_pr_checks_and_lane_max_help_show_their_effects(self):
        pr = " ".join(self.fm("pr", "--help").stdout.split())
        self.assertIn("threads / train / checks", pr)
        self.assertIn("sampo pr checks files a FIX per red check", pr)
        lane = " ".join(self.fm("lane", "max", "--help").stdout.split())
        self.assertIn("auto for 16", lane)
        self.assertIn("Bare max shows the mode", lane)

    def test_local_review_threshold_is_plain_help_text(self):
        help_text = self.fm("localruns", "--help").stdout
        self.assertIn("85% agreement", " ".join(help_text.split()))
        self.assertNotIn("object at 0x", help_text)

    def test_parser_builds_skip_argparse_translation_lookups_and_help_reads_the_same(self):
        # T-3677: with no catalog, each argparse message cost a gettext find() for nothing (~17 ms a full build);
        # the build binds it to identity, so every command's help must read byte for byte as before
        import gettext
        from unittest import mock
        from sampo import cli

        def helps(ap, name="fm"):
            out = {name: ap.format_help()}
            for a in ap._actions:
                if isinstance(a, argparse._SubParsersAction):
                    for sub, p in a.choices.items():
                        out.update(helps(p, f"{name} {sub}"))
            return out

        with mock.patch.object(gettext, "translation", wraps=gettext.translation) as looked:
            raw = helps(cli._build_parser())  # the land flags come with _build_parser itself (T-6801, T-10773, T-11672)
            self.assertTrue(looked.called, "the unbound build looks a catalog up per message")
            looked.reset_mock()
            with mock.patch.object(cli, "_PARSER", None), mock.patch.dict(cli._PARTS, clear=True):
                built = cli.build_parser()
                cli._parser_for(["task", "new", "x"])
                self.assertEqual(looked.call_count, 0, "no lookup while building")
                self.assertEqual(helps(built), raw)
        self.assertIs(argparse._, gettext.gettext, "restored after the build")
        self.assertGreater(len(raw), 200, "every command and subcommand compared")

    def test_a_catalog_keeps_argparse_translating(self):
        import gettext
        from unittest import mock
        from sampo import cli
        bound = lambda: (argparse._, argparse.ngettext)  # noqa: E731
        plain = cli._untranslated(bound)
        self.assertEqual((plain[0]("x"), plain[1]("a", "as", 1), plain[1]("a", "as", 2)), ("x", "a", "as"))
        with mock.patch.object(gettext, "find", return_value="/x/messages.mo"):
            self.assertEqual(cli._untranslated(bound), (gettext.gettext, gettext.ngettext), "a catalog: translated")
        self.assertEqual(bound(), (gettext.gettext, gettext.ngettext), "restored")
        with self.assertRaises(ZeroDivisionError):
            cli._untranslated(lambda: 1 / 0)
        self.assertEqual(bound(), (gettext.gettext, gettext.ngettext), "restored after a failed build")

    def test_a_command_name_prints_its_help(self):  # T-1909: "task" is a stop word, so fm help task was refused
        self.assertIn("drop a task, with why", self.fm("help", "task").stdout)  # T-1913: 3.12's usage line differs
        self.assertIn("--done-in ID", self.fm("help", "task", "drop").stdout)
        self.assertNotIn("usage:", self.fm("help", "notify", "me", "when", "done").stdout, "words past a name: a question")

    def test_status_is_state(self):
        # T-0393: "status" is the word the rules and /sampo:status use; `fm status` was an invalid choice
        self.fm("init")
        self.fm("capture", "something")  # T-0847: an empty project's status is one line on how to start
        p = self.fm("status", check=False)
        self.assertEqual(p.returncode, 0, p.stderr[-300:])
        stamp = lambda t: re.sub(r"_Generated \S+", "", t)  # noqa: E731 — the two calls may straddle a second
        self.assertEqual(stamp(p.stdout), stamp(self.fm("state").stdout))


class CurrentNameAndByEffortHelp(unittest.TestCase):
    """T-14075: the user-facing strings of the files this batch names say `sampo code`, not `fm code`, and the
    --by-effort help names what its report shows. core.py's friction label keeps "fm code": it is a stored area name."""

    FILES = ("cli.py", "core.py", "design.py", "doctor.py", "extras.py")
    ALLOWED = {("core.py", "fm code")}

    def test_by_effort_help_names_the_classes_and_the_confound_note(self):
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        helps = [a.help for sp in sub.choices.values() for a in sp._actions if "--by-effort" in a.option_strings]
        self.assertEqual(len(helps), 1, helps)
        self.assertIn("the classes each effort ran", helps[0])
        self.assertIn("confounded", helps[0])

    def test_connector_texts_name_only_flags_connect_add_takes(self):  # T-13099: they told people to use --config
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo", "connectors")
        texts = {}
        for f in os.listdir(folder):
            if f.endswith(".py"):
                with open(os.path.join(folder, f), encoding="utf-8") as fh:
                    texts[f] = " ".join(fh.read().split())
        flags = set(re.findall(r'add_argument\("(--[a-z]+)"', texts["cmd.py"]))
        self.assertIn("--set", flags)
        named = {(f, flag) for f, t in texts.items() for said in re.findall(r"sampo connect add ([^`(]{0,90})", t)
                 for flag in re.findall(r"--[a-z]+", said)}
        self.assertIn(("outbox.py", "--set"), named)
        self.assertEqual({x for x in named if x[1] not in flags}, set())

    def test_the_sandbox_texts_name_the_verb_as_it_is(self):  # T-13693
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        with open(os.path.join(lib, "serve.py"), encoding="utf-8") as fh:
            self.assertNotIn("fm sandbox", fh.read())

    def test_no_old_command_name_in_the_string_literals(self):
        import ast
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        hits = []
        for f in self.FILES:
            with open(os.path.join(lib, f), encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            docs = {id(n.body[0].value) for n in ast.walk(tree)
                    if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                    and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
            for n in ast.walk(tree):
                if (isinstance(n, ast.Constant) and isinstance(n.value, str) and "fm code" in n.value
                        and id(n) not in docs and (f, n.value) not in self.ALLOWED):
                    hits.append(f"{f}:{n.lineno}: {n.value[:70]!r}")
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
