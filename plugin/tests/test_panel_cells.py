"""T-5150: the panels as cells. panelcells.grid(spec, cols, t) gives each panel as rows of (text, fg, bg) runs (weight in .bold), the
cells panelterm writes as its --term ANSI; frames(spec, cols, n) is one loop of n such grids, the first at phase 0; a
repeat call reads the cache; every registered kind fits its width at 80 and 160 columns."""
import math
import re
import unicodedata
import unittest

from helpers import SampoTestCase  # noqa: F401 (puts the sampo package on the path)

from sampo import panelcells, panelterm, panels

kit = panels.kit()
KINDS = list(kit.KINDS)
THEME = kit.theme("board", "dark")
HEX = re.compile(r"#[0-9A-F]{6}$")


def spec_of(names=None):
    return kit.sample_spec(names=names)


def cell_width(text):
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


class Grid(unittest.TestCase):
    def test_every_kind_fills_its_panel_width_at_80_and_160(self):
        for w in (80, 160):
            _per, pane = panelcells.layout(w)
            for name in KINDS:
                grid = panelcells.grid(spec_of([name]), w, 0.0, theme=THEME)
                self.assertEqual(len(grid), 1, name)
                rows = grid[0]
                self.assertGreater(len(rows), 8, (w, name))
                for n, row in enumerate(rows):
                    width = sum(cell_width(text) for text, _fg, _bg in row)
                    self.assertEqual(width, pane, f"{name} at {w}, row {n}")
                    self.assertLessEqual(width, w)

    def test_the_colours_are_hex_or_none(self):
        for name in KINDS:
            for row in panelcells.grid(spec_of([name]), 80, 0.0, theme=THEME)[0]:
                for run in row:
                    text, fg, bg = run
                    self.assertTrue(text, name)
                    self.assertTrue(fg is None or HEX.match(fg), (name, fg))
                    self.assertRegex(bg, HEX)
                    self.assertIsInstance(run.bold, bool)

    def test_a_run_unpacks_as_three_values(self):
        runs = [run for row in panelcells.grid(spec_of(), 80, 0.0, theme=THEME)[0] for run in row]
        self.assertTrue(runs)
        self.assertTrue(all(len(run) == 3 for run in runs))
        with self.assertRaises(AttributeError):  # the grid is cached and shared: a run cannot be edited
            runs[0].bold = not runs[0].bold

    def test_the_grid_is_tuples_all_the_way_down(self):
        grid = panelcells.grid(spec_of(), 80, 0.0, theme=THEME)
        self.assertIsInstance(grid, tuple)
        self.assertIsInstance(grid[0], tuple)
        self.assertIsInstance(grid[0][0], tuple)
        self.assertIsInstance(grid[0][0][0], tuple)


class Writer(unittest.TestCase):
    def test_term_is_the_grid_written_as_ansi(self):
        # at 80 columns one panel fills the row, so the --term lines are the grid's rows written one by one
        for name in KINDS:
            spec = spec_of([name])
            grid = panelcells.grid(spec, 80, None, theme=THEME, depth=24)  # the static grid: what --term draws (T-7211)
            written = [panelterm.ansi_line(row, 24) for row in grid[0]]
            self.assertEqual(panelterm.draw(spec, THEME, 80, 24).split("\n"), written, name)

    def test_every_colour_depth_writes_from_its_own_grid(self):
        # T-9686: the exact ANSI, not stripped text: a dropped bold or colour in draw's side-by-side path must fail here
        spec = spec_of(["cluster", "funnel"])
        per, pane = panelcells.layout(160)
        for depth in (0, 8, 24):
            grid = panelcells.grid(spec, 160, None, theme=THEME, depth=depth)  # T-7211: the static grid, as --term draws it
            self.assertLessEqual(len(grid), per, "both panels share one row at 160 columns")
            blocks = [[panelterm.ansi_line(row, depth) for row in panel] for panel in grid]
            lines = []
            for r in range(max(len(b) for b in blocks)):
                segs = [b[r] if r < len(b) else " " * pane for b in blocks] + [" " * pane] * (per - len(blocks))
                line = " ".join(segs) + " " * (160 - per * pane - (per - 1))
                lines.append(line + panelterm.RESET if "\x1b" in line and not line.endswith(panelterm.RESET) else line)
            self.assertEqual(panelterm.draw(spec, THEME, 160, depth), "\n".join(lines), depth)

    def test_a_run_is_read_only_and_copies(self):
        import copy
        run = panelterm.Run("a", "#FFFFFF", "#000000", True)
        for op in (lambda: setattr(run, "bold", False), lambda: delattr(run, "bold")):
            with self.assertRaises(AttributeError):
                op()
        again = copy.deepcopy(run)
        self.assertEqual((tuple(again), again.bold), (tuple(run), True))

    def test_a_plain_terminal_writes_no_colour(self):
        for row in panelcells.grid(spec_of(["funnel"]), 80, 0.0, theme=THEME, depth=0)[0]:
            self.assertNotIn("\x1b", panelterm.ansi_line(row, 0))

    def test_a_run_with_no_ink_keeps_the_colour_before_it(self):
        line = panelterm.ansi_line((panelterm.Run("a", "#FF0000", "#000000"), panelterm.Run("b", None, "#000000")), 24)
        self.assertEqual(line.count("\x1b["), 2, line)  # one colour change, then the reset at the end


class Loop(unittest.TestCase):
    def test_a_loop_is_n_grids_and_its_first_is_the_grid_at_zero(self):
        spec = spec_of(["funnel"])
        frames = panelcells.frames(spec, 80, 4, theme=THEME)
        self.assertEqual(len(frames), 4)
        self.assertEqual(frames[0], panelcells.grid(spec, 80, 0, theme=THEME))
        self.assertEqual(frames[2], panelcells.grid(spec, 80, 0.5, theme=THEME))

    def test_last_radar_frame_is_one_tick_before_zero_on_the_kit_clock(self):
        from sampo import panelmotion
        spec = spec_of(["radar"])
        svg = kit.panel_svg(spec["panels"][0], THEME, 1, "t1-")
        self.assertIn('type="rotate"', svg)
        n = 16
        frames = panelcells.frames(spec, 80, n, theme=THEME)
        self.assertNotEqual(frames[0], frames[-1])
        # The radar has two independent rotation periods. Both must wrap in one tick.
        for index in (-1, 0, 1):
            # one loop on, never a phase before 0: ahead of its begin a motion holds its base value (T-13892)
            expected = panelmotion.frame(svg, (index + n) / n, kit.LOOP_S)
            self.assertEqual(panelterm.still(svg, (index % n) / n), expected)
            rows = panelterm.raster_cells(expected, panelcells.layout(80)[1], 24, THEME.panel)
            self.assertEqual(frames[index][0], tuple(panelterm.runs_of(r) for r in rows))
        self.assertEqual(panelterm.still(svg, 1), panelterm.still(svg, 0))

    def test_some_kind_moves_across_the_loop(self):
        moved = [name for name in KINDS
                 if panelcells.grid(spec_of([name]), 80, 0.0, theme=THEME) != panelcells.grid(spec_of([name]), 80, 0.5, theme=THEME)]
        self.assertTrue(moved, "no kind changes between phase 0 and 0.5")

    def test_the_phase_is_a_point_in_the_loop(self):
        for bad in (-0.1, 1.0, 2.0, math.nan, math.inf):
            with self.assertRaises(ValueError, msg=str(bad)):
                panelcells.grid(spec_of(["funnel"]), 80, bad, theme=THEME)

    def test_the_frame_count_is_a_whole_number_in_range(self):
        for bad in (0, -1, 2.5, True, panelcells.MAX_FRAMES + 1):
            with self.assertRaises(ValueError, msg=str(bad)):
                panelcells.frames(spec_of(["funnel"]), 80, bad, theme=THEME)


class Cache(unittest.TestCase):
    def test_the_pane_omits_its_second_chrome_without_poisoning_the_full_render(self):
        spec = spec_of(["funnel"])
        full = panelcells.grid(spec, 80, theme=THEME)
        body = panelcells.grid(spec, 80, theme=THEME, body_only=True)
        self.assertNotEqual(body, full)
        self.assertEqual(panelcells.frames(spec, 80, 2, theme=THEME, body_only=True)[0], body)
        self.assertEqual(panelcells.grid(spec, 80, theme=THEME), full)

    def test_a_second_call_with_the_same_spec_and_width_reads_the_cache(self):
        spec = spec_of(["funnel"])
        first = panelcells.grid(spec, 97, 0.0, theme=THEME)
        before = panelcells.cache_stats()
        second = panelcells.grid(spec, 97, 0.0, theme=THEME)
        after = panelcells.cache_stats()
        self.assertEqual(after["hits"], before["hits"] + 1)
        self.assertEqual(after["misses"], before["misses"])
        self.assertEqual(first, second)

    def test_a_new_width_or_phase_is_a_new_grid(self):
        spec = spec_of(["funnel"])
        before = panelcells.cache_stats()
        panelcells.grid(spec, 101, 0.0, theme=THEME)
        panelcells.grid(spec, 101, 0.25, theme=THEME)
        self.assertEqual(panelcells.cache_stats()["misses"], before["misses"] + 2)

    def test_equal_themes_share_a_grid_and_another_scheme_does_not(self):
        # the key is the theme's values, not its object: a freed theme's address can be reused by a different one
        spec = spec_of(["funnel"])
        first, second = kit.theme("board", "dark"), kit.theme("board", "dark")  # both alive: two addresses
        panelcells.grid(spec, 88, 0.0, theme=first)
        before = panelcells.cache_stats()
        panelcells.grid(spec, 88, 0.0, theme=second)
        self.assertEqual(panelcells.cache_stats()["hits"], before["hits"] + 1)
        light = kit.theme("board", "light")
        self.assertNotEqual(panelcells.grid(spec, 88, 0.0, theme=light), panelcells.grid(spec, 88, 0.0, theme=THEME))


class Layout(unittest.TestCase):
    def test_one_panel_per_79_columns_side_by_side_past_that(self):
        self.assertEqual(panelcells.layout(80), (1, 80))
        self.assertEqual(panelcells.layout(160), (2, 79))
        self.assertEqual(panelcells.layout(5), (1, 20))  # clamped to what reads


if __name__ == "__main__":
    unittest.main()
