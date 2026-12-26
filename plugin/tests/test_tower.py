"""T-3903: a Kalevala tower's ideas run is capped (rounds, lenses, dollars) and its lens sessions die with the process that
started them, so a stopped round loop leaves no orphan (parent 1) spending on."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

from helpers import LIB, ForemanTestCase, stub_claude


class TowerTag(ForemanTestCase):
    def test_the_tower_tag_is_kalevals_job_tag(self):
        # ideas can't import kalevala (a cycle), so the tag is copied: a rename must not silently disable the tower caps
        from sampo import ideas, kalevala
        self.assertEqual(ideas.TOWER_TAG, kalevala.FEATURE)


class RunCap(ForemanTestCase):
    def test_a_job_ceiling_only_tightens_the_command_and_day_limits(self):
        from sampo import budget as bud
        self.fm("init", cwd=self.repo)
        bud.set_caps(day=100, run=6)
        with self.assertRaisesRegex(bud.BudgetError, "per command"):
            bud.check("kalevala", 7, run_cap=1000)
        with self.assertRaisesRegex(bud.BudgetError, "per command"):
            bud.check("kalevala", 5, run_cap=4)
        bud.check("kalevala", 4, run_cap=4)
        bud.set_caps(day=2, run=6)
        with self.assertRaisesRegex(bud.BudgetError, "today"):
            bud.check("kalevala", 3, run_cap=1000)


def _alive(pid):
    try:
        with open(f"/proc/{pid}/stat") as f:
            state = f.read().rsplit(")", 1)[1].split()[0]
    except OSError:
        return False
    return state not in ("Z", "X")  # a zombie has already died


class IdeasCap(ForemanTestCase):
    def test_a_tower_run_is_capped_on_rounds_and_lenses(self):
        self.fm("init", cwd=self.repo)
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w", encoding="utf-8") as f:
            f.write("# Pack\nA small project.\n")
        lenses = [f"--lens=lens {i}" for i in range(5)]
        r = self.fm("ideas", "--pack", pack, "--rounds", "9", *lenses, cwd=self.repo, check=False,
                    env={"FOREMAN_SPEND_AS": "kalevala"})
        self.assertIn("capped at 4 rounds, 4 lenses and $6", r.stderr, r.stderr)
        self.assertIn("running 4 rounds, 4 lenses, --deepen 0", r.stderr, r.stderr)

    def test_a_tower_round_never_starts_past_its_dollar_cap(self):
        # the stand-in claude reports $1500 a child: round 1 spends past the tower's $1000, so round 2 must not start
        # (--dry 0 keeps the dry-round stop from ending the run first, so only the dollar check can stop it)
        self.fm("init", cwd=self.repo)
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w", encoding="utf-8") as f:
            f.write("# Pack\nA small project.\n")
        reply = '{"result": "", "total_cost_usd": 1500}'
        r = self.fm("ideas", "--pack", pack, "--rounds", "3", "--dry", "0", "--lens=lens 0", "--lens=lens 1",
                    cwd=self.repo, check=False, env={"FOREMAN_SPEND_AS": "kalevala", **stub_claude(self.tmp, reply)})
        self.assertIn("a tower's ideas run stops after round 1", r.stderr, r.stderr)
        self.assertIn("its cap is $6", r.stderr, r.stderr)
        self.assertNotIn("stops after round 2", r.stderr, r.stderr)
        # the tower's children book their spend under the tower's job tag, so the tower's step counts it
        with open(os.path.join(self.home, "state", "spend.jsonl")) as f:
            rows = [json.loads(line) for line in f if line.strip()]
        self.assertIn(1500, [e.get("usd") for e in rows if e.get("feature") == "kalevala"], rows)

    def test_a_tower_tag_alone_never_raises_the_command_cap(self):
        # T-3903: a tower's ideas run (20 runs at $0.50 each = $10) is over the $6 per-command cap alone but within its
        # former $1000 ceiling. Refuse before any child launch.
        from sampo import budget as bud
        self.fm("init", cwd=self.repo)
        bud.record("ideas", 0.5, runs=1)  # the recent mean the estimate uses: $0.50 a run
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w", encoding="utf-8") as f:
            f.write("# Pack\nA small project.\n")
        reply = '{"result": "", "total_cost_usd": 0}'
        lenses = [f"--lens=lens {i}" for i in range(4)]
        r = self.fm("ideas", "--pack", pack, "--rounds", "4", "--deepen", "4", *lenses, cwd=self.repo, check=False,
                    env={"FOREMAN_SPEND_AS": "kalevala", **stub_claude(self.tmp, reply)})
        self.assertIn("per command cap", r.stderr, r.stderr)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual([r["feature"] for r in bud.ledger(1)], ["ideas"])

    def test_a_plain_run_under_another_job_tag_is_not_capped(self):
        # only Kalevala's tower tag caps a run: another job's FOREMAN_SPEND_AS leaves rounds and lenses alone
        self.fm("init", cwd=self.repo)
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w", encoding="utf-8") as f:
            f.write("# Pack\nA small project.\n")
        lenses = [f"--lens=lens {i}" for i in range(5)]
        r = self.fm("ideas", "--pack", pack, "--rounds", "9", *lenses, cwd=self.repo, check=False,
                    env={"FOREMAN_SPEND_AS": "other-job"})
        self.assertNotIn("capped at", r.stderr, r.stderr)

    def test_a_plain_run_is_not_capped(self):
        self.fm("init", cwd=self.repo)
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w", encoding="utf-8") as f:
            f.write("# Pack\nA small project.\n")
        lenses = [f"--lens=lens {i}" for i in range(5)]
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_SPEND_AS"}
        r = self.fm("ideas", "--pack", pack, "--rounds", "9", *lenses, cwd=self.repo, check=False, env=env)
        self.assertNotIn("capped at", r.stderr, r.stderr)

    def _orphan_after_parent_exit(self, die_with_parent):
        # the parent starts a long child the way a lens session starts, then exits without waiting for it
        state = tempfile.mkdtemp(dir=self.tmp)
        code = ("import os, subprocess, sys\n"
                f"sys.path.insert(0, {LIB!r})\n"
                "from sampo import ideas\n"
                f"ideas._registry = lambda pid='': os.path.join({state!r}, str(pid))\n"
                f"pr = ideas._popen(['sleep', '60'], 120, die_with_parent={die_with_parent!r}, "
                "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
                "print(pr.pid, flush=True)\n"
                "os._exit(0)\n")
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30, check=True)
        pid = int(out.stdout.split()[0])
        deadline = time.time() + (10 if die_with_parent else 0.5)  # a signal lands in ms; a survivor waits the 0.5 s out
        while _alive(pid) and time.time() < deadline:
            time.sleep(0.1)
        return pid

    @unittest.skipUnless(sys.platform.startswith("linux"), "PR_SET_PDEATHSIG is Linux")
    def test_a_lens_child_dies_with_the_process_that_started_it(self):
        pid = self._orphan_after_parent_exit(die_with_parent=True)
        self.assertFalse(_alive(pid), f"lens child {pid} outlived the process that started it")

    @unittest.skipUnless(sys.platform.startswith("linux"), "PR_SET_PDEATHSIG is Linux")
    def test_a_child_whose_parent_died_before_the_call_ends_itself(self):  # T-8112: no signal comes for a parent already gone
        code = ("import os, sys\n"
                f"sys.path.insert(0, {LIB!r})\n"
                "from sampo import ideas\n"
                "pre = ideas._die_with_parent()\n"
                "for gone in (False, True):\n"
                "    pid = os.fork()\n"
                "    if not pid:\n"
                "        if gone:\n"
                "            os.getppid = lambda: 1\n"
                "        pre()\n"
                "        os._exit(0)\n"
                "    print(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), flush=True)\n")
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30, check=True)
        self.assertEqual(out.stdout.split(), ["0", "1"])

    def test_another_callers_child_is_not_tied_to_its_parent(self):
        # a fix or judge session (lanepilot) or a plain ideas run keeps running when its starter exits: no PDEATHSIG
        pid = self._orphan_after_parent_exit(die_with_parent=False)
        try:
            self.assertTrue(_alive(pid), f"child {pid} died with a parent that did not ask for it")
        finally:
            try:
                os.killpg(pid, 9)  # its own session (start_new_session): the group is its pid
            except OSError:
                pass
