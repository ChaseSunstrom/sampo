"""T-10522 (role runners 2/3 of T-6423): a project chore queue (`sampo chores add/list/rm`) holds sampo verb plus args
entries; `sampo run --roles chores=K` works them K at a time in their own pool, beside the build and land roles, never in
a build slot. An idle role starts nothing, a failed chore is recorded and never blocks, a role's spend cap stops only
that role, and a local runner is named on a chore only."""
import json
import os
import subprocess
import sys
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import roles

# a chore stand-in: it stamps its start and end in a log, prints the result line a session prints (total_cost_usd),
# sleeps for argv[1] seconds and exits with argv[2]; argv[3] is its cost
STAND_IN = r'''
import json, sys, time
log, name, secs, code, usd = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
def stamp(ev):
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps({"name": name, "ev": ev, "t": time.monotonic()}) + "\n")
stamp("start")
time.sleep(secs)
stamp("end")
print(json.dumps({"total_cost_usd": usd}))
sys.exit(code)
'''


def stand_in(log):
    """A command for ChoresPool: the entry's argv is [verb, secs, exit, usd] for the stand-in."""
    def command(p, entry):
        secs, code, usd = entry["argv"][1:4]
        return [sys.executable, "-c", STAND_IN, log, entry["id"], secs, code, usd]
    return command


def events(log):
    if not os.path.exists(log):
        return []
    with open(log, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def peak_concurrency(log):
    """The most chores live at once, from the start and end stamps in the log."""
    live = peak = 0
    for e in sorted(events(log), key=lambda e: e["t"]):
        live += 1 if e["ev"] == "start" else -1
        peak = max(peak, live)
    return peak


class ChoresQueue(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_an_entry_is_a_verb_and_its_args_never_a_shell_string(self):
        entry = roles.add_chore(self.p, ["cards", "--all", "two words"])
        self.assertEqual(entry["argv"], ["cards", "--all", "two words"])
        for bad in ("cards --all; rm -rf /", ["cards; rm -rf /"], ["", "x"], "cards --all", []):
            with self.subTest(bad=bad):
                with self.assertRaises(cli.UsageError):
                    roles.add_chore(self.p, bad)
        self.assertEqual([x["argv"] for x in roles.load_chores(self.p)], [["cards", "--all", "two words"]])

    def test_a_run_verb_is_refused_so_a_chore_never_takes_the_run_lock(self):
        with self.assertRaises(cli.UsageError) as cm:
            roles.add_chore(self.p, ["run", "--roles", "chores=1"])
        self.assertIn("run", str(cm.exception))

    def test_a_chore_holds_no_verb_the_guard_keeps_for_the_user(self):
        # T-10522 (S-04 repair): a chore runs `sampo VERB` outside any hook, so the verbs the guard keeps for the user
        # (USER_ONLY_FM), the verbs that start a run or a service (FM_GATED), the verbs that carry a command (FM_TRAILING)
        # and `chores` itself (no queue inside a queue) are refused at add, and again when the chore would run
        import fmguard
        for verb in [*fmguard.USER_ONLY_FM, *fmguard.FM_GATED, *fmguard.FM_TRAILING, "chores"]:
            with self.subTest(verb=verb):
                with self.assertRaises(cli.UsageError):
                    roles.add_chore(self.p, [verb, "x"])
        self.assertEqual(roles.load_chores(self.p), [])
        # a verb the guard keeps but judges by its flags: a stored command (task --verify) is judged only when typed
        with self.assertRaises(cli.UsageError):
            roles.add_chore(self.p, ["task", "new", "x", "--verify", "rm -rf ~"])
        self.assertEqual(roles.load_chores(self.p), [])
        for bad in (["posture", "lite"], ["autonomy", "full"], ["night", "--install"], ["quiet", "--", "rm", "-rf", "x"]):
            with self.subTest(bad=bad):
                with self.assertRaises(cli.UsageError):
                    roles.chore_command(self.p, {"id": "C9", "argv": bad, "runner": None})

    def test_the_cli_adds_lists_and_removes_chores(self):
        r = self.fm("chores", "add", "--", "cards", "--all")
        cid = r.stdout.split()[1].rstrip(":") if r.stdout.strip() else ""
        self.assertIn("cards", self.fm("chores", "list").stdout)
        self.fm("chores", "rm", cid)
        self.assertNotIn("cards", self.fm("chores", "list").stdout)

    def test_a_new_chore_starts_queued(self):
        roles.add_chore(self.p, ["cards", "0", "0", "0"])
        self.assertEqual(roles.load_chores(self.p)[0]["status"], "queued")


class ChoresConcurrent(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.log = os.path.join(self.repo, "stand-in.log")

    def test_concurrent_chores_run_beside_a_busy_build_slot_and_within_the_cap(self):
        for _ in range(3):
            roles.add_chore(self.p, ["cards", "0.8", "0", "0.0"])
        build = ThreadPoolExecutor(max_workers=1)  # the build role's one slot, held by a session all along
        gate = threading.Event()
        held = build.submit(gate.wait, 30)
        try:
            pool = roles.ChoresPool(self.p, cap=2, command=stand_in(self.log))
            pool.drain()
        finally:
            gate.set()
            held.result()
            build.shutdown(wait=True)
        self.assertEqual(peak_concurrency(self.log), 2, "two chores at once: the chores cap, never more")
        self.assertEqual({x["status"] for x in roles.load_chores(self.p)}, {"done"})

    def test_the_run_command_takes_chores_as_a_role_and_refuses_a_bad_value(self):
        r = self.fm("run", "--help")
        self.assertIn("chores=K", r.stdout)
        r = self.fm("run", "--roles", "chores=-1", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)


class ChoresIdle(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.log = os.path.join(self.repo, "stand-in.log")

    def test_no_chore_queued_starts_no_process_and_no_thread(self):
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("a process for an idle role")):
            pool = roles.ChoresPool(self.p, cap=2, command=stand_in(self.log))
            pool.tick()
            pool.drain()
        self.assertIsNone(pool.executor, "no thread pool until a chore is taken")

    def test_chores_zero_leaves_a_queued_chore_queued(self):
        roles.add_chore(self.p, ["cards", "0", "0", "0"])
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("a chore started at chores=0")):
            pool = roles.ChoresPool(self.p, cap=0, command=stand_in(self.log))
            pool.drain()
        self.assertEqual(roles.load_chores(self.p)[0]["status"], "queued")

    def test_a_failed_chore_is_recorded_and_never_blocks_the_next_one(self):
        roles.add_chore(self.p, ["cards", "0", "3", "0"])  # exits 3
        roles.add_chore(self.p, ["cards", "0", "0", "0"])
        pool = roles.ChoresPool(self.p, cap=1, command=stand_in(self.log))
        pool.drain()  # returns: a failure is a record, not an exception in the build loop
        statuses = sorted((x["status"], x["exit"]) for x in roles.load_chores(self.p))
        self.assertEqual(statuses, [("done", 0), ("failed", 3)])

    def test_a_role_spend_cap_stops_only_that_role(self):
        for _ in range(3):
            roles.add_chore(self.p, ["cards", "0", "0", "1.0"])
        pool = roles.ChoresPool(self.p, cap=1, spend_cap=0.5, command=stand_in(self.log))
        pool.drain()
        self.assertEqual(pool.stopped, "spend", "the chores role says why it stopped")
        statuses = [x["status"] for x in roles.load_chores(self.p)]
        self.assertEqual(statuses.count("done"), 1, "one chore ran: its cost reached the cap")
        self.assertEqual(statuses.count("queued"), 2, "the rest keep their place for a later run")


class ChoresLocal(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_a_chore_may_name_a_local_runner_for_a_code_verb(self):
        entry = roles.add_chore(self.p, ["code", "summarise the log"], runner="local")
        self.assertEqual(entry["runner"], "local")
        self.assertEqual(roles.chore_command(self.p, entry)[2:], ["code", "--worker", "local", "summarise the log"])

    def test_a_runner_on_a_verb_other_than_code_is_refused(self):
        with self.assertRaises(cli.UsageError) as cm:
            roles.add_chore(self.p, ["cards"], runner="local")
        self.assertIn("code", str(cm.exception))

    def test_build_and_land_refuse_a_local_runner(self):
        self.fm("chores", "add", "--runner", "local", "--", "code", "summarise")
        for spec in ("build=1", "land=1", "build=2,land=1,chores=1"):
            with self.subTest(spec=spec):
                r = self.fm("run", "--roles", spec, "--runner", "local", check=False)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("chores", r.stdout + r.stderr)


class RolesCaps(unittest.TestCase):
    def test_apply_roles_keeps_the_chores_cap_for_the_pool(self):
        import argparse
        a = argparse.Namespace(roles="build=2,land=1,chores=3", parallel=1, runner=None)
        roles.apply_roles(a)
        self.assertEqual(a.role_caps, {"build": 2, "land": 1, "chores": 3})


if __name__ == "__main__":
    unittest.main()
