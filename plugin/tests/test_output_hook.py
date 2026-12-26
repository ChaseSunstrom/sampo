"""T-6580: the Bash output hook never elides an explicit read of a source range (or file) of 400 lines or fewer."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "hooks", "compact")


def invoke(pl):
    # The hook remembers earlier runs by session, directory and command. Start with an empty store.
    with tempfile.TemporaryDirectory() as home:
        env = {k: v for k, v in os.environ.items() if k not in ("SAMPO_STATE", "FOREMAN_STATE")}
        env.update(FOREMAN_HOME=home, SAMPO_HOME=home)
        return subprocess.run([sys.executable, SCRIPT], input=json.dumps(pl), capture_output=True, text=True,
                              timeout=30, env=env)


def run_hook(command, stdout):
    pl = {"session_id": "s-6580", "tool_name": "Bash", "tool_input": {"command": command}, "cwd": "/tmp",
          "hook_event_name": "PostToolUse",
          "tool_response": {"stdout": stdout, "stderr": "", "interrupted": False, "isImage": False}}
    p = invoke(pl)
    return p.returncode, (json.loads(p.stdout)["hookSpecificOutput"]["updatedToolOutput"] if p.stdout.strip() else None)


def source(lines):
    # each line is ~40 characters, so 300 lines are well past the 6000-character limit
    return "".join(f"    value_{i} = compute(alpha, beta, gamma, {i})  # line {i}\n" for i in range(lines))


class OutputHook(unittest.TestCase):
    def test_a_null_tool_input_does_not_crash_the_hook(self):
        # T-6689 review (edge): tool_input null made pl.get("tool_input", {}) None and the hook raised before compacting
        pl = {"session_id": "s-6580", "tool_name": "Bash", "tool_input": None, "cwd": "/tmp",
              "hook_event_name": "PostToolUse",
              "tool_response": {"stdout": source(300), "stderr": "", "interrupted": False, "isImage": False}}
        p = invoke(pl)
        self.assertEqual(p.returncode, 0, p.stderr[-300:])
        self.assertNotIn("Traceback", p.stderr)

    def test_elide_code_read_sed_range_under_400_lines_passes_through(self):
        text = source(300)
        self.assertGreater(len(text), 6000)
        code, out = run_hook("sed -n '100,399p' plugin/lib/x.py", text)
        self.assertEqual((code, out), (0, None), "the lines the user asked for stay whole")

    def test_elide_code_read_cat_file_under_400_lines_passes_through(self):
        code, out = run_hook("cat plugin/lib/x.py", source(300))
        self.assertIsNone(out)
        code, out = run_hook("cd /repo && sed -n 1,350p plugin/lib/x.py", source(350))
        self.assertIsNone(out, "a cd before the read is still the read")

    def test_elide_code_read_long_read_is_still_cut(self):
        code, out = run_hook("sed -n '1,900p' plugin/lib/x.py", source(900))
        self.assertIsNotNone(out)
        self.assertIn("lines omitted", out["stdout"])
        self.assertLess(len(out["stdout"]), 8000)

    def test_another_homes_open_delta_gate_cannot_change_a_first_read(self):
        # T-14761: even with 200 prior observations, independent fixtures must each get a cut.
        with tempfile.TemporaryDirectory() as home:
            state = os.path.join(home, "state")
            folder = os.path.join(state, "outputs", "s-6580")
            os.makedirs(folder)
            meter = os.path.join(folder, ".compact.json")
            with open(meter, "w") as f:
                json.dump({"delta": [dict(id=f"{i:012x}", saved=1000, fetch=False) for i in range(200)]}, f)
            os.chmod(meter, 0o600)
            with mock.patch.dict(os.environ, FOREMAN_HOME=home, SAMPO_STATE=state, FOREMAN_STATE=state):
                for _ in range(2):
                    code, out = run_hook("sed -n '1,900p' plugin/lib/x.py", source(900))
                    self.assertEqual(code, 0)
                    self.assertIn("lines omitted", out["stdout"])
            self.assertEqual(os.listdir(folder), [".compact.json"])

    def test_elide_code_read_one_long_line_is_still_cut(self):  # review: a minified bundle is one line, not 400
        code, out = run_hook("cat dist/app.min.js", "x" * 200_000 + "\n")
        self.assertIsNotNone(out, "a minified bundle past the character bound is cut")
        self.assertLess(len(out["stdout"]), 100_000)

    def test_elide_code_read_a_pipe_or_second_command_is_not_a_read(self):
        code, out = run_hook("sed -n 1,350p plugin/lib/x.py | grep compute", source(350))
        self.assertIn("lines omitted", out["stdout"])
        code, out = run_hook("cat plugin/lib/x.py; python3 -c 'print(1)'", source(350))
        self.assertIn("lines omitted", out["stdout"])
        code, out = run_hook("pytest -q", source(350))
        self.assertIn("lines omitted", out["stdout"], "a test run keeps its elision")


if __name__ == "__main__":
    unittest.main()
