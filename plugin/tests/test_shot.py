"""The UI snapshot harness (mods/sampo-ui/tools/shot.py) never leaks FOREMAN_* into a tmux server's global
environment, where every later session would inherit it (T-0138: a leaked FOREMAN_STATE pointed the user's own
Claude Code session at the demo state)."""
import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase

SHOT = os.path.join(os.path.dirname(__file__), "..", "..", "mods", "sampo-ui", "tools", "shot.py")


@unittest.skipUnless(shutil.which("tmux"), "needs tmux")
class FakeBrowser:  # T-13897: the CDP calls shoot and load make, answered from a page with the given selectors
    def __init__(self, selectors=(), loader="loader-1"):
        self.sid, self.on, self.present, self.loader = "s1", {}, set(selectors), loader
        self.events = []
        self.sent, self.waits = [], []

    def call(self, method, session=None, _within=None, **params):
        self.sent.append((method, params))
        if method == "Page.navigate":
            return {"frameId": "f1", **({"loaderId": self.loader} if self.loader else {})}
        if method == "Runtime.evaluate":
            expr = params.get("expression", "")
            if "querySelector(" in expr and "scrollWidth" not in expr:  # CLICK % json.dumps(selector): the selector is the last JSON string
                return {"result": {"value": json.loads(expr[expr.rindex("(") + 1:-1]) in self.present}}
            return {"result": {"value": [] if "fonts" in expr else None}}
        return {}

    def wait(self, event, seconds):
        self.waits.append(event)
        return True

    def png(self):
        return b"\x89PNG\r\n\x1a\n" + b"0" * 16


class ClickAndLoad(unittest.TestCase):  # T-13897: a hash change fires no load event; --click reaches the page or fails
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="shot-")
        self.addCleanup(shutil.rmtree, self.folder, True)

    def test_a_same_document_navigation_is_not_waited_for_a_load_event(self):
        from sampo import shot
        b = FakeBrowser(loader=None)
        self.assertEqual(shot.load(b, "http://x/#tab"), [])
        self.assertNotIn("Page.loadEventFired", b.waits)
        self.assertIn("fm-shot.settle", b.waits)
        b = FakeBrowser(loader="loader-2")
        shot.load(b, "http://x/")
        self.assertIn("Page.loadEventFired", b.waits)

    def test_a_click_reaches_the_page_before_the_shots(self):
        from sampo import shot
        b = FakeBrowser(selectors={"#go"})
        pg = shot.shoot(b, "http://x/", self.folder, 0, 250, False, clicks=("#go",))
        self.assertTrue(any(m == "Runtime.evaluate" and "querySelector" in p.get("expression", "") for m, p in b.sent))
        self.assertIn("viewport.png", [os.path.basename(s) for s in pg["shots"]])

    def test_a_selector_with_no_element_fails_the_page(self):
        from sampo import shot
        with self.assertRaisesRegex(RuntimeError, "no element on the page matches"):
            shot.shoot(FakeBrowser(selectors={"#go"}), "http://x/", self.folder, 0, 250, False, clicks=("#nope",))

    def test_a_page_that_gives_no_layout_is_noted_as_not_checked(self):  # T-8104
        import types
        from sampo import shot
        b = FakeBrowser()
        b.emulate, b.close = (lambda *a, **k: None), (lambda: None)
        args = types.SimpleNamespace(frozen=False, frames=0, every=250, diff=None, no_layout=False)
        with mock.patch.object(shot, "Browser", return_value=b):
            pages, failed = shot._run("/bin/browser", ["http://x/"], self.folder, args)
        self.assertEqual((failed, pages[0]["layout"]), ([], None))
        self.assertIn(shot.UNCHECKED, " ".join(pages[0]["notes"]))


class Harness(unittest.TestCase):
    def test_foreman_variables_stay_in_the_harness_session(self):
        env = dict(os.environ, FOREMAN_STATE="/tmp/fm-demo-state", FOREMAN_SESSION_ID="x",
                   FM_SHOT_SOCKET=f"fm-shot-test-{os.getpid()}")  # T-0744: two suites at once never share it
        p = subprocess.run([sys.executable, SHOT, "selftest"], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_watch_refuses_outside_tmux_and_stops_on_time(self):
        # T-0143: 'add a hook to screenshot every few seconds'; run detached, it must never outlive --for
        env = {k: v for k, v in os.environ.items() if k not in ("TMUX", "TMUX_PANE")}
        p = subprocess.run([sys.executable, SHOT, "watch", os.devnull, "--every", "1", "--for", "0"], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("not inside tmux", p.stderr)


class ChatPair(unittest.TestCase):
    def setUp(self):
        import importlib.util
        from unittest import mock
        spec = importlib.util.spec_from_file_location("shot_pair", SHOT)
        shot = self.shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        self.calls = []
        self.art = []
        self.terminal = iter(["loading", "❯ ", "❯ ", "❯ Sampo preview"])
        self.original = shot.SOCKET
        self.start = mock.Mock()
        self.keys = mock.Mock()
        shot.start, shot.keys = self.start, self.keys
        shot.tmux, shot.render = self.tmux, self.render

    def tmux(self, *args, **kw):
        self.assertNotEqual(self.shot.SOCKET, self.original)
        self.calls.append(args[0])
        if args[0] == "capture-pane":
            return argparse.Namespace(stdout=next(self.terminal))

    def render(self, raw, path, **kw):
        self.art.append((raw, os.path.basename(path)))

    def test_the_only_keys_are_an_unsent_draft_and_both_frames_are_observed(self):
        with tempfile.TemporaryDirectory() as folder:
            self.shot.pair(folder)
        self.assertEqual(self.art, [("❯ ", "before.png"), ("❯ Sampo preview", "after.png")])
        self.assertTrue(self.start.call_args.args[0].view.endswith("pane-busy.ts"))
        self.keys.assert_called_once()
        self.assertFalse(self.keys.call_args.args[0].enter)
        self.assertEqual(self.keys.call_args.args[0].text, "Sampo preview")
        self.assertEqual(self.calls[-1], "kill-server")
        self.assertEqual(self.shot.SOCKET, self.original)

    def test_a_missing_frame_stops_the_private_server_and_never_reports_a_pair(self):
        from unittest import mock
        self.terminal = iter(["❯ "])
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.shot, "time") as clock:
            clock.monotonic.side_effect = [0, 1, 2, 18]
            with self.assertRaisesRegex(RuntimeError, "draft did not appear"):
                self.shot.pair(folder)
        self.assertFalse(self.art)
        self.assertEqual(self.calls[-1], "kill-server")
        self.assertEqual(self.shot.SOCKET, self.original)


class ServerRecord(ForemanTestCase):
    def test_a_started_server_is_recorded_for_its_folder(self):  # T-14599: the lane's teardown ends what is on record
        import importlib.util
        from sampo import core as c
        from sampo import lanes
        spec = importlib.util.spec_from_file_location("shot_t14599", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.tmux = lambda *args, check=True: subprocess.CompletedProcess(args, 0, f"{os.getpid()}\n", "")
        shot.record_server(self.repo)
        folder = os.path.join(c.state_dir(), lanes._SHOT_SERVERS)
        row, = [json.load(open(os.path.join(folder, n), encoding="utf-8")) for n in os.listdir(folder)]
        self.assertEqual((row["folder"], row["socket"], row["pid"]), (os.path.abspath(self.repo), shot.SOCKET, os.getpid()))


class OneOff(unittest.TestCase):
    def test_a_session_with_its_own_state_is_a_working_session(self):
        # T-1013: the demo recorder runs its session on a state of its own; marked one-off (T-0995) it was never driven
        # to close its task, and the recording timed out with nothing written
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t1013", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        a = argparse.Namespace(dir=".", cols=10, rows=5, model=None)
        saved = os.environ.pop("FOREMAN_STATE", None)
        try:
            shot.start(a, cmd="true")  # the user's own state: a one-off, never driven
            shared = " ".join(seen[-1])
            os.environ["FOREMAN_STATE"] = "/tmp/fm-demo-state"
            shot.start(a, cmd="true")
            own = " ".join(seen[-1])
        finally:
            os.environ.pop("FOREMAN_STATE", None)
            if saved is not None:
                os.environ["FOREMAN_STATE"] = saved
        self.assertIn("FOREMAN_ONEOFF=1", shared)
        self.assertNotIn("FOREMAN_STATE=", shared)
        self.assertIn("FOREMAN_STATE=/tmp/fm-demo-state", own)
        self.assertNotIn("FOREMAN_ONEOFF", own)

    def test_settings_reach_claude_as_one_quoted_argument(self):
        # T-2055: the demo recorder turns off every non-Foreman plugin through --settings, so a recording shows Foreman alone
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t2055", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        shot.answer_trust = lambda *a, **k: False
        js = '{"enabledPlugins": {"x@y": false}}'
        shot.start(argparse.Namespace(dir=".", cols=10, rows=5, model=None, settings=js))
        self.assertIn(" --settings ", seen[-1][-1])
        path = shlex.split(seen[-1][-1])[shlex.split(seen[-1][-1]).index("--settings") + 1]  # one argument, unquoted
        with open(path) as f:
            got = json.load(f)
        self.assertEqual(got["enabledPlugins"], {"sampo-ui@sampo": False, "foreman-ui@foreman": False,
                                                 "sampo-ui@foreman": False, "x@y": False})

    def test_start_uses_its_own_settings_file_and_turns_the_installed_mod_off(self):
        # T-3254: a /model typed in a shot rewrote ~/.claude/settings.json's model, and the installed foreman-ui stayed
        # on, so --plugin-dir showed main's mod, not the worktree's: every start passes a settings file of its own
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t3254", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        shot.answer_trust = lambda *a, **k: False
        shot.start(argparse.Namespace(dir=".", cols=10, rows=5, model=None))
        cmd = seen[-1][-1]
        self.assertIn(" --settings ", cmd, cmd)
        # review (T-3254 intent): claude still merged the user's ~/.claude/settings.json beside --settings; a session
        # loads only the project and local sources, so the user's file is never read
        self.assertIn("--setting-sources project,local", cmd)
        parts = shlex.split(cmd)
        path = parts[parts.index("--settings") + 1]
        self.assertNotEqual(os.path.realpath(path), os.path.realpath(os.path.expanduser("~/.claude/settings.json")))
        with open(path) as f:  # the installs before T-2879 are foreman-ui@foreman and sampo-ui@foreman: off too
            self.assertEqual(json.load(f), {"enabledPlugins": {"sampo-ui@sampo": False, "foreman-ui@foreman": False,
                                                               "sampo-ui@foreman": False}})

    def test_a_bad_settings_argument_fails_before_the_running_session_is_killed(self):  # review: kill came first
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t3254b", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        with self.assertRaises(ValueError):  # bad JSON, not a file
            shot.start(argparse.Namespace(dir=".", cols=10, rows=5, model=None, settings="{"))
        self.assertEqual(seen, [], "the session was killed before the error")

    def test_a_settings_file_path_is_merged_like_its_json(self):  # review: claude --settings takes a path too
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t3254f", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        with tempfile.TemporaryDirectory() as d:
            given = os.path.join(d, "extra.json")
            with open(given, "w") as f:
                json.dump({"enabledPlugins": {"x@y": False}}, f)
            got = json.load(open(shot.settings_file(given)))
        self.assertEqual(got["enabledPlugins"], {"sampo-ui@sampo": False, "foreman-ui@foreman": False,
                                                 "sampo-ui@foreman": False, "x@y": False})

    def test_a_model_name_with_shell_characters_stays_one_argument(self):  # review: --model was unquoted in the shell line
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t3254m", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        shot.answer_trust = lambda *a, **k: False
        shot.start(argparse.Namespace(dir=".", cols=10, rows=5, model="haiku;touch x", settings=None))
        parts = shlex.split(seen[-1][-1])
        self.assertEqual(parts[parts.index("--model") + 1], "haiku;touch x")
        self.assertNotIn("touch", parts)

    def test_keys_refuses_model_because_it_rewrites_the_saved_default(self):
        # T-3254: /model writes the default model into the user's settings; the shot harness never types it
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t3254k", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        with self.assertRaises(SystemExit) as cm:
            shot.keys(argparse.Namespace(text="/model opus", enter=True))
        self.assertIn("--model", str(cm.exception))
        self.assertEqual(seen, [])
        shot.keys(argparse.Namespace(text="/fm", enter=True))
        self.assertTrue(seen)
        for piece in ("/", "/m", "/mo", " /mo", "\x01/model opus"):  # review: a control character must not hide the command
            with self.assertRaises(SystemExit, msg=piece):
                shot.keys(argparse.Namespace(text=piece, enter=False))
        for piece in ("/", "/m", "/mo", " /mo"):  # review: "/mo" then "del opus" types /model in two calls
            with self.assertRaises(SystemExit, msg=piece):
                shot.keys(argparse.Namespace(text=piece, enter=False))
        shot.keys(argparse.Namespace(text="model of the plan", enter=False))  # plain words that are not the command
        self.assertEqual(seen[-1][-1], "model of the plan")
        for text in ("x\n/model opus", "x\x01/model opus", "/config", "/conf", "/theme dark", "/permissions", "/c\x01onfig"):
            # review: a /model after a newline or control character passed; /config writes settings too
            with self.assertRaises(SystemExit, msg=repr(text)):
                shot.keys(argparse.Namespace(text=text, enter=True))
        shot.keys(argparse.Namespace(text="/clear", enter=True))  # other commands still go through: the text, then Enter
        self.assertEqual(seen[-2][-1], "/clear")
        self.assertEqual(seen[-1][-1], "Enter")

    def test_keys_refuses_a_settings_command_that_editing_keys_would_make(self):  # review: DEL and backspace edit the line
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t8269k", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        for text in ("/modelx\x7f", "/model \x08\x08", "/pluginx\x7f", "/plugin install a@b", "/plugin", "\x7f", "\x1b[A"):
            with self.assertRaises(SystemExit, msg=repr(text)):  # an edit key, even alone, can change an earlier call's text
                shot.keys(argparse.Namespace(text=text, enter=True))
        self.assertEqual(seen, [])
        shot.keys(argparse.Namespace(text="/modelx", enter=False))  # a typed prefix that is not the command: sent
        shot.keys(argparse.Namespace(text="/plugins are a list", enter=False))  # not the command: still sent
        self.assertEqual([c[-1] for c in seen], ["/modelx", "/plugins are a list"])

    def test_a_caller_cannot_turn_the_installed_mod_back_on(self):  # review: enabledPlugins from --settings won
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t3254o", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        path = shot.settings_file('{"enabledPlugins": {"sampo-ui@sampo": true}}')
        with open(path) as f:
            plugins = json.load(f)["enabledPlugins"]
        self.assertFalse(plugins["sampo-ui@sampo"])
        self.assertFalse(plugins["foreman-ui@foreman"])

    def test_only_foreman_turns_off_every_other_plugin(self):
        import importlib.util
        import json
        import tempfile
        spec = importlib.util.spec_from_file_location("record_live_t2055",
                                                      os.path.join(os.path.dirname(SHOT), "..", "..", "..", "demo", "record_live.py"))
        rl = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rl)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "settings.json")
            self.assertIsNone(rl.only_foreman(p))  # missing
            with open(p, "w") as f:
                f.write("{not json")
            self.assertIsNone(rl.only_foreman(p))  # unreadable
            with open(p, "w") as f:
                json.dump({"enabledPlugins": {"ponytail@x": True, "sampo@sampo": True, "sampo-ui@sampo": True,
                                              "old@y": False, "claude-hud@z": True}}, f)
            got = json.loads(rl.only_foreman(p))
        self.assertEqual(got, {"enabledPlugins": {"ponytail@x": False, "claude-hud@z": False}})
        # a disabled plugin's hooks.json warning still prints at startup: blanked up to the Foreman panel's │
        screen = ("\x1b[1mClaude Code\x1b[0m v2\n\x1b[33m⚠\x1b[39m Your login expires in 2 days · run /login\n"
                  "│ Your Max plan includes $200 a month in API credi│ foreman-ui\n"
                  "│ at https://clau.de/api-credits\n"
                  "● ecc: hooks.json: unknown keys \"description\" in hooks.PreToolUse[0] │ Next  queue is empty\n"
                  "  hooks.PreToolUse[0], \"description\" in hooks.PreToolUse[1] and 43 more ignored\n> FIX: calc.add")
        for sep in ("\n", "\r\n"):
            got = rl.quiet(screen.replace("\n", sep), sep).split(sep)
            plain = [rl.ANSI.sub("", x) for x in got]
            self.assertEqual([len(x) for x in plain], [len(rl.ANSI.sub("", x)) for x in screen.split("\n")])
            self.assertEqual([x.strip() for x in plain if x.strip()],
                             ["Claude Code v2", "│ foreman-ui", "│ Next  queue is empty", "> FIX: calc.add"])
        row = "\x1b[90mctx \x1b[32m5%\x1b[0m  7d \x1b[31m━━━━\x1b[90m─\x1b[31m 84%\x1b[0m  $0.14 T-0001"  # T-7531: the recorder's own plan usage
        self.assertEqual(rl.ANSI.sub("", rl.quiet(row)), "ctx 5%  " + " " * 12 + "  $0.14 T-0001")

    def test_the_harness_keeps_true_color(self):
        # T-1209: Claude Code drops to 256 colours whenever TMUX is set unless CLAUDE_CODE_TMUX_TRUECOLOR is; the demo
        # was recorded with every colour on the 256 palette, so the pane's tinted chart wells became neutral gray blocks
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t1209", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        shot.record_server = lambda folder: None  # no tmux server starts here, so there is no pid to record
        seen = []
        shot.tmux = lambda *args, check=True: seen.append(args)
        shot.start(argparse.Namespace(dir=".", cols=10, rows=5, model=None), cmd="true")
        args = seen[-1]
        self.assertIn("CLAUDE_CODE_TMUX_TRUECOLOR=1", args)
        self.assertEqual(args[args.index("CLAUDE_CODE_TMUX_TRUECOLOR=1") - 1], "-e")



class FullPage(ForemanTestCase):
    """T-6029: sampo shot --height H sets the viewport's height and --full captures the whole page, not the fold: a
    live Board's 14 panels showed only 9 in the fixed 1280x800 viewport. A real Chromium, against a page taller than
    it (the PNG's header says how tall each shot is)."""
    TALL = 3000

    def setUp(self):
        super().setUp()
        from helpers import headless_chrome
        self.chrome = headless_chrome()
        self.fm("init")
        self.out = os.path.join(self.tmp, "shots")
        self.tall = os.path.join(self.repo, "tall.html")
        with open(self.tall, "w") as f:  # a stack of panels: the second half starts below the fold
            f.write("<style>body{margin:0}div{height:1000px}</style>"
                    "<div style='background:#c00'></div><div style='background:#0a0'></div>"
                    "<div style='background:#00c'></div>")

    def shoot(self, *args, page=None):
        if not self.chrome:
            self.skipTest("no headless Chromium")
        data = json.loads(self.fm("shot", page or self.tall, "--out", self.out, "--json", *args).stdout)
        return data["pages"]

    def size(self, path):
        from sampo import img
        i = img.info(path)
        return i["width"], i["height"]

    def test_the_viewport_stops_at_the_fold_and_height_moves_the_fold(self):
        [p] = self.shoot("--frames", "0")
        self.assertEqual(self.size(p["shots"][0]), (1280, 800))
        [p] = self.shoot("--frames", "0", "--height", "500")
        self.assertEqual(self.size(p["shots"][0]), (1280, 500))
        [p] = self.shoot("--frames", "0", "--height", "1500", "--width", "600")
        self.assertEqual(self.size(p["shots"][0]), (600, 1500))

    def test_full_is_the_whole_page_whatever_the_viewport(self):
        for extra, want in (([], (1280, 3000)), (["--height", "500"], (1280, 3000)), (["--width", "400"], (400, 3000)),
                            (["--height", "5000"], (1280, 5000))):  # a viewport taller than the page: the viewport
            [p] = self.shoot("--frames", "0", "--full", *extra)
            self.assertEqual(self.size(p["shots"][0]), want, extra)

    def test_full_keeps_the_bottom_of_a_page_whose_height_follows_the_viewport(self):  # T-8008
        """The Board's cards are 28vh tall, clamped to 236-330 px: a page 1190 px tall at the 800 px viewport is 1660
        px once the capture resizes the viewport to fit it. --full measures the page at the size it captures it at,
        so the green last row (the page's end) is in the PNG and the PNG is the 1660 px that was laid out."""
        page = os.path.join(self.repo, "vh.html")
        panels = "".join("<div style='height:clamp(236px,28vh,330px);background:#222'></div>" for _ in range(5))
        with open(page, "w") as f:
            f.write("<style>body{margin:0}</style>" + panels + "<div style='height:10px;background:#0f0'></div>")
        [p] = self.shoot("--frames", "0", "--full", page=page)
        from sampo import img
        i = img.load(p["shots"][0])
        self.assertEqual(i.height, 5 * 330 + 10)
        last = (i.height - 1) * i.width * 4  # the bottom row's first pixel: the green strip, not a panel cut short
        self.assertEqual(i.rgba[last:last + 4], bytes((0, 255, 0, 255)))

    def test_full_says_so_when_a_page_never_settles_under_its_viewport(self):  # T-8008, review round 1
        """A 100vh block with a 10 px strip under it grows by 10 px each time the viewport grows: no height fits it.
        --full stops after FULL_ROUNDS measures and must say its bottom may be cut, not shoot a stale viewport silently."""
        page = os.path.join(self.repo, "vh-grow.html")
        with open(page, "w") as f:
            f.write("<style>body{margin:0}</style><div style='height:100vh;background:#222'></div>"
                    "<div style='height:10px;background:#0f0'></div>")
        [p] = self.shoot("--frames", "0", "--full", page=page)
        self.assertTrue(any("did not settle" in n for n in p["notes"]), p["notes"])

    def test_full_shoots_every_frame_the_poster_and_every_view_whole(self):
        page = os.path.join(self.repo, "spin.html")
        with open(page, "w") as f:
            f.write("<style>@keyframes pulse{from{background:#c00}to{background:#00c}}body{margin:0}"
                    "div{height:2400px;animation:pulse 1.2s linear infinite}</style><div></div>")  # width-proof
        pages = self.shoot("--frames", "3", "--every", "200", "--full", "--width", "500,300", "--scheme", "both",
                           page=page)
        self.assertEqual([os.path.basename(p["folder"]) for p in pages],
                         ["spin-500-light", "spin-500-dark", "spin-300-light", "spin-300-dark"])
        for p in pages:
            names = [os.path.basename(s) for s in p["shots"]]
            self.assertEqual(names[:4], ["viewport.png", "frame-00.png", "frame-01.png", "frame-02.png"])
            self.assertIn("poster.png", names, "the page moves")
            for s in p["shots"]:
                self.assertEqual(self.size(s), (p["width"], 2400), s)

    def test_a_page_shorter_than_the_viewport_is_the_viewport_and_a_huge_one_is_cut_with_a_note(self):
        short = os.path.join(self.repo, "short.html")
        with open(short, "w") as f:
            f.write("<p>hi</p>")
        [p] = self.shoot("--frames", "0", "--full", page=short)
        self.assertEqual(self.size(p["shots"][0]), (1280, 800))
        huge = os.path.join(self.repo, "huge.html")
        with open(huge, "w") as f:
            f.write("<style>body{margin:0}div{height:40000px;background:#c00}</style><div></div>")
        [p] = self.shoot("--frames", "0", "--full", "--width", "800", page=huge)
        w, h = self.size(p["shots"][0])
        self.assertEqual(w, 800)
        self.assertEqual(h, 16384, "cut where one texture ends")
        self.assertTrue(any("40000" in n and "16384" in n for n in p["notes"]), p["notes"])

    def test_a_bad_height_is_refused_before_any_browser(self):
        env = {"FOREMAN_CHROME": "none"}  # no browser: a good height is skipped, a bad one still fails
        for bad in ("0", "-5", "10001", "tall", "", "500,600", "1e3", " "):
            r = self.fm("shot", self.tall, "--height", bad, env=env, check=False)
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn("--height", r.stderr + r.stdout, bad)
        for good in ("1", "10000", " 800 "):
            r = self.fm("shot", self.tall, "--height", good, env=env)
            self.assertEqual(r.returncode, 0, good)
            self.assertIn("skipped", r.stdout)
        r = self.fm("shot", self.tall, "--full", env=env)
        self.assertEqual(r.returncode, 0)

    def test_a_browser_that_cant_say_how_tall_the_page_is_fails_that_page(self):
        # a browser that answers getLayoutMetrics with nothing is a failed page, not a blank or a viewport-sized lie
        import stat
        stub = os.path.join(self.tmp, "chrome")
        with open(stub, "w") as f:
            f.write(f"#!{sys.executable}\n"
                    "import json, os, sys\nbuf = b''\n"
                    "while True:\n    c = os.read(3, 65536)\n    if not c: break\n    buf += c\n"
                    "    while b'\\0' in buf:\n        l, buf = buf.split(b'\\0', 1)\n        m = json.loads(l)\n"
                    "        r = {'targetId': 't'} if m['method'] == 'Target.createTarget' else "
                    "{'sessionId': 's'} if m['method'] == 'Target.attachToTarget' else {}\n"
                    "        os.write(4, json.dumps({'id': m['id'], 'result': r}).encode() + b'\\0')\n"
                    "        if m['method'] == 'Page.navigate':\n"
                    "            os.write(4, json.dumps({'method': 'Page.loadEventFired', 'params': {}}).encode() + b'\\0')\n")
        os.chmod(stub, stat.S_IRWXU)
        r = self.fm("shot", self.tall, "--out", self.out, "--full", "--frames", "0", "--json",
                    env={"FOREMAN_CHROME": stub}, check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("content size", json.loads(r.stdout)["failed"][0]["error"])


class ConsoleErrors(ForemanTestCase):
    """T-3759: sampo shot names what the page logged as an error while it loaded and shot (console.error, an uncaught
    exception, a failed request), with the screenshot: a generated page whose script throws still paints, so the
    picture alone can't catch it. A real Chromium, a page with one of each, and a clean one."""

    def setUp(self):
        super().setUp()
        from helpers import headless_chrome
        self.chrome = headless_chrome()
        self.fm("init")
        self.out = os.path.join(self.tmp, "shots")
        self.bad = os.path.join(self.repo, "bad.html")
        with open(self.bad, "w") as f:
            f.write("<p>still paints</p><script>console.error('boom from console')</script>"
                    "<script>throw new Error('uncaught boom')</script><img src='missing.png'>")
        self.clean = os.path.join(self.repo, "clean.html")
        with open(self.clean, "w") as f:
            f.write("<p>fine</p><script>console.log('just a log')</script>")

    def shoot(self, *args, page=None, out=None, json_out=True):
        if not self.chrome:
            self.skipTest("no headless Chromium")
        flags = ["--json"] if json_out else []
        r = self.fm("shot", page or self.bad, "--out", out or self.out, "--frames", "0", *flags, *args, check=False)
        return r, (json.loads(r.stdout)["pages"] if json_out else None)

    def test_each_error_the_page_logged_is_named_with_its_kind(self):
        r, [p] = self.shoot()
        self.assertEqual(r.returncode, 0, r.stderr)
        found = {(c["kind"], c["text"]) for c in p["console"]}
        self.assertTrue(any(k == "error" and "boom from console" in t for k, t in found), found)
        self.assertTrue(any(k == "exception" and "uncaught boom" in t for k, t in found), found)
        self.assertTrue(any(c["kind"] == "failed" and "missing.png" in str(c["url"]) for c in p["console"]), found)
        self.assertTrue(os.path.exists(p["shots"][0]))  # the screenshot is still there with them

    def test_a_clean_page_logs_none(self):
        r, [p] = self.shoot(page=self.clean)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(p["console"], [])

    def test_the_terminal_line_says_how_many_and_quotes_them(self):
        r, _ = self.shoot(json_out=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("note: console: 3 logged errors", r.stdout)
        self.assertIn('"boom from console" (error)', r.stdout)

    def test_a_logged_error_is_a_report_and_does_not_fail_a_diff(self):
        base = os.path.join(self.tmp, "base")
        self.shoot(out=base)  # the baseline: the same page, shot the same way
        r, [p] = self.shoot("--diff", base, out=os.path.join(self.tmp, "again"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(p["console"])

    def test_more_than_the_cap_says_how_many_were_left_out(self):
        many = os.path.join(self.repo, "many.html")
        with open(many, "w") as f:
            f.write("".join(f"<img src='missing{i}.png'>" for i in range(55)))
        r, [p] = self.shoot(page=many)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(p["console"]), 50)
        self.assertEqual(p["console_more"], 5)
        r, _ = self.shoot(page=many, json_out=False)
        self.assertIn("note: console: 55 logged errors", r.stdout)


class ProofGuard(unittest.TestCase):
    """T-11582: in a proof a shot's requests obey flow's rule before it navigates; an ordinary shot is unchanged."""

    class Browser:
        def __init__(self):
            self.on, self.sid, self.sent = {}, "s1", []

        def call(self, method, sid, **params):
            self.sent.append((method, params))
            return {}

        send = call

    def paused(self, b, url, kind="Script"):
        b.on["Fetch.requestPaused"]({"requestId": url, "request": {"url": url}, "resourceType": kind})
        return [(m, p["requestId"]) for m, p in b.sent if m.startswith("Fetch.") and m != "Fetch.enable"][-1]

    def test_a_proof_fails_another_loopback_port_and_keeps_its_own_origin(self):
        from sampo import shot
        b = self.Browser()
        with mock.patch.dict(os.environ, {"FOREMAN_PROOF_ORIGIN": "http://localhost:8000"}):
            shot._proof_guard(b)
            self.assertEqual(self.paused(b, "http://localhost:9000/a.js"),
                             ("Fetch.failRequest", "http://localhost:9000/a.js"))
            self.assertEqual(self.paused(b, "http://localhost:8000/b.css", "Stylesheet"),
                             ("Fetch.continueRequest", "http://localhost:8000/b.css"))

    def test_an_ordinary_shot_installs_no_guard(self):
        from sampo import shot
        b = self.Browser()
        with mock.patch.dict(os.environ):
            os.environ.pop("FOREMAN_PROOF_ORIGIN", None)
            shot._proof_guard(b)
        self.assertEqual(b.sent, [], "no Fetch.enable, nothing held")
        self.assertEqual(b.on, {})


class Trust(unittest.TestCase):
    """T-1032: the harness stalled at Claude Code's folder-trust prompt on every new folder (each demo recording); it
    answers it itself, but only for a folder Foreman made (a temp or scratch folder, its own repo): trusting a cloned
    repo would let that repo's hooks run."""

    def load(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("shot_t1032", SHOT)
        shot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shot)
        return shot

    def test_it_answers_for_a_folder_foreman_made_and_never_for_others(self):
        import tempfile
        import types
        shot = self.load()
        sent, screens = [], []

        def tmux(*args, check=True):
            if args[0] == "capture-pane":
                return types.SimpleNamespace(stdout=screens.pop(0) if screens else "❯ ", returncode=0)
            sent.append(args)
            return types.SimpleNamespace(stdout="", returncode=0)
        shot.tmux = tmux
        from unittest import mock
        nap = mock.patch.object(shot.time, "sleep", lambda s: None)  # review: never the whole test process's sleep
        nap.start()
        self.addCleanup(nap.stop)
        dialog = "Quick safety check: Is this a project you created or one you trust?\n❯ No, exit\n  Yes, I trust this folder"
        with tempfile.TemporaryDirectory() as d:
            screens[:] = [dialog, "❯ "]
            self.assertTrue(shot.answer_trust(d, wait=2))
            self.assertTrue(any("Enter" in a for a in sent), sent)
        sent.clear()
        screens[:] = [dialog]
        self.assertFalse(shot.answer_trust("/srv/someone-elses-clone", wait=2))
        self.assertEqual(sent, [])
        screens[:] = ["❯ "]  # no dialog: nothing pressed
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(shot.answer_trust(d, wait=1))
        self.assertEqual(sent, [])
        with tempfile.TemporaryDirectory() as d:  # a repo cloned into /tmp with its own Claude Code config
            os.makedirs(os.path.join(d, ".claude"))
            screens[:] = [dialog]
            self.assertFalse(shot.answer_trust(d, wait=2))
        self.assertEqual(sent, [])

    def test_the_live_recorder_trusts_only_through_the_shared_check(self):
        # T-1034: demo/record_live.py pressed Down/Enter on the trust prompt for any folder, a cloned --repo included
        with open(os.path.join(os.path.dirname(SHOT), "..", "..", "..", "demo", "record_live.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertIn("shot.answer_trust(", src)
        self.assertNotIn('"Down")', src)


class SharedKey(unittest.TestCase):
    """T-3631: shared() keys its one browser by (path, args, env): a caller that passes other args or env gets its own
    browser, one that passes the same ones reuses it. The launch is faked; the key is what is under test."""

    def setUp(self):
        from unittest import mock
        from sampo import shot
        self.shot = shot
        self.launched = []
        shot._SHARED.clear()
        self.addCleanup(shot._SHARED.clear)
        launched = self.launched

        class FakeBrowser:
            def __init__(self, path, size, scale=1, reduced=False, env=None, args=()):
                launched.append((path, tuple(args), None if env is None else tuple(sorted(env.items()))))
                self.leased, self.on, self.events, self.sid = False, {}, set(), "s"

            def call(self, method, *a, **k):
                return {"browserContextId": "c", "targetId": "t", "sessionId": "s"}

            def emulate(self, *a, **k):
                pass

            def close(self):
                pass

        patch = mock.patch.object(shot, "Browser", FakeBrowser)
        patch.start()
        self.addCleanup(patch.stop)

    def lease(self, **kw):
        self.shot.shared("/bin/chromium", (800, 600), **kw).close()

    def test_the_same_path_args_and_env_reuse_one_browser(self):
        self.lease(args=("--no-network",), env={"LANG": "C"})
        self.lease(args=("--no-network",), env={"LANG": "C"})
        self.assertEqual(len(self.launched), 1, self.launched)

    def test_a_different_env_starts_its_own_browser(self):
        self.lease(args=(), env={"LANG": "C"})
        self.lease(args=(), env={"LANG": "fr_FR"})
        self.assertEqual(len(self.launched), 2, self.launched)

    def test_different_args_start_their_own_browser(self):
        self.lease(args=("--no-network",))
        self.lease(args=())
        self.assertEqual(len(self.launched), 2, self.launched)

    def test_the_launch_gets_the_args_and_env_it_was_keyed_on(self):
        self.lease(args=("--no-network",), env={"LANG": "C"})
        self.assertEqual(self.launched, [("/bin/chromium", ("--no-network",), (("LANG", "C"),))])

    def test_callers_with_no_args_or_env_keep_sharing_one_browser(self):
        self.lease()
        self.lease()
        self.assertEqual(len(self.launched), 1, self.launched)
