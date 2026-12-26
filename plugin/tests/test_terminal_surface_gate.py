"""T-4322. The CLI's Sampo mod checks prove that pane alone, independent of web page runs."""
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, concerns
import test_concerns_seen as seen


class TerminalGate(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = "mods/sampo-ui/hooks/register.tsx"
        self.tid = seen.Seen.task(self, scope=[self.path])
        self.b = c.find_brief(self.p, self.tid)
        self.b.add_step("Render the hook")

    def test_native_pane_checks_are_scoped_and_screenshots_do_not_cover_tsx(self):
        for cmd in ("sampo smoke", "sampo ui --json", "sampo ui mod-test --help", "true # && sampo ui chat-shot"):
            self.assertIn(self.path, concerns.safe_gaps(self.p, self.b, then=[(1, cmd)])[0])
        for cmd in ("sampo ui mod-test", "python3 plugin/bin/sampo ui chat-shot", "claude plugin test"):
            self.assertFalse(concerns.safe_gaps(self.p, self.b, then_ac=[(1, cmd)]))
        self.b.meta["scope"].append("mods/other/hooks/index.ts")
        self.assertIn("mods/other", concerns.safe_gaps(self.p, self.b, then_ac=[(1, "sampo ui mod-test")])[0])

    def test_real_task_done_names_the_pane_after_only_a_page_run(self):
        self.b.add_evidence("sampo smoke", "exit 0", ran=True, step=1)
        c.save_brief(self.p, self.b)
        r = self.fm("task", "done", self.tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("touches terminal UI", r.stdout + r.stderr)
        self.assertNotEqual(c.find_brief(self.p, self.tid).status, "done")

    def test_cli_launch_and_edit_in_the_same_second(self):
        path = Path(self.repo, "screen_tui.py")
        path.write_text("print('frame one')\n")
        self.b.meta["scope"] = [path.name]
        c.save_brief(self.p, self.b)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "python3 screen_tui.py")
        task = c.find_brief(self.p, self.tid)
        line = task.evidence()[-1]
        stamp = concerns._RUN_AT.search(line)[1]
        self.assertIn("[tree ", line)
        c.log_event(self.p, "touched", task=self.tid, data={"file": str(path)}, ts=stamp)
        self.assertFalse(concerns.safe_gaps(self.p, task))
        path.write_text("print('frame two')\n")
        self.assertIn(path.name, concerns.safe_gaps(self.p, task)[0])
        path.rename(path.with_name("new_tui.py"))
        self.assertIn(path.name, concerns.safe_gaps(self.p, task)[0])

    def test_unknown_same_second_is_not_fresh_but_newer_evidence_is_cheap(self):
        self.b.add_evidence("claude plugin test", "exit 0", step=1, ran=True, ts="2026-01-01T00:00:00Z")
        c.log_event(self.p, "touched", task=self.tid, data={"file": str(Path(self.repo, self.path))},
                    ts="2026-01-01T00:00:00Z")
        with mock.patch.object(c, "worktree_tree") as tree:
            self.assertTrue(concerns.safe_gaps(self.p, self.b))
            self.b.add_evidence("claude plugin test", "exit 0", step=1, ran=True, ts="2026-01-01T00:00:01Z")
            self.assertFalse(concerns.safe_gaps(self.p, self.b))
            tree.assert_not_called()
