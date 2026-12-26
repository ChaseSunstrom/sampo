"""T-5268. Exercise the real terminal renderer over a fixed project, without a process or a live collector."""
import copy
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import panelcells, panelfeed, smithboard, smithtui as tui
import test_code_tui as sample


class TerminalFeed(unittest.TestCase):
    def test_every_panel_uses_the_feed_including_the_run_and_no_local_painter(self):
        source = copy.deepcopy(sample.Board.SNAP)
        source["board"]["layout"] = dict(order=["guard", "loop", "cpu"], panels={"train": {"hidden": True}})
        app = sample.Board().app(snap=source)
        before = copy.deepcopy(source)
        with mock.patch.object(tui, "_board_layout", side_effect=AssertionError("no file reads for grid layout")), \
                mock.patch.object(panelfeed, "spec", wraps=panelfeed.spec) as project, \
                mock.patch.object(panelcells, "grid", wraps=panelcells.grid) as draw:
            for w, h in ((200, 60), (120, 40), (80, 24)):
                cv = tui.render(app.state, w, h, app.cfg, app, t=1)
                self.assertEqual(len(cv.cells), h)
                self.assertTrue(all(len(row) == w for row in cv.cells))
                self.assertTrue(all(tui.width(line) <= w for line in cv.text().splitlines()))
                self.assertEqual(app.order[:3], ["guard", "loop", "cpu"])
                self.assertNotIn("train", app.order)
                self.assertNotIn("Panel unavailable", cv.text())
            project.assert_called_once()
            self.assertEqual(project.call_args.args[0]["board"]["loop"]["id"], "T-0042")
            self.assertEqual(len(app.order), len(panelfeed.PARTS) - 1)
            self.assertGreaterEqual(draw.call_count, 9)
            self.assertTrue(all(call.kwargs["body_only"] for call in draw.call_args_list))
        self.assertEqual(source, before)
        self.assertFalse([key for key in vars(smithboard) if key.startswith(("m_", "p_"))])

    def test_live_advances_at_kit_intervals_and_still_stops(self):
        app = sample.Board().app(snap=sample.Board.SNAP)
        app.state.status = "running"
        with mock.patch.object(panelcells, "grid", wraps=panelcells.grid) as draw:
            def capture(t):
                draw.reset_mock()
                tui.render(app.state, 80, 24, app.cfg, app, t=t)
                return [call.args[2] for call in draw.call_args_list]

            self.assertEqual(capture(0), [0])
            self.assertEqual(capture(.5), [])
            self.assertEqual(capture(4), [1 / 3])
            app.cfg = dict(app.cfg, motion="off")
            self.assertEqual(capture(8), [0])
            self.assertEqual(capture(12), [])
            app.state.status = "closed"
            app.cfg = dict(app.cfg, motion="full")
            self.assertEqual(capture(16), [0])
            self.assertEqual(capture(20), [])

    def test_spans_use_the_mod_grid_rules_and_count_panels_above_and_below(self):
        for fields in (dict(panels={"cpu": {"span": 2}}), dict(span={"cpu": 2})):
            layout = dict(order=["cpu", "loop", "guard"], **fields)
            app = sample.Board().app(snap={"board": {"layout": layout}})
            with mock.patch.object(smithboard, "panel", wraps=smithboard.panel) as render:
                cv = tui.render(app.state, 200, 24, app.cfg, app, t=1)
                self.assertEqual([(c.args[0], c.args[3]) for c in render.call_args_list],
                                 [("cpu", 133), ("loop", 66)])
                self.assertIn("13 more", cv.text())
                render.reset_mock()
                cv = tui.render(app.state, 120, 24, app.cfg, app, t=2)
                self.assertEqual(render.call_count, 1)
                self.assertEqual(render.call_args.args[3], 120)
                self.assertIn("14 more", cv.text())
                app.scroll = 1
                cv = tui.render(app.state, 120, 24, app.cfg, app, t=3)
                self.assertIn("1 above", cv.text())
                self.assertIn("12 more", cv.text())

    def test_no_visible_panels_does_not_restore_hidden_ones(self):
        app = sample.Board().app(snap={"board": {"layout": {"hidden": list(panelfeed.PARTS)}}})
        with mock.patch.object(panelcells, "grid") as draw:
            cv = tui.render(app.state, 120, 40, app.cfg, app, t=1)
            draw.assert_not_called()
        self.assertIn("All Board panels hidden", cv.text())
