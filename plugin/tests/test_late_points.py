"""Points of finished tasks that no test showed yet (of the 137 built tasks of 22 December without a commit or a test): each
test names its task and holds the one sentence the task asked for."""
# map-links: plugin/lib/sampo/bus.py, plugin/lib/sampo/board.py, plugin/lib/sampo/map.py, plugin/lib/sampo/hooks.py
import json
import os
import re
import subprocess
import sys
import types
import unittest
from unittest import mock

from helpers import LIB, PLUGIN, ForemanTestCase, read_text

from sampo import board, bus
from sampo import core as c
from sampo import map as smap


class Points(ForemanTestCase):
    def test_a_remote_box_named_like_a_path_removes_no_file(self):  # T-14964
        victim = os.path.join(c.state_dir(), "remote-x.json")
        inside = os.path.join(bus._dir(), "remote-box1.json")
        for f in (victim, inside):
            with open(f, "w") as fh:
                fh.write("{}")
        os.makedirs(os.path.join(bus._dir(), "remote-a"), exist_ok=True)  # so remote-a/../../remote-x.json would resolve
        self.assertNotEqual(self.fm("conductor", "remote", "rm", "a/../../remote-x", check=False).returncode, 0)
        self.assertTrue(os.path.exists(victim))
        self.fm("conductor", "remote", "rm", "box1")
        self.assertFalse(os.path.exists(inside), "a plain name still works")

    def test_the_board_and_the_map_open_the_same_run_cache_from_a_lane(self):  # T-14982
        self.fm("init")
        g = ["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@localhost"]
        subprocess.run([*g, "commit", "-q", "--allow-empty", "-m", "base"], check=True)
        lane = os.path.join(self.tmp, "lane")
        subprocess.run([*g, "worktree", "add", "-q", "-b", "other", lane], check=True)
        real, asked = open, []

        def opened(path, *a, **k):
            if "run-cache" in str(path):
                asked.append(str(path))
            return real(path, *a, **k)
        with mock.patch("builtins.open", opened):
            board.part_tests(types.SimpleNamespace(root=lane, dir=self.tmp))
            smap._run_cache(lane)
            smap._run_cache(self.repo)
        self.assertEqual((len(asked), len(set(asked))), (3, 1), asked)

    def test_an_edit_of_a_code_file_never_loads_the_design_module(self):  # T-15012
        code = ("import json, sys, types\nfrom sampo import hooks\n"
                "p, act = types.SimpleNamespace(root='/r', dir='/r/s'), types.SimpleNamespace(id='T-1')\n"
                "for f in ('/r/a.py', '/r/notes.txt'):\n"
                "    pl = {'tool_name': 'Edit', 'cwd': '/r', 'tool_input': {'file_path': f}}\n"
                "    assert hooks._design_note(pl, p, act) is None and hooks._readme_note(pl, p, act) is None\n"
                "print(json.dumps('sampo.design' in sys.modules))\n")
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": LIB})
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "false"), r.stderr)

    def test_every_shortened_board_line_falls_back_to_a_cut_one(self):  # T-9010: a narrow panel showed an empty line
        text = read_text(os.path.join(PLUGIN, "web", "live", "board.js"))
        calls = [m.start() for m in re.finditer(r"(?<!function )\bfitWords\(", text)]
        self.assertGreater(len(calls), 5)
        for at in calls:
            depth, i = 0, text.index("(", at)
            while True:
                depth += {"(": 1, ")": -1}.get(text[i], 0)
                i += 1
                if not depth:
                    break
            self.assertRegex(text[i:i + 9], r"^ \|\| fit\(", text[at:i])


if __name__ == "__main__":
    unittest.main()
