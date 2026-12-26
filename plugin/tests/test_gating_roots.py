"""T-10417: a stalled root that gates over 20 open tasks shows on the status (a Gating line in Hygiene), so the pile
regrows visibly. A root gates the open tasks that depend on it transitively (depends_on closure, cycle-safe, through
open tasks only, as open_deps reads a closed dependency as met); it is stalled when it is blocked, or open and
untouched for over 24 h; a fresh open root is not."""
import subprocess
import unittest
from contextlib import chdir
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes, serve

OLD = "2026-01-01T00:00:00Z"  # long untouched


def brief(tid, status="queued", deps=(), updated=None):
    meta = {"id": tid, "status": status, "depends_on": list(deps), "priority": "normal", "type": "FIX", "tier": "S",
            "created": OLD, "updated": c.now() if updated is None else updated}
    return c.Brief(meta, [], f"# {tid} title\n", [])


def chain(root, n, prefix="D"):
    """n open tasks, each depending on the one before it, the first on root: n dependents gated by root."""
    out, prev = [], root
    for i in range(n):
        out.append(brief(f"{prefix}{i}", deps=[prev]))
        prev = f"{prefix}{i}"
    return out


def gating(briefs):
    open_ids = {b.id for b in briefs if b.status not in ("done", "dropped")}
    return {g["id"]: g for g in c.gating_roots(briefs, open_ids)}


class GatingRoots(unittest.TestCase):
    def test_chain_counts_transitive_dependents(self):
        briefs = [brief("R", status="blocked", updated=OLD)] + chain("R", 25)
        g = gating(briefs)
        self.assertEqual(set(g), {"R"})
        self.assertEqual(g["R"]["gates"], 25)
        self.assertEqual(g["R"]["why"], "blocked")

    def test_threshold_is_over_twenty(self):
        self.assertNotIn("R", gating([brief("R", status="blocked", updated=OLD)] + chain("R", 20)))
        self.assertIn("R", gating([brief("R", status="blocked", updated=OLD)] + chain("R", 21)))

    def test_overlapping_roots_each_count_their_own_closure(self):
        # R1 and R2 both gate the same 21 tasks through a shared middle task M
        briefs = [brief("R1", status="blocked", updated=OLD), brief("R2", status="blocked", updated=OLD),
                  brief("M", deps=["R1", "R2"], updated=OLD)] + chain("M", 20)
        g = gating(briefs)
        self.assertEqual(g["R1"]["gates"], 21)
        self.assertEqual(g["R2"]["gates"], 21)
        self.assertNotIn("M", g)  # 20 gated: under the threshold

    def test_cycle_terminates_and_never_counts_itself(self):
        # A and B depend on each other; 21 tasks hang off A
        briefs = [brief("A", status="blocked", deps=["B"], updated=OLD), brief("B", deps=["A"])] + chain("A", 21)
        g = gating(briefs)
        self.assertIn("A", g)
        self.assertEqual(g["A"]["gates"], 22)  # the 21 chain tasks plus B; A is not its own dependent

    def test_fresh_open_root_is_excluded_but_fresh_blocked_is_not(self):
        self.assertNotIn("R", gating([brief("R", updated=c.now())] + chain("R", 25)))
        self.assertIn("R", gating([brief("R", status="blocked", updated=c.now())] + chain("R", 25)))

    def test_long_untouched_open_root_counts_as_stalled(self):
        g = gating([brief("R", updated=OLD)] + chain("R", 25))
        self.assertEqual(g["R"]["why"], "untouched")

    def test_closed_dependents_do_not_count(self):
        # 19 open dependents and 2 done ones that also wait on R: 19 is under the threshold
        closed = [brief("K1", status="done", deps=["R"]), brief("K2", status="dropped", deps=["R"])]
        self.assertNotIn("R", gating([brief("R", status="blocked", updated=OLD)] + chain("R", 19) + closed))
        self.assertEqual(gating([brief("R", status="blocked", updated=OLD)] + chain("R", 21) + closed)["R"]["gates"], 21)

    def test_fresh_active_root_is_being_worked_not_stalled(self):
        self.assertNotIn("R", gating([brief("R", status="active", updated=c.now())] + chain("R", 25)))

    def test_active_root_untouched_for_a_day_is_stalled(self):  # its lane stopped: "untouched over 24 h"
        self.assertEqual(gating([brief("R", status="active", updated=OLD)] + chain("R", 25))["R"]["why"], "untouched")

    def test_deferred_root_is_parked_on_purpose_not_stalled(self):
        self.assertNotIn("R", gating([brief("R", status="deferred", updated=OLD)] + chain("R", 25)))

    def test_done_root_is_not_listed(self):
        self.assertNotIn("R", gating([brief("R", status="done", updated=OLD)] + chain("R", 25)))

    def test_bitset_pass_matches_a_plain_walk_on_random_graphs(self):
        # the reference is the plain walk: every open task reachable down the dependents, cycles included
        import random
        rng = random.Random(10417)
        checked = 0
        for _ in range(30):
            n = 120
            ids = [f"N{i}" for i in range(n)]
            briefs = []
            for i, tid in enumerate(ids):
                deps = rng.sample(ids, rng.randint(0, 3)) if rng.random() < 0.9 else []
                status = "done" if rng.random() < 0.1 else rng.choice(["queued", "blocked"])
                briefs.append(brief(tid, status=status, deps=deps, updated=OLD))
            open_ids = {b.id for b in briefs if b.status != "done"}
            kids = {}
            for b in briefs:
                if b.id in open_ids:
                    for d in b.meta["depends_on"]:
                        kids.setdefault(d, []).append(b.id)
            want = {}
            for b in briefs:
                if b.id not in open_ids or b.status == "done":
                    continue
                seen, todo = set(), [b.id]
                while todo:
                    for k in kids.get(todo.pop(), ()):
                        if k != b.id and k not in seen:
                            seen.add(k)
                            todo.append(k)
                want[b.id] = len(seen)
            got = {g["id"]: g["gates"] for g in c.gating_roots(briefs, open_ids)}
            # every brief is untouched since OLD, so each open one is stalled: those over the threshold, same counts
            self.assertEqual(got, {k: v for k, v in want.items() if v > c.GATE_OVER})
            checked += len(got)
        self.assertGreater(checked, 100)  # the graphs are dense enough that the comparison means something

    def test_live_sized_graph_is_one_pass_not_a_walk_per_root(self):
        # 135 stalled roots, each gating a chain of 21 open tasks (about the live shape): one timed pass
        import time
        briefs = []
        for r in range(135):
            briefs.append(brief(f"R{r}", status="blocked", updated=OLD))
            briefs += chain(f"R{r}", 21, prefix=f"C{r}-")
        start = time.perf_counter()
        found = c.gating_roots(briefs, {b.id for b in briefs})
        elapsed = time.perf_counter() - start
        print(f"gating_roots on {len(briefs)} tasks: {elapsed * 1000:.1f} ms, {len(found)} roots")
        self.assertEqual(len(found), 135)
        self.assertLess(elapsed, 1.0)

    def test_long_dependency_chain_is_fast_in_both_file_orders(self):
        # Older work can depend on a later filing. Reversed files used to send each new leaf
        # separately through every ancestor of the chain on every status refresh.
        import time
        tasks = [brief("root", status="blocked")] + chain("root", 3500)
        ids = {b.id for b in tasks}
        elapsed = []
        for order in (tasks, tasks[::-1]):
            start = time.process_time()
            result = c.gating_roots(order, ids)
            elapsed.append(time.process_time() - start)
            self.assertEqual([(g["id"], g["gates"]) for g in result], [("root", 3500)])
        print(f"gating CPU seconds, forward and reversed: {elapsed}")
        self.assertLess(max(elapsed), 1.0, elapsed)

    def test_status_line_is_one_line_sorted_and_capped(self):
        briefs = [brief("R1", status="blocked", updated=OLD)] + chain("R1", 30, prefix="X")
        briefs += [brief("R2", status="blocked", updated=OLD)] + chain("R2", 22, prefix="Y")
        briefs += [brief("R3", status="blocked", updated=OLD)] + chain("R3", 23, prefix="Z")
        briefs += [brief("R4", status="blocked", updated=OLD)] + chain("R4", 24, prefix="W")
        line = c.gating_line(c.gating_roots(briefs, {b.id for b in briefs}))
        self.assertTrue(line.startswith("Gating: R1 gates 30 open"), line)
        self.assertNotIn("\n", line)
        for rid in ("R1", "R2", "R3", "R4"):  # every root gating over the threshold is named, none counted as "more"
            self.assertIn(f"{rid} gates", line)
        self.assertNotIn("more", line)
        self.assertIsNone(c.gating_line([]))


class GatingLane(ForemanTestCase):
    """Only disposable repositories and task files. The command never starts a worker."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.home_lanes = Path(self.repo + ".lanes")
        self.base = self.git_read("rev-parse", "HEAD")

    def git_read(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def root(self, n, count=21, status="planned", *, scope=None, **meta):
        tid = f"T-{n:04}"
        b = c.Brief.new(tid, f"Root {n}", "FIX", "S", status=status, now=OLD, scope=scope or [f"{n}.py"])
        b.add_ac("confirmed", "test -e marker")
        b.add_step("repair")
        b.meta.update(meta)
        c.save_brief(self.p, b, touch=False)
        for i in range(count):
            leaf = c.Brief.new(f"T-{1000 + n * 100 + i}", f"child {i}", "FIX", "S", depends=[tid])
            c.save_brief(self.p, leaf, touch=False)
        return b

    def snapshot(self):
        return {path.relative_to(self.p.dir): (c.brief_revision(path), path.read_bytes())
                for path in Path(self.p.dir).rglob("*") if path.is_file()}

    def create(self, dry=False):
        from sampo import cli
        with chdir(self.repo), mock.patch.object(cli, "out", side_effect=lambda args, data, text: data):
            return lanes.cmd_lane(SimpleNamespace(action="new", gating=True, dry=dry, json=True))

    def integration(self):
        self.git_read("switch", "-q", "-c", "foreman/build")
        self.git_read("commit", "--allow-empty", "-m", "integration tip")
        setting = Path(self.p.dir, "run.integration-branch")
        c.write_atomic(str(setting), "foreman/build\n")
        return setting

    def test_integration_preview_and_creation_use_the_checked_out_build_tip(self):
        b = self.root(1)
        self.integration()
        head = self.git_read("rev-parse", "HEAD")
        self.assertNotEqual(head, self.base)
        before = self.snapshot()
        preview = self.fm_json("lane", "new", "--gating", "--dry")
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.home_lanes.exists())
        made = self.fm_json("lane", "new", "--gating")
        row, = c.ledger_events(self.p, ("lane_new", "lane_builder", "run_lane", "lane_start"))
        for result in (preview, made, row["data"]):
            self.assertEqual((result["base_branch"], result["base"]), ("foreman/build", head))
        self.assertEqual(self.git_read("-C", made["path"], "rev-parse", "HEAD"), head)
        self.assertEqual(c.find_brief(self.p, b.id).meta["base"], head)

    def test_integration_invalid_settings_never_fall_back_to_main(self):
        self.root(1)
        path = Path(self.p.dir, "run.integration-branch")
        for value in (b"", b"../main", b"main\nother", b"main" + b" " * 256 + b"other", b"\xff", b"foreman/build"):
            path.write_bytes(value)
            with self.subTest(value=value), self.assertRaises(c.PolicyError):
                self.create()
        path.unlink()
        path.symlink_to("missing")
        with self.assertRaises(c.PolicyError):
            self.create()
        path.with_name("missing").write_text("main\n")
        with self.assertRaises(c.PolicyError):
            self.create()
        self.assertFalse(self.home_lanes.exists())

    def test_integration_rejects_paused_feature_detached_and_behind_checkouts(self):
        self.root(1)
        self.integration()
        with mock.patch.object(c, "panicked", return_value=True), self.assertRaises(c.PolicyError):
            self.create()
        c.update_meta(self.p, paused=True)
        with self.assertRaises(c.PolicyError):
            self.create()
        c.update_meta(self.p, paused=False)
        self.git_read("switch", "-q", "-c", "feature")
        with self.assertRaises(c.PolicyError):
            self.create()
        self.git_read("switch", "-q", "--detach", "HEAD")
        with self.assertRaises(c.PolicyError):
            self.create()
        self.git_read("switch", "-q", "main")
        self.git_read("commit", "--allow-empty", "-m", "new default")
        self.git_read("switch", "-q", "foreman/build")
        with self.assertRaises(c.PolicyError):
            self.create()
        self.assertFalse(self.home_lanes.exists())

    def test_integration_preview_rechecks_setting_and_pause_after_a_scan(self):
        self.root(1)
        setting = self.integration()
        def change(*args):
            if pause:
                c.update_meta(self.p, paused=True)
            else:
                c.write_atomic(str(setting), "foreman/build\n")
        for pause in (False, True):
            with mock.patch.object(lanes, "_gating_skip", side_effect=change), mock.patch.object(lanes.sys, "stderr"):
                self.assertEqual(self.create(dry=True), 2)
            self.assertFalse(self.home_lanes.exists())

    def test_integration_rejects_a_different_file_opened_between_checks(self):
        setting = self.integration()
        old = lanes._gating_setting(setting)
        c.write_atomic(str(setting), "foreman/build\n")
        self.assertIsNone(lanes._integration_branch(setting, expected=old))
        self.assertEqual(lanes._integration_branch(setting, expected=lanes._gating_setting(setting)), "foreman/build")

    def test_integration_uses_the_local_copy_of_origins_default_when_it_is_not_main(self):
        self.root(1)
        self.git_read("branch", "-m", "trunk")
        self.git_read("update-ref", "refs/remotes/origin/trunk", "HEAD")
        self.git_read("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        self.integration()
        self.assertEqual(self.create(dry=True)["base_branch"], "foreman/build")
        self.git_read("branch", "-D", "trunk")
        with self.assertRaises(c.PolicyError):
            self.create()
        self.assertFalse(self.home_lanes.exists())

    def test_orphan_audit_reads_origins_default_when_it_is_not_main(self):
        # T-13614: _orphan_base reads origin/HEAD through _landing_default; the gating test above never reaches it. Without
        # the origin/HEAD read the default is main, which no longer exists, and the audit raises instead of comparing.
        self.git_read("branch", "-m", "trunk")
        self.git_read("update-ref", "refs/remotes/origin/trunk", "HEAD")
        self.git_read("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        self.assertEqual(lanes._orphan_base(self.p, self.repo), ("trunk", self.base))
        self.integration()
        self.assertEqual(lanes._orphan_base(self.p, self.repo)[0], "foreman/build")

    def test_integration_setting_appearance_replacement_or_removal_stops_before_checkout(self):
        self.root(1)
        setting = Path(self.p.dir, "run.integration-branch")
        def change(*args):
            if remove:
                setting.unlink()
            else:
                c.write_atomic(str(setting), "main\n")
            return "", ""
        for remove in (False, False, True):
            with mock.patch.object(lanes, "cargo_hold", side_effect=change):
                with self.assertRaisesRegex(c.PolicyError, "changed"):
                    self.create()
                self.assertFalse(self.home_lanes.exists())

    def test_integration_replacement_during_setup_leaves_checkout_unbound_even_if_head_matches(self):
        b = self.root(1)
        setting = self.integration()
        def replace(*args):
            c.write_atomic(str(setting), "foreman/build\n")
        with mock.patch.object(lanes, "_automation_step", side_effect=replace):
            with self.assertRaisesRegex(c.PolicyError, "changed"):
                self.create()
        self.assertFalse(c.find_brief(self.p, b.id).meta.get("lane"))
        self.assertEqual(self.git_read("rev-parse", "foreman/" + b.id), self.git_read("rev-parse", "HEAD"))
        self.assertEqual(c.ledger_events(self.p, ("lane_new",)), [])

    def test_integration_default_advancing_to_a_contained_commit_stops_before_checkout(self):
        self.root(1)
        self.integration()
        def move(*args):
            self.git_read("branch", "-f", "main", "HEAD")
            return "", ""
        with mock.patch.object(lanes, "cargo_hold", side_effect=move):
            with self.assertRaisesRegex(c.PolicyError, "changed"):
                self.create()
        self.assertFalse(self.home_lanes.exists())

    def test_dry_selects_highest_ready_gate_and_never_mutates_or_starts_anything(self):
        self.root(1, 30, "blocked")
        self.root(2, 21)
        best = self.root(3, 24)
        self.root(4, 29, "active")
        self.root(5, 20)
        self.root(6, 27, depends_on=["T-0001"])
        old = self.snapshot()
        report = self.fm_json("lane", "new", "--gating", "--dry")
        after = self.snapshot()
        self.assertEqual([path for path in old.keys() | after.keys() if old.get(path) != after.get(path)], [])
        self.assertEqual(report["id"], best.id)
        self.assertEqual(report["gates"], 24)
        self.assertEqual(report["base"], self.base)
        self.assertTrue(report["dry"])
        self.assertEqual([s["id"] for s in report["skipped"]], ["T-0001", "T-0004", "T-0006"])
        self.assertFalse(self.home_lanes.exists())
        self.assertEqual(self.git_read("branch", "--format=%(refname:short)"), "main")

    def test_create_one_lane_from_trunk_with_bound_base_but_no_focus_or_automatic_worker(self):
        b = self.root(1, 22)
        self.root(2, 21)
        result = self.fm_json("lane", "new", "--gating")
        self.assertEqual((result["id"], result["base"], result["gates"]), (b.id, self.base, 22))
        lane = self.home_lanes / b.id
        self.assertEqual(Path(result["path"]), lane)
        self.assertEqual(self.git_read("-C", str(lane), "rev-parse", "HEAD"), self.base)
        self.assertEqual(self.git_read("rev-parse", "foreman/" + b.id), self.base)
        self.assertFalse((self.home_lanes / "T-0002").exists())
        cur = c.find_brief(self.p, b.id)
        self.assertEqual(cur.meta["base"], self.base)
        self.assertEqual(cur.meta["base_tree"], self.git_read("rev-parse", "HEAD^{tree}"))
        self.assertEqual(cur.status, "planned")
        self.assertFalse(cur.meta.get("builder") or cur.meta.get("lane_started"))
        row, = c.ledger_events(self.p, ("lane_new", "lane_builder", "run_lane", "lane_start", "focus"))
        self.assertEqual(row["event"], "lane_new")
        self.assertEqual((row["task"], row["data"]["base"], row["data"]["gates"]), (b.id, self.base, 22))

    def test_occupied_branch_or_path_never_reset_prune_or_reuse(self):
        a = self.root(1, 26)
        b = self.root(2, 25)
        self.git_read("branch", "foreman/" + a.id)
        self.git_read("commit", "--allow-empty", "-m", "next")
        lane = self.home_lanes / b.id
        lane.mkdir(parents=True)
        keep = lane / "keep"
        keep.write_text("preserve")
        report = self.fm_json("lane", "new", "--gating")
        self.assertIsNone(report["id"])
        self.assertEqual(len(report["skipped"]), 2)
        self.assertEqual(self.git_read("rev-parse", "foreman/" + a.id), self.base)
        self.assertEqual(keep.read_text(), "preserve")
        self.assertFalse(c.find_brief(self.p, b.id).meta.get("lane"))

    def test_nontrunk_lanes_and_conflicting_flags_cannot_create(self):
        b = self.root(1)
        for extras in ([b.id], ["--all"], ["--spike"], ["--force", "skip"], ["--no-verify"], ["--dry-run"]):
            with self.subTest(extras=extras):
                self.assertNotEqual(self.fm("lane", "new", "--gating", *extras, check=False).returncode, 0)
        self.assertNotEqual(self.fm("lane", "rm", b.id, "--gating", check=False).returncode, 0)
        self.git_read("switch", "-q", "-c", "other")
        self.assertNotEqual(self.fm("lane", "new", "--gating", check=False).returncode, 0)
        self.assertFalse(self.home_lanes.exists())

    def test_landed_root_and_broken_worktree_registration_are_skipped_without_pruning(self):
        done, occupied, ready = self.root(1, 30), self.root(2, 28), self.root(3, 26)
        self.git_read("commit", "--allow-empty", "-m", f"Merge {done.id}: earlier work")
        path = self.home_lanes / occupied.id
        self.git_read("worktree", "add", "-q", "--detach", str(path), "HEAD")
        # Retain a registered path whose folder is temporarily absent. It can be on an offline drive.
        path.rename(self.home_lanes / "unavailable")
        result = self.fm_json("lane", "new", "--gating")
        self.assertEqual(result["id"], ready.id)
        self.assertEqual([x["id"] for x in result["skipped"]], [done.id, occupied.id])
        self.assertIn(f"worktree {path}", self.git_read("worktree", "list", "--porcelain"))
        self.assertFalse(path.exists())

    def test_lanes_cannot_allocate_a_second_root_and_the_first_reserves_a_slot(self):
        first = self.root(1, 22)
        self.root(2)
        c.update_meta(self.p, builders=1)
        result = self.create()
        self.assertEqual(result["id"], first.id)
        self.assertNotEqual(self.fm("lane", "new", "--gating", check=False, cwd=result["path"]).returncode, 0)
        with self.assertRaisesRegex(c.PolicyError, "reserved"):
            self.create()
        self.assertFalse((self.home_lanes / "T-0002").exists())

    def test_all_candidates_share_one_branch_scan_and_no_per_task_git_log(self):
        for n in range(1, 5):
            b = self.root(n)
            self.git_read("branch", "foreman/" + b.id)
        with mock.patch.object(c, "_git", wraps=c._git) as git, mock.patch.object(lanes, "_git", wraps=lanes._git) as lane_git:
            result = self.create()
        self.assertIsNone(result["id"])
        commands = [call.args[1] for call in git.call_args_list + lane_git.call_args_list]
        self.assertEqual(commands.count("for-each-ref"), 1)
        self.assertNotIn("show-ref", commands)
        self.assertEqual(commands.count("log"), 1)

    def test_even_a_refused_preview_writes_no_locks_receipts_or_views(self):
        self.root(1)
        c.update_meta(self.p, paused=True)
        old = self.snapshot()
        result = self.fm("lane", "new", "--gating", "--dry", check=False)
        self.assertNotEqual(result.returncode, 0)
        after = self.snapshot()
        self.assertEqual([path for path in old.keys() | after.keys() if old.get(path) != after.get(path)], [])
        self.assertFalse(self.home_lanes.exists())

    def test_missing_contract_review_recovery_and_hidden_members_are_not_fresh_work(self):
        b = self.root(1)
        meta = c.read_meta(self.p)
        for fields in ({"changes_asked": "review"}, {"lead_claim": "reserved"}, {"review_tree": "123"},
                       {"builder": OLD}, {"run_claim": "reserved"}, {"lane_stop": "merged"},
                       {"kept_branch": "saved"}, {"lane": "absent"}, {"batched_in": "T-4"},
                       {"confirm": "yes"}, {"status": "verifying"}, {"scope": ["*.py"]}):
            with self.subTest(fields=fields):
                held = b.copy()
                held.meta.update(fields)
                self.assertTrue(lanes._gating_skip(self.p, held, {b.id: held}, meta, set()))
        self.assertTrue(lanes._gating_skip(self.p, b, {b.id: b}, meta, {"1.py::parse"}))
        self.assertFalse(lanes._gating_skip(self.p, b, {b.id: b}, meta, {"2.py"}))
        b.set_section("Acceptance criteria", "")
        self.assertTrue(lanes._gating_skip(self.p, b, {b.id: b}, meta, set()))

    def test_held_starts_never_create_a_checkout(self):
        from sampo import contract
        self.root(1)
        for gate, name, answer in ((contract, "over", "spend"), (lanes, "start_strain", "load"),
                                   (lanes, "cargo_hold", ("disk", "")), (lanes, "builders_cap", 0),
                                   (lanes, "_lease_clashes", ["1.py"]), (lanes, "_brief_gaps", ["approval"])):
            with self.subTest(gate=name), mock.patch.object(gate, name, return_value=answer):
                with self.assertRaises(c.PolicyError):
                    self.create()
                self.assertFalse(self.home_lanes.exists())

    def test_moving_trunk_during_setup_keeps_an_unbound_checkout_at_the_pinned_commit(self):
        b = self.root(1)
        def advance(*args):
            self.git_read("commit", "--allow-empty", "-m", "advance")
        with mock.patch.object(lanes, "_automation_step", side_effect=advance):
            with self.assertRaisesRegex(c.PolicyError, "changed"):
                self.create()
        self.assertFalse(c.find_brief(self.p, b.id).meta.get("lane"))
        self.assertEqual(self.git_read("rev-parse", "foreman/" + b.id), self.base)
        self.assertNotEqual(self.git_read("rev-parse", "HEAD"), self.base)
        self.assertEqual(c.ledger_events(self.p, ("lane_new",)), [])

    def test_an_in_place_claim_change_at_admission_preserves_the_new_owner(self):
        b = self.root(1)
        def acquire(*args):
            path = Path(b.path)
            path.write_text(path.read_text().replace("status: planned", "status: planned\nrun_claim: competing"))
            return "", ""
        with mock.patch.object(lanes, "cargo_hold", side_effect=acquire):
            with self.assertRaisesRegex(c.PolicyError, "changed"):
                self.create()
        self.assertEqual(c.find_brief(self.p, b.id).meta.get("run_claim"), "competing")
        self.assertFalse(self.home_lanes.exists())


class GatingStatus(ForemanTestCase):
    """The line reaches STATE.md's Hygiene (inside the 60-line cap) and each serve unit's status."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_render_state_prints_the_line_in_hygiene_within_the_cap(self):
        sd = c.state_dict(self.p)
        sd["gating"] = [{"id": "T-1", "gates": 25, "why": "untouched", "days": 12}]
        lines = c.render_state(sd).splitlines()
        self.assertIn("Gating: T-1 gates 25 open, untouched 12d", lines)
        self.assertLess(lines.index("## Hygiene"), lines.index("Gating: T-1 gates 25 open, untouched 12d"))
        self.assertLess(lines.index("Gating: T-1 gates 25 open, untouched 12d"), lines.index("## Notes"))
        self.assertLessEqual(len(lines), 60)

    def test_real_tasks_through_state_dict(self):  # a blocked root with 21 open tasks that depend on it
        self.fm("task", "new", "Root task", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s")
        self.fm("task", "block", "T-0001", "waiting on a human")
        for i in range(21):
            self.fm("task", "new", f"Child {i}", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s",
                    "--depends", "T-0001")
        g = c.state_dict(self.p)["gating"]
        self.assertEqual([(x["id"], x["gates"], x["why"]) for x in g], [("T-0001", 21, "blocked")])
        line = "Gating: T-0001 gates 21 open, blocked"
        self.assertIn(line, c.render_state(c.state_dict(self.p)))
        self.assertIn(line, self.fm("status").stdout.splitlines())
        self.assertEqual(self.fm_json("status")["gating"], g)

    def test_no_gating_no_line(self):
        self.assertFalse([x for x in c.render_state(c.state_dict(self.p)).splitlines() if x.startswith("Gating:")])

    def test_serve_status_prints_the_line_under_its_unit(self):
        row = {"project": "demo", "state": "active", "root": "/x", "active": None, "queue": 3, "serve_mode": False,
               "log": [], "blocking": None, "gating_line": "Gating: T-1 gates 25 open, blocked"}
        with mock.patch.object(serve, "status_rows", return_value=[row]):
            lines = serve.status_lines()
        self.assertEqual(lines[1], "  Gating: T-1 gates 25 open, blocked")


if __name__ == "__main__":
    unittest.main()
