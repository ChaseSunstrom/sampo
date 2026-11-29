"""T-3818: the real smithboard.Feed on an idle project reads a snapshot each Feed.IDLE seconds, not each frame, and a read
that finds the same snapshot again is no news: no new rev, so no redraw (the idle writes) and no stats walk (the cost)."""
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401: puts the plugin's lib on sys.path before sampo is imported
from sampo import core, live
from sampo import smithboard as B


class _Synchronous:
    """threading.Thread stand-in: the read runs at once, so the test drives the real Feed without real threads."""
    def __init__(self, target=None, daemon=None):
        self.target = target

    def start(self):
        self.target()


class FeedIdle(unittest.TestCase):
    def test_real_feed_idle_cost(self):
        calls = {"board": 0, "stats": 0}

        def board(p):
            calls["board"] += 1
            return [{"name": "idle"}]

        def stats(p):
            calls["stats"] += 1
            return {"cards": 3}

        app = SimpleNamespace(board_feed=None, board=False, board_rev=0, mode="main", running=lambda: False)
        clock = [0.0]
        with mock.patch.object(core, "find_project", return_value=object()), \
                mock.patch.dict(live.COLLECTORS, {"board": board, "stats": stats}, clear=True), \
                mock.patch.object(B.threading, "Thread", _Synchronous), \
                mock.patch.object(B.time, "monotonic", lambda: clock[0]):
            app.board_feed = B.Feed(tempfile.mkdtemp())
            seen = []
            for second in range(0, 30 * 60 + 1, 60):  # a parked board asked for a frame each minute, for 30 minutes
                clock[0] = float(second)
                app.board_feed.want(clock[0], live=False)
                seen.append(B.fresh(app))
        self.assertLessEqual(calls["board"], 1 + 30 * 60 // B.Feed.IDLE, "idle: one read each IDLE seconds")
        self.assertLessEqual(calls["stats"], 1 + 30 * 60 // B.Feed.SLOW, "the stats walk costs one read each SLOW seconds")
        self.assertEqual(seen.count(True), 1, "the same snapshot again is no news: one redraw for the whole idle stretch")
        self.assertEqual(app.board_feed.rev, 1, "no rev bump on a read that finds what was there")
        self.assertFalse(B.fresh(app), "nothing new since: no redraw")
