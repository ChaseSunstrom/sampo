"""T-4322. No close credit from a help screen, masked error, or an unproved result."""
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, concerns
import test_concerns_seen as seen


class PageGate(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = seen.Seen.task(self, scope=["site/build.py"])
        self.b = c.find_brief(self.p, self.tid)
        self.b.add_step("Render the site")

    def test_only_green_runs_on_unchanged_files(self):
        for result in ("skipped", "exit 1", "exit 0 · files changed during the run", "exit 0 · collected 0 items"):
            self.b.add_evidence("sampo smoke", result, ran=True, step=1)
            self.assertTrue(concerns.safe_gaps(self.p, self.b), result)
        self.b.add_evidence("sampo smoke", "exit 0", ran=True, ac=1)
        self.assertFalse(concerns.safe_gaps(self.p, self.b))

    def test_masked_or_quoted_runs_and_help_cannot_supply_page_proof(self):
        for cmd in ("sampo smoke; true", "curl -f localhost | cat", "echo 'x && sampo smoke && y'",
                    "sampo shot --help", "sampo shot --version", "true # && sampo smoke"):
            self.assertTrue(concerns.safe_gaps(self.p, self.b, then=[(1, cmd)]), cmd)
        self.assertFalse(concerns.safe_gaps(self.p, self.b, then=[(1, "cd site && sampo smoke")]))

    def test_tied_tree_compares_rendered_files_not_unrelated_churn(self):
        page = Path(self.repo, "site/build.py")
        page.parent.mkdir()
        page.write_text("print('site')\n")
        stamp = "2026-01-01T00:00:00Z"
        c.log_event(self.p, "touched", task=self.tid, data={"file": str(page)}, ts=stamp)
        tree = c.worktree_id(self.repo)
        self.b.add_evidence("sampo smoke", "exit 0", step=1, ran=True, tree=tree, ts=stamp)
        Path(self.repo, "unrelated.txt").write_text("movement")
        self.assertFalse(concerns.safe_gaps(self.p, self.b))
        page.unlink()
        self.assertIn("site/build.py", concerns.safe_gaps(self.p, self.b)[0])
        with mock.patch.object(c, "worktree_tree", return_value=None):
            self.assertTrue(concerns.safe_gaps(self.p, self.b))

    def test_reopened_step_needs_a_render_since_the_page_change(self):
        self.b.add_step(f"{concerns.SURFACE_STEP}: see the page")
        self.b.add_evidence("sampo smoke", "exit 0", step=2, ran=True, ts="2026-01-01T00:00:00Z")
        c.log_event(self.p, "touched", task=self.tid, data={"file": str(Path(self.repo, "site/build.py"))},
                    ts="2026-01-01T00:00:01Z")
        self.assertIn("reported again", concerns.safe_gaps(self.p, self.b)[0])
        self.assertFalse(concerns.safe_gaps(self.p, self.b, then=[(2, "sampo smoke")]))

    def test_broad_scope_resolves_real_renderers_and_project_surface_globs_once(self):
        c.update_meta(self.p, surface_paths=["templates/**/*.j2"], surface_commands=["make preview"])
        self.b.meta["scope"] = ["plugin/**", "templates/**", "empty/**"]
        sources = ("plugin/lib/sampo/live.py", "plugin/web/reports/app.js", "templates/deep/index.j2")
        for rel in (*sources, "plugin/lib/sampo/core.py", "templates/test_ignore.j2", "templates/other.txt"):
            f = Path(self.repo, rel)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("fixture")
        with mock.patch.object(c, "_git", wraps=c._git) as git:
            self.assertCountEqual(concerns.user_facing(self.p, self.b), sources)
            self.assertEqual(sum("ls-files" in call.args for call in git.call_args_list), 1)
        self.assertTrue(concerns.safe_gaps(self.p, self.b))
        self.assertFalse(concerns.safe_gaps(self.p, self.b, then_ac=[(1, "make preview")]))
        with mock.patch.object(concerns, "_lane_diff", return_value=["plugin/lib/sampo/core.py"]):
            self.assertFalse(concerns.safe_gaps(self.p, self.b))
