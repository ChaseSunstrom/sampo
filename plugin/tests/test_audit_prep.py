"""T-7669: audit prep diffs a round-2 lane against the trunk point it merged from, not a stale base.

The main checkout can sit behind the trunk the lanes merge into (a detached or older checkout): its HEAD is then the
task's start, so the lane's base fell back to that start and every trunk commit the lane took in counted as the
lane's own change (42 files here, thousands on a real repo)."""
import json
import os
import subprocess

from test_hooks import HookCase
from sampo import core as c
from sampo import lanes as slanes


class AuditPrepBase(HookCase):
    def git(self, *a, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                              check=True, capture_output=True, text=True).stdout

    def write(self, root, rel, text="x\n"):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path) or root, exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def round_two_lane(self, trunk="main", at="start"):
        """A task focused at s0; the trunk moves 40 files on; the lane merges that trunk and adds its own two files;
        the main checkout stays detached at s0, behind the trunk (at="mid": detached at a trunk commit between s0 and
        the merged one; at="tip": attached to the trunk branch at the merged commit)."""
        self.fm("init")
        self.tid = self.task(tier="M")
        s0 = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-B", trunk)  # a detached checkout's trunk: origin's default branch, else main
        self.write(self.repo, "trunk/mid.py", "m = 0\n")
        self.git("add", "trunk")
        self.git("commit", "-qm", "trunk mid")
        mid = self.git("rev-parse", "HEAD").strip()
        for i in range(40):
            self.write(self.repo, f"trunk/f{i}.py", f"v={i}\n")
        self.git("add", "trunk")
        self.git("commit", "-qm", "trunk moved")
        if at != "tip":
            self.git("checkout", "-q", "--detach", mid if at == "mid" else s0)
        lane = os.path.join(self.tmp, "lane-t")
        self.git("worktree", "add", "-q", "-b", "foreman/t", lane, s0)
        self.write(lane, "lane_work.py", "x = 1\n")
        self.git("add", "lane_work.py", cwd=lane)
        self.git("commit", "-qm", "lane", cwd=lane)
        self.git("merge", "-q", "--no-edit", trunk, cwd=lane)
        self.write(lane, "round2.py", "y = 2\n")
        self.git("add", "round2.py", cwd=lane)
        self.git("commit", "-qm", "round 2", cwd=lane)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["lane_branch"] = "foreman/t"
        c.save_brief(p, b)
        return lane, p

    def replan_lane(self, merge_trunk=True, subject="WIP kept for replan (T-8424)", main_behind=False):
        """T-11667: a replanned task's start is its own 'WIP kept for replan' commit on the lane's branch, not on trunk; its
        parent is trunk's commit the task started from. The trunk moves 40 files on (one a hook-path spawn); the lane
        takes trunk in (merge_trunk) and adds its own round-2 file. The lane's own files are the WIP's and round2.py.
        T-11971: a fix round's WIP start (subject 'WIP kept for fix round N') reads the same way. main_behind: the main
        checkout is detached at the commit before the WIP's parent, behind trunk and behind the WIP's parent."""
        self.fm("init")
        self.tid = self.task(tier="M")
        if main_behind:
            self.write(self.repo, "trunk/older.py", "o = 0\n")
            self.git("add", "trunk")
            self.git("commit", "-qm", "trunk older")
        s0 = self.git("rev-parse", "HEAD").strip()
        lane = os.path.join(self.tmp, "lane-replan")
        self.git("worktree", "add", "-q", "-b", "foreman/t", lane, s0)
        self.write(lane, "lane_work.py", "x = 1\n")
        self.git("add", "lane_work.py", cwd=lane)
        self.git("commit", "-qm", subject, cwd=lane)
        wip = self.git("rev-parse", "HEAD", cwd=lane).strip()
        self.git("checkout", "-q", "-B", "main")
        self.write(self.repo, "plugin/hooks/guard.py", "import subprocess\nsubprocess.run(['true'])\n")
        for i in range(40):
            self.write(self.repo, f"trunk/f{i}.py", f"v={i}\n")
        self.git("add", "trunk", "plugin")
        self.git("commit", "-qm", "trunk moved")
        if main_behind:
            self.git("checkout", "-q", "--detach", self.git("rev-parse", s0 + "^").strip())
        if merge_trunk:
            self.git("merge", "-q", "--no-edit", "main", cwd=lane)
        self.write(lane, "round2.py", "y = 2\n")
        self.git("add", "round2.py", cwd=lane)
        self.git("commit", "-qm", "round 2", cwd=lane)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta.update(lane_branch="foreman/t", lane=lane, base=wip, base_tree=self.git("rev-parse", wip + "^{tree}").strip())
        c.save_brief(p, b)
        return lane, p, b

    def prep_files(self, lane, p):
        self.fm("audit", "prep", self.tid, "--json", cwd=lane)
        with open(os.path.join(p.dir, "audits", f"{self.tid}.diff")) as f:
            return sorted(set(line.rstrip("\n").split(" b/", 1)[1] for line in f if line.startswith("diff --git a/")))


class AuditReplanLane(AuditPrepBase):  # T-11714: tests of their own, not inherited by every subclass
    def test_task_base_resolves_the_lanes_main_checkout_once_per_read(self):
        from unittest import mock
        lane, _, task = self.replan_lane()
        expected = c.lane_base(lane, task)
        self.assertTrue(expected)
        with mock.patch.object(c, "main_worktree", wraps=c.main_worktree) as lookup:
            for n in (1, 2):
                self.assertEqual(c.task_base(lane, task), expected)
                self.assertEqual(lookup.call_count, n)

    def test_a_replan_wip_start_reads_the_lanes_own_files_not_the_trunk_it_merged(self):  # T-11667
        lane, p, b = self.replan_lane()
        base = c.lane_base(lane, b, replan=True)
        self.assertEqual(base, self.git("rev-parse", "main").strip())  # the trunk point the lane merged from, not the WIP
        names = self.git("diff", "--name-only", base, "HEAD", cwd=lane).split()
        self.assertEqual(sorted(names), ["lane_work.py", "round2.py"])
        self.assertEqual(sorted(c.task_diff(lane, base, "--name-only", "--no-renames").split()),
                         ["lane_work.py", "round2.py"])

    def test_a_replan_wip_start_with_no_trunk_merge_reads_from_its_parent(self):  # T-11667: the WIP's own files count
        lane, p, b = self.replan_lane(merge_trunk=False)
        self.assertEqual(c.lane_base(lane, b, replan=True), self.git("rev-parse", b.meta["base"] + "^", cwd=lane).strip())
        self.assertEqual(sorted(c.task_diff(lane, c.lane_base(lane, b, replan=True), "--name-only", "--no-renames").split()),
                         ["lane_work.py", "round2.py"])

    def test_a_fix_round_wip_start_reads_the_lanes_own_files_not_the_trunk_it_merged(self):  # T-11971
        lane, p, b = self.replan_lane(subject="WIP kept for fix round 1 (T-8314)")
        base = c.lane_base(lane, b, replan=True)  # T-11667: accept's reading (replan=True), as the replan start's test
        self.assertEqual(base, self.git("rev-parse", "main").strip())  # the trunk point the lane merged from, not the WIP
        self.assertEqual(sorted(c.task_diff(lane, base, "--name-only", "--no-renames").split()),
                         ["lane_work.py", "round2.py"])

    def test_a_fix_round_lane_accept_does_not_refuse_the_trunk_files_it_merged(self):  # T-11971: the accept gate, not just the diff
        lane, p, b = self.replan_lane(subject="WIP kept for fix round 1 (T-8314)")
        r = self.fm("lane", "accept", self.tid, "--audit", "intent", "read the diff", "matches the brief", check=False)
        out = r.stdout + r.stderr  # run from the main checkout: accept refuses from inside a lane
        # the positive sign: accept got to its close-gap step (only its own intent audit is recorded, so the adversary
        # and edge lenses are still named as missing there), and that step names neither trunk file
        self.assertIn("not accepted, nothing recorded: the close would refuse this lane", out, out[-800:])
        self.assertIn("audit missing", out, out[-800:])
        self.assertNotIn("plugin/hooks/guard.py", out, "trunk's hook-path subprocess file is not refused")
        self.assertNotIn("trunk/f", out, "trunk's moved files are not refused")

    def test_a_fix_round_wip_start_with_the_main_checkout_behind_trunk_reads_its_own_files(self):  # T-11971: edge
        lane, p, b = self.replan_lane(subject="WIP kept for fix round 1 (T-8314)", main_behind=True)
        trunk = self.git("rev-parse", "main").strip()
        for own in (False, True):
            base = c.lane_base(lane, b, replan=True, own=own)  # accept's reading (replan=True), as trunk's form
            self.assertEqual(base, trunk, f"own={own}: the trunk point the lane merged from, not the WIP's parent")
        self.assertEqual(sorted(c.task_diff(lane, trunk, "--name-only", "--no-renames").split()),
                         ["lane_work.py", "round2.py"])

    def test_a_wip_for_another_reason_is_no_replan_and_keeps_its_start(self):  # T-11971: only replan and fix round WIPs re-base
        lane, p, b = self.replan_lane(subject="WIP kept for review (T-1)")
        self.assertEqual(c.lane_base(lane, b), b.meta["base_tree"])  # the task's own start, as today: not the trunk parent
        self.assertNotEqual(c.lane_base(lane, b), self.git("rev-parse", b.meta["base"] + "^", cwd=lane).strip())

    def test_a_default_lane_base_does_not_rebase_a_replan_wip(self):  # T-11667 review: only accept re-bases a replan
        lane, p, b = self.replan_lane()
        self.assertNotEqual(c.lane_base(lane, b), self.git("rev-parse", b.meta["base"] + "^", cwd=lane).strip())

    def test_a_lane_cut_from_another_unlanded_lanes_tip_keeps_today_s_base(self):  # T-11667: only a replan WIP re-bases
        lane, p, b = self.replan_lane()
        b.meta["base"] = self.git("rev-parse", "HEAD", cwd=lane).strip()  # the tip of this lane, not a replan WIP
        self.assertEqual(c.lane_base(lane, b), c.task_base(lane, b))
        self.assertNotIn("lane_work.py", self.git("diff", "--name-only", c.lane_base(lane, b), "HEAD", cwd=lane))


class AuditPrepTrunkBase(AuditPrepBase):
    def test_audit_prep_trunk_base_a_checkout_detached_between_start_and_the_merged_trunk_is_no_base(self):  # T-8293
        lane, p = self.round_two_lane(at="mid")  # the checkout's merge-base is mid: 40 trunk files past it are not the lane's
        self.assertEqual(self.prep_files(lane, p), ["lane_work.py", "round2.py"])
        b = c.find_brief(p, self.tid)
        self.assertEqual(c.lane_base(lane, b, trunk_point=True), self.git("rev-parse", "main").strip())

    def test_audit_prep_trunk_base_a_non_main_trunk_the_checkout_sits_on(self):  # T-8293: this repo's trunk is foreman/build
        lane, p = self.round_two_lane(trunk="foreman/build", at="tip")
        self.assertEqual(self.prep_files(lane, p), ["lane_work.py", "round2.py"])

    def test_audit_prep_trunk_base_a_detached_checkout_reads_origins_default_branch(self):  # T-8293: not a literal main
        lane, p = self.round_two_lane(trunk="foreman/build", at="mid")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/foreman/build")
        b = c.find_brief(p, self.tid)
        self.assertEqual(c.lane_base(lane, b, trunk_point=True), self.git("rev-parse", "foreman/build").strip())
        self.assertEqual(self.prep_files(lane, p), ["lane_work.py", "round2.py"])

    def test_audit_prep_trunk_base_round_two_lane_diff_is_only_its_own_files(self):
        lane, p = self.round_two_lane()
        self.assertEqual(self.prep_files(lane, p), ["lane_work.py", "round2.py"])

    def test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing(self):
        lane, p = self.round_two_lane()
        head = self.git("rev-parse", "HEAD", cwd=lane).strip()
        tree = self.git("rev-parse", "HEAD^{tree}", cwd=lane).strip()
        forged = self.git("commit-tree", tree, "-p", head, "-p", head, "-m", "forge", cwd=lane).strip()
        self.git("reset", "-q", "--hard", forged, cwd=lane)
        self.assertEqual(self.prep_files(lane, p), ["lane_work.py", "round2.py"])

    def test_the_trunk_point_is_for_audit_prep_only_and_gates_keep_the_task_start(self):
        lane, p = self.round_two_lane()
        b = c.find_brief(p, self.tid)
        self.assertEqual(c.lane_base(lane, b), c.task_base(lane, b))  # gates, docs, test selection: the task's start
        trunk = self.git("rev-parse", "main").strip()
        self.assertEqual(c.lane_base(lane, b, trunk_point=True), trunk)  # audit prep: the trunk it merged from

    def test_a_branch_at_head_forging_a_self_merge_is_no_trunk_point(self):
        lane, p = self.round_two_lane()
        b = c.find_brief(p, self.tid)
        head = self.git("rev-parse", "HEAD", cwd=lane).strip()
        self.git("branch", "x", head, cwd=lane)
        tree = self.git("rev-parse", "HEAD^{tree}", cwd=lane).strip()
        forged = self.git("commit-tree", tree, "-p", head, "-p", head, "-m", "forge", cwd=lane).strip()
        self.git("reset", "-q", "--hard", forged, cwd=lane)
        trunk = self.git("rev-parse", "main").strip()  # the forged merge is skipped; the lane's real trunk merge answers
        self.assertEqual(c._merged_trunk_point(lane, self.repo, b.meta["base"], forged), trunk)
        self.assertEqual(c.lane_base(lane, b, trunk_point=True), trunk)

    def test_a_builder_branch_holding_a_forged_merge_parent_is_no_trunk_point(self):  # T-8293: only trunk refs name one
        lane, p = self.round_two_lane()
        b = c.find_brief(p, self.tid)
        self.git("checkout", "-q", "-b", "side", cwd=lane)
        self.write(lane, "side.py", "s = 3\n")
        self.git("add", "side.py", cwd=lane)
        self.git("commit", "-qm", "side", cwd=lane)
        side = self.git("rev-parse", "HEAD", cwd=lane).strip()
        self.git("branch", "x", side, cwd=lane)  # a builder's own ref holds the parent
        self.git("checkout", "-q", "foreman/t", cwd=lane)
        head = self.git("rev-parse", "HEAD", cwd=lane).strip()
        tree = self.git("rev-parse", "HEAD^{tree}", cwd=lane).strip()
        forged = self.git("commit-tree", tree, "-p", head, "-p", side, "-m", "forge", cwd=lane).strip()
        self.git("reset", "-q", "--hard", forged, cwd=lane)
        self.assertNotEqual(c._merged_trunk_point(lane, self.repo, b.meta["base"], forged), side)  # x holds it: no trunk
        self.assertEqual(c._merged_trunk_point(lane, self.repo, b.meta["base"], forged), self.git("rev-parse", "main").strip())
        self.assertEqual(c.lane_base(lane, b, trunk_point=True), self.git("rev-parse", "main").strip())

    def test_a_forged_merge_of_a_trunk_commit_older_than_the_start_is_no_trunk_point(self):  # T-8293: old T0 forged in
        self.write(self.repo, "old.py", "o = 0\n")  # trunk history before the task starts: the start has a parent
        self.git("add", "old.py")
        self.git("commit", "-qm", "old")
        lane, p = self.round_two_lane()
        b = c.find_brief(p, self.tid)
        old = self.git("rev-parse", b.meta["base"] + "^", cwd=lane).strip()  # trunk history before the task started
        head = self.git("rev-parse", "HEAD", cwd=lane).strip()
        tree = self.git("rev-parse", "HEAD^{tree}", cwd=lane).strip()
        forged = self.git("commit-tree", tree, "-p", head, "-p", old, "-m", "forge", cwd=lane).strip()
        self.git("reset", "-q", "--hard", forged, cwd=lane)
        self.assertNotEqual(c._merged_trunk_point(lane, self.repo, b.meta["base"], forged), old)


class ConflictGuest(AuditPrepBase):
    """T-9589: a conflict-resolution task shares its host's lane (lane_branch foreman/T-M), and its audit diff is only its own
    resolution: the merge commit naming it, against the automerge of that merge's parents, not the host's whole branch."""
    HOST = "T-9001"

    def guest_lane(self, title="Resolve merge conflict T-9001 in f.py", own=False, named=True, tail="", foreign=False, after="",
                   before="", host="host work"):
        """A host lane foreman/T-9001 with two commits of its own, whose merge of the trunk (which changed f.py and added
        trunk_only.py) conflicted on f.py and was resolved in a merge commit; the brief of the conflict task (title) on it."""
        self.fm("init")
        self.write(self.repo, "f.py", "a\nb\nc\n")
        self.git("add", "f.py")
        self.git("commit", "-qm", "f.py")
        self.tid = self.task(title=title, tier="S")
        s0 = self.git("rev-parse", "HEAD").strip()
        trunk = self.git("branch", "--show-current").strip()
        lane = os.path.join(self.tmp, "lane-host")
        branch = f"foreman/{self.tid}" if own else f"foreman/{self.HOST}"
        self.git("worktree", "add", "-q", "-b", branch, lane, s0)
        self.write(lane, "host.py", "h = 1\n")
        self.write(lane, "f.py", "a\nhost\nc\n")
        self.git("add", "host.py", "f.py", cwd=lane)
        self.git("commit", "-qm", host.format(tid=self.tid), cwd=lane)
        self.handed_over = self.git("rev-parse", "HEAD", cwd=lane).strip()  # where the conflict task's focus finds the lane
        if before:  # the conflict task's own commit, made before its merge
            self.write(lane, "guest.py", "g = 1\n")
            self.git("add", "guest.py", cwd=lane)
            self.git("commit", "-qm", before.format(tid=self.tid), cwd=lane)
        self.write(self.repo, "f.py", "a\ntrunk\nc\n")
        self.write(self.repo, "trunk_only.py", "t = 1\n")
        self.git("add", "f.py", "trunk_only.py")
        self.git("commit", "-qm", "trunk moved")
        other = trunk
        if foreign:  # T-9589: a branch the trunk does not hold, conflicting on f.py as well
            other = "side"
            self.git("branch", other, s0)
            side = os.path.join(self.tmp, "lane-side")
            self.git("worktree", "add", "-q", side, other)
            self.write(side, "f.py", "a\nside\nc\n")
            self.git("add", "f.py", cwd=side)
            self.git("commit", "-qm", "side", cwd=side)
        merge = subprocess.run(["git", "-C", lane, "merge", "--no-commit", other], capture_output=True, text=True)
        self.assertEqual(merge.returncode, 1, merge.stdout + merge.stderr)  # the conflict on f.py
        self.write(lane, "f.py", "a\nresolved\nc\n")
        self.git("add", "f.py", cwd=lane)
        subject = f"Resolve merge conflicts with {trunk} ({self.tid}{tail})" if named else f"Merge {trunk}"
        self.git("commit", "-qm", subject, cwd=lane)
        if after == "commit":  # a review fix after the resolution
            self.write(lane, "later.py", "l = 1\n")
            self.git("add", "later.py", cwd=lane)
            self.git("commit", "-qm", "a fix after the resolution", cwd=lane)
        elif after == "merge":  # the trunk taken in again after the resolution
            self.write(self.repo, "trunk_again.py", "t = 2\n")
            self.git("add", "trunk_again.py")
            self.git("commit", "-qm", "trunk moved again")
            self.git("merge", "-q", "--no-edit", trunk, cwd=lane)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta.update(lane_branch=branch, lane_start=f"{branch} {self.handed_over}")
        c.save_brief(p, b)
        return lane, p

    def diff_text(self, p):
        with open(os.path.join(p.dir, "audits", f"{self.tid}.diff")) as f:
            return f.read()

    def test_conflict_guest_prep_diffs_only_its_resolution(self):
        lane, p = self.guest_lane()
        self.assertEqual(self.prep_files(lane, p), ["f.py"])  # not host.py (the host's) nor trunk_only.py (the trunk's)
        text = self.diff_text(p)
        self.assertIn("+resolved", text)
        self.assertNotIn("host.py", text)
        self.assertNotIn("trunk_only.py", text)

    def test_conflict_guest_prep_says_which_commit_it_read(self):
        lane, p = self.guest_lane()
        self.fm("audit", "prep", self.tid, cwd=lane)
        with open(os.path.join(p.dir, "audits", f"{self.tid}.review.md")) as f:
            brief = f.read()
        self.assertIn("the resolution " + self.git("rev-parse", "--short=9", "HEAD", cwd=lane).strip(), brief)

    def test_conflict_guest_a_task_that_owns_its_lane_is_diffed_as_before(self):
        lane, p = self.guest_lane(own=True)
        self.assertEqual(self.prep_files(lane, p), ["f.py", "host.py"])

    def test_conflict_guest_a_non_conflict_title_on_a_host_lane_is_diffed_as_before(self):
        lane, p = self.guest_lane(title="Add a header to f.py")
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))
        self.assertIn("host.py", self.prep_files(lane, p))

    def test_conflict_guest_no_merge_naming_the_task_falls_back_to_the_lane(self):
        lane, p = self.guest_lane(named=False)
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))
        self.assertIn("host.py", self.prep_files(lane, p))

    def test_conflict_guest_range_is_none_unless_the_brief_is_a_guest(self):
        lane, p = self.guest_lane()
        b = c.find_brief(p, self.tid)
        got = c.conflict_guest_range(lane, b)
        self.assertEqual(got[1], self.git("rev-parse", "HEAD", cwd=lane).strip())
        b.meta["lane_branch"] = f"foreman/{self.tid}"
        self.assertIsNone(c.conflict_guest_range(lane, b))
        b.meta["lane_branch"] = "foreman/not-a-task"
        self.assertIsNone(c.conflict_guest_range(lane, b))

    def read_review(self, p):
        with open(os.path.join(p.dir, "audits", f"{self.tid}.review.md")) as f:
            return f.read()

    def test_conflict_guest_a_commit_after_the_resolution_is_in_the_diff(self):
        lane, p = self.guest_lane(after="commit")
        self.assertEqual(self.prep_files(lane, p), ["f.py", "later.py"])  # the fix is read; host.py and trunk_only.py are not
        self.assertIn("what followed", self.read_review(p))

    def test_conflict_guest_a_second_trunk_merge_after_the_resolution_still_diffs_only_the_resolution(self):
        lane, p = self.guest_lane(after="merge")
        self.assertEqual(self.prep_files(lane, p), ["f.py"])  # neither host.py nor the trunk's trunk_again.py
        self.assertNotIn("trunk_again.py", self.diff_text(p))

    def test_conflict_guest_a_merge_of_a_branch_the_trunk_lacks_falls_back_to_the_lane(self):
        lane, p = self.guest_lane(foreign=True)
        self.assertIn("host.py", self.prep_files(lane, p))
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))

    def test_conflict_guest_a_label_starting_with_the_id_does_not_narrow_review(self):
        lane, p = self.guest_lane(tail="_draft")
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))
        self.assertIn("host.py", self.prep_files(lane, p))

    def test_conflict_guest_a_hyphenated_label_keeps_host_work_visible(self):
        lane, p = self.guest_lane(tail="-draft")
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))
        self.assertIn("host.py", self.prep_files(lane, p))

    def test_conflict_guest_a_later_trunk_merge_that_conflicts_shows_its_own_resolution_only(self):
        lane, p = self.guest_lane()
        self.write(self.repo, "f.py", "a\ntrunk two\nc\n")
        self.write(self.repo, "trunk_again.py", "t = 2\n")
        self.git("add", "f.py", "trunk_again.py")
        self.git("commit", "-qm", "trunk moved again")
        trunk = self.git("branch", "--show-current").strip()
        self.assertEqual(subprocess.run(["git", "-C", lane, "merge", "--no-commit", trunk], capture_output=True).returncode, 1)
        self.write(lane, "f.py", "a\nresolved twice\nc\n")
        self.git("add", "f.py", cwd=lane)
        self.git("commit", "-qm", f"Merge {trunk}", cwd=lane)
        self.assertEqual(self.prep_files(lane, p), ["f.py"])
        text = self.diff_text(p)
        self.assertIn("+resolved twice", text)
        self.assertNotIn("trunk_again.py", text)

    def test_conflict_guest_a_later_trunk_merge_that_names_the_task_does_not_hide_the_resolution(self):
        lane, p = self.guest_lane()
        self.write(self.repo, "trunk_again.py", "t = 2\n")
        self.git("add", "trunk_again.py")
        self.git("commit", "-qm", "trunk moved again")
        trunk = self.git("branch", "--show-current").strip()
        self.git("merge", "-q", "-m", f"Merge {trunk} ({self.tid})", trunk, cwd=lane)
        self.assertEqual(self.prep_files(lane, p), ["f.py"])
        self.assertIn("+resolved", self.diff_text(p))

    def test_conflict_guest_its_own_commit_before_the_merge_is_not_hidden(self):
        lane, p = self.guest_lane(before="A guard")
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))
        self.assertIn("guest.py", self.prep_files(lane, p))

    def test_conflict_guest_a_start_that_is_not_on_the_lane_falls_back_to_the_lane(self):
        lane, p = self.guest_lane()
        b = c.find_brief(p, self.tid)
        self.assertIsNotNone(c.conflict_guest_range(lane, b))
        on, trunk, tip = b.meta["lane_branch"], self.git("rev-parse", "HEAD").strip(), self.git("rev-parse", "HEAD", cwd=lane).strip()
        # none on record, the trunk's tip, the lane's own tip, another lane's: nothing says what came before the task
        for start in (None, "", on, f"{on} ", f"{on} {trunk}", f"{on} {tip}", f"foreman/T-9002 {self.handed_over}"):
            b.meta["lane_start"] = start
            self.assertIsNone(c.conflict_guest_range(lane, b), start)

    def test_conflict_guest_a_commit_that_names_it_before_its_start_is_not_hidden(self):
        lane, p = self.guest_lane(before="A guard ({tid})")
        b = c.find_brief(p, self.tid)
        b.meta["lane_start"] = f"{b.meta['lane_branch']} {self.git('rev-parse', 'HEAD~1', cwd=lane).strip()}"
        self.assertIsNone(c.conflict_guest_range(lane, b))

    def test_conflict_guest_a_subject_cannot_pose_as_another_commit(self):
        for mark in ("\x1c", "\x0c", "\x85", "\u2028"):
            with self.subTest(mark=repr(mark)):
                self.setUp()
                posing = f"host work{mark}{'a' * 40} {'b' * 40} {'c' * 40} {'d' * 40}\tMerge main"  # read as a commit, it is no plain merge
                lane, p = self.guest_lane(host=posing)
                got = c.conflict_guest_range(lane, c.find_brief(p, self.tid))
                self.assertEqual(got and got[2], self.git("rev-parse", "HEAD", cwd=lane).strip())

    def test_conflict_guest_a_posing_subject_that_names_the_task_reads_the_whole_lane(self):
        lane, p = self.guest_lane(host=f"host work\x1c{'a' * 40} {'b' * 40} {'c' * 40}\tResolve merge conflicts ({{tid}})")
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))
        self.assertIn("host.py", self.prep_files(lane, p))

    def test_conflict_guest_a_later_merge_of_a_side_branch_falls_back_to_the_lane(self):
        lane, p = self.guest_lane()
        self.git("branch", "side", self.handed_over)
        side = os.path.join(self.tmp, "lane-side")
        self.git("worktree", "add", "-q", side, "side")
        self.write(side, "side.py", "s = 1\n")
        self.git("add", "side.py", cwd=side)
        self.git("commit", "-qm", "side", cwd=side)
        self.git("merge", "-q", "--no-edit", "side", cwd=lane)
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))
        self.assertIn("side.py", self.prep_files(lane, p))

    def test_conflict_guest_a_longer_id_in_a_subject_is_not_this_task(self):
        lane, p = self.guest_lane(tail="0")  # the merge names T-N0, another task's id that T-N is a prefix of
        self.assertIsNone(c.conflict_guest_range(lane, c.find_brief(p, self.tid)))


class SpeedNoteInHead(AuditPrepBase):  # T-10065: the note went with the findings, so a clean diff lost it
    def test_a_docs_only_diff_on_a_hot_path_with_no_finding_still_asks_for_the_speed_look(self):
        lane, p = self.round_two_lane()
        self.write(lane, "plugin/hooks/README.md", "What each hook does.\n")
        self.git("rm", "-q", "lane_work.py", "round2.py", cwd=lane)
        self.git("add", "plugin", cwd=lane)
        self.git("commit", "-qm", "Say what each hook does", cwd=lane)
        b = c.find_brief(p, self.tid)
        b.set_section(slanes.CLOSE_FIELDS, "NUMBERS: none: a docs change\n")
        c.save_brief(p, b)
        got = json.loads(self.fm("audit", "prep", self.tid, "--json", cwd=lane).stdout)
        with open(got["briefs"][0] if got.get("briefs") else got["brief"]) as f:
            brief = f.read()
        self.assertNotIn("Pre-audit (mechanical", brief, "no finding: the part the note used to ride in is absent")
        self.assertIn("plugin/hooks/README.md", brief)
        self.assertIn(slanes.SPEED_NOTE.split("{hot}")[0], brief)


class AuditReadyRoutine(AuditPrepBase):
    """T-7943: sampo audit ready ID runs sampo gates ID, then sampo audit prep ID, and names the one reviewer to start."""

    def test_ready_runs_gates_then_prep_and_names_the_reviewer_for_its_brief(self):
        lane, p = self.round_two_lane()
        got = json.loads(self.fm("audit", "ready", self.tid, "--json", cwd=lane).stdout)
        self.assertEqual(got["task"], self.tid)
        self.assertTrue(got["gates"])  # the gates the done check will require, from sampo gates
        self.assertEqual(len(got["briefs"]), 1)
        brief = got["briefs"][0]
        self.assertTrue(os.path.isfile(brief))  # the brief audit prep wrote
        self.assertTrue(got["reviewer"].startswith(f'Run one sampo:reviewer subagent with the prompt '
                                                   f'"Read {brief} and do the review it describes."'))

    def test_ready_prints_the_gates_the_brief_and_the_next_line(self):
        lane, p = self.round_two_lane()
        out = self.fm("audit", "ready", self.tid, cwd=lane).stdout
        self.assertIn(f"sampo audit ready {self.tid}: gates for", out)
        self.assertIn("audit prep: ", out)
        self.assertIn("Next: Run one sampo:reviewer subagent", out)
        self.assertIn(f"sampo task audit {self.tid} <lens>", out)

    def test_ready_stops_at_the_first_refusal_and_writes_no_brief(self):
        lane, p = self.round_two_lane()
        r = self.fm("audit", "ready", "T-9999", cwd=lane, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("stopped at `sampo gates T-9999`", r.stdout + r.stderr)  # gates refused: prep never ran
        self.assertFalse(os.path.exists(os.path.join(p.dir, "audits", "T-9999.review.md")))

    def test_ready_refuses_an_argument_that_is_not_a_task_id(self):
        lane, p = self.round_two_lane()
        r = self.fm("audit", "ready", "../escape", cwd=lane, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("needs a task id", r.stdout + r.stderr)

    def test_ready_hand_off_saves_the_reviewers_reply_as_prep_does(self):  # review 1: prep's save step must not be dropped
        lane, p = self.round_two_lane()
        got = json.loads(self.fm("audit", "ready", self.tid, "--json", cwd=lane).stdout)
        self.assertIn(f"sampo research add {self.tid}-review --from-agent", got["reviewer"])

    def test_ready_refuses_a_flag_it_would_silently_ignore(self):  # review 1: --rehearse would still stamp a review round
        lane, p = self.round_two_lane()
        r = self.fm("audit", "ready", self.tid, "--rehearse", cwd=lane, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("takes only a task id", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(p.dir, "audits", f"{self.tid}.review.md")))

    def test_ready_runs_its_steps_in_the_project_it_names_not_the_cwd(self):  # review 1: -p must reach the child verbs
        lane, p = self.round_two_lane()
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        got = json.loads(self.fm("-p", p.slug, "audit", "ready", self.tid, "--json", cwd=elsewhere).stdout)
        self.assertEqual(got["task"], self.tid)
        self.assertTrue(got["gates"])


class PilotAccepted(AuditPrepBase):  # T-9639: a lane the pilot accepted at its tip gets no second review brief
    def accepted(self, lane, p, tip=None):
        b = c.find_brief(p, self.tid)
        b.meta["pilot_outcome"] = "accepted"
        b.meta["accepted_tip"] = tip or self.git("rev-parse", "HEAD", cwd=lane).strip()
        b.meta["pilot_reason"] = "accepted; MEDIUM findings deferred to T-0042"
        c.save_brief(p, b)

    def test_prep_says_it_is_accepted_and_briefs_no_reviewer(self):
        lane, p = self.round_two_lane()
        self.accepted(lane, p)
        r = self.fm("audit", "prep", self.tid, cwd=lane)
        self.assertIn("already accepted by the lane pilot", r.stdout)
        self.assertIn("T-0042", r.stdout)
        self.assertNotIn("audits/", r.stdout, "no brief written")
        r = self.fm("audit", "prep", self.tid, "--again", cwd=lane)
        self.assertNotIn("already accepted by the lane pilot", r.stdout)

    def test_a_tip_past_the_accepted_one_is_briefed_as_before(self):
        lane, p = self.round_two_lane()
        self.accepted(lane, p, tip=self.git("rev-parse", "HEAD~1", cwd=lane).strip())
        r = self.fm("audit", "prep", self.tid, cwd=lane)
        self.assertNotIn("already accepted by the lane pilot", r.stdout)


if __name__ == "__main__":
    import unittest
    unittest.main()
