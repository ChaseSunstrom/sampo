"""T-11091: remote test workers. The registry is machine-local, `check` refuses a Python that differs from this machine's,
run.py sends classes to healthy workers beside its local slots, a class lost to a worker or red only there reruns here, and a
run with no reachable worker pays under 0.2 s. A temp folder stands in for a box (the local transport) and a fake ssh on
PATH stands in for the network: no address, login or key of a real box is in this file."""
import argparse
import atexit
import contextlib
import io
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
import run  # noqa: E402
from helpers import PLUGIN, SampoTestCase, after, busy_factor, cpu_scale  # noqa: E402
from sampo import workers  # noqa: E402

REAL_HOMES = workers.HOMES  # the container's home mount; Remote's fake runs classes here, so it points HOMES at a test folder

OK = "import unittest\nclass Ok(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n"
# red on a worker (its folder is under a 'box-' folder), green here
HOME_ONLY = ("import os, unittest\nclass Here(unittest.TestCase):\n    def test_it(self):\n"
             "        self.assertNotIn('box-', os.getcwd())\n")
# green on a worker only: proves the class ran in the worker's copy
THERE_ONLY = ("import os, unittest\nclass There(unittest.TestCase):\n    def test_it(self):\n"
              "        self.assertIn('box-', os.getcwd())\n")


def ns(action="list", words=(), **kw):
    base = dict(action=action, words=list(words), transport="local", address="", cores=0, image=None, build=False, json=False,
                show_address=False, identity=None, server=None, identity_dir=None)
    return argparse.Namespace(**{**base, **kw})


def say(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        workers.cmd_workers(args)
    return buf.getvalue()


class Base(SampoTestCase):  # its own foreman home: the registry and health files land in this test's state
    def setUp(self):
        super().setUp()
        os.environ.pop("SAMPO_WORKERS", None)
        os.environ.pop("FOREMAN_WORKERS", None)  # the legacy override also wins over this fixture’s registry
        # This fixture's test_ok.Ok may have run remotely under a different
        # worker policy in the previous case. Keep the result local to one run.
        remote = mock.patch.object(run, "REMOTE_RAN", set())
        remote.start()
        self.addCleanup(remote.stop)
        self.profile = workers.folder()
        self.repo = os.path.join(self.tmp, "repo")
        self.tests = os.path.join(self.repo, "tests")
        os.makedirs(self.tests)
        for name, text in (("test_ok.py", OK), ("test_here.py", HOME_ONLY), ("test_there.py", THERE_ONLY),
                           ("test_tmux_ok.py", OK.replace("Ok", "Tm"))):
            with open(os.path.join(self.tests, name), "w") as f:
                f.write(text)
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        self.add_all()
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"], cwd=self.repo, check=True)

    def add_all(self):
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)

    def nested(self):
        """vendor/x, a checked-out submodule, and vendor/y, a repository git knows by its commit alone, each with an ignored
        .env and an untracked note beside its tracked code.py."""
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "protocol.file.allow=always"]
        for name in ("x", "y"):
            src = os.path.join(self.tmp, "src-" + name)
            os.makedirs(src)
            for rel, text in (("code.py", "x = 1\n"), (".gitignore", ".env\n"), ("deploy.pem", "key\n")):
                with open(os.path.join(src, rel), "w") as f:
                    f.write(text)
            for argv in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]):
                subprocess.run([*git, *argv], cwd=src, check=True)
        os.makedirs(os.path.join(self.repo, "vendor"))
        subprocess.run([*git, "submodule", "--quiet", "add", os.path.join(self.tmp, "src-x"), "vendor/x"], cwd=self.repo, check=True)
        subprocess.run([*git, "clone", "-q", os.path.join(self.tmp, "src-y"), "vendor/y"], cwd=self.repo, check=True)
        subprocess.run([*git, "-c", "advice.addEmbeddedRepo=false", "add", "vendor/y"], cwd=self.repo, check=True, capture_output=True)
        for name in ("x", "y"):
            for rel in (".env", "note.txt"):
                with open(os.path.join(self.repo, "vendor", name, rel), "w") as f:
                    f.write("TOKEN=1\n")

    def sent_under(self, handle):
        top = os.path.join(handle, "vendor")
        return sorted(os.path.relpath(os.path.join(d, n), handle) for d, _dirs, names in os.walk(top) for n in names)

    def box(self, name="a", **more):
        folder = os.path.join(self.tmp, "box-" + name)
        os.makedirs(folder)
        return workers.add(name, "local", folder, **more)

    def pool(self, *names):
        reg = workers.registry()
        p = workers.Pool([reg["workers"][n] for n in names], self.repo, "tests").start()
        self.addCleanup(p.close, 5)  # a worker that is out is asked again later: never in the next test's state
        for t in p.threads:
            t.join(30)
        return p

    def ui_class(self):  # T-12429: a module whose class drives a headless Chrome, as test_factory_ui's Files does
        with open(os.path.join(self.tests, "test_factory_ui.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nfrom helpers import headless_chrome\nclass Files(unittest.TestCase):\n    def test_it(self):\n        headless_chrome()\n")
        # T-13171: an untracked module stays on this machine; this test is about the browser gate, so the module is tracked
        subprocess.run(["git", "add", "tests/test_factory_ui.py"], cwd=self.repo, check=True)

class Registry(Base):
    def test_workers_are_kept_machine_local_and_private(self):
        e = self.box("a", cores=3)
        self.assertEqual(workers.registry()["workers"]["a"]["cores"], 3)
        path = os.path.join(self.profile, workers.REGISTRY)
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
        self.assertNotIn(self.tmp, "".join(os.listdir(self.repo)))  # nothing written into the repo
        self.assertIn("a: local", say(ns("list")))
        self.assertTrue(say(ns("rm", ["a"])).startswith("rm"))
        self.assertEqual(workers.registry()["workers"], {})
        self.assertEqual(e["name"], "a")

    def test_an_address_that_would_be_an_ssh_option_or_a_root_that_escapes_is_refused(self):
        for bad in ("-oProxyCommand=x", "a b", ""):
            with self.assertRaises(workers.WorkerError):
                workers.add("x", "ssh-docker", bad)
        with self.assertRaises(workers.WorkerError):
            workers.add("x", "ssh-docker", "box", root="../etc")
        with self.assertRaises(workers.WorkerError):
            workers.add("X!", "ssh-docker", "box")

    def test_check_refuses_a_python_that_differs_from_this_machines(self):
        good, bad = self.box("good"), self.box("bad", runtime="cpython-2.7.18-final0")
        ok, lines = workers.check(good)
        self.assertTrue(ok, lines)
        ok, lines = workers.check(bad)
        self.assertFalse(ok)
        self.assertIn("differs", " ".join(lines))
        self.assertIn(workers.runtime_id(), " ".join(lines))

    def test_the_health_file_and_check_output_hold_no_address(self):
        e = self.box("a")
        workers.check(e)
        workers.note_health("a", False, "not reachable")
        text = open(os.path.join(self.profile, workers.HEALTH)).read()
        self.assertNotIn(e["address"], text)
        self.assertNotIn(e["address"], "\n".join(workers.check(e)[1]))


class CodeTravels(unittest.TestCase):
    def test_no_module_of_the_library_is_held_back_for_its_name(self):
        # base/secretfiles.py stayed home on 2026-12-28, so 30 test classes failed to load on the workers and ran here instead
        left = [str(x.relative_to(PLUGIN)) for x in Path(PLUGIN, "lib").rglob("*.py")
                if "__pycache__" not in x.parts and workers._skipped_path("plugin/" + str(x.relative_to(PLUGIN)))]
        self.assertEqual(left, [], "a worker never gets this module: give it a name without secret, token or credentials")


class Tree(Base):
    def test_state_secrets_and_caches_never_leave_but_a_dirty_tree_goes_as_it_is(self):
        for rel, text in (("state/x.json", "1"), (".env", "S=1"), ("tests/__pycache__/a.pyc", "x"), ("tests/id_rsa", "k"),
                          ("tests/secrets_store.py", "1"), ("tests/token.py", "1"), ("tests/test_secrets.py", "1"),
                          ("tests/helper.py", "1")):
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        subprocess.run(["git", "add", "-f", "-A"], cwd=self.repo, check=True)  # even forced in, the filter holds
        with open(os.path.join(self.tests, "new_untracked.py"), "w") as f:  # never added: untracked stays home
            f.write("1")
        with open(os.path.join(self.tests, "test_there.py"), "a") as f:  # tracked and modified: goes as it is
            f.write("# edited\n")
        os.remove(os.path.join(self.tests, "test_ok.py"))  # tracked, deleted in the dirty tree
        files = workers.tree_files(self.repo)
        self.assertIn("tests/test_there.py", files)
        self.assertIn("tests/helper.py", files)
        self.assertIn("tests/test_secrets.py", files)  # a tracked test_*.py is code, whatever its name
        for gone in ("state/x.json", ".env", "tests/__pycache__/a.pyc", "tests/id_rsa", "tests/test_ok.py",
                     "tests/new_untracked.py", "tests/secrets_store.py", "tests/token.py"):
            self.assertNotIn(gone, files)
        a = workers.tree_id(self.repo, files)
        with open(os.path.join(self.tests, "test_there.py"), "a") as f:
            f.write("# a different size")
        self.assertNotEqual(a, workers.tree_id(self.repo, files))

    def test_tree_id_reuses_stable_files_but_reads_a_restored_mtime_edit(self):
        root = self.repo
        path = os.path.join(root, "job.py")
        with open(path, "w") as f:
            f.write("x = 1\n")
        st = os.stat(path)
        with mock.patch.object(workers.time, "time_ns", return_value=time.time_ns() + 10_000_000_000):
            before = workers.tree_id(root, ["job.py"], rid="r")
            with mock.patch("builtins.open", wraps=open) as seen:
                self.assertEqual(workers.tree_id(root, ["job.py"], rid="r"), before)
                self.assertNotIn(path, [call.args[0] for call in seen.call_args_list])
            with open(path, "w") as f:
                f.write("x = 2\n")
            os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
            after = workers.tree_id(root, ["job.py"], rid="r")
            self.assertNotEqual(before, after)
            self.assertNotEqual(after, workers.tree_id(root, ["job.py"], rid="other"))

    def test_only_the_rebuildable_tree_cache_skips_the_disk_flush(self):
        with mock.patch.object(workers.c, "write_atomic", wraps=workers.c.write_atomic) as write:
            for name in (workers.TREE_DIGESTS, workers.HEALTH, workers.REGISTRY, workers.KITH_DIGESTS):
                workers._save_state(name, {})
                self.assertEqual(write.call_args.kwargs["durable"], name != workers.TREE_DIGESTS)
                self.assertEqual(stat.S_IMODE(os.stat(workers._path(name)).st_mode), 0o600)

    def test_lost_cache_and_unwritable_state_still_hash_the_file(self):
        with mock.patch.object(workers, "_read", return_value={"job.py": ["bad"]}), \
                mock.patch.object(workers, "_save_state", side_effect=OSError("full")), \
                mock.patch.object(workers.time, "time_ns", return_value=time.time_ns() + 10_000_000_000):
            path = os.path.join(self.repo, "job.py")
            with open(path, "w") as f:
                f.write("first")
            first = workers.tree_id(self.repo, ["job.py"], rid="r")
            with open(path, "w") as f:
                f.write("other")
            self.assertNotEqual(first, workers.tree_id(self.repo, ["job.py"], rid="r"))

    def test_recent_writes_and_link_targets_are_read_again(self):
        path = os.path.join(self.repo, "job.py")
        with open(path, "w") as f:
            f.write("recent")
        link = os.path.join(self.repo, "link")
        os.symlink("job.py", link)
        files = ["job.py", "link"]
        with mock.patch.object(workers.time, "time_ns", return_value=os.stat(path).st_ctime_ns):
            before = workers.tree_id(self.repo, files, rid="r")
            os.unlink(link)
            os.symlink("alt.py", link)
            with mock.patch("builtins.open", wraps=open) as seen:
                self.assertNotEqual(before, workers.tree_id(self.repo, files, rid="r"))
                self.assertIn(path, [call.args[0] for call in seen.call_args_list])

    def test_a_same_length_edit_with_its_mtime_restored_changes_the_tree_id(self):  # T-12835: contents, not size and mtime
        root = tempfile.mkdtemp(prefix="tree-id-")
        self.addCleanup(shutil.rmtree, root, True)
        path = os.path.join(root, "a.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write("x = 1\n")
        st = os.stat(path)
        before = workers.tree_id(root, ["a.py"], rid="r")
        with open(path, "w", encoding="utf-8") as f:
            f.write("x = 2\n")
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))  # cp -p, a checkout: the same size and the old mtime
        self.assertNotEqual(before, workers.tree_id(root, ["a.py"], rid="r"))
        self.assertEqual(workers.tree_id(root, ["a.py"], rid="r"), workers.tree_id(root, ["a.py"], rid="r"))

    def test_a_design_tokens_file_the_tests_read_goes_and_a_secret_named_one_stays(self):  # T-12134: the name filter took it
        self.assertFalse(workers._skipped_path("design/sampo/tokens.json"))  # a design file a test reads in the pod
        for rel in ("plugin/web/factory/design/tokens.json", "plugin/web/factory/design/tokens.css",  # T-12134: the factory
                    "plugin/web/factory/tokens.css"):  # UI's own design tokens, read by test_factory_ui in the pod
            self.assertFalse(workers._skipped_path(rel), rel)
        self.assertTrue(workers._skipped_path("tokens.json"))  # the same name anywhere else is still a token's
        self.assertTrue(workers._skipped_path("design/sampo/api_token.json"))


class Unreachable(Base):
    def fake_ssh(self, body):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir, exist_ok=True)
        path = os.path.join(bindir, "ssh")
        with open(path, "w") as f:
            f.write("#!/bin/sh\n" + body)
        os.chmod(path, 0o755)
        return mock.patch.dict(os.environ, {"PATH": bindir + os.pathsep + os.environ["PATH"]})

    def test_a_run_with_no_reachable_worker_pays_under_a_fifth_of_a_second(self):
        workers.add("far", "ssh-docker", "nobody@box.invalid")
        with self.fake_ssh("sleep 5\n"):  # a box that never answers
            t = time.time()
            p = workers.open_pool(self.tests)
            self.assertIsNotNone(p)
            self.assertIsNone(p.take("test_ok.Ok"))  # nothing ready yet: no wait
            self.assertLess(time.time() - t, 0.2)
            self.assertEqual(p.slots(), 0)

    def test_a_worker_that_failed_is_skipped_with_no_probe_at_all(self):
        workers.add("far", "ssh-docker", "nobody@box.invalid")
        workers.note_health("far", False, "not reachable")
        with self.fake_ssh("sleep 5\n"):
            t = time.time()
            self.assertIsNone(workers.open_pool(self.tests))
            self.assertLess(time.time() - t, 0.2)

    def test_a_dead_ssh_leaves_the_worker_out_and_no_address_in_the_health_file(self):
        workers.add("far", "ssh-docker", "nobody@box.invalid")
        with self.fake_ssh("echo 'ssh: connect to host box.invalid: refused' >&2\nexit 255\n"):
            p = workers.open_pool(self.tests)
            for t in p.threads:
                t.join(30)
        self.assertEqual(p.slots(), 0)
        text = open(os.path.join(self.profile, workers.HEALTH)).read()
        self.assertNotIn("box.invalid", text)
        self.assertIn("far", text)

    def test_workers_off_means_no_pool(self):
        self.box("a")
        self.assertIsNone(workers.open_pool(self.tests, env={"SAMPO_WORKERS": "0"}))

    def test_workers_off_takes_the_words_people_type(self):
        # T-11091 live: the lead's timing run set SAMPO_WORKERS=off (the brief's own rollback word) and the run still used
        # both boxes, so its "local only" numbers were not local
        self.box("a")
        for word in ("off", "OFF", "no", "false"):
            self.assertIsNone(workers.open_pool(self.tests, env={"SAMPO_WORKERS": word}), word)

    def test_workers_off_holds_after_importing_sampo_renamed_the_switch(self):
        # T-11091 live: importing sampo mirrors SAMPO_X to FOREMAN_X and drops the SAMPO_ name (core.mirror_env), so a run
        # with SAMPO_WORKERS=0 still used both boxes: the switch is read under either name
        self.box("a")
        self.assertIsNone(workers.open_pool(self.tests, env={"FOREMAN_WORKERS": "0"}))


class SchedulerCase(Base):
    """run_one with a pool: the class goes to a worker, and a lost or remote-only-red one reruns here."""

    def setUp(self):
        super().setUp()
        patcher = mock.patch.dict(os.environ, {"SAMPO_SLOT": "none"})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.assertIsNotNone(run.sampo_helper())  # found from run.py's own folder, before HERE is pointed at the toy tests
        for target, val in (("HERE", self.tests), ("CPU", {}), ("WAITED", {}), ("HELD", {})):
            p = mock.patch.object(run, target, val)
            p.start()
            self.addCleanup(p.stop)

    def pool(self, *names, speed=True):
        """T-11383: a worker with no measure is never sent a class while the local slots are free, so these tests give each
        box a record that says it is faster here (ratio 0.5): they test what happens once a class is there. speed=False
        leaves the record to the test (a record is read when the pool is made)."""
        if speed:
            for n in names:
                workers.note_speed(n, classes=10, secs=5.0, est=10.0)
        return super().pool(*names)

    def go(self, pool, cid, joins=None, est=1.0, gate=None):
        gate = gate or threading.BoundedSemaphore(2)
        with mock.patch.object(run, "WORKER_POOL", [pool]), mock.patch.object(run, "WORKER_GATE", [gate]):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                res = run.run_one(cid, [], 120, joins=joins, est=est)
        return res, err.getvalue()


class Scheduler(SchedulerCase):
    """The pool's scheduling tests (T-11714: SchedulerCase holds the helpers WorkersFirst shares)."""

    def test_a_class_with_a_test_skipped_on_a_worker_runs_here_and_stays_here(self):
        """T-15613: a test no node can run skipped there, and every urgent merge was refused as partial."""
        self.box("a")
        with open(os.path.join(self.tests, "test_picky.py"), "w") as f:
            f.write("import os, unittest\nclass Picky(unittest.TestCase):\n    def test_it(self):\n"
                    "        if 'box-' in os.getcwd():\n            self.skipTest('not on a box')\n")
        self.add_all()
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "y"], cwd=self.repo, check=True)
        pool = self.pool("a")
        result, err = self.go(pool, "test_picky.Picky")
        self.assertIn("worker a skipped a test: running it here", err)
        self.assertEqual(result[1], 0, result)
        self.assertNotIn("skipped", result[2])  # the verdict is this machine's whole run
        self.assertNotIn("test_picky.Picky", run.REMOTE_RAN)
        self.assertIsNone(pool.take("test_picky.Picky", est=1.0), "sent there once")
        self.assertIsNone(pool.ws[0].dead)

    def test_exit_zero_without_one_complete_remote_verdict_reruns_a_red_class_locally(self):
        """T-11819: the transport's success cannot vouch for a test that never reported a result."""
        self.box("a")
        pool = self.pool("a")
        with mock.patch.object(pool, "execute", return_value=workers.Result(0, "", 0.1, False)) as execute:
            result, err = self.go(pool, "test_there.There")  # always fails outside the worker folder
        execute.assert_called_once()
        self.assertNotEqual(result[1], 0, result)
        self.assertIn("AssertionError", result[2])
        self.assertNotIn("test_there.There", run.REMOTE_RAN)
        self.assertIn("running it here", err)

    def test_a_stale_worker_green_cannot_pass_a_different_class_or_a_retry(self):
        self.box("a")
        pool = self.pool("a")
        sent = []
        execute = pool.execute

        def record(*args, **kwargs):
            sent.append(execute(*args, **kwargs))
            return sent[-1]

        with mock.patch.object(pool, "execute", side_effect=record):
            first, _ = self.go(pool, "test_ok.Ok")
        self.assertEqual(first[1], 0, first)
        self.assertIn("test_ok.Ok", run.REMOTE_RAN)
        self.assertNotIn("sampo-receipt", first[2])
        run.REMOTE_RAN.clear()
        with mock.patch.object(pool, "execute", return_value=sent[0]) as replay:
            second, err = self.go(pool, "test_there.There")
        replay.assert_called_once()
        self.assertNotEqual(second[1], 0, second)  # this class fails locally
        self.assertIn("running it here", err)
        self.assertFalse(run.REMOTE_RAN)
        self.assertIsNone(pool.take("test_ok.Ok", est=1.0), "a stale reply sidelines the worker")
        lease = mock.Mock()
        lease.name = "box"
        with mock.patch.object(pool, "execute", return_value=sent[0]), mock.patch.object(pool, "suspect"), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(run._run_remote(pool, lease, "test_ok.Ok", [], 60, None))

    def test_a_worker_running_the_wrong_class_under_the_current_request_is_not_green(self):
        self.box("a")
        pool = self.pool("a")
        execute = pool.execute

        def wrong(lease, pyargs, *args, **kwargs):
            pyargs = ["test_ok.Ok" if a == "test_there.There" else a for a in pyargs]
            return execute(lease, pyargs, *args, **kwargs)

        with mock.patch.object(pool, "execute", side_effect=wrong) as sent:
            result, _ = self.go(pool, "test_there.There")
        sent.assert_called_once()
        self.assertNotEqual(result[1], 0, result)
        self.assertFalse(run.REMOTE_RAN)

    def test_remote_verdict_requires_one_positive_count_and_a_final_passing_summary(self):
        pool, lease = mock.Mock(), mock.Mock(name="worker")
        lease.name = "box"

        def check(text):
            def reply(lease, pyargs, *args, **kwargs):
                import hashlib
                receipt = "sampo-receipt " + hashlib.sha256(repr(pyargs[5:]).encode()).hexdigest()
                return workers.Result(0, text + "\n" + receipt + "\n", 0.1, False)
            pool.execute.side_effect = reply
            return run._run_remote(pool, lease, "test_ok.Ok", [], 60, None)

        good = "Ran 2 tests in 0.12s\n\nOK (expected failures=1)\n"
        pool.execute.return_value = workers.Result(0, good, 0.1, False)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(run._run_remote(pool, lease, "test_ok.Ok", [], 60, None), "a bare green is replayable")
        self.assertEqual(check(good)[3], 2)
        self.assertEqual(check("Ran 1 test in 0.001s\n\nOK\n")[3], 1)
        failed = "Ran 2 tests in 0.12s\n\nFAILED (failures=1)\n"
        for text in ("Ran 2 tests in 0.12s\n\nOK (skipped=1)\n", "private detail", "Ran 0 tests in 0.00s\n\nOK\n", "Ran 1 test in 1s\n", failed,
                     "OK\n" + failed, "FAILED (errors=1)\n" + good, failed + good, good + failed, good + "lost transport\n"):
            with self.subTest(text=text), contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertIsNone(check(text))
                self.assertNotIn("private detail", err.getvalue())

    def test_a_remote_green_writes_no_joins_marker_under_the_local_tree_digest(self):  # T-11091 review 4: F1
        self.box("a")
        p = self.pool("a")
        joins = mock.Mock()
        joins.start.return_value = True
        res, _ = self.go(p, "test_there.There", joins=joins)
        self.assertEqual(res[1], 0, res[2])
        self.assertIn("test_there.There", run.REMOTE_RAN)
        joins.done.assert_not_called()  # the worker's green is not vouched for by the local tree's digest

    def test_a_class_goes_to_a_healthy_worker_and_runs_in_its_copy_of_the_tree(self):
        self.box("a")
        p = self.pool("a")
        self.assertEqual(p.slots(), 2)
        res, err = self.go(p, "test_there.There")  # green only inside a box's folder
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(p.ws[0].classes, 1)
        self.assertIn("a 1 classes", p.summary())
        self.assertNotIn(self.tmp, p.summary())

    def test_a_class_lost_to_a_dead_worker_reruns_here_and_the_worker_sits_out(self):
        self.box("a", lose=True)
        p = self.pool("a")
        res, err = self.go(p, "test_ok.Ok")
        self.assertEqual(res[1], 0, res[2])
        self.assertIn("lost it", err)
        self.assertTrue(p.ws[0].dead.startswith("suspect"), p.ws[0].dead)
        self.assertNotIn("last_red", workers.health()["a"])
        self.assertIsNone(p.take("test_ok.Ok"))  # the rest of the run leaves it alone
        # T-12678: one lost class is this run's loss; the next run asks the box itself, by its own probe
        self.assertIsNone(workers.skipped("a"))
        self.assertNotIn("suspect_until", workers.health()["a"])
        self.assertEqual(workers.losses("a")["lost"], 1)

    def test_a_class_red_only_on_the_worker_reruns_here_and_is_kept_for_that_worker_not_suspected(self):
        self.box("a")
        p = self.pool("a")
        res, err = self.go(p, "test_here.Here")
        self.assertEqual(res[1], 0, res[2])  # green here, which is the verdict
        self.assertIn("stays here on that worker", err)
        self.assertIsNone(p.ws[0].dead)  # a red is not a suspect mark: the worker stays in use
        self.assertNotIn("suspect_until", workers.health().get("a", {}))
        self.assertIn("test_here.Here", workers.health()["a"]["remote_only"])
        # A new process has only the health file. Keep the failing test without its private cwd.
        reason = "test_here.Here.test_it AssertionError"
        self.assertEqual(workers.health()["a"]["last_red"]["reason"], reason)
        self.assertIn(reason, say(ns("list")))
        self.assertEqual(json.loads(say(ns("list", json=True)))["workers"][0]["last_red"], reason)
        self.assertNotIn(self.tmp, json.dumps(workers.health()))
        lease = p.take("test_here.Here")  # this run no longer sends it there
        self.assertIsNone(lease)
        lease = p.take("test_ok.Ok", est=1.0, waited=1.0)
        self.assertIsNotNone(lease)
        lease.release()
        p2 = self.pool("a")  # and the next run keeps it here too
        self.assertIsNone(p2.take("test_here.Here"))

    def test_many_distinct_remote_reds_never_sideline_the_worker_each_class_stays_local(self):  # T-12277: a red is the class's
        self.box("a")
        for n in (2, 3, 4):
            with open(os.path.join(self.tests, f"test_here{n}.py"), "w") as f:
                f.write(HOME_ONLY.replace("Here", f"Here{n}"))
        self.add_all()
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "y"], cwd=self.repo, check=True)
        p = self.pool("a")
        for cid in ("test_here.Here", "test_here2.Here2", "test_here3.Here3"):
            res, _ = self.go(p, cid)
            self.assertEqual(res[1], 0, res[2])
        self.assertIsNone(p.ws[0].dead)  # three distinct reds: the worker is still in use
        lease = p.take("test_ok.Ok")  # another class still goes there
        self.assertIsNotNone(lease)
        lease.release()
        self.assertNotIn("suspect_until", workers.health().get("a", {}))  # and no node bench for any of them
        self.assertEqual(set(workers.remote_only("a", tests=self.tests)), {"test_here.Here", "test_here2.Here2", "test_here3.Here3"})

    def test_a_sidelined_worker_keeps_the_tree_its_running_classes_use(self):
        # T-12134: the third red sidelines the worker, and the sideline used to end its copy at once, so a class already
        # leased there (or sent after) found no tree and was lost (exit 126) on the box that still ran the rest of its work
        self.box("a")
        for n in (2, 3, 4):
            with open(os.path.join(self.tests, f"test_here{n}.py"), "w") as f:
                f.write(HOME_ONLY.replace("Here", f"Here{n}"))
        self.add_all()
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "y"], cwd=self.repo, check=True)
        ends = []
        real_end = workers.Local.end

        def recording_end(tp, session=None):
            ends.append(tp)  # a copy is ended here: at the sideline it would strand the classes still on the worker
            return real_end(tp, session)

        with mock.patch.object(workers.Local, "end", recording_end):
            p = self.pool("a")
            inflight = p.take("test_ok.Ok")  # a class on the worker when the sideline comes
            self.assertIsNotNone(inflight)
            for cid in ("test_here.Here", "test_here2.Here2", "test_here3.Here3"):
                res, _ = self.go(p, cid)
                self.assertEqual(res[1], 0, res[2])
            for t in threading.enumerate():  # any end the sideline started (a thread, if any) finishes first
                if t.name.startswith("worker-end-"):
                    t.join(10)
            self.assertIsNone(p.ws[0].dead)  # T-12277: three reds no longer sideline a worker, so nothing ends its copy mid-run
            self.assertEqual(ends, [], "a red ended the copy that a class still on the worker runs in")
            inflight.release()
            p.close()
        self.assertEqual(len(ends), 1, "the run's end did not end the worker's copy")

    def test_busy_diagnostics_do_not_change_the_verdict_or_suppress_the_local_retry(self):
        self.box("a")
        p = self.pool("a")
        with mock.patch.object(workers, "_note_red", side_effect=OSError("health lock busy")) as note:
            res, _ = self.go(p, "test_here.Here")
        note.assert_called_once()
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(workers.losses("a"), {"lost": 0, "red_there": 1})

    def private_class(self):
        """A class red on a box, with the refusal a child sampo prints on a pod with no private folder, and green here."""
        with open(os.path.join(self.tests, "test_priv.py"), "w") as f:
            f.write("import os, unittest\nclass Priv(unittest.TestCase):\n    def test_it(self):\n"
                    f"        self.assertNotIn('box-', os.getcwd(), 'x: {workers.NO_PRIVATE_SAID} (/work)')\n")
        self.add_all()
        return "test_priv.Priv"

    def test_private_folder_routing_reads_one_source_once_for_split_jobs(self):
        path = Path(self.tests, "test_split.py")
        path.write_text("class Read:\n    x = ideas.safe_root()\nclass Ready:\n    pass\n")
        import builtins
        original_open, original_read = builtins.open, workers._read_module
        with mock.patch("builtins.open", wraps=original_open) as opened, \
                mock.patch.object(workers, "_read_module", wraps=original_read) as read:
            for i in range(25):
                self.assertTrue(workers.needs_private(f"test_split.Read.test_{i}", self.tests))
                self.assertFalse(workers.needs_private(f"test_split.Ready.test_{i}", self.tests))
            self.assertTrue(workers.needs_private("test_split", self.tests))
            self.assertFalse(workers.needs_private("test_split.Unknown", self.tests))
        self.assertEqual(opened.call_count + read.call_count, 1)

    def test_private_folder_placement_tracks_a_changed_or_replaced_module(self):
        path = Path(self.tests, "test_change.py")
        job = "test_change.Demo.test_one"
        self.assertFalse(workers.needs_private(job, self.tests))
        path.write_text("class Demo:\n    path = fresh_cwd()\n")
        self.assertTrue(workers.needs_private(job, self.tests))
        path.write_text("class Demo:\n    pass\n")
        self.assertFalse(workers.needs_private(job, self.tests))
        path.unlink()
        target = Path(self.tests, "test_other.py")
        target.write_text("class Demo:\n    path = fresh_cwd()\n")
        path.symlink_to(target)
        self.assertFalse(workers.needs_private("test_change.Demo", self.tests))
        self.assertTrue(workers.needs_private("test_other.Demo", self.tests))

    def test_a_class_a_pod_has_no_private_folder_for_runs_here_and_is_not_sent_again(self):
        self.box("a")
        cid = self.private_class()
        p = self.pool("a")
        p.ws[0].no_private = True
        res, err = self.go(p, cid)
        self.assertEqual(res[1], 0, res[2])  # the verdict is this machine's
        self.assertIn(f"{cid} needs a private folder, which worker a has none of: running it here", err)
        self.assertNotIn("red on worker", err)
        self.assertEqual(p.ws[0].classes, 1)  # it was sent there once
        self.assertEqual(workers.remote_only("a", tests=self.tests), {}, "the pod's lack is no verdict on the class")
        self.assertEqual(workers.losses("a"), {"lost": 0, "red_there": 0})
        self.assertIsNone(p.ws[0].dead)
        for one in (cid, cid + ".test_it"):
            self.assertIsNone(p.take(one), one)
            self.assertFalse(p.serves(one), "a workers-first run must not wait for a pod that cannot take it")
        lease = p.take("test_ok.Ok")
        self.assertIsNotNone(lease, "every other class still goes there")
        lease.release()
        self.assertEqual(workers.private_met(), {cid})  # the next run reads it from the health file
        self.assertEqual(workers.private_met(now=time.time() + workers.PRIVATE_KEEP_S + 60), set())
        p.ws[0].no_private = False  # the pod got a private folder: the class goes there again
        lease = p.take(cid)
        self.assertIsNotNone(lease)
        lease.release()

    def test_the_same_words_from_a_pod_that_has_a_private_folder_are_a_red_like_any_other(self):
        self.box("a")
        cid = self.private_class()
        p = self.pool("a")
        res, err = self.go(p, cid)
        self.assertEqual(res[1], 0, res[2])
        self.assertIn(f"{cid}: red on worker a", err)
        self.assertEqual(workers.private_met(), set())
        self.assertEqual(set(workers.remote_only("a", tests=self.tests)), {cid})

    def test_the_refusal_the_runner_looks_for_is_the_one_sampo_gives(self):
        from sampo import ideas
        with mock.patch.object(ideas, "_unsafe_ancestor", side_effect=lambda d: d), self.assertRaises(OSError) as e:
            ideas.safe_root()
        self.assertIn(workers.NO_PRIVATE_SAID, str(e.exception))

    def test_a_class_red_everywhere_is_red(self):
        self.box("a")
        p = self.pool("a")
        with open(os.path.join(self.tests, "test_bad.py"), "w") as f:
            f.write("import unittest\nclass Bad(unittest.TestCase):\n    def test_it(self):\n        self.fail('no')\n")
        self.add_all()
        p = self.pool("a")
        res, _ = self.go(p, "test_bad.Bad")
        self.assertNotEqual(res[1], 0)
        self.assertIn("test_bad.Bad.test_it AssertionError", say(ns("list")))
        self.assertEqual(workers.losses("a")["red_there"], 0)
        self.assertFalse(p.ws[0].dead and "suspect" in p.ws[0].dead and p.ws[0].lost)  # red there and here: not its fault

    def test_a_class_that_needs_this_host_stays_home(self):
        self.box("a")
        p = self.pool("a")
        res, _ = self.go(p, "test_tmux_ok.Tm")
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(p.ws[0].classes, 0)

    def test_a_worker_with_another_python_is_never_sent_a_class(self):
        self.box("old", runtime="cpython-2.7.18-final0")
        p = self.pool("old")
        self.assertEqual(p.mismatched, ["old"])
        self.assertEqual(p.slots(), 0)
        res, _ = self.go(p, "test_ok.Ok")
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(p.ws[0].classes, 0)

    def test_without_a_pool_run_one_is_as_it_was(self):
        with mock.patch.object(run, "WORKER_POOL", []):
            res = run.run_one("test_ok.Ok", [], 120)
        self.assertEqual(res[1], 0, res[2])

    def test_the_summary_line_and_worker_env_hold_nothing_of_ours(self):
        env = workers.class_env("SAMPO_SLOT", 512)
        self.assertEqual(env["SAMPO_SLOT"], "none")
        self.assertEqual(env["RUNPY_MEM"], "512")
        for k in ("HOME", "PATH", "SSH_AUTH_SOCK", "GITHUB_TOKEN", "FOREMAN_HOME"):
            self.assertNotIn(k, env)

    # ---- T-11091 review round
    def test_a_lost_class_is_one_suspect_mark_not_two(self):
        self.box("a", lose=True)
        p = self.pool("a")
        res, _ = self.go(p, "test_ok.Ok")
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(p.ws[0].lost, 1)  # lost there, green here: one mark

    def test_the_wait_for_a_local_slot_is_counted_from_the_deadline_after_a_remote_attempt(self):
        self.box("a", lose=True, delay=1.2)
        p = self.pool("a")
        seen, left = [], 4 * busy_factor()  # T-16034: the local attempt needs more than the rest of 4 s on a loaded host
        real = run.cpu_slot

        def spy(wait, **kw):
            seen.append(wait)
            return real(wait, **kw)
        gate = threading.BoundedSemaphore(2)
        with mock.patch.object(run, "WORKER_POOL", [p]), mock.patch.object(run, "WORKER_GATE", [gate]), \
                mock.patch.object(run, "cpu_slot", spy), contextlib.redirect_stderr(io.StringIO()):
            res = run.run_one("test_ok.Ok", [], 120, deadline=time.time() + left, est=1.0)
        self.assertEqual(res[1], 0, res[2])
        self.assertLess(seen[0], left - 0.8)  # the deadline less the 1.2 s the lost attempt took, not the whole of it

    def test_remote_seconds_stay_out_of_the_timing_history(self):
        self.box("a")
        p = self.pool("a")
        res, _ = self.go(p, "test_there.There")
        self.assertIn("test_there.There", run.REMOTE_RAN)
        here = ("test_ok.Ok", 0, "", 1, 2.0)
        new = run.timed_results([res, here], {"test_there.There", "test_ok.Ok"}, {})
        self.assertEqual(list(new), ["test_ok.Ok"])

    def test_a_slow_worker_gets_no_class_it_would_finish_after_the_local_queue(self):  # T-11383
        self.box("a")
        workers.note_speed("a", classes=10, secs=50.0, est=10.0)  # measured: 5 s there for each 1 s the class takes here
        p = self.pool("a", speed=False)
        self.assertIsNone(p.take("test_ok.Ok", est=1.0, waited=0.0))  # the local slot is free: the class runs here
        self.assertIsNone(p.take("test_ok.Ok", est=1.0, waited=3.0))  # 4 s of its own wait would still lose to local
        self.assertIsNotNone(p.take("test_ok.Ok", est=1.0, waited=5.0))  # the local queue has held it past that: worker
        lease = p.take("test_ok.Ok")  # no time on record for the class: nothing to race against, so the worker takes it
        self.assertIsNotNone(lease)
        lease.release()

    def test_a_class_with_no_time_on_record_goes_to_a_measured_worker_when_no_times_file_is_there(self):  # T-11382
        self.box("a")
        workers.note_speed("a", classes=10, secs=4.0, est=10.0)  # a fast worker, but this run has no times at all
        p = self.pool("a", speed=False)
        lease = p.take("test_ok.Ok", est=None, waited=0.0)
        self.assertIsNotNone(lease)
        lease.release()

    def test_a_slow_worker_runs_no_class_in_a_run_while_a_local_slot_is_free(self):  # T-11383
        self.box("a")
        workers.note_speed("a", classes=10, secs=50.0, est=10.0)
        p = self.pool("a", speed=False)
        res, _ = self.go(p, "test_ok.Ok", est=1.0)
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(p.ws[0].classes, 0)  # ran here, not on the slow box
        self.assertNotIn("test_ok.Ok", run.REMOTE_RAN)

    def test_race_chooses_the_earliest_finish_among_free_workers(self):
        self.box("wide")
        self.box("fast")
        pool = self.pool("wide", "fast", speed=False)
        self.addCleanup(pool.close)
        wide, fast = pool.ws
        wide.slots, fast.slots = 2, 1
        wide.speed, fast.speed = {"ratio": 5.3899, "per_class_s": 28.182}, {"ratio": 2.0145, "per_class_s": 10.568}
        cid = "test_ok.Ok"

        def chosen(expected, est=0.73, waited=3.25):
            lease = pool.take(cid, est=est, waited=waited)
            try:
                self.assertIsNotNone(lease)
                self.assertEqual(lease.name, expected)
            finally:
                if lease:
                    lease.release()
        self.assertIsNone(pool.take(cid, est=0.73, waited=0))
        chosen("fast")  # 1.47 s vs 3.93 s, both eligible
        chosen("fast", est=None)
        pool.first = True
        chosen("fast", waited=0)
        busy = pool.take(cid)
        try:
            chosen("wide")
        finally:
            busy.release()
        fast.ro[cid] = "remote-only"
        chosen("wide")
        del fast.ro[cid]
        wide.speed = dict(fast.speed)
        chosen("wide")  # same projected time, prefer more spare capacity
        wide.speed = {"ratio": -1, "per_class_s": float("nan")}
        chosen("fast")
        chosen("fast", est=None)
        self.assertEqual((wide.busy, fast.busy), (0, 0))

    def test_a_fast_worker_is_taken_at_once(self):  # T-11383
        self.box("a")
        workers.note_speed("a", classes=10, secs=4.0, est=10.0)  # 0.4 of the local seconds: always the better finish
        p = self.pool("a", speed=False)
        lease = p.take("test_ok.Ok", est=1.0, waited=0.0)
        self.assertIsNotNone(lease)
        lease.release()

    def test_an_unmeasured_worker_is_tried_only_after_the_local_queue_held_the_class_as_long_as_it_takes(self):  # T-11383
        self.box("new")
        p = self.pool("new", speed=False)
        self.assertIsNone(p.take("test_ok.Ok", est=1.0, waited=0.5))
        self.assertIsNotNone(p.take("test_ok.Ok", est=1.0, waited=1.0))

    def test_a_run_writes_each_workers_seconds_per_class_with_its_sync_into_the_health_file(self):  # T-11383
        self.box("a")
        p = self.pool("a", speed=False)  # no record before this run: what the run writes is all there is
        p.ws[0].sync_s = 2.0  # the tree sync the warm-up took
        lease = p.take("test_ok.Ok", est=0.5, waited=1.0)  # no record yet, and the local queue held it past est: sent
        self.assertIsNotNone(lease)
        r = p.execute(lease, ["-c", "pass"], {}, 60, est=0.5)
        lease.release()
        self.assertEqual(r.rc, 0, r.err)
        p.close()
        speed = workers.health()["a"]["speed"]
        self.assertEqual(speed["classes"], 1)
        self.assertEqual(speed["est_s"], 0.5)
        self.assertEqual(speed["sync_s"], 2.0)
        self.assertGreaterEqual(speed["secs_s"], 2.0 + r.seconds - 0.01)  # the sync is in the seconds, not beside them
        self.assertAlmostEqual(speed["per_class_s"], speed["secs_s"] / speed["classes"], places=2)
        self.assertAlmostEqual(speed["ratio"], speed["secs_s"] / speed["est_s"], places=2)

    def measured_pool(self):
        """T-11383. Exercise the real pool and health file with an in-memory transport and clock."""
        self.box("a")
        pool = workers.Pool([workers.registry()["workers"]["a"]], self.repo, "tests", first=True)
        self.addCleanup(pool.close)
        now = [0.0]
        clock = self.enterContext(mock.patch.object(workers, "time"))
        clock.monotonic.side_effect = lambda: now[0]
        clock.time.side_effect = lambda: 100 + now[0]
        clock.time_ns.side_effect = lambda: int((100 + now[0]) * 1e9)  # tree_id's cutoff for a file's settled stamp

        def elapsed(seconds, result=None):
            now[0] += seconds
            return result

        clock.sleep.side_effect = elapsed
        # Use the base transport contract. Missing optional remote measurements
        # must reach the scheduler as missing, never as truthy child mocks.
        tp = mock.Mock(spec_set=workers.Transport({"name": "a"}))
        tp.probe.side_effect = lambda: elapsed(1, (True, 2))
        tp.runtime.return_value = pool.rid
        tp.browser.return_value = False
        tp.sync.side_effect = lambda *a: elapsed(2, "copy")
        tp.limits.return_value = (2, 0)
        tp.begin.side_effect = lambda *a: elapsed(3, "session")
        tp.run_pyargs.side_effect = lambda *a: elapsed(1, workers.Result(0, "", 1, False))
        with mock.patch.object(workers, "transport_for", return_value=tp):
            pool._warm(pool.ws[0])
        self.assertTrue(pool.ws[0].ready, pool.ws[0].dead)
        return pool, tp, elapsed

    def test_scheduler_charges_setup_and_launch_once_per_measured_run(self):
        pool, _, _ = self.measured_pool()
        for _ in range(2):
            lease = pool.take("test_ok.Ok", est=2)
            try:
                self.assertEqual(pool.execute(lease, [], {}, 30, est=2).rc, 0)
            finally:
                lease.release()
        pool.close()
        pool.close()  # the registered exit hook can also close this pool
        speed = workers.health()["a"]["speed"]
        self.assertEqual((speed["classes"], speed["est_s"], speed["secs_s"]), (2, 4, 8))
        self.assertEqual((speed["sync_s"], speed["launch_s"]), (2, 4))
        self.assertEqual((speed["per_class_s"], speed["ratio"]), (4, 2))
        # A fresh scheduler sees a four-second finish. A tie stays local.
        fresh = self.pool("a", speed=False)
        self.addCleanup(fresh.close)
        self.assertIsNone(fresh.take("test_ok.Ok", est=2, waited=2))
        lease = fresh.take("test_ok.Ok", est=2, waited=2.1)
        self.assertIsNotNone(lease)
        lease.release()

    def test_scheduler_idle_warmup_does_not_slow_the_next_estimate(self):
        workers.note_speed("a", classes=2, secs=1, est=2)
        before = workers.health()["a"]["speed"]
        pool, _, _ = self.measured_pool()
        pool.close()
        self.assertEqual(workers.health()["a"]["speed"], before)

    def test_scheduler_times_busy_retries_once_until_the_job_returns(self):
        pool, tp, elapsed = self.measured_pool()
        replies = iter([(0.25, workers.Result(workers.NO_SLOT, "", 0.25, False)),
                        (2.5, workers.Result(0, "", 2, False))])  # transport reports only the class time
        tp.run_pyargs.side_effect = lambda *a: elapsed(*next(replies))
        lease = pool.take("test_ok.Ok", est=5)
        with mock.patch.object(workers.random, "uniform", return_value=1.0), \
                mock.patch.object(workers, "NO_SLOT_PAUSE", 1):
            result = pool.execute(lease, [], {}, 30, est=5)
        lease.release()
        self.assertEqual((result.rc, result.seconds, tp.run_pyargs.call_count), (0, 2, 2))
        pool.close()
        speed = workers.health()["a"]["speed"]
        # Six seconds to warm up, one refusal, one pause, one completed dispatch.
        self.assertEqual((speed["classes"], speed["secs_s"], speed["ratio"]), (1, 9.75, 1.95))

    def test_scheduler_full_worker_at_queue_ceiling_records_no_speed(self):
        pool, tp, elapsed = self.measured_pool()
        tp.run_pyargs.side_effect = lambda *a: elapsed(0.25, workers.Result(workers.NO_SLOT, "", 0.25, False))
        lease = pool.take("test_ok.Ok", est=2)
        lease.wait_until = workers.time.monotonic() + 0.5
        result = pool.execute(lease, [], {}, 30, est=2)
        lease.release()
        self.assertEqual((result.rc, tp.run_pyargs.call_count), (workers.NO_SLOT, 1))
        self.assertEqual(workers.time.monotonic(), lease.wait_until)
        pool.close()
        self.assertNotIn("speed", workers.health()["a"])

    def test_scheduler_unknown_local_time_learns_worker_cost_without_inventing_a_ratio(self):
        pool, _, _ = self.measured_pool()
        lease = pool.take("test_ok.Ok")
        self.assertEqual(pool.execute(lease, [], {}, 30).rc, 0)
        lease.release()
        pool.close()
        speed = workers.health()["a"].get("speed", {})
        self.assertEqual(speed.get("per_class_s"), 7)
        self.assertNotIn("ratio", speed)
        # A job without a local estimate can compare the two remote means.
        self.box("b")
        workers.note_speed("b", classes=1, secs=8, est=2)
        fresh = self.pool("b", "a", speed=False)
        self.addCleanup(fresh.close)
        self.assertIsNone(fresh.take("test_ok.Ok", est=1, waited=0.5))
        lease = fresh.take("test_ok.Ok")
        self.assertEqual(lease.name, "a")
        lease.release()

    def test_scheduler_mixed_estimates_share_launch_cost_and_keep_legacy_ratios_comparable(self):
        old = {"classes": 2, "secs_s": 6, "est_s": 4, "ratio": 1.5}
        workers._save_state(workers.HEALTH, {"a": {"speed": old}})
        pool, _, _ = self.measured_pool()
        for est in (8, None):
            lease = pool.take("test_ok.Ok", est=est)
            self.assertEqual(pool.execute(lease, [], {}, 30, est=est).rc, 0)
            lease.release()
        pool.close()
        speed = workers.health()["a"]["speed"]
        # Each new job gets half the setup. Only one has a local comparison.
        self.assertEqual((speed["classes"], speed["secs_s"], speed["per_class_s"]), (4, 14, 3.5))
        self.assertEqual((speed["paired_s"], speed["est_s"], speed["ratio"]), (10, 12, 0.8333))

    def test_scheduler_decays_both_sums_and_rejects_an_impossible_pair(self):
        workers.note_speed("a", classes=400, secs=400, est=100)
        workers.note_speed("a", classes=2, secs=10, est=0)
        speed = workers.health()["a"]["speed"]
        self.assertEqual((speed["classes"], speed["secs_s"], speed["paired_s"]), (201, 205, 200))
        self.assertEqual((speed["est_s"], speed["ratio"]), (50, 4))
        for bad in (0, 206, "bad"):
            with self.subTest(paired_s=bad):
                workers._save_state(workers.HEALTH, {"a": {"speed": dict(speed, paired_s=bad)}})
                workers.note_speed("a", classes=1, secs=4, est=2)
                got = workers.health()["a"]["speed"]
                self.assertEqual((got["classes"], got["paired_s"], got["ratio"]), (1, 4, 2))

    def test_scheduler_treats_damaged_speed_as_unmeasured_through_pool_take(self):
        self.box("a")
        workers._save_state(workers.HEALTH, {"a": {"speed": {"ratio": "0.1"}}})
        p = self.pool("a", speed=False)
        self.addCleanup(p.close)
        for ratio in (p.ws[0].speed["ratio"], {}, False, -1, 0, float("nan"), float("inf"), 10 ** 500):
            with self.subTest(ratio=ratio):
                p.ws[0].speed = {"ratio": ratio}
                self.assertIsNone(p.take("test_ok.Ok", est=2.0, waited=1.99))
                lease = p.take("test_ok.Ok", est=2.0, waited=2.0)
                self.assertIsNotNone(lease)
                lease.release()

    def test_scheduler_replaces_inconsistent_speed_totals_together(self):
        for secs in (-1, "NaN", False, 10 ** 500):
            with self.subTest(secs=secs):
                old = {"classes": 400, "est_s": 1000, "secs_s": secs}
                workers._save_state(workers.HEALTH, {"a": {"speed": old}})
                workers.note_speed("a", classes=2, secs=3.0, est=1.0, sync_s=0.5)
                speed = workers.health()["a"]["speed"]
                self.assertEqual(speed["classes"], 2)
                self.assertEqual(speed["per_class_s"], 1.5)
                self.assertEqual(speed["ratio"], 3.0)
                self.assertFalse(workers.worth_sending(speed, 1, 2))
                self.assertTrue(workers.worth_sending(speed, 1, 2.1))

    def test_a_speed_row_holding_a_non_number_does_not_stop_the_run_writing_its_measure(self):  # T-11383
        workers._save_state(workers.HEALTH, {"a": {"speed": {"classes": "x", "secs_s": None, "sync_s": [1]}}})
        workers.note_speed("a", classes=2, secs=3.0, est=1.0)  # no ValueError: the bad old values count as 0
        speed = workers.health()["a"]["speed"]
        self.assertEqual(speed["classes"], 2)
        self.assertEqual(speed["ratio"], 3.0)
        self.assertEqual(speed["sync_s"], 0.0)

    def test_a_class_that_needs_an_untracked_file_stays_home(self):  # T-13171: test_selfstate was red on node0, green here
        self.box("a")
        with open(os.path.join(self.tests, "test_new.py"), "w") as f:  # a new test file, not committed yet: never synced
            f.write(OK.replace("Ok", "New"))
        with open(os.path.join(self.repo, "newlib.py"), "w") as f:  # a new lib module beside a tracked test module
            f.write("X = 1\n")
        with open(os.path.join(self.tests, "test_uses.py"), "w") as f:
            f.write("import unittest\nimport newlib\n" + OK.split("\n", 1)[1].replace("Ok", "Uses"))
        subprocess.run(["git", "add", "tests/test_uses.py"], cwd=self.repo, check=True)  # tracked, but imports the new lib
        p = self.pool("a")
        for cid in ("test_new.New", "test_new.New.test_it", "test_uses.Uses"):
            self.assertIsNone(p.take(cid), cid)
            self.assertFalse(p.serves(cid), cid)
        self.assertIsNotNone(p.take("test_ok.Ok"))  # a class whose files are all tracked still goes
        self.assertTrue(p.serves("test_ok.Ok"))

    def test_a_class_bound_to_this_machines_home_stays_home(self):
        self.box("a")
        p = self.pool("a")
        for cid in ("test_profile_store.A", "test_install_hooks.A", "test_gitconfig_x.A"):
            self.assertIsNone(p.take(cid), cid)

    def test_a_class_that_runs_cards_confined_or_reads_the_repos_git_stays_home(self):  # T-12134: the pods have no Landlock
        self.box("a")                                                              # and their copy is no git repository
        p = self.pool("a")
        for cid in ("test_callcards.ConflictResolve", "test_callcards.Suggest", "test_smith_cards.Portable", "test_landlock.LaneGrantRecover",
                    "test_core.PlanAutoFill", "test_core.PlanAutoFill.test_a_deleted_cwd_shuts_the_door_on_a_git_read_and_never_raises"):
            self.assertIsNone(p.take(cid), cid)
        self.assertIsNotNone(p.take("test_hooks.GuardCtxCost"))  # a class that needs neither still goes

    def test_repro_smoke_needs_the_real_head_but_toy_repos_can_travel(self):
        self.box("a")
        p = self.pool("a")
        for job in ("test_repro.Smoke", "test_repro.Smoke.test_head_is_built_by_the_real_builders_in_copies_of_the_tree"):
            self.assertFalse(p.serves(job), job)
            self.assertIsNone(p.take(job), job)
        self.assertTrue(p.serves("test_repro.Git"))
        self.assertIsNotNone(p.take("test_repro.Git"))

    def test_close_step_index_check_needs_the_actual_repository(self):
        self.box("a")
        p = self.pool("a")
        cls = "test_close_step_times.CloseStepTimes"
        for job in (cls, cls + ".test_this_repo_ignores_the_index_files_a_test_leaked_and_tracks_none"):
            self.assertFalse(p.serves(job), job)
            self.assertIsNone(p.take(job), job)
        other = cls + ".test_a_project_without_a_state_folder_writes_no_index_into_the_caller_s_folder"
        self.assertTrue(p.serves(other))
        self.assertIsNotNone(p.take(other))

    def test_a_class_that_builds_with_rustup_cargo_stays_home(self):  # T-12134: the pod's HOME has no rustup default toolchain
        # T-14595: found by its source now (no name entry): a base class that calls the build helper is the same as the call
        with open(os.path.join(self.tests, "test_fast_equiv.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nclass Base(unittest.TestCase):\n    def fast(self):\n        return fast_bin()\n"
                    "class Reads(Base):\n    def test_state_named_by_env(self):\n        self.assertTrue(True)\n"
                    "class Outward(Base):\n    def test_schedulers_and_guarded_tools_defer(self):\n        self.assertTrue(True)\n")
        subprocess.run(["git", "add", "tests/test_fast_equiv.py"], cwd=self.repo, check=True)  # tracked: an untracked module stays home
        self.box("a")
        p = self.pool("a")
        for cid in ("test_fast_equiv.Reads", "test_fast_equiv.Reads.test_state_named_by_env", "test_fast_equiv.Outward",
                    "test_fast_equiv.Outward.test_schedulers_and_guarded_tools_defer"):
            self.assertIsNone(p.take(cid), cid)

    def test_a_class_that_builds_with_cargo_or_reaches_a_browser_through_a_helper_stays_home(self):  # T-14595: by source, not by name
        with open(os.path.join(self.tests, "cargo_helper_x.py"), "w", encoding="utf-8") as f:  # a helper that builds the binary
            f.write("def build():\n    return find_cargo()\n")
        with open(os.path.join(self.tests, "shot_helper_x.py"), "w", encoding="utf-8") as f:  # a helper that reaches a browser
            f.write("def snap(path):\n    return find_browser(path)\n")
        with open(os.path.join(self.tests, "test_routed_x.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nfrom cargo_helper_x import build\nfrom shot_helper_x import snap\n"
                    "class Base(unittest.TestCase):\n    def fast(self):\n        find_cargo()\n"
                    "class Inherits(Base):\n    def test_it(self):\n        self.assertTrue(True)\n"
                    "class Own(unittest.TestCase):\n    def test_it(self):\n        find_cargo()\n"
                    "class Helped(unittest.TestCase):\n    def test_it(self):\n        build()\n"
                    "class Shot(unittest.TestCase):\n    def test_it(self):\n        snap('x')\n"
                    "class Plain(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n")
        subprocess.run(["git", "add", "tests/test_routed_x.py", "tests/cargo_helper_x.py", "tests/shot_helper_x.py"],
                       cwd=self.repo, check=True)  # tracked: an untracked module stays home (T-13171), which is not under test here
        self.assertTrue(workers.needs_cargo("test_routed_x.Own", self.tests), "its own call to the cargo build")
        self.assertTrue(workers.needs_cargo("test_routed_x.Inherits", self.tests), "a class of a class that builds with cargo")
        self.assertTrue(workers.needs_cargo("test_routed_x.Helped", self.tests), "a helper module that builds with cargo")
        self.assertFalse(workers.needs_cargo("test_routed_x.Shot", self.tests), "a browser helper is no cargo build")
        self.assertTrue(workers.needs_browser("test_routed_x.Shot", self.tests), "a helper module that reaches a browser")
        self.assertFalse(workers.needs_browser("test_routed_x.Plain", self.tests), "a class with no helper runs on any node")
        self.assertFalse(workers.needs_cargo("test_routed_x.Plain", self.tests))
        with open(os.path.join(self.tests, "test_routed_y.py"), "w", encoding="utf-8") as f:  # a plain import of a browser module
            f.write("import unittest\nimport sampo.shot\nclass Mentions(unittest.TestCase):\n    def test_it(self):\n"
                    "        self.assertEqual('sampo', 'sampo')\n")
        self.assertFalse(workers.needs_browser("test_routed_y.Mentions", self.tests),
                         "a class that only names the package (import sampo.shot binds sampo.shot, not sampo) runs on any node")
        self.box("a")
        p = self.pool("a")
        for cid in ("test_routed_x.Own", "test_routed_x.Helped"):
            self.assertIsNone(p.take(cid), cid)
        self.assertIsNotNone(p.take("test_routed_x.Plain"), "a class with neither goes to the worker")
        real = os.path.join(PLUGIN, "tests")  # the suite's own classes: the ones red on the pods (A-routing.txt)
        for cid in ("test_fast_equiv.Installer.test_missing_reads_why", "test_fast_equiv.Recorded", "test_fast_equiv.Passthrough",
                    "test_fast_equiv.Reads", "test_fast_equiv.Outward", "test_fastpath.ReadDedupe", "test_native_decisions.AgentDeferral",
                    "test_usage_age.RustMirror"):
            self.assertTrue(workers.needs_cargo(cid, real), cid)  # by its source, not by a name list
        for cid in ("test_design_works.Rendered", "test_fmshot", "test_critique.InABrowser", "test_flow", "test_stories", "test_small_cards",
                    "test_readme", "test_readme_figures", "test_scene_verify", "test_motion_verify", "test_panels", "test_factory_web",
                    "test_lanes.DomSvgBoxExtraction"):
            self.assertTrue(workers.needs_browser(cid, real), cid)

    def test_a_module_level_cargo_or_browser_call_routes_every_class_home(self):  # setUpModule is no class's body
        with open(os.path.join(self.tests, "test_routed_z.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\ndef setUpModule():\n    find_cargo()\n    headless_chrome()\n"
                    "class Plain(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n")
        self.assertTrue(workers.needs_cargo("test_routed_z.Plain", self.tests), "setUpModule builds with cargo for every class")
        self.assertTrue(workers.needs_browser("test_routed_z.Plain", self.tests), "setUpModule drives a browser for every class")
        self.assertTrue(workers.needs_cargo("test_routed_z.Missing", self.tests), "a class the module does not define: the whole module")

    def test_a_class_reaching_cargo_through_three_helper_modules_stays_home(self):  # update -> fastbuild -> build_fast
        for name, text in (("chain_hop_d.py", "def build():\n    find_cargo()\n"),
                           ("chain_hop_c.py", "import chain_hop_d\n\ndef go():\n    chain_hop_d.build()\n"),
                           ("chain_hop_b.py", "import chain_hop_c\n\ndef run():\n    chain_hop_c.go()\n"),
                           ("test_hop_a.py", "import unittest\nimport chain_hop_b\nclass Hops(unittest.TestCase):\n"
                                             "    def test_it(self):\n        chain_hop_b.run()\n"
                                             "class Plain(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n")):
            with open(os.path.join(self.tests, name), "w", encoding="utf-8") as f:
                f.write(text)
        self.assertTrue(workers.needs_cargo("test_hop_a.Hops", self.tests), "a helper of a helper of a helper builds with cargo")
        self.assertFalse(workers.needs_cargo("test_hop_a.Plain", self.tests), "a class that makes no call of the chain runs on any node")

    def test_an_edited_helper_is_seen_by_the_next_routing_decision(self):  # the cache knows the helpers' stamps
        with open(os.path.join(self.tests, "test_hm.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nfrom hm_helper import build\nclass Uses(unittest.TestCase):\n    def test_it(self):\n"
                    "        build()\n")
        helper = os.path.join(self.tests, "hm_helper.py")
        with open(helper, "w", encoding="utf-8") as f:
            f.write("def build():\n    find_cargo()\n")
        self.assertTrue(workers.needs_cargo("test_hm.Uses", self.tests))
        with open(helper, "w", encoding="utf-8") as f:  # the same size: only the stamp tells the two apart
            f.write("def build():\n    gind_cargo()\n")
        os.utime(helper, ns=(time.time_ns() + 10**9, time.time_ns() + 10**9))
        self.assertFalse(workers.needs_cargo("test_hm.Uses", self.tests), "the helper no longer builds with cargo")

    def test_a_new_nested_helper_changes_both_routes_even_for_a_warm_importer(self):
        from sampo import gatereach
        def write(name, src):
            with open(os.path.join(self.tests, name + ".py"), "w") as f:
                f.write(src)

        write("outer_helper", "from tool_helper import invoke\ndef launch():\n    invoke()\n")
        names = ["test_first", "test_second"]
        for name in names:
            write(name, "from outer_helper import launch\nclass Uses:\n    def test_one(self):\n        launch()\n")
        # The second importer and the browser query both see a cached outer helper.
        def routes():
            return [(workers.needs_cargo(name + ".Uses", self.tests),
                     workers.needs_browser(name + ".Uses", self.tests)) for name in names]

        with mock.patch.object(gatereach, "_parse", wraps=gatereach._parse) as parsed:
            self.assertEqual(routes(), [(False, False)] * 2)
            write("tool_helper", "def invoke():\n    find_cargo()\n    headless_chrome()\n")
            self.assertEqual(routes(), [(True, True)] * 2)
            os.remove(os.path.join(self.tests, "tool_helper.py"))
            self.assertEqual(routes(), [(False, False)] * 2)
            write("tool_helper", "def invoke():\n    headless_chrome()\n")
            self.assertEqual(routes(), [(False, True)] * 2)
            outer = os.path.join(self.tests, "outer_helper.py")
            self.assertEqual(sum(call.args[0] == outer for call in parsed.call_args_list), 1)

    def test_a_class_reaching_cargo_through_a_helper_that_runs_the_program_by_name_stays_home(self):  # argv "cargo"
        with open(os.path.join(self.tests, "argv_helper_x.py"), "w", encoding="utf-8") as f:
            f.write("import subprocess\n\ndef build():\n    subprocess.run([\"cargo\", \"build\"])\n")
        with open(os.path.join(self.tests, "test_argv_x.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nfrom argv_helper_x import build\nclass Runs(unittest.TestCase):\n    def test_it(self):\n"
                    "        build()\nclass Plain(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n")
        self.assertTrue(workers.needs_cargo("test_argv_x.Runs", self.tests), "a helper that runs cargo by its program name")
        self.assertFalse(workers.needs_cargo("test_argv_x.Plain", self.tests), "a class with no helper runs on any node")

    def test_a_helper_that_runs_cargo_as_a_shell_string_or_a_path_stays_home(self):
        runs = {"shell": "subprocess.run('cargo build --release', shell=True)",
                "chain": "subprocess.run('cd x && cargo build', shell=True)",
                "env": "subprocess.run('RUSTFLAGS=-O nice cargo test', shell=True)",
                "path": "subprocess.run(['/home/u/.cargo/bin/cargo', 'build'])",
                "plain": "subprocess.run(['ls', '-l'], shell=False)",
                "prose": "print('install cargo first, then retry')"}
        for key, call in runs.items():
            with open(os.path.join(self.tests, f"prog_helper_{key}.py"), "w", encoding="utf-8") as f:
                f.write(f"import subprocess\n\ndef build():\n    {call}\n")
            with open(os.path.join(self.tests, f"test_prog_{key}.py"), "w", encoding="utf-8") as f:
                f.write(f"import unittest\nfrom prog_helper_{key} import build\nclass Runs(unittest.TestCase):\n"
                        "    def test_it(self):\n        build()\n")
            self.assertEqual(workers.needs_cargo(f"test_prog_{key}.Runs", self.tests), key not in ("plain", "prose"), key)

    def test_a_shell_wrapper_or_a_timeout_before_cargo_still_runs_cargo(self):
        from sampo import gatereach
        for text in ("bash -c 'cargo build'", "sh -c \"cd x && cargo test\"", "timeout 60 cargo build", "nice -n 5 cargo build"):
            self.assertTrue(gatereach.runs_program(text, frozenset({"cargo"})), text)
        for text in ("bash -c 'ls -l'", "echo cargo is rust's", "timeout 60 ls", "install cargo first"):
            self.assertFalse(gatereach.runs_program(text, frozenset({"cargo"})), text)

    def test_a_same_size_edit_that_keeps_its_mtime_is_seen(self):
        from sampo import gatereach
        path = os.path.join(self.tests, "stamp_x.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write("find_cargo()\n")
        st = os.stat(path)
        before = gatereach.file_stamp(path)
        time.sleep(0.02)
        with open(path, "w", encoding="utf-8") as f:
            f.write("gind_cargo()\n")
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))  # cp -p, rsync -t: the old mtime back
        self.assertNotEqual(gatereach.file_stamp(path), before)
        self.assertFalse(gatereach.stamp_ok(path, before))

    def test_a_write_killed_before_its_replace_leaves_a_temp_file_that_is_pruned_by_age(self):
        from sampo import gatereach
        folder = tempfile.mkdtemp(prefix="gate-tmp-")
        self.addCleanup(shutil.rmtree, folder, True)
        old, fresh, mine = (os.path.join(folder, n) for n in (".gate-reach-old", ".gate-reach-new", "gate-reach-" + "0" * 16 + ".json"))
        for p in (old, fresh, mine):
            open(p, "w").close()
        os.utime(old, (time.time() - 7200, time.time() - 7200))
        gatereach._prune(mine)
        self.assertEqual(sorted(os.listdir(folder)), sorted([os.path.basename(fresh), os.path.basename(mine)]))

    def test_a_class_that_only_calls_devtools_routes_home(self):
        with open(os.path.join(self.tests, "test_dev.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nfrom helpers import devtools\nclass Drives(unittest.TestCase):\n    def test_it(self):\n"
                    "        devtools(None, 'u', 'p', '', '', 0, 'x')\nclass Plain(unittest.TestCase):\n    def test_it(self):\n"
                    "        self.assertTrue(True)\n")
        self.assertTrue(workers.needs_browser("test_dev.Drives", self.tests), "devtools launches a browser")
        self.assertFalse(workers.needs_browser("test_dev.Plain", self.tests))

    def test_a_class_that_finds_playwright_routes_home(self):  # T-14595 review 2: smoke.playwright finds the crawl's browser package
        with open(os.path.join(self.tests, "test_pw.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nfrom sampo.smoke import playwright\nclass Crawls(unittest.TestCase):\n    def test_it(self):\n"
                    "        playwright('.')\nclass Plain(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n")
        self.assertTrue(workers.needs_browser("test_pw.Crawls", self.tests), "playwright drives a browser")
        self.assertFalse(workers.needs_browser("test_pw.Plain", self.tests))

    def test_a_file_gone_between_listing_and_stat_does_not_stop_the_prune(self):  # T-14595 review 2: one race, the rest still go
        from sampo import gatereach
        folder = tempfile.mkdtemp(prefix="gate-tmp-")
        self.addCleanup(shutil.rmtree, folder, True)
        old, gone, mine = (os.path.join(folder, n) for n in (".gate-reach-old", ".gate-reach-gone", "gate-reach-" + "0" * 16 + ".json"))
        for p in (old, gone, mine):
            open(p, "w").close()
        os.utime(old, (time.time() - 7200, time.time() - 7200))
        real = os.stat

        def racing(p, *a, **k):
            if p == gone:  # a concurrent writer renamed it after the listing
                raise FileNotFoundError(p)
            return real(p, *a, **k)
        with mock.patch.object(gatereach.os, "stat", side_effect=racing):
            gatereach._prune(mine)
        self.assertFalse(os.path.exists(old), "the stale temp file is still pruned")

    def test_a_method_id_routes_as_its_class_does(self):
        with open(os.path.join(self.tests, "test_mid.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nclass Builds(unittest.TestCase):\n    def test_it(self):\n        find_cargo()\n"
                    "class Plain(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n")
        self.assertTrue(workers.needs_cargo("test_mid.Builds.test_it", self.tests), "the method of a cargo class goes with it")
        self.assertFalse(workers.needs_cargo("test_mid.Plain.test_it", self.tests), "the method of a plain class stays free")

    def test_the_kept_file_is_one_per_lib_tree_and_none_without_a_home(self):
        from sampo import gatereach
        saved = dict(gatereach._STATE)
        self.addCleanup(gatereach._STATE.update, saved)
        base = tempfile.mkdtemp(prefix="gate-path-")
        self.addCleanup(shutil.rmtree, base, True)
        gatereach._STATE["path"] = None
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": base}):
            got = gatereach._cache_path()
        self.assertEqual(got, os.path.join(base, "sampo", f"gate-reach-{gatereach.lib_key()[:16]}.json"))
        gatereach._STATE["path"] = None
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": "", "HOME": ""}), mock.patch("os.path.expanduser", return_value="~"):
            self.assertEqual(gatereach._cache_path(), "", "no absolute cache folder: nothing is kept")
        folder = os.path.join(base, "sampo")  # other trees' files: the newest few stay, the unkeyed one of an older version goes
        os.makedirs(folder)
        names = [f"gate-reach-{i:016x}.json" for i in range(7)] + ["gate-reach.json", "notes.txt"]
        for i, n in enumerate(names):
            fp = os.path.join(folder, n)
            open(fp, "w").close()
            os.utime(fp, (1000 + i, 1000 + i))
        mine = os.path.join(folder, f"gate-reach-{gatereach.lib_key()[:16]}.json")
        open(mine, "w").close()
        gatereach._prune(mine)
        left = sorted(os.listdir(folder))
        self.assertIn("notes.txt", left)
        self.assertIn(os.path.basename(mine), left)
        self.assertNotIn("gate-reach.json", left)
        self.assertEqual(len([n for n in left if n.startswith("gate-reach-")]), gatereach._KEPT + 1, left)

    def test_the_gate_call_names_have_one_source(self):
        from sampo import gatereach
        self.assertIs(workers.CARGO_CALLS, gatereach.GATE_CALLS[0])
        self.assertIs(workers.BROWSER_CALLS, gatereach.GATE_CALLS[1])

    def test_the_trees_files_are_listed_once_for_all_workers(self):
        self.box("a")
        self.box("b")
        with mock.patch.object(workers, "tree_files", wraps=workers.tree_files) as tf:
            self.pool("a", "b")
        self.assertEqual(tf.call_count, 1)

    # ---- T-11091 round 3: one container per run and worker
    def recording(self):
        """Local transports that note begin and end, as the pool calls them."""
        calls = []

        class Rec(workers.Local):
            def begin(s, handle, secs, cpus=0, mem_mb=0):
                calls.append(("begin", s.name, secs, cpus, mem_mb))
                return handle

            def end(s, session=None):
                calls.append(("end", s.name))
        return calls, mock.patch.dict(workers.__dict__, {"transport_for": lambda e: Rec(e)})

    def test_the_pool_begins_once_per_worker_with_the_runs_deadline_and_ends_it_at_close(self):
        self.box("a", cores=3)
        self.box("b")
        calls, patch = self.recording()
        with patch:
            reg = workers.registry()
            p = workers.Pool([reg["workers"][n] for n in ("a", "b")], self.repo, "tests", deadline=500).start()
            for t in p.threads:
                t.join(30)
            begins = [x for x in calls if x[0] == "begin"]
            self.assertEqual(sorted(x[1] for x in begins), ["a", "b"])
            for x in begins:
                self.assertTrue(400 <= x[2] <= 500, x)  # the deadline left, so the container lasts to the run's end
                self.assertGreaterEqual(x[3], 1)  # a cpu cap and a memory cap are passed
            p.close()
            p.close()
        self.assertEqual({x[1] for x in calls if x[0] == "end"}, {"a", "b"})  # a second close reaches the transport's own no-op

    def test_a_suspect_worker_keeps_its_container_until_the_pool_closes(self):  # T-12678
        self.box("a")
        calls, patch = self.recording()
        with patch:
            reg = workers.registry()
            p = workers.Pool([reg["workers"]["a"]], self.repo, "tests").start()
            for t in p.threads:
                t.join(30)
            lease = p.take("test_ok.Ok", est=1.0, waited=1.0)  # never measured: tried once the local queue held it est
            p.suspect(lease, "lost it")
            for t in threading.enumerate():
                if t.name.startswith("worker-end-"):
                    t.join(5)
            self.assertNotIn(("end", "a"), calls)  # a class leased there still runs in it
            self.assertIsNone(p.take("test_ok.Ok", est=1.0, waited=1.0))  # but no new lease goes there
            p.close()
        self.assertIn(("end", "a"), calls)

    def test_a_remote_pass_is_excluded_from_the_cache_write_by_name(self):
        with open(os.path.join(os.path.dirname(HERE), "tests", "run.py")) as f:
            src = f.read()
        i = src.index("remote = {owner(j) for j in REMOTE_RAN if j not in REMOTE_COVER}")
        self.assertIn("ok and c not in remote and None not in cov[c]", src[i:i + 400])


class KeptGreens(SchedulerCase):
    """T-11385: a class that passed on a trusted worker joins the run cache with what it read there, its children too."""

    def setUp(self):
        super().setUp()
        for name, value in (("REMOTE_COVER", {}), ("REMOTE_BY", {}), ("REMOTE_TRUST", {}), ("CAUGHT", set()), ("DOUBTED", {}),
                            ("ALONE", set()), ("LOOKED", set()), ("load_per_cpu", lambda: 0.0), ("COVER_PY", ["recording"]),
                            ("COVERED", {}),  # what an earlier test's class recorded here is not this test's
                            ("RECHECKED", ["one"]), ("RECHECK_RATE", 0.0)):  # no sample but where a test asks for one
            p = mock.patch.object(run, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.no_lead = workers._no_lead
        who = mock.patch.object(workers, "_no_lead", return_value="")  # these tests are the lead's own calls, wherever they run
        who.start()
        self.addCleanup(who.stop)
        for name in ("run.py", "runcover.py", "_run_sampo.py"):  # as in a real checkout: the copy records with its own
            shutil.copy(os.path.join(os.path.dirname(run.__file__), name), os.path.join(self.tests, name))
        self.write("data.txt", "one\n")
        self.write("child.py", "open('data.txt').read()\n")
        self.write("test_reads.py", "import subprocess, sys, unittest\nclass Reads(unittest.TestCase):\n    def test_it(self):\n"
                                    "        subprocess.run([sys.executable, 'child.py'], check=True)\n")
        self.git("add", "-A")

    def write(self, name, text):
        with open(os.path.join(self.tests, name), "w") as f:
            f.write(text)

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def trusted(self, name="a"):
        self.box(name)
        self.assertTrue(workers.set_trusted(name, True))
        return self.pool(name)

    def test_the_reads_of_a_class_and_of_its_child_come_back_as_paths_of_this_tree(self):
        res, err = self.go(self.trusted(), "test_reads.Reads")
        self.assertEqual(res[1], 0, res[2] + err)
        self.assertNotIn("sampo-reads", res[2])
        self.assertEqual(run.REMOTE_BY, {"test_reads.Reads": "a"})
        lines = run.REMOTE_COVER["test_reads.Reads"].splitlines()
        self.assertIn(f"f {os.path.realpath(self.tests)}/data.txt", lines, "only the child read it")
        self.assertFalse([x for x in lines if "box-a" in x], "no path of the worker's copy is left")
        self.assertNotIn("test_reads.Reads", run.COVERED, "no joins marker may stand on a worker's reads")

    def suite(self, runner=(), **more):
        """A toy repo whose run.py knows one trusted worker. Its classes p, q, r (and `more`: name -> the lines that follow)
        each write to self.log, "p there" when they run on the worker. `runner`: (old, new) texts of its run.py. -> self.ran."""
        from test_run_cache import outer
        self.log = os.path.join(self.tmp, "ran.log")  # outside the repo: no record names it
        for n in [*"pqr", *more]:
            self.write(f"{n}.txt", "one\n")
            self.write(f"test_{n}.py", "import os, time, unittest\nclass T(unittest.TestCase):\n    def test_it(self):\n"
                       f"        there = 'box-' in os.getcwd()\n        open({n + '.txt'!r}).close()\n"
                       f"        with open({self.log!r}, 'a') as f:\n            f.write({n!r} + (' there\\n' if there else ' here\\n'))\n"
                       + "".join(f"        {line}\n" for line in more.get(n, "").splitlines()))
        os.symlink(os.path.join(PLUGIN, "lib"), os.path.join(self.repo, "lib"))  # where run.py finds the workers module
        with open(os.path.join(self.tests, "run.py"), encoding="utf-8") as f:
            text = f.read()
        for old, new in (("\nSAMPLE = 0.1 ", "\nSAMPLE = 0.0 "), ("\nLOAD_BAR = 1.5 ", "\nLOAD_BAR = 1e9 "),
                         ("\nRECHECK_RATE = 0.02 ", "\nRECHECK_RATE = 0.0 "), *runner):
            # nothing is drawn (a reuse to run again, a second green of the worker to look at here), no load of this machine counts
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        self.write("run.py", text)
        with open(os.path.join(self.repo, ".gitignore"), "a") as f:
            f.write("/lib\n__pycache__/\n")
        self.git("add", "-A")
        self.git("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "three classes")
        self.box("a")
        workers.set_trusted("a", True)
        workers.set_first(True)
        # No slots, as in every other nested-run fixture: beside a merge these queued a minute each behind the merge itself (T-15613)
        self.env = outer(XDG_CACHE_HOME=os.path.join(self.tmp, "cache"), FOREMAN_SLOTS="0", FM_TEST_TIMES=os.path.join(self.tmp, "t.json"))
        self.env.pop("SAMPO_WORKERS", None)
        return self.ran

    def start(self, *names, repo=None):
        with contextlib.suppress(FileNotFoundError):
            os.remove(self.log)
        repo = repo or self.repo
        p = subprocess.Popen([sys.executable, os.path.join(repo, "tests", "run.py"), *("test_" + n for n in names or "pqr")],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=self.env, cwd=repo)
        self.addCleanup(p.stdout.close)
        return p

    def logged(self):
        with contextlib.suppress(FileNotFoundError), open(self.log) as f:
            return sorted(f.read().splitlines())
        return []

    def ran(self, *names, code=0, repo=None):
        """run.py over these classes: (the lines they wrote, its output)."""
        p = self.start(*names, repo=repo)
        out = p.communicate(timeout=100)[0]
        self.assertEqual(p.returncode, code, out)
        return self.logged(), out

    def held(self, repo=None):
        """{class letter: the workers named by its newest record, () for one that ran here}, from the run cache's file."""
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": self.env["XDG_CACHE_HOME"]}):
            self.cache = run.cache_path(os.path.join(os.path.realpath(repo or self.repo), ".git"))
        recs = run.load_cache(self.cache)[1]
        self.assertFalse([c for c, (r, *_) in recs.items() if "*" in r[2]], "no green is held by the whole tree")
        return {c[5]: tuple(x.partition(":")[0] for x in run._by_workers(r)) for c, (r, *_) in recs.items()}

    def caught(self):
        """Another run catches the worker, and ends before it could drop a record."""
        pool = self.pool("a")
        pool.distrust(mock.Mock(w=pool.ws[0]), "called m.X green, red here")
        pool.close(5)

    def test_cache_a_second_run_sends_nothing_again_and_an_edit_sends_only_the_class_that_read_it(self):
        """The whole of run.py, twice and once more, with one trusted worker on this machine."""
        ran = self.suite()
        first, err = ran()
        self.assertEqual([x for x in first if x.endswith("there")], ["p there", "q there", "r there"], err)
        self.assertEqual(len(first), 4, "and the run's first green was looked at here")
        self.assertEqual(sorted(self.held().values()), [(), ("a",), ("a",)])
        again, err = ran()
        self.assertEqual(again, [], err)
        self.write("q.txt", "two\n")
        edited, err = ran()
        self.assertEqual({x[0] for x in edited}, {"q"}, err)

    def test_a_kept_green_counts_only_under_the_trust_it_was_given_in(self):
        ran = self.suite()
        ran()
        mine = {c for c, who in self.held().items() if who}
        self.assertEqual(len(mine), 2)
        cache, aside = self.env["XDG_CACHE_HOME"], os.path.join(self.tmp, "aside")
        shutil.copytree(cache, aside)
        kept = {name: workers._read(name, {}) for name in (workers.REGISTRY, workers.HEALTH)}

        def off():
            workers.set_trusted("a", False)

        def on():
            workers.set_trusted("a", True)

        def dropped():
            run.drop_worker(self.cache, "a")

        def damaged():
            with open(workers._path(workers.HEALTH), "w") as f:
                f.write("{")
        for name, steps, again in (("nothing happened", [], set()), ("off", [off], mine), ("off and on", [off, on], mine),
                                   ("on once more", [on], mine), ("caught by a run that was killed", [self.caught], mine),
                                   ("caught, dropped, trusted again", [self.caught, dropped, on], mine),
                                   ("health file damaged", [damaged], mine)):
            with self.subTest(name):
                for file, data in kept.items():
                    workers._save_state(file, data)
                for step in steps:
                    step()
                shutil.rmtree(cache)  # the older copy of the cache comes back, whatever was dropped
                shutil.copytree(aside, cache)
                got, err = ran()
                self.assertEqual({x[0] for x in got}, again, err)

    def test_another_repositorys_cache_keeps_no_green_of_a_worker_caught_here(self):
        ran = self.suite()
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "clone", "-q", self.repo, other], check=True, capture_output=True)
        os.symlink(os.path.join(PLUGIN, "lib"), os.path.join(other, "lib"))
        ran(repo=other)
        mine = {c for c, who in self.held(other).items() if who}
        self.assertEqual((len(mine), ran(repo=other)[0]), (2, []))
        ran()
        self.caught()
        self.held()
        self.assertTrue(run.drop_worker(self.cache, "a"), "this repository's own records go")
        got, err = ran(repo=other)
        self.assertEqual({x[0] for x in got}, mine, err)

    def test_a_run_that_saves_late_keeps_no_green_of_a_worker_another_run_caught(self):
        flag = os.path.join(self.tmp, "flag")
        self.suite(s=f"for _ in range(600):\n    if os.path.exists({flag!r}):\n        break\n    time.sleep(0.05)")
        p = self.start(*"pqrs")
        end = time.time() + 40
        while len([x for x in self.logged() if x.endswith("there")]) < 4 and time.time() < end:
            time.sleep(0.05)
        self.caught()
        with open(flag, "w"):
            pass
        out = p.communicate(timeout=100)[0]
        self.assertEqual(p.returncode, 0, out)
        self.assertEqual({x for x in self.logged() if x.endswith("here") and "there" not in x},
                         {"p here", "q here", "r here", "s here"}, out)
        self.assertEqual(set(self.held().values()), {()}, "each ran here after all and is kept as that")

    def test_what_a_run_skipped_on_the_word_of_a_worker_it_then_catches_runs_after_all(self):
        ran = self.suite(x="self.assertTrue(there)")
        ran()
        mine = {c for c, who in self.held().items() if who}
        got, err = ran(*"pqrx", code=1)
        self.assertIn("called it green and it is red here", err)
        self.assertEqual({x for x in got if x[0] != "x"}, {c + " here" for c in mine}, err)

    def test_a_worker_caught_in_the_last_rerun_loses_its_greens_of_this_run_too(self):
        """x is green in the first run. In the second it is red there and here, so it runs once more at the end, and now the
        worker calls it green while it is red here twice."""
        count = os.path.join(self.tmp, "count")
        ran = self.suite(runner=(("\nSAMPLE = 0.0 ", "\nSAMPLE = 1.0 "),
                                 ("    if RECHECKED and random.random() >= RECHECK_RATE:", "    if job != 'test_x.T':")),
                         x=f"n = os.path.getsize({count!r}) if os.path.exists({count!r}) else 0\n"
                           f"with open({count!r}, 'a') as f:\n    f.write('x')\nself.assertIn(n, (0, 1, 4))")
        first, err = ran(*"pqrx")
        self.assertEqual(first, ["p there", "q there", "r there", "x here", "x there"], err)
        for n in "pqr":
            self.write(f"{n}.txt", "two\n")
        got, err = ran(*"pqrx", code=1)
        self.assertEqual([x for x in got if x[0] == "x"], ["x here"] * 3 + ["x there"] * 2, err)
        self.assertIn("called it green and it is red here, twice", err)
        self.assertEqual([x for x in got if x[0] != "x"], ["p here", "p there", "q here", "q there", "r here", "r there"], err)

    def test_two_reds_on_a_loaded_machine_are_a_doubt_and_one_look_alone_settles_it(self):
        green, red, cut = (("test_reads.Reads", code, text, 1, 1.0) for code, text in ((0, "OK"), (1, "FAIL"), (-9, "killed")))
        for name, alone, load, code, trusted, caught in (
                ("green alone", green, 9.0, 0, True, set()), ("red alone, still loaded", red, 9.0, 1, False, set()),
                ("red alone, load gone", red, 0.1, 1, False, {"a"}), ("cut short", cut, 9.0, 1, False, set())):
            with self.subTest(name), mock.patch.object(run, "RECHECKED", []), mock.patch.object(run, "CAUGHT", set()), \
                    mock.patch.object(run, "load_per_cpu", return_value=9.0) as busy:
                if "a" not in workers.registry()["workers"]:
                    self.box("a")
                workers.set_trusted("a", True)
                pool = self.pool("a")
                with mock.patch.object(run, "_run_one", side_effect=[red, red]):
                    res, err = self.go(pool, "test_reads.Reads")
                self.assertEqual((res[1], run.CAUGHT, run.REMOTE_COVER), (1, set(), {}), err)
                self.assertFalse(workers.trusted("a"), "in doubt until it is settled")
                busy.return_value = load
                seen = []

                def once(cid):
                    seen.append((cid, cid in run.ALONE))
                    return alone
                with mock.patch.object(run, "WORKER_POOL", [pool]), mock.patch("sys.stderr", io.StringIO()):
                    (got,) = run._look_alone([res], once)
                self.assertEqual((seen, got[1], run.DOUBTED), ([("test_reads.Reads", True)], code, {}))
                self.assertEqual((workers.trusted("a"), run.CAUGHT), (trusted, caught))
                self.assertEqual(bool(workers.skipped("a")), bool(caught), "a doubt keeps no worker from its classes")

    def test_a_class_looked_at_alone_runs_here_even_with_workers_first(self):
        pool = self.trusted()
        pool.first = True
        with mock.patch.object(run, "ALONE", {"test_ok.Ok"}):
            res, err = self.go(pool, "test_ok.Ok")
        self.assertEqual((res[1], run.REMOTE_RAN & {"test_ok.Ok"}), (0, set()), err)
        self.assertIn("looked at once more alone", err)

    def test_a_loaded_whole_run_keeps_the_worker_and_none_of_its_greens(self):
        # a run looks again at its first green of a worker, and which of the four that is depends on the machine: here it is x
        ran = self.suite(runner=(("\nLOAD_BAR = 1e9 ", "\nLOAD_BAR = -1.0 "),
                                 ("    if RECHECKED and random.random() >= RECHECK_RATE:", "    if job != 'test_x.T':")), x="self.assertTrue(there)")
        got, err = ran(*"pqrx", code=1)
        self.assertIn("looked at once more alone", err)
        self.assertEqual((workers.distrusted("a"), workers.trusted("a")), (None, False), err)
        self.assertNotIn(("a",), set(self.held().values()))

    def test_trust_after_a_catch_takes_a_logged_reason_and_only_the_lead_gives_it(self):
        self.box("a")
        p = workers.c.find_project(self.repo, create=True)
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(self.repo)
        say(ns("trust", ["a"]))  # nobody caught it: no reason needed
        for end in (self.caught, lambda: workers.doubt("a", "m.Y was red here")):
            for words in (["a"], ["a", "off"]):
                end()
                with self.assertRaisesRegex(Exception, "--why"):
                    say(ns("trust", words))
                with self.assertRaisesRegex(Exception, "--why"):
                    say(ns("trust", words, why="ok"))
                self.assertFalse(workers.trusted("a"))
                say(ns("trust", words, why="the class reads the clock, fixed in T-1"))
                self.assertEqual((workers.trusted("a"), workers.skipped("a")), (words == ["a"], None))
        rows = [e["data"] for e in workers.c.ledger_events(p, ["worker_trust"])]
        self.assertEqual([(r["worker"], r["on"], bool(r["was"]), r["why"][:9]) for r in rows],
                         [("a", True, False, "")] + [("a", on, True, "the class") for on in (True, False)] * 2)
        self.assertEqual(json.loads(say(ns("list", json=True)))["workers"][0]["taken_back"]["why"],
                         "the class reads the clock, fixed in T-1")

    def test_the_command_line_takes_the_trust_action_and_its_reason(self):
        from sampo import cli
        got = cli._build_parser("workers").parse_args(["workers", "trust", "a", "off", "--why", "a stale image"])
        self.assertEqual((got.action, got.words, got.why), ("trust", ["a", "off"], "a stale image"))
        self.box("a")
        workers._set_distrusted("a", "called m.X green, red here")
        got = cli._build_parser("workers").parse_args(["workers", "trust", "a", "--why", "a stale image, built again"])
        self.assertIn("kept as one that passed here", say(got))
        self.assertTrue(workers.trusted("a"))

    def test_a_builder_a_worker_and_a_headless_run_give_no_trust(self):
        self.box("a")
        real = self.no_lead
        clean = {k: "" for k in ("FOREMAN_WORKER_OF", "FOREMAN_DRIVE_TASK", "CLAUDE_CODE_ENTRYPOINT")}
        for name, env, lane in (("worker", {"FOREMAN_WORKER_OF": "s1"}, False), ("headless", {"FOREMAN_DRIVE_TASK": "T-1"}, False),
                                ("headless", {"CLAUDE_CODE_ENTRYPOINT": "sdk-cli"}, False), ("lane", {}, True), ("", {}, False)):
            with self.subTest(name), mock.patch.dict(os.environ, {**clean, **env}), \
                    mock.patch.object(workers.c, "caller_is_lane", return_value=lane), mock.patch.object(workers, "_no_lead", real):
                if not name:
                    self.assertIn("kept as one", say(ns("trust", ["a"])))
                    continue
                for words in (["a"], ["a", "on"]):
                    with self.assertRaisesRegex(workers.c.PolicyError, name):
                        say(ns("trust", words, why="a good reason"))
                say(ns("trust", ["a", "off"]))  # less trust is anybody's to ask for
                workers._set_distrusted("a", "called m.X green, red here")
                with self.assertRaisesRegex(workers.c.PolicyError, name):  # but not to take a catch back
                    say(ns("trust", ["a", "off"], why="a good reason"))
                self.assertTrue(workers.distrusted("a"))
                workers.set_trusted("a", False)

    def test_one_red_here_without_a_second_look_ends_the_trust_until_it_is_given_again(self):
        pool = self.trusted()
        green, red, cut = (("test_reads.Reads", code, text, 1, 1.0) for code, text in ((0, "OK"), (1, "FAIL"), (-9, "killed")))
        seen = []

        def looks(*answers):
            answers = iter(answers)

            def look(*a, **k):
                seen.append(workers.trusted("a"))
                return next(answers)
            return mock.patch.object(run, "_run_one", side_effect=look)
        with mock.patch.object(run, "RECHECKED", []), looks(red, green):
            self.go(pool, "test_reads.Reads")
        self.assertEqual((seen, workers.trusted("a")), ([True, False], True), "in doubt between the two looks only")
        with mock.patch.object(run, "RECHECKED", []), looks(red, cut):
            self.go(pool, "test_reads.Reads")
        self.assertFalse(workers.trusted("a"))
        self.assertIsNone(workers.skipped("a"), "it still runs classes, its greens are not kept")
        self.assertIn("greens not kept: test_reads.Reads", say(ns("list")))
        workers.set_trusted("a", True)
        self.assertTrue(workers.trusted("a"))

    def test_trust_off_says_what_it_does(self):
        self.box("a")
        self.assertIn("no pass it gave before counts any more", say(ns("trust", ["a", "off"])))

    def test_a_page_opened_on_a_worker_is_a_page_of_this_tree_or_the_green_is_not_kept(self):
        import base64
        import hashlib
        import zlib

        def back(line):
            text = json.dumps(["/w/", "/tmp/x"]) + "\nf /w/tests/test_ok.py\n" + line
            blob = base64.b64encode(zlib.compress(text.encode())).decode()
            bound = hashlib.sha256((repr(["n"]) + blob).encode()).hexdigest()
            return run._take_reads(f"OK\nsampo-reads {blob} {bound}\n", ["n"], self.repo)[1]

        def paths(text):
            return run.run_paths(set(), [text], self.repo, blobs, ["tests/data.txt"], "test_ok.Ok", away=True)
        blobs = {"tests/test_ok.py": "1", "tests/data.txt": "2", "a page.html": "3"}
        for url in ("file:///w/a%20page.html", "file:///w/a page.html", "FILE://localhost/w/a%20page.html?x=1#y"):
            self.assertIn("*", paths(back(f"* page {url}")), url)
        self.assertNotIn("*", paths(back("* page file:///w/tests/data.txt")), "a declared page")
        self.assertNotIn("*", paths(back("* page file:///tmp/x/made.html")), "one the class made in its own folder")
        for url in ("file:///opt/b.html", "file:b.html", "chrome://version", "file:///wide/a.html", "file:///w/../etc/x.html"):
            self.assertIsNone(back(f"* page {url}"), url)

    def test_an_ignored_file_that_is_here_and_was_not_there_keeps_no_green(self):
        self.write("local.cfg", "here only\n")
        blobs = {"tests/test_ok.py": "1"}  # git ignores local.cfg: it is in no list
        met = run._met_all(self.repo, blobs, list(blobs))
        for kind in "fm":
            line = f"{kind} {self.tests}/local.cfg"
            self.assertEqual(run.covered(line, self.repo, blobs), set(), "a class that ran here is judged as before")
            got = run.covered(line, self.repo, blobs, away=True)
            self.assertEqual((got, met(got)), ({"?tests/local.cfg"}, False))
        self.assertFalse(met({"tests/"}), "nor does one that listed the folder it is in")

    def test_every_green_of_a_caught_worker_runs_again_and_so_do_those_of_one_caught_meanwhile(self):
        res = lambda j, code=0, n=1: (j, code, "", n, 1.0)  # noqa: E731
        by = {"m.A": "a", "m.B": "b", "m.C": "a", "m.D": "c"}
        for d, got in ((run.REMOTE_BY, by), (run.REMOTE_COVER, dict.fromkeys(by, "f x"))):
            d.update(got)
        run.REMOTE_RAN.update(by)
        run.CAUGHT.add("a")
        asked = []

        def again(jobs):
            asked.append(jobs)
            if len(asked) == 1:  # the first redo went to b, for one of them, and b is caught by it
                run.REMOTE_RAN.add("m.C")
                run.REMOTE_BY["m.C"] = "b"
                run.CAUGHT.add("b")
                return [res(j) for j in jobs]
            return [res("m.B"), res("m.C", 1)] if len(asked) == 2 else self.fail("a third round")
        with mock.patch("sys.stderr", io.StringIO()):
            got = run._redo_caught([res(j) for j in [*by, "m.Here"]], again)
        self.assertEqual(asked, [["m.A", "m.C"], ["m.B", "m.C"]])
        self.assertEqual([(r[0], r[1]) for r in got], [("m.A", 0), ("m.B", 0), ("m.C", 1), ("m.D", 0), ("m.Here", 0)])
        self.assertEqual((run.REMOTE_RAN, run.REMOTE_BY), ({"m.D"}, {"m.D": "c"}))

    def test_an_untrusted_workers_green_brings_no_reads(self):
        self.box("a")
        res, _ = self.go(self.pool("a"), "test_reads.Reads")
        self.assertEqual(res[1], 0, res[2])
        self.assertIn("test_reads.Reads", run.REMOTE_RAN)
        self.assertEqual(run.REMOTE_COVER, {})

    def test_forged_green_the_worker_is_caught_and_stays_out(self):
        pool = self.trusted()
        with mock.patch.object(run, "RECHECKED", []):
            res, err = self.go(pool, "test_there.There")  # green only in the worker's copy
        self.assertNotEqual(res[1], 0, "the result is the one from here")
        self.assertIn("called it green and it is red here", err)
        self.assertEqual((run.CAUGHT, run.REMOTE_COVER), ({"a"}, {}))
        self.assertNotIn("test_there.There", run.REMOTE_RAN)
        self.assertIsNone(pool.take("test_ok.Ok", est=1.0, waited=1.0))
        self.assertFalse(workers.trusted("a"))
        self.assertIn("distrusted", workers.skipped("a"))
        self.assertIsNone(workers.open_pool(self.tests, deadline=99999), "the next run does without it")
        self.assertIn("greens not kept: called test_there.There green", say(ns("list")))
        self.assertIn("kept as one that passed here", say(ns("trust", ["a"], why="a stale image, built again")))
        self.assertTrue(workers.trusted("a"))
        self.assertIsNone(workers.skipped("a"))

    def test_the_first_green_of_a_run_is_looked_at_here_and_a_cut_look_keeps_nothing(self):
        pool = self.trusted()
        with mock.patch.object(run, "RECHECKED", []) as looked:
            res, _ = self.go(pool, "test_reads.Reads")
            self.assertEqual((res[1], looked, run.REMOTE_COVER), (0, ["test_reads.Reads"], {}))
            self.assertNotIn("test_reads.Reads", run.REMOTE_RAN, "the green is this machine's own")
            self.go(pool, "test_ok.Ok")
            self.assertEqual(looked, ["test_reads.Reads"])
            self.assertIn("test_ok.Ok", run.REMOTE_COVER)
        cut = ("test_reads.Reads", -9, "killed", 0, 1.0)
        red = ("test_reads.Reads", 1, "FAIL", 1, 1.0)
        for looks, code in (([cut], 0), ([red, cut], 1)):
            with self.subTest(looks=looks), mock.patch.object(run, "RECHECKED", []), \
                    mock.patch.object(run, "_run_one", side_effect=looks):
                res, _ = self.go(pool, "test_reads.Reads")
                self.assertEqual(res[1], code)
                self.assertNotIn("test_reads.Reads", run.REMOTE_COVER)
                self.assertFalse(run.CAUGHT, "one red here is no proof")

    def test_reads_of_another_attempt_or_a_damaged_line_are_not_taken(self):
        import base64
        import hashlib
        import zlib
        blob = base64.b64encode(zlib.compress(b'["/w/", "/tmp/x"]\nf /w/a.py\nf /work/a.py\nr /w\0HEAD\nr /tmp/x/app\0HEAD')).decode()
        line = lambda args, b=blob: f"OK\nsampo-reads {b} {hashlib.sha256((repr(args) + b).encode()).hexdigest()}\n"  # noqa: E731
        body, reads = run._take_reads(line(["n1"]), ["n1"], "/repo")
        temp = os.path.join(os.path.realpath(tempfile.gettempdir()), "fmtest-0-worker")
        self.assertEqual(body, "OK\n")
        self.assertEqual(reads.splitlines()[:2], ["f /repo/a.py", "f /work/a.py"])
        self.assertIn("r /repo\0HEAD", reads)
        self.assertIn(f"r {temp}/app\0HEAD", reads, "a scratch repo there is known as one here")
        self.assertTrue(run._in_temp(f"{temp}/app", ("/repo/",)))
        self.assertEqual(run._take_reads(line(["n1"]), ["n2"], "/repo"), ("OK\n", None))
        self.assertEqual(run._take_reads(line(["n1"], blob[:-8]), ["n1"], "/repo"), ("OK\n", None))
        self.assertEqual(run._take_reads("OK\n", ["n1"], "/repo"), ("OK\n", None))

    def test_a_green_that_met_less_than_the_tree_is_not_kept(self):
        self.write("local.txt", "here only\n")
        os.makedirs(os.path.join(self.tests, "whole", "__pycache__"))
        self.write("whole/c.py", "")
        blobs = {"a.py": "1", "lib/b.py": "2", "lib/secret.txt": "3", "whole/c.py": "5", "\0HEAD": "4"}
        met = run._met_all(self.tests, blobs, ["a.py", "lib/b.py", "whole/c.py"])
        for paths, kept in (({"a.py::", "a.py::f", "lib/b.py", "whole/"}, True), ({"?gone.txt", "?lib"}, True),
                            ({"lib/secret.txt"}, False), ({"lib/"}, False), ({"./"}, False), ({"\0HEAD:a.py"}, False),
                            ({run.GIT_STATE}, False), ({"?local.txt"}, False), ({"*"}, False), ({"gone/"}, False)):
            self.assertEqual(met(paths), kept, paths)
        self.assertFalse(run._met_all(self.tests, {"a.py": "1"}, ["a.py"])({"*"}), "what nobody can list was read")

    def test_the_record_names_its_worker_and_goes_with_it(self):
        path = os.path.join(self.tmp, "cache.json")
        there, here = ["d1", 1, ["a.py"], None, False, ["a"]], ["d1", 1, ["a.py"], [0.5, 1]]
        run.save_cache(path, {"m.A": there, "m.B": there}, 0)
        self.assertEqual(run.load_cache(path)[1]["m.A"], [there])
        run.save_cache(path, {"m.B": here}, 0)
        run.save_cache(path, {"m.B": there}, 0)  # a green from here is not traded for a worker's
        self.assertEqual(run.load_cache(path)[1]["m.B"], [here])
        run.save_cache(path, {"m.C": there}, 0, trunk=True)
        self.assertEqual(run.load_cache(path)[1]["m.C"][0][4:], [True, ["a"]])
        run.save_cache(path, {"m.C": ["d2", 1, ["a.py"]]}, 0, trunk=True)
        self.assertEqual(run.drop_worker(path, "a"), ["m.A", "m.C"], "the demoted record kept its name")
        self.assertEqual(sorted(run.load_cache(path)[1]), ["m.B", "m.C"])
        self.assertEqual(run.drop_worker(path, "a"), [])


class SitsOut(SchedulerCase):  # T-14703: two boxes sat out 15 minutes, and a 30 minute run never asked them again or said so
    def benched(self, seconds):
        self.box("a")
        workers.note_health("a", False, "lost a class: exit 137")
        data = workers.health()
        # T-12678: asked again TTL_BAD after its last bad answer, long before the mark itself ends
        data["a"].update(ts=time.time() + seconds - workers.TTL_BAD, suspect_until=time.time() + workers.SUSPECT_S)
        workers._save_state(workers.HEALTH, data)

    def open(self, deadline):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            p = workers.open_pool(self.tests, deadline=deadline)
        if p is not None:
            self.addCleanup(p.close, 5)
        return p, err.getvalue()

    def test_a_long_run_takes_a_box_back_once_its_time_is_over(self):
        self.benched(1.5)
        p, said = self.open(1800)
        self.assertIn("worker a sits out", said)
        self.assertIsNone(p.take("test_ok.Ok"))
        self.assertFalse(p.serves("test_ok.Ok"), "no class waits for a box that sits out")
        for t in p.threads:
            t.join(30)
        self.assertGreaterEqual(p.slots(), 1, p.ws[0].dead)
        self.assertNotIn("suspect_until", workers.health()["a"])

    def test_a_box_back_too_late_for_a_sync_is_left_out(self):
        self.benched(60)
        p, said = self.open(600)
        self.assertIsNone(p)
        self.assertIn("this run does without it", said)

    def test_a_suspect_box_is_probed_and_taken_back_long_before_its_mark_ends(self):  # T-12678
        self.benched(-1)  # its last bad answer is TTL_BAD old; the mark has almost SUSPECT_S to go
        p, said = self.open(1800)
        self.assertIsNotNone(p, said)
        for t in p.threads:
            t.join(30)
        self.assertGreaterEqual(p.slots(), 1, p.ws[0].dead)
        self.assertNotIn("sits out", said)
        self.assertNotIn("suspect_until", workers.health()["a"], "the probe's answer frees it for every run")

    def test_a_suspect_box_that_fails_its_probe_stays_out_for_the_next_runs(self):  # T-12678
        self.benched(-1)
        with mock.patch.object(workers.Local, "probe", return_value=(False, "no answer")):
            p, _ = self.open(1800)
            self.assertIsNotNone(p)
            for t in p.threads:
                t.join(30)
            self.assertEqual(p.slots(), 0)
        self.assertIsNotNone(workers.skipped("a"))
        self.assertGreater(workers.back_at("a"), time.time() + workers.TTL_BAD - 30)

    def test_a_box_that_another_run_just_freed_is_used_at_once(self):
        self.benched(900)
        with mock.patch.object(workers, "back_at", return_value=0.0):
            p, said = self.open(1800)
        for t in p.threads:
            t.join(30)
        self.assertGreaterEqual(p.slots(), 1, p.ws[0].dead)
        self.assertNotIn("sits out", said)

    def test_a_run_that_ends_first_leaves_the_box_alone_and_says_so(self):
        self.benched(900)
        p, said = self.open(120)
        self.assertIsNone(p)
        self.assertRegex(said, r"worker a sits out \(suspect: .*\); this run does without it")

    def test_a_box_whose_warm_up_breaks_in_an_unforeseen_way_is_out_not_awaited(self):
        self.box("a")
        with mock.patch.object(workers, "transport_for", side_effect=KeyError("host")):
            p, _ = self.open(1800)
            p.threads[0].join(10)
        self.assertEqual(p.ws[0].dead, "KeyError while preparing")

    def test_closing_the_run_ends_the_wait_for_the_box(self):
        self.benched(900)
        p, _ = self.open(3600)
        p.close(5)
        p.threads[0].join(5)
        self.assertFalse(p.threads[0].is_alive())
        self.assertGreater(workers.health()["a"]["suspect_until"], after(600))

    def test_worker_killed_by_suite_deadline_is_incomplete_without_speed_or_failure_credit(self):
        self.box("a")
        pool = self.pool("a")
        worker = pool.ws[0]
        clock = [time.time()]
        deadline = clock[0] + 2.4
        def cut(session, rel, pyargs, env, timeout):
            self.assertEqual(timeout, 2)
            clock[0] += 2.1  # the remote shell rounded down to an integral timeout
            return workers.Result(137, "", 2.1, False)
        cid = "test_ok.Ok"
        with mock.patch.object(time, "time", side_effect=lambda: clock[0]), \
                mock.patch.object(worker.tp, "run_pyargs", side_effect=cut), \
                mock.patch.object(run, "WORKER_POOL", [pool]), \
                mock.patch.object(run, "WORKER_GATE", [threading.BoundedSemaphore(1)]), \
                mock.patch.object(run, "REMOTE_RAN", set()), mock.patch.object(run, "_run_one") as local, \
                contextlib.redirect_stderr(io.StringIO()) as out:
            result = run.run_one(cid, [], 90, deadline=deadline, est=1.0)
        local.assert_not_called()
        self.assertTrue(run.deadline_stop(result), result)
        self.assertNotEqual(result[1], 0)
        self.assertEqual((result[3], worker.timed, worker.lost, worker.busy), (0, 0, 0, 0))
        self.assertNotIn("red on worker", out.getvalue())
        self.assertNotIn("last_red", workers.health()["a"])
        self.assertIsNone(worker.dead)

    def test_early_worker_kill_still_retries_locally_and_keeps_the_verdict(self):
        self.box("a")
        pool = self.pool("a")
        with mock.patch.object(pool.ws[0].tp, "run_pyargs", return_value=workers.Result(137, "", 0.01, False)):
            result, err = self.go(pool, "test_there.There")
        self.assertIn(workers.EARLY_KILL_WHY, err)  # T-14839: the box's loss, not the class's red
        self.assertNotIn("red on worker", err)
        self.assertIn("AssertionError", result[2])
        self.assertFalse(run.deadline_stop(result))
        self.assertNotIn("last_red", workers.health()["a"])
        self.assertEqual(workers.losses("a"), {"lost": 1, "red_there": 0})

    def test_a_class_cut_by_the_end_of_its_own_run_is_no_loss_of_the_box(self):
        self.box("a")
        pool = self.pool("a")
        with mock.patch.object(pool, "execute", return_value=workers.Result(137, "", 0.1, True)), \
                mock.patch.object(run, "ENDED", [15]):
            lease = pool.take("test_ok.Ok", est=1.0)
            self.assertIsNone(run._run_remote(pool, lease, "test_ok.Ok", [], 60, None))
        self.assertTrue(workers.health()["a"]["ok"])
        self.assertIsNone(pool.ws[0].dead)


class Back(SchedulerCase):
    """A worker that lost a class or failed its sync is asked again after a pause, and comes back when a small probe passes."""

    def setUp(self):
        super().setUp()
        for name, val in (("RETURN_PAUSES", (0.05, 0.05, 0.05)), ("RETURN_CLEAR", 2)):
            p = mock.patch.object(workers, name, val)
            p.start()
            self.addCleanup(p.stop)
        self.err = io.StringIO()

    def until(self, done, why):
        end = time.monotonic() + 30 * busy_factor()
        while not done():
            self.assertLess(time.monotonic(), end, f"{why}: {self.err.getvalue()}")
            time.sleep(0.02)

    def settle(self):
        """Every pause and probe that is under way ends (one failure starts the next thread before its own ends)."""
        self.until(lambda: not any(t.name.startswith("worker-back-") for t in threading.enumerate()), "a worker is still asked")

    def killed(self, tp, times):
        """The box kills the next `times` classes (rc -9, no failing test); a trivial command and later classes run."""
        real, left = tp.run_pyargs, [times]

        def send(session, rel, pyargs, env, timeout):
            if pyargs != ["-c", "pass"] and left[0]:
                left[0] -= 1
                return workers.Result(-9, "", 0.01, False)
            return real(session, rel, pyargs, env, timeout)
        return mock.patch.object(tp, "run_pyargs", side_effect=send)

    def test_one_killed_class_runs_here_at_once_and_the_worker_comes_back_in_the_same_run(self):
        self.box("a")
        p = self.pool("a")
        w = p.ws[0]
        gate = threading.Event()
        ask = p._ask
        with contextlib.redirect_stderr(self.err), self.killed(w.tp, 1), \
                mock.patch.object(p, "_ask", side_effect=lambda w: (gate.wait(30), ask(w))):
            res, said = self.go(p, "test_there.There")  # red here: the lost class gets this machine's verdict, never a green
            self.assertNotEqual(res[1], 0)
            self.assertNotIn("test_there.There", run.REMOTE_RAN)
            self.assertRegex(said, r"worker a is out at run: it lost a class \(killed before its time limit.*asked again in")
            self.assertTrue(w.dead.startswith("suspect"), w.dead)
            self.assertIsNone(p.take("test_ok.Ok", est=1.0), "no class goes there before the probe")
            self.assertIsNone(workers.skipped("a"), "one kill benched the box for every other run")
            gate.set()
            self.until(lambda: w.dead is None, "one kill kept the worker out")
            res, _ = self.go(p, "test_there.There")
        self.assertEqual(res[1], 0, res[2])  # green only in the box's folder: it takes classes again
        self.assertIsNone(workers.skipped("a"), "the next run waits for a worker that is back")
        self.assertEqual(workers.losses("a")["lost"], 1)
        self.assertRegex(p.summary(), r"a 2 classes .*\(1 rerun locally: killed.*, out \d+ s of \d+ s \(it lost a class")

    def test_repeated_losses_take_the_worker_out_for_the_run(self):
        self.box("a")
        p = self.pool("a")
        w = p.ws[0]
        with contextlib.redirect_stderr(self.err), self.killed(w.tp, 99):
            for n in range(1, 5):
                res, said = self.go(p, "test_ok.Ok")
                self.assertEqual((res[1], w.lost), (0, n), said)
                self.settle()
                self.assertEqual(w.dead is None, n < 4, f"loss {n}: {w.dead}")
        self.assertIn("worker a out for this run at run: it lost a class", said)
        self.assertRegex(p.summary(), r"out \d+ s of \d+ s and at the end \(it lost a class")

    def test_classes_finished_since_it_came_back_clear_the_earlier_losses(self):
        self.box("a")
        p = self.pool("a")
        w = p.ws[0]
        with contextlib.redirect_stderr(self.err):
            for _ in range(5):  # more losses than the pauses, each followed by two classes that ran
                with self.killed(w.tp, 1):
                    self.go(p, "test_ok.Ok")
                self.settle()
                self.assertIsNone(w.dead, self.err.getvalue())
                for _ in range(2):
                    self.go(p, "test_ok.Ok")
        self.assertEqual((w.lost, w.strikes), (5, 1))

    def test_classes_lost_together_are_one_failure_and_a_late_one_is_not_held_against_a_returned_worker(self):
        self.box("a", cores=3)
        p = self.pool("a")
        w = p.ws[0]
        leases = [p.take("test_ok.Ok", est=1.0) for _ in range(3)]
        with contextlib.redirect_stderr(self.err):
            p.suspect(leases[0], "the pod went")
            p.suspect(leases[1], "the pod went")
            self.assertEqual((w.lost, w.strikes), (2, 1))
            self.settle()
            self.assertIsNone(w.dead)
            p.suspect(leases[2], "the pod went")  # said after the worker came back
        self.assertEqual((w.lost, w.strikes, w.dead), (3, 1, None))
        self.assertIsNone(workers.skipped("a"))
        self.assertEqual(workers.losses("a")["lost"], 3)

    def test_a_worker_that_does_not_answer_the_probe_yet_is_asked_again_later(self):
        self.box("a")
        p = self.pool("a")
        w = p.ws[0]
        with contextlib.redirect_stderr(self.err), \
                mock.patch.object(w.tp, "probe", side_effect=[(False, "no answer: 10.9.8.7"), (True, 2)]) as probe:
            p.suspect(p.take("test_ok.Ok", est=1.0), "the pod went")
            self.settle()
        self.assertEqual((probe.call_count, w.dead), (2, None))
        self.assertIn("worker a is out at return: not reachable; asked again", self.err.getvalue())
        self.assertNotIn("10.9.8.7", self.err.getvalue() + p.summary())

    def test_a_box_whose_copy_is_gone_gets_the_tree_again_but_never_under_a_running_class(self):
        self.box("a")
        p = self.pool("a")
        w = p.ws[0]
        first, running, lost = w.tp, p.take("test_ok.Ok", est=1.0), p.take("test_ok.Ok", est=1.0)
        shutil.rmtree(w.handle)
        ended = []
        with contextlib.redirect_stderr(self.err), mock.patch.object(workers, "RETURN_PAUSES", (0.05,) * 200), \
                mock.patch.object(first, "end", side_effect=lambda *a: ended.append(1)), \
                mock.patch.object(first, "run_pyargs", return_value=workers.Result(255, "", 0.0, True, "no copy")):
            p.suspect(lost, "the pod went")
            lost.release()
            self.until(lambda: w.strikes > 2, "it is asked while a class runs there")
            self.assertEqual((ended, w.tp), ([], first))
            running.release()
            self.settle()
        self.assertEqual((len(ended), w.dead), (1, None))
        self.assertIsNot(w.tp, first)
        res, _ = self.go(p, "test_there.There")
        self.assertEqual(res[1], 0, res[2])

    def syncs(self, *fails):
        """A pool whose box refuses its first syncs with these errors. -> (pool, the syncs asked for)."""
        self.box("a")
        real, asked, fails = workers.Local.sync, [], list(fails)

        def sync(tp, root, files, tid):
            asked.append(1)
            if fails:
                raise fails.pop(0)
            return real(tp, root, files, tid)
        patch = mock.patch.object(workers.Local, "sync", sync)
        patch.start()
        self.addCleanup(patch.stop)
        with contextlib.redirect_stderr(self.err):
            p = self.pool("a")
            self.settle()
        return p, asked

    def test_a_failed_sync_is_tried_again_and_says_what_the_step_printed(self):
        p, asked = self.syncs(workers.WorkerStep("the tree could not be put into the pod", "tar: No space left on device"))
        self.assertEqual((len(asked), p.ws[0].dead), (2, None), self.err.getvalue())
        self.assertIn("worker a is out at sync: the tree could not be put into the pod: tar: No space left on device; asked again",
                      self.err.getvalue())
        self.assertIn("worker a is back after", self.err.getvalue())
        res, _ = self.go(p, "test_there.There")
        self.assertEqual(res[1], 0, res[2])

    def test_a_sync_that_keeps_failing_leaves_the_worker_out_and_the_end_says_so(self):
        p, asked = self.syncs(*[workers.WorkerStep("the tree could not be put into the pod", "tar: gone")] * 9)
        self.assertEqual(len(asked), 4)  # the first, and one after each pause
        self.assertFalse(p.serves("test_ok.Ok"))
        self.assertIn("worker a out for this run at sync: the tree could not be put into the pod: tar: gone", self.err.getvalue())
        self.assertRegex(p.summary(), r"workers: a 0 classes 0 s, out \d+ s of \d+ s and at the end \(the tree could not .*tar: gone\)")

    def test_another_runtime_is_not_asked_again(self):
        self.box("a", runtime="cpython-2.7.18-final0")
        with contextlib.redirect_stderr(self.err), mock.patch.object(workers.Pool, "_return") as back:
            p = self.pool("a")
        back.assert_not_called()
        self.assertIn("worker a out for this run at probe", self.err.getvalue())
        self.assertEqual(p.mismatched, ["a"])

    def test_a_box_short_of_disk_is_not_sent_the_class_and_nothing_counts_as_lost(self):
        self.box("a")
        p = self.pool("a")
        w = p.ws[0]
        short = "the pod is short of disk (700 MB free, 2048 MB needed)"
        with contextlib.redirect_stderr(self.err), mock.patch.object(w.tp, "tidy", side_effect=[short, ""]), \
                mock.patch.object(w.tp, "run_pyargs", side_effect=[workers.Result(workers.NO_ROOM, "", 0.0, False, short),
                                                                   workers.Result(0, "", 0.0, False)]):
            res, said = self.go(p, "test_ok.Ok")
            self.settle()
        self.assertEqual(res[1], 0, res[2])
        self.assertNotIn("test_ok.Ok", run.REMOTE_RAN)
        self.assertIn(f"worker a is out at run: {short}; asked again", said)
        self.assertEqual((w.lost, w.classes, w.dead), (0, 0, None))
        self.assertEqual(workers.health()["a"].get("remote_only", {}), {})

    def test_the_end_names_a_worker_that_took_nothing_beside_one_that_worked(self):
        self.box("a")
        self.box("b")
        workers.note_health("c", False, "gone")
        workers.add("c", "local", os.path.join(self.tmp, "box-c"))
        p = workers.open_pool(self.tests, deadline=60)
        self.addCleanup(p.close, 5)
        for t in p.threads:
            t.join(30)
        self.assertEqual(p.summary(), "", "no class sent and none out: no line")
        p.ws[0].classes, p.ws[0].seconds = 9, 30.0
        self.assertEqual(p.summary(), "workers: a 9 classes 30 s, b 0 classes 0 s, "
                                      "c 0 classes, left out from the start (not usable a moment ago)")

    def test_the_end_of_the_run_ends_the_wait_for_a_worker(self):
        self.box("a")
        p = self.pool("a")
        with contextlib.redirect_stderr(self.err), mock.patch.object(workers, "RETURN_PAUSES", (600,)):
            p.suspect(p.take("test_ok.Ok", est=1.0), "the pod went")
            p.close(5)
            self.settle()
        self.assertNotIn("is back", self.err.getvalue())


class Env(Base):
    def test_worker_reads_the_same_fresh_source_as_a_local_class(self):
        # T-14723: an old timestamp cache can change a class's answer even under -B.
        import py_compile
        source = os.path.join(self.tests, "subject.py")
        with open(source, "w") as f:
            f.write("VALUE = 1\n")
        when = os.stat(source).st_mtime_ns
        with mock.patch.object(sys, "pycache_prefix", None):
            py_compile.compile(source, doraise=True, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
        with open(source, "w") as f:
            f.write("VALUE = 2\n")
        os.utime(source, ns=(when, when))
        with open(os.path.join(self.tests, "test_cache.py"), "w") as f:
            f.write("""import os, sys, unittest, subject
class Current(unittest.TestCase):
    def test_it(self):
        self.assertEqual(subject.VALUE, 2)
        prefix, lib = os.environ["RUNPY_PYC"].splitlines()
        self.assertEqual(prefix, sys.pycache_prefix)
        self.assertEqual(prefix, os.environ["PYTHONPYCACHEPREFIX"])
        self.assertEqual(lib, os.path.join(os.path.dirname(os.getcwd()), "lib"))
        self.assertEqual(os.environ["FOREMAN_AUTO_RANK"], "off")
        self.assertEqual(os.environ["FOREMAN_STATE_FALLBACK"], "0")
        self.assertTrue(os.path.isfile(subject.__cached__))
        self.assertTrue(subject.__cached__.startswith(prefix + os.sep))
""")
        # Use the local transport, including the real remote BOOT and receipt. The sender's
        # paths must not be copied. Both settings allow writes inside the private prefix.
        tp = workers.Local(dict(name="local"))
        pool, lease = mock.Mock(), mock.Mock()
        lease.name = "fixture"

        def execute(_lease, pyargs, env, timeout, **kw):
            for key in ("PYTHONPYCACHEPREFIX", "RUNPY_PYC", "RUNPY_PRIVATE_PYC"):
                self.assertNotIn(key, env)
            got = tp.run_pyargs(self.repo, "tests", pyargs, env, timeout)
            self.assertEqual(got.rc, 0, got.err)
            return got

        pool.execute.side_effect = execute
        run.override_prefixes()  # read from the real library before patching HERE
        for flag in ("1", ""):
            with self.subTest(flag=flag), mock.patch.dict(os.environ, PYTHONDONTWRITEBYTECODE=flag,
                                                         RUNPY_PYC="/sender/path", PYTHONPYCACHEPREFIX="/sender/path"):
                prefix = os.path.join(self.tmp, "private-" + flag)
                with mock.patch.object(run, "HERE", self.tests), mock.patch.object(run, "pyc_prefix", return_value=prefix):
                    env = run.child_env(self.tmp)
                for k in ("RUNPY_CPU", "RUNPY_TESTS"):
                    env.pop(k, None)
                here = subprocess.run([sys.executable, "-c", run.BOOT, "0", "-q", "test_cache.Current"],
                                      cwd=self.tests, env=env, capture_output=True, text=True, timeout=30)
                self.assertEqual(here.returncode, 0, here.stderr)
                result = run._run_remote(pool, lease, "test_cache.Current", [], 30, None)
                self.assertIsNotNone(result)
                self.assertEqual(result[3], 1)
        self.assertFalse(any(p.startswith("test_cache.") for p in os.listdir(os.path.join(self.tests, "__pycache__"))))

    def test_a_workers_class_gets_what_the_local_env_gives_less_paths_and_secrets(self):
        env = workers.class_env("SAMPO_SLOT", 0, environ={
            "FOREMAN_SOMEFLAG": "1", "SAMPO_OTHERFLAG": "x", "FOREMAN_HOME": "/h/me", "SAMPO_WORKERS": "0", "FOREMAN_API_TOKEN": "t",
            "FOREMAN_STATE_DIR": "d", "LANG": "C.UTF-8", "HOME": "/h/me", "GITHUB_TOKEN": "t", "PATH": "/x"}, operator={"WORKERS"})
        self.assertEqual(env["FOREMAN_SOMEFLAG"], "1")
        self.assertEqual(env["SAMPO_OTHERFLAG"], "x")
        self.assertEqual(env["LANG"], "C.UTF-8")
        self.assertEqual(env["FOREMAN_NO_LOCAL_MODELS"], "1")
        self.assertIn("RUNPY_CPU", env)  # BOOT's subreaper runs there as it does here
        for k in ("FOREMAN_HOME", "SAMPO_WORKERS", "FOREMAN_API_TOKEN", "FOREMAN_STATE_DIR", "GITHUB_TOKEN", "PATH"):
            self.assertNotIn(k, env)
        self.assertEqual(env.get("HOME", "/tmp"), "/tmp")

    def test_the_locale_and_python_switches_local_classes_see_reach_a_worker_and_a_tests_own_override_does_not(self):
        env = workers.class_env("SAMPO_SLOT", 0, environ={
            "LC_ALL": "C", "LC_CTYPE": "C", "PYTHONHASHSEED": "0", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "TZ": "UTC",
            "CI": "1", "NO_COLOR": "1", "TERM": "dumb", "PYTHONPATH": "/h/me/x", "LD_PRELOAD": "/x", "FOREMAN_FAKEFLAG": "1"})
        for k in ("LC_ALL", "LC_CTYPE", "PYTHONHASHSEED", "PYTHONUTF8", "PYTHONIOENCODING", "TZ", "CI", "NO_COLOR", "TERM"):
            self.assertIn(k, env)
        for k in ("PYTHONPATH", "LD_PRELOAD"):
            self.assertNotIn(k, env)
        over = [n for n in os.environ if n.startswith(workers.c.TEST_OVERRIDES)] or [workers.c.TEST_OVERRIDES[0] + "X"]
        env = workers.class_env("SAMPO_SLOT", 0, environ={over[0]: "1", "FOREMAN_FAKEFLAG": "1"})
        self.assertNotIn(over[0], env)
        self.assertIn("FOREMAN_FAKEFLAG", env)

    def test_a_workers_class_has_a_neutral_git_identity_and_never_this_machines(self):  # T-12134
        # the pod's HOME is empty, so no global git config names a commit's author there; the identity is a fixed neutral
        # one, and this machine's own (in the environment, or the user's global config) never goes to a worker
        env = workers.class_env("SAMPO_SLOT", 0, environ={"GIT_AUTHOR_NAME": "Someone Real", "GIT_AUTHOR_EMAIL": "me@example.org"})
        for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
            self.assertTrue(env.get(k), k)
            self.assertNotIn("Someone", env[k])
            self.assertNotIn("example.org", env[k])

    def test_a_flag_whose_value_looks_like_a_credential_stays_home_whatever_its_name(self):
        # review 5: the name denylist misses FM_GH or FM_NPM; a token-shaped value is judged by its shape
        env = workers.class_env("SAMPO_SLOT", 0, environ={
            "FM_GH": "ghp_" + "a1B2c3D4e5" * 3 + "f6G7h8", "FM_NPM": "npm_" + "Z9y8X7w6V5" * 3 + "u4T3s2",
            "SAMPO_BLOB": "k3J9q2L8m1N7p4R6s0T5v8W2x", "FOREMAN_SOMEFLAG": "1", "FM_MODEL": "claude-sonnet-5-5",
            "SAMPO_SHAPE_BATCH_WALL_S": "1800", "FOREMAN_LANE_MODE": "live"})
        for k in ("FM_GH", "FM_NPM", "SAMPO_BLOB"):
            self.assertNotIn(k, env)
        for k, v in (("FOREMAN_SOMEFLAG", "1"), ("FM_MODEL", "claude-sonnet-5-5"), ("SAMPO_SHAPE_BATCH_WALL_S", "1800"),
                     ("FOREMAN_LANE_MODE", "live")):
            self.assertEqual(env.get(k), v)


class Kill(Base):
    def test_a_pid_this_process_did_not_start_is_never_signalled(self):
        # review 5: a stubbed Popen whose pid is 0 made os.killpg(0) kill the runner's own group
        sent = []
        with mock.patch.object(workers.os, "killpg", lambda pid, sig: sent.append((pid, sig))):
            for pid in (0, 1, -1, os.getpid(), None):
                workers._killpg(pid)
        self.assertEqual(sent, [])

    def test_T14839_a_kill_before_the_limit_with_no_failing_test_is_lost_not_red(self):  # T-14839
        R = workers.Result
        self.assertTrue(workers.early_kill(R(137, "", 5.0, False), 300))  # a memory kill: early, no failing test
        self.assertTrue(workers.early_kill(R(-9, "", 5.0, False), 300))
        self.assertFalse(workers.early_kill(R(137, "", 299.5, False), 300), "at its own limit: a red, as before")
        self.assertFalse(workers.early_kill(R(1, "", 5.0, False), 300), "an exit is the class's own verdict")
        failing = "FAIL: test_x (test_find.FindReview)\nAssertionError: 1 != 2\n"
        self.assertFalse(workers.early_kill(R(137, failing, 5.0, False), 300), "a failing test is a red")
        self.assertFalse(workers.early_kill(R(255, "", 5.0, True, "lost"), 300))


class Loaded(Base):
    def test_a_hand_edited_registry_entry_is_validated_on_load(self):
        self.box("good")
        path = os.path.join(self.profile, workers.REGISTRY)
        data = json.load(open(path))
        data["workers"]["evil"] = {"name": "evil", "transport": "ssh-docker", "address": "-oProxyCommand=x", "cores": 1}
        data["workers"]["esc"] = {"name": "esc", "transport": "ssh-docker", "address": "u@h.invalid", "root": "../../etc"}
        data["workers"]["big"] = {"name": "big", "transport": "ssh-docker", "address": "u@h.invalid", "cores": 10 ** 6}
        with open(path, "w") as f:
            json.dump(data, f)
        self.assertEqual(sorted(workers.registry()["workers"]), ["good"])

    def test_workers_list_prints_names_and_the_address_only_when_asked(self):
        workers.add("far", "ssh-docker", "nobody@box.invalid")
        text = say(ns("list"))
        self.assertIn("far", text)
        self.assertNotIn("box.invalid", text)
        self.assertNotIn("box.invalid", say(ns("list", json=True)))
        self.assertIn("box.invalid", say(ns("list", show_address=True)))


class Identity(Base):
    def setUp(self):
        super().setUp()
        self.ssh = os.path.join(self.tmp, "home", ".ssh")
        os.makedirs(self.ssh)
        patcher = mock.patch.dict(os.environ, {"HOME": os.path.join(self.tmp, "home")})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.key = os.path.join(self.ssh, "boxkey_x")
        with open(self.key, "w") as f:
            f.write("not a key")

    def test_an_identity_is_an_existing_file_under_ssh_and_goes_as_dash_i_with_identities_only(self):
        e = workers.add("far", "ssh-docker", "nobody@box.invalid", identity=self.key)
        opts = workers.SshDocker(e)._opts()
        self.assertEqual(opts[opts.index("-i") + 1], self.key)
        self.assertIn("IdentitiesOnly=yes", opts)

    def test_an_identity_outside_ssh_or_missing_is_refused_and_never_printed(self):
        other = os.path.join(self.tmp, "elsewhere")
        open(other, "w").close()
        for bad in (other, os.path.join(self.ssh, "nope"), self.ssh, os.path.join(self.ssh, "..", "..", "elsewhere")):
            with self.assertRaises(workers.WorkerError) as cm:
                workers.add("far", "ssh-docker", "nobody@box.invalid", identity=bad)
            self.assertNotIn("elsewhere", str(cm.exception))
            self.assertNotIn("nope", str(cm.exception))
        link = os.path.join(self.ssh, "link")
        os.symlink(other, link)  # a link out of ~/.ssh is out of it
        with self.assertRaises(workers.WorkerError):
            workers.add("far", "ssh-docker", "nobody@box.invalid", identity=link)

    def test_an_identity_path_with_a_space_is_refused(self):
        spaced = os.path.join(self.ssh, "my key")  # rsync splits its -e command on spaces
        with open(spaced, "w") as f:
            f.write("not a key")
        with self.assertRaises(workers.WorkerError) as cm:
            workers.add("far", "ssh-docker", "nobody@box.invalid", identity=spaced)
        self.assertNotIn("my key", str(cm.exception))

    def test_the_identity_is_printed_nowhere(self):
        workers.add("far", "ssh-docker", "nobody@box.invalid", identity=self.key)
        self.assertNotIn("boxkey_x", say(ns("list", show_address=True)))
        self.assertNotIn("boxkey_x", say(ns("list", json=True, show_address=True)))
        with self.fake_ssh_dead():
            ok, lines = workers.check(workers.registry()["workers"]["far"])
        self.assertNotIn("boxkey_x", "\n".join(lines))

    def fake_ssh_dead(self):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir, exist_ok=True)
        with open(os.path.join(bindir, "ssh"), "w") as f:
            f.write("#!/bin/sh\nexit 255\n")
        os.chmod(os.path.join(bindir, "ssh"), 0o755)
        return mock.patch.dict(os.environ, {"PATH": bindir + os.pathsep + os.environ["PATH"]})


FAKE_SSH = """#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_LOG/args.log"
for a; do cmd="$a"; done
printf '@@%s\\n' "$cmd" >> "$FAKE_LOG/cmds.log"
case "$cmd" in
  *"docker run"*) [ -n "$FAKE_DROP" ] && exit 255 ;;
  *"docker exec"*) [ -n "$FAKE_DROP_EXEC" ] && exit 255 ;;
esac
[ -n "$FAKE_SLEEP" ] && sleep "$FAKE_SLEEP"
exec env PATH="$FAKE_REMOTE_BIN" sh -c "$cmd"
"""
FAKE_RSYNC = """#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_LOG/rsync.log"
cat > "$FAKE_LOG/rsync.stdin"
for a; do last="$a"; done
mkdir -p "${last#*:}"
"""
FAKE_DOCKER = """#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_LOG/docker.log"
case "$*" in *"command -v rsync"*) [ -n "$FAKE_NOIMG_RSYNC" ] && exit 1 ;; esac
case "$1" in
  exec) shift  # the class really runs, here, as `docker exec` would run it in the long-lived container
    while [ $# -gt 0 ]; do
      case "$1" in -e) export "$2"; shift 2 ;; -w) shift 2 ;; sampo-w-*) shift; break ;; *) shift ;; esac
    done
    exec "$@" ;;
  run) n=""; p=""  # a container is a marker file while it lives: `ps` lists them, `kill` removes one
    for a in "$@"; do [ "$p" = --name ] && n=$a; p=$a; done
    [ -n "$n" ] && touch "$FAKE_LOG/ct-$n"
    exit 0 ;;
  info) echo ok; exit 0 ;;  # the probe's `docker info --format ok`
  kill) [ -n "$2" ] && rm -f "$FAKE_LOG/ct-$2"; exit 0 ;;
  ps) for f in "$FAKE_LOG"/ct-sampo-w-*; do [ -e "$f" ] && echo "${f##*/ct-}"; done; exit 0 ;;  # no sed: the box's PATH has none
esac
exit 0
"""
FAKE_DF = """#!/bin/sh
echo "Filesystem 1024-blocks Used Available Capacity Mounted"
echo "x 100 100 ${FAKE_FREE_KB:-90000000} 1% /"
"""
REMOTE_TOOLS = ("sh", "mkdir", "awk", "readlink", "ln", "mv", "rm", "find", "cp", "tar", "id", "ls", "tail", "grep", "touch",
                "cat", "head", "sort", "sleep", "xargs", "env", "date", "wc", "basename", "dirname", "du", "mktemp", "timeout",
                "flock", "seq", "nproc", "stat",  # stat: a kith pod's WORK mode check (T-11091 review 4 F2)
                "git",  # T-11637: the pod unpacks git into its tools (a class makes its own repos there)
                "base64")  # T-11098: what an agent printed and changed comes back in it


class Remote(Base):
    """The ssh-docker transport against a fake ssh that runs the command here under a remote PATH of its own (no rsync on it
    unless the test asks), a fake docker and a fake rsync: no network, no real box."""

    def setUp(self):
        super().setUp()
        self.log = os.path.join(self.tmp, "log")
        self.home_r = os.path.join(self.tmp, "rhome")
        self.bin = os.path.join(self.tmp, "bin")
        self.rbin = os.path.join(self.tmp, "rbin")
        for d in (self.log, self.home_r, self.bin, self.rbin):
            os.makedirs(d)
        for name, body in (("ssh", FAKE_SSH), ("rsync", FAKE_RSYNC)):
            self.script(self.bin, name, body)
        self.script(self.rbin, "docker", FAKE_DOCKER)
        self.script(self.rbin, "df", FAKE_DF)
        for t in REMOTE_TOOLS:
            if shutil.which(t):
                os.symlink(shutil.which(t), os.path.join(self.rbin, t))
        os.symlink(sys.executable, os.path.join(self.rbin, "python"))  # the image's python, for the class a fake exec runs
        env = {"PATH": self.bin + os.pathsep + os.environ["PATH"], "FAKE_LOG": self.log, "FAKE_REMOTE_BIN": self.rbin,
               "HOME": self.home_r, "XDG_RUNTIME_DIR": os.path.join(self.tmp, "run")}
        os.makedirs(env["XDG_RUNTIME_DIR"], mode=0o700)
        for k in ("FAKE_DROP", "FAKE_DROP_EXEC", "FAKE_SLEEP", "FAKE_NOIMG_RSYNC", "FAKE_FREE_KB"):
            os.environ.pop(k, None)
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.entry = workers.add("far", "ssh-docker", "nobody@box.invalid")
        self.tp = workers.SshDocker(self.entry)
        self.root = os.path.join(self.home_r, workers.DEFAULT_ROOT)
        self.homes = os.path.join(self.tmp, "homes")  # stands in for the container's private home mount
        os.makedirs(self.homes, mode=0o700)
        homes = mock.patch.object(workers, "HOMES", self.homes)
        homes.start()
        self.addCleanup(homes.stop)

    def script(self, folder, name, body):
        path = os.path.join(folder, name)
        with open(path, "w") as f:
            f.write(body)
        os.chmod(path, 0o755)
        return path

    def logged(self, name):
        try:
            with open(os.path.join(self.log, name)) as f:
                return f.read()
        except OSError:
            return ""

    def with_rsync(self):
        os.symlink(os.path.join(self.bin, "rsync"), os.path.join(self.rbin, "rsync"))

    def sync(self):
        files = workers.tree_files(self.repo)
        return self.tp.sync(self.repo, files, workers.tree_id(self.repo, files))

    # -- the control socket
    def test_the_control_path_is_a_private_folder_not_a_fixed_tmp_name(self):
        # Exercise the enabled path even when the test runner has a deeply nested TMPDIR.
        runtime = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(runtime.cleanup)
        with mock.patch.dict(os.environ, XDG_RUNTIME_DIR=runtime.name):
            opts = self.tp._opts()
        ctl = [o for o in opts if o.startswith("ControlPath=")][0][len("ControlPath="):]
        folder = os.path.dirname(ctl)
        self.assertNotEqual(folder, os.path.join(tempfile.gettempdir(), f"sampo-w-{os.getuid()}"))
        st = os.lstat(folder)
        self.assertEqual(stat.S_IMODE(st.st_mode), 0o700)
        self.assertEqual(st.st_uid, os.getuid())

    def test_overlong_control_path_falls_back_only_after_checking_existing_directories(self):
        runtime = os.path.join(self.tmp, "r" * 70)
        os.mkdir(runtime, 0o700)
        folder = os.path.join(runtime, "sampo-w")
        with mock.patch.dict(os.environ, XDG_RUNTIME_DIR=runtime):
            self.assertIsNone(workers.control_dir())
            self.assertFalse(os.path.lexists(folder))
            os.chmod(runtime, 0o777)
            with self.assertRaises(workers.WorkerError):
                self.tp._opts()
            os.chmod(runtime, 0o700)
            os.symlink(self.tmp, folder)
            with self.assertRaises(workers.WorkerError):
                self.tp._opts()

    def test_control_socket_limit_counts_encoded_bytes(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as short:
            runtime = os.path.join(short, "é" * 25)
            os.mkdir(runtime, 0o700)
            folder = os.path.join(runtime, "sampo-w")
            self.assertLess(len(folder), 64)
            self.assertGreater(len(os.fsencode(folder)), 64)
            with mock.patch.dict(os.environ, XDG_RUNTIME_DIR=runtime):
                self.assertIsNone(workers.control_dir())
                self.assertFalse(os.path.lexists(folder))

    def test_a_control_folder_that_is_a_link_or_loose_or_not_ours_is_refused(self):
        run_dir = os.environ["XDG_RUNTIME_DIR"]
        folder = os.path.join(run_dir, "sampo-w")
        os.makedirs(folder, mode=0o755)
        os.chmod(folder, 0o755)
        with self.assertRaises(workers.WorkerError):
            self.tp._opts()
        os.rmdir(folder)
        other = os.path.join(self.tmp, "taken")
        os.makedirs(other, mode=0o700)
        os.symlink(other, folder)
        with self.assertRaises(workers.WorkerError):
            self.tp._opts()

    # -- the sync
    def test_a_host_with_rsync_gets_the_files_by_rsync_with_an_absolute_destination(self):
        self.with_rsync()
        handle = self.sync()
        line = self.logged("rsync.log")
        self.assertNotIn("--rsync-path", line)
        self.assertIn("--checksum", line)  # T-12835: a same-size, same-mtime stale file is not linked under a new tree id
        self.assertIn(self.root + "/t-", line)  # the destination is absolute, so both receivers agree on it
        self.assertIn("tests/test_ok.py", self.logged("rsync.stdin"))
        self.assertTrue(os.path.isdir(os.path.join(self.root, handle)))

    def test_a_host_without_rsync_receives_through_the_worker_image(self):
        handle = self.sync()  # no rsync on the box's PATH
        line = self.logged("rsync.log")
        self.assertIn("--rsync-path=docker run --rm -i", line)
        self.assertIn(f"--user {os.getuid()}:{os.getgid()}", line)
        self.assertIn(f"-v {self.root}:{self.root}", line)  # the cache folder at the same path inside
        self.assertIn(workers.image_tag(), line)
        self.assertTrue(os.path.isdir(os.path.join(self.root, handle)))

    def test_a_host_and_image_without_rsync_get_the_tree_as_tar_over_ssh(self):
        os.environ["FAKE_NOIMG_RSYNC"] = "1"
        handle = self.sync()
        self.assertEqual(self.logged("rsync.log"), "")
        self.assertTrue(os.path.isfile(os.path.join(self.root, handle, "tests", "test_ok.py")))
        self.assertFalse(os.path.exists(os.path.join(self.root, handle, ".env")))

    def test_a_submodules_own_files_go_as_tar_one_by_one_and_its_ignored_ones_stay_home(self):  # T-11098 review
        self.nested()
        os.environ["FAKE_NOIMG_RSYNC"] = "1"
        self.assertEqual(self.sent_under(os.path.join(self.root, self.sync())), ["vendor/x/.gitignore", "vendor/x/code.py"])

    def test_a_box_short_of_the_disk_floor_gets_no_sync_and_the_error_holds_no_address(self):
        self.with_rsync()
        files = workers.tree_files(self.repo)
        os.environ["FAKE_FREE_KB"] = str(workers.FLOOR_KB // 2)
        with self.assertRaises(workers.WorkerError) as cm:
            self.sync()
        self.assertIn("disk", str(cm.exception))
        self.assertNotIn("box.invalid", str(cm.exception))
        self.assertEqual(self.logged("rsync.log"), "")
        os.environ["FAKE_FREE_KB"] = str(workers.FLOOR_KB + 10 * 1024 * 1024)
        self.sync()  # the floor plus room for the tree: goes
        self.assertTrue(files)

    def test_a_box_keeps_at_most_three_trees(self):
        self.with_rsync()
        os.makedirs(self.root)
        for i in range(5):
            d = os.path.join(self.root, f"t-{i:016x}")
            os.makedirs(d)
            os.utime(d, (1000 + i, 1000 + i))
        handle = self.sync()
        left = sorted(n for n in os.listdir(self.root) if n.startswith("t-"))
        self.assertEqual(len(left), workers.MAX_TREES)
        self.assertIn(handle, left)
        self.assertEqual(workers.MAX_TREES, 3)

    def test_a_tree_in_hand_is_not_synced_again(self):
        self.with_rsync()
        self.sync()
        n = self.logged("rsync.log").count("\n")
        self.sync()
        self.assertEqual(self.logged("rsync.log").count("\n"), n)

    def test_a_sync_that_times_out_says_nothing_of_the_address(self):
        os.environ["FAKE_SLEEP"] = "1.5"  # long enough to outlast CTL_S, short enough that an orphaned sleep frees its pipe
        with mock.patch.object(workers, "CTL_S", 0.3):
            with self.assertRaises(workers.WorkerError) as cm:
                self.sync()
        self.assertNotIn("box.invalid", str(cm.exception))
        with mock.patch.object(workers, "CTL_S", 0.3), mock.patch.object(workers, "PROBE_S", 0.3):
            row = workers.bench(self.entry)
            _, lines = workers.check(self.entry)
        self.assertNotIn("box.invalid", json.dumps(row) + "".join(lines))
        self.assertNotIn("box.invalid", open(os.path.join(self.profile, workers.HEALTH)).read())

    # -- a class's run
    def begun(self, secs=600, cpus=0, mem=0):
        self.with_rsync()
        handle = self.sync()
        return handle, self.tp.begin(handle, secs, cpus, mem)

    def copies(self):
        return sorted(n for n in os.listdir(self.root) if n.startswith("r-") and not n.endswith("-etc"))

    def leases(self):
        return sorted(n for n in os.listdir(self.root) if n.startswith("l-"))

    def runs(self):
        return [x for x in self.logged("docker.log").splitlines() if x.startswith("run ")]

    def test_a_remote_class_gets_a_home_of_its_own_not_the_shared_tmp(self):
        # T-11091 live: with HOME=/tmp (world-writable, not ours) Sampo refuses a folder to run children in ("no folder of
        # ours", ideas.safe_root), so every lane-pilot class went red on the boxes and green here. A 0700 HOME *under* /tmp
        # is refused too (safe_root walks every ancestor up to /). The class's HOME is a 0700 folder of its own under the
        # container's private home mount, never under /tmp.
        homes = self.homes
        handle, session = self.begun()
        code = ("import os, stat, sys; h = os.environ['HOME']; st = os.stat(h); "
                "sys.stderr.write('%s|%o|%s' % (h, stat.S_IMODE(st.st_mode), st.st_uid == os.getuid()))")
        r = self.tp.run_pyargs(session, "tests",["-c", code], {}, 30)
        self.tp.end(session)
        self.assertFalse(r.lost, r)
        home, mode, mine = r.err.strip().rsplit("|", 2)
        self.assertEqual(os.path.dirname(home.rstrip("/")), homes, r.err)
        self.assertEqual((mode, mine), ("700", "True"), r.err)

    def test_the_container_mounts_a_private_home_root_off_tmp(self):
        # the home mount is a tmpfs of the user's own uid, mode 0700, at a path with no world-writable ancestor
        self.assertFalse(REAL_HOMES.startswith("/tmp"), REAL_HOMES)
        self.assertEqual(os.path.dirname(REAL_HOMES), "/")  # its only ancestor is /
        self.begun()
        run = [x for x in self.runs() if " -d " in x and "sampo-w-" in x][0]
        self.assertRegex(run, r"--tmpfs " + re.escape(workers.HOMES) + r":[^ ]*mode=0?700[^ ]*uid=\d+[^ ]*gid=\d+")
        self.assertIn(f"-e HOME={workers.HOMES} ", run)  # the container's own HOME is the private mount, not /tmp

    def test_a_record_inherited_from_a_run_around_the_worker_is_not_sent_as_the_classes_reads(self):
        record = os.path.join(self.tmp, ".runcover")  # another class's, as the full run's environment names it
        with open(record, "w") as f:
            f.write("f another-class.py\n")
        with mock.patch.dict(os.environ, {"RUNPY_COVER": record, "RUNPY_COVER_ROOTS": self.repo + os.sep}):
            self.test_a_remote_receipt_survives_the_docker_exec_wrapper_and_selected_tests()

    def test_a_remote_receipt_survives_the_docker_exec_wrapper_and_selected_tests(self):
        _, session = self.begun()
        self.addCleanup(self.tp.end, session)
        pool, lease = mock.Mock(), mock.Mock()
        lease.name = "far"

        def execute(_lease, pyargs, env, timeout, **kwargs):
            # FAKE_DOCKER ignores -w and FAKE_RSYNC records the manifest without copying files.
            return self.tp.run_pyargs(session, "tests", pyargs, {**env, "RUNPY_TESTS": self.tests}, timeout)

        pool.execute.side_effect = execute
        result = run._run_remote(pool, lease, "test_ok.Ok", ["test_it"], 30, None)
        self.assertIsNotNone(result)
        self.assertEqual(result[3], 1)
        self.assertNotIn("sampo-receipt", result[2])
        self.assertNotIn("sampo-reads", result[2])
        pool.suspect.assert_not_called()

    def test_a_run_makes_one_copy_and_one_container_and_each_class_is_an_exec_in_it(self):
        handle, session = self.begun()
        self.assertEqual(len(self.copies()), 1)
        for _ in range(4):
            r = self.tp.run_pyargs(session, "tests",["-c", "pass"], {"A": "b"}, 30)
            self.assertFalse(r.lost, r)
            self.assertEqual(r.rc, 0)
        self.assertEqual(len(self.copies()), 1)  # no copy per class
        self.assertEqual(len([x for x in self.runs() if " -d " in x and "sampo-w-" in x]), 1)  # one container, started once
        execs = [x for x in self.logged("cmds.log").split("@@") if "docker exec" in x]
        self.assertEqual(len(execs), 4)
        for x in execs:
            self.assertNotIn("cp -a", x)
            self.assertNotIn("docker run", x)
            self.assertIn("timeout -s KILL 30 python", x)  # the class's own limit
        self.tp.end(session)
        self.assertEqual(self.copies(), [])
        self.assertEqual(self.leases(), [])
        self.assertIn("docker kill sampo-w-", self.logged("cmds.log"))

    def test_three_runs_on_a_box_of_two_max_runs_refuse_the_third_with_no_sick_mark_and_no_copy(self):
        self.with_rsync()
        reg = workers.registry()
        pools = []
        with mock.patch.object(workers.SshDocker, "runtime", return_value=workers.runtime_id()):  # the fake prints no runtime
            for _ in range(3):
                p = workers.Pool([reg["workers"]["far"]], self.repo, "tests", deadline=600).start()
                for t in p.threads:
                    t.join(60)
                pools.append(p)
        ws = [p.ws[0] for p in pools]
        self.assertEqual([w.ready for w in ws], [True, True, False], [w.dead for w in ws])
        self.assertIn("max_runs", ws[2].dead)
        self.assertEqual(len(self.copies()), 2)  # the refused run made no copy and no container
        row = workers.health().get("far")
        self.assertTrue(isinstance(row, dict) and row.get("ok"), row)  # a busy box is not a sick one
        for p in pools:
            p.close()
        self.assertEqual(self.copies(), [])

    def test_a_class_with_every_slot_of_the_box_busy_is_no_slot_not_lost_so_it_runs_here(self):
        import fcntl
        handle, session = self.begun()
        self.tp.cores = 1  # one slot: its lock file is the only one the class can take
        slots = os.path.join(self.root, "slots")  # the box's folder the run's `cd` reaches ($HOME/ROOT)
        os.makedirs(slots, exist_ok=True)
        path = os.path.join(slots, "s-0.lock")
        holder = subprocess.Popen(["flock", "-x", path, "sleep", "30"])  # another run's class holds the slot
        try:
            for _ in range(200):  # wait until the holder really has the lock (our own try must fail)
                fd = os.open(path, os.O_RDWR | os.O_CREAT)
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except OSError:
                    break
                finally:
                    os.close(fd)
                time.sleep(0.02)
            r = self.tp.run_pyargs(session, "tests",["-c", "pass"], {}, 30)
        finally:
            holder.kill()
            holder.wait()
            self.tp.end(session)
        self.assertEqual(r.rc, workers.NO_SLOT, r)
        self.assertFalse(r.lost, r)  # no suspect mark: the class is not the worker's fault
        self.assertNotIn("docker exec", r.err)

    def test_the_container_is_capped_and_ends_itself_at_the_runs_deadline_plus_a_margin(self):
        self.begun(secs=600, cpus=3, mem=2048)
        line = self.runs()[-1]
        for want in ("--memory 2048m", "--cpus 3", "--cap-drop ALL", "--security-opt no-new-privileges", "--network none",
                     "--pids-limit", f"timeout -s KILL {600 + workers.LIFE_MARGIN} sleep {600 + workers.LIFE_MARGIN}"):
            self.assertIn(want, line)
        self.assertNotIn(f"-v {self.root}/t-", line)  # the shared tree is never the mounted one: the run's copy is
        gits = [x for x in self.runs() if "git init" in x]  # the sync's own repo step is hardened as well
        self.assertTrue(gits)
        for x in gits:
            self.assertIn("--cap-drop ALL --security-opt no-new-privileges", x)

    def test_the_default_limits_come_from_the_probed_cores_and_ram_with_headroom(self):
        self.tp.mem_kb = 16 * 1024 * 1024
        cpus, mem = self.tp.limits(10)
        self.assertEqual((cpus, mem), (9, 16 * 1024 * 8 // 10))
        self.assertEqual(self.tp.limits(4)[0], 3)
        self.assertEqual(self.tp.limits(1)[0], 1)
        tp = workers.SshDocker(workers.add("capped", "ssh-docker", "nobody@box.invalid", cpus=2, memory_mb=1024))
        self.assertEqual(tp.limits(10), (2, 1024))
        with self.assertRaises(workers.WorkerError):
            workers.add("bad", "ssh-docker", "nobody@box.invalid", cpus=10 ** 6)

    def test_an_empty_class_on_a_warm_worker_costs_under_half_a_second_and_no_copy_or_container_start(self):
        _, session = self.begun()
        self.tp.run_pyargs(session, "tests",["-c", "pass"], {}, 30)  # warm
        t = time.time()
        for _ in range(5):
            self.assertEqual(self.tp.run_pyargs(session, "tests",["-c", "pass"], {}, 30).rc, 0)
        each = (time.time() - t) / 5
        self.assertLess(each, 0.5, each)
        self.assertEqual(len([x for x in self.runs() if " -d " in x]), 1)  # still the one container, begin's
        self.tp.end(session)

    def test_a_run_is_ended_on_every_lost_path_and_leaves_no_copy_or_lease(self):
        handle, session = self.begun()
        os.environ["FAKE_DROP_EXEC"] = "1"
        r = self.tp.run_pyargs(session, "tests",["-c", "pass"], {}, 30)
        self.assertTrue(r.lost)
        self.tp.end(session)
        self.tp.end(session)  # twice is harmless
        self.assertEqual((self.copies(), self.leases()), ([], []))
        self.assertEqual(self.logged("cmds.log").count("docker kill sampo-w-"), 1)

    def test_a_container_that_cannot_start_is_a_refused_worker_and_the_copy_goes(self):
        self.with_rsync()
        handle = self.sync()
        os.environ["FAKE_DROP"] = "1"  # ssh drops on the docker run
        with self.assertRaises(workers.WorkerError) as cm:
            self.tp.begin(handle, 600, 2, 1024)
        self.assertNotIn("box.invalid", str(cm.exception))
        self.assertEqual((self.copies(), self.leases()), ([], []))

    def test_a_box_short_of_disk_at_copy_time_gets_no_copy(self):
        self.with_rsync()
        handle = self.sync()
        os.environ["FAKE_FREE_KB"] = str(workers.FLOOR_KB // 2)
        with self.assertRaises(workers.WorkerError) as cm:
            self.tp.begin(handle, 600, 2, 1024)
        self.assertIn("disk", str(cm.exception))
        self.assertEqual(self.copies(), [])
        self.assertEqual([x for x in self.runs() if " -d " in x], [])  # no container started

    def test_a_class_result_never_carries_the_address(self):
        _, session = self.begun()
        code = "import sys; sys.stderr.write('connect to nobody@box.invalid failed')"
        r = self.tp.run_pyargs(session, "tests",["-c", code], {}, 30)
        self.assertNotIn("box.invalid", r.err)
        self.assertIn("<box>", r.err)
        self.tp.end(session)

    def test_a_sync_of_another_run_never_trims_the_tree_this_run_holds(self):
        self.with_rsync()
        mine = workers.SshDocker(self.entry)
        files = workers.tree_files(self.repo)
        held = mine.sync(self.repo, files, "aaaaaaaaaaaaaaaa")
        os.utime(os.path.join(self.root, held), (1000, 1000))  # the oldest of the folder, as a long run's tree is
        for i in range(4):
            d = os.path.join(self.root, f"t-{i + 1:016x}")
            os.makedirs(d)
            os.utime(d, (2000 + i, 2000 + i))
        other = workers.SshDocker(self.entry)
        other.sync(self.repo, files, "bbbbbbbbbbbbbbbb")  # a second run's newer tree: its trim runs now
        self.assertTrue(os.path.isdir(os.path.join(self.root, held)))  # kept by this run's lease
        self.assertEqual(len([n for n in os.listdir(self.root) if n.startswith("t-")]), workers.MAX_TREES + 1)  # the held one beyond
        mine.end()  # the run is over: its lease goes, and the next trim takes its tree
        other.sync(self.repo, files, "cccccccccccccccc")
        self.assertFalse(os.path.isdir(os.path.join(self.root, held)))
        self.assertEqual(len([n for n in os.listdir(self.root) if n.startswith("t-")]), workers.MAX_TREES)

    def test_a_lease_past_its_expiry_no_longer_keeps_a_tree(self):
        self.with_rsync()
        os.makedirs(self.root)
        old = os.path.join(self.root, "t-" + "1" * 16)
        os.makedirs(old)
        os.utime(old, (1000, 1000))
        for i in range(3):
            d = os.path.join(self.root, f"t-{i + 2:016x}")
            os.makedirs(d)
            os.utime(d, (2000 + i, 2000 + i))
        with open(os.path.join(self.root, "l-t-" + "1" * 16 + "-dead"), "w") as f:
            f.write(str(int(time.time()) - 5))  # a run that died: its deadline passed
        self.sync()
        self.assertFalse(os.path.isdir(old))
        self.assertEqual(self.leases(), [n for n in self.leases() if not n.endswith("-dead")])

    def test_a_box_over_its_size_cap_gets_no_sync(self):
        self.with_rsync()
        with mock.patch.object(workers, "CAP_KB", 1):
            with self.assertRaises(workers.WorkerError) as cm:
                self.sync()
        self.assertIn("size cap", str(cm.exception))
        self.assertNotIn("box.invalid", str(cm.exception))
        self.assertEqual(self.logged("rsync.log"), "")
        self.assertEqual(workers.CAP_KB, 10 * 1024 * 1024)
        entry = workers.add("capd", "ssh-docker", "nobody@box.invalid", cap_gb=1)
        self.assertEqual(entry["cap_gb"], 1)

    def test_a_control_base_with_a_percent_or_loose_mode_is_refused(self):
        run_dir = os.environ["XDG_RUNTIME_DIR"]
        os.chmod(run_dir, 0o777)
        with self.assertRaises(workers.WorkerError):
            self.tp._opts()
        os.chmod(run_dir, 0o700)
        pct = os.path.join(self.tmp, "r%C")
        os.makedirs(pct, mode=0o700)
        with mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": pct}), self.assertRaises(workers.WorkerError):
            self.tp._opts()

    def test_a_dropped_ssh_on_the_exec_is_a_lost_class(self):
        _, session = self.begun()
        os.environ["FAKE_DROP_EXEC"] = "1"
        self.assertTrue(self.tp.run_pyargs(session, "tests",["-c", "pass"], {}, 30).lost)
        self.tp.end(session)

    def test_every_docker_run_has_a_hard_time_limit(self):
        self.with_rsync()
        self.sync()
        with self.assertRaises(workers.WorkerError):  # the fake docker prints no runtime; the call is what is logged
            self.tp.runtime()
        for line in self.logged("docker.log").splitlines():
            if line.startswith("run "):
                self.assertIn(" timeout ", line, line)


FAKE_KITH = """#!/bin/sh
# a kith client for the tests: `--server X --identity Y exec POD -- CMD...` runs CMD here, under the pod's PATH
while [ $# -gt 0 ]; do
  case "$1" in exec) shift; break ;; --server|--identity|--context) shift 2 ;; *) shift ;; esac
done
pod="$1"; shift
[ "$1" = "--" ] && shift
printf '%s\\n' "$pod $*" >> "$FAKE_LOG/kith.log"
exec env PATH="$FAKE_REMOTE_BIN" "$@"
"""
# T-11382: the same client while its root's exec sessions are full: the first FAKE_BUSY_TIMES class execs (those that name
# flock) are refused the way the live server refuses them, and the rest run as FAKE_KITH runs them
FAKE_KITH_BUSY = """#!/bin/sh
case "$*" in
  *"flock -n"*)
    n=$(cat "$FAKE_LOG/busy" 2>/dev/null || echo 0)
    if [ "$n" -lt "$FAKE_BUSY_TIMES" ]; then
      echo $((n + 1)) > "$FAKE_LOG/busy"
      echo "${FAKE_BUSY_MSG:-error: root has 8 exec sessions open: end one first}" >&2
      exit 2
    fi ;;
esac
""" + FAKE_KITH.split("\n", 1)[1]


# T-11382: the exec's own error names a secret and no reply comes back (the reason must not keep it)
FAKE_KITH_LEAK = """#!/bin/sh
case "$*" in
  *"flock -n"*) echo "error: the pod said token=abc123 on exit" >&2; exit 3 ;;
esac
""" + FAKE_KITH.split("\n", 1)[1]


# T-12342: the same client, and each tree put's stdin is kept as put-N.tar under FAKE_LOG so a test can list its members
FAKE_KITH_KEEP = FAKE_KITH.replace(
    'exec env PATH="$FAKE_REMOTE_BIN" "$@"',
    'case "$*" in *"tar x"*) n=$(cat "$FAKE_LOG/puts" 2>/dev/null || echo 0); n=$((n + 1)); echo $n > "$FAKE_LOG/puts"; '
    'if [ -f "$FAKE_LOG/fail-once" ]; then rm -f "$FAKE_LOG/fail-once"; tee "$FAKE_LOG/put-$n.tar" > /dev/null; exit 1; fi; '
    'tee "$FAKE_LOG/put-$n.tar" | env PATH="$FAKE_REMOTE_BIN" "$@"; exit $? ;; esac\n'
    'exec env PATH="$FAKE_REMOTE_BIN" "$@"')


# T-13095: the same client with a NodeWorkload `get` that answers the pod's own status message, and an exec that the pod
# refuses the way the live cluster does (its node's state disk under reserve: the container cannot start)
FAKE_KITH_STATUS = """#!/bin/sh
case " $* " in
  *" get NodeWorkload "*)
    echo '{"metadata": {"name": "sampo-worker"}, "status": {"nodes": {"node2": {"message": "replaced: the node state disk has 1053470720 bytes free, under its reserve of 1073741824"}}}}'
    exit 0 ;;
  *" exec "*)
    echo "running a process in container n_default_sampo-worker_2_worker: failed to create container: intermediate process error failed to launch init process" >&2
    exit 1 ;;
esac
""" + FAKE_KITH.split("\n", 1)[1]


class Verb(Base):
    def test_sampo_workers_is_a_verb_that_takes_the_add_flags_and_names_its_function(self):
        from sampo import cli
        ap = cli._build_parser(only="workers")
        a = ap.parse_args(["workers", "add", "far", "--transport", "kith", "--server", "n0:7443",
                           "--identity-dir", "/x", "--pod", "sampo-worker-n0", "--work", "/work", "--max-runs", "3"])
        self.assertEqual((a.cmd, a.action, a.words), ("workers", "add", ["far"]), a)
        self.assertEqual((a.server, a.identity_dir, a.pod, a.work, a.max_runs), ("n0:7443", "/x", "sampo-worker-n0", "/work", 3))
        self.assertEqual(ap.parse_args(["workers"]).action, "list")  # no action is the list
        with self.assertRaises(SystemExit):
            ap.parse_args(["workers", "add", "far", "--transport", "nope"])  # a transport it does not know is refused by the parser


class Kith(Base):
    """The kith transport: a fake kith client on PATH (an exec runs its command here, under a PATH of its own), a pod
    folder for WORK, and no real cluster. The client's and the entry's words never print an address."""

    def setUp(self):
        super().setUp()
        self.log = os.path.join(self.tmp, "log")
        self.bin = os.path.join(self.tmp, "bin")
        self.rbin = os.path.join(self.tmp, "rbin")
        self.identity = os.path.join(self.tmp, "ident")
        for d in (self.log, self.bin, self.rbin, self.identity):
            os.makedirs(d)
        self.script(self.bin, "kith", FAKE_KITH)
        for t in REMOTE_TOOLS:
            if shutil.which(t):
                os.symlink(shutil.which(t), os.path.join(self.rbin, t))
        for name in ("python", "python3"):
            os.symlink(sys.executable, os.path.join(self.rbin, name))
        self.script(self.rbin, "df", "#!/bin/sh\necho 'Filesystem 1024-blocks Used Available Capacity Mounted on'\n"  # the pod's disk
                                     f"echo \"disk 99999999 1 $(cat '{self.log}/free' 2>/dev/null || echo 50000000) 1% /\"\n")
        env = {"PATH": self.bin + os.pathsep + os.environ["PATH"], "FAKE_LOG": self.log, "FAKE_REMOTE_BIN": self.rbin}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.work = os.path.join(self.tmp, "pod-work")  # stands in for the pod's /work
        self.server = "kith.example.invalid:7443"
        # T-11382: the same run setup as Remote's: a local rerun finds the fixture's classes, and the helper is found first
        patcher = mock.patch.dict(os.environ, {"SAMPO_SLOT": "none"})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.assertIsNotNone(run.sampo_helper())
        for target, val in (("HERE", self.tests), ("CPU", {}), ("WAITED", {}), ("HELD", {})):
            p = mock.patch.object(run, target, val)
            p.start()
            self.addCleanup(p.stop)

    def script(self, folder, name, body):
        path = os.path.join(folder, name)
        with open(path, "w") as f:
            f.write(body)
        os.chmod(path, 0o755)

    def entry(self, name="k", **more):
        return workers.add(name, "kith", "", server=self.server, identity_dir=self.identity, pod="sampo-worker-n0",
                           work=self.work, **more)

    def test_check_says_which_kith_piece_is_missing_and_prints_no_address(self):
        e = workers.add("k", "kith", "", server=self.server, identity_dir=self.identity)  # no pod named
        with mock.patch("shutil.which", return_value=None):
            ok, lines = workers.check(e)
        text = "\n".join(lines)
        self.assertFalse(ok)
        self.assertIn("kith client (kith) is not on PATH", text)
        self.assertIn("no pod", text)
        self.assertNotIn(self.server, text)
        self.assertNotIn("kith.example.invalid", text)
        e2 = workers.add("k2", "kith", "")
        text = "\n".join(workers.check(e2)[1])
        self.assertIn("no context or server", text)

    def test_check_says_plainly_when_the_client_was_built_without_remote(self):
        self.script(self.bin, "kith", "#!/bin/sh\necho 'built without the remote feature' >&2\nexit 2\n")
        ok, lines = workers.check(self.entry())
        text = "\n".join(lines)
        self.assertFalse(ok)
        self.assertIn("built without the remote feature", text)
        self.assertNotIn(self.server, text)

    def test_a_kith_worker_takes_its_tree_in_runs_a_class_and_leaves_nothing_behind(self):
        e = self.entry()
        ok, lines = workers.check(e)
        self.assertTrue(ok, lines)  # the pod's Python is this one: the runtime matches
        tp = workers.transport_for(e)
        ok, cores = tp.probe()
        self.assertTrue(ok)
        self.assertGreaterEqual(tp.cores, 1)  # the pod's slots: one flock file per core
        files = workers.tree_files(self.repo)
        handle = tp.sync(self.repo, files, workers.tree_id(self.repo, files))
        self.assertTrue(os.path.isfile(os.path.join(handle, "tests", "test_ok.py")))  # the tree went in through the exec
        session = tp.begin(handle, 60)
        r = tp.run_pyargs(session, "tests",["-c", "pass"], {"A": "b"}, 30)
        self.assertFalse(r.lost, r)
        self.assertEqual(r.rc, 0)
        r = tp.run_pyargs(session, "tests",["-c", "import sys; sys.exit(3)"], {}, 30)
        self.assertEqual((r.rc, r.lost), (3, False))  # red there is a result, not a lost worker
        self.assertIn("sampo-worker-n0", (Path(self.log) / "kith.log").read_text(encoding="utf-8"))
        tp.end(session)
        # T-12342: the run's copy and lease stay (the copy is the next tree put's base; the lease's expiry lets the trim take it)
        self.assertEqual(sorted(x for x in os.listdir(self.work) if x.startswith(("r-", "l-"))), sorted([tp.copy, tp.lease]))

    def members(self, n):  # T-12342: the names in the n-th tree put's tar (files only), this test's pod
        import tarfile
        with tarfile.open(os.path.join(self.log, f"put-{n}.tar")) as t:
            return sorted(m.name for m in t.getmembers() if m.isfile())

    def test_a_submodules_ignored_and_untracked_files_never_reach_the_pod(self):  # T-11098 review: tar took the whole folder
        self.nested()
        tp = workers.transport_for(self.entry())
        files = workers.tree_files(self.repo)
        self.assertEqual([f for f in files if f.startswith("vendor/x")], ["vendor/x/.gitignore", "vendor/x/code.py"])
        handle = tp.sync(self.repo, files, workers.tree_id(self.repo, files))
        self.assertEqual(self.sent_under(handle), ["vendor/x/.gitignore", "vendor/x/code.py"])

    def test_a_second_tree_put_sends_only_the_files_that_changed(self):  # T-12342
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        e = self.entry()
        files = workers.tree_files(self.repo)
        tid = workers.tree_id(self.repo, files)
        first = workers.transport_for(e)
        first.sync(self.repo, files, tid)  # the first put on this pod: the whole tree, its copy is the base
        self.assertEqual(workers.base_of("k"), first.copy)
        with open(os.path.join(self.repo, "tests", "test_ok.py"), "a") as f:
            f.write("\n# an edit that changes the size\n")
        second = workers.transport_for(e)
        handle = second.sync(self.repo, files, tid)
        sent = [n for n in self.members(2) if n != workers.EXTRAS]
        self.assertEqual(sent, ["tests/test_ok.py"], "a repeat put sent more than the edited file")
        with open(os.path.join(handle, "tests", "test_ok.py")) as f:
            self.assertIn("# an edit that changes the size", f.read())
        self.assertFalse(os.path.exists(os.path.join(handle, workers.EXTRAS)), "the extras list is left on the pod")
        other = [f for f in files if f != "tests/test_ok.py"][0]  # an unchanged file came over from the base, not the tar
        self.assertTrue(os.path.isfile(os.path.join(handle, other)))
        self.assertEqual(workers.base_of("k"), second.copy)
        gone = os.path.join(self.repo, other)  # a third put, with a file the tree no longer has: the pod drops it
        os.remove(gone)
        files = workers.tree_files(self.repo)
        third = workers.transport_for(e)
        handle = third.sync(self.repo, files, tid)
        self.assertEqual([n for n in self.members(3) if n != workers.EXTRAS], [], "nothing changed, so nothing was sent")
        self.assertFalse(os.path.exists(os.path.join(handle, other)), "the pod kept a file the tree removed")
        self.assertTrue(os.path.isfile(os.path.join(handle, "tests", "test_ok.py")))

    def test_a_successful_put_survives_an_unwritable_worker_profile(self):
        self.entry()
        # The health file and its lock cannot be written. The test tree itself was sent.
        with mock.patch.object(workers, "_health_lock", side_effect=PermissionError("read-only profile")):
            pool = self.pool("k")
            self.addCleanup(pool.close)
            self.assertIsNone(pool.ws[0].dead)
            self.assertTrue(pool.ws[0].ready)
            pool.first = True
            result, err = self.go(pool, "test_ok.Ok")
            self.assertEqual(result[1], 0, err)
            self.assertEqual((pool.ws[0].classes, pool.ws[0].lost), (1, 0), pool.summary())
        self.assertFalse(workers.base_of("k"))
        self.assertNotIn("k", workers.health())

    def test_a_failed_transfer_still_rejects_the_worker_before_saving_a_base(self):
        tp = workers.transport_for(self.entry())
        with mock.patch.object(tp, "_put_tar", side_effect=OSError("transfer failed")), \
                mock.patch.object(workers, "note_base") as save:
            with self.assertRaisesRegex(OSError, "transfer failed"):
                tp.sync(self.repo, workers.tree_files(self.repo), "tree")
        save.assert_not_called()

    def test_a_digest_record_from_a_different_copy_cannot_hide_an_edit(self):
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        files = workers.tree_files(self.repo)
        tid = workers.tree_id(self.repo, files)
        first = workers.transport_for(self.entry())
        first.sync(self.repo, files, tid)
        rel = "tests/test_ok.py"
        path = os.path.join(self.repo, rel)
        st = os.stat(path)
        with open(path, encoding="utf-8") as f:
            original = f.read()
        edited = original.replace("test_it", "test_i2")
        self.assertNotEqual(edited, original)
        with open(path, "w", encoding="utf-8") as f:
            f.write(edited)
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
        # A concurrent put finished after this one selected its base. Both copies have the same stamps.
        other = workers.transport_for(self.entry())
        other.sync(self.repo, files, tid)
        self.assertEqual(workers.base_of("k"), other.copy)
        with mock.patch.object(workers, "base_of", return_value=first.copy):
            handle = workers.transport_for(self.entry()).sync(self.repo, files, tid)
        with open(os.path.join(handle, rel), encoding="utf-8") as f:
            self.assertEqual(f.read(), edited)
        self.assertIn(rel, self.members(3))

    def test_a_file_edited_to_the_same_size_with_its_mtime_restored_is_still_sent(self):  # T-12342 review: intent
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        e = self.entry()
        files = workers.tree_files(self.repo)
        tid = workers.tree_id(self.repo, files)
        workers.transport_for(e).sync(self.repo, files, tid)  # the base: the whole tree went, its digests recorded
        p = os.path.join(self.repo, "tests", "test_ok.py")
        st = os.lstat(p)
        with open(p, encoding="utf-8") as f:
            body = f.read()
        edited = body.replace("test_it", "test_i2")  # an edit of the same byte length
        self.assertEqual(len(edited), len(body))
        with open(p, "w", encoding="utf-8") as f:
            f.write(edited)
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))  # the mtime restored: size, mtime and mode all say "unchanged"
        second = workers.transport_for(e)
        handle = second.sync(self.repo, files, tid)
        sent = [n for n in self.members(2) if n != workers.EXTRAS]
        self.assertEqual(sent, ["tests/test_ok.py"], "an edit a stamp cannot see was not sent")
        with open(os.path.join(handle, "tests", "test_ok.py"), encoding="utf-8") as f:
            self.assertEqual(f.read(), edited, "the pod kept the file's old content")

    def test_a_symlink_the_tree_drops_is_removed_from_the_pod_copy(self):  # T-12342 review: the manifest lists links too
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        e = self.entry()
        link = os.path.join(self.repo, "link_ok")
        os.symlink("tests/test_ok.py", link)
        subprocess.run(["git", "add", "link_ok"], cwd=self.repo, check=True)  # tracked: tree_files lists tracked files only
        files = workers.tree_files(self.repo)
        self.assertIn("link_ok", files)
        tid = workers.tree_id(self.repo, files)
        workers.transport_for(e).sync(self.repo, files, tid)  # the base: the copy holds the link
        os.remove(link)
        files = workers.tree_files(self.repo)
        handle = workers.transport_for(e).sync(self.repo, files, tid)
        self.assertFalse(os.path.lexists(os.path.join(handle, "link_ok")), "the pod kept a symlink the tree dropped")

    def test_a_delta_the_pod_refuses_falls_back_to_the_whole_tree(self):  # T-12342
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        e = self.entry()
        files = workers.tree_files(self.repo)
        tid = workers.tree_id(self.repo, files)
        workers.transport_for(e).sync(self.repo, files, tid)  # the base
        open(os.path.join(self.log, "fail-once"), "w").close()  # the pod refuses the next put (its delta)
        handle = workers.transport_for(e).sync(self.repo, files, tid)
        self.assertEqual(self.members(2), [workers.EXTRAS], "the refused put was not a delta (nothing changed, so only the extras list)")
        self.assertEqual(sorted(n for n in self.members(3) if n != workers.EXTRAS), sorted(files), "no whole-tree put after the refusal")
        self.assertTrue(os.path.isfile(os.path.join(handle, files[-1])))

    def test_a_delta_put_whose_tar_fails_on_the_pod_falls_back_to_the_whole_tree(self):  # T-12342 review: adversary
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        e = self.entry()
        files = workers.tree_files(self.repo)
        tid = workers.tree_id(self.repo, files)
        workers.transport_for(e).sync(self.repo, files, tid)  # the base
        # the pod's tar refuses the next extraction (a path that changed kind under it, say), then works again
        import shlex
        os.remove(os.path.join(self.rbin, "tar"))
        self.script(self.rbin, "tar",
                    '#!/bin/sh\nif [ -f "$FAKE_LOG/tarfail" ]; then rm -f "$FAKE_LOG/tarfail"; exit 1; fi\n'
                    f'exec {shlex.quote(shutil.which("tar"))} "$@"\n')
        open(os.path.join(self.log, "tarfail"), "w").close()
        with open(os.path.join(self.repo, "tests", "test_ok.py"), "a", encoding="utf-8") as f:
            f.write("\n# an edit that changes the size\n")
        second = workers.transport_for(e)
        handle = second.sync(self.repo, files, tid)
        self.assertEqual([n for n in self.members(2) if n != workers.EXTRAS], ["tests/test_ok.py"],
                         "the failed delta sent more than the edited file")
        self.assertEqual(sorted(n for n in self.members(3) if n != workers.EXTRAS), sorted(files),
                         "the pod's tar failed and no whole-tree put followed")
        with open(os.path.join(handle, "tests", "test_ok.py"), encoding="utf-8") as f:
            self.assertIn("# an edit that changes the size", f.read())
        self.assertEqual(workers.base_of("k"), second.copy)

    def test_a_pod_whose_listing_fails_mid_way_gets_the_whole_tree(self):  # T-12342: a find that prints, then fails
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        e = self.entry()
        files = workers.tree_files(self.repo)
        tid = workers.tree_id(self.repo, files)
        workers.transport_for(e).sync(self.repo, files, tid)  # the base
        os.remove(os.path.join(self.rbin, "find"))  # the pod's link to the real find goes: a script takes its place
        self.script(self.rbin, "find", "#!/bin/sh\nprintf '1 2 3 x\\0'\nexit 1\n")  # the pod's find, failing after one record
        handle = workers.transport_for(e).sync(self.repo, files, tid)
        self.assertEqual(self.members(2), sorted(files), "a failed listing was taken for a base")
        self.assertTrue(all(os.path.isfile(os.path.join(handle, f)) for f in files), "a file the tree has is missing on the pod")

    def test_a_put_with_no_base_on_the_pod_is_the_whole_tree(self):  # T-12342
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        e = self.entry()
        files = workers.tree_files(self.repo)
        self.assertEqual(workers.base_of("k"), "")  # no put has landed on this pod yet
        tp = workers.transport_for(e)
        tp.sync(self.repo, files, workers.tree_id(self.repo, files))
        self.assertEqual(self.members(1), sorted(files))  # all of it, and no extras list

    def test_a_run_end_keeps_its_copy_as_the_next_base(self):  # T-12342
        e = self.entry()
        tp = workers.transport_for(e)
        files = workers.tree_files(self.repo)
        handle = tp.sync(self.repo, files, workers.tree_id(self.repo, files))
        session = tp.begin(handle, 60)
        tp.end(session)
        self.assertTrue(os.path.isdir(os.path.join(self.work, tp.copy)), "the run's copy went at its end")
        self.assertTrue(os.path.isfile(os.path.join(self.work, tp.lease)), "the run's lease went at its end")
        self.assertEqual(workers.base_of("k"), tp.copy)

    def test_pod_tools_path_and_git_env_reach_a_kith_class(self):  # T-11637
        # the pod unpacks git into /opt/tools and points PATH, LD_LIBRARY_PATH and GIT_EXEC_PATH there: a class under a
        # fixed PATH lost git, so every class that makes a repo was red on kith and ran here instead
        self.script(self.rbin, "podtool", "#!/bin/sh\nexit 0\n")  # only on the pod's PATH
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        code = ("import os, shutil, sys; sys.exit(0 if shutil.which('podtool') and os.environ.get('GIT_EXEC_PATH') == '/opt/x' "
                "and os.environ.get('GIT_TEMPLATE_DIR') == '/opt/t' else 4)")
        with mock.patch.dict(os.environ, {"GIT_EXEC_PATH": "/opt/x", "GIT_TEMPLATE_DIR": "/opt/t"}):
            r = tp.run_pyargs(session, "tests", ["-c", code], {}, 30)
        self.assertFalse(r.lost, r)
        self.assertEqual(r.rc, 0, "the class lost the pod's tools")
        with mock.patch.dict(os.environ):
            for k in ("GIT_EXEC_PATH", "GIT_TEMPLATE_DIR", "LD_LIBRARY_PATH"):
                os.environ.pop(k, None)
            r = tp.run_pyargs(session, "tests", ["-c", "import os, sys; sys.exit(3 if 'GIT_EXEC_PATH' in os.environ else 0)"], {}, 30)
        self.assertEqual(r.rc, 0, "a variable the pod does not set is not set empty")
        tp.end(session)

    def test_pod_tools_remote_only_verdicts_from_the_old_class_env_are_forgotten(self):  # T-11637
        data = workers.health()
        data["k"] = {"remote_only": {"test_x.X": [time.time(), workers.runtime_id()],
                                     "test_cache.Current": [time.time(), workers.runtime_id() + "+podtools4"]}}
        workers._save_state(workers.HEALTH, data)
        self.assertEqual(workers.remote_only("k"), {}, "a verdict from before the pod's tools reached a class is stale")
        workers.note_remote_only("k", "test_y.Y")
        self.assertIn("test_y.Y", workers.remote_only("k"))

    def test_a_remote_only_verdict_is_kept_without_a_cap_or_an_age_limit_until_the_runtime_changes(self):  # T-12277
        old = time.time() - 100 * 86400  # 100 days: past the old 30-day age
        data = workers.health()
        data["k"] = {"remote_only": {f"test_old.C{i}": [old + i, workers._ro_key()] for i in range(250)}}
        workers._save_state(workers.HEALTH, data)
        for i in range(10):
            workers.note_remote_only("k", f"test_new.N{i}")
        got = workers.remote_only("k")
        self.assertEqual(len(got), 260, "no verdict is evicted by a count or an age")
        self.assertIn("test_old.C0", got)

    def test_a_kith_exec_that_really_sleeps_past_its_limit_is_killed_and_lost(self):  # T-13899: no mock, a real sleeper
        with tempfile.TemporaryDirectory() as d:
            client = os.path.join(d, "kith")
            with open(client, "w") as f:
                f.write("#!/bin/sh\nexec sleep 30\n")  # the client's exec: it runs past the step's limit
            os.chmod(client, 0o755)
            tp = workers.Kith({"name": "k", "transport": "kith", "context": "c", "pod": "p", "work": "/work", "client": client})
            started = time.monotonic()
            with mock.patch.object(workers, "RUN_GRACE", 0.5):  # the client's own limit is the step's, plus this grace
                r = tp.run_pyargs({"handle": "/work/t"}, "", ["-c", "pass"], {}, 1)
        self.assertLess(time.monotonic() - started, 20, "the sleeper was killed at its limit, not waited out")
        self.assertTrue(r.lost, r)
        self.assertNotEqual(r.rc, 0)

    def test_a_kith_step_that_outruns_its_time_is_a_lost_class_not_a_red(self):  # T-12277: a transport timeout is no verdict
        entry = {"name": "k", "transport": "kith", "context": "c", "pod": "p", "work": "/work"}
        tp = workers.Kith(entry)
        with mock.patch.object(tp, "_exec", side_effect=workers.WorkerTimeout("the kith step outran its time")):
            r = tp.run_pyargs({"handle": "/work/t"}, "", ["-c", "pass"], {}, 10)
        self.assertTrue(r.lost, r)  # lost: run.py runs the class here and marks the node, never the class red there
        self.assertNotEqual(r.rc, 0)

    def test_an_ssh_docker_step_that_outruns_its_time_is_a_lost_class_not_a_red(self):  # T-12277: as the kith step is
        tp = workers.SshDocker({"name": "s", "transport": "ssh-docker", "address": "box-a"})
        tp.cores = 1
        with mock.patch.object(tp, "_ssh", side_effect=workers.WorkerTimeout("the box did not answer in time")):
            r = tp.run_pyargs({"cname": "c"}, "", ["-c", "pass"], {}, 10)
        self.assertTrue(r.lost, r)  # a timeout of the box's step is a lost class, never a red verdict that pins it local
        self.assertNotEqual(r.rc, 0)

    def test_a_verdict_store_drops_other_runtime_keys_on_write_on_every_row(self):  # T-12277: stale keys never stay on disk
        stale = [time.time(), "cpython-0.0.0+old"]
        data = workers.health()
        data["k"] = {"remote_only": {f"test_stale.S{i}": stale for i in range(20)}}
        data["other"] = {"remote_only": {"test_stale.O": stale}}
        workers._save_state(workers.HEALTH, data)
        workers.note_remote_only("k", "test_new.N")
        raw = workers.health()
        for name in ("k", "other"):
            self.assertTrue(all(v[1] == workers._ro_key() for v in raw[name]["remote_only"].values()), name)
        self.assertEqual(set(raw["k"]["remote_only"]), {"test_new.N"})

    def test_a_verdict_row_keeps_only_the_newest_remote_only_keep_entries(self):  # T-12277: the count cap, oldest first
        cur, base = workers._ro_key(), time.time() - 1000
        data = workers.health()
        data["k"] = {"remote_only": {f"test_cur.C{i}": [base + i, cur] for i in range(workers.REMOTE_ONLY_KEEP + 50)}}
        workers._save_state(workers.HEALTH, data)
        workers.note_remote_only("k", "test_new.N")
        ro = workers.health()["k"]["remote_only"]
        self.assertEqual(len(ro), workers.REMOTE_ONLY_KEEP)
        self.assertIn("test_new.N", ro)
        self.assertNotIn("test_cur.C0", ro)  # the oldest went first

    def test_the_probe_and_the_tree_put_allow_for_a_loaded_pod(self):  # T-12277: node1's 8 s probe and 600 s put ran out under load
        self.assertGreaterEqual(workers.PROBE_S, 30)
        self.assertGreaterEqual(workers.SYNC_PUT_S, 1800)

    def test_a_kith_class_gets_a_home_of_its_own_under_the_work_folder_not_tmp(self):  # T-11091 review 4 F2
        seen = os.path.join(self.tmp, "home-seen")
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        tp.private = None  # exercise the WORK fallback even if this host offered a private base
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        code = f"import os, stat; h = os.environ['HOME']; open({seen!r}, 'w').write(h + ' ' + oct(stat.S_IMODE(os.stat(h).st_mode)))"
        r = tp.run_pyargs(session, "tests",["-c", code], {}, 30)  # safe_root refuses a HOME under /tmp: the class needs one it can use
        self.assertFalse(r.lost, r)
        self.assertEqual(r.rc, 0)
        with open(seen) as f:
            home, mode = f.read().rsplit(" ", 1)
        self.assertTrue(home.startswith(self.work + os.sep), home)
        self.assertEqual(mode, "0o700")
        tp.end(session)

    def test_a_kith_class_has_a_runtime_dir_of_its_own_under_the_work_folder(self):  # T-12134: ideas.safe_root needs one
        # env -i leaves the pod without XDG_RUNTIME_DIR, and safe_root then takes ~/.cache under the class's HOME, which the
        # tests put under the shared /tmp: every hook and lane-pilot class that reads through safe_root was red there
        seen = os.path.join(self.tmp, "xdg-seen")
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        tp.private = None  # exercise the WORK fallback even if this host offered a private base
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        code = (f"import os, stat; x = os.environ.get('XDG_RUNTIME_DIR', 'unset'); h = os.environ['HOME']; "
                f"open({seen!r}, 'w').write(' '.join([x, h, oct(stat.S_IMODE(os.stat(x).st_mode)) if x != 'unset' else '-']))")
        r = tp.run_pyargs(session, "tests", ["-c", code], {}, 30)
        self.assertFalse(r.lost, r)
        self.assertEqual(r.rc, 0)
        with open(seen) as f:
            xdg, home, mode = f.read().split(" ")
        self.assertEqual(xdg, home, "the class's runtime dir is its own HOME, a folder of its own")
        self.assertTrue(xdg.startswith(self.work + os.sep), xdg)
        self.assertEqual(mode, "0o700")
        tp.end(session)

    def test_a_kith_class_can_commit_with_no_identity_of_its_own(self):  # T-12134: the pod's HOME has no ~/.gitconfig
        # a test that commits without -c user.name makes no commit there (git exits 128: no identity), so every such class
        # was red on the pod and passed here, where the user's own global config names the author
        seen = os.path.join(self.tmp, "commit-seen")
        code = ("import subprocess, tempfile, traceback\n"
                "try:\n"
                "    d = tempfile.mkdtemp()\n"
                "    subprocess.run(['git', 'init', '-q', d], check=True)\n"
                "    r = subprocess.run(['git', '-C', d, 'commit', '-q', '--allow-empty', '-m', 'x'], capture_output=True)\n"
                "    out = str(r.returncode) + ' ' + r.stderr.decode('utf-8', 'replace')[-300:]\n"
                "except Exception:\n"
                "    out = 'raised ' + traceback.format_exc().strip().splitlines()[-1] + ' PATH=' + __import__('os').environ.get('PATH', '')\n"
                f"open({seen!r}, 'w').write(out)\n")
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        r = tp.run_pyargs(session, "tests", ["-c", code], workers.class_env("SAMPO_SLOT", 0, environ={}), 60)
        self.assertFalse(r.lost, r)
        self.assertEqual(r.rc, 0, "the class ran")
        with open(seen) as f:
            rc, err = f.read().split(" ", 1)
        self.assertEqual(rc, "0", "a commit with no identity configured: " + err)
        tp.end(session)

    def test_a_kith_class_runs_with_its_open_file_limit_at_the_pod_hard_limit(self):  # T-11397
        import resource
        seen = os.path.join(self.tmp, "nofile-seen")
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        resource.setrlimit(resource.RLIMIT_NOFILE, (min(256, hard), hard))  # the soft 1024-style limit kith starts processes at
        try:
            code = f"import resource; open({seen!r}, 'w').write(' '.join(map(str, resource.getrlimit(resource.RLIMIT_NOFILE))))"
            r = tp.run_pyargs(session, "tests", ["-c", code], {}, 30)
        finally:
            resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))
        self.assertFalse(r.lost, r)
        self.assertEqual(r.rc, 0)
        with open(seen) as f:
            got_soft, got_hard = f.read().split()
        self.assertEqual(got_soft, got_hard)  # the class runs with its open-file limit at the pod's hard limit
        tp.end(session)

    def test_a_kith_class_gets_its_own_temp_folder_not_the_pods_shared_tmp(self):  # T-14389: classes shared /tmp on a pod
        seen = os.path.join(self.tmp, "tmp-seen")
        code = ("import os; open(%r, 'w').write('|'.join(os.environ.get(k, '') for k in "
                "('TMPDIR', 'RUNPY_CPU', 'FOREMAN_SCRATCH_ROOT')))" % seen)
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        r = tp.run_pyargs(session, "tests", ["-c", code], workers.class_env("SAMPO_SLOT", 0, environ={}), 60)
        self.assertFalse(r.lost, r)
        self.assertEqual(r.rc, 0)
        with open(seen) as f:
            tmp_dir, cpu, scratch = f.read().split("|")
        self.assertEqual(os.path.dirname(tmp_dir), os.path.join(self.work, "tmp"))
        self.assertRegex(os.path.basename(tmp_dir), r"^s[0-9]+\.[a-zA-Z0-9]{6}$")
        self.assertEqual(cpu, os.path.join(tmp_dir, ".runcpu"))  # the class writes its CPU record in its own folder
        self.assertEqual(scratch, os.path.join(tmp_dir, "scratch"))  # and its scratch root, never the pod's /tmp/scratch
        tp.end(session)

    def test_a_red_class_on_a_worker_names_its_failing_tests_and_exception_only(self):  # T-14389: the reason a red keeps
        text = ("..\n======\nFAIL: test_a_thing (test_hooks.Scope.test_a_thing)\n------\nTraceback (most recent call last):\n"
                "  File \"/home/someone/x.py\", line 3, in test_a_thing\nAssertionError: '/home/someone' != 'x'\n"
                "------\nRan 2 tests in 0.1s\n\nFAILED (failures=1)\n")
        self.assertEqual(workers.red_reason(text), "test_hooks.Scope.test_a_thing AssertionError")
        self.assertEqual(workers.red_reason("Ran 1 test in 0.0s\n\nOK\n"), "")
        self.assertEqual(workers.red_reason(""), "")

    def test_run_pyargs_keeps_the_open_file_limit_line_from_both_sides_of_the_merge(self):  # T-11446 review: no pod needed
        with open(workers.__file__, encoding="utf-8") as f:
            lines = f.read().splitlines()
        # Kith's own run_pyargs only: the base class's stub and other transports' copies do not count
        start = lines.index("class Kith(Transport):")
        end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("class "))
        body = "\n".join(lines[start:end])
        self.assertIn("return self._in_slot(session, rel, f\"python {shlex.join(pyargs)} >/dev/null\"", body)  # its shell is _in_slot's
        body = body[body.index("    def _in_slot("):]
        body = body[:body.index("\n    def ", 1)] if "\n    def " in body[1:] else body
        self.assertIn('ulimit -n \\"$(ulimit -Hn)\\"', body)  # the T-11397 line the class's inner shell starts with
        self.assertIn("timeout -s KILL {limit} {program}", body)  # the timeout line that follows it

    def test_a_kith_work_folder_open_to_others_runs_no_class_and_is_lost_not_red(self):  # T-11091 review 4 F2
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        os.chmod(self.work, 0o777)  # another user could write the folder the class's HOME is in
        try:
            r = tp.run_pyargs(session, "tests",["-c", "pass"], {}, 30)
        finally:
            os.chmod(self.work, 0o755)
        self.assertEqual((r.rc, r.lost), (255, True), r)
        self.assertIn("open to others", r.why)  # T-11382: the reason is kept, and it names no path
        self.assertNotIn(self.work, r.why)
        tp.end(session)

    def go(self, pool, cid, est=1.0):  # T-11382: the one class through run_one with this pool, as Remote.go runs it
        gate = threading.BoundedSemaphore(2)
        with mock.patch.object(run, "WORKER_POOL", [pool]), mock.patch.object(run, "WORKER_GATE", [gate]):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                res = run.run_one(cid, [], 120, est=est)
        return res, err.getvalue()

    def timed_kith(self, reply, oversleep=0):
        """T-11383. Fake the transport and both clocks. No elapsed wall time or network calls."""
        entry = self.entry()
        pool = workers.Pool([entry], self.repo, "tests")
        w = pool.ws[0]
        w.tp, w.session = workers.transport_for(entry), {"handle": self.work}
        lease = workers.Lease(pool, w, "test_ok.Ok")
        lease.deadline = pool.until = 102
        now, attempts = [0.0], []
        clock = mock.Mock()
        clock.monotonic.side_effect = lambda: now[0]
        clock.time.side_effect = lambda: 100 + now[0]

        def advance(secs):
            now[0] += secs + oversleep

        def send(script, timeout):
            cap = float(re.search(r"timeout -s KILL ([0-9.]+) python", script)[1])
            attempts.append((now[0], cap, timeout))
            elapsed, rc, out, err = reply(script, len(attempts), cap)
            now[0] += elapsed
            return rc, out, err

        clock.sleep.side_effect = advance
        with mock.patch.object(workers, "time", clock), mock.patch.object(w.tp, "_exec", side_effect=send), \
                mock.patch.object(workers, "_note_red") as red:
            result = pool.execute(lease, ["-c", "pass"], {}, 2, est=0.73)
        red.assert_not_called()
        self.assertEqual(w.timed, 0)
        return result, attempts, lease

    def test_kith_refusals_cannot_outlive_the_dispatch_budget(self):
        r, calls, lease = self.timed_kith(lambda *_: (0, 2, b"", "error: root has 8 exec sessions open"))
        self.assertEqual((r.rc, r.lost, lease.deadline_cut), (workers.NO_SLOT, False, False))
        self.assertEqual([t for t, _, _ in calls], [0, 0.25, 0.75])
        self.assertLessEqual(r.seconds, 2)
        for start, cap, timeout in calls:
            self.assertEqual(start + cap, 2)
            self.assertEqual(timeout, cap + workers.RUN_GRACE)

    def test_kith_rechecks_the_clock_after_backoff(self):
        r, calls, _ = self.timed_kith(lambda *_: (0, 2, b"", "error: cannot reach kithd"), oversleep=3)
        self.assertEqual(len(calls), 1)
        self.assertEqual((r.rc, r.lost), (workers.NO_SLOT, False))

    def test_kith_retry_includes_transport_time_and_keeps_client_grace(self):
        def reply(script, attempt, cap):
            if attempt == 1:
                return 0.5, 2, b"", "error: cannot reach kithd"
            return cap, 0, f"{workers.SENTINEL} 137".encode(), ""

        r, calls, lease = self.timed_kith(reply)
        self.assertEqual(calls, [(0, 2, 2 + workers.RUN_GRACE), (0.75, 1.25, 1.25 + workers.RUN_GRACE)])
        self.assertEqual((r.rc, r.seconds, lease.deadline_cut), (137, 2, True))

    def test_kith_does_not_repeat_a_started_class_after_a_partial_reply(self):
        def reply(script, attempt, cap):
            marker = f"{workers.SENTINEL} START"
            return 0, 2, marker.encode() if "echo " + marker in script else b"", "error: cannot reach kithd"

        r, calls, _ = self.timed_kith(reply)
        self.assertEqual(len(calls), 1)
        self.assertTrue(r.lost)
        self.assertNotIn("cannot reach", r.why)

    def test_a_class_refused_for_full_exec_sessions_is_retried_and_runs_there(self):  # T-11382: kith's root has 8 at once
        self.script(self.bin, "kith", FAKE_KITH_BUSY)
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        with mock.patch.dict(os.environ, {"FAKE_BUSY_TIMES": "2"}):
            r = tp.run_pyargs(session, "tests", ["-c", "pass"], {}, 30)
        self.assertEqual((r.rc, r.lost), (0, False), r)
        tp.end(session)

    def test_a_kith_exec_reset_by_the_server_is_retried_and_runs_there(self):  # T-11382: kithd drops connections under load
        self.script(self.bin, "kith", FAKE_KITH_BUSY)
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        env = {"FAKE_BUSY_TIMES": "2", "FAKE_BUSY_MSG": "error: cannot reach kithd: Connection reset by peer (os error 104)"}
        with mock.patch.dict(os.environ, env):
            r = tp.run_pyargs(session, "tests", ["-c", "pass"], {}, 30)
        self.assertEqual((r.rc, r.lost), (0, False), r)
        tp.end(session)

    def test_a_lost_kith_class_whose_exec_sessions_stay_full_says_so_in_its_reason(self):  # T-11382
        self.script(self.bin, "kith", FAKE_KITH_BUSY)
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        with mock.patch.dict(os.environ, {"FAKE_BUSY_TIMES": "99"}), mock.patch.object(workers, "KITH_TRIES", 3):
            r = tp.run_pyargs(session, "tests", ["-c", "pass"], {}, 30)
        self.assertEqual((r.rc, r.lost), (255, True), r)
        self.assertIn("exec sessions open", r.why)  # the pod's own words, so the next failure says why
        tp.end(session)

    def test_a_class_that_prints_a_refusal_words_on_a_green_run_is_not_run_again(self):  # T-11382: retry keys on no reply, not words
        self.script(self.bin, "kith", FAKE_KITH_BUSY)
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        log = os.path.join(self.tmp, "runs.log")
        code = (f"import sys; open({log!r}, 'a').write('x\\n'); "
                "sys.stderr.write('error: root has 8 exec sessions open\\n')")
        with mock.patch.dict(os.environ, {"FAKE_BUSY_TIMES": "0"}):
            r = tp.run_pyargs(session, "tests", ["-c", code], {}, 30)
        self.assertEqual((r.rc, r.lost), (0, False), r)
        with open(log) as f:
            self.assertEqual(f.read().count("x"), 1)  # the class ran once: its own words are not a refusal
        tp.end(session)

    def test_a_lost_kith_class_names_no_words_of_the_exec_output_but_a_known_refusal(self):  # T-11382: no secret in health
        self.script(self.bin, "kith", FAKE_KITH_LEAK)
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        r = tp.run_pyargs(session, "tests", ["-c", "pass"], {}, 30)
        self.assertEqual((r.rc, r.lost), (255, True), r)
        self.assertNotIn("abc123", r.why)  # the exec's own text is not kept: health and run.py's line name a fixed reason
        self.assertIn("no reply", r.why)
        tp.end(session)

    def test_a_sticky_shared_work_folder_like_the_pods_own_runs_its_classes(self):  # T-11382
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        os.chmod(self.work, 0o1777)  # the pod's /work: root's, sticky and writable by all; others cannot remove our copies
        try:
            r = tp.run_pyargs(session, "tests", ["-c", "pass"], {}, 30)
        finally:
            os.chmod(self.work, 0o755)
        self.assertEqual((r.rc, r.lost), (0, False), r)
        tp.end(session)

    def test_on_a_shared_work_folder_a_class_lives_in_the_pods_private_folder(self):  # T-12343
        # the pod's /work is open to all, so a HOME under it is refused by ideas.safe_root: the probe found another base
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        tp.private, seen = os.path.join(self.tmp, "sampo-private"), os.path.join(self.tmp, "both-seen")
        os.makedirs(os.path.join(tp.private, "home"), mode=0o700)
        os.chmod(self.work, 0o1777)
        try:
            code = f"import os; open({seen!r}, 'w').write(os.environ['HOME'] + '\\n' + os.environ['XDG_RUNTIME_DIR'])"
            r = tp.run_pyargs(session, "tests", ["-c", code], {}, 30)
        finally:
            os.chmod(self.work, 0o755)
        self.assertEqual((r.rc, r.lost), (0, False), r)
        with open(seen) as f:
            home, runtime = f.read().split("\n")
        self.assertEqual(os.path.dirname(home), os.path.join(tp.private, "home"))
        self.assertEqual(runtime, home)
        self.assertEqual(os.listdir(os.path.join(tp.private, "home")), [], "the class's folder goes with it")
        tp.end(session)

    AGENT_TOKEN = "sk-ant-oat01-" + "Zx9" * 24
    # a stand-in claude on the pod: it says what it was given, asks its own hook about calls as claude does, edits one file
    # and adds one. $EXTRA is one more line of sh, for an agent that misbehaves
    POD_CLAUDE = """#!/bin/sh
echo "cwd $(pwd)"; echo "asked $(cat)"; echo "args $*"; echo "home $(ls -A "$HOME" | wc -l)"
[ -n "$CLAUDE_CODE_OAUTH_TOKEN" ] && echo "has its token"
while [ $# -gt 0 ]; do [ "$1" = --settings ] && settings=$2; shift; done
hook=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["hooks"]["PreToolUse"][0]["hooks"][0]["command"])' "$settings")
while IFS= read -r call; do printf '%s' "$call" | sh -c "$hook" 2>/dev/null; echo "rc $? $call"; done < "LOGDIR/calls"
echo changed >> tests/test_ok.py; echo new > added.txt
EXTRA
exit 7
"""

    def pod_claude(self, extra="", calls=()):
        """The pod with that claude, the pod user's own login in its home, and the owner's token for agents in a file apart."""
        home, vault = os.path.join(self.tmp, "pod-home"), os.path.join(self.tmp, "pod-vault")
        os.makedirs(os.path.join(home, ".claude"), exist_ok=True)
        os.makedirs(vault, exist_ok=True)
        with open(os.path.join(home, ".claude", ".credentials.json"), "w") as f:
            f.write("the pod user's own login")
        self.token_file = os.path.join(vault, "agents")
        with open(self.token_file, "w") as f:
            f.write(self.AGENT_TOKEN + "\n")
        os.chmod(self.token_file, 0o600)
        with open(os.path.join(self.log, "calls"), "w") as f:
            f.write("".join(json.dumps({"tool_name": t, "tool_input": i}) + "\n" for t, i in calls))
        self.script(self.rbin, "claude", self.POD_CLAUDE.replace("EXTRA", extra).replace("LOGDIR", self.log))
        patcher = mock.patch.dict(os.environ, {"HOME": home})
        patcher.start()
        self.addCleanup(patcher.stop)

    def on_node(self, argv=None, prompt="x", token_file=None):
        """One run_agent on a fresh copy of the repo: (its session's handle, (Result, said, diff))."""
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        self.addCleanup(tp.end, session)
        return session["handle"], tp.run_agent(session, argv or workers.agent_argv("haiku", cap=2), prompt, 60, token_file or self.token_file)

    def test_kith_agent_command_runs_in_the_copy(self):  # T-11098
        self.pod_claude()
        handle, (got, said, diff) = self.on_node(prompt="fix it\n'and' $HOME `id`")
        self.assertEqual((got.rc, got.lost), (7, False), got)
        self.assertIn("asked fix it\n'and' $HOME `id`", said, "the prompt goes in as it is, never through a shell")
        self.assertIn("--setting-sources user --tools Read,Grep,Glob,Edit,Write --model haiku --permission-mode dontAsk "
                      "--allowedTools Read(./**) Edit(./**) --settings", said)
        self.assertRegex(said, r"cwd \S*/tmp/s\d+\.\w+/tree\n")
        self.assertIn("home 0\n", said, "its home is an empty folder")
        self.assertIn("has its token", said)
        self.assertIn("+++ b/tests/test_ok.py", diff)
        self.assertIn("+++ b/added.txt", diff)
        with open(os.path.join(handle, "tests", "test_ok.py")) as f:
            self.assertNotIn("changed", f.read(), "the copy the test classes run in is not the agent's")
        self.assertEqual(os.listdir(os.path.join(self.work, "tmp")), [], "its copy goes with it")
        r = subprocess.run(["git", "-C", self.repo, "apply", "--check", "-"], input=diff, text=True, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_a_brief_mentions_no_file_outside_the_tree_to_a_node_agent(self):  # T-11098: claude opens a mention with no tool call
        for out in ("@/etc/passwd", "see @~/.claude/x", '@"/a b"', "@tests/../../x", "(@../x)", "@@/x", '@"a b/../../../etc/x"',
                    "@'a b/../../x'", "@a\\ b/../../x"):
            with self.subTest(out=out):
                self.assertNotRegex(workers.agent_prompt(out), r"@([\"'/~]|a|\S*\.\.)")
        kept = "fix @tests/test_ok.py, keep @property and me@example.org"
        self.assertEqual(workers.agent_prompt(kept), kept)

    def test_a_node_agents_tools_open_nothing_outside_the_copied_tree(self):  # T-11098
        os.symlink(self.tmp, os.path.join(self.repo, "way-out"))
        os.symlink("tests", os.path.join(self.repo, "way-in"))
        subprocess.run(["git", "-C", self.repo, "add", "way-out", "way-in"], check=True)
        vault = os.path.join(self.tmp, "pod-vault", "agents")
        inside = [("Read", {"file_path": "tests/test_ok.py"}), ("Read", {"file_path": "way-in/test_ok.py"}), ("Grep", {"pattern": "/etc|.."}),
                  ("Grep", {"pattern": "x", "path": "tests", "glob": "*.{py,md}"}), ("Glob", {"pattern": "**/*.py"}),
                  ("Edit", {"file_path": "new/file.py"}), ("Write", {"file_path": "added.txt"})]
        outside = [(t, {"file_path": f}) for t in ("Read", "Edit", "Write")
                   for f in (vault, "../../../pod-vault/agents", "~/.claude/.credentials.json", "/proc/self/environ", "", None)]
        outside += [("Read", {}), ("Grep", {"pattern": "sk-", "path": os.path.dirname(vault)}), ("Grep", {"pattern": "x", "path": "/proc/self"}),
                    ("Grep", {"pattern": "x", "path": ".."}), ("Grep", {"pattern": "x", "glob": "../*"}), ("Glob", {"pattern": "/**/agents"}),
                    ("Glob", {"pattern": "{../..,a}/*"}), ("Glob", {"pattern": "*", "path": "~"}), ("Glob", {"pattern": "~/.claude/*"}),
                    ("Bash", {"command": "ls"}), ("WebFetch", {"url": "http://x"}), ("Task", {"prompt": "x"}), ("Read", "tests")]
        # what git or claude itself would run or load from the tree, with the token in its environment
        outside += [(t, {"file_path": f}) for t in ("Edit", "Write") for f in (".git/config", ".claude/settings.json", "tests/.git/HEAD", ".git")]
        inside += [("Read", {"file_path": ".claude/settings.json"}), ("Write", {"file_path": ".gitignore"})]
        self.pod_claude(calls=inside + outside, extra="ls -d way-*")
        _handle, (_got, said, _diff) = self.on_node()
        self.assertIn("\nway-in\n", said)
        self.assertNotIn("\nway-out\n", said, "a link that leads out of the tree is not copied")
        call = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "way-out/pod-vault/agents"}})  # one that came to be
        gate = subprocess.run([sys.executable, "-c", workers.AGENT_GATE, self.repo], input=call, text=True, capture_output=True)
        self.assertEqual(gate.returncode, 2, "a link is judged by where it leads")
        said = [ln for ln in said.splitlines() if ln.startswith("rc ")]
        self.assertEqual(len(said), len(inside) + len(outside))
        self.assertEqual([ln for ln in said[:len(inside)] if not ln.startswith("rc 0 ")], [])
        self.assertEqual([ln for ln in said[len(inside):] if not ln.startswith("rc 2 ")], [])

    def test_a_node_without_the_owners_token_file_starts_no_agent(self):  # T-11098
        self.pod_claude(extra="touch LOGDIR/started")
        bad = {"missing": os.path.join(self.tmp, "nowhere"), "empty": os.path.join(self.tmp, "empty"), "open": os.path.join(self.tmp, "open"),
               "link": os.path.join(self.tmp, "link")}
        for name, text in (("empty", ""), ("open", "a token\n")):
            with open(bad[name], "w") as f:
                f.write(text)
        os.chmod(bad["empty"], 0o600)
        os.chmod(bad["open"], 0o644)
        os.symlink(self.token_file, bad["link"])
        for name, path in bad.items():
            self.assertEqual(self.on_node(token_file=path)[1][0].rc, 5, name)
        self.assertFalse(os.path.exists(os.path.join(self.log, "started")), "claude never ran, and no other login stood in")
        self.on_node()
        self.assertTrue(os.path.exists(os.path.join(self.log, "started")))

    def test_a_secret_in_what_comes_back_stops_the_patch(self):  # T-11098
        token = "$CLAUDE_CODE_OAUTH_TOKEN"
        for extra in (f"echo {token} > notes.txt", f"echo {token}", f"echo {token} >&2", f"echo x > {token}"):
            self.pod_claude(extra=extra)
            got, said, diff = self.on_node()[1]
            self.assertEqual((got.rc, said, diff), (6, "", ""), extra)
            self.assertNotIn(self.AGENT_TOKEN, got.err)
        other = "ghp_" + "aB3d" * 9
        for extra, why in ((f"echo 'key = \"{other}\"' >> tests/test_ok.py", "adds a secret"), ("printf 'a\\000b' > x.bin", "binary")):
            self.pod_claude(extra=extra)
            got, said, diff = self.on_node()[1]
            self.assertEqual((got.rc, diff), (7, ""), extra)
            self.assertIn("its change is not kept", got.err)
            self.assertIn(why, got.err)

    def opened(self):
        """The owner's own word that this worker takes agents, with the file that holds their token, and a project Sampo knows."""
        reg = workers.registry()
        reg["workers"]["k"]["agent_token_file"] = self.token_file
        workers._save_state(workers.REGISTRY, reg)
        self.fm("init", cwd=self.repo)

    def agent_args(self, **more):
        import argparse
        return argparse.Namespace(**{**dict(action="agent", words=["k"], prompt=None, model=None, read_only=False, timeout=60, json=False), **more})

    def test_agent_login_never_printed(self):  # T-11098
        import contextlib
        from sampo import hitl
        self.pod_claude()
        self.entry()
        self.opened()
        prompt = os.path.join(self.tmp, "brief.txt")
        with open(prompt, "w") as f:
            f.write("review it with sk-ant-api03-" + "Qw7" * 30)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch.object(hitl, "confinement", return_value=""), \
                mock.patch.object(workers.os, "getcwd", return_value=self.repo):
            self.assertEqual(workers.cmd_workers(self.agent_args(prompt=prompt)), 1)
        text = out.getvalue()
        self.assertIn("asked review it", text)
        self.assertNotIn("Qw7Qw7", text, "a secret in the brief does not go to the node")
        with open(re.search(r"no check ran yet: (\S+)\. Apply it in the task's lane", text)[1]) as f:
            self.assertIn("added.txt", f.read())
        p = workers.c.find_project(self.repo)
        (row,) = workers.c.ledger_events(p, ["node_agent"])
        self.assertEqual((row["data"]["worker"], row["data"]["rc"], bool(row["data"]["patch"])), ("k", 7, True))
        with open(os.path.join(self.log, "kith.log")) as f:
            sent = f.read()  # every command line this machine gave the client
        for where in (text, json.dumps(workers.health()), json.dumps(row), sent):
            self.assertNotIn(self.AGENT_TOKEN, where)
        for where in (text, json.dumps(row)):
            for name in (self.server.split(":")[0], "sampo-worker-n0", self.token_file):
                self.assertNotIn(name, where)
        self.assertEqual([e for e in workers.c.ledger_events(p) if e.get("event") in ("evidence", "audit", "task_done")], [],
                         "nothing of the node counts as proof")

    def test_an_agent_on_a_node_without_claude_says_so(self):  # T-11098
        self.pod_claude()
        os.remove(os.path.join(self.rbin, "claude"))
        got, said, diff = self.on_node(argv=["claude", "-p"])[1]
        self.assertEqual((got.rc, got.lost, said, diff), (3, False, "", ""))
        self.assertIn("not on the PATH", got.err)
        self.assertNotIn("Edit", " ".join(workers.agent_argv(read_only=True, cap=2)))
        for only in (True, False):
            self.assertEqual(workers.agent_argv(read_only=only, cap=2)[:2], ["claude", "--disable-slash-commands"],
                             "no skill or command of the tree")

    def test_an_agent_on_a_node_always_has_a_spend_cap(self):  # T-11098
        import contextlib
        from sampo import budget, cli, hitl, lanes
        for model in (None, "haiku"):
            for only in (True, False):
                argv = workers.agent_argv(model, only, cap=1.5)
                self.assertEqual(argv[argv.index("--max-budget-usd") + 1], "1.5", argv)
                with self.assertRaises(TypeError, msg="no argv without a cap"):
                    workers.agent_argv(model, only)
        self.pod_claude()
        self.entry()
        self.opened()
        p = workers.c.find_project(self.repo)
        run = budget.effective()[0]["run"]
        self.assertEqual(workers._agent_cap(p), run, "the setting the other headless starts use")
        started = []

        def go(**more):
            err = io.StringIO()
            budget.RUN["usd"] = 0.0  # each is a command of its own
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err), \
                    mock.patch.object(hitl, "confinement", return_value=""), mock.patch.object(workers.os, "getcwd", return_value=self.repo), \
                    mock.patch.object(workers.Kith, "run_agent", lambda tp, session, argv, *a: started.append(argv) or
                                      (workers.Result(0, "", 1.0, False), "", "")):
                workers.cmd_workers(self.agent_args(prompt=__file__, **more))
            return err.getvalue()
        for asked, cap in ((None, run), (0.25, 0.25)):
            self.assertIn(f"k: an agent starts, for at most ${cap:g} and 60 s\n", go(max_usd=asked))
            self.assertEqual(started[-1][started[-1].index("--max-budget-usd") + 1], f"{cap:g}")
        for wrong in (run + 1, 0.0, -1.0, float("nan"), float("inf")):
            with self.assertRaisesRegex(cli.UsageError, "the cap of one run here", msg=wrong):
                go(max_usd=wrong)
        with mock.patch.object(lanes, "builder_cap", return_value=0.0), self.assertRaisesRegex(workers.c.PolicyError, "is left for one run"):
            go()  # a contract that is used up
        self.assertEqual(len(started), 2)

    def run_and_book(self, said, extra="", rc=0, **more):
        """`sampo workers agent` against a pod whose claude prints `said`: (what the caller sees, its new rows of the spend ledger)."""
        import contextlib
        from sampo import budget, hitl
        self.pod_claude()
        with open(os.path.join(self.log, "said"), "w") as f:
            f.write(said)
        self.script(self.rbin, "claude", f'#!/bin/sh\ncat >/dev/null\n{extra}\ncat "{self.log}/said"\nexit {rc}\n')
        before, out = len(budget.ledger(limit=None)), io.StringIO()
        budget.RUN["usd"] = 0.0  # each is a command of its own
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()), \
                mock.patch.object(hitl, "confinement", return_value=""), mock.patch.object(workers.os, "getcwd", return_value=self.repo):
            workers.cmd_workers(self.agent_args(prompt=__file__, max_usd=0.5, **more))
        return out.getvalue(), budget.ledger(limit=None)[before:]

    def booking(self):
        self.pod_claude()
        self.entry()
        self.opened()
        return workers.c.find_project(self.repo)

    RESULT = {"type": "result", "subtype": "success", "is_error": False, "result": "all\ndone", "total_cost_usd": 0.31,
              "usage": {"input_tokens": 7, "output_tokens": 9}, "modelUsage": {"claude-haiku-4-5": {"costUSD": 0.31}}}

    def test_an_agent_books_the_task_at_dispatch_even_when_focus_moves(self):
        from sampo import budget
        p = self.booking()
        current = [mock.Mock(id="T-0001")]

        def answer(session, argv, prompt, limit, token_file, bill):
            current[0] = mock.Mock(id="T-0002")
            bill.update(usd=0.31, usage={}, modelUsage={})
            return workers.Result(0, "", 1.0, False), "", ""

        with mock.patch.object(workers.Kith, "run_agent", side_effect=answer), \
                mock.patch.object(workers.c, "active_brief_fast", side_effect=lambda *a: current[0]):
            _, (row,) = self.run_and_book("")
            self.assertEqual(row.get("task"), "T-0001")
            self.assertEqual(budget.task_spend("T-0001", p.slug), (0.31, 1, 0))
            self.assertEqual(budget.task_spend("T-0002", p.slug), (0, 0, 0))
            current[0] = None
            _, (row,) = self.run_and_book("")
            self.assertNotIn("task", row)

    def test_an_agent_builder_counts_against_its_launch_limit_but_a_review_does_not(self):
        from sampo import budget
        p = self.booking()
        limits = {"task_limits": {p.slug: {"launches": 1}}}
        with mock.patch.object(budget, "_raw_or_refuse", return_value=limits), \
                mock.patch.object(workers.c, "active_brief_fast", return_value=mock.Mock(id="T-0001")):
            self.run_and_book(json.dumps(self.RESULT))
            with self.assertRaisesRegex(workers.c.PolicyError, "launch cap"):
                self.run_and_book(json.dumps(self.RESULT))
            _, (row,) = self.run_and_book(json.dumps(self.RESULT), read_only=True)
            self.assertEqual((row["role"], row["task"]), ("reviewer", "T-0001"))
            self.assertEqual(budget.task_spend("T-0001", p.slug), (0.31, 1, 0))

    def test_a_returned_answer_survives_a_controller_booking_failure(self):
        from sampo import budget
        p = self.booking()
        with mock.patch.object(workers.c, "active_brief_fast", return_value=mock.Mock(id="T-0001")), \
                mock.patch.object(budget, "record", side_effect=OSError("ledger unavailable")):
            text, rows = self.run_and_book(json.dumps(self.RESULT))
        self.assertTrue(text.startswith("all\ndone\n"))
        self.assertFalse(rows)
        for _ in range(2):
            with budget.admit("ideas", p, 0.1):
                pass
        self.assertEqual(budget.task_spend("T-0001", p.slug), (0.31, 1, 0))

    def test_a_remote_call_waits_for_its_charge_record(self):
        from sampo import budget
        self.booking()
        with mock.patch.object(budget, "begin_agent", side_effect=OSError("no storage")), \
                mock.patch.object(workers.Kith, "run_agent") as run, self.assertRaises(workers.c.PolicyError):
            self.run_and_book("")
        run.assert_not_called()
        self.assertEqual(budget.ledger(), [])

    def test_what_an_agent_on_a_node_cost_is_booked(self):  # T-11098: the day's budget and sampo cost see it
        from sampo import budget, cost
        p = self.booking()
        tid = json.loads(self.fm("task", "new", "Slow list", "--type", "FIX", "--tier", "S", "--ac", "fast :: true", "--step", "cache it",
                                 "--json", cwd=self.repo).stdout)["id"]
        text, (row,) = self.run_and_book(json.dumps(self.RESULT))
        self.assertTrue(text.startswith("all\ndone\n\nk: exit 0 after "), text)
        self.assertNotIn("total_cost_usd", text, "the caller reads the answer, as before")
        self.assertEqual((row["feature"], row["role"], row["usd"], row["project"], row["model"]),
                         ("builder", "builder", 0.31, p.slug, "claude-haiku-4-5"))
        self.assertEqual((row["use"]["input"], row["use"]["output"], row.get("assumed_usd"), row.get("task")), (7, 9, None, None))
        with mock.patch.object(workers.c, "active_brief_fast", return_value=mock.Mock(id=tid)):
            _, (row,) = self.run_and_book(json.dumps(self.RESULT), read_only=True)
        self.assertEqual((row["feature"], row["role"], row["task"]), ("review", "reviewer", tid))
        self.assertEqual(budget.spent()[0], 0.62, "both count in the day")
        self.assertEqual(cost.child_spend(tid, project=p.slug)["usd"], 0.31)
        over = {k: v for k, v in self.RESULT.items() if k != "result"}
        text, (row,) = self.run_and_book(json.dumps(dict(over, subtype="error_max_budget_usd", is_error=True, total_cost_usd=0.9)), rc=1)
        self.assertTrue(text.startswith("Error: Exceeded USD budget (0.5)\n"), text)
        self.assertEqual((row["usd"], row.get("assumed_usd")), (0.9, None), "past its cap by its last reply: the real cost")

    def test_a_node_agent_whose_cost_is_unknown_is_booked_at_its_cap(self):  # T-11098: too much, never too little
        from sampo import budget, cost
        p = self.booking()
        top = 0.5 + workers.AGENT_OVER_USD
        deep = '{"type": "result", "result": "x", "total_cost_usd": 0.1, "a": ' + "[" * 5_000_000 + "]" * 5_000_000 + "}"
        cases = [("", 0.5), ("plain words", 0.5), ('{"type": "result", "resu', 0.5), (deep, 0.5), ("[1]", 0.5),
                 (json.dumps(dict(self.RESULT, result="y" * (workers.AGENT_OUT_MAX + 1))), 0.5)]
        cases += [(json.dumps(dict(self.RESULT, total_cost_usd=v)), 0.5)
                  for v in (None, "0", True, -1, float("nan"), float("inf"), top + 1, 1e300)]
        for said, usd in cases:
            with self.subTest(said=said[:90]):
                text, rows = self.run_and_book(said)
                self.assertEqual([(r["usd"], r.get("assumed_usd")) for r in rows], [(None, usd)], text[:200])
        _, (row,) = self.run_and_book(json.dumps(self.RESULT), extra="kill -9 $$")
        self.assertEqual((row["usd"], row["assumed_usd"]), (None, 0.5), "killed")
        got = cost.child_spend(project=p.slug)
        self.assertEqual((got["usd"], got["unpriced"]), (0, len(cases) + 1), "sampo cost lists them apart, as estimated")
        self.assertEqual(budget.spent()[0], round(got["estimated_usd"], 4), "and the day counts each")

    def test_a_node_agent_that_is_lost_is_booked_and_one_that_never_ran_is_not(self):  # T-11098
        p = self.booking()
        lost, none = workers.Result(255, "", 1.0, True, "gone"), workers.Result(workers.NO_SLOT, "", 1.0, False)
        for got, usd in ((lost, [0.5]), (none, []), (workers.Result(workers.NO_ROOM, "", 1.0, False), []),
                         (workers.Result(5, "", 1.0, False), []), (workers.Result(137, "", 1.0, False), [0.5])):
            with self.subTest(got=got), mock.patch.object(workers.Kith, "_in_slot", return_value=got):
                self.assertEqual([r["usd"] or r["assumed_usd"] for r in self.run_and_book("")[1]], usd)
        from sampo import budget
        before = len(budget.ledger(limit=None))
        with mock.patch.object(workers.Kith, "_in_slot", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.run_and_book("")
        self.assertEqual([(r["usd"], r["assumed_usd"]) for r in budget.ledger(limit=None)[before:]], [(None, 0.5)], "stopped here while it ran there")
        budget.record("builder", budget.caps()["day"] - budget.spent()[0] - 0.4, project=p.slug)  # many runs of one day
        with self.assertRaisesRegex(workers.c.PolicyError, "no agent is started: budget: .*a lower --max-usd"):
            self.run_and_book(json.dumps(self.RESULT))
        self.assertEqual(len(budget.ledger(limit=None)), before + 2, "refused before it cost anything")

    def test_the_names_and_counts_of_a_node_agents_result_are_data(self):  # T-11098
        p = self.booking()
        said = dict(self.RESULT, usage={"input_tokens": 10 ** 40, "output_tokens": "9", "cache_read_input_tokens": -4, "x": 1},
                    modelUsage={"local-model": {"costUSD": 0}, "y" * 5000: {}, "claude-haiku-4-5": {}})
        _, (row,) = self.run_and_book(json.dumps(said))
        self.assertEqual((row["model"], row["usd"], row["project"]), ("claude-haiku-4-5", 0.31, p.slug), "no name makes a run free")
        self.assertEqual(set(row["use"].values()), {0})

    def test_who_may_start_an_agent_on_a_node(self):  # T-11098
        import contextlib
        from sampo import cli, hitl
        self.pod_claude()
        self.entry()
        start = self.agent_args(prompt=__file__)
        allow = self.agent_args(allow=True, token_file=self.token_file)

        def run_as(args, agent="", confined=""):
            with mock.patch.object(hitl, "agent_session", return_value=agent), mock.patch.object(hitl, "confinement", return_value=confined), \
                    mock.patch.object(workers.os, "getcwd", return_value=self.repo), contextlib.redirect_stdout(io.StringIO()), \
                    mock.patch.object(workers.sys, "stdin", mock.Mock(isatty=lambda: True)), \
                    mock.patch.object(workers, "transport_for", side_effect=AssertionError("it was started")):
                return workers.cmd_workers(args)

        def refused(args, why, **who):
            with self.assertRaisesRegex(workers.c.PolicyError, why):
                run_as(args, **who)
        refused(start, "no token for one: the owner makes a token.*Test classes on that worker .* can read the file too")
        refused(allow, "only the owner opens", agent="an agent")
        for path in (None, "relative", self.work + "/t", "/a/../b"):
            with self.assertRaises(cli.UsageError, msg=path):
                run_as(self.agent_args(allow=True, token_file=path))
        self.assertNotIn("agent_token_file", workers.registry()["workers"]["k"])
        run_as(allow)
        self.assertEqual(workers.registry()["workers"]["k"]["agent_token_file"], self.token_file)
        refused(start, "does not know it")
        self.opened()
        refused(start, "started from here: a lane", confined="a lane")
        with mock.patch.object(workers.c, "launch_paused", return_value=True):
            refused(start, "paused")
        with mock.patch.dict(os.environ, {"SAMPO_LOCAL_ONLY": "1"}):
            refused(start, "local-only mode")
        with self.assertRaisesRegex(AssertionError, "it was started"):  # past each refusal: what stops the others is what they name
            run_as(start)
        workers.c.update_meta(workers.c.find_project(self.repo), sensitive=True)
        refused(start, "sensitive")
        run_as(self.agent_args(deny=True), agent="an agent")
        refused(start, "no token for one")

    def test_a_run_with_only_kith_workers_finishes_its_classes_there_with_no_local_rerun(self):  # T-11382
        self.entry()
        os.makedirs(self.work, exist_ok=True)
        os.chmod(self.work, 0o1777)  # the pod's shared /work, as the kith pods have it
        workers.note_speed("k", classes=10, secs=5.0, est=10.0)  # a measured record that says the pod is faster (as Remote.pool)
        try:
            p = self.pool("k")
            res, err = self.go(p, "test_ok.Ok")  # green only in the pod's copy of the tree, and no local rerun
        finally:
            os.chmod(self.work, 0o755)
        self.assertEqual(res[1], 0, res[2])
        self.assertNotIn("lost it", err)
        self.assertEqual((p.ws[0].classes, p.ws[0].lost), (1, 0), p.summary())
        self.assertIn("test_ok.Ok", run.REMOTE_RAN)

    def test_a_kith_only_run_with_no_times_file_still_finishes_its_classes_there(self):  # T-11382
        self.entry()
        os.makedirs(self.work, exist_ok=True)
        os.chmod(self.work, 0o1777)  # the pod's shared /work, as the kith pods have it
        try:
            p = self.pool("k")  # no speed record and no local time for the class (est None): the pod still takes it
            res, err = self.go(p, "test_ok.Ok", est=None)
        finally:
            os.chmod(self.work, 0o755)
        self.assertEqual(res[1], 0, res[2])
        self.assertNotIn("lost it", err)
        self.assertEqual((p.ws[0].classes, p.ws[0].lost), (1, 0), p.summary())
        self.assertIn("test_ok.Ok", run.REMOTE_RAN)

    def test_a_lost_kith_class_says_why_in_the_health_file_and_the_workers_line(self):  # T-11382
        self.entry()
        os.makedirs(self.work, exist_ok=True)
        workers.note_speed("k", classes=10, secs=5.0, est=10.0)
        p = self.pool("k")
        os.chmod(self.work, 0o777)  # open to others and not sticky: refused, so the class is lost and reruns here
        try:
            res, err = self.go(p, "test_ok.Ok")
        finally:
            os.chmod(self.work, 0o755)
        self.assertEqual(res[1], 0, res[2])
        self.assertIn("lost it: the pod's work folder is open to others", err)
        self.assertIn("open to others", workers.health()["k"]["why"])
        self.assertIn("1 rerun locally: the pod's work folder is open to others", p.summary())
        self.assertNotIn(self.tmp, workers.health()["k"]["why"] + p.summary())

    def test_two_runs_on_one_pod_with_the_same_tree_each_keep_their_own_copy(self):  # T-11091 review 4 F3
        tp1, tp2 = workers.transport_for(self.entry()), workers.transport_for(self.entry())
        self.assertTrue(tp1.probe()[0])
        files = workers.tree_files(self.repo)
        tid = workers.tree_id(self.repo, files)
        s1 = tp1.begin(tp1.sync(self.repo, files, tid), 60)
        s2 = tp2.begin(tp2.sync(self.repo, files, tid), 60)
        self.assertNotEqual(s1["handle"], s2["handle"])
        tp1.end(s1)  # the first run leaves; the second run's copy is its own and is still whole
        r = tp2.run_pyargs(s2, "tests",["-c", "pass"], {}, 30)
        self.assertEqual((r.rc, r.lost), (0, False), r)
        self.assertTrue(os.path.isfile(os.path.join(s2["handle"], "tests", "test_ok.py")))
        tp2.end(s2)  # the last copy put is the next base and stays; the first run's went with its run
        self.assertEqual(sorted(x for x in os.listdir(self.work) if x.startswith(("r-", "l-"))), sorted([tp2.copy, tp2.lease]))

    def test_a_sync_trims_only_the_expired_leases_and_their_copies(self):  # T-11091 review 4 F3
        import time
        for name, expiry in (("dead", "1"), ("live", str(int(time.time()) + 10000))):
            os.makedirs(os.path.join(self.work, "r-" + name), exist_ok=True)
            with open(os.path.join(self.work, "l-" + name), "w") as f:
                f.write(expiry)
        tp = workers.transport_for(self.entry())
        files = workers.tree_files(self.repo)
        tp.sync(self.repo, files, workers.tree_id(self.repo, files))
        self.assertFalse(os.path.exists(os.path.join(self.work, "r-dead")))  # a run that died past its lease: its copy goes
        self.assertFalse(os.path.exists(os.path.join(self.work, "l-dead")))
        self.assertTrue(os.path.isdir(os.path.join(self.work, "r-live")))  # another run's live lease keeps its copy
        self.assertTrue(os.path.isfile(os.path.join(self.work, "l-live")))
        tp.end()

    def test_a_context_led_by_a_dash_and_a_relative_client_path_are_refused(self):  # T-11091 review 4 F4b F4c
        for kw in ({"context": "-x"}, {"client": "bin/kith"}, {"client": "-kith"}, {"client": "../kith"}):
            with self.assertRaises(workers.WorkerError, msg=str(kw)):
                workers.add("k", "kith", "", pod="sampo-worker-n0", work=self.work, **kw)
        for kw in ({"context": "prod-1"}, {"client": "kith"}, {"client": "/opt/kith/kith"}):
            self.assertEqual(workers.add("k", "kith", "", pod="sampo-worker-n0", work=self.work, **kw)["transport"], "kith", kw)

    def test_a_pods_runtime_reply_that_is_not_a_plain_id_is_refused_and_never_kept_in_health(self):  # T-11091 review 4 F4d
        tp = workers.transport_for(self.entry())
        with mock.patch.object(tp, "_exec", return_value=(0, b"x" * 5000 + b"\n", "")):
            with self.assertRaises(workers.WorkerError):
                tp.runtime()
        with contextlib.redirect_stderr(io.StringIO()):
            workers.note_health("k", True, "checked", runtime="x" * 5000)
        self.assertNotIn("runtime", workers.health().get("k", {}))
        with mock.patch.object(tp, "_exec", return_value=(0, b"cpython-3.14.0-final0\n", "")):
            self.assertEqual(tp.runtime(), "cpython-3.14.0-final0")  # a plain id is what a pod's Python reports

    def test_the_scrub_holds_the_server_host_the_pod_and_the_work_folder_too(self):  # T-11091 review 4 F4a
        tp = workers.transport_for(self.entry())
        text = tp.scrub(f"{self.server} kith.example.invalid {self.work} sampo-worker-n0 {self.identity}")
        for bit in (self.server, "kith.example.invalid", self.work, "sampo-worker-n0", self.identity):
            self.assertNotIn(bit, text)

    def test_the_seam_takes_its_server_and_identity_folder_from_the_entry(self):
        e = self.entry()
        tp = workers.transport_for(e)
        self.assertEqual((tp.server, tp.identity_dir, tp.pod, tp.work), (self.server, self.identity, "sampo-worker-n0", self.work))
        with self.assertRaises(workers.WorkerError):
            workers.add("k3", "kith", "", server="-oBad=x")
        self.assertNotIn(self.server, say(ns("list")))

    def run_class_and_its_dirs(self, tp, session, code, timeout, n):  # T-13095: the class's TMPDIR and HOME, as it saw them
        seen = os.path.join(self.tmp, f"seen-{n}")
        head = f"import os; open({seen!r}, 'w').write(os.environ['TMPDIR'] + ' ' + os.environ['HOME']); "
        r = tp.run_pyargs(session, "tests", ["-c", head + code], {}, timeout)
        with open(seen) as f:
            tmp, home = f.read().split(" ")
        return r, tmp, home

    def test_KithTmp_a_class_gets_a_tmp_and_a_home_under_the_work_folder_and_both_are_gone_after_it(self):  # T-13095
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        work = os.path.realpath(self.work)
        # GNU timeout -k ends with 137 when it had to kill; uutils (Ubuntu 26.04) says 124
        gnu = "uutils" not in subprocess.run(["timeout", "--version"], capture_output=True, text=True).stdout
        timed_out = 137 if gnu else 124
        for private in (None, os.path.join(self.tmp, "private")):
            tp.private = private
            if private:
                os.makedirs(os.path.join(private, "home"))
            homes = os.path.join(os.path.realpath(private) if private else work, "home")
            for n, (code, timeout, want) in enumerate((("pass", 30, (0, False)),
                                                       ("import sys; sys.exit(3)", 30, (3, False)),
                                                       ("import time; time.sleep(60)", 1, (timed_out, False)))):
                with self.subTest(private=bool(private), code=code):
                    r, tmp, home = self.run_class_and_its_dirs(tp, session, code, timeout, n + (3 if private else 0))
                    self.assertEqual((r.rc, r.lost), want, r)
                    for got, parent in ((tmp, os.path.join(work, "tmp")), (home, homes)):
                        self.assertEqual(os.path.dirname(os.path.realpath(got)), parent, got)
                        self.assertFalse(os.path.exists(got), f"left behind after the class ({code}): {got}")
        tp.end(session)

    @staticmethod
    def process_alive(pid):  # a zombie has ended: it holds nothing, so it counts as gone
        try:
            with open(f"/proc/{pid}/stat") as f:
                return f.read().rsplit(")", 1)[1].split()[0] != "Z"
        except OSError:
            return False

    def test_KithOrphan_a_child_that_leaves_its_group_and_outlives_the_limit_is_killed_with_its_class(self):  # T-13095
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        files = workers.tree_files(self.repo)
        session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
        marker = os.path.join(self.tmp, "child.pid")
        code = ("import subprocess, time; p = subprocess.Popen(['sleep', '777.5'], start_new_session=True); "
                f"open({marker!r}, 'w').write(str(p.pid)); time.sleep(120)")
        r = tp.run_pyargs(session, "tests", ["-c", code], {}, 2)
        self.assertFalse(r.lost, r)  # the limit is a red result of its own
        with open(marker) as f:
            pid = int(f.read())
        self.assertFalse(self.process_alive(pid), "a child that left the class's process group outlived its limit")
        tp.end(session)

    def test_KithSweep_a_session_begin_sweeps_stale_class_folders_keeps_a_running_class_and_records_the_bytes(self):  # T-13095
        import fcntl
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        tp.cores = 1  # a previous run can still hold slot 1 after a smaller probe
        os.makedirs(os.path.join(self.work, "slots"))
        fd = os.open(os.path.join(self.work, "slots", "s-1.lock"), os.O_CREAT | os.O_RDWR)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)  # slot 1 is held: a class runs there

        def folder(*parts, size=1000):
            d = os.path.join(self.work, *parts)
            os.makedirs(d)
            with open(os.path.join(d, "f"), "wb") as f:
                f.write(b"x" * size)
            return d

        stale = [folder("tmp", "s0.aaaaaa"), folder("home", "s0.bbbbbb")]
        live = [folder("tmp", "s1.cccccc"), folder("home", "s1.dddddd")]
        old = os.path.join(self.tmp, "old-tmp")  # stands in for the pod's /tmp: folders from before the slot names
        folder_old = os.path.join(old, "tmp.zz")
        os.makedirs(folder_old)
        with open(os.path.join(folder_old, "f"), "wb") as f:
            f.write(b"y" * 500)
        two_hours = time.time() - 7200
        os.utime(folder_old, (two_hours, two_hours))  # old: the sweep takes it
        folder_new = os.path.join(old, "tmp.yy")  # fresh: another process may be using it, so it stays
        os.makedirs(folder_new)
        files = workers.tree_files(self.repo)
        with mock.patch.object(workers, "POD_OLD_TMP", old):
            session = tp.begin(tp.sync(self.repo, files, workers.tree_id(self.repo, files)), 60)
            self.assertFalse(any(os.path.exists(d) for d in stale), "a free slot's folders are swept at session begin")
            self.assertTrue(all(os.path.isdir(d) for d in live), "a running class's folders are kept")
            self.assertTrue(os.path.isdir(folder_old), "a /tmp folder is kept while any slot is busy")
            fcntl.flock(fd, fcntl.LOCK_UN)  # every slot is free now: the old folders go too
            freed = tp.sweep()
        self.assertFalse(os.path.exists(folder_old))
        self.assertTrue(os.path.isdir(folder_new), "a fresh /tmp folder is kept whatever the slots")
        self.assertGreater(freed, 500)
        self.assertGreater(workers.health()[self.entry()["name"]].get("swept", 0), 500)  # the bytes are recorded
        tp.end(session)

    def left(self, name, expiry=1):
        """A run's tree copy on the pod, its lease ending at `expiry` (None: no lease)."""
        os.makedirs(os.path.join(self.work, "r-" + name))
        if expiry is not None:
            with open(os.path.join(self.work, "l-" + name), "w", encoding="utf-8") as f:
                f.write(str(expiry))

    def free(self, mb):
        with open(os.path.join(self.log, "free"), "w", encoding="utf-8") as f:
            f.write(str(mb * 1024))

    def copies(self):
        return sorted(x for x in os.listdir(self.work) if x.startswith(("r-", "l-")))

    def test_KithRoom_a_run_that_ends_leaves_one_copy_on_the_pod_however_many_ran_before(self):
        files = workers.tree_files(self.repo)
        for _ in range(4):
            tp = workers.transport_for(self.entry())
            tp.end(tp.begin(tp.sync(self.repo, files, "t"), 60))
        self.assertEqual(self.copies(), sorted([tp.copy, tp.lease]))
        self.assertEqual(workers.base_of("k"), tp.copy)

    def test_KithRoom_a_sync_clears_ended_runs_first_and_keeps_live_ones_and_its_base(self):
        self.script(self.bin, "kith", FAKE_KITH_KEEP)
        files = workers.tree_files(self.repo)
        base = workers.transport_for(self.entry())
        base.end(base.begin(base.sync(self.repo, files, "t"), 60))
        self.left("dead")
        self.left("orphan", None)
        self.left("live", int(time.time()) + 9999)
        tp = workers.transport_for(self.entry())
        tp.sync(self.repo, files, "t")
        self.assertEqual(self.copies(), sorted(["r-live", "l-live", base.copy, base.lease, tp.copy, tp.lease]))
        self.assertEqual(self.members(2), [workers.EXTRAS], "the ended base was not used")

    def test_KithRoom_a_pod_short_of_disk_gets_no_tree_and_says_its_numbers(self):
        files = workers.tree_files(self.repo)
        base = workers.transport_for(self.entry())
        base.end(base.begin(base.sync(self.repo, files, "t"), 60))
        self.left("live", int(time.time()) + 9999)
        self.free(700)
        tp = workers.transport_for(self.entry())
        with self.assertRaises(workers.WorkerError) as cm:
            tp.sync(self.repo, files, "t")
        self.assertRegex(workers._reason(cm.exception), r"^the pod is short of disk \(700 MB free, 2048 MB needed, 1 tree copies there\)$")
        self.assertEqual(self.copies(), ["l-live", "r-live"], "short of disk, the ended base goes too; a live run's copy never")

    def test_KithRoom_placement_subtracts_the_copy_and_uses_a_fresh_read_after_a_sweep(self):
        os.makedirs(self.work, exist_ok=True)
        self.free(9000)
        tp = workers.transport_for(self.entry())
        files = workers.tree_files(self.repo)
        tp.sync(self.repo, files, "t")
        self.assertEqual(tp.room_kb, 9000 * 1024 - workers.tree_kb(self.repo, files))
        self.free(8000)
        self.assertEqual(tp.tidy(), "")
        self.assertEqual(tp.room_kb, 8000 * 1024)

    def test_KithRoom_no_class_starts_under_the_reserve(self):
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        session = tp.begin(tp.sync(self.repo, workers.tree_files(self.repo), "t"), 60)
        ran = os.path.join(self.tmp, "ran")
        args = ["-c", f"open({ran!r}, 'w').close()"]
        self.free(workers.KITH_ROOM_KB // 1024 - 1)
        r = tp.run_pyargs(session, "tests", args, {}, 30)
        self.assertEqual((r.rc, r.lost), (workers.NO_ROOM, False), r)
        self.assertIn("2047 MB free, 2048 MB needed", r.why)
        self.assertFalse(os.path.exists(ran), "the class ran")
        self.assertTrue(tp.tidy())
        self.free(workers.KITH_ROOM_KB // 1024)
        self.assertEqual(tp.tidy(), "")
        self.assertEqual(tp.run_pyargs(session, "tests", args, {}, 30).rc, 0)
        self.assertTrue(os.path.exists(ran))

    def test_KithRoom_a_class_clears_what_a_killed_one_left_in_its_slot(self):
        tp = workers.transport_for(self.entry())
        self.assertTrue(tp.probe()[0])
        tp.cores = 1
        session = tp.begin(tp.sync(self.repo, workers.tree_files(self.repo), "t"), 60)
        # The probe sees the test machine's HOME. Exercise both possible placements inside this fixture.
        for private in (None, os.path.join(self.tmp, "private")):
            with self.subTest(private=bool(private)):
                tp.private = private
                home = os.path.join(private or self.work, "home")
                stale = [os.path.join(self.work, "tmp", "s0.aaaaaa"), os.path.join(home, "s0.bbbbbb")]
                other = [os.path.join(self.work, "tmp", "s1.cccccc"), os.path.join(home, "s1.dddddd")]
                for d in (*stale, *other):
                    os.makedirs(d, exist_ok=True)
                self.assertEqual(tp.run_pyargs(session, "tests", ["-c", "pass"], {}, 30).rc, 0)
                self.assertEqual([os.path.exists(d) for d in (*stale, *other)], [False, False, True, True])

    def test_KithRoom_a_failed_put_names_what_the_pod_printed_and_no_address(self):
        os.remove(os.path.join(self.rbin, "tar"))
        self.script(self.rbin, "tar", "#!/bin/sh\ncat > /dev/null\necho 'token=abc123def456 at 10.9.8.7:7443' >&2\n"
                                      f"echo '{self.work}/x: Cannot write: No space left on device 10.9.8.7' >&2\nexit 2\n")
        with self.assertRaises(workers.WorkerError) as cm:
            workers.transport_for(self.entry()).sync(self.repo, workers.tree_files(self.repo), "t")
        said = workers._reason(cm.exception)
        self.assertEqual(said, "the tree could not be put into the pod: <kith>/x: Cannot write: No space left on device <address>")
        self.assertEqual(workers.base_of("k"), "")

    def test_KithRoom_a_file_that_goes_during_the_put_is_named_as_this_machines(self):
        with self.assertRaises(workers.WorkerError) as cm:
            workers.transport_for(self.entry()).sync(self.repo, [*workers.tree_files(self.repo), "tests/gone.py"], "t")
        self.assertRegex(workers._reason(cm.exception), r"tar on this machine: .*tests/gone\.py")

    def test_KithRoom_a_replaced_pod_gets_its_tree_again_and_is_back_in_the_run(self):
        self.entry()
        workers.note_speed("k", classes=10, secs=5.0, est=10.0)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), mock.patch.object(workers, "RETURN_PAUSES", (0.05, 0.05)):
            p = self.pool("k")
            w = p.ws[0]
            shutil.rmtree(self.work)  # kith started the pod again from an empty scratch
            res, _ = self.go(p, "test_ok.Ok")
            self.assertEqual(res[1], 0, res[2])
            self.assertNotIn("test_ok.Ok", run.REMOTE_RAN)
            end = time.monotonic() + 60 * busy_factor()
            while w.dead and time.monotonic() < end:
                time.sleep(0.05)
            self.assertIsNone(w.dead, err.getvalue())
            res, _ = self.go(p, "test_ok.Ok")
        self.assertEqual(res[1], 0, res[2])
        self.assertIn("test_ok.Ok", run.REMOTE_RAN)

    def test_KithWhy_a_pod_that_cannot_exec_says_its_own_status_message_as_the_why(self):  # T-13095
        self.script(self.bin, "kith", FAKE_KITH_STATUS)
        ok, lines = workers.check(self.entry())
        text = "\n".join(lines)
        self.assertFalse(ok)
        self.assertIn("kith exec into the pod failed", text)
        self.assertIn("under its reserve of 1073741824", text)  # the pod's own words, as kith gave them
        self.assertNotIn(self.server, text)
        self.assertNotIn("kith.example.invalid", text)


class WorkersFirst(SchedulerCase):
    """T-11509 (the user, 2026-12-07: every builder's tests on the test boxes and none here, so this machine is
    for agents): with workers first on, a class waits for a worker slot instead of taking a
    local one; this machine runs only a class that needs it, a class every live worker was red for only, a remote red's
    rerun, and everything when no worker is alive."""

    def opened_pool(self, env):
        # A late health write uses whichever fixture owns the process environment at the time.
        pool = workers.open_pool(self.tests, env=env)
        self.assertIsNotNone(pool, (env, workers.registry(), workers.skipped("a")))
        atexit.unregister(pool.close)
        self.addCleanup(pool.close, 5)
        for thread in pool.threads:
            thread.join(30)
            self.assertFalse(thread.is_alive(), "warm-up must finish before the next fixture changes home")
        return pool

    def first_pool(self, *names, speed=True):
        if speed:
            for n in names:
                workers.note_speed(n, classes=10, secs=5.0, est=10.0)
        reg = workers.registry()
        p = workers.Pool([reg["workers"][n] for n in names], self.repo, "tests", first=True).start()
        for t in p.threads:
            t.join(30)
        return p

    def test_first_sends_a_class_to_a_slow_worker_while_a_local_slot_is_free(self):
        self.box("a")
        workers.note_speed("a", classes=10, secs=50.0, est=10.0)  # 5 s there for each 1 s here: race mode keeps it home
        p = self.first_pool("a", speed=False)
        res, _ = self.go(p, "test_ok.Ok", est=1.0)
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(p.ws[0].classes, 1, "workers first: the worker takes it, not the free local slot")
        self.assertIn("test_ok.Ok", run.REMOTE_RAN)

    def test_first_waits_for_a_busy_worker_instead_of_a_free_local_slot(self):
        self.box("a")
        p = self.first_pool("a")
        w = p.ws[0]
        held = w.busy = w.slots  # every slot of the worker is taken; the gate below has free local slots

        def free():
            time.sleep(0.6)
            with p.lock:
                w.busy -= held
        threading.Thread(target=free, daemon=True).start()
        res, _ = self.go(p, "test_ok.Ok", est=1.0, gate=threading.BoundedSemaphore(4))
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(w.classes, 1, "it waited for the worker's slot, never the local one")

    def busy_once(self, p):
        """Each worker's box answers NO_SLOT (another run held every slot on it) on the first try, then runs the class."""
        calls = []
        for w in p.ws:
            def run_pyargs(*a, _real=w.tp.run_pyargs, _name=w.name, **kw):
                calls.append(_name)
                if len(calls) == 1:
                    return workers.Result(workers.NO_SLOT, "", 0.0, False)
                return _real(*a, **kw)
            w.tp.run_pyargs = run_pyargs
        return calls

    def test_first_waits_for_a_worker_again_when_its_box_answers_every_slot_busy(self):  # T-11826
        self.box("a")
        p = self.first_pool("a")
        calls = self.busy_once(p)
        with mock.patch.object(workers, "NO_SLOT_PAUSE", 0.05), mock.patch.object(run, "REMOTE_RAN", set()):
            res, _ = self.go(p, "test_ok.Ok", est=1.0, gate=threading.BoundedSemaphore(4))
            self.assertIn("test_ok.Ok", run.REMOTE_RAN)
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(calls, ["a", "a"], "a box another run filled is waited for, not swapped for a free local slot")

    def test_without_first_a_class_whose_box_is_full_runs_here(self):  # T-11826: the race mode keeps its fallback
        self.box("a")
        p = self.pool("a")
        calls = self.busy_once(p)
        with mock.patch.object(run, "REMOTE_RAN", set()):
            res, _ = self.go(p, "test_ok.Ok", est=1.0, gate=threading.BoundedSemaphore(4))
            self.assertNotIn("test_ok.Ok", run.REMOTE_RAN)
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(calls, ["a"])

    def test_first_runs_a_class_here_when_no_worker_is_alive(self):
        self.box("a")
        p = self.first_pool("a")
        p.ws[0].dead = "not reachable: test"
        res, _ = self.go(p, "test_ok.Ok", est=1.0)
        self.assertEqual(res[1], 0, res[2])
        self.assertEqual(p.ws[0].classes, 0)
        self.assertNotIn("test_ok.Ok", run.REMOTE_RAN)

    def test_a_pod_reports_missing_fixture_prerequisites_in_its_existing_probe(self):
        self.box("a")
        self.box("b")
        p = self.first_pool("a", "b")
        self.addCleanup(p.close, 5)
        a, b = p.ws
        # Exercise the actual discovery markers, including a module fixture and an inherited setup.
        import importlib
        sandbox = ("test_smith_budget.Progress", "test_smith_carry.Progressing", "test_exam_hard_check.Admit",
                   "test_exam_hard_check.Status", "test_exam_hard_check.Hardening", "test_fence.FenceLinks", "test_fence.FenceLogin")
        temp = ("test_code_worker.Routing", "test_code_worker.Failover", "test_judge_home.JudgeHome")
        always = "test_helpers_env.WorkerTemp"
        examples = (*sandbox, *temp, always, "test_fence.FenceProbe", "test_exam_hard_check.AdmitEvidence")
        for cid in examples:
            importlib.import_module(cid.partition(".")[0])
        _, p.fixture_needs = run.fixture_requirements(examples)
        self.assertEqual(p.fixture_needs, {**dict.fromkeys(sandbox, {"bwrap"}), **dict.fromkeys(temp, {"worker_temp"}),
                                           always: {"var_tmp"}})

        def probe(tp, missing):
            reply = f"SAMPO-KITH-UP\n{missing}\nSAMPO-MEM none\n4\n".encode()
            with mock.patch.object(tp, "missing", return_value=[]), mock.patch.object(tp, "_exec", return_value=(0, reply, "")) as ask:
                self.assertEqual(tp.probe(), (True, 4))
                self.assertEqual(ask.call_count, 1)
                script = ask.call_args.args[0]
                self.assertIn("command -v bwrap", script)
                self.assertIn("-w /var/tmp", script)

        left, right = (workers.Kith({"name": name}) for name in ("a", "b"))
        with mock.patch.object(a, "tp", left), mock.patch.object(b, "tp", right):
            probe(left, "SAMPO-NO-BWRAP")
            probe(right, "SAMPO-VARTMP-RO")
            for job, name in (("test_smith_budget.Progress", "b"), ("test_smith_carry.Progressing.test_one", "b"),
                              ("test_exam_hard_check.Status", "b"), ("test_exam_hard_check.Admit", "b"),
                              ("test_code_worker.Routing", "a"), ("test_code_worker.Failover.test_one", "a")):
                self.assertTrue(p.serves(job), job)
                lease = p.take(job)
                self.assertEqual(lease.name, name, job)
                lease.release()
            probe(left, "SAMPO-NO-BWRAP\nSAMPO-VARTMP-RO")
            probe(right, "SAMPO-NO-BWRAP\nSAMPO-VARTMP-RO")
            for job in (*sandbox, *temp, always, "test_smith_budget.Progress.test_a"):
                self.assertFalse(p.serves(job), job)
                self.assertIsNone(p.take(job), job)
            for job in ("test_smith_budget.ProgressReport", "test_code_worker_tools.Tool", "test_ok.Ok"):
                self.assertTrue(p.serves(job), job)
                p.take(job).release()
            right.work = "/tmp/pod"
            probe(right, "SAMPO-VARTMP-RO")
            self.assertTrue(p.serves("test_code_worker.Failover"), "its slot is already under /tmp")
            self.assertFalse(p.serves(always), "this fixture requests /var/tmp even when the slot is under /tmp")
            right.work = "/work"
            probe(right, "SAMPO-NO-BWRAP\nSAMPO-VARTMP-RO")
            probe(left, "")  # a later probe replaces the earlier answers
            self.assertTrue(p.serves("test_smith_budget.Progress"))
            self.assertTrue(p.serves("test_code_worker.Failover"))

    def test_nested_runner_needs_scratch_on_the_worker_that_takes_it(self):
        self.box("a")
        self.box("b")
        p = self.first_pool("a", "b")
        self.addCleanup(p.close, 5)
        floor = (run.DISK_FLOOR_GB * 10**9 + 1023) // 1024
        p.scratch_kb = {"test_ok.Ok": floor}
        a, b = p.ws
        a.tp.room_kb = 5 * 1024 * 1024
        b.tp.room_kb = floor - 1
        for job in ("test_ok.Ok", "test_ok.Ok.test_one"):
            self.assertFalse(p.serves(job), job)
            self.assertIsNone(p.take(job))
        self.assertEqual((a.busy, b.busy), (0, 0))
        self.assertTrue(p.serves("test_there.There"))
        p.take("test_there.There").release()
        b.tp.room_kb = floor
        for job in ("test_ok.Ok", "test_ok.Ok.test_one"):
            self.assertTrue(p.serves(job))
            lease = p.take(job)
            self.assertEqual(lease.name, "b")
            lease.release()
        b.tp.room_kb = None  # a missing measurement alone excludes nothing
        self.assertTrue(p.serves("test_ok.Ok"))
        lease = p.take("test_ok.Ok")
        self.assertEqual(lease.name, "b")
        lease.release()
        b.tp.room_kb = 5000000
        self.assertFalse(p.serves("test_ok.Ok"), "placement follows updated readings")

    def test_runner_scratch_is_discovered_for_an_inherited_fixture_only(self):
        class Parent:
            RUNS_TEST_RUNNER = True

        class Child(Parent):
            pass

        module = type(sys)("test_child")
        module.Child, module.Unit = Child, unittest.TestCase
        selected = ["test_child.Child", "test_child.Unit", "test_other.Child"]
        with mock.patch.dict(sys.modules, test_child=module):
            floor = (run.DISK_FLOOR_GB * 10**9 + 1023) // 1024
            self.assertEqual(run.fixture_requirements(selected), ({"test_child.Child": floor}, {}))
        self.assertEqual(run.fixture_requirements(["test_missing.NoSuchClass"]), ({}, {}))

    def test_serves_says_which_classes_a_live_worker_may_take(self):
        self.box("a")
        self.box("b")
        p = self.first_pool("a", "b")
        self.assertTrue(p.serves("test_ok.Ok"))
        self.assertFalse(p.serves("test_tmux_ok.Tm"), "a class that needs this host is never a worker's")
        p.ws[0].ro = {"test_ok.Ok": "rt"}
        self.assertTrue(p.serves("test_ok.Ok"), "one live worker was not red for it")
        p.ws[1].ro = {"test_ok.Ok": "rt"}
        self.assertFalse(p.serves("test_ok.Ok"), "red only remotely on every live worker: it runs here")
        p.ws[0].ro, p.ws[1].ro = {}, {}
        p.ws[0].ready = False  # still warming: it may take the class soon, so the run waits for it
        p.ws[1].dead = "sidelined: test"
        self.assertTrue(p.serves("test_ok.Ok"))
        p.ws[0].dead = "refused: test"
        self.assertFalse(p.serves("test_ok.Ok"), "no live worker: the run uses this machine")

    def test_a_class_that_needs_a_browser_goes_only_to_a_worker_that_reports_one(self):  # T-12429: no browser, red on every UI class
        self.box("a")
        self.box("b")
        p = self.first_pool("a", "b")
        ui = "test_factory_ui.Files"
        self.ui_class()
        p.ws[0].browser, p.ws[1].browser = False, False
        self.assertFalse(p.serves(ui), "no live worker has a browser: the run uses this machine")
        self.assertIsNone(p.take(ui), "a node that reports no browser is never sent a browser class")
        p.ws[1].browser = True
        self.assertTrue(p.serves(ui), "a worker that reports a browser may take it")
        lease = p.take(ui)
        self.assertIsNotNone(lease)
        self.assertEqual(lease.name, "b", "the worker that reports a browser takes it")
        lease.release()
        self.assertTrue(p.serves("test_factory_store.Store"), "a class that needs no browser is not held back by this")

    def test_whole_and_split_jobs_keep_the_same_worker_exclusions(self):
        self.box("a")
        cls = "test_ok.Ok"
        method = cls + ".test_one"
        other = cls + ".test_two"
        workers.note_remote_only("a", method, tests=self.tests)
        p = self.first_pool("a")
        self.addCleanup(p.close)
        for job in (cls, method):
            with self.subTest(job=job):
                self.assertIsNone(p.take(job))
                self.assertFalse(p.serves(job))
                self.assertIn("remote-only", p.browser_reason(job))
        for job in (other, cls + "ay"):
            lease = p.take(job)
            self.assertIsNotNone(lease)
            lease.release()
        self.assertNotIn(cls, workers.remote_only("a", tests=self.tests))
        single = p.take("test_here.Here.test_problem")
        self.assertIsNotNone(single)
        self.assertTrue(p.remote_red(single, "test_here.Here.test_problem"))
        single.release()
        self.assertFalse(p.serves("test_here.Here"))
        self.assertTrue(p.serves("test_here.Here.test_other"))
        # A change to the source expires the method record and the derived whole-class block.
        with open(os.path.join(self.tests, "test_ok.py"), "a") as f:
            f.write("\n# changed\n")
        fresh = self.first_pool("a")
        self.addCleanup(fresh.close)
        self.assertTrue(fresh.serves(cls))
        lease = fresh.take(cls)
        self.assertIsNotNone(lease)
        self.assertTrue(fresh.remote_red(lease, cls))
        lease.release()
        for job in (method, other):
            with self.subTest(job=job):
                self.assertIsNone(fresh.take(job))
                self.assertFalse(fresh.serves(job))
                self.assertIn("remote-only", fresh.browser_reason(job))

    def test_replacing_a_lost_copy_keeps_this_runs_unsaved_remote_only_methods(self):
        self.box("a")
        pool = self.first_pool("a")
        self.addCleanup(pool.close)
        w = pool.ws[0]
        job = "test_ok.Ok.test_one"
        with mock.patch.object(workers, "note_remote_only", side_effect=OSError("health unavailable")):
            lease = pool.take(job)
            self.assertIsNotNone(lease)
            self.assertTrue(pool.remote_red(lease, job))
            lease.release()
        self.assertNotIn(job, workers.remote_only("a", tests=self.tests))
        workers.note_remote_only("a", "test_here.Here", tests=self.tests)  # another lane wrote while this one ran

        def replace_copy():
            with mock.patch.object(w.tp, "run_pyargs", return_value=workers.Result(255, "", 0.0, True, "no copy")):
                pool._ask(w)
            pool._count_in(w)

        replace_copy()
        for blocked in (job, "test_ok.Ok", "test_here.Here"):
            self.assertFalse(pool.serves(blocked), blocked)
            self.assertIsNone(pool.take(blocked))
        self.assertTrue(pool.serves("test_ok.Ok.test_two"))
        with open(os.path.join(self.tests, "test_ok.py"), "a") as f:
            f.write("\n# a different module version\n")
        replace_copy()
        self.assertTrue(pool.serves("test_ok.Ok"))
        self.assertTrue(pool.serves(job))
        self.assertFalse(pool.serves("test_here.Here"))

    def test_late_local_retry_during_reconnect_keeps_both_remote_only_verdicts(self):
        self.box("a")
        pool = self.first_pool("a")
        self.addCleanup(pool.close)
        w = pool.ws[0]
        first, second = "test_ok.Ok.test_one", "test_ok.Ok.test_two"
        waiting = pool.take(second)
        waiting.release()  # run.py returns the lease before the local retry
        inputs = workers.class_inputs

        def retry_finished(tests, job):
            if job == first and not waiting.marked:
                pool.remote_red(waiting, second)
            return inputs(tests, job)

        with contextlib.redirect_stderr(io.StringIO()), mock.patch.object(workers, "note_remote_only", side_effect=OSError()):
            lease = pool.take(first)
            lease.release()
            self.assertTrue(pool.remote_red(lease, first))
            with mock.patch.object(workers, "class_inputs", side_effect=retry_finished), \
                    mock.patch.object(w.tp, "run_pyargs", return_value=workers.Result(255, "", 0.0, True, "no copy")):
                pool._ask(w)
            pool._count_in(w)
        self.assertTrue(waiting.marked)
        for job in (first, second, "test_ok.Ok"):
            self.assertFalse(pool.serves(job), job)

    def test_only_one_warning_per_worker_when_remote_only_writes_fail(self):
        self.box("a")
        pool = self.first_pool("a")
        self.addCleanup(pool.close)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), mock.patch.object(workers, "note_remote_only", side_effect=OSError("private path")):
            for job in ("test_ok.Ok.test_one", "test_ok.Ok.test_two"):
                lease = pool.take(job)
                self.assertIsNotNone(lease)
                self.assertTrue(pool.remote_red(lease, job))
                lease.release()
                self.assertFalse(pool.serves(job))
        self.assertEqual(err.getvalue().count("worker a could not save"), 1)
        self.assertIn("this run", err.getvalue())
        self.assertNotIn("private path", err.getvalue())

    def test_a_remote_only_verdict_from_an_earlier_run_keeps_the_class_off_that_worker_in_the_next_run(self):  # T-12429: the lease, not only the store
        self.box("a")
        workers.note_remote_only("a", "test_ok.Ok", tests=self.tests)  # the last run saw it red here, on this same module
        p = self.first_pool("a")
        self.assertIsNone(p.take("test_ok.Ok"), "a class red on this node last run is not leased to it again")
        self.assertFalse(p.serves("test_ok.Ok"), "red only on the one live worker: the run uses this machine")
        self.assertIsNotNone(p.take("test_here.Here"), "the other classes still go to the worker")

    def test_a_remote_only_verdict_is_not_kept_once_the_class_module_has_changed(self):  # T-12429: changed code is measured again
        self.box("a")
        workers.note_remote_only("a", "test_ok.Ok", tests=self.tests)  # red here before its module changed
        with open(os.path.join(self.tests, "test_ok.py"), "a") as f:
            f.write("\n# edited\n")
        p = self.first_pool("a")
        self.assertIsNotNone(p.take("test_ok.Ok"), "its module changed since the verdict: the worker measures it again")

    def test_an_edit_to_any_file_of_the_tree_measures_the_class_again(self):  # T-12429: the verdict is kept on the tree it ran on
        self.box("a")
        workers.note_remote_only("a", "test_ok.Ok", tests=self.tests)
        with open(os.path.join(self.tests, "test_here.py"), "a") as f:
            f.write("\n# unrelated edit\n")
        self.assertEqual(set(workers.remote_only("a", tests=self.tests)), {"test_ok.Ok"}, "another file changed: the class's verdict stands")

    def test_a_module_unreadable_after_its_lstat_is_a_browser_one_and_never_raises(self):  # T-12429: fail toward the browser
        self.ui_class()
        for err in (PermissionError("unreadable"), FileNotFoundError("removed"), OSError("a link or a FIFO")):
            with mock.patch.object(workers.os, "open", side_effect=err):
                self.assertTrue(workers.needs_browser("test_factory_ui.Files", self.tests), str(err))
                self.assertEqual(workers.class_inputs(self.tests, "test_ok.Ok"), "gone", str(err))
                self.assertEqual(workers.class_inputs(self.tests, "test_here.Here"), "gone", str(err))

    def test_a_browser_probe_that_gets_no_answer_leaves_the_worker_up(self):  # T-12429: no answer is not a dead box
        self.box("a")
        with mock.patch.object(workers.Local, "browser", side_effect=workers.WorkerTimeout("the probe got no answer")):
            p = self.pool("a")
        self.assertIsNone(p.ws[0].dead, "the box answered its probe and tests: only its browser is unknown")
        self.assertIs(p.ws[0].browser, False, "no answer: browser classes stay off it for this run")
        self.assertNotIn("browser", workers.health().get("a", {}), "no answer is not recorded as a browser verdict")

    def test_a_worker_reports_its_browser_when_it_warms_and_only_that_one_takes_a_browser_class(self):  # T-12429: the read in _warm
        self.ui_class()
        self.box("a", browser=True)
        self.box("b")
        p = self.first_pool("a", "b")
        self.assertEqual([w.browser for w in p.ws], [True, False], "each worker's own read, made when it warmed")
        lease = p.take("test_factory_ui.Files")
        self.assertIsNotNone(lease)
        self.assertEqual(lease.name, "a", "the worker that reports a browser takes the browser class")
        lease.release()

    def test_a_browser_class_no_live_worker_can_take_says_it_runs_here(self):  # T-12429: the reason a run records
        self.ui_class()
        self.box("a")
        p = self.first_pool("a")
        self.assertEqual(p.browser_reason("test_factory_ui.Files"), "no live worker reports a headless Chrome")
        self.assertEqual(p.browser_reason("test_ok.Ok"), "", "a class that needs no browser has no such reason")

    def test_a_class_is_routed_to_a_browser_by_its_own_source_and_no_other_class_of_its_module(self):  # T-12429: per class
        with open(os.path.join(self.tests, "test_mixed.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\nfrom helpers import headless_chrome\n"
                    "class Shot(unittest.TestCase):\n    def test_it(self):\n        headless_chrome()\n"
                    "@unittest.skipUnless(headless_chrome(), 'no browser')\nclass Gated(unittest.TestCase):\n    def test_it(self):\n        pass\n"
                    "class Plain(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n")
        self.assertTrue(workers.needs_browser("test_mixed.Shot", self.tests))
        self.assertTrue(workers.needs_browser("test_mixed.Gated", self.tests), "a class decorator that calls the gate counts")
        self.assertFalse(workers.needs_browser("test_mixed.Plain", self.tests), "a class of the same module with no gate runs on any node")
        self.assertTrue(workers.needs_browser("test_mixed", self.tests), "a module id is judged by its whole module")
        self.assertFalse(workers.needs_browser("test_ok.Ok", self.tests))
        self.assertFalse(workers.needs_browser("test_absent.Gone", self.tests), "a module that is not there has nothing to gate")

    def test_factory_browser_setup_borrowed_by_a_base_stays_off_a_worker_without_chrome(self):
        with open(os.path.join(self.tests, "test_ok.py"), "w", encoding="utf-8") as f:
            f.write("class Page:\n    TITLE = 'views'\n    def setUp(self): headless_chrome()\n"
                    "class Shared:\n    setUp = Page.setUp\n"
                    "class Shots(Shared): pass\nclass Files:\n    title = Page.TITLE\n")
        self.assertTrue(workers.needs_browser("test_ok.Shots", self.tests))
        self.assertFalse(workers.needs_browser("test_ok.Files", self.tests))
        self.box("a")
        p = self.first_pool("a")
        self.assertTrue(p.serves("test_ok.Files"))
        self.assertIsNone(p.take("test_ok.Shots"))
        self.assertEqual(p.browser_reason("test_ok.Shots"), "no live worker reports a headless Chrome")

    def test_a_module_that_does_not_parse_goes_to_a_browser_box(self):  # T-12429: fail toward the browser
        with open(os.path.join(self.tests, "test_broken.py"), "w", encoding="utf-8") as f:
            f.write("class Broken(:\n")
        self.assertTrue(workers.needs_browser("test_broken.Broken", self.tests))

    def test_the_shipped_tree_keeps_the_board_tokens_the_readme_tests_read(self):  # T-12429: the token rule dropped it
        self.assertFalse(workers._skipped_path("plugin/web/live/board-tokens.json"))
        self.assertTrue(workers._skipped_path("plugin/web/live/other-tokens.json"), "the token rule itself still stands")

    def test_two_versions_of_a_tree_on_one_node_keep_each_others_remote_only_verdicts(self):  # T-12429: two lanes, one node
        self.box("a")
        path = os.path.join(self.tests, "test_ok.py")
        with open(path, encoding="utf-8") as f:
            before = f.read()
        workers.note_remote_only("a", "test_ok.Ok", tests=self.tests)  # the module as it was
        with open(path, "w", encoding="utf-8") as f:
            f.write(before + "\n# edited\n")
        self.assertEqual(workers.remote_only("a", tests=self.tests), {}, "the edited module reads no verdict of the old text")
        workers.note_remote_only("a", "test_ok.Ok", tests=self.tests)  # the edited text, red here again
        self.assertEqual(set(workers.remote_only("a", tests=self.tests)), {"test_ok.Ok"}, "the verdict follows the module's text")

    def test_two_runs_that_close_together_keep_each_others_verdicts(self):  # T-11395
        import threading
        self.box("a")
        names = [f"test_ok.C{n}" for n in range(12)]

        def closes(mine):
            for name in mine:
                workers.note_remote_only("a", name, tests=self.tests)
        both = [threading.Thread(target=closes, args=(names[k::2],)) for k in (0, 1)]
        for t in both:
            t.start()
        for t in both:
            t.join(60)
        self.assertEqual(set(workers.remote_only("a", tests=self.tests)), set(names))

    def test_a_health_write_that_cannot_get_the_lock_keeps_no_verdict(self):  # T-12429: the lock is taken, not raced past
        import fcntl
        self.box("a")
        path = workers._path("health.lock")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            with mock.patch.object(workers, "HEALTH_LOCK_S", 0.2):
                with self.assertRaises(OSError):
                    workers.note_remote_only("a", "test_ok.Ok", tests=self.tests)
        self.assertNotIn("remote_only", workers.health().get("a", {}), "a write that could not lock wrote nothing")

    def test_a_ready_worker_whose_health_write_cannot_get_the_lock_still_takes_its_classes(self):  # T-12429: _warm's own write
        import fcntl
        self.box("a")
        path = workers._path("health.lock")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            with mock.patch.object(workers, "HEALTH_LOCK_S", 0.2):
                p = self.first_pool("a", speed=False)
        self.assertTrue(p.ws[0].ready, "a worker that warmed is ready even when its health row could not be written")
        self.assertIsNone(p.ws[0].dead, "a lock timeout on the healthy write is no verdict against the box")

    def test_a_worker_still_warming_may_take_a_browser_class(self):  # T-12429: its browser read is not in yet, so the run waits
        self.ui_class()
        self.box("a")
        p = workers.Pool([], self.repo, "tests")
        p.ws = [workers._W(workers.registry()["workers"]["a"])]
        self.assertIsNone(p.ws[0].browser, "not read yet")
        self.assertTrue(p.serves("test_factory_ui.Files"), "a worker that has not said whether it has a browser may still take it")
        self.assertEqual(p.browser_reason("test_factory_ui.Files"), "", "no reason while a worker may still report one")
        p.ws[0].browser = False
        self.assertFalse(p.serves("test_factory_ui.Files"), "read: no browser, so the run uses this machine")

    def test_factory_browser_and_file_fallbacks_record_remote_only_reasons(self):
        self.ui_class()
        self.box("a", browser=True)
        self.box("b")
        p = self.first_pool("a", "b")
        ui, plain = "test_factory_ui.Files", "test_ok.Ok"
        p.ws[0].ro = {ui: "rt", plain: "rt"}
        self.assertFalse(p.serves(ui))
        self.assertIn("remote-only", p.browser_reason(ui))
        self.assertTrue(p.serves(plain))
        self.assertEqual(p.browser_reason(plain), "")
        p.ws[1].ro = {plain: "rt"}
        self.assertFalse(p.serves(plain))
        self.assertIn("remote-only", p.browser_reason(plain))
        p.ws[1].browser = True
        self.assertTrue(p.serves(ui))
        self.assertEqual(p.browser_reason(ui), "")

    def test_a_browser_class_routed_here_records_its_reason(self):  # T-12429: in the run's record, not only on stderr
        self.ui_class()
        self.box("a")
        p = self.pool("a")
        run.ROUTED_LOCAL.clear()

        def stop(*a, **kw):
            raise RuntimeError("stop after the routing decision")
        with mock.patch.object(run, "WORKER_POOL", [p]), mock.patch.object(run, "WORKER_GATE", [threading.BoundedSemaphore(2)]), \
                mock.patch.object(run, "cpu_slot", stop), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(RuntimeError):
                run.run_one("test_factory_ui.Files", [], 120, est=1.0)
        self.assertEqual(run.ROUTED_LOCAL, {"test_factory_ui.Files": "no live worker reports a headless Chrome"})
        run.ROUTED_LOCAL.clear()

    def test_the_pod_browser_probe_says_what_the_test_gate_finds(self):  # T-12429: one candidate list, pinned by a run
        from helpers import headless_chrome
        from sampo import shot

        fake = os.path.join(self.tmp, "chromium")
        with open(fake, "w") as f:
            f.write("#!/bin/sh\n")
        folder = os.path.join(self.tmp, "bin")
        os.mkdir(folder)

        def check(want, **settings):
            env = dict(HOME=self.tmp, PATH=folder, **settings)
            with self.subTest(want=want, settings=settings):
                # The pod checks discovery only. Stub just the local startup, not the candidate list.
                with mock.patch.dict(os.environ, env, clear=True), mock.patch("helpers._starts", return_value=True):
                    self.assertEqual(headless_chrome(), want)
                r = subprocess.run([sys.executable, "-c", workers.BROWSER_CODE], env=env, capture_output=True,
                                   text=True, check=True, timeout=10)
                self.assertEqual(r.stdout.strip(), "1" if want else "0")

        check(None)
        check(None, FOREMAN_CHROME=folder)
        check(None, FOREMAN_CHROME=fake)
        os.chmod(fake, 0o755)
        check(fake, FOREMAN_CHROME=fake)
        self.assertLessEqual({"chrome-headless-shell", "chromium", "chromium-browser", "google-chrome"}, set(shot.NAMES))
        for name in shot.NAMES:
            path = os.path.join(folder, name)
            os.symlink(fake, path)
            check(path)
            os.unlink(path)

        def install(root):
            path = os.path.join(root, "chromium_headless_shell-123", "chrome-headless-shell-linux64", "chrome-headless-shell")
            os.makedirs(os.path.dirname(path))
            os.symlink(fake, path)
            return path

        custom = os.path.join(self.tmp, "custom cache")
        check(install(custom), PLAYWRIGHT_BROWSERS_PATH=custom)
        default = install(os.path.join(self.tmp, ".cache", "ms-playwright"))
        check(default)
        check(default, PLAYWRIGHT_BROWSERS_PATH="0")
        check(None, PLAYWRIGHT_BROWSERS_PATH=folder)
        check(None, FOREMAN_CHROME="none")

    def test_a_kith_pod_reports_a_browser_only_when_its_probe_prints_one(self):  # T-12429: the reader of the probe
        entry = {"name": "k", "transport": "kith", "context": "c", "pod": "p", "work": "/work"}
        tp = workers.Kith(entry)
        with mock.patch.object(tp, "_exec", return_value=(0, b"1\n", b"")):
            self.assertTrue(tp.browser())
        with mock.patch.object(tp, "_exec", return_value=(0, b"0\n", b"")):
            self.assertFalse(tp.browser())
        with mock.patch.object(tp, "_exec", return_value=(1, b"", b"boom")):
            with self.assertRaises(workers.WorkerError):
                tp.browser()  # a probe that answered nothing is no answer: the pod is out for the run, not "no browser"
        with mock.patch.object(tp, "_exec", side_effect=workers.WorkerTimeout("slow")):
            with self.assertRaises(workers.WorkerError):
                tp.browser()

    def test_an_ssh_docker_worker_reports_a_browser_only_when_its_image_probe_prints_one(self):  # T-12429: the image's own probe
        tp = workers.SshDocker({"name": "d", "image": "img"})
        with mock.patch.object(tp, "_ssh", return_value=subprocess.CompletedProcess([], 0, "1\n", "")) as ssh:
            self.assertTrue(tp.browser())
        self.assertIn("docker run --rm --network none img", ssh.call_args[0][0], "the probe runs in the class's image")
        with mock.patch.object(tp, "_ssh", return_value=subprocess.CompletedProcess([], 0, "0\n", "")):
            self.assertFalse(tp.browser())
        with mock.patch.object(tp, "_ssh", return_value=subprocess.CompletedProcess([], 1, "", "boom")):
            with self.assertRaises(workers.WorkerError):
                tp.browser()  # a run that failed answered nothing: the box is out for the run
        with mock.patch.object(tp, "_ssh", side_effect=workers.WorkerTimeout("slow")):
            with self.assertRaises(workers.WorkerError):
                tp.browser()

    def test_a_box_browser_answer_is_kept_for_browser_ttl_and_not_probed_on_every_run(self):  # T-12429: one probe, then the row
        self.box("a")
        with mock.patch.object(workers.Local, "browser", return_value=True) as probe:
            self.pool("a")
            p2 = self.pool("a")
        self.assertEqual(probe.call_count, 1, "the second run reads the first run's answer from the health row")
        self.assertIs(p2.ws[0].browser, True)

    def test_the_switch_is_machine_local_kept_by_other_writes_and_read_by_open_pool(self):
        self.box("a")
        self.assertFalse(workers.registry()["first"])
        self.assertIn("workers first: off", say(ns("first")))
        self.assertIn("workers first: on", say(ns("first", ["on"])))
        workers.set_enabled("a", True)  # another registry write keeps the switch
        self.assertTrue(workers.registry()["first"])
        self.assertIn("workers first: on", say(ns("list")))
        pools = []
        for env in ({}, {"SAMPO_WORKERS": "race"}):
            pools.append(self.opened_pool(env).first)
        self.assertEqual(pools, [True, False], "the registry turns it on; SAMPO_WORKERS=race turns it off for one run")
        say(ns("first", ["off"]))
        pool = self.opened_pool({"SAMPO_WORKERS": "first"})
        self.assertTrue(pool.first, "SAMPO_WORKERS=first turns it on for one run")
        with self.assertRaises(Exception):
            say(ns("first", ["maybe"]))

    def test_with_first_on_a_small_run_uses_the_workers_too(self):
        # T-11618: only runs of 8+ classes opened the pool, so builders' small runs ran here while the kith pods sat idle
        self.box("a")
        self.assertFalse(run._wants_pool(1, workers), "first off: a 1-class run stays here, as before")
        self.assertTrue(run._wants_pool(run.WORKER_MIN_CLASSES, workers))
        workers.set_first(True)
        self.assertTrue(run._wants_pool(1, workers), "first on: even one class goes to a worker")
        self.assertFalse(run._wants_pool(0, workers), "no class, no pool")
        with mock.patch.dict(os.environ, {"SAMPO_WORKERS": "race"}):
            self.assertFalse(run._wants_pool(1, workers), "race keeps one run on the old floor")
        self.assertTrue(workers.first_on({"SAMPO_WORKERS": "first"}))
        self.assertFalse(workers.first_on({"SAMPO_WORKERS": "off"}))

    def test_a_lands_gate_command_and_environment_reach_open_pool_with_first_on(self):
        # T-11707: the land's suite (core.run_command, origin land, priority, the gate's scrubbed environment) once ran
        # every class here while the pods sat idle. Its child must read the same registry and open the pool; a
        # variable that keeps run.py off the pool (SAMPO_SLOT, SAMPO_WORKERS=0) is not in what the land hands down.
        from sampo import core as c
        self.box("a")
        workers.set_first(True)
        env = {k: v for k, v in os.environ.items() if k not in ("SAMPO_SLOT", "FOREMAN_SLOT", "SAMPO_WORKERS", "FOREMAN_WORKERS")}
        script = ("import os, sys; sys.path.insert(0, %r); sys.path.insert(0, %r); import run; from sampo import workers; "
                  "w = run.sampo_helper().workers(); p = workers.open_pool(%r); "
                  "print('POOL', p is not None, run._wants_pool(1, w), run._env(run.SLOT_ENV) is None or not run._env(run.SLOT_ENV)); "
                  "p and p.close(5)" % (os.path.join(os.path.dirname(HERE), "lib"), HERE, self.tests))
        cmd = "python3 -c " + shlex.quote(script)
        code, out = c.run_command(self.repo, cmd, 120, env=c.scrubbed_env(env), origin="land", priority=True)
        self.assertEqual(code, 0, out)
        self.assertIn("POOL True True True", out, "the land's own environment reaches a pool, workers first on")
        for name in ("SAMPO_WORKERS", "FOREMAN_WORKERS", "SAMPO_SLOT"):
            self.assertNotIn(name, c.scrubbed_env(env), f"the gate's scrub must not add {name}")

    def test_a_run_that_ends_before_its_workers_warm_leaves_their_health_alone(self):
        # T-11509: a short run's end while a worker warmed wrote ok=False, so every run for TTL_BAD seconds skipped it
        self.box("a")
        reg = workers.registry()
        p = workers.Pool([reg["workers"]["a"]], self.repo, "tests")
        p.closed = True  # the run is over before the warm-up's last step
        p.start()
        for t in p.threads:
            t.join(30)
        self.assertTrue(p.ws[0].dead)
        self.assertIsNone(workers.skipped("a"), workers.health().get("a"))
        self.assertTrue(self.opened_pool({}).ws[0].ready, "the next run still uses the worker")


class LossCounts(Base):  # T-13152: `sampo workers` shows each worker's lost and red-there classes of the last hour
    def test_last_red_is_scoped_to_the_requested_class_and_expires_without_changing_health(self):
        self.box("k")
        now = time.time()
        workers.note_lost("k", "lost", now=now)
        before = workers.health()["k"]
        result = workers.Result(1, "FAIL: test_it (test_a.A.test_it)\nAssertionError: host.invalid /var/private", 1, False)
        workers._note_red("k", "test_a.A", result)
        row = workers.health()["k"]
        self.assertEqual(row.pop("last_red")["reason"], "test_a.A.test_it AssertionError")
        self.assertEqual(row, before)
        self.assertNotIn("host.invalid", json.dumps(workers.health()))
        self.assertNotIn("private", say(ns("list")))
        with mock.patch.object(workers.time, "time", return_value=now + 2 * workers.LOSS_WINDOW_S):
            self.assertNotIn("test_a.A", say(ns("list")))
        for bad in ("FAIL: test_it (other.host.invalid)\nAssertionError: /var/private",
                    "FAIL: test_it (test_a.A.test_it.host.invalid)\nAssertionError: private",
                    "FAIL: test_it (test_a.A.test_it)\nhost.invalid: message"):
            workers._note_red("k", "test_a.A", result._replace(err=bad))
            self.assertEqual(workers.health()["k"]["last_red"]["reason"], "test_a.A exit 1")
        data = workers.health()
        data["k"]["last_red"] = {"ts": now, "reason": "/path in a damaged record\nhost.invalid"}
        workers._save_state(workers.HEALTH, data)
        self.assertNotIn("host.invalid", say(ns("list", json=True)))

    def test_only_the_third_separate_loss_benches_a_box_for_every_run(self):  # T-12678
        now = time.time()
        workers.note_health("k", True, "ready", now=now - 1000)
        for ago in (1000, 60, 50):  # the first is older than SUSPECT_S
            workers.note_lost("k", "exit 126", now=now - ago)
            self.assertIsNone(workers.skipped("k", now), ago)
        for _ in range(5):  # classes lost together with one of them are counted, never a failure of their own
            workers.note_lost("k", "exit 126", apart=False, now=now - 50)
        self.assertIsNone(workers.skipped("k", now))
        self.assertEqual(workers.losses("k", now=now)["lost"], 8)
        workers.note_lost("k", "exit 126", now=now)
        self.assertRegex(workers.skipped("k", now), "^suspect: ")

    def test_a_suspect_mark_counts_as_a_lost_class_only_inside_the_last_hour(self):
        now = time.time()
        workers.note_lost("k", "lost", now=now - 7200)  # two hours ago: out of the window
        workers.note_lost("k", "lost", now=now - 60)
        workers.note_lost("k", "lost", now=now)
        self.assertEqual(workers.losses("k", now=now)["lost"], 2)
        self.assertEqual(len(workers.health()["k"]["lost_ts"]), 2, "the stale stamp is dropped on the write")

    def test_a_loss_list_is_capped_at_loss_keep_newest_and_a_bad_stamp_is_ignored(self):
        now = time.time()
        data = workers.health()
        data["k"] = {"lost_ts": ["junk", True, None] + [now - i for i in range(workers.LOSS_KEEP + 50)]}
        workers._save_state(workers.HEALTH, data)
        workers.note_lost("k", "lost", now=now)
        kept = workers.health()["k"]["lost_ts"]
        self.assertEqual(len(kept), workers.LOSS_KEEP)
        self.assertEqual(workers.losses("k", now=now)["lost"], workers.LOSS_KEEP)
        self.assertEqual(kept[-1], now, "the newest stamp is kept")

    def test_red_there_counts_only_the_remote_only_verdicts_stamped_in_the_last_hour(self):
        now = time.time()
        workers.note_remote_only("k", "test_a.Old", now=now - 7200)
        workers.note_remote_only("k", "test_a.New1", now=now - 10)
        workers.note_remote_only("k", "test_a.New2", now=now)
        self.assertEqual(workers.losses("k", now=now), {"lost": 0, "red_there": 2})

    def test_a_worker_with_no_row_counts_zero_and_a_failed_read_never_raises(self):
        self.assertEqual(workers.losses("nobody"), {"lost": 0, "red_there": 0})
        data = workers.health()
        data["k"] = {"remote_only": {"x": ["not a time", "k"], "y": None}, "lost_ts": "nope"}
        workers._save_state(workers.HEALTH, data)
        self.assertEqual(workers.losses("k"), {"lost": 0, "red_there": 0})

    def test_sampo_workers_list_shows_the_last_hours_losses_in_text_and_json(self):
        self.box("k")
        workers.note_lost("k", "lost")
        workers.note_remote_only("k", "test_a.Red")
        text = say(ns("list"))
        self.assertIn("k: local", text)
        self.assertIn("last hour: lost 1, red there 1", text)
        row = json.loads(say(ns("list", json=True)))["workers"][0]
        self.assertEqual((row["name"], row["lost_1h"], row["red_there_1h"]), ("k", 1, 1), row)


class RoutingSpeed(unittest.TestCase):  # T-14595 criterion 4: the whole folder routes cold in seconds, not a per-module scan
    # A fixed 30 s went red because the folder grew (5,928 to 6,685 classes, 4.9 ms of CPU each on both). The bar is per
    # class, so a dearer route shows, and the ceiling keeps the folder's growth in sight.
    CLASS_S, CEILING_S = 0.0055, 60.0

    def test_one_confirmation_only_for_a_wall_overrun_and_no_mixing_of_measurements(self):
        same = ["test_x.A"]
        good, delayed, slow = (same, 14.0, 47.2), (same, 27.5, 60.271), (same, 30.0, 31.0)
        for samples, calls, failure in (
            ([good], 1, None),
            ([delayed, good], 2, None),
            ([delayed, delayed, good], 2, "wall limit exceeded"),
            ([slow, good], 1, "CPU limit exceeded"),
            ([delayed, slow], 2, "CPU limit exceeded"),
            ([delayed, (["test_x.B"], 12.0, 14.0)], 2, "routes changed"),
            ([([], 1.0, 1.0)], 1, "some classes"),
        ):
            with self.subTest(samples=samples), mock.patch.object(sys, 'stderr'):
                measure, count = mock.Mock(side_effect=samples), 5454  # classes: a bar of 29.997 s
                if failure:
                    with self.assertRaisesRegex(AssertionError, failure):
                        self._check_cold(measure, count)
                else:
                    self._check_cold(measure, count)
                self.assertEqual(measure.call_count, calls)

    def test_the_bar_grows_with_the_folder_up_to_its_ceiling(self):
        for count, cpu, ok in ((6685, 36.7, True), (6685, 36.8, False), (1000, 5.6, False), (20000, 59.9, True), (20000, 60.0, False)):
            with self.subTest(count=count, cpu=cpu):
                measure = mock.Mock(return_value=(["test_x.A"], cpu, cpu))
                if ok:
                    self._check_cold(measure, count)
                else:
                    with self.assertRaisesRegex(AssertionError, "CPU limit exceeded"):
                        self._check_cold(measure, count)

    def test_every_class_of_the_folder_routes_cold_within_its_bar(self):
        import ast
        import glob
        from sampo import gatereach

        classes = []
        for path in sorted(glob.glob(os.path.join(HERE, "test_*.py"))):
            mod = os.path.basename(path)[:-3]
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    tree = ast.parse(f.read())
            except SyntaxError:
                continue
            for node in tree.body:
                if isinstance(node, ast.ClassDef) and any(isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
                                                          and m.name.startswith("test") for m in node.body):
                    classes.append(f"{mod}.{node.name}")
            if any(isinstance(n, ast.FunctionDef) and n.name.startswith("test") for n in tree.body):
                classes.append(mod)

        def forget():  # the in-process memo and the kept file's copy: a cold start reads and solves everything again
            gatereach._TABLES.clear()
            gatereach._TESTS.clear()
            gatereach._MODS.clear()
            gatereach._SIBS.clear()
            gatereach._KEY.clear()
            gatereach._STATE.update(disk=None, dirty=False, path=None)  # dirty False: the exit flush writes nothing into the real cache

        def measure():
            forget()
            try:
                with tempfile.TemporaryDirectory(prefix="routing-speed-") as cold, \
                        mock.patch.dict(os.environ, {"XDG_CACHE_HOME": cold}):
                    t0, w0 = time.process_time(), time.perf_counter()
                    routed = [cid for cid in classes if workers.needs_cargo(cid, HERE) or workers.needs_browser(cid, HERE)]
                    return routed, time.process_time() - t0, time.perf_counter() - w0
            finally:
                forget()

        self.assertGreater(len(classes), 1000, "the real folder has its test classes")
        self._check_cold(measure, len(classes), 1.3 * cpu_scale(), busy_factor())

    def _check_cold(self, measure, count, scale=1, busy=1):
        # T-14731: confirm one wall-only miss from a fresh cache. T-14652: repeated waits
        # and I/O still fail. A CPU overrun or different routing never earns another try.
        # The CPU time is the measure. The wall time only has to show a wait: beside 14 jobs it is half as long again, so it takes
        # the folder's ceiling as its limit.
        # T-16034: on a loaded host (busy) a process gets a share of a core: the same 38 CPU s took 124 s of wall time
        ceiling = self.CEILING_S * scale
        first, samples, bar = None, [], min(count * self.CLASS_S * scale, ceiling)
        ceiling *= busy
        for attempt in range(2):
            routed, elapsed, wall = measure()
            samples.append(f"{elapsed:.3f} CPU s, {wall:.3f} s wall")
            detail = f"{count} classes routed cold (" + ", then ".join(samples) + f"; at most {bar:.1f} CPU s, {ceiling:.0f} s wall)"
            self.assertGreater(len(routed), 0, "some classes route home")
            self.assertLess(elapsed, bar, f"CPU limit exceeded for {detail}")
            if attempt:
                self.assertEqual(routed, first, "routes changed between cold measurements")
            if wall < ceiling or attempt:
                self.assertLess(wall, ceiling, f"wall limit exceeded for {detail}")
                return
            first = routed
            print(f"{detail}. Rechecking wall time once with a fresh cache.", file=sys.stderr, flush=True)


# T-14595 under-routing: the classes the trunk's red run named as built with cargo, or as needing a headless browser (its
# first failure line: "cargo build failed", "no browser found", posix_spawn None, Playwright, headless Chromium). Each must route
# home, or a pod (no rustup toolchain, no browser) runs it red.
ROUTED_CARGO = ("test_fast_equiv.Agents", "test_fast_equiv.Installer", "test_fast_equiv.Outward", "test_fast_equiv.Passthrough",
                "test_fast_equiv.Reads", "test_fast_equiv.Recorded", "test_fastpath.ReadDedupe",
                "test_native_decisions.AgentDeferral", "test_usage_age.RustMirror")
ROUTED_BROWSER = ("test_critique.InABrowser", "test_design_works.Rendered", "test_factory_web.ServedShot", "test_flow.InABrowser",
                  "test_fmshot.Diff", "test_fmshot.InABrowser", "test_lanes.DomSvgBoxExtraction", "test_motion_verify.Sample",
                  "test_panels.Project", "test_readme.Diagram", "test_scene_verify.Soak", "test_small_cards.ExamplesRendered",
                  "test_stories.InABrowser")


class RoutedHome(unittest.TestCase):
    def test_gate_scan_keeps_the_same_names_and_import_order_as_the_full_walk(self):
        import ast
        from sampo import gatereach
        src = ("import demo as d\nfrom sampler import build as b\n"
               "class Worker:\n    @d.one.two(plain)\n    def check(self):\n"
               "        from more import another\n        x = b().part\n"
               "        return {k: f'{another(x)}' for k in d.rows if guard(k)}\n")
        tree = ast.parse(src)
        expected = [n for n in ast.walk(tree) if isinstance(
            n, (ast.Name, ast.Attribute, ast.Call, ast.Constant, ast.Import, ast.ImportFrom))]
        walk = gatereach._walk(tree)
        self.assertEqual([n for n in walk if n in expected], expected)
        self.assertFalse(any(isinstance(n, (ast.expr_context, ast.alias)) for n in walk))
        binds, names = gatereach._test_scan(tree)
        self.assertEqual(binds, [("d", "demo", None), ("b", "sampler", "build"), ("another", "more", "another")])
        self.assertEqual(names, {"d", "d.one", "d.one.two", "d.rows", "plain", "x", "b", "k", "another", "guard"})

    def test_irrelevant_literals_skip_command_splitting_but_paths_and_wrappers_still_count(self):
        from sampo import gatereach
        programs = frozenset({"cargo", "other"})
        with mock.patch.object(gatereach, "_SEGMENT", wraps=gatereach._SEGMENT) as segments:
            self.assertFalse(gatereach.runs_program("documentation and data\n" * 100, programs))
            segments.split.assert_not_called()
        self.assertTrue(gatereach.runs_program("cd test && env N=2 /bin/cargo build", programs))
        self.assertTrue(gatereach.runs_program("/usr/local/bin/other", programs))
        self.assertFalse(gatereach.runs_program("cargo_ship build", programs))

    def test_adjacent_gates_share_a_parse_without_retaining_previous_module_trees(self):
        from sampo import gatereach as g
        first = "import a\na.use()\n"
        second = "import b\nb.use()\n"
        with mock.patch.dict(g._TESTS, clear=True), mock.patch.object(g, "_parse_text", wraps=g._parse_text) as parse:
            tree = g._test_facts(first)[0]
            self.assertIs(g._test_facts(first)[0], tree)
            self.assertEqual(g._test_facts(second)[2], {"b", "b.use"})
            self.assertEqual(parse.call_count, 2)
            self.assertEqual(len(g._TESTS), 1)
            self.assertEqual(g._test_facts(first)[2], {"a", "a.use"})
            self.assertEqual(parse.call_count, 3)

    def test_scan_defers_collection_only_when_alone_and_restores_it_on_error(self):
        import gc
        from sampo import gatereach as g
        initial = gc.isenabled()
        try:
            for enabled, threads in ((True, 1), (False, 1), (True, 2)):
                (gc.enable if enabled else gc.disable)()
                seen = []

                def fail(src):
                    seen.append(gc.isenabled())
                    raise RuntimeError("failed scan")

                with mock.patch("threading.active_count", return_value=threads), \
                        mock.patch.object(g, "_test_facts", side_effect=fail), self.assertRaisesRegex(RuntimeError, "failed scan"):
                    g.gated_text("", HERE, g.GATE_CALLS[0])
                self.assertEqual(gc.isenabled(), enabled)
                self.assertEqual(seen, [enabled and threads > 1])

            disable = gc.disable

            def interrupted():
                disable()
                raise KeyboardInterrupt

            gc.enable()
            with mock.patch("threading.active_count", return_value=1), mock.patch.object(gc, "disable", interrupted), \
                    self.assertRaises(KeyboardInterrupt):
                g.gated_text("", HERE, g.GATE_CALLS[0])
            self.assertTrue(gc.isenabled())
        finally:
            (gc.enable if initial else gc.disable)()

    def test_parallel_route_queries_solve_the_library_only_once(self):
        import concurrent.futures
        from sampo import gatereach

        start = threading.Barrier(8)

        def query(i):
            start.wait(timeout=10)
            check = workers.needs_cargo if i % 2 else workers.needs_browser
            return check("test_simultaneous.Use", tests)

        def solve():
            # Simulate a slow cold parse while other run.py worker threads start.
            time.sleep(0.15)
            return [{"mods": {}, "defs": {}} for _ in gatereach.GATE_CALLS]

        with tempfile.TemporaryDirectory() as tests, mock.patch.multiple(
                gatereach, _TABLES={}, _MODS={}, _STATE={"disk": {}, "dirty": False}), \
                mock.patch.object(gatereach, "_solve_all", side_effect=solve) as scan, \
                mock.patch.object(gatereach, "lib_files", return_value=[("sampo.core", os.path.join(tests, "core.py"), False)]):
            with open(os.path.join(tests, "test_simultaneous.py"), "w") as f:  # it uses a lib module: that needs the lib's table
                f.write("from sampo import core\nclass Use:\n    def build(self):\n        core.go()\n        find_cargo()\n")
            with concurrent.futures.ThreadPoolExecutor(8) as pool:
                answers = list(pool.map(query, range(8)))
            self.assertEqual(answers, [False, True] * 4)
            self.assertEqual(scan.call_count, 1)

    def test_every_class_that_builds_with_cargo_routes_home(self):
        missed = [cid for cid in ROUTED_CARGO if not workers.needs_cargo(cid, HERE)]
        self.assertEqual(missed, [], "classes that build with cargo, not routed home")

    def test_factory_browser_views_and_design_gallery_require_chrome(self):
        for cid in ("test_factory_ui.Page", "test_factory_ui.Looks", "test_factory_ui.LooksShots",
                    "test_factory_ui.LooksHero", "test_factory_ui.LooksContrast", "test_factory_ui.LooksRefresh",
                    "test_factory_design.Gallery"):
            self.assertTrue(workers.needs_browser(cid, HERE), cid)

    def test_every_class_that_needs_a_browser_routes_home(self):
        missed = [cid for cid in ROUTED_BROWSER if not workers.needs_browser(cid, HERE)]
        self.assertEqual(missed, [], "classes that need a headless browser, not routed home")


if __name__ == "__main__":
    unittest.main()
