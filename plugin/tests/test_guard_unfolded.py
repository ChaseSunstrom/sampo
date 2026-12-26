"""A deadline's signal handler that raises while Python compiles a module it imports: CPython checks for signals inside a big
integer power, drops the exception there and leaves that one power unfolded. The cache then differs from what its source compiles
to (the writer index calls it planted and refuses every import of Sampo's modules), and the deadline is lost. Each handler waits
until the compile is over instead."""
# map-links: plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/targets.py, plugin/lib/sampo/lanepilot.py
import contextlib
import importlib
import os
import shutil
import signal
import sys
import tempfile
import time
import unittest
from unittest import mock

import helpers
from test_guard import GuardCase
import fmguard as g
from sampo import bench, bus, core, fastmerge, hooks, killsafe, lanepilot, sandbox, shot, smith, smithtui, targets, train
from sampo.factory import serve as factory_serve


def source(lines=8000):
    """A module whose compile meets a big power only after so many lines."""
    return "def f(a, b):\n" + "    x = (a, b)\n" * lines + "    return 2**31 - 1\n"


def busy(seconds=0.03):
    """A machine with no time for this process: what a handler set to come 1 ms later comes while the handler still runs."""
    began = time.process_time()
    while time.process_time() - began < seconds:
        pass


@contextlib.contextmanager
def due_in_a_compile(handler=None):
    """SIGALRM's handler (the one set, or `handler`) called first in a compile, however slow the machine is: a call before it waits.
    The second call comes in the handler itself, before it has returned to the compile, and is lost there just as well."""
    old, landed = signal.getsignal(signal.SIGALRM), []
    real = handler or old

    def first(signum, frame):
        if not landed and not g._compiling(frame):
            return signal.setitimer(signal.ITIMER_REAL, 0.001)
        landed.append(1)
        got = real(signum, frame)
        if len(landed) == 1:
            busy()
        return got

    signal.signal(signal.SIGALRM, first)
    signal.setitimer(signal.ITIMER_REAL, 0.001)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


@contextlib.contextmanager
def busy_once_the_timer_is_set_again():
    """As due_in_a_compile's second call, for a handler that is called as it is."""
    real, again = signal.setitimer, []

    def slow(which, seconds, *interval):
        got = real(which, seconds, *interval)
        if seconds == 0.001 and not again:
            again.append(1)
            busy()
        return got

    with mock.patch.object(signal, "setitimer", slow):
        yield again


class Unfolded(GuardCase):
    def setUp(self):
        super().setUp()
        # a handler left by an earlier test in this process must not reach this one's deadline
        self.addCleanup(signal.signal, signal.SIGALRM, signal.signal(signal.SIGALRM, signal.SIG_DFL))
        self.lib = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.lib, True)
        self.made = 0

    def big(self, lines=8000, after=0.5):
        """The import of a new module that has no cache yet, to be called, and so many seconds of work after it."""
        self.made += 1
        name = f"unfolded_{os.getpid()}_{self.made}"
        path = os.path.join(self.lib, name + ".py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(source(lines))
        self.addCleanup(sys.modules.pop, name, None)
        importlib.invalidate_caches()

        def load():
            # run.py sets sys.pycache_prefix for its children: the cache would go under that prefix, not beside the source,
            # where the guard looks for it. This load writes the cache beside the source, as Python does by default.
            with mock.patch.object(sys, "path", [self.lib, *sys.path]), mock.patch.object(sys, "dont_write_bytecode", False), \
                    mock.patch.object(sys, "pycache_prefix", None):
                importlib.import_module(name)
            began = time.process_time()
            while time.process_time() - began < after:  # the work which the deadline is there to end
                pass
        return load

    def caches(self):
        """The modules imported here that have a cache. A deadline that comes between the compile and the write leaves none: harmless."""
        paths = [os.path.join(self.lib, n) for n in sorted(os.listdir(self.lib)) if n.endswith(".py")]
        self.assertTrue(paths)
        return [p for p in paths if os.path.exists(g._pyc_of(p))]

    def caches_are_their_sources(self):
        for path in self.caches():
            self.assertFalse(g._bytecode_is_planted(path), path)

    def ends_each_time(self, raised, run):
        """run(load) ends in `raised`, each time: again until one left a cache to look at."""
        had = len(self.caches()) if self.made else 0
        for _ in range(5):
            load = self.big()
            with self.assertRaises(raised):
                run(load)
            if len(self.caches()) > had:
                break

    def test_a_deadline_due_in_a_compile_is_kept_and_leaves_a_whole_cache(self):
        alarm = due_in_a_compile

        @contextlib.contextmanager
        def its_own(setter):
            with setter, alarm():
                yield

        for name, within, raised in (
                ("hooks._expire", lambda: alarm(hooks._expire), hooks._OutOfTime),
                ("hooks._guard_expire", lambda: alarm(hooks._guard_expire), hooks._GuardOutOfTime),
                ("lanepilot._expire_sweep", lambda: alarm(lanepilot._expire_sweep), lanepilot._SweepStalled),
                ("targets._deadline", lambda: its_own(targets._deadline(mock.Mock(), 60)), targets._Deadline),
                ("smithtui._timebox", lambda: its_own(smithtui._timebox(60)), smithtui._Late),
                ("fmguard._build_deadline", lambda: alarm(g._build_deadline), g.BuildDeadline)):
            with self.subTest(name), mock.patch.dict(hooks._TIMING, clear=True):
                def run(load, within=within):
                    with within():
                        load()
                self.ends_each_time(raised, run)
        self.caches_are_their_sources()

    def test_the_script_readers_budget_due_in_an_import_of_the_guards_own(self):
        script = os.path.join(self.lib, "a.sh")
        with open(script, "w", encoding="utf-8") as f:
            f.write("echo hello\n")
        real, reads, load = g._check_script, [], self.big(60000)

        def check(*a, **k):
            reads.append(1)
            if len(reads) == 1:
                load()  # as _ship_parser imports sampo.cli
            return real(*a, **k)

        with mock.patch.object(g, "_check_script", check), mock.patch.dict(os.environ, {"FM_GUARD_SCRIPT_BUDGET": "0.02"}), \
                busy_once_the_timer_is_set_again() as again:
            self.assertIsNone(self.bash(f"bash {script}"))
        self.assertTrue(again, "the budget was not due in the compile")
        self.assertGreater(len(reads), 1, "the first read's budget was lost: no second read")
        self.caches_are_their_sources()

    def test_a_stop_due_in_a_compile_still_unwinds(self):
        """The handlers of SIGTERM and SIGHUP whose exception ends a job, gives back a lock or removes a checkout. The alarm stands in for
        the signal: each handler is called in the compile, as Python would call it, and is to raise after it."""
        @contextlib.contextmanager
        def ends(setter=contextlib.nullcontext, handler=None):
            with setter(), due_in_a_compile(handler or signal.getsignal(signal.SIGTERM)):
                yield

        def in_the_screen(load):
            def wrapper(_loop):
                with ends():
                    load()
            smithtui.run_screen(mock.Mock(root=self.lib), wrapper=wrapper)

        def in_the_browser(load):
            def opened(_url):
                with ends():
                    load()
            with mock.patch("webbrowser.open", opened):
                factory_serve._open_browser(None, "code", "http://127.0.0.1/", 0)

        def in_the_watch(load):
            def watch(_sid):
                with ends():
                    load()
            with mock.patch.object(bus, "watch_reexec", watch):
                bus.cmd_bus(mock.Mock(action="watch", words=[]))

        def within(*how, **kw):
            def run(load):
                with ends(*how, **kw):
                    load()
            return run

        kept = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGHUP)}
        self.addCleanup(lambda: [signal.signal(s, h) for s, h in kept.items()])
        for name, run, raised in (
                ("core._verify_signals", within(core._verify_signals), core.VerifyInterrupted),
                ("train._ship_term", within(handler=train._ship_term), train._ShipTerm),
                ("fastmerge._stop_on_signal", within(fastmerge._stop_on_signal), SystemExit),
                ("lanepilot._term_to_exit", within(handler=lanepilot._term_to_exit), SystemExit),
                ("shot.killable", within(shot.killable), SystemExit),
                ("smith._ended", within(handler=smith._ended), SystemExit),
                ("sandbox.stoppable", within(sandbox.stoppable), SystemExit),
                ("smithtui.run_screen", in_the_screen, SystemExit),
                ("factory.serve._open_browser", in_the_browser, SystemExit),
                ("bus watch", in_the_watch, SystemExit)):
            with self.subTest(name):
                for s in kept:  # _ship_term ignores both once it has raised
                    signal.signal(s, signal.SIG_DFL)
                self.ends_each_time(raised, run)
        self.caches_are_their_sources()

    def test_a_stop_sent_again_ends_a_call_the_main_thread_has_blocked_in(self):
        """Sent to the main thread itself: a signal the helper thread gave to its own would wait until the blocked call returns."""
        blocked, slow = [], mock.Mock(wraps=time, sleep=lambda _: time.sleep(0.2))
        for _ in range(5):  # again where the signal came before the call, on a slow machine
            load = self.big(after=0)
            with mock.patch.object(core, "time", slow), self.assertRaises(SystemExit), due_in_a_compile(smith._ended):
                load()
                blocked.append(time.monotonic())
                time.sleep(5)
            if blocked:
                break
        self.assertTrue(blocked, "the signal came before the call each time")
        self.assertLess(time.monotonic() - blocked[0], 2)

    def test_python_itself_keeps_a_keyboard_interrupt_raised_there(self):
        """So Ctrl-C and what raises it wait for nothing: bench._term_as_interrupt, lanes._local_code, and train._LandWall's one SIGINT."""
        with self.assertRaises(KeyboardInterrupt), bench._term_as_interrupt(), due_in_a_compile(signal.getsignal(signal.SIGTERM)):
            self.big()()
        kept = signal.signal(signal.SIGINT, signal.default_int_handler)
        self.addCleanup(signal.signal, signal.SIGINT, kept)
        with self.assertRaises(KeyboardInterrupt), due_in_a_compile(lambda *_: killsafe.interrupt_main()):
            self.big()()
        self.assertEqual(self.caches(), [])

    def test_importlib_still_compiles_through_the_frame_the_handlers_look_for(self):
        """compiling and _compiling know a compile by importlib's own frame: a Python that names it otherwise turns the waiting off."""
        seen, real = [], compile

        def watched(source, path, *a, **k):
            seen.append((path, sys._getframe(1)))
            return real(source, path, *a, **k)

        with mock.patch("builtins.compile", watched):  # importlib looks the name up at each import
            self.big()()
        frames = [f for p, f in seen if str(p).startswith(self.lib)]
        self.assertEqual([f.f_code.co_name for f in frames], ["_call_with_frames_removed"])
        self.assertIs(frames[0].f_locals["f"], watched)

    def test_a_deadline_due_in_the_committed_copys_compile_is_kept(self):
        """hooks._committed compiles git's text of a module when the working copy is broken, under the guard's alarm."""
        def git(argv, **_):
            return mock.Mock(returncode=0, stdout="0" * 40 if "rev-parse" in argv else source())

        with mock.patch("subprocess.run", git), mock.patch.object(core, "git_root", return_value=os.path.dirname(core.PLUGIN_ROOT)), \
                mock.patch.dict(hooks._PINNED, clear=True), mock.patch.dict(hooks._TIMING, clear=True), mock.patch.dict(sys.modules), \
                self.assertRaises(hooks._GuardOutOfTime), due_in_a_compile(hooks._guard_expire):
            self.assertIsNotNone(hooks._committed("fmguard"))
            time.sleep(1)

    def test_the_index_builds_deadline_in_its_own_compile_calls_no_whole_cache_planted(self):
        self.big(60000)()
        path = next(os.path.join(self.lib, n) for n in os.listdir(self.lib) if n.endswith(".py"))
        # without this cache beside the source the guard never compiles it, and no deadline can fall in a compile: the test
        # would then pass or fail for nothing (run.py's children had their cache under PYTHONPYCACHEPREFIX)
        self.assertTrue(os.path.exists(g._pyc_of(path)), "no cache beside the source for the guard to read")
        self.assertFalse(g._bytecode_is_planted(path))
        # By construction, not by luck: the guard's own compile of this module (_compiled) holds until the alarm has been
        # delivered inside it, so the deadline falls in the compile every time. The handler defers there, and the compile ends;
        # the re-armed alarm then ends the call outside any compile.
        delivered, compiled, held = [], [], []
        real_handler, real_compile = g._build_deadline, compile

        def handler(signum, frame):
            delivered.append(g._compiling(frame))
            return real_handler(signum, frame)

        def held_compile(*a, **k):
            if len(a) > 1 and str(a[1]).startswith(self.lib) and not held:
                held.append(1)
                end = time.monotonic() + 10 * helpers.busy_factor()
                signal.setitimer(signal.ITIMER_REAL, 0.001)
                while not delivered and time.monotonic() < end:
                    pass
            out = real_compile(*a, **k)
            compiled.append(1)
            return out

        raised, old = False, signal.signal(signal.SIGALRM, handler)
        try:
            with mock.patch("builtins.compile", held_compile):
                try:
                    g._bytecode_is_planted(path)
                    end = time.monotonic() + 10 * helpers.busy_factor()  # outside any compile now: the re-armed alarm is due here
                    while time.monotonic() < end:
                        pass
                except g.BuildDeadline:
                    raised = True
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)
        self.assertEqual(delivered[:1], [True], "the deadline was not delivered inside the compile")  # later ones are re-arms
        self.assertEqual(compiled, [1], "the compile did not finish: the deadline took it")
        self.assertTrue(raised, "the deadline did not end the call after its compile")
        self.assertFalse(g._bytecode_is_planted(path))

    def test_the_index_builds_deadline_does_not_wait_for_the_read_before_its_compile(self):
        self.big(10)()
        path, old = next(os.path.join(self.lib, n) for n in os.listdir(self.lib) if n.endswith(".py")), signal.signal(signal.SIGALRM, g._build_deadline)
        signal.setitimer(signal.ITIMER_REAL, 0.02)
        try:
            with mock.patch.object(g, "_read_regular", lambda *_: time.sleep(5)), self.assertRaises(g.BuildDeadline):
                g._bytecode_is_planted(path)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)

    def test_a_blocked_read_of_an_import_is_still_ended(self):
        # only the compile waits: a source that is a FIFO nobody writes to would hold the hook past its deadline
        os.mkfifo(os.path.join(self.lib, "blocked_unfolded.py"))
        old = signal.signal(signal.SIGALRM, hooks._expire)
        signal.setitimer(signal.ITIMER_REAL, 0.05, 1)
        try:
            with self.assertRaises(hooks._OutOfTime):
                importlib.util.spec_from_file_location("blocked_unfolded", os.path.join(self.lib, "blocked_unfolded.py")).loader.get_code("blocked_unfolded")
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)


if __name__ == "__main__":
    unittest.main()
