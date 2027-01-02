"""T-3798: a capability miss whose probe was the point (a command that looked for a module in a sibling project's venv)
closes when the pairing command that passed proves the module in an environment of its own: it imports the module (a
venv's python) or installs it. fix_paired alone only counts while the module is importable in Sampo's own python3."""
# map-links: plugin/lib/sampo/train.py
import os
import subprocess
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase
from test_lane_accept_audit import AuditCase

from sampo import core as c
from sampo import lanes, train
from sampo import miss as smiss


class MissProbe(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Use zzprobe", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus")
        self.p = c.find_project(self.repo)
        self.tid = c.load_briefs(self.p)[-1].id

    def pair(self, passed, name="zzprobemod"):
        probe = "ls ../other/.venv/lib/python3/site-packages/" + name
        c.log_event(self.p, "capability_miss", task=self.tid, session="s1",
                    data={"name": name, "kind": "module", "cmd": probe})
        time.sleep(1.05)  # a pairing counts only strictly later than the miss
        c.log_event(self.p, "fix_paired", task=self.tid, session="s1", data={"failed": probe, "cmd": passed})
        return [m["name"] for m in smiss.open_misses(self.p, c.find_brief(self.p, self.tid))]

    def test_fix_paired_probe_a_venv_import_closes_a_module_miss_sampo_python_lacks(self):
        self.assertEqual(self.pair("./.venv/bin/python -c 'import zzprobemod'"), [])

    def test_fix_paired_probe_an_install_into_a_venv_closes_it(self):
        self.assertEqual(self.pair("python3 -m venv .venv && .venv/bin/pip install -q zzprobemod"), [])

    def test_fix_paired_probe_a_command_that_never_imports_or_installs_the_module_closes_nothing(self):
        self.assertEqual(self.pair("python3 tools/zzprobemod.py --x"), ["zzprobemod"])
        self.assertEqual(self.pair("grep zzprobemod requirements.txt"), ["zzprobemod"])
        self.assertEqual(self.pair("echo import zzprobemod_other"), ["zzprobemod"])


class AcceptDetour(AuditCase):
    """T-15847: T-14199's lane was refused for a module its builder tried once (python3 -c 'import numpy') and never used."""
    AUDIT = ("--audit", "intent", "read the diff", "no findings")

    def tried(self, name="zzprobemod"):
        c.log_event(self.p, "capability_miss", task=self.tid, session="s1",
                    data={"name": name, "kind": "module", "cmd": f"python3 -c 'import {name}'"})

    def open(self):
        return [m["name"] for m in smiss.open_misses(self.p, c.find_brief(self.p, self.tid))]

    def resolved(self):
        return [e["data"] for e in c.ledger_tail(self.p, 400) if e["event"] == "miss_resolved"]

    def test_a_tool_no_check_and_no_line_of_the_lane_names_is_set_aside(self):
        self.tried()
        b = c.find_brief(self.p, self.tid)
        self.assertNotIn("capability miss", "\n".join(train._close_refusals(self.p, b, b.meta["lane"])))
        self.assertEqual((self.open(), self.resolved()), (["zzprobemod"], []), "a preflight writes nothing")
        code, text = self.accept(*self.AUDIT)
        self.assertEqual(code, 0, text)
        self.assertIn("tried and not needed, set aside: zzprobemod", text)
        self.assertEqual(self.open(), [])
        self.assertIn("no criterion's verify", self.resolved()[0]["why"])
        self.adds("f1.txt", b"import zzprobemod\n")  # a later round that needs it is asked again
        code, text = self.accept(*self.AUDIT)
        self.assertNotEqual(code, 0, text)
        self.assertIn("capability miss: `zzprobemod`", text)
        self.assertEqual(self.open(), ["zzprobemod"])

    def test_an_accept_that_queues_nothing_sets_nothing_aside(self):
        self.tried()
        with mock.patch.object(lanes, "awaiting_merge", return_value=[]):
            code, text = self.accept(*self.AUDIT)
        self.assertIn("not queued", text)
        self.assertEqual((self.open(), self.resolved()), (["zzprobemod"], []))

    def test_a_run_that_does_not_name_the_tool_still_refuses(self):  # it needs the tool: a script of a criterion, say
        c.log_event(self.p, "capability_miss", task=self.tid, session="s1",
                    data={"name": "zzprobemod", "kind": "command", "cmd": "FOO=1 make test 2>&1 | tail -3"})
        self.refused()

    def test_a_line_in_a_file_git_calls_binary_still_refuses(self):
        self.tried()
        self.adds("f1.txt", b"\x00\xff\nimport zzprobemod\n")
        self.refused()

    def test_a_dotted_module_is_named_by_its_package(self):
        self.tried("zzprobemod.sub")
        self.adds("f1.txt", b"from zzprobemod import sub\n")
        self.refused("zzprobemod.sub")

    def test_a_tool_a_criterion_names_still_refuses(self):
        self.tried()
        b = c.find_brief(self.p, self.tid)
        b.add_ac("it works", "true zzprobemod")
        c.save_brief(self.p, b)
        self.refused()

    def test_a_tool_a_line_of_the_lane_names_still_refuses(self):  # a test that skips without it would pass
        self.tried()
        self.adds("f1.txt", b"import zzprobemod\n")
        subprocess.run(["git", "-C", self.repo, "config", "color.ui", "always"], check=True)  # a coloured diff hid every line
        self.refused()

    def test_a_change_git_cannot_read_rules_nothing_out(self):
        self.tried()
        with mock.patch.object(train, "_lane_texts", return_value=None):
            self.refused()

    def adds(self, name, text):
        lane = c.find_brief(self.p, self.tid).meta["lane"]
        with open(os.path.join(lane, name), "ab") as f:
            f.write(text)
        subprocess.run(["git", "-C", lane, "commit", "-qam", "uses it"], check=True)

    def refused(self, name="zzprobemod"):
        code, text = self.accept(*self.AUDIT)
        self.assertNotEqual(code, 0, text)
        self.assertIn(f"capability miss: `{name}`", text)
        self.assertEqual((self.open(), self.resolved(), self.audits()), ([name], [], []))


if __name__ == "__main__":
    unittest.main()
