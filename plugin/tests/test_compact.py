"""T-0783: big Bash outputs reach the model as head, failure lines and tail, with the full text one Read away."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "hooks", "compact")


def run(stdout, stderr="", state=None, **extra):
    with tempfile.TemporaryDirectory() as home:
        pl = dict({"session_id": "s-1", "tool_name": "Bash", "tool_input": {"command": "pytest"}, "cwd": home,
                   "hook_event_name": "PostToolUse", "tool_response": {"stdout": stdout, "stderr": stderr,
                                                                      "interrupted": False, "isImage": False}}, **extra)
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_STATE"}
        env.update(FOREMAN_HOME=home, **({"FOREMAN_STATE": state} if state else {}))
        p = subprocess.run([sys.executable, SCRIPT], input=json.dumps(pl), capture_output=True, text=True, timeout=30,
                           env=env)
        out = json.loads(p.stdout)["hookSpecificOutput"]["updatedToolOutput"] if p.stdout.strip() else None
        full = None
        if out:
            m = re.search(r"full output: ([^\s\]]+)", out["stdout"] + out["stderr"])
            if m:
                with open(m.group(1)) as f:
                    full = f.read()
        return p.returncode, out, full


class Compact(unittest.TestCase):
    def test_input_that_is_no_object_passes_with_no_output_and_no_traceback(self):  # T-10392: null or a list met pl.get
        for raw in ("null", "[]", '["Bash"]', '"text"', "7", "", '{"tool_name": "Bash", "tool_resp'):
            with self.subTest(raw=raw), tempfile.TemporaryDirectory() as home:
                env = {k: v for k, v in os.environ.items() if k != "FOREMAN_STATE"}
                p = subprocess.run([sys.executable, SCRIPT], input=raw, capture_output=True, text=True, timeout=30,
                                   env=dict(env, FOREMAN_HOME=home))
                self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""))

    def test_a_big_failing_run_keeps_every_failure_line(self):
        lines = [f"tests/test_mod.py::test_{i} PASSED" for i in range(600)]
        lines[300] = "tests/test_mod.py::test_300 FAILED - AssertionError: 2 != 3"
        lines[450] = "E   Traceback (most recent call last):"
        lines.append("==== 1 failed, 599 passed in 3.2s ====")
        text = "\n".join(lines) + "\n"
        code, out, full = run(text)
        self.assertEqual(code, 0)
        self.assertLess(len(out["stdout"]), 8000)
        for must in ("test_300 FAILED", "Traceback", "1 failed, 599 passed", "test_0 PASSED"):
            self.assertIn(must, out["stdout"])
        self.assertEqual(full, text, "the full text is one Read away")
        self.assertEqual((out["interrupted"], out["isImage"]), (False, False))

    def test_small_interrupted_and_image_outputs_are_left_alone(self):
        self.assertIsNone(run("ok\n")[1])
        self.assertIsNone(run("x\n" * 20000, tool_response={"stdout": "x\n" * 20000, "stderr": "", "interrupted": True,
                                                           "isImage": False})[1])
        self.assertIsNone(run("", tool_name="Read")[1])

    def test_a_failure_deep_in_a_long_line_survives(self):
        # measured on 30 days of real outputs: minified bundles and wide tables put the failure word past the cut
        line = "x" * 9000 + " TypeError: cannot read properties of undefined " + "y" * 9000
        code, out, full = run(line + "\nok\n")
        self.assertIn("TypeError: cannot read properties", out["stdout"])
        self.assertLess(len(out["stdout"]), 2000)
        self.assertEqual(full, line + "\nok\n")

    def test_a_pipe_in_the_file_token_is_not_an_explicit_read(self):  # T-8132: cat a|b reads no file, so it's cut
        text = "\n".join(f"line {i} " + "x" * 80 for i in range(300))  # 300 lines: an explicit read would pass whole
        self.assertIsNone(run(text, tool_input={"command": "cat a"})[1], "a plain file read passes whole")
        for cmd in ("cat a|b", "cat a&b", "cat a;ls", "cat a>b", "cat a<b", "sed -n 1,5p a|b"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(run(text, tool_input={"command": cmd})[1], "a pipe or redirect makes no read")

    def test_a_newline_ends_the_read_so_a_second_command_is_not_passed_whole(self):  # T-14068: bash runs each line
        text = "\n".join(f"line {i} " + "x" * 80 for i in range(300))
        for cmd in ("cat\nls", "sed -n 1,5p\nls"):  # each reads as one file token of the second line, before the fix
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(run(text, tool_input={"command": cmd})[1], "two lines are two commands")

    def test_a_tool_input_that_is_no_object_is_compacted_as_any_output(self):  # T-8157: a string there raised a traceback
        text = "\n".join(f"line {i} " + "x" * 80 for i in range(300))
        for odd in ("cat a", None, ["cat a"], 5):
            with self.subTest(odd=odd):
                code, out, full = run(text, tool_input=odd)
                self.assertEqual((code, full), (0, text))

    def test_stderr_failures_survive_too(self):
        code, out, _ = run("\n".join(f"line {i}" for i in range(3000)), stderr="fatal: not a git repository\n")
        self.assertIn("fatal: not a git repository", out["stdout"] + out["stderr"])

    def test_state_dir_write_errors_and_no_false_footer(self):
        # T-0821 (round-1 review): FOREMAN_STATE moves Foreman's state, so the full text goes there; a folder it can't
        # write leaves the output untouched instead of crashing the hook; nothing cut claims no cut
        big = "\n".join(f"line {i}" for i in range(3000))
        with tempfile.TemporaryDirectory() as state:
            code, out, full = run(big, state=state)
            self.assertEqual(full, big)
            self.assertIn(os.path.join(os.path.realpath(state), "outputs", "s-1"),
                          os.path.realpath(re.search(r"full output: ([^\s\]]+)", out["stdout"]).group(1)))
            blocker = os.path.join(state, "file")
            open(blocker, "w").close()
            p = run(big, state=os.path.join(blocker, "state"))
            self.assertEqual((p[0], p[1]), (0, None), "can't write: the output passes through")
        wide = "\n".join("w" * 300 for _ in range(50))  # over the limit in few lines, none past WIDE
        code, out, _ = run(wide)
        self.assertNotIn("cut", out["stdout"])
        self.assertTrue(out["stdout"].startswith(wide))

    def test_a_lone_surrogate_doesnt_crash_the_hook(self):
        # T-0839 (round-2 review): json accepts \ud800; writing it as utf-8 raised, past the OSError pass-through
        code, out, full = run("line\n" * 2000 + "bad \ud800 char\n")
        self.assertEqual(code, 0)
        self.assertIn("bad", full)

    def test_a_runaway_output_is_saved_as_its_head_and_tail(self):
        # T-0824 (round 2): the full text had no size cap, so one runaway command could fill the disk
        huge = "first line\n" + "x" * 99 + "\n" + ("y" * 99 + "\n") * 30000 + "last line\n"
        code, out, full = run(huge)
        self.assertLess(len(full), len(huge))
        self.assertLessEqual(len(full), 2_100_000)
        self.assertTrue(full.startswith("first line") and full.endswith("last line\n"))
        self.assertIn("characters cut", full)


class OtherTools(unittest.TestCase):
    """T-6945, T-7041: Claude Code keeps a rewrite only in the shape the tool returned (docs/en/hooks), so each keeps its own."""
    BIG = "\n".join(f"src/mod_{i}.py:{i}:    value_{i} = compute(value_{i - 1}, scale={i})" for i in range(400))

    def result(self, tool, response):
        with tempfile.TemporaryDirectory() as home:
            env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_STATE", "SAMPO_STATE")}
            p = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, timeout=30,
                               input=json.dumps({"session_id": "s-1", "tool_name": tool, "tool_input": {}, "cwd": home,
                                                 "tool_response": response}), env=dict(env, FOREMAN_HOME=home))
            self.assertEqual((p.returncode, p.stderr), (0, ""))
            saved = []
            for folder, _, files in os.walk(os.path.join(home, "state", "outputs")):
                for f in files:
                    with open(os.path.join(folder, f)) as fh:
                        saved.append(fh.read())
            return json.loads(p.stdout)["hookSpecificOutput"]["updatedToolOutput"] if p.stdout.strip() else None, saved

    def test_a_big_grep_keeps_its_shape_and_its_full_text_is_saved(self):
        given = {"mode": "content", "numFiles": 0, "filenames": [], "content": self.BIG, "numLines": 400, "totalLines": 400}
        out, saved = self.result("Grep", given)
        self.assertEqual({k: v for k, v in out.items() if k != "content"}, {k: v for k, v in given.items() if k != "content"})
        self.assertLess(len(out["content"]), len(self.BIG) // 2)
        self.assertIn("sampo out ", out["content"])
        self.assertEqual(saved, [self.BIG])

    def test_a_big_mcp_text_is_cut_in_a_string_and_in_its_own_block_only(self):
        self.assertIn("sampo out ", self.result("mcp__docs__read", self.BIG)[0])
        image, small = {"type": "image", "source": {"data": "x"}}, {"type": "text", "text": "ok"}
        out, _ = self.result("mcp__docs__read", [small, {"type": "text", "text": self.BIG}, image])
        self.assertEqual((out[0], out[2], out[1]["type"]), (small, image, "text"))
        self.assertIn("lines omitted", out[1]["text"])

    def test_what_is_not_cut(self):
        key = self.BIG + "\n-----BEGIN RSA PRIVATE " + "KEY-----\nabc"
        for tool, response in (("Grep", {"mode": "files_with_matches", "filenames": ["a"] * 5000}),
                               ("Grep", {"mode": "content", "content": self.BIG[:9000]}), ("Grep", "text"),
                               ("mcp__plugin_sampo_sampo__logs", self.BIG), ("mcp__docs__read", key),
                               ("mcp__docs__read", {"rows": self.BIG}), ("mcp__docs__read", [self.BIG]),
                               ("Read", {"type": "text", "file": {"content": self.BIG}}), (None, self.BIG)):
            with self.subTest(tool=tool):
                self.assertEqual(self.result(tool, response), (None, []))


class OutFetch(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.state = os.path.join(folder.name, "state")
        self.cmd = os.path.join(os.path.dirname(SCRIPT), "..", "bin", "sampo")
        self.env = dict(os.environ, FOREMAN_HOME=folder.name, FOREMAN_STATE=self.state,
                        SAMPO_STATE=self.state, CLAUDE_CODE_SESSION_ID="s-1")
        self.lines = [f"line {n} " + "o" * 45 for n in range(1, 301)]
        self.lines[149] = "needle"
        self.lines[150] = "ghp_" + "Z" * 36  # pragma: allowlist secret - fake redaction fixture
        _, out, _ = run("\n".join(self.lines), state=self.state)
        self.key = re.search(r"sampo out ([a-f0-9]{12})", out["stdout"])[1]
        self.path = os.path.join(self.state, "outputs", "s-1", self.key + ".txt")

    def query(self, *args, code=0, sid="s-1", key=None):
        p = subprocess.run([self.cmd, "out", key or self.key, *args], capture_output=True, text=True, timeout=30,
                           env=dict(self.env, CLAUDE_CODE_SESSION_ID=sid))
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return p.stdout

    def test_grep_context_ranges_and_redaction(self):
        out = self.query("--grep", "needle", "--around", "1")
        self.assertIn("149: line 149", out)
        self.assertIn("150: needle", out)
        self.assertNotIn(self.lines[150], out)
        self.assertNotIn("152: ", out)
        self.assertEqual(self.query("--lines", "4-5").splitlines(), ["4: " + self.lines[3], "5: " + self.lines[4]])
        self.assertIn("More lines", self.query("--grep", "."))
        self.query("--around", "2", code=1)
        self.query("--grep", "[", code=1)

    def test_search_and_ranges_cannot_expose_the_body_of_a_multiline_key(self):
        header = "-----BEGIN " + "PRIVATE KEY-----"
        for closed in (True, False):
            with open(self.path, "w") as saved:
                saved.write("before\n" + header + "\nSyntheticKeyBody\n")
                if closed:
                    saved.write(header.replace("BEGIN", "END") + "\nafter\n")
            self.assertNotIn("SyntheticKeyBody", self.query("--lines", "3-3"))
            self.assertEqual(self.query("--grep", "SyntheticKeyBody").strip(), "No matches.")
            self.assertIn("[REDACTED", self.query("--lines", "2-3"))
            if closed:
                self.assertEqual(self.query("--lines", "5-5").strip(), "5: after")

    def test_private_contact_text_is_removed_before_search(self):
        with open(self.path, "w") as saved:
            saved.write("contact person" + "@example.invalid today")
        self.assertEqual(self.query("--grep", "example").strip(), "No matches.")
        self.assertIn("[REDACTED EMAIL]", self.query("--lines", "1-1"))

    def test_own_session_descriptor_only(self):
        self.query(sid="s-2", code=1)
        self.query(key="../" + self.key, code=1)
        os.link(self.path, self.path + ".peer")
        self.query(code=1)
        os.unlink(self.path)
        os.symlink(self.path + ".peer", self.path)
        self.query(code=1)
        os.unlink(self.path)
        os.mkfifo(self.path)
        self.query(code=1)

    def test_no_ambiguous_or_linked_session_directory(self):
        for sid in (None, "!", "../s-1", "a" * 101):
            self.assertIsNone(run("word " * 5000, state=self.state, session_id=sid)[1])
        parent = os.path.dirname(self.path)
        os.rename(parent, parent + "-other")
        os.symlink(parent + "-other", parent)
        self.query(code=1)
        self.assertIsNone(run("word " * 5000, state=self.state)[1])


class Measured(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = tmp.name
        self.folder = os.path.join(self.state, "outputs", "s-1")
        os.makedirs(self.folder)
        self.path = os.path.join(self.folder, ".compact.json")

    def seed(self, cls, misses=0, count=200):
        with open(self.path, "w") as f:
            json.dump({cls: [dict(id=f"{i:012x}", saved=1000, fetch=i < misses) for i in range(count)]}, f)
        os.chmod(self.path, 0o600)

    def output(self, text, cmd="pytest", cwd="/work"):
        return run(text, state=self.state, tool_input={"command": cmd}, cwd=cwd)[1]["stdout"]

    def data(self):
        with open(self.path) as f:
            return json.load(f)


class DeltaOutput(Measured):
    def sample(self):
        return [f"test number {i}: passed without incident" for i in range(300)]

    def test_two_changes_and_same(self):
        self.seed("delta")
        lines = self.sample()
        first = self.output("\n".join(lines))
        original = re.search(r"sampo out ([a-f0-9]{12})", first)[1]
        lines[111] += " changed"
        lines[205] = "FAIL: " + "w" * 700
        second = self.output("\n".join(lines))
        self.assertEqual(len(second.splitlines()), 3, second[:200])
        self.assertIn(original, second)
        self.assertIn("2 of 300", second)
        self.assertIn(lines[111], second)
        self.assertIn(lines[205], second)
        same = self.output("\n".join(lines))
        self.assertIn("same as the previous run", same)
        self.assertEqual(len(same.splitlines()), 1)

    def test_replaced_delta_metadata_or_saved_file_cannot_supply_a_baseline(self):
        text = "\n".join(self.sample())
        for which in ("metadata", "saved"):
            for kind in ("fifo", "symlink", "hardlink"):
                with self.subTest(which=which, kind=kind):
                    self.seed("delta")
                    original = re.search(r"sampo out ([a-f0-9]{12})", self.output(text))[1]
                    path = self.path if which == "metadata" else os.path.join(self.folder, original + ".txt")
                    saved = path + ".original"
                    os.rename(path, saved)
                    if kind == "fifo":
                        os.mkfifo(path)
                    elif kind == "symlink":
                        os.symlink(saved, path)
                    else:
                        os.link(saved, path)
                    before = os.lstat(path)
                    try:
                        # The hook must finish without a FIFO writer. A redirected
                        # copy would match the digest, so reading it would give a false hit.
                        result = self.output(text)
                        self.assertNotIn("same as", result)
                        self.assertIn("full output:", result)
                        self.assertTrue(os.path.samestat(before, os.lstat(path)))
                    finally:
                        os.unlink(path)
                        os.rename(saved, path)

    def test_stale_short_different_command_and_cwd(self):
        self.seed("delta")
        text = "\n".join(self.sample())
        self.output(text)
        self.assertNotIn("same as", self.output(text, cmd="pytest -v"))
        self.assertNotIn("same as", self.output(text, cwd="/another"))
        run("ok", state=self.state, cwd="/work")
        self.assertNotIn("same as", self.output(text))
        self.assertNotIn("same as", self.output(text + "\x00"))
        self.assertNotIn("same as", self.output(text))

    def test_under_threshold_is_required_and_fetches_count_once(self):
        text = "\n".join(self.sample())
        self.seed("delta", count=199)
        self.output(text)
        self.assertNotIn("same as", self.output(text))
        self.assertTrue(self.data()["delta"][-1]["saved"] > 0)
        self.assertIn("same as", self.output(text))
        self.seed("delta", misses=9)
        for _ in range(2):
            run("ok", state=self.state, cwd="/work", tool_input={"command": "sampo out 0000000000aa --lines 1-2"})
        self.assertEqual(sum(row["fetch"] for row in self.data()["delta"]), 10)
        self.output(text)
        self.assertNotIn("same as", self.output(text))


class Shrinkers(Measured):
    def test_json_retains_all_errors_including_flags_and_the_outlier(self):
        self.seed("json")
        items = [dict(label=f"entry {i}", size=20, status="ok") for i in range(400)]
        items[150]["status"] = "error"
        items[175]["result"] = {"passed": False}
        items[201]["size"] = 99999
        text = json.dumps(items)
        view = self.output(text)
        self.assertLessEqual(len(view), len(text) / 5)
        self.assertIn("schema", view)
        for index in (0, 150, 175, 201, 399):
            self.assertIn(json.dumps(items[index]), view)

    def test_repeated_lines_keep_failures_verbatim(self):
        self.seed("log")
        lines = [f"2026-12-15T03:11:00 packet {i} arrived" for i in range(5000)]
        lines[2010] = "AssertionError: " + "c" * 501
        lines[4012] = "FAIL: failed to read"
        view = self.output("\n".join(lines))
        self.assertIn("grouped", view)
        self.assertLess(len(view), len("\n".join(lines)) / 5)
        self.assertIn(lines[2010], view)
        self.assertIn(lines[4012], view)

    def test_cold_shrinker_and_unstructured_fallback(self):
        text = "\n".join(f"operation {i+1000}: no changes" for i in range(500))
        self.assertIn("lines omitted", self.output(text))
        row = self.data()["log"][-1]
        self.assertFalse(row["live"])
        self.assertGreater(row["saved"], 0)
        self.seed("log")
        text = "\n".join(" plaintext " + chr(i + 1024) * 5 for i in range(500))
        self.assertIn("lines omitted", self.output(text))

    def test_status_records_the_shape_and_repeated_fetches_once(self):
        from pathlib import Path
        command = os.path.join(os.path.dirname(SCRIPT), "..", "bin", "sampo")
        home = Path(self.state) / "home"
        env = dict(os.environ, HOME=str(home), FOREMAN_HOME=str(home / "sampo"), FOREMAN_STATE=self.state,
                   SAMPO_STATE=self.state, CLAUDE_CODE_SESSION_ID="s-1")
        (home / ".claude").mkdir(parents=True)
        self.output("\n".join(f"operation {i+1000}: no changes" for i in range(500)))
        row = self.data()["log"][-1]
        for _ in range(2):
            run("ok", state=self.state, cwd="/work", tool_input={"command": "sampo out " + row["id"]})
        with open(home / ".claude" / "settings.json", "w") as f:
            json.dump({"hooks": {"PostToolUse": [{"hooks": [{"command": str(Path(SCRIPT).resolve())}]}]}}, f)
        p = subprocess.run([command, "compact-output", "status"], capture_output=True, text=True, timeout=15, env=env)
        self.assertIn(f"log could save {row['saved']:,} characters, 1/1", p.stdout, p.stdout + p.stderr)

    def test_shadow_has_no_full_text_or_gate_eligibility(self):
        text = "\n".join(f"operation {i+1000}: SECRET-MARKER" for i in range(500))
        env = dict(os.environ, FOREMAN_STATE=self.state, SAMPO_STATE=self.state)
        p = subprocess.run([sys.executable, SCRIPT, "--shadow"], capture_output=True, text=True,
                           input=json.dumps(dict(session_id="s-1", tool_name="Bash", tool_input={"command": "pytest"},
                                                 tool_response={"stdout": text})), env=env, timeout=15)
        self.assertEqual((p.returncode, p.stdout), (0, ""))
        self.assertFalse(os.listdir(self.folder))
        with open(os.path.join(self.state, "outputs", "shadow.jsonl")) as f:
            record = f.read()
        self.assertNotIn("SECRET-MARKER", record)
        self.assertEqual(json.loads(record)["shrinker"], "log")


if __name__ == "__main__":
    unittest.main()
