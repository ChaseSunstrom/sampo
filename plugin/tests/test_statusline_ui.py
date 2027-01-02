"""The line under the prompt (T-0092): one clean Foreman layout by default — a session line (model, folder, branch,
context, rate limits, cost) and a Foreman line; when a ui mod draws its band, the session line stands alone (T-12891:
the band names the task and its steps, so the line does not repeat them); the old stack (your original command,
claude-hud, two Foreman lines) only when opted in."""
import json
import os
import re
import subprocess
import time

from helpers import CLEAN_READER, ForemanTestCase

from sampo import core as c

STATUSLINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks", "statusline")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


class StatuslineUi(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "reproduce",
                "--step", "fix", "--focus")
        self.uhome = os.path.join(self.tmp, "uhome")
        os.makedirs(os.path.join(self.uhome, ".claude"))
        self.manifest(statusLine_original={"type": "command", "command": "echo OLD-LINE"}, statusline_hud=False)

    def manifest(self, **kw):
        c.write_atomic(os.path.join(self.home, "state", "install-manifest.json"), json.dumps(kw))

    def settings(self, **kw):
        with open(os.path.join(self.uhome, ".claude", "settings.json"), "w") as f:
            json.dump(kw, f)

    def run_line(self, columns="160", extra=None, **terminal):
        payload = {"session_id": "s-ui", "cwd": self.repo, "model": {"display_name": "Opus 5.5"},
                   "workspace": {"current_dir": self.repo, "project_dir": self.repo},
                   "cost": {"total_cost_usd": 12.89, "total_lines_added": 737, "total_lines_removed": 31},
                   "context_window": {"used_percentage": 31, "context_window_size": 1000000},
                   "rate_limits": {"five_hour": {"used_percentage": 5, "resets_at": 4102444800},
                                   "seven_day": {"used_percentage": 25, "resets_at": 4102444800}}}
        payload.update(extra or {})
        env = dict(os.environ, FOREMAN_HOME=self.home, HOME=self.uhome, COLUMNS=columns)
        for key in ("CLAUDE_CONFIG_DIR", "COLORFGBG", "SAMPO_TERMINAL", "NO_COLOR"):
            env.pop(key, None)
        env.update(terminal)
        p = subprocess.run([STATUSLINE], input=json.dumps(payload), capture_output=True, text=True, env=env,
                           timeout=15, cwd=self.repo)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.rstrip("\n").split("\n")

    def test_effort_and_cache_show_only_when_the_payload_carries_them(self):  # T-6803: a bool or a missing field is not shown
        self.assertNotIn("cache", ANSI.sub("", self.run_line()[0]))
        full = ANSI.sub("", self.run_line(extra={"effort": {"level": "high"}, "prompt_cache": {"hit_ratio": 0.93}})[0])
        self.assertIn("high", full)
        self.assertIn("cache 93%", full)
        odd = ANSI.sub("", self.run_line(extra={"effort": "high", "prompt_cache": {"hit_ratio": True}})[0])
        self.assertNotIn("high", odd)
        self.assertNotIn("cache", odd)

    def test_a_level_that_is_no_text_or_a_ratio_outside_0_to_1_shows_nothing(self):  # T-5454: failure cases; nothing is guessed
        plain = ANSI.sub("", self.run_line()[0])  # the same payload without either field: the line it must match
        cached = ANSI.sub("", self.run_line(extra={"prompt_cache": {"hit_ratio": 0.93}})[0])
        for effort in ({"level": 5}, {"level": "   "}, {"level": None}, {}):
            with self.subTest(effort=effort):
                line = ANSI.sub("", self.run_line(extra={"effort": effort, "prompt_cache": {"hit_ratio": 0.93}})[0])
                self.assertEqual(line, cached)
        for cache in ({"hit_ratio": 1.5}, {"hit_ratio": -0.1}, {"hit_ratio": float("nan")}, {"hit_ratio": "0.9"}):
            with self.subTest(cache=cache):
                line = ANSI.sub("", self.run_line(extra={"effort": {"level": 5}, "prompt_cache": cache})[0])
                self.assertEqual(line, plain)

    def test_the_cache_shows_its_ratio_while_warm_and_says_cold_once_expired(self):  # T-5454: the payload is a snapshot; its expires_at is not
        now = time.time()
        for said, shown in (({"warm": True, "expires_at": now + 600}, "93%"), ({"warm": True, "expires_at": now - 5}, "cold"),
                            ({"warm": False, "expires_at": None}, "cold"), ({"warm": True}, "93%"), ({}, "93%"), ({"warm": "yes"}, "93%")):
            with self.subTest(said=said):
                raw = self.run_line(extra={"prompt_cache": {"hit_ratio": 0.93, **said}})[0]
                self.assertEqual(re.search(r"cache (\S+)", ANSI.sub("", raw)).group(1), shown)
                if shown == "cold":  # the one to act on: a colour that nothing else on the line has
                    tone = re.search(r"(\x1b\[[0-9;]*m)cold", raw).group(1)
                    self.assertEqual(raw.count(tone), 1, ascii(raw))
        line = self.run_line(extra={"prompt_cache": {"hit_ratio": 0, "warm": False, "caching_observed": False}})[0]
        self.assertNotIn("cache", ANSI.sub("", line), "a session with no caching has no ratio to show")
        with open(os.path.join(self.home, "state", "sessions", "s-ui.json")) as f:
            self.assertIsNone(json.load(f)["cache_hit_ratio"], "nor has sampo watch, which reads the snapshot")
        line = self.run_line(extra={"prompt_cache": {"warm": False, "expires_at": None}})[0]  # cold needs no ratio to be said
        self.assertIn("cache cold", ANSI.sub("", line))

    def test_a_narrow_line_loses_effort_and_cache_before_the_cost(self):  # T-5454 review
        extra = {"effort": {"level": "high"}, "prompt_cache": {"hit_ratio": 0.93}}
        full = ANSI.sub("", self.run_line(columns="400", extra=extra)[0]).rstrip()
        self.assertRegex(full, r"\$[\d.]+.*high  cache 93%$")
        narrow = ANSI.sub("", self.run_line(columns=str(len(full) - 8), extra=extra)[0])
        self.assertIn("$", narrow)
        self.assertNotIn("cache 93%", narrow)

    def test_no_outside_text_reaches_the_terminal_with_its_control_bytes(self):  # T-5454: payload, .git/HEAD and the brief alike
        with open(os.path.join(self.repo, ".git", "HEAD"), "w") as f:
            f.write("ref: refs/heads/br\x1b[2Janch\n")
        self.fm("task", "new", "Odd step", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "go\x1b[2Jing", "--focus")
        out = "\n".join(self.run_line(columns="400", extra={"model": {"display_name": "Op\x1b]0;evil\x07us\u00a05"},
                                                            "effort": {"level": "hi\x1b[2J\ufe0fgh"}}))
        text = ANSI.sub("", out)  # what is left once the line's own colours are out
        self.assertFalse([ch for ch in text if ch in "\x1b\x07\ufe0f"], ascii(text))
        for shown in ("Op]0;evilus\u00a05", "br[2Janch", "hi[2Jgh"):
            self.assertIn(shown, text)

    def test_a_lone_surrogate_costs_neither_the_line_nor_the_snapshot(self):  # T-5454: a folder name that is no UTF-8 reads as one
        text = ANSI.sub("", self.run_line(extra={"model": {"display_name": "Op\ud83dus"}, "effort": {"level": "hi\udc80gh"}})[0])
        self.assertIn("Op?us", text)
        self.assertIn("hi?gh", text)
        self.assertTrue(os.path.isfile(os.path.join(self.home, "state", "sessions", "s-ui.json")))

    def test_a_branch_name_that_is_no_utf_8_costs_neither_the_line_nor_the_snapshot(self):  # T-5454: git takes any byte in one
        with open(os.path.join(self.repo, ".git", "HEAD"), "wb") as f:
            f.write(b"ref: refs/heads/caf\xe9-bar\n")
        self.assertIn("caf\ufffd-bar", ANSI.sub("", self.run_line()[0]))
        self.assertTrue(os.path.isfile(os.path.join(self.home, "state", "sessions", "s-ui.json")))
        real = os.path.join(os.fsencode(self.home), b"git\xe9dir")  # a worktree's .git names its folder, which may hold any byte too
        os.rename(os.path.join(self.repo, ".git"), real)
        with open(os.path.join(self.repo, ".git"), "wb") as f:
            f.write(b"gitdir: " + real + b"\n")
        self.assertIn("caf\ufffd-bar", ANSI.sub("", self.run_line()[0]))

    def test_snapshot_carries_the_effort_level_for_fm_watch(self):  # T-5454: the snapshot keeps effort next to the cache ratio
        self.run_line(extra={"effort": {"level": "high"}, "prompt_cache": {"hit_ratio": 0.93}})
        with open(os.path.join(self.home, "state", "sessions", "s-ui.json")) as f:
            snap = json.load(f)
        self.assertEqual((snap["effort_level"], snap["cache_hit_ratio"]), ("high", 0.93))

    def test_the_snapshot_counts_the_context_tokens_and_the_drive_reads_them(self):  # T-14170: the percent is of the compaction window
        from sampo import hooks
        usage = {"input_tokens": 1000, "output_tokens": 9000, "cache_creation_input_tokens": 4000, "cache_read_input_tokens": 370000}
        path = os.path.join(self.home, "state", "sessions", "s-ui.json")
        for current, tokens, read in ((usage, 375000, 375000), (None, None, 500000), ("odd", None, 500000)):
            with self.subTest(current=current):
                self.run_line(extra={"context_window": {"used_percentage": 50, "context_window_size": 1000000,
                                                        "current_usage": current}})
                with open(path) as f:
                    self.assertEqual(json.load(f)["context_tokens"], tokens)
                self.assertEqual(hooks._context("s-ui"), (50, read))

    def test_a_field_that_is_no_object_costs_neither_the_line_nor_the_snapshot(self):  # T-6803: hit_ratio was read off a string
        path = os.path.join(self.home, "state", "sessions", "s-ui.json")
        odd = [{field: "odd"} for field in ("prompt_cache", "effort", "cost", "context_window", "model", "rate_limits")]
        for extra in (*odd, {"rate_limits": {"seven_day": "odd"}}):
            with self.subTest(extra=extra):
                if os.path.exists(path):
                    os.remove(path)
                lines = self.run_line(extra=extra)
                self.assertEqual(len(lines), 2, lines)
                with open(path) as f:
                    self.assertEqual(json.load(f)["session_id"], "s-ui")

    def test_default_is_one_session_line_and_one_foreman_line_in_true_color(self):
        self.fm("task", "step", "T-0001", "done", "1", "--evidence", "repro.sh", "fails as reported")
        raw = self.run_line()
        lines = [ANSI.sub("", l) for l in raw]
        self.assertEqual(len(lines), 2, lines)
        self.assertNotIn("OLD-LINE", "\n".join(lines), "the old stack is opt-in now")
        for needle in ("Opus 5.5", os.path.basename(self.repo), "ctx", "31%", "7d", "25%", "$12.89",
                       "+737", "−31"):
            self.assertIn(needle, lines[0])
        # T-12891: the line's shape — one 6-cell context bar, the branch after a dim dot (⎇ drew over the space before
        # it in some fonts), and the rate windows as bare numbers: one gauge is a bar, the windows are not
        self.assertIn("ctx ━━──── 31%", lines[0])
        self.assertIn("· main", lines[0])
        self.assertNotIn("⎇", lines[0])
        self.assertNotIn("5h", lines[0], "the 5-hour window is not shown (T-3848)")
        self.assertIn("7d 25%", lines[0])
        self.assertNotIn("7d ━", lines[0])
        for needle in ("⊖ T-0001", "FIX · small", "executing", "━━━━━─────", "step 2/2", "fix", "audits 0/1", "q0 in0", "standard",
                       "guard on"):
            self.assertIn(needle, lines[1])
        self.assertIn("\x1b[38;2;", raw[0], "true color, not the old plain text")

    def test_the_old_stack_comes_back_when_opted_in(self):
        self.manifest(statusLine_original={"type": "command", "command": "echo OLD-LINE"}, statusline_hud=False,
                      statusline_layout="stack")
        lines = self.run_line()
        self.assertEqual(lines[0], "OLD-LINE")

    def test_with_a_ui_mod_on_the_session_line_stands_alone(self):  # T-12891
        # the band and the pane name the task and its steps; a chip here said it a third time (the user: nothing
        # duplicated between the line and the band), so the mod-on line is the session line alone
        self.settings(enabledPlugins={"sampo-ui@sampo": True})
        lines = [ANSI.sub("", l) for l in self.run_line()]
        self.assertEqual(len(lines), 1, lines)
        self.assertNotIn("⊖", lines[0], "no chip: the band says the task")
        self.assertNotIn("T-0001", lines[0], "the line does not repeat the band's task")
        for needle in ("Opus 5.5", "ctx", "31%"):
            self.assertIn(needle, lines[0])

    def test_T_3032_light_terminal_detection_and_explicit_overrides(self):
        gold = "\x1b[38;2;255;194;77m"
        for opts in ({}, {"COLORFGBG": "15;0"}, {"COLORFGBG": "0;" + "8" * 5000},
                     {"SAMPO_TERMINAL": "dark", "COLORFGBG": "0;15"}):
            self.assertIn(gold, self.run_line(**opts)[1], opts)
        for opts in ({"COLORFGBG": "0;15"}, {"COLORFGBG": "0;default;7"},
                     {"SAMPO_TERMINAL": " Light ", "COLORFGBG": "15;0"}):
            lines = self.run_line(**opts)
            self.assertEqual(len(lines), 2)
            for line in lines:
                self.assertNotIn(gold, line, opts)
                self.assertIn("\x1b[38;2;143;90;0m", line, opts)
        self.assertNotIn("\x1b[", "".join(self.run_line(NO_COLOR="1", SAMPO_TERMINAL="light")))

    def test_narrow_terminals_get_a_cut_line_not_a_wrapped_one(self):
        for line in self.run_line(columns="40"):
            self.assertLessEqual(len(ANSI.sub("", line)), 40)

    def test_a_genesis_tower_shows_its_stage_amber_when_it_cant_go_on(self):  # T-2118
        from sampo import rune
        p = c.find_project(self.repo)
        # T-6589: a gen-0 with no capability is 'fatal' (no seed can be written from it), so this one names one; a
        # capability with no exam words (no 'bug'-like kind) goes straight to the seed step, not the spec step (T-2100)
        rune.init(p, b"go\n\n## 2. The capability spec\n\n1. **Taste.** Picks good names.\n\n## 3. The tower\n")
        c.regen_views(p)
        self.assertIn("⌂ gen 1 · seed", ANSI.sub("", self.run_line("300")[1]))
        seed = os.path.join(self.tmp, "seed.md")
        with open(seed, "w") as f:
            f.write("# Seed\n\nnothing filed\n")
        # the put itself refreshes status.json; T-2166: CLEAN_READER makes its cold read pass
        self.fm("genesis", "put", "gen-1/seed.md", "--file", seed,
                env={"PATH": CLEAN_READER + os.pathsep + os.environ["PATH"]})
        raw = self.run_line("300")[1]
        self.assertIn("⌂ gen 1 · fatal", ANSI.sub("", raw))
        self.assertIn("\x1b[38;2;200;220;90m⌂", raw)  # WARN: the forge's warning (T-2876)

    def test_regen_views_writes_the_structured_status(self):
        with open(os.path.join(c.find_project(self.repo).dir, "status.json"), encoding="utf-8") as stream:
            st = json.load(stream)
        self.assertEqual(st["active"]["id"], "T-0001")
        self.assertEqual((st["active"]["done"], st["active"]["total"], st["active"]["step"]), (0, 2, "reproduce"))
        self.assertEqual((st["queue"], st["inbox"], st["autonomy"]), (0, 0, "standard"))

    def test_gating_uses_only_the_cached_highest_count_and_keeps_the_guard(self):
        p = c.find_project(self.repo)
        sd = c.state_dict(p)
        self.assertNotIn("Gating", ANSI.sub("", self.run_line("300")[1]))
        sd["gating"] = [{"id": "T-0015", "gates": 81, "why": "blocked", "days": 1},
                        {"id": "T-0016", "gates": 34, "why": "untouched", "days": 5}]
        st = c.status_dict(sd)
        self.assertEqual(st["gating"], {"id": "T-0015", "gates": 81, "more": 1})
        path = os.path.join(p.dir, "status.json")
        c.write_atomic(path, json.dumps(st))
        lines = self.run_line("300")
        self.assertEqual(len(lines), 2)
        line = ANSI.sub("", lines[1])
        self.assertIn("Gating: T-0015 gates 81 open +1", line)
        self.assertIn("guard on", line)
        self.assertNotIn("T-0016", line)
        for bad in ({"id": "T-42\nsecret", "gates": 21, "more": 0}, {"id": "T-42", "gates": True}, []):
            c.write_atomic(path, json.dumps(dict(st, gating=bad)))
            line = ANSI.sub("", self.run_line("300")[1])
            self.assertIn("guard on", line)
            self.assertNotIn("Gating", line)

    def test_a_failing_snapshot_or_odd_columns_never_costs_the_lines(self):
        sessions = os.path.join(self.home, "state", "sessions")
        os.makedirs(os.path.dirname(sessions), exist_ok=True)
        if os.path.isdir(sessions):
            os.rename(sessions, sessions + ".bak")
        with open(sessions, "w") as f:  # a file where the snapshot dir should be: every snapshot write fails
            f.write("x")
        lines = [ANSI.sub("", l) for l in self.run_line(columns="abc")]
        self.assertEqual(len(lines), 2, lines)
        self.assertIn("⊖ T-0001", lines[1])


class Palette(ForemanTestCase):
    """Check the actual text and graphic colours chosen at startup on both backgrounds."""

    def colours(self, theme="dark"):
        import runpy
        import sys
        from unittest import mock
        with mock.patch("sampo.py.reexec"), mock.patch.dict(os.environ, SAMPO_TERMINAL=theme), \
                mock.patch.object(sys, "path", list(sys.path)):
            return runpy.run_path(STATUSLINE)

    @staticmethod
    def contrast(a, b):
        def lum(x):
            ch = [((x >> s) & 255) / 255 for s in (16, 8, 0)]
            ch = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in ch]
            return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
        hi, lo = sorted((lum(a), lum(b)), reverse=True)
        return (hi + 0.05) / (lo + 0.05)

    def test_dim_text_and_the_track_read_on_dark_and_light_terminals(self):
        c_ = self.colours()
        dark, white = 0x1E1E1E, 0xFFFFFF
        self.assertGreaterEqual(self.contrast(c_["DIM"], dark), 4.5)
        self.assertGreaterEqual(self.contrast(c_["DIM"], white), 3)
        self.assertGreaterEqual(self.contrast(c_["TRACK"], dark), 3)
        self.assertEqual(c_["ACCENT"], 0xFFC24D, "the forge's gold, as the pane")

    def test_T_3032_light_terminal_text_and_track_contrast(self):
        palette = self.colours("light")
        for name in ("ACCENT", "ACCENT2", "OK", "WARN", "ERR", "DIM", "BRANCH", "TRACK"):
            self.assertGreaterEqual(self.contrast(palette[name], 0xFFFFFF), 3 if name == "TRACK" else 4.5, name)
