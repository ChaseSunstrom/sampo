"""The real launcher, a fork worker and a Popen with the posix_spawn fast path."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from helpers import PLUGIN
import forkcli
import run


class RunSpawns(unittest.TestCase):
    RUNS_TEST_RUNNER = True

    def test_real_launches_are_counted_once_in_record_line_and_costs(self):
        with tempfile.TemporaryDirectory() as d:
            top = Path(d)
            repo = top / "repo"
            here = repo / "plugin" / "tests"
            here.mkdir(parents=True)
            for name in ("run.py", "runcover.py", "forkcli.py", "killguard.py", "_run_sampo.py", "spawncount.py"):
                src = Path(run.HERE, name)
                if src.exists():
                    shutil.copy(src, here)
            (here.parent / "lib").symlink_to(Path(PLUGIN) / "lib")
            (here / "fm").write_text("import subprocess\nsubprocess.run(['git','--version'], check=True)\n")
            (here / "test_launch.py").write_text("""
import forkcli, os, subprocess, shutil, unittest
class Launch(unittest.TestCase):
    def test_all(self):
        subprocess.run([shutil.which('git'), '--version'], close_fds=False, check=True)
        for _ in range(2):
            p = forkcli.run(os.path.join(os.path.dirname(__file__), 'fm'), [], timeout=30)
            self.assertEqual(p.returncode, 0, p.stderr)
        self.assertGreater(forkcli.SPENT[0], 0)
""")
            def git(*args):
                subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=f@example.test", *args],
                               cwd=repo, check=True)
            git("init", "-q")
            git("add", ".")
            git("commit", "-qm", "fixture")
            omit = {"SAMPO_SLOT", "FOREMAN_SLOT", forkcli.SHARED, "SAMPO_STATE", "SAMPO_SLOTS", "SAMPO_HOME",
                    "FOREMAN_FORK_CLI", "SAMPO_FORK_CLI", "SAMPO_TEST_WARM", "FOREMAN_TEST_WARM"}
            env = dict({k: v for k, v in os.environ.items() if k not in omit}, SAMPO_VERB_ID="outer",
                       FOREMAN_STATE=d, XDG_CACHE_HOME=d, FOREMAN_SLOTS="0", FOREMAN_WORKERS="0")
            costs = top / "costs.jsonl"
            old = json.dumps({"t": time.time() - 15 * 86400})
            costs.write_text(old + "\n")
            p = subprocess.run([sys.executable, here / "run.py", "test_launch"], cwd=repo, env=env,
                               timeout=90, text=True, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertRegex(p.stderr, r"spawns .*git[= ]3.*fm[= ]2")
            record, = list(top.glob("sampo/run-cache/*.runs/*.json"))
            row = json.loads(record.read_text())
            self.assertEqual((row["spawns"]["git"], row["spawns"]["fm"]), (3, 2))
            side = json.loads(Path(str(record) + ".classes").read_text())
            attempts, *values = side["starts"]["test_launch.Launch"]
            self.assertEqual(attempts, 1)
            self.assertEqual(dict(zip(side["spawn_kinds"], values)), row["spawns"])
            self.assertNotIn("starts", row)
            cost, = map(json.loads, costs.read_text().splitlines())
            self.assertEqual(cost["verb"], "outer")
            self.assertEqual(cost["spawns"], row["spawns"])
            self.assertEqual(cost["cpu_s"], row["cpu_s"])
            self.assertEqual(cost["classes"], 1)
            self.assertNotIn("argv", cost)

    def test_simultaneous_completions_survive_brief_prune_lock_contention(self):
        import fcntl
        from unittest import mock
        from sampo import core as c, proccpu
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d):
            cost = dict(t=time.time(), cpu_s=3, spawns={"git": 1}, classes=1, kind="builder", verb=None)
            with mock.patch.object(fcntl, "flock", side_effect=[BlockingIOError(), None]):
                proccpu.append_cost(cost)
            self.assertEqual(list(proccpu.read(Path(d, "costs.jsonl"))), [cost])

    def test_pruning_does_not_replace_a_file_when_its_read_failed(self):
        from unittest import mock
        from sampo import core as c, proccpu
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d):
            path = Path(d, "costs.jsonl")
            path.write_text(json.dumps({"t": time.time(), "cpu_s": 5}))
            before = path.read_bytes()
            original = open
            def unavailable(name, *args, **kwargs):
                if str(name) == str(path):
                    raise PermissionError()
                return original(name, *args, **kwargs)
            with mock.patch("builtins.open", side_effect=unavailable), self.assertRaises(PermissionError):
                proccpu.append_cost(dict(t=time.time(), cpu_s=1))
            self.assertEqual(path.read_bytes(), before)

    def test_direct_spawn_and_fork_outside_popen(self):
        code = """
import os, sys, spawncount
spawncount.start(sys.argv[1])
pid = os.posix_spawn('/bin/true', ['true'], os.environ)
os.waitpid(pid, 0)
pid = os.fork()
if not pid:
    os._exit(0)
os.waitpid(pid, 0)
"""
        with tempfile.TemporaryDirectory() as d:
            target = Path(d, 't')
            p = subprocess.run([sys.executable, '-c', code, target], cwd=run.HERE, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(target.read_text())['other'], 2)
