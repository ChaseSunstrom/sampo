"""T-4635: one view of a task's own change at a close. Close-time readers in cli.py judge a task the trunk already holds
by its own landing (core.landed_change through cli._own_view: the files its landing commits brought in, what is uncommitted,
what it touched or claims) and not by base..tree, which also holds every lane that landed since (T-4625 the linked tests,
T-4628 the scope check, T-4632 the Landed line and the owed companions, and now _self_docs_gaps, _proved_gaps,
_file_map_gaps, _tier_drift, _deleted and the debug-scaffold scan). A task nothing landed, and a lane, read base..tree as
before. A guard parses cli.py with ast and fails when a function other than the shared view (or one named, with its
reason, in ALLOWED) calls a base-diff primitive: a new reader cannot repeat the fault.
reruns: python3 plugin/tests/run.py test_close_one_view"""
# map-links: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py
import ast
import os
import subprocess
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import doctor

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(os.path.dirname(HERE), "lib", "sampo", "cli.py")

MASTER = ("# M\n## 3. File map\n| Path | Purpose |\n|---|---|\n| `plugin/bin/` | cli |\n"
          "| `docs/` | docs |\n## 4. Next\n")


class Base(ForemanTestCase):
    """A repo with a task that started, another lane's code landing as plain commits around the task's own merge."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.put({"a.py": "VALUE = 1\n", "b.py": "VALUE = 1\n", "old.py": "VALUE = 1\n", "own.py": "VALUE = 1\n",
                  "plugin/bin/fm": "x\n", "plugin/tests/run.py": "# the suite's runner: the verify the plans name (T-7342 lint)\n",
                  ".gitignore": "__pycache__/\n", "MASTER.md": MASTER,
                  ".fmproved": "secret.py\n", "secret.py": "SCORE = 1\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "suite")
        self.main = self.git("rev-parse", "--abbrev-ref", "HEAD").strip()
        self.p = c.find_project(self.repo)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@localhost", *args],
                              check=True, capture_output=True, text=True).stdout

    def put(self, files):
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    def task(self, scope="a.py", tier="S", type_="FEATURE"):
        tid = self.fm_json("task", "new", "Change a", "--type", type_, "--tier", tier, "--ac", "works :: true",
                           "--step", "s", "--scope", scope)["id"]
        self.fm("focus", tid)
        return tid, self.head()

    def land(self, tid, files, base, gone=()):
        """The task's files on a branch from its base, merged the way a lane merge does."""
        self.git("checkout", "-q", "-b", f"lane-{tid}", base)
        self.put(files)
        for g in gone:
            os.remove(os.path.join(self.repo, g))
        self.git("add", "-A")
        self.git("commit", "-qm", f"{tid} work")
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", f"Merge {tid}: change", f"lane-{tid}")

    def direct(self, tid, files, gone=()):
        """Another lane's files committed straight onto the trunk, the title ending (T-ID)."""
        self.put(files)
        for g in gone:
            os.remove(os.path.join(self.repo, g))
        self.git("add", "-A")
        self.git("commit", "-qm", f"Other work ({tid})")

    def brief(self, tid):
        return c.find_brief(self.p, tid)

    def around(self, own, other_before, other_after, base_task=None, gone=(), other_gone=(), **kw):
        """Task starts; another lane lands `other_before`; the task lands `own`; another lane lands `other_after`."""
        tid, base = self.task(**kw)
        if other_before:
            self.direct("T-0998", other_before, other_gone)
        self.land(tid, own, base, gone)
        if other_after:
            self.direct("T-0999", other_after)
        return tid


class PathIdentity(ForemanTestCase):
    """All close readers see the same repository paths, including comparisons pinned to a snapshot."""

    NAMES = ['a"b.py', "x\ty.py", "déjà\\vu.py", "a\u2028b.py", "c\x85d.py", "ordinary file.py"]

    def setUp(self):
        super().setUp()
        self.base = self.git("rev-parse", "HEAD").strip()
        self.p = c.Project("fixture", self.repo, self.tmp)
        self.b = c.Brief.new("T-9001", "Change a parser", "FIX", "S", status="active")
        self.b.meta.update(base=self.base, scope=self.NAMES)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True).stdout

    def put(self, names, subject=None):
        for name in names:
            with open(os.path.join(self.repo, name), "w", encoding="utf-8") as f:
                f.write("answer = 42\n")
        if subject:
            self.git("add", "-A")
            self.git("commit", "-qm", subject)

    def test_audit_precheck_skips_snapshots_only_without_a_tree_bound_audit(self):
        groups = [{"intent"}, {"adversary"}]
        with mock.patch.object(c, "worktree_id", side_effect=AssertionError("no tree-bound audit")):
            for audits in ([], [("intent", "2026-12-01", None)]):
                with self.subTest(audits=audits), mock.patch.object(self.b, "audits", return_value=audits):
                    tree = cli._merge_aware_tree(self.p, self.b)
                    self.assertIsNone(tree)
                    for cutoff in ("2026-11-01", "2026-12-02"):
                        got = self.b.audit_blockers(since=cutoff, tree=tree, groups=groups)
                        self.assertEqual(got, self.b.audit_blockers(since=cutoff, tree="abc", groups=groups))
                        self.assertTrue(any("adversary" in reason for reason in got))

    def test_matching_audit_skips_ownership_but_a_new_untracked_file_stales_it(self):
        current = c.worktree_id(self.repo)
        self.assertTrue(current)
        with mock.patch.object(self.b, "audits", return_value=[("intent", "2026-12-01", current)]):
            with mock.patch.object(c, "task_touches", side_effect=AssertionError("nothing to compare")):
                self.assertEqual(cli._merge_aware_tree(self.p, self.b), frozenset({current}))
            self.put(["after-review.py"])
            changed = cli._merge_aware_tree(self.p, self.b)
            self.assertEqual(changed, frozenset({c.worktree_id(self.repo)}))
            self.assertNotIn(current, changed)
            self.assertIn("files changed", self.b.audit_blockers(tree=changed, groups=[{"intent"}])[0])

    def test_working_and_fallback_reads_preserve_every_path(self):
        from sampo import map as smap
        self.put(self.NAMES[:2], "ordinary work")
        self.put(self.NAMES[2:])
        self.assertEqual(smap.changed(self.repo, self.base), sorted(self.NAMES))
        with mock.patch.object(c, "task_diff", return_value=None):
            self.assertEqual(smap.changed(self.repo, self.base), sorted(self.NAMES))

    def test_landing_span_pending_and_pinned_reads_preserve_every_path(self):
        self.put(self.NAMES, "Merge T-9001: change")
        self.assertEqual(c.landed_change(self.repo, self.b)[0], set(self.NAMES))
        tip = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(cli._own_view(self.p, self.b, self.base, span=(self.base, tip)).files, sorted(self.NAMES))
        pending = ['new"file.py', "e\u2028f.py"]
        self.put(pending)
        view = cli._own_view(self.p, self.b, self.base)
        self.assertEqual(view.files, sorted(self.NAMES + pending))
        tree = c.worktree_tree(self.repo)
        self.assertEqual(view.proof_files(tree), sorted(self.NAMES + pending))
        self.assertFalse(view.unchanged_since_start(tree, [self.NAMES[0]]))

    def test_a_docs_landing_does_not_hide_a_changed_file_in_scope(self):
        self.put(self.NAMES[:-1], "work recorded without an id")
        self.put(["notes.md"], "Merge T-9001: update notes")
        self.assertTrue(cli._code_changed(self.p, self.b))
        self.assertEqual(cli._proof_snapshot(self.p, self.b)[2], sorted(self.NAMES[:-1] + ["notes.md"]))

    def test_credit_rows_and_landing_ownership_keep_literal_paths(self):
        self.put(self.NAMES, "T-9001 update")
        self.assertEqual(c.credited_commits(self.repo, self.b)[0][0]["files"], sorted(self.NAMES))
        self.put(["docs.md"], "Merge T-9002: extra")
        self.put(['other".py', "z\u2028q.py"], "Merge T-9003: new")
        self.assertEqual(c.merged_in(self.repo, self.b),
                         {"docs.md": "T-9002", 'other".py': "T-9003", "z\u2028q.py": "T-9003"})

    def test_a_changed_credit_with_a_control_character_in_its_name_does_not_disappear(self):
        self.put(["x\rname.py"], "T-9001 change")
        # A sync can put a credited commit before the task's current base.
        self.base = self.b.meta["base"] = self.git("rev-parse", "HEAD").strip()
        self.put(["notes.md"], "Merge T-9001: docs")
        self.assertTrue(cli._code_changed(self.p, self.b))
        self.assertEqual(cli._own_view(self.p, self.b, self.base).proof_files(c.worktree_tree(self.repo)),
                         ["notes.md", "x\rname.py"])  # T-14145: read exactly as git wrote it

    def test_the_real_quoted_file_reaches_the_strict_hunk_parser(self):
        self.put(['a"b.py'])
        base, tree, names = cli._proof_snapshot(self.p, self.b)
        diff = c._git(self.repo, "--literal-pathspecs", "diff", "--no-renames", "-U0", base, tree, "--", *names)
        with self.assertRaisesRegex(cli.UsageError, "changed path"):
            cli._hunks(diff)

    def test_scope_and_diff_share_one_snapshot_and_the_next_view_sees_new_files(self):
        self.put(["first.py"])
        real = c.task_diff

        def read_then_edit(*args, **kwargs):
            result = real(*args, **kwargs)
            self.put(["later.py"])
            return result

        with mock.patch.object(c, "worktree_tree", wraps=c.worktree_tree) as read:
            with mock.patch.object(c, "task_diff", side_effect=read_then_edit):
                touches, _, _, diff = cli._task_view(self.p, self.b)
            self.assertIn("first.py", diff)
            self.assertNotIn("later.py", diff)
            self.assertEqual(set(touches), {"first.py"})
            self.assertEqual(read.call_count, 1)
            touches, _, _, diff = cli._task_view(self.p, self.b)
            self.assertIn("later.py", diff)
            self.assertEqual(set(touches), {"first.py", "later.py"})
            self.assertEqual(read.call_count, 2)

    def test_landing_scope_uses_one_snapshot_but_never_claims_another_landing(self):
        self.put(["own.py"], "Merge T-9001: own")
        self.put(["other.py"], "Merge T-9002: separate task")
        self.put(["pending.py"])
        with mock.patch.object(c, "worktree_tree", wraps=c.worktree_tree) as read:
            touches, _, _, diff = cli._task_view(self.p, self.b)
        read.assert_called_once_with(self.repo)
        self.assertEqual(set(touches), {"own.py", "pending.py"})
        self.assertIn("own.py", diff)
        self.assertIn("pending.py", diff)
        self.assertNotIn("other.py", diff)

    def test_scope_cannot_use_an_incomplete_projection_or_claim_an_unreadable_diff_is_clean(self):
        from sampo import map as smap
        self.put(["working.py"])
        with mock.patch.object(cli._OwnView, "proof_files", return_value=None), self.assertRaises(smap.ChangeReadError):
            cli._task_view(self.p, self.b)
        with mock.patch.object(c, "worktree_tree", return_value=None):
            touches, risky, _, diff = cli._task_view(self.p, self.b)
        self.assertIsNone(diff)
        self.assertIn("working.py", touches)
        self.assertTrue(any("diff unavailable" in note for note in risky))

    def test_a_deleted_quoted_path_is_still_a_touch(self):
        self.put(['a"b.py'], "before")
        self.b.meta["base"] = self.git("rev-parse", "HEAD").strip()
        os.unlink(os.path.join(self.repo, 'a"b.py'))
        self.assertIn('a"b.py', cli._task_files(self.p, self.b)[0])

    def test_incomplete_names_cannot_pin_a_partial_or_empty_change(self):
        from sampo import map as smap
        with mock.patch.object(c, "task_diff", return_value=""):
            self.assertEqual(smap.changed(self.repo, self.base), [])
        with mock.patch.object(c, "task_diff", return_value="\ufffd.py\0a\rb\0"):  # T-14145: read exactly, so these are names
            self.assertEqual(smap.changed(self.repo, self.base), ["a\rb", "\ufffd.py"])
        for bad in ("a.py", "a.py\0tail", "a.py\0\0"):
            with self.subTest(raw=bad), mock.patch.object(c, "task_diff", return_value=bad), \
                    mock.patch.object(smap, "_git", side_effect=AssertionError("a malformed snapshot must fail closed")), \
                    self.assertRaises(smap.ChangeReadError):
                smap.changed(self.repo, self.base)
        view = cli._own_view(self.p, self.b, self.base, landing=False)
        with mock.patch.object(c, "_git", side_effect=["notes.md\0", "notes.md\0tail"]):
            self.assertTrue(view.pin("tree"))
            self.assertTrue(view.unchanged_since_start("tree", ["tail"]))
            self.assertFalse(view.pin("tree"))
            self.assertFalse(view.unchanged_since_start("tree", ["tail"]))

    def test_a_line_break_in_a_name_is_read_and_an_unreadable_name_cannot_clear_proof(self):
        from sampo import map as smap
        self.put(["notes.md", "other\nline.py"])
        view = cli._own_view(self.p, self.b, self.base)
        self.assertEqual(view.proof_files(c.worktree_tree(self.repo)), ["notes.md", "other\nline.py"])  # T-14145
        self.assertEqual(smap.changed(self.repo, self.base), ["notes.md", "other\nline.py"])
        with open(os.path.join(os.fsencode(self.repo), b"bad\xff.py"), "w") as f:  # no UTF-8: no exact name
            f.write("x\n")
        view = cli._own_view(self.p, self.b, self.base)
        self.assertIsNone(view.proof_files(c.worktree_tree(self.repo)))
        with self.assertRaises(smap.ChangeReadError):
            smap.changed(self.repo, self.base)
        with self.assertRaises(cli.UsageError):
            cli._proof_snapshot(self.p, self.b)


class SelfDocs(Base):
    def gaps(self, tid):
        with mock.patch("sampo.doctor.check_self_docs", return_value=doctor.Result("self docs", "FAIL", "stale")):
            return cli._self_docs_gaps(self.p, self.brief(tid))

    def test_a_skill_another_lane_landed_is_not_this_tasks_change(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"plugin/skills/x/SKILL.md": "x\n"}, {"plugin/skills/y/SKILL.md": "y\n"})
        self.assertEqual(self.gaps(tid), [])

    def test_its_own_skill_still_asks_for_current_docs(self):
        tid = self.around({"plugin/skills/z/SKILL.md": "z\n"}, {"b.py": "VALUE = 2\n"}, None)
        self.assertEqual(self.gaps(tid), ["self docs: stale"])

    def test_a_task_nothing_landed_reads_its_base_as_before(self):
        tid, _ = self.task()
        self.direct("T-0999", {"plugin/skills/x/SKILL.md": "x\n"})
        self.assertEqual(self.gaps(tid), [], "T-14795: what only another task's landing changed is not this one's")
        self.put({"plugin/skills/y/SKILL.md": "y\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "Plain trunk fix")
        self.assertEqual(self.gaps(tid), ["self docs: stale"])


class Proved(Base):
    def test_a_listed_file_another_lane_landed_asks_this_task_for_no_proof(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"secret.py": "SCORE = 2\n"}, {"secret.py": "SCORE = 3\n"})
        self.assertEqual(cli._proved_gaps(self.p, self.brief(tid)), [])

    def test_its_own_listed_file_still_asks_for_a_proof(self):
        tid = self.around({"secret.py": "SCORE = 9\n"}, {"b.py": "VALUE = 2\n"}, {"b.py": "VALUE = 3\n"})
        (gap,) = cli._proved_gaps(self.p, self.brief(tid))
        self.assertIn("secret.py is listed in .fmproved", gap)

    def test_a_task_nothing_landed_reads_its_base_as_before(self):
        tid, _ = self.task()
        self.direct("T-0999", {"secret.py": "SCORE = 2\n"})
        self.assertEqual(cli._proved_gaps(self.p, self.brief(tid)), [], "T-14795: another task's landing")
        self.put({"secret.py": "SCORE = 3\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "Plain trunk fix")
        self.assertEqual(len(cli._proved_gaps(self.p, self.brief(tid))), 1)


class TestsOnlyClaim(Base):
    """T-4712: a plan let through as test-only despite a one-way word (recorded at focus: meta tests_only) is held to its
    change at the close: a file outside the tests asks for the rival read the gate would have asked at plan time."""
    ON = {"FOREMAN_NO_RIVAL": "0"}
    # T-4719's step: tests only; T-1290's: really a non-test edit (each names its test file: the plan's positive evidence)
    RELEASE = "release held pushes in tearDown, failing test in plugin/tests/test_land_ship.py, bound the hook's loop"
    DELETE = "failing test in plugin/tests/test_land_ship.py, then delete the copy of the rules"

    def plan(self, step):
        tid = self.fm_json("task", "new", "Fix a test", "--type", "FEATURE", "--tier", "S", "--ac",
                           "it works :: python3 plugin/tests/run.py test_land_ship", "--step", step, env=self.ON)["id"]
        self.fm("focus", tid, env=self.ON)
        return tid, self.head()

    def gaps(self, tid):
        with mock.patch.dict(os.environ, self.ON):
            return cli._tests_only_gaps(self.p, self.brief(tid))

    def test_the_gate_lets_the_plan_through_and_records_why(self):
        tid, _ = self.plan(self.DELETE)
        self.assertEqual(self.brief(tid).meta.get("tests_only"), "delete")

    def test_a_plan_with_no_one_way_word_records_nothing_and_never_asks(self):
        tid, base = self.plan("failing test in plugin/tests/test_land_ship.py, then fix the loop")
        self.assertIsNone(self.brief(tid).meta.get("tests_only"))
        self.land(tid, {"a.py": "VALUE = 2\n"}, base)
        self.assertEqual(self.gaps(tid), [])

    def test_a_change_of_test_files_alone_closes_as_today(self):  # T-4719
        tid, base = self.plan(self.RELEASE)
        self.land(tid, {"plugin/tests/test_land_ship.py": "X = 1\n"}, base)
        self.assertEqual(self.gaps(tid), [])

    def test_a_change_that_touches_a_non_test_file_is_refused_naming_it(self):  # T-1290
        tid, base = self.plan(self.DELETE)
        self.land(tid, {"plugin/tests/test_land_ship.py": "X = 1\n", "a.py": "VALUE = 2\n"}, base)
        (gap,) = self.gaps(tid)
        self.assertIn("a.py", gap)
        self.assertNotIn("test_land_ship", gap)
        self.assertIn(f"sampo second rival {tid}", gap)

    def test_the_rival_read_clears_it_and_so_does_the_gate_being_off(self):
        tid, base = self.plan(self.DELETE)
        self.land(tid, {"a.py": "VALUE = 2\n"}, base)
        self.assertEqual(len(self.gaps(tid)), 1)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "1"}):
            self.assertEqual(cli._tests_only_gaps(self.p, self.brief(tid)), [])
        b = self.brief(tid)
        b.meta["rival_at"] = "2026-01-01T00:00:00Z"
        with mock.patch.dict(os.environ, self.ON):
            self.assertEqual(cli._tests_only_gaps(self.p, b), [])

    def test_a_file_another_lane_landed_is_not_this_tasks_change(self):
        tid, base = self.plan(self.DELETE)
        self.direct("T-0998", {"b.py": "VALUE = 2\n"})
        self.land(tid, {"plugin/tests/test_land_ship.py": "X = 1\n"}, base)
        self.direct("T-0999", {"own.py": "VALUE = 2\n"})
        self.assertEqual(self.gaps(tid), [])

    def test_the_finish_refuses_it_before_anything_runs(self):
        tid, base = self.plan(self.DELETE)
        self.land(tid, {"a.py": "VALUE = 2\n"}, base)
        r = self.fm("task", "finish", tid, "--audit", "self", check=False, env=self.ON)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("let through as test-only", r.stdout + r.stderr)
        self.assertIn(f"sampo second rival {tid}", r.stdout + r.stderr)

    def test_task_done_is_no_way_round_it(self):  # review: done skipped finish's pre-checks
        tid, base = self.plan(self.DELETE)
        self.land(tid, {"a.py": "VALUE = 2\n"}, base)
        r = self.fm("task", "done", tid, check=False, env=self.ON)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("let through as test-only", r.stdout + r.stderr)
        self.assertIn(f"sampo second rival {tid}", r.stdout + r.stderr)

    def test_a_refocus_after_the_plan_changed_keeps_the_record(self):  # review: the re-focus popped it
        tid, base = self.plan(self.DELETE)
        self.fm("task", "step", tid, "add", "release plugin/lib/x.py to users", env=self.ON)
        self.fm("focus", tid, env=self.ON, check=False)
        self.assertEqual(self.brief(tid).meta.get("tests_only"), "delete")
        self.land(tid, {"a.py": "VALUE = 2\n"}, base)
        self.assertEqual(len(self.gaps(tid)), 1)

    def test_a_record_it_cannot_check_refuses_and_says_so(self):  # review: it failed open with no git root or base
        tid, base = self.plan(self.DELETE)
        for what in ("git_root", "task_base"):
            with mock.patch.object(c, what, return_value=None):
                (gap,) = self.gaps(tid)
            self.assertIn("could not read what it changed", gap)
            self.assertIn(f"sampo second rival {tid}", gap)
        b = self.brief(tid)
        b.meta["rival_at"] = "2026-01-01T00:00:00Z"
        with mock.patch.object(c, "task_base", return_value=None), mock.patch.dict(os.environ, self.ON):
            self.assertEqual(cli._tests_only_gaps(self.p, b), [])

    def test_the_ledger_of_other_lanes_is_read_once_not_once_per_file(self):  # review: a set rebuilt per file
        tid, base = self.plan(self.DELETE)
        self.land(tid, {"a.py": "VALUE = 2\n", "b.py": "VALUE = 2\n", "own.py": "VALUE = 2\n"}, base)
        with mock.patch.object(cli, "_theirs", wraps=cli._theirs) as theirs:
            (gap,) = self.gaps(tid)
        self.assertEqual(theirs.call_count, 1)
        self.assertIn("a.py, b.py, own.py", gap)


class FileMap(Base):
    def test_a_directory_another_lane_added_is_not_this_tasks_to_list(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"plugin/newdir/x": "x\n"}, {"plugin/laterdir/x": "x\n"})
        self.assertEqual(cli._file_map_gaps(self.p, self.brief(tid)), [])

    def test_its_own_new_directory_is_named_and_only_that_one(self):
        tid = self.around({"plugin/owndir/x": "x\n"}, {"plugin/newdir/x": "x\n"}, {"plugin/laterdir/x": "x\n"})
        (gap,) = cli._file_map_gaps(self.p, self.brief(tid))
        self.assertIn("plugin/owndir", gap)
        self.assertNotIn("newdir", gap)
        self.assertNotIn("laterdir", gap)

    def test_a_task_nothing_landed_reads_its_base_as_before(self):
        tid, _ = self.task()
        self.direct("T-0999", {"plugin/newdir/x": "x\n"})
        self.assertEqual(cli._file_map_gaps(self.p, self.brief(tid)), [], "T-14795: another task's landing")
        self.put({"plugin/plaindir/x": "x\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "Plain trunk fix")
        (gap,) = cli._file_map_gaps(self.p, self.brief(tid))
        self.assertIn("plugin/plaindir", gap)
        self.assertNotIn("newdir", gap)


class TierDrift(Base):
    BIG = "".join(f"line {n}\n" for n in range(200))

    def test_lines_another_lane_added_to_the_same_file_are_not_this_tasks_size(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, None, {"a.py": "VALUE = 2\n" + self.BIG})
        self.assertIsNone(cli._tier_drift(self.p, self.brief(tid), ["a.py"]))

    def test_its_own_big_change_still_drifts(self):
        tid = self.around({"a.py": "VALUE = 2\n" + self.BIG}, None, {"b.py": "VALUE = 5\n"})
        self.assertIn("M-sized", cli._tier_drift(self.p, self.brief(tid), ["a.py"]))

    def test_a_task_nothing_landed_reads_its_base_as_before(self):
        tid, _ = self.task()
        self.direct("T-0999", {"a.py": "VALUE = 2\n" + self.BIG})
        self.assertIn("M-sized", cli._tier_drift(self.p, self.brief(tid), ["a.py"]))


class Deleted(Base):
    def test_a_file_another_lane_deleted_is_not_this_tasks_deletion(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, None, None, other_gone=())
        self.git("rm", "-q", "old.py")
        self.git("commit", "-qm", "Other work (T-0999)")
        self.assertEqual(cli._deleted(self.p, self.brief(tid)), [])

    def test_its_own_deletion_is_still_named(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"b.py": "VALUE = 2\n"}, None, gone=["own.py"])
        self.git("rm", "-q", "old.py")
        self.git("commit", "-qm", "Other work (T-0999)")
        self.assertEqual(cli._deleted(self.p, self.brief(tid)), ["own.py"])

    def test_an_uncommitted_deletion_after_the_landing_is_still_named(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, None, None)
        os.remove(os.path.join(self.repo, "old.py"))
        self.assertEqual(cli._deleted(self.p, self.brief(tid)), ["old.py"])

    def test_a_task_nothing_landed_reads_its_base_as_before(self):
        tid, _ = self.task()
        self.git("rm", "-q", "old.py")
        self.git("commit", "-qm", "Plain trunk fix")
        self.assertEqual(cli._deleted(self.p, self.brief(tid)), ["old.py"])
        self.git("rm", "-q", "b.py")
        self.git("commit", "-qm", "Other work (T-0999)")
        self.assertEqual(cli._deleted(self.p, self.brief(tid)), ["old.py"], "T-14795: another task's landing")


class Scaffolding(Base):
    DEBUG = "VALUE = 2\nbreakpoint()\n"

    def test_a_debug_call_another_lane_added_to_the_same_file_is_not_this_tasks(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, None, {"a.py": self.DEBUG})
        self.assertEqual(cli._scaffolding(self.p, self.brief(tid), ["a.py"]), ([], []))

    def test_its_own_debug_call_is_still_named(self):
        tid = self.around({"a.py": self.DEBUG}, None, {"b.py": "VALUE = 5\n"})
        hits, conflicts = cli._scaffolding(self.p, self.brief(tid), ["a.py"])
        self.assertEqual([h.split(":")[0] for h in hits], ["a.py"])
        self.assertEqual(conflicts, [])

    def test_an_uncommitted_debug_call_after_the_landing_is_still_named(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, None, {"b.py": "VALUE = 5\n"})
        self.put({"a.py": "VALUE = 2\nbreakpoint()\n"})
        self.assertEqual(len(cli._scaffolding(self.p, self.brief(tid), ["a.py"])[0]), 1)

    def test_a_task_nothing_landed_reads_its_base_as_before(self):
        tid, _ = self.task()
        self.direct("T-0999", {"a.py": self.DEBUG})
        self.assertEqual(len(cli._scaffolding(self.p, self.brief(tid), ["a.py"])[0]), 1)


class CloseAttribution(Base):
    def test_another_lanes_committed_note_is_not_a_close_refusal(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, None, {"nested/ANDON.md": "other lane\n"})
        self.assertEqual(cli._andon_gaps(self.p, self.brief(tid)), [])

    def test_own_committed_note_is_refused_even_if_missing_on_disk(self):
        tid = self.around({"nested/ANDON.md": "question\n"}, None, {"b.py": "VALUE = 3\n"})
        os.unlink(os.path.join(self.repo, "nested/ANDON.md"))
        self.assertIn("git rm --cached", cli._andon_gaps(self.p, self.brief(tid))[0])

    def test_unreadable_committed_note_check_is_a_gap(self):
        tid, _ = self.task()
        b = self.brief(tid)
        real = c._git

        def broken(root, *args, **kwargs):
            if args[0] == "diff" and any(x.startswith("--diff-filter=") for x in args):
                return kwargs.get("fail", "")
            return real(root, *args, **kwargs)

        with mock.patch.object(c, "_git", side_effect=broken):
            self.assertIn("ANDON.md", cli._andon_gaps(self.p, b)[0])

    def test_landed_docs_need_no_code_proof_for_another_lanes_edits(self):
        tid = self.around({"NOTES.md": "docs\n"}, {"b.py": "VALUE = 2\n"}, {"old.py": "VALUE = 3\n"},
                          scope="NOTES.md")
        b = self.brief(tid)
        self.assertFalse(cli._code_changed(self.p, b))
        self.put({"hook": "echo changed\n"})
        self.assertTrue(cli._code_changed(self.p, b))

    def test_auto_proof_uses_one_snapshot_and_only_the_tasks_code_files(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"b.py": "VALUE = 3\n"}, {"old.py": "VALUE = 3\n"})
        b = self.brief(tid)
        args = mock.Mock(json=True, timeout=10)
        with mock.patch.object(c, "worktree_tree", wraps=c.worktree_tree) as read, \
                mock.patch.object(cli, "affected", return_value=("true", [], [])), \
                mock.patch.object(cli, "guard_stored"), mock.patch.object(cli, "task_prove_hunks") as prove:
            cli._ablate(self.p, b, args)
        read.assert_called_once_with(self.repo)
        self.assertEqual(prove.call_args.kwargs["snapshot"][2], ["a.py"])

    def test_failed_pending_change_read_never_exempts_a_docs_close(self):
        tid = self.around({"NOTES.md": "docs\n"}, None, None, scope="NOTES.md")
        b = self.brief(tid)
        real = c._git

        def broken(root, *args, **kwargs):
            if args[:5] == ("diff", "--name-only", "--no-renames", "-z", "HEAD"):
                return None
            return real(root, *args, **kwargs)

        with mock.patch.object(c, "_git", side_effect=broken):
            self.assertTrue(cli._code_changed(self.p, b))


class CloseFileGaps(Base):
    def test_one_snapshot_per_pass_and_new_edits_are_visible_next_time(self):
        tid = self.around({"NOTES.md": "notes\n"}, {"b.py": "VALUE = 3\n"}, None, scope="NOTES.md")
        b = self.brief(tid)
        with mock.patch.object(c, "worktree_tree", wraps=c.worktree_tree) as read:
            self.assertEqual(cli._close_file_gaps(self.p, b, ["true"]), [])
            self.assertEqual(read.call_count, 1)
            self.put({"secret.py": "SCORE = 0\n"})
            gaps = cli._close_file_gaps(self.p, b, ["true"])
            self.assertIn(".fmproved", " ".join(gaps))
            self.assertEqual(read.call_count, 2)

    def test_an_unreadable_snapshot_refuses_the_close(self):
        tid, _ = self.task()
        with mock.patch.object(c, "worktree_tree", return_value=None):
            gaps = cli._close_file_gaps(self.p, self.brief(tid), [])
        self.assertIn("cannot read", " ".join(gaps))

    def test_different_task_and_lane_bases_keep_their_separate_files(self):
        tid, start = self.task()
        self.direct("T-0999", {"nested/ANDON.md": "question\n", "secret.py": "SCORE = 0\n"})
        b = self.brief(tid)
        with mock.patch.object(c, "lane_base", return_value=self.head()), \
                mock.patch.object(c, "task_base", return_value=start):
            gaps = cli._close_file_gaps(self.p, b, [])
        self.assertIn("ANDON.md", " ".join(gaps))
        self.assertNotIn(".fmproved", " ".join(gaps))


class TheView(Base):
    def view(self, tid, **kw):
        b = self.brief(tid)
        return cli._own_view(self.p, b, c.task_base(self.p.root, b), **kw)

    def test_a_worktree_merge_is_credited_only_with_a_matching_task_branch_and_history(self):
        # T-6673 stopped one commit later than its landing. A later note on
        # that lane is not part of the first-parent delta that came in.
        tid, base = self.task()
        branch = "worktree-wf_02adb416-001-7"
        self.git("checkout", "-qb", branch)
        self.direct(tid, {"a.py": "VALUE = 2\n"})
        side = self.head()
        self.direct(tid, {"note.md": "later\n"})
        stopped = self.head()
        self.git("checkout", "-q", self.main)
        self.direct("T-9999", {"b.py": "VALUE = 9\n"})
        parent = self.head()
        self.git("merge", "--no-ff", "-qm", f"Merge {tid} ({branch}): reviewed lane", side)
        landed = self.head()
        b = self.brief(tid)
        for name, tip, match in ((branch, base, False), (branch, landed, False),
                                 (branch, stopped, True),
                                 (branch + "-other", stopped, False), (branch, side, True)):
            with self.subTest(branch=name, tip=tip):
                b.meta.update(lane_branch=name, lane_stop_tip=tip)
                view = cli._own_view(self.p, b, c.task_base(self.repo, b))
                self.assertEqual(view.commits(), [(parent, landed)] if match else [(base, side)])
                self.assertEqual(view.files, ["a.py"])

    def test_a_worktree_title_on_a_single_parent_is_not_a_landing(self):
        tid, base = self.task()
        b = self.brief(tid)
        b.meta.update(lane_branch="worktree-test", lane_stop_tip=base)
        self.put({"b.py": "VALUE = 9\n"})
        self.git("commit", "-qam", f"Merge {tid} (worktree-test): title only")
        self.assertFalse(cli._own_view(self.p, b, base).credit().get("landings"))

    def test_a_landed_task_is_its_landing_plus_what_is_uncommitted(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"b.py": "VALUE = 3\n"}, {"old.py": "VALUE = 3\n"})
        self.put({"own.py": "VALUE = 2\n"})
        view = self.view(tid)
        self.assertEqual(view.files, ["a.py", "own.py"])  # own.py: uncommitted, nobody else's

    def test_a_task_nothing_landed_is_base_to_tree(self):
        tid, base = self.task()
        self.put({"b.py": "VALUE = 3\n"})
        self.git("commit", "-qam", "Plain trunk fix")
        view = self.view(tid)
        self.assertEqual(view.files, ["b.py"])
        self.assertEqual(view.base, c.task_base(self.p.root, self.brief(tid)))  # the recorded base, never moved

    def test_a_lane_reads_base_to_tree_whatever_the_log_says(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"b.py": "VALUE = 3\n"}, None)
        with mock.patch.object(self.p, "lane", "lane-x", create=True):
            view = self.view(tid)
            self.assertEqual(view.files, ["a.py", "b.py"])

    def test_the_diff_is_the_landings_own_text_and_the_uncommitted_edits(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, None, {"a.py": "VALUE = 2\nLATER = 1\n"})
        view = self.view(tid)
        text = view.diff("-U0", paths=["a.py"])
        self.assertIn("+VALUE = 2", text)
        self.assertNotIn("LATER", text)
        self.assertNotIn("LATER", view.text())

    def test_the_four_older_readers_see_the_same_files(self):
        tid = self.around({"a.py": "VALUE = 2\n"}, {"b.py": "VALUE = 3\n"}, {"old.py": "VALUE = 3\n"})
        b = self.brief(tid)
        self.fm("check", "affected", "python3 tests/run.py {names}")
        _, _, changed = cli.affected(self.p, b)
        self.assertEqual(sorted(changed), ["a.py"])
        self.assertEqual(sorted(cli._task_files(self.p, b)[0]), ["a.py"])
        line = cli._landed(self.p, b)
        self.assertIn(self.git("log", "-1", "--format=%h", "--", "a.py").strip(), line)
        self.assertNotIn(self.git("log", "-1", "--format=%h", "--", "old.py").strip(), line)


# ---- the guard ----------------------------------------------------------------------------------------------------
# A function in cli.py that reads a task's change from its recorded base must go through _own_view. The primitives: the
# map's changed()/changed_symbols(), core's task_diff() and landed_change(), and a git diff run through _git or subprocess.
VIEW = {"_OwnView._landing", "_OwnView.files", "_OwnView.diff", "_OwnView.text", "_OwnView.committed_notes",
        "_OwnView.proof_files"}  # the one shared reader (_own_view builds it)
PRIMITIVES = {"changed", "changed_symbols", "task_diff", "landed_change", "_symbol_names"}  # T-6869 review: the pass-through too
ALLOWED = {  # name: why it reads a diff itself, and why that is no close-time reading of a task's change
    "_commit_task": "stages the files to commit, from the task's focus snapshot: the writer of the close's commit, whose "
                    "unlanded behaviour is locked and which a landed task has nothing left to stage in",
    "task_prove_hunks": "sampo task prove --hunks: the hunks of base..tree no check notices, an audit of the whole diff by design",
    "task_prove": "sampo task prove: runs a test on the start tree and the tree now; its changed tests are the whole range by design",
    "task_show": "T-7937: sampo task show --diff prints git diff --stat of the project's working tree (no task base; staged and "
                 "untracked files are not listed), a view the user reads, not a close-time reading of the task's change",
    "_cmd_check": "sampo check: the files a gate run wrote, one tree against the next",
    "_paths_unchanged": "a gate's cached pass: the tree it passed on against the tree now, no task involved",
    "_tree_diff": "files between two trees a caller names, no task base",
    "_residual": "T-4822: the files between a gate row's code tree and the code tree now (two trees, no task base)",
    "_hub_tests": "symbols of the files changed between a base and a tree the caller (affected) hands it, already the view's",
    "_audit_scan": "sampo audit scan: any diff (a branch, a PR checkout), no task needed",
    "cmd_audit": "the audit brief's diff is the whole range the reviewer reads, by design (a separate reader, not a gate)",
    "_symbol_names": "T-6160: the names a diff changed in the view's .py files, between the view's base and the tree affected hands it",
    "affected": "T-6160: hands the view's base and files to _symbol_names (the one place a diff's symbols are read); reads no base of its own",
    "_others_merged_in": "T-6313: the names only (git diff --name-only parent tip) of the files other tasks' lane_landed merges "
                         "brought in since the focus, left out of a main-thread audit's diff; the task's own ledger, commits "
                         "and uncommitted files are kept in",
}


# These reads have a narrower purpose than selecting a task range. Match the exact call inside its
# owner so a second diff, or a change to what the call compares, still needs review.
SCOPED = {
    # T-14119 reads binary statistics only for the paths of the already pinned proof.
    "_ablate": '''c._git(p.root, "--literal-pathspecs", "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                         "--numstat", "-z", base, tree, "--", *(f for f in paths if _proof_path(f)), timeout=60, fail=None)''',
    # T-8076 checks whether a pending edit removed the changelog bullet.
    "_changelog_bullet_removed": '''c._git(p.root, "diff", "--unified=0", "HEAD", "--", "CHANGELOG.md", timeout=30, proc=True)''',
    # The sibling writer checks for other files already in that repository's index.
    "_sibling_writes": '''c._git(r, "diff", "--cached", "--name-only", "-z", timeout=30, fail=None)''',  # T-8253
    # T-0826 writes the patch between two round tags, to undo that round: no task and no base.
    "_round_undo": '''c._git(top, "diff", "--binary", "--no-ext-diff", "--no-textconv", f"--output={patch}", prev, tag,
                         timeout=120, proc=True)''',
}
_SCOPED_CALLS = {name: ast.dump(ast.parse(source, mode="eval").body) for name, source in SCOPED.items()}


def _pinned_stats(fn, call):
    """Only a direct unpack of the single pinned snapshot can supply the binary check."""
    stores = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == "snapshot" and not isinstance(n.ctx, ast.Load)]
    if len(stores) != 1:
        return False
    pin = ast.dump(ast.parse("snapshot = _proof_snapshot(p, b, siblings=args._proof_siblings)").body[0])
    unpack = ast.dump(ast.parse("base, tree, paths = snapshot").body[0])
    # The pin must execute before the try whose missing-runner handler reads the stats.
    for outer in fn.body:
        if not isinstance(outer, ast.Try) or ast.dump(outer.body[0]) != pin:
            continue
        for inner in outer.body:
            if not isinstance(inner, ast.Try):
                continue
            for handler in inner.handlers:
                if not isinstance(handler.type, ast.Name) or handler.type.id != "NoAffectedRunner":
                    continue
                for prev, stmt in zip(handler.body, handler.body[1:]):
                    if isinstance(stmt, ast.Assign) and stmt.value is call and ast.dump(prev) == unpack:
                        return True
    return False


def _primitive_calls(call):
    """The base-diff primitive a Call node is, or None."""
    f = call.func
    name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
    if name in PRIMITIVES:
        return name
    if name in ("_git", "run", "check_output", "Popen"):
        for arg in call.args:
            if any(isinstance(n, ast.Constant) and n.value == "diff" for n in ast.walk(arg)):
                return f"{name}(… 'diff' …)"
    return None


def offenders(source):
    """{function: [primitives]} of every top-level function and method in `source` (a nested def counts for its outer
    function) that calls a base-diff primitive."""
    return _offenders(ast.parse(source))


def _offenders(tree, scoped=None):
    found = {}
    funcs = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcs.append((node.name, node))
        elif isinstance(node, ast.ClassDef):
            funcs += [(f"{node.name}.{m.name}", m) for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for name, fn in funcs:
        calls = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and (hit := _primitive_calls(n)):
                if (name in _SCOPED_CALLS and ast.dump(n) == _SCOPED_CALLS[name]
                        and (name != "_ablate" or _pinned_stats(fn, n))):
                    if scoped is not None:
                        scoped.append(name)
                else:
                    calls.add(hit)
        if calls:
            found[name] = sorted(calls)
    return found


READERS = ["affected", "_task_view", "_landed", "_owed_companions", "_self_docs_gaps", "_proved_gaps",
           "_file_map_gaps", "_change_size", "_deleted", "_scaffolding", "_tests_only_gaps",
           "_proof_snapshot", "_andon_gaps", "_changelog_is_own_line"]


class ExactMergeProof(Base):
    """A detached checkout of a completed merge shares the main project's briefs."""

    workflow = ".github/workflows/ci.yml"

    def detached(self, earlier=False, label=True):
        tid, start = self.task()
        if label:
            owner = ("T-9999" if label == "typo" else
                     self.fm_json("task", "new", "Earlier workflow", "--type", "FEATURE", "--tier", "S")["id"])
            self.direct(owner, {self.workflow: "name: other\n"})
        else:
            self.put({self.workflow: "name: other\n"})
            self.git("add", "-A")
            self.git("commit", "-qm", "ordinary change")
        if earlier:
            self.direct(tid, {"old.py": "VALUE = 4\n"})
        parent = self.head()
        self.land(tid, {"a.py": "VALUE = 2\n"}, start)
        merge = self.head()
        self.assertEqual(self.git("diff", "--name-only", parent, merge).splitlines(), ["a.py"])
        lane = os.path.join(self.tmp, "snapshot")
        self.git("worktree", "add", "-q", "--detach", lane, merge)
        p = c.find_project(lane)
        self.assertTrue(p.lane)
        return p, self.brief(tid), parent

    def test_exact_merge_does_not_charge_the_lane_for_earlier_trunk_work(self):
        from types import SimpleNamespace
        p, b, parent = self.detached()
        self.assertEqual(cli._proof_snapshot(self.p, b)[2], ["a.py"])
        self.direct("T-9998", {"b.py": "VALUE = 4\n"})  # main moved on
        snapshot = cli._proof_snapshot(p, b)
        self.assertEqual(snapshot[2], ["a.py"])
        self.assertEqual(snapshot[0], parent)
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.assertEqual(sorted(cli.affected(p, b)[2]), ["a.py"])
        # A green control that never checks the task's changed value must still refuse the close.
        args = SimpleNamespace(quiet=True, run="python3 -c 'import a'", timeout=30, max=10)
        self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=snapshot), 1)
        self.assertEqual([u["file"] for u in args.hunks_result["unproven"]], ["a.py"])
        self.assertEqual((args.hunks_result["total"], args.hunks_result["proven"]), (1, 0))

    def test_unlabelled_trunk_edits_cannot_discharge_a_claim(self):
        p, b, _ = self.detached(label=False)
        with mock.patch.dict(b.meta, scope=[self.workflow]):
            self.assertIn(self.workflow, cli._proof_snapshot(p, b)[2])

    def test_an_unknown_owner_does_not_discharge_a_real_prior_edit(self):
        p, b, _ = self.detached(label="typo")
        with mock.patch.dict(b.meta, scope=[self.workflow]):
            self.assertIn(self.workflow, cli._proof_snapshot(p, b)[2])

    def test_only_an_exclusively_foreign_touch_can_leave_the_proof(self):
        p, b, parent = self.detached()
        with mock.patch.object(c, "task_touches", return_value={self.workflow: None}):
            self.assertNotIn(self.workflow, cli._proof_snapshot(p, b)[2])
        with mock.patch.object(c, "task_touches", return_value={"unknown.py": None}):
            self.assertNotIn(self.workflow, cli._proof_snapshot(p, b)[2])  # no edit of that path at all
        with mock.patch.object(c, "_credit_delta", return_value={}), mock.patch.object(c, "_git", return_value=None):
            self.assertFalse(c.prior_foreign_edits(p, b.id, b.meta["base"], parent, self.head(), {"unknown.py"}))
        with mock.patch.object(c, "landed_change", return_value=None):
            self.assertEqual(cli._proof_snapshot(p, b)[2], ["a.py"])  # another open task answers for the workflow: core.trunk_proof_base
        with mock.patch.dict(b.meta, scope=[self.workflow]):
            self.assertNotIn(self.workflow, cli._proof_snapshot(p, b)[2])
        with mock.patch.dict(b.meta, base_tree=self.git("rev-parse", parent + "^{tree}").strip()):
            self.assertNotEqual(cli._proof_snapshot(p, b)[0], parent)
        with open(os.path.join(p.root, "pending.py"), "w") as f:
            f.write("VALUE = 3\n")
        self.assertEqual(cli._proof_snapshot(p, b)[2], ["a.py", "pending.py"])

    def test_a_prior_landing_for_the_same_task_keeps_both_obligations(self):
        p, b, _ = self.detached(earlier=True)
        paths = cli._proof_snapshot(p, b)[2]
        self.assertIn("old.py", paths)
        self.assertIn("a.py", paths)

    def test_a_named_lane_or_a_merge_off_the_main_line_keeps_its_original_range(self):
        p, b, parent = self.detached()
        self.git("switch", "-qc", "other-trunk", b.meta["base"])
        self.assertIn(self.workflow, cli._proof_snapshot(p, b)[2])
        self.git("switch", "-q", self.main)
        self.git("-C", p.root, "switch", "-qc", "builder")
        self.assertIn(self.workflow, cli._proof_snapshot(p, b)[2])


class DetachedTrunk(Base):
    """A close from a detached checkout of a trunk commit, where the task's start is an old one that many tasks share: the
    design critic and the other close gates judge what the task's own commits changed, no more and never less."""

    CSS, PAGE = "ui/app.css", "docs/guide.html"

    def setUp(self):
        super().setUp()
        self.put({self.CSS: "a { color: red }\n", self.PAGE: "<p>one</p>\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "pages")
        self.tid, self.start = self.task()
        self.other = self.fm_json("task", "new", "Restyle", "--type", "FEATURE", "--tier", "S")["id"]

    def commit(self, files, tid=None, subject="Change it"):
        self.put(files)
        self.git("add", "-A")
        self.git("commit", "-qm", subject + (f"\n\nSampo-Task: {tid}" if tid else ""))
        return self.head()

    def merge(self, files, tid, resolution=None, side=None):
        """The files on a side branch (its commit names `side`, or nobody), merged under a title that names no task."""
        n = self.git("rev-list", "--count", "HEAD").strip()
        self.git("switch", "-qc", f"side-{n}")
        self.commit(files, side)
        self.git("switch", "-q", self.main)
        self.git("merge", "--no-ff", "--no-commit", f"side-{n}")
        self.put(resolution or {})
        self.git("add", "-A")
        self.git("commit", "-qm", "Merge K-10: Change it" + (f"\n\nSampo-Task: {tid}" if tid else ""))
        return self.head()

    def look(self, rev=None, **meta):
        lane = os.path.join(self.tmp, f"look-{len(os.listdir(self.tmp))}")
        self.git("worktree", "add", "-q", "--detach", lane, rev or self.head())
        self.view = c.find_project(lane)
        b = self.brief(self.tid)
        b.meta.update({"base": self.start, "base_tree": self.git("rev-parse", self.start + "^{tree}").strip(), **meta})
        return b

    def gaps(self, rev=None, **meta):
        b = self.look(rev, **meta)
        return " ".join(cli._close_file_gaps(self.view, b, ["true"]))

    def test_another_tasks_ui_merge_after_an_old_shared_start_is_not_this_tasks(self):
        self.merge({self.CSS: "a { color: blue }\n"}, self.other)
        self.commit({"b.py": "VALUE = 5\n", "secret.py": "SCORE = 0\n"}, self.other)  # .fmproved: the other task's to prove
        own = self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        self.commit({"old.py": "VALUE = 2\n"}, self.other)  # the trunk moved on
        self.assertEqual(self.gaps(own), "")
        self.assertEqual(sorted(cli._task_view(self.view, self.look(own))[0]), ["a.py"], "the scope check reads the same")

    def test_an_own_ui_change_beside_another_tasks_needs_its_picture(self):
        self.merge({self.CSS: "a { color: blue }\n"}, self.other)
        self.commit({"a.py": "VALUE = 2\n", self.PAGE: "<p>two</p>\n"}, self.tid)
        self.assertIn(f"the UI change ({self.PAGE}) names no screenshot", self.gaps())

    def test_a_file_two_tasks_changed_stays_with_both(self):
        self.commit({self.CSS: "a { color: green }\n"}, self.tid)
        self.merge({self.CSS: "a { color: blue }\n"}, self.other)
        self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        self.assertIn(self.CSS, self.gaps())

    def test_an_own_ui_change_inside_a_merge_needs_its_picture(self):
        for name, args in {"brought in": ({self.PAGE: "<p>two</p>\n"}, self.tid),
                           "its resolution": ({"a.py": "VALUE = 2\n"}, self.tid, {self.PAGE: "<p>three</p>\n"}),
                           "on a side of another task's merge": ({self.PAGE: "<p>four</p>\n"}, self.other, None, self.tid)}.items():
            with self.subTest(name):
                self.start = self.head()
                self.merge(*args)
                self.commit({"b.py": f"VALUE = '{name}'\n"}, self.tid)
                self.assertIn(f"({self.PAGE})", self.gaps())

    def test_a_ui_change_nobody_answers_for_stays(self):
        gone = self.fm_json("task", "new", "Never judged", "--type", "FEATURE", "--tier", "S")["id"]
        self.fm("task", "drop", gone, "not needed")
        for n, owner in enumerate((None, "T-9999", gone, f"{self.other} {self.tid}")):
            with self.subTest(owner=owner):
                self.start = self.head()
                self.commit({self.CSS: f"a {{ top: {n}px }}\n"}, owner)
                self.commit({"a.py": f"VALUE = {n + 10}\n"}, self.tid)
                self.assertIn(self.CSS, self.gaps())

    def test_the_scope_check_reads_the_tasks_own_change_and_refuses_what_lies_outside(self):
        def outside(rev, **meta):
            b = self.look(rev, **meta)
            return " ".join(cli._scope_gaps(self.view, b, cli._task_view(self.view, b)[0]))
        self.merge({"b.py": "VALUE = 6\n", self.CSS: "a { color: blue }\n"}, self.other)
        own = self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        self.assertEqual(outside(own), "", "nothing of the merge before it")
        merged = self.merge({"a.py": "VALUE = 3\n"}, self.tid)
        self.assertEqual(outside(merged), "", "the task's own commit is a merge")
        strayed = self.commit({"old.py": "VALUE = 3\n"}, self.tid)
        gap = outside(strayed)
        self.assertIn("edited outside scope [a.py]: old.py;", gap)
        self.assertIn("old.py", outside(strayed, base=strayed), "a start after it hides nothing")
        stray_merge = self.merge({"own.py": "VALUE = 3\n"}, self.tid, {"secret.py": "SCORE = 9\n"})
        self.assertIn("edited outside scope [a.py]: old.py, own.py, secret.py;", outside(stray_merge))

    def test_whose_a_commit_is(self):
        for message, owner in {
                "Do x\n\nSampo-Task: T-5\n": True,
                "Do x\n\nSampo-Task: T-5\n\nSampo-Task: T-6\n": True,  # git's own trailer reader sees T-6 alone
                "Do x\n\nSampo-Task: T-6 T-7\n": {"T-6", "T-7"},
                "Do x\n\nSampo-Task: T-6\n\nIt also covers T-5.\n": set(),
                "T-5 slice\n\nSampo-Task: T-6\n": set(),
                "T-5 slice\n": True, "Do x (T-5)\n": True, "Merge T-5: x (see T-6)\n": True,
                "Merge T-6: x (see T-7)\n": {"T-6"}, "Do x (T-6)\n": {"T-6"}, "Merge T-6: T-5 slice 2\n": set(),
                "Do x\n": set(), "Do x for T-6\n": set(), "Do x\n\nSampo-Task: T-55\n": {"T-55"}}.items():
            with self.subTest(message):
                self.assertEqual(c._commit_owners("T-5", message), owner)

    def test_a_task_that_closed_before_the_commit_does_not_answer_for_it(self):
        b = self.brief(self.other)
        with mock.patch.object(c, "find_brief", return_value=b), mock.patch.dict(b.meta, status="done"):
            now = c.clock().timestamp()
            for ago, answers in ((0, True), (c.LABEL_GRACE - 60, True), (c.LABEL_GRACE + 60, False)):
                row = {"event": "task_done", "task": b.id, "ts": c.iso(int(now - ago))}
                with self.subTest(ago=ago), mock.patch.object(c, "ledger_events", return_value=[row]):
                    self.assertEqual(c._answers_for(self.p, b.id, int(now)), answers)
            with mock.patch.object(c, "ledger_events", return_value=[]):
                self.assertFalse(c._answers_for(self.p, b.id, int(now)))

    def test_an_old_date_on_a_commit_does_not_make_a_closed_task_answer_for_it(self):
        started = int(self.git("show", "-s", "--format=%ct", self.start))
        with mock.patch.dict(os.environ, GIT_COMMITTER_DATE=f"{started - 900000} +0000"):
            own = self.commit({self.CSS: "a { color: blue }\n"}, self.other)
        self.assertLess(int(self.git("show", "-s", "--format=%ct", own)), started)
        asked = []
        with mock.patch.object(c, "_answers_for", side_effect=lambda p, tid, at: asked.append(at) or False):
            self.assertIn(self.CSS, self.gaps())
        self.assertEqual(set(asked), {started}, "no commit is older than the one it stands on")

    def test_a_start_after_the_tasks_own_ui_change_hides_nothing(self):
        self.commit({self.PAGE: "<p>two</p>\n"}, self.tid)
        late = self.commit({"b.py": "VALUE = 5\n"}, self.other)
        head = self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        for start in (late, head):
            with self.subTest(start=start):
                self.start = start
                self.assertIn(f"({self.PAGE})", self.gaps())
        self.start = self.commit({self.PAGE: "<p>one</p>\n"}, self.tid)  # taken back: there is nothing to show
        self.assertEqual(self.gaps(), "")

    def test_an_uncommitted_ui_edit_needs_its_picture(self):
        self.commit({self.CSS: "a { color: blue }\n"}, self.other)
        self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        b = self.look()
        with open(os.path.join(self.view.root, self.CSS), "w") as f:
            f.write("a { color: pink }\n")
        self.assertIn(self.CSS, " ".join(cli._close_file_gaps(self.view, b, ["true"])))

    def test_a_commit_off_the_trunk_or_on_a_branch_keeps_the_whole_range(self):
        self.commit({self.CSS: "a { color: blue }\n"}, self.other)
        own = self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        b = self.look(own)
        self.git("-C", self.view.root, "switch", "-qc", "builder")
        self.assertIn(self.CSS, " ".join(cli._close_file_gaps(self.view, b, ["true"])))
        self.git("reset", "-q", "--hard", self.start)  # the trunk does not hold it: a builder can name any task in it
        self.assertIn(self.CSS, self.gaps(own))

    def test_a_history_git_cannot_read_refuses(self):
        self.commit({self.CSS: "a { color: blue }\n"}, self.other)
        self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        b, real = self.look(), c._git
        for word in ("log", "rev-list", "merge-base"):
            def broken(root, *args, **kw):
                if word in args and "--no-replace-objects" in args:
                    return subprocess.CompletedProcess(args, 128, "", "bad object") if kw.get("proc") else kw.get("fail", "")
                return real(root, *args, **kw)
            with self.subTest(word), mock.patch.object(c, "_git", side_effect=broken):
                self.assertIn("cannot read", " ".join(cli._close_file_gaps(self.view, b, ["true"])))
                with self.assertRaisesRegex(cli.UsageError, "cannot read the history"):
                    cli._proof_snapshot(self.view, b)

    ROWS = "".join(f"ROW_{n} = {n}\n" for n in range(1, 31))

    def rows(self, **changed):
        return "".join(f"ROW_{n} = {changed.get(f'r{n}', n)}\n" for n in range(1, 31) if changed.get(f"r{n}", n) != "gone")

    def hunks(self, check="true", **meta):
        """(the proof's files, its hunks as text, the unproven ones) of the close at HEAD, each reversal run against `check`."""
        from types import SimpleNamespace
        b = self.look(**meta)
        snapshot = cli._proof_snapshot(self.view, b)
        diff = self.git("diff", "--no-color", "-U0", snapshot[0], snapshot[1])
        args = SimpleNamespace(quiet=True, run=check, timeout=60, max=50)
        cli.task_prove_hunks(self.view, b, args, snapshot=snapshot)
        said = [ln for ln in diff.splitlines() if ln[:1] in "+-" and ln[:3] not in ("+++", "---")]
        self.assertEqual(args.hunks_result["total"], len([ln for ln in diff.splitlines() if ln.startswith("@@")]))
        return snapshot[2], said, [u["file"] for u in args.hunks_result["unproven"]]

    def test_the_hunk_proof_leaves_other_tasks_hunks_out(self):
        self.commit({"mixed.py": self.ROWS})
        self.start = self.head()
        self.merge({"b.py": "VALUE = 5\n", "mixed.py": self.rows(r2=20)}, self.other)
        self.commit({"a.py": "VALUE = 2\n", "mixed.py": self.rows(r2=20, r15=150)}, self.tid)
        self.commit({"old.py": "VALUE = 6\n", "mixed.py": self.rows(r2=20, r15=150, r28=280)}, self.other)
        files, said, unproven = self.hunks("python3 -c 'import a, mixed; assert a.VALUE == 2 and mixed.ROW_15 == 150'")
        self.assertEqual(files, ["a.py", "mixed.py"])
        self.assertEqual(said, ["-VALUE = 1", "+VALUE = 2", "-ROW_15 = 15", "+ROW_15 = 150"], "the mixed file by its own hunk")
        self.assertEqual(unproven, [])
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.assertEqual(sorted(cli.affected(self.view, self.look())[2]), ["a.py", "mixed.py"], "linked tests, the same change")

    def test_an_own_unproven_hunk_among_others_still_refuses(self):
        self.commit({"mixed.py": self.ROWS})
        self.start = self.head()
        self.commit({"mixed.py": self.rows(r2=20)}, self.other)
        self.commit({"mixed.py": self.rows(r2=20, r15=150)}, self.tid)
        self.commit({"mixed.py": self.rows(r2=20, r15=150, r28=280)}, self.other)
        self.assertEqual(self.hunks("python3 -c 'import mixed; assert mixed.ROW_2 == 20 and mixed.ROW_28 == 280'")[2], ["mixed.py"])

    def test_every_kind_of_own_hunk_stays_in_the_proof(self):
        cases = {
            "an own merge and its resolution": (lambda: self.merge({"a.py": "VALUE = 31\n"}, self.tid, {"own.py": "VALUE = 32\n"}),
                                                ["-VALUE = 1", "+VALUE = 31", "-VALUE = 1", "+VALUE = 32"]),
            "on a side of another task's merge": (lambda: self.merge({"b.py": "VALUE = 33\n"}, self.other, None, self.tid),
                                                  ["-VALUE = 1", "+VALUE = 33"]),
            "a commit that names nobody": (lambda: self.commit({"old.py": "VALUE = 34\n"}), ["-VALUE = 1", "+VALUE = 34"]),
            "a new file and one it removed": (lambda: (os.remove(os.path.join(self.repo, "b.py")),
                                                       self.commit({"new.py": "VALUE = 35\n"}, self.tid)),
                                              ["-VALUE = 33", "+VALUE = 35"]),
            "a line another task had added": (lambda: (self.commit({"mixed.py": self.rows(r9="gone")}),
                                                       setattr(self, "start", self.head()),
                                                       self.commit({"mixed.py": self.ROWS}, self.other),
                                                       self.commit({"mixed.py": self.rows(r9="gone")}, self.tid)), ["-ROW_9 = 9"])}
        for name, (change, expected) in cases.items():
            with self.subTest(name):
                self.tid = self.fm_json("task", "new", f"Change {name}", "--type", "FEATURE", "--tier", "S")["id"]
                self.start = self.head()
                change()
                self.commit({"secret.py": f"SCORE = '{name}'\n"}, self.other)
                self.assertEqual(self.hunks()[1], expected)

    def test_a_start_after_the_own_commit_hides_no_hunk(self):
        self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        self.commit({"b.py": "VALUE = 3\n"}, self.other)
        for start in (self.head(), self.commit({"old.py": "VALUE = 3\n"}, self.other)):
            with self.subTest(start=start):
                self.start = start
                self.assertEqual(self.hunks()[::2], (["a.py"], ["a.py"]))

    def test_where_another_task_rewrote_the_same_lines_every_hunk_of_the_file_stays(self):
        self.commit({"mixed.py": self.ROWS})
        self.start = self.head()
        self.commit({"mixed.py": self.rows(r15=150)}, self.tid)
        self.commit({"mixed.py": self.rows(r15=151, r28=280), "b.py": "VALUE = 5\n"}, self.other)
        files, said, _ = self.hunks()
        self.assertEqual((files, said), (["mixed.py"], ["-ROW_15 = 15", "+ROW_15 = 151", "-ROW_28 = 28", "+ROW_28 = 280"]))

    def test_a_recorded_edit_under_another_tasks_label_stays_in_the_proof(self):
        self.commit({"mixed.py": self.ROWS})
        self.start = self.head()
        self.commit({"mixed.py": self.rows(r2=20), "old.py": "VALUE = 6\n"}, self.other)
        self.commit({"mixed.py": self.rows(r2=20, r15=150)}, self.tid)
        for touched in ({"old.py": None}, {"old.py": None, "mixed.py": None, "b.py": None}):
            with self.subTest(touched=touched), mock.patch.object(c, "task_touches", return_value=touched):
                files, said, _ = self.hunks()
                self.assertEqual((files, said), (["mixed.py", "old.py"], ["-ROW_15 = 15", "+ROW_15 = 150", "-VALUE = 1", "+VALUE = 6"]))
        self.commit({"mixed.py": self.ROWS}, self.tid)  # none of its own is left: the recorded edit alone
        with mock.patch.object(c, "task_touches", return_value={"old.py": None}):
            self.assertIn("old.py", self.hunks()[0])
        self.assertNotIn("old.py", self.hunks()[0])

    def test_a_file_that_became_a_folder_is_taken_back(self):
        os.remove(os.path.join(self.repo, "own.py"))
        self.commit({"own.py/part.py": "VALUE = 7\n"}, self.tid)
        b = self.look()
        self.assertEqual(cli._proof_snapshot(self.view, b)[2], ["own.py", "own.py/part.py"])

    def test_uncommitted_edits_are_in_the_proof(self):
        self.commit({"b.py": "VALUE = 5\n"}, self.other)
        self.commit({"a.py": "VALUE = 2\n"}, self.tid)
        b = self.look()
        with open(os.path.join(self.view.root, "b.py"), "a") as f:
            f.write("MORE = 1\n")
        base, tree, files = cli._proof_snapshot(self.view, b)
        self.assertEqual(files, ["a.py", "b.py"])
        self.assertIn("+MORE = 1", self.git("diff", "-U0", base, tree))
        self.assertNotIn("+VALUE = 5", self.git("diff", "-U0", base, tree))


class DetachedBatchProof(Base):
    """A first-parent merge can carry two tasks whose IDs appear only on side commits."""

    def batch(self, *, shared=False, missing=False, binary=True):
        tid, start = self.task()
        other = self.fm_json("task", "new", "Change b", "--type", "FEATURE", "--tier", "S",
                             "--ac", "works :: true", "--step", "s", "--scope", "b.py")["id"]
        self.direct("T-9999", {".github/workflows/ci.yml": "name: earlier\n"})
        parent = self.head()
        self.git("switch", "-qc", "batch")
        self.put({"a.py": "VALUE = 2\n", "tests/test_a.py": "import a\nassert a.VALUE == 2\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", f"Change a\n\nSampo-Task: {tid}")
        self.put({"b.py": "VALUE = 3\n"})
        if binary:
            self.put({"asset.bin": "bytes\0here\n"})
        if shared:
            self.put({"a.py": "VALUE = 2\nMORE = True\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "Change b" if missing else f"Change b\n\nSampo-Task: {other}")
        self.git("switch", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", "Merge K-10: two changes", "batch")
        lane = os.path.join(self.tmp, "snapshot")
        self.git("worktree", "add", "-q", "--detach", lane, self.head())
        second = self.brief(other)
        second.detached = True
        second.meta.update(base=start, base_tree=self.git("rev-parse", start + "^{tree}").strip())
        c.save_brief(self.p, second)
        return c.find_project(lane), self.brief(tid), second, parent

    def test_unproven_binary_in_shared_merge_blocks_both_closes(self):
        from types import SimpleNamespace
        p, a, b, parent = self.batch()
        first = cli._proof_snapshot(p, a)
        second = cli._proof_snapshot(p, b)
        self.assertEqual(first[2], ["a.py", "asset.bin", "b.py", "tests/test_a.py"])
        self.assertEqual(second[2], first[2])
        self.assertEqual((first[0], second[0]), (parent, parent))
        self.fm("check", "affected", "python3 tests/run.py {names}")
        cmd, linked, changed = cli.affected(p, a)
        self.assertTrue(cmd)
        self.assertIn("tests/test_a.py", linked)
        self.assertEqual(sorted(changed), first[2])
        args = SimpleNamespace(quiet=True, run="python3 -c 'import a'", timeout=30, max=10)
        with self.assertRaisesRegex(cli.UsageError, "binary"):
            cli.task_prove_hunks(p, a, args, snapshot=first)
        with self.assertRaisesRegex(cli.UsageError, "binary"):
            cli.task_prove_hunks(p, b, args, snapshot=second)

    def test_first_proof_cannot_leave_unproven_text_to_a_small_or_dropped_sibling(self):
        from types import SimpleNamespace
        p, a, b, parent = self.batch(binary=False)
        for status in (b.status, "dropped"):
            b.meta["status"] = status
            c.save_brief(self.p, b)
            snapshot = cli._proof_snapshot(p, a)
            self.assertEqual(snapshot[0], parent)
            self.assertEqual(snapshot[2], ["a.py", "b.py", "tests/test_a.py"])
            args = SimpleNamespace(quiet=True, run="python3 -c 'import a; assert a.VALUE == 2'", timeout=30, max=10)
            self.assertEqual(cli.task_prove_hunks(p, a, args, snapshot=snapshot), 1)
            self.assertEqual([r["file"] for r in args.hunks_result["unproven"]], ["b.py"])

    def test_shared_writes_keep_both_changes(self):
        p, a, _, _ = self.batch(shared=True)
        self.assertTrue({"a.py", "asset.bin", "b.py"} <= set(cli._proof_snapshot(p, a)[2]))

    def test_an_unnamed_change_cannot_be_discarded(self):
        p, a, _, _ = self.batch(missing=True)
        self.assertTrue({"a.py", "asset.bin", "b.py"} <= set(cli._proof_snapshot(p, a)[2]))


    def test_missing_closed_dropped_or_late_sibling_remains_in_proof(self):
        p, a, b, parent = self.batch()
        for status, base in (("dropped", parent), ("done", parent), ("planned", self.head()), ("planned", "bad")):
            with self.subTest(status=status, start=base):
                b.meta.update(status=status, base=base)
                c.save_brief(self.p, b)
                self.assertIn("asset.bin", cli._proof_snapshot(p, a)[2])
        b.meta.update(status="done", base=parent)
        c.save_brief(self.p, b)
        proof = dict(task=b.id, merge=self.head(), parent=parent, proven=1,
                     tree=self.git("rev-parse", "HEAD^{tree}").strip(), paths=["asset.bin", "b.py"])
        for wrong in (dict(parent=self.head()), dict(merge=parent), dict(tree=parent), dict(paths=["b.py"]),
                      dict(task=a.id), dict(proven=0)):
            c.log_event(p, "task_done", task=b.id, data=dict(close_status="done", merge_proof={**proof, **wrong}))
            self.assertIn("asset.bin", cli._proof_snapshot(p, a)[2])
        os.remove(b.path)
        self.assertIn("asset.bin", cli._proof_snapshot(p, a)[2])

    def test_scoped_batch_finishes_both_tasks_without_charging_an_earlier_workflow(self):
        self.finish_batch()

    def test_skipped_ablation_gives_the_other_close_no_credit(self):
        self.finish_batch(skip_first=True)

    def test_first_medium_close_refuses_a_small_siblings_unnoticed_change(self):
        self.finish_batch(unnoticed=True)

    def finish_batch(self, skip_first=False, unnoticed=False):
        self.fm("check", "affected", "python3 -m unittest {tests}")
        start = self.head()
        tasks = {}
        for name in ("a", "b"):
            tier = "S" if unnoticed and name == "b" else "M"
            tid = self.fm_json("task", "new", "Change " + name, "--type", "FEATURE", "--tier", tier,
                               "--ac", f"check {name} :: python3 test_{name}.py",
                               "--step", f"Update {name}.py and test_{name}.py",
                               "--scope", f"{name}.py,test_{name}.py")["id"]
            brief = self.brief(tid)
            brief.meta.update(base=start, base_tree=self.git("rev-parse", start + "^{tree}").strip())
            c.save_brief(self.p, brief)
            tasks[name] = tid
        workflow = ".github/workflows/ci.yml"
        owner = self.fm_json("task", "new", "Earlier workflow", "--type", "FEATURE", "--tier", "S")["id"]
        self.direct(owner, {workflow: "name: earlier\n"})
        parent = self.head()
        self.git("switch", "-qc", "batch")
        for name, tid in tasks.items():
            expected = "> 0" if unnoticed and name == "b" else "== 2"
            check = (f"import unittest\nimport {name}\n\nclass Value(unittest.TestCase):\n"
                     f"    def test_value(self):\n        assert {name}.VALUE {expected}\n\n"
                     "if __name__ == '__main__':\n    unittest.main()\n")
            self.put({f"{name}.py": "VALUE = 2\n", f"test_{name}.py": check})
            self.git("add", "-A")
            self.git("commit", "-qm", f"Change {name}\n\nSampo-Task: {tid}")
        self.git("switch", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", "Merge K-10: two changes", "batch")
        lane = os.path.join(self.tmp, "snapshot")
        self.git("worktree", "add", "-q", "--detach", lane, self.head())
        p = c.find_project(lane)
        for name, tid in tasks.items():
            with self.subTest(tid=tid):
                b = self.brief(tid)
                c.log_event(p, "touched", task=tid, data={"file": os.path.join(lane, workflow), "tool": "edit"})
                self.assertIn(workflow, c.task_touches(p, tid))
                lenses = [arg for role in ("intent", "edge", "adversary", "operator", "maintainer")
                          for arg in ("--lens", role + ": ok")]
                self.assertEqual(set(cli._task_files(p, b)[0]), {f"{name}.py", f"test_{name}.py"})
                all_paths = ["a.py", "b.py", "test_a.py", "test_b.py"]
                own = [f"{name}.py", f"test_{name}.py"]
                required = all_paths if name == "a" or skip_first else own
                self.assertEqual(cli._proof_snapshot(p, b)[2], required)
                skip = ["--skip-ablate"] if skip_first and name == "a" else []
                result = self.fm("task", "finish", tid, *skip, "--run", f"python3 test_{name}.py", "--audit", "self",
                                 "--docs", "none: test", "--lesson", "fixture", "--json", *lenses,
                                 cwd=lane, check=False, env={"PYTHONDONTWRITEBYTECODE": "1"}, timeout=180)
                if unnoticed:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("no check notices", result.stderr)
                    self.assertIn(f"b.py (owned by {tasks['b']})", result.stderr)
                    self.assertIn(f"Close {tasks['b']} with proof first", result.stderr)
                    self.assertIn(f"narrow the proof for {tid}", result.stderr)
                    self.assertNotIn(f"owned by {tid}", result.stderr)
                    self.assertNotEqual(self.brief(tasks["b"]).status, "done")
                    self.assertNotEqual(self.brief(tid).status, "done")
                    return
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(self.brief(tid).status, "done")
                closed = list(c.ledger_events(p, ("task_done",), task=tid))[-1]["data"]
                if skip:
                    self.assertNotIn("merge_proof", closed)
                    continue
                row = closed["merge_proof"]
                self.assertEqual((row["merge"], row["parent"]), (self.head(), parent))
                self.assertEqual(row["proven"], len(required) // 2)
                self.assertEqual(row["paths"], own)
        self.assertEqual(self.git("-C", lane, "status", "--porcelain"), "")


class ForeignLandings(Base):
    """T-14795: a task nothing landed reads only its own paths: a fix inside another task's merge is that task's, while an
    unlabelled trunk commit's files and the pending ones stay."""

    def test_a_fix_inside_another_tasks_merge_leaves_only_the_unlabelled_and_pending_files(self):
        tid, base = self.task(scope="a.py")
        self.land("T-0998", {"old.py": "VALUE = 2\n", "b.py": "VALUE = 2\n"}, base)
        self.put({"own.py": "VALUE = 4\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "Plain trunk fix")
        self.put({"pend.py": "x = 1\n"})
        view = cli._own_view(self.p, self.brief(tid), base)
        self.assertEqual(view.files, ["own.py", "pend.py"])
        self.assertEqual(view.proof_files(c.worktree_tree(self.repo)), ["own.py", "pend.py"])

    def test_every_close_reader_of_a_focused_task_leaves_out_what_only_other_tasks_landed(self):
        # The recorded start is a snapshot tree, which no log can start from: every file an unlabelled commit ever made
        # stayed the task's. A batch branch's merge names no task, its commits do.
        tid, base = self.task(scope="a.py")
        b = self.brief(tid)
        self.assertNotEqual(c.task_base(self.repo, b), base, "a focus records a tree")
        self.direct("T-0998", {"old.py": "VALUE = 2\n"})
        self.git("checkout", "-q", "-b", "batch")
        self.put({"b.py": "VALUE = 2\n"})
        self.git("commit", "-qam", "T-0997 Change b")
        self.put({"own.py": "VALUE = 2\n"})
        self.git("commit", "-qam", "Repair the batch")
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", "Merge batch 5", "batch")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.assertEqual(cli._own_view(self.p, b, c.task_base(self.repo, b)).files, ["own.py"], "nobody's commit stays")
        self.assertEqual(sorted(cli._task_view(self.p, b)[0]), ["own.py"], "the scope and unwired checks read these")
        self.assertEqual(sorted(cli.affected(self.p, b)[2]), ["own.py"], "the linked tests are picked from these")


class Guard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(CLI, encoding="utf-8") as f:
            cls.source = f.read()
        # T-14375: analyze the unchanged checkout once. Planted changes below still
        # parse their entire input independently. Keep only names after setup.
        tree = ast.parse(cls.source)
        cls.scoped = []
        cls.found = _offenders(tree, cls.scoped)
        cls.calls = {fn.name: {n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
                     for fn in tree.body if isinstance(fn, ast.FunctionDef) and fn.name in READERS}

    def test_no_function_but_the_view_and_the_named_ones_reads_a_base_diff_itself(self):
        bad = {k: v for k, v in self.found.items() if k not in VIEW and k not in ALLOWED}
        self.assertEqual(bad, {}, "a close-time reader diffs the task's base itself: go through cli._own_view (the "
                                  "landed task's own change), or name the function in ALLOWED with its reason")

    @staticmethod
    def _stats_reader(pin="snapshot = _proof_snapshot(p, b, siblings=args._proof_siblings)", unpack="base, tree, paths = snapshot"):
        return ("def _ablate():\n    try:\n        " + pin + "\n        try:\n            affected(p, b)\n"
                "        except NoAffectedRunner:\n            " + unpack + "\n            stats = " +
                SCOPED["_ablate"] + "\n    finally:\n        pass\n")

    def test_scoped_reads_cannot_hide_an_extra_or_replaced_base_diff(self):
        self.assertTrue(SCOPED.keys().isdisjoint(ALLOWED), "a pinned read must never allow arbitrary diffs")
        self.assertCountEqual(self.scoped, SCOPED)
        for name, call in SCOPED.items():
            with self.subTest(name=name):
                scoped = self._stats_reader() if name == "_ablate" else f"def {name}():\n    {call}\n"
                extra = '    c._git(p.root, "diff", base, "HEAD")\n'
                self.assertEqual(offenders(scoped), {})
                self.assertIn(name, offenders(scoped + extra))
                self.assertIn(name, offenders(scoped.splitlines(True)[0] + extra))
                self.assertIn("other", offenders(scoped.replace(name, "other")))

    def test_binary_stats_must_read_the_pinned_snapshot(self):
        for sample in (self._stats_reader(unpack="base, tree, paths = other"),
                       self._stats_reader(pin="snapshot = other"),
                       self._stats_reader(pin="snapshot = _proof_snapshot(p, other, siblings=args._proof_siblings)"),
                       self._stats_reader(pin="snapshot = _proof_snapshot(p, b, siblings=args._proof_siblings)\n        snapshot = other"),
                       self._stats_reader(unpack="base, tree, paths = snapshot\n            tree = other"),
                       self._stats_reader(pin="if bad:\n            snapshot = _proof_snapshot(p, b, siblings=args._proof_siblings)")):
            with self.subTest(sample=sample):
                self.assertIn("_ablate", offenders(sample))

    def test_each_reader_goes_through_the_view(self):
        for name in READERS:
            self.assertIn(name, self.calls)
            self.assertIn("_own_view", self.calls[name], f"{name} must read the task's change through _own_view")

    def test_the_view_does_read_the_primitives_and_every_allowed_name_still_does(self):
        found = self.found  # a stale allow-list entry would hide a later offender under its name
        for name in sorted(VIEW | set(ALLOWED)):
            self.assertIn(name, found, f"{name} no longer calls a base-diff primitive: drop it from the guard's lists")

    def test_a_planted_reader_that_diffs_the_base_is_caught(self):
        planted = self.source + ("\n\ndef _eleventh_gap(p, b):\n    base = c.task_base(p.root, b)\n"
                                 "    return smap.changed(p.root, base)\n")
        bad = {k for k in offenders(planted) if k not in VIEW and k not in ALLOWED}
        self.assertEqual(bad, {"_eleventh_gap"})

    def test_a_planted_git_diff_in_a_method_or_a_nested_helper_is_caught(self):
        src = ("class K:\n    def m(self, p, base):\n        return c._git(p.root, 'diff', '--numstat', base)\n\n\n"
               "def outer(p, base):\n    def inner():\n        return subprocess.run(['git', 'diff', base])\n    return inner()\n\n\n"
               "def fine(p):\n    return c._git(p.root, 'log', '-1')\n")
        self.assertEqual(sorted(offenders(src)), ["K.m", "outer"])

    def test_a_planted_reader_that_calls_the_symbol_helper_is_caught(self):  # T-6869 review: the helper is a primitive too
        src = "def _eleventh_gap(p, b):\n    return _symbol_names(p.root, b, 'x', ['a.py'])\n"
        self.assertEqual(sorted(offenders(src)), ["_eleventh_gap"])

    def test_a_planted_task_diff_or_landed_change_is_caught(self):
        src = "def a(p, b):\n    return c.task_diff(p.root, 'x')\n\n\ndef b(p, x):\n    return c.landed_change(p.root, x)\n"
        self.assertEqual(sorted(offenders(src)), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
