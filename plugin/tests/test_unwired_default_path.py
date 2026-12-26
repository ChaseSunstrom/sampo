"""T-6731 #15. A reachable command and a render of its surface are two distinct obligations."""
# map-links: plugin/lib/sampo/wired.py plugin/lib/sampo/concerns.py plugin/lib/sampo/cli.py
import os

from test_close_one_view import Base, MASTER
from test_wired import build
from sampo import core as c, concerns, wired


class Dashboard(Base):
    def test_scheduling_the_new_command_does_not_prove_the_dashboard_rendered(self):
        plugin = os.path.join(self.repo, "plugin")
        build(plugin, {
            "lib/sampo/cli.py": "def main():\n    add('watch', lazy('sampo.watch', 'cmd_watch'))\n",
            "lib/sampo/watch.py": "def cmd_watch(): return draw()\ndef draw(): return 'ready'\n",
            "lib/sampo/night.py": "def jobs(p): return []\n"})
        self.put({"MASTER.md": MASTER.replace("## 4.", "| \x60plugin/lib/\x60 | code |\n## 4.")})
        self.git("add", "-A")
        self.git("commit", "-qm", "dashboard")
        rows, skipped = wired.scan_full(plugin)
        self.assertFalse(skipped)
        self.assertTrue({"watch", "draw"} <= {r["name"] for r in rows})
        path = "plugin/lib/sampo/watch.py"
        tid, _ = self.task(path)
        self.put({"plugin/lib/sampo/night.py": "def jobs(p): return [('view', ['watch', '--once'], 0)]\n"})
        rows, skipped = wired.scan_full(plugin)
        self.assertFalse(skipped)
        self.assertFalse({"watch", "draw"} & {r["name"] for r in rows})
        c.log_event(self.p, "touched", task=tid, data={"file": os.path.join(self.repo, path)})
        for args in (("done", tid), ("finish", tid, "--dry", "--audit", "self", "--run", "true")):
            result = self.fm("task", *args, check=False)
            self.assertIn("sampo watch --once", result.stdout + result.stderr)
        self.assertFalse(c.ledger_events(self.p, ("run", "task_done")))
        task = self.brief(tid)
        task.add_evidence("sampo watch --once", "exit 0", step=1, tree=c.worktree_id(self.repo), ran=True)
        self.assertFalse(concerns.surface_gaps(self.p, task))
