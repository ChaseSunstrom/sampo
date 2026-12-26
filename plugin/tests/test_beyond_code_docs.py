"""T-10551: docs/beyond-code.md and the kinds registry say the same thing: the page names every kind with its tag, its
outward flag, its policy, its done-when and its lens; it names the settings the registry reads; and each example command
in it starts with a verb the CLI has."""
import argparse
import os
import re
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo import cli
from sampo import kinds

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "beyond-code.md")


def verbs():
    root = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    return set(root.choices)


class BeyondCodeDocs(unittest.TestCase):
    def setUp(self):
        with open(DOC, encoding="utf-8") as f:
            self.text = f.read()

    def row(self, kind):
        rows = [ln for ln in self.text.splitlines() if ln.startswith(f"| {kind} |")]
        self.assertEqual(len(rows), 1, f"docs/beyond-code.md has no single table row for {kind}")
        return [x.strip() for x in rows[0].strip("|").split("|")]

    def test_the_table_has_one_row_per_kind_and_each_says_what_the_registry_says(self):
        for name, k in kinds.KINDS.items():
            cells = self.row(name)
            self.assertEqual(cells[1], f"`{k.tag}:`", name)
            self.assertEqual(cells[2], "yes" if k.outward else "no", name)
            self.assertEqual(cells[3], k.policy, name)
            self.assertEqual(cells[4], k.done_when, name)
            self.assertEqual(cells[5], k.lens, name)

    def test_the_table_names_no_kind_the_registry_does_not_hold(self):
        named = {ln.split("|")[1].strip() for ln in self.text.splitlines() if re.match(r"\| [A-Z]+ \|", ln)}
        self.assertEqual(named, set(kinds.KINDS))

    def test_each_kind_has_a_worked_example_naming_its_tag(self):
        for k in kinds.KINDS.values():
            self.assertRegex(self.text, rf'sampo (intake|capture) "{k.tag}: ', f"no worked example for {k.tag}")

    def test_the_code_kinds_the_page_calls_always_auto_are_the_registrys(self):
        self.assertIn(", ".join(kinds.CODE[:-1]) + ", " + kinds.CODE[-1], self.text)
        for kind in kinds.CODE:
            self.assertEqual(kinds.policy(kind), "auto")

    def test_the_page_names_the_settings_the_registry_reads(self):
        for setting in ("policy", "kind_policy"):
            self.assertIn(f"`{setting}`", self.text)
        self.assertEqual(kinds.policy("MESSAGE", {"kind_policy": {"MESSAGE": "auto"}}), "auto")
        self.assertEqual(kinds.policy("OPS", {"policy": "auto"}), "auto")
        self.assertEqual(kinds.policy("NOSUCH"), "ask")

    def test_the_page_names_the_verbs_that_read_the_kinds_and_drops_the_stale_line(self):  # T-10551
        for verb in ("sampo work history", "sampo orders", "sampo orders test N", "sampo connect outbox"):
            self.assertIn(f"`{verb}`", self.text, verb)
        self.assertNotIn("No gate reads the policy", self.text)
        self.assertIn("asks whatever these settings say", self.text)

    def test_the_page_says_what_a_standing_order_gives_the_task_it_files(self):  # T-10551: it is not a copy of the policy
        from types import SimpleNamespace
        from unittest import mock
        from sampo import orders
        drafts = []
        for kind, k in kinds.KINDS.items():
            b = SimpleNamespace(type=kind, meta={})
            with mock.patch.object(kinds, "fill"), mock.patch.object(orders.c, "save_brief"):
                orders._seed(None, b)
            if b.meta:
                self.assertEqual(b.meta, {"policy": "ask", "draft": True}, kind)
                drafts.append(kind)
        self.assertIn(f"a standing order marks each {' or '.join(drafts)} task it files as a draft that asks", self.text)
        self.assertNotIn("copy it into each task", self.text)

    def test_each_example_command_starts_with_a_verb_the_cli_has(self):
        block, lines = False, []
        for ln in self.text.splitlines():
            if ln.startswith("```"):
                block = not block
            elif block and ln.strip():
                lines.append(ln.strip())
        self.assertGreaterEqual(len(lines), len(kinds.KINDS))
        known = verbs()
        for ln in lines:
            self.assertTrue(ln.startswith("sampo "), ln)
            self.assertIn(ln.split()[1], known, f"`{ln}` starts with a verb the CLI does not have")


if __name__ == "__main__":
    unittest.main()
