"""T-5769: the keeper in `sampo keeper` (the refresh of the lead sessions): what each pane state gets, and the 30-minute
limit per pane. The rig (a fake tmux that answers capture-pane from a file) is test_keeper's."""
import json
import os
import subprocess
import threading
import unittest

import test_claims_remote as tcr
from helpers import SampoTestCase
from test_hooks import HookCase
from test_keeper import KeeperRig

from sampo import claims

SESSIONS = 6


class ManyClones(tcr.ClaimsCase):
    """T-3320: any number of sessions, each in its own clone (or machine), take a task between them with no duplicate:
    the remote's compare-and-swap picks one holder however many race, and the rest see who it is."""

    def together(self, fns):
        """Every fn at once behind one barrier; their answers by index."""
        out, gate = {}, threading.Barrier(len(fns))

        def run(i, fn):
            gate.wait()
            out[i] = fn()
        ts = [threading.Thread(target=run, args=(i, f)) for i, f in enumerate(fns)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        return out

    def test_n_clones_racing_for_one_task_give_exactly_one_holder(self):
        rs = [self.clone(f"n{i}") for i in range(SESSIONS)]
        for n in range(3):
            key = f"T-30{n}"
            out = self.together([lambda r=r: r.take(key, now=tcr.T0) for r in rs])
            won = [i for i, x in out.items() if x["result"] == "taken"]
            self.assertEqual(len(won), 1, out)
            self.assertTrue(all(x["result"] in ("held", "lost") for i, x in out.items() if i not in won), out)
            self.assertEqual([r.release(key)["result"] for i, r in enumerate(rs) if i not in won], ["held"] * (SESSIONS - 1),
                             "only the holder may let go")
            self.assertEqual(rs[won[0]].release(key)["result"], "released")

    def test_different_tasks_taken_at_once_all_land_and_every_clone_sees_them_all(self):
        rs = [self.clone(f"m{i}") for i in range(SESSIONS)]
        out = self.together([lambda i=i, r=r: r.take(f"T-40{i}", now=tcr.T0) for i, r in enumerate(rs)])
        self.assertEqual([x["result"] for x in out.values()], ["taken"] * SESSIONS, out)
        for r in rs:
            self.assertEqual(sorted(x["key"] for x in r.list(now=tcr.T0)), [f"T-40{i}" for i in range(SESSIONS)])


class OneRepo(SampoTestCase):
    """T-3320 and T-3323: sessions on one repo share durable state, not memory: tasks, plans (criteria and steps) and
    decisions are files under the project's state folder, so concurrent sessions never duplicate a task id and a later
    session reads what an earlier one wrote; `sampo sync on` mirrors them into the repo's .sampo, which another clone
    (or machine) imports once it has the commit."""

    def new(self, title, cwd=None, env=None):
        r = self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "it holds :: true", "--step", "do it",
                    "--json", cwd=cwd, env=env)
        return json.loads(r.stdout)["id"]

    def test_sessions_creating_tasks_at_once_never_share_an_id(self):
        ids, gate = [], threading.Barrier(SESSIONS)

        def run(i):
            gate.wait()
            ids.append(self.new(f"parallel task {i}", env={"CLAUDE_CODE_SESSION_ID": f"sess-{i}"}))
        ts = [threading.Thread(target=run, args=(i,)) for i in range(SESSIONS)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(len(ids), SESSIONS)
        self.assertEqual(len(set(ids)), SESSIONS, ids)
        shown = self.fm("task", "show", *sorted(ids), "--json").stdout
        for i in range(SESSIONS):
            self.assertIn(f"parallel task {i}", shown)

    def test_a_later_session_reads_the_plan_and_decision_an_earlier_one_wrote(self):
        tid = self.new("shared work", env={"CLAUDE_CODE_SESSION_ID": "first"})
        self.fm("decide", "use the shared store", "--why", "two sessions must agree", "--task", tid,
                env={"CLAUDE_CODE_SESSION_ID": "first"})
        self.fm("task", "ac", tid, "check", "1", "--evidence", "true", "exit 0", env={"CLAUDE_CODE_SESSION_ID": "first"})
        shown = self.fm("task", "show", tid, "--json", env={"CLAUDE_CODE_SESSION_ID": "second"}).stdout
        self.assertEqual([x["checked"] for x in json.loads(shown)["criteria"]], [True], "the first session's proof status")
        self.assertIn("it holds", shown, "the plan's criteria")
        self.assertIn("do it", shown, "the plan's steps")
        self.assertIn("use the shared store", self.fm("decide", "--list", env={"CLAUDE_CODE_SESSION_ID": "second"}).stdout)

    def test_another_clone_imports_the_mirror_the_first_committed(self):
        tid = self.new("shared work")
        self.fm("decide", "use the shared store", "--why", "two sessions must agree", "--task", tid)
        self.fm("sync", "on")
        mirror = os.path.join(self.repo, ".sampo")
        self.assertTrue(os.path.isdir(os.path.join(mirror, "tasks")), os.listdir(self.repo))
        with open(os.path.join(mirror, "decisions.md"), encoding="utf-8") as f:
            self.assertIn("use the shared store", f.read())
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run([*git, "add", "-f", ".sampo"], cwd=self.repo, check=True)
        subprocess.run([*git, "commit", "-qm", "mirror"], cwd=self.repo, check=True, capture_output=True)
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "clone", "-q", self.repo, other], check=True, capture_output=True)
        env = {"FOREMAN_HOME": os.path.join(self.tmp, "other-home")}
        os.makedirs(env["FOREMAN_HOME"])
        self.fm("init", cwd=other, env=env)
        self.fm("sync", "import", cwd=other, env=env)
        shown = self.fm("task", "show", tid, "--json", cwd=other, env=env).stdout
        self.assertIn("it holds", shown)
        self.assertIn("do it", shown)


class KeeperPaneStates(KeeperRig, HookCase):
    PROMPTS = {
        "idle": ("❯ \n  ? for shortcuts\n", "sent"),
        "idle in a box": ("╭──────╮\n│ >    │\n╰──────╯\n  ? for shortcuts\n", "sent"),
        "typed": ("❯ fix the thing\n  ? for shortcuts\n", "typed"),
        "dialog": ("Allow this edit?\n ❯ 1. Yes\n   2. No\n Esc to cancel\n", "dialog"),
        "busy": ("✻ Thinking… (3s · esc to interrupt)\n❯ \n", "busy"),
        "no prompt": ("$ ls\nfile\n", "not a Claude Code screen"),  # T-5769 review: a shell, not Claude Code
    }

    def test_keeper_each_pane_state_gets_what_it_should(self):
        self.queued()
        for name, (screen, want) in self.PROMPTS.items():
            with self.subTest(name):
                import os
                for f in (self.log, self.state_path()):
                    if os.path.exists(f):
                        os.unlink(f)
                self.show_raw(screen)
                self.snap()
                row = self.keep()["sessions"][0]
                self.assertEqual(row["action"] if want == "sent" else row["why"], want, row)
                self.assertEqual(len(self.keys()), 2 if want == "sent" else 0)

    def test_keeper_thirty_minutes_per_pane_not_per_machine(self):
        self.queued()
        self.snap(sid="a", pane="%7")
        self.snap(sid="b", pane="%8")
        self.assertEqual([r["action"] for r in self.keep()["sessions"]], ["sent", "sent"])
        self.assertEqual(len(self.keys()), 4)
        self.assertEqual([r["action"] for r in self.keep()["sessions"]], ["skipped", "skipped"])
        self.assertEqual(len(self.keys()), 4)

    def test_keeper_a_dry_run_types_nothing_and_records_nothing(self):
        import os
        self.queued()
        self.snap()
        row = self.keep("--dry")["sessions"][0]
        self.assertEqual(row["action"], "would send")
        self.assertEqual(self.keys(), [])
        self.assertFalse(os.path.exists(self.state_path()))


if __name__ == "__main__":
    unittest.main()
