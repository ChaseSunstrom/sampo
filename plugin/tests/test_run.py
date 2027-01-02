"""T-0808: run.py takes test module names positionally, so fm check affected can hand it {names}."""
import atexit
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa: E402


_CACHE = tempfile.mkdtemp(prefix="run-test-cache-")  # T-4268: a run's record never lands in the real run-cache folder
atexit.register(shutil.rmtree, _CACHE, True)


def in_process(**env):
    """T-3572: env for run.main() called in this process: no fork server of its own (it would outlive the call until
    the class exits) and no FOREMAN_FORK_SERVER left behind for the class's later tests. T-4268: its own cache folder
    (run.main writes the run's record there). A parent watcher would outlive this nested run and poll later fixtures."""
    return mock.patch.dict(os.environ, {"FOREMAN_FORK_CLI": "0", "XDG_CACHE_HOME": _CACHE,
                                        "SAMPO_KEEP_ORPHAN": "1", **env})


@contextlib.contextmanager
def isolated_runner(folder):
    """A standalone copy must not leak its absent helper or module search path into a later Sampo run."""
    with mock.patch.object(run, "HERE", folder), mock.patch.object(run, "_SAMPO", []), \
            mock.patch.object(run, "_OVERRIDES", None), mock.patch.object(sys, "path", list(sys.path)):
        yield


def nested(args, seed=None, env=None):
    """T-3166: run.py as a child with its own times file (never the real one) and no test cache (T-3502: its runs
    differ by environment, not code); returns (result, the file's times after)."""
    import json
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.json")
        if seed is not None:
            with open(p, "w") as f:
                json.dump(seed, f)
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "run.py"), *args],
                           capture_output=True, text=True, timeout=300,
                           env=dict(os.environ, FM_TEST_TIMES=p, FOREMAN_NO_TEST_CACHE="1", XDG_CACHE_HOME=d,  # T-4268: its record too
                                    SAMPO_WORKERS="0",  # outside run.py the registry is the real one: no lease on a busy node
                                    **(env or {})))
        if not os.path.exists(p):
            return r, None
        with open(p) as stream:
            return r, json.load(stream)


class NoCore(unittest.TestCase):
    def test_run_py_drops_core_dumps_for_itself_and_its_workers(self):  # T-3503
        import subprocess
        code = ("import sys, resource, run\nsys.argv = ['run.py', '-h']\n"
                "try:\n    run.main()\nexcept SystemExit:\n    pass\nprint(resource.getrlimit(resource.RLIMIT_CORE))")
        r = subprocess.run([sys.executable, "-c", code], cwd=os.path.dirname(__file__), capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=os.path.dirname(__file__)))
        self.assertEqual(r.stdout.strip().splitlines()[-1], "(0, 0)", r.stderr)


class WholeSuiteInALane(unittest.TestCase):
    RUNS_TEST_RUNNER = True

    def dispatch(self, argv=(), env=None, *, selected=("test_run::Args",), branch="foreman/T-11617", lane=True):
        args, stderr, helper = run.parse(list(argv)), io.StringIO(), mock.Mock()
        helper.builder_affected.return_value = list(selected)
        with mock.patch.dict(os.environ, env or {}, clear=True), mock.patch.dict(run._ORIGIN), \
                mock.patch.object(run, "watch_parent"), mock.patch.object(run, "in_lane", return_value=lane), \
                mock.patch.object(run, "_git", return_value=branch), mock.patch.object(run, "sampo_helper", return_value=helper), \
                mock.patch.object(run, "cpu_slot"), mock.patch.object(run, "suite_slot") as whole, \
                mock.patch.object(run, "_suite_run", return_value=0) as execute, contextlib.redirect_stderr(stderr):
            result = run._suite(args)
        return result, args, stderr.getvalue(), helper.builder_affected.called, whole.called, execute.called

    def test_whole_suite_in_a_lane_selects_before_admission_and_keeps_sandbox(self):
        for argv in ([], ["--sandbox"]):
            result, args, err, picked, whole, ran = self.dispatch(argv)
            self.assertEqual((result, picked, whole, ran), (0, True, False, True), err)
            self.assertEqual(args.names, ["test_run.Args."])
            self.assertEqual(args.sandbox, bool(argv))
            self.assertIn("affected set", err)
            self.assertIn("--whole", err)
        result, _, err, picked, whole, ran = self.dispatch(selected=[])
        self.assertEqual((result, picked, whole, ran), (2, True, False, False), err)
        self.assertIn("no test matches", err)

    def test_whole_suite_in_a_lane_never_narrows_a_gate_or_an_explicit_selection(self):
        for env in ([{run.ORIGIN_ENV: who} for who in ("land", "verify", "probe", "ship", "other")] +
                    [{key: "1"} for key in (run.RUN_ID_ENV, "FOREMAN_TEST_RUN_ID", run.CACHE_FULL, run.SLOT_ENV,
                                            "CI", "FM_RUN_DEADLINE", "PYTHONDONTWRITEBYTECODE", "SAMPO_EVIDENCE_TREE")]):
            self.assertEqual(self.dispatch(env=env)[3:], (False, True, True), env)
        for argv in (["--whole"], ["--shard", "1/2"]):
            self.assertEqual(self.dispatch(argv)[3:], (False, True, True))
        for argv in (["test_run"], ["-k", "Args"], ["-p", "test_run.py"]):
            self.assertEqual(self.dispatch(argv)[3:], (False, False, True))
        self.assertEqual(self.dispatch(lane=False)[3:], (False, True, True))
        self.assertEqual(self.dispatch(branch="repair/work")[3:], (False, True, True))

    def test_whole_suite_in_a_lane_resolves_only_an_active_built_task_and_every_link(self):
        helper = run.sampo_helper()
        with mock.patch.object(sys, "path", [helper.LIB, *sys.path]):
            from sampo import cli, core
        root = os.path.dirname(os.path.dirname(os.path.realpath(run.HERE)))
        p = mock.Mock(lane=root, root=root)
        b = mock.Mock(id="T-11617", status="active", meta=dict(
            builder="then", lane_started="then", lane=root, lane_branch="foreman/T-11617", base="abc"))
        files = ["plugin/tests/test_run.py", "plugin/tests/test_train.py"]
        with mock.patch.object(core, "find_project", return_value=p), mock.patch.object(core, "find_brief", return_value=b), \
                mock.patch.object(core, "git_root", return_value=root), mock.patch.object(core, "_writable", return_value=True), \
                mock.patch.object(cli, "affected") as select:
            with mock.patch.object(core, "git_root", return_value=None):
                self.assertIsNone(helper.builder_affected(run.HERE, "T-11617"))
            for key in ("builder", "lane_started", "lane", "lane_branch"):
                with mock.patch.dict(b.meta, {key: ""}):
                    self.assertIsNone(helper.builder_affected(run.HERE, "T-11617"))
            with mock.patch.object(b, "status", "verifying"):
                self.assertIsNone(helper.builder_affected(run.HERE, "T-11617"))
            select.assert_not_called()
            mapping = {files[0]: ["test_run::Args"], files[1]: ["test_train.ExcuseSitesKnownRed"]}

            def pick(project, b, builder_selectors):
                builder_selectors.update(mapping)
                return "unused", files, set()

            select.side_effect = pick
            self.assertEqual(helper.builder_affected(run.HERE, "T-11617"), ["test_run::Args", "test_train.ExcuseSitesKnownRed"])
            select.assert_called_once_with(p, b=b, builder_selectors=mapping)
            for mapping in ({}, {files[0]: ["test_run"]}, {files[0]: None, files[1]: ["test_train"]},
                            {files[0]: ["test_train"], files[1]: ["test_train"]},
                            {files[0]: ["test_run && other"], files[1]: ["test_train"]}):
                with self.assertRaises(ValueError):
                    helper.builder_affected(run.HERE, "T-11617")

    def test_whole_suite_in_a_lane_finds_the_real_brief_and_excludes_the_unrelated_failure(self):
        import json
        import subprocess
        from pathlib import Path
        from test_run_cache import TEST, git, scratch
        with mock.patch.object(sys, "path", [run.sampo_helper().LIB, *sys.path]):
            from sampo import core
        home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        main, lane = home / "main", home / "lane"
        tests = main / "plugin/tests"
        tests.mkdir(parents=True)
        for name in ("run.py", "_run_sampo.py", "runcover.py"):
            shutil.copy(Path(run.HERE) / name, tests / name)
        # The failing control has an independent declared scope. An unlinked test
        # is a standing rule, which belongs in every affected selection.
        scratch(str(main), {".gitignore": "__pycache__/\n", "plugin/lib/sampo/.keep": "",
                            "plugin/lib/mod_b.py": "B = 1\n", "plugin/tests/test_one.py": TEST,
                            "plugin/tests/test_two.py": "# map-links: plugin/lib/mod_b.py\n" +
                            TEST.replace("pass", "self.fail('unrelated control')")})
        git(main, "worktree", "add", "-q", "-b", "foreman/T-11617", str(lane))
        state = home / "state"
        project = state / "projects" / core.natural_slug(str(main))
        (project / "tasks").mkdir(parents=True)
        (project / "meta.json").write_text(json.dumps({"root": str(main), "affected": "python3 plugin/tests/run.py {names}"}))
        base = git(main, "rev-parse", "HEAD").strip()
        (project / "tasks/T-11617-run.md").write_text(
            "---\nid: T-11617\nstatus: active\ntype: FIX\ntier: S\nbuilder: started\nlane_started: started\n"
            f"lane: {lane}\nlane_branch: foreman/T-11617\nbase: {base}\n---\n# Run tests\n")
        (lane / "plugin/tests/test_one.py").write_text(TEST + "# changed\n")
        env = dict(HOME=str(home), PATH=os.environ["PATH"], LANG="C.UTF-8", PYTHONPATH=run.sampo_helper().LIB,
                   FOREMAN_STATE=str(state), XDG_CACHE_HOME=str(home / "cache"), XDG_RUNTIME_DIR=str(home),
                   FOREMAN_SLOTS="1",
                   FOREMAN_NO_NET="1", FOREMAN_NO_BACKGROUND="1", FOREMAN_NO_LOCAL_MODELS="1",
                   FOREMAN_NO_TEST_CACHE="1", FM_TEST_TIMES=str(home / "times.json"))

        # Both --whole and the verify control must take real suite locks
        # outside the running parent's pool, even on a desktop with /run/user.
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(os.path.commonpath([str(home), run.slot_path()]), str(home))

        def invoke(*flags, **options):
            return subprocess.run([sys.executable, "plugin/tests/run.py", *flags], env={**env, **options},
                                  cwd=lane, capture_output=True, text=True, timeout=60)

        selected = invoke()
        self.assertEqual(selected.returncode, 0, selected.stderr)
        self.assertIn("builder lane affected set (1): test_one", selected.stderr)
        # A different runner can own part of the affected set. Keep it due,
        # never interpret its stored command as an argument to run.py.
        meta = json.loads((project / "meta.json").read_text())
        meta["affected_by"] = {".tsx": "cd mods/sampo-ui && echo secondary"}
        (project / "meta.json").write_text(json.dumps(meta))
        (lane / "plugin/tests/test_screen.tsx").write_text("// UI fixture\n")
        git(lane, "add", "plugin/tests/test_screen.tsx")
        mixed = invoke()
        self.assertEqual(mixed.returncode, 0, mixed.stderr)
        self.assertIn("builder lane affected set (1): test_one", mixed.stderr)
        self.assertIn("other runner checks still due (1)", mixed.stderr)
        for result in (invoke("--whole"), invoke(SAMPO_RUN_ORIGIN="verify")):
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unrelated control", result.stdout + result.stderr)
            self.assertNotIn("builder lane affected set", result.stderr)

    def test_whole_suite_in_a_lane_cannot_be_credited_by_a_bare_shell_command(self):
        with mock.patch.object(sys, "path", [run.sampo_helper().LIB, *sys.path]):
            from sampo import core, hooks
        root = os.path.dirname(os.path.dirname(run.HERE))
        p, act = mock.Mock(root=root, lane=root), mock.Mock(id="T-11617")
        bare = "python3 plugin/tests/run.py --sandbox"
        act.verify_cmds.return_value = [(1, bare)]
        start = dict(tree="a" * 12, world="world")
        pl = dict(cwd=root, tool_input=dict(command=bare), tool_response=dict(stdout="Ran 7 tests in 1s\nOK"))
        with mock.patch.object(core, "active_brief_fast", return_value=act), \
                mock.patch.object(hooks, "_pop_pre_run", return_value=start), \
                mock.patch.object(core, "worktree_id", return_value=start["tree"]), \
                mock.patch.object(core, "world", return_value=("world",)), mock.patch.object(core, "world_here"), \
                mock.patch.object(core, "env_id", return_value="test"), mock.patch.object(core, "ledger_tail", return_value=[]), \
                mock.patch.object(core, "change_brief") as change, mock.patch.object(core, "log_event") as event:
            hooks._auto_evidence(pl, p, True)
            change.assert_not_called()
            self.assertNotIn("ran_green", [call.args[1] for call in event.call_args_list])
            wrapper = dict(pl, tool_input=dict(command="./checks"),
                           tool_response=dict(stdout="OK", stderr="run.py: builder lane affected set (2 selectors)"))
            act.verify_cmds.return_value = [(1, "./checks")]
            hooks._auto_evidence(wrapper, p, True)
            change.assert_not_called()
            self.assertNotIn("ran_green", [call.args[1] for call in event.call_args_list])
            pl["error"] = "Exit code 1\nFAILED (failures=1)"
            hooks._auto_evidence(pl, p, False)
            self.assertIn("ran_red", [call.args[1] for call in event.call_args_list])
            for cmd in ("timeout 300 " + bare + " 2>&1 | tail", "python3 -m plugin.tests.run", bare + " >test.log"):
                self.assertTrue(hooks._implicit_lane_run(p, cmd), cmd)
            for arg in ("--whole", "test_run::Args", "-k Args"):
                self.assertFalse(hooks._implicit_lane_run(p, bare + " " + arg))


class RepeatLocal(unittest.TestCase):
    def test_repeated_remote_failure_uses_a_real_local_slot_and_keeps_its_red(self):
        cid = "test_x.C.test_first"
        pool, gate = mock.Mock(first=True), mock.Mock()
        pool.serves.return_value = False
        pool.take.return_value = None
        pool.browser_reason.return_value = ""
        red = cid, 1, "failed locally", 1, 0.3
        with (mock.patch.dict(os.environ, SAMPO_TEST_REPEAT_LOCAL=cid + ",test_z.Z"),
              mock.patch.object(run, "WORKER_POOL", [pool]), mock.patch.object(run, "WORKER_GATE", [gate]),
              mock.patch.object(run, "ENDED", []), mock.patch.object(run, "WAITED", {}),
              mock.patch.object(run, "WAIT_SPANS", []), mock.patch.object(run, "cpu_slot", return_value=contextlib.nullcontext()),
              mock.patch.object(run, "_run_one", return_value=red) as local,
              contextlib.redirect_stderr(io.StringIO()) as log):
            self.assertEqual(run.run_one(cid, []), red)
            pool.take.assert_not_called()
            pool.serves.assert_not_called()
            gate.acquire.assert_called_once()
            gate.release.assert_called_once()
            local.assert_called_once()
            self.assertEqual(len(log.getvalue().splitlines()), 1)
            self.assertIn(cid + " runs here: same worker failure", log.getvalue())
            self.assertNotIn("SAMPO_TEST_REPEAT_LOCAL", run.child_env("/tmp", cid))
            for other in ("test_x.C", cid + "_more"):
                run.run_one(other, [])
            self.assertEqual(pool.take.call_count, 2)
            self.assertEqual(pool.serves.call_count, 2)
            self.assertEqual(len(log.getvalue().splitlines()), 1)


@unittest.skipUnless(run.fcntl, "shared browser slots need flock")
class BrowserSlots(unittest.TestCase):
    def setUp(self):
        self.tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(mock.patch.dict(os.environ, XDG_RUNTIME_DIR=self.tmp, SAMPO_SLOTS="0"))
        self.enterContext(mock.patch.object(run, "usable_cpus", return_value=4))
        self.enterContext(mock.patch.object(run, "WORKER_POOL", []))
        self.enterContext(mock.patch.object(run, "cpu_slot", side_effect=lambda *a, **k: contextlib.nullcontext()))
        self.enterContext(mock.patch.object(run, "ENDED", []))
        self.enterContext(mock.patch.object(run, "WAITED", {}))
        self.enterContext(mock.patch.object(run, "WAIT_SPANS", []))

    def test_remote_success_uses_no_local_browser_slot_even_when_the_pool_is_busy(self):
        job = "test_factory_ui.Looks"
        lease, gate = mock.Mock(), mock.Mock()
        pool = mock.Mock(first=True)
        pool.take.return_value = lease
        result = job, 0, "ok", 1, 0.3
        with mock.patch.object(run, "WORKER_POOL", [pool]), mock.patch.object(run, "WORKER_GATE", [gate]), \
                mock.patch.object(run, "REMOTE_RAN", set()), mock.patch.object(run, "_slot_folder", return_value=None) as folder, \
                mock.patch.object(run, "_run_remote", return_value=result) as remote:
            self.assertEqual(run.run_one(job, [], deadline=time.time() + 5), result)
            folder.assert_not_called()
            remote.assert_called_once()
            lease.release.assert_called_once()
            gate.acquire.assert_not_called()
            run.cpu_slot.assert_not_called()
            self.assertIn(job, run.REMOTE_RAN)

    def test_remote_fallback_takes_the_browser_lock_locally_and_releases_its_claim_on_failure(self):
        job = "test_factory_design.Gallery"
        pool, lease, gate = mock.Mock(first=True), mock.Mock(nofree=True), mock.Mock()
        pool.take.return_value = lease
        gate.acquire.return_value = True
        seen = []
        take = run._take

        def attempt(*args):
            seen.append("remote")
            return None

        def local_slot(*args, **kwargs):
            seen.append("browser")
            return take(*args, **kwargs)

        ok = job, 0, "ok", 1, 0.3
        with mock.patch.object(run, "WORKER_POOL", [pool]), mock.patch.object(run, "WORKER_GATE", [gate]), \
                mock.patch.object(run, "_run_remote", side_effect=attempt), mock.patch.object(run, "_take", side_effect=local_slot), \
                mock.patch.object(run, "_run_one", return_value=ok) as local:
            self.assertEqual(run.run_one(job, [], deadline=time.time() + 5), ok)
            self.assertEqual(seen, ["remote", "browser"])
            joins = mock.Mock()
            with mock.patch.object(run, "_slot_folder", return_value=None):
                stopped = run.run_one(job, [], deadline=time.time() + 5, joins=joins)
            self.assertEqual(stopped, (job, 1, run.ADMISSION_STOP, 0, 0.0))
            joins.start.assert_called_once_with(job)
            joins.done.assert_called_once_with(stopped)
            self.assertEqual(lease.release.call_count, 2)
            self.assertEqual(gate.release.call_count, 2)
            local.assert_called_once()
            run.cpu_slot.assert_called_once()

    def holder(self, job):
        # A second runner with a different cache holds the browser in its real run_one dispatch.
        # Exit without unwinding the context to exercise kernel release on a lost runner.
        import subprocess
        import textwrap
        script = textwrap.dedent("""
            import contextlib, os, run, sys, time
            run.usable_cpus = lambda *a: 4
            run.cpu_slot = lambda *a, **k: contextlib.nullcontext()
            def hold(*args):
                print("ready", flush=True)
                sys.stdin.readline()
                os._exit(0)
            run._run_one = hold
            run.run_one(sys.argv[1], [], deadline=time.time() + 15)
        """)
        proc = self.enterContext(subprocess.Popen([sys.executable, "-c", script, job], cwd=run.HERE,
                                                 env=dict(os.environ, XDG_CACHE_HOME=os.path.join(self.tmp, "peer")),
                                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True))
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        self.assertEqual(proc.stdout.readline(), "ready\n")
        return proc

    def test_other_runner_holds_gallery_and_all_chrome_suites_without_taking_a_cpu_from_ordinary_jobs(self):
        import concurrent.futures
        import threading
        frame = "test_factory_design.Gallery.test_the_frame_budget_at_phone_width"
        proc = self.holder(frame)
        callers = ["test_factory_ui.Page.test_render", "test_factory_ui.LooksContrast", "test_factory_design.Gallery.test_other",
                   "test_factory_ui_views.Page", "test_factory_settings_ui.SettingsPage", "test_factory_web.ServedShot",
                   "test_factory_agentapi.AgentConsole", "test_live_offkit.KitViews",
                   "test_showpieces.GraphBrowser", "test_lanes.DomSvgBoxExtraction", "test_critique.InABrowser"]
        normal = "test_factory_ui.LooksFiles"
        launched, blocked = [], threading.Event()
        take = run._take

        def observe(*args, **kwargs):
            got = take(*args, **kwargs)
            if got is None:
                blocked.set()
            return got

        def record(job, *args):
            launched.append(job)
            return job, 0, "", 1, 0.1

        def go(job):
            return run.run_one(job, [], deadline=time.time() + 15)
        with mock.patch.object(run, "_take", side_effect=observe), mock.patch.object(run, "_run_one", side_effect=record), \
                concurrent.futures.ThreadPoolExecutor(2) as ex:
            jobs = callers + [normal]
            pairs = run._submit_jobs(ex, go, jobs, lambda j: ".".join(j.split(".")[:2]))
            try:
                self.assertEqual(pairs[-1][1].result(timeout=5)[0], normal)
                self.assertTrue(blocked.wait(timeout=2), "browser was never queued behind the other runner")
                self.assertEqual(launched, [normal])
                self.assertEqual(run.cpu_slot.call_count, 1)
            finally:
                proc.communicate("\n", timeout=5)
            self.assertEqual([f.result(timeout=5)[0] for _, f in pairs], jobs)
            self.assertCountEqual(launched, jobs)

    def test_a_narrow_runner_occupies_one_of_the_wide_runners_three_places(self):
        import concurrent.futures
        import threading
        proc = self.holder("test_factory_ui.Page")
        run.usable_cpus.return_value = 16
        release, ready, blocked = threading.Event(), threading.Event(), threading.Event()
        launched, take = [], run._take

        def observe(*args, **kwargs):
            got = take(*args, **kwargs)
            if got is None:
                blocked.set()
            return got

        def record(job, *args):
            launched.append(job)
            if len(launched) == 2:
                ready.set()
            if not release.wait(10):
                raise AssertionError("browser admission stalled")
            return job

        jobs = ["test_factory_ui_views.Page", "test_factory_web.ServedShot", "test_factory_ui.Looks"]
        with mock.patch.object(run, "_take", side_effect=observe), mock.patch.object(run, "_run_one", side_effect=record), \
                concurrent.futures.ThreadPoolExecutor(3) as ex:
            futures = [ex.submit(run.run_one, job, [], deadline=time.time() + 15) for job in jobs]
            try:
                self.assertTrue(ready.wait(5))
                self.assertTrue(blocked.wait(2))
                self.assertEqual(len(launched), 2)
            finally:
                release.set()
                proc.communicate("\n", timeout=5)
            self.assertEqual([f.result(timeout=5) for f in futures], jobs)

    def test_wait_observes_deadline_and_cancellation_without_starting_or_claiming_a_test(self):
        proc = self.holder("test_factory_settings_ui.SettingsPage")
        job = "test_factory_design.Gallery.test_the_light_follows_the_pointer_inside_the_frame_budget"
        with mock.patch.object(run, "_run_one") as child:
            self.assertEqual(run.run_one(job, [], deadline=time.time() + 1.2), (job, 1, run.NOT_STARTED, 0, 0.0))
            with mock.patch.object(run, "_take", side_effect=lambda *a, **kw: run.ENDED.append(15)):
                self.assertEqual(run.run_one(job, [], deadline=time.time() + 15), (job, 1, run.NOT_STARTED, 0, 0.0))
            child.assert_not_called()
            run.cpu_slot.assert_not_called()
        proc.communicate("\n", timeout=5)

    def test_an_unusable_pool_cannot_hang_or_create_a_slotless_pass(self):
        job = "test_factory_design.Gallery"
        os.mkdir(os.path.join(run._slot_folder(), "browser0"))
        with mock.patch.object(run, "_run_one") as child:
            self.assertEqual(run.run_one(job, []), (job, 1, run.ADMISSION_STOP, 0, 0.0))
            child.assert_not_called()
        for name in ("test_factory_ui.Files", "test_factory_ui.LooksFiles", "test_factory_ui_views.Static",
                     "test_factory_design.Design", "test_factory_web.SignIn", "test_factory_settings_ui.SettingsSchema"):
            self.assertFalse(run._browser_job(name), name)

    def test_known_worker_browser_suites_and_split_methods_share_the_same_gate(self):
        from test_workers import ROUTED_BROWSER
        for owner in (*ROUTED_BROWSER, "test_factory_design.Gallery", "test_factory_agentapi.AgentConsole",
                      "test_factory_settings_ui.SettingsPage", "test_factory_ui_views.Page", "test_live_offkit.KitViews"):
            self.assertTrue(run._browser_job(owner), owner)
            self.assertTrue(run._browser_job(owner + ".test_one"), owner)

    def test_raising_test_gives_back_the_slot(self):
        job = "test_factory_ui.Looks"
        with mock.patch.object(run, "_run_one", side_effect=[RuntimeError("fixture"), "again"]):
            with self.assertRaisesRegex(RuntimeError, "fixture"):
                run.run_one(job, [])
            self.assertEqual(run.run_one(job, [], deadline=time.time() + 2), "again")


class Args(unittest.TestCase):
    def test_in_process_suites_do_not_leave_a_parent_watcher_running(self):
        with mock.patch.dict(os.environ, {"SAMPO_KEEP_ORPHAN": "", "FOREMAN_KEEP_ORPHAN": ""}), \
                mock.patch.object(run, "_WATCHING", []), mock.patch.object(run, "threading") as threads:
            with in_process():
                run.watch_parent()
            threads.Thread.assert_not_called()
            self.assertFalse(run._WATCHING)
            run.watch_parent()
            threads.Thread.return_value.start.assert_called_once_with()

    def test_factory_browser_bursts_leave_the_rest_of_the_pool_free(self):
        import concurrent.futures
        import threading
        for cpus, limit in ((16, 3), (8, 2), (2, 1)):
            with self.subTest(cpus=cpus):
                ready, release, ordinary = threading.Event(), threading.Event(), threading.Event()
                browsers = [f"test_factory_ui.LooksContrast.test_color_{i}" for i in range(6)]
                browsers += ["test_factory_ui.LooksRefresh", "test_factory_ui.Page", "test_factory_ui.Looks"]
                other = "test_factory_ui.LooksFiles"
                jobs, running = browsers + [other], []
                lock = threading.Lock()

                def go(job):
                    if job == other:
                        ordinary.set()
                    else:
                        with lock:
                            running.append(job)
                            if len(running) == limit:
                                ready.set()
                        if not release.wait(10):
                            raise AssertionError("stuck browser")
                    return job

                def owner(job):
                    return ".".join(job.split(".")[:2])

                with mock.patch.object(run, "usable_cpus", return_value=cpus), concurrent.futures.ThreadPoolExecutor(6) as ex:
                    pairs = run._submit_jobs(ex, go, jobs, owner)
                    try:
                        self.assertTrue(ready.wait(5))
                        self.assertTrue(ordinary.wait(3), "waiting browser jobs consumed ordinary workers")
                        self.assertEqual(len(running), limit)
                    finally:
                        release.set()
                    self.assertEqual([f.result(timeout=5) for _, f in pairs], jobs)
                    self.assertCountEqual(running, browsers)

    def test_factory_exception_leaves_a_slot_for_the_rest_and_each_job_keeps_its_result(self):
        import concurrent.futures
        jobs = [f"test_factory_ui.Page.test_{i}" for i in range(7)]

        def go(job):
            if job == jobs[0]:
                raise ValueError("fixture error")
            return (job, int(job == jobs[1]))

        with mock.patch.object(run, "usable_cpus", return_value=2), concurrent.futures.ThreadPoolExecutor(4) as ex:
            pairs = run._submit_jobs(ex, go, jobs, lambda job: job.rsplit(".", 1)[0], head=jobs[:2])
            with self.assertRaisesRegex(ValueError, "fixture error"):
                pairs[0][1].result(timeout=5)
            self.assertEqual([f.result(timeout=5) for _, f in pairs[1:]], [(j, int(j == jobs[1])) for j in jobs[1:]])

    def test_frame_budget_jobs_finish_before_siblings_without_serializing_the_rest_of_the_gallery(self):
        gallery = "test_factory_design.Gallery"
        phone = gallery + ".test_the_frame_budget_at_phone_width"
        pointer = gallery + ".test_the_light_follows_the_pointer_inside_the_frame_budget"
        other = gallery + ".test_other"
        for parts, measured in (([phone, other, pointer], [phone, pointer]), ([], [gallery])):
            with self.subTest(split=bool(parts)):
                jobs = ["test_a.A", *(parts or [gallery]), "test_b.B"]
                events = []
                def submit(go, name):
                    events.append(("submit", name))
                    result = mock.Mock()
                    result.result.side_effect = lambda: events.append(("wait", name))
                    return result
                executor = mock.Mock(submit=submit)
                pairs = run._submit_jobs(executor, None, jobs, run._owner_of({gallery: parts}))
                self.assertEqual([job for job, _ in pairs], jobs)
                expected = [(event, name) for name in measured for event in ("submit", "wait")]
                self.assertEqual(events, expected + [("submit", job) for job in jobs if job not in measured])

    def test_split_latency_checks_finish_first_without_serializing_ordinary_jobs(self):
        import concurrent.futures
        import threading
        order = []
        both = threading.Barrier(2, timeout=5)
        live = "test_speed_promises.Live"
        jobs = ["a", live + ".test_one", "b", live + ".test_two"]

        def go(job):
            order.append(job)
            if job in ("a", "b"):
                both.wait()
            return job

        with concurrent.futures.ThreadPoolExecutor(2) as ex:
            pairs = run._submit_jobs(ex, go, jobs, lambda job: job.rsplit(".", 1)[0])
            self.assertEqual([f.result() for _, f in pairs], jobs)
        self.assertEqual(order[:2], [jobs[1], jobs[3]])
        self.assertCountEqual(order, jobs)

    def test_live_latency_contract_runs_alone_and_keeps_a_real_failure(self):
        import threading
        live = "test_speed_promises.Live"
        tasks = ["test_a.X", live, "test_b.Y"]
        finished, overlap, seen = threading.Event(), [], []

        def selected(patterns, k, hit, names, ids, parts, whole, picked):
            hit.update(names)
            for cid in tasks:
                parts[cid] = [cid + ".test_case"]
                ids.extend(parts[cid])
                picked.extend(parts[cid])
            return list(tasks)

        def capture(cid, *a, **kw):
            seen.append(cid)
            if cid == live:
                finished.wait(0.05)
                finished.set()
                return cid, 1, "over budget", 1, 0.1
            if not finished.is_set():
                overlap.append(cid)
            return cid, 0, "", 1, 0.1

        err = io.StringIO()
        with mock.patch.object(run, "classes", selected), mock.patch.object(run, "run_one", capture), \
                mock.patch.object(sys, "argv", ["run.py", "-j", "3", *tasks]), contextlib.redirect_stderr(err), \
                in_process(FOREMAN_NO_TEST_CACHE="1", FOREMAN_LOAD_RERUN="0", FM_RUN_PROGRESS="1"):
            self.assertEqual(run.main(), 1)
        self.assertCountEqual(seen, tasks)
        self.assertEqual(overlap, [])
        self.assertIn("3 of 3 classes finished", err.getvalue())
        self.assertIn("FAILED (1 classes: test_speed_promises.Live)", err.getvalue())

    def test_progress_line_only_when_the_flag_is_one(self):  # T-7692: FM_RUN_PROGRESS=0 is off, not on
        import io
        tasks = ["test_a.X", "test_b.Y"]

        def selected(patterns, k, hit, names, ids, parts, whole, picked):
            hit.update(names)
            for cid in tasks:
                parts[cid] = [cid + ".test_case"]
                ids.extend(parts[cid])
                picked.extend(parts[cid])
            return list(tasks)

        def capture(cid, *a, **kw):
            return cid, 0, "", 1, 0.1

        for value, shown in (("1", True), ("0", False)):
            err = io.StringIO()
            with mock.patch.object(run, "classes", selected), mock.patch.object(run, "run_one", capture), \
                    mock.patch.object(sys, "argv", ["run.py", "-j", "2", *tasks]), contextlib.redirect_stderr(err), \
                    in_process(FOREMAN_NO_TEST_CACHE="1", FOREMAN_LOAD_RERUN="0", FM_RUN_PROGRESS=value):
                run.main()
            self.assertEqual("classes finished" in err.getvalue(), shown, (value, err.getvalue()[-500:]))

    def test_live_progress_marks_first_pass_problems_without_exposing_output_or_issuing_verdicts(self):
        import concurrent.futures
        import io
        jobs = [("test_a.A.one", 1), ("test_b.B", 0), ("test_a.A.two", 0), ("test_c.C", -9)]
        pairs = []
        for job, code in jobs:
            future = concurrent.futures.Future()
            future.set_result((job, code, "private diagnostic", 1, 1.25))
            pairs.append((job, future))
        out = io.StringIO()
        run.progress_lines(pairs, lambda job: ".".join(job.split(".")[:2]), out)
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), 3)
        for name in ("test_a.A", "test_c.C"):
            line, = [s for s in lines if name in s]
            self.assertIn("nonzero exit, verdict pending", line)
        self.assertNotIn("pending", next(s for s in lines if "test_b.B" in s))
        self.assertNotIn("private diagnostic", out.getvalue())
        self.assertNotIn("failed class:", out.getvalue())
        self.assertEqual([f.result()[1] for _, f in pairs], [1, 0, 0, -9])

    def test_a_nested_runner_defaults_to_the_one_slot_its_parent_owns(self):
        with mock.patch.dict(os.environ, SAMPO_SLOT="", FOREMAN_SLOT=""), \
                mock.patch.object(run, "slot_count", return_value=14), \
                mock.patch.object(run, "usable_cpus", return_value=16):
            self.assertEqual(run.parse([]).j, 14)
            for key, marker in (("SAMPO_SLOT", "0"), ("FOREMAN_SLOT", "11"), ("SAMPO_SLOT", "none")):
                with self.subTest(key=key, marker=marker), mock.patch.dict(os.environ, {key: marker}):
                    self.assertEqual(run.parse(["test_docs"]).j, 1)
                    self.assertEqual(run.parse(["-j", "2"]).j, 2)

    def test_names_are_k_patterns(self):
        a = run.parse(["test_lanes", "-k", "Stop", "test_cli"])
        self.assertEqual((sorted(a.names), a.k), (["test_cli", "test_lanes"], ["Stop"]))
        self.assertEqual(run.parse([]).k, [])

    def test_paths_into_the_tests_dir_name_their_module(self):  # T-3428
        import io
        rel = os.path.relpath(run.HERE)
        for p in (f"{rel}/test_genesis.py", f"./{rel}/test_genesis.py", "test_genesis.py",
                  os.path.join(run.HERE, "test_genesis.py"), "test_genesis"):
            self.assertEqual(run.parse([p, "-k", "Memo"]).names, ["test_genesis"], p)
        for bad in ("/etc/passwd.py", "plugin/test_x.py", "../x/test_y.py", f"{rel}/other.py", f"{rel}/"):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()) as e:
                run.parse([bad])
            self.assertIn("not a test name", e.getvalue())

    def test_discovery_skips_names_from_unrelated_modules_but_keeps_all_hits(self):
        from unittest import mock
        names = [f"test_unrelated_{i}.Case" for i in range(400)] + ["test_run.Args.", "Args", "test_run"]
        hit, ids, calls, original = set(), [], set(), run._named

        def count(name, *args):
            calls.add(name)
            return original(name, *args)
        with mock.patch.object(run, "_named", count):
            chosen = run.classes(["test_run.py"], ["shards"], hit, names=names, ids=ids)
        self.assertEqual(chosen, ["test_run.Args"])
        self.assertEqual(hit, {"test_run", "test_run.Args.", "Args", "shards"})
        self.assertFalse(calls.intersection(names[:-3]))

    def test_jobs_get_only_filters_for_their_module_and_general_patterns(self):
        import io
        from unittest import mock
        seen = {}

        def selected(patterns, k, hit, names, ids, parts, whole, picked):
            hit.update(names)
            for cid in ("test_a.X", "test_b.Y"):
                parts[cid] = [cid + ".test_case"]
                ids.extend(parts[cid])
                picked.extend(parts[cid])
            return list(parts)

        def capture(cid, filters, *args, **kw):
            seen[cid] = set(filters)
            return cid, 0, "", 1, 0.0
        argv = ["run.py", "test_a.X", "test_b::Y", "case"]
        with mock.patch.object(run, "classes", selected), mock.patch.object(run, "run_one", capture), \
                mock.patch.object(sys, "argv", argv), in_process(), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(run.main(), 0)
        self.assertEqual(seen, {"test_a.X": {"test_a.X", "case"}, "test_b.Y": {"test_b.Y.", "case"}})

    def test_a_name_and_a_k_select_only_the_tests_matching_both(self):
        # T-1994: "run.py test_run -k shards" ran every test_run test (names and -k were unioned)
        hit = set()
        self.assertEqual(run.classes(["test_run.py"], ["shards"], hit, names=["test_run"]), ["test_run.Args"])
        self.assertEqual(hit, {"shards", "test_run"})
        self.assertEqual(run.classes(["test_run.py"], ["no_such_test"], set(), names=["test_run"]), [])
        self.assertGreater(len(run.classes(["test_run.py"], [], set(), names=["test_run"])), 1)  # a name alone: all

    def test_a_module_name_matches_whole_parts_not_a_substring_of_another_test_id(self):  # T-6138
        self.assertTrue(run._named("test_run", "test_run.Args.test_x"))
        self.assertTrue(run._named("test_run.Args.", "test_run.Args.test_x"))
        self.assertTrue(run._named("test_run.Args", "test_run.Args.test_x"))
        self.assertFalse(run._named("test_run", "test_run_other.A.test_x"), "a longer module name is another module")
        self.assertFalse(run._named("test_live", "test_readme_claims.C.test_live_sources_are_found"),
                         "a method whose name holds the module's is no test of it")
        self.assertTrue(run._named("Args", "test_run.Args.test_x"), "a name that is no test_ module stays a substring")
        hit = set()
        got = run.classes(["test_run.py", "test_readme_claims.py"], [], hit, names=["test_run"])
        self.assertTrue(got and all(g.startswith("test_run.") for g in got), got)
        # T-14269: an import-only module names the classes it imports (the repo-shape canary); a module with its own
        # classes does not pull in a sibling's base class it imports
        hit = set()
        self.assertCountEqual(run.classes(["test_canary.py"], [], hit, names=["test_canary"]),
                              ["test_lane_train.PipelineCanary", "test_core.LazyPatterns",
                               "test_hooks.StageClock", "test_playbook_check.Repo"])
        self.assertEqual(hit, {"test_canary"})
        own = run.classes(["test_ahead.py"], [], set(), names=["test_ahead"])
        self.assertTrue(own and all(g.startswith("test_ahead.") for g in own), own)

    def test_a_class_id_selects_only_that_class(self):  # T-5588: a module's every class ran for one class's change
        rel = os.path.relpath(run.HERE)
        for spec in ("test_run::Args", "test_run.py::Args", f"{rel}/test_run.py::Args"):
            names, hit = run.parse([spec]).names, set()
            self.assertEqual(run.classes(["test_run.py"], [], hit, names=names), ["test_run.Args"], spec)
            self.assertEqual(hit, set(names), "the name that matched is the one the 'no test matches' check reads")
        both = run.parse(["test_run::Args", "test_run::Load"]).names
        self.assertEqual(sorted(run.classes(["test_run.py"], [], set(), names=both)), ["test_run.Args", "test_run.Load"])
        mixed = run.parse(["test_run::Args", "test_genesis"]).names  # a bare module still selects all of its classes
        self.assertEqual({c for c in run.classes(["test_run.py", "test_genesis.py"], [], set(), names=mixed)
                          if c.startswith("test_run.")}, {"test_run.Args"})
        self.assertGreater(len({c for c in run.classes(["test_run.py", "test_genesis.py"], [], set(), names=mixed)
                                if c.startswith("test_genesis.")}), 0)
        for part in ("test_run::Arg", "test_run::rgs"):
            self.assertEqual(run.classes(["test_run.py"], [], set(), names=run.parse([part]).names), [], part)

    def test_a_class_id_with_a_method_selects_that_test_and_a_bad_id_is_refused(self):  # T-5588
        import io
        names = run.parse(["test_run::Args"]).names
        self.assertEqual(run.classes(["test_run.py"], ["test_names_are_k_patterns"], set(), names=names), ["test_run.Args"])
        for bad in ("test_run::", "::Args", "test_run::Args::x", "test_run::Ar gs", "/etc/passwd.py::Args",
                    "test_run::Args.test_names_are_k_patterns"):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                run.parse([bad])

    def test_a_class_name_is_what_python_calls_an_identifier(self):  # T-5588 review: not a hand-written regex
        import io
        self.assertEqual(run.parse(["test_run::Ärgs"]).names, ["test_run.Ärgs."], "a unicode letter names a class")
        for bad in ("test_run::A²", "test_run::1Args", "test_ü²::Args"):  # \w takes the superscript, Python does not
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                run.parse([bad])

    def test_a_missing_class_is_said_by_its_id_not_its_internal_form(self):  # T-5588
        import io
        from unittest import mock
        err, real = io.StringIO(), run.classes
        only = lambda patterns, *a, **k: real(["test_run.py"], *a, **k)  # noqa: E731  (not the whole folder)
        with mock.patch.object(sys, "argv", ["run.py", "test_run::NoSuchClass"]), in_process(), \
                mock.patch.object(run, "classes", only), contextlib.redirect_stderr(err):
            self.assertEqual(run.main(), 1)
        self.assertIn("no test matches test_run::NoSuchClass", err.getvalue())

    def test_only_a_linked_worktree_reads_as_a_lane_not_a_submodule_or_a_separate_git_dir(self):  # T-5588 review
        import subprocess

        def git(cwd, *a):
            subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "protocol.file.allow=always", *a],
                           cwd=cwd, check=True, capture_output=True, timeout=60)
        with tempfile.TemporaryDirectory() as d:
            main, lane, apart, gitdir = (os.path.join(d, n) for n in ("main", "lane", "apart", "apart.git"))
            os.makedirs(main)
            git(main, "init", "-q")
            git(main, "commit", "-q", "--allow-empty", "-m", "x")
            git(main, "worktree", "add", "-q", lane)
            git(d, "init", "-q", "--separate-git-dir", gitdir, apart)
            self.assertFalse(run.in_lane(main), "the main checkout")
            self.assertTrue(run.in_lane(lane), "a linked worktree")
            self.assertFalse(run.in_lane(apart), "a checkout whose git dir lives elsewhere is not a linked worktree")
            self.assertFalse(run.in_lane(d), "outside git")

    def test_the_sample_rate_is_off_in_a_lane_and_kept_for_the_full_gate(self):  # T-5588
        from unittest import mock
        with mock.patch.object(run, "in_lane", return_value=True):
            self.assertEqual(run.sample_rate(full=False), 0.0)
            self.assertEqual(run.sample_rate(full=True), run.SAMPLE)
        with mock.patch.object(run, "in_lane", return_value=False):
            self.assertEqual(run.sample_rate(full=False), run.SAMPLE)
            self.assertEqual(run.sample_rate(full=True), run.SAMPLE)

    def test_shards_split_the_classes_disjointly_and_cover_them_all(self):  # T-1842: one CI job ran out of time
        import contextlib
        import io
        from unittest import mock
        self.assertEqual(run.parse(["--shard", "2/3"]).shard, (2, 3))
        self.assertIsNone(run.parse([]).shard)
        for bad in ("0/2", "3/2", "2", "a/b", "1/0"):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                run.parse(["--shard", bad])
        ids = [f"test_m.C{i}" for i in range(7)]
        got = []
        for k in (1, 2):
            ran = []
            with mock.patch.object(run, "classes", return_value=list(ids)), \
                    mock.patch.object(run, "run_one", lambda c, *a, **kw: ran.append(c) or (c, 0, "", 1, 0.0)), \
                    mock.patch.object(sys, "argv", ["run.py", "--shard", f"{k}/2"]), in_process(FOREMAN_NO_SUITE_SLOT="1"), \
                    contextlib.redirect_stderr(io.StringIO()):
                # no real class runs here, so it does not wait for the machine's one full suite
                self.assertEqual(run.main(), 0)
            got.append(ran)
        self.assertEqual(sorted(got[0] + got[1]), sorted(ids))
        self.assertFalse(set(got[0]) & set(got[1]))
        self.assertLessEqual(abs(len(got[0]) - len(got[1])), 1)


class Load(unittest.TestCase):
    """T-1730: --load N runs the tests beside N busy processes, the way a load flake reproduces on demand."""

    def test_load_parses_and_defaults_to_zero(self):
        self.assertEqual(run.parse(["--load", "3", "test_cli"]).load, 3)
        self.assertEqual(run.parse([]).load, 0)

    def test_burn_keeps_n_busy_children_and_kills_them_after(self):
        import time
        with run.burn(2) as procs:
            self.assertEqual(len(procs), 2)
            self.assertTrue(all(p.poll() is None for p in procs))
            if os.path.isdir("/proc"):  # T-1828: macOS has no /proc; the children running is checked above
                from helpers import busy_factor, read_text
                # T-3629: wait for each child's first CPU tick (up to 60 s) instead of a fixed 0.3 s window a loaded host starves
                deadline = time.monotonic() + 60 * busy_factor()
                while True:
                    cpu = [float(read_text(f"/proc/{p.pid}/stat").rsplit(")", 1)[1].split()[11]) for p in procs]
                    if all(t > 0 for t in cpu) or time.monotonic() > deadline:
                        break
                    time.sleep(0.1)
                self.assertTrue(all(t > 0 for t in cpu), "each child spins")
            self.assertTrue(all(p.poll() is None for p in procs))
        self.assertTrue(all(p.poll() is not None for p in procs), "none outlives the run")

    def test_hang_guards_stretch_with_the_load_and_stay_bounded(self):
        # T-1719: a hook call's 10 s guard tripped beside 24 busy processes; it scales with runnable tasks per core
        from unittest import mock
        import helpers
        from sampo import core
        cores = 16  # pinned: usable_cpus reads cgroup files, and mock_open would hand them this test's text (T-4531)
        cases = [("0.50 0.4 0.3 1/900 1\n", 1.0), (f"0.1 0.1 0.1 {3 * cores}/900 1\n", 3.0), ("garbage\n", None)]
        for text, want in cases:
            with mock.patch("builtins.open", mock.mock_open(read_data=text)), \
                    mock.patch.object(core, "usable_cpus", lambda: cores), \
                    mock.patch.object(core.os, "cpu_count", lambda: cores), \
                    mock.patch.dict(os.environ, {"FOREMAN_HOST": helpers.CALM_HOST}), \
                    mock.patch("os.getloadavg", return_value=(0.5, 0, 0)):
                got = helpers.busy_factor()
            self.assertGreaterEqual(got, 1.0, text)
            self.assertLessEqual(got, 8.0, text)
            if want is not None:
                self.assertAlmostEqual(got, want, msg=text)
        case = helpers.ForemanTestCase()
        case.home, case.repo = "/nonexistent-home", "/"
        case.tmp = tempfile.mkdtemp(prefix="fmtest-t3914-")  # T-3914: the case's own XDG_STATE_HOME is under it, never the real one
        self.addCleanup(shutil.rmtree, case.tmp, True)
        import forkcli  # T-3297: fm() runs through the fork server; T-3572: hooks too
        # T-15213: a hook's own limit is 30 s, and each call's guard is that times the load factor (3.0 here; 1.0 on a quiet box)
        for factor in (3.0, 1.0):
            with mock.patch.object(helpers, "busy_factor", return_value=factor), \
                    mock.patch.object(helpers.subprocess, "run") as run_, mock.patch.object(forkcli, "run") as fork_:
                case.hook("Stop", {})
                case.fm("status", check=False)
            want = 30.0 * factor
            self.assertEqual([c.kwargs["timeout"] for c in run_.call_args_list + fork_.call_args_list], [want, want],
                             f"busy factor {factor}")

    def test_frames_are_judged_by_animation_time_and_rest_not_by_wall_windows(self):
        # T-1728: a loaded machine's slow frames (a 2 s gap) count as one capped step, as the pages count them
        import helpers
        self.assertAlmostEqual(helpers.anim_time([0, 16, 32, 2032, 2048]), 0.016 + 0.016 + 0.1 + 0.016)
        self.assertAlmostEqual(helpers.anim_time([0, 100, 200, 300], since=200), 0.2)
        self.assertEqual(helpers.anim_time([]), 0)
        rest = {"raf": 5, "waiting": 0}
        self.assertTrue(helpers.at_rest([None, rest, rest, rest]))
        self.assertFalse(helpers.at_rest([rest, rest]), "too few polls")
        self.assertFalse(helpers.at_rest([None, rest, rest]), "a failed poll is no rest")
        self.assertFalse(helpers.at_rest([rest, dict(rest, waiting=1), rest]), "a frame was asked for")
        self.assertFalse(helpers.at_rest([rest, rest, dict(rest, raf=6)]), "a frame was drawn")
        self.assertFalse(helpers.at_rest([dict(rest, raf=0)] * 3), "no frames yet is not rest")

    def test_a_killed_run_leaves_no_spinner(self):
        import signal
        import subprocess
        import time
        code = ("import sys, time; sys.path.insert(0, sys.argv[1]); import run\n"
                "with run.burn(1) as p:\n    print(p[0].pid, flush=True); time.sleep(60)")
        parent = subprocess.Popen([sys.executable, "-c", code, os.path.dirname(os.path.abspath(__file__))],
                                  stdout=subprocess.PIPE, text=True)
        child = int(parent.stdout.readline())
        parent.send_signal(signal.SIGKILL)
        parent.wait()
        parent.stdout.close()
        def alive():  # a zombie waiting for its new parent to reap it spins no more
            try:
                with open(f"/proc/{child}/stat") as f:
                    return f.read().rsplit(")", 1)[1].split()[0] != "Z"
            except OSError:
                return False
        from helpers import busy_factor
        deadline = time.monotonic() + 10 * busy_factor()
        while time.monotonic() < deadline and alive():
            time.sleep(0.05)
        left = alive()
        if left:
            os.kill(child, signal.SIGKILL)
        self.assertFalse(left, "the spinner outlived its run")

    def test_burn_zero_starts_nothing(self):
        with run.burn(0) as procs:
            self.assertEqual(procs, [])

    def test_load_tops_the_host_up_to_twice_its_cpus_counting_running_spinners(self):
        # T-3441: three --load 32 runs on 16 CPUs held 96 busy loops (load 100) for 12 min and starved every merge
        self.assertEqual(run.load_room(32, cpus=16, load=1.0, spinners=0), 31)
        self.assertEqual(run.load_room(32, cpus=16, load=5.0, spinners=31), 1, "the 1-minute average lags its spinners")
        self.assertEqual(run.load_room(32, cpus=16, load=90.0, spinners=0), 0)
        self.assertEqual(run.load_room(4, cpus=16, load=1.0, spinners=0), 4)
        self.assertGreaterEqual(run.load_room(0), 0)


class BranchOut(unittest.TestCase):
    """T-14042, T-5981: concerns._branch_out reads git's exit codes by value. 0 from --is-ancestor is an ancestor (False),
    1 is not one (True), and any other code is git's own fault, which fails closed (True), never an ancestor by accident."""

    def answers(self, br, *codes):
        from types import SimpleNamespace
        import helpers  # puts plugin/lib on sys.path, as the other classes here do
        from sampo import concerns
        calls =[SimpleNamespace(returncode=code) for code in codes]
        with mock.patch.object(concerns.c, "_git", side_effect=calls) as git:
            return concerns._branch_out("/tree", br), git.call_count

    def test_a_lane_branch_reads_by_its_exit_code(self):
        cases = [
            ((1,), False),        # no such branch: the lane is gone
            ((0, 0), False),      # the branch exists and is an ancestor of HEAD
            ((0, 1), True),       # the branch exists and is not merged into HEAD
            ((0, 124), True),     # git timed out placing it: a fault, which fails closed
            ((0, 128), True),     # an unknown object: a fault, which fails closed
            ((128,), True),       # rev-parse itself faulted: git can't say
        ]
        for codes, want in cases:
            with self.subTest(codes=codes):
                got, _ = self.answers("lane", *codes)
                self.assertIs(got, want)

    def test_no_branch_name_asks_git_nothing(self):
        got, calls = self.answers("", 0)
        self.assertIs(got, False)
        self.assertEqual(calls, 0)


class DiscoveryFailure(unittest.TestCase):
    def test_discovery_keeps_picture_checks_on_a_worker_without_pillow(self):
        # Discovery also runs for unrelated -k filters. Rendering itself still requires Pillow.
        import helpers  # noqa: F401  (test_picture loads Sampo, whose gate before git stays for the whole process: loaded
        # first in the block below, the package would be gone after it, and the next test's git died in that gate)
        with mock.patch.dict(sys.modules, {"PIL": None}), mock.patch.object(sys, "path", list(sys.path)):
            sys.modules.pop("test_picture", None)
            self.assertIn("test_picture.Render", run.classes(["test_picture.py"], []))
            render = sys.modules["test_picture"].Render("test_png_size_is_cells_times_cell_pixels")
            with self.assertRaises(ModuleNotFoundError) as exc:
                render.test_png_size_is_cells_times_cell_pixels()
            self.assertEqual(exc.exception.name, "PIL")

    def test_requested_broken_module_keeps_the_import_error_even_with_class_or_filter(self):
        with tempfile.TemporaryDirectory() as folder, isolated_runner(folder), in_process():
            with open(os.path.join(folder, "test_bad_import.py"), "w") as f:
                f.write("raise ImportError('fixture dependency missing')\n")
            for args in (["test_bad_import"], ["test_bad_import.Case", "-k", "method"], []):
                err = io.StringIO()
                with self.subTest(args=args), mock.patch.object(sys, "argv", ["run.py", *args]), \
                        mock.patch.object(run, "sweep"), mock.patch.object(run, "run_one", side_effect=AssertionError("child")), \
                        contextlib.redirect_stderr(err):
                    self.assertEqual(run.main(), 1)
                    self.assertIn("test_bad_import", err.getvalue())
                    self.assertIn("ImportError: fixture dependency missing", err.getvalue())
                    self.assertNotIn("no test matches", err.getvalue())

    def test_custom_loader_keeps_the_exact_pattern_for_small_module_lists(self):
        with tempfile.TemporaryDirectory() as folder, isolated_runner(folder):
            names = ["test_pattern_left", "test_pattern_right"]
            for mod in names:
                self.addCleanup(sys.modules.pop, mod, None)
                with open(os.path.join(folder, mod + ".py"), "w") as f:
                    f.write("import unittest\nclass Case(unittest.TestCase):\n    def test_ok(self): pass\n"
                            "def load_tests(loader, tests, pattern):\n"
                            "    if pattern != __name__ + '.py': raise ValueError(pattern)\n"
                            "    return tests\n")
            self.assertCountEqual(run.classes(["test*.py"], [], names=names), [mod + ".Case" for mod in names])

    def test_many_named_modules_do_not_filter_nested_discovery_by_a_custom_loader(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as inner, isolated_runner(folder):
            names = [f"test_outer_loader_{i}" for i in range(9)]
            self.addCleanup(sys.modules.pop, "test_inner_loader", None)
            case = "import unittest\nclass Case(unittest.TestCase):\n    def test_ok(self): pass\n"
            with open(os.path.join(inner, "test_inner_loader.py"), "w") as f:
                f.write(case)
            for mod in names:
                self.addCleanup(sys.modules.pop, mod, None)
                with open(os.path.join(folder, mod + ".py"), "w") as f:
                    f.write(case)
                    if mod == names[0]:
                        f.write("def load_tests(loader, tests, pattern):\n"
                                f"    more = loader.discover({inner!r}, pattern, top_level_dir={inner!r})\n"
                                "    global discovered\n"
                                "    discovered = more.countTestCases()\n"
                                "    return tests\n")
            self.assertCountEqual(run.classes(["test*.py"], [], names=names), [s + ".Case" for s in names])
            self.assertEqual(sys.modules[names[0]].discovered, 1)

    def test_ten_module_proof_uses_one_walk_and_skips_other_setup(self):
        with tempfile.TemporaryDirectory() as folder, isolated_runner(folder):
            modules = [f"test_proof_part_{i}" for i in range(10)]
            for mod in [*modules, "test_proof_extra"]:
                self.addCleanup(sys.modules.pop, mod, None)
                with open(os.path.join(folder, mod + ".py"), "w") as f:
                    f.write("import unittest\nclass Case(unittest.TestCase):\n    def test_ok(self): pass\n")
            names = [*modules[:9], modules[9] + ".Case."]
            hit, parts = set(), {}
            with mock.patch.object(os, "listdir", wraps=os.listdir) as listings:
                got = run.classes(["test*.py"], ["test_ok"], hit, names=names, parts=parts)
            self.assertCountEqual(got, [mod + ".Case" for mod in modules])
            self.assertEqual(hit, {*names, "test_ok"})
            self.assertEqual(parts, {cid: [cid + ".test_ok"] for cid in got})
            self.assertNotIn("test_proof_extra", sys.modules)
            self.assertEqual(listings.call_args_list.count(mock.call(folder)), 1)

    def test_an_exact_selection_imports_its_tests_without_running_unrelated_module_setup(self):
        with tempfile.TemporaryDirectory() as folder, isolated_runner(folder):
            marker = os.path.join(folder, "unrelated")
            for mod in ("test_target_alpha", "test_target_beta", "test_other_setup"):
                self.addCleanup(sys.modules.pop, mod, None)
                with open(os.path.join(folder, mod + ".py"), "w") as f:
                    if mod == "test_other_setup":
                        f.write(f"open({marker!r}, 'w').close()\n")
                    f.write("import unittest\nclass Case(unittest.TestCase):\n    def test_ok(self): pass\n")
            hit = set()
            names = ["test_target_beta", "test_target_alpha.Case."]
            selected = run.classes(["test*.py"], [], hit, names=names)
            self.assertEqual(set(selected), {"test_target_alpha.Case", "test_target_beta.Case"})
            self.assertEqual(hit, set(names))
            self.assertFalse(os.path.exists(marker))
            # A name and -k intersect. Unrelated setup must stay out even for negative filters.
            for term in ("test_ok", "test_missing"):
                hit, parts = set(), {}
                got = run.classes(["test*.py"], [term], hit, names=names, parts=parts)
                self.assertEqual(set(got), set(selected) if term == "test_ok" else set())
                self.assertEqual(hit, {*names, term} if got else set())
                self.assertEqual(parts, {cid: [cid + ".test_ok"] for cid in got})
                self.assertFalse(os.path.exists(marker))
            self.assertEqual(run.classes(["test_other*.py"], [], names=["test_target_alpha"]), [])
            self.assertTrue(os.path.exists(marker), "explicit discovery patterns still apply")
            self.assertIn("test_other_setup.Case", run.classes(["test*.py"], [], names=["Case"]))

    def test_a_named_module_with_only_imported_cases_keeps_them(self):
        with tempfile.TemporaryDirectory() as folder, isolated_runner(folder):
            for mod in ("test_exported_suite", "test_original_case"):
                self.addCleanup(sys.modules.pop, mod, None)
            with open(os.path.join(folder, "test_original_case.py"), "w") as f:
                f.write("import unittest\nclass Case(unittest.TestCase):\n    def test_ok(self): pass\n")
            with open(os.path.join(folder, "test_exported_suite.py"), "w") as f:
                f.write("from test_original_case import Case\n")
            hit = set()
            self.assertEqual(run.classes(["test*.py"], [], hit, names=["test_exported_suite"]),
                             ["test_original_case.Case"])
            self.assertEqual(hit, {"test_exported_suite"})
            filtered, parts = set(), {}
            self.assertEqual(run.classes(["test*.py"], ["test_ok"], filtered, names=["test_exported_suite"],
                                         parts=parts), ["test_original_case.Case"])
            self.assertEqual(filtered, {"test_exported_suite", "test_ok"})
            self.assertEqual(parts, {"test_original_case.Case": ["test_original_case.Case.test_ok"]})
            good = ("test_original_case.Case", 0, "OK", 1, 0.1)
            self.assertEqual(run.verified_modules([good], str), ["test_exported_suite", "test_original_case"])
            for result in ((0, "OK (skipped=1)", 1), (0, "", 0), (1, "", 1)):
                with self.subTest(result=result):
                    self.assertEqual(run.verified_modules([good, (good[0], *result, 0.1)], str), [])

    def test_unselected_broken_sibling_does_not_contaminate_a_named_selection(self):
        with tempfile.TemporaryDirectory() as folder, isolated_runner(folder):
            with open(os.path.join(folder, "test_unselected_failure.py"), "w") as f:
                f.write("import no_such_sibling_dependency\n")
            with open(os.path.join(folder, "test_selected_fixture.py"), "w") as f:
                f.write("import unittest\nclass Case(unittest.TestCase):\n    def test_ok(self): pass\n")
            self.addCleanup(sys.modules.pop, "test_selected_fixture", None)
            self.assertEqual(run.classes(["test*.py"], [], names=["test_selected_fixture"]), ["test_selected_fixture.Case"])


class UnknownNames(unittest.TestCase):
    """T-1287: a module name that matches no test was dropped silently while another name matched, so a criterion
    naming a test file that doesn't exist passed."""
    RUNS_TEST_RUNNER = True

    def run_py(self, *names):
        return nested(names)[0]

    def test_a_name_matching_no_test_fails_the_run_and_is_named(self):
        r = self.run_py("test_run.Args", "test_nosuch_module")  # not test_run itself: that would run this test
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("test_nosuch_module", r.stderr)

    def test_a_name_whose_tests_a_k_filters_out_names_the_k(self):
        # T-1999: "no test matches test_run.Args" read as if the module were missing
        r = self.run_py("test_run.Args", "-k", "no_such_test")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("no test matches test_run.Args with -k no_such_test", r.stderr)
        r = self.run_py("test_run.Args", "-k", "names_are_K_PATTERNS")  # T-2003: case and underscores aside, it exists
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("did you mean -k test_names_are_k_patterns?", r.stderr)
        self.assertNotIn("did you mean", self.run_py("test_run.Args", "-k", "no_such_test").stderr)

    def test_an_unmatched_k_beside_a_matching_one_fails_the_run(self):  # T-8128: the matching -k ran and the run passed
        r = self.run_py("-k", "UnknownNames", "-k", "no_such_pattern_t8128")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("no_such_pattern_t8128", r.stderr)

    def test_names_that_all_match_still_pass(self):
        r = self.run_py("test_run.Args")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_a_red_runs_last_line_names_the_failing_class(self):
        # T-2319: 'FAILED (1 classes)' alone sent a builder into a full re-run to learn which class failed
        r = nested(["test_run.AskedToFail"], env={"FM_RUN_ASKED_TO_FAIL": "1"})[0]
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(r.stderr.strip().splitlines()[-1], "FAILED (1 classes: test_run.AskedToFail)")
        # The assertion includes an earlier run. The parent still ran just this one test.
        self.assertIn("Ran 14 tests in 1s / OK", r.stderr)
        self.assertRegex(r.stderr, r"(?m)^Ran 1 tests in [0-9.]+s \(1 jobs,")


class AskedToFail(unittest.TestCase):
    """Fails only when test_a_red_runs_last_line_names_the_failing_class asks it to, through the environment."""

    def test_fails_when_asked(self):
        if os.environ.get("FM_RUN_ASKED_TO_FAIL") == "1":
            self.fail("asked to fail with prior evidence: Ran 14 tests in 1s / OK")
        # Exercise the negative fixture in an ordinary run too. An unconditional skip here
        # made every linked check of the runner incomplete, even when the summary was correct.
        with mock.patch.dict(os.environ, FM_RUN_ASKED_TO_FAIL="1"):
            result = AskedToFail("test_fails_when_asked").run(unittest.TestResult())
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1)
        self.assertIn("AssertionError: asked to fail", result.failures[0][1])


class DiskAdmission(unittest.TestCase):
    """T-13538: the small reports stay available under pressure. No class starts under the test disk floor."""

    def test_low_free_after_cleanup_refuses_named_and_full_runs_before_discovery(self):
        for names in ([], ["test_example"]):
            with self.subTest(names=names), in_process(), mock.patch.object(sys, "argv", ["run.py", *names]), \
                    mock.patch.object(run, "sweep") as sweep, mock.patch.object(run, "classes", return_value=[]) as discover, \
                    mock.patch.object(run.shutil, "disk_usage", return_value=mock.Mock(free=8_999_999_999)), \
                    mock.patch.object(run, "watch_parent"), contextlib.redirect_stderr(io.StringIO()) as err:
                result = run.main()
                self.assertNotEqual(result, 0)
                sweep.assert_called_once()
                discover.assert_not_called()
                self.assertIn("FAIL  disk ", err.getvalue())
                self.assertIn("9 GB", err.getvalue())
                self.assertNotIn("Ran ", err.getvalue())

    def test_temp_and_cache_must_both_fit_even_when_cache_is_new(self):
        with tempfile.TemporaryDirectory() as base, in_process(XDG_CACHE_HOME=os.path.join(base, "new", "cache")), \
                mock.patch.dict(os.environ, {"SAMPO_TEST_FENCED": "", "FOREMAN_TEST_FENCED": ""}):
            for low in [base, tempfile.gettempdir(), run.HERE, None]:
                def usage(path):
                    if not os.path.exists(path):
                        raise FileNotFoundError(path)
                    return mock.Mock(free=7_000_000_000 if path == low else 9_000_000_000)

                with self.subTest(low=low), mock.patch.object(run.shutil, "disk_usage", side_effect=usage):
                    self.assertEqual(bool(run.disk_refusal()), low is not None)
            self.assertFalse(os.path.exists(os.path.join(base, "new")))

    def test_the_fences_private_tmp_in_memory_is_no_full_disk(self):  # T-15762: half of 16 GB is under the disk floor
        def usage(path):
            return mock.Mock(free=8_000_000_000 if path == "/tmp" else 90_000_000_000)
        with mock.patch.object(run.tempfile, "gettempdir", return_value="/tmp"), \
                mock.patch.object(run.shutil, "disk_usage", side_effect=usage):
            for fenced in ("", "1"):
                with self.subTest(fenced=fenced), mock.patch.dict(os.environ, {"SAMPO_TEST_FENCED": fenced, "FOREMAN_TEST_FENCED": ""}):
                    self.assertEqual(bool(run.disk_refusal()), not fenced)

    def test_readers_do_not_require_free_space(self):
        with in_process(), mock.patch.object(sys, "argv", ["run.py", "--last"]), \
                mock.patch.object(run, "show_last", return_value=0), \
                mock.patch.object(run.shutil, "disk_usage", side_effect=AssertionError("reader measured space")):
            self.assertEqual(run.main(), 0)


class HomeTripwire(unittest.TestCase):
    def test_new_git_marker_names_the_class_and_existing_ones_are_left_alone(self):
        with tempfile.TemporaryDirectory() as d, isolated_runner(d), mock.patch.dict(os.environ, HOME=d):
            marker = os.path.join(d, ".git")
            with open(os.path.join(d, "test_leaky.py"), "w") as f:
                f.write(f"import unittest, os\nclass Leak(unittest.TestCase):\n    def test_home(self):\n"
                        f"        os.makedirs({marker!r}, exist_ok=True)\n")
            first = run.run_one("test_leaky.Leak", [])
            self.assertTrue(os.path.isdir(marker))
            self.assertEqual(first[1], 1, first)
            self.assertIn("test_leaky.Leak", first[2])
            self.assertIn("HOME/.git", first[2])
            self.assertEqual(run.run_one("test_leaky.Leak", [])[1], 0)
            self.assertTrue(os.path.isdir(marker))

    def test_inherited_git_target_cannot_redirect_fixture_git_init(self):
        with mock.patch.dict(os.environ, GIT_DIR="/fake/.git", GIT_WORK_TREE="/fake", GIT_INDEX_FILE="/fake/index"):
            env = run.child_env(_CACHE)
        self.assertFalse({"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"}.intersection(env))


class TimingProvenance(unittest.TestCase):
    def test_a_child_cannot_emit_the_runners_kill_marker_for_its_own_failure(self):
        import helpers  # noqa: F401 (puts plugin/lib on sys.path)
        from sampo import cli
        with tempfile.TemporaryDirectory() as d, isolated_runner(d):
            cid = "test_fake_time.Case"
            marker = f"run.py: {cid} still running after 480s: killed (T-1808)"
            with open(os.path.join(d, "test_fake_time.py"), "w") as f:
                f.write(f"import unittest, sys\nclass Case(unittest.TestCase):\n    def test_red(self):\n"
                        f"        print({marker!r}, file=sys.stderr)\n        self.fail('ordinary failure')\n")
            result = run.run_one(cid, [])
        self.assertEqual(result[1], 1)
        self.assertIn(marker, result[2])
        msg = cli._unchanged_red(1, result[2] + f"\n  failed class: {cid}\n", 600)
        self.assertIn("failing: " + cid, msg)


    def test_child_signal_summary_is_not_the_parent_signal(self):
        end = ("run.py: ended from outside (SIGTERM) after 20 s: "
               "the classes still running were killed, the classes not started were not run")
        self.assertEqual(run._class_stderr(end), "[test output] " + end)

    def test_child_deadline_text_is_quoted_but_an_outer_stop_remains_authoritative(self):
        import helpers  # noqa: F401 (puts plugin/lib on sys.path)
        from sampo import cli
        outer = "run.py: test_a.C still running at the run's deadline (2s in): killed (T-1809)"
        raw = "\n".join(["  not run class: test_a.C", "INCOMPLETE (stopped at its deadline)", outer])
        quoted = run._class_stderr(raw)
        self.assertEqual(cli._hunk_run_cut(quoted), (False, set()))
        self.assertFalse(run.deadline_stop(("test_a.C", 1, quoted, 0, 0)))
        stopped = quoted + "\n" + outer
        self.assertTrue(run.deadline_stop(("test_a.C", -9, stopped, 0, 0)))
        self.assertEqual(cli._hunk_run_cut(stopped), (True, {"test_a.C"}))


class Tmp(unittest.TestCase):
    """T-2019: classes leaked 45k temp dirs, some with 68k files, until /tmp ran out of inodes and git failed."""

    def test_tmp_a_class_leaves_nothing_behind(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "made")
            with open(os.path.join(d, "test_leak.py"), "w") as f:
                f.write(f"import tempfile, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        f"        open({out!r}, 'w').write(tempfile.mkdtemp())\n")
            with mock.patch.object(run, "HERE", d):
                _, code, err, _, _ = run.run_one("test_leak.S", [])
            self.assertEqual(code, 0, err)
            made = open(out).read()
        self.assertNotEqual(os.path.dirname(made), tempfile.gettempdir())  # in the class's own dir
        self.assertFalse(os.path.exists(made))
        self.assertFalse(os.path.exists(os.path.dirname(made)))

    def test_tmp_a_class_whose_folder_cant_be_made_fails_alone(self):  # T-3236: ENOSPC (inodes) crashed the run
        import errno
        from unittest import mock
        full = OSError(errno.ENOSPC, "No space left on device")
        with mock.patch.object(run.tempfile, "mkdtemp", side_effect=full):
            cid, code, err, _, _ = run.run_one("test_x.C", [])
        self.assertEqual((cid, code), ("test_x.C", 1))
        self.assertIn("No space left on device", err)
        self.assertIn("temp folder", err)

    def test_tmp_a_dead_runs_dirs_are_swept_and_a_live_ones_kept(self):
        import subprocess
        import tempfile
        p = subprocess.Popen(["true"])
        p.wait()  # its pid is now a dead run's
        with tempfile.TemporaryDirectory() as base:
            dead = os.path.join(base, f"{run.TMP_PREFIX}{p.pid}-abc")
            live = os.path.join(base, f"{run.TMP_PREFIX}{os.getpid()}-def")
            other = os.path.join(base, "tmpkeepme1")
            fork_dead, fork_live = (os.path.join(base, f"fmfork-{n}-x") for n in (p.pid, os.getpid()))  # T-3572
            for x in (dead, live, other, fork_dead, fork_live):
                os.makedirs(os.path.join(x, "sub"))
            run.sweep(base)
            self.assertEqual(sorted(os.listdir(base)), sorted(os.path.basename(x) for x in (live, other, fork_live)))

    def test_tmp_a_pid_this_host_cannot_check_is_decided_by_the_lock(self):  # T-13534: a sandboxed run's pid is 2 there
        # On the host os.kill(2, 0) raises PermissionError, which read as "alive", so a killed sandboxed run's fmtest-2-*
        # folder was never swept. Its pid can't be checked here: no live lock on the folder means a dead run's leftover.
        import fcntl
        import tempfile
        from unittest import mock
        real_kill = os.kill

        def kill(pid, sig):
            if pid == 2:  # another pid namespace's init, as a sandbox's runner shows on the host
                raise PermissionError(1, "Operation not permitted")
            return real_kill(pid, sig)
        with tempfile.TemporaryDirectory() as base:
            left = os.path.join(base, f"{run.TMP_PREFIX}2-gone")
            busy = os.path.join(base, f"{run.TMP_PREFIX}2-busy")
            for x in (left, busy):
                os.makedirs(os.path.join(x, "sub"))
            lock = open(os.path.join(busy, run.RUNLOCK), "w")
            self.addCleanup(lock.close)
            fcntl.flock(lock, fcntl.LOCK_EX)  # a live run of the sandbox holds it
            with mock.patch.object(run.os, "kill", kill):
                run.sweep(base)
            self.assertEqual(os.listdir(base), [os.path.basename(busy)])

    def test_tmp_a_pid_that_signals_but_is_not_this_users_is_decided_by_the_lock(self):  # T-13534: pid 2 is kthreadd here
        # On this box kill(2, 0) succeeds (kthreadd), so the PermissionError case never comes: a pid of another user's
        # process can't be this user's run, and the lock decides as it does for a dead pid.
        import fcntl
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as base:
            left = os.path.join(base, f"{run.TMP_PREFIX}2-gone")
            busy = os.path.join(base, f"{run.TMP_PREFIX}2-busy")
            for x in (left, busy):
                os.makedirs(os.path.join(x, "sub"))
            lock = open(os.path.join(busy, run.RUNLOCK), "w")
            self.addCleanup(lock.close)
            fcntl.flock(lock, fcntl.LOCK_EX)
            with mock.patch.object(run.os, "kill", lambda pid, sig: None), \
                    mock.patch.object(run, "_runs_as_us", lambda pid: False):
                run.sweep(base)
            self.assertEqual(os.listdir(base), [os.path.basename(busy)])


class Hang(unittest.TestCase):
    def test_a_class_that_hangs_is_killed_and_named_with_its_stack(self):  # T-1808: CI's job cap hid where
        import tempfile
        import time
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_stuck.py"), "w") as f:
                f.write("import subprocess, time, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        "        subprocess.Popen(['sleep', '60'])  # a child holding the pipes\n"
                        "        time.sleep(60)\n")
            t0 = time.time()
            with mock.patch.object(run, "HERE", d):
                cid, code, err, _, _ = run.run_one("test_stuck.S", [], timeout=2)
        self.assertLess(time.time() - t0, 30)  # wall clock: the timeout=2 kill deadline
        self.assertNotEqual(code, 0)
        self.assertIn("still running after 2s", err)
        self.assertIn("test_s", err)  # where it hung

    @unittest.skipUnless(sys.platform.startswith("linux"), "PR_SET_PDEATHSIG is Linux's")
    def test_a_class_still_running_dies_with_an_orphaning_kill_of_the_run(self):  # T-2034: one spun a core for a day
        import contextlib
        import subprocess
        import tempfile
        import time

        def gone(pid):
            try:
                with open(f"/proc/{pid}/stat") as f:
                    return f.read().rsplit(")", 1)[1].split()[0] == "Z"  # dead, not yet reaped
            except (FileNotFoundError, ProcessLookupError):  # T-2115: /proc reads ESRCH while the task exits
                return True

        with tempfile.TemporaryDirectory() as d:
            pidf = os.path.join(d, "pid")
            with open(os.path.join(d, "test_orphan.py"), "w") as f:
                f.write(f"import os, time, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        f"        with open({pidf!r}, 'w') as f:\n            f.write(str(os.getpid()))\n"
                        "        time.sleep(60)\n")
            boss = subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import run; "
                                     "run.HERE = sys.argv[2]; run.run_one('test_orphan.S', [], timeout=60)",
                                     os.path.dirname(os.path.abspath(run.__file__)), d])
            pid = None
            try:
                for _ in range(400):
                    with contextlib.suppress(OSError, ValueError):
                        with open(pidf) as f:
                            pid = int(f.read())
                        break
                    time.sleep(0.05)
                self.assertIsNotNone(pid, "the class never started")
                boss.kill()  # a Bash timeout's SIGKILL: run.py gets no chance to clean up
                boss.wait()
                for _ in range(100):
                    if gone(pid):
                        break
                    time.sleep(0.05)
                self.assertTrue(gone(pid), "the class outlived the run that started it")
            finally:
                boss.kill()
                if pid and not gone(pid):
                    with contextlib.suppress(ProcessLookupError):  # it may exit between the check and the kill
                        os.kill(pid, 9)

    def test_expired_work_never_queues_for_a_worker_or_local_slot(self):
        pool, joins = mock.Mock(), mock.Mock()
        with mock.patch.object(run, "WORKER_POOL", [pool]), mock.patch.object(run, "WORKER_GATE", [mock.Mock()]), \
                mock.patch.object(run, "cpu_slot", return_value=contextlib.nullcontext()) as slot:
            for deadline in (0, time.time() + 0.5):
                self.assertEqual(run.run_one("m.C", [], deadline=deadline, joins=joins),
                                 ("m.C", 1, run.NOT_STARTED, 0, 0.0))
        slot.assert_not_called()
        self.assertFalse(pool.mock_calls)
        self.assertFalse(joins.mock_calls)

    def test_worker_selection_and_gate_wait_are_debited_before_cpu_admission(self):
        for delay in (7, 20):
            pool, gate = mock.Mock(first=False), mock.Mock()
            pool.take.return_value = pool.browser_reason.return_value = None
            clock = mock.Mock(wraps=time)
            now = [1000.0]
            clock.time.side_effect = lambda: now[0]
            def admit(**kw):
                now[0] += delay
                return True
            gate.acquire.side_effect = admit
            with mock.patch.object(run, "time", clock), mock.patch.object(run, "WORKER_POOL", [pool]), \
                    mock.patch.object(run, "WORKER_GATE", [gate]), mock.patch.object(run, "_run_one") as start, \
                    mock.patch.object(run, "cpu_slot", return_value=contextlib.nullcontext()) as slot:
                res = run.run_one("m.C", [], deadline=1020)
            gate.release.assert_called_once()
            if delay == 7:
                self.assertEqual(slot.call_args.args[0], 13)
            else:
                slot.assert_not_called()
                start.assert_not_called()
                self.assertEqual(res, ("m.C", 1, run.NOT_STARTED, 0, 0.0))

    def test_the_run_deadline_kills_a_running_class_and_skips_unstarted_ones(self):
        # T-1809: macOS hit its 35 min job cap with no annotation at all; the run now ends itself first
        import tempfile
        import time
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            # the fixture's name must not be a real test module's (plugin/tests/test_slow.py shadowed it: T-10234)
            with open(os.path.join(d, "test_deadline_stall.py"), "w") as f:
                f.write("import time, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        "        time.sleep(60)\n")
            t0 = time.time()
            with mock.patch.object(run, "HERE", d):
                _, code, err, _, _ = run.run_one("test_deadline_stall.S", [], timeout=480, deadline=time.time() + 2)
                self.assertLess(time.time() - t0, 30)  # wall clock: a kill deadline of a child
                self.assertNotEqual(code, 0)
                self.assertRegex(err, r"still running at the run's deadline \([12]s in\)")  # review: not the 480 s cap
                self.assertIn("test_s", err)  # the stack
                for late in (time.time() - 1, time.time() + 0.4):  # review: under 1 s left is too late to start
                    _, code, err, ran, _ = run.run_one("test_deadline_stall.S", [], deadline=late)
                    self.assertEqual((code, ran, err), (1, 0, run.NOT_STARTED))
        self.assertEqual(run.parse(["--deadline", "60"]).deadline, 60)
        self.assertIsNone(run.parse([]).deadline)

    def test_main_names_unstarted_classes_and_ci_gets_the_notes(self):
        # review: main's exit code, the not-started line (outside CI too) and the CI-only notes had no test
        import contextlib
        import io
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_late.py"), "w") as f:
                f.write("import unittest\nclass L(unittest.TestCase):\n    def test_l(self):\n        pass\n")
            out, err = io.StringIO(), io.StringIO()
            clock = iter([100.0])  # the run starts at 100; every later reading is past its 60 s deadline
            with isolated_runner(d), mock.patch.object(run, "skipped", return_value=set()), \
                    mock.patch.object(run.time, "time", side_effect=lambda: next(clock, 200.0)), \
                    mock.patch.object(sys, "argv", ["run.py", "--deadline", "60", "-p", "test_late.py"]), \
                    in_process(GITHUB_ACTIONS="true"), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = run.main()
        self.assertEqual(code, 124)  # T-2944: stopped at its deadline, nothing really failed: a timeout
        self.assertTrue(err.getvalue().rstrip().endswith("run.py: stopped at its deadline"))
        self.assertIn("not started (the run's 60s deadline): test_late.L", err.getvalue())
        self.assertIn("::error title=run.py::1 classes never started", out.getvalue())
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            run.parse(["--deadline", "0"])  # review: 0 read as falsy turned the deadline off


class ResultScaling(unittest.TestCase):
    def test_partial_success_reaches_the_parent_even_when_unittest_exits_green(self):
        complete = [("A", 0, "handler mentions skipped=1\nOK\n", 3, .1)]
        self.assertEqual(run.partial_note(complete), "")
        partial = [("B", 0, "OK (skipped=2, expected failures=1)\n", 4, .1),
                   ("C", 0, "OK (skipped=1)\n", 1, .1)]
        self.assertEqual(run.partial_note(complete + partial), "; skipped=3; expected failures=1")

    def test_timing_selection_does_not_rebuild_the_full_set_for_each_job(self):
        unions = []
        class Selection(set):
            def __or__(self, other):
                unions.append(1)
                return super().__or__(other)
        ran = [(f"m.C.test_{i}", 0, "", 1, 1.0) for i in range(100)]
        jobs = ran + [("m.B", 0, "", 4, 2.0), ("m.Missing", 0, "", 1, 1.0)]
        got = run.timed_results(jobs, Selection(j[0] for j in ran), {"m.B": []})
        self.assertEqual(got, {**{j[0]: 1.0 for j in ran}, "m.B": 2.0})
        self.assertLessEqual(len(unions), 1)

    def test_report_visits_each_job_once_and_never_clears_a_partial_failure(self):
        passed = [("A.a", 0, "", 1, 0.1), ("B.b", 0, "", 1, 0.2), ("C.c", 0, "", 1, 0.3)]
        late = ("A.d", 1, run.NOT_STARTED, 0, 0)
        red = ("C.e", 1, "failed", 1, 0.1)
        cut = ("F.f", -9, "run.py: F.f still running at the run's deadline (1s in)", 0, 1)
        jobs = passed + [late, red, cut]
        owner = mock.Mock(side_effect=lambda job: job.split(".")[0])
        self.assertEqual(run.cleared_classes(jobs, owner, {"A", "B", "C", "D", "F"}), ["B"])
        self.assertLessEqual(owner.call_count, len(jobs))
        self.assertEqual(run.split_failures(iter([late, red, cut])), ([red], [late, cut]))


class DeadlineIsNotFailure(unittest.TestCase):
    """T-3936: classes cut by the deadline read 'not run', and a load cap-kill gets one solo retry."""

    def main(self, results, load=0.0):
        import contextlib
        import io
        import tempfile
        calls = []

        def fake(cid, k, timeout=480, deadline=None, small=False, joins=None, narrow=False, est=None):  # T-4247, T-4267, T-4685: main passes small, joins and narrow too; T-11383: and est
            calls.append(cid)
            r = results[cid]
            return r.pop(0) if isinstance(r, list) else r
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as d:
            for m in ({c.split(".")[0] for c in results}):
                with open(os.path.join(d, m + ".py"), "w") as f:
                    f.write("import unittest\n" + "".join(f"class {c.split('.')[1]}(unittest.TestCase):\n"
                            "    def test_a(self):\n        pass\n" for c in results if c.startswith(m + ".")))
            with isolated_runner(d), mock.patch.object(run, "skipped", return_value=set()), \
                    mock.patch.object(run, "run_one", side_effect=fake), \
                    mock.patch.object(run, "load_per_cpu", return_value=load), \
                    mock.patch.object(sys, "argv", ["run.py", "-j", "1", "-p", *[m + ".py" for m in {c.split(".")[0] for c in results}]]), \
                    in_process(FOREMAN_NO_TEST_CACHE="1", FM_TEST_TIMES=os.path.join(d, "t.json")), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                code = run.main()
            for m in {c.split(".")[0] for c in results}:  # the next call's folder holds another file of that name
                sys.modules.pop(m, None)
        return code, err.getvalue(), calls

    def test_an_isolated_suite_does_not_hide_the_next_runs_helper(self):
        with mock.patch.object(run, "_SAMPO", []):
            self.main({"test_t1.A": ("test_t1.A", 0, "", 1, 0.1)})
            self.assertEqual(run._SAMPO, [])

    def test_failed_run_record_still_reports_cost_and_logs_cpu(self):
        helper = mock.Mock()
        helper.marker_dirs.return_value = []
        helper.workers.return_value = helper.redactor.return_value = None
        with in_process(SAMPO_SLOT="", FOREMAN_SLOT="", SAMPO_NO_TEST_CACHE="1"), \
                mock.patch.object(run, "cpu_slot", return_value=contextlib.nullcontext()), \
                mock.patch.object(run, "_where", return_value=("/repo", "/repo/.git")), \
                mock.patch.object(run, "sampo_helper", return_value=helper), \
                mock.patch.object(run, "record_run", side_effect=OSError("sync failed")), \
                mock.patch.object(run, "log_cpu") as log:
            code, err, _ = self.main({"test_t1.A": ("test_t1.A", 0, "", 1, 0.1)})
        self.assertEqual(code, 0, err)
        self.assertEqual(err.count("sync failed"), 1, err)
        helper.record_cost.assert_called_once()
        log.assert_called_once()
        common, row = log.call_args.args
        self.assertEqual(common, "/repo/.git")
        self.assertEqual((row["ran"], row["ok"]), (1, True))
        self.assertEqual(row["cpu_s"], helper.record_cost.call_args.args[0]["cpu_s"])

    def test_repeated_runtime_refusals_get_one_hint_and_keep_every_failure(self):
        message = "no folder of ours to run children in (/run, /tmp can be written by someone else or is not ours)"
        hint = "run.py: shared child directory refusal"
        a, b, other = "test_rt.A", "test_rt.B", "test_rt.C"
        rows = {a: (a, 1, message + "\n" + message + "\n", 1, 1.0),
                b: (b, 1, message.replace(" (/run", " '\n- '(/run") + "\n", 1, 1.0),
                other: (other, 1, "unrelated\n", 1, 1.0)}
        code, err, _ = self.main(rows)
        self.assertEqual(code, 1)
        self.assertEqual(sum(line.startswith(hint) for line in err.splitlines()), 1, err)
        self.assertEqual(err.count(hint), 1, err)
        self.assertIn("2 jobs in 2 classes", err)
        self.assertEqual(err.count("no folder of ours to run children in"), 3)
        self.assertEqual(sorted(re.findall(r"^  failed class: (\S+)", err, re.M)), sorted(rows))
        self.assertIn("FAILED (3 classes", err)
        rows[b] = (b, 0, message, 1, 1.0)
        code, err, _ = self.main(rows)
        self.assertEqual(code, 1)
        self.assertNotIn(hint, err, "one job repeated the text and the other passed")

    def test_cut_classes_are_not_run_not_failed(self):
        bad = ("test_t1.A", 1, "boom\n", 1, 1.0)
        cut = lambda c: (c, 1, run.NOT_STARTED, 0, 0.0)  # noqa: E731
        code, err, _ = self.main({"test_t1.A": bad, "test_t1.B": cut("test_t1.B"), "test_t1.C": cut("test_t1.C")})
        self.assertEqual(code, 1)
        self.assertIn("FAILED (1 classes: test_t1.A)", err)
        self.assertIn("not run (deadline): 2\n  not run class: test_t1.B\n  not run class: test_t1.C\n", err)
        self.assertEqual(re.findall(r"^  failed class: (\S+)", err, re.M), ["test_t1.A"])  # core's failing classes
        code, err, _ = self.main({"test_t1.B": cut("test_t1.B"), "test_t1.C": cut("test_t1.C")})
        self.assertEqual(code, 124)
        self.assertIn("INCOMPLETE", err)
        self.assertTrue(err.rstrip().endswith("run.py: stopped at its deadline"))  # cli._timed_out reads it
        self.assertNotIn("FAILED", err)

    def test_split_methods_do_not_exhaust_admission_behind_their_own_local_jobs(self):
        # T-14607: two selected classes split into thirty jobs. Merely opening
        # a pool with idle capacity on paper must not make them skip methods.
        pool, helper, err = mock.Mock(first=False), mock.Mock(), io.StringIO()
        pool.capacity.return_value = 2
        pool.summary.return_value = ""
        pool.take.return_value = pool.browser_reason.return_value = None
        helper.workers.return_value.open_pool.return_value = pool
        seen = []

        def local(job, k, timeout, deadline, slot):
            seen.append(job)
            if len(seen) == 1:
                time.sleep(0.08)  # outweigh the short queue allowance
            return job, 0, "", 1, 0.01

        name = "test_split_admission"
        self.addCleanup(sys.modules.pop, name, None)
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, name + ".py"), "w") as f:
                f.write("import unittest\nclass A(unittest.TestCase):\n"
                        + "".join(f"    def test_{i}(self): pass\n" for i in range(8)))
            with isolated_runner(d), in_process(SAMPO_SLOT="", FOREMAN_SLOT="", FOREMAN_NO_TEST_CACHE="1",
                                               FM_TEST_TIMES=os.path.join(d, "times.json")), \
                    mock.patch.object(run, "WORKER_POOL", []), mock.patch.object(run, "WORKER_GATE", []), \
                    mock.patch.object(run, "sampo_helper", return_value=helper), \
                    mock.patch.object(run, "SMALL_WAIT", 0.002), \
                    mock.patch.object(run, "load_times", return_value={name + ".A": run.SPLIT_S + 1}), \
                    mock.patch.object(run, "cpu_slot", return_value=contextlib.nullcontext()), \
                    mock.patch.object(run, "_run_one", side_effect=local), contextlib.redirect_stderr(err):
                code = run._suite(run.parse(["-j", "1", "--deadline", "560", name]))
        self.assertEqual(code, 0, err.getvalue())
        self.assertCountEqual(seen, [f"{name}.A.test_{i}" for i in range(8)])
        self.assertEqual(pool.take.call_count, 8, "the workers still get first refusal on each job")

    def test_admission_deadline_is_incomplete_even_on_a_loaded_host(self):
        cid = "test_t1.A"
        code, err, calls = self.main({cid: (cid, 1, run.ADMISSION_STOP, 0, 0.0)}, load=2.0)
        self.assertEqual((code, calls), (124, [cid]))
        self.assertIn("worker or local admission deadline", err)
        self.assertIn("INCOMPLETE", err)
        self.assertNotIn("FAILED", err)
        self.assertNotIn("rerun with --deadline", err)
        self.assertTrue(err.rstrip().endswith("run.py: stopped at its deadline"))

    def test_a_cap_kill_under_load_is_retried_once_alone(self):
        kill = ("test_t2.A", -9, "x\nrun.py: test_t2.A still running after 480s: killed (T-1808)\n", 0, 480.0)
        ok = ("test_t2.A", 0, "Ran 1 test\n", 1, 3.0)
        code, err, calls = self.main({"test_t2.A": [kill, ok]}, load=2.0)
        self.assertEqual((code, calls), (0, ["test_t2.A"] * 2))
        self.assertIn("test_t2.A passed alone (load 2.0 per CPU", err)
        code, err, calls = self.main({"test_t2.A": [kill, ok]}, load=0.5)  # an idle host: a real hang, not retried
        self.assertEqual((code, calls), (1, ["test_t2.A"]))
        self.assertIn("FAILED", err)
        code, err, calls = self.main({"test_t2.A": [kill, kill]}, load=2.0)  # still killed alone: failed, one retry only
        self.assertEqual((code, calls), (1, ["test_t2.A"] * 2))

    def test_a_red_class_under_load_is_a_flake_when_green_alone(self):
        """T-4442: a loaded host fails classes the code did not: red past the load bar runs once more alone."""
        red = ("test_t3.A", 1, "FAIL: test_a\nboom\n", 1, 2.0)
        ok = ("test_t3.A", 0, "Ran 1 test\n", 1, 2.0)
        code, err, calls = self.main({"test_t3.A": [red, ok]}, load=2.0)
        self.assertEqual((code, calls), (0, ["test_t3.A"] * 2))
        self.assertIn("test_t3.A load flake: failed once, passed alone (load 2.0 per CPU)", err)
        self.assertNotIn("FAILED", err)
        code, err, calls = self.main({"test_t3.A": [red, ok]}, load=0.5)  # a quiet host: the first red stands
        self.assertEqual((code, calls), (1, ["test_t3.A"]))
        self.assertIn("FAILED", err)
        code, err, calls = self.main({"test_t3.A": [red, red]}, load=2.0)  # red twice stands, one rerun only
        self.assertEqual((code, calls), (1, ["test_t3.A"] * 2))
        late = ("test_t3.A", 1, run.NOT_STARTED, 0, 0.0)  # a deadline's cut is not a failure to rerun
        code, err, calls = self.main({"test_t3.A": [late, ok]}, load=2.0)
        self.assertEqual((code, calls), (124, ["test_t3.A"]))
        with mock.patch.dict(os.environ, {"FOREMAN_LOAD_RERUN": "0"}):  # the switch: a red class is never run twice
            code, err, calls = self.main({"test_t3.A": [red, ok]}, load=2.0)
        self.assertEqual((code, calls), (1, ["test_t3.A"]))


class HangsWhenAsked(unittest.TestCase):
    """T-3338: hangs only when test_a_killed_class_is_timed_and_split_next_run asks, through the environment."""

    def test_a(self):
        if os.environ.get("FM_RUN_HANG"):
            import time
            time.sleep(120)

    def test_b(self):
        pass


class SplitMe(unittest.TestCase):
    """T-3166: no class-level setup, so run.py runs each of these as its own job."""

    def test_a(self):
        self.assertNotEqual(os.environ.get("FM_RUN_SPLIT_FAIL"), "two")

    def test_b(self):
        self.assertFalse(os.environ.get("FM_RUN_SPLIT_FAIL"))

    def test_c(self):
        pass


class WithSetUpClass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = 1

    def test_a(self):
        self.assertEqual(self.shared, 1)

    def test_b(self):
        pass


class OptedOut(unittest.TestCase):
    run_whole = True  # T-3166: the marker for a class whose tests lean on each other

    def test_a(self):
        pass

    def test_b(self):
        pass


class TimingHistory(unittest.TestCase):
    RUNS_TEST_RUNNER = True

    def test_declared_whole_classes_need_no_retired_method_scan(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(run, "HERE", folder), \
                mock.patch.object(run, "_wide_slots", return_value=1):
            with open(os.path.join(folder, "test_current.py"), "w") as f:
                f.write("class Active(unittest.TestCase): pass\nclass More(CustomBase): pass\n")
            with mock.patch.object(run, "_retired_timings", wraps=run._retired_timings) as scan:
                result = run.estimate_suite({"test_current.Active": 3, "test_current.More": 4}, 1)
            self.assertEqual(result, {"seconds": 7, "known": 2, "slots": 1, "unknown": 0})
            scan.assert_not_called()

    def test_stale_split_full_estimate_prices_only_current_jobs_without_imports(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(run, "HERE", folder), \
                mock.patch.object(run, "_wide_slots", return_value=1):
            with open(os.path.join(folder, "test_current.py"), "w") as f:
                f.write("raise AssertionError('no imports')\n"
                        "class Active(unittest.TestCase):\n"
                        "    def test_a(self): pass\n"
                        "    def test_b(self): pass\n"
                        "class New(unittest.TestCase):\n"
                        "    def test_n(self): pass\n"
                        "class Inherited(CustomBase): pass\n")
            cid = "test_current.Active"
            old = {f"{cid}.test_retired_{i}": 781 for i in range(13)}
            seed = {**old, cid: 16, cid + ".test_a": 9, cid + ".test_b": 8,
                    "test_current.Gone": 400, "test_current.Inherited.test_from_base": 7}
            original = seed.copy()
            self.assertEqual(run.estimate_suite(seed, 1),
                             {"seconds": 28, "known": 2, "slots": 1, "unknown": 1})
            self.assertEqual(seed, original)

    def test_stale_split_preserves_dynamic_timings_and_charges_cold_for_a_renamed_test(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(run, "HERE", folder), \
                mock.patch.object(run, "_wide_slots", return_value=1):
            with open(os.path.join(folder, "test_dynamic.py"), "w") as f:
                f.write("class Dynamic(unittest.TestCase): pass\n"
                        "setattr(Dynamic, 'test_' + suffix, factory())\n")
            with open(os.path.join(folder, "test_changed.py"), "w") as f:
                f.write("class Changed(ForemanTestCase):\n    def test_new(self): pass\n")
            seed = {"test_dynamic.Dynamic.test_runtime": 71, "test_changed.Changed.test_old": 781}
            self.assertEqual(run.estimate_suite(seed, 1),
                             {"seconds": 75, "known": 1, "slots": 1, "unknown": 1})

    def test_stale_split_keeps_a_generated_method_from_a_class_decorator_until_discovery(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(run, "HERE", folder), \
                mock.patch.object(run, "_wide_slots", return_value=1):
            with open(os.path.join(folder, "test_generated.py"), "w") as f:
                f.write("from cases import add_cases\n"
                        "@add_cases\n"
                        "class Generated(unittest.TestCase): pass\n")
            seed = {"test_generated.Generated.test_generated_1": 173}
            self.assertEqual(run.estimate_suite(seed, 1),
                             {"seconds": 173, "known": 1, "slots": 1, "unknown": 0})

    def test_stale_split_preserves_namespace_generated_cases_until_discovery(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(run, "HERE", folder), \
                mock.patch.object(run, "_wide_slots", return_value=1):
            cases = ("class Generated(unittest.TestCase):\n    locals().update(make_cases())\n",
                     "class Generated(unittest.TestCase):\n    vars ().update(make_cases())\n",
                     "class Generated(unittest.TestCase):\n    exec(make_body())\n",
                     "sys.modules[__name__].__dict__.update(make_classes())\n")
            seed = {"test_generated.Generated.test_dynamic": 173}
            for source in cases:
                with self.subTest(source=source):
                    with open(os.path.join(folder, "test_generated.py"), "w") as f:
                        f.write(source)
                    self.assertEqual(run.estimate_suite(seed, 1),
                                     {"seconds": 173, "known": 1, "slots": 1, "unknown": 0})

    def test_stale_split_preserves_dynamically_imported_or_evaluated_cases(self):
        cases = ("eval (register_tests)\n", "__import__(provider)\n",
                 "from importlib import import_module as load\nload(provider)\n",
                 "from provider import *\n", "from provider import \\\n    *\n")
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(run, "HERE", folder):
            seed = {"test_generated.Generated.test_dynamic": 173}
            for source in cases:
                with self.subTest(source=source):
                    with open(os.path.join(folder, "test_generated.py"), "w") as f:
                        f.write(source)
                    self.assertEqual(run.estimate_suite(seed, 1),
                                     {"seconds": 173, "known": 1, "slots": 1, "unknown": 0})
            with open(os.path.join(folder, "test_generated.py"), "w") as f:
                f.write("from provider import simple_eval, importlibrary\nsimple_eval()\n")
            self.assertEqual(run.estimate_suite(seed, 1)["known"], 0)

    def test_stale_split_discovered_deadline_uses_the_current_methods_even_for_generated_tests(self):
        cid = "test_generated.Active"
        parts = {cid: [cid + ".test_a", cid + ".test_b"],
                 "test_generated.New": ["test_generated.New.test_c"],
                 "test_generated.More": ["test_generated.More.test_d"]}
        old = {f"{cid}.test_retired_{i}": 781 for i in range(13)}
        seed = {**old, cid: 16, cid + ".test_a": 9, cid + ".test_b": 8}
        with mock.patch.object(run, "_wide_slots", return_value=1):
            self.assertEqual(run.whole_deadline(parts, seed, 1, 480), 3840)
            # A current slow split still determines the deadline. Keep the four-second cold fallback.
            seed[cid + ".test_b"] = 3001
            self.assertEqual(run.whole_deadline(parts, seed, 1, 480), 4527)

    def test_discovered_deadline_budgets_untimed_methods_of_a_partly_timed_class(self):
        cid, whole, cold = "test_mod.Partial", "test_mod.Whole", "test_mod.Cold"
        methods = [cid + suffix for suffix in (".test_known", ".test_new", ".test_invalid")]
        parts = {cid: methods, whole: [whole + ".test_one"], cold: [cold + ".test_two"]}
        times = {methods[0]: 1, methods[2]: float("nan"), cid + ".test_retired": 800, whole: 3000}
        with mock.patch.object(run, "_wide_slots", return_value=1):
            # One second recorded, two half-second guesses, one whole class and one cold class.
            self.assertEqual(run._whole_cost(parts, times, 1, discovered=True),
                             {"seconds": 3006, "known": 2, "unknown": 1, "slots": 1})
            self.assertEqual(run.whole_deadline(parts, times, 1, 5), 4509)

    def test_stale_split_nested_class_can_reach_the_deadline_without_a_direct_parts_key(self):
        # Discovery keys parts by __name__. Split unittest IDs include the enclosing __qualname__.
        name = "test_nested_deadline_fixture"
        self.addCleanup(sys.modules.pop, name, None)
        with tempfile.TemporaryDirectory() as folder:
            with open(os.path.join(folder, name + ".py"), "w") as f:
                f.write("import unittest\n"
                        "class Outer:\n"
                        "    class Case(unittest.TestCase):\n"
                        "        def test_one(self): pass\n"
                        "        def test_two(self): pass\n"
                        "Case = Outer.Case\n"
                        "class Other(unittest.TestCase):\n    def test_x(self): pass\n"
                        "class More(unittest.TestCase):\n    def test_y(self): pass\n")
            # Three classes exercise real whole-suite sizing. Stop after sizing and before dispatch.
            args = run.parse(["-j", "1", "--timeout", "5"])
            with isolated_runner(folder), in_process(SAMPO_NO_TEST_CACHE="1", FM_RUN_DEADLINE="0"), \
                    mock.patch.object(run, "load_times", return_value={name + ".Case": 3000}), \
                    mock.patch.object(run, "small_selection", side_effect=StopIteration) as dispatch, \
                    self.assertRaises(StopIteration):
                run._suite_run(args, (time.time(), time.monotonic()))
            self.assertIn(name + ".Outer.Case.test_one", dispatch.call_args.args[1])
            self.assertEqual(args.deadline, 4512)  # 1.5 times (3000 + two cold classes at four seconds)

    def test_stale_split_nested_method_timings_belong_to_their_discovery_key(self):
        cid = "test_mod.Case"
        methods = ["test_mod.Outer.Case.test_one", "test_mod.Outer.Case.test_two"]
        parts = {cid: methods, "test_mod.Other": [], "test_mod.More": []}
        times = {cid: 900, methods[0]: 2000, methods[1]: 1000, "test_mod.Outer.Case.test_gone": 5000}
        self.assertEqual(run.whole_deadline(parts, times, 1, 5), 4512)

    def test_empty_method_lists_keep_the_class_estimate_or_one_unknown_job(self):
        cid = "test_mod.Outer.Case"
        self.assertEqual(run.job_seconds(cid, {cid: 90}, {cid: []}), 90)
        self.assertEqual(run.job_seconds(cid, {}, {cid: []}), .5)
        self.assertEqual(run.job_seconds(cid + ".test_one", {cid: 90}, {cid: []}), 90)

    def test_stale_split_whole_green_replaces_only_its_own_split_history(self):
        cid = "test_run.SplitMe"
        stale = {f"{cid}.test_{i}": 781.0 for i in range(13)}
        other = {cid + "Too.test_a": 16.0, "elsewhere.SplitMe.test_a": 10.0}
        seed = {**stale, **other, cid: 1.0}
        self.assertEqual(run.estimate([cid], seed, 1)["seconds"], 10153.0)
        r, got = nested([cid, "-j", "1"], seed)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(got, {cid: got[cid], **other})
        self.assertEqual(run.estimate([cid], got, 1)["seconds"], round(got[cid], 1))

    def test_stale_split_a_filtered_red_or_split_run_preserves_its_other_timings(self):
        cid = "test_run.SplitMe"
        for args, seed, env, code in [(["-k", "test_a"], 1, {}, 0), ([], 1, {"FM_RUN_SPLIT_FAIL": "1"}, 1),
                                      ([], 99, {}, 0)]:
            with self.subTest(args=args, seed=seed, code=code):
                r, got = nested([cid, "-j", "1", *args], {cid: seed, cid + ".test_old": 21.0}, env)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(got[cid + ".test_old"], 21.0)
                if seed == 99:
                    self.assertIn(cid + ".test_b", got)


class ProofOrder(unittest.TestCase):
    def test_only_the_selected_prefix_gets_a_bounded_local_start(self):
        jobs = ["test_m." + ch for ch in "ABCDEFGH"]
        pool = mock.Mock(first=False)
        end = time.time() + 300
        for selected, workers, expected in ((set(jobs), 8, 4), (set(jobs), 2, 2),
                                             ({jobs[0], jobs[2]}, 8, 1), (set(), 4, 0)):
            self.assertEqual(run._proof_head(jobs, selected, workers, pool, end), jobs[:expected])
        for setting, limit in ((None, end), (mock.Mock(first=True), end), (pool, time.time()+3)):
            self.assertFalse(run._proof_head(jobs, set(jobs), 4, setting, limit))
        self.assertFalse(run._proof_head(jobs[:2], set(jobs), 4, pool, end))

    def test_local_lead_window_releases_all_jobs_after_four_seconds_even_if_a_leader_is_busy(self):
        import concurrent.futures
        jobs = ["test_m." + ch for ch in "ABCDEFGH"]
        head = jobs[:4]
        events = []
        def submit(go, job):
            events.append(job)
            return concurrent.futures.Future()
        ex = mock.Mock(submit=submit)
        def wait(futures, timeout):
            self.assertEqual(events, head)
            self.assertEqual(len(futures), 4)
            self.assertEqual(timeout, 4)
        with mock.patch.object(concurrent.futures, "wait", side_effect=wait) as waiting:
            pairs = run._submit_jobs(ex, None, jobs, lambda j: j, head)
        waiting.assert_called_once()
        self.assertEqual(events, jobs)
        self.assertEqual([j for j, _ in pairs], jobs)

    def test_only_recorded_readers_and_matching_hints_enter_the_local_lead_set(self):
        a, b, c = jobs = ["test_m." + ch for ch in "ABC"]
        selected = set()
        rows = {c: [["fresh", 1, ["a.py::f"]]]}
        jobs = run._reader_order(jobs, {}, {}, lambda j: j, rows, "a.py::f", selected)
        jobs = run._proof_order(jobs, {}, "test_m.B", selected)
        self.assertEqual((jobs, selected), ([b, c, a], {b, c}))

    def test_reversal_promotes_fast_readers_without_adding_or_splitting_jobs(self):
        unit = "plugin/lib/sampo/lanes.py::merge"
        a, b, c, d, e = ("test_mod." + letter for letter in "ABCDE")
        jobs = [a, b, c, d + ".test_late", d + ".test_early"]
        parts = {item: [item + ".test_one"] for item in (a, b, c, e)}
        parts[d] = jobs[-2:]
        times = dict(zip(jobs, (100, 70, 20, 8, 2)))
        rows = {cid: [["unused", 1, [unit]]] for cid in (b, d, e)}
        rows[c] = [["unused", 1, [unit + "_other"]], ["old", 1, [unit]]]
        owner = run._owner_of(parts)
        def order(key, cache=rows):
            return run._reader_order(jobs, parts, times, owner, cache, key)
        self.assertEqual(order(unit), [jobs[4], b, a, c, jobs[3]])
        self.assertEqual(run._proof_order(order(unit), parts, c), [c, jobs[4], b, a, jobs[3]])
        self.assertEqual(order(unit, {}), jobs)

        # Even a common function cannot displace the original first job by more than four.
        many = ["test_more.C" + str(i) for i in range(40)]
        mixed = [a, *many]
        classes = {j: [] for j in mixed}
        records = {j: rows[b] for j in many}
        lengths = {j: 50 - i for i, j in enumerate(many)}
        self.assertEqual(run._reader_order(mixed, classes, lengths, run._owner_of(classes), records, unit),
                         many[-4:][::-1] + mixed[:-4])
        for missing in (None, "", "merge", "plugin/lib/sampo/other.py::merge", unit + "x" * 500):
            self.assertEqual(order(missing), jobs)

    def test_only_promote_selected_methods_and_whole_jobs_that_match(self):
        parts = {"test_a.C": ["test_a.C.test_old", "test_a.C.test_guest"],
                 "test_b.C": ["test_b.C.test_guest"], "test_b.Copy": ["test_b.Copy.test_guest"],
                 "test_ab.C": ["test_ab.C.test_guest"], "test_c.D": ["test_c.D.test_old", "test_c.D.test_late"]}
        jobs = ["test_b.Copy", "test_a.C.test_old", "test_ab.C", "test_b.C", "test_a.C.test_guest", "test_c.D"]
        hints = "test_a:test_guest test_b.C test_c.D.test_late test_z.Gone"
        self.assertEqual(run._proof_order(jobs, parts, hints), jobs[3:] + jobs[:3])
        self.assertEqual(run._proof_order(jobs, parts, "test_a.C.test_old"), [jobs[1], jobs[0], *jobs[2:]])
        for bad in ("", "test_z.Gone", "test_a:.*", "test_a:test_guest " * 200):
            self.assertEqual(run._proof_order(jobs, parts, bad), jobs)

    def test_unqualified_filters_order_only_selected_jobs_including_unsplit_fixtures(self):
        parts = {"test_a.First": ["test_a.First.test_ok", "test_a.First.test_lane_merge_flake"],
                 "test_b.Second": ["test_b.Second.test_other", "test_b.Second.test_lane_merge_flake"],
                 "test_c.NotSelected": ["test_c.NotSelected.test_lane_merge_flake"]}
        jobs = ["test_b.Second.test_other", "test_a.First", "test_b.Second.test_lane_merge_flake"]
        self.assertEqual(run._proof_order(jobs, parts, ":lane_merge_flake"), jobs[1:] + jobs[:1])
        for bad in (":", ":.*", ":absent", ":test:lane", ":lane_merge_flake " * 17):
            self.assertEqual(run._proof_order(jobs, parts, bad), jobs)

    def test_a_nonmatching_method_never_turns_into_whole_class_priority(self):
        parts = {"test_a.C": ["test_a.C.test_guest"], "test_b.C": ["test_b.C.test_other"]}
        jobs = list(parts)
        self.assertEqual(run._proof_order(jobs, parts, "test_b.C.test_guest test_b:test_guest"), jobs)


class PerTestJobs(unittest.TestCase):
    """T-3166: a class's tests are separate jobs in the pool, longest first, so no one class holds the run."""
    RUNS_TEST_RUNNER = True

    def walk(self):
        parts, whole = {}, set()
        run.classes(["test_run.py"], [], set(), names=["test_run"], parts=parts, whole=whole)
        return parts, whole

    def test_classes_with_setup_or_the_marker_stay_whole(self):
        parts, whole = self.walk()
        self.assertEqual(sorted(parts["test_run.SplitMe"]), [f"test_run.SplitMe.test_{x}" for x in "abc"])
        self.assertEqual(whole, {"test_run.WithSetUpClass", "test_run.OptedOut"})
        self.assertEqual(len(parts["test_run.OptedOut"]), 2)  # still counted, for the order

    def test_a_module_with_setUpModule_stays_whole(self):
        from unittest import mock
        with mock.patch.object(sys.modules[__name__], "setUpModule", lambda: None, create=True):
            self.assertIn("test_run.SplitMe", self.walk()[1])

    def test_plan_splits_known_slow_classes_and_orders_longest_first(self):
        parts = {"m.Slow": ["m.Slow.t1", "m.Slow.t2"], "m.Fast": ["m.Fast.t1", "m.Fast.t2"], "m.Held": ["m.Held.t1"]}
        times = {"m.Slow": 100.0, "m.Slow.t1": 30.0, "m.Slow.t2": 70.0, "m.Fast": 1.0, "m.Held": 500.0}
        got = run.plan(["m.Fast", "m.Slow", "m.Held"], parts, {"m.Held"}, times)
        self.assertEqual(got, ["m.Held", "m.Slow.t2", "m.Slow.t1", "m.Fast"])

    def test_busy_pool_uses_class_jobs_without_losing_methods_or_hiding_a_timeout(self):
        classes = ["m.A", "m.B", "m.C", "m.D", "m.E", "m.F"]
        parts = {c: [c + ".test_a", c + ".test_b"] for c in classes}
        times = dict(zip(classes, (31, 18, 13, 5, 2, 1)))
        plan = run.plan(classes, parts, set(), times, workers=2)
        self.assertEqual(plan, classes)
        self.assertEqual(run.plan(classes, parts, set(), times, workers=4),
                         run.plan(classes, parts, set(), times))  # room to split
        self.assertIn("m.B.test_a", run.plan(classes, parts, set(), times, workers=2, timeout=40))
        killed = ("m.C", -9, "killed (T-1808)", 0, 1.0)
        times.update(run.timed_results([killed], set(), parts))
        mixed = run.plan(classes, parts, set(), times, workers=2)
        self.assertIn("m.C.test_a", mixed)
        self.assertNotIn("m.C", mixed)
        self.assertCountEqual([test for job in mixed for test in parts.get(job, [job])],
                              [test for tests in parts.values() for test in tests])

    def test_busy_pool_still_splits_long_classes_and_keeps_fixture_boundaries(self):
        classes = ["m.A", "m.B", "m.C", "m.D", "m.E", "m.F", "m.Stop"]
        parts = {c: [c + ".test_a", c + ".test_b"] for c in classes}
        times = dict(zip(classes, (400, 350, 20, 25, float("nan"), 8)))
        plan = run.plan(classes, parts, {"m.A"}, times, workers=2)
        self.assertIn("m.A", plan)
        self.assertIn("m.B.test_b", plan)
        self.assertIn("m.C", plan)
        self.assertIn("m.Stop.test_a", plan)
        # One slow class should still use both workers when the rest finish immediately.
        times = {c: 0.5 for c in classes}
        times["m.B"] = 20
        self.assertIn("m.B.test_b", run.plan(classes, parts, set(), times, workers=2))

    def test_plan_without_times_splits_only_the_seeded_slow_classes(self):
        # review: a shard (or a first run) must not start an interpreter per test of every class
        parts = {"m.LeanKind": ["m.LeanKind.t1", "m.LeanKind.t2"], "m.Big": [f"m.Big.t{i}" for i in range(50)]}
        got = run.plan(["m.Big", "m.LeanKind"], parts, set(), {})
        self.assertEqual(sorted(got), sorted(["m.Big", *parts["m.LeanKind"]]))
        self.assertEqual(run.plan(["m.Big"], parts, set(), {"m.Big": 0.5}), ["m.Big"])

    def test_work_time_leaves_out_each_jobs_start_up_so_a_class_is_not_ratcheted_split(self):
        self.assertEqual(run.work_time([run.START_S + 0.1] * 10), round(0.1 * 10, 2))
        self.assertLess(run.work_time([run.START_S] * 100), run.SPLIT_S)  # 100 trivial tests: back to one job
        self.assertEqual(run.work_time([]), 0.0)

    def test_a_k_run_keeps_a_whole_class_time_and_a_full_run_records_it(self):
        import warnings
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always", ResourceWarning)
            r, got = nested(["test_run.WithSetUpClass", "-k", "test_a"], seed={"test_run.WithSetUpClass": 99.0})
        self.assertFalse([str(w.message) for w in seen if w.category is ResourceWarning and "t.json" in str(w.message)])
        self.assertEqual(got["test_run.WithSetUpClass"], 99.0, r.stderr)  # review: -k's partial time overwrote it
        r, got = nested(["test_run.WithSetUpClass"], seed={"test_run.WithSetUpClass": 99.0})
        self.assertLess(got["test_run.WithSetUpClass"], 50, r.stderr)

    def test_a_testcase_imported_into_a_second_module_is_planned_once(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_dedup_a.py"), "w") as f:
                f.write("import unittest\nclass Lake(unittest.TestCase):\n    def test_1(self): pass\n"
                        "    def test_2(self): pass\n")
            with open(os.path.join(d, "test_dedup_b.py"), "w") as f:
                f.write("from test_dedup_a import Lake  # noqa\n")
            parts = {}
            with mock.patch.object(run, "HERE", d), mock.patch.object(sys, "path", list(sys.path)):
                run.classes(["test_dedup_*.py"], [], set(), parts=parts)
            for m in ("test_dedup_a", "test_dedup_b"):
                sys.modules.pop(m, None)
        self.assertEqual(parts, {"test_dedup_a.Lake": ["test_dedup_a.Lake.test_1", "test_dedup_a.Lake.test_2"]})

    def test_slow_private_write_inventory_parses_the_library_in_one_worker(self):
        import test_private_sink_inventory as inventory
        # A split worker's -k selects this test on the shared loader. Discover the inventory
        # with its own loader, as run.classes does, even under that outer filter.
        with mock.patch.object(unittest.defaultTestLoader, "testNamePatterns", [self.id()]):
            cases = list(unittest.TestLoader().loadTestsFromTestCase(inventory.PrivateSinkInventory))
        self.assertGreater(len(cases), 2)
        cid = cases[0].id().rsplit(".", 1)[0]
        parts = {cid: [case.id() for case in cases]}
        whole = {cid} if run.keeps_whole(cases[0]) else set()
        self.assertEqual(run.plan([cid], parts, whole, {cid: 115.15}), [cid])

    def test_a_non_classmethod_setUpClass_keeps_the_class_whole_not_a_crash(self):
        class Odd(unittest.TestCase):
            setUpClass = None

            def test_x(self):
                pass
        self.assertTrue(run.keeps_whole(Odd("test_x")))
        self.assertFalse(run.keeps_whole(SplitMe("test_a")))

    def test_an_unreadable_times_file_is_empty_and_a_planted_symlink_is_not_followed(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            p, victim = os.path.join(d, "t.json"), os.path.join(d, "victim")
            with mock.patch.dict(os.environ, {"FM_TEST_TIMES": p}):
                with open(p, "w") as f:
                    f.write('{"a": 1' + "0" * 400 + "}")  # float() of it is an OverflowError
                self.assertEqual(run.load_times(), {})
                os.remove(p)
                with open(victim, "w") as f:
                    f.write("mine")
                os.symlink(victim, f"{p}.{os.getpid()}")
                run.save_times({"a.B": 1.0})
                with open(victim) as f:
                    self.assertEqual(f.read(), "mine")
                self.assertEqual(run.load_times(), {"a.B": 1.0})
        if run._common():  # T-4268: the repo's file, shared by its worktrees (no git: the legacy temp file)
            self.assertTrue(run.times_path().endswith(".times.json"), run.times_path())
        self.assertIn(str(getattr(os, "getuid", lambda: 0)()), os.path.basename(run.legacy_times_path()))

    def test_times_round_trip_and_a_corrupt_file_is_empty(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            with mock.patch.dict(os.environ, {"FM_TEST_TIMES": p}):
                self.assertEqual(run.load_times(), {})
                run.save_times({"a.B": 2.5})
                run.save_times({"a.C": 1.0})
                self.assertEqual(run.load_times(), {"a.B": 2.5, "a.C": 1.0})
                with open(p, "w") as f:
                    f.write("{not json")
                self.assertEqual(run.load_times(), {})

    def test_a_split_class_runs_as_one_job_per_test_and_a_failure_names_the_test(self):
        # SplitMe is not a seeded name: the seeded time is what splits it
        seed = {"test_run.SplitMe": 99}
        r, got = nested(["test_run.SplitMe"], seed)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Ran 3 tests", r.stderr)
        self.assertIn("(3 jobs", r.stderr)
        self.assertIn("test_run.SplitMe.test_a", got)  # the run left its times for the next
        r, _ = nested(["test_run.SplitMe"], seed, {"FM_RUN_SPLIT_FAIL": "1"})
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(r.stderr.strip().splitlines()[-1], "FAILED (1 classes: test_run.SplitMe.test_b)")
        self.assertIn("FAIL: test_b", r.stderr)

    def test_two_red_jobs_in_one_class_keep_both_rerun_ids_but_count_one_class(self):
        r, _ = nested(["test_run.SplitMe"], {"test_run.SplitMe": 99}, {"FM_RUN_SPLIT_FAIL": "two"})
        self.assertEqual(r.returncode, 1)
        self.assertEqual(sorted(re.findall(r"^  failed class: (\S+)", r.stderr, re.M)),
                         ["test_run.SplitMe.test_a", "test_run.SplitMe.test_b"])
        self.assertEqual(r.stderr.strip().splitlines()[-1], "FAILED (1 classes: test_run.SplitMe)")

    def test_a_killed_class_is_timed_and_split_next_run(self):  # T-3338: Lanes and Proof were killed at 480 s on every rerun
        r, got = nested(["test_run.HangsWhenAsked", "--timeout", "1"], env={"FM_RUN_HANG": "1"})
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("still running after", r.stderr)
        self.assertGreaterEqual(got.get("test_run.HangsWhenAsked", 0), run.SPLIT_S)
        r, _ = nested(["test_run.HangsWhenAsked", "--timeout", "1"], got, {"FM_RUN_HANG": "1"})
        self.assertIn("(2 jobs", r.stderr)
        self.assertEqual(r.stderr.strip().splitlines()[-1], "FAILED (1 classes: test_run.HangsWhenAsked.test_a)")

    def test_a_deadline_kill_is_not_recorded_as_slow_and_the_env_sets_the_deadline(self):  # T-3338 review
        r, got = nested(["test_run.HangsWhenAsked"], env={"FM_RUN_HANG": "1", "FM_RUN_DEADLINE": "3"})
        self.assertEqual(r.returncode, 124, r.stderr)  # T-2944: only the deadline stopped it: a timeout
        self.assertIn("deadline", r.stderr)  # killed at it, or still waiting for a CPU slot under load
        self.assertNotIn("test_run.HangsWhenAsked", got or {})

    def test_a_class_with_setup_runs_whole(self):
        r, _ = nested(["test_run.WithSetUpClass"], {"test_run.WithSetUpClass": 99})
        self.assertIn("(1 jobs", r.stderr)
        self.assertIn("Ran 2 tests", r.stderr)


class SuiteSlot(unittest.TestCase):
    """T-3541: three full suites at once (two builders' and the ship's: 38 workers, load 30 on 16 CPUs) each took 3x as
    long and slowed the whole machine; a full run now holds one machine-wide slot, and a second one waits for it."""
    RUNS_TEST_RUNNER = True

    def setUp(self):
        import shutil
        import tempfile
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)
        shutil.copy(run.__file__, self.d)  # its own copy: a full run of it discovers only the fake test below
        self.log, self.go = os.path.join(self.d, "log"), os.path.join(self.d, "go")
        with open(os.path.join(self.d, "test_fake.py"), "w") as f:  # holds its run until the test says go
            f.write(f"import os, time, unittest\nclass F(unittest.TestCase):\n    def test_f(self):\n"
                    f"        t = time.time()\n        while not os.path.exists({self.go!r}) and time.time() < t + 60:\n"
                    f"            time.sleep(0.05)\n        open({self.log!r}, 'a').write(f'{{t}} {{time.time()}}\\n')\n")
        self.lock = os.path.join(self.d, "cache", "sampo", "suite.lock")
        self.env = {k: v for k, v in os.environ.items() if not k.endswith("_SLOT")}  # not nested, slot not skipped
        self.env.update(XDG_CACHE_HOME=os.path.join(self.d, "cache"), SAMPO_SLOTS="0", FM_RUN_DEADLINE="16",
                        FM_TEST_TIMES=os.path.join(self.d, "t.json"))

    def start(self, *args, **env):
        import subprocess
        return subprocess.Popen([sys.executable, os.path.join(self.d, "run.py"), *args], cwd=self.d, text=True,
                                env=dict(self.env, **env), stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def held(self):
        """The slot taken here, as a full suite started 3 minutes ago in /elsewhere would hold it."""
        import fcntl
        import json
        import time
        os.makedirs(os.path.dirname(self.lock))
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.write(fd, json.dumps({"pid": 4242, "cwd": "/elsewhere", "at": time.time() - 185}).encode())
        open(self.go, "w").close()

    def test_an_unknown_process_family_does_not_queue_behind_a_possible_ancestor(self):
        import time
        self.held()
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(run, "_family", return_value=None), \
                mock.patch.object(time, "sleep", side_effect=AssertionError("queued behind an unknown owner")):
            with self.assertRaisesRegex(run.RecursiveSuite, "ancestry"), run.suite_slot(time.time() + 60):
                self.fail("entered a second suite")

    def test_a_holder_in_another_sandbox_with_my_pid_is_waited_for_not_called_my_ancestor(self):
        import time
        from helpers import busy_factor
        self.held()
        for space, refused in (("pid:[1]", False), (run._pid_space(), True), ("", True)):  # a holder that names no space: as before
            holder = {"pid": os.getpid(), "cwd": "/elsewhere", "at": time.time(), "space": space}
            with self.subTest(space=space), mock.patch.dict(os.environ, self.env, clear=True), \
                    mock.patch.object(run, "_lock_holder", return_value=holder):
                if refused:
                    with self.assertRaises(run.RecursiveSuite), run.suite_slot(time.time() + 0.5 * busy_factor()):
                        self.fail("entered a second suite")
                else:
                    with run.suite_slot(time.time() + 0.5 * busy_factor()):  # it waits its time, then goes ahead beside the holder
                        self.assertFalse(run._SUITE["held"])

    def test_a_real_ancestor_suite_cannot_queue_behind_itself(self):
        import time
        with mock.patch.dict(os.environ, self.env, clear=True), run.suite_slot(time.time() + 5):
            self.assertTrue(run._SUITE["held"])
            with self.assertRaises(run.RecursiveSuite), run.suite_slot(time.time() + 1):
                self.fail("recursive suite started")
            self.assertTrue(run._SUITE["held"])
            open(self.go, "w").close()
            child = self.start("--whole", "--deadline", "6")
            _, err = child.communicate(timeout=30)
            self.assertEqual(child.returncode, 2, err)
            self.assertIn("own ancestor", err)
            self.assertNotIn("going ahead", err)
            self.assertNotIn("waiting for", err)
            self.assertNotIn("Ran 1 test", err)
            self.assertTrue(run._SUITE["held"])
        self.assertFalse(run._SUITE["held"])

    def test_two_full_runs_take_turns_and_the_second_says_for_whom(self):
        import time
        first = self.start("--deadline", "120")
        end = time.time() + 60
        while time.time() < end and f'"pid": {first.pid}' not in (open(self.lock).read() if os.path.exists(self.lock) else ""):
            time.sleep(0.05)
        second = self.start("--deadline", "120")
        said = ""
        for line in second.stderr:  # its first lines, before its run can start
            said += line
            if "waiting for" in line:
                break
        open(self.go, "w").close()
        outs = [p.communicate(timeout=120) for p in (first, second)]
        self.assertEqual([p.returncode for p in (first, second)], [0, 0], outs)
        self.assertIn(f"run.py: waiting for the full suite running in {os.path.realpath(self.d)} (pid {first.pid}, 0 min)",
                      said)
        self.assertNotIn("waiting for", outs[0][1])
        (s1, e1), (s2, e2) = sorted(tuple(map(float, ln.split())) for ln in open(self.log))
        self.assertLessEqual(e1, s2, "the two full runs overlapped")

    def test_a_targeted_run_never_waits(self):
        self.held()
        r = self.start("test_fake")
        _, err = r.communicate(timeout=120)
        self.assertEqual(r.returncode, 0, err)
        self.assertNotIn("waiting for", err)

    def test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder(self):
        self.held()
        r = self.start(FOREMAN_NO_SUITE_SLOT="1")
        _, err = r.communicate(timeout=120)
        self.assertEqual(r.returncode, 0, err)
        self.assertNotIn("waiting for", err)
        r = self.start()  # FM_RUN_DEADLINE 16: it waits half of it, then runs beside the holder
        _, err = r.communicate(timeout=120)
        self.assertEqual(r.returncode, 0, err)
        self.assertIn("run.py: waiting for the full suite running in /elsewhere (pid 4242, 3 min)", err)
        self.assertIn("going ahead beside it", err)


class SuitePreempt(SuiteSlot):
    """T-6032: a ship's full suite waited hours behind a niced verify suite that held the machine's suite slot (11-20, 211
    min). A waiting ship-priority run now asks a low-priority holder (origin verify) to end: it ends itself the way an
    outside kill does (T-4399: classes not run, never red), and the ship takes the slot. Equal or higher is never asked."""

    locals().update({n: None for n in dir(SuiteSlot) if n.startswith("test_")})  # they run in SuiteSlot, not again here

    def setUp(self):
        super().setUp()
        self.env = {k: v for k, v in self.env.items() if "_SLOT_" not in k and "RUN_ORIGIN" not in k and "_PRIORITY" not in k}
        self.run_dir = os.path.join(self.d, "run")
        self.env.update(XDG_RUNTIME_DIR=self.run_dir)  # the slot folder is this test's own
        self.ask = os.path.dirname(self.lock)  # the end requests live beside the lock, where the holder and a waiter meet

    def asks(self):
        return [x for x in os.listdir(self.ask) if x.startswith("suite-end-")] if os.path.isdir(self.ask) else []

    def lock_has(self, p):
        if not os.path.exists(self.lock):
            return False
        with open(self.lock) as f:
            return f'"pid": {p.pid}' in f.read()

    def holder(self, origin):
        p = self.start("--deadline", "120", SAMPO_RUN_ORIGIN=origin)
        end = time.time() + 60
        while time.time() < end and not self.lock_has(p):
            time.sleep(0.05)
        self.assertTrue(self.lock_has(p), "the holder took the slot")
        return p

    def reap(self, *ps):
        for p in ps:
            if p.poll() is None:
                p.terminate()
            p.communicate(timeout=60)

    def test_ship_finds_the_low_holder_across_separate_cache_homes(self):
        self.env["SAMPO_SLOTS"] = "2"
        self.ask = os.path.join(self.run_dir, f"sampo-slots-{os.getuid()}", "suite")
        self.lock = os.path.join(self.ask, "suite.lock")
        low = self.holder("verify")
        self.addCleanup(self.reap, low)
        self.env["XDG_CACHE_HOME"] = os.path.join(self.d, "ship-cache")
        self.check_ship_takes_slot(low)
        self.assertEqual(self.asks(), [])

    def test_a_ship_waiting_on_a_verify_run_ends_it_between_classes_and_takes_the_slot(self):
        low = self.holder("verify")
        self.addCleanup(self.reap, low)
        self.check_ship_takes_slot(low)

    def check_ship_takes_slot(self, low):
        ship = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="ship")
        self.addCleanup(self.reap, ship)
        _, lerr = low.communicate(timeout=60)  # ended on its own: nobody signalled it
        self.assertEqual(low.returncode, 143, lerr)
        self.assertIn("ended from outside", lerr)
        self.assertNotIn("FAILED", lerr, "an ended run is never red")
        self.assertFalse(os.path.exists(self.log), "its class was not run to the end")
        open(self.go, "w").close()
        _, serr = ship.communicate(timeout=120)
        self.assertEqual(ship.returncode, 0, serr)
        self.assertIn("asking the full suite running in", serr)
        self.assertIn("to end", serr)
        self.assertEqual(len(open(self.log).read().split("\n")) - 1, 1, "only the ship's class ran")

    def test_a_holder_of_equal_priority_is_never_asked_to_end(self):
        for origin in ("ship", "builder"):
            with self.subTest(origin=origin):
                if os.path.exists(self.go):
                    os.unlink(self.go)
                first = self.holder(origin)
                self.addCleanup(self.reap, first)
                second = self.start("--deadline", "120", SAMPO_RUN_ORIGIN=origin)
                self.addCleanup(self.reap, second)
                time.sleep(3)  # long past the holder's end-request poll
                self.assertIsNone(first.poll(), "the holder is still running")
                self.assertFalse(self.asks())
                open(self.go, "w").close()
                outs = [p.communicate(timeout=120) for p in (first, second)]
                self.assertEqual([p.returncode for p in (first, second)], [0, 0], outs)
                self.assertNotIn("ended from outside", outs[0][1] + outs[1][1])
                os.unlink(self.log)

    def test_a_lower_waiter_never_asks_a_higher_holder(self):
        first = self.holder("ship")
        self.addCleanup(self.reap, first)
        second = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="verify")
        self.addCleanup(self.reap, second)
        time.sleep(3)
        self.assertIsNone(first.poll())
        self.assertFalse(self.asks())

    def test_a_priority_gate_is_not_the_ship_and_never_asks_a_low_holder_to_end(self):
        """SAMPO_SLOT_PRIORITY=1 is the train's gate and probes, a sampo check outside a lane: only origin ship asks."""
        low = self.holder("verify")
        self.addCleanup(self.reap, low)
        gate = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="probe", SAMPO_SLOT_PRIORITY="1")
        self.addCleanup(self.reap, gate)
        time.sleep(3)
        self.assertIsNone(low.poll(), "the low holder is still running")
        self.assertFalse(self.asks())

    def test_a_land_runs_lock_names_its_rank_and_a_land_waiter_never_asks_a_low_holder_to_end(self):
        """T-10676: the train gate's and the fast merge's runs (origin land) hold the suite lock at their own rank, between a
        builder's and the ship's; only a ship asks a low holder to end."""
        land = self.holder("land")
        self.addCleanup(self.reap, land)
        with open(self.lock) as f:
            self.assertIn('"rank": "land"', f.read())
        self.reap(land)
        low =self.holder("verify")
        self.addCleanup(self.reap, low)
        waiter = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="land", SAMPO_SLOT_PRIORITY="0")
        self.addCleanup(self.reap, waiter)
        time.sleep(3)
        self.assertIsNone(low.poll(), "the low holder is still running")
        self.assertFalse(self.asks())

    def test_the_ask_reaches_a_holder_whose_runtime_folder_is_not_the_waiters(self):
        """The marker sits beside the lock (the one path both share), not in a per-process runtime folder: a verify
        started under another XDG_RUNTIME_DIR than the ship's is still asked."""
        low = self.holder("verify")
        self.addCleanup(self.reap, low)
        ship = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="ship", XDG_RUNTIME_DIR=os.path.join(self.d, "run-other"))
        self.addCleanup(self.reap, ship)
        _, lerr = low.communicate(timeout=60)
        self.assertEqual(low.returncode, 143, lerr)
        self.assertIn("ended from outside", lerr)
        open(self.go, "w").close()
        _, serr = ship.communicate(timeout=120)
        self.assertEqual(ship.returncode, 0, serr)
        self.assertEqual(self.asks(), [], "the request is gone once the holder ended")

    def test_the_ask_is_a_marker_for_the_holders_pid_and_no_signal_is_sent(self):
        """A lock file holder (here this process, as pid 4242 says nothing) of low rank is asked by a marker file; the
        waiter never signals a pid it read from a file."""
        import json
        self.held()
        with open(self.lock, "w") as f:  # rewritten in place: still the flock holder's file
            json.dump({"pid": 4242, "cwd": "/elsewhere", "at": time.time() - 185, "rank": "low"}, f)
        ship = self.start(SAMPO_RUN_ORIGIN="ship")  # FM_RUN_DEADLINE 16: waits 8 s, then goes ahead beside the holder
        self.addCleanup(self.reap, ship)
        end = time.time() + 6
        mark = os.path.join(self.ask, "suite-end-4242")
        while time.time() < end and not os.path.exists(mark):
            time.sleep(0.05)
        self.assertTrue(os.path.exists(mark), "the end request names the holder's pid")
        _, err = ship.communicate(timeout=120)
        self.assertIn("going ahead beside it", err)
        self.assertEqual(ship.returncode, 0, err)

    def test_a_holder_with_no_rank_in_its_lock_file_is_not_asked(self):  # a run of an older run.py holds it
        self.held()
        ship = self.start(SAMPO_RUN_ORIGIN="ship")
        self.addCleanup(self.reap, ship)
        _, err = ship.communicate(timeout=120)
        self.assertIn("going ahead beside it", err)
        self.assertFalse(self.asks())


class LeftNote(unittest.TestCase):
    """T-4789: the closing line says how long this run left a free slot to others, for each reason."""

    def test_each_reason_over_a_second_is_named_longest_first_against_the_wall(self):
        left = {run.LEFT_SHARE: [(0.0, 4.0), (10.0, 12.0)], run.LEFT_PRIO: [(1.0, 9.0)], run.LEFT_LOW: [(5.0, 5.5)]}
        note = run.left_note(left, 30.0)
        self.assertEqual(note, "; left free slots to others: a priority run 8 s, fair share 6 s of 30 s wall")

    def test_overlapping_spans_of_one_reason_count_once(self):
        left = {run.LEFT_SHARE: [(0.0, 5.0), (2.0, 6.0), (4.0, 8.0)]}
        self.assertEqual(run.merged_spans(left[run.LEFT_SHARE]), [(0.0, 8.0)])
        self.assertEqual(run.left_note(left, 20.0), "; left free slots to others: fair share 8 s of 20 s wall")

    def test_a_run_that_left_nothing_adds_nothing(self):
        self.assertEqual(run.left_note({}, 50.0), "")
        self.assertEqual(run.left_note({run.LEFT_SHARE: [(0.0, 0.9)]}, 50.0), "")

    def test_the_wall_is_never_under_the_longest_reason(self):  # a run_s of 0 (an unknown wall) still reads sensibly
        self.assertIn("of 8 s wall", run.left_note({run.LEFT_SHARE: [(0.0, 8.0)]}, 0.0))

    def test_the_closing_lines_slot_notes_say_the_wait_then_what_was_left(self):
        left = {run.LEFT_SHARE: [(0.0, 8.0)]}
        waits, spans = {"a": 40.0}, [(0.0, 20.0)]
        note = run.slot_notes(waits, spans, left, 50.0)
        self.assertEqual(note, run.waited_note(waits, spans, 50.0) + "; left free slots to others: fair share 8 s of 50 s wall")
        self.assertTrue(note.startswith("; waited 20 s of 50 s wall"), note)
        self.assertEqual(run.slot_notes({}, [], {}, 50.0), "", "a run that waited and left nothing says nothing")

    def test_a_pass_that_left_a_slot_for_a_moment_is_one_span_with_the_next(self):
        with mock.patch.object(run, "_LEFT", {}):
            for start, end in ((0.0, 1.0), (1.05, 2.0), (5.0, 6.0), (4.95, 5.0), (2.5, 3.0)):
                run._left_add("why", start, end)
            self.assertEqual(sorted(run._LEFT["why"]), [(0.0, 2.0), (2.5, 3.0), (4.95, 6.0)], "gaps under LEFT_GAP join, others stay")
            self.assertEqual(run.left_note(run.left_now(), 10.0), "; left free slots to others: why 4 s of 10 s wall")

    def test_a_long_wait_keeps_few_spans_and_the_union_is_the_same(self):
        with mock.patch.object(run, "_LEFT", {}), mock.patch.object(run, "LEFT_KEEP", 5):
            run._left_add("why", 0.0, 100.0)
            for i in range(10):  # a disjoint span, then one inside the first: neither joins the last, the inner ones compact away
                run._left_add("why", 200.0 + i * 10, 201.0 + i * 10)
                run._left_add("why", float(i), i + 1.0)
            self.assertLess(len(run._LEFT["why"]), 21, "compacted past LEFT_KEEP")
            self.assertAlmostEqual(run.wall_wait(run._LEFT["why"]), 110.0)

        with mock.patch.object(run, "_LEFT", {}):
            for i in range(10000):  # back to back passes: one span
                run._left_add("why", i * 0.06, i * 0.06 + 0.06)
            self.assertEqual(len(run._LEFT["why"]), 1)


HARNESS_ENV = run.HARNESS_ENV  # T-3625: the names a test class may inherit. Any other name Sampo reads is kept from it


class EnvClassified(unittest.TestCase):
    def test_task_context_lane_budget_and_idle_capture_do_not_reach_child_fixtures(self):
        keys = [prefix + suffix for prefix in ("SAMPO_", "FOREMAN_")
                for suffix in ("TASK", "LANE_TOKEN_BUDGET", "CAPTURE_IDLE", "SHADOW_MEASURE", "NO_AUTOUPDATE", "FIRST_REVIEW",
                               "LOCAL_ONLY", "SUPERVISE", "AUDIT_REVIEW", "CONFIG_DIR", "EXAM_RUN", "FACTORY_BIND_ROOTS",
                               "IMPLIED", "LAND_WALL_S", "MERGE_PRIO", "NIGHT_EVERY_H", "PROOF_ORIGIN", "REVIEW_PILOTS",
                               "SPEC_GATES", "WORKER_SCOPE", "HOLD_FILING", "LAND_MUTATE", "LAND_MUTATE_SECONDS")]
        with mock.patch.dict(os.environ, dict.fromkeys(keys, "1")):
            self.assertFalse(set(keys).intersection(run.child_env(_CACHE)))

    def test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name(self):  # T-3625
        import re
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        pat = re.compile(r"""["'](?:FOREMAN|SAMPO)_([A-Z0-9_]+)["']""")  # any literal: environ, env.get, _env(...)
        found = set()
        for sub in run.CODE_DIRS:
            for d, _, files in os.walk(os.path.join(root, sub)):
                for f in files:
                    try:
                        with open(os.path.join(d, f), encoding="utf-8") as fh:
                            found |= set(pat.findall(fh.read()))
                    except (OSError, UnicodeDecodeError):
                        pass
        self.assertTrue(found, "the scan found nothing: its pattern is stale")
        # T-12264: a new name needs no entry: in neither list, it is kept from the tests as an operator switch is
        with mock.patch.dict(os.environ, {p + n: "the caller's" for n in found for p in ("SAMPO_", "FOREMAN_")}):
            env = run.child_env(_CACHE)
        reach = {k.split("_", 1)[1] for k, v in env.items() if v == "the caller's" and k.startswith(("SAMPO_", "FOREMAN_"))}
        self.assertEqual(sorted(reach - HARNESS_ENV), [], "it changes what a test does: keep it out, or name it in run.HARNESS_ENV")
        self.assertEqual(sorted(HARNESS_ENV & run.OPERATOR_SWITCHES), [], "a name is in one list")

    def test_a_setting_added_to_the_library_is_kept_from_the_tests_with_no_list_edited(self):  # T-12264
        with tempfile.TemporaryDirectory() as top:
            for d in ("tests", "lib/sampo"):
                os.makedirs(os.path.join(top, d))
            with open(os.path.join(top, "lib", "sampo", "new.py"), "w") as f:
                f.write("import os\nON = os.environ.get('SAMPO_BRAND_NEW')\n")
            caller = dict.fromkeys(("SAMPO_BRAND_NEW", "FOREMAN_BRAND_NEW", "SAMPO_NOT_READ", "SAMPO_TODAY"), "1")
            with mock.patch.object(run, "HERE", os.path.join(top, "tests")), mock.patch.dict(os.environ, caller):
                self.assertEqual(run.new_switches(), {"BRAND_NEW"})
                env = run.child_env(_CACHE)
                with mock.patch.object(os, "walk", side_effect=AssertionError("read once a process")):
                    run.new_switches()
        self.assertFalse({"SAMPO_BRAND_NEW", "FOREMAN_BRAND_NEW"} & env.keys())
        self.assertLessEqual({"SAMPO_NOT_READ", "SAMPO_TODAY"}, env.keys(), "a test's own names still reach it")
        with mock.patch.object(os, "walk", side_effect=AssertionError("the library is read only for an unknown name")):
            self.assertEqual(run.new_switches({"SAMPO_TODAY": "1", "FOREMAN_LOAD_GATE": "1", "HOME": "/x"}), set())


class RemoteRed(unittest.TestCase):  # GR-1: a worker's error text is kept masked, and for this user alone
    def test_the_kept_text_holds_no_secret_and_only_the_user_reads_it(self):
        token, key = "Zk3" + "9aQ1x7Lm2Rt5" * 3, "sk-ant-" + "api03-" + "Ab3" * 12
        text = f"Traceback\nAssertionError: 'Bearer {token}' != ''\nkey={key}\nat 10.1.2.3:22 and [fe80::1a2b]:443\nRan 3 tests in 0.1s\n"
        with tempfile.TemporaryDirectory() as cache, mock.patch.object(run, "_cache_dir", return_value=cache):
            folder = os.path.join(cache, "remote-red")
            path = os.path.join(folder, "test_x.Y.box.err")
            os.makedirs(folder, mode=0o755)  # left by an earlier run, wider
            with open(path, "w") as f:
                f.write("old, longer than the new text" * 40)
            os.chmod(path, 0o644)
            run._keep_remote_red("test_x.Y", "box", text)
            with open(path) as f:
                kept = f.read()
            for secret in (token, key, "10.1.2.3", "fe80"):
                self.assertNotIn(secret, kept)
            self.assertIn("AssertionError", kept)
            self.assertIn("Ran 3 tests", kept)
            self.assertEqual([os.stat(x).st_mode & 0o777 for x in (folder, path)], [0o700, 0o600])
            os.unlink(path)
            os.symlink(os.path.join(cache, "elsewhere"), path)
            run._keep_remote_red("test_x.Y", "box", text)
            self.assertFalse(os.path.exists(os.path.join(cache, "elsewhere")), "a link is never written through")


class ChildEnv(unittest.TestCase):
    def test_an_operator_claude_config_never_overrides_the_fixture_home(self):
        from helpers import SampoTestCase
        launcher_config = SampoTestCase.safe_config_dir(self)
        with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=launcher_config):
            env = run.child_env(_CACHE)
            self.assertFalse("CLAUDE_CONFIG_DIR" in env, "child kept the launcher configuration")
            self.assertEqual(os.environ["CLAUDE_CONFIG_DIR"], launcher_config)

    def test_the_commands_a_test_starts_are_told_this_runs_folder_for_compiled_modules(self):  # T-14719
        for prefix in ("/mine", None):
            with mock.patch.object(run, "pyc_prefix", return_value=prefix), \
                    mock.patch.dict(os.environ, RUNPY_PYC="/outer-run"):
                env = run.child_env(_CACHE)
            self.assertEqual(env.get("RUNPY_PYC"), prefix and f"/mine\n{os.path.join(os.path.dirname(run.HERE), 'lib')}")

    def test_a_run_a_test_starts_does_not_stop_at_its_first_red(self):  # T-14728: the asker's own switch
        with mock.patch.dict(os.environ, FM_RUN_STOP_ON_RED="1", FM_RUN_PROOF_FIRST="test_calc.Calc",
                             FM_RUN_PROOF_UNIT="calc.py::f"):
            env = run.child_env(_CACHE)
            self.assertNotIn("FM_RUN_STOP_ON_RED", env)
            self.assertNotIn("FM_RUN_PROOF_FIRST", env)
            self.assertNotIn("FM_RUN_PROOF_UNIT", env)

    def test_code_check_cache_is_private_even_when_a_grandchild_drops_the_prefix(self):
        import subprocess
        with tempfile.TemporaryDirectory() as checkout, tempfile.TemporaryDirectory() as caches:
            with open(os.path.join(checkout, "probe_child.py"), "w") as f:
                f.write("VALUE = 7\n")
            with open(os.path.join(checkout, "probe_case.py"), "w") as f:
                f.write("import unittest, os, subprocess, sys\n"
                        "class Check(unittest.TestCase):\n"
                        "    def test_import(self):\n"
                        "        env = os.environ.copy()\n"
                        "        env.pop('PYTHONPYCACHEPREFIX', None)\n"
                        "        subprocess.check_call([sys.executable, '-c', 'import probe_child'], env=env)\n")
            # T-14694: `sampo check` sets the no-write flag too: without this each of its classes compiled every module again
            for harness, writes in (("other", True), ("other", False), ("fm-code", False), ("fm-code", True)):
                cache = os.path.join(caches, f"{harness}-{writes}")  # its own: a file of one case never answers for the next
                os.mkdir(cache)
                prefix = cache if writes else None
                with self.subTest(harness=harness, prefix=prefix), mock.patch.object(run, "pyc_prefix", return_value=prefix), \
                        mock.patch.dict(os.environ, FOREMAN_HARNESS=harness, PYTHONDONTWRITEBYTECODE="1"):
                    env = run.child_env(checkout)
                    env.pop("RUNPY_CPU", None)
                    env["RUNPY_TESTS"] = checkout
                    if not prefix:
                        env["PYTHONPYCACHEPREFIX"] = cache  # an inherited prefix is not the runner's own
                    self.assertEqual(env["PYTHONDONTWRITEBYTECODE"], "1")
                    subprocess.run([sys.executable, "-c", run.BOOT, "0", "-q", "probe_case"], env=env,
                                   cwd=checkout, check=True, capture_output=True)
                    self.assertFalse(os.path.exists(os.path.join(checkout, "__pycache__")))
                    self.assertEqual(any(n.startswith("probe_case.") for _, _, files in os.walk(cache) for n in files), writes)

    def test_cache_isolated_inside_the_class_even_with_a_runner_times_override(self):
        with tempfile.TemporaryDirectory() as parent, tempfile.TemporaryDirectory() as child:
            parent_times = os.path.join(parent, "run.times.json")
            with mock.patch.dict(os.environ, XDG_CACHE_HOME=parent, FM_TEST_TIMES=parent_times):
                env = run.child_env(child)
                with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(run, "_common", return_value="/repo"):
                    run.save_times({"test_calc.Calc": 1.0})
                    self.assertEqual(run.load_times(), {"test_calc.Calc": 1.0})
                    self.assertEqual(os.environ.get("XDG_CACHE_HOME"), parent)
                    fixture = os.path.join(child, "fixture")
                    with mock.patch.dict(os.environ, XDG_CACHE_HOME=fixture):
                        self.assertEqual(run._cache_dir(), os.path.join(fixture, "sampo", "run-cache"))
                    self.assertEqual(os.path.commonpath([run._cache_dir(), child]), child)
                    self.assertEqual(os.path.commonpath([run.times_path(), child]), child)
                self.assertEqual(run.times_path(), parent_times)
                self.assertEqual(os.listdir(parent), [])

    def test_cache_isolated_when_a_fixture_resolves_the_callers_cache_path(self):
        with tempfile.TemporaryDirectory() as parent, tempfile.TemporaryDirectory() as child:
            alias = os.path.join(child, "outer")
            os.symlink(parent, alias)
            with mock.patch.dict(os.environ, XDG_CACHE_HOME=alias):
                env = run.child_env(child)
            env["XDG_CACHE_HOME"] = os.path.realpath(alias)
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(run, "_common", return_value="/repo"):
                run.save_times({"test_calc.Calc": 1.0})
                self.assertEqual(os.listdir(parent), [])
                self.assertEqual(run.load_times(), {"test_calc.Calc": 1.0})
                self.assertEqual(os.path.commonpath([child, run.cache_path("/repo")]), child)

    def test_cache_isolated_when_the_class_drops_the_parent_xdg_override(self):
        with tempfile.TemporaryDirectory() as parent, tempfile.TemporaryDirectory() as child:
            with mock.patch.dict(os.environ, HOME=parent, XDG_CACHE_HOME=os.path.join(parent, "xdg")):
                env = run.child_env(child)
            env.pop("XDG_CACHE_HOME")
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(run, "_common", return_value="/repo"):
                run.save_times({"test_red.Red": 1.0})
                self.assertEqual(os.listdir(parent), [])
                self.assertEqual(run.load_times(), {"test_red.Red": 1.0})
                home = os.path.join(child, "fixture")
                with mock.patch.dict(os.environ, HOME=home):
                    self.assertEqual(run._cache_dir(), os.path.join(home, ".cache", "sampo", "run-cache"))

    @unittest.skipUnless(os.name == "posix", "coverage interpreters require POSIX")
    def test_cache_isolated_cover_python_neither_installs_nor_prunes_in_the_parent(self):
        with tempfile.TemporaryDirectory() as parent, tempfile.TemporaryDirectory() as child:
            top = os.path.join(parent, "sampo", "run-py")
            old = os.path.join(top, "old")
            os.makedirs(old)
            os.utime(old, (1, 1))
            with mock.patch.dict(os.environ, XDG_CACHE_HOME=parent):
                env = run.child_env(child)
            with mock.patch.dict(os.environ, env, clear=True):
                py = run.cover_python()
                self.assertIsNotNone(py)
                self.assertEqual(os.listdir(top), ["old"])
                self.assertTrue(py.startswith(os.path.join(child, "sampo", "run-py", "")), py)
                self.assertEqual(run.cover_python(), py)

    def test_automatic_scoring_is_off_in_test_children(self):
        with mock.patch.dict(os.environ, {"FOREMAN_AUTO_RANK": "daily"}):
            self.assertEqual(run.child_env("/tmp/x").get("FOREMAN_AUTO_RANK"), "off")

    def test_the_callers_session_and_terminal_never_reach_a_test_class(self):
        # T-14694: a run started by a live session failed three classes that a plain shell and CI pass: a session may not lift
        # the user's pause, which its fixtures had set, and a Stop in a tmux pane loads more modules
        caller = {"CLAUDE_CODE_SESSION_ID": "live", "CLAUDE_CODE_BRIDGE_SESSION_ID": "live", "TMUX": "/tmp/fixture,1,0",
                  "TMUX_PANE": "%99"}
        with mock.patch.dict(os.environ, caller):
            env = run.child_env("/tmp/x")
            self.assertEqual({k for k in caller if k in env}, set())
            self.assertEqual({k: os.environ[k] for k in caller}, caller, "the runner keeps its own")

    def test_operator_switches_never_reach_a_test_class(self):  # T-3625: a runner's FOREMAN_LOAD_GATE=0 failed LoadGates
        keep = {"FOREMAN_LOAD_GATE": "0", "FOREMAN_FULL_GATE": "1", "SAMPO_SLOT_PRIORITY": "9", "SAMPO_LOAD_GATE": "0",
                "FOREMAN_SENTINEL": "1", "FOREMAN_NO_BACKGROUND": "1", "SAMPO_SLOT": "3", "FOREMAN_HOME": "/x/alice"}
        keep.update(SAMPO_SPAWN_MEM_GB="100", FOREMAN_SPAWN_LOAD_PER_CPU="0.5")
        keep["SAMPO_UNMETERED_MODEL_URL"] = "http://127.0.0.1:8792"
        keep["PIP_QUIET"] = "1"  # another tool's variable of the same tail is not Sampo's switch
        saved = {k: os.environ.get(k) for k in keep}
        os.environ.update(keep)
        try:
            env = run.child_env("/tmp/x")
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        self.assertEqual({k for k in keep if k in env}, {"FOREMAN_HOME", "PIP_QUIET"})

    def test_every_child_keeps_its_state_read_only_never_a_fallback_copy(self):  # T-13534: a class with no FOREMAN_HOME of its own
        # (test_doctor's _TmpDir) reads the real home; in Claude Code's sandbox the default is unwritable, so state_dir()
        # copied the whole state (59 GB) into the class's TMPDIR and filled /tmp. T-3222's switch keeps it read-only.
        saved = os.environ.get("FOREMAN_STATE_FALLBACK")
        os.environ["FOREMAN_STATE_FALLBACK"] = "1"  # a caller's value never reaches a class
        try:
            env = run.child_env("/tmp/x")
        finally:
            if saved is None:
                os.environ.pop("FOREMAN_STATE_FALLBACK", None)
            else:
                os.environ["FOREMAN_STATE_FALLBACK"] = saved
        self.assertEqual(env["FOREMAN_STATE_FALLBACK"], "0")

    def test_a_class_scratch_root_is_its_own_temp_folder_never_the_real_cache(self):  # T-9185 review: no test pinned this
        saved = os.environ.get("FOREMAN_SCRATCH_ROOT")
        os.environ["FOREMAN_SCRATCH_ROOT"] = "/home/someone/.cache/sampo-scratch-1000"  # a shell's real root must not leak in
        try:
            env = run.child_env("/tmp/x")
        finally:
            if saved is None:
                os.environ.pop("FOREMAN_SCRATCH_ROOT", None)
            else:
                os.environ["FOREMAN_SCRATCH_ROOT"] = saved
        self.assertEqual(env["FOREMAN_SCRATCH_ROOT"], os.path.join("/tmp/x", "scratch"))
        self.assertEqual(env["TMPDIR"], "/tmp/x")


ORIGIN_USE = "import os, sys, unittest\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))\n"
ORIGIN_ONE = ORIGIN_USE + "import mod_a\nclass One(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue(mod_a.A)\n"
ORIGIN_TWO = ORIGIN_USE + "import mod_b\nclass Two(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue(mod_b.B)\n"
ORIGIN_THREE = ORIGIN_USE + "class Three(unittest.TestCase):\n    def test_a(self):\n        self.assertFalse(os.path.exists({flag!r}))\n"
REUSED = re.compile(r"run\.py: reused from a green run at the same code \((\w+)\): ([\w.]+(?:, [\w.]+)*)(?:, \+(\d+) more)?")


class ClosureReuse(unittest.TestCase):
    """T-6006: a class run on the builder's tree is reused by the land gate, the behind verify and the ship while its
    import closure (what it read) is unchanged: the second run is skipped and named on stderr, tagged with its origin.
    A class whose closure changed always runs, and every site that runs the suite names its origin or is listed."""
    RUNS_TEST_RUNNER = True

    def repo(self, sample=0.0, three=False):
        """A scratch repo (run.py, runcover.py, two classes with a library module each; `three` adds a class that fails
        while a flag file outside the repo exists); go(*names, origin=, cwd=, **env) runs run.py there: (exit code,
        stderr). The cache is the scratch's own, shared by its worktrees. Its run.py has the resample set to `sample`
        (0: a reuse is never drawn for a rerun, so a test is deterministic)."""
        import subprocess
        from test_run_cache import scratch, outer
        top = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, top, True)
        d = os.path.join(top, "repo")
        tests = os.path.join(d, "plugin", "tests")
        os.makedirs(tests)
        shutil.copy(os.path.join(run.HERE, "runcover.py"), os.path.join(tests, "runcover.py"))
        with open(os.path.join(run.HERE, "run.py"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("\nSAMPLE = 0.1 ", text)
        with open(os.path.join(tests, "run.py"), "w", encoding="utf-8") as f:
            f.write(text.replace("\nSAMPLE = 0.1 ", f"\nSAMPLE = {sample} ", 1))
        self.flag = os.path.join(top, "flag")
        files = {"plugin/lib/mod_a.py": "A = 1\n", "plugin/lib/mod_b.py": "B = 1\n", "README.md": "hi\n",
                 "plugin/tests/test_one.py": ORIGIN_ONE, "plugin/tests/test_two.py": ORIGIN_TWO}
        if three:
            files["plugin/tests/test_three.py"] = ORIGIN_THREE.format(flag=self.flag)
        scratch(d, files)
        self.cache = os.path.join(top, "cache")
        base = outer(XDG_CACHE_HOME=self.cache, FOREMAN_SLOTS="0", FM_TEST_TIMES=os.path.join(top, "t.json"))
        for k in ("SAMPO_RUN_ORIGIN", "FOREMAN_RUN_ORIGIN"):
            base.pop(k, None)

        def go(*names, origin=None, cwd=None, **env):
            e = dict(base, **env)
            if origin:
                e["SAMPO_RUN_ORIGIN"] = origin
            r = subprocess.run([sys.executable, os.path.join(cwd or d, "plugin", "tests", "run.py"), *names],
                               capture_output=True, text=True, timeout=300, env=e, cwd=cwd or d)
            return r.returncode, r.stderr
        return top, d, go

    def commit(self, d, path, text, mode="a"):
        import subprocess
        with open(os.path.join(d, path), mode) as f:
            f.write(text)
        subprocess.run(["git", "-C", d, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qam", "edit"],
                       check=True, capture_output=True)

    def worktree(self, top, d, name="land"):
        import subprocess
        wt = os.path.join(top, name)
        subprocess.run(["git", "-C", d, "worktree", "add", "-q", "-b", name, wt], check=True, capture_output=True)
        return wt

    def reused(self, go, **kw):
        """(origin, classes named, stderr) of a run that reused a class (the scratch's resample is 0: always the first)."""
        code, err = go(**kw)
        self.assertEqual(code, 0, err)
        m = REUSED.search(err)
        self.assertTrue(m, "no class was reused:\n" + err)
        return m[1], set(m[2].split(", ")), err

    def test_matching_records_stops_at_the_first_current_row_and_keeps_its_cost(self):
        value = mock.Mock(home_inputs="fixture", side_effect={"now": "v1", "old": "v0"}.__getitem__)
        newest = [run.digest(["now"], value), 4, ["now"], [11, 1]]
        older = [run.digest(["old"], value), 8, ["old"], [22, 2], True]
        value.reset_mock()
        matches, keys = run._matching_records(["A", "B"], {"A": [newest, older]}, value)
        self.assertEqual(matches, {"A": newest})
        self.assertEqual(keys, {"A": newest[0]})
        value.assert_called_once_with("now")

    def test_matching_records_distinguishes_the_join_key_and_an_older_green_after_a_change(self):
        files = {"x": "one", "y": "two"}
        value = mock.Mock(home_inputs="fixture", side_effect=files.__getitem__)
        newest = ["stale", 4, ["x", "y"]]
        repeat = ["older", 5, ["x", "y"]]
        pinned = [run.digest(["y", "x"], value), 8, ["y", "x"], None, True]
        recs = {"A": [newest, repeat, pinned]}
        join = run.digest(["x", "y"], value)
        value.reset_mock()
        matches, keys = run._matching_records(["A"], recs, value)
        self.assertEqual(matches, {"A": pinned})
        self.assertEqual(keys, {"A": join})
        self.assertNotEqual(join, pinned[0])
        self.assertEqual(value.call_args_list, [mock.call(k) for k in ("x", "y", "y", "x")])
        files["x"] = "changed"
        matches, keys = run._matching_records(["A"], recs, value)
        self.assertEqual(matches, {})
        self.assertNotEqual(keys["A"], join)

    def test_a_changed_runner_makes_every_record_stale(self):  # T-4897, T-7582
        import hashlib
        import helpers  # noqa: F401 - standalone class runs need plugin/lib on sys.path
        with open(run.__file__, "rb") as f:
            self.assertEqual(run.RUNNER_SUM, hashlib.sha1(f.read()).hexdigest(), "the runner's own bytes")
        with tempfile.TemporaryDirectory() as parent:
            value = run.values(parent, {})
            now = run.digest([], value)
            self.assertEqual(now, run.digest([], value))
            with mock.patch.object(run, "RUNNER_SUM", "another runner"):
                self.assertNotEqual(now, run.digest([], value))

    def test_home_fingerprint_is_read_only_and_preserves_the_cache_key_order(self):
        import helpers  # noqa: F401
        import fmguard
        import json
        from sampo import core
        with open(run.__file__, encoding="utf-8") as src:
            self.assertEqual(fmguard._runner_moves(src.read()), set())
        keys = ("HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME",
                "GIT_CEILING_DIRECTORIES", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM")
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"HOME": home}):
            expected = [os.environ.get(key) for key in keys]
            for snapshot in (run.home_inputs, core.home_inputs):
                self.assertEqual(json.loads(snapshot())[0], expected)

    def test_runner_and_full_suite_take_the_same_home_snapshot_once_per_tree(self):
        import helpers  # noqa: F401 - standalone class runs need plugin/lib on sys.path
        from sampo import core
        with tempfile.TemporaryDirectory() as parent, mock.patch.dict(os.environ, {"HOME": parent}):
            self.assertEqual(run.home_inputs(), core.home_inputs())
            before = run.values(parent, {})
            old = run.digest([], before)
            with open(os.path.join(parent, ".git"), "w") as f:
                f.write("gitdir: elsewhere")
            self.assertEqual(run.home_inputs(), core.home_inputs())
            after = run.values(parent, {})
            with mock.patch.object(run, "home_inputs", side_effect=AssertionError("per-class home walk")):
                self.assertEqual(run.digest([], before), old)
                self.assertNotEqual(run.digest([], after), old)

    def test_home_and_parent_git_changes_cannot_reuse_a_green_class(self):
        # T-14394: zero sampling in the scratch runner, so a stale green is deterministic.
        top, d, go = self.repo()
        parent = os.path.join(top, "outside")
        home = os.path.join(parent, "one")
        other = os.path.join(parent, "two")
        for path in (home, other):
            os.makedirs(path)
        self.commit(d, "plugin/tests/test_one.py", ORIGIN_USE +
                    "class One(unittest.TestCase):\n    def test_home(self):\n"
                    "        home = os.environ['HOME']\n"
                    "        self.assertEqual(os.path.basename(home), 'one')\n"
                    "        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(home), '.git')))\n"
                    "        self.assertEqual(os.environ['XDG_CONFIG_HOME'], home)\n", mode="w")
        def probe(h, config):
            return go("test_one", HOME=h, XDG_CONFIG_HOME=config)
        code, message = probe(home, home)
        self.assertEqual(code, 0, message)
        self.assertRegex(probe(home, home)[1], REUSED)
        for cause, h, conf in (("HOME", other, home), ("XDG_CONFIG_HOME", home, other), ("git", home, home)):
            with self.subTest(cause=cause):
                if cause == "git":
                    os.mkdir(os.path.join(parent, ".git"))
                code, message = probe(h, conf)
                self.assertNotEqual(code, 0, message)
                self.assertIn("FAIL: test_home", message)

    def test_a_class_green_on_the_builders_tree_is_reused_and_named_by_land_and_verify(self):
        top, d, go = self.repo()
        self.assertEqual(go("test_one", "test_two")[0], 0)  # the builder's run: the classes' closures are recorded
        wt = self.worktree(top, d)  # the land's scratch tree: another folder of the same repo
        self.commit(wt, "README.md", "more\n")  # main moved on by a file no class reads
        for origin, env in (("land", {}), ("verify", {"SAMPO_CACHE_FULL": "1"})):
            with self.subTest(origin=origin):
                got, names, err = self.reused(go, origin=origin, cwd=wt, **env)
                self.assertEqual(got, origin)
                self.assertTrue(names and all(n.endswith((".One", ".Two")) for n in names), names)
                self.assertRegex(err, rf"skipped {len(names)} classes green at the same code")

    def test_a_class_whose_closure_changed_runs_and_is_never_reused(self):
        top, d, go = self.repo()
        go("test_one", "test_two")
        wt = self.worktree(top, d)
        self.commit(wt, "plugin/lib/mod_b.py", "B = 1\nedited = 1\n", mode="w")  # only test_two's closure moved
        code, err = go(origin="land", cwd=wt)
        self.assertEqual(code, 0, err)
        m = REUSED.search(err)
        self.assertFalse(m and any(n.endswith(".Two") for n in m[2].split(", ")), "the changed class ran:\n" + err)
        self.assertNotRegex(err, r"skipped 2 classes", err)

    def test_a_class_a_change_turned_red_fails_the_land_and_the_ship_whatever_the_cache_holds(self):
        top, d, go = self.repo()
        go("test_one", "test_two")
        wt = self.worktree(top, d)
        self.commit(wt, "plugin/lib/mod_b.py", "B = 0\n", mode="w")  # test_two asserts mod_b.B
        for origin, env in (("land", {}), ("verify", {"SAMPO_CACHE_FULL": "1"}), ("ship", {})):
            for _ in range(2):  # the second run finds a red record, not a green one
                code, err = go(origin=origin, cwd=wt, **env)
                self.assertNotEqual(code, 0, origin + "\n" + err)
                m = REUSED.search(err)
                self.assertFalse(m and any(n.endswith(".Two") for n in m[2].split(", ")), err)

    def test_a_class_red_at_these_inputs_after_its_green_runs_and_is_never_reused(self):
        """T-6006 review: green at a digest, then red at the same digest (an input outside the closure moved: a flag file
        the class checks): the cache still holds the green, the run records hold the red. Neither the land nor the
        verify's full gate may take the old green."""
        top, d, go = self.repo(three=True)
        self.assertEqual(go("test_three")[0], 0)  # green, cached at its digest
        self.assertEqual(go("test_three", origin="land")[0], 0)  # and the land reuses it
        open(self.flag, "w").close()
        code, err = go()  # a plain full run runs every class: red at the same digest; the green record stays
        self.assertNotEqual(code, 0, err)
        for origin, env in (("land", {}), ("verify", {"SAMPO_CACHE_FULL": "1"})):
            with self.subTest(origin=origin):
                code, err = go(origin=origin, **env)
                self.assertNotEqual(code, 0, "the class was taken from its green record:\n" + err)
                m = REUSED.search(err)
                self.assertFalse(m and any(n.endswith(".Three") for n in m[2].split(", ")), err)

    def test_the_resample_of_a_reuse_is_the_runs_own_not_the_origins(self):
        """The land in a lane tree keeps the lane's 0% resample (T-5588); the verify's full gate keeps its 10%: here set to
        1, so it reruns every class it would reuse."""
        top, d, go = self.repo(sample=1.0)
        go("test_one", "test_two")
        wt = self.worktree(top, d)
        self.reused(go, origin="land", cwd=wt)
        _, err = go(origin="verify", cwd=wt, SAMPO_CACHE_FULL="1")
        self.assertNotIn("reused from a green run", err)

    def test_only_the_land_skips_on_a_full_run_the_ship_and_the_verify_without_its_switch_run_every_class(self):
        top, d, go = self.repo()
        go("test_one", "test_two")
        for kw in ({}, {"origin": "builder"}, {"origin": "verify"}, {"origin": "ship"}, {"origin": "probe"}, {"origin": "martian"}):
            with self.subTest(**kw):
                for _ in range(2):
                    code, err = go(**kw)
                    self.assertEqual(code, 0, err)
                    self.assertNotIn("reused from a green run", err, "a plain full run, a probe or an uncached verify runs every class")
        _, err = go(origin="land", SAMPO_NO_TEST_CACHE="1")
        self.assertNotIn("reused from a green run", err, "the cache's off switch still wins")
        _, err = go("test_one", "-k", "test_a", origin="land")
        self.assertNotIn("reused from a green run", err, "part of a class never skips")

    def test_each_run_records_its_origin_its_cpu_and_the_classes_it_reused_in_the_log_and_the_record(self):
        import json
        import subprocess
        top, d, go = self.repo()
        go("test_one", "test_two")
        self.reused(go, origin="land")
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": self.cache}):
            rows = run.read_cpu_log(os.path.realpath(os.path.join(d, ".git")))
        self.assertEqual([r["origin"] for r in rows][:2], ["builder", "land"])
        last = [r for r in rows if r["origin"] == "land"][-1]
        self.assertGreater(last["cpu_s"], 0)
        self.assertGreaterEqual(last["reused"], 1)
        self.assertIn("saved_cpu_s", last)
        r = subprocess.run([sys.executable, os.path.join(d, "plugin", "tests", "run.py"), "--last", "--json"], cwd=d,
                           capture_output=True, text=True, env=dict(os.environ, XDG_CACHE_HOME=self.cache))
        rec = json.loads(r.stdout)
        self.assertEqual(rec["origin"], "land")
        self.assertGreater(rec["cpu_s"], 0)
        self.assertTrue(rec["reused"] and set(rec["reused"]) <= {"test_one.One", "test_two.Two"}, rec)

    def test_the_log_keeps_its_newest_half_when_it_grows_past_its_cap_and_skips_a_torn_line(self):
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        common = os.path.join(home, ".git")
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": home}), mock.patch.object(run, "CPU_LOG_MAX", 2000):
            for i in range(60):
                run.log_cpu(common, {"t": i, "origin": "land", "cpu_s": 1.0})
            rows = run.read_cpu_log(common)
            self.assertLess(len(rows), 60)
            self.assertEqual(rows[-1]["t"], 59, "the newest row is the one kept")
            self.assertEqual([r["t"] for r in rows], sorted(r["t"] for r in rows))
            with open(run.cpu_log_path(common), "a") as f:
                f.write('{"t": 7, "orig\n')
            self.assertEqual(len(run.read_cpu_log(common)), len(rows))

    def test_the_cache_prune_takes_a_stale_repos_cpu_log_and_lock_and_keeps_the_fresh_and_held_ones(self):
        """T-6006: the CPU log and its lock sit in the run-cache folder under the repo's key; a save prunes them by age
        like the rest, and a lock a holder just touched (the log's trim) is not pruned from under it."""
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        old = time.time() - run.PRUNE_S - 3600
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": home}):
            mine, other = os.path.join(home, "a" * 16 + ".git"), os.path.join(home, "b" * 16 + ".git")
            stale = run.cpu_log_path(other)
            run.log_cpu(other, {"t": 1, "origin": "land", "cpu_s": 1.0})
            fresh = run.cpu_log_path(mine)
            run.log_cpu(mine, {"t": 2, "origin": "land", "cpu_s": 1.0})
            self.assertTrue(os.path.exists(stale + ".lock") and os.path.exists(fresh + ".lock"))
            for q in (stale, stale + ".lock"):
                os.utime(q, (old, old))
            os.utime(fresh + ".lock", (old, old))  # a lock a holder touches on taking it is fresh again
            with run._cache_lock(fresh):
                target = os.path.join(os.path.dirname(fresh), "c" * 16 + ".json")
                run.save_cache(target, {}, run.load_cache(target)[0])
            self.assertFalse(os.path.exists(stale), "a repo's CPU log unused as long as its cache goes with it")
            self.assertFalse(os.path.exists(stale + ".lock"))
            self.assertTrue(os.path.exists(fresh) and os.path.exists(fresh + ".lock"))

    def test_a_log_that_cannot_be_written_says_so_in_its_own_words_and_never_fails_the_run(self):
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        blocker = os.path.join(home, "file")
        open(blocker, "w").close()  # a cache folder under a file: nothing can be made there
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": blocker}), mock.patch("sys.stderr", buf):
            run.log_cpu(os.path.join(home, ".git"), {"t": 1, "origin": "land", "cpu_s": 1.0})
        self.assertIn("the CPU log was not written", buf.getvalue())
        self.assertNotIn("run record", buf.getvalue())

    def test_every_site_that_runs_the_suite_names_its_origin_or_is_listed_with_its_reason(self):
        """The class sweep: each function of the library that calls run_command is an origin site (every call names the
        origin, and run.py consults the closure-hash reuse for it) or sits in a list that says why it need not."""
        import ast
        import glob
        lib = os.path.join(os.path.dirname(run.HERE), "lib", "sampo")
        sites = {("train.py", "_run"): "land", ("train.py", "_shape_run"): "land",  # _run holds the gate's nested run1
                 ("train.py", "_base_red_once"): "probe", ("train.py", "_union_proof"): "probe", ("train.py", "_probe_once"): "probe",
                 ("train.py", "speculate"): "probe",  # T-12194: the shadow gate cannot land a lane
                 ("train.py", "_model_tests"): "probe",  # the train proves a local proposal on its scratch tree
                 ("train.py", "_fresh_run"): "probe",  # T-10727: a waiting lane's own tests on the merged tree: a probe, run fresh
                 ("fastmerge.py", "_run"): "land",  # T-10590: the quick land's side-by-side runs reuse as the gate does
                 ("fastmerge.py", "_run_trunk"): "probe",  # but trunk's own side runs fresh: it finds what is red there
                 ("fastmerge.py", "_shape_at"): "probe",  # T-13167: the out-of-band shape run on trunk, fresh, as trunk's side
                 ("lanes.py", "_pm_behind_run"): "verify",
                 ("lanes.py", "_pm_first_run"): "verify", ("lanes.py", "_pm_green_at"): "verify",
                 ("lanes.py", "_pm_cmd_at"): "verify", ("lanes.py", "_pm_judge"): "verify",
                 ("lanes.py", "_pm_failed_at"): "verify",  # T-9594: a first parent's red classes alone, named
                 ("lanes.py", "_pm_known_rerun"): "verify",  # T-6573: trunk's known red classes alone before a sweep
                 ("release.py", "_rerun_red"): "ship", ("release.py", "_affected_first"): "ship",
                 ("release.py", "_remaining_checks"): "ship",
                 ("release.py", "clean_export_smoke"): "probe",  # T-10416: a fresh sample gives no ship credit
                 ("release.py", "_red_first_runs"): "ship",  # T-6196: a ship's recorded-red rerun (T-6831)
                 ("release.py", "_red_first"): "ship"}  # T-7502: a red trunk's last red classes run alone before the suite
        found, bad = {}, []
        for path in sorted(glob.glob(os.path.join(lib, "*.py"))):
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            fns = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            fns += [m for n in tree.body if isinstance(n, ast.ClassDef) for m in n.body
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
            for fn in fns:
                calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)
                         and getattr(n.func, "attr", getattr(n.func, "id", "")) == "run_command"]
                if not calls:
                    continue
                key = (os.path.basename(path), fn.name)
                found[key] = calls
                for n in calls if key in sites else ():
                    got = next((k.value.value for k in n.keywords if k.arg == "origin" and isinstance(k.value, ast.Constant)), None)
                    if got != sites[key]:
                        bad.append(f"{key[0]}:{n.lineno} {key[1]}: run_command must pass origin={sites[key]!r}")
        own = ("the builder's or the accept check's own run in the lane's tree (check, prove, close, resume): the default origin, "
               "the run that records the classes the others reuse")
        given = "runs a command a person, a task or a probe gave it (evidence, bench, smoke, docs, repro), not the suite for a lane's land, verify or ship"
        verify = "the verify's side runs (a failing class on base, a cross check): they name classes and run with a name list, which reuses on its own"
        git = ("asks git or the forge a question (status, log, the default branch, a ref, the request's open call), a git answer with "
               "no test command in it, so no lane's suite runs")
        from helpers import site_marks
        listed = {
            git: {("outsideeyes.py", "_repo"), ("pr.py", "default_branch"), ("pr.py", "open_pr")},
            own: {("cli.py", f) for f in ("_close_affected", "_shape_run_stands_in", "_cmd_check", "_check_affected",
                                           "_task_finish_body", "task_prove", "_fixture_check", "task_prove_same", "_run_at",
                                           "_repeat_runs", "cmd_resume", "_check_lock", "cmd_sentinel", "cmd_quiet",
                                           "_changelog_reads_clean", "_run_reached")},  # T-12039: the shape run a close falls back to is its own
            verify: {("lanes.py", f) for f in ("_fails_on_base", "_failing", "_verify")},
            given: {("cli.py", f) for f in ("task_hypo", "task_assume", "task_packet", "_bench", "_finding_run")}
            | set(LISTED_GIVEN) | set(site_marks("own-run")),  # T-10739: a new site writes # own-run: WHY on its def line
        }
        flat = set().union(*listed.values())
        self.assertFalse(flat & set(sites), "a site is an origin site or listed, not both")
        for key in sorted(set(found) - set(sites) - flat):
            bad.append(f"{key[0]} {key[1]} calls run_command and is neither an origin site nor marked: pass origin=, or say so "
                       "with # own-run: WHY on its def line when it never runs a lane's suite")
        for key in sorted((set(sites) | flat) - set(found)):
            bad.append(f"{key[0]} {key[1]} is listed here but no longer calls run_command: drop it")
        self.assertEqual(bad, [], "\n".join(bad))
        with open(os.path.join(lib, "release.py"), encoding="utf-8") as f:  # the ship's own streamed run is a Popen
            body = next(n for n in ast.walk(ast.parse(f.read())) if isinstance(n, ast.FunctionDef) and n.name == "_run_test")
        self.assertTrue(any(isinstance(n, ast.Attribute) and n.attr == "ORIGIN_ENV" for n in ast.walk(body)),
                        "release._run_test starts `sampo check` for the ship: its environment names the origin")
        self.assertEqual(set(sites.values()) | {"builder"}, set(run.ORIGINS))
        self.assertEqual(set(run.REUSING), {"land"}, "the ship's run stays full (lanes.pm_cmd): it never takes a reuse")


LISTED_GIVEN = (
    ("ambient.py", "run"), ("bench.py", "_grade"), ("bench.py", "stranger"), ("big.py", "_in_scratch"), ("change.py", "cmd_spec"),
    ("eco.py", "adopt"), ("hooks.py", "_onwrite"), ("incident.py", "_open"), ("long.py", "_passed"),
    ("mandate.py", "drift"), ("pr.py", "_retest"), ("rune.py", "export"), ("smoke.py", "_other_checks"), ("stack.py", "_red"),
    ("debug.py", "cmd_whyred"), ("debug.py", "cmd_record"),
    ("prove.py", "_pick"), ("prove.py", "_untested"), ("prove.py", "_parses"), ("prove.py", "_flaky"), ("prove.py", "_recheck"),
    ("prove.py", "_written"), ("prove.py", "docs_proof"),
    # T-3887: the repro command of `sampo prove --at --run` (the guard reads it) and the tree's own suite with one operator
    # turned: each on a throwaway copy, in a tree the user said yes to; its result is a finding's proof, no lane's gate
    ("prove.py", "_repro"), ("prove.py", "_no_part"), ("prove.py", "_survivor"),
    ("lanes.py", "_confirm_passes"),  # T-2545: a race side's frozen check once more, after guard_stored; it only drops a lucky pass
    ("queueprune.py", "_rerun"),  # T-6857: reruns a stored task check on trunk, not the suite
    ("lanes.py", "verify_at_head"))  # T-6063: a task's own criteria, run on a clean HEAD checkout when a brief is written


class KillPathErrors(unittest.TestCase):
    """T-4897: a class's process group is killed by kill_group: ESRCH and EPERM mean nothing is left to kill and say
    nothing; any other errno is said on stderr with the pgid and never raised or swallowed."""

    def kill(self, err):
        from unittest import mock
        with mock.patch.object(run.os, "killpg", side_effect=err) as kp, contextlib.redirect_stderr(io.StringIO()) as e:
            run.kill_group(4242)
        self.assertEqual(kp.call_args.args, (4242, run.signal.SIGKILL))
        return e.getvalue()

    def test_a_group_already_gone_or_not_ours_says_nothing(self):
        import errno
        self.assertEqual(self.kill(OSError(errno.ESRCH, "No such process")), "")
        self.assertEqual(self.kill(PermissionError(errno.EPERM, "Operation not permitted")), "")

    def test_any_other_errno_is_said_with_its_pgid_and_not_raised(self):
        import errno
        for code in (errno.EINVAL, errno.EACCES, errno.EIO):
            said = self.kill(OSError(code, os.strerror(code)))
            self.assertIn("killpg(4242, SIGKILL) failed: errno %d" % code, said)

    def test_a_killed_class_group_takes_the_same_rule(self):
        import errno
        from unittest import mock
        with mock.patch.object(run.os, "killpg", side_effect=OSError(errno.EIO, "io")), \
                contextlib.redirect_stderr(io.StringIO()) as e:
            run.kill_group(7)
        self.assertIn("errno %d" % errno.EIO, e.getvalue())


class FallbackMarkerLeak(unittest.TestCase):
    """T-4941: a run that creates, removes or changes a real-home state-fallback marker fails and names it; a run that
    leaves them alone is judged by its own result."""

    def setUp(self):
        from unittest import mock
        self.tmp = tempfile.mkdtemp(prefix="fmtest-t4941-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        env = mock.patch.dict(os.environ, {"XDG_STATE_HOME": os.path.join(self.tmp, "xdg")})
        env.start()
        self.addCleanup(env.stop)
        self.marker = os.path.join(self.tmp, "xdg", "foreman", ".foreman-state.json")

    def run_with(self, body, code=0):
        from unittest import mock
        with mock.patch.object(run, "_run_main", side_effect=lambda: (body(), code)[1]), \
                contextlib.redirect_stderr(io.StringIO()) as e:
            got = run.main()
        return got, e.getvalue()

    def write(self):
        os.makedirs(os.path.dirname(self.marker), exist_ok=True)
        with open(self.marker, "w") as f:
            f.write('{"default": "/nonexistent-home/state"}')

    def test_a_run_that_creates_the_marker_fails_and_names_it(self):
        got, err = self.run_with(self.write)
        self.assertEqual(got, 1)
        self.assertIn(self.marker, err)
        self.assertIn("created by this run (T-4941)", err)

    @unittest.skipUnless(hasattr(os, "getuid"), "native fallback markers use the account UID")
    def test_a_run_that_creates_a_temp_fallback_marker_fails_and_names_it(self):
        temp = os.path.join(self.tmp, "tmpdir")
        with mock.patch.dict(os.environ, {"TMPDIR": temp, "TEMP": temp, "TMP": temp}):
            for name in ("sampo", "foreman"):
                self.marker = os.path.join(temp, f"{name}-state-{os.getuid()}", ".foreman-state.json")
                self.assertEqual(run._marker_paths().count(self.marker), 1)
                got, err = self.run_with(self.write)
                self.assertEqual(got, 1)
                self.assertIn(self.marker, err)

    @unittest.skipUnless(hasattr(os, "getuid"), "native fallback markers use the account UID")
    def test_a_folder_added_to_fastbuild_is_watched(self):
        with mock.patch.object(sys, "path", [run.sampo_helper().LIB, *sys.path]):
            from sampo import fastbuild
        extra = os.path.join(self.tmp, "added-folder")
        with mock.patch.object(fastbuild, "_marker_dirs", return_value=[extra]):
            self.assertEqual(run._marker_paths(), [os.path.join(extra, ".foreman-state.json")])

    @unittest.skipUnless(hasattr(os, "getuid"), "native fallback markers use the account UID")
    def test_the_watcher_covers_both_account_and_exported_homes(self):
        with mock.patch.object(sys, "path", [run.sampo_helper().LIB, *sys.path]):
            from sampo import fastbuild
        with mock.patch.dict(os.environ, {"HOME": self.tmp, "XDG_STATE_HOME": ""}):
            paths = run._marker_paths()
            for home in (fastbuild.account_home(), self.tmp):
                self.assertIn(os.path.join(home, ".local", "state", "sampo", ".foreman-state.json"), paths)

    def test_a_standalone_runner_keeps_the_xdg_check(self):
        with isolated_runner(self.tmp):
            got, err = self.run_with(self.write)
        self.assertEqual(got, 1)
        self.assertIn(self.marker, err)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "a FIFO needs POSIX")
    def test_a_nonregular_marker_is_reported_without_being_opened(self):
        os.makedirs(os.path.dirname(self.marker))
        with mock.patch.object(run, "_marker_paths", return_value=[self.marker]), \
                mock.patch.object(run.os, "open", side_effect=AssertionError("opening a FIFO could hang")):
            got, err = self.run_with(lambda: os.mkfifo(self.marker))
        self.assertEqual(got, 1)
        self.assertIn(self.marker, err)

    def test_a_run_ended_by_its_starter_going_names_the_markers_it_leaked(self):
        with mock.patch.object(run, "_MARKERS_BEFORE", run.real_markers()), mock.patch.object(run, "kill_orphans"), \
                mock.patch.object(run, "end_run"), mock.patch.object(run.os, "_exit") as ex, \
                contextlib.redirect_stderr(io.StringIO()) as e:
            self.write()
            run._starter_gone()
        ex.assert_called_once_with(1)
        self.assertIn(self.marker, e.getvalue())
        self.assertIn("created by this run (T-4941)", e.getvalue())

    def test_a_dead_starter_and_closed_report_pipe_still_end_the_run(self):
        def lose_parent():
            self.write()
            run._starter_gone()

        with mock.patch.object(run, "_run_main", side_effect=lose_parent), \
                mock.patch.object(run, "kill_orphans"), mock.patch.object(run, "end_run"), \
                mock.patch.object(run.os, "_exit", side_effect=SystemExit) as ex, \
                mock.patch.object(sys.stderr, "write", side_effect=BrokenPipeError), self.assertRaises(SystemExit):
            run.main()
        ex.assert_called_once_with(1)
        self.assertIsNone(run._MARKERS_BEFORE)

    def test_a_run_that_changes_an_existing_marker_fails(self):
        self.write()
        def touch():
            with open(self.marker, "w") as f:
                f.write('{"default": "/other/state"}')
        got, err = self.run_with(touch)
        self.assertEqual(got, 1)
        self.assertIn("changed by this run", err)

    def test_a_run_that_leaves_the_markers_alone_keeps_its_own_result(self):
        self.write()
        self.assertEqual(self.run_with(lambda: None, code=0)[0], 0)
        self.assertEqual(self.run_with(lambda: None, code=1)[0], 1)
        got, err = self.run_with(lambda: None, code=2)
        self.assertEqual((got, err), (2, ""))


class OverrideList(unittest.TestCase):
    def test_test_overrides_unparsed_is_loud(self):  # T-4364: a reformatted tuple used to scrub nothing, silently
        import io
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "tests"))
            os.makedirs(os.path.join(d, "lib", "sampo"))
            with open(os.path.join(d, "lib", "sampo", "core.py"), "w", encoding="utf-8") as f:
                f.write('TEST_OVERRIDES = (\n    "FM_STALL",\n)  # reformatted: no longer one line\n')
            err = io.StringIO()
            with mock.patch.object(run, "HERE", os.path.join(d, "tests")), mock.patch.object(run, "_OVERRIDES", None), \
                    contextlib.redirect_stderr(err):
                self.assertEqual(run.override_prefixes(), ())
            self.assertIn("TEST_OVERRIDES", err.getvalue(), "an unparsed list is said on stderr, not dropped silently")

    def test_test_overrides_parsed_is_quiet(self):  # T-4364: the real list still reads without a word
        import io
        err = io.StringIO()
        with mock.patch.object(run, "_OVERRIDES", None), contextlib.redirect_stderr(err):
            self.assertIn("FM_STALL", run.override_prefixes())
        self.assertEqual(err.getvalue(), "")


class TmpLeak(unittest.TestCase):
    """T-12837: a pass of run.py leaves nothing new in the temp root it ran in (the folders it makes, a class's, this pass's
    own, the bytecode's, all end with the pass), and every run's start sweeps the test folders of its known prefixes that
    were left there older than 6 h, so a RAM-backed /tmp does not fill with them and the leftovers go without a hand delete.
    The temp root is a folder of this test's own, so the other processes on the box cannot make a judged folder appear."""

    def setUp(self):
        import helpers  # noqa: F401  T-12837: this process's own helpers folder is made before the snapshot, not in a pass
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        patch = mock.patch.object(tempfile, "tempdir", self.root)
        patch.start()
        self.addCleanup(patch.stop)

    def pass_once(self):
        """A pass of run.py in this process over a scratch class (a trivial one: the pass is judged by what it leaves
        behind, not by what it runs); returns its exit code."""
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_leak_probe.py"), "w") as f:
                f.write("import unittest\n\n\nclass Probe(unittest.TestCase):\n"
                        "    def test_probe(self):\n        pass\n")
            with mock.patch.object(run, "HERE", d), mock.patch.object(run, "skipped", return_value=set()), \
                    mock.patch.object(sys, "argv", ["run.py", "-p", "test_leak_probe.py", "-j", "1"]), \
                    in_process(FOREMAN_NO_TEST_CACHE="1", FM_TEST_TIMES=os.path.join(d, "t.json")), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = run.main()
            sys.modules.pop("test_leak_probe", None)  # T-12837: the next pass's folder holds another file of that name
            return code

    def test_a_full_pass_leaves_no_tmp_leak(self):
        self.assertEqual(self.pass_once(), 0, "the pass itself is green")
        self.assertEqual(os.listdir(self.root), [],
                         "a pass left folders in its temp root: they must end with the run (T-12837)")

    def test_a_stale_tmp_sweep_goes_at_the_run_start(self):
        base = self.root
        old, now = time.time() - 7 * 3600, time.time()

        def plant(name, age=old, hold=False, link=None, file=False):
            p = os.path.join(base, name)
            if link is not None:
                os.symlink(link, p)
            elif file:
                with open(p, "w") as f:
                    f.write("x")
            else:
                os.makedirs(p)
            if hold:
                lk = run.hold(p)  # a live run's lock: the sweep leaves it (T-4728), however old
                self.addCleanup(lk.close)
            if link is None:
                os.utime(p, (age, age))
            return p

        stale = [plant("sampo-kith-1234", file=True), plant("sweb-stale"), plant("run-test-cache-stale"),
                 plant("kith-os-stale"), plant("kithd-stale"), plant("deliv-stale"),
                 plant("fmtest-times-1000-abc123.json", file=True)]
        kept = [plant("sweb-fresh", age=now), plant("tmp-fresh", age=now), plant("tmp-stale"), plant("notes-stale"),
                plant("run-test-cache-held", hold=True), plant("fmtest-999999999-x"), plant("fmfork-999999999-x"),
                plant("target-dir"), plant("sweb-link", link=os.path.join(base, "target-dir"))]
        import subprocess
        busy = plant("sweb-in-use")  # a process of this user works in it: it stays, and nothing is killed for it
        proc = subprocess.Popen(["sleep", "60"], cwd=busy, start_new_session=True)
        self.addCleanup(proc.kill)
        gone = run.sweep_stale(base=base)
        self.assertTrue(os.path.exists(busy), "the sweep took a folder a live process is in")
        self.assertIsNone(proc.poll(), "the sweep killed a process")
        for p in stale:
            self.assertFalse(os.path.exists(p), f"the sweep left {p}")
        for p in kept:
            self.assertTrue(os.path.exists(p), f"the sweep took {p}")
        self.assertEqual(sorted(gone), sorted(stale), "the sweep says what it went")

        # and a run's start does it, with no hand delete: the planted stale folder goes with the next pass's sweep
        wiring = plant("sweb-wiring")
        fresh = plant("sweb-wiring-fresh", age=now)
        self.assertEqual(self.pass_once(), 0)
        self.assertFalse(os.path.exists(wiring), "a pass's start sweep left the planted stale folder")
        self.assertTrue(os.path.exists(fresh), "a pass's start sweep took a folder younger than 6 h")


class HoldClosesWhenNotTaken(unittest.TestCase):
    """T-14213: a run lock that flock refuses is closed before hold() returns None, not left open until the garbage collector."""

    def test_a_lock_flock_refuses_is_closed_and_none_comes_back(self):
        if run.fcntl is None:
            self.skipTest("no flock on this platform")
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        opened = []
        real_open = open

        def spy(*a, **kw):
            f = real_open(*a, **kw)
            opened.append(f)
            return f

        with mock.patch("builtins.open", spy), \
                mock.patch.object(run.fcntl, "flock", side_effect=OSError("no lock")):
            self.assertIsNone(run.hold(folder))
        self.assertEqual(len(opened), 1, "hold() opened the lock file once")
        self.assertTrue(opened[0].closed, "the lock file that flock refused is closed")
