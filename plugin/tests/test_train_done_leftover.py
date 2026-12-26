"""T-10419. A merged done lane keeps fresh and uncertain work intact. Verified cache copies can go."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/lanes.py
import json
import os
import subprocess
import time
from pathlib import Path

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes
from sampo import train

first = lambda text: json.JSONDecoder().raw_decode(text)[0]


def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, check=True).stdout


class DoneLeftoverLane(ForemanTestCase):
    def _merged_done_lane(self):
        """A task whose one lane commit is merged on trunk (fast-forward), its brief done, its lane still on disk."""
        self.fm("init")
        tid = first(self.fm("task", "new", "Done leftover work", "--type", "FEATURE", "--tier", "S",
                            "--ac", "ok :: true", "--step", "s", "--json").stdout)["id"]
        path = first(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, "shared.txt"), "w") as f:
            f.write("lane change\n")
        git(path, "add", "shared.txt")
        git(path, "commit", "-qm", "lane change")
        git(self.repo, "merge", "-q", "--ff-only", f"foreman/{tid}")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["status"] = "done"
        c.save_brief(p, b)
        return p, tid, path

    def _close_done(self, p, tid):
        why, title = train._close(p, self.repo, tid)
        return why, title

    def test_only_andon_and_caches_leftover_goes_in_one_pass_and_is_not_announced(self):
        p, tid, path = self._merged_done_lane()
        with open(os.path.join(path, "ANDON.md"), "w") as f:
            f.write("Question: which way?\n")
        os.makedirs(os.path.join(path, "__pycache__"))
        with open(os.path.join(path, "__pycache__", "mod.cpython-313.pyc"), "wb") as f:
            f.write(b"\x00")
        os.makedirs(os.path.join(path, "plugin", "lib", "__pycache__"))  # a nested cache folder too
        with open(os.path.join(path, "plugin", "lib", "__pycache__", "m.pyc"), "wb") as f:
            f.write(b"\x00")
        why, title = self._close_done(p, tid)
        self.assertEqual(why, "", f"no refusal is announced: {why!r}")
        self.assertFalse(os.path.exists(path), "the lane is removed in this one pass")
        self.assertNotIn("its lane stays", title)
        self.assertEqual(Path(p.dir, "audits", f"{tid}.andon.md").read_text(), "Question: which way?\n")
        self.assertEqual(slanes.sort_leftovers(p), [], "nothing is left for a second pass to announce")

    def test_fresh_tracked_and_untracked_edits_are_preserved_in_place(self):
        p, tid, path = self._merged_done_lane()
        tip = git(path, "rev-parse", "HEAD")
        Path(path, "shared.txt").write_text("edited after the merge\n")
        Path(path, "notes.txt").write_text("a note the builder left\n")
        before = git(path, "status", "--porcelain")
        why, _ = self._close_done(p, tid)
        self.assertIn("its lane stays", why)
        self.assertEqual(git(path, "rev-parse", "HEAD"), tip)
        self.assertEqual(git(path, "status", "--porcelain"), before)
        self.assertEqual(Path(path, "shared.txt").read_text(), "edited after the merge\n")
        self.assertEqual(Path(path, "notes.txt").read_text(), "a note the builder left\n")
        self.assertEqual(c.find_brief(p, tid).status, "done")
        self.assertEqual(train._real_hand([(tid, why)]), [])

    def test_the_andon_note_beside_uncommitted_work_is_kept_out_of_the_commit(self):
        p, tid, path = self._merged_done_lane()
        with open(os.path.join(path, "ANDON.md"), "w") as f:  # Sampo's note: no work, never committed
            f.write("Question: which way?\n")
        with open(os.path.join(path, "notes.txt"), "w") as f:
            f.write("a note the builder left\n")
        why, _ = self._close_done(p, tid)
        self.assertIn("its lane stays", why)
        self.assertEqual(Path(path, "ANDON.md").read_text(), "Question: which way?\n")
        self.assertEqual(Path(path, "notes.txt").read_text(), "a note the builder left\n")
        files = git(self.repo, "ls-tree", "-r", "--name-only", f"foreman/{tid}")
        self.assertNotIn("notes.txt", files)
        self.assertNotIn("ANDON.md", files)

    def test_a_cache_inside_the_uncommitted_work_is_never_committed(self):
        p, tid, path = self._merged_done_lane()
        os.makedirs(os.path.join(path, "__pycache__"))
        with open(os.path.join(path, "__pycache__", "mod.cpython-313.pyc"), "wb") as f:
            f.write(b"\x00")
        with open(os.path.join(path, "notes.txt"), "w") as f:
            f.write("a note\n")
        b = c.find_brief(p, tid)
        b.meta["base"] = git(path, "rev-parse", "HEAD^").strip()
        c.save_brief(p, b)
        old = time.time() - 3 * 86400
        os.utime(os.path.join(path, "notes.txt"), (old, old))
        why, _ = self._close_done(p, tid)
        self.assertEqual(why, "")
        ref = f"refs/sampo/{p.slug}/leftovers/{tid}"
        self.assertEqual(git(self.repo, "show", f"{ref}:notes.txt"), "a note\n")
        self.assertNotIn("__pycache__", git(self.repo, "ls-tree", "-r", "--name-only", ref))
        self.assertFalse(os.path.exists(path))

    def test_a_secret_looking_file_keeps_the_lane_and_is_not_committed(self):
        p, tid, path = self._merged_done_lane()
        with open(os.path.join(path, ".env"), "w") as f:
            f.write("KEY=x\n")
        why, _ = self._close_done(p, tid)
        self.assertIn("its lane stays", why, "a secret-looking file still refuses the removal")
        self.assertTrue(os.path.exists(os.path.join(path, ".env")), "the secret is left where it was")
        self.assertNotIn(".env", git(self.repo, "ls-tree", "-r", "--name-only", f"foreman/{tid}"))

    def test_an_unmerged_done_lane_is_never_committed_to_or_removed(self):
        p, tid, path = self._merged_done_lane()
        with open(os.path.join(path, "later.txt"), "w") as f:
            f.write("unmerged\n")
        git(path, "add", "later.txt")
        git(path, "commit", "-qm", "not on trunk")
        with open(os.path.join(path, "notes.txt"), "w") as f:
            f.write("a note\n")
        why, _ = self._close_done(p, tid)
        self.assertTrue(os.path.isdir(path), "its unmerged commit keeps the lane")
        self.assertNotIn("WIP", git(self.repo, "log", "-1", "--format=%s", f"foreman/{tid}"),
                         "no WIP commit is made on a branch trunk lacks")
        self.assertTrue(why, "the close refuses it, as before")

    def test_a_detached_worktree_keeps_the_lane_and_commits_nothing(self):
        p, tid, path = self._merged_done_lane()
        tip = git(path, "rev-parse", "HEAD").strip()
        git(path, "checkout", "-q", tip)  # detach: the worktree is no longer on foreman/<id>
        with open(os.path.join(path, "notes.txt"), "w") as f:
            f.write("a note\n")
        why, _ = self._close_done(p, tid)
        self.assertIn("its lane stays", why, "a detached worktree still refuses the WIP commit")
        self.assertTrue(os.path.isdir(path), "nothing is removed")
        self.assertEqual(git(self.repo, "log", "-1", "--format=%s", f"foreman/{tid}").strip(), "lane change",
                          "no commit is made where it could be lost off the branch")
        self.assertTrue(os.path.exists(os.path.join(path, "notes.txt")), "the note is left where it was")

    def test_an_unfinished_merge_keeps_the_lane_and_commits_nothing(self):
        p, tid, path = self._merged_done_lane()
        base = git(self.repo, "rev-parse", f"foreman/{tid}^").strip()  # before the lane's own "lane change" commit
        git(self.repo, "checkout", "-qb", "other-side", base)
        with open(os.path.join(self.repo, "shared.txt"), "w") as f:
            f.write("trunk side\n")  # conflicts with the lane's "lane change" edit of the same line
        git(self.repo, "add", "shared.txt")  # shared.txt does not exist yet at base: a new file, not "-a"'s to stage
        git(self.repo, "commit", "-qm", "trunk side edit")
        git(self.repo, "checkout", "-q", "main")
        subprocess.run(["git", "-C", path, "merge", "-q", "other-side"], capture_output=True, text=True)  # conflicts; not resolved
        why, _ = self._close_done(p, tid)
        self.assertIn("its lane stays", why, "an unfinished merge still refuses the WIP commit")
        self.assertTrue(os.path.isdir(path), "nothing is removed")
        self.assertNotIn("WIP", git(self.repo, "log", "-1", "--format=%s", f"foreman/{tid}"))


class KeptLaneIsNoHandClose(ForemanTestCase):
    """T-10419: a closed task's lane that stays (its own way out) is named as a kept lane, never as a hand close: the
    land's headline count and the hand-close groups leave it out, and its line carries no focus-and-finish advice."""

    def test_a_kept_lane_is_named_apart_and_not_counted(self):
        left = [("T-1", "merged and closed; its lane stays: .env is left out of the WIP commit; clear it, then sampo lane rm T-1"),
                ("T-2", "no audit recorded: the lens audit is missing")]
        self.assertEqual([t for t, _ in train._real_hand(left)], ["T-2"])
        lines = train._hand_close_lines(left)
        self.assertEqual(sum(1 for x in lines if x.startswith("  hand close group")), 1, lines)
        self.assertFalse(any(x.startswith("  hand close T-1") for x in lines), lines)
        kept = [x for x in lines if x.startswith("  kept lane T-1:")]
        self.assertEqual(len(kept), 1, lines)
        self.assertNotIn("sampo focus T-1", kept[0], "a kept lane has no focus and finish advice")
        self.assertTrue(any(x.startswith("  hand close T-2:") and "sampo focus T-2" in x for x in lines), lines)
