"""T-10544 (child of T-10491): the workspace of a task that is not a code change. the task folder is made once, `inside`
accepts only paths under it (a `..` step or a symlink that leaves it is refused), and the worker role has no tool that
edits code."""
# map-links: plugin/lib/sampo/work.py
import os
import re
import stat
import sys
import unittest

from helpers import ForemanTestCase, PLUGIN

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core as c  # noqa: E402
from sampo import work  # noqa: E402


class NonCodeWorkspace(ForemanTestCase):
    def test_workspace_makes_state_work_t_n_once_and_private(self):
        d = work.workspace("T-12")
        self.assertEqual(d, os.path.join(c.state_dir(), "work", "T-12"))
        self.assertTrue(os.path.isdir(d))
        self.assertEqual(stat.S_IMODE(os.stat(d).st_mode), 0o700)
        with open(os.path.join(d, "a.md"), "w") as f:
            f.write("kept")
        self.assertEqual(work.workspace("T-12"), d, "the same folder the second time")
        self.assertEqual(os.listdir(d), ["a.md"], "and nothing in it is touched")

    def test_a_bad_id_is_refused_so_no_folder_is_made_outside_work(self):
        for bad in ("../x", "T-1/../../x", "", None, "T-", "x", "T-1;rm", "/etc"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                work.workspace(bad)
        self.assertFalse(os.path.exists(os.path.join(c.state_dir(), "x")))

    def test_inside_accepts_a_path_under_the_workspace(self):
        d = work.workspace("T-7")
        self.assertTrue(work.inside("T-7", os.path.join(d, "report.md")))
        self.assertTrue(work.inside("T-7", "report.md"), "a relative path is read against the workspace")
        self.assertTrue(work.inside("T-7", os.path.join(d, "sub", "deep", "x.md")), "not made yet is fine")
        self.assertTrue(work.inside("T-7", d))

    def test_inside_refuses_dot_dot_and_other_places(self):
        d = work.workspace("T-7")
        for bad in (os.path.join(d, "..", "T-8", "x.md"), "../x.md", "sub/../../x", os.path.join(d, "a", "..", "..", "b"),
                    os.path.join(c.state_dir(), "work", "T-8", "x.md"), "/etc/passwd", d + "-evil/x", "", "  ", "a\0b", None, 5):
            self.assertFalse(work.inside("T-7", bad), repr(bad))
        self.assertFalse(work.inside("not an id", "x"))

    def test_inside_refuses_a_symlink_that_leaves_the_workspace(self):
        d = work.workspace("T-7")
        outside = os.path.join(self.tmp, "outside")
        os.makedirs(outside)
        os.symlink(outside, os.path.join(d, "link"))
        os.symlink(os.path.join(outside, "nope.md"), os.path.join(d, "dangling"))
        os.symlink("/etc/passwd", os.path.join(d, "passwd"))
        for bad in ("link", "link/x.md", os.path.join(d, "link", "x.md"), "dangling", "passwd"):
            self.assertFalse(work.inside("T-7", bad), bad)
        os.symlink(os.path.join(d, "real.md"), os.path.join(d, "alias.md"))
        self.assertTrue(work.inside("T-7", "alias.md"), "a link that stays inside is fine")

    def test_a_workspace_that_is_itself_a_link_is_refused(self):
        os.makedirs(os.path.join(c.state_dir(), "work"), exist_ok=True)
        os.symlink(self.tmp, os.path.join(c.state_dir(), "work", "T-9"))
        with self.assertRaises(ValueError):
            work.workspace("T-9")
        self.assertFalse(work.inside("T-9", "x.md"), "its resolved place is not under the work folder's own T-9")

    def test_redirected_work_parent_cannot_create_or_list_another_folders_files(self):
        # T-10544. Checking only the final task folder trusts a redirected work root.
        outside = os.path.join(self.tmp, "unrelated")
        os.makedirs(os.path.join(outside, "T-31"))
        with open(os.path.join(outside, "T-31", "private.md"), "w") as f:
            f.write("fixture")
        os.makedirs(c.state_dir(), exist_ok=True)
        os.symlink(outside, work.root())
        with self.subTest("containment"):
            self.assertFalse(work.inside("T-31", "private.md"))
        with self.subTest("history"):
            self.assertEqual(work.produced("T-31"), [])
        with self.subTest("creation"), self.assertRaises(ValueError):
            work.workspace("T-32")
        self.assertFalse(os.path.lexists(os.path.join(outside, "T-32")))

    def test_parent_swapped_while_creating_a_workspace_does_not_receive_the_new_folder(self):
        from unittest import mock
        if os.mkdir not in os.supports_dir_fd or not hasattr(os, "O_NOFOLLOW"):
            return
        outside = os.path.join(self.tmp, "elsewhere")
        os.makedirs(outside)
        work.workspace("T-11")
        real_mkdir = os.mkdir

        def swap(name, *args, **kwargs):
            if os.path.basename(name) == "T-12":
                os.rename(work.root(), work.root() + "-old")
                os.symlink(outside, work.root())
            return real_mkdir(name, *args, **kwargs)

        with mock.patch.object(os, "mkdir", swap):
            with self.assertRaises(ValueError):
                work.workspace("T-12")
        self.assertFalse(os.path.lexists(os.path.join(outside, "T-12")))

    def test_produced_lists_the_files_made_and_skips_links_that_leave(self):
        self.assertEqual(work.produced("T-3"), [])
        d = work.workspace("T-3")
        os.makedirs(os.path.join(d, "sub"))
        for name in ("b.md", os.path.join("sub", "a.md")):
            with open(os.path.join(d, name), "w") as f:
                f.write("x")
        os.symlink("/etc/passwd", os.path.join(d, "leak.md"))
        self.assertEqual(work.produced("T-3"), ["b.md", os.path.join("sub", "a.md")])

    def test_the_worker_role_lists_no_code_edit_tool(self):
        with open(os.path.join(PLUGIN, "agents", "worker.md"), encoding="utf-8") as f:
            head = f.read().split("---")[1]
        tools = re.search(r"^tools:\s*(.+)$", head, re.M).group(1)
        names = {t.strip() for t in tools.split(",")}
        self.assertTrue({"Read", "Write"} <= names, names)
        self.assertFalse(names & {"Edit", "MultiEdit", "NotebookEdit", "Bash", "Agent", "Task"}, names)

    def test_the_kind_brief_names_the_folder_the_done_when_and_the_lens(self):
        text = work.brief("MESSAGE", "T-5", "tell the team", "say the freeze starts Monday")
        self.assertIn(work.path("T-5"), text)
        self.assertIn("MESSAGE", text)
        self.assertIn("freeze starts Monday", text)
        self.assertIn("sent only after their yes", text)
        self.assertIn("approved draft", text)
        self.assertNotIn("$", text, "every placeholder is filled")
        self.assertIn("no\n", work.brief("DOCUMENT", "T-5", "t").split("## Reaches outside\n")[1])
        with self.assertRaises(ValueError):
            work.brief("FIX", "T-5", "t")


class ProjectWorkspace(ForemanTestCase):
    """Project-local numbers and titles are both allowed to coincide."""

    def setUp(self):
        super().setUp()
        from helpers import git_repo
        import json
        self.title = "Write a weekly summary"
        self.owners = []
        for repo in (self.repo, git_repo(self.tmp, name="other")):
            self.fm("init", cwd=repo)
            tid = json.loads(self.fm("task", "new", self.title, "--type", "DOCUMENT", "--tier", "S",
                                     "--ac", "The summary is complete :: true", "--json", cwd=repo).stdout)["id"]
            self.assertEqual(tid, "T-0001")
            self.owners.append(c.find_project(repo))
        self.tid = tid
        self.a, self.b = self.owners

    def worker(self, p):
        import json
        return json.loads(self.fm("lane", "brief", self.tid, "--json", cwd=p.root).stdout)

    def close(self, p):
        return self.fm("task", "finish", self.tid, "--audit", "Read the report",
                       "--lens", "DOCUMENT: summary answers the question", cwd=p.root, check=False)

    def test_same_id_title_and_filename_are_distinct_in_worker_guard_history_and_close(self):
        from pathlib import Path
        from sampo import workhist
        a = self.worker(self.a)
        report = Path(a["workspace"]) / "weekly.md"
        report.write_text("First project summary")
        b = self.worker(self.b)
        self.assertNotEqual(a["workspace"], b["workspace"])
        self.assertIn(a["workspace"], Path(a["path"]).read_text())
        self.assertIn(b["workspace"], Path(b["path"]).read_text())
        self.assertEqual(a["workspace"], os.path.join(self.a.dir, "work", self.tid))
        self.assertTrue(work.inside(self.tid, report, project=self.a))
        self.assertFalse(work.inside(self.tid, report, project=self.b))
        self.assertIn("weekly.md", workhist.rows(self.a)[0]["evidence"]["files"])
        self.assertNotIn("weekly.md", workhist.rows(self.b)[0]["evidence"]["files"])
        bad = self.close(self.b)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("deliverable", bad.stderr)
        (Path(b["workspace"]) / "weekly.md").write_text("Second project summary")
        self.assertEqual(report.read_text(), "First project summary")
        for p in self.owners:
            ok = self.close(p)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertEqual(c.find_brief(p, self.tid).status, "done")

    def test_unowned_legacy_files_are_never_claimed_even_when_the_brief_header_matches(self):
        from pathlib import Path
        from sampo import workhist
        old = Path(work.workspace(self.tid))
        old_brief = work.brief("DOCUMENT", self.tid, self.title)
        (old / "BRIEF.md").write_text(old_brief)
        (old / "report.md").write_text("A different project")
        for p in self.owners:
            self.assertEqual(workhist.rows(p)[0]["evidence"]["files"], [])
            self.assertNotEqual(self.close(p).returncode, 0)
            self.assertNotEqual(self.worker(p)["workspace"], str(old))
            self.assertFalse(work.inside(self.tid, old / "report.md", project=p))
            self.assertNotEqual(self.close(p).returncode, 0)
        self.assertEqual((old / "BRIEF.md").read_text(), old_brief)
        self.assertEqual((old / "report.md").read_text(), "A different project")

    def test_concurrent_registration_is_private_idempotent_and_preserves_recovered_files(self):
        from concurrent.futures import ThreadPoolExecutor
        from pathlib import Path
        import shutil
        import threading
        barrier = threading.Barrier(2)

        def register(p):
            barrier.wait(timeout=10)
            return work.workspace(self.tid, project=p)

        with ThreadPoolExecutor(max_workers=2) as pool:
            one, two = pool.map(register, [self.a, self.a])
            self.assertEqual(one, two)
            one, other = pool.map(register, self.owners)
        self.assertNotEqual(one, other)
        self.assertEqual(stat.S_IMODE(os.stat(one).st_mode), 0o700)
        report = Path(one) / "saved.md"
        report.write_text("Recovered after restart")
        backup = one + "-old"
        os.rename(one, backup)
        shutil.copytree(backup, one)
        self.assertEqual(work.workspace(self.tid, project=self.a), one)
        self.assertEqual(work.produced(self.tid, project=self.a), ["saved.md"])
        self.assertEqual(work.produced(self.tid, project=self.b), [])
        self.assertEqual(report.read_text(), "Recovered after restart")

    def test_project_redirect_or_wrong_owner_cannot_supply_a_workspace(self):
        from pathlib import Path
        wrong = c.Project(self.a.slug, self.a.root, self.b.dir)
        other = Path(work.workspace(self.tid, project=self.b))
        (other / "other.md").write_text("Other project")
        for parent in (self.a.dir, os.path.join(self.a.dir, "work"), os.path.join(self.a.dir, "work", self.tid)):
            with self.subTest(parent=parent):
                real = parent + ".original"
                os.makedirs(parent, exist_ok=True)
                os.rename(parent, real)
                os.symlink(parent.replace(self.a.dir, self.b.dir), parent)
                try:
                    self.assertFalse(work.inside(self.tid, "other.md", project=self.a))
                    self.assertEqual(work.produced(self.tid, project=self.a), [])
                    with self.assertRaises(ValueError):
                        work.workspace("T-0077" if parent != os.path.join(self.a.dir, "work", self.tid) else self.tid,
                                       project=self.a)
                    self.assertFalse((other.parent / "T-0077").exists())
                finally:
                    os.unlink(parent)
                    os.rename(real, parent)
        with self.assertRaises(ValueError):
            work.workspace(self.tid, project=wrong)
        with self.assertRaises(c.PolicyError):
            work.finish_evidence(self.b, c.find_brief(self.a, self.tid))


    def test_a_folder_swap_during_publication_cannot_put_one_brief_in_another_project(self):
        from pathlib import Path
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes
        own = Path(work.workspace(self.tid, project=self.a))
        other = Path(work.workspace(self.tid, project=self.b))
        foreign = other / "BRIEF.md"
        foreign.write_text("Keep this assignment")
        write = c.write_atomic

        def swap(path, *args, **kwargs):
            if os.path.basename(path) == "BRIEF.md":
                own.rename(own.with_suffix(".saved"))
                own.symlink_to(other)
            return write(path, *args, **kwargs)

        with mock.patch.object(c, "write_atomic", side_effect=swap):
            with self.assertRaises(c.PolicyError):
                lanes.noncode_brief(self.a, c.find_brief(self.a, self.tid), SimpleNamespace(json=True))
        self.assertEqual(foreign.read_text(), "Keep this assignment")

    def test_the_writer_must_match_the_tasks_project_and_id(self):
        from types import SimpleNamespace
        from sampo import lanes
        foreign = c.find_brief(self.a, self.tid)
        with self.assertRaises(c.PolicyError):
            lanes.noncode_brief(self.b, foreign, SimpleNamespace(json=True))
        self.assertFalse(os.path.exists(work.path(self.tid, project=self.b)))
        foreign.meta["id"] = "T-0042"
        with self.assertRaises(c.PolicyError):
            lanes.noncode_brief(self.a, foreign, SimpleNamespace(json=True))
        self.assertFalse(os.path.exists(work.path("T-0042", project=self.a)))


@unittest.skipUnless(work._PIN_PARENT and os.link in os.supports_dir_fd, "requires pinned directories")
class SubmitText(ForemanTestCase):
    """T-14750. The lead can store returned text without letting a worker write state."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def assign(self, kind="DOCUMENT", *extra, focus=True):
        import json
        from pathlib import Path
        task = self.fm("task", "new", "Report on the sample", "--type", kind, "--tier", "S",
                       "--ac", "The report covers the sample :: true", "--step", "write the report", "--json", *extra)
        self.tid = json.loads(task.stdout)["id"]
        out = self.fm("lane", "brief", self.tid, "--json")
        self.ws = Path(json.loads(out.stdout)["workspace"])
        if focus:
            self.fm("focus", self.tid)

    def submit(self, name="report.md", text="Sample report\n", **kw):
        return self.fm("task", "submit", self.tid, name, "--json", input=text, check=False, **kw)

    def test_a_focused_document_can_receive_one_scoped_output_without_being_finished(self):
        import json
        self.assign("DOCUMENT", "--scope", "report.md")
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.status, "active")
        body = "## Summary\nA single item was reviewed.\n"
        result = self.submit(text=body)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["file"], "report.md")
        self.assertNotIn("single item", result.stdout + result.stderr)
        report = self.ws / "report.md"
        self.assertEqual(report.read_text(), body)
        self.assertEqual(stat.S_IMODE(report.stat().st_mode), 0o600)
        self.assertEqual(report.stat().st_nlink, 1)
        self.assertIn("output sha256", work.finish_evidence(self.p, b))
        self.assertNotEqual(self.submit(text="Replace it").returncode, 0)
        self.assertNotEqual(self.submit("other.md").returncode, 0)
        self.assertEqual(report.read_text(), body)
        self.assertEqual(sorted(f.name for f in self.ws.iterdir()), ["BRIEF.md", "report.md"])
        self.assertEqual(c.find_brief(self.p, self.tid).status, "active")

    def test_a_document_that_edits_tracked_repo_guides_is_judged_by_their_repo_check(self):
        # T-1765 (kith): the two guides are the deliverable; fenced code in them is the guide's business, and their
        # repo check (the verify command) is the judge. An office output keeps its strict rules (next test).
        import subprocess
        from pathlib import Path
        root = Path(self.repo)
        (root / "docs/guide").mkdir(parents=True)
        for name in ("storage", "workloads"):
            (root / f"docs/guide/{name}.md").write_text(f"# {name}\n\nOld text.\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "guides"], check=True)
        (root / "docs/guide/storage.md").write_text("# storage\n\n```\nsampo storage check\n```\n")
        (root / "docs/guide/workloads.md").write_text("# workloads\n\nNew text.\n")
        self.assign("DOCUMENT", "--scope", "docs/guide/storage.md", "--scope", "docs/guide/workloads.md",
                    "--ac", "guides build :: python3 -c 'print(1)'", focus=False)
        b = c.find_brief(self.p, self.tid)
        evidence = work.finish_evidence(self.p, b)
        self.assertIn("repo guides sha256", evidence)
        self.assertIn("judged by their checks", evidence)

    def test_a_repo_guide_edit_with_no_repo_check_is_refused_and_an_office_output_stays_strict(self):
        import subprocess
        from pathlib import Path
        root = Path(self.repo)
        (root / "docs/guide").mkdir(parents=True)
        (root / "docs/guide/storage.md").write_text("# storage\n\nOld text.\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "guide"], check=True)
        import json
        tid = json.loads(self.fm("task", "new", "Guide wording", "--type", "DOCUMENT", "--tier", "S", "--scope",
                                 "docs/guide/storage.md", "--ac", "the guide reads well", "--step", "edit the guide",
                                 "--json").stdout)["id"]
        with self.assertRaisesRegex(c.PolicyError, "no repo check"):
            work.finish_evidence(self.p, c.find_brief(self.p, tid))
        tid = json.loads(self.fm("task", "new", "Office report", "--type", "DOCUMENT", "--tier", "S", "--scope",
                                 "report.md", "--ac", "the report covers it :: true", "--step", "write it",
                                 "--json").stdout)["id"]  # not in the repo: an office output, as before
        with self.assertRaises(c.PolicyError):
            work.finish_evidence(self.p, c.find_brief(self.p, tid))

    def test_ops_close_judges_the_repo_file_its_own_check_names_and_refuses_one_outside_the_root(self):
        import json
        import subprocess
        from pathlib import Path
        root = Path(self.repo)
        (root / "docs/ops").mkdir(parents=True)
        (root / "docs/ops/runbook.md").write_text("# Runbook\n\n## Read-back\nThe queue is empty.\n\n## Undo\nRestart it.\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "runbook"], check=True)
        self.assign("OPS", "--scope", "docs/ops/runbook.md", "--ac", "runbook is current :: grep -q Undo docs/ops/runbook.md",
                    focus=False)
        b = c.find_brief(self.p, self.tid)
        b.meta.update(approval="approved")  # an OPS task is a draft until the user approves it
        c.save_brief(self.p, b)
        self.assertIn("repo deliverable sha256", work.finish_evidence(self.p, b))  # the repo file, bound by its digest
        (root / "docs/ops/runbook.md").write_text("# Runbook\n\n## Read-back\nNo undo here.\n")
        with self.assertRaisesRegex(c.PolicyError, "Undo"):
            work.finish_evidence(self.p, c.find_brief(self.p, self.tid))
        tid = json.loads(self.fm("task", "new", "Outside runbook", "--type", "OPS", "--tier", "S", "--scope",
                                 "../outside.md", "--ac", "the runbook is current :: grep -q Undo docs/ops/runbook.md",
                                 "--step", "check it", "--json").stdout)["id"]
        with self.assertRaisesRegex(c.PolicyError, "copy it into"):
            work.finish_evidence(self.p, c.find_brief(self.p, tid))

    def test_ops_remains_a_draft_even_with_both_sections(self):
        self.assign("OPS")
        body = "## Read-back\nOne item is visible.\n## Undo\nRestore the previous item.\n"
        got = self.submit("report.txt", body)
        self.assertEqual(got.returncode, 0, got.stderr)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual((b.status, b.meta["approval"], b.meta["draft"]), ("active", "pending", True))
        with self.assertRaisesRegex(c.PolicyError, "approval"):
            work.finish_evidence(self.p, b)

    def analysis_archive(self, value=5, source="amounts.csv", extra=None):
        import io
        import json
        import zipfile
        from test_deliverable import xlsx
        stream, workbook = io.BytesIO(), io.BytesIO()
        xlsx(workbook, f'<c r="B7"><v>{value}</v></c>')
        spec = {"source": source, "table": {"cell": "Summary!B7", "agg": "sum", "column": "amount"}}
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("totals.xlsx", workbook.getvalue())
            archive.writestr("checks.json", json.dumps(spec))
            archive.writestr("amounts.csv", "amount\n2\n3\n")
            if extra:
                archive.writestr(extra, "unexpected")
        return stream.getvalue()

    def test_analysis_submission_checks_values_and_binds_sources_before_finish(self):
        self.assign("ANALYSIS", "--scope", "totals.xlsx", "--scope", "amounts.csv", "--scope", "checks.json")
        for invalid in (b"corrupt", b"X" * (work.ARCHIVE_LIMIT + 1), self.analysis_archive(6),
                        self.analysis_archive(source="../other.csv"),
                        self.analysis_archive(extra="other.txt")):
            with self.assertRaises(c.PolicyError):
                work.submit(self.p, self.tid, "totals.xlsx", invalid, analysis=True)
            self.assertEqual(os.listdir(self.ws), ["BRIEF.md"])
        import subprocess
        from helpers import FM
        result = subprocess.run([sys.executable, FM, "task", "submit", self.tid, "totals.xlsx", "--analysis", "--json"],
                                env=dict(os.environ, FOREMAN_HOME=self.home), cwd=self.repo, timeout=60,
                                input=self.analysis_archive(), capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"amounts.csv", result.stdout)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.status, "active")
        self.assertIn("sources sha256", work.finish_evidence(self.p, b))
        (self.ws / "amounts.csv").write_text("amount\n10\n")
        with self.assertRaises(c.PolicyError):
            work.finish_evidence(self.p, b)

    def test_analysis_restarts_only_with_identical_inputs_and_never_replaces_an_output(self):
        self.assign("ANALYSIS")
        data = self.analysis_archive()

        def submit():
            work.submit(self.p, self.tid, "totals.xlsx", data, analysis=True)

        amounts = self.ws / "amounts.csv"
        amounts.symlink_to(self.ws / "BRIEF.md")
        with self.assertRaises(c.PolicyError):
            submit()
        self.assertTrue(amounts.is_symlink())
        amounts.unlink()
        amounts.write_text("different")
        with self.assertRaises(c.PolicyError):
            submit()
        self.assertEqual(amounts.read_text(), "different")
        self.assertEqual(sorted(os.listdir(self.ws)), ["BRIEF.md", "amounts.csv"])
        amounts.write_text("amount\n2\n3\n")
        inode = amounts.stat().st_ino
        submit()
        self.assertEqual(amounts.stat().st_ino, inode)
        with self.assertRaises(c.PolicyError):
            submit()

    def test_analysis_requires_the_complete_scope_and_an_analysis_assignment(self):
        for kind in ("DOCUMENT", "ANALYSIS"):
            self.assign(kind, "--scope", "totals.xlsx")
            with self.assertRaises(c.PolicyError):
                work.submit(self.p, self.tid, "totals.xlsx", self.analysis_archive(), analysis=True)
            self.assertEqual(os.listdir(self.ws), ["BRIEF.md"])

    def test_a_headless_assignment_cannot_publish_a_lead_report(self):
        from unittest import mock
        self.assign()
        with mock.patch.dict(os.environ, {c.HEADLESS_ENV: "1"}):
            with self.assertRaisesRegex(c.PolicyError, "lead"):
                work.submit(self.p, self.tid, "report.md", b"Sample report")
        self.assertFalse((self.ws / "report.md").exists())

    def test_only_current_task_and_matching_private_brief(self):
        self.assign(focus=False)
        self.assertNotEqual(self.submit().returncode, 0)
        self.fm("focus", self.tid)
        self.assertNotEqual(self.submit(env={"FOREMAN_WORKER_OF": self.tid}).returncode, 0)
        brief = self.ws / "BRIEF.md"
        original = brief.read_text()
        brief.write_text(original + "\nDifferent assignment.\n")
        self.assertNotEqual(self.submit().returncode, 0)
        brief.unlink()
        self.assertNotEqual(self.submit().returncode, 0)
        source = self.ws / "source"
        source.write_text(original)
        brief.symlink_to(source)
        self.assertNotEqual(self.submit().returncode, 0)
        brief.unlink()
        os.link(source, brief)
        self.assertNotEqual(self.submit().returncode, 0)
        source.unlink()
        other = self.ws.with_name("unassigned")
        self.ws.rename(other)
        self.ws.symlink_to(other)
        self.assertNotEqual(self.submit().returncode, 0)
        self.assertFalse((other / "report.md").exists())
        self.ws.unlink()
        self.assertNotEqual(self.submit().returncode, 0)
        self.assertFalse(self.ws.exists(), "submit cannot create an assignment")

    def test_moving_focus_invalidates_the_assigned_text_destination(self):
        self.assign()
        old, target = self.tid, self.ws / "report.md"
        picked = self.fm("task", "-p", self.p.slug, "submit", old, "report.md", input="Text", check=False)
        self.assertNotEqual(picked.returncode, 0)
        self.assertIn("current project", picked.stderr)
        self.assign("ANALYSIS")
        self.assertNotEqual(old, self.tid)
        self.assertNotEqual(self.fm("task", "submit", old, target.name, input="Text", check=False).returncode, 0)
        self.assertFalse(target.exists())
        self.assertNotEqual(self.submit().returncode, 0)
        self.assertFalse((self.ws / "report.md").exists())

    def test_two_returns_publish_the_first_whole_file_only(self):
        from concurrent.futures import ThreadPoolExecutor
        self.assign()
        name = "summary.txt"
        with self.assertRaises(c.PolicyError):
            work.submit(self.p, self.tid, name, b"invalid UTF-8 \xff")
        self.assertFalse((self.ws / name).exists())

        def publish(letter):
            body = letter * 65536
            try:
                work.submit(self.p, self.tid, name, body)
                return body
            except c.PolicyError:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            saved = [r for r in pool.map(publish, [b"a", b"b"]) if r]
        self.assertEqual(len(saved), 1)
        self.assertEqual((self.ws / name).read_bytes(), saved[0])
        self.assertEqual(sorted(f.name for f in self.ws.iterdir()), ["BRIEF.md", name])

    def test_no_paths_binary_overflow_or_output_link(self):
        self.assign()
        brief = self.ws / "BRIEF.md"
        saved = brief.read_bytes()
        for name in ("BRIEF.md", "BrIeF.Md", "../other.md", "folder/name.md", "a\\b.txt",
                     "/tmp/report.txt", "checks.json", "script.py", "file.xlsx", ".draft.md"):
            with self.subTest(name=name):
                self.assertNotEqual(self.submit(name).returncode, 0)
        for text in ("", " \n", "\u00a0", "bad\0input", "control\x1b", "é" * 32769):
            with self.subTest(size=len(text)):
                self.assertNotEqual(self.submit(text=text).returncode, 0)
        self.assertEqual(list(self.ws.iterdir()), [brief])
        output = self.ws / "report.md"
        output.symlink_to(brief)
        self.assertNotEqual(self.submit().returncode, 0)
        self.assertTrue(output.is_symlink())
        self.assertEqual(brief.read_bytes(), saved)


if __name__ == "__main__":
    unittest.main()
