"""T-9121: the tool shells a dead claude session left are listed, and ended only by an explicit call.

Real processes: a dead session is a setsid'd bash (double-forked, so its parent is init) that names a Claude Code snapshot,
with a nohup child, a disowned job and a claude helper in its session. Nothing automatic ends any of them: the listing
signals nothing, and sampo orphans end signals only the ids it is given, each re-checked for start time and owner."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "lib")
for _p in (HERE, LIB):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sampo import toolshells  # noqa: E402

HAS_PROC = os.path.isdir("/proc/self") and os.path.exists("/bin/sh")
MARK = "# shell-snapshots/snapshot-bash-t9121"  # the marker a real tool shell's command line carries


def _alive(pid):
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            return f.read().rsplit(b")", 1)[1].split()[0] != b"Z"
    except OSError:
        return False


def _wait_gone(pids, limit=15.0):
    end = time.time() + limit
    while time.time() < end:
        if not any(_alive(p) for p in pids):
            return True
        time.sleep(0.1)
    return False


def _read_pid(path, limit=10.0):
    end = time.time() + limit
    while time.time() < end:
        try:
            with open(path) as f:
                text = f.read().strip()
            if text:
                return int(text)
        except (OSError, ValueError):
            pass
        time.sleep(0.05)
    raise AssertionError(f"no pid in {path}")


def _start(pid):
    return int(toolshells._stat(pid)[19])


class ShellsOfAnyShellAndNoProc(unittest.TestCase):  # T-9121: zsh tool shells are found; a system with no /proc says so
    def test_a_zsh_tool_shell_carries_the_same_snapshot_mark(self):
        zsh = b" ".join([b"/bin/zsh", b"-c", b"source /home/u/.claude/shell-snapshots/snapshot-zsh-1700000000-ab12.sh && sleep 9"])
        self.assertIn(toolshells.SHELL_MARK, zsh)

    def test_orphans_on_a_system_without_proc_says_so_and_does_not_raise(self):
        import contextlib
        import io
        from types import SimpleNamespace
        real = os.path.exists
        out = io.StringIO()
        with mock.patch.object(toolshells.os.path, "exists", lambda p: False if p == "/proc/uptime" else real(p)), \
                contextlib.redirect_stdout(out):
            toolshells.cmd_orphans(SimpleNamespace(words=[]))
        self.assertIn("/proc", out.getvalue())


@unittest.skipUnless(HAS_PROC, "needs /proc")
class DeadSession(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="t9121-", dir=os.path.expanduser("~/.cache"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.slug = "t9121-" + uuid.uuid4().hex[:10]
        self.pids = []
        self.addCleanup(self._kill_all)
        # the 60 s age floor is the product's; the tests make shells old at once
        age = mock.patch.object(toolshells, "MIN_AGE", 0)
        age.start()
        self.addCleanup(age.stop)
        self._adopter_is_init()

    def _adopter_is_init(self):
        """run.py runs a class under a child subreaper, so an orphan made here is adopted there and not by init. Below a live
        claude (a full check it started) that would prove a live claude for it: every process above this one counts as init."""
        above, up = set(), toolshells._stat(os.getpid())
        while up and int(up[1]) > 1:
            above.add(int(up[1]))
            up = toolshells._stat(int(up[1]))
        real = toolshells.ancestry

        def stat(pid):
            fields = toolshells._stat(pid)
            return [fields[0], b"1"] + fields[2:] if fields and int(fields[1]) in above else fields

        adopted = mock.patch.object(toolshells, "ancestry", lambda pid, read=stat: real(pid, read=read))
        adopted.start()
        self.addCleanup(adopted.stop)

    def test_a_run_that_a_live_claude_started_still_sees_its_own_orphans(self):
        pids = self.spawn_dead_session()
        adopter, argv = int(toolshells._stat(pids["shell"])[1]), toolshells._argv
        with mock.patch.object(toolshells, "_argv", lambda p: [b"claude"] if p == adopter else argv(p)):
            self.assertIn(pids["shell"], [r["pid"] for r in toolshells.listing()])

    def _kill_all(self):
        for pid in self.pids:
            try:
                os.kill(pid, 9)
            except OSError:
                pass

    def spawn_dead_session(self):
        """A dead tool shell with a nohup child, a disowned job and a claude helper in its session. Returns the pids:
        shell, background sleep, nohup child, disowned job, claude helper."""
        names = ["shell", "bg", "nohup", "disown", "claude"]
        paths = {n: os.path.join(self.tmp, n) for n in names}
        script = (f"sleep 300 & echo $! > {paths['bg']}; "
                  f"nohup sleep 301 >/dev/null 2>&1 & echo $! > {paths['nohup']}; "
                  f"sleep 302 >/dev/null 2>&1 & disown; echo $! > {paths['disown']}; "
                  f"(exec -a claude python3 -c \"import time; time.sleep(303)\" -p) & echo $! > {paths['claude']}; "
                  f"echo $$ > {paths['shell']}; wait {MARK}")
        env = dict(os.environ, FOREMAN_PROJECT=self.slug)
        subprocess.run(["sh", "-c", f"setsid bash -c '{script}' </dev/null >/dev/null 2>&1 &"], env=env, check=True)
        pids = [_read_pid(paths[n]) for n in names]
        self.pids += pids
        return dict(zip(names, pids))

    def test_listing_shows_the_dead_shell_and_its_members_and_signals_nothing(self):
        pids = self.spawn_dead_session()
        rows = toolshells.listing()
        by_pid = {r["pid"]: r for r in rows}
        self.assertIn(pids["shell"], by_pid)
        self.assertEqual(by_pid[pids["shell"]]["role"], "shell")
        self.assertEqual(by_pid[pids["shell"]]["project"], self.slug)
        for member in ("bg", "nohup", "disown", "claude"):
            self.assertEqual(by_pid[pids[member]]["role"], "member", member)
        self.assertEqual(by_pid[pids["claude"]]["name"], "python3", "the name is the command's, never its arguments")
        text = "\n".join(toolshells.lines(rows))
        self.assertNotIn("time.sleep", text)
        self.assertNotIn("snapshot", text)
        self.assertTrue(all(_alive(p) for p in pids.values()), "listing signals nothing")

    def test_a_shell_under_a_live_claude_is_not_listed(self):
        # the shell is a child of a claude-named sh that stays alive: its ancestry proves a live claude, so no listing
        fake = os.path.join(self.tmp, "claude")
        shell_file = os.path.join(self.tmp, "owned.pid")
        with open(fake, "w") as f:
            f.write(f"#!/bin/sh\nsetsid bash -c 'sleep 300 & echo $$ > {shell_file}; wait {MARK}' </dev/null >/dev/null 2>&1\n")
        os.chmod(fake, 0o755)
        env = dict(os.environ, FOREMAN_PROJECT=self.slug)
        claude = subprocess.Popen([fake], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            shell = _read_pid(shell_file)
            self.pids.append(shell)
            self.assertTrue(_alive(shell), "the shell under the stand-in claude is running")
            self.assertEqual(toolshells.ancestry(shell), "claude")
            self.assertNotIn(shell, [r["pid"] for r in toolshells.listing()], "a live claude's shell is not dead")
        finally:
            claude.kill()
            claude.wait()

    def test_a_node_started_claude_is_recognised_with_flags_before_the_script(self):
        self.assertTrue(toolshells.runs_claude([b"node", b"--max-old-space-size=8192", b"--no-warnings",
                                                b"/usr/lib/node_modules/@anthropic-ai/claude-code/cli.js"]))
        self.assertTrue(toolshells.runs_claude([b"sh", b"-e", b"-u", b"/opt/claude-code/cli.js"]))
        self.assertTrue(toolshells.runs_claude([b"claude-code", b"-p"]))
        self.assertFalse(toolshells.runs_claude([b"bash", b"-c", b"sleep 1"]))

    def test_the_verb_lists_then_ends_only_the_ids_it_is_given(self):
        import contextlib
        import io
        from types import SimpleNamespace
        pids = self.spawn_dead_session()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            toolshells.cmd_orphans(SimpleNamespace(words=[]))
        text = out.getvalue()
        self.assertIn("Tool shells a dead claude session left: 1", text)
        self.assertIn(f"id {pids['shell']}:{_start(pids['shell'])}", text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            toolshells.cmd_orphans(SimpleNamespace(words=["end", f"{pids['nohup']}:{_start(pids['nohup']) + 1}"]))
        self.assertIn("left alone", out.getvalue())
        self.assertTrue(_alive(pids["nohup"]) and _alive(pids["shell"]))

    def test_no_hook_or_tick_calls_the_listing_or_the_ending(self):
        lib = os.path.join(os.path.dirname(HERE), "lib", "sampo")
        for name in ("hooks.py", "serve.py", "keeper.py", "ideas.py", "runner.py"):
            path = os.path.join(lib, name)
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                self.assertNotIn("toolshells", text, f"{name} must not list or end tool shells on its own")

    def test_an_unreadable_ancestor_is_unknown_and_never_an_orphan(self):
        table = {100: [b"S", b"4242"] + [b"0"] * 20, 4242: None}
        self.assertEqual(toolshells.ancestry(100, read=lambda p: table.get(p)), "unknown")
        table = {100: [b"S", b"0"] + [b"0"] * 20}
        self.assertEqual(toolshells.ancestry(100, read=lambda p: table.get(p)), "unknown", "ppid 0 is not proof")

    def test_end_leaves_alone_a_pid_whose_start_changed_and_signals_only_the_listed_ids(self):
        pids = self.spawn_dead_session()
        nohup = pids["nohup"]
        start = _start(nohup)
        sent, report = toolshells.end([f"{nohup}:{start + 1}"], grace=0.2)
        self.assertEqual(sent, [])
        self.assertTrue(report and "left alone" in report[0], report)
        self.assertTrue(_alive(nohup), "a reused or changed pid is not signalled")
        sent, _ = toolshells.end([f"{nohup}:{start}"], grace=0.2)
        self.assertEqual(sent, [nohup])
        self.assertTrue(_wait_gone([nohup]))
        self.assertTrue(_alive(pids["shell"]) and _alive(pids["bg"]) and _alive(pids["claude"]),
                        "ending one listed id never ends its session")


if __name__ == "__main__":
    unittest.main()
