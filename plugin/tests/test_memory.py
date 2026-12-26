"""T-0071 round C: memory that reaches the right moment — start-here files, effort, playbooks and age in recall,
lesson tripwires on edits, decision kinds and reversals, ruled-out digests, corrections, the focus preflight."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import recall


class LaneMemory(unittest.TestCase):
    def setUp(self):
        from sampo import cpu
        self.cpu = cpu
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.scope = self.root / "terminal.scope"
        self.scope.mkdir()
        self.proc = self.root / "proc"
        self.proc.mkdir()
        (self.proc / "oom_score_adj").write_text("0")
        (self.root / "cgroup.subtree_control").write_text("cpu memory pids")
        (self.root / "cgroup.procs").touch()
        (self.scope / "cgroup.procs").write_text("111")
        for name in ("cpu.max", "memory.high", "memory.max", "pids.max"):
            (self.scope / name).write_text("max")
        for patch in (mock.patch.object(cpu, "own_scope", return_value=str(self.scope)),
                      mock.patch.object(cpu, "_total_ram", return_value=1024 ** 3),
                      mock.patch.dict(os.environ, SAMPO_LANE_MEMORY_PERCENT="50", SAMPO_LANE_OOM_ADJ="550")):
            patch.start()
            self.addCleanup(patch.stop)

    def mkdir(self, path, *args, **kw):
        self.real_mkdir(path, *args, **kw)
        (Path(path) / "memory.high").write_text("max")
        (Path(path) / "cgroup.procs").touch()

    def apply(self):
        self.real_mkdir = os.mkdir
        with mock.patch.object(os, "mkdir", side_effect=self.mkdir):
            return self.cpu._enter_lane_memory(str(self.proc))

    def test_memory_group_changes_require_an_explicit_opt_in(self):
        from sampo import doctor
        del os.environ["SAMPO_LANE_MEMORY_PERCENT"]
        os.environ.pop("FOREMAN_LANE_MEMORY_PERCENT", None)
        with mock.patch.object(self.cpu, "own_scope", side_effect=AssertionError("probed the desktop")):
            self.assertEqual(self.cpu.guard_argv(["fake"], owned=True), ["fake"])
            self.assertIn("off", doctor.check_lane_memory().detail)
        for value in ("", "0", "-1", "101", "unknown"):
            with mock.patch.dict(os.environ, SAMPO_LANE_MEMORY_PERCENT=value):
                self.assertIsNone(self.cpu.lane_memory_plan())

    def test_lane_memory_survives_startup_and_child_environment_normalization(self):
        with mock.patch.dict(os.environ, FOREMAN_LANE_MEMORY_PERCENT="0", FOREMAN_LANE_OOM_ADJ="10"):
            c.mirror_env(os.environ)
            self.assertNotIn("SAMPO_LANE_MEMORY_PERCENT", os.environ)
            plan = self.cpu.lane_memory_plan()
            self.assertIsNotNone(plan)
            self.assertEqual(plan[1:], (512 << 20, 550))
            os.environ["SAMPO_LANE_MEMORY_PERCENT"] = "0"
            c.mirror_env(os.environ)
            self.assertIsNone(self.cpu.lane_memory_plan())

    def test_the_isolated_wrapper_execs_in_place_even_if_the_child_lacks_a_controller(self):
        # Select the wrapper against the fake tree, then disable any cgroup access in the subprocess.
        cmd = [sys.executable, "-I", "-c", "import os; print(os.getpid())"]
        wrapped = self.cpu.guard_argv(cmd, owned=True)
        self.assertIn("--lane-child", wrapped)
        (self.root / "sampo.py").write_text("raise AssertionError('loaded the lane copy')")
        env = dict(os.environ, SAMPO_LANE_MEMORY_PERCENT="0", PYTHONPATH=str(self.root))
        with subprocess.Popen(wrapped, cwd=self.root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, start_new_session=True) as proc:
            out, err = proc.communicate(timeout=10)
        self.assertEqual((proc.returncode, out.strip()), (0, str(proc.pid)), err)

    def test_a_launched_lane_and_its_descendants_get_the_limit_without_changing_the_parent(self):
        folder, high, score = self.cpu.lane_memory_plan()
        self.assertTrue(self.apply())
        self.assertEqual((Path(folder) / "memory.high").read_text().strip(), str(512 << 20))
        self.assertEqual((Path(folder) / "cgroup.procs").read_text().strip(), "0")
        self.assertEqual((self.proc / "oom_score_adj").read_text().strip(), "550")
        self.assertEqual((self.scope / "memory.high").read_text(), "max")
        self.assertEqual((self.scope / "cgroup.procs").read_text(), "111")
        (self.proc / "oom_score_adj").write_text("800")
        self.assertTrue(self.apply(), "a second worker can join the same ceiling")
        self.assertEqual((self.proc / "oom_score_adj").read_text(), "800")

    def test_unsupported_or_restricted_hosts_leave_the_worker_and_desktop_alone(self):
        original = ["sampo", "check"]
        self.assertEqual(self.cpu.guard_argv(original, owned=False), original)
        for path, text in ((self.root / "cgroup.subtree_control", "cpu pids"),
                           (self.scope / "cpu.max", "10000 100000"), (self.scope / "memory.max", "524288")):
            old = path.read_text()
            path.write_text(text)
            self.assertEqual(self.cpu.guard_argv(original, owned=True), original)
            self.assertFalse(self.apply())
            path.write_text(old)
        with mock.patch.dict(os.environ, SAMPO_LANE_MEMORY_PERCENT="0"):
            self.assertFalse(self.apply())
        with mock.patch.object(os, "mkdir", side_effect=PermissionError):
            self.assertFalse(self.cpu._enter_lane_memory(str(self.proc)))
        self.assertEqual((self.proc / "oom_score_adj").read_text(), "0")
        self.assertEqual((self.scope / "cgroup.procs").read_text(), "111")

    def test_existing_group_is_never_reconfigured_and_doctor_reports_effective_configuration(self):
        from sampo import doctor
        folder, _, _ = self.cpu.lane_memory_plan()
        self.assertIn("512 MiB", doctor.check_lane_memory().detail)
        self.assertIn("550", doctor.check_lane_memory().detail)
        self.assertFalse(os.path.exists(folder))
        os.mkdir(folder)
        (Path(folder) / "memory.high").write_text("1234")
        self.assertFalse(self.apply())
        self.assertEqual((Path(folder) / "memory.high").read_text(), "1234")
        self.assertEqual((self.proc / "oom_score_adj").read_text(), "0")

    def test_the_local_lane_and_its_detached_check_use_the_same_group(self):
        from types import SimpleNamespace
        from sampo import bus, lanes, train
        p = c.Project("fixture", str(self.root), str(self.root / "state"))
        c.write_meta(p, {"paused": True})
        b = SimpleNamespace(id="T-1234", meta={})
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="", FOREMAN_STATE=p.dir), \
                mock.patch.object(c, "main_worktree", return_value=p.root), mock.patch.object(bus, "_proc", return_value=None), \
                mock.patch.object(subprocess, "Popen", return_value=SimpleNamespace(pid=4242)) as start, \
                mock.patch.object(c, "reap_later", side_effect=lambda proc: proc):
            with self.assertRaises(c.PolicyError) as stopped:
                lanes._local_spawn(p, b)
            self.assertEqual(str(stopped.exception), c.PAUSED_PROJECT)
            self.assertIsNone(train._spawn_check(p, b, p.root, tip="12ab", since=None, tries=1))
            start.assert_not_called()
            c.write_meta(p, {"paused": False})
            self.assertEqual(lanes._local_spawn(p, b), 4242)
            self.assertEqual(train._spawn_check(p, b, p.root, tip="12ab", since=None, tries=1)[0], 4242)
        self.assertEqual(start.call_count, 2)
        for launch in start.call_args_list:
            self.assertIn("--lane-child", launch.args[0])
            self.assertTrue(launch.kwargs["start_new_session"])

    def test_launch_uses_an_in_place_exec_preserving_the_pid_the_pilot_tracks(self):
        from sampo import pilotsig
        cmd = ["fake", "--lane"]
        with mock.patch.object(pilotsig.subprocess, "Popen") as start, \
                mock.patch.object(c, "reap_later", side_effect=lambda proc: proc):
            self.assertIs(pilotsig._start(cmd), start.return_value)
        wrapped, = start.call_args.args
        self.assertEqual(wrapped, c.module_argv("sampo.cpu", "--lane-child", *cmd))
        self.assertTrue(start.call_args.kwargs["start_new_session"])
        with mock.patch.object(self.cpu, "_enter_lane_memory", return_value=True) as enter, \
                mock.patch.object(os, "execvp") as run:
            self.cpu._exec_lane(cmd)
        enter.assert_called_once()
        run.assert_called_once_with("fake", cmd)


class NearestDone(ForemanTestCase):  # T-1303
    def test_a_near_mark_needs_the_title_or_most_distinctive_words(self):
        from sampo import cli
        from sampo import recall
        self.fm("init")
        p = c.find_project(self.repo)
        with c.lock(p.dir):
            cli._create(p, "Tracing panel in the app", "FEATURE", "S", "done",
                          raw="Add a panel that shows each span, the frame timing and the scheduler's queue, so a slow "
                              "turn can be traced from the app without opening the logs")
            for t in ("Add an export button", "Add retries to uploads", "Add a dark theme", "Add a CSV reader"):
                cli._create(p, t, "FEATURE", "S", "done", raw=t)
        got = recall.nearest_done(p, ["Add a unified frame scheduler", "Tracing panel shows spans"])
        self.assertNotIn("Add a unified frame scheduler", got, "two words from a long request aren't a match")
        self.assertEqual(got["Tracing panel shows spans"][1], "Tracing panel in the app")


    def test_batch_keeps_rare_words_full_text_threshold_ties_and_holdout(self):
        from types import SimpleNamespace
        from unittest import mock
        pool = []
        for i, title in enumerate(("amber kiwi", "amber kiwi", "sage candle", "amber kiwi",
                                   "violet spade", "pearl melon", "ivory kettle", "mint cloud"), 1):
            raw = "ocean cedar birch" if i == 3 else ""
            pool.append(SimpleNamespace(status="done", id=f"T-{i:04d}", title="shared " + title,
                                        section=lambda key, raw=raw: raw if key == "Raw request" else ""))
        queries = ["shared amber kiwi", "ocean cedar birch spruce", "cedar birch", "shared mint", "cream pebble"]
        with mock.patch.object(recall, "holdout_manifest", return_value=["T-0004"]), \
                mock.patch.object(recall, "_tokens", wraps=recall._tokens) as tokens:
            result = recall.nearest_done(None, iter(queries * 12), briefs=iter(pool))
        self.assertEqual(result, {queries[0]: ("T-0002", "shared amber kiwi"),
                                  queries[1]: ("T-0003", "shared sage candle")})
        self.assertEqual(sum(call.args[0] == queries[-1] for call in tokens.call_args_list), 1)


class Memory(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def finished(self, title, files=(), lesson="keep the cache keyed by locale"):
        """A finished FEATURE S task that touched files (as the hooks record edits) and left a lesson."""
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--step", "do it", "--ac", "works", "--focus")
        tid = c.active_brief(c.load_briefs(self.p)).id
        for rel in files:  # T-10828: the edit is real (T-9675 drops a touch the change never made); appended, so a file two tasks edit changes twice
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "a", encoding="utf-8") as f:
                f.write(f"# {title}\n")
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a") as f:
            for rel in files:
                f.write(json.dumps({"ts": c.now(), "task": tid, "event": "touched",
                                    "data": {"file": os.path.join(self.repo, rel), "tool": "Edit"}}) + "\n")
        self.fm("task", "evidence", tid, "--ac", "1", "--run", "true")
        self.fm("task", "ac", tid, "check", "1")
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")
        self.fm("task", "step", tid, "done", "1")
        self.fm("task", "audit", tid, "self", "checked", "ok")
        self.fm("task", "done", tid, "--lesson", lesson)
        return tid

    def test_recall_says_where_to_start_and_how_big_similar_work_was(self):
        self.finished("translate the checkout page into german", ["web/checkout.py", "web/i18n.py"])
        out = self.fm("recall", "translate", "the", "checkout", "page", "into", "french").stdout
        self.assertIn("start here (files T-0001 touched): web/checkout.py, web/i18n.py", out)
        self.assertIn("the similar finished task took 1 steps", out)
        self.assertGreater(recall._age("2000-01-01T00:00:00Z"), 9000)

    def test_recall_can_point_at_a_playbook(self):
        os.environ.pop("FOREMAN_NO_BOOK_CARDS", None)  # T-5094: the tests' default has the playbook notes off; this reads them
        out = self.fm("recall", "benchmark", "optimization", "loop", "latency", "throughput", "variants").stdout
        self.assertEqual(out.count("playbook "), 1, out)
        self.assertIn("fm playbooks show perf/", out)  # T-1681: as the skill loads it, facts and overlays filled in

    def test_editing_a_file_a_finished_task_left_a_lesson_about_says_it_once(self):
        self.finished("speed up the price cache", ["shop/cache.py"], lesson="invalidate on currency change")
        self.fm("task", "new", "cache warmup", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a",
                "--focus")

        def edit(rel, sid="s1"):
            r = self.hook("PreToolUse", {"tool_name": "Edit", "session_id": sid, "tool_input": {
                "file_path": os.path.join(self.repo, rel), "old_string": "a", "new_string": "b"}})
            return r.stdout
        self.assertIn("T-0001's lesson for this file: invalidate on currency change", edit("shop/cache.py"))
        self.assertNotIn("lesson", edit("shop/cache.py"), "once per session")
        self.assertNotIn("lesson", edit("shop/other.py"))
        self.assertIn("lesson", edit("shop/cache.py", sid="s2"))

    def test_a_long_lesson_note_fits_200_characters_and_keeps_the_task_id(self):
        self.finished("speed up the price cache", ["shop/cache.py"], lesson="invalidate on currency change " * 20)
        self.fm("task", "new", "cache warmup", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a",
                "--focus")
        out = self.hook("PreToolUse", {"tool_name": "Edit", "session_id": "s1", "tool_input": {
            "file_path": os.path.join(self.repo, "shop/cache.py"), "old_string": "a", "new_string": "b"}}).stdout
        note = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        note = note[note.index("Sampo: T-0001's lesson"):].split("… Sampo:")[0] + "…"  # notes are joined
        self.assertIn("T-0001's lesson for this file", note)
        self.assertLessEqual(len(note), 200, note)

    def test_lesson_notes_never_repeat_what_this_session_already_knows(self):
        # T-0127: every task touches CHANGELOG.md, so each newly closed one added a note on the next edit of it
        self.finished("first", ["CHANGELOG.md"], lesson="keep entries short")
        self.finished("second", ["CHANGELOG.md"], lesson="name the task id")
        self.fm("task", "new", "third", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a", "--focus")

        def edit(sid="s1"):
            return self.hook("PreToolUse", {"tool_name": "Edit", "session_id": sid, "tool_input": {
                "file_path": os.path.join(self.repo, "CHANGELOG.md"), "old_string": "a", "new_string": "b"}}).stdout
        self.assertEqual(sum("lesson" in edit() for _ in range(3)), 1, "one note per file per session")
        os.environ["FOREMAN_SESSION_ID"] = "s9"  # a task closed in this very session: its lesson is in context
        try:
            self.finished("fourth", ["src/x.py"], lesson="fresh in mind")
        finally:
            del os.environ["FOREMAN_SESSION_ID"]
        self.fm("task", "new", "fifth", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a", "--focus")
        note = self.hook("PreToolUse", {"tool_name": "Edit", "session_id": "s9", "tool_input": {
            "file_path": os.path.join(self.repo, "src/x.py"), "old_string": "a", "new_string": "b"}}).stdout
        self.assertNotIn("fresh in mind", note)

    def test_decisions_have_kinds_and_reversals(self):
        self.fm("decide", "use sqlite for the queue", "--why", "simple", "--kind", "costly")
        self.fm("decide", "ship without a migration", "--why", "no users yet")
        self.fm("decide", "move the queue to postgres", "--why", "concurrency", "--reverses", "use sqlite")
        review = self.fm("decide", "--review").stdout
        self.assertIn("[costly] use sqlite", review)
        self.assertNotIn("migration", review)
        listing = self.fm("decide", "--list").stdout
        self.assertIn("use sqlite for the queue", listing)
        self.assertRegex(listing, r"use sqlite for the queue.*reversed later")
        self.assertIn("[reverses: use sqlite] move the queue", listing)

    def test_checkpoint_carries_what_was_ruled_out(self):
        self.fm("task", "new", "fix flaky upload", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a",
                "--focus")
        self.fm("task", "log", "T-0001", "ruled out: raising the timeout — the stall is a deadlock")
        recall.note_failure(self.p, "T-0001", "Traceback\nTimeoutError: upload stalled after 30s")
        self.fm("checkpoint")
        resume = c.find_brief(self.p, "T-0001").section("Resume here")
        self.assertIn("ruled out: raising the timeout", resume)
        self.assertIn("failures met: timeouterror: upload stalled", resume)

    def test_user_corrections_are_kept_for_reflect(self):
        self.hook("UserPromptSubmit", {"prompt": "no, don't rewrite the parser, patch it"})
        self.hook("UserPromptSubmit", {"prompt": "please add a --verbose flag"})
        out = self.fm("recall", "--corrections").stdout
        self.assertIn("don't rewrite the parser", out)
        self.assertNotIn("verbose", out)

    def test_focus_warns_when_scope_files_changed_since_planning(self):
        self.fm("task", "new", "tune search", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a",
                "--scope", "src/**")
        path = c.find_brief(self.p, "T-0001").path
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(re.sub(r"(?m)^created: .*$", "created: 2000-01-01T00:00:00Z", text, count=1))
        os.makedirs(os.path.join(self.repo, "src"))
        with open(os.path.join(self.repo, "src", "search.py"), "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "search"], check=True)
        out = self.fm("focus", "T-0001").stdout
        self.assertIn("Changed in scope since this was planned (2000-01-01): src/search.py", out)
        self.assertIn("src/search.py", c.find_brief(self.p, "T-0001").section("Preflight"), "kept for fresh sessions")
