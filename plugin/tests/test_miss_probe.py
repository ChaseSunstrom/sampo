"""T-3798: a capability miss whose probe was the point (a command that looked for a module in a sibling project's venv)
closes when the pairing command that passed proves the module in an environment of its own: it imports the module (a
venv's python) or installs it. fix_paired alone only counts while the module is importable in Sampo's own python3."""
import time
import unittest

from helpers import ForemanTestCase

from sampo import core as c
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


if __name__ == "__main__":
    unittest.main()
