"""T-7669: audit prep diffs a round-2 lane against the trunk point it merged from, not a stale base.

The main checkout can sit behind the trunk the lanes merge into (a detached or older checkout): its HEAD is then the
task's start, so the lane's base fell back to that start and every trunk commit the lane took in counted as the
lane's own change (42 files here, thousands on a real repo)."""
import json
import os
import subprocess

from test_hooks import HookCase
from sampo import core as c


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

    def prep_files(self, lane, p):
        self.fm("audit", "prep", self.tid, "--json", cwd=lane)
        with open(os.path.join(p.dir, "audits", f"{self.tid}.diff")) as f:
            return sorted(set(line.rstrip("\n").split(" b/", 1)[1] for line in f if line.startswith("diff --git a/")))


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
        self.assertTrue(got["reviewer"].startswith(f'Run one sampo:fm-reviewer subagent with the prompt '
                                                   f'"Read {brief} and do the review it describes."'))

    def test_ready_prints_the_gates_the_brief_and_the_next_line(self):
        lane, p = self.round_two_lane()
        out = self.fm("audit", "ready", self.tid, cwd=lane).stdout
        self.assertIn(f"sampo audit ready {self.tid}: gates for", out)
        self.assertIn("audit prep: ", out)
        self.assertIn("Next: Run one sampo:fm-reviewer subagent", out)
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


if __name__ == "__main__":
    import unittest
    unittest.main()
