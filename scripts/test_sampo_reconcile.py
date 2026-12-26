"""Offline regression cases for read-only Sampo inbox recovery."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import sampo_reconcile as sr


BRIEF = """---
id: T-1234
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
allow: []
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---
# private heading
## Raw request
> private request
## Acceptance criteria
## Steps
## Verification evidence
## Log
- 2026-01-01T00:00:00Z created
## Follow-ups captured
"""
MODULE = """import unittest
from pathlib import Path
Path("imported").write_text("never run tests during discovery")

class Base(unittest.TestCase):
    def test_old(self):
        self.assertTrue(True)

class Checks(Base):
    def helper(self):
        pass
"""


def method(name):
    return f"\n    def test_{name}(self):\n        self.assertEqual(2 + 2, 4)\n"


class Recovery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "state/projects/foreman-4a056f"
        self.tasks = self.project / "tasks"
        self.tasks.mkdir(parents=True)
        self.inbox = self.project / "INBOX.md"
        self.inbox.write_text("- T-1234 private title\n")
        self.brief = self.tasks / "T-1234-example.md"
        self.brief.write_text(BRIEF)
        self.module = self.root / "plugin/tests/test_example.py"
        self.module.parent.mkdir(parents=True)
        self.git("init", "-q", "--initial-branch=foreman/build")
        self.commit("initial baseline", MODULE)

    def git(self, *args, when="2026-03-01T00:00:00Z"):
        env = dict(sr._read_env(), GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
        return subprocess.check_output(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid", *args],
            cwd=self.root, env=env, text=True).strip()

    def commit(self, title, source, **kw):
        self.module.write_text(source)
        self.git("add", "plugin/tests")
        self.git("commit", "-qm", title, **kw)
        return self.git("rev-parse", "HEAD")

    def scan(self):
        return sr.inbox_recovery(self.root, self.project)

    def accepted(self, tip, tid="T-1234", **extra):
        data = {"accepted_tip": tip, "reviewed_tip": tip, **extra}
        text = BRIEF.replace("T-1234", tid).replace("status: captured", "status: blocked")
        header = "\n".join(f"{k}: {v}" for k, v in data.items())
        (self.tasks / (tid + "-example.md")).write_text(text.replace("priority: normal", header + "\npriority: normal"))

    def test_recovery_cli_loads_its_own_modules_in_an_isolated_interpreter(self):
        import sys
        run = subprocess.run([sys.executable, "-BI", sr.__file__, "--help"], cwd=self.root,
                             capture_output=True, text=True, timeout=15)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("--accepted-recovery", run.stdout)
        self.assertIn("--staged-recovery", run.stdout)

    def test_accepted_without_a_lane_still_needs_verification_on_the_current_build(self):
        tip = self.commit("private title", MODULE + method("new"))
        self.accepted(tip)
        self.git("revert", "--no-edit", tip)
        before = self.brief.read_bytes(), self.git("show-ref")
        with patch.object(sr, "_git", wraps=sr._git) as calls:
            report = sr.accepted_recovery(self.root, self.project)
        self.assertEqual(sum("rev-list" in c.args for c in calls.call_args_list), 1)
        self.assertEqual(report["head"], self.git("rev-parse", "HEAD"))
        self.assertTrue(report["recommendations_only"])
        self.assertEqual(report["tasks"]["T-1234"], dict(status="blocked", tip=tip, action="recheck", reasons=[]))
        self.assertNotIn("private", json.dumps(report))
        self.assertFalse((self.root / "imported").exists())
        self.assertEqual((self.brief.read_bytes(), self.git("show-ref")), before)

    def test_parked_retained_and_starting_assignments_all_require_an_owner_check(self):
        tip = self.git("rev-parse", "HEAD")
        markers = ("run_kept", "parked_tip", "parked_for", "run_claim", "builder_proc", "batched_in",
                   "claude_pid", "claude_starting", "pilot_pid", "builder", "batch", "batch_verify")
        for i, marker in enumerate(markers):
            self.accepted(tip, f"T-{1234 + i}", **{marker: "private"})
        report = sr.accepted_recovery(self.root, self.project)
        self.assertEqual(report["actions"], {"check_owner": len(markers)})
        self.assertNotIn("private", json.dumps(report))

    def test_different_reviews_returns_shared_tips_and_owners_are_not_plain_rechecks(self):
        tips = [self.commit("local", MODULE + method(f"x{i}")) for i in range(6)]
        self.accepted(tips[0])
        self.accepted(tips[0], "T-1235")
        self.accepted(tips[1], "T-1236", returned_tip=tips[0])
        self.accepted(tips[2], "T-1237", reviewed_tip=tips[1])
        self.accepted(tips[3], "T-1238", lane="/private/nonexistent")
        self.accepted(tips[4], "T-1239", worker_proc="private-worker")
        self.accepted(tips[5], "T-1240", changes_asked="private")
        self.accepted("a" * 40, "T-1241")
        self.accepted("malformed", "T-1242")
        report = sr.accepted_recovery(self.root, self.project)
        self.assertEqual(report["accepted_records"], 9)
        self.assertEqual((report["unreachable"], report["invalid"]), (1, 1))
        self.assertEqual(report["actions"], {"shared": 2, "changed": 2, "check_owner": 2, "held": 1})
        self.assertNotIn("private", json.dumps(report))

    def test_owner_inspection_does_not_hide_holds_or_other_recovery_reasons(self):
        tip = self.commit("new work", MODULE + method("new"))
        self.accepted(tip, worker_proc="private", changes_asked="private", reviewed_tip="private")
        self.accepted(tip, "T-1235", pilot_escalated="private", verify_gaps="private")
        report = sr.accepted_recovery(self.root, self.project)
        self.assertEqual(report["actions"], {"check_owner": 1, "held": 1})
        self.assertEqual(report["tasks"]["T-1234"]["reasons"], ["check_owner", "held", "shared", "changed"])
        self.assertEqual(report["tasks"]["T-1235"]["reasons"], ["held", "shared"])
        self.assertEqual(report["reason_counts"], {"check_owner": 1, "held": 2, "shared": 2, "changed": 1})
        self.assertNotIn("private", json.dumps(report))

    def test_a_moved_build_or_edited_accepted_brief_invalidates_the_whole_report(self):
        tip = self.git("rev-parse", "HEAD")
        self.accepted(tip)
        read = sr._git
        for moved in ("branch", "brief"):
            def change(*args, **kwargs):
                result = read(*args, **kwargs)
                if "rev-list" in args:
                    if moved == "branch":
                        self.commit("next", MODULE + method("next"))
                    else:
                        self.brief.write_text(self.brief.read_text() + "updated criterion\n")
                return result
            with self.subTest(moved=moved), patch.object(sr, "_git", side_effect=change), self.assertRaises(ValueError):
                sr.accepted_recovery(self.root, self.project)

    def test_branch_order_preserves_every_task_and_groups_shared_history_without_titles(self):
        self.git("switch", "-qc", "foreman/T-1234")
        first = self.commit("secret subject one", MODULE + method("one"))
        self.git("branch", "private-alias", first)
        self.git("switch", "-qc", "foreman/T-2345")
        second = self.commit("secret subject two", MODULE + method("two"))
        self.git("switch", "-qc", "foreman/T-3456", first)
        third = self.commit("secret subject three", MODULE + method("three"))
        self.git("update-ref", "refs/remotes/origin/foreman/T-4567", second)
        self.git("switch", "-q", "foreman/build")
        before = self.git("show-ref")
        with patch.object(sr, "_git", wraps=sr._git) as calls:
            order = sr.branch_order(self.root)
        self.assertEqual(self.git("show-ref"), before)
        self.assertEqual(sum("rev-list" in c.args for c in calls.call_args_list), 1)
        self.assertEqual((order["refs"], order["unique_tips"], order["independent_tips"], order["commits"]), (5, 3, 2, 3))
        tips = {row["tip"]: row for row in order["rows"]}
        self.assertEqual(tips[first]["refs"], 2)
        self.assertEqual(tips[second]["tasks"], ["T-2345", "T-4567"])
        self.assertEqual(tips[third]["tasks"], ["T-3456"])
        self.assertEqual(tips[first]["review_with"], sorted([second, third]))
        self.assertEqual(tips[second]["review_with"], [])
        self.assertNotIn("private-alias", json.dumps(order))
        self.assertNotIn("secret subject", json.dumps(order))
        self.assertNotIn("verified", json.dumps(order))

    def test_branch_order_empty_and_moving_inputs(self):
        self.assertEqual(sr.branch_order(self.root)["rows"], [])
        real = sr._git
        def change(folder, env, *args, **kw):
            result = real(folder, env, *args, **kw)
            if "rev-list" in args:
                self.git("branch", "-f", "late", "candidate")
            return result
        self.git("switch", "-qc", "candidate")
        self.commit("candidate", MODULE + method("candidate"))
        with patch.object(sr, "_git", side_effect=change), self.assertRaises(ValueError):
            sr.branch_order(self.root)

    def test_review_groups_exact_selectors_only_without_loading_worktree_or_changing_state(self):
        first = MODULE.replace("True", "False") + method("first")
        a = self.commit("T-1234: private subject\n\nprivate body", first)
        b = self.commit("private follow-up (T-1234)", first + method("later"))
        self.module.write_text("raise RuntimeError('the working copy is irrelevant')\n")
        before = {f: f.read_bytes() for f in self.project.rglob("*") if f.is_file()}
        index = (self.root / ".git/index").read_bytes()
        with patch("sampo_reconcile._git", wraps=sr._git) as trace:
            result = self.scan()
        self.assertTrue(result["review_only"] and result["history_is_not_completion"])
        self.assertEqual(result["candidates"], {"T-1234": [
            dict(sha=b, selectors=["test_example.Checks.test_later"], omitted_selectors=0),
            dict(sha=a, selectors=["test_example.Checks.test_first"], omitted_selectors=0)]})
        self.assertNotIn("private", json.dumps(result))
        self.assertEqual(before, {f: f.read_bytes() for f in self.project.rglob("*") if f.is_file()})
        self.assertEqual(index, (self.root / ".git/index").read_bytes())
        self.assertFalse((self.root / "imported").exists())
        self.assertEqual([call.args[2] for call in trace.call_args_list].count("log"), 1)
        self.assertLessEqual(len(trace.call_args_list), 8)

    def test_only_unique_fresh_captured_user_requests(self):
        self.commit("T-1234: first", MODULE + method("first"))
        for key, change in [
                ("captured", "planned"), ("source: user", "source: discovered"), ("depends_on: []", "depends_on: [T-1]"),
                ("allow: []", "allow: []\ninferred_deps: [T-1]"), ("scope: []", "scope: [plugin/lib]"),
                ("priority: normal", "owner: lead"), ("tier: M", "hold: stop"), ("tier: M", "lane: lane"),
                ("tier: M", "source: user"), ("type: FIX", "future_hold: unknown"), ("## Steps", "## Steps\n1. [ ] start"),
                ("## Acceptance criteria", "## Acceptance criteria\n- [ ] check"),
                ("## Verification evidence", "## Verification evidence\n- red"), ("id: T-1234", "id: T-99"),
                ("created\n", "created\n- 2026-01-01T00:00:01Z focused\n"), ("2026-01-01", "bad-date")]:
            with self.subTest(change=change):
                self.assertIsNone(sr._capture(BRIEF.replace(key, change), "T-1234"))
        self.inbox.write_text("- T-1234 item\n- T-1234 duplicate\n")
        self.assertEqual(self.scan()["eligible"], 0)
        self.inbox.write_text("- T-1234 item\n")
        duplicate = self.tasks / "T-1234-duplicate.md"
        duplicate.write_text(BRIEF)
        self.assertEqual(self.scan()["eligible"], 0)
        self.brief.unlink()
        duplicate.rename(self.project / "elsewhere")
        self.brief.symlink_to(self.project / "elsewhere")
        self.assertEqual(self.scan()["eligible"], 0)

    def test_no_pre_request_mixed_mention_partial_id_or_unlanded_commit(self):
        source = MODULE + method("before")
        self.commit("T-1234 old", source, when="2026-01-01T00:00:00Z")
        for i, title in enumerate(("T-12345 other", "mention T-1234 here", "T-1234 and T-1 share a fix",
                                   "T-1234: label\n\nSampo-Task: T-18", "fixup! issue (T-1234)")):
            source += method("more" + str(i))
            self.commit(title, source)
        self.git("checkout", "-qb", "private")
        self.commit("T-1234: side work", source + method("side"))
        self.assertEqual(self.scan()["candidates"], {})

    def test_revert_and_later_deleted_test_cannot_supply_a_check(self):
        source = MODULE + method("original")
        sha = self.commit("T-1234: first", source)
        self.git("revert", "--no-edit", sha)
        self.commit("another owner restores it", source)
        self.commit("T-1234: later", source + method("gone"))
        self.commit("no longer present", source)
        self.assertEqual(self.scan()["candidates"], {})

    def test_reintroduced_selector_does_not_imply_two_requests_have_the_same_test(self):
        self.inbox.write_text("- T-1234 item\n- T-1235 other\n")
        (self.tasks / "T-1235-other.md").write_text(BRIEF.replace("T-1234", "T-1235"))
        self.commit("T-1234: first", MODULE + method("same"))
        self.commit("remove test", MODULE)
        self.commit("T-1235: later", MODULE + method("same") + method("newer"))
        result = self.scan()
        self.assertEqual(set(result["candidates"]), {"T-1235"})
        self.assertEqual(result["candidates"]["T-1235"][0]["selectors"], ["test_example.Checks.test_newer"])

    def test_never_select_helpers_decorated_duplicate_or_existing_methods(self):
        self.commit("T-1234 add checks", MODULE + """
    def test_empty(self):
        pass
    @unittest.skip('skip')
    def test_skip(self):
        assert False
    def test_shadowed(self):
        assert False
    test_shadowed = None
    def test_skipped(self):
        self.skipTest('later')
        assert False
    def test_old(self):
        assert False
    def test_duplicate(self):
        assert False
    def test_duplicate(self):
        assert True
    def helper2(self):
        def test_inner(self):
            assert True

class Unrelated:
    def test_fake(self):
        assert True
""" + method("also_fake"))
        self.assertEqual(self.scan()["candidates"], {})
        self.commit("T-1234 broken", "def invalid?\n")
        self.assertEqual(self.scan()["candidates"], {})
        self.commit("T-1234 unreadable parent", MODULE + method("cannot_compare"))
        self.assertEqual(self.scan()["candidates"], {})

    def test_no_claim_after_inbox_or_build_changes_during_read(self):
        source = MODULE + method("original")
        self.commit("T-1234: first", source)
        original = sr._new_selectors

        def edit_capture(*args):
            self.brief.write_text(BRIEF.replace("private request", "different request"))
            return original(*args)

        def edit_head(*args):
            self.commit("another revision", source + method("extra"))
            return original(*args)

        for change in (edit_capture, edit_head):
            with self.subTest(change=change), patch.object(sr, "_new_selectors", change), self.assertRaises(ValueError):
                self.scan()

    def test_object_batches_keep_late_tests_and_detect_reintroduced_checks(self):
        self.inbox.write_text("- T-1234 item\n- T-1235 other\n")
        (self.tasks / "T-1235-other.md").write_text(BRIEF.replace("T-1234", "T-1235"))
        self.commit("T-1234: first", MODULE + method("same") + method("first"))
        self.commit("remove", MODULE + method("first"))
        self.commit("T-1235: later", MODULE + method("first") + method("same") + method("last"))
        calls = []
        real = sr._git

        def observe(root, env, *args, **kw):
            if args == ("cat-file", "--batch"):
                calls.append(kw["stdin"].splitlines())
            return real(root, env, *args, **kw)

        with patch.object(sr, "_BATCH_BYTES", 600, create=True), patch.object(sr, "_git", observe):
            checks = self.scan()["candidates"]
        self.assertEqual([len(group) for group in calls], [1] * 4)
        self.assertEqual(len({oid for batch in calls for oid in batch}), 4)
        self.assertEqual({tid: rows[0]["selectors"] for tid, rows in checks.items()},
                         {"T-1234": ["test_example.Checks.test_first"], "T-1235": ["test_example.Checks.test_last"]})

    def test_incomplete_object_metadata_and_truncated_batches_fail_closed(self):
        oid = b"a" * 40
        row = oid + b" blob 2\n"
        for meta, data in ((b"", b""), (row, row + b"x\n"), (row, row + b"xx\ny"),
                           (row.replace(oid, b"b" * 40), b""), (row, oid + b" blob 1\nx\n")):
            with self.subTest(meta=meta, data=data), self.assertRaises(ValueError):
                sr._test_blobs(lambda *args, **kw: meta if "--batch-check" in args else data, [oid])

    def test_total_scan_limit_rejects_a_partial_result_before_loading_content(self):
        oid = b"a" * 40

        def git(*args, **kw):
            self.assertEqual(args, ("cat-file", "--batch-check"))
            return oid + b" blob 3\n"

        with patch.object(sr, "_SCAN_BYTES", 2, create=True), self.assertRaises(ValueError):
            sr._test_blobs(git, [oid])

    def test_an_unreadable_version_hides_other_leads_in_its_module_only(self):
        self.commit("T-1234: broken", "invalid syntax[")
        self.commit("repair", MODULE)
        (self.module.parent / "test_sibling.py").write_text(MODULE + method("sibling"))
        self.commit("T-1234: later", MODULE + method("new"))
        names = self.scan()["candidates"]["T-1234"][0]["selectors"]
        self.assertIn("test_sibling.Checks.test_sibling", names)
        self.assertFalse(any(name.startswith("test_example.") for name in names))

    def staging_hold(self, tid="T-1234", tail="", criteria=""):
        text = BRIEF.replace("T-1234", tid).replace("status: captured", "status: blocked")
        text = text.replace("## Steps", criteria + "## Steps")
        log = "- 2026-03-02T00:00:00Z blocked: built in a fleet batch on the staging branch (review pending)\n"
        (self.tasks / (tid + "-example.md")).write_text(text.replace("## Follow-ups", log + tail + "## Follow-ups"))

    def test_staging_groups_side_commits_once_per_current_hold_and_never_imports_or_scores(self):
        self.staging_hold()
        self.staging_hold("T-1235", criteria="- [ ] private criterion — verify with `private-check`\n")
        base = self.git("rev-parse", "HEAD")
        self.git("checkout", "-qb", "batch")
        source = MODULE + method("new")
        self.commit("T-1234: new", source)
        self.commit("T-1234 follow up", source + method("second"))
        self.commit("T-1235: mixed with T-101", source + method("second") + method("mixed"))
        self.git("checkout", "-q", "foreman/build")
        self.git("merge", "--no-ff", "-qm", "T-9999 merge", "batch")
        head = self.git("rev-parse", "HEAD")
        self.module.write_text("broken syntax[")
        before = self.brief.read_bytes()
        result = sr.staged_recovery(self.root, self.project, base, head)
        self.assertEqual(result["tree"], self.git("rev-parse", "HEAD^{tree}"))
        self.assertTrue(result["review_only"])
        self.assertEqual((result["held"], result["matching_commits"], result["candidate_tasks"]), (2, 3, 1))
        self.assertEqual((result["multiple_commits"], result["missing_criteria"]), (1, 1))
        self.assertEqual(result["tasks"]["T-1235"]["criteria"], 1)
        self.assertEqual(result["tasks"]["T-1235"]["leads"], [])
        rows = result["tasks"]["T-1234"]["leads"]
        self.assertEqual(sorted(name for row in rows for name in row["selectors"]),
                         ["test_example.Checks.test_new", "test_example.Checks.test_second"])
        self.assertNotIn("private", json.dumps(result))
        self.assertFalse((self.root / "imported").exists())
        self.assertEqual(self.brief.read_bytes(), before)

    def test_staging_uses_latest_hold_rejects_reverts_and_pre_request_work(self):
        base = self.git("rev-parse", "HEAD")
        self.staging_hold(tail="- 2026-03-03T00:00:00Z set status=blocked\n")
        self.staging_hold("T-1235")
        source = MODULE + method("before")
        self.commit("T-1235: old", source, when="2025-01-01T00:00:00Z")
        self.commit("T-1234: stale", source + method("other"))
        sha = self.commit("T-1235: later", source + method("other") + method("gone"))
        self.git("revert", "--no-edit", sha)
        self.commit("another task restores it", source + method("other") + method("gone"))
        head = self.git("rev-parse", "HEAD")
        result = sr.staged_recovery(self.root, self.project, base, head)
        self.assertEqual(set(result["tasks"]), {"T-1235"})
        self.assertEqual(result["candidate_tasks"], 0)
        self.assertEqual(result["tasks"]["T-1235"]["excluded"], {"predates": 1, "reverted": 1})
        for a, b in ((base[:8], head), (head, base), (base, "HEAD"), (base, base)):
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                sr.staged_recovery(self.root, self.project, a, b)

    def test_staging_names_incomplete_modules_without_guessing_ownership(self):
        base = self.git("rev-parse", "HEAD")
        self.staging_hold()
        self.commit("T-1234: broken", "broken[")
        head = self.commit("T-1234: repair", MODULE + method("change"))
        result = sr.staged_recovery(self.root, self.project, base, head)
        self.assertEqual(result["candidate_tasks"], 0)
        self.assertEqual(result["scan"], dict(versions=3, parsed=2, incomplete_modules=["test_example"]))

    def test_staging_rejects_duplicate_changed_and_linked_briefs(self):
        base = self.git("rev-parse", "HEAD")
        self.staging_hold()
        head = self.commit("T-1234: change", MODULE + method("changed"))
        other = self.tasks / "T-1234-other.md"
        other.write_bytes(self.brief.read_bytes())
        with self.assertRaises(ValueError):
            sr.staged_recovery(self.root, self.project, base, head)
        other.unlink()

        original = sr._staged_holds

        def update(*args):
            snapshot = original(*args)
            self.staging_hold(tail="- 2026-03-04T00:00:00Z blocked: unrelated\n")
            return snapshot

        with patch.object(sr, "_staged_holds", update), self.assertRaises(ValueError):
            sr.staged_recovery(self.root, self.project, base, head)
        self.brief.unlink()
        self.brief.symlink_to(self.inbox)
        with self.assertRaises(ValueError):
            sr.staged_recovery(self.root, self.project, base, head)

    def test_a_hold_arriving_during_git_discovery_is_in_the_snapshot(self):
        base = self.git("rev-parse", "HEAD")
        head = self.commit("T-1234: change", MODULE + method("changed"))
        original = sr._new_selectors

        def scan(*args):
            self.staging_hold()
            return original(*args)

        with patch.object(sr, "_new_selectors", scan):
            result = sr.staged_recovery(self.root, self.project, base, head)
        self.assertEqual(result["candidate_tasks"], 1)

    def test_large_staging_range_groups_whole_modules_and_preserves_owners(self):
        self.staging_hold()
        base = self.git("rev-parse", "HEAD")
        old = self.module
        first = MODULE + method("shared")
        self.commit("T-1234: first", first)
        self.module = old.with_name("test_middle.py")
        middle = "import unittest\nclass Checks(unittest.TestCase):\n" + method("middle")
        self.commit("T-1234: unrelated", middle)
        self.module = old
        self.commit("remove", MODULE)
        changed = MODULE + method("shared") + method("unowned")
        head = self.commit("T-1235: replacement", changed)
        baseline = sr.staged_recovery(self.root, self.project, base, head)
        calls = []
        real = sr._git

        def observe(root, env, *args, **kw):
            if args == ("cat-file", "--batch"):
                calls.append(kw["stdin"].splitlines())
            return real(root, env, *args, **kw)

        limit = max(len((MODULE + first + changed).encode()), len(middle.encode()))
        with patch.object(sr, "_SCAN_BYTES", limit), patch.object(sr, "_git", observe):
            result = sr.staged_recovery(self.root, self.project, base, head)
        self.assertEqual(result, baseline)
        self.assertEqual(result["scan"]["versions"], 4)
        self.assertEqual(result["tasks"]["T-1234"]["leads"][0]["selectors"], ["test_middle.Checks.test_middle"])
        self.assertEqual(len(result["tasks"]["T-1234"]["leads"]), 1)
        self.assertEqual(sorted(map(len, calls)), [1, 3])
        with patch.object(sr, "_SCAN_BYTES", limit - 1), self.assertRaises(ValueError):
            sr.staged_recovery(self.root, self.project, base, head)

    def test_unheld_duplicate_owner_cannot_supply_a_unique_staging_lead(self):
        self.staging_hold()
        base = self.git("rev-parse", "HEAD")
        self.commit("T-1234: first", MODULE + method("same"))
        self.commit("remove test", MODULE)
        head = self.commit("T-1235: replacement", MODULE + method("same"))
        result = sr.staged_recovery(self.root, self.project, base, head)
        self.assertEqual(result["candidate_tasks"], 0)
        self.assertEqual(result["held"], 1)

    def test_new_module_is_static_and_output_is_bounded(self):
        sentinel = self.root / "must-not-execute"
        self.module = self.module.with_name("test_fresh.py")
        source = MODULE.replace('"imported"', repr(str(sentinel)))
        self.commit("T-1234: add tests", source + "".join(method(str(n)) for n in range(20)))
        row, = self.scan()["candidates"]["T-1234"]
        self.assertEqual((len(row["selectors"]), row["omitted_selectors"]), (16, 5))
        self.assertFalse(sentinel.exists())
        self.module.rename(self.module.with_name("test_moved.py"))
        self.git("add", "-A", "plugin/tests")
        self.git("commit", "-qm", "T-1234 rename a suite")
        self.assertEqual(self.scan()["candidates"], {})


if __name__ == "__main__":
    unittest.main()
