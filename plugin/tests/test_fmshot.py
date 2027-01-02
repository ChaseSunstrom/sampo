"""T-1636: fm shot captures a page in a headless browser it finds (never installs): a viewport shot, frames in real
time and, for a page that moves, a poster frame (the one with the most painted pixels); with no browser it exits 0
and says why. Capture drives fm shot's own DevTools-pipe code against a stub browser, Unruly against stubs that
flood, hang, die or never start; InABrowser uses a real one."""
# map-links: plugin/lib/sampo/shot.py
import argparse
import base64
import contextlib
import io
import json
import os
import stat
import sys
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase, busy_factor, headless_chrome

from sampo import img
from sampo import shot as sshot

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib")
# A stand-in for Chromium's --remote-debugging-pipe: NUL-separated JSON on fds 3 (in) and 4 (out). Each screenshot is
# an 8x8 white PNG with the next count from STUB_PAINT painted black (the first is the viewport shot); every call is
# logged to STUB_LOG; fm shot's document.fonts check gets STUB_FONTS (JSON, default []). STUB_MODE: flood (endless events once navigated), hang (screenshots never answered), die (exits
# at the first screenshot), nostart (says why on stderr and exits).
STUB = f"""#!{sys.executable}
import base64, json, os, sys, time
sys.path.insert(0, {LIB!r})
from sampo import img
mode = os.environ.get("STUB_MODE", "")
if mode == "nostart":
    sys.stderr.write("chrome: error while loading shared libraries: libnss3.so: cannot open shared object file\\n")
    sys.exit(127)
log = open(os.environ["STUB_LOG"], "a")
log.write(json.dumps({{"argv": sys.argv[1:]}}) + "\\n")
paint = [int(x) for x in os.environ.get("STUB_PAINT", "0").split(",")]
shots, buf, k = 0, b"", 0
def send(msg):
    os.write(4, json.dumps(msg).encode() + b"\\0")
while True:
    chunk = os.read(3, 65536)
    if not chunk:
        break
    buf += chunk
    while b"\\0" in buf:
        line, buf = buf.split(b"\\0", 1)
        msg = json.loads(line)
        log.write(json.dumps({{"method": msg["method"], "params": msg.get("params", {{}})}}) + "\\n")
        log.flush()
        res = {{}}
        if msg["method"] == "Target.createTarget":
            res = {{"targetId": "t1"}}
        elif msg["method"] == "Target.attachToTarget":
            res = {{"sessionId": "s1"}}
        elif msg["method"] == "Page.captureScreenshot":
            if mode == "hang":
                time.sleep(3600)
            if mode == "die":
                os._exit(0)
            n = paint[min(shots, len(paint) - 1)]
            shots += 1
            px = bytearray(b"\\xff" * 256)
            for i in range(n):
                px[i * 4:i * 4 + 3] = b"\\0\\0\\0"
            res = {{"data": base64.b64encode(img.encode(8, 8, bytes(px))).decode()}}
        elif msg["method"] == "Runtime.evaluate" and "document.fonts" in msg["params"].get("expression", ""):
            res = {{"result": {{"type": "object", "value": json.loads(os.environ.get("STUB_FONTS", "[]"))}}}}
        send({{"id": msg["id"], "result": res}})
        if msg["method"] == "Page.navigate":
            while mode == "flood":
                k += 1
                send({{"method": f"Flood.e{{k}}", "sessionId": "s1", "params": {{"pad": "x" * 100}}}})
            send({{"method": "Page.loadEventFired", "sessionId": "s1", "params": {{}}}})
"""


class StubCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.page = os.path.join(self.repo, "page.html")
        with open(self.page, "w") as f:
            f.write("<p>hi</p>")
        self.log = os.path.join(self.tmp, "stub.jsonl")
        self.stub = os.path.join(self.tmp, "chrome")
        with open(self.stub, "w") as f:
            f.write(STUB)
        os.chmod(self.stub, stat.S_IRWXU)

    def shot(self, *args, paint="0", fonts="[]", check=True):
        env = {"FOREMAN_CHROME": self.stub, "STUB_LOG": self.log, "STUB_PAINT": paint, "STUB_FONTS": fonts}
        return self.fm("shot", *args, "--no-layout", env=env, check=check)  # what is counted here is the shots' own calls

    def calls(self):
        with open(self.log) as f:
            return [json.loads(x) for x in f]


class Capture(StubCase):
    def test_with_no_browser_it_exits_0_naming_why(self):
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        env = {"FOREMAN_CHROME": "", "PATH": empty, "HOME": empty, "PLAYWRIGHT_BROWSERS_PATH": empty}
        r = self.fm("shot", self.page, env=env)
        self.assertEqual(r.returncode, 0)
        self.assertIn("no browser", r.stdout)
        self.assertIn("FOREMAN_CHROME", r.stdout)  # how to point it at one
        self.assertIn("installs nothing", r.stdout)
        self.assertFalse(os.path.exists(self.log))
        r = self.fm("shot", self.page, env=dict(env, FOREMAN_CHROME=self.page))  # set, but no program
        self.assertEqual(r.returncode, 0)
        self.assertIn("isn't an executable file", r.stdout)

    def test_playwright_browsers_path_is_honoured(self):
        build = os.path.join(self.tmp, "pw", "chromium_headless_shell-1300", "chrome-headless-shell-linux64")
        os.makedirs(build)
        os.symlink(self.stub, os.path.join(build, "chrome-headless-shell"))
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        with mock.patch.dict(os.environ, {"FOREMAN_CHROME": "", "PATH": empty, "HOME": empty,
                                          "PLAYWRIGHT_BROWSERS_PATH": os.path.join(self.tmp, "pw")}):
            self.assertEqual(sshot.chrome(), os.path.join(build, "chrome-headless-shell"))
            os.environ["FOREMAN_CHROME"] = self.stub
            with mock.patch("helpers._starts", side_effect=[False, True]) as probe:
                shell = os.path.join(build, "chrome-headless-shell")
                self.assertEqual(headless_chrome(), shell)
                self.assertEqual(probe.call_args_list, [mock.call(self.stub), mock.call(shell)])

    def test_foreman_chrome_none_turns_the_browser_off(self):  # T-1806: CI's chromium crashes under load
        import helpers
        with mock.patch.dict(os.environ, {"FOREMAN_CHROME": "none", "PATH": os.path.dirname(self.stub)}):
            self.assertIsNone(sshot.chrome())
            self.assertIsNone(helpers.headless_chrome())

    def test_a_stub_browser_lists_the_viewport_frames_and_poster(self):
        data = json.loads(self.shot(self.page, "--frames", "4", "--every", "20", "--json", paint="0,1,4,9,2").stdout)
        [page] = data["pages"]
        names = [os.path.basename(x) for x in page["shots"]]
        self.assertEqual(names, ["viewport.png", "frame-00.png", "frame-01.png", "frame-02.png", "frame-03.png",
                                 "poster.png"])
        self.assertTrue(all(x.startswith(self.home) for x in page["shots"]), "under the project's state dir")
        self.assertEqual(os.path.basename(page["folder"]), "page")  # the file's name, no extension
        self.assertTrue(page["animated"])
        with open(page["shots"][-1], "rb") as a, open(page["shots"][3], "rb") as b:
            self.assertEqual(a.read(), b.read(), "the poster is frame-02, the most painted")
        self.assertEqual(page["poster_of"], "frame-02.png")
        text = self.shot(self.page, "--frames", "4", "--every", "20", paint="0,1,4,9,2").stdout
        self.assertIn("poster.png", text)
        self.assertIn("frame-03.png", text)
        methods = [c.get("method") for c in self.calls()]
        self.assertIn("Emulation.setDeviceMetricsOverride", methods)
        self.assertNotIn("Page.addScriptToEvaluateOnNewDocument", methods)  # real time unless --frozen
        nav = [c["params"]["url"] for c in self.calls() if c.get("method") == "Page.navigate"]
        self.assertTrue(nav[0].startswith("file:///") and nav[0].endswith("/page.html"), nav)

    def test_profile_sets_the_viewport_and_scale_and_reduced_motion_emulates_the_media(self):
        self.shot(self.page, "--frames", "0", "--profile", "wrist")
        [m] = [c["params"] for c in self.calls() if c.get("method") == "Emulation.setDeviceMetricsOverride"]
        self.assertEqual((m["width"], m["height"], m["deviceScaleFactor"]), (396, 484, 2.0))
        self.assertNotIn("Emulation.setEmulatedMedia", [c.get("method") for c in self.calls()])
        os.remove(self.log)
        self.shot(self.page, "--frames", "0", "--reduced-motion")
        [e] = [c["params"] for c in self.calls() if c.get("method") == "Emulation.setEmulatedMedia"]
        self.assertEqual(e["features"], [{"name": "prefers-reduced-motion", "value": "reduce"}])
        r = self.shot(self.page, "--profile", "phone", check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_width_and_scheme_shoot_the_matrix_through_one_browser(self):  # T-2758
        data = json.loads(self.shot(self.page, "--frames", "0", "--width", "1280,320", "--scheme", "both",
                                    "--reduced-motion", "--json").stdout)
        self.assertEqual([os.path.basename(p["folder"]) for p in data["pages"]],
                         ["page-1280-light", "page-1280-dark", "page-320-light", "page-320-dark"])
        self.assertTrue(all(os.path.exists(p["shots"][0]) for p in data["pages"]))
        calls = self.calls()
        self.assertEqual(len([c for c in calls if "argv" in c]), 1, "one browser")
        sizes = [c["params"]["width"] for c in calls if c.get("method") == "Emulation.setDeviceMetricsOverride"]
        self.assertEqual(sizes[-4:], [1280, 1280, 320, 320])
        media = [c["params"]["features"] for c in calls if c.get("method") == "Emulation.setEmulatedMedia"][-4:]
        reduce = {"name": "prefers-reduced-motion", "value": "reduce"}
        self.assertEqual(media, [[{"name": "prefers-color-scheme", "value": s}, reduce]
                                 for s in ("light", "dark", "light", "dark")])

    def test_width_beside_profile_keeps_its_height_and_scale_and_a_single_flag_suffixes_alone(self):
        self.shot(self.page, "--frames", "0", "--profile", "wrist", "--width", "300")
        m = [c["params"] for c in self.calls() if c.get("method") == "Emulation.setDeviceMetricsOverride"][-1]
        self.assertEqual((m["width"], m["height"], m["deviceScaleFactor"]), (300, 484, 2.0))
        data = json.loads(self.shot(self.page, "--frames", "0", "--scheme", "dark", "--json").stdout)
        self.assertEqual(os.path.basename(data["pages"][0]["folder"]), "page-dark")
        data = json.loads(self.shot(self.page, "--frames", "0", "--width", "500", "--json").stdout)
        self.assertEqual(os.path.basename(data["pages"][0]["folder"]), "page-500")
        data = json.loads(self.shot(self.page, "--frames", "0", "--json").stdout)
        self.assertEqual(os.path.basename(data["pages"][0]["folder"]), "page")

    def test_a_bad_width_is_refused_before_a_browser_starts(self):
        for bad in ("0", "20000", "wide", "1280,", "100,x", ",".join(["300"] * 13)):
            r = self.shot(self.page, "--width", bad, check=False)
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn("--width", r.stderr + r.stdout)
        self.assertFalse(os.path.exists(self.log))

    def test_a_still_page_has_no_poster_and_a_rerun_drops_stale_frames(self):
        page = json.loads(self.shot(self.page, "--frames", "5", "--every", "10", "--json", paint="0,1,4").stdout)["pages"][0]
        folder = os.path.dirname(page["shots"][0])
        self.assertTrue(os.path.exists(os.path.join(folder, "poster.png")))
        r = self.shot(self.page, "--frames", "2", "--every", "10", paint="3")
        self.assertIn("still", r.stdout)
        self.assertEqual(sorted(os.listdir(folder)), ["frame-00.png", "frame-01.png", "viewport.png"])

    def test_frozen_injects_the_smoke_harness_freeze_before_any_page_script(self):
        self.shot(self.page, "--frames", "2", "--every", "10", "--frozen")
        [src] = [c["params"]["source"] for c in self.calls()
                 if c.get("method") == "Page.addScriptToEvaluateOnNewDocument"]
        self.assertIn(sshot.FREEZE_CSS, src)
        self.assertIn(str(sshot.FROZEN_MS), src)
        self.assertIn(sshot.HOLD, [c["params"].get("expression") for c in self.calls()
                                    if c.get("method") == "Runtime.evaluate"])  # held after load, before the shots
        with open(os.path.join(LIB, "smoke_web.cjs")) as f:
            cjs = f.read()
        self.assertIn(sshot.FREEZE_CSS.split(";")[0], cjs, "the same freeze as fm smoke's frozen profile")
        self.assertIn('new Date("2026-01-15T10:00:00Z")', cjs)

    def test_out_takes_a_folder_and_refuses_a_link(self):
        out = os.path.join(self.tmp, "shots")
        page = json.loads(self.shot(self.page, "--frames", "1", "--out", out, "--json").stdout)["pages"][0]
        self.assertTrue(page["shots"][0].startswith(out + os.sep))
        link = os.path.join(self.tmp, "link")
        os.symlink(out, link)
        r = self.shot(self.page, "--out", link, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("link", r.stderr + r.stdout)
        # a planted link where a shot goes is never written through
        target = os.path.join(self.tmp, "victim")
        with open(target, "w") as f:
            f.write("keep")
        folder = os.path.dirname(page["shots"][0])
        os.unlink(os.path.join(folder, "viewport.png"))
        os.symlink(target, os.path.join(folder, "viewport.png"))
        self.shot(self.page, "--frames", "1", "--out", out, check=False)
        with open(target) as f:
            self.assertEqual(f.read(), "keep")

    def test_a_linked_page_folder_fails_that_page_and_the_rest_are_shot(self):
        out = os.path.join(self.tmp, "o")
        other = os.path.join(self.repo, "other.html")
        with open(other, "w") as f:
            f.write("<p>2</p>")
        os.makedirs(out)
        os.symlink(self.tmp, os.path.join(out, "page"))
        r = self.shot(self.page, other, "--frames", "1", "--out", out, "--json", check=False)
        self.assertEqual(r.returncode, 1)
        data = json.loads(r.stdout)
        self.assertEqual([os.path.basename(p["folder"]) for p in data["pages"]], ["other"])
        self.assertIn("is a link", data["failed"][0]["error"])

    def test_a_page_beside_its_out_folder_doesnt_collide(self):
        page = json.loads(self.shot(self.page, "--frames", "0", "--out", self.repo, "--json").stdout)["pages"][0]
        self.assertEqual(page["folder"], os.path.join(self.repo, "page"))

    def test_control_characters_never_reach_the_terminal(self):
        odd = os.path.join(self.repo, "a\x1b[2Jb.html")
        with open(odd, "w") as f:
            f.write("<p>x</p>")
        r = self.shot(odd, "--frames", "0")
        self.assertNotIn("\x1b", r.stdout)

    def test_targets_it_refuses(self):
        for bad in ("javascript:alert(1)", os.path.join(self.tmp, "missing.html"), "ftp://example.com/"):
            r = self.shot(bad, check=False)
            self.assertNotEqual(r.returncode, 0, bad)
        for bad in (["--frames", "999"], ["--every", "5"]):
            self.assertNotEqual(self.shot(self.page, *bad, check=False).returncode, 0, bad)

    def test_painted_counts_pixels_off_the_background(self):
        self.assertEqual(sshot.painted(img.decode(base64.b64decode(_png(3)))), 3)
        self.assertEqual(sshot.painted(img.decode(base64.b64decode(_png(0)))), 0)


class Unruly(StubCase):
    """A browser that floods, hangs, dies or never starts: each run ends in time and says what happened."""

    def run_shot(self, mode, frames=2):
        args = argparse.Namespace(targets=[self.page], frames=frames, every=10, frozen=False, json=True,
                                  out=os.path.join(self.tmp, "o"), project=None, diff=None)
        env = {"FOREMAN_CHROME": self.stub, "STUB_LOG": self.log, "STUB_MODE": mode}
        out, code, start = io.StringIO(), 0, time.monotonic()
        # T-3629: the answer deadlines stretch with the host's load (a stub browser starved of CPU missed 1 s on createTarget); the call scales CALL_S itself (T-16034)
        self.slack = busy = busy_factor()
        with mock.patch.dict(os.environ, env), mock.patch.object(sshot, "CALL_S", 1), \
                mock.patch.object(sshot, "LOAD_S", busy), contextlib.redirect_stdout(out):
            try:
                sshot.cmd_shot(args)
            except SystemExit as e:
                code = e.code
        return code, json.loads(out.getvalue()), time.monotonic() - start

    def test_a_flood_of_events_still_times_out(self):
        code, data, took = self.run_shot("flood")
        self.assertEqual(code, 1)
        self.assertLess(took, 10 * self.slack)  # wall clock: the browser-answer timeout deadline
        # the fonts check times out first and is only "unchecked"; the screenshot after it fails the page
        self.assertIn("no answer to Page.captureScreenshot", data["failed"][0]["error"])

    def test_a_hung_browser_times_out(self):
        code, data, took = self.run_shot("hang")
        self.assertEqual(code, 1)
        self.assertLess(took, 10 * self.slack)  # wall clock: the browser-answer timeout deadline
        self.assertIn("no answer to Page.captureScreenshot", data["failed"][0]["error"])

    def test_a_browser_that_dies_is_named(self):
        code, data, took = self.run_shot("die")
        self.assertEqual(code, 1)
        self.assertLess(took, 10 * self.slack)  # wall clock: a dead browser is named, not waited out
        self.assertIn("the browser closed", data["failed"][0]["error"])

    def test_a_browser_that_never_starts_says_why(self):
        code, data, took = self.run_shot("nostart")
        self.assertEqual(code, 1)
        self.assertIn("did not start", data["failed"][0]["error"])
        self.assertIn("libnss3.so", data["failed"][0]["error"])  # its own last words


class Diff(StubCase):
    """T-1637: fm shot --diff BASE compares each page's viewport shot with BASE/<page>/viewport.png. The pass line is
    the baseline's own noise floor: the most pixels any of its frames differs from its viewport shot. A page whose
    fonts fell back (document.fonts: a face that failed, or a family in use with no face loaded) fails too."""

    def baseline(self, paint):
        base = os.path.join(self.tmp, "base")
        self.shot(self.page, "--frames", "3", "--every", "10", "--out", base, paint=paint)
        return base

    def diff(self, base, paint, fonts="[]"):
        r = self.shot(self.page, "--frames", "0", "--diff", base, "--json", paint=paint, fonts=fonts, check=False)
        return r.returncode, json.loads(r.stdout)

    def test_a_diff_under_the_baseline_noise_floor_passes_and_one_above_fails_with_its_area(self):
        base = self.baseline("0,3,0,5")  # viewport 0 painted, frames 3, 0, 5: a floor of 5 pixels
        code, data = self.diff(base, "4")
        self.assertEqual(code, 0, data)
        d = data["pages"][0]["diff"]
        self.assertEqual((d["changed"], d["floor"], d["ok"]), (4, 5, True))
        self.assertEqual(d["baseline"], os.path.join(base, "page"))
        code, data = self.diff(base, "9")
        self.assertEqual(code, 1, data)
        d = data["pages"][0]["diff"]
        self.assertEqual((d["changed"], d["floor"], d["ok"]), (9, 5, False))
        self.assertEqual(d["bbox"], [0, 0, 8, 2])
        text = self.shot(self.page, "--frames", "0", "--diff", base, paint="9", check=False).stdout
        self.assertIn("9 pixels changed", text)
        self.assertIn("x 0-7, y 0-1", text)
        self.assertIn("floor 5", text)

    def test_a_still_baseline_has_a_floor_of_zero(self):
        base = self.baseline("2")
        self.assertEqual(self.diff(base, "2")[0], 0)
        code, data = self.diff(base, "3")
        self.assertEqual((code, data["pages"][0]["diff"]["floor"], data["pages"][0]["diff"]["changed"]), (1, 0, 1))

    def test_a_fallback_font_fails(self):
        base = self.baseline("0")
        self.assertEqual(self.diff(base, "0")[0], 0)
        fell = '[{"family": "Brand\\u001b[2J\\u202e\\u200b", "status": "error"}]'
        code, data = self.diff(base, "0", fell)
        self.assertEqual(code, 1, data)
        page = data["pages"][0]
        self.assertTrue(page["diff"]["ok"], "the pixels match: the font alone fails it")
        self.assertEqual(page["fallback_fonts"][0]["family"], "Brand\x1b[2J‮​")
        r = self.shot(self.page, "--frames", "0", "--diff", base, fonts=fell, check=False)
        self.assertIn("fell back", r.stdout)
        self.assertIn("Brand", r.stdout)
        for hidden in ("\x1b", "‮", "​"):  # no terminal escape, bidi override or zero-width space
            self.assertNotIn(hidden, r.stdout)
        # without --diff a fallback is a note, not a failure
        r = self.shot(self.page, "--frames", "0", fonts=fell)
        self.assertIn("fell back", r.stdout)
        calls = [c["params"] for c in self.calls() if c.get("method") == "Runtime.evaluate"]
        self.assertTrue(all(p.get("awaitPromise") and p.get("returnByValue") for p in calls))

    def test_fonts_that_cant_be_checked_fail_a_diff(self):
        base = self.baseline("0")
        code, data = self.diff(base, "0", "null")
        self.assertEqual(code, 1, data)
        self.assertIsNone(data["pages"][0]["fallback_fonts"])
        r = self.shot(self.page, "--frames", "0", "--diff", base, fonts="null", check=False)
        self.assertIn("✗ fonts couldn't be checked", r.stdout)

    def test_a_missing_or_odd_baseline_fails_and_the_output_folder_cant_be_the_baseline(self):
        for bad in (os.path.join(self.tmp, "nothing"), "", "  "):  # refused before any browser, never skipped
            r = self.shot(self.page, "--diff", bad, check=False)
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn("isn't a folder", r.stderr, bad)
        self.assertFalse(os.path.exists(self.log), "no browser was started")
        empty = os.path.join(self.tmp, "empty-base")
        os.makedirs(empty)
        code, data = self.diff(empty, "0")
        self.assertEqual(code, 1)
        self.assertFalse(data["pages"][0]["diff"]["ok"])
        self.assertIn("viewport.png", data["pages"][0]["diff"]["error"])
        base = self.baseline("0")
        r = self.shot(self.page, "--frames", "0", "--diff", base, "--out", base, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--diff", r.stderr + r.stdout)
        self.assertTrue(os.path.exists(os.path.join(base, "page", "frame-02.png")), "the baseline is untouched")
        out = os.path.join(self.tmp, "out")
        os.makedirs(out)
        os.symlink(out, os.path.join(self.tmp, "to-out"))
        r = self.shot(self.page, "--diff", os.path.join(self.tmp, "to-out"), "--out", out, check=False)
        self.assertNotEqual(r.returncode, 0, "a link to the output folder is the output folder")

    def test_a_baseline_of_another_size_fails(self):
        base = self.baseline("0")
        img.save(os.path.join(base, "page", "viewport.png"), 4, 4, b"\xff" * 64)
        for f in os.listdir(os.path.join(base, "page")):
            if f.startswith("frame-"):
                os.unlink(os.path.join(base, "page", f))
        code, data = self.diff(base, "0")
        self.assertEqual(code, 1)
        self.assertIn("sizes differ", data["pages"][0]["diff"]["error"])

    def test_a_relative_or_linked_diff_folder_works(self):
        base = self.baseline("0,2")
        code, data = self.diff(os.path.relpath(base, self.repo), "1")
        self.assertEqual((code, data["pages"][0]["diff"]["changed"]), (0, 1), data)
        link = os.path.join(self.tmp, "base-link")
        os.symlink(base, link)
        self.assertEqual(self.diff(link, "1")[0], 0)

    def test_a_page_folder_linked_to_its_own_baseline_is_refused(self):
        base, out = self.baseline("0"), os.path.join(self.tmp, "out")
        os.makedirs(out)
        os.rename(os.path.join(base, "page"), os.path.join(out, "page"))
        os.symlink(os.path.join(out, "page"), os.path.join(base, "page"))
        r = self.shot(self.page, "--frames", "0", "--diff", base, "--out", out, "--json", paint="5", check=False)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("this page's own folder", json.loads(r.stdout)["pages"][0]["diff"]["error"])

    def test_a_baseline_without_frames_says_its_floor_is_unmeasured_and_an_animated_one_warns(self):
        base = os.path.join(self.tmp, "still")
        self.shot(self.page, "--frames", "0", "--out", base, paint="0")
        r = self.shot(self.page, "--frames", "0", "--diff", base, paint="1", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("floor unmeasured", r.stdout)
        base = self.baseline("0,40,0,0")  # 40 of 64 pixels move between the baseline's own frames
        r = self.shot(self.page, "--frames", "0", "--diff", base, paint="30", check=False)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("--frozen", r.stdout)
        self.assertIn("animated baseline", r.stdout)

    def test_with_no_browser_a_diff_fails_not_compared(self):
        empty = os.path.join(self.tmp, "nobrowser")
        os.makedirs(empty)
        env = {"FOREMAN_CHROME": "", "PATH": empty, "HOME": empty, "PLAYWRIGHT_BROWSERS_PATH": empty}
        r = self.fm("shot", self.page, "--diff", empty, env=env, check=False)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("not compared", r.stdout)

    @unittest.skipUnless(headless_chrome(), "no headless Chromium here")
    def test_in_a_browser_a_font_that_fails_to_load_is_caught(self):
        page = os.path.join(self.repo, "font.html")
        with open(page, "w") as f:
            f.write("<style>@font-face{font-family:Brand;src:url(missing.woff2)}"
                    "@font-face{font-family:Unused;src:url(gone.woff2)}"
                    "p{font:40px Brand,serif}</style><p>Hello</p>")
        base = os.path.join(self.tmp, "real")
        shot = json.loads(self.fm("shot", page, "--frames", "2", "--every", "50", "--frozen", "--out", base,
                                  "--json").stdout)["pages"][0]
        self.assertEqual([f["family"] for f in shot["fallback_fonts"]], ["Brand"], "the unused face isn't one")
        r = self.fm("shot", page, "--frames", "0", "--frozen", "--diff", base, "--json", check=False)
        page = json.loads(r.stdout)["pages"][0]
        self.assertEqual(r.returncode, 1)
        self.assertTrue(page["diff"]["ok"], page["diff"])  # the same page, frozen: within its own floor
        canvas = os.path.join(self.repo, "canvas.html")  # a font no visible text uses isn't a fallback
        with open(canvas, "w") as f:
            f.write("<style>@font-face{font-family:Brand;src:url(missing.woff2)}body{font-family:Brand}"
                    ".x{display:none}</style><canvas width=300 height=200></canvas>\n  <div>  </div>"
                    "<p class=x>hidden</p><script>var s = 'text';</script>")
        shot = json.loads(self.fm("shot", canvas, "--frames", "0", "--json").stdout)["pages"][0]
        self.assertEqual(shot["fallback_fonts"], [])


def _png(n):
    px = bytearray(b"\xff" * 64 * 4)
    for i in range(n):
        px[i * 4:i * 4 + 3] = b"\0\0\0"
    return base64.b64encode(img.encode(8, 8, bytes(px)))


class LayoutThemes(unittest.TestCase):  # T-13924: the layout is read in light and in dark, and a flaw only dark has says so
    def test_a_flaw_only_the_dark_theme_has_is_found_and_named(self):
        both = {"kind": "overlap", "what": "p on h1", "text": "Total"}
        dark = {"kind": "sideways", "what": "nav", "by": 40}

        class Fake:
            sid, views = "s", []

            def emulate(self, size, scale, scheme=None, reduced=False):
                self.view = (size[0], scheme)
                self.views.append(self.view)

            def call(self, method, sid, expression="", **kw):
                if expression == sshot.HOLD:
                    self.held.append(self.view)
                    return {"result": {}}
                if expression.startswith(sshot.AT):  # on the phone's dark page a box grows and shrinks for ever
                    self.at = float(expression[len(sshot.AT) + 1:-1])
                    return {"result": {"value": int(self.view == (sshot.NARROW, "dark"))}}
                self.looks.append(self.view)
                by = {0: 10, 0.5: 40}.get(self.at, 20)
                return {"result": {"value": [both] + ([dict(dark, by=by)] if self.view == (sshot.NARROW, "dark") else [])}}
        b = Fake()
        b.held, b.looks = [], []
        with mock.patch.object(sshot, "load") as load:
            got = sshot.layout(b, "file:///x.html", (1280, 800), 1)
        self.assertEqual(got, [dict(both, width=sshot.NARROW), dict(dark, width=sshot.NARROW, scheme="dark"), dict(both, width=1280)])
        self.assertEqual(load.call_count, 2, "one load per width")
        views = [(w, s) for w in (sshot.NARROW, 1280) for s in (None, "dark")]
        self.assertEqual(b.held, views, "held in each theme")
        self.assertEqual([b.looks.count(v) for v in views], [1, 3, 1, 1], "more than one look only where something moves")
        self.assertEqual(b.views[-1], (1280, None), "the browser is left at the shot's own view")
        self.assertIn(f"{sshot.NARROW} px in dark: the page scrolls sideways by 40 px", sshot._layout_line(got[1]))


class SkipsStayPut(unittest.TestCase):  # T-13924 review: a class put between a skip and its class took the skip with it
    def test_only_the_browser_class_waits_for_a_browser(self):
        import inspect
        src = inspect.getsource(sys.modules[__name__])
        before = lambda name: src[:src.index(f"\nclass {name}(")].rsplit("\n", 1)[-1]  # noqa: E731
        self.assertIn("skipUnless(headless_chrome()", before("InABrowser"))
        self.assertNotIn("skipUnless", before("LayoutThemes"))


@unittest.skipUnless(headless_chrome(), "no headless Chromium here")
class InABrowser(ForemanTestCase):
    def test_a_shared_browser_gives_each_test_a_fresh_context_and_relaunches_after_a_crash(self):
        # T-3296: page tests launched a Chromium per check; one per process, a clean context per test
        path = headless_chrome()
        if not path:
            self.skipTest("no headless Chromium")
        self.addCleanup(sshot.close_shared)
        a = sshot.shared(path, sshot.SIZE)
        pid, ctx = a.pid, a.ctx
        a.on["Log.entryAdded"] = print
        a.close()
        b = sshot.shared(path, sshot.SIZE)
        self.assertEqual((b.pid, b.on), (pid, {}), "the same browser, none of the last test's handlers")
        self.assertNotEqual(b.ctx, ctx, "a new context: no cookies or storage carry over")
        self.assertEqual(b.call("Runtime.evaluate", b.sid, expression="1+1")["result"]["value"], 2)
        os.killpg(pid, 9)  # a crash between tests
        b.close()
        c = sshot.shared(path, sshot.SIZE)
        self.assertNotEqual(c.pid, pid)
        self.assertEqual(c.call("Runtime.evaluate", c.sid, expression="2+2")["result"]["value"], 4)
        c.close()

    def test_a_page_of_yours_that_overflows_or_overlaps_fails_and_a_clean_one_passes(self):  # T-8104
        head = "<!doctype html><meta name=viewport content='width=device-width'><style>body{margin:0;font:16px sans-serif}</style>"
        pages = {
            "clean": "<h1>Orders</h1><p>All of them.</p><div style='overflow-x:auto'><table><tr><td style='min-width:900px'>wide, in its scroller"
                     "</table></div><div style='position:relative'><p>under</p><b style='position:absolute;top:0;left:0'>badge</b></div>",
            "wide": "<h1>Orders</h1><div class='grid' style='width:700px'>seven hundred</div>",
            "over": "<p class='a' style='height:4px;margin:0'>first line of text</p><p class='b' style='margin:0'>second line of text</p>",
            # a box that grows for ever is judged at set moments, one that slides in and stays where it ends
            "grows": "<style>@keyframes g{from{width:10px}to{width:900px}}</style><div class='g' style='height:9px;animation:g 30s linear infinite'></div>",
            "slides": "<style>@keyframes s{from{margin-left:600px}}</style><div style='width:300px;animation:s 30s'>in from the right</div>"}
        got = {}
        for name, body in pages.items():
            path = os.path.join(self.tmp, name + ".html")
            with open(path, "w", encoding="utf-8") as f:
                f.write(head + body)
            r = self.fm("shot", path, "--frames", "0", "--json", "--out", os.path.join(self.tmp, "o-" + name),
                        env={"FOREMAN_CHROME": headless_chrome()}, check=False)
            got[name] = r.returncode, json.loads(r.stdout)["pages"][0].get("layout")
        self.assertEqual(got["clean"], (0, []))
        code, (fault,) = got["wide"]
        self.assertEqual((code, fault["kind"], fault["width"], fault["what"], fault["by"]), (1, "sideways", 390, "div.grid", 310))
        self.assertEqual(got["slides"], (0, []))
        code, (fault,) = got["grows"]
        self.assertEqual((code, fault["kind"], fault["width"], fault["what"], fault["by"]), (1, "sideways", 390, "div.g", 509))
        code, faults = got["over"]
        self.assertEqual((code, {f["kind"] for f in faults}, {f["what"] for f in faults}), (1, {"overlap"}, {"p.a and p.b"}))
        r = self.fm("shot", os.path.join(self.tmp, "wide.html"), "--frames", "0", "--no-layout", env={"FOREMAN_CHROME": headless_chrome()})
        self.assertNotIn("layout", r.stdout)

    def test_one_live_lease_per_browser_and_a_failed_last_try_keeps_no_browser(self):
        path = headless_chrome()
        self.addCleanup(sshot.close_shared)
        a = sshot.shared(path, sshot.SIZE)
        with self.assertRaises(AssertionError):
            sshot.shared(path, sshot.SIZE)
        a.close()
        sshot.shared(path, sshot.SIZE).close()  # free again
        sshot.close_shared()
        with mock.patch.object(sshot, "Lease", side_effect=OSError("no lease")), self.assertRaises(OSError):
            sshot.shared(path, sshot.SIZE)
        self.assertEqual(sshot._SHARED, {}, "the third try's browser is closed and forgotten")

    def test_a_lease_that_fails_partway_disposes_its_context(self):
        path = headless_chrome()
        self.addCleanup(sshot.close_shared)
        b = sshot.Browser(path, sshot.SIZE)
        self.addCleanup(b.close)
        calls = []
        real = b.call
        b.call = lambda m, *a, **k: calls.append(m) or real(m, *a, **k)
        with mock.patch.object(sshot.Browser, "emulate", side_effect=KeyError("boom")), self.assertRaises(KeyError):
            sshot.Lease(b, sshot.SIZE, 1, False)
        self.assertEqual(calls[-1], "Target.disposeBrowserContext")
        self.assertFalse(getattr(b, "leased", False))

    def test_a_killed_test_process_leaves_no_browser_behind(self):
        # T-3296: the shared browser outlives each test, so a kill -9 (no atexit) must not orphan it
        import signal
        import subprocess
        path = headless_chrome()
        lib = os.path.dirname(os.path.dirname(sshot.__file__))
        owner = subprocess.Popen([sys.executable, "-c", "import sys,time;from sampo import shot;b=shot.shared(sys.argv[1],"
                                  "shot.SIZE);print(b.pid,flush=True);time.sleep(60)", path],
                                 stdout=subprocess.PIPE, text=True, env=dict(os.environ, PYTHONPATH=lib))
        self.addCleanup(owner.wait)
        self.addCleanup(owner.kill)
        pid = int(owner.stdout.readline())
        os.kill(pid, 0)  # up while its owner lives
        owner.send_signal(signal.SIGKILL)
        owner.wait()
        def gone():  # no such process, or a zombie; the file can vanish between any two reads
            try:
                with open(f"/proc/{pid}/stat") as f:
                    return "Z" in f.read().rsplit(")", 1)[1][:3]
            except (FileNotFoundError, ProcessLookupError):  # T-14722: the second when it ends after the open
                return True
        end = time.monotonic() + 5
        while time.monotonic() < end and not gone():
            time.sleep(0.1)
        self.addCleanup(lambda: gone() or os.killpg(pid, 9))
        self.assertTrue(gone(),"the browser is still running 5 s after its owner was killed")

    def test_an_animated_page_gets_a_poster_and_frozen_holds_it_still(self):
        self.fm("init")
        page = os.path.join(self.repo, "spin.html")
        with open(page, "w") as f:
            f.write("<style>@keyframes grow{from{width:10px}to{width:900px}}"
                    "div{height:300px;max-width:100%;background:#c00;animation:grow 1.2s linear infinite}</style><div></div>")
        moving = json.loads(self.fm("shot", page, "--frames", "4", "--every", "250", "--json").stdout)["pages"][0]
        self.assertTrue(moving["animated"], moving)
        self.assertTrue(moving["shots"][-1].endswith("poster.png"))
        still = json.loads(self.fm("shot", page, "--frames", "3", "--every", "250", "--frozen", "--json").stdout)
        self.assertFalse(still["pages"][0]["animated"], still)

    def test_frozen_shows_a_fade_in_hero_at_its_end_not_blank(self):
        self.fm("init")
        page = os.path.join(self.repo, "hero.html")
        with open(page, "w") as f:
            f.write("<style>@keyframes fadein{from{opacity:0}to{opacity:1}}"
                    "div{height:300px;background:#c00;animation:fadein .6s forwards}</style><div></div>")
        shot = json.loads(self.fm("shot", page, "--frames", "0", "--frozen", "--json").stdout)["pages"][0]
        self.assertGreater(sshot.painted(img.load(shot["shots"][0])), 100_000, "the hero, faded in")


if __name__ == "__main__":
    unittest.main()
