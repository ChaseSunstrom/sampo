"""T-14205: the station map as a picture in the user's terminal. Direct placement (an absolute cursor, then a=T with C=1)
under tmux's DCS passthrough, the terminal gate, the sanitised labels, the Pillow render and the braille fallback."""
import base64
import io
import os
import re
import unittest
from unittest import mock

from helpers import LIB  # noqa: F401 (puts plugin/lib on sys.path)
from sampo import picture


def _view(n=4):
    lanes = [{"id": "T-14455", "title": "Recurrence batch 5", "steps_done": 2, "steps_total": 5, "state": "building"}]
    return {
        "active": None,
        "lanes": {"building": lanes},
        "queue_total": 683,
        "inbox_total": 808,
        "inbox_yours": 72,
        "blocked_total": 65,
        "train": {"running": True, "landed": ["T-14270", "T-12933"]},
        "cpu": {"goal": 10.0, "now": 85.4, "cores": 16},
        "loop": {"on": True, "round": 30},
        "budget": {"today_usd": 37.2, "caps": {"day": 100.0}},
    }


class Place(unittest.TestCase):
    def test_place_is_direct_and_absolute(self):
        png = b"\x89PNG-test"
        seq = picture.place(png, 3, 5, 7, 10, 4, tmux=False)
        self.assertTrue(seq.startswith("\x1b7\x1b[5;7H\x1b_Ga=T,f=100,i=3,p=1,q=2,C=1,c=10,r=4,m=0;"), seq[:80])
        self.assertTrue(seq.endswith("\x1b\\\x1b8"), seq[-20:])
        body = re.search(r";([A-Za-z0-9+/=]*)\x1b\\", seq).group(1)
        self.assertEqual(base64.b64decode(body), png)

    def test_chunks_are_at_most_4096_and_rejoin(self):
        png = bytes(range(256)) * 200  # 51200 bytes: several chunks
        seq = picture.place(png, 1, 1, 1, 2, 2, tmux=False)
        chunks = [c for c in seq.split("\x1b_G")[1:]]
        self.assertGreater(len(chunks), 1)
        payloads, flags = [], []
        for c in chunks:
            head, data = c.split(";", 1)
            data = data.split("\x1b\\")[0]
            flags.append(head.rsplit("m=", 1)[1] if "m=" in head else None)
            payloads.append(data)
        self.assertTrue(all(len(p) <= 4096 for p in payloads))
        self.assertEqual(flags[-1], "0")
        self.assertTrue(all(f == "1" for f in flags[:-1]))
        self.assertEqual(base64.b64decode("".join(payloads)), png)

    def test_tmux_wrap_doubles_every_escape(self):
        plain = picture.place(b"abc", 2, 3, 4, 5, 6, tmux=False)
        wrapped = picture.place(b"abc", 2, 3, 4, 5, 6, tmux=True)
        self.assertTrue(wrapped.startswith("\x1bPtmux;"))
        self.assertTrue(wrapped.endswith("\x1b\\"))
        inner = wrapped[len("\x1bPtmux;"):-len("\x1b\\")]
        self.assertEqual(inner, plain.replace("\x1b", "\x1b\x1b"))
        self.assertEqual(inner.replace("\x1b\x1b", "\x1b"), plain)

    def test_ids_and_sizes_are_integers_only(self):
        with self.assertRaises(ValueError):
            picture.place(b"x", "3;evil", 1, 1, 1, 1, tmux=False)
        with self.assertRaises(ValueError):
            picture.place(b"x", 3, 1.5, 1, 1, 1, tmux=False)

    def test_delete_is_the_image_id_only(self):
        self.assertEqual(picture.delete(9, tmux=False), "\x1b_Ga=d,d=i,i=9,q=2\x1b\\")
        self.assertTrue(picture.delete(9, tmux=True).startswith("\x1bPtmux;"))


class Gate(unittest.TestCase):
    def test_gate_table(self):
        cases = [
            ({}, False, "braille"),
            ({"TERM": "xterm-256color"}, False, "braille"),
            ({"KONSOLE_VERSION": "260803"}, False, "kitty"),
            ({"KITTY_WINDOW_ID": "1"}, False, "kitty"),
            ({"TERM": "xterm-kitty"}, False, "kitty"),
            ({"TERM_PROGRAM": "ghostty"}, False, "kitty"),
            ({"TMUX": "/tmp/tmux-1000/default,1,0", "TERM_PROGRAM": "tmux"}, False, "braille"),
            ({"TMUX": "/tmp/tmux-1000/default,1,0", "TERM_PROGRAM": "tmux"}, True, "kitty-tmux"),
            ({"TMUX": "/tmp/tmux-1000/default,1,0", "TERM_PROGRAM": "tmux", "TERM": "xterm-kitty"}, False, "braille"),
        ]
        for env, passthrough, want in cases:
            with self.subTest(env=env, passthrough=passthrough):
                self.assertEqual(picture.mode(env, passthrough), want)

    def test_force_flag_wins_over_the_gate(self):
        self.assertEqual(picture.mode({}, False, force="kitty"), "kitty")
        self.assertEqual(picture.mode({"KONSOLE_VERSION": "1"}, False, force="braille"), "braille")


class Sanitise(unittest.TestCase):
    def test_labels_carry_no_control_or_escape(self):
        s = picture.clean("ok\x1b]52;c;ZWNobw==\x07 bad\x1b_Gx\x1b\\ tail\x00\x7f\n")
        self.assertNotRegex(s, "[\x00-\x1f\x7f-\x9f]")
        self.assertIn("ok", s)
        self.assertIn("tail", s)

    def test_view_text_reaches_the_picture_only_clean(self):
        v = _view()
        v["lanes"]["building"][0]["title"] = "evil \x1b_Gf=32;AAAA\x1b\\ title"
        st = picture.stations(v)
        for item in st:
            self.assertNotRegex(item["name"] + item["head"], "[\x00-\x1f\x7f-\x9f]")


class Render(unittest.TestCase):
    def test_png_size_is_cells_times_cell_pixels(self):
        from PIL import Image
        png = picture.station_map_png(40, 12, _view(), 0.4, cell=(9, 18))
        im = Image.open(io.BytesIO(png))
        self.assertEqual(im.size, (360, 216))

    def test_picture_is_anti_aliased_not_two_level(self):
        from PIL import Image
        png = picture.station_map_png(60, 20, _view(), 0.0, cell=(9, 18))
        im = Image.open(io.BytesIO(png)).convert("RGB")
        colours = len(im.getcolors(maxcolors=1 << 20))
        self.assertGreater(colours, 200)  # a plain two-colour cell map would have a handful

    def test_braille_fallback_is_cells(self):
        lines = picture.braille_map(40, 12, _view(), 0.4)
        self.assertEqual(len(lines), 12)
        for line in lines:
            self.assertEqual(len(line), 40)
        self.assertTrue(any(ch not in " " for line in lines for ch in line))
        self.assertTrue(all(ch == " " or 0x2800 <= ord(ch) <= 0x28FF for line in lines for ch in line))


class Geometry(unittest.TestCase):
    def test_pane_origin_counts_the_status_line(self):
        # pane at top 0, left 0; status at the bottom: row 1, column 1 (1-based)
        self.assertEqual(picture.origin(0, 0, status_top=False, status_on=True), (1, 1))
        # status on top: the window starts one row down
        self.assertEqual(picture.origin(3, 10, status_top=True, status_on=True), (5, 11))
        self.assertEqual(picture.origin(3, 10, status_top=True, status_on=False), (4, 11))


class Passthrough(unittest.TestCase):
    def _query(self, window, server):
        def q(*args):
            return window if "-t" in args else server
        return q

    def test_window_setting_wins_then_the_server_applies(self):
        self.assertTrue(picture.passthrough_on("%1", self._query("on", "off")))
        self.assertFalse(picture.passthrough_on("%1", self._query("off", "on")))
        self.assertTrue(picture.passthrough_on("%1", self._query("", "on")))  # unset on the window
        self.assertFalse(picture.passthrough_on("%1", self._query("", "")))
        self.assertTrue(picture.passthrough_on("", self._query("", "all")))  # no pane: the server's value

    def test_the_picture_needs_the_room_its_labels_need(self):
        self.assertTrue(picture.use_picture("kitty-tmux", 110, 36))
        self.assertFalse(picture.use_picture("kitty-tmux", 69, 36))
        self.assertFalse(picture.use_picture("kitty-tmux", 110, 23))
        self.assertFalse(picture.use_picture("braille", 110, 36))


class Review(unittest.TestCase):
    def test_each_pane_has_its_own_picture_id(self):
        self.assertNotEqual(picture.image_id("%1"), picture.image_id("%2"))
        self.assertNotEqual(picture.image_id("%5"), picture.image_id("%69"))  # no modulo: no collision
        self.assertEqual(picture._hook_name("%3"), "after-select-window[1503]")  # a user's hook is never the same slot
        self.assertEqual(picture.image_id("%1"), picture.IMAGE_BASE + 1)
        self.assertEqual(picture.image_id(""), picture.IMAGE_BASE)

    def test_hook_quotes_a_path_with_spaces_and_quotes(self):
        line = picture._hook_command("$1", "%3")
        self.assertIn("--id 1404", line)  # the pane's own picture id
        self.assertTrue(line.startswith('run-shell "'))
        self.assertIn("--clear", line)
        self.assertIn("'$1'", line)  # the session id is one shell word, not expanded

    def test_focus_title_uses_the_spare_width_above_the_stations_before_eliding(self):
        title = "PLAN AWAITING ITS FIRST REVIEW"
        longer = title + " WITH THE ACCEPTANCE RESULTS FROM THE FIRST BATCH AND FOLLOW-UP TASKS"
        for cols, rows in ((70, 24), (110, 36), (172, 78), (180, 24)):
            w, h = (n * cell * picture.SUPER for n, cell in zip((cols, rows), picture.CELL))
            for word in (title, longer):
                with self.subTest(cols=cols, rows=rows, word=word):
                    view = {"active": {"id": "T-0009", "title": word}}
                    draw = mock.Mock()
                    picture._scene(draw, w, h, view, 0, True, picture.SUPER)
                    labels = draw.text.call_args_list
                    self.assertEqual(labels[0].args[1], "T-0009")
                    top = [call for call in labels if call.args[0][1] < h * 0.12]
                    self.assertEqual(" ".join(call.args[1] for call in top), word)
                    self.assertLessEqual(len(top), 2)
                    bottom = 0
                    for call in top:
                        (x, y), line = call.args
                        font = call.kwargs["font"]
                        left, up, right, down = font.getbbox(line, anchor=call.kwargs["anchor"])
                        self.assertGreaterEqual(x + left, 0)
                        self.assertLessEqual(x + right, w)
                        self.assertGreaterEqual(y + up, bottom)
                        bottom = y + down
                        self.assertLess(bottom, h * 0.12)
                    shown = {call.args[1] for call in labels}
                    self.assertTrue(all(station["name"] in shown for station in picture.stations(view)))

    def test_short_title_stays_in_the_ring_and_one_long_word_is_bounded(self):
        for title in ("BUILD", "W" * 500):
            draw = mock.Mock()
            picture._scene(draw, 1260, 864, {"active": {"title": title}}, 0, True, 2)
            calls = draw.text.call_args_list
            if title == "BUILD":
                self.assertEqual(calls[1].args[1], title)
                self.assertGreater(calls[1].args[0][1], 432)
            else:
                first, last = [call for call in calls if call.args[0][1] < 0.12 * 864]
                self.assertFalse(first.args[1].endswith("…"))
                self.assertTrue(last.args[1].endswith("…"))
                for call in (first, last):
                    self.assertLessEqual(call.kwargs["font"].getlength(call.args[1]), 1244)

    def test_fit_keeps_the_longest_prefix_that_fits(self):
        class Font:
            def getlength(self, s):
                return len(s) * 10
        self.assertEqual(picture._fit("abcdefgh", 50, Font()), "abcd…")
        self.assertEqual(picture._fit("ab", 50, Font()), "ab")
        self.assertEqual(picture._fit("abcdef", 5, Font()), "")

    def test_a_null_train_in_the_view_does_not_break_the_stations(self):
        v = _view()
        v["train"] = None
        self.assertEqual(len(picture.stations(v)), 8)
        self.assertIn("id", picture.core(v))


class Operator(unittest.TestCase):
    def test_forced_kitty_inside_tmux_is_wrapped(self):
        self.assertEqual(picture.mode({"TMUX": "/tmp/x,1,0"}, False, force="kitty"), "kitty-tmux")
        self.assertEqual(picture.mode({}, False, force="kitty"), "kitty")

    def test_a_missing_view_is_an_exit_not_a_traceback(self):
        import argparse
        a = argparse.Namespace(view="/nonexistent/picture-view.json", picture="auto", fps=5.0, once=True)
        self.assertEqual(picture.cmd_picture(a), 2)

    def test_owner_gone_only_when_the_process_is_gone(self):
        self.assertFalse(picture._owner_gone(os.getpid()))
        self.assertTrue(picture._owner_gone(4194301))  # above any pid in use on this machine


class LivePane(unittest.TestCase):
    """A simulated clock, tty and tmux server. No terminal input, output or hooks leave the fixture."""

    VISIBLE = "0 0 80 24 1"

    def play(self, geometry, view=None, cost=0.0):
        from types import SimpleNamespace
        now, self.frames, self.reads = 100.0, [], []
        callbacks = {}
        def sleep(delay):
            nonlocal now
            now += delay
            if now >= 103.999 or len(self.frames) >= 40:
                callbacks[picture.signal.SIGINT]()
        def query(*args):
            if args[-1] == "#{session_id}":
                return "$1"
            if args[0] != "display":
                return "on"
            self.reads.append(now)
            return geometry[min(len(self.reads), len(geometry)) - 1]
        def png(*args):
            nonlocal now
            self.frames.append(now)
            now += cost
            return b"frame"
        clock = SimpleNamespace(monotonic=lambda: now, sleep=sleep)
        args = SimpleNamespace(view=__file__, once=False, picture="kitty", fps=5)
        with mock.patch.dict(os.environ, {"TMUX": "fixture", "TMUX_PANE": "%12"}, clear=True), \
                mock.patch.object(picture, "time", clock), mock.patch.object(picture, "_tmux", query), \
                mock.patch.object(picture, "_hook") as hook, mock.patch.object(picture, "clear_clients"), \
                mock.patch.object(picture, "_load", return_value=_view() if view is None else view), \
                mock.patch.object(picture, "station_map_png", png), mock.patch.object(picture.sys, "stdout", io.StringIO()), \
                mock.patch.object(picture.sys, "stderr", io.StringIO()), mock.patch.object(picture, "_cell_px", return_value=picture.CELL), \
                mock.patch.object(picture.signal, "signal", callbacks.__setitem__):
            rc = picture.cmd_picture(args)
        self.assertEqual(hook.call_args_list, [mock.call("$1", "%12", True), mock.call("$1", "%12", False)])
        return rc

    def test_only_a_visible_working_pane_needs_repeated_frames(self):
        backlog = {"queue_total": 683, "inbox_yours": 72, "blocked_total": 65, "loop": {"on": True},
                   "cpu": {"now": 90, "goal": 10}}
        self.assertEqual(self.play([self.VISIBLE], view=backlog), 0)
        self.assertEqual(len(self.frames), 1)
        self.assertEqual(self.play([self.VISIBLE, "0 0 80 24 0", self.VISIBLE], view=backlog), 0)
        self.assertEqual(len(self.frames), 2, "returning to an idle window needs one new frame")
        for view in (_view(), {"train": {"running": True}}):
            self.assertEqual(self.play([self.VISIBLE], view=view), 0)
            self.assertEqual(len(self.frames), 20)

    def test_expensive_frames_back_off_without_stopping_active_work(self):
        self.assertEqual(self.play([self.VISIBLE], cost=0.05), 0)
        self.assertGreaterEqual(len(self.frames), 4)
        self.assertLessEqual(len(self.frames), 8)

    def test_losing_a_pane_stops_drawing_at_once_then_ends_after_three_misses(self):
        self.assertNotEqual(self.play([self.VISIBLE, ""]), 0)
        self.assertEqual(len(self.reads), 4)
        self.assertLess(self.frames[-1], self.reads[1])

    def test_a_temporary_loss_discards_old_geometry_then_recovers(self):
        self.assertEqual(self.play([self.VISIBLE, "", "malformed", self.VISIBLE]), 0)
        self.assertGreaterEqual(self.frames[-1], self.reads[3])
        self.assertFalse(any(self.reads[1] <= t < self.reads[3] for t in self.frames))


class ClearClients(unittest.TestCase):
    def test_every_client_tty_gets_the_delete(self):
        import tempfile
        import unittest.mock
        d = tempfile.mkdtemp(prefix="picture-clear-")
        tty_a, tty_b = os.path.join(d, "a"), os.path.join(d, "b")
        for p in (tty_a, tty_b):
            open(p, "w").close()
        with unittest.mock.patch.object(picture, "_tmux", return_value=f"{tty_a}\n{tty_b}\n"):
            picture.clear_clients("$1", 1404)
        want = picture.delete(1404, tmux=False)
        for p in (tty_a, tty_b):
            with open(p, encoding="utf-8") as f:
                self.assertEqual(f.read(), want)


if __name__ == "__main__":
    unittest.main()
