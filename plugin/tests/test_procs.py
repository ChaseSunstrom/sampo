"""T-10429: a long-lived loop (runner, land, verify, pilot) records its name, pid, start ticks and code id at its start; `sampo procs
--stale` names the live ones that run code other than trunk's, and the modules they had loaded that changed since."""
import json
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import procs, reach

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")


class Loops(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.commit(a="A = 1\n", b="B = 1\n")

    def commit(self, **files):
        for name, text in files.items():
            path = os.path.join(self.repo, "plugin", "lib", "sampo", name + ".py")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "plugin"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "code"], check=True)

    def record(self, name, *modules, pid=None):
        return procs.record(name, root=self.repo, pid=pid or os.getpid(), modules=[f"plugin/lib/sampo/{m}.py" for m in modules])

    def files(self):
        return os.listdir(procs.loops_dir())

    def test_a_record_carries_what_names_the_process_and_its_code(self):
        r = self.record("verify")
        self.assertEqual((r["name"], r["pid"], r["ticks"]), ("verify", os.getpid(), c.proc_ticks(os.getpid())))
        self.assertEqual(r["code_id"], reach.code_id(self.repo))
        self.assertIn("plugin/lib/sampo/procs.py", procs.record("land")["modules"], "what this process has loaded")

    def test_a_loop_is_stale_once_trunks_code_moves_past_it(self):
        self.record("land")
        self.assertEqual(procs.stale(self.repo), [])
        self.commit(a="A = 2\n")
        self.assertEqual([(r["name"], r["pid"]) for r in procs.stale(self.repo)], [("land", os.getpid())])
        self.record("land")  # a runner that execs itself keeps its pid: its new image says so again
        self.assertEqual(procs.stale(self.repo), [])

    def test_a_read_only_lists_and_never_removes_a_record(self):
        ended = subprocess.Popen(["true"])
        ended.wait()
        self.record("pilot", pid=ended.pid)
        self.assertEqual(len(self.files()), 1)
        self.assertEqual(procs.live(), [])
        self.assertEqual(len(self.files()), 1, "a read leaves the record of a loop it cannot see: only record() clears them")

    def test_a_new_loop_clears_the_ended_and_unreadable_records(self):
        ended = subprocess.Popen(["true"])
        ended.wait()
        self.record("pilot", pid=ended.pid)
        self.record("runner")
        self.assertEqual(len(self.files()), 1, "a new loop clears the ended ones: the folder does not grow")
        path = os.path.join(procs.loops_dir(), self.files()[0])
        with open(path) as f:
            rec = json.load(f)
        with open(path, "w") as f:
            json.dump({**rec, "ticks": rec["ticks"] + 1}, f)
        self.assertEqual((procs.live(), len(self.files())), ([], 1), "a reused pid is not listed, and a read keeps the file")
        for text in ("", "[1]", '{"pid": "x"}'):
            with open(path, "w") as f:
                f.write(text)
            self.assertEqual((procs.live(), len(self.files())), ([], 1), text)
        self.record("land")
        self.assertEqual(self.files(), [f"loop-land-{os.getpid()}.json"], "the next record clears what cannot be read")

    def test_only_a_loop_that_loaded_a_changed_module_is_told_to_restart_for_it(self):
        rows = [self.record("pilot", "a"), self.record("land", "b"), {**self.record("verify", "a"), "commit": "f" * 40}]
        self.assertEqual(reach.restart_loops(self.repo, rows), {})
        self.commit(a="A = 2\n")
        self.assertEqual(reach.restart_loops(self.repo, rows), {f"pilot {os.getpid()}": ["plugin/lib/sampo/a.py"]})
        first = {**rows[0], "pid": 1}  # two pilots from two commits: each is told its own
        self.commit(b="B = 2\n")
        second = {**self.record("pilot", "a", "b"), "pid": 2}
        self.commit(b="B = 3\n")
        self.assertEqual(reach.restart_loops(self.repo, [first, second]), {"pilot 1": ["plugin/lib/sampo/a.py"], "pilot 2": ["plugin/lib/sampo/b.py"]})

    def test_the_verb_exits_one_only_for_stale_and_prints_json(self):
        env = {**os.environ, "PYTHONPATH": os.path.dirname(LIB)}
        code = ("import sys; from unittest import mock; from sampo import procs, cli\n"
                f"with mock.patch.object(procs, '_root', return_value={self.repo!r}): sys.exit(cli.main(sys.argv[1:]))")

        def verb(*args):
            return subprocess.run([sys.executable, "-c", code, "procs", *args], env=env, cwd=self.repo, capture_output=True, text=True)
        self.assertIn("no long-lived loop", verb("--stale").stdout)
        self.record("runner", "a")
        r = verb("--stale")
        self.assertEqual((r.returncode, "trunk's code" in r.stdout), (0, True), r.stderr)
        self.commit(a="A = 2\n")
        r = verb("--stale")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertRegex(r.stdout, rf"runner pid {os.getpid()}: old code .*restart it; changed since: plugin/lib/sampo/a.py")
        self.assertEqual(verb().returncode, 0, "without --stale it only tells")
        got = json.loads(verb("--json", "--stale").stdout)
        self.assertEqual(([r["name"] for r in got["stale"]], got["restart"]), (["runner"], {f"runner {os.getpid()}": ["plugin/lib/sampo/a.py"]}))

    def test_a_record_that_cannot_be_written_never_stops_the_loop(self):
        with mock.patch.object(c, "write_atomic", side_effect=OSError("full")):
            self.assertEqual(self.record("land"), {})
        self.assertEqual(procs.record("land", root=self.tmp), {}, "no git there")

    def test_each_loop_records_itself(self):
        for name, file in (("runner", "serve"), ("land", "train"), ("verify", "lanes"), ("pilot", "lanepilot"), ("live", "live")):
            with open(os.path.join(LIB, file + ".py")) as f:
                self.assertEqual(len(re.findall(rf'procs\.record\("{name}"\)', f.read())), 1, name)


if __name__ == "__main__":
    unittest.main()
