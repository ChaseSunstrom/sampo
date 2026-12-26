"""T-1089: change many files in one call. fm edit applies a batch of exact replacements atomically (each old text unique
unless --all, every file inside the active task's scope); fm sub runs a regex codemod with a preview; fm lane max sets
how many builders may be out at once."""
import json
import os
import unittest

from helpers import ForemanTestCase


class _Files(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for name, text in (("a.py", "x = 1\ny = 2\n"), ("b.py", "x = 1\nx = 1\n"), ("c.py", "z = 3\n")):
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(text)
        tid = self.fm_json("task", "new", "Rename", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true", "--step", "a",
                           "--scope", "a.py", "--scope", "b.py")["id"]
        self.fm("focus", tid)

    def read(self, name):
        with open(os.path.join(self.repo, name)) as f:
            return f.read()

    def edit(self, spec, *args, check=True):
        return self.fm("edit", *args, input=json.dumps(spec), check=check)


class BatchEdit(_Files):
    def test_a_batch_applies_every_replacement(self):
        out = self.edit([{"file": "a.py", "old": "x = 1", "new": "x = 10"}, {"file": "a.py", "old": "y = 2", "new": "y = 20"},
                         {"file": "b.py", "old": "x = 1", "new": "x = 5", "all": True}]).stdout
        self.assertEqual(self.read("a.py"), "x = 10\ny = 20\n")
        self.assertEqual(self.read("b.py"), "x = 5\nx = 5\n")
        self.assertIn("a.py", out)
        self.assertIn("2 replacements", out)

    def test_all_or_nothing(self):
        p = self.edit([{"file": "a.py", "old": "x = 1", "new": "x = 10"}, {"file": "a.py", "old": "nope", "new": "q"}], check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("not found", p.stdout + p.stderr)
        self.assertEqual(self.read("a.py"), "x = 1\ny = 2\n", "nothing written when one entry fails")

    def test_an_ambiguous_old_text_is_refused_without_all(self):
        p = self.edit([{"file": "b.py", "old": "x = 1", "new": "x = 5"}], check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("2 times", p.stdout + p.stderr)

    def test_dry_run_writes_nothing(self):
        out = self.edit([{"file": "a.py", "old": "x = 1", "new": "x = 10"}], "--dry-run").stdout
        self.assertIn("a.py", out)
        self.assertEqual(self.read("a.py"), "x = 1\ny = 2\n")

    def test_a_file_outside_the_task_scope_is_refused(self):
        p = self.edit([{"file": "c.py", "old": "z = 3", "new": "z = 4"}], check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("scope", p.stdout + p.stderr)
        self.assertEqual(self.read("c.py"), "z = 3\n")

    def test_the_guard_decides_as_it_would_for_an_edit(self):
        # a settings file in scope is still the guard's: Claude Code's settings never change behind its back
        os.makedirs(os.path.join(self.repo, ".claude"))
        with open(os.path.join(self.repo, ".claude", "settings.json"), "w") as f:
            f.write('{"a": 1}\n')
        tid = self.fm_json("task", "new", "Settings", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true", "--step", "a",
                           "--scope", ".claude")["id"]
        self.fm("focus", tid)
        p = self.edit([{"file": ".claude/settings.json", "old": '"a": 1', "new": '"a": 2'}], check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("settings.json", p.stdout + p.stderr)
        with open(os.path.join(self.repo, ".claude", "settings.json")) as f:
            self.assertEqual(f.read(), '{"a": 1}\n')

    def test_a_path_outside_the_project_is_refused(self):
        p = self.edit([{"file": "../outside.py", "old": "a", "new": "b"}], check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("outside the project", p.stdout + p.stderr)

    def test_review_crlf_is_kept(self):
        with open(os.path.join(self.repo, "a.py"), "w", newline="") as f:
            f.write("x = 1\r\ny = 2\r\n")
        self.edit([{"file": "a.py", "old": "x = 1", "new": "x = 9"}])
        with open(os.path.join(self.repo, "a.py"), newline="") as f:
            self.assertEqual(f.read(), "x = 9\r\ny = 2\r\n")

    def test_nul_files_are_refused_and_lf_old_text_matches_crlf(self):
        # T-1424: fm code refused a NUL file and matched LF text in a CRLF file; plain fm edit did neither
        with open(os.path.join(self.repo, "c.py"), "w") as f:
            f.write("z = 3\n")
        with open(os.path.join(self.repo, "a.py"), "w", newline="") as f:
            f.write("x = 1\r\ny = 2\r\n")
        with open(os.path.join(self.repo, "b.py"), "w") as f:
            f.write("x = 1\0\n")
        p = self.edit([{"file": "b.py", "old": "x = 1", "new": "x = 2"}], check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("NUL", p.stdout + p.stderr)
        self.assertEqual(self.read("b.py"), "x = 1\0\n")
        self.edit([{"file": "a.py", "old": "x = 1\ny = 2\n", "new": "x = 9\ny = 8\n"}])
        with open(os.path.join(self.repo, "a.py"), newline="") as f:
            self.assertEqual(f.read(), "x = 9\r\ny = 8\r\n")

    def test_review_glob_scope_matches(self):
        os.makedirs(os.path.join(self.repo, "lib"))
        with open(os.path.join(self.repo, "lib", "m.py"), "w") as f:
            f.write("q = 1\n")
        tid = self.fm_json("task", "new", "Glob", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true", "--step", "a",
                           "--scope", "lib/*.py")["id"]
        self.fm("focus", tid)
        self.edit([{"file": "lib/m.py", "old": "q = 1", "new": "q = 2"}])
        self.assertEqual(self.read("lib/m.py"), "q = 2\n")

    def test_review_a_malformed_block_refuses_the_batch(self):
        spec = "@@ a.py\n<<<\nx = 1\n===\nx = 7\n>>>\n@@ b.py\n<<<\nx = 1\n===\nx = 3\n"  # the second never closes
        p = self.fm("edit", input=spec, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("block", p.stdout + p.stderr)
        self.assertEqual(self.read("a.py"), "x = 1\ny = 2\n")

    def test_blocks_under_one_header_all_apply(self):
        # T-1191: the second <<< === >>> block under one @@ header was skipped silently and the first applied
        spec = "@@ a.py\n<<<\nx = 1\n===\nx = 10\n>>>\n<<<\ny = 2\n===\ny = 20\n>>>\n"
        out = self.fm("edit", input=spec).stdout
        self.assertEqual(self.read("a.py"), "x = 10\ny = 20\n")
        self.assertIn("2 replacements", out)
        p = self.fm("edit", input="<<<\nx = 10\n===\nx = 1\n>>>\n", check=False)  # no file named at all
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.read("a.py"), "x = 10\ny = 20\n")
        p = self.fm("edit", input="@@ a.py\n<<<\nx = 10\n===\nx = 1\n>>>\n<<<\ny = 20\n==\ny = 2\n>>>\n", check=False)
        self.assertNotEqual(p.returncode, 0, "a typo'd second block refuses the batch, never skips")
        self.assertEqual(self.read("a.py"), "x = 10\ny = 20\n")

    def test_block_with_empty_new_text_deletes(self):
        # T-1213 (recorded as the README demo): === straight into >>> was counted as an incomplete block
        self.fm("edit", input="@@ a.py\n<<<\ny = 2\n===\n>>>\n")
        self.assertEqual(self.read("a.py"), "x = 1\n\n")

    def test_review_a_path_rule_blocks_as_for_an_edit(self):
        self.fm("rule", "add", "b\\.py$", "--on", "path", "--why", "frozen")
        p = self.edit([{"file": "b.py", "old": "x = 1", "new": "x = 5", "all": True}], check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("frozen", p.stdout + p.stderr)

    def test_review_a_failed_write_leaves_every_file_as_it_was(self):
        os.makedirs(os.path.join(self.repo, "ro"))
        with open(os.path.join(self.repo, "ro", "c.py"), "w") as f:
            f.write("k = 1\n")
        tid = self.fm_json("task", "new", "Ro", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true", "--step", "a",
                           "--scope", "a.py", "--scope", "ro")["id"]
        self.fm("focus", tid)
        os.chmod(os.path.join(self.repo, "ro"), 0o555)
        try:
            if os.access(os.path.join(self.repo, "ro"), os.W_OK):
                self.skipTest("running as root: a read-only folder is still writable")
            p = self.edit([{"file": "a.py", "old": "x = 1", "new": "x = 10"}, {"file": "ro/c.py", "old": "k = 1", "new": "k = 2"}],
                          check=False)
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(self.read("a.py"), "x = 1\ny = 2\n", "nothing written when one file can't be")
        finally:
            os.chmod(os.path.join(self.repo, "ro"), 0o755)

    def test_mid_publish_error_rolls_back_completed_replacements(self):
        from unittest.mock import patch
        from sampo import edit
        paths = [os.path.join(self.repo, x + ".py") for x in ("a", "b")]
        before = {path: edit._read(path) for path in paths}
        replace = os.replace
        def publish(src, dst):
            if dst == paths[1]:
                raise OSError("fixture refused the second rename")
            replace(src, dst)
        with patch.object(edit.os, "replace", side_effect=publish), self.assertRaises(OSError):
            edit._write(dict.fromkeys(paths, "new\n"), before)
        self.assertEqual({path: edit._read(path) for path in paths}, before)
        self.assertFalse([f for f in os.listdir(self.repo) if f.startswith(".fmedit-")])

    def test_rollback_never_takes_back_a_concurrent_edit(self):
        from unittest.mock import patch
        from sampo import core as c, edit
        paths = [os.path.join(self.repo, x + ".py") for x in ("a", "b")]
        before = {path: edit._read(path) for path in paths}
        replace = os.replace
        def publish(src, dst):
            if dst == paths[1]:
                with open(paths[0], "w") as f:
                    f.write("other session")
                raise OSError("fixture refusal")
            replace(src, dst)
        with patch.object(edit.os, "replace", side_effect=publish), self.assertRaisesRegex(c.PolicyError, "a.py"):
            edit._write(dict.fromkeys(paths, "new\n"), before)
        self.assertEqual(self.read("a.py"), "other session")
        self.assertEqual(edit._read(paths[1]), before[paths[1]])
        self.assertFalse([f for f in os.listdir(self.repo) if f.startswith(".fmedit-")])

    def test_a_spec_file_for_builders(self):
        spec = os.path.join(self.tmp, "batch.json")
        with open(spec, "w") as f:
            json.dump([{"file": "a.py", "old": "y = 2", "new": "y = 3"}], f)
        self.fm("edit", "--file", spec)
        self.assertEqual(self.read("a.py"), "x = 1\ny = 3\n")

    def test_block_format(self):
        spec = "@@ a.py\n<<<\nx = 1\n===\nx = 7\n>>>\n"
        self.fm("edit", input=spec)
        self.assertEqual(self.read("a.py"), "x = 7\ny = 2\n")

    def test_no_active_task_refuses(self):
        self.fm("checkpoint", "--note", "pause")
        st = self.fm_json("state")
        if st.get("active"):
            self.fm("task", "drop", st["active"]["id"], "test", "--force")
        p = self.edit([{"file": "a.py", "old": "x = 1", "new": "x = 9"}], check=False)
        self.assertNotEqual(p.returncode, 0)


class SeriesPublication(_Files):
    """T-14745. The transaction starts after independent bundle replay has pinned the trees."""

    def git(self, *args):
        import subprocess
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def setUp(self):
        from pathlib import Path
        from sampo import core as c
        super().setUp()
        self.p = c.find_project(self.repo)
        self.git("add", "a.py", "b.py", "c.py")
        self.git("commit", "-qm", "base")
        self.path = Path(self.repo, "a.py")
        old = self.read("a.py")
        self.path.write_text("x = 42\n")
        self.git("add", "a.py")
        self.row = dict(author="Builder <builder@example.invalid>", date="1759300200 +0530", message="The change\n\nDetails\n",
                        source="a" * 40, tree=self.git("write-tree"), files={"a.py": (old, self.read("a.py"))})
        self.git("restore", "--source=HEAD", "--staged", "--worktree", "--", "a.py")
        self.plan = dict(base=self.git("rev-parse", "HEAD"), branch=self.git("branch", "--show-current"),
                         digest="d" * 64, commits=[self.row])

    def apply(self):
        from sampo import edit
        return edit._publish_series(self.p, self.plan, self.plan["digest"])

    def test_a_crash_after_the_last_commit_is_reconciled_only_by_matching_apply(self):
        from pathlib import Path
        from unittest.mock import patch
        from sampo import edit
        position = edit._series_position
        marker = Path(self.p.dir, "series-pending.json")

        def stop(p, plan):
            result = position(p, plan)
            if result[0]:
                raise KeyboardInterrupt
            return result

        with patch.object(edit, "_series_position", side_effect=stop), self.assertRaises(KeyboardInterrupt):
            self.apply()
        tip = self.git("rev-parse", "HEAD")
        original = marker.read_bytes()
        self.assertEqual(edit._publish_series(self.p, self.plan, None), 1)
        self.assertEqual(marker.read_bytes(), original, "preview never cleans up")
        with patch.object(edit, "_write", side_effect=AssertionError("never rewrite a completed change")):
            for index, value in enumerate(("T-9999", "f" * 64, 1, "0" * 40)):
                wrong = json.loads(original)
                wrong[index] = value
                marker.write_text(json.dumps(wrong))
                self.assertEqual(self.apply(), 1)
                self.assertEqual(json.loads(marker.read_bytes()), wrong)
            marker.write_bytes(original)
            self.assertEqual(self.apply(), 1)
            self.assertFalse(marker.exists())
            self.assertEqual(self.apply(), 1)
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)
        self.assertEqual(self.git("rev-parse", "HEAD^"), self.plan["base"])
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_stop_reports_the_published_commit_even_if_recording_it_failed(self):
        from unittest.mock import patch
        from sampo import core as c, edit
        position = edit._series_position
        interrupted = False

        def stop_once(p, plan):
            nonlocal interrupted
            result = position(p, plan)
            if result[0] and not interrupted:
                interrupted = True
                raise OSError("interrupted after commit")
            return result

        with patch.object(edit, "_series_position", side_effect=stop_once), self.assertRaises(c.PolicyError) as exc:
            self.apply()
        tip = self.git("rev-parse", "HEAD")
        self.assertNotEqual(tip, self.plan["base"])
        self.assertIn("interrupted after commit", str(exc.exception))
        self.assertIn(f"1/1 commits landed, HEAD {tip}", str(exc.exception))
        self.assertEqual(self.apply(), 1)
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)

    def test_unverified_position_on_stop_keeps_the_original_error_and_last_confirmed_prefix(self):
        from unittest.mock import patch
        from sampo import core as c, edit
        base = self.plan["base"]
        with patch.object(edit, "_series_position", side_effect=[(0, base), c.PolicyError("moved")]), \
                patch.object(edit, "_series_step", side_effect=c.PolicyError("publication refused")), \
                self.assertRaises(c.PolicyError) as exc:
            self.apply()
        self.assertIn("publication refused", str(exc.exception))
        self.assertIn("last confirmed 0/1", str(exc.exception))
        self.assertIn(f"HEAD {base}", str(exc.exception))

    def test_lane_and_headless_callers_cannot_start_a_reviewed_series(self):
        from pathlib import Path
        from unittest.mock import patch
        from sampo import core as c
        before = self.path.read_text()
        for name, caller in (("lane", patch.object(self.p, "lane", self.repo)),
                             ("headless lane", patch.object(c, "headless_lane", return_value=self.repo)),
                             ("headless pilot", patch.object(c, "headless_pilot", return_value=True))):
            with self.subTest(caller=name), caller:
                with self.assertRaisesRegex(c.PolicyError, "supervised main checkout"):
                    self.apply()
                self.assertEqual(self.path.read_text(), before)
                self.assertFalse(Path(self.p.dir, "series-pending.json").exists())
                self.assertEqual(self.git("rev-parse", "HEAD"), self.plan["base"])

    def test_missing_committer_identity_is_refused_before_the_first_edit(self):
        from pathlib import Path
        from sampo import core as c
        self.git("config", "user.name", "")
        before = self.path.read_text()
        with self.assertRaisesRegex(c.PolicyError, "committer identity"):
            self.apply()
        self.assertEqual(self.path.read_text(), before)
        self.assertFalse(Path(self.p.dir, "series-pending.json").exists())
        self.assertEqual(self.git("rev-parse", "HEAD"), self.plan["base"])

    def test_an_untracked_arrival_after_staging_wins_and_other_edits_roll_back(self):
        from pathlib import Path
        from unittest.mock import patch
        from sampo import edit
        path, new = str(self.path), str(Path(self.repo, "late.py"))
        old = self.path.read_text()
        link = os.link

        def race(src, dst):
            Path(dst).write_text("mine\n")
            link(src, dst)

        with patch.object(os, "link", side_effect=race), self.assertRaises(FileExistsError):
            edit._write({path: "edit\n", new: "candidate\n"}, {path: old, new: None}, create=True)
        self.assertEqual(self.path.read_text(), old)
        self.assertEqual(Path(new).read_text(), "mine\n")
        self.assertEqual(list(Path(self.repo).glob(".fmedit-*")), [])

    def test_a_preexisting_intent_to_add_without_a_series_marker_stays_the_owners(self):
        from sampo import core as c
        self.git("rm", "-q", "a.py")
        self.git("commit", "-qm", "without a")
        self.plan["base"] = self.git("rev-parse", "HEAD")
        self.row["files"]["a.py"] = (None, "x = 42\n")
        self.path.write_text("x = 42\n")
        self.git("add", "-N", "a.py")
        with self.assertRaisesRegex(c.PolicyError, "tracked edits"):
            self.apply()
        self.assertEqual(self.git("rev-parse", "HEAD"), self.plan["base"])
        self.assertEqual(self.path.read_text(), "x = 42\n")

    def test_only_index_contention_retries_and_an_exhausted_attempt_resumes_without_reediting(self):
        from pathlib import Path
        from unittest.mock import patch
        from sampo import core as c, edit
        lock = Path(self.repo, ".git", "index.lock")
        lock.write_text("busy")
        with patch.object(c, "_git", wraps=c._git) as calls, self.assertRaisesRegex(c.PolicyError, "index.lock"):
            self.apply()
        self.assertEqual(sum("commit" in call.args for call in calls.call_args_list), 3)
        self.assertEqual(lock.read_text(), "busy")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.plan["base"])
        lock.unlink()
        with patch.object(edit, "_write", side_effect=AssertionError("duplicate edit")):
            self.assertEqual(self.apply(), 1)
            self.assertEqual(self.apply(), 1)
        self.assertEqual(self.git("rev-list", "--count", self.plan["base"] + "..HEAD"), "1")
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), self.row["tree"])

    def test_unrelated_edits_and_matching_edits_without_a_resume_record_stay_uncommitted(self):
        from sampo import core as c
        for text in ("x = 42\n", "x = 99\n"):
            self.path.write_text(text)
            with self.assertRaises(c.PolicyError):
                self.apply()
            self.assertEqual(self.path.read_text(), text)
            self.assertEqual(self.git("rev-parse", "HEAD"), self.plan["base"])

    def test_interruption_and_foreign_index_change_do_not_authorize_extra_files(self):
        from pathlib import Path
        from unittest.mock import patch
        from sampo import core as c, edit
        write = edit._write

        def interrupt(*a, **kwargs):
            write(*a, **kwargs)
            raise KeyboardInterrupt

        with patch.object(edit, "_write", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            self.apply()
        Path(self.repo, "b.py").write_text("someone_else = 1\n")
        self.git("add", "b.py")
        with self.assertRaises(c.PolicyError):
            self.apply()
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "b.py")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.plan["base"])

    def test_changed_permissions_before_commit_fail_the_tree_check(self):
        from unittest.mock import patch
        from sampo import core as c, edit
        write = edit._write

        def change_mode(*args, **kwargs):
            write(*args, **kwargs)
            self.path.chmod(0o755)

        with patch.object(edit, "_write", side_effect=change_mode), self.assertRaisesRegex(c.PolicyError, "tree"):
            self.apply()
        self.assertEqual(self.git("rev-parse", "HEAD"), self.plan["base"])
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_a_different_commit_with_the_same_tree_is_not_a_completed_prefix(self):
        from sampo import core as c
        self.path.write_text("x = 42\n")
        self.git("commit", "-qam", "a different change")
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), self.row["tree"])
        with self.assertRaisesRegex(c.PolicyError, "prefix"):
            self.apply()


class Sub(_Files):
    def test_preview_counts_then_apply(self):
        out = self.fm("sub", r"x = (\d)", r"x = \g<1>0", "--glob", "*.py").stdout
        self.assertIn("a.py: 1", out)
        self.assertIn("b.py: 2", out)
        self.assertEqual(self.read("a.py"), "x = 1\ny = 2\n", "preview writes nothing")
        self.fm("sub", r"x = (\d)", r"x = \g<1>0", "--glob", "*.py", "--apply")
        self.assertEqual(self.read("b.py"), "x = 10\nx = 10\n")

    def test_review_sub_stays_inside_the_project(self):
        out = self.fm("sub", "x", "y", "--glob", "../**/*.py", check=False)
        self.assertNotIn("..", out.stdout)

    def test_review_a_bad_replacement_is_a_usage_error(self):
        p = self.fm("sub", "x", r"\9", "--glob", "*.py", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("Traceback", p.stderr)

    def test_max_caps_the_files(self):
        p = self.fm("sub", "x", "y", "--glob", "*.py", "--apply", "--max", "1", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("--max", p.stdout + p.stderr)


class LaneMax(ForemanTestCase):
    def test_the_builder_cap_is_a_setting(self):
        self.fm("init")
        self.assertIn("2", self.fm("lane", "max").stdout)
        self.fm("lane", "max", "4")
        self.assertIn("4", self.fm("lane", "max").stdout)
        self.assertEqual(self.fm("lane", "max", "50", check=False).returncode, 0)  # T-3297: the ceiling is 100
        self.assertNotEqual(self.fm("lane", "max", "101", check=False).returncode, 0)
        p = self.fm("lane", "max", "²", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("Traceback", p.stderr)


class Hint(ForemanTestCase):
    def test_the_third_edit_of_one_file_points_at_fm_edit_once(self):
        self.fm("init")
        self.fm("task", "new", "t", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a", "--focus")
        path = os.path.join(self.repo, "a.py")
        notes = [self.hook("PostToolUse", {"tool_name": "Edit", "tool_input": {"file_path": path}}).stdout for _ in range(5)]
        self.assertEqual(sum("sampo edit" in n for n in notes), 1, notes)
        self.assertIn("sampo edit", notes[2])

    def test_a_subagents_edits_get_no_batch_hint(self):
        # T-1104: a builder's edits raised the hint in the main thread's context
        self.fm("init")
        self.fm("task", "new", "t", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a", "--focus")
        path = os.path.join(self.repo, "b.py")
        notes = [self.hook("PostToolUse", {"tool_name": "Edit", "tool_input": {"file_path": path}, "agent_id": "a1"}).stdout
                 for _ in range(7)]
        self.assertFalse(any("fm edit" in n for n in notes), notes)
        self.assertFalse(any("without a check" in n for n in notes), notes)  # T-1110: nor the thrash note

    def test_a_subagents_failed_run_gives_this_thread_no_note(self):
        # T-1110: a builder's red run put "Suspects: …" and its failure (against this thread's task) into this context
        self.fm("init")
        self.fm("task", "new", "t", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a", "--focus")
        err = "Traceback (most recent call last):\n  File \"x.py\", line 3\nKeyError: 'col'\nFAIL: test_x"
        pl = {"tool_name": "Bash", "tool_input": {"command": "python3 x.py"}, "error": err}
        with open(os.path.join(self.repo, "x.py"), "w") as f:  # changed and on the stack: a suspect
            f.write("a = 1\nb = 2\nc = {}['col']\n")
        self.assertEqual(self.hook("PostToolUseFailure", dict(pl, agent_id="a1")).stdout.strip(), "")
        self.assertIn("Suspects", self.hook("PostToolUseFailure", pl).stdout)  # this thread's own failure still notes


class SweepSiteProof(ForemanTestCase):
    """T-8682. Only a real run on these files can settle the claim."""
    def setUp(self):
        import subprocess
        super().setUp()
        self.fm("init")
        self.path = os.path.join(self.repo, "items.txt")
        self.write(b"old old\r\nold\r\n")
        subprocess.run(["git", "-C", self.repo, "add", "items.txt"], check=True)
        self.rule = ("batch", "--sweep", "old", "--to", "new", "--glob", "*.txt")
        self.checks = ("grep -q new items.txt", "grep -q 'new new' items.txt")

    def write(self, text):
        with open(self.path, "wb") as f:
            f.write(text)

    def focus(self, checks=None, scope="items.txt"):
        criteria = [s for cmd in checks or self.checks for s in ("--ac", "confirm replacement :: " + cmd)]
        self.tid = self.fm_json("task", "new", "Replace old items", "--type", "CLEAN", "--tier", "S", *criteria,
                                "--step", "change one row", "--scope", scope, "--focus")["id"]

    def refuse(self, *flags, why):
        res = self.fm(*self.rule, *flags, check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn(why, res.stderr + res.stdout)
        self.assertNotIn("Traceback", res.stderr)

    def test_sweep_queue_requires_scoped_task_with_checks_before_claim(self):
        self.refuse("--claim-site", why="active")
        self.focus(("true",))
        self.refuse("--claim-site", why="check")
        self.focus(scope="other.txt")
        self.refuse("--claim-site", why="scope")
        self.focus()
        self.assertEqual(self.fm_json(*self.rule, "--claim-site")["site"], "items.txt:1")

    def test_sweep_queue_never_treats_worker_success_or_an_older_tree_as_proof(self):
        from sampo import core as c
        self.focus()
        a = self.fm_json(*self.rule, "--claim-site")
        self.assertEqual((a["site"], a["requires_edit"], a["remaining"]), ("items.txt:1", True, 2))
        self.assertFalse(a["written"] or a["verified"])
        settle = ("--settle-site", a["token"])
        self.write(b"new new\r\nold\r\n")
        self.fm("task", "evidence", self.tid, "--run", self.checks[0])
        self.fm("task", "evidence", self.tid, self.checks[1], "exit 0")
        self.refuse(*settle, why="evidence")
        self.fm("task", "evidence", self.tid, "--run", self.checks[1])
        self.write(b"new new\r\nold\r\nextra\r\n")
        self.refuse(*settle, why="evidence")
        self.write(b"new new\r\nold\r\n")
        receipt = self.fm_json(*self.rule, *settle)
        self.assertEqual((receipt["remaining"], receipt["site"]), (1, a["site"]))
        self.assertFalse(receipt["verified"] or receipt["written"])
        self.assertNotEqual(self.fm(*self.rule, *settle, check=False).returncode, 0)
        b = self.fm_json(*self.rule, "--claim-site")
        self.assertEqual(b["site"], "items.txt:2")
        self.assertIsNone(self.fm_json(*self.rule, "--claim-site")["site"])
        self.write(b"new new\r\nnew\r\n")
        for cmd in self.checks:
            self.fm("task", "evidence", self.tid, "--run", cmd)
        self.assertEqual(self.fm_json(*self.rule, "--settle-site", b["token"])["remaining"], 0)
        self.assertIsNone(self.fm_json(*self.rule, "--claim-site")["site"])
        task = c.find_brief(c.find_project(self.repo), self.tid)
        self.assertEqual(task.status, "active")
        self.assertFalse(any(a.checked for a in task.acceptance()))

    def test_sweep_queue_replays_no_edit_and_checks_the_exact_bytes_including_crlf(self):
        self.focus()
        a = self.fm_json(*self.rule, "--claim-site")
        self.write(b"new new\r\nold\r\n")
        failed = self.fm_json(*self.rule, "--fail-site", a["token"])
        self.assertEqual(failed["failures"], 1)
        second = self.fm_json(*self.rule, "--claim-site")
        if second["site"] != a["site"]:
            second = self.fm_json(*self.rule, "--claim-site")
        self.assertEqual(second["site"], a["site"])
        self.assertFalse(second["requires_edit"])
        self.write(b"new new\nold\r\n")
        for cmd in self.checks:
            self.fm("task", "evidence", self.tid, "--run", cmd)
        self.assertNotEqual(self.fm(*self.rule, "--settle-site", second["token"], check=False).returncode, 0)
        self.assertNotEqual(self.fm(*self.rule, "--to", "better", "--fail-site", second["token"],
                                    check=False).returncode, 0)

    def test_sweep_queue_project_lock_and_checkpoint_keep_neither_rule_nor_ticket(self):
        from pathlib import Path
        from sampo import core as c
        self.focus()
        p = Path(c.find_project(self.repo).dir)
        rule = (*self.rule, "--to", "uniqueReplacementOnlyForThisSweep")
        receipt = self.fm_json(*rule, "--claim-site")
        self.assertIsNotNone(receipt["token"])
        saved = list(p.glob("sweep-*.json"))
        self.assertEqual(len(saved), 1)
        for path in [*saved, p / ".lock"]:
            self.assertNotIn(rule[-1], path.read_text())
            self.assertNotIn(receipt["token"], path.read_text())
        self.assertNotEqual(self.fm("batch", "--claim-site", check=False).returncode, 0)

    def test_sweep_queue_avoids_shape_analysis_on_every_pull(self):
        from unittest import mock
        from sampo import edit
        paths, rows = {}, []
        with mock.patch.object(edit, "_symbols", side_effect=AssertionError("unneeded parse")), \
                mock.patch.object(edit, "_site_shape", side_effect=AssertionError("unneeded shape")):
            edit._sweep_changes(self.repo, "old", "new", "*.txt", manifest=(paths, rows))
        self.assertEqual(paths, {"items.txt": self.path})
        self.assertEqual([row[0] for row in rows], ["items.txt:1", "items.txt:2"])
        self.assertEqual(rows[0][2], edit._site_hash("new new\r\n"))

    def test_sweep_queue_no_receipt_for_an_untracked_line_or_missing_final_line(self):
        import subprocess
        self.focus()
        self.write(b"old")
        self.refuse("--claim-site", "--to", "", why="final line")
        token = self.fm_json(*self.rule, "--claim-site")["token"]
        subprocess.run(["git", "-C", self.repo, "rm", "--cached", "-qf", "items.txt"], check=True)
        self.refuse("--fail-site", token, why="missing")

    def test_sweep_queue_rejects_mixed_modes_before_editing(self):
        self.focus()
        stamp = self.fm_json(*self.rule)["digest"]
        for flags in (("--apply", "--expect", stamp), ("--suggest",), ("--plan-lanes",), ("--lane",), ("T-1",)):
            self.assertNotEqual(self.fm(*self.rule, "--claim-site", *flags, check=False).returncode, 0)
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), b"old old\r\nold\r\n")


class SweepManifest(_Files):
    """T-8681. The retained builder's six sites and two shapes, through the ordinary batch and edit guards."""

    def setUp(self):
        super().setUp()
        self.put("a.py", 'def one():\r\n    value = legacy_get(cfg, "a")\r\n    other = legacy_get(cfg, "b")\r\n'
                 '    return legacy_get(store)\r\n')
        self.put("b.py", 'def two():\n    first = legacy_get(cfg, "c")\n    return legacy_get(store2)\n')
        self.put("c.py", 'def three():\n    fourth = legacy_get(cfg, "e")\n')
        self.put("local.py", "legacy_get(work)\n")
        self.track("a.py", "b.py", "c.py")
        self.rule = ("batch", "--sweep", r"legacy_get\(", "--to", "get(", "--glob", "*.py")

    def put(self, name, text):
        with open(os.path.join(self.repo, name), "w", newline="") as f:
            f.write(text)

    def track(self, *names):
        import subprocess
        subprocess.run(["git", "-C", self.repo, "add", "--", *names], check=True)

    def focus_all(self):
        self.fm("task", "new", "Sweep sites", "--type", "CLEAN", "--tier", "S", "--ac", "test :: true",
                "--step", "replace old getter", "--scope", "*.py", "--focus")

    def test_open_two_separate_builder_briefs_and_check_for_zero_unfinished_sites(self):
        from sampo import core as c
        tid = self.fm_json("task", "new", "Migrate calls", "--type", "CLEAN", "--tier", "S",
                           "--ac", "uses the new getter :: grep -q get a.py", "--step", "change getter",
                           "--scope", "*.py", "--focus")["id"]
        p = c.find_project(self.repo)
        previous = [b.id for b in c.load_briefs(p)]
        preview = self.fm_json(*self.rule)
        open_args = (*self.rule, "--briefs", "--expect", preview["digest"])
        result = self.fm_json(*open_args)
        self.assertEqual(len(result["briefs"]), 2)
        self.assertFalse(result["verified"] or result["written"])
        self.assertEqual(result, self.fm_json(*open_args))
        self.assertEqual(previous, [b.id for b in c.load_briefs(p)])
        self.assertNotEqual(self.fm(*self.rule, "--check-empty", check=False).returncode, 0)
        for packet, group in zip(result["briefs"], preview["clusters"]):
            self.assertEqual(packet["owner"], tid)
            self.assertEqual(packet["sites"], group["sites"])
            self.assertEqual(packet["shape"], group["shape"])
            self.assertEqual(packet["digest"], preview["digest"])
            self.assertEqual(packet["checks"], ["grep -q get a.py"])
            self.assertEqual(packet["goal"], "Migrate calls")
            self.assertNotIn("legacy_get", str(packet))
            one = self.fm_json(*open_args, "--only-shape", group["shape"])
            self.assertEqual(one["briefs"], [packet])
            for other in preview["clusters"]:
                if other != group:
                    for row in other["sites"]:
                        self.assertNotIn(row["site"], str(one))
        self.assertEqual(self.fm_json(*self.rule, "--apply", "--expect", preview["digest"])["sites"], 6)
        self.assertNotEqual(self.fm(*open_args, check=False).returncode, 0)
        clean = self.fm_json(*self.rule, "--check-empty")
        self.assertEqual(clean["sites"], 0)
        self.assertFalse(clean["verified"] or clean["written"])

    def test_no_vacuous_empty_check_or_private_builder_packets(self):
        from sampo import core as c
        self.assertNotEqual(self.fm(*self.rule, "--glob", "*.missing", "--check-empty", check=False).returncode, 0)
        self.put("image.py", "ignored\0data")
        self.track("image.py")
        self.assertNotEqual(self.fm(*self.rule, "--glob", "image.py", "--check-empty", check=False).returncode, 0)
        self.fm("task", "new", "Migrate", "--type", "CLEAN", "--tier", "S", "--ac", "runs :: grep -q get a.py",
                "--step", "edit calls", "--scope", "*.py", "--focus")
        self.put("c.py", "def private_symbol():\n    fourth = legacy_get(cfg)\n")
        digest = self.fm_json(*self.rule)["digest"]
        for name in ("private_symbol", "Migrate", "grep"):
            c.write_atomic(os.path.join(c.state_dir(), c.PRIVATE_TERMS), json.dumps([name]))
            refusal = self.fm(*self.rule, "--briefs", "--expect", digest, check=False)
            self.assertNotEqual(refusal.returncode, 0, name)
            self.assertNotIn(name, refusal.stdout + refusal.stderr)
            self.assertNotIn("Traceback", refusal.stderr)

    def test_sweep_briefs_require_the_reviewed_inputs_scope_and_task_checks(self):
        def denied(*flags):
            stamp = self.fm_json(*self.rule)["digest"]
            out = self.fm(*self.rule, "--briefs", "--expect", stamp, *flags, check=False)
            self.assertNotEqual(out.returncode, 0, flags)
            self.assertNotIn("Traceback", out.stderr)
            self.assertIn("legacy_get", self.read("a.py"))
        self.focus_all()  # hollow check
        denied()
        for scope in ("a.py", "*.py"):
            self.fm("task", "new", "Fix sites", "--type", "CLEAN", "--tier", "S", "--ac", "test :: grep -q get a.py",
                    "--step", "replace getter", "--scope", scope, "--focus")
            if scope == "a.py":
                denied()
        for flags in (("--expect", "stale"), ("--to", "alternate("), ("--only-shape", "absent"),
                      ("--apply",), ("--claim-site",), ("--check-empty",)):
            denied(*flags)
        self.assertNotEqual(self.fm("batch", "--briefs", check=False).returncode, 0)
        self.assertNotEqual(self.fm(*self.rule, "--briefs", check=False).returncode, 0)

    def test_two_shape_manifests_six_scoped_sites_without_bodies_or_captures(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        before = c.load_briefs(p)
        preview = self.fm_json(*self.rule)
        self.assertFalse(preview["written"])
        self.assertEqual(preview["sites"], 6)
        self.assertEqual([len(g["sites"]) for g in preview["clusters"]], [4, 2])
        rows = {r["site"]: r["symbol"] for g in preview["clusters"] for r in g["sites"]}
        self.assertEqual(rows, {"a.py:2": "one", "a.py:3": "one", "a.py:4": "one", "b.py:2": "two", "b.py:3": "two",
                                "c.py:2": "three"})
        self.assertNotIn("legacy_get", str(preview))
        self.assertEqual(len(c.load_briefs(p)), len(before))
        self.assertIn("legacy_get", self.read("a.py"))

    def test_replay_remaining_four_after_two_solutions_then_no_more_matches(self):
        self.focus_all()
        self.put("a.py", 'def one():\r\n    value = get(cfg, "a")\r\n    other = legacy_get(cfg, "b")\r\n'
                 '    return legacy_get(store)\r\n')
        self.put("b.py", self.read("b.py").replace("legacy_get(store2)", "get(store2)"))
        preview = self.fm_json(*self.rule)
        self.assertEqual(preview["sites"], 4)
        after = self.fm_json(*self.rule, "--apply", "--expect", preview["digest"])
        self.assertTrue(after["written"])
        self.assertFalse(after["verified"])
        self.assertEqual(self.fm_json(*self.rule)["sites"], 0)
        self.assertIn("legacy_get", self.read("local.py"))
        with open(os.path.join(self.repo, "a.py"), "rb") as f:
            self.assertIn(b'other = get(cfg, "b")\r\n', f.read())

    def test_stale_content_or_rule_cannot_write(self):
        self.focus_all()
        stamp = self.fm_json(*self.rule)["digest"]
        self.assertNotEqual(self.fm(*self.rule, "--apply", check=False).returncode, 0)
        self.assertNotEqual(self.fm(*self.rule, "--to", "something(", "--apply", "--expect", stamp,
                                    check=False).returncode, 0)
        self.put("b.py", self.read("b.py").replace("store2", "diff"))
        out = self.fm(*self.rule, "--apply", "--expect", stamp, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("changed", out.stderr)
        self.assertIn("legacy_get", self.read("a.py"))

    def test_an_unreadable_private_list_blocks_preview_and_previously_approved_sweep(self):
        from sampo import core as c
        self.focus_all()
        files = ("a.py", "b.py", "c.py")
        before = [self.read(name) for name in files]
        rule = (*self.rule, "--to", "wombatcorp(")
        digest = self.fm_json(*rule)["digest"]
        path = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        c.write_atomic(path, '["wombatcorp"')
        for flags in ((), ("--apply", "--expect", digest)):
            refusal = self.fm(*rule, *flags, check=False)
            self.assertNotEqual(refusal.returncode, 0)
            text = refusal.stdout + refusal.stderr
            self.assertIn(c.PRIVATE_UNREADABLE, text)
            self.assertNotIn("wombatcorp", text)
            self.assertNotIn(path, text)
            self.assertEqual([self.read(name) for name in files], before)

    def test_private_replacements_are_disclosed_without_echoing_the_original(self):
        self.focus_all()
        private = os.path.join(os.sep, "home", "sweep-test", "getter(")
        rule = (*self.rule, "--to", private)
        preview = self.fm_json(*rule)
        self.assertTrue(preview["replacement_redacted"])
        self.assertEqual(preview["replacement"], "~/getter(")
        self.assertNotIn(private, str(preview))
        notice = self.fm(*rule).stdout
        self.assertIn("redacted", notice)
        self.assertIn("~/getter(", notice)
        self.assertNotIn(private, notice)
        # The redacted spelling produces the same edit but is a different input.
        alt = self.fm(*self.rule, "--to", "~/getter(", "--apply", "--expect", preview["digest"], check=False)
        self.assertNotEqual(alt.returncode, 0)
        self.assertIn("legacy_get", self.read("a.py"))
        applied = self.fm_json(*rule, "--apply", "--expect", preview["digest"])
        self.assertTrue(applied["replacement_redacted"])
        self.assertIn("~/getter(", self.read("a.py"))
        self.assertNotIn(private, self.read("a.py"))

    def test_overlong_replacement_cannot_shrink_past_the_limit(self):
        private = os.path.join(os.sep, "home", "u" * 512, "getter(")
        out = self.fm(*self.rule, "--to", private, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("512", out.stderr)

    def test_scope_guard_and_path_rule_each_hold_the_entire_change(self):
        stamp = self.fm_json(*self.rule)["digest"]
        out = self.fm(*self.rule, "--apply", "--expect", stamp, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("scope", out.stderr)
        self.focus_all()
        self.fm("rule", "add", "b\\.py$", "--on", "path", "--why", "frozen")
        stamp = self.fm_json(*self.rule)["digest"]
        self.assertIn("frozen", self.fm(*self.rule, "--apply", "--expect", stamp, check=False).stderr)
        self.assertIn("legacy_get", self.read("a.py"))

    def test_unsafe_or_repeatable_rules_and_mixed_operations_refused(self):
        r = self.fm("batch", "--sweep", "store", "--to", "store_v2", "--glob", "*.py", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("idempot", r.stderr)
        for extra in (("--suggest",), ("--drop", "T-1"), ("--sweep", "(a+)+$"), ("--sweep", ""), ("--to", "one\ntwo")):
            self.assertNotEqual(self.fm(*self.rule, *extra, check=False).returncode, 0)

    def test_linked_component_does_not_redirect_a_tracked_file(self):
        target = os.path.join(self.tmp, "other.py")
        os.rename(os.path.join(self.repo, "a.py"), target)
        os.symlink(target, os.path.join(self.repo, "a.py"))
        r = self.fm(*self.rule, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a.py", r.stderr)

    def test_one_shape_at_a_time_keeps_the_other_group_pending(self):
        self.focus_all()
        preview = self.fm_json(*self.rule)
        assignments, returns = preview["clusters"]
        self.fm(*self.rule, "--only-shape", assignments["shape"], "--apply", "--expect", preview["digest"])
        self.assertIn('other = get(cfg, "b")', self.read("a.py"))
        self.assertIn("return legacy_get(store)", self.read("a.py"))
        rest = self.fm_json(*self.rule)
        self.assertEqual(rest["clusters"], [returns])
        self.assertNotEqual(rest["digest"], preview["digest"])
        stale = self.fm(*self.rule, "--only-shape", returns["shape"], "--apply", "--expect", preview["digest"], check=False)
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn("legacy_get", self.read("b.py"))
        self.fm(*self.rule, "--only-shape", returns["shape"], "--apply", "--expect", rest["digest"])
        self.assertEqual(self.fm_json(*self.rule)["sites"], 0)

    def test_huge_or_ambiguous_selection_never_gives_partial_manifest(self):
        self.put("a.py", "legacy_get(a)\n" * 501)
        out = self.fm(*self.rule, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("500", out.stderr)
        self.assertIn("legacy_get", self.read("a.py"))
        self.assertNotEqual(self.fm("batch", "--only-shape", "unknown", check=False).returncode, 0)


if __name__ == "__main__":
    unittest.main()
