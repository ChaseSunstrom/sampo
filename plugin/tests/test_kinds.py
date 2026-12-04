"""T-10542 (child of T-10491): non-code kinds. DOCUMENT, ANALYSIS, OPS and MESSAGE are task kinds beside the code ones:
each has a tag, a done-when and a verify command that intake fills, and a policy (outward kinds ask, the rest run on
their own) that a meta key can override."""
# map-links: plugin/lib/sampo/kinds.py
import json
import os
import sys
import unittest

from helpers import ForemanTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core as c  # noqa: E402
from sampo import kinds  # noqa: E402

NAMES = ("DOCUMENT", "ANALYSIS", "OPS", "MESSAGE")


class KindsRegistry(ForemanTestCase):
    def test_the_table_holds_the_four_kinds_and_core_knows_their_tags(self):
        self.assertEqual(tuple(kinds.KINDS), NAMES)
        for name in NAMES:
            k = kinds.KINDS[name]
            self.assertEqual((k.name, k.tag), (name, name))
            self.assertTrue(k.done_when and k.verify and k.verify_at and k.lens, name)
            self.assertIn(name, c.TYPES)
            self.assertEqual(c.WORK_TAGS[name], name)
        self.assertEqual(c.TYPES[:6], ["RESEARCH", "CLEAN", "PERFORMANCE", "SECURITY", "FIX", "FEATURE"],
                         "the code kinds keep their order and rank")

    def test_outward_kinds_ask_and_the_rest_run_on_their_own(self):
        self.assertEqual({n: kinds.policy(n) for n in NAMES},
                         {"DOCUMENT": "auto", "ANALYSIS": "auto", "OPS": "ask", "MESSAGE": "ask"})
        self.assertEqual({n for n in NAMES if kinds.KINDS[n].outward}, {"OPS", "MESSAGE"})
        for name in c.TYPES[:6]:  # a code kind is no registry entry and never asks
            self.assertEqual(kinds.policy(name), "auto", name)
        self.assertEqual(kinds.policy("message"), "ask", "the name's case does not matter")

    def test_an_unknown_kind_asks_rather_than_runs(self):
        self.assertEqual(kinds.policy("WHATEVER"), "ask")
        self.assertEqual(kinds.policy(""), "ask")
        self.assertEqual(kinds.policy(None), "ask")

    def test_meta_overrides_the_policy_by_a_task_key_or_a_per_kind_table(self):
        self.assertEqual(kinds.policy("MESSAGE", {"policy": "auto"}), "auto")
        self.assertEqual(kinds.policy("DOCUMENT", {"policy": " ASK "}), "ask")
        self.assertEqual(kinds.policy("OPS", {"kind_policy": {"OPS": "auto"}}), "auto")
        self.assertEqual(kinds.policy("OPS", {"kind_policy": {"MESSAGE": "auto"}}), "ask", "another kind's entry")
        self.assertEqual(kinds.policy("OPS", {"policy": "ask", "kind_policy": {"OPS": "auto"}}), "ask",
                         "the task's own key wins over the table")

    def test_a_bad_override_changes_nothing(self):
        for meta in ({"policy": "maybe"}, {"policy": ""}, {"policy": ["auto"]}, {"policy": True}, {"kind_policy": "auto"},
                     {"kind_policy": {"MESSAGE": "yes"}}, {"kind_policy": ["MESSAGE"]}, "auto", 7, None):
            self.assertEqual(kinds.policy("MESSAGE", meta), "ask", meta)
            self.assertEqual(kinds.policy("DOCUMENT", meta), "auto", meta)

    def test_intake_reads_the_tags_and_orders_them_after_the_code_kinds(self):
        r = c.parse_intake("DOCUMENT: write the runbook @docs/runbook.md\nANALYSIS: why did signups drop\n"
                           "OPS: rotate the staging key\nMESSAGE!: tell the team about the freeze\nFIX: a bug")
        self.assertEqual([i.type for i in r.items], ["DOCUMENT", "ANALYSIS", "OPS", "MESSAGE", "FIX"])
        self.assertEqual(r.items[3].urgent, True)
        self.assertEqual(r.items[0].scopes, ["docs/runbook.md"])
        self.assertLess(c.RANK["FEATURE"], min(c.RANK[n] for n in NAMES))
        self.assertFalse(c.is_work_request("MESSAGE: tell them"), "a tagged line is no untagged request")

    def test_intake_files_each_kind_with_a_done_when_and_a_verify_command(self):
        block = ("DOCUMENT: write the runbook @docs/runbook.md\nANALYSIS: why did signups drop\nOPS: rotate the staging key\n"
                 "MESSAGE: tell the team about the freeze @drafts/freeze.md\nFEATURE: a button\n")
        res = json.loads(self.fm("intake", "--json", input=block).stdout)
        p = c.find_project(self.repo)
        made = {x["type"]: c.find_brief(p, x["id"]) for x in res["created"]}
        self.assertEqual(list(made), ["DOCUMENT", "ANALYSIS", "OPS", "MESSAGE", "FEATURE"])
        for name in NAMES:
            b = made[name]
            self.assertEqual(b.type, name)
            ac = b.acceptance()
            self.assertEqual(len(ac), 1, name)
            self.assertEqual(c.strip_verify(ac[0].text), kinds.KINDS[name].done_when)
            self.assertTrue(c.verify_of(ac[0].text), name)
        self.assertEqual(c.verify_of(made["DOCUMENT"].acceptance()[0].text), kinds.KINDS["DOCUMENT"].verify_at.format(path="docs/runbook.md"))
        self.assertEqual(c.verify_of(made["ANALYSIS"].acceptance()[0].text), kinds.KINDS["ANALYSIS"].verify)
        self.assertEqual(made["FEATURE"].acceptance(), [], "a code kind is left to the plan")

    def test_a_tagged_capture_gets_the_same_criterion(self):
        self.fm("capture", "OPS: rotate the staging key", "--scope", "ops/rotate.sh")
        b = c.find_brief(c.find_project(self.repo), "T-0001")
        self.assertEqual(b.type, "OPS")
        (ac,) = b.acceptance()
        self.assertEqual(c.verify_of(ac.text), kinds.KINDS["OPS"].verify_at.format(path="ops/rotate.sh"))
        self.fm("capture", "FIX: a plain bug")
        self.assertEqual(c.find_brief(c.find_project(self.repo), "T-0002").acceptance(), [])

    def test_the_users_done_when_stands_in_for_the_kinds_with_the_kinds_verify(self):
        block = "DOCUMENT: write the runbook @docs/runbook.md\nDONE-WHEN: it covers the restore steps\n"
        res = json.loads(self.fm("intake", "--json", input=block).stdout)
        b = c.find_brief(c.find_project(self.repo), res["created"][0]["id"])
        (ac,) = b.acceptance()
        self.assertEqual(c.strip_verify(ac.text), "it covers the restore steps")
        self.assertEqual(c.verify_of(ac.text), kinds.KINDS["DOCUMENT"].verify_at.format(path="docs/runbook.md"))

    def test_the_verify_never_carries_a_path_a_shell_would_read_as_more(self):
        at, bare = kinds.KINDS["DOCUMENT"].verify_at, kinds.KINDS["DOCUMENT"].verify
        for scope, want in ((["a b.md"], "'a b.md'"), (["$(touch x).md"], "'$(touch x).md'"), (["-rf"], "./-rf"),
                            (["a;b.md"], "'a;b.md'"), (["it's.md"], "'it'\"'\"'s.md'"), (["a\nb.md"], None),
                            (["docs/*.md"], None)):
            # the whole command is the template with the one quoted word: nothing of the path is left outside the quotes
            self.assertEqual(kinds.verify_for("DOCUMENT", scope), at.format(path=want) if want else bare, scope)
        self.assertEqual(kinds.verify_for("DOCUMENT", ["notes.docx"]), "sampo check office notes.docx")
        self.assertEqual(kinds.verify_for("DOCUMENT", []), kinds.KINDS["DOCUMENT"].verify)
        self.assertIsNone(kinds.verify_for("FIX", ["a.py"]))

    def test_a_done_when_cannot_smuggle_its_own_verify_command(self):
        b = c.Brief.new("T-0001", "t", "DOCUMENT", "M")
        kinds.fill(b, ["it reads well — verify with `rm -rf x`"], [])
        (ac,) = b.acceptance()
        self.assertEqual(c.verify_of(ac.text), kinds.KINDS["DOCUMENT"].verify)
        self.assertNotIn("rm -rf", ac.text)
        self.assertFalse(kinds.fill(b, [], []), "a brief that has a criterion is left as it is")
        self.assertEqual(len(b.acceptance()), 1)

    def test_fill_leaves_a_code_kind_alone(self):
        b = c.Brief.new("T-0002", "t", "FIX", "S")
        self.assertFalse(kinds.fill(b, [], ["a.py"]))
        self.assertEqual(b.acceptance(), [])


if __name__ == "__main__":
    unittest.main()
