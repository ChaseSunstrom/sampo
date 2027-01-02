"""T-5146: docs/hands.md, the page on how a model calls cards, is routed to a model and is tagged, names what it must and
every `sampo ...` command it shows is one the CLI knows."""
import contextlib
import io
import os
import re
import shlex
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the path)
from sampo import cli, mcp, models

DOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "hands.md")
HELD = "bench --held"  # T-5145's option: named by the page, parsed only once the CLI has it


def text():
    with open(DOC, encoding="utf-8") as f:
        return f.read()


def spans(doc):
    return re.findall(r"`(sampo [^`]+)`", doc)


def parses(span):
    """True when the CLI's parser takes the command words of `span` (a placeholder word is any word)."""
    words = [w for w in shlex.split(span)[1:] if w != "--held"] if "--held" in span else shlex.split(span)[1:]
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            cli.build_parser().parse_args(words)
    except SystemExit as e:
        return e.code in (0, None)
    return True


class Names(unittest.TestCase):
    def test_every_mcp_card_tool_is_named(self):
        doc = text()
        tools = [t[0] for t in mcp.TOOLS if t[0].startswith("card_")]
        self.assertTrue(tools, "mcp lists no card tool")
        for name in tools:
            self.assertIn(f"`{name}`", doc, name)

    def test_the_card_call_and_gap_and_held_and_tag_commands_are_named(self):
        doc = text()
        for need in ("sampo card call", "sampo card gap", "exam gap", HELD, "sampo models tag"):
            self.assertIn(need, doc, need)

    def test_the_skills_are_named_with_their_folder_and_file(self):  # T-5146: a skill is a SKILL.md folder, named in the page
        doc = text()
        for need in ("## Skills", "plugin/skills", "SKILL.md", "think_words", "references/"):
            self.assertIn(need, doc, need)

    def test_every_purpose_is_named(self):
        doc = text()
        for p in models.PURPOSES:
            self.assertIn(f"`{p}`", doc, p)


class Commands(unittest.TestCase):
    def test_every_command_the_page_shows_is_known_to_the_cli(self):
        found = spans(text())
        self.assertGreaterEqual(len(found), 6)
        for span in found:
            self.assertTrue(parses(span), f"the CLI does not take: {span}")

    def test_a_made_up_command_would_be_caught(self):
        self.assertFalse(parses("sampo card frobnicate NAME"))
        self.assertFalse(parses("sampo nosuchverb"))

    def test_bench_held_is_said_to_be_missing_only_while_the_cli_lacks_it(self):
        ap = cli.build_parser()
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                ap.parse_args(["card", "bench", "--held"])
            has = True
        except SystemExit:
            has = False
        said = "not in this CLI yet" in text()
        self.assertNotEqual(has, said, "the page's caveat on bench --held must match the CLI")


if __name__ == "__main__":
    unittest.main()
