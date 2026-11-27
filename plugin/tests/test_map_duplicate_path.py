"""T-6457: the train's map writer refuses a map entry a merge would leave twice.

Both lanes rewrite one module entry; the union of the two stages keeps both rewrites (keep_both), so the file would list
that module twice, one stale. _union_map must refuse that write (None, the merge left as it was: the lane is parked for
a read), while a merge that keeps an entry once, or that already held the pair on a side, still writes."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from sampo import train  # noqa: E402
from sampo import mapmerge  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHARD = "docs/map/files-lib-4.md"


def text(*lines):
    return "".join(f"{x}\n" for x in lines)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=60)


class Twinned(unittest.TestCase):
    def test_a_head_kept_once_is_not_twinned(self):
        base = text("- `fmcallcards` (T-3160: the old words)")
        ours = text("- `fmcallcards` (T-3160: the old words, and T-4860)")
        self.assertFalse(train._twinned(ours, base))

    def test_a_head_the_text_repeats_that_trunk_does_not_repeats_is_twinned(self):
        base = text("- `fmcallcards` (T-3160: the old words)")
        ours = text("- `fmcallcards` (T-3160: the lane's words)")
        theirs = text("- `fmcallcards` (T-3160: trunk's words)")
        merged, twice = mapmerge.merge(base, ours, theirs, keep_both=True)
        self.assertTrue(twice)
        self.assertTrue(train._twinned(merged, ours))

    def test_a_pair_trunk_already_held_is_not_new(self):
        side = text("- `fmcallcards` (T-3160: the first words)", "- `fmcallcards` (T-3160: the first words, more)")
        self.assertFalse(train._twinned(side, side))

    def test_a_lane_own_duplicate_trunk_lists_once_is_twinned(self):
        """T-6754 (adversary): the lane side lists the module twice too, so a check against both sides hid it."""
        trunk = text("- `fmcallcards` (T-3160: the old words)")
        lane = text("- `fmcallcards` (T-3160: the old words)", "- `fmcallcards` (T-3160: the old words)")
        self.assertTrue(train._twinned(lane, trunk))


class UnionRefusesATwin(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="fm-twin-")
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        shutil.copy(os.path.join(ROOT, ".gitattributes"), os.path.join(self.repo, ".gitattributes"))
        git(self.repo, "init", "-q", "-b", "main")
        mapmerge.ensure(self.repo)
        self.put(text("# Map", "- `fmcallcards` (T-3160: the base words)", "- `fmz` (z)"), "base")

    def put(self, body, msg):
        os.makedirs(os.path.dirname(os.path.join(self.repo, SHARD)), exist_ok=True)
        with open(os.path.join(self.repo, SHARD), "w", encoding="utf-8") as f:
            f.write(body)
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg)

    def read(self):
        with open(os.path.join(self.repo, SHARD), encoding="utf-8") as f:
            return f.read()

    def merge_lane(self, lane_body, trunk_body):
        """The lane and trunk each commit a body, then the lane merges into trunk: the returncode of git merge."""
        git(self.repo, "checkout", "-q", "-b", "lane")
        self.put(lane_body, "lane")
        git(self.repo, "checkout", "-q", "main")
        self.put(trunk_body, "trunk")
        return git(self.repo, "merge", "--no-edit", "lane").returncode

    def test_both_sides_rewriting_one_entry_is_refused_and_the_merge_is_left_as_it_was(self):
        self.assertNotEqual(self.merge_lane(
            text("# Map", "- `fmcallcards` (T-3160: the lane's words)", "- `fmz` (z)"),
            text("# Map", "- `fmcallcards` (T-3160: trunk's words)", "- `fmz` (z)")), 0,
            "both sides rewrote one entry: the git merge must stop")
        before = self.read()
        self.assertIsNone(train._union_map(self.repo, [SHARD]))
        self.assertIn("UU", git(self.repo, "status", "--porcelain", "--", SHARD).stdout)
        self.assertEqual(self.read(), before, "a refused write leaves the file as the merge had it")

    def test_a_rewrite_on_one_side_only_is_written_once(self):
        # Only the lane rewrote the entry, so git merges the file clean (the driver is not a conflict): _union_map is
        # never handed it. The merged file keeps each entry once and the twin check stays quiet on it.
        lane = text("# Map", "- `fmcallcards` (T-3160: the lane's words)", "- `fmz` (z)")
        trunk = text("# Map", "- `fmcallcards` (T-3160: the base words)", "- `fmz` (z)", "- `fmtrunk` (new)")
        self.assertEqual(self.merge_lane(lane, trunk), 0)
        merged = self.read()
        self.assertEqual(merged, text("# Map", "- `fmcallcards` (T-3160: the lane's words)", "- `fmz` (z)",
                                      "- `fmtrunk` (new)"))
        self.assertFalse(train._twinned(merged, trunk))


class CleanMergeRefusesATwin(unittest.TestCase):
    """T-6754 (fix round): a lane's second line for one module, at a spot trunk did not touch, merges clean: the twin
    check runs on that merge too, not only in the union, and the merge is undone."""

    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="fm-clean-twin-")
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        shutil.copy(os.path.join(ROOT, ".gitattributes"), os.path.join(self.repo, ".gitattributes"))
        git(self.repo, "init", "-q", "-b", "main")
        os.makedirs(os.path.join(self.repo, os.path.dirname(SHARD)))
        with open(os.path.join(self.repo, SHARD), "w", encoding="utf-8") as f:
            f.write(text("# Map", "- `fmcallcards` (T-3160: the base words)", "- `fmz` (z)"))
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")

    def put(self, body, msg):
        with open(os.path.join(self.repo, SHARD), "w", encoding="utf-8") as f:
            f.write(body)
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg)

    def test_a_clean_merge_listing_a_module_twice_is_refused_and_undone(self):
        git(self.repo, "checkout", "-qb", "lane")
        self.put(text("# Map", "- `fmcallcards` (T-3160: the base words)", "- `fmz` (z)",
                      "- `fmcallcards` (T-3160: a second line)"), "lane")
        git(self.repo, "checkout", "-q", "main")
        self.put(text("# Map", "- `fmtrunk` (new)", "- `fmcallcards` (T-3160: the base words)", "- `fmz` (z)"), "trunk")
        before = git(self.repo, "rev-parse", "HEAD").stdout.strip()
        lane_tip = git(self.repo, "rev-parse", "lane").stdout.strip()
        log = []
        self.assertIsNone(train._merge_in(self.repo, SimpleNamespace(id="T-1", title="lane"), lane_tip, log))
        self.assertEqual(git(self.repo, "rev-parse", "HEAD").stdout.strip(), before, "the merge is undone")
        self.assertTrue(log, "the lane is logged as left out")


class DirectWriteRefusesATwin(unittest.TestCase):
    """T-6457 (fix round): the map writer refuses a twin on every write, not only inside _union_map."""

    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="fm-direct-twin-")
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        shutil.copy(os.path.join(ROOT, ".gitattributes"), os.path.join(self.repo, ".gitattributes"))
        git(self.repo, "init", "-q", "-b", "main")
        os.makedirs(os.path.join(self.repo, os.path.dirname(SHARD)))
        with open(os.path.join(self.repo, SHARD), "w", encoding="utf-8") as f:
            f.write(text("# Map", "- `fmcallcards` (T-3160: the base words)"))
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")

    def read(self):
        with open(os.path.join(self.repo, SHARD), encoding="utf-8") as f:
            return f.read()

    def test_a_direct_write_listing_a_module_twice_is_refused_and_the_file_is_left_as_it_was(self):
        before = self.read()
        twice = text("# Map", "- `fmcallcards` (T-3160: one)", "- `fmcallcards` (T-3160: two)")
        self.assertFalse(train._write_plain(self.repo, SHARD, twice.encode("utf-8")))
        self.assertEqual(self.read(), before)

    def test_a_direct_write_listing_each_module_once_is_written(self):
        once = text("# Map", "- `fmcallcards` (T-3160: the new words)")
        self.assertTrue(train._write_plain(self.repo, SHARD, once.encode("utf-8")))
        self.assertEqual(self.read(), once)


class ShippedMapHasNoStaleTwin(unittest.TestCase):
    """T-4631: no shipped docs/map shard lists a module key twice with the same first 40 characters of its text: that is
    one entry rewritten and both copies kept (a stale twin), not a second facet. Distinct facets differ in their text."""

    def test_no_shard_repeats_a_key_with_the_same_opening(self):
        import glob
        from collections import defaultdict
        stale = []
        for path in sorted(glob.glob(os.path.join(ROOT, "docs", "map", "*.md"))):
            seen = defaultdict(list)
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    if line.startswith("- `"):
                        key, _, rest = line[3:].partition("`")
                        seen[(key, " ".join(rest.split())[:40])].append(n)
            for (key, _), lines in seen.items():
                if len(lines) > 1:
                    stale.append(f"{os.path.basename(path)} {key} lines {lines}")
        self.assertEqual(stale, [], "stale twin lines: keep the fuller one of each pair")


if __name__ == "__main__":
    unittest.main()
