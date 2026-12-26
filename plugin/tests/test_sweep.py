"""T-3515: tidy names the merged worktree-agent-* and draft/* branches no worktree holds, and --apply deletes
only those merged ones; an unmerged or held one stays.

T-7808: a lane checkout whose git is gone (its .git names a worktree folder that no longer exists, so git refuses in
it and `git worktree list` never shows it) is found by fm tidy once its task is closed and every file in it sat idle.
It is listed, never removed: git can't prove its files are saved. A checkout git still knows, one whose task is open,
and one with a recently edited file stay."""
import os
import subprocess
import time

from helpers import ForemanTestCase
from sampo import core as c
from sampo import lanes
from sampo import tidy


def age(p, tid, days, status=None):
    """Backdate a brief (and optionally set its status) directly: test setup only."""
    b = c.find_brief(p, tid)
    old = c.datetime.datetime.now(c.datetime.timezone.utc) - c.datetime.timedelta(days=days)
    b.meta["updated"] = b.meta["created"] = old.strftime("%Y-%m-%dT%H:%M:%SZ")
    if status:
        b.meta["status"] = status
    c.save_brief(p, b, touch=False)


class OrphanedLaneCheckouts(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        main = c.main_worktree(self.p.root) or self.p.root
        self.lanes_root = os.path.realpath(main) + ".lanes"
        os.makedirs(self.lanes_root, exist_ok=True)
        self.fm("task", "new", "closed lane", "--type", "CLEAN", "--tier", "S")  # T-0001
        self.fm("task", "new", "open lane", "--type", "CLEAN", "--tier", "S")  # T-0002
        age(self.p, "T-0001", 3, status="done")
        age(self.p, "T-0002", 3, status="active")

    def checkout(self, name, gitdir, days_idle=3):
        """A lane folder whose .git file names `gitdir`, untouched days_idle days."""
        path = os.path.join(self.lanes_root, name)
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "notes.txt"), "w") as f:
            f.write("work\n")
        git_file = os.path.join(path, ".git")
        with open(git_file, "w") as f:
            f.write(f"gitdir: {gitdir}\n")
        old = time.time() - days_idle * 86400
        for top, dirs, files in os.walk(path):  # every file and folder aged, as an idle checkout is
            for n in dirs + files:
                os.utime(os.path.join(top, n), (old, old))
        os.utime(path, (old, old))
        return path

    def test_orphaned_lane_checkout_is_listed_and_never_removed(self):
        gone = os.path.join(self.repo, ".git", "worktrees", "T-0001")  # no such admin folder
        path = self.checkout("T-0001", gone)
        self.assertEqual([n for n, _ in lanes.orphan_lane_checkouts(self.p, held=[])], ["T-0001"])
        self.assertTrue(os.path.isfile(os.path.join(path, "notes.txt")),
                        "a listed checkout keeps its files: git can't prove they are saved")

    def test_T14185_a_builder_worktree_whose_git_is_gone_is_listed_and_never_removed(self):
        self.lanes_root = os.path.join(self.repo, ".claude", "worktrees")
        gone = os.path.join(self.repo, ".git", "worktrees", "agent-a51c9257")  # git worktree prune took the record
        path = self.checkout("agent-a51c9257", gone)
        self.checkout("my-notes", gone)  # not a name the harness gives a worktree: the user's own folder
        actions = []
        rows = lanes.orphan_checkout_findings(self.p, True, actions, lambda *a, **k: {"kind": a[1], "text": a[3], **k})
        self.assertEqual([r["kind"] for r in rows], ["lane_checkout_orphan"])
        self.assertIn("agent-a51c9257", rows[0]["text"])
        self.assertNotIn("my-notes", rows[0]["text"])
        self.assertEqual(actions, [])
        self.assertTrue(os.path.isfile(os.path.join(path, "notes.txt")), "git can't prove its files are saved: kept")

    def test_orphaned_lane_checkout_kept_when_task_open_or_git_still_knows_it(self):
        open_task = self.checkout("T-0002", os.path.join(self.repo, ".git", "worktrees", "T-0002"))
        live_admin = os.path.join(self.repo, ".git", "worktrees", "T-0001")
        os.makedirs(live_admin)
        known = self.checkout("T-0001", live_admin)
        self.assertEqual(lanes.orphan_lane_checkouts(self.p, held=[]), [])
        self.assertTrue(os.path.isdir(open_task))
        self.assertTrue(os.path.isdir(known))

    def test_orphaned_lane_checkout_kept_when_the_repo_still_records_its_worktree(self):  # the doctor's moved-repo case
        stale = os.path.join(self.tmp, "old-repo", ".git", "worktrees", "T-0001")  # the pointer names the old place
        os.makedirs(os.path.join(self.repo, ".git", "worktrees", "T-0001"))  # the moved repo still has the record
        path = self.checkout("T-0001", stale)
        skipped = []
        self.assertEqual(lanes.orphan_lane_checkouts(self.p, held=[], skipped=skipped), [])
        self.assertEqual([n for n, _ in skipped], ["T-0001"], "git worktree repair, not a removal")
        self.assertTrue(os.path.isdir(path))

    def test_orphaned_lane_checkout_kept_when_one_file_was_edited_lately(self):
        gone = os.path.join(self.repo, ".git", "worktrees", "T-0001")
        path = self.checkout("T-0001", gone)  # the .git pointer and every folder are old...
        with open(os.path.join(path, "notes.txt"), "w") as f:  # ...but an uncommitted edit was saved just now
            f.write("unsaved edit\n")
        self.assertEqual(lanes.orphan_lane_checkouts(self.p, held=[]), [], "a recent edit anywhere keeps it")
        self.assertTrue(os.path.isfile(os.path.join(path, "notes.txt")))

    def test_orphaned_lane_checkout_kept_while_a_process_holds_it_or_it_was_touched_lately(self):
        gone = os.path.join(self.repo, ".git", "worktrees", "T-0001")
        path = self.checkout("T-0001", gone, days_idle=0)
        self.assertEqual(lanes.orphan_lane_checkouts(self.p, held=[]), [], "touched today: kept")
        self.assertEqual(lanes.orphan_lane_checkouts(self.p, held=[path]), [], "a live process holds it: kept")
        self.assertTrue(os.path.isdir(path))


def _git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout.strip()


class MergedAgentBranches(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        _git(self.repo, "branch", "worktree-agent-merged")  # at HEAD: merged, no worktree
        _git(self.repo, "branch", "draft/merged-idea")  # a person's branch at HEAD: merged, but never a lane's (F3)
        _git(self.repo, "branch", "draft/T-0778")  # Sampo's own draft at HEAD: merged, no worktree
        _git(self.repo, "branch", "foreman/T-0777")  # at HEAD: merged, no worktree (the old rule, unchanged)
        _git(self.repo, "branch", "worktree-agent-held")  # merged, but a worktree holds it
        self.held = os.path.join(self.tmp, "held-worktree")
        _git(self.repo, "worktree", "add", "-q", self.held, "worktree-agent-held")
        ahead = _git(self.repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "agent work")
        _git(self.repo, "branch", "worktree-agent-unmerged", ahead)  # one commit past HEAD: not merged

    def branches(self):
        return set(_git(self.repo, "branch", "--format=%(refname:short)").split())

    def stale_names(self, apply=False):
        """The merged-branch findings fm tidy makes (lanes.stale), with --apply's removals applied."""
        found = lanes.stale(self.p, c.load_briefs(self.p), apply, [], tidy.finding)
        return [f["detail"].split()[0] for f in found if f["kind"] == "merged_lane_branch"]

    def test_merged_agent_branch_is_found_by_dry_run_and_removed_by_apply(self):
        self.assertEqual(sorted(self.stale_names()),
                         ["draft/T-0778", "foreman/T-0777", "worktree-agent-merged"])
        self.assertIn("worktree-agent-merged", self.branches(), "a dry run removes nothing")
        self.assertEqual(sorted(self.stale_names(apply=True)),
                         ["draft/T-0778", "foreman/T-0777", "worktree-agent-merged"])
        self.assertNotIn("worktree-agent-merged", self.branches())
        self.assertNotIn("draft/T-0778", self.branches())
        self.assertIn("draft/merged-idea", self.branches(), "F3: a person's draft/ branch is never listed or removed")
        self.assertNotIn("foreman/T-0777", self.branches())

    def test_merged_agent_branch_unmerged_one_stays(self):
        self.assertNotIn("worktree-agent-unmerged", self.stale_names(apply=True))
        self.assertIn("worktree-agent-unmerged", self.branches())

    def test_merged_agent_branch_held_by_a_worktree_stays(self):
        self.assertNotIn("worktree-agent-held", self.stale_names(apply=True))
        self.assertIn("worktree-agent-held", self.branches())
        self.assertTrue(os.path.isdir(self.held))
