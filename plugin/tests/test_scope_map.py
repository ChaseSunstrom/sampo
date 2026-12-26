"""T-7602: the repo map's file links are read only when the caller's own worktree is at the HEAD the map was stamped with.
Lanes share the project folder, so the map's recorded root can sit at the map's HEAD while a lane's worktree is at
another commit: that lane must not use the map's links (the map is of the commit its worktree isn't at)."""
# map-links: plugin/lib/sampo/core.py
import json
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import map as smap


class ScopeMap(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.head = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True,
                                   text=True).stdout.strip()
        self.d = os.path.join(self.tmp, "proj")
        os.makedirs(os.path.join(self.d, "tasks"))
        with open(os.path.join(self.d, "map.json"), "w") as f:  # the map of the repo, stamped with the repo's HEAD
            json.dump({"version": smap.VERSION, "head": self.head, "root": self.repo,
                       "tests": {"plugin/tests/test_hooks.py": ["plugin/lib/sampo/hooks.py"]}}, f)
        self.b = c.Brief({"scope": ["plugin/lib/sampo/hooks.py"]}, [], "", [],
                         os.path.join(self.d, "tasks", "T-1.md"))

    def worktree(self, name, head):
        root = os.path.join(self.tmp, name)
        os.makedirs(os.path.join(root, ".git"))
        with open(os.path.join(root, ".git", "HEAD"), "w") as f:
            f.write(head + "\n")
        os.makedirs(os.path.join(root, "plugin", "lib"))
        return root

    def linked_from(self, cwd):
        with mock.patch("sampo.core._caller_dir", return_value=cwd):
            return c.in_scope(self.b, "plugin/tests/test_hooks.py")

    def test_a_real_cwd_in_a_worktree_at_another_head_reads_no_map_links(self):
        # no seam: the process cwd itself stands in each worktree (the lanes share one project folder)
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        same = self.worktree("real-same", self.head)
        other = self.worktree("real-other", "c" * 40)
        os.chdir(same)
        self.assertTrue(c.in_scope(self.b, "plugin/tests/test_hooks.py"), "the real cwd is at the map's HEAD")
        os.chdir(other)
        self.assertFalse(c.in_scope(self.b, "plugin/tests/test_hooks.py"), "the real cwd is at another HEAD")

    def test_the_map_is_used_only_when_the_callers_worktree_head_is_its_head(self):
        same = self.worktree("same", self.head)
        self.assertTrue(self.linked_from(same), "the caller's worktree is at the map's HEAD")
        self.assertTrue(self.linked_from(os.path.join(same, "plugin", "lib")), "a folder inside that worktree counts")
        other = self.worktree("other", "b" * 40)
        self.assertFalse(self.linked_from(other), "the repo root is at the map's HEAD, but this worktree is not")
        self.assertFalse(self.linked_from(self.tmp), "a folder under no worktree reads no link")
