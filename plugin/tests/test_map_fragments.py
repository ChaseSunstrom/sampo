"""T-4484: two lanes that each add a module entry beside the same neighbour in MASTER.md or a docs/map shard merge clean.

T-4202 and T-4222 both added a line next to fmbig and fmconcerns and conflicted on it. The key-aware driver (T-5472,
merge=sampo-map) keeps both sides' adds at one place, trunk's first, so the per-module fragment generation T-4484 first
asked for is not needed: this pins that as real git merges through the driver, the way a lane train merges them."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from sampo import mapmerge  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L4 = "[→ files-lib-4](docs/map/files-lib-4.md)"
FILES = ("MASTER.md", "docs/map/files-lib-4.md")


def text(*lines):
    return "".join(f"{x}\n" for x in lines)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                          capture_output=True, text=True, timeout=60)


class AddsBesideOneNeighbour(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="fm-fragments-")
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        shutil.copy(os.path.join(ROOT, ".gitattributes"), os.path.join(self.repo, ".gitattributes"))
        git(self.repo, "init", "-q", "-b", "main")
        mapmerge.ensure(self.repo)
        for rel in FILES:
            self.put(rel, text("# Map", "- `fmbig` (old)", "- `fmconcerns` (old)", f"- `fmz` (z) {L4}"), "base")

    def put(self, rel, body, msg):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(body)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", msg)

    def read(self, rel):
        with open(os.path.join(self.repo, rel), encoding="utf-8") as f:
            return f.read()

    def test_two_lanes_adding_beside_one_neighbour_merge_with_no_conflict(self):
        git(self.repo, "checkout", "-qb", "lane")
        for rel in FILES:
            self.put(rel, text("# Map", "- `fmbig` (old)", "- `fmconcerns` (old)", "- `fmlane` (T-4222 new)",
                               f"- `fmz` (z) {L4}"), f"lane {rel}")
        git(self.repo, "checkout", "-q", "main")
        for rel in FILES:
            self.put(rel, text("# Map", "- `fmbig` (old)", "- `fmconcerns` (old)", "- `fmtrunk` (T-4202 new)",
                               f"- `fmz` (z) {L4}"), f"trunk {rel}")
        r = git(self.repo, "merge", "--no-edit", "lane")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for rel in FILES:
            self.assertEqual(self.read(rel), text("# Map", "- `fmbig` (old)", "- `fmconcerns` (old)",
                                                  "- `fmtrunk` (T-4202 new)", "- `fmlane` (T-4222 new)",
                                                  f"- `fmz` (z) {L4}"), rel)


if __name__ == "__main__":
    unittest.main()
