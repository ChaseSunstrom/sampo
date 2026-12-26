"""T-14018 (T-13701): the executable lookup of the write fence. The PATH shim (plugin/fence/python3) searches PATH for the
real interpreter and runs whatever it finds first, so an empty, "." or relative PATH entry (the working folder) would
run a planted python3 unfenced. And `command -p python3` skips the shim folder (it searches the default system PATH),
so the fenced rewrite must drop the -p before an interpreter name."""
import os
import re
import stat
import subprocess
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path, as the other fence tests do)

from sampo import hooks

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
SHIM = os.path.join(PLUGIN, "fence", "python3")
SYSTEM = "/usr/local/bin:/usr/bin:/bin"


class PlantedInterpreter(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="t14018-cwd-")
        self.marker = os.path.join(self.work, "ran")
        planted = os.path.join(self.work, "python3")
        with open(planted, "w") as f:
            f.write("#!/bin/sh\necho planted > ran\n")
        os.chmod(planted, stat.S_IRWXU)

    def tearDown(self):
        for name in os.listdir(self.work):
            os.unlink(os.path.join(self.work, name))
        os.rmdir(self.work)

    def test_planted_python3_in_the_working_folder_is_not_run(self):
        for path in (f".:{SYSTEM}", f":{SYSTEM}", f"bin:{SYSTEM}", f"{SYSTEM}:."):
            with self.subTest(PATH=path):
                env = dict(os.environ, PATH=path)
                subprocess.run([SHIM, "-c", "pass"], cwd=self.work, env=env, capture_output=True, timeout=120)
                self.assertFalse(os.path.exists(self.marker), f"the planted python3 ran with PATH={path!r}")


class FenceCommandP(unittest.TestCase):
    def fenced(self, command):
        pl = {"tool_input": {"command": command}, "permission_mode": "bypassPermissions", "session_id": "t14018"}
        with mock.patch("sampo.fence.status", return_value=(True, "test", False)), mock.patch.object(hooks, "_event"):
            out = hooks._fence_update(pl, "Bash")
        return (out or {}).get("command", "")

    @staticmethod
    def one(text):  # a blank stands where the -p stood
        return re.sub(r"[ \t]+", " ", text)

    def words(self, cmd):
        """The words bash gives `command`, and the files the line leaves."""
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run(["bash", "-c", "exec 9>&1\ncommand() { printf '%s\\n' \"$@\" >&9; }\n" + cmd], cwd=d, capture_output=True, text=True, timeout=20)
            return p.stdout.splitlines(), sorted(os.listdir(d))

    def test_bash_sees_the_same_words_but_the_p(self):  # GR-1: the rewrite built the words between from pieces it had found
        for cmd in ("command -p python3 x.py", "command -p 2>e python3 x.py 'a  b'", "command 2>e -p >> o -- python3 x.py", "command > -p python3 x.py", "command > -p -p python3 x.py",
                    "command 2>>-p -pp python3 -p x.py", "command -p -p 2>&1 python3 x.py", "command \\\n-p \\\n python3 x.py", "command '-p' \"-\"p python3 x.py", "command -p {fd}>o python3 x.py",
                    "command -p >|o python3 x.py > '-p'"):
            with self.subTest(cmd=cmd):
                sent = hooks._command_p(cmd)
                self.assertFalse(sent[1])
                (before, files), (after, left) = self.words(cmd), self.words(sent[0])
                k = before.index("python3")
                self.assertEqual(after, [w for w in before[:k] if not re.fullmatch("-p+", w)] + before[k:])
                self.assertEqual(left, files)
                self.assertNotRegex(" ".join(after[:after.index("python3")]), "-p")

    def test_a_p_beside_words_it_cannot_read_is_refused(self):
        for cmd in ("command 2>'a b' -p python3 x.py", "command >\"x -p\" -p python3 x.py", "command -p 2>a\\ b python3 x.py", "command -p > $LOG python3 x.py", "command -p > `echo o` python3 x.py",
                    "command 2>\"a\" -p -- python3 x.py", "command -p -$P python3 x.py", "command $X -p python3 x.py", "command $X -p -- python3 x.py",
                    "command -p $X $Y -p python3 x.py", "bash -c 'command -p 2>\"a b\" python3 x.py'"):
            with self.subTest(cmd=cmd), self.assertRaises(hooks.HookBlock) as cm:
                self.fenced(cmd)
            self.assertIn("command python3 x.py", str(cm.exception))
        for cmd in ("command $SSH -p 22 host python3 x.py", "command $PY x.py", "command $X -p ls; python3 x.py",
                    "command 2>'a b' python3 x.py", "command -p ls 2>'a b'; echo done", "echo 'command -p' python3 x.py", "command -p python3 x.py > 'a b'", "command -v python3 > \"$f\""):
            with self.subTest(cmd=cmd):
                self.assertFalse(hooks._command_p(cmd)[1])
        self.assertEqual(hooks._command_p("echo 'command -p' python3 x.py")[0], "echo 'command -p' python3 x.py")  # its quote went with the -p

    def test_the_hook_blocks_what_the_rewrite_refuses(self):
        with mock.patch.object(hooks, "_fence_update", side_effect=hooks.HookBlock("no")), self.assertRaises(hooks.HookBlock):
            hooks._pre_fence({"tool_input": {"command": "x"}}, "Bash")

    def test_command_p_interpreter_is_looked_up_on_the_shim_path(self):
        cmd = self.fenced("command -p python3 -c 'print(1)'")
        self.assertTrue(cmd, "the command is rewritten onto the shim")
        self.assertNotIn("command -p", cmd)
        self.assertIn("; command python3 -c 'print(1)'", self.one(cmd))

    def test_command_p_for_a_versioned_or_other_interpreter_is_rewritten(self):
        for name in ("python3.14", "py", "node"):
            with self.subTest(name=name):
                self.assertIn(f"; command {name} -c 1", self.one(self.fenced(f"command -p {name} -c 1")))

    def test_command_p_for_a_non_interpreter_is_left_alone(self):
        for plain in ("command -p git status", "command -p ls -l", "command -v python3", "mycommand -p x", "command -p pytest q"):
            with self.subTest(plain=plain):
                self.assertIn(plain, self.fenced(f"{plain}; python3 -c 'print(1)'"))

    def test_command_p_in_text_a_shell_runs_is_rewritten(self):  # GR-1
        for cmd in ("bash -c 'command -p python3 x.py'", 'eval "command -p python3 x.py"', 'out="$(command -p python3 x.py)"',
                    "bash <<EOF\ncommand -p python3 x.py\nEOF", "cat > /tmp/f <<'EOF'\ntext\nEOF\ncommand -p python3 x.py",
                    "trap 'command -p python3 x.py' EXIT", "watch 'command -p node x.js'", "echo $((1 << 2))\ncommand -p python3 x.py",
                    "cat <<'END-MARK'\nit's\nEND-MARK\ncommand -p python3 x.py"):
            with self.subTest(cmd=cmd):
                got = self.one(self.fenced(cmd))
                self.assertNotIn("command -p", got)
                self.assertRegex(got, r"command (?:python3|node) x\.")

    def test_command_p_respelled_is_rewritten(self):  # T-13242
        for cmd, runs in (("c\\ommand -p python3 x.py", "c\\ommand python3 x.py"), ('"command" -p python3 x.py', '"command" python3 x.py'),
                          ('command "-p" python3 x.py', "command python3 x.py"), ("command -'p' p''ython3 x.py", "command p''ython3 x.py"),
                          ("command -p -- python3 x.py", "command -- python3 x.py"), ("command -pp \\python3 x.py", "command \\python3 x.py"),
                          ("command \\\n -p python3 x.py", "command \\\n python3 x.py"), ("P=python3; command -p $P x.py", "command $P x.py"),
                          ("P=python; command -p ${P}3 x.py", "command ${P}3 x.py"), ("command\t-p\tperl x.pl", "command perl x.pl"),
                          ("command -p -p python3 x.py", "command python3 x.py"), ("command -p '-p' -pp -- python3 x.py", "command -- python3 x.py"),
                          ("command -p 2>/dev/null python3 x.py", "command 2>/dev/null python3 x.py"),
                          ("command 2>/dev/null -p >> o -- python3 x.py", "command 2>/dev/null >> o -- python3 x.py"),
                          ("command -p {python3,x.py}", "command {python3,x.py}"), ("command -p p{ython3,} x.py", "command p{ython3,} x.py")):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.one(self.fenced(cmd)).endswith(runs), self.fenced(cmd))


if __name__ == "__main__":
    unittest.main()
