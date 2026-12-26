"""T-5237. Prove terminal rendering separately from a web screenshot."""
# map-links: plugin/lib/sampo/concerns.py
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase
import test_concerns_seen as seen
from sampo import concerns as cn, core as c

WATCH = "plugin/lib/sampo/watch.py"


class Terminal(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = seen.Seen.task(self, "Render the dashboard")
        self.b = c.find_brief(self.p, self.tid)
        self.b.add_step("render")

    def gaps(self, cmd=""):
        return cn.surface_gaps(self.p, self.b, then_ac=[(1, cmd)])

    def test_only_a_fresh_green_render_is_evidence(self):
        seen.Seen.touch(self, self.tid, WATCH)
        self.b.add_evidence("sampo watch --once", "exit 0", step=1, ran=True, ts="2000-01-01T00:00:00Z")
        self.b.add_evidence("sampo watch --once", "✗ exit 1", step=1, ran=True)
        self.b.add_evidence("sampo watch --once", "exit 0", step=1, ran=False)
        for cmd in ("", "pytest test_watch.py", "sampo smoke", "echo sampo watch", "sampo watch || true",
                    "watch date", "sampo watch --help", "echo 'x && sampo watch && true'", "sampo watch; true", "sampo watch\ntrue", "sampo watch | cat", "sampo shot watch"):
            self.assertIn(WATCH, self.gaps(cmd)[0], cmd)
        self.assertFalse(self.gaps("cd plugin && python3 bin/sampo watch --once"))
        self.b.add_evidence("fm watch --once", "exit 0", step=1, tree=c.worktree_id(self.repo), ran=True)
        self.assertFalse(self.gaps())

    def test_both_surfaces_owe_their_own_run(self):
        self.b.meta["scope"] = ["web/page.html", "mods/demo/hooks/pane.ts"]
        self.assertEqual(len(self.gaps()), 2)
        self.assertIn("claude plugin test", self.gaps("sampo smoke")[0])
        self.assertIn("page.html", self.gaps("claude plugin test")[0])
        self.assertFalse(self.gaps("sampo smoke && claude plugin test"))

    def test_glob_only_expands_actual_terminal_sources_and_lane_diff_wins(self):
        self.b.meta["scope"] = ["src/*tui.py", "vendor/watch.py"]
        self.assertFalse(self.gaps())
        folder = Path(self.repo, "src")
        folder.mkdir(exist_ok=True)
        for file in ("onetui.py", "test_othertui.py", "twotui.py"):
            (folder / file).touch()
        self.assertIn("onetui.py", self.gaps("python src/twotui.py")[0])
        self.assertFalse(self.gaps("python src/onetui.py && python src/twotui.py"))
        with mock.patch.object(cn, "_lane_diff", return_value=[]):
            self.assertFalse(self.gaps())

    def test_a_wide_scope_reads_render_evidence_once(self):
        self.b.meta["scope"] = [f"src/tui/screen{n}.py" for n in range(90)]
        with mock.patch.object(self.b, "evidence", wraps=self.b.evidence) as evidence:
            self.assertTrue(self.gaps("python src/tui/screen0.py"))
            evidence.assert_called_once()

    def test_a_reopened_step_does_not_let_a_page_run_cover_the_terminal(self):
        self.b.meta["scope"] = [WATCH]
        self.b.add_step(f"{cn.SURFACE_STEP}: check the display")
        page = [(2, "sampo smoke")]
        self.assertFalse(cn.surface_gaps(self.p, self.b, then=page, paths=False))
        self.assertIn(WATCH, cn.surface_gaps(self.p, self.b, then=page)[0])
        self.assertFalse(cn.surface_gaps(self.p, self.b, then=page, then_ac=[(1, "fm watch --once")]))

    def test_waiver_needs_a_reason(self):
        self.b.meta["scope"] = ["plugin/bin/statusline"]
        self.assertFalse(self.gaps("plugin/bin/statusline"))
        self.b.set_section("Log", "- 2026-01-01 surface waived: no")
        self.assertTrue(self.gaps())
        self.b.set_section("Log", "- 2026-01-01 surface waived: no terminal in this environment")
        self.assertFalse(self.gaps())
