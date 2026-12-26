"""T-7875: a builder reads its brief in its own worktree. The isolation refuses a read outside the worktree, and the brief
lives in Sampo's state folder, so lane start copies it into the worktree (git-ignored) and the launch prompt and the
start words name that copy, never the state folder's path."""
import json
import os
import re
import subprocess
import sys
import tempfile
import types

# the run from the repo root (python3 -m unittest plugin.tests.test_brief_path, no PYTHONPATH) finds helpers beside this file
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import ForemanTestCase, read_text  # noqa: E402
from sampo import core as c
from sampo import lanes as slanes


class BriefPath(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *args], capture_output=True, text=True, check=True).stdout

    def task(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac",
                                  f"{title} works :: python3 -c 'print(1)'", "--step", "build it",
                                  "--json").stdout)["id"]

    def test_T7875_the_launch_prompt_names_the_copy_and_never_the_state_folder(self):
        prompt = slanes.agent_prompt("T-1")
        self.assertIn(f"Read {slanes.BRIEF_COPY} in your worktree", prompt)
        self.assertNotIn("audits", prompt, "the state folder is outside the worktree")

    def test_T7875_brief_copy_is_the_brief_and_git_never_commits_it(self):
        with tempfile.TemporaryDirectory() as state, tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(state, "audits"))
            with open(os.path.join(state, "audits", "T-9.builder.md"), "w", encoding="utf-8") as f:
                f.write("# brief\nthe request\n")
            self.git("init", "-q", cwd=root)
            p = types.SimpleNamespace(dir=state, root=root, lane=True)
            dest = slanes.brief_copy(p, "T-9")
            self.assertEqual(dest, os.path.join(root, slanes.BRIEF_COPY))
            self.assertEqual(read_text(dest), "# brief\nthe request\n")
            self.assertIn(f"/{slanes.BRIEF_COPY}", c.SCRATCH_EXCLUDES, "a `git add -A` must not commit the copy")
            self.assertIsNone(slanes.brief_copy(p, "T-404"), "no brief, no copy")

    def test_brief_copy_waits_for_a_confirmed_ignored_path(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as state, tempfile.TemporaryDirectory() as root:
            (Path(state) / "audits").mkdir()
            (Path(state) / "audits/T-9.builder.md").write_text("private request")
            p = types.SimpleNamespace(dir=state, root=root, lane=True)
            target = Path(root) / slanes.BRIEF_COPY
            self.assertIsNone(slanes.brief_copy(p, "T-9"))  # no repository to verify
            self.assertFalse(target.exists())
            self.git("init", "-q", cwd=root)
            (Path(root) / ".gitignore").write_text("!/.fm-brief.md\n")
            self.assertIsNone(slanes.brief_copy(p, "T-9"))  # repository rule overrides info/exclude
            self.assertFalse(target.exists())
            fallback = Path(root) / slanes.BRIEF_SCRATCH_COPY
            fallback.parent.mkdir()
            target.write_text("tracked")
            fallback.write_text("also tracked")
            self.git("add", "-f", "--", slanes.BRIEF_COPY, slanes.BRIEF_SCRATCH_COPY, cwd=root)
            self.assertIsNone(slanes.brief_copy(p, "T-9"))
            self.assertEqual((target.read_text(), fallback.read_text()), ("tracked", "also tracked"))

    def test_T14775_agent_launch_recovers_an_unassigned_worktree_once(self):
        from sampo import hooks
        tid = self.task("Parse dates")
        launch = self.fm_json("lane", "brief", tid, "--json")
        wt = os.path.join(self.repo, ".claude", "worktrees", "agent-abc12345")
        self.git("worktree", "add", "-q", "-b", "worktree-agent-abc12345", wt)
        lane = c.find_project(wt)
        self.assertEqual(hooks._lane_tasks(lane, wt), ("worktree-agent-abc12345", []))
        self.assertEqual(hooks._lane_start_first(lane, {"session_id": "fresh"}), ("", False, ""))
        copy = os.path.join(wt, slanes.BRIEF_COPY)
        self.assertFalse(os.path.exists(copy))
        # Follow the actual Agent line, including on the old read-only fallback.
        commands = re.findall(r"If missing, run sampo (\w+ \w+ T-\d+) once", launch["agent"])
        self.assertEqual(len(commands), 1, launch["agent"])
        self.fm(*commands[0].split(), cwd=wt)
        self.assertTrue(os.path.isfile(copy), launch["agent"])
        self.assertEqual(read_text(copy), read_text(launch["path"]))
        self.assertEqual(c.active_brief_fast(lane, wt).id, tid)
        self.assertNotIn(slanes.BRIEF_COPY, self.git("status", "--porcelain", cwd=wt))

    def test_T14775_agent_fallback_cannot_move_a_different_focus(self):
        first, second = self.task("First task"), self.task("Second task")
        self.fm("lane", "brief", first)
        self.fm("lane", "brief", second)
        wt = os.path.join(self.repo, ".claude", "worktrees", "agent-abc12345")
        self.git("worktree", "add", "-q", "-b", "worktree-agent-abc12345", wt)
        self.fm("lane", "start", first, cwd=wt)
        copy = os.path.join(wt, slanes.BRIEF_COPY)
        os.remove(copy)
        attempt = self.fm("lane", "start", second, cwd=wt, check=False)
        self.assertNotEqual(attempt.returncode, 0)
        self.assertIn(first, attempt.stderr + attempt.stdout)
        self.assertEqual(c.active_brief_fast(c.find_project(wt), wt).id, first)
        self.assertFalse(os.path.exists(copy))

        # Simulate a builder acquiring focus after the early check. The locked check still refuses.
        from unittest import mock
        from sampo import cli
        lane = c.find_project(wt)
        with mock.patch.object(c, "active_brief_fast", return_value=None), \
                mock.patch.object(cli, "resolve", return_value=lane):
            with self.assertRaisesRegex(c.PolicyError, first):
                slanes._start(lane, types.SimpleNamespace(id=second, json=True))
        self.assertEqual(c.active_brief_fast(lane, wt).id, first)
        self.assertFalse(os.path.exists(copy))

    def test_T7875_a_lane_start_copies_the_brief_and_names_the_copy_not_the_state_path(self):
        tid = self.task("Parse dates")
        state_path = json.loads(self.fm("lane", "brief", tid, "--json").stdout)["path"]
        wt = os.path.join(self.tmp, "builder-wt")
        self.git("worktree", "add", "-q", "-b", "worktree-x", wt, cwd=self.repo)
        out = self.fm("lane", "start", tid, cwd=wt)
        copy = os.path.join(wt, slanes.BRIEF_COPY)
        self.assertEqual(read_text(copy), read_text(state_path), "the copy is the brief, byte for byte")
        self.assertIn(f"Brief: {copy}", out.stdout, "the start words name the copy the builder reads")
        self.assertNotIn(state_path, out.stdout, "the state folder's path is outside the worktree: never shown")
        status = subprocess.run(["git", "-C", wt, "status", "--porcelain"], capture_output=True, text=True).stdout
        self.assertNotIn(slanes.BRIEF_COPY, status, "git-ignored: the builder's git add -A never commits it")

    def test_T7875_a_restarted_lane_gets_its_copy_back(self):
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = os.path.join(self.tmp, "builder-wt")
        self.git("worktree", "add", "-q", "-b", "worktree-x", wt, cwd=self.repo)
        self.fm("lane", "start", tid, cwd=wt)
        copy = os.path.join(wt, slanes.BRIEF_COPY)
        os.remove(copy)
        result = self.fm_json("lane", "start", tid, "--json", cwd=wt)
        self.assertTrue(os.path.isfile(copy), "an explicit start on a started lane restores a missing copy")
        self.assertEqual(result["brief"], copy)
        self.assertFalse(result["focused"])

    def test_repeated_start_reports_failed_copy_and_protects_another_focus(self):
        from unittest import mock
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = self._lane_for(tid)
        lane = c.find_project(wt)
        with mock.patch.object(c, "active_brief_fast", return_value=types.SimpleNamespace(id="T-9")), \
                mock.patch.object(slanes, "brief_copy") as copy:
            with self.assertRaisesRegex(c.PolicyError, "focus"):
                slanes._start(lane, types.SimpleNamespace(id=tid, json=True))
            copy.assert_not_called()
        # A repository override forbids a safe copy. No success path or private state path should be printed.
        with open(os.path.join(wt, ".gitignore"), "w", encoding="utf-8") as f:
            f.write("!.fm-brief.md\n")
        result = self.fm_json("lane", "start", tid, "--json", cwd=wt)
        self.assertTrue(result["already"])
        self.assertIsNone(result["brief"])
        self.assertIn("could not be written", result["notes"][0])
        self.assertNotIn(lane.dir, str(result))
        self.assertIn(f"If missing, run sampo lane start {tid} once", slanes.agent_prompt(tid))

    def _lane_for(self, tid):
        wt = os.path.join(self.tmp, "fix-wt")
        self.git("worktree", "add", "-q", "-b", "worktree-fix", wt, cwd=self.repo)
        self.fm("lane", "start", tid, cwd=wt)
        return wt

    def test_T7875_a_headless_recovery_reads_the_lane_copy_not_the_state_folder(self):
        from unittest import mock
        from sampo import bus, lanepilot, pilotsig
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = self._lane_for(tid)
        p = c.find_project(self.repo)
        b = types.SimpleNamespace(id=tid, meta={"lane": wt})
        reset = c.find_brief(p, tid)
        reset.meta["status"] = "planned"  # as recover() leaves the task: an active one is somebody's, and gets no builder
        c.save_brief(p, reset)
        state_brief = os.path.join(p.dir, "audits", f"{tid}.builder.md")
        with mock.patch.object(lanepilot, "_fix_mode", return_value="acceptEdits"), \
                mock.patch.object(pilotsig, "_guard_denies", return_value=True), \
                mock.patch.object(lanepilot, "_fix_session_env", return_value={}), \
                mock.patch.object(bus, "_proc", return_value=(1, "start")), \
                mock.patch.object(pilotsig, "_start", return_value=types.SimpleNamespace(pid=0)) as start:
            slanes._headless_spawn(p, b, wt, state_brief)
        argv = start.call_args[0][0]
        prompt = next(x for x in argv if x.startswith("Read "))
        self.assertIn(os.path.join(wt, ".fm-scratch"), prompt, "the headless run reads the lane's copy")
        self.assertNotIn(state_brief, prompt, "the state folder is outside the run's worktree: never named")

    def test_T7875_a_headless_run_is_refused_when_its_copy_cannot_be_written(self):
        from unittest import mock
        from sampo import bus, lanepilot, pilotsig
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = self._lane_for(tid)
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        os.symlink(elsewhere, os.path.join(wt, ".fm-scratch"))  # a linked scratch folder: the copy is refused
        p = c.find_project(self.repo)
        b = types.SimpleNamespace(id=tid, meta={"lane": wt})
        with mock.patch.object(lanepilot, "_fix_mode", return_value="acceptEdits"), \
                mock.patch.object(pilotsig, "_guard_denies", return_value=True), \
                mock.patch.object(lanepilot, "_fix_session_env", return_value={}), \
                mock.patch.object(bus, "_proc", return_value=(1, "start")), \
                mock.patch.object(pilotsig, "_start", return_value=types.SimpleNamespace(pid=0)) as start:
            with self.assertRaises(OSError):
                slanes._headless_spawn(p, b, wt, os.path.join(p.dir, "audits", f"{tid}.builder.md"))
        start.assert_not_called()

    def test_T7875_a_fix_round_prompt_names_the_lane_copy(self):
        from sampo import lanepilot
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = self._lane_for(tid)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertEqual(b.meta["lane"], wt)
        prompt = lanepilot.fix_prompt(p, b, ["MEDIUM: a finding"], 1)
        self.assertNotIn(os.path.join(p.dir, "audits"), prompt, "the fix session never reads the state folder")
        self.assertIn(".fm-scratch", prompt)

    def test_T7875_the_lane_copy_is_a_cache_so_recover_and_resume_do_not_refuse_it(self):  # review: .fm-brief.md is ignored
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = self._lane_for(tid)
        p = c.find_project(self.repo)
        slanes.brief_copy(p, tid, root=wt)
        self.assertTrue(os.path.isfile(os.path.join(wt, slanes.BRIEF_COPY)))
        self.assertNotIn(slanes.BRIEF_COPY, slanes._ignored(wt), "a started lane's own copy is no ignored work")

    def test_T7875_a_fix_prompt_whose_copy_failed_names_no_state_path(self):  # review: the fallback is unreadable
        from sampo import lanepilot
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = self._lane_for(tid)
        elsewhere = os.path.join(self.tmp, "elsewhere2")
        os.makedirs(elsewhere)
        os.symlink(elsewhere, os.path.join(wt, ".fm-scratch"))  # the copy is refused, so the fallback is the state path
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertEqual(b.meta["lane"], wt)
        prompt = lanepilot.fix_prompt(p, b, ["MEDIUM: a finding"], 1)
        self.assertNotIn(os.path.join(p.dir, "audits"), prompt, "the fix session cannot read the state folder")

    def test_T8437_a_refused_start_of_another_task_keeps_the_lane_copy(self):  # review: the copy came before the focus
        from unittest import mock
        tid = self.task("Parse dates")
        other = self.task("Other work")
        self.fm("lane", "brief", tid)
        self.fm("lane", "brief", other)
        wt = self._lane_for(tid)
        copy = os.path.join(wt, slanes.BRIEF_COPY)
        before = read_text(copy)
        p = c.find_project(wt)
        from sampo import cli
        with mock.patch.object(cli, "cmd_focus", side_effect=c.PolicyError("focus refused")):
            with self.assertRaises(c.PolicyError):
                slanes._start(p, types.SimpleNamespace(id=other, project=None, json=False))
        self.assertEqual(read_text(copy), before, "a refused start leaves the lane's brief as it was")

    def test_T8437_a_tracked_brief_file_in_the_repo_is_never_overwritten(self):  # review: the repo's own file
        with tempfile.TemporaryDirectory() as state, tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(state, "audits"))
            with open(os.path.join(state, "audits", "T-9.builder.md"), "w", encoding="utf-8") as f:
                f.write("# brief of T-9\n")
            subprocess.run(["git", "init", "-q", root], check=True)
            with open(os.path.join(root, slanes.BRIEF_COPY), "w", encoding="utf-8") as f:
                f.write("the repo's own file\n")
            subprocess.run(["git", "-C", root, "add", slanes.BRIEF_COPY], check=True)
            p = types.SimpleNamespace(dir=state, root=root, lane=True)
            dest = slanes.brief_copy(p, "T-9")
            self.assertEqual(dest, os.path.join(root, slanes.BRIEF_SCRATCH_COPY), "a tracked name: the copy goes to scratch")
            self.assertEqual(read_text(os.path.join(root, slanes.BRIEF_COPY)), "the repo's own file\n")
            self.assertIn("# brief of T-9", read_text(dest))
            name = slanes.brief_name(root)
            self.assertEqual(name, slanes.BRIEF_SCRATCH_COPY)
            prompt = slanes.agent_prompt("T-9", name=name)
            self.assertIn(slanes.BRIEF_SCRATCH_COPY, prompt, "the prompt names the copy that exists")
            self.assertNotIn(f"Read {slanes.BRIEF_COPY} ", prompt, "never the repo's own file as the brief")

    def test_T8437_the_prompt_before_the_lane_exists_names_the_copy_of_a_tracked_repo(self):  # review: fm lane brief path
        tid = self.task("Parse dates")
        with open(os.path.join(self.repo, slanes.BRIEF_COPY), "w", encoding="utf-8") as f:
            f.write("the repo's own file\n")
        self.git("add", "-f", slanes.BRIEF_COPY, cwd=self.repo)  # -f: Sampo's info/exclude already lists the copy's name
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertEqual(slanes._lane_brief_name(p, b), slanes.BRIEF_SCRATCH_COPY, "no lane yet: the repo's tracking decides")

    def test_a_tracked_name_cannot_mask_a_missing_scratch_brief_on_a_started_lane(self):
        from unittest import mock
        from sampo import hooks
        with open(os.path.join(self.repo, slanes.BRIEF_COPY), "w", encoding="utf-8") as f:
            f.write("repository content\n")
        self.git("add", "-f", slanes.BRIEF_COPY)
        self.git("commit", "-qm", "track the repository file")
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = os.path.join(self.repo + ".lanes", "fix-wt")
        self.git("worktree", "add", "-q", "-b", "worktree-fix", wt)
        start = self.fm_json("lane", "start", tid, cwd=wt)
        target = os.path.join(wt, slanes.BRIEF_SCRATCH_COPY)
        self.assertEqual(start["brief"], target)
        before = read_text(target)
        os.rename(target, target + ".moved")
        p = c.find_project(wt)
        hooks._lane_start_first(p, {"session_id": "s1"})
        self.assertTrue(os.path.isfile(target), "the ignored fallback is the actual lane copy")
        self.assertEqual(read_text(target), before)
        self.assertEqual(read_text(os.path.join(wt, slanes.BRIEF_COPY)), "repository content\n")
        self.assertEqual(self.git("status", "--porcelain", "--", slanes.BRIEF_COPY, slanes.BRIEF_SCRATCH_COPY, cwd=wt), "")
        with mock.patch.object(slanes, "brief_name", side_effect=AssertionError("no git call on a warm hook")):
            hooks._lane_start_first(p, {"session_id": "s1"})

    def test_T8437_a_started_lane_whose_copy_is_missing_gets_it_from_its_first_call(self):  # review: no test failed without it
        from sampo import hooks
        tid = self.task("Parse dates")
        self.fm("lane", "brief", tid)
        wt = os.path.join(self.repo + ".lanes", "fix-wt")  # a lane folder: _lane_dir starts only <main>.lanes/X
        self.git("worktree", "add", "-q", "-b", "worktree-fix", wt, cwd=self.repo)
        self.fm("lane", "start", tid, cwd=wt)
        copy = os.path.join(wt, slanes.BRIEF_COPY)
        os.remove(copy)
        p = c.find_project(wt)
        hooks._lane_start_first(p, {"session_id": "s1"})
        self.assertTrue(os.path.isfile(copy), "a started lane's first call copies its missing brief")
        # T-8437 review: with the copy there, a hook call asks git nothing (this runs on every builder tool call)
        from unittest import mock
        with mock.patch.object(slanes, "brief_name", side_effect=AssertionError("git asked on the hook path")):
            hooks._lane_start_first(p, {"session_id": "s1"})

    def test_T8437_a_committed_scratch_link_is_never_written_through(self):  # review: a cloned repo's .fm-scratch link
        with tempfile.TemporaryDirectory() as state, tempfile.TemporaryDirectory() as root, \
                tempfile.TemporaryDirectory() as outside:
            os.makedirs(os.path.join(state, "audits"))
            with open(os.path.join(state, "audits", "T-9.builder.md"), "w", encoding="utf-8") as f:
                f.write("# brief of T-9\n")
            subprocess.run(["git", "init", "-q", root], check=True)
            with open(os.path.join(root, slanes.BRIEF_COPY), "w", encoding="utf-8") as f:
                f.write("the repo's own file\n")
            subprocess.run(["git", "-C", root, "add", slanes.BRIEF_COPY], check=True)
            os.symlink(outside, os.path.join(root, ".fm-scratch"))  # the repo tracks .fm-brief.md: the copy goes to scratch
            p = types.SimpleNamespace(dir=state, root=root, lane=True)
            self.assertIsNone(slanes.brief_copy(p, "T-9"), "a linked scratch folder: no copy, never a write through it")
            self.assertEqual(os.listdir(outside), [], "nothing lands outside the worktree")
            self.assertEqual(read_text(os.path.join(root, slanes.BRIEF_COPY)), "the repo's own file\n")
