"""fm draft (T-1062): the top queued S task drafted by a headless claude in a throwaway worktree branch draft/T-x;
swept when the queue's top (or its brief) changes. Never merges."""
import json
import os
import subprocess

from helpers import ForemanTestCase

from sampo import core as c

STUB = r'''#!/usr/bin/env python3
import os, sys
assert os.environ.get("CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES") == "1"
open("drafted.txt", "w").write(os.getcwd() + "\n" + " ".join(sys.argv[1:]) + "\n"
    + os.environ.get("FOREMAN_PILOT_HEADLESS", "") + " " + os.environ.get("FOREMAN_PILOT_LANE", ""))
print('{"type": "result", "is_error": false, "total_cost_usd": 0.1, "result": "ok"}')
'''


class Draft(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write(STUB)
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        self.env = {"PATH": bindir + os.pathsep + os.environ["PATH"]}

    def branches(self):
        return subprocess.run(["git", "-C", self.repo, "branch", "--list", "draft/*", "--format=%(refname:short)"], capture_output=True,
                              text=True).stdout.split()

    def new(self, title, tier="S"):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", tier, "--ac", "ok :: true",
                                  "--step", "a", "--json").stdout)["id"]

    def test_nothing_to_draft_without_an_s_task(self):
        self.new("big", "L")
        out = json.loads(self.fm("draft", "--json", env=self.env).stdout)
        self.assertEqual(out["drafted"], None)
        self.assertEqual(self.branches(), [])

    def test_draft_runs_unattended_in_its_worktree(self):  # T-5894: the guard confines the draft to its own worktree
        tid = self.new("small")
        self.fm("draft", "--json", env=self.env)
        drafted = subprocess.run(["git", "-C", self.repo, "show", f"draft/{tid}:drafted.txt"], capture_output=True,
                                 text=True).stdout.splitlines()
        self.assertEqual(drafted[-1], f"1 {drafted[0]}")  # the last line: the markers after the prompt

    def test_a_draft_is_in_the_spend_ledger_and_waits_when_a_cap_is_reached(self):
        from sampo import budget
        tid = self.new("small")
        self.fm("budget", "set", "--day", "0.1")
        r = self.fm("draft", "--json", env=self.env, check=False)
        self.assertIn("today $0.00 of $0.10 is spent", r.stdout + r.stderr)
        self.assertEqual((budget.ledger(1), self.branches()), ([], []), "nothing started, and nothing is left behind")
        self.fm("budget", "set", "--day", "5", "--because", "a test")
        self.fm("draft", "--json", env=self.env)
        self.assertEqual([(e["feature"], e["usd"], e["task"]) for e in budget.ledger(1)], [("draft", 0.1, tid)])

    def test_a_draft_never_runs_in_bypass_whatever_pilotsig_would_pick(self):  # GR-1: a draft has no kernel bound
        from unittest import mock
        from sampo import cli, draft, pilotsig
        self.new("small")
        real, seen = subprocess.run, []

        def run(cmd, *a, **kw):
            if any(os.path.basename(str(w)) == "claude" for w in cmd[:3]):
                seen.append(list(cmd))
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return real(cmd, *a, **kw)
        here = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, here)
        with mock.patch.object(pilotsig, "_permission_mode", return_value="bypassPermissions"), \
                mock.patch.object(draft.subprocess, "run", run), mock.patch.object(cli, "out"):
            draft.cmd_draft(mock.Mock(json=False, project=None, status=False))
        self.assertEqual(len(seen), 1, seen)
        self.assertEqual(seen[0][seen[0].index("--permission-mode") + 1], "acceptEdits")
        self.assertNotIn("bypassPermissions", " ".join(seen[0]))

    def test_draft_then_stale_sweep(self):
        tid = self.new("small")
        out = json.loads(self.fm("draft", "--json", env=self.env).stdout)
        self.assertEqual(out["drafted"], tid)
        self.assertEqual(self.branches(), [f"draft/{tid}"])
        drafted = subprocess.run(["git", "-C", self.repo, "show", f"draft/{tid}:drafted.txt"], capture_output=True,
                                 text=True).stdout
        self.assertIn("--permission-mode acceptEdits", drafted, "headless, the draft must be able to edit its worktree")
        p = c.find_project(self.repo)
        fp = json.load(open(os.path.join(p.dir, "draft.json")))
        self.assertEqual(fp["task"], tid)
        self.assertTrue(fp["hash"])
        kept = json.loads(self.fm("draft", "--status", "--json").stdout)  # unchanged: kept
        self.assertEqual(kept["swept"], [])
        self.assertEqual(self.branches(), [f"draft/{tid}"])
        with open(next(b.path for b in c.load_briefs(p) if b.id == tid), "a") as f:  # the brief changes
            f.write("\nmore\n")
        swept = json.loads(self.fm("draft", "--status", "--json").stdout)
        self.assertEqual(swept["swept"], [tid])
        self.assertEqual(self.branches(), [])
        self.assertFalse(os.path.exists(os.path.join(p.dir, "draft.json")))

    def test_night_lists_a_draft_job(self):
        d = os.path.join(c.state_dir(), "sessions")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "s.json"), "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 10}}}, f)
        tid = self.new("small")
        names = [j["name"] for j in json.loads(self.fm("night", "--dry-run", "--max-usd", "5", "--json").stdout)["jobs"]]
        self.assertIn(f"draft {tid}", names)
