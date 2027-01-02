"""fm serve / fm run with stub systemctl, journalctl and claude on PATH: no real services, sessions or network."""
import contextlib
import argparse
import functools
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

from helpers import AS_LEAD, FM, ForemanTestCase, busy_factor, git_repo, read_text, stub_claude
from test_code import CLOSE, CodeCase, plan

from sampo import cli as scli
from sampo import core as c
from sampo import ideas
from sampo import serve as sserve

REAL_SAFE_ROOT = ideas.safe_root  # T-14244: the usage-limit test keeps the real one (its folders are checked for real)
# T-14244 (decision 2026-12-14): a planning pass runs fm in a subprocess, where ideas.safe_root is the real one. It fails
# closed while / shows an owner that is neither root nor us (a user namespace such as the Bash fence shows root as the
# overflow uid): the security design (T-5706, T-11547), not a bug. Those tests skip there, naming why, and run wherever
# root is mapped (serve's verify and land runs, kith workers); RootUnmappedSkip pins that the skip is exactly that refusal.


def needs_mapped_root(fn):
    """T-14244: the test skips only where the real safe_root refuses under the environment its fm subprocess gets (HOME
    under the test's folder, as fm() sets it, and the inherited XDG_RUNTIME_DIR): an unmapped root (a user namespace) or
    a scratch folder whose parents others can write (a TMPDIR under /tmp). Anywhere the check passes, the test runs."""
    @functools.wraps(fn)
    def run(self, *a, **k):
        env = {"HOME": os.path.join(self.tmp, "nohome"), "XDG_RUNTIME_DIR": os.environ.get("XDG_RUNTIME_DIR", "")}
        with mock.patch.dict(os.environ, env):
            try:
                REAL_SAFE_ROOT()
            except OSError as e:
                self.skipTest(f"its fm subprocess needs ideas.safe_root, which refuses here by design: {e}")
        return fn(self, *a, **k)
    return run


def _private_run_state(case):
    """T-14732: give in-process run tests their own audit files, model settings and reservation locks."""
    home = case.enterContext(tempfile.TemporaryDirectory())
    state = os.path.join(home, "state")
    os.mkdir(state)
    case.enterContext(mock.patch.dict(os.environ, HOME=home, FOREMAN_HOME=home, FOREMAN_STATE=state, clear=True))
    case.enterContext(mock.patch.object(c, "real_state_dirs", return_value=[]))
    return state


class RunLockProbes(unittest.TestCase):  # T-13936: serve, hooks and session ask core.lock_held for run.lock, one answer
    def test_a_held_lock_is_live_for_all_three_and_a_missing_or_free_one_is_not_and_is_never_created(self):
        import fcntl
        from sampo import hooks, session
        d = tempfile.mkdtemp(prefix="runlock-")
        self.addCleanup(shutil.rmtree, d, True)
        p, path = types.SimpleNamespace(dir=d), os.path.join(d, "run.lock")
        state = {"run_start": 1.0}
        with mock.patch.object(sserve, "_run_state", return_value=state):
            def live():
                self.assertEqual(sserve._run_active(p), sserve._run_live(p))
                return (sserve._run_live(p), hooks._run_live(p), bool(session._queue_run(p)))
            self.assertEqual(live(), (False, None, False))  # missing: nobody's, and no file is made
            self.assertFalse(os.path.exists(path))
            open(path, "w").close()
            self.assertEqual(live(), (False, None, False))  # free: a file with no holder
            with open(path, "a") as f:
                fcntl.flock(f, fcntl.LOCK_EX)  # a run holds it exclusively
                self.assertEqual(live(), (True, "a live sampo run takes the queue", True))

    def test_a_second_reader_of_the_lock_is_no_run(self):  # the queue's own probe took it exclusively, so it saw one
        import fcntl
        d = tempfile.mkdtemp(prefix="runlock-")
        self.addCleanup(shutil.rmtree, d, True)
        with open(os.path.join(d, "run.lock"), "a") as reader:
            fcntl.flock(reader, fcntl.LOCK_SH)
            self.assertFalse(sserve._run_active(types.SimpleNamespace(dir=d)))

    def test_a_held_lock_with_no_run_state_is_not_a_queue_for_the_session(self):
        import fcntl
        from sampo import session
        d = tempfile.mkdtemp(prefix="runlock-")
        self.addCleanup(shutil.rmtree, d, True)
        p = types.SimpleNamespace(dir=d)
        with open(os.path.join(d, "run.lock"), "a") as f, mock.patch.object(sserve, "_run_state", return_value=None):
            fcntl.flock(f, fcntl.LOCK_EX)
            self.assertIsNone(session._queue_run(p))


class TargetedRunEntry(unittest.TestCase):
    """Exercise the outer command before any recovery journal or launch."""

    def setUp(self):
        from sampo import recover, sync
        self.state = _private_run_state(self)
        patch = lambda obj, key, **kw: self.enterContext(mock.patch.object(obj, key, **kw))
        self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        patch(scli, "_stack_dumps", return_value=None)
        patch(scli, "resolve", return_value=types.SimpleNamespace(dir="unused"))
        patch(c, "read_meta", return_value={"sync": True})
        self.incoming = patch(sync, "incoming", return_value=False)
        self.load = patch(sync, "import_")
        self.fold = patch(scli, "_fold_trunk_red")
        self.journal = patch(recover, "around", return_value=contextlib.nullcontext())
        self.dispatch = patch(sserve, "cmd_run", return_value=0)

    def test_invalid_target_never_becomes_a_queue_run(self):
        for flags in (["--task="], ["--task", " "], ["--task", "T-1", "--task=T-2"],
                      ["--task", "T-1", "--all-projects"]):
            with self.subTest(flags=flags):
                with self.assertRaises(SystemExit) as exit_:
                    scli._invoke(["run", *flags])
                self.assertNotEqual(exit_.exception.code, 0)
        self.fold.assert_not_called()
        self.journal.assert_not_called()
        self.dispatch.assert_not_called()

    def test_invalid_shadow_flags_never_reach_queue_maintenance_or_dispatch(self):
        for flags in (["--shadow-ticks", "0"], ["--task=T-12", "--shadow-every=1"],
                      ["--shadow", "--models", "S=sonnet", "--save"]):
            with self.subTest(flags=flags):
                with self.assertRaises(SystemExit) as exit_:
                    scli._invoke(["run", *flags])
                self.assertEqual(exit_.exception.code, 2)
        self.incoming.assert_not_called()
        self.fold.assert_not_called()
        self.journal.assert_not_called()
        self.dispatch.assert_not_called()

    def test_abbreviated_service_and_preview_flags_cannot_dispatch(self):
        for flags in (["--serv", "on"], ["--se", "off"], ["--servic=status"], ["--shad"], ["--shadow-t", "0"]):
            with self.subTest(flags=flags):
                with self.assertRaises(SystemExit) as exit_:
                    scli._invoke(["run", *flags])
                self.assertEqual(exit_.exception.code, 2)
        self.incoming.assert_not_called()
        self.fold.assert_not_called()
        self.journal.assert_not_called()
        self.dispatch.assert_not_called()
        self.assertTrue(os.path.isfile(os.path.join(self.state, "events.jsonl")), "rejections belong to the test")

    def test_preview_can_select_a_model_and_a_live_run_can_save_one(self):
        for flags in (["--shadow", "--shadow-ticks=1", "--shadow-every", "2"], ["--save"]):
            with self.subTest(flags=flags):
                self.assertEqual(scli._invoke(["run", "--task=T-12", "--models", "S=sonnet", *flags]), 0)
                args = self.dispatch.call_args.args[0]
                self.assertEqual((args.models, args.shadow, args.save), ("S=sonnet", "--shadow" in flags, "--save" in flags))

    def test_named_run_and_preview_do_not_fold_or_import_other_tasks(self):
        for flags in ([], ["--shadow"]):
            with self.subTest(flags=flags):
                self.assertEqual(scli._invoke(["run", "--task=t-12", *flags]), 0)
                self.assertEqual(self.dispatch.call_args.args[0].task, "T-12")
        self.fold.assert_not_called()
        self.incoming.return_value = True
        with mock.patch.object(c, "lock", return_value=contextlib.nullcontext()), mock.patch.object(c, "regen_views"):
            self.assertNotEqual(scli._invoke(["run", "--task", "T-12"]), 0)
        self.load.assert_not_called()
        self.assertEqual(self.dispatch.call_count, 2)

    def test_regular_queue_keeps_sync_and_duplicate_maintenance(self):
        self.assertEqual(scli._invoke(["run", "--parallel", "2"]), 0)
        self.incoming.assert_called_once()
        self.fold.assert_called_once()
        self.dispatch.assert_called_once()


class RootUnmappedSkip(unittest.TestCase):
    def test_the_planning_skip_holds_exactly_where_safe_root_refuses(self):
        import stat
        from sampo import fence

        # Exercise the actual chain walk with deterministic ancestor metadata. No process runs in this unit.
        walk = ideas._unsafe_ancestor
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(
                os.environ, HOME=home, XDG_RUNTIME_DIR=home, XDG_CACHE_HOME=""):
            os.chmod(home, 0o700)
            children = os.path.realpath(os.path.join(home, ".cache", "sampo", "children"))
            os.makedirs(children, mode=0o700)

            def owner(path):
                return types.SimpleNamespace(st_uid=root_uid if path == os.sep else os.getuid(),
                                             st_mode=stat.S_IFDIR | 0o700)

            def ancestor(path):
                return walk(path, st_of=owner)

            # The overflow UID is foreign unless the fence separately confirms this parent.
            with mock.patch.object(ideas, "_unsafe_ancestor", side_effect=ancestor), mock.patch.object(fence, "helper") as helper:
                helper.return_value.root_parent.return_value = False
                root_uid = 0
                self.assertEqual(REAL_SAFE_ROOT(), os.path.realpath(home))
                root_uid = 65534 if os.getuid() != 65534 else 65533
                with self.assertRaisesRegex(OSError, "no folder of ours"):
                    REAL_SAFE_ROOT()

    def test_real_private_planning_root_obeys_the_host_chain(self):
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(
                os.environ, HOME=home, XDG_RUNTIME_DIR=home, XDG_CACHE_HOME=""):
            os.chmod(home, 0o700)
            if ideas._unsafe_ancestor(home):
                with self.assertRaises(OSError):
                    REAL_SAFE_ROOT()
            else:
                self.assertEqual(REAL_SAFE_ROOT(), os.path.realpath(home))


class ServeCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        # T-14244: a planning worker's and a lane child's scratch folder comes from ideas.safe_root, which fails closed where
        # the folders above ours show as the overflow uid (a sandbox's user namespace; test_child_launch pins that rule).
        # These tests are about planning, not where its folder sits: the scratch is a 0700 folder of this test's own.
        scratch = os.path.join(self.tmp, "scratch-root")
        os.makedirs(scratch, mode=0o700)
        patcher = mock.patch.object(ideas, "safe_root", return_value=scratch)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.uhome = os.path.join(self.tmp, "uhome")  # HOME: systemd unit dir and ~/.claude.json live here
        self.bin = os.path.join(self.tmp, "bin")
        self.calls = os.path.join(self.tmp, "calls.log")
        os.makedirs(self.uhome)
        os.makedirs(self.bin)
        self.stub("systemctl", 'if [ "$2" = is-active ]; then echo active; fi\n')
        self.stub("journalctl", 'echo "Error: Workspace not trusted."\necho "session https://claude.ai/code/x?t=1"\n')
        self.stub("claude", "")
        self.stub("loginctl", 'if [ "$1" = show-user ]; then echo yes; fi\n')
        self.trust(self.repo)
        self.fm("init")
        self.slug = c.find_project(self.repo).slug
        self.unit = os.path.join(self.uhome, ".config", "systemd", "user", f"foreman-serve-{self.slug}.service")

    def stub(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write(f'#!/usr/bin/env bash\necho "{name} $*" >> {self.calls}\n' + body)
        os.chmod(path, 0o755)

    def trust(self, path):
        with open(os.path.join(self.uhome, ".claude.json"), "w") as f:
            json.dump({"projects": {path: {"hasTrustDialogAccepted": True}}}, f)

    def env(self, **extra):
        return dict({"HOME": self.uhome, "XDG_CONFIG_HOME": os.path.join(self.uhome, ".config"),
                     "PATH": self.bin + os.pathsep + os.environ["PATH"]}, **extra)

    def serve(self, *args, check=True):
        return self.fm("serve", *args, check=check, env=self.env())

    def called(self):
        return read_text(self.calls) if os.path.exists(self.calls) else ""

    def meta(self):
        return c.read_meta(c.find_project(self.repo))


class Serve(ServeCase):
    def test_start_writes_and_enables_a_unit_and_sets_full_auto_drive(self):
        self.fm("autonomy", "standard")
        self.fm("drive", "off")
        self.serve()
        unit = read_text(self.unit)
        for needle in ("Managed by Sampo", f"WorkingDirectory={self.repo}", "Type=simple", "Restart=always",
                       "StartLimitBurst=", "env claude remote-control", "--spawn same-dir", "StandardOutput=null"):
            self.assertIn(needle, unit)
        self.assertNotIn("--permission-mode", unit, "the user's own default mode applies unless one is given")
        self.assertIn(f"systemctl --user enable --now foreman-serve-{self.slug}.service", self.called())
        self.assertNotIn("claude ", self.called(), "serve never runs claude itself (remote-control --help blocks)")
        m = self.meta()
        self.assertEqual((m["autonomy"], m["drive"]), ("full", True))
        self.assertEqual((m["serve"]["prev_autonomy"], m["serve"]["prev_drive"]), ("standard", False))

    def test_linger_is_enabled_so_the_unit_outlives_the_login(self):
        # without linger, systemd --user (and the unit) stops when the SSH session that ran fm serve ends
        self.serve()
        self.assertNotIn("enable-linger", self.called())
        self.stub("loginctl", 'if [ "$1" = show-user ]; then echo no; fi\n')
        out = self.serve().stdout
        self.assertIn("loginctl enable-linger", self.called())
        self.assertIn("linger is off", out)

    def test_stop_reverses_everything(self):
        self.fm("autonomy", "standard")
        self.serve()
        self.serve("stop")
        self.assertFalse(os.path.exists(self.unit))
        self.assertIn(f"systemctl --user disable --now foreman-serve-{self.slug}.service", self.called())
        m = self.meta()
        self.assertEqual((m["autonomy"], m["drive"]), ("standard", True))
        self.assertNotIn("serve", m)

    def test_untrusted_workspace_is_refused_with_the_reason(self):
        self.trust(os.path.join(self.tmp, "elsewhere"))
        p = self.serve(check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("trust", p.stderr)
        self.assertFalse(os.path.exists(self.unit))
        self.trust(self.tmp)  # Claude Code checks the repo root itself: a trusted parent folder doesn't count
        self.assertNotEqual(self.serve(check=False).returncode, 0)
        self.trust(self.repo)
        self.serve(os.path.join(self.repo, "."))

    def test_permission_mode_given_or_sensitive(self):
        self.serve("--permission-mode", "acceptEdits")
        self.assertIn("--permission-mode acceptEdits", read_text(self.unit))
        self.serve("stop")
        self.fm("sensitive", "on")
        self.serve()
        self.assertIn("--permission-mode default", read_text(self.unit), "sensitive repos approve from the phone")
        self.assertNotEqual(self.serve("--permission-mode", "yolo", check=False).returncode, 0)

    def test_status_names_the_unit_state_and_the_last_error_when_down(self):
        self.serve()
        out = self.serve("status").stdout
        for needle in (self.slug, "active", self.repo, "idle"):
            self.assertIn(needle, out)
        self.assertNotIn("Workspace not trusted", out)
        self.stub("systemctl", 'if [ "$2" = is-active ]; then echo failed; fi\n')
        out = self.serve("status").stdout
        self.assertIn("Workspace not trusted", out)
        self.assertNotIn("https://", out, "the session URL is never shown")
        self.assertIn("still full autonomy with drive on", out, "a dead unit leaves the project in serve mode")

    def test_unit_status_enabled_reports_enabled_as_well_as_active(self):  # T-8408: an active unit that is not enabled
        self.serve()
        self.stub("systemctl", 'case "$2" in is-active) echo active;; is-enabled) echo disabled;; esac\n')
        self.assertIn(f"{self.slug}: active · disabled · ", self.serve("status").stdout,
                      "a unit that runs now but comes back after no reboot says so")
        self.stub("systemctl", 'case "$2" in is-active) echo active;; is-enabled) echo enabled;; esac\n')
        self.assertIn(f"{self.slug}: active · enabled · ", self.serve("status").stdout)

    def test_status_json_lists_units_for_the_desktop_app(self):  # T-0328
        self.assertEqual(json.loads(self.serve("status", "--json").stdout), {"v": 1, "units": []})
        self.serve()
        units = json.loads(self.serve("status", "--json").stdout)["units"]
        self.assertEqual([(u["project"], u["state"], u["root"], u["active"]) for u in units],
                         [(self.slug, "active", self.repo, None)])
        self.stub("systemctl", 'if [ "$2" = is-active ]; then echo failed; fi\n')
        u = json.loads(self.serve("status", "--json").stdout)["units"][0]
        self.assertEqual(u["state"], "failed")
        self.assertIn("Workspace not trusted", " ".join(u["log"]))
        self.assertNotIn("https://", " ".join(u["log"]))

    def test_control_characters_never_reach_the_unit_file(self):
        # a newline in the repo path or PATH would end its line and start a new unit directive
        bad = type("P", (), {"root": "/srv/app\nExecStartPre=/bin/evil", "slug": "app-1"})()
        with self.assertRaises(c.PolicyError):
            sserve.unit_text(bad, None)
        p = c.find_project(self.repo)
        old = os.environ["PATH"]
        os.environ["PATH"] = old + ":/x\nExecStartPre=/bin/evil"
        try:
            text = sserve.unit_text(p, None)
        finally:
            os.environ["PATH"] = old
        self.assertNotIn("\nExecStartPre", text)

    def test_units_of_another_foreman_install_are_left_alone(self):
        self.serve()
        other = self.unit.replace(self.slug, "elsewhere-123456")
        with open(self.unit) as f:
            text = f.read().replace(self.home, "/other/foreman")
        with open(other, "w") as f:
            f.write(text)
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(self.unit))
        self.assertTrue(os.path.exists(other))

    def test_refuses_while_fm_run_works_here(self):
        import fcntl
        with open(os.path.join(c.find_project(self.repo).dir, "run.lock"), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            p = self.serve(check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("fm run", p.stderr)

    def test_uninstall_user_stops_serve_units(self):
        self.serve()
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(self.unit))
        self.assertIn("disable --now", self.called())

    def test_uninstall_user_finds_a_serve_unit_written_under_another_config_home(self):  # f-7175a229
        self.serve()
        name = os.path.basename(self.unit)
        elsewhere = os.path.join(self.tmp, "other-config", "systemd", "user", name)  # a real XDG config home's unit dir
        os.makedirs(os.path.dirname(elsewhere))
        os.rename(self.unit, elsewhere)
        # the stub answers FragmentPath for this unit only: `show` for any other name (the factory hub's and agent's, T-12236)
        # gave this unit's file back, so their removal took it before the serve unit's own stop (f-7175a229)
        self.stub("systemctl", f'case "$2" in list-unit-files) echo "{name} enabled enabled";;\n'
                               f'show) case "$6" in {name}) echo "{elsewhere}";; esac;; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            self.assertEqual(sserve.units(), {}, "this config home holds none: plain units() looks only here")
            self.assertEqual(list(sserve.units(ask_systemd=True)), [self.slug])
        dry = self.fm("uninstall-user", "--dry-run", env=self.env()).stdout
        self.assertIn(self.slug, dry)
        self.assertTrue(os.path.exists(elsewhere), "a dry run removes nothing")
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(elsewhere))
        self.assertIn(f"disable --now {name}", self.called())

    def test_a_unit_path_outside_systemd_user_dirs_is_never_removed(self):
        # SECURITY: systemd's FragmentPath is not a removal target by itself. A file holding the sampo MARK and this
        # home's tag is still not ours unless it is named for the unit and sits in a systemd user unit directory.
        self.serve()
        name = os.path.basename(self.unit)
        text = f"{sserve.MARK}\n{sserve.HOME_TAG}{c.foreman_home()}\n[Service]\nExecStart=/bin/true\n"
        planted = {"outside-user-dirs": os.path.join(self.tmp, "planted", name),
                   "wrong-basename": os.path.join(self.tmp, "planted", "evil.service")}
        for path in planted.values():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)
        os.remove(self.unit)
        for label, path in planted.items():
            self.stub("systemctl", f'case "$2" in list-unit-files) echo "{name} enabled enabled";;\n'
                                   f'show) echo "{path}";; esac\n')
            with self.subTest(label), mock.patch.dict(os.environ, self.env()):
                self.assertEqual(sserve.units(ask_systemd=True), {})
                done = sserve.stop(self.slug, ask_systemd=True)
                self.assertFalse(any(line.startswith("stopped and removed") for line in done), done)
                self.assertTrue(os.path.exists(path), "a file outside a systemd user unit dir is never removed")
        # the positive branch: the same file, named for the unit, under a systemd user unit dir, is found and confined
        inside = os.path.join(self.tmp, "other-config", "systemd", "user", name)
        os.makedirs(os.path.dirname(inside), exist_ok=True)
        with open(inside, "w") as f:
            f.write(text)
        self.stub("systemctl", f'case "$2" in list-unit-files) echo "{name} enabled enabled";;\n'
                               f'show) echo "{inside}";; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            self.assertEqual(sserve.units(ask_systemd=True), {self.slug: os.path.realpath(inside)})

    def test_a_run_unit_path_outside_systemd_user_dirs_is_never_removed(self):  # T-12681: the run units' lookup, as units()
        run = sserve.run_unit_name("planted")
        text = f"{sserve.RUN_MARK}\n{sserve.HOME_TAG}{c.foreman_home()}\n[Service]\nExecStart=/bin/true\n"
        path = os.path.join(self.tmp, "planted", run)
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.write(text)
        self.stub("systemctl", f'case "$2" in list-unit-files) echo "{run} enabled enabled";;\n'
                               f'show) echo "{path}";; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            self.assertEqual(sserve.run_units(ask_systemd=True), {})
        self.assertTrue(os.path.exists(path), "a run unit outside a systemd user unit dir is never removed")

    def test_a_run_unit_fragment_outside_systemd_user_dirs_is_neither_written_nor_removed(self):  # T-12754, T-14880
        run = sserve.run_unit_name(self.slug)
        text = f"{sserve.RUN_MARK}\n{sserve.HOME_TAG}{c.foreman_home()}\n[Service]\nExecStart=/bin/true\n"
        foreign = os.path.join(self.tmp, "planted", run)
        os.makedirs(os.path.dirname(foreign))
        with open(foreign, "w") as f:
            f.write(text)
        self.stub("systemctl", f'case "$2" in show) echo "{foreign}";; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            ours = os.path.join(sserve.unit_dir(), run)
            self.assertEqual(sserve._run_unit_path(self.slug), ours, "on and off use this shell's unit dir instead")
            sserve._remove_run_units({self.slug: foreign})
        self.assertTrue(os.path.exists(foreign), "a foreign FragmentPath is never removed")
        inside = os.path.join(self.tmp, "other-config", "systemd", "user", run)
        os.makedirs(os.path.dirname(inside))
        with open(inside, "w") as f:
            f.write(text)
        self.stub("systemctl", f'case "$2" in show) echo "{inside}";; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            self.assertEqual(sserve._run_unit_path(self.slug), os.path.realpath(inside), "a unit in a systemd user dir is kept")


class ParkLinksUrgent(unittest.TestCase):  # T-11356: a red park links the open urgent tasks that name its classes
    RED = "2026-12-21T10:00:00Z"

    def task(self, tid, request, priority="normal", status="captured", lane_stop=None, park=None):
        b = c.Brief.new(tid, f"task {tid}", "FIX", "S", raw=request, priority=priority, status=status)
        if lane_stop:
            b.meta["lane_stop"] = lane_stop
        if park is not None:
            b.meta["park_classes"] = park
        return b

    def test_a_park_naming_an_urgent_tasks_class_links_it(self):
        lane = self.task("T-9", "lane", status="planned", lane_stop=f"refused {self.RED}", park=["test_fast_equiv.Diff"])
        urgent = self.task("T-1", "The test_fast_equiv class is red", priority="urgent")
        self.assertEqual(c.park_linked_ids([lane, urgent]), {"T-1"})

    def test_a_non_urgent_task_naming_the_class_stays_put(self):
        lane = self.task("T-9", "lane", status="planned", lane_stop=f"refused {self.RED}", park=["test_fast_equiv"])
        plain = self.task("T-2", "test_fast_equiv is red")
        self.assertEqual(c.park_linked_ids([lane, plain]), set())

    def test_a_name_that_only_contains_the_class_does_not_link(self):
        lane = self.task("T-9", "lane", status="planned", lane_stop=f"refused {self.RED}", park=["test_fast"])
        urgent = self.task("T-1", "test_fast_equiv is red", priority="urgent")
        self.assertEqual(c.park_linked_ids([lane, urgent]), set())

    def test_the_link_clears_when_the_lane_merges(self):
        lane = self.task("T-9", "lane", status="planned", lane_stop=f"merged {self.RED}", park=["test_fast_equiv"])
        urgent = self.task("T-1", "test_fast_equiv is red", priority="urgent")
        self.assertEqual(c.park_linked_ids([lane, urgent]), set())

    def test_a_linked_urgent_task_sorts_first(self):
        urgent = self.task("T-1", "test_fast_equiv is red", priority="urgent")
        other = self.task("T-2", "another urgent request", priority="urgent")
        self.assertLess(c._key(urgent, None, True), c._key(other, None, False))


class StopWorker(unittest.TestCase):
    @unittest.skipUnless(os.path.exists("/proc/self/stat"), "tree tracking requires procfs")
    def test_stop_reaches_a_descendant_that_left_the_workers_group(self):
        code = ("import subprocess, sys, time\n"
                "g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(9)'], start_new_session=True)\n"
                "print(g.pid, flush=True)\n"
                "time.sleep(9)\n")
        with subprocess.Popen([sys.executable, "-c", code], start_new_session=True, stdout=subprocess.PIPE, text=True) as proc:
            try:
                grand = int(proc.stdout.readline())
                born = c.proc_ticks(grand)
                self.assertTrue(born)
                sserve._stop(proc)
                end = time.monotonic() + 2
                while c.proc_ticks(grand) == born and time.monotonic() < end:
                    time.sleep(.025)
                self.assertNotEqual(c.proc_ticks(grand), born)
            finally:
                if proc.poll() is None:
                    c.kill_tree(proc.pid)

    @unittest.skipUnless(os.path.exists("/proc/self/stat"), "tree tracking requires procfs")
    def test_stop_sends_term_first_and_kills_only_what_ignores_it(self):  # T-14935
        code = ("import os, signal, subprocess, sys, time\n"
                "lock = sys.argv[1]\n"
                "def term(*a):\n"  # git's way: a TERM removes the index.lock, and a KILL never would
                "    os.remove(lock)\n    os._exit(0)\n"
                "signal.signal(signal.SIGTERM, term)\n"
                "ign = subprocess.Popen([sys.executable, '-c', 'import signal, time, sys; "
                "signal.signal(signal.SIGTERM, signal.SIG_IGN); open(sys.argv[1] + \".ready\", \"w\").close(); "
                "time.sleep(60)', lock])\n"
                "while not os.path.exists(lock + '.ready'):\n    time.sleep(.01)\n"
                "open(lock, 'w').close()\n"
                "print(ign.pid, flush=True)\n"
                "time.sleep(60)\n")
        with tempfile.TemporaryDirectory() as tmp:
            lock = os.path.join(tmp, "index.lock")
            with subprocess.Popen([sys.executable, "-c", code, lock], start_new_session=True, stdout=subprocess.PIPE,
                                  text=True) as proc:
                try:
                    ignorer = int(proc.stdout.readline())
                    self.assertTrue(c.proc_ticks(ignorer))
                    sserve._stop(proc)  # raises if the child that ignores TERM were left running
                    self.assertFalse(os.path.exists(lock), "the leader got its TERM and removed its lock")
                    self.assertEqual(c.proc_ticks(ignorer), 0)
                finally:
                    if proc.poll() is None:
                        c.kill_tree(proc.pid)

    def test_a_surviving_worker_does_not_trap_the_scheduler_or_look_finished(self):
        proc = mock.Mock(pid=98765)
        proc.wait.side_effect = subprocess.TimeoutExpired("worker", 10)
        with mock.patch.object(c, "kill_tree"), mock.patch.object(c, "kill_group"), self.assertRaises(c.PolicyError):
            sserve._stop(proc)
        self.assertGreater(proc.wait.call_args.kwargs["timeout"], 0)


class RunCase(ServeCase):
    def setUp(self):
        super().setUp()
        # a stub session that finishes whatever task it is scoped to, the way a real one would through fm
        fm = f"{sys.executable} {FM}"
        self.finisher = (f't=$FOREMAN_DRIVE_TASK\necho "session for $t"\n{fm} focus $t >/dev/null\n'
                         f'{fm} task step $t done 1 --evidence x ok >/dev/null\n'
                         f'{fm} task ac $t check 1 --evidence x ok >/dev/null\n'
                         f'{fm} task audit $t self x ok >/dev/null\n'
                         f'{fm} task set $t --section "Regression test" --text "none: stub" >/dev/null\n{fm} task done $t\n')

    def pool_finisher(self):
        """The finisher for a session of the pool, whose close is the lead's: its own `task done` is refused (T-5870)."""
        return self.finisher.replace(f"{sys.executable} {FM} task done", f"{AS_LEAD}{sys.executable} {FM} task done").rstrip("\n")

    def task(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works",
                                  "--step", "fix it", "--json").stdout)["id"]

    def run_fm(self, *args, check=True):
        return self.fm("run", *args, check=check, env=self.env())


class LiveSessionPick(RunCase):  # T-11387: the runner skips the main checkout's active task while a live session holds it
    def test_a_fresh_session_marker_skips_only_the_main_active_task(self):
        p = c.find_project(self.repo)
        held, other = self.task("held by a live session"), self.task("independent repair")
        b = c.find_brief(p, held)
        b.meta.update(status="active")
        c.save_brief(p, b)
        self.assertEqual(sserve._next_runnable(p, set(), set()).id, held, "no session: the active task still goes first")
        marker = os.path.join(c.state_dir(), "sessions", "live-session.seen")
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        with open(marker, "w") as f:
            f.write(f"4242 {p.slug}")
        try:
            self.assertEqual(sserve._next_runnable(p, set(), set()).id, other, "a live session's focus is its own")
        finally:
            os.remove(marker)
        self.assertEqual(sserve._next_runnable(p, set(), set()).id, held)

    def test_an_explicit_task_is_not_held_back_by_a_live_session_marker(self):  # T-11387: the user named it with --task
        p = c.find_project(self.repo)
        held = self.task("held by a live session")
        b = c.find_brief(p, held)
        b.meta.update(status="active")
        c.save_brief(p, b)
        marker = os.path.join(c.state_dir(), "sessions", "live-session.seen")
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        with open(marker, "w") as f:
            f.write(f"4242 {p.slug}")
        try:
            self.assertEqual(sserve._next_runnable(p, sserve.Skip(only=held), set()).id, held,
                             "a named task runs even while a live session's marker is fresh")
        finally:
            os.remove(marker)


class LaunchBalances(RunCase):
    def setUp(self):
        super().setUp()
        from sampo import pilotsig
        tid = self.task("check the bounds before starting")
        self.p = c.find_project(self.repo)
        self.assertTrue(pilotsig.fix_window(self.p, tid, "ours", 60))
        self.b = c.find_brief(self.p, tid)
        self.spawn = self.enterContext(mock.patch.object(sserve, "_launch_session"))
        self.spawn.return_value.pid = None
        self.spawn.return_value.poll.return_value = 0
        self.start = time.time() - 60

    def launch(self):
        return sserve._launch_serial(self.p, self.b, "ours", ["stub"])

    def seed(self, total):
        from sampo import cost
        path = cost._cache_path(self.p)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c.write_atomic(path, json.dumps({"size": 0, "ts": time.time(), "costs": {"T-1": total}}))

    def at_lock(self, change):
        lock = c.lock
        pending = [change]

        @contextlib.contextmanager
        def wait(folder, *args, **kw):
            if folder == self.p.dir and pending:
                pending.pop()()
            with lock(folder, *args, **kw):
                yield

        self.enterContext(mock.patch.object(c, "lock", wait))

    def test_spend_and_transcript_reads_leave_the_lock_free_but_spawn_holds_it(self):
        from sampo import budget, cost
        self.seed(100)
        c.update_meta(self.p, contract={"started": self.start, "tokens": 500, "usd": 1})
        checks = []

        def observe(fn):
            def read(*args, **kw):
                with c.lock(self.p.dir, timeout=0):
                    checks.append(fn.__name__)
                return fn(*args, **kw)
            return read

        def spawn(*args, **kw):
            with self.assertRaises(c.LockTimeout), c.lock(self.p.dir, timeout=0):
                self.fail("spawn lost its lock")
            return self.spawn.return_value

        self.spawn.side_effect = spawn
        with mock.patch.object(budget, "ledger", observe(budget.ledger)), \
                mock.patch.object(cost, "_transcripts_size", observe(cost._transcripts_size)), \
                mock.patch.object(cost, "_read_cache", observe(cost._read_cache)):
            self.assertIs(self.launch(), self.spawn.return_value)
        self.assertTrue({"ledger", "_transcripts_size", "_read_cache"} <= set(checks))

    def test_a_charge_while_waiting_stops_the_worker(self):
        from sampo import budget
        c.update_meta(self.p, contract={"started": self.start, "usd": 1})
        self.at_lock(lambda: budget.record("run", 1, project=self.p.slug))
        self.assertIsNone(self.launch())
        self.spawn.assert_not_called()
        self.assertEqual(c.read_meta(self.p)["contract"]["ended"], "spend")

    def test_a_token_update_while_waiting_uses_the_new_total_and_keeps_other_metadata(self):
        self.seed(500)
        c.update_meta(self.p, contract={"started": self.start, "tokens": 100, "tokens0": 500})

        def change():
            self.seed(600)
            c.update_meta(self.p, run_next={"task": "T-9001"})

        self.at_lock(change)
        self.assertIsNone(self.launch())
        self.spawn.assert_not_called()
        meta = c.read_meta(self.p)
        self.assertEqual(meta["run_next"], {"task": "T-9001"})
        self.assertEqual((meta["contract"]["ended"], meta["contract"]["tokens_used"]), ("tokens", 100))

    def test_a_replacement_during_the_wait_gets_its_own_baseline(self):
        self.seed(500)
        c.update_meta(self.p, contract={"started": self.start, "tokens": 100, "tokens0": 500})
        replacement = {"started": self.start + 1, "tokens": 100, "tokens0": 300}
        self.at_lock(lambda: c.update_meta(self.p, contract=replacement))
        self.assertIsNone(self.launch())
        self.spawn.assert_not_called()
        saved = c.read_meta(self.p)["contract"]
        self.assertEqual((saved["started"], saved["ended"], saved["tokens_used"]), (replacement["started"], "tokens", 200))

    def test_a_cold_token_check_only_reads_spend_once(self):
        from sampo import budget, cost
        c.update_meta(self.p, contract={"started": self.start, "tokens": 500, "usd": 1})
        with mock.patch.object(sserve, "_spend_hold", return_value=""), \
                mock.patch.object(budget, "ledger", wraps=budget.ledger) as ledger, \
                mock.patch.object(cost, "project_folders", return_value=[]), \
                mock.patch.object(cost, "foreign_stores", return_value=[]):
            self.assertIs(self.launch(), self.spawn.return_value)
        self.assertEqual(ledger.call_count, 1)

    def test_remaining_time_and_dollars_do_not_need_a_token_cache(self):
        from sampo import cost
        c.update_meta(self.p, contract={"started": self.start, "until": self.start + 3600, "usd": 1})
        with mock.patch.object(cost, "_read_cache", side_effect=AssertionError("unexpected token read")):
            self.assertIs(self.launch(), self.spawn.return_value)

    def test_small_transcript_growth_while_blocked_counts_even_without_a_cache_update(self):
        from sampo import cost
        self.seed(0)
        c.update_meta(self.p, contract={"started": self.start, "tokens": 100})
        folder = os.path.join(self.p.dir, "transcripts")
        os.mkdir(folder)
        lock = c.lock
        waiting = [True]

        @contextlib.contextmanager
        def contend(path, *args, **kw):
            if path == self.p.dir and waiting:
                waiting.clear()
                with open(os.path.join(folder, "sid.jsonl"), "w") as f:
                    json.dump(dict(type="assistant", sessionId="sid", timestamp=c.now(),
                                   message=dict(id="reply", role="assistant", content=[],
                                                usage=dict(input_tokens=125, output_tokens=0))), f)
                if kw.get("timeout") == 0:
                    raise c.LockTimeout("contended")
            with lock(path, *args, **kw):
                yield

        with mock.patch.object(cost, "project_folders", return_value=[folder]), \
                mock.patch.object(cost, "foreign_stores", return_value=[]), mock.patch.object(c, "lock", contend):
            self.assertIsNone(self.launch())
        self.spawn.assert_not_called()
        self.assertEqual(c.read_meta(self.p)["contract"]["tokens_used"], 125)

    def test_a_temporary_balance_read_failure_retries_only_the_measurement(self):
        import errno
        from sampo import cost
        self.seed(10)
        c.update_meta(self.p, contract={"started": self.start, "tokens": 100})
        with mock.patch.object(cost, "_transcripts_size", side_effect=[OSError(errno.EAGAIN, "busy"), 0]) as read:
            self.assertIs(self.launch(), self.spawn.return_value)
        self.assertEqual(read.call_count, 2)
        self.spawn.assert_called_once()

    def test_a_measurement_retry_rechecks_spend_outside_the_lock(self):
        import errno
        from sampo import budget, cost
        self.seed(10)
        c.update_meta(self.p, contract={"started": self.start, "tokens": 100, "usd": 1})

        def interrupted(p):
            with c.lock(p.dir, timeout=0):
                budget.record("run", 1, project=p.slug)
            raise OSError(errno.EINTR, "interrupted")

        with mock.patch.object(cost, "_transcripts_size", interrupted):
            self.assertIsNone(self.launch())
        self.spawn.assert_not_called()
        self.assertEqual(c.read_meta(self.p)["contract"]["ended"], "spend")

    def test_a_persistent_or_invalid_balance_still_refuses_before_launch(self):
        import errno
        from sampo import cost
        self.seed(10)
        c.update_meta(self.p, contract={"started": self.start, "tokens": 100})
        for error, attempts in ((OSError(errno.EAGAIN, "busy"), 3), (FileNotFoundError(), 1),
                                (PermissionError(), 1), (ValueError(), 1)):
            with self.subTest(error=error), mock.patch.object(cost, "_transcripts_size", side_effect=error) as read:
                with self.assertRaisesRegex(c.PolicyError, "cannot verify contract balance"):
                    self.launch()
                self.assertEqual(read.call_count, attempts)
        self.spawn.assert_not_called()

    def test_a_temporary_error_at_spawn_cannot_repeat_the_launch(self):
        import errno
        self.spawn.side_effect = OSError(errno.EAGAIN, "busy")
        with self.assertRaises(BlockingIOError):
            self.launch()
        self.spawn.assert_called_once()

    def test_unreadable_balances_refuse_launch(self):
        from sampo import budget, cost
        c.update_meta(self.p, contract={"started": self.start, "tokens": 100})
        os.makedirs(cost._cache_path(self.p))  # unreadable as a file, even when the test runs as root
        with self.assertRaises(c.PolicyError):
            self.launch()
        c.update_meta(self.p, contract={"started": self.start, "usd": 1})
        with open(budget._path("spend.jsonl"), "w") as f:
            f.write("{")
        with self.assertRaises(c.PolicyError):
            self.launch()
        self.spawn.assert_not_called()

    def test_an_old_receipt_cannot_replace_a_new_contract(self):
        from sampo import contract
        c.update_meta(self.p, contract={"started": self.start, "usd": 0})
        replacement = {"started": self.start + 1, "until": self.start + 10}
        self.at_lock(lambda: c.update_meta(self.p, contract=replacement))
        self.assertEqual(contract.over(self.p), "time")
        self.assertEqual(c.read_meta(self.p)["contract"]["started"], replacement["started"])

    def test_a_charge_during_the_final_brief_check_refuses_the_stale_launch(self):
        from sampo import budget
        c.update_meta(self.p, contract={"started": self.start, "usd": 1})
        original = sserve._contract_ok

        def charge(*args, **kw):
            budget.record("run", 1, project=self.p.slug)
            return original(*args, **kw)

        with mock.patch.object(sserve, "_contract_ok", charge), self.assertRaises(c.PolicyError):
            self.launch()
        self.spawn.assert_not_called()

    def test_the_deadline_can_pass_while_waiting(self):
        from sampo import contract
        clock = mock.Mock(wraps=time)
        clock.time.return_value = self.start + 5
        c.update_meta(self.p, contract={"started": self.start, "until": self.start + 10})
        self.at_lock(lambda: setattr(clock.time, "return_value", self.start + 12))
        with mock.patch.object(contract, "time", clock):
            self.assertIsNone(self.launch())
        self.spawn.assert_not_called()
        self.assertEqual(c.read_meta(self.p)["contract"]["ended"], "time")


class SerialHeldByLiveWorker(RunCase):
    def test_a_late_pick_cannot_overwrite_another_workers_window(self):
        from sampo import pilotsig
        tid = self.task("late pick")
        p = c.find_project(self.repo)
        self.assertTrue(pilotsig.fix_window(p, tid, "old", 60))
        b = c.find_brief(p, tid)
        self.assertFalse(pilotsig.fix_window(p, tid, "new", 60, held_by=lambda current: current.id == tid))
        self.assertTrue(c.fix_window_open(c.find_brief(p, tid).meta, "old"))
        with mock.patch.object(sserve, "_launch_session") as spawn:
            with self.assertRaises(c.PolicyError):
                sserve._launch_serial(p, b, "new", ["claude"])
            spawn.assert_not_called()

    def test_pressure_cannot_consume_a_retained_return_at_the_last_launch_check(self):
        from sampo import lanes
        tid = self.task("preserve return")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["returned_tip"] = "a" * 40
        c.save_brief(p, b)
        with mock.patch.object(lanes, "queue_pressure", return_value="memory short"), \
                mock.patch.object(sserve.subprocess, "Popen") as spawn, \
                mock.patch.object(sserve, "_run_hands", return_value={}):
            with self.assertRaisesRegex(sserve.StartPressure, "memory short"):
                sserve._launch_lane_session(p, b, b, ["/bin/false"], resuming=True)
            spawn.assert_not_called()
        self.assertEqual(c.find_brief(p, tid).meta.get("returned_tip"), "a" * 40)

    def test_a_failed_stamp_stops_the_untracked_child(self):
        from sampo import pilotsig
        tid = self.task("cannot record")
        p = c.find_project(self.repo)
        self.assertTrue(pilotsig.fix_window(p, tid, "ours", 60))
        b = c.find_brief(p, tid)
        child = mock.Mock(pid=os.getpid())
        child.poll.return_value = None
        with mock.patch.object(sserve, "_launch_session", return_value=child), \
                mock.patch.object(c, "save_brief", side_effect=OSError("full")), \
                mock.patch.object(sserve, "_stop") as stop:
            with self.assertRaisesRegex(OSError, "full"):
                sserve._launch_serial(p, b, "ours", ["claude"])
            stop.assert_called_once_with(child)

    def test_a_surviving_worker_blocks_a_second_named_run(self):
        from sampo import bus
        tid = self.task("keep it single")
        self.stub("claude", self.finisher)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        rec = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        self.assertEqual(bus.proc_state(rec), "alive")
        b.meta["worker_proc"] = rec
        c.save_brief(p, b)
        self.run_fm("--task", tid, check=False)
        self.assertNotIn("claude ", self.called())
        self.assertEqual(c.find_brief(p, tid).meta["worker_proc"], rec)
        self.assertFalse(c.find_brief(p, tid).meta.get("fix_window"))

    def test_a_serial_launch_leaves_a_process_stamp_and_exit_allows_a_new_attempt(self):
        from sampo import bus
        tid = self.task("one stamped attempt")
        self.stub("claude", self.finisher)
        self.run_fm("--task", tid)
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(bus.proc_state(b.meta.get("worker_proc")), "stopped")
        self.assertFalse(sserve._worker_holds(b))


class CumulativeSpendCap(RunCase):
    def _planned(self, tier, kind, scope="x.py"):
        from helpers import valid_m_plan
        interpretation, approach = valid_m_plan()
        return self.fm_json("task", "new", f"{kind} {tier}", "--type", kind, "--tier", tier,
                            "--interpretation", interpretation, "--approach", approach, "--ac", "works :: true",
                            "--step", "work in a.py", "--scope", scope, "--json")["id"]

    def test_adaptive_routing_protects_large_security_and_performance_without_overriding_models(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        args = types.SimpleNamespace(runner=None)
        open(os.path.join(p.dir, "run.adaptive"), "w").close()
        with mock.patch.object(lanes, "route", return_value=("haiku", "probe", True)) as route:
            for tier, kind, expected in (("L", "FEATURE", "sonnet"), ("M", "SECURITY", "sonnet"),
                                         ("M", "PERFORMANCE", "sonnet"), ("M", "FIX", "haiku")):
                with self.subTest(tier=tier, kind=kind):
                    tid = self._planned(tier, kind)
                    b = c.find_brief(p, tid)
                    self.assertEqual(sserve._routed(p, b, {}, args), {tier: expected})
                    stamped = c.find_brief(p, tid)
                    self.assertEqual(stamped.meta.get("builder_model"), expected)
                    self.assertEqual(bool(stamped.meta.get("route_probe")), expected == "haiku")
            b = c.find_brief(p, self._planned("M", "SECURITY"))
            pinned = {"M": "haiku"}
            self.assertIs(sserve._routed(p, b, pinned, args), pinned)
            route.return_value = ("opus", "stronger", False)
            self.assertEqual(sserve._routed(p, b, {}, args), {"M": "opus"})

    def test_a_planned_l_runs_on_its_route_not_on_the_builders_default_model(self):  # T-7150
        from sampo import lanes
        p = c.find_project(self.repo)
        b = c.find_brief(p, self._planned("L", "FEATURE"))
        args = types.SimpleNamespace(runner=None, permission_mode=None, no_sandbox=True)
        with mock.patch.object(lanes, "route", return_value=("sonnet", "the route's pick", False)) as route:
            models = sserve._routed(p, b, {}, args)
        self.assertEqual((models, route.call_args[0][1]), ({"L": "sonnet"}, "M"))
        cmd = sserve._claude_cmd(p, b, args, models)
        self.assertEqual(cmd[cmd.index("--model") + 1], "sonnet")

    def test_adaptive_performance_floor_also_applies_to_light_lane_briefs(self):
        p = c.find_project(self.repo)
        tid = self._planned("M", "PERFORMANCE", "tests/test_x.py")
        with mock.patch.dict(os.environ, {"FOREMAN_PROCESS_TIER": ""}):
            self.assertEqual(c.plan_ptier(c.find_brief(p, tid))[0], "trivial")
        for adaptive, extra, expected in ((False, (), "haiku"), (True, (), "sonnet"), (True, ("--model", "haiku"), "haiku")):
            if adaptive:
                open(os.path.join(p.dir, "run.adaptive"), "a").close()
            out = self.fm("lane", "brief", tid, *extra, env={"FOREMAN_PROCESS_TIER": ""}).stdout
            self.assertEqual(c.find_brief(p, tid).meta.get("builder_model"), expected, out[:500])

    def test_serial_cap_holds_only_the_capped_task_until_a_decision_lifts_it(self):
        from sampo import budget
        capped = self.task("first")
        other = self.task("second")
        self.fm("budget", "set", "--task", "8")
        self.fm("budget", "set", "--day", "100", "--because", "a test")  # the day has room: this is about the task's cap
        budget.record("run.build", 8, project=self.slug, child={"task": capped})
        self.stub("claude", self.finisher)
        result = self.run_fm()
        self.assertIn(f"{capped}: $8.00", result.stdout)
        self.assertIn(f"Next: {other}: $0.00", result.stdout)
        p = c.find_project(self.repo)
        self.assertEqual(c.find_brief(p, capped).status, "planned")
        self.assertEqual(c.find_brief(p, other).status, "done")
        self.fm("budget", "set", "--task", "20", "--because", "approved retry")
        again = self.run_fm()
        self.assertIn(f"Next: {capped}: $8.00", again.stdout)
        self.assertEqual(c.find_brief(p, capped).status, "done")

    def test_launch_cap_stops_before_wait_retry_or_detached_failover(self):
        tid = self.task("retry")
        self.fm("budget", "set", "--task-launches", "1")
        self.stub("claude", 'echo "You\'ve hit your weekly limit" >&2\nexit 1\n')
        result = self.run_fm("--wait", "0.0003", "--failover", "code", check=False)
        self.assertIn("retry held by the task budget", result.stderr)
        self.assertIn("1 launch cap reached", result.stdout)
        self.assertEqual(len([line for line in self.called().splitlines() if line.startswith("claude ")]), 1)
        self.assertFalse(c.ledger_events(c.find_project(self.repo), ["run_failover"]))
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "planned")

    def test_detached_handoffs_cannot_lose_task_accounting(self):
        p = c.find_project(self.repo)
        self.fm("budget", "set", "--task-launches", "2")
        skip = set()
        self.assertFalse(sserve._task_capped(p, "T-1", skip, announce=False))
        self.assertTrue(sserve._task_capped(p, "T-1", skip, handoff=True))
        self.assertEqual(skip, {"T-1"})

    def test_pool_cap_holds_before_creating_lanes_or_spawning_builders(self):
        from sampo import budget
        self.fm("budget", "set", "--task-launches", "2")
        p = c.find_project(self.repo)
        for name in ("one", "two"):
            tid = self.task(name)
            self.fm("task", "set", tid, f"scope={name}.txt")
            for _ in range(2):
                budget.record("run.build", None, project=self.slug, child={"task": tid})
        self.stub("claude", "exit 91")
        result = self.run_fm("--parallel", "2", check=False)
        self.assertEqual(result.stdout.count("2 launch cap reached"), 2, result.stdout)
        self.assertFalse(any(b.meta.get("lane") for b in c.load_briefs(p)))
        self.assertNotIn("claude ", self.called())
        self.assertFalse(c.ledger_events(p, ["run_lane"]))


class StatusPane(RunCase):  # T-0328 (T-3672 pane): the desktop pane's active and queue counts are the task files'
    def test_pane_status_active_and_queue_count_the_open_task_files(self):
        self.serve()
        a = json.loads(self.fm("task", "new", "first", "--type", "FIX", "--tier", "S", "--ac", "works",
                               "--step", "fix it", "--focus", "--json").stdout)["id"]
        b = self.task("second")
        u = json.loads(self.serve("status", "--json").stdout)["units"][0]
        self.assertEqual(u["active"], a, "the focused task is the pane's active one")
        self.assertEqual(u["queue"], 1, "the other open task is the one queued")
        self.assertEqual(c.find_brief(c.find_project(self.repo), b).status, "planned")

def _unchecked_worker(**extra):
    response = {"type": "result", "subtype": "error_during_execution", "is_error": True,
                "result": "session ended", "errors": ["Auto mode could not check an action"]}
    return "echo '" + json.dumps({**response, **extra}) + "'\nexit 1\n"


class SignInAdvisory(RunCase):
    def receipt(self):
        import datetime
        expiry = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=6)
        return json.dumps(dict(type="result", result="ok", credential_expires_at=expiry.isoformat()))

    def test_serial_builder_finishes_and_warns(self):
        tid = self.task("one")
        self.stub("claude", self.finisher + f"echo '{self.receipt()}'\n")
        result = self.run_fm()
        self.assertIn(f"{tid}: Claude sign-in expires within 6 days", result.stderr)
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "done")

    def test_parallel_warning_leaves_the_original_block_reason(self):
        for letter in "ab":
            self.fm("task", "new", "work " + letter, "--type", "FIX", "--tier", "S", "--scope", f"{letter}.py",
                    "--ac", "ok :: true", "--step", "fix it")
        expiry = json.loads(self.receipt())["credential_expires_at"]
        self.stub("claude", _unchecked_worker(credential_expires_at=expiry))
        result = self.run_fm("--parallel", "2", check=False)
        self.assertEqual(result.stderr.count("within 6 days"), 2)
        self.assertIn("auto mode could not check an action", result.stdout)

    def test_planner_reports_its_own_expiry(self):
        tid = self.task("plan")
        proc = mock.Mock(returncode=0)
        proc.communicate.return_value = self.receipt(), ""
        with mock.patch.object(ideas, "_popen", return_value=proc), mock.patch.object(ideas, "_forget"), \
                mock.patch.object(sserve, "_apply_plan_worker"), contextlib.redirect_stderr(io.StringIO()) as err:
            sserve._plan_worker(c.find_project(self.repo), tid, "sonnet", profile=None)
        self.assertIn(f"{tid}: Claude sign-in expires within 6 days", err.getvalue())


class Run(RunCase):
    def test_a_usd_contract_counts_each_sessions_cost_without_max_usd(self):  # T-1158
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        self.fm("contract", "--usd", "0.5")
        out = self.run_fm().stdout
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 2)
        self.assertIn("contract ended (spend bound)", out)
        self.assertIn("contract receipt: 2 task(s) closed", out)

    def test_a_contract_that_is_over_stops_fm_run_starting_tasks(self):  # T-1158
        self.task("one")
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        self.fm("contract", "--usd", "0")  # a spend bound already reached
        out = self.run_fm().stdout
        self.assertIn("contract ended (spend bound)", out)
        self.assertIn("contract receipt: 0 task(s) closed", out)
        self.assertEqual([l for l in self.called().splitlines() if l.startswith("claude ")], [])

    def test_max_usd_stops_starting_tasks_once_spend_reaches_it(self):  # T-1046
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        out = self.run_fm("--max-usd", "0.5").stdout
        sessions = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertEqual(len(sessions), 2)  # 0.30 < 0.5 starts a second; 0.60 >= 0.5 stops the third
        self.assertIn("spend cap reached", out)

    def test_stall_usd_stops_a_run_that_spends_without_closing(self):  # T-2669
        for t in ("one", "two", "three"):
            self.task(t)
        fm = f"{sys.executable} {FM}"  # moves the brief each time (progress) but never closes the task
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\n{fm} focus $t >/dev/null\n{fm} task evidence $t --run "echo $RANDOM" >/dev/null\n'
                  'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        r = self.run_fm("--stall-usd", "0.5", "--max", "5", check=False)
        out = r.stdout + r.stderr
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 2)
        self.assertIn("--stall-usd", out, out)

    def test_stall_usd_resets_on_each_close(self):  # T-2669
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        out = self.run_fm("--stall-usd", "0.5").stdout
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 3)
        self.assertNotIn("--stall-usd", out)

    def test_all_projects_works_each_projects_queue_in_turn(self):  # T-1782
        a = self.task("one")
        other = git_repo(self.tmp, "other")
        self.fm("init", cwd=other)
        b = json.loads(self.fm("task", "new", "two", "--type", "FIX", "--tier", "S", "--ac", "works", "--step",
                               "fix it", "--json", cwd=other).stdout)["id"]
        idle = git_repo(self.tmp, "idle")
        self.fm("init", cwd=idle)  # nothing queued: skipped
        self.stub("claude", self.finisher)
        out = self.run_fm("--all-projects").stdout
        p1, p2 = c.find_project(self.repo), c.find_project(other)
        self.assertEqual((c.find_brief(p1, a).status, c.find_brief(p2, b).status), ("done", "done"))
        self.assertIn(f"== {p1.slug}: 1 queued", out)
        self.assertIn(f"== {p2.slug}: 1 queued", out)
        self.assertNotIn(c.find_project(idle).slug, out)
        self.assertIn("2 project(s) worked, 0 stopped early", out)
        r = self.run_fm("--all-projects", "-p", p1.slug, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--all-projects works every project: drop -p", r.stderr)

    def test_a_runner_works_each_task_through_fm_code(self):  # T-1773
        import types
        t = self.task("one")
        p = c.find_project(self.repo)
        argv = sserve._session_cmd(p, c.find_brief(p, t), types.SimpleNamespace(runner="codex"), {})
        self.assertEqual(argv[1:], [os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "code", "--task", t, "--worker", "codex"])
        before = c.find_brief(p, t).status
        r = self.run_fm("--runner", "nosuch", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--runner nosuch: not a runner fm code can run", r.stderr)
        self.assertEqual(c.find_brief(p, t).status, before, "nothing ran")

    def test_each_task_runs_in_its_own_fresh_session(self):
        a, b = self.task("one"), self.task("two")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        p = c.find_project(self.repo)
        self.assertEqual([c.find_brief(p, t).status for t in (a, b)], ["done", "done"])
        sessions = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertEqual(len(sessions), 2)
        self.assertTrue(all(" -p " in s for s in sessions))
        self.assertEqual([e["data"]["recalled"] for e in c.ledger_events(p, ("run_serial",))], [False, False])
        self.assertIn(f"{a} done", out)
        self.assertIn(f"session for {a}", read_text(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))

    def test_session_uses_its_own_final_usage_without_a_project_transcript_scan(self):
        self.task("one")
        usage = dict(input_tokens=100, output_tokens=20, cache_read_input_tokens=100,
                     cache_creation_input_tokens=40, cache_creation=dict(ephemeral_1h_input_tokens=8))
        result = json.dumps(dict(type="result", result="ok", num_turns=8, total_cost_usd=0.01, usage=usage))
        self.stub("claude", self.finisher + f"echo '{result}'\n")
        self.run_fm("--max", "1")
        end, = c.ledger_events(c.find_project(self.repo), ("run_session",))
        self.assertGreater(end["data"]["elapsed_ms"], 0)
        self.assertAlmostEqual(end["data"]["minutes"] * 60_000, end["data"]["elapsed_ms"], delta=31)
        self.assertEqual(end["data"]["tokens"], 266)
        self.assertEqual(end["data"]["turns"], 8)

    def test_the_serial_worker_sees_its_own_reservation_before_its_first_command(self):
        import shlex
        task = self.task("one")
        p = c.find_project(self.repo)
        src = os.path.join(p.dir, sserve.RUN_STATE)
        seen = os.path.join(self.tmp, "seen.json")
        self.stub("claude", f"cp {shlex.quote(src)} {shlex.quote(seen)}\n" + self.finisher)
        self.run_fm("--parallel", "1", "--max", "1")
        state = json.loads(read_text(seen))
        self.assertEqual((state["slots"], state["free"], state["live"]), (1, 0, 1))
        self.assertEqual(state["tasks"], [task])
        self.assertEqual(state["finished"] + state["live"], state["cap"])

    def test_each_serial_attempt_has_a_launch_and_terminal_observation(self):
        tid = self.task("one")
        self.stub("claude", self.limited_then(self.finisher))
        self.run_fm("--wait", "0.0003")
        p = c.find_project(self.repo)
        rows = list(c.ledger_events(p, ("run_serial", "run_session")))
        self.assertEqual([r["event"] for r in rows], ["run_serial", "run_session"] * 2)
        self.assertEqual([r["task"] for r in rows], [tid] * 4)
        self.assertEqual([r["data"]["exit"] for r in rows[1::2]], [1, 0])
        from sampo import cost
        build = cost.by_role(p, 1)["build"]
        self.assertEqual((build["runs"], build["finished"], build["unknown"]), (2, 1, 0))
        self.assertEqual([r["data"]["session_hash"] for r in rows[::2]],
                         [r["data"]["session_hash"] for r in rows[1::2]])

    def test_serial_result_with_another_session_keeps_spend_but_marks_the_join_untrusted(self):
        self.task("one")
        result = json.dumps(dict(type="result", session_id="11111111-2222-3333-4444-555555555555", result="ok",
                                 num_turns=8, total_cost_usd=0.01, usage={"input_tokens": 100}))
        self.stub("claude", self.finisher + f"echo '{result}'\n")
        self.run_fm("--max", "1")
        end, = c.ledger_events(c.find_project(self.repo), ("run_session",))
        self.assertEqual(end["data"]["tokens"], 100)
        self.assertIs(end["data"]["session_mismatch"], True)
        self.assertNotIn("turns", end["data"])
        self.assertNotIn("11111111-2222", json.dumps(end["data"]))

    def test_a_timed_out_session_is_logged_with_its_errors(self):
        self.task("one")
        self.stub("claude", 'echo "stuck on the login" >&2\nsleep 5\n')
        p = self.run_fm("--timeout", "0.02", check=False)  # minutes
        self.assertEqual(p.returncode, 1)
        self.assertIn("limit", p.stderr)
        self.assertIn("stuck on the login", read_text(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))
        end, = c.ledger_events(c.find_project(self.repo), ("run_session",))
        self.assertEqual(end["data"]["stop"], "timeout")

    def test_a_session_without_progress_stops_the_run(self):
        self.task("one")
        p = self.run_fm(check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("no progress", p.stderr)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 1)

    def limited_then(self, body):
        """A stub session that hits the usage limit on its first call, then runs body."""
        n = os.path.join(self.tmp, "sessions")
        return (f'echo x >> {n}\nif [ "$(wc -l < {n})" -eq 1 ]; then\n'
                f'echo "You\'ve hit your session limit · resets 3pm (Europe/Berlin)" >&2; exit 1\nfi\n' + body)

    def test_a_usage_limit_is_waited_out_and_the_task_retried(self):
        a = self.task("one")
        self.stub("claude", self.limited_then(self.finisher))
        out = self.run_fm("--wait", "0.0003").stdout  # hours: ~1 s budget
        self.assertEqual(c.find_brief(c.find_project(self.repo), a).status, "done")
        self.assertIn("usage limit", out)
        self.assertIn("usage limit", read_text(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))

    def test_a_usage_limit_on_stdout_beside_a_stderr_warning_is_still_a_limit(self):
        # T-6823 review: a warning on stderr never hides the limit on stdout. T-14059: there it is the CLI's own result row that
        # says so; plain text on stdout is the model's
        a = self.task("one")
        row = os.path.join(self.tmp, "row.json")
        with open(row, "w") as f:
            f.write(json.dumps({"type": "result", "is_error": True, "result": "You've hit your session limit · resets 3pm"}) + "\n")
        n = os.path.join(self.tmp, "sessions")
        self.stub("claude", f'echo x >> {n}\nif [ "$(wc -l < {n})" -eq 1 ]; then\necho "warning: x" >&2\n'
                            f'cat {row}; exit 1\nfi\n' + self.finisher)
        out = self.run_fm("--wait", "0.0003").stdout
        self.assertEqual(c.find_brief(c.find_project(self.repo), a).status, "done")
        self.assertIn("usage limit", out)

    def test_a_usage_limit_moves_a_pool_run_to_the_free_account_at_once(self):
        # T-6403: with an account pool, the limited session's account is out and the retry goes to the other one, no wait
        from sampo import accounts
        # T-14244: the real safe root (its folders are checked for real), and the folders are no lane worktree: on a box whose
        # home is a git repo every folder under it reads as "in a repo", which is the placement check test_accounts pins
        with mock.patch.object(ideas, "safe_root", REAL_SAFE_ROOT), mock.patch.object(accounts, "_in_a_repo", return_value=False):
            a, b = self.safe_config_dir(), self.safe_config_dir()  # T-5706: a folder under /tmp is no account a child may use
            for d in (a, b):  # T-6823 review: logged in = a login file there; a pool takes only logged-in accounts
                with open(os.path.join(d, ".credentials.json"), "w", encoding="utf-8") as f:
                    f.write("{}")
            accounts.add("work", a)
            accounts.add("home", b)
        a_task = self.task("one")
        dirs = os.path.join(self.tmp, "config-dirs")
        self.stub("claude", f'echo "$CLAUDE_CONFIG_DIR" >> {dirs}\n' + self.limited_then(self.finisher))
        self.run_fm("--wait", "0")
        self.assertEqual(c.find_brief(c.find_project(self.repo), a_task).status, "done")
        self.assertEqual(read_text(dirs).split(), [a, b], "the first session on work, the retry on home")

    def test_a_usage_limit_past_the_wait_budget_stops_the_run(self):
        self.task("one")
        self.stub("claude", 'echo "You\'ve hit your weekly limit" >&2\nexit 1\n')
        p = self.run_fm("--wait", "0.0003", check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("usage limit", p.stderr)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 2)

    def test_the_serial_runner_names_an_unchecked_action_in_the_ledger_and_exit(self):
        self.task("one")
        self.stub("claude", _unchecked_worker())
        r = self.run_fm(check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("auto mode could not check an action", r.stderr)
        self.assertNotIn("login or crash", r.stderr)
        event, = c.ledger_events(c.find_project(self.repo), ("run_session",))
        self.assertEqual(event["data"]["stop"], "unchecked_action")

    def test_an_unrelated_error_never_becomes_an_unchecked_action(self):
        result = {"type": "result", "subtype": "error_during_execution", "is_error": True, "result": "network down"}
        self.assertIn("network down", sserve._claude_failure(json.dumps(result), ""))
        result["result"] = "No unchecked actions. Connection lost."
        self.assertIn("Connection lost", sserve._claude_failure(json.dumps(result), ""))
        result["result"] = "auto mode could not check an action"
        out = json.dumps(result)
        self.assertEqual(sserve._claude_failure(out, ""), result["result"])
        result.update(is_error=False, subtype="success", result="checks passed")
        self.assertEqual(sserve._claude_failure(out + "\n" + json.dumps(result), ""), "success checks passed")

    def test_wait_zero_and_other_failures_stop_at_once(self):
        self.task("one")
        self.stub("claude", self.limited_then(self.finisher))
        p = self.run_fm("--wait", "0", check=False)
        self.assertEqual((p.returncode, "usage limit" in p.stderr), (1, True))
        # a crash whose earlier output merely mentions a limit is a crash, not a limit (only the last line counts)
        self.stub("claude", 'echo "You\'ve reached your quota, the API said"\necho "then it crashed"\necho "Error: boom" >&2\nexit 1\n')
        p = self.run_fm("--wait", "1", check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("claude exited 1", p.stderr)
        for bad in ("nan", "-1", "inf"):
            self.assertIn("--wait", self.run_fm("--wait", bad, check=False).stderr)

    def test_run_heartbeat_goes_stale_and_notifies(self):
        # T-0434: each loop beats into the state dir; a clean stop removes it, a killed run leaves it, and doctor's
        # dead-man check tells the notify command once per stale episode
        import time
        from sampo import doctor
        p = c.find_project(self.repo)
        beat, seen, told = (os.path.join(p.dir, "heartbeat-run.json"), os.path.join(self.tmp, "seen"),
                            os.path.join(self.tmp, "told"))
        self.task("one")
        self.stub("claude", f"cat {beat} > {seen}\n" + self.finisher)
        self.run_fm()
        self.assertEqual(json.loads(read_text(seen))["doing"], "T-0001")
        self.assertFalse(os.path.exists(beat))  # a clean stop takes it away
        self.task("two")
        self.stub("claude", "kill -9 $PPID\n")  # the run dies mid-session
        self.run_fm(check=False)
        self.assertTrue(os.path.exists(beat))
        self.fm("notify", f'echo "$1" >> {told}')
        self.assertEqual(doctor.check_heartbeats([p]).status, "PASS")  # not overdue yet
        later = time.time() + 86400
        r = doctor.check_heartbeats([p], now=later)
        self.assertEqual(r.status, "WARN")
        self.assertIn("fm run", r.detail)
        doctor.check_heartbeats([p], now=later)
        self.assertEqual(len(read_text(told).splitlines()), 1)  # once per stale episode
        self.assertIn("T-0002", read_text(told))

    def test_blocked_tasks_dont_stop_the_run(self):
        # T-0434 review: a session that blocks its task says why and the run moves on (the user wants no idling);
        # only a crash, a login problem or no progress stops it
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", f'{sys.executable} {FM} task block $FOREMAN_DRIVE_TASK "stub: cannot" >/dev/null\n')
        self.run_fm()
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 3)

    def test_task_works_only_the_named_task_and_skip_leaves_one_alone(self):  # T-5771
        a, b, d = self.task("one"), self.task("two"), self.task("three")
        self.stub("claude", self.finisher)
        out = self.run_fm("--task", b).stdout
        p = c.find_project(self.repo)
        self.assertEqual([c.find_brief(p, x).status for x in (a, b, d)], ["planned", "done", "planned"], out)
        self.run_fm("--skip", a)
        self.assertEqual([c.find_brief(p, x).status for x in (a, d)], ["planned", "done"])

    def test_task_does_not_launch_an_arrival_after_the_named_session_exits(self):
        selected = self.task("Selected")
        self.stub("claude", self.finisher +
                  f'if [ "$t" = "{selected}" ]; then\n'
                  f'  {sys.executable} {FM} task new Later --type FIX --tier S --ac works --step fix >/dev/null\nfi\n')
        out = self.run_fm("--task", selected, "--max", "2").stdout
        project = c.find_project(self.repo)
        self.assertEqual(c.find_brief(project, selected).status, "done", out)
        self.assertEqual(c.find_brief(project, "T-0002").status, "planned", out)

    def test_tasks_waiting_on_the_user_are_skipped(self):
        a, b = self.task("one"), self.task("two")
        self.fm_ask(a, "publish")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        self.assertIn(f"{a} waits on the user", out)
        self.assertEqual(c.find_brief(c.find_project(self.repo), b).status, "done")

    def test_refuses_while_serve_runs_here(self):
        self.task("one")
        self.fm("serve", env=self.env())
        # T-6399: beside a serving session a run works in lanes (test_parallel); a measured run needs the main checkout
        p = self.run_fm("--max-usd", "5", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("fm serve", p.stderr)

    def test_beside_serve_a_task_no_lane_can_take_is_skipped_not_spun_on(self):
        # T-6409: an unscoped head made the lane pool pick nothing, return, and be called again for the same head forever
        a = self.task("one")
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        p = self.run_fm(check=False)
        self.assertIn(f"{a}: no lane can take it", p.stdout)
        # T-6426: a free slot plans the head first, once per run (the one planning call, its reply names no file, so the
        # gap is named and the task skipped); the call is the planning pass, not a session for the task.
        # T-9204: a free slot also gives the head a planning worker, one per model (haiku, then sonnet on a refusal): the
        # calls are the planning pass plus at most one worker per model, bounded, never a lane session spun on the head
        calls = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertLessEqual(len(calls), 1 + len(sserve.PLAN_WORKER_MODELS), self.called())

    def test_a_scopeless_head_naming_a_file_gets_a_derived_scope_and_a_lane(self):  # T-6551
        with open(os.path.join(self.repo, "app.py"), "w") as f:
            f.write("x\n")
        for args in (("add", "app.py"), ("commit", "-qm", "app")):
            subprocess.run(["git", "-C", self.repo, *args], check=True)
        a, b = self.task("fix app.py"), self.task("nothing named")
        self.fm("serve", env=self.env())
        self.stub("claude", f'{sys.executable} {FM} task block $FOREMAN_DRIVE_TASK "stub: cannot" >/dev/null\n')
        p = self.run_fm(check=False)
        self.assertIn(f"{a}: scope derived: app.py", p.stdout)
        got = c.find_brief(c.find_project(self.repo), a)
        self.assertEqual(got.meta["scope"], ["app.py"])
        self.assertIn("scope derived", got.section("Log"))
        # T-6880: a planning call that fails names the head's gap as "no scope: the planning pass failed", the wording the
        # pool prints for a head it could not scope (the stub's empty reply is such a failure)
        self.assertRegex(p.stdout, rf"{b}: (no lane can take it|no scope: the planning pass failed)")
        # T-9204: the planning pass for the unnamed head may be one call, or that plus a worker per model (SAMPO_WORKERS
        # decides which): bounded, never a session spun on the head
        calls = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertLessEqual(len(calls), 1 + len(sserve.PLAN_WORKER_MODELS), self.called())

    def test_a_scope_is_derived_once_per_task_per_run(self):  # T-6551
        self.task("one")
        p, told = c.find_project(self.repo), set()
        with mock.patch.object(c, "derive_scope", return_value=None) as derive:
            for _ in range(3):
                sserve._fill_scopes(p, c.load_briefs(p), set(), told)
        self.assertEqual(derive.call_count, 1)

    def test_scope_pass_rebuilds_queue_views_once_after_all_writes(self):
        ids = [self.task(f"Fix {n}") for n in range(6)]
        p = c.find_project(self.repo)
        with (mock.patch.object(c, "derive_scope", return_value=["app.py"]),
              mock.patch.object(c, "render_inbox", wraps=c.render_inbox) as inbox,
              mock.patch.object(c, "render_state", wraps=c.render_state) as state):
            sserve._fill_scopes(p, c.load_briefs(p), set(), set())
        for tid in ids:
            self.assertEqual(c.find_brief(p, tid).meta["scope"], ["app.py"])
        self.assertEqual((state.call_count, inbox.call_count), (1, 1))
        self.assertEqual(json.loads(read_text(os.path.join(p.dir, "status.json")))["queue"], len(ids))

    def test_scope_derived_before_a_brief_edit_is_discarded_and_retried(self):
        tid = self.task("Stale scope")
        p, told = c.find_project(self.repo), set()

        def concurrent_change(project, brief, index):
            updated = c.find_brief(project, tid)
            updated.set_section("Raw request", "Fix newer.py")
            c.save_brief(project, updated)
            return ["obsolete.py"]

        with mock.patch.object(c, "derive_scope", side_effect=concurrent_change):
            sserve._fill_scopes(p, c.load_briefs(p), set(), told)
        self.assertFalse(c.find_brief(p, tid).meta.get("scope"))
        self.assertNotIn("obsolete.py", c.find_brief(p, tid).section("Log"))
        with mock.patch.object(c, "derive_scope", return_value=["newer.py"]):
            sserve._fill_scopes(p, c.load_briefs(p), set(), told)
        self.assertEqual(c.find_brief(p, tid).meta["scope"], ["newer.py"])

    def test_a_derive_pass_lists_the_files_once(self):  # T-6551
        self.task("one"), self.task("two")
        p = c.find_project(self.repo)
        with mock.patch.object(c, "tracked_index", wraps=c.tracked_index) as index:
            sserve._fill_scopes(p, c.load_briefs(p), set(), set())
        self.assertEqual(index.call_count, 1)

    def test_a_failing_derive_leaves_the_task_and_the_run_going(self):  # T-6551
        a = self.task("one")
        p = c.find_project(self.repo)
        with mock.patch.object(c, "derive_scope", side_effect=ValueError("boom")), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            sserve._fill_scopes(p, c.load_briefs(p), set(), set())
        self.assertIn(f"{a}", err.getvalue())
        self.assertFalse(c.find_brief(p, a).meta.get("scope"))

    def test_a_failed_file_listing_says_so_and_the_run_goes_on(self):  # T-6551
        self.task("one")
        p = c.find_project(self.repo)
        briefs = c.load_briefs(p)
        with mock.patch.object(c, "_git", return_value=None), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            sserve._fill_scopes(p, briefs, set(), set())
        self.assertIn("git ls-files failed", err.getvalue())

    def test_the_planning_pass_fills_an_empty_scope_and_never_a_planned_one(self):  # T-14949
        empty, planned = self.task("one"), self.task("two")
        p = c.find_project(self.repo)
        stale = c.load_briefs(p)  # the pass read both briefs before a plan wrote the second one's scope
        scli.mutate(p, planned, lambda x: x.meta.__setitem__("scope", ["src/plan.py"]), None)
        with mock.patch.object(c, "derive_scope", return_value=["app.py"]):
            sserve._fill_scopes(p, stale, set(), set())
        self.assertEqual(c.find_brief(p, empty).meta["scope"], ["app.py"], "an empty scope is filled")
        self.assertEqual(c.find_brief(p, planned).meta["scope"], ["src/plan.py"], "a planned task's scope is its plan's: left alone")
        self.assertNotIn("app.py", c.find_brief(p, planned).section("Log"))


class RunRoute(RunCase):
    """T-2353: fm run with no --models and none kept gives each session the per-tier route's model, and says so."""
    def setUp(self):
        super().setUp()
        self.fm("models", "default", "route")  # T-6101: these pin the history route, not the Haiku default

    def claudes(self):
        return [l for l in self.called().splitlines() if l.startswith("claude ")]

    def test_no_models_and_none_kept_routes_each_session_and_prints_it(self):
        a, b = self.task("one"), self.task("two")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        self.assertEqual(len(self.claudes()), 2)
        self.assertTrue(all("--model sonnet" in l for l in self.claudes()), self.claudes())
        for t in (a, b):
            self.assertRegex(out, rf"{t}: model sonnet: ")  # one line per session
        self.assertEqual(c.find_brief(c.find_project(self.repo), a).meta["builder_model"], "sonnet")  # feeds the route

    def test_headless_builder_obeys_review_escalation_and_keeps_overrides(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        self.fm("models", "default", "haiku")
        tid = self.task("unsafe stale state")
        def route(models=None):
            return sserve._routed(p, c.find_brief(p, tid), models or {}, argparse.Namespace())
        self.assertEqual(route(), {"S": "haiku"})
        c.log_event(p, "finding", task=tid, data={"verdict": "reported", "severity": "HIGH", "text": "claim lost"})
        c.log_event(p, "finding", task=tid, data={"verdict": "reported", "severity": "HIGH", "text": "retry lost"})
        self.assertEqual(route(), {"S": "haiku"}, "two findings in one review count as one round")
        c.log_event(p, "run_session", task=tid, data={"minutes": 1})
        c.log_event(p, "finding", task=tid, data={"verdict": "reported", "severity": "HIGH", "text": "claim still lost"})
        self.assertEqual(lanes.round_state(p, tid), (2, "HIGH"))
        self.assertEqual(route(), {"S": "sonnet"})
        self.assertEqual(route({"S": "haiku"}), {"S": "haiku"})
        self.assertEqual(c.find_brief(p, tid).meta.get("builder_model"), "sonnet")

    def test_review_escalation_survives_busy_ledger_rotation_and_restart(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        tid = self.task("preserve review")
        self.fm("models", "default", "haiku")
        ledger = os.path.join(p.dir, "ledger.jsonl")
        data = {"verdict": "reported", "severity": "HIGH", "text": "wrong count"}
        c.log_event(p, "finding", task=tid, data=data)
        with open(ledger, "ab") as f:
            f.write(b'{"event":"unrelated","task":"T-2","data":{"value":"background traffic"}}\n' * 5100)
        self.assertEqual(lanes.round_state(p, tid), (1, "HIGH"))
        c.log_event(p, "finding", task=tid, data=data)
        self.assertEqual(lanes.round_state(p, tid), (1, "HIGH"), "one open round across a cache boundary")
        c.log_event(p, "pilot_commit", task=tid, data={"sha": "1" * 40})
        os.makedirs(os.path.join(p.dir, "archive"), exist_ok=True)
        os.rename(ledger, os.path.join(p.dir, "archive", "ledger-2026-09.jsonl"))
        c.log_event(p, "finding", task=tid, data=data)
        self.assertEqual(sserve._routed(p, c.find_brief(p, tid), {}, argparse.Namespace()), {"S": "sonnet"})
        self.assertEqual(lanes.round_state(p, tid), (2, "HIGH"))

    def test_same_size_correction_inside_review_ledger_invalidates_the_count(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        ledger = os.path.join(p.dir, "ledger.jsonl")
        row = dict(event="finding", task="T-1", data=dict(verdict="reported", text="HIGH wrong result"))
        raw = '{}\n' * 90000 + json.dumps(row) + '\n{}\n'
        with open(ledger, "w") as f:
            f.write(raw)
        self.assertEqual(lanes.round_state(p, "T-1"), (1, "HIGH"))
        with open(ledger, "w") as f:
            f.write(raw.replace("reported", "resolved"))
        self.assertEqual(lanes.round_state(p, "T-1"), (0, ""))

    def test_review_cache_rebuilds_and_partial_appends_wait(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        tid = self.task("count intact findings")
        ledger = os.path.join(p.dir, "ledger.jsonl")
        cache = os.path.join(p.dir, "cache", "review-rounds.json")
        row = json.dumps(dict(event="finding", task=tid, data=dict(verdict="reported", text="CRITICAL first")))
        with open(ledger, "a") as f:
            f.write('{}\n' * 90000 + row[:-1])
        self.assertEqual(lanes.round_state(p, tid), (0, ""))
        with open(ledger, "a") as f:
            f.write("}\n")
        self.assertEqual(lanes.round_state(p, tid), (1, "CRITICAL"))
        self.assertTrue(os.path.isfile(cache))
        c.write_atomic(cache, "broken")
        self.assertEqual(lanes.round_state(p, tid), (1, "CRITICAL"))
        with open(ledger, "w") as f:
            f.write('{"event":"unrelated"}\n' * 20000)
        self.assertEqual(lanes.round_state(p, tid), (0, ""))

    def test_critical_structured_finding_escalates_without_a_prefix_in_the_text(self):
        p = c.find_project(self.repo)
        self.fm("models", "default", "haiku")
        tid = self.task("recover state")
        c.log_event(p, "finding", task=tid, data={"verdict": "reported", "severity": "CRITICAL", "text": "state lost"})
        self.assertEqual(sserve._routed(p, c.find_brief(p, tid), {}, argparse.Namespace()), {"S": "sonnet"})

    def test_models_still_wins_and_prints_no_route(self):
        self.task("one")
        self.stub("claude", self.finisher)
        out = self.run_fm("--models", "S=opus").stdout
        self.assertTrue(all("--model opus" in l for l in self.claudes()), self.claudes())
        self.assertNotIn(": model sonnet", out)
        self.assertNotIn(": model opus: ", out)

    def test_a_kept_choice_wins_over_the_route(self):
        self.task("one")
        self.stub("claude", self.finisher)
        self.run_fm("--models", "S=haiku", "--save", "--max", "0", check=False)
        self.task("two")
        self.run_fm()
        self.assertTrue(self.claudes() and all("--model haiku" in l for l in self.claudes()), self.claudes())

    def test_a_probe_session_is_marked_and_runs_one_model_down(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        for i in range(5):  # five closed sonnet S lanes that held
            t = self.task(f"old {i}")
            b = c.find_brief(p, t)
            b.meta["builder_model"] = "sonnet"
            b.meta["status"] = "done"
            c.save_brief(p, b)
        tid = self.task("probe me")
        while not lanes.is_probe(tid):  # tasks pile up until one's id is a probe by the hash; fm run works them all
            tid = self.task("probe me")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        self.assertIn(f"{tid}: model haiku: ", out)
        self.assertEqual(c.find_brief(p, tid).meta.get("route_probe"), "1")


class PlanScope(RunCase):  # T-9305: the planning pass never overwrites a scope written after it read the brief
    def test_plan_head_checks_scope_again_when_tracked_file_disappears_during_reply(self):
        p = c.find_project(self.repo)
        tid = self.task("repair the list")
        path = os.path.join(self.repo, "rows.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write("count = 0\n")
        subprocess.run(["git", "-C", self.repo, "add", "rows.py"], check=True)

        def reply(prompt):
            os.rename(path, path + ".moved")
            return json.dumps({"scope": ["rows.py", "README.md"], "verify": ["cat rows.py", "cat README.md"]})

        self.assertIn("rows.py", sserve._tracked(p))
        self.assertEqual(sserve.plan_head(p, c.find_brief(p, tid), ask=reply), "")
        b = c.find_brief(p, tid)
        self.assertEqual(b.meta["scope"], ["README.md"])
        self.assertEqual(b.meta.get("plan_verify"), ["cat README.md"])

    def test_scope_reply_omits_nonexistent_input_paths_but_keeps_real_checks(self):
        p = c.find_project(self.repo)
        tid = self.task("repair the list")
        with open(os.path.join(self.repo, "rows.py"), "w", encoding="utf-8") as f:
            f.write("count = 0\n")
        entry = {"scope": ["rows.py", "invented.py"],
                 "verify": ["cat private-missing.json", "grep -q count rows.py", "python3 tests/test_missing.py"]}
        self.assertEqual(sserve._written_plan(p, c.find_brief(p, tid), entry, {"rows.py"}), "")
        b = c.find_brief(p, tid)
        self.assertEqual(b.meta["scope"], ["rows.py"])
        self.assertEqual(b.meta.get("plan_verify"), ["grep -q count rows.py"])
        self.assertIn("2 checks omitted", b.section("Log"))

    def test_pytest_line_without_pytest_runs_through_the_folder_run_py(self):  # T-14254
        p = c.find_project(self.repo)
        tid = self.task("repair the list")
        os.makedirs(os.path.join(self.repo, "tests"), exist_ok=True)
        for rel, text in (("rows.py", "count = 0\n"), ("tests/run.py", "print('ok')\n"), ("tests/test_rows.py", "def test_x(): pass\n")):
            with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "rows.py", "tests"], check=True)
        entry = {"scope": ["rows.py"], "verify": ["python3 -m pytest -q tests/test_rows.py", "python3 -m pytest -q rows.py"]}

        def no_pytest(cmd, root, notes=None):  # pytest can't be imported here; the run.py form and the bare file's line differ
            return "python3 can't import pytest (No module named pytest)" if cmd.startswith("python3 -m pytest") else None

        with mock.patch.object(c, "unrunnable", side_effect=no_pytest):
            self.assertEqual(sserve._written_plan(p, c.find_brief(p, tid), entry, {"rows.py"}), "")
        b = c.find_brief(p, tid)
        self.assertEqual(b.meta.get("plan_verify"), ["python3 tests/run.py test_rows"])
        self.assertNotIn("private-missing.json", b.section("Log"))

    def test_scope_reply_keeps_checks_for_new_tests_and_generated_outputs(self):
        p = c.find_project(self.repo)
        tid = self.task("report rows")
        b = c.find_brief(p, tid)
        b.add_step("write tests/test_report.py")
        b.add_step("generate docs/report.json")
        c.save_brief(p, b)
        checks = ["python3 tests/test_report.py", "cat docs/report.json", "touch local.txt && cat local.txt"]
        entry = {"scope": ["README.md"], "verify": checks}
        self.assertEqual(sserve._written_plan(p, c.find_brief(p, tid), entry, {"README.md"}), "")
        self.assertEqual(c.find_brief(p, tid).meta.get("plan_verify"), checks)

    def test_old_scope_reply_cannot_fill_a_rewritten_contract(self):
        p = c.find_project(self.repo)
        tid = self.task("repair the list")
        old = c.find_brief(p, tid)
        scli.mutate(p, tid, lambda b: b.set_section("Raw request", "repair the writer instead"), None)
        reason = sserve._written_plan(p, old, {"scope": ["README.md"]}, {"README.md"})
        self.assertIn("changed", reason)
        self.assertFalse(c.find_brief(p, tid).meta.get("scope"))

    def test_PlanScopeRefusesOverwrite_a_scope_written_after_the_read_is_kept_and_no_gap_is_named(self):
        p = c.find_project(self.repo)
        tid = self.task("tidy the part")
        stale = c.find_brief(p, tid)  # the pass read the brief with no scope
        scli.mutate(p, tid, lambda x: x.meta.__setitem__("scope", ["src/written.py"]), None)  # a plan wrote one since
        gap = sserve._written_plan(p, stale, {"scope": ["src/ask.py"], "verify": ["true"]},
                                   {"src/written.py", "src/ask.py"})
        self.assertEqual(gap, "", "the task is scoped now: no gap for the pass to name")
        self.assertEqual(c.find_brief(p, tid).meta.get("scope"), ["src/written.py"],
                         "the scope written after the read stands, not the pass's own")

    def test_PlanScopeEmptyReply_a_scope_written_after_the_read_is_no_gap_even_when_the_reply_names_no_file(self):
        p = c.find_project(self.repo)
        tid = self.task("tidy the other part")
        stale = c.find_brief(p, tid)  # the pass read the brief with no scope
        scli.mutate(p, tid, lambda x: x.meta.__setitem__("scope", ["src/written.py"]), None)  # a plan wrote one since
        gap = sserve._written_plan(p, stale, {"scope": []}, {"src/written.py"})
        self.assertEqual(gap, "", "the task is scoped now, whatever the reply named: no gap for the pass to name")


class PlanWorkerSystem(ServeCase):  # T-12618: the planning worker is told the two rules the plan gate refuses without
    def test_direct_plan_format_is_one_json_object_with_what_the_worker_can_apply(self):
        system = sserve.DIRECT_PLAN_SYSTEM
        example = json.loads(system[system.index("{"):])
        self.assertEqual(set(example), {"interpretation", "approach", "criteria", "steps", "risks", "scope", "functions"})
        for field in ("functions", "scope", "steps", "criteria"):
            self.assertIsInstance(example[field], list)
        for name in ("_EXISTS_RE", "_LESS_RE", "_CHOICE_RE", "_OUTCOME_RE"):
            self.assertTrue(getattr(c, name).search(example["approach"]))
        self.assertIn("one criterion for each change step", system)

    def test_both_worker_routes_share_a_parseable_plan_with_only_the_fields_the_writer_uses(self):
        argv = sserve.plan_worker_argv("haiku", self.tmp, self.repo)
        prompt = argv[argv.index("--append-system-prompt") + 1]
        self.assertIn("run no command", prompt)
        self.assertNotIn('"verify"', prompt)
        for system in (prompt, sserve.DIRECT_PLAN_SYSTEM):
            schema = json.loads(system[system.index("{"):])
            self.assertEqual(schema, sserve.DIRECT_PLAN_EXAMPLE)
            self.assertIn(" :: ", schema["criteria"][0])
            self.assertIn("candidate", system)
            self.assertIn("repository root", system)

    def test_direct_planner_cannot_commit_the_example_as_a_plan(self):
        import copy
        for field in ("criteria", "steps", "interpretation", "approach", "risks", "functions", "scope"):
            with self.subTest(field=field):
                value = copy.deepcopy(sserve.DIRECT_PLAN_EXAMPLE[field])
                if isinstance(value, list):
                    value.insert(0, "other")
                with self.assertRaisesRegex(RuntimeError, "placeholder"):
                    sserve._check_direct_plan(json.dumps({field: value}))
        sserve._check_direct_plan('{"scope":["README.md"]}')

    def test_PlanWorkerSystem_names_functions_as_path_name_and_path_star(self):  # T-9349: the gate's functions rule
        system = sserve.PLAN_WORKER_SYSTEM
        self.assertIn('"functions": ["path::name"', system)
        self.assertIn('"path::*" for a whole file', system)
        self.assertIn("names at least one", system, "a plan that edits code must name a function (the gate refuses it otherwise)")

    def test_PlanWorkerSystem_gives_each_change_step_its_own_criterion_at_M_and_L(self):  # T-7545: the gate's own wording
        system = sserve.PLAN_WORKER_SYSTEM
        self.assertIn("one criterion for each change step", system)
        self.assertIn("a step with no criterion of its own is refused", system)

    def test_plan_functions_claims_each_scoped_code_file_whole_when_the_plan_names_none(self):  # T-12618
        b = types.SimpleNamespace(meta={"scope": ["plugin/lib/sampo/serve.py", "README.md", "plugin/lib/sampo/cli.py::run"]})
        got = sserve._plan_functions(b, {"steps": ["x"]})
        self.assertEqual(got, {"functions": ["plugin/lib/sampo/cli.py::*", "plugin/lib/sampo/serve.py::*"]})
        self.assertEqual(sserve._plan_functions(b, {"functions": ["plugin/lib/sampo/serve.py::_plan_worker"]}), {},
                         "a plan that names its functions keeps them")
        self.assertEqual(sserve._plan_functions(b, {"functions": "plugin/lib/sampo/serve.py::f"}),
                         {"functions": ["plugin/lib/sampo/serve.py::f"]})
        self.assertEqual(sserve._plan_functions(types.SimpleNamespace(meta={"scope": ["README.md"]}), {}), {},
                         "no code in scope: nothing to name")


class Failover(ServeCase):
    def task(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works",
                                  "--step", "fix it", "--json").stdout)["id"]

    profile = dict(name="mine", kind="openai", base_url="http://127.0.0.1:8080/v1", model="small")

    def checked(self):
        tid = json.loads(self.fm("task", "new", "one", "--tier", "M", "--type", "FIX", "--json",
                                 "--step", "write test_it.py", "--ac", "works :: python3 test_it.py").stdout)["id"]
        p = c.find_project(self.repo)
        return p, c.find_brief(p, tid)

    def test_failover_code_refused(self):
        self.task("one")
        self.stub("claude", 'echo "You\'ve hit your weekly limit" >&2\nexit 1\n')
        result = self.fm("run", "--wait", "0", "--failover", "code", check=False, env=self.env())
        self.assertIn("usage limit still in effect after waiting 0 h (--wait); stopping", result.stderr)
        for bad in (dict(kind="cli"), dict(kind="systemone"), dict(key_env="API_KEY"), dict(price={"in": 1}),
                    dict(body={"provider": "remote"}), dict(cli_fallback=True), dict(model="name:cloud"),
                    dict(name="--help"), dict(base_url="http://localhost@elsewhere/"),
                    dict(own=True, base_url="https://provider.example/v1"), dict(base_url="http://localhost:99999")):
            self.assertFalse(sserve._code_profile(dict(self.profile, **bad)), bad)

    def test_failover_code_refused_if_task_project_or_profile_changed(self):
        from sampo import models
        p, b = self.checked()
        with mock.patch.object(models, "local_off", return_value=False):
            pin = sserve._code_pin(p, b, self.profile)
            self.assertTrue(pin)
            self.assertNotEqual(pin, sserve._code_pin(p, b, dict(self.profile, model="different")))
            for meta in ({"contract": {"tokens": 10}}, {"sensitive": True}):
                with mock.patch.object(c, "read_meta", return_value=meta):
                    self.assertIsNone(sserve._code_pin(p, b, self.profile))
            for bad in ([], [*b.acceptance(), c.Criterion(2, False, "missing check")],
                        [c.Criterion(1, False, "vacuous — verify with `true`")]):
                with mock.patch.object(b, "acceptance", return_value=bad):
                    self.assertIsNone(sserve._code_pin(p, b, self.profile))
            b.meta["tier"] = "L"
            self.assertIsNone(sserve._code_pin(p, b, self.profile))
        with mock.patch.object(models, "local_off", return_value=True):
            self.assertIsNone(sserve._code_pin(p, c.find_brief(p, b.id), self.profile))

    def test_failover_code_child_rechecks_before_using_the_packet(self):
        from sampo import models, smith
        p, b = self.checked()
        run = types.SimpleNamespace(args=types.SimpleNamespace(task=b.id), tid=b.id, worker=None, escalate=None, planner=None)
        with mock.patch.object(models, "local_off", return_value=False):
            pin = sserve._code_pin(p, b, self.profile)
            note = smith._handoff_context(p, run, self.profile, pin)
            self.assertIn("Handoff: " + b.id, note)
            self.assertLessEqual(len(note), 6000)
            with self.assertRaises(smith.CodeError):
                smith._handoff_context(p, run, dict(self.profile, model="changed"), pin)
            with self.assertRaises(smith.CodeError):
                smith._handoff_context(p, run, dict(self.profile, base_url="https://provider.example"), pin)

    def test_only_a_pinned_handoff_uses_its_own_run_id_and_never_a_lead_session(self):
        from sampo import models, smith
        p, b = self.checked()
        sid = "run-" + "a" * 32
        with mock.patch.object(models, "local_off", return_value=False):
            pin = sserve._code_pin(p, b, self.profile)
            for owner, value, expected in ((b.id, sid, sid), ("T-0000", sid, None), (b.id, "lead", None)):
                with self.subTest(owner=owner, value=value), mock.patch.dict(
                        os.environ, FOREMAN_DRIVE_TASK=owner, FOREMAN_SESSION_ID=value,
                        SAMPO_SESSION_ID="lead", CLAUDE_CODE_SESSION_ID="lead", FOREMAN_UNATTENDED="1"):
                    run = object.__new__(smith.Run)
                    run.args, run.tid = types.SimpleNamespace(task=b.id), b.id
                    run.worker = run.escalate = run.planner = None
                    run.secret_envs = set()
                    self.assertEqual(run.env()["FOREMAN_SESSION_ID"], "fm-code-" + b.id)
                    smith._handoff_context(p, run, self.profile, pin)
                    child = run.env()
                    self.assertEqual(child["FOREMAN_SESSION_ID"], expected or "fm-code-" + b.id)
                    self.assertNotIn("SAMPO_SESSION_ID", child)
                    self.assertNotIn("CLAUDE_CODE_SESSION_ID", child)
                    run.tid = "T-8888"
                    self.assertEqual(run.env()["FOREMAN_SESSION_ID"], "fm-code-T-8888")

    def test_failover_code_supervises_one_task_and_preserves_deadline(self):
        from sampo import models
        p, b = self.checked()
        args = types.SimpleNamespace(runner=None, max_usd=None, stall_usd=None, permission_mode=None, _lock_fd=123)
        deadline = time.monotonic() + 60
        profiles = {"paid": dict(self.profile, price={"out": 1}), "mine": self.profile}
        with mock.patch.object(models, "_config", return_value=("paid", profiles)), \
                mock.patch.object(models, "local_off", return_value=False), \
                mock.patch.object(subprocess, "Popen") as launch, mock.patch.object(c, "log_event") as log, \
                mock.patch.object(sserve, "_watch", return_value=(None, "timeout")) as watch, \
                mock.patch.object(sserve, "_stop") as stop, \
                mock.patch.object(sserve, "CodeLane") as lane:
            lane.return_value.configure_mock(path=p.root, why="", **{"undo.return_value": "; undone"})
            launch.return_value.poll.return_value = None
            for key in ("max_usd", "stall_usd", "sandbox", "permission_mode", "runner"):
                with mock.patch.object(args, key, True, create=True):
                    self.assertIsNone(sserve._code_failover(p, b, args, deadline))
            self.assertIsNone(sserve._code_failover(p, b, args, time.monotonic() - 1))
            launch.assert_not_called()
            lane.assert_not_called()  # a handoff that does not apply makes no lane
            line, built = sserve._code_failover(p, b, args, deadline)
            self.assertFalse(built)
            launch.assert_called_once()
            lane.return_value.release.assert_called_once_with()
            lane.return_value.built.assert_not_called()  # a run that did not end by itself built nothing to look at
            self.assertTrue(line.endswith("did not build it; undone"), line)
            cmd = launch.call_args.args[0]
            self.assertIn("--lane", cmd)
            self.assertEqual(cmd[2:8], ["code", "--task", b.id, "--model", "mine", "--deadline"])
            self.assertTrue(0 < float(cmd[8]) <= 60)
            self.assertEqual(cmd[-2], "--local-handoff")
            self.assertEqual(cmd[-1], sserve._code_pin(p, b, self.profile))
            self.assertEqual(launch.call_args.kwargs["pass_fds"], (123,))
            watch.assert_called_once_with(launch.return_value, p.root, deadline, 0, halt=mock.ANY)
            halt = watch.call_args.kwargs["halt"]
            self.assertFalse(halt())
            c.update_meta(p, paused=True)
            self.assertTrue(halt(), "the active handoff must observe a new pause on its project")
            c.update_meta(p, paused=False)
            self.assertFalse(halt())
            stop.assert_called_once_with(launch.return_value)
            self.assertEqual(log.call_args.args[1], "run_failover")
            self.assertEqual(log.call_args.kwargs["data"]["agent"], "code")
            self.assertIn(log.call_args.kwargs["data"]["session"], line)
            self.assertIn("timeout", line)

    def test_a_usage_limit_past_the_wait_hands_the_task_to_the_named_agent(self):
        # T-0731: opt-in per run (the packet goes to another provider), never by default
        import time
        a = self.task("one")
        self.stub("claude", 'echo "You\'ve hit your weekly limit" >&2\nexit 1\n')
        self.stub("codex", "cat > /dev/null\n")
        p = self.fm("run", "--wait", "0", check=False, env=self.env())
        self.assertNotIn("codex", self.called())  # without --failover nothing leaves
        p = self.fm("run", "--wait", "0", "--failover", "codex", check=False, env=self.env())
        self.assertIn(f"handed {a} to codex", p.stdout + p.stderr)
        for _ in range(50):
            if "codex " in self.called():
                break
            time.sleep(0.1)
        self.assertIn("codex ", self.called())
        self.assertIn(f"Handoff: {a}", read_text(os.path.join(c.find_project(self.repo).dir, "handoffs", f"{a}.md")))


class CodeHandoff(CodeCase):
    """T-5646: the run is started in the main checkout, as a user starts it: no test here makes the lane."""
    worktree = False

    def ready(self, *script):
        """A planned task, and `sampo run --failover code` for it with Claude at its limit and `script` as the local model."""
        self.tid = json.loads(self.fm("task", "new", "make calc.add add", "--type", "FIX", "--tier", "S", "--json",
                                      "--step", "fix calc.add", "--ac", "calc.add adds :: python3 test_calc.py").stdout)["id"]
        self.p = c.find_project(self.repo)
        self.fake = self.serve("openai", *script)
        # the headless CLI's own result row: the message as plain stdout text is no limit (T-14059)
        env = stub_claude(self.tmp, json.dumps({"type": "result", "is_error": True, "result": "You've hit your weekly limit"}), code=1)
        env["PATH"] = os.path.join(self.tmp, "claude-stub") + os.pathsep + self.env()["PATH"]  # as the fence starts the real CLI
        # Only our scripted localhost server is configured in this fixture's private home.
        env["FOREMAN_NO_LOCAL_MODELS"] = ""
        return lambda: self.fm("run", "--wait", "0", "--max", "1", "--failover", "code", env=env, check=False, timeout=240)

    def test_failover_code_builds_in_the_tasks_own_lane_and_leaves_the_close_to_the_land(self):
        from test_code import call
        run = self.ready(call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="adds"))
        result = run()
        said = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, said)
        self.assertIn(f"0 tasks done; 1 built in its lane, waiting for review and land ({self.tid})", result.stdout)
        self.assertIn("Handoff: " + self.tid, self.fake.said(0))
        lane = c.find_brief(self.p, self.tid).meta["lane"]
        self.assertIn("return a + b", read_text(os.path.join(lane, "calc.py")))
        self.assertIn(self.tid, subprocess.run(["git", "-C", lane, "log", "-1", "--format=%s"], capture_output=True, text=True).stdout)
        self.assertIn("return a - b", self.calc(), "the main checkout is the user's: nothing is written there")
        self.assertEqual(self.status(), "")
        rows = c.ledger_tail(self.p, 200, kinds=("run_failover", "task_done"))
        self.assertEqual([(r["event"], r["task"]) for r in rows], [("run_failover", self.tid)], "no close is credited before the land")
        self.assertFalse(c.find_brief(self.p, self.tid).meta.get("run_claim"), "the lane is free for its review")

    def test_a_handoff_that_builds_nothing_says_why_and_leaves_the_task_as_it_was(self):
        result = self.ready()()  # the model answers nothing
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("did not build it", result.stderr)
        after = c.find_brief(self.p, self.tid)
        self.assertEqual((after.status, after.meta.get("lane")), ("planned", None), result.stdout + result.stderr)
        self.assertEqual(os.listdir(self.repo + ".lanes") if os.path.isdir(self.repo + ".lanes") else [], [])
        self.assertIn("return a - b", self.calc())

    def undone(self, lane):
        """What undo leaves of a lane that is not its own: (the message, the brief's status and lane, the loose line)."""
        said = lane.undo("it did not start")
        after = c.find_brief(self.p, self.tid)
        path = str(after.meta.get("lane") or "")
        with open(os.path.join(path, "calc.py")) as f:
            return said, after.status, path, "# theirs" in f.read()

    def theirs(self, path):
        with open(os.path.join(path, "calc.py"), "a") as f:
            f.write("# theirs\n")

    def test_undo_leaves_the_lane_another_session_made_meanwhile(self):  # GR-1
        self.ready()
        b = c.find_brief(self.p, self.tid)  # read before the other session's lane
        self.fm("lane", "new", self.tid)
        path = c.find_brief(self.p, self.tid).meta["lane"]
        self.theirs(path)
        head = c._git(path, "rev-parse", "HEAD")
        lane = sserve.CodeLane(self.p, b)
        self.assertTrue(lane.why)
        said, status, kept, loose = self.undone(lane)
        self.assertIn("another worker's", said)
        self.assertEqual((status, kept, loose, c._git(path, "rev-parse", "HEAD")), ("planned", path, True, head))

    def test_undo_leaves_its_own_lane_while_another_worker_holds_it(self):  # GR-1
        from sampo import cli
        self.ready()
        lane = sserve.CodeLane(self.p, c.find_brief(self.p, self.tid))
        self.assertEqual(lane.why, "")
        lane.release()
        self.theirs(lane.path)
        was = c.find_brief(self.p, self.tid).status
        for meta in ({"claude_starting": str(time.time())}, {"run_claim": "other"}, {"lead_claim": f"{int(time.time())} {'a' * 24}"}):
            with self.subTest(meta=meta):
                cli.mutate(self.p, self.tid, lambda b: b.meta.update(meta), "note")
                said, status, kept, loose = self.undone(lane)
                self.assertIn("another worker's", said)
                self.assertEqual((status, kept, loose), (was, lane.path, True))
                cli.mutate(self.p, self.tid, lambda b: [b.meta.pop(k) for k in meta], "note")
        self.assertIn("unfinished work", lane.undo("it did not start"), "free again: it is given back")
        self.assertFalse(os.path.isdir(lane.path))

    def test_work_left_in_the_main_checkout_is_never_left_behind_by_the_handoff(self):
        self.ready()
        self.fm("focus", self.tid)
        with open(os.path.join(self.repo, "calc.py"), "a") as f:
            f.write("# half done\n")
        lane = sserve.CodeLane(self.p, c.find_brief(self.p, self.tid))
        self.assertIn("uncommitted work", lane.why)
        self.assertEqual((lane.path, lane.undo("it did not start")), (None, ""))
        after = c.find_brief(self.p, self.tid)
        self.assertEqual((after.status, after.meta.get("lane")), ("active", None))


class BoardRun(RunCase):
    """T-0955: a no-progress task is quarantined across runs, fm run holds a sleep lock, fm night prints a timer."""

    def test_a_no_progress_task_is_blocked_and_the_next_run_takes_the_next(self):
        a, b = self.task("one"), self.task("two")
        p = self.run_fm(check=False)  # the stub session does nothing
        self.assertEqual((p.returncode, "no progress" in p.stderr), (1, True))
        proj = c.find_project(self.repo)
        stuck, other = (a, b) if c.find_brief(proj, a).status == "blocked" else (b, a)
        self.assertEqual(c.find_brief(proj, stuck).status, "blocked")
        self.assertIn("no progress", c.find_brief(proj, stuck).section("Log"))
        self.assertNotEqual(c.find_brief(proj, other).status, "blocked")
        self.stub("claude", self.finisher)
        self.run_fm()
        self.assertEqual([c.find_brief(proj, t).status for t in (stuck, other)], ["blocked", "done"])

    def test_TimeoutDoesNotQuarantine_a_plain_run_timeout_leaves_the_task_open(self):  # T-7104: only an unattended run blocks
        a = self.task("one")
        self.stub("claude", "sleep 5\n")
        # a shell's fm run: no systemd unit, so no restart loop (INVOCATION_ID is blanked: the test env inherits the caller's)
        p = self.fm("run", "--timeout", "0.02", check=False, env=dict(self.env(), INVOCATION_ID=""))
        self.assertEqual(p.returncode, 1)
        self.assertIn("limit", p.stderr)
        self.assertNotEqual(c.find_brief(c.find_project(self.repo), a).status, "blocked")

    def test_a_timed_out_task_is_blocked_and_the_next_run_takes_the_next(self):
        # round-two review: a session that hits the limit exits 1 and systemd restarts fm run every 30 s; without a
        # block the same task came back each time, so the timeout quarantines it as the other stuck paths do (T-7104:
        # only under a systemd unit, which sets INVOCATION_ID for its process)
        a, b = self.task("one"), self.task("two")
        self.stub("claude", "sleep 5\n")
        p = self.fm("run", "--timeout", "0.02", check=False, env=dict(self.env(), INVOCATION_ID="unit-run"))
        self.assertEqual(p.returncode, 1)
        proj = c.find_project(self.repo)
        stuck, other = (a, b) if c.find_brief(proj, a).status == "blocked" else (b, a)
        self.assertEqual(c.find_brief(proj, stuck).status, "blocked")
        self.assertIn("limit", c.find_brief(proj, stuck).section("Log"))
        self.assertNotEqual(c.find_brief(proj, other).status, "blocked")
        self.stub("claude", self.finisher)
        self.run_fm()
        self.assertEqual([c.find_brief(proj, t).status for t in (stuck, other)], ["blocked", "done"])

    def test_run_re_execs_once_under_systemd_inhibit(self):
        # a pass-through stub: --list answers, anything else drops its options and runs the command
        self.stub("systemd-inhibit", '[ "$1" = --list ] && exit 0\nwhile [ "${1#--}" != "$1" ]; do shift; done\n'
                                     'exec "$@"\n')
        p = self.fm("run", env=self.env(FOREMAN_INHIBITED=""))
        self.assertIn("nothing else runnable", p.stdout)
        held = [l for l in self.called().splitlines() if l.startswith("systemd-inhibit --what=sleep:idle")
                and "--why=fm run probe" not in l]  # T-11389: the refusal probe is its own call, not the re-exec
        self.assertEqual(len(held), 1, self.called())
        self.assertIn(" run", held[0])
        open(self.calls, "w").close()
        self.fm("run", env=self.env(FOREMAN_INHIBITED="1"))
        self.assertNotIn("--what", self.called(), "the guard stops a second re-exec")


class ChangelogServiceExit(ServeCase):  # T-8408: one changelog bullet for run --service, with the code's exit code
    def test_service_changelog_exit_has_one_bullet_with_the_stopped_exit_code(self):
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
        bullets = [ln for ln in read_text(os.path.join(root, "CHANGELOG.md")).splitlines()
                   if ln.startswith("- `sampo run --service")]
        self.assertEqual(len(bullets), 1, "one bullet for the command, not one per change")
        self.assertIn(f"exits {sserve.STOPPED_EXIT}", bullets[0])
        self.assertNotIn("exit 4", bullets[0], "4 is corrupt state, which restarts")


class RunPauseExit(ServeCase):  # a deliberate stop (fm pause --now) exits STOPPED_EXIT, which the unit does not retry
    def test_a_paused_queue_run_exits_with_the_code_systemd_does_not_retry(self):
        self.fm("pause", "--now", env=self.env())
        p = self.fm("run", "--max", "1", check=False, env=self.env())
        self.assertEqual(p.returncode, sserve.STOPPED_EXIT)


class NightInstall(ServeCase):  # T-2357: night and tick timers staged, asked once, installed only after the user's yes
    def tree(self):
        return sorted(os.path.join(d, f) for d, _, fs in os.walk(self.uhome) for f in fs)

    def stage(self, *extra):
        self.fm("task", "new", "timers", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus", env=self.env())
        return self.fm("night", "--stage", *extra, env=self.env())

    def test_night_stage_writes_only_state_and_queues_one_plugin_grant_naming_each_line(self):
        before = self.tree()
        out = self.stage("--watch-issues", "octo/app", "--watch-ci").stdout
        self.assertEqual(self.tree(), before, "staging writes nothing outside state")
        self.assertEqual(self.called(), "")
        staged = os.path.join(c.find_project(self.repo).dir, "night", "staged")
        names = sorted(os.listdir(staged))
        for n in (f"foreman-tick-{self.slug}.service", f"foreman-tick-{self.slug}.timer", "crontab.txt", "plan.json"):
            self.assertIn(n, names)
        self.assertFalse(any("foreman-night-" in n for n in names), "T-5265: no nightly clock is staged")
        self.assertIn("Persistent=true", read_text(os.path.join(staged, f"foreman-tick-{self.slug}.timer")))
        self.assertRegex(read_text(os.path.join(staged, f"foreman-tick-{self.slug}.service")), r"(?m)^ExecStart=.* night --tick$")
        for word in ("when idle", "hourly", "$", "fm night --uninstall", "octo/app", "CI"):
            self.assertIn(word, out)
        todo = self.fm("todo", "--json", env=self.env()).stdout
        self.assertEqual(todo.count('"kind": "grant"'), 1)
        self.assertIn("plugin", todo)
        self.assertIn("octo/app", todo)
        self.assertIn("fm night --uninstall", todo)
        self.fm("night", "--stage", "--watch-issues", "octo/app", "--watch-ci", env=self.env())  # the same plan: one ask
        self.assertEqual(self.fm("todo", "--json", env=self.env()).stdout.count('"kind": "grant"'), 1)

    def test_night_install_after_the_yes_enables_the_staged_timers_and_the_staged_watch_lines_only(self):
        self.stage("--watch-ci")
        udir = os.path.join(self.uhome, ".config", "systemd", "user")
        os.makedirs(udir, exist_ok=True)
        for n in (f"foreman-night-{self.slug}.timer", f"foreman-night-{self.slug}.service"):  # T-5265: an old 02:30 clock
            with open(os.path.join(udir, n), "w") as f:
                f.write("[Timer]\n")
        r = self.fm("night", "--install", env=self.env())  # the user's own terminal: the guard isn't in the way
        for n in (f"foreman-night-{self.slug}.timer", f"foreman-night-{self.slug}.service"):
            self.assertFalse(os.path.exists(os.path.join(udir, n)), "install removes the old nightly clock")
        self.assertIn(f"systemctl --user disable --now foreman-night-{self.slug}.timer", self.called())
        n = f"foreman-tick-{self.slug}.timer"
        self.assertTrue(os.path.isfile(os.path.join(udir, n)), r.stdout)
        self.assertIn(f"systemctl --user enable --now {n}", self.called())
        self.assertIn(f"systemctl --user start foreman-tick-{self.slug}.service", self.called())  # T-2542
        self.assertIn("First tick", r.stdout, "the yes is followed by a run that is seen")
        meta = self.meta()
        self.assertEqual(meta.get("watch"), {"ci": True, "issues": []})  # issues weren't staged, so not watched
        self.assertFalse(os.path.exists(os.path.join(c.find_project(self.repo).dir, "night", "staged")))
        self.fm("night", "--uninstall", env=self.env())
        self.assertFalse(any(n.startswith(("foreman-night-", "foreman-tick-")) for n in os.listdir(udir)))
        self.assertIn(f"systemctl --user disable --now foreman-tick-{self.slug}.timer", self.called())
        self.assertNotIn("watch", self.meta())

    def test_night_install_with_nothing_staged_stages_first_and_the_print_timer_flag_is_gone(self):
        r = self.fm("night", "--print-timer", env=self.env(), check=False)
        self.assertNotEqual(r.returncode, 0)
        self.fm("night", "--install", env=self.env())
        self.assertIn(f"enable --now foreman-tick-{self.slug}.timer", self.called())
        self.assertEqual(self.meta().get("watch"), {"ci": False, "issues": []})

    def test_night_doctor_names_staged_timers_waiting_and_units_of_another_home(self):
        self.stage()
        out = self.fm("doctor", env=self.env(), check=False).stdout
        self.assertIn("night timers", out)
        self.assertIn("waiting for your yes", out)
        udir = os.path.join(self.uhome, ".config", "systemd", "user")
        os.makedirs(udir, exist_ok=True)
        with open(os.path.join(udir, "foreman-night-old.service"), "w") as f:
            f.write('[Service]\nEnvironment="FOREMAN_HOME=/elsewhere/foreman"\nExecStart=/x/fm night\n')
        out = self.fm("doctor", env=self.env(), check=False).stdout
        self.assertIn("foreman-night-old.service", out)
        self.assertIn("/elsewhere/foreman", out)


class PlanGate(RunCase):  # T-7053: the pool takes only what core.plan_gaps lets a lane start; the rest is skipped naming the gap
    def setUp(self):
        if self._testMethodName != "test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap":
            return super().setUp()
        # T-14690: the shared fixture must prepare a private runtime before moving HOME below a shared temporary folder.
        # A runner that already has a runtime would otherwise hide a broken bootstrap.
        try:
            parent = REAL_SAFE_ROOT()
        except OSError as exc:
            self.skipTest(f"no trusted parent for the cold planner fixture: {exc}")
        home = self.enterContext(tempfile.TemporaryDirectory(dir=parent))
        self.enterContext(mock.patch.dict(os.environ, HOME=home, XDG_RUNTIME_DIR="", XDG_CACHE_HOME=""))
        super().setUp()
        runtime = os.environ.get("XDG_RUNTIME_DIR")
        self.assertTrue(runtime, "the planner fixture did not prepare a private runtime")
        self.assertEqual(os.path.commonpath([home, runtime]), home)
        self.assertEqual(REAL_SAFE_ROOT(), runtime)

    def fills(self):  # T-7339: the planning pass's fill calls, told apart from lane sessions by their system text
        return len([l for l in self.called().splitlines() if l.startswith("claude ") and sserve.PLAN_FILL_SYSTEM[:40] in l])

    def sessions(self):  # T-9204: a planning worker is a claude run too, but no lane session: told apart by its system text
        planning = [l for l in self.called().splitlines() if l.startswith("claude ") and sserve.PLAN_WORKER_SYSTEM[:40] in l]
        return len([l for l in self.called().splitlines() if l.startswith("claude ")]) - self.fills() - len(planning)

    def task(self, title, approach=True, tier="M"):
        from helpers import valid_m_plan
        interpretation, plan = valid_m_plan()
        args = ["task", "new", title, "--type", "FEATURE", "--tier", tier, "--interpretation", interpretation,
                "--ac", "works :: true", "--step", "work in x.py", "--scope", "x.py", "--json"]
        if approach:
            args += ["--approach", plan]
        return json.loads(self.fm(*args).stdout)["id"]

    @needs_mapped_root
    def test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap(self):
        # A private leaf still needs trusted parents, even with the cache fallback under the same leaf.
        with tempfile.TemporaryDirectory(dir=REAL_SAFE_ROOT()) as parent:
            child = os.path.join(parent, "owned")
            os.mkdir(child, 0o700)
            os.chmod(parent, 0o770)
            with mock.patch.dict(os.environ, XDG_RUNTIME_DIR=child, XDG_CACHE_HOME=child):
                with self.assertRaisesRegex(OSError, "no folder of ours"):
                    REAL_SAFE_ROOT()
        gappy = self.task("Gappy", approach=False)  # no Approach: the lane start's plan gate refuses it
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        p = self.fm("run", check=False, env=self.env(FOREMAN_PLAN_RETRY="1"))  # T-9691: scoped, so planned again after PLAN_RETRY
        self.assertIn(f"{gappy}: no lane can take it", p.stdout)
        self.assertIn("Approach", p.stdout)
        self.assertEqual(self.sessions(), 0, "no lane session ran")
        # A completely unanswered batch waits for a later pass. The second same refusal is held: no third call (T-12815).
        fills = self.fills()
        self.assertEqual(fills, 2, self.called())
        calls = [line for line in self.called().splitlines() if line.startswith("claude ")]
        self.assertEqual(len(calls), fills, "no worker can repair a scoped task which already has criteria")
        task = c.find_brief(c.find_project(self.repo), gappy)
        self.assertEqual(sserve._fill_failures(task), 3, "T-12815: the same refusal twice holds the plan at once (the budget is spent at the second same refusal)")
        self.assertIn("the queue has nothing else runnable", p.stdout,
                      "T-9691: a lane gap that keeps holding them ends the run, whatever passes it armed along the way")
        self.assertEqual(c.find_brief(c.find_project(self.repo), gappy).status, "planned")

    def test_a_held_back_tally_names_the_plan_gap(self):
        gappy = self.task("Gappy", approach=False)
        whole = self.task("Whole")
        p = c.find_project(self.repo)
        self.assertIn("1 plan gap", sserve._held_back(p, set(), []))
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, whole), set(), 2, [])], [whole])
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, gappy), set(), 2, [])], [])
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, whole), set(), 2)], [whole],
                         "T-7053 review: a gapped task is no batch member, even when the pool's running is omitted")

    def test_a_held_back_tally_names_open_deps_for_an_unscoped_task(self):  # T-9177
        dep, waiter = self.task("Dep"), self.task("Waits")
        p = c.find_project(self.repo)
        b = c.find_brief(p, waiter)
        b.meta.update(scope=[], depends_on=[dep])
        c.save_brief(p, b)
        tally = sserve._held_back(p, set(), [])
        self.assertIn("1 deps open", tally, "the unscoped task is counted under what it waits on, not 'no scope'")
        self.assertNotIn("no scope", tally)

    def test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held(self):  # T-7190
        from types import SimpleNamespace as NS
        large = self.task("Whole L", tier="L")
        self.fm("task", "set", large, "--section", "Risks and rollback", "--text", "a bad merge: revert it")
        self.fm("task", "set", large, "--section", "Build vs reuse", "--text", "reuses the lane pool")
        self.fm("task", "set", large, "approved=true")  # standard autonomy approves an L plan; full self-approves
        p = c.find_project(self.repo)
        self.assertEqual(sserve._unplannable(c.find_brief(p, large), p), "", "an L task takes a planning call")
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, large), set(), 2, [])], [large],
                         "builders take every tier: the pool starts an L task as it does an M one")
        self.assertNotIn("L tier", sserve._held_back(p, set(), []))
        from unittest import mock
        with mock.patch("sampo.lanes.route", return_value=("haiku", "M route", False)) as route:
            sserve._routed(p, c.find_brief(p, large), None, NS(runner=None))
        self.assertEqual(route.call_args.args[1], "M", "T-7190: an L task takes the M/L route, as an M one does")
        self.assertIn("XL tier", sserve._unplannable(NS(id="T-9", tier="XL", status="planned", meta={})),
                      "a big task is still split into children before a lane takes it")

    def test_LaneTiers_a_head_on_a_running_lanes_files_is_not_yielded_past(self):  # T-7190: a later head waits behind it
        from types import SimpleNamespace as NS
        p = c.find_project(self.repo)
        head, running = NS(id="T-2", meta={"scope": ["lib/w.py"]}), [NS(id="T-1", meta={"scope": ["lib/w.py"]})]
        self.assertTrue(sserve._file_blocked(p, head, running, []), "the head shares a running lane's file: it stays first")
        other = NS(id="T-3", meta={"scope": ["lib/other.py"]})
        self.assertFalse(sserve._file_blocked(p, other, running, []), "a head on other files may yield its slot")

    def test_the_pool_takes_a_plan_the_lane_start_takes(self):
        whole = self.task("Whole")
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        out = self.run_fm(check=False).stdout
        self.assertNotIn(f"{whole}: no lane can take it", out)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 1, out)  # the session ran
        self.assertNotIn("lane start was refused", c.find_brief(c.find_project(self.repo), whole).section("Log"), out)

        p = c.find_project(self.repo)
        launch, = c.ledger_events(p, ["run_lane"])
        self.assertEqual(launch["data"]["tier"], "S", "the route and receipt use the size at focus")
        self.assertNotIn("run_retier", c.find_brief(p, whole).meta)

    def test_only_progress_can_refresh_before_a_claimed_resume_dispatch(self):
        p = c.find_project(self.repo)
        old = c.find_brief(p, self.task("Resume after late evidence"))
        old.meta.update(status="active", lane=self.repo, run_kept=self.repo, resume_timeout=True)
        old.set_section("Acceptance criteria", "- [ ] first :: unit\n- [ ] second :: other")
        old.set_section("Steps", "1. [ ] check\n2. [ ] repair")
        current = old.copy()
        current.meta.update(run_claim="new")
        current.set_section("Acceptance criteria", "- [x] first :: unit\n- [ ] second :: other")
        current.set_section("Steps", "1. [x] check\n2. [ ] repair  <- CURRENT")
        self.assertFalse(sserve._same_contract(old, current), "a prepared command cannot use old progress")
        fresh = sserve._focused_tier(p, old, current, "new")
        self.assertTrue(sserve._same_contract(fresh, current))
        self.assertTrue(fresh.steps()[0].done)
        self.assertFalse(old.acceptance()[0].checked)
        self.assertIs(sserve._focused_tier(p, old, current, "other"), old)
        for key, value in (("lane", "elsewhere"), ("scope", ["new.py"]), ("status", "blocked"),
                           ("resume_why", "new instruction")):
            changed = current.copy()
            changed.meta[key] = value
            self.assertIs(sserve._focused_tier(p, old, changed, "new"), old, key)
        for ac in ("- [x] first :: other\n- [ ] second :: other", "- [x] first :: unit",
                   "- [ ] second :: other\n- [x] first :: unit"):
            changed = current.copy()
            changed.set_section("Acceptance criteria", ac)
            self.assertIs(sserve._focused_tier(p, old, changed, "new"), old)
            self.assertFalse(sserve._same_contract(fresh, changed))

    def test_only_the_live_claim_can_explain_a_resize_and_only_the_size(self):
        tid = self.task("Resize")
        p = c.find_project(self.repo)
        before = c.find_brief(p, tid)
        current = before.copy()
        current.meta.update(run_claim="new", tier="S")
        for proof in ("", "old:M:S", "new:L:S"):
            current.meta["run_retier"] = proof
            self.assertIs(sserve._focused_tier(p, before, current, "new"), before)
        current.meta["run_retier"] = "new:M:S"
        sized = sserve._focused_tier(p, before, current, "new")
        self.assertTrue(sserve._same_contract(sized, current))
        self.assertEqual(before.tier, "M")
        current.meta["scope"] = ["other.py"]
        self.assertFalse(sserve._same_contract(sserve._focused_tier(p, before, current, "new"), current))
        current.meta.update(tier="L", run_retier="new:M:L")
        self.assertIs(sserve._focused_tier(p, before, current, "new"), before, "an L needs additional planning")

    @needs_mapped_root
    def test_PlanGate_fills_an_unstarted_M_head_before_the_worker_focuses_it(self):
        # T-6936: exercise a real pick, plan write and focus with only the planner reply and builder stubbed.
        from helpers import valid_m_plan
        tid = self.fm_json("task", "new", "Plan first", "--type", "FEATURE", "--tier", "M",
                           "--ac", "works :: true", "--step", "work in x.py", "--scope", "x.py", "--json")["id"]
        inter, approach = valid_m_plan()
        reply = os.path.join(self.bin, "fill.json")
        with open(reply, "w") as f:
            json.dump({"plans": [{"id": tid, "interpretation": inter, "approach": approach}]}, f)
        self.stub("claude", f'if [ -z "$FOREMAN_DRIVE_TASK" ]; then cat "{reply}"; exit 0; fi\n' + self.pool_finisher() + "\n")
        out = self.fm("run", "--parallel", "2", check=False, env=self.env(FOREMAN_PLAN_RETRY="1")).stdout
        self.assertNotIn("no progress in its lane", out)
        self.assertEqual(self.fills(), 1, out)
        self.assertEqual(self.sessions(), 1, out)
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertTrue(b.meta.get("plan0_at"), out)
        self.assertEqual(b.status, "done", out)

    @needs_mapped_root
    def test_PlanGate_fills_a_lane_bound_never_focused_M_head(self):  # T-7919: a lane's start stamp is no sign the task started
        from helpers import valid_m_plan
        from sampo import lanes
        tid = self.fm_json("task", "new", "Lane first", "--type", "FEATURE", "--tier", "M",
                           "--ac", "works :: true", "--step", "work in x.py", "--scope", "x.py", "--json")["id"]
        self.fm_json("lane", "new", tid, "--json")  # the real lane start: stamps lane, base and base_tree, no focus
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("lane") and b.meta.get("base") and b.meta.get("base_tree"), "lane new stamps its start")
        self.assertFalse(b.meta.get("plan0_at"), "the task was never focused")
        self.assertFalse(c._started(b), "a lane-bound brief with only its start stamp was never started")
        gaps = c.plan_gaps(b, c.effective_autonomy(p), self.repo)
        self.assertTrue(any("Interpretation" in g for g in gaps) and any("Approach" in g for g in gaps), gaps)
        inter, approach = valid_m_plan()
        reply = json.dumps({"plans": [{"id": tid, "interpretation": inter, "approach": approach}]})
        # _lane_held refuses a fresh lane, so the lane is taken as quiet, as test_serve's other fill tests take it
        with mock.patch.object(lanes, "_cwds", return_value=[]), mock.patch.object(lanes, "_newest", return_value=0):
            written, refused = sserve._fill_plans(p, [b], ask=lambda prompt: reply)
        self.assertEqual(written, {tid}, refused)
        b = c.find_brief(p, tid)
        self.assertTrue(os.path.isdir(b.meta["lane"]), "the lane is kept")

    @needs_mapped_root
    def test_PlanGate_one_slot_fills_before_main_checkout_focus(self):
        from helpers import valid_m_plan
        tid = self.fm_json("task", "new", "Serial gap", "--type", "FEATURE", "--tier", "M",
                           "--ac", "works :: true", "--step", "work in x.py", "--scope", "x.py", "--json")["id"]
        inter, approach = valid_m_plan()
        reply = os.path.join(self.bin, "fill.json")
        with open(reply, "w") as f:
            json.dump({"plans": [{"id": tid, "interpretation": inter, "approach": approach}]}, f)
        self.stub("claude", f'if [ -z "$FOREMAN_DRIVE_TASK" ]; then cat "{reply}"; exit 0; fi\n' + self.finisher)
        out = self.run_fm("--parallel", "1", "--max", "1", check=False).stdout
        self.assertEqual((self.fills(), self.sessions()), (1, 1), out)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("plan0_at"), out)
        self.assertTrue(c.ledger_events(p, ["run_serial"]), out)
        self.assertFalse(c.ledger_events(p, ["run_lane"]), out)

    def test_PlanGate_one_slot_does_not_launch_an_unfilled_plan(self):
        tid = self.task("Serial refusal", approach=False)
        self.stub("claude", 'echo "{}"\n')
        out = self.run_fm("--parallel", "1", "--max", "1", check=False).stdout
        self.assertIn(f"{tid}: held before focus: Approach", out)
        self.assertEqual(self.sessions(), 0, out)
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "planned", out)

    def test_PlanGate_serial_dispatch_rechecks_a_late_gap_before_start(self):
        from sampo import pilotsig
        tid = self.task("Serial late gap")
        p = c.find_project(self.repo)
        before = c.find_brief(p, tid)
        self.assertTrue(pilotsig.fix_window(p, tid, "ours", 60))
        current = c.find_brief(p, tid)
        current.set_section("Approach (options → choice → why)", "")
        c.save_brief(p, current)
        with mock.patch.object(sserve, "_launch_session") as launch:
            with self.assertRaisesRegex(c.PolicyError, "plan gate at focus: Approach"):
                sserve._launch_serial(p, before, "ours", ["claude"])
            launch.assert_not_called()

    def test_PlanGate_kept_lane_stays_intact_when_its_focus_would_refuse_the_plan(self):
        # T-6936: a kept lane skips lane start. Its prior work and resume reason must survive a plan hold.
        tid = self.task("Kept gap", approach=False)
        path = self.fm_json("lane", "new", tid, "--json")["path"]
        with open(os.path.join(path, "x.py"), "w") as f:
            f.write("work = 1\n")
        subprocess.run(["git", "-C", path, "add", "x.py"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {tid}"], check=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(run_kept=path, lane_started=c.now(), plan0_at=c.now(), resume_why="unfinished test")
        c.save_brief(p, b)
        self.stub("claude", 'echo "unexpected launch"\nexit 0\n')
        out = self.fm("run", "--parallel", "2", check=False, env=self.env(FOREMAN_PLAN_RETRY="1")).stdout
        self.assertIn(f"{tid}: held before resume: Approach", out)
        self.assertNotIn("no progress in its lane", out)
        self.assertEqual((self.sessions(), self.fills()), (0, 0), out)
        self.assertFalse(c.ledger_events(p, ["run_resume", "run_lane"]))
        b = c.find_brief(p, tid)
        self.assertEqual((b.status, b.meta.get("run_kept"), b.meta.get("resume_why")), ("planned", path, "unfinished test"))
        self.assertTrue(os.path.isfile(os.path.join(path, "x.py")))

    def test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends(self):
        # without `sampo serve` the pool must still skip the gap head: else cmd_run re-picks it and calls the pool forever
        gappy = self.task("Gappy", approach=False)
        free = json.loads(self.fm("task", "new", "Free", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", "y.py", "--json").stdout)["id"]
        self.stub("claude", self.finisher)
        out = self.fm("run", "--parallel", "2", check=False, env=self.env(FOREMAN_PLAN_RETRY="1")).stdout  # T-9691: PLAN_RETRY 1 s
        self.assertIn(f"{gappy}: no lane can take it", out)
        self.assertEqual(c.find_brief(c.find_project(self.repo), gappy).status, "planned")
        self.assertEqual(self.sessions(), 1, out)  # only free ran
        self.assertTrue(free)


class RefusedStartBlocks(RunCase):  # T-7053: a lane start refused by a gate blocks the task with that gate's reason, uncounted
    def test_a_refused_lane_start_blocks_each_task_with_its_reason_before_any_session(self):
        # T-7244: the runner starts each lane itself; a gate's refusal (here: the lane is behind its brief's base) blocks
        # the task with that reason and spends no session on it, and FAILS_MAX + 1 of them never stop the run
        from sampo import lanes as slanes
        ids = [json.loads(self.fm("task", "new", f"Refused {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"r{i}.py", "--json").stdout)["id"]
               for i in range(sserve.FAILS_MAX + 1)]
        p = c.find_project(self.repo)
        tree = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD^{tree}"], capture_output=True, text=True,
                              check=True).stdout.strip()
        ahead = subprocess.run(["git", "-C", self.repo, "commit-tree", tree, "-p", "HEAD", "-m", "ahead"],
                               capture_output=True, text=True, check=True).stdout.strip()  # no branch moves
        os.makedirs(os.path.join(p.dir, "audits"), exist_ok=True)
        for tid in ids:
            with open(os.path.join(p.dir, "audits", f"{tid}.builder.md"), "w") as f:
                f.write(f"# {tid}\n{slanes.CONTRACT_HEADING}- Start from the main checkout's commit {ahead}.\n")
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        r = self.run_fm(check=False)
        out = r.stdout + r.stderr
        for tid in ids:
            b = c.find_brief(p, tid)
            self.assertEqual(b.status, "blocked", out)
            self.assertIn("lane start was refused", b.section("Log"), out)  # the block's reason is on its Log
            self.assertIn("behind", b.section("Log"), out)
        self.assertNotIn("breaker", out.lower())
        self.assertNotIn("in a row ended unfinished", out)
        self.assertEqual([l for l in self.called().splitlines() if l.startswith("claude ")], [], out)

    def test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run(self):
        # T-7244: a builder that commits its work, then blocks its task (stuck, its diagnosis written): its lane is kept
        # with the work and not resumed. Each counted as a miss, so FAILS_MAX in a row ended the pool and every live lane
        ids = [json.loads(self.fm("task", "new", f"Stuck {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"s{i}.py", "--json").stdout)["id"]
               for i in range(sserve.FAILS_MAX + 2)]
        fm = f"{sys.executable} {FM}"
        work = ('t=$FOREMAN_DRIVE_TASK\necho "$t $$" >> "work-$t.txt"\ngit add "work-$t.txt"\n'
                f'git commit -qm "work $t" >/dev/null 2>&1\n{fm} task block $t "stuck: diagnosis" >/dev/null 2>&1\n'
                'true\n')
        self.fm("serve", env=self.env())
        self.stub("claude", work)
        r = self.run_fm("--parallel", "1", check=False)
        out = r.stdout + r.stderr
        self.assertNotIn("in a row ended unfinished", out)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), len(ids), out)
        p = c.find_project(self.repo)
        for tid in ids:
            b = c.find_brief(p, tid)
            self.assertEqual(b.status, "blocked", out)
            self.assertTrue(b.meta.get("lane_started"), out)  # the runner started each lane before its session

    def test_sessions_that_stop_unfinished_with_work_in_their_lanes_never_stop_the_run(self):
        # a builder that commits its work and stops before its close (it can't close a builder's task in a lane) left
        # a lane to resume or land: progress, so FAILS_MAX + 1 of them in a row never trip the breaker
        ids = [json.loads(self.fm("task", "new", f"Kept {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"k{i}.py", "--json").stdout)["id"]
               for i in range(sserve.FAILS_MAX + 1)]
        work = ('t=$FOREMAN_DRIVE_TASK\necho "$t $$" >> "work-$t.txt"\ngit add "work-$t.txt"\n'
                'git commit -qm "work $t" >/dev/null 2>&1\ntrue\n')
        self.fm("serve", env=self.env())
        self.stub("claude", work)
        r = self.run_fm(check=False)
        out = r.stdout + r.stderr
        self.assertNotIn("in a row ended unfinished", out)
        self.assertEqual(r.returncode, 0, out)
        p = c.find_project(self.repo)
        for tid in ids:
            self.assertNotEqual(c.find_brief(p, tid).status, "blocked", out)  # kept with its work, not blocked
            # active: the runner's own lane start focused it before the session (T-7244)
            self.assertIn(f"{tid} not finished in its lane (active, exit 0); lane kept with its work", out)

    def test_builders_that_block_with_no_work_never_stop_the_run(self):
        # T-7275: a builder that finds the task stuck and blocks it with its diagnosis, committing nothing, is progress
        # (the task has a recorded state change): FAILS_MAX + 2 of them in a row never trip the breaker, and the run ends 0
        ids = [json.loads(self.fm("task", "new", f"Diagnosed {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"d{i}.py", "--json").stdout)["id"]
               for i in range(sserve.FAILS_MAX + 2)]
        fm = f"{sys.executable} {FM}"
        block = f't=$FOREMAN_DRIVE_TASK\n{fm} task block $t "stuck: diagnosis" >/dev/null 2>&1\ntrue\n'
        self.fm("serve", env=self.env())
        self.stub("claude", block)
        r = self.run_fm(check=False)
        out = r.stdout + r.stderr
        self.assertNotIn("in a row ended unfinished", out)
        self.assertEqual(r.returncode, 0, out)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), len(ids), out)
        p = c.find_project(self.repo)
        for tid in ids:
            self.assertEqual(c.find_brief(p, tid).status, "blocked", out)

    def test_a_diagnosed_block_prints_its_reason_early_so_two_causes_stay_two_kinds(self):  # T-14832
        ids = [json.loads(self.fm("task", "new", f"Reasoned {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"r{i}.py", "--json").stdout)["id"] for i in range(2)]
        fm = f"{sys.executable} {FM}"
        block = (f't=$FOREMAN_DRIVE_TASK\ncase $t in {ids[0]}) r="stuck: alpha";; *) r="stuck: beta";; esac\n'
                 f'{fm} task block $t "$r" >/dev/null 2>&1\ntrue\n')
        self.fm("serve", env=self.env())
        self.stub("claude", block)
        r = self.run_fm(check=False)
        out = r.stdout + r.stderr
        lines = {tid: next((l for l in out.splitlines() if f"{tid} not finished in its lane" in l), "") for tid in ids}
        self.assertTrue(all(lines.values()), out)
        self.assertIn("(blocked: stuck: alpha, exit 0)", lines[ids[0]], out)
        self.assertIn("(blocked: stuck: beta, exit 0)", lines[ids[1]], out)
        self.assertEqual(len({sserve.problems.kind(l) for l in lines.values()}), 2, out)

    def test_blocks_with_an_empty_reason_still_stop_the_run(self):
        # T-7275: a block with no diagnosis is an empty session, not progress: FAILS_MAX of them in a row stop the run
        for i in range(sserve.FAILS_MAX):
            self.fm("task", "new", f"Bare {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                    "--step", "fix it", "--scope", f"b{i}.py")
        fm = f"{sys.executable} {FM}"
        block = f't=$FOREMAN_DRIVE_TASK\n{fm} task block $t "" >/dev/null 2>&1\ntrue\n'
        self.fm("serve", env=self.env())
        self.stub("claude", block)
        r = self.run_fm(check=False)
        out = r.stdout + r.stderr
        self.assertIn("in a row ended unfinished", out)
        self.assertNotEqual(r.returncode, 0, out)


class SelfCapture(RunCase):
    """T-7427: exercise the real queue tally and capture keys with a synthetic monotonic clock."""

    def test_after_ten_idle_minutes_only_the_largest_reason_files_once_even_on_a_new_pool(self):
        p = c.find_project(self.repo)
        dep = self.task("prerequisite")
        self.fm("task", "block", dep, "needs human input")
        for name in ("first", "second"):
            b = c.find_brief(p, self.task(name))
            b.meta.update(scope=[name + ".py"], depends_on=[dep])
            c.save_brief(p, b)
        tick = {"diagnose": True}
        sserve._held_back(p, set(), [], out=tick)
        self.assertEqual(tick["tally"]["held on blocked dep"], 2)
        def filed():
            return [b for b in c.load_briefs(p) if b.meta.get("trigger") == "slots-idle"]
        with mock.patch.dict(os.environ):  # T-7427: off by default; the explicit switch is set here
            os.environ.pop("SAMPO_CAPTURE_IDLE", None)
            os.environ.pop("FOREMAN_CAPTURE_IDLE", None)
            self.assertFalse(sserve._IdleSlots().enabled, "off by default")
            os.environ["SAMPO_CAPTURE_IDLE"] = "1"
            for epoch in (0, 2000):
                watch = sserve._IdleSlots()
                for now in (epoch, epoch + 599):
                    watch.observe(p, tick, now)
                    self.assertEqual(len(filed()), int(epoch > 0))
                watch.observe(p, tick, epoch + 600)
                watch.observe(p, tick, epoch + 1800)
                [b] = filed()
                self.assertEqual(b.status, "captured")
                raw = b.section("Raw request")
                self.assertIn("held on blocked dep", raw)
                self.assertIn(dep, raw)
                self.assertIn("2 of", raw)

    def test_idle_state_can_be_turned_off_stable_hold_and_resets_at_progress(self):
        p = c.find_project(self.repo)
        tick = {"tally": {"plan gap": 4, "no scope": 1}, "named": {"plan gap": {"T-0003 for private.py": 1}}}
        with mock.patch("sampo.eco.capture_once") as capture:
            with mock.patch.dict(os.environ, SAMPO_CAPTURE_IDLE="0"):
                watch = sserve._IdleSlots()
                watch.observe(p, tick, 0)
                watch.observe(p, tick, 601)
            with mock.patch.dict(os.environ, SAMPO_CAPTURE_IDLE="1"):
                watch = sserve._IdleSlots()
                watch.observe(p, tick, 0)
                watch.observe(p, {}, 599)
                watch.observe(p, tick, 600)
                watch.observe(p, {"tally": {"no scope": 2}}, 1199)
                watch.observe(p, tick, 1200)
                watch.observe(p, tick, 1799)
                capture.assert_not_called()
                watch.observe(p, tick, 1800)
                watch.observe(p, tick, 3000)
            capture.assert_called_once()
            self.assertIn("plan gap", capture.call_args.args[1])
            self.assertNotIn("private.py", capture.call_args.args[1])
            self.assertTrue(capture.call_args.kwargs["open_only"])

    def test_a_broken_idle_capture_stops_after_three_attempts_until_progress(self):
        import io
        p = c.find_project(self.repo)
        tick = {"tally": {"plan gap": 4}}
        with mock.patch.dict(os.environ, SAMPO_CAPTURE_IDLE="1"), \
                mock.patch("sampo.eco.capture_once", side_effect=OSError("private fault")) as capture, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            watch = sserve._IdleSlots()
            for now in (0, 600, 601, 1199, 1200, 1800, 2400, 3600, 7200):
                watch.observe(p, tick, now)
            self.assertEqual(capture.call_count, 3)
            self.assertEqual(err.getvalue().count("idle capture stopped"), 1)
            self.assertNotIn("private fault", err.getvalue())
            watch.observe(p, {}, 7201)
            watch.observe(p, tick, 7202)
            watch.observe(p, tick, 7802)
            self.assertEqual(capture.call_count, 4)

    def test_live_wait_unknown_hold_and_muted_trigger_never_file(self):
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, SAMPO_CAPTURE_IDLE="1"), mock.patch("sampo.eco.capture_once") as capture:
            for why in ("files overlap a lane", "deps still building", "free", "unknown"):
                watch = sserve._IdleSlots()
                for now in (0, 600):
                    watch.observe(p, {"tally": {why: 1}}, now)
            with mock.patch("sampo.triggers.row", return_value={"route": "muted"}):
                watch = sserve._IdleSlots()
                for now in (0, 600):
                    watch.observe(p, {"tally": {"deps open": 2}}, now)
            capture.assert_not_called()


class InProcessPoolCase(RunCase):
    def setUp(self):
        super().setUp()
        # Run only the queue decision here. ReexecCase owns the handoff and refusal tests.
        self.enterContext(mock.patch.object(sserve, "_reexec_due", return_value=False))


class HeldHolds(InProcessPoolCase):  # T-11403: every hold records its reason and when it is due; each lifts when its cause changes
    def task(self, name, depends_on=()):
        tid = json.loads(self.fm("task", "new", name, "--type", "FEATURE", "--tier", "S", "--scope", f"{name}.py",
                                 "--ac", "ok :: true", "--step", "a", "--json").stdout)["id"]
        if depends_on:
            p = c.find_project(self.repo)
            b = c.find_brief(p, tid)
            b.meta.update(depends_on=list(depends_on))
            c.save_brief(p, b)
        return tid

    def test_each_new_skip_reason_is_logged_once_not_on_every_pass(self):  # T-14714
        p = c.find_project(self.repo)
        tid = self.task("Skipped")
        skip = sserve.Skip()
        for reason in ("busy start", "busy start", "busy start", "lane held"):
            sserve._hold_out(p, skip, tid, reason, now=0)
        rows = c.ledger_events(p, kinds=["pool_skip"])
        self.assertEqual([r["data"]["reason"] for r in rows], ["busy start", "lane held"],
                         "a skip that repeats its reason adds no row; a new reason adds one")

    def test_a_busy_start_hold_lifts_once_its_recheck_time_passed_with_no_trunk_move(self):
        p = c.find_project(self.repo)
        tid = self.task("Busy")
        skip = sserve.Skip()
        sserve._hold_out(p, skip, tid, "busy start", now=0)
        self.assertEqual(sserve._readmit_held(p, skip, now=sserve.BUSY_RECHECK_S - 1), [], "not due yet")
        self.assertEqual(sserve._readmit_held(p, skip, now=sserve.BUSY_RECHECK_S + 1), [tid],
                         "a busy host is asked again once its recheck passed, whatever trunk did")
        self.assertNotIn(tid, skip)
        self.assertEqual(sserve._next_runnable(p, skip, set()).id, tid, "the next tick picks it for the free slot")

    def test_serial_holds_each_lift_at_its_own_clock_and_a_blocked_one_never(self):  # T-11403
        p = c.find_project(self.repo)
        for n, (reason, clock) in enumerate(((sserve.HOLD_LIVE_WORKER, sserve.BUSY_RECHECK_S),
                                             (sserve.HOLD_RUN_WINDOW, sserve.BUSY_RECHECK_S),
                                             (sserve.HOLD_NO_BATCH, sserve.BUSY_RECHECK_S),
                                             (sserve.HOLD_PLAN_GAP, sserve.PLAN_RETRY))):
            tid = self.task(f"Serial {n}")
            skip = sserve.Skip()
            sserve._hold_out(p, skip, tid, reason, now=0)
            self.assertEqual(sserve._readmit_held(p, skip, now=clock - 1), [], f"{reason}: not due yet")
            self.assertIn(tid, skip)
            if reason == sserve.HOLD_PLAN_GAP:  # the pool's gapped map frees a plan gap, never the hold itself
                self.assertEqual(sserve._readmit_held(p, skip, now=clock + 1, pool_briefs=c.load_briefs(p)), [])
                self.assertEqual(sserve._readmit_held(p, skip, now=clock + 1), [tid], "the serial loop frees it")
            else:
                self.assertEqual(sserve._readmit_held(p, skip, now=clock + 1), [tid], f"{reason}: due, so picked again")
            self.assertNotIn(tid, skip)
        tid = self.task("Blocked")
        skip = sserve.Skip()
        sserve._hold_out(p, skip, tid, sserve.HOLD_BLOCKED, now=0)
        self.assertEqual(sserve._readmit_held(p, skip, now=10 ** 9), [], "a blocked task is never lifted by its hold")
        self.assertIn(tid, skip)

    def test_held_dep_an_open_dependency_hold_lifts_when_the_dependency_closes(self):
        p = c.find_project(self.repo)
        dep = self.task("Dep")
        waiter = self.task("Waits", depends_on=[dep])
        skip = sserve.Skip()
        sserve._hold_out(p, skip, waiter, "open dependency", now=0)
        self.assertEqual(sserve._readmit_held(p, skip, now=1), [], "the dependency is still open")
        self.fm("task", "drop", dep, "--reason", "not needed")  # dropped is closed: the dependency no longer holds it
        self.assertEqual(sserve._readmit_held(p, skip, now=2), [waiter], "its dependency closed: the hold lifts")
        self.assertNotIn(waiter, skip)

    def test_held_dep_a_task_held_on_a_blocked_dependency_is_named_in_the_queue_line(self):
        p = c.find_project(self.repo)
        dep = self.task("Dep")
        waiter = self.task("Waits", depends_on=[dep])
        self.fm("task", "block", dep, "needs the user")
        tally = sserve._held_back(p, set(), [])
        self.assertIn(f"1 held on blocked dep (most on {dep})", tally, "the blocked dependency is named, not 'deps open'")
        self.assertNotIn("deps open", tally)
        self.assertNotEqual(sserve._next_runnable(p, set(), set()), c.find_brief(p, waiter), "still held on the block")

    def test_held_dep_a_serial_hold_carried_to_the_pool_names_the_waiter_and_its_blocker(self):
        p = c.find_project(self.repo)
        dep = self.task("Dependency")
        waiter = self.task("Waiter", depends_on=[dep])
        other = self.task("OperatorSkip", depends_on=[dep])
        self.fm("task", "block", dep, "waiting on input")
        trace, skip = {}, sserve.Skip([other])
        self.assertEqual(sserve._batch(p, c.find_brief(p, waiter), skip, 1, trace=trace), [])
        self.assertEqual(trace[waiter], (sserve.HOLD_OPEN_DEP, dep))
        sserve._hold_out(p, skip, waiter, trace[waiter][0], now=0)
        again = sserve.Skip(sorted(skip), json.loads(json.dumps(skip.holds)))
        self.assertEqual(sserve._readmit_held(p, again, now=1), [])
        tick = {}
        tally = sserve._held_back(p, again, [], out=tick, cures=True)
        self.assertEqual(tick["tally"]["held on blocked dep"], 1)
        self.assertEqual(tick["tally"]["held this run"], 1)
        self.assertIn(f"{waiter} waits on {dep}", tally)
        self.assertIn("[hand: resolve the blocked dependency", tally)

    def test_held_dep_a_task_whose_dependency_was_dropped_is_not_held(self):
        p = c.find_project(self.repo)
        dep = self.task("Dep")
        waiter = self.task("Waits", depends_on=[dep])
        self.fm("task", "drop", dep, "--reason", "not needed")
        self.assertNotIn("deps open", sserve._held_back(p, set(), []), "a dropped dependency holds nothing")
        self.assertEqual(sserve._next_runnable(p, set(), set()).id, waiter)

    def test_a_held_back_tally_counts_each_hold_by_its_reason(self):
        p = c.find_project(self.repo)
        busy, refused, unfinished, plain = self.task("Busy"), self.task("Refused"), self.task("Unfinished"), self.task("Plain")
        skip = sserve.Skip()
        sserve._hold_out(p, skip, busy, "busy start", now=0)
        sserve._hold_out(p, skip, refused, "lane start refused", now=0)
        sserve._hold_unfinished(p, skip, unfinished, now=0)
        skip.add(plain)
        tally = sserve._held_back(p, skip, [])
        for part in ("1 held: busy start", "1 held: lane start refused", "1 held: unfinished session", "1 held this run"):
            self.assertIn(part, tally)

    def test_pool_preserves_hold_reasons_when_combining_its_exclusions(self):
        import contextlib
        import io
        from types import SimpleNamespace
        p = c.find_project(self.repo)
        busy, refused, explicit = self.task("Busy"), self.task("Refused"), self.task("Explicit")
        skip = sserve.Skip([explicit])
        sserve._hold_out(p, skip, busy, sserve.HOLD_BUSY)
        sserve._hold_out(p, skip, refused, sserve.HOLD_BLOCKED)
        log = os.path.join(self.tmp, "run.log")
        args = SimpleNamespace(timeout=1, _handoff=None)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            sserve._run_pool(p, args, {}, log, skip, set(), False, 2, 2)
        row = json.loads(read_text(sserve._metric_path(log)).splitlines()[0])
        state = json.loads(read_text(os.path.join(p.dir, sserve.RUN_STATE)))
        self.assertGreater(state["slots"], 0)
        self.assertEqual(state["free"], row["free"])
        self.assertLessEqual(state["free"], state["slots"])
        self.assertEqual(state["skipped"], sorted([busy, refused, explicit]))
        self.assertEqual(row["held"], {"held: busy start": 1, "held: blocked": 1, "held this run": 1})
        self.assertIn("1 held: blocked [hand:", output.getvalue())

    def test_pool_names_the_unlanded_dependency_instead_of_an_explicit_skip(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        p = c.find_project(self.repo)
        base = self.task("Kept")
        self.task("Waiting", depends_on=[base])
        explicit = self.task("Skipped", depends_on=[base])
        skip = sserve.Skip([base, explicit])
        log = os.path.join(self.tmp, "run.log")
        args = SimpleNamespace(timeout=1, _handoff=None, _unlanded=[base])
        # A child can create __pycache__ in a cold checkout. A real refresh would replace unittest itself.
        with (mock.patch.object(c, "code_changed", return_value=True),
              mock.patch.object(sserve, "_exec_ready", return_value=True),
              mock.patch.object(sserve, "_exec_self", side_effect=AssertionError("pool tried to restart its test runner")),
              mock.patch.object(sserve, "_still_unlanded", return_value={base}),
              contextlib.redirect_stdout(io.StringIO()) as output):
            sserve._run_pool(p, args, {}, log, skip, set(), False, 2, 2)
        row = json.loads(read_text(sserve._metric_path(log)).splitlines()[0])
        self.assertEqual(row["held"], {"waits on a kept lane": 1, "held this run": 2})
        self.assertEqual(row["runnable"], 0)
        self.assertIn(f"waits on a kept lane (most on {base})", output.getvalue())

    def test_a_kept_lane_that_lands_between_passes_releases_its_dependent_on_the_next_pass(self):  # T-8038
        # No mock of _still_unlanded: pass 1 keeps the dependent behind the kept lane; the lane lands; cmd_run carries
        # the set to the next pass (args._unlanded), which the real check prunes, so the dependent is no longer held.
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        p = c.find_project(self.repo)
        base = self.task("Kept")
        self.task("Waiting", depends_on=[base])
        lane = os.path.join(self.tmp, "kept-lane")
        b = c.find_brief(p, base)
        b.meta.update(run_kept=lane, lane=lane)
        c.save_brief(p, b)
        args = SimpleNamespace(timeout=1, _handoff=None, _unlanded=[base])
        log = os.path.join(self.tmp, "run.log")
        patches = (mock.patch.object(c, "code_changed", return_value=True),
                   mock.patch.object(sserve, "_exec_ready", return_value=True),
                   mock.patch.object(sserve, "_exec_self", side_effect=AssertionError("pool tried to restart its test runner")))
        with contextlib.ExitStack() as st:
            for pt in patches:
                st.enter_context(pt)
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            sserve._run_pool(p, args, {}, log, sserve.Skip(), set(), False, 2, 2)
        first = json.loads(read_text(sserve._metric_path(log)).splitlines()[-1])
        self.assertEqual(first["held"].get("waits on a kept lane"), 1)
        self.assertEqual(args._unlanded, {base}, "the kept lane is carried to the next pass")
        b = c.find_brief(p, base)
        b.meta.pop("run_kept", None)
        b.meta.pop("lane", None)  # the land took it: no lane is left to wait for
        c.save_brief(p, b)
        args._unlanded = set(args._unlanded)
        with contextlib.ExitStack() as st:
            for pt in patches:
                st.enter_context(pt)
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            sserve._run_pool(p, args, {}, log, sserve.Skip(), set(), False, 2, 2)
        second = json.loads(read_text(sserve._metric_path(log)).splitlines()[-1])
        self.assertNotIn("waits on a kept lane", second["held"])
        self.assertEqual(args._unlanded, set())

    def test_a_new_run_keeps_the_wait_of_a_plan_another_run_saw_refused(self):  # T-10265
        import contextlib
        import io
        from types import SimpleNamespace
        p = c.find_project(self.repo)
        tid = self.task("Refused a minute ago")
        b = c.find_brief(p, tid)
        b.meta.pop("scope", None)
        c.save_brief(p, b)
        self.assertEqual(sserve._log_refusal(p, tid, "wrote no plan file", sserve._fill_input(c.find_brief(p, tid))), 1)

        def run(only=None):
            asked, skip = [], sserve.Skip()
            skip.only = only
            with contextlib.ExitStack() as st:
                st.enter_context(mock.patch.dict(sserve._PLAN_GAPS, {}, clear=True))  # a process of its own
                st.enter_context(mock.patch.object(sserve, "plan_heads", side_effect=lambda p, group, **kw: asked.extend(
                    x.id for x in group) or {x.id: f"{x.id}: no scope" for x in group}))
                st.enter_context(contextlib.redirect_stdout(io.StringIO()))
                sserve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, os.path.join(self.tmp, "run.log"), skip, set(), False, 2, 2)
            return asked, skip.holds
        asked, holds = run()
        self.assertEqual((asked, sserve._hold_reason(holds[tid])), ([], sserve.HOLD_PLAN_GAP), "no second paid call within the wait")
        self.assertEqual(run(only=tid)[0], [tid], "a run asked for this task tries it")
        b = c.find_brief(p, tid)
        b.meta["fill_failed_at"] = int(time.time() - sserve.PLAN_RETRY - 1)
        c.save_brief(p, b)
        self.assertEqual(run()[0], [tid], "planned again once the wait is over")

    def test_a_budget_refusal_in_the_pool_holds_on_a_clock_it_lifts_from(self):  # T-6504: a budget that frees with time
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        p = c.find_project(self.repo)
        tid = self.task("Pool budgeted")
        args = SimpleNamespace(timeout=1, _handoff=None, _unlanded=set(), permission_mode=None, sandbox=False,
                               no_sandbox=False, unattended=True, max_usd=None, stall_usd=None)
        skip = sserve.Skip()
        out = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(sserve, "_spend_hold", return_value="project budget reached"))
            st.enter_context(mock.patch.object(sserve, "_launch_lane_session", side_effect=AssertionError("refused budget spawned")))
            st.enter_context(contextlib.redirect_stdout(out))
            sserve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), skip, set(), False, 2, 2)
        self.assertNotEqual(sserve._hold_reason(skip.holds[tid]), "blocked", out.getvalue())
        held_at = skip.holds[tid][0]
        self.assertEqual(sserve._readmit_held(p, skip, now=held_at + sserve.BUSY_RECHECK_S - 1), [], "not due yet")
        self.assertEqual(sserve._readmit_held(p, skip, now=held_at + sserve.BUSY_RECHECK_S + 1), [tid],
                         "a budget that frees with time frees the task in this run")

    def test_a_serial_budget_refusal_holds_its_task_and_ends_the_run_without_an_error(self):  # T-6504
        import contextlib
        import io
        from sampo import lanes
        from unittest import mock
        tid = self.task("Serial budgeted")
        p = c.find_project(self.repo)
        err = io.StringIO()
        with contextlib.chdir(self.repo), contextlib.redirect_stderr(err), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(lanes, "queue_pressure", return_value=""), \
                mock.patch.object(sserve, "_spend_hold", return_value="project budget reached"), \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("refused budget spawned")):
            code = scli.main(["run", "--task", tid, "--parallel", "1", "--max", "1"])
        self.assertEqual(code, 0, err.getvalue())
        self.assertNotIn("refused", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())
        self.assertEqual(c.find_brief(p, tid).status, "planned")

    def test_held_cure_inventory_every_reason_the_tally_can_give_has_a_declared_cure(self):  # T-10243 (K-590DCF)
        import ast
        import inspect
        fns = {fn.__name__: ast.parse(inspect.getsource(fn)) for fn in (sserve._batch, sserve._held_back)}

        def strs(node):  # the values of a conditional chain, never the strings its conditions compare
            if isinstance(node, ast.IfExp):
                return strs(node.body) | strs(node.orelse)
            return {node.value} if isinstance(node, ast.Constant) and isinstance(node.value, str) else set()
        found = set()
        for n in ast.walk(fns["_batch"]):  # note(b, "<reason>") and the `why = (...)` chain that feeds note
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "note" and len(n.args) > 1 \
                    and isinstance(n.args[1], ast.Constant):
                found.add(n.args[1].value)
            if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "why" for t in n.targets):
                found |= strs(n.value)
        for n in ast.walk(fns["_held_back"]):  # the `why = (...)` chain and the blocked-dependency reason
            if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "why" for t in n.targets):
                found |= {s for s in strs(n.value) if s}
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Tuple) and isinstance(n.targets[0], ast.Tuple) \
                    and [getattr(t, "id", "") for t in n.targets[0].elts] == ["why", "name"]:
                found |= strs(n.value.elts[0])
        found |= {"held this run", "held: no batch", "held: run window"}
        found |= {f"held: {v}" for k, v in vars(sserve).items() if k.startswith("HOLD_") and isinstance(v, str)}
        self.assertGreater(len(found), 20, found)
        self.assertEqual(sorted(found - set(sserve.HOLD_CURES)), [], "a reason with no declared cure: add it to HOLD_CURES")
        for why, (kind, text) in sserve.HOLD_CURES.items():
            self.assertIn(kind, ("auto", "hand"), why)
            self.assertTrue(text.strip(), why)

    def test_held_cure_label_each_reason_says_what_clears_it_and_the_default_tally_is_unchanged(self):  # T-10243
        p = c.find_project(self.repo)
        skip = sserve.Skip()
        skip.add(self.task("Plain"))
        plain = sserve._held_back(p, skip, [])
        self.assertIn("1 held this run", plain)
        self.assertNotIn("[auto:", plain)
        self.assertIn("1 held this run [hand: " + sserve.HOLD_CURES["held this run"][1] + "]",
                      sserve._held_back(p, skip, [], cures=True))
        self.assertEqual(sserve.hold_cure("held: blocked")[0], "hand")
        self.assertIn("trunk", sserve.hold_cure("held: unfinished session")[1])
        self.assertEqual(sserve.hold_cure("a reason nobody declared")[0], "hand", "an undeclared reason is never called automated")

    def test_held_cure_status_uses_the_last_tally_and_keeps_the_status_bar_short(self):
        self.task("Queued")
        p = c.find_project(self.repo)
        path = os.path.join(c.state_dir(), "logs", f"run-{p.slug}.jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            print(json.dumps({"t": "2026-12-04T10:00:00Z", "held": {"deps open": 3, "held: blocked": 1,
                             "raw log text": 2, "plan gap": -1, "big tier": True}}), file=f)
            print(json.dumps({"t": "2026-12-04T10:01:00Z", "held": {}}), file=f)
            print("[" * 2000 + "]" * 2000, file=f)
            f.write("{torn")
        queue = self.fm("status").stdout.split("## Queue", 1)[1].split("## Inbox", 1)[0]
        self.assertIn("2026-12-04T10:00:00Z", queue)
        self.assertIn("3 deps open [auto: ", queue)
        self.assertIn("1 held: blocked [hand: ", queue)
        self.assertNotIn("raw log text", queue)
        self.assertEqual(len(self.fm("state", "--line").stdout.splitlines()), 1)
        got = self.fm_json("state")["queue_holds"]
        self.assertEqual([(r["reason"], r["count"]) for r in got["items"]],
                         [("deps open", 3), ("other", 2), ("held: blocked", 1)])

    def test_a_plan_gap_hold_is_not_lifted_by_the_readmit_rule(self):
        p = c.find_project(self.repo)
        tid = self.task("Gap")
        skip = sserve.Skip()
        sserve._hold_out(p, skip, tid, "plan gap", now=0)
        self.assertEqual(sserve._readmit_held(p, skip, now=10 ** 9, pool_briefs=c.load_briefs(p)), [],
                         "in the pool a plan gap waits PLAN_RETRY in the gapped map")
        self.assertIn(tid, skip)
        self.assertEqual(sserve._readmit_held(p, skip, now=sserve.PLAN_RETRY - 1), [])
        self.assertEqual(sserve._readmit_held(p, skip, now=sserve.PLAN_RETRY), [tid], "the serial loop has no such map")

    def test_a_hold_reason_survives_a_handoff_and_still_lifts_after_it(self):
        p = c.find_project(self.repo)
        tid = self.task("Handed")
        skip = sserve.Skip()
        sserve._hold_out(p, skip, tid, "busy start", now=5.0)
        again = sserve.Skip(sorted(skip), json.loads(json.dumps(skip.holds)))  # the handoff file is JSON
        self.assertEqual(again.holds[tid][3], "busy start")
        self.assertEqual(sserve._readmit_held(p, again, now=5.0 + sserve.BUSY_RECHECK_S + 1), [tid])


class _LaneStartCase(ServeCase):
    """T-7244: the runner's own lane start, run in the lane before the session."""

    def lane(self, tid):
        return json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]

    def environ(self):
        return mock.patch.dict(os.environ, dict(self.env(), FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1"))


class StartInLane(_LaneStartCase):
    def test_a_start_that_runs_is_recorded_and_its_words_kept_for_the_first_call(self):
        from sampo import hooks
        tid = json.loads(self.fm("task", "new", "Go", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step",
                                 "fix it", "--scope", "g.py", "--json").stdout)["id"]
        path = self.lane(tid)
        p = c.find_project(self.repo)
        with self.environ():
            self.assertEqual(sserve._start_in_lane(p, tid, path), ("", ""))
        self.assertTrue(c.find_brief(p, tid).meta.get("lane_started"))
        self.assertIn(f"Sampo started your lane for {tid}", hooks._start_words(p, path))

    def test_a_gate_refusal_comes_back_as_refused_with_its_reason(self):
        from helpers import valid_m_plan
        interpretation, plan = valid_m_plan()
        tid = json.loads(self.fm("task", "new", "Plan", "--type", "FEATURE", "--tier", "M", "--interpretation",
                                 interpretation, "--approach", plan, "--ac", "works :: true", "--step", "work in x.py",
                                 "--scope", "x.py", "--json").stdout)["id"]
        path = self.lane(tid)
        self.fm("task", "set", tid, "--section", "Approach (options → choice → why)", "--text", "pending")
        p = c.find_project(self.repo)
        with self.environ():
            kind, why = sserve._start_in_lane(p, tid, path)
        self.assertEqual(kind, "refused", why)
        self.assertIn("Approach", why)
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("start_refused"))
        self.assertFalse(b.meta.get("lane_started"))

    def test_RefusedRecordedWhenLockBusy_a_refusal_is_recorded_after_a_busy_lock(self):  # T-7096: not read as empty
        from sampo import lanes as slanes
        tid = json.loads(self.fm("task", "new", "Busy", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step",
                                 "fix it", "--scope", "busy.py", "--json").stdout)["id"]
        p = c.find_project(self.repo)
        p = types.SimpleNamespace(**{k: getattr(p, k) for k in ("slug", "root", "dir")}, lane=self.repo)  # a lane's view
        real, calls = scli.mutate, []

        def busy_first(*a, **k):  # the project lock is held by another process for the first attempt only
            calls.append(1)
            if len(calls) == 1:
                raise c.LockTimeout("busy")
            return real(*a, **k)

        with mock.patch.object(scli, "mutate", side_effect=busy_first):
            slanes._record_refused(p, types.SimpleNamespace(id=tid), "the lane is behind its brief's base")
        self.assertGreater(len(calls), 1, "a busy lock is retried, not given up on")
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).meta.get("start_refused"),
                         "the lane is behind its brief's base")

    def test_a_refused_start_whose_record_never_landed_is_refused_not_busy(self):  # T-7331: the marker on stderr says so
        refuse = os.path.join(self.tmp, "refuse.py")
        with open(refuse, "w") as f:
            f.write("import sys\nsys.stderr.write('sampo: lane start refused (its record was not written): nothing was focused\\n')\n"
                    "sys.exit(1)\n")
        p = c.find_project(self.repo)
        with self.environ(), mock.patch.object(sserve, "FM_BIN", refuse):
            kind, why = sserve._start_in_lane(p, "T-0001", self.repo)
        self.assertEqual((kind, why), ("refused", "nothing was focused"))

    def test_a_start_that_hangs_is_busy_and_killed(self):
        hang = os.path.join(self.tmp, "hang.py")
        with open(hang, "w") as f:
            f.write("import time\ntime.sleep(30)\n")
        p = c.find_project(self.repo)
        t0 = time.monotonic()
        with self.environ(), mock.patch.object(sserve, "FM_BIN", hang), \
                mock.patch.object(sserve, "LANE_START_RUN_S", 0.5):
            kind, why = sserve._start_in_lane(p, "T-0001", self.repo)
        self.assertEqual(kind, "busy")
        self.assertIn("did not finish", why)
        self.assertLess(time.monotonic() - t0, 10)


class DetachedLeadIds(_LaneStartCase):  # T-11858: a lane start a session's shell started never takes leases as that session
    def test_a_lane_start_names_its_own_holder_not_the_session_whose_shell_started_it(self):
        from sampo import bus
        tid = json.loads(self.fm("task", "new", "Go", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step",
                                 "fix it", "--scope", "g.py", "--json").stdout)["id"]
        path = self.lane(tid)
        p = c.find_project(self.repo)
        with self.environ(), mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "lead-sid",
                                                          "FOREMAN_SESSION_ID": "lead-sid"}):
            self.assertEqual(sserve._start_in_lane(p, tid, path), ("", ""))
        holders = {v["session"] for v in bus._leases().values()}
        self.assertNotIn("lead-sid", holders, holders)
        self.assertIn(f"lane-{tid}", holders, holders)

    def test_the_land_a_session_starts_gets_no_lead_session_ids(self):
        from sampo import train
        p = c.find_project(self.repo)
        with self.environ(), mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "lead-sid",
                                                          "FOREMAN_SESSION_ID": "lead-sid",
                                                          "FOREMAN_NO_BACKGROUND": ""}), \
                mock.patch.object(train, "landing", return_value=False), \
                mock.patch.object(train.subprocess, "Popen") as popen, \
                mock.patch.object(train.c, "reap_later", side_effect=lambda proc: proc):
            train.spawn_land(p, self.repo, approved=False)
        env = popen.call_args.kwargs["env"]
        self.assertNotIn("CLAUDE_CODE_SESSION_ID", env)
        self.assertNotIn("FOREMAN_SESSION_ID", env)

    def test_a_runner_worker_gets_an_id_of_its_own_and_no_lead_ids(self):
        from types import SimpleNamespace
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "lead-sid", "FOREMAN_SESSION_ID": "lead-sid"}):
            env = sserve._session_env(SimpleNamespace(id="T-0001"), SimpleNamespace(runner="w1"), None)
        self.assertRegex(env["FOREMAN_SESSION_ID"], r"^run-[0-9a-f]{32}$", "the fm code worker names a run id of its own")
        self.assertNotIn("CLAUDE_CODE_SESSION_ID", env)
        self.assertEqual(env["FOREMAN_DRIVE_TASK"], "T-0001")

    def test_a_claude_worker_keeps_every_call_in_the_foreground_background_tasks_off(self):  # T-12436
        # a claude -p worker that ends its turn on a background job exits with the task unfinished (74 a day)
        from types import SimpleNamespace
        env = sserve._session_env(SimpleNamespace(id="T-0001"), SimpleNamespace(runner=None), "sid-1")
        self.assertEqual(env.get("CLAUDE_CODE_DISABLE_BACKGROUND_TASKS"), "1")
        self.assertEqual(env.get("CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES"), "1", "T-10925: no summary request per agent")


class DetachedRunIds(RunCase):  # T-11858: a session the runner starts does not inherit the lead's session ids
    def test_a_session_the_runner_starts_names_its_own_session_not_the_shell_that_started_the_run(self):
        tid = self.task("one")
        seen = os.path.join(self.tmp, "session-env.txt")
        leases = os.path.join(self.tmp, "leases.txt")
        fm = f"{sys.executable} {FM}"
        # the stub session takes a lease the way a real one does (sampo lease take) and records the holders it sees
        self.stub("claude", f'echo "${{CLAUDE_CODE_SESSION_ID-unset}}|$FOREMAN_SESSION_ID" > {seen}\n'
                  f'{fm} lease take probe.txt >/dev/null\n{fm} lease list --json > {leases}\n' + self.finisher)
        self.fm("run", env=self.env(CLAUDE_CODE_SESSION_ID="lead-sid", FOREMAN_SESSION_ID="lead-sid"))
        claude_id, own = read_text(seen).strip().split("|")
        self.assertEqual(claude_id, "unset")  # claude sets its own id; the lead's never reaches the worker
        self.assertRegex(own, r"^[0-9a-f-]{36}$", "the worker's shell names the session the run gave it")
        held = read_text(leases)
        self.assertIn("probe.txt", held, "the stub's lease was taken")
        self.assertNotIn("lead-sid", held, "the lease the worker took names the worker's session, not the lead's")
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "done")


def _patch_core_git(**options):
    # Bind the lane readers before mocking core._git. Their partials would otherwise
    # keep this test's timeout, missing paths or call counter after the patch exits.
    from sampo import lanes  # noqa: F401
    return mock.patch.object(c, "_git", **options)


class LaneFiles(ForemanTestCase):
    """T-7048: the pool's view of lanes waiting to land: real repo, real lanes, real git."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        sserve.LANE_FILES.clear()

    def task(self, title, scope):
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--scope", scope, "--ac", "ok :: true",
                "--step", "a")

    def lane_with(self, tid, name):
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, name), "w") as f:
            f.write("A = 1\n")
        subprocess.run(["git", "-C", path, "add", name], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {tid}"], check=True)
        return path

    def big(self, name="big.dat", size=None):
        with open(os.path.join(self.repo, name), "wb") as f:
            f.write(b"x" * (size or sserve.SHARE_BYTES))


class UnlandedOverlap(LaneFiles):
    """T-7048: a queued task whose files a returned lane still waiting to land changes is not picked by the pool; a
    disjoint one is. The lane's files are what its commits change (not the brief's scope), and the tally says so."""

    def test_a_queued_task_on_a_waiting_lanes_files_is_not_picked_until_it_lands(self):
        self.task("lane", "z.txt")  # its brief names z.txt, its commit changes a.py: the commit is what counts
        self.task("clash", "a.py")
        self.task("clear", "b.py")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        ids = lambda bs: [b.id for b in bs]
        skip = {"T-0001"}  # the lane's own task is no candidate
        self.assertEqual(ids(sserve._batch(p, c.find_brief(p, "T-0002"), skip, 3, [])), ["T-0003"],
                         "the clashing head waits for the lane; the disjoint task starts")
        self.assertEqual(ids(sserve._batch(p, c.find_brief(p, "T-0002"), skip, 3, [], landing=False)),
                         ["T-0002", "T-0003"],
                         "a skip check asks only whether a lane can ever take the task: the wait is not a skip")
        held = sserve._held_back(p, skip, [])
        self.assertIn("1 waits on an unlanded lane's files", held)
        self.assertIn("1 free", held)
        merging = [c.find_brief(p, "T-0001")]  # a lane the pool is merging is in its running list, still unlanded
        self.assertEqual(ids(sserve._batch(p, c.find_brief(p, "T-0002"), skip, 3, merging)), ["T-0003"],
                         "a lane waiting to merge holds its own files, not only its brief's scope")

class StackedRunnerStart(LaneFiles):
    """T-9350: a dependent whose dependency finished on an unlanded lane starts on that lane's tip (lanes.stack_base),
    so the pool picks it; one whose dependency still builds waits, and the tally names it as building, not as stacked."""

    def dependency(self, returned=True):
        self.task("dep", "z.txt")  # T-0001: its brief names z.txt, its commit changes a.py
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        if returned:  # the builder's return, as its SubagentStop marks it (T-3145)
            b.meta["builder_returned"] = c.now()
        else:  # no return yet and its builder alive: the lane is still building (a dead one is unreported)
            from sampo import bus
            b.meta["builder_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        c.save_brief(p, b)
        self.task("dependent", "b.py")  # T-0002: scope disjoint from the dependency's lane
        self.fm("task", "set", "T-0002", "depends_on=T-0001")
        return c.find_project(self.repo)

    def test_a_dependent_whose_dependency_finished_on_an_unlanded_lane_is_picked(self):
        p = self.dependency(returned=True)
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [])]
        self.assertEqual(got, ["T-0002"], "the dependency's finished lane reaches one tip: the dependent starts on it")

    def test_held_dep_pool_rechecks_stack_coverage_after_the_uncovered_dependency_closes(self):
        p = self.dependency(returned=True)
        self.task("other prerequisite", "c.py")
        b = c.find_brief(p, "T-0002")
        b.meta["depends_on"] = ["T-0001", "T-0003"]
        c.save_brief(p, b)
        trace, skip = {}, sserve.Skip(["T-0001"])
        self.assertEqual(sserve._batch(p, b, skip, 1, trace=trace), [])
        self.assertEqual(trace[b.id], (sserve.HOLD_OPEN_DEP, "T-0003"))
        sserve._hold_out(p, skip, b.id, trace[b.id][0], now=0)
        self.assertEqual(sserve._readmit_held(p, skip, now=1, pool_briefs=c.load_briefs(p)), [])
        self.fm("task", "drop", "T-0003", "--reason", "not needed")
        self.assertEqual(sserve._readmit_held(p, skip, now=2), [], "main cannot use a stack tip")
        self.assertEqual(sserve._readmit_held(p, skip, now=2, pool_briefs=c.load_briefs(p)), [b.id])
        picked = sserve._batch(p, c.find_brief(p, b.id), skip, 1, running=[])
        self.assertEqual([item.id for item in picked], [b.id])

    def test_held_dep_pool_does_not_readmit_while_a_prerequisite_still_builds(self):
        p = self.dependency(returned=False)
        skip = sserve.Skip()
        sserve._hold_out(p, skip, "T-0002", sserve.HOLD_OPEN_DEP, now=0)
        self.assertEqual(sserve._readmit_held(p, skip, now=1, pool_briefs=c.load_briefs(p)), [])
        self.assertIn("T-0002", skip)

    def test_serial_skip_names_only_the_dependency_not_covered_by_the_finished_lane(self):
        p = self.dependency(returned=True)
        self.task("other prerequisite", "c.py")
        b = c.find_brief(p, "T-0002")
        b.meta["depends_on"] = ["T-0001", "T-0003"]
        c.save_brief(p, b)
        trace = {}
        self.assertEqual(sserve._batch(p, b, set(), 1, trace=trace), [])
        self.assertEqual(trace[b.id], (sserve.HOLD_OPEN_DEP, "T-0003"))

    def test_a_dependent_whose_dependency_still_builds_waits_and_is_named_building(self):
        p = self.dependency(returned=False)
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [])]
        self.assertEqual(got, [], "no return yet: nothing to build on, so the dependent waits")
        held = sserve._held_back(p, {"T-0001"}, [])
        self.assertIn("still building", held)
        self.assertNotIn("stacked", held)


class UnlandedShare(LaneFiles):
    """T-8029: a kept lane that lands leaves the pool's unlanded set, so its dependents are no longer held; a big single
    file is shared by up to its SHARE_TIERS cap of lanes at once (T-9348: 8 from 64 KB, 16 from SHARE_BYTES), while a
    small file, a folder or a glob scope, and an unknown footprint, still conflict."""

    def test_an_unlanded_lane_leaves_the_set_once_it_lands_or_its_brief_is_gone(self):
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001", "T-0009"}), {"T-0001"},
                         "a kept lane still waits to land; a brief that is missing is no lane to wait for")
        branch = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--ff-only", branch], check=True)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}), set(),
                         "once the land takes the lane, its dependents are released: nothing waits on it any more")

    def test_a_kept_lane_that_turns_dirty_or_is_resumed_still_waits_for_its_land(self):
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        with open(os.path.join(path, "dirty.txt"), "w") as f:  # a merge conflict or a resumed builder's edits
            f.write("uncommitted\n")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}), {"T-0001"},
                         "its commits have not landed: a dirty or held lane is not released, its dependents stay held")

    def test_a_lane_with_uncommitted_work_and_no_commits_ahead_still_waits(self):
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        branch = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--ff-only", branch], check=True)
        with open(os.path.join(path, "unsaved.txt"), "w") as f:  # a builder wrote files and never committed them
            f.write("uncommitted\n")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}), {"T-0001"},
                         "no commits ahead of main, but dirty: the work has not landed, its dependents stay held")

    def test_a_lane_git_cannot_read_still_waits(self):
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        os.remove(os.path.join(path, ".git"))
        with open(os.path.join(path, ".git"), "w") as f:  # a .git file pointing at a removed gitdir
            f.write("gitdir: /nonexistent/gitdir\n")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}), {"T-0001"},
                         "git exits 128 with no output: fail closed, the lane still waits")

    def test_a_lane_dir_that_is_not_its_own_worktree_still_waits(self):  # a leftover dir inside the main repo
        leftover = os.path.join(self.repo, "leftover-lane")  # git -C here would walk up to the main repo's HEAD
        os.makedirs(leftover)
        self.assertTrue(sserve._lane_commits_ahead(c.find_project(self.repo), leftover),
                        "no .git of its own: the lane's commits are unknown, so it fails closed and still waits")

    def test_a_lane_whose_builder_deleted_its_dir_after_committing_still_waits(self):  # T-11439: the branch is kept
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        shutil.rmtree(path)  # the worktree stays registered with the commit it made: not landed
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}), {"T-0001"},
                         "the dir is gone but its commits are not in main's HEAD: its dependents stay held")

    def test_a_landed_lane_whose_dir_is_deleted_releases_its_dependents(self):  # T-11439: no hold forever
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        branch = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--ff-only", branch], check=True)
        shutil.rmtree(path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}), set(),
                         "the land took the commits and the dir is gone: nothing to wait for, the dependents go")

    def test_a_clean_lane_held_by_a_live_worker_or_pilot_still_waits(self):
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        branch = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--ff-only", branch], check=True)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}, held={path}), {"T-0001"},
                         "a worker live in its lane has written nothing yet: clean and at main's HEAD, still held")

    def test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits(self):  # T-8225: 16 holders
        self.big()
        for n in range(1, 17):  # T-0001..T-0016 are the holders, each a lane on big.dat
            self.task(f"lane {n}", "z.txt")
        self.task("first", "big.dat")  # T-0017
        self.task("second", "big.dat")  # T-0018
        p = c.find_project(self.repo)
        ids = lambda bs: [b.id for b in bs]
        skip = set()
        for holders in range(1, 17):
            tid = f"T-{holders:04d}"
            self.lane_with(tid, "big.dat")
            skip.add(tid)
            got = ids(sserve._batch(p, c.find_brief(p, "T-0017"), skip, 3, []))
            if holders in (5, 15):
                self.assertIn("T-0017", got,
                              f"{holders} unlanded lanes hold the file: the next one may still share it (16 is the limit)")
            if holders == 16:
                self.assertNotIn("T-0017", got,
                                 "16 holders fill SHARE_LANES: the seventeenth task on the file waits for one to land")

    def test_a_small_file_is_not_shared_a_second_task_on_it_waits(self):
        self.big("small.txt", 1024)
        self.task("lane", "z.txt")
        self.task("head", "small.txt")
        self.lane_with("T-0001", "small.txt")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, []), [],
                         "only a file of the smallest SHARE_TIERS size (64 KB) or more is shared; a small one still holds "
                         "the task")

    def test_an_unknown_footprint_and_a_glob_scope_still_hold_a_big_file_unshared(self):
        self.big()
        self.task("lane", "z.txt")
        self.task("head", "big.dat")
        self.task("glob", "*.dat")
        self.lane_with("T-0001", "big.dat")
        p = c.find_project(self.repo)
        real = c._git

        def unreadable(root, *args, **kw):
            if "--name-only" in args:
                return None
            return real(root, *args, **kw)
        with _patch_core_git(side_effect=unreadable):
            unknown = sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [])
        self.assertEqual(unknown, [], "an unknown footprint is every file: fail closed")
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, "T-0003"), {"T-0001"}, 3, [])], ["T-0002"],
                         "a glob scope names no one file: it waits for the lane as before; the big-file task shares it")

    def test_a_share_tally_names_the_held_tasks_the_picks_would_refuse(self):
        self.big()
        for n in range(1, sserve.SHARE_LANES + 1):
            self.task(f"lane {n}", "z.txt")
        self.task("first", "big.dat")
        self.task("second", "big.dat")
        for n in range(1, sserve.SHARE_LANES + 1):
            self.lane_with(f"T-{n:04d}", "big.dat")
        p = c.find_project(self.repo)
        skip = {f"T-{n:04d}" for n in range(1, sserve.SHARE_LANES + 1)}
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0005"), skip, 3, []), [],
                         "SHARE_LANES holders: the pick refuses both tasks on the file")
        self.assertIn("2 waits on an unlanded lane's files", sserve._held_back(p, skip, []),
                      "and the tally says the same, under the same reason")

    def head_on(self, title, *scope):
        args = [a for s in scope for a in ("--scope", s)]
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", *args, "--ac", "ok :: true", "--step", "a")

    def test_a_task_sharing_only_a_big_file_with_a_passed_task_still_batches(self):  # T-8057
        self.big()
        self.task("running", "a.py")
        self.head_on("head", "a.py", "big.dat")
        self.task("sharer", "big.dat")
        self.task("small", "a.py")
        p = c.find_project(self.repo)
        running = [c.find_brief(p, "T-0001")]
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, running)],
                         ["T-0003"], "the head waits behind a.py; a big file it names is shared, so the sharer runs and "
                         "the task on the small file still waits behind the head")

    def test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches(self):  # T-9252
        self.big()
        self.task("running", "a.py")
        for n in range(2 * sserve.SHARE_LANES):  # however many passed tasks name it: each runs one at a time on a.py
            self.head_on(f"head {n}", "a.py", "big.dat")
        self.task("sharer", "big.dat")  # T-0002 + 2 * SHARE_LANES heads come first
        p = c.find_project(self.repo)
        sharer = f"T-{2 * sserve.SHARE_LANES + 2:04d}"
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3,
                                                     [c.find_brief(p, "T-0001")])], [sharer],
                         "passed tasks on one exclusive file never fill the big file's share: the sharer runs")

    def test_a_passed_glob_scope_still_holds_a_big_file(self):  # T-9252
        self.big()
        self.task("running", "a.py")
        self.head_on("head", "a.py", "*.dat")  # T-0002: passed for a.py, and its glob takes big.dat
        self.task("sharer", "big.dat")  # T-0003
        p = c.find_project(self.repo)
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [c.find_brief(p, "T-0001")]), [],
                         "a passed glob names big.dat: a later task on it waits behind the glob")

    def test_a_passed_folder_scope_still_holds_a_big_file_under_it(self):  # T-9252
        os.makedirs(os.path.join(self.repo, "d"))
        self.big("d/big.dat")
        self.task("running", "a.py")
        self.head_on("head", "a.py", "d")  # T-0002: passed for a.py, and its folder holds d/big.dat
        self.task("sharer", "d/big.dat")  # T-0003
        p = c.find_project(self.repo)
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [c.find_brief(p, "T-0001")]), [],
                         "a passed folder holds the big file under it: a later task on it waits behind the folder")

    def live_shape(self, first):  # T-9252: the live queue, `first` tasks on one small file the running lane holds
        self.big("big1.dat")
        self.big("big2.dat")
        self.task("running", "s.py")
        for n in range(first):  # T-0002..: the small file plus the two big files
            self.head_on(f"small {n}", "s.py", "big1.dat", "big2.dat")
        for n in range(10):  # the two big files each plus its own small file
            self.head_on(f"second {n}", "big1.dat", "big2.dat", f"own{n}.py")
        p = c.find_project(self.repo)
        second = [f"T-{first + 2 + n:04d}" for n in range(10)]
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 10,
                                           [c.find_brief(p, "T-0001")])]
        self.assertEqual(got, second, "a pick of 10 starts the second ten: the passed small-file tasks hold no share")

    def test_the_live_shape_a_pick_of_ten_starts_the_second_ten(self):  # T-9252
        self.live_shape(10)

    def test_the_live_shape_with_more_passed_names_than_share_lanes_still_starts_the_second_ten(self):  # T-9252
        self.live_shape(sserve.SHARE_LANES + 2)

    def test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind(self):  # T-9252
        self.task("running", "a.py")
        self.task("head", "a.py")
        self.task("waits", "a.py")
        self.task("waits too", "a.py")
        p = c.find_project(self.repo)
        held = sserve._held_back(p, {"T-0001"}, [c.find_brief(p, "T-0001")], c.find_brief(p, "T-0002"))
        self.assertIn("2 waits behind the queue's head (most on T-0002 for a.py)", held,
                      "the tally names the passed task and the file the waits are behind")


class ShareTiers(LaneFiles):  # T-9348: a big file is shared by its SHARE_TIERS cap of lanes, by size, at each boundary
    """SHARE_TIERS: a literal scope naming one regular file is shared by 8 lanes from 64 KB and by 16 from 256 KB; under
    64 KB it holds the next task at once. Each boundary size is tested on both sides, and every case first checks that the
    next task is batched with no lane holding the file (a zero-holder case): without it, a task that is never batched
    would read as a holder count of 1 and pass."""

    def holders_to_wait(self, name, size):  # how many lanes on `name` share it before the next task on it waits
        self.big(name, size)
        for n in range(1, 17):  # T-0001..T-0016 are the holders, each a lane on the file
            self.task(f"lane {n}", "z.txt")
        self.task("first", name)  # T-0017
        self.task("second", name)  # T-0018
        p = c.find_project(self.repo)
        batched = lambda skip: [b.id for b in sserve._batch(p, c.find_brief(p, "T-0017"), skip, 3, [])]
        self.assertIn("T-0017", batched(set()), f"no lane holds {name}: the next task on it is batched at zero holders")
        skip = set()
        for holders in range(1, 17):
            tid = f"T-{holders:04d}"
            self.lane_with(tid, name)
            skip.add(tid)
            if "T-0017" not in batched(skip):
                return holders
        return 0

    def test_a_63_kb_file_is_under_the_smallest_tier_and_its_first_lane_holds_the_task(self):
        self.assertEqual(self.holders_to_wait("below.dat", 63 << 10), 1,
                         "a 63 KB file is under the 64 KB tier: its first lane holds the next task on it")

    def test_a_64_kb_file_is_shared_by_8_lanes_and_the_ninth_task_on_it_waits(self):
        self.assertEqual(self.holders_to_wait("tier1.dat", 64 << 10), 8,
                         "a 64 KB file is shared by up to 8 lanes: the ninth task on it waits for one to land")

    def test_a_255_kb_file_is_still_shared_by_8_lanes(self):
        self.assertEqual(self.holders_to_wait("below256.dat", 255 << 10), 8,
                         "a 255 KB file is under the 256 KB tier: it is shared by 8 lanes, not 16")

    def test_a_256_kb_file_is_shared_by_16_lanes_and_the_seventeenth_task_on_it_waits(self):
        self.assertEqual(self.holders_to_wait("tier2.dat", 256 << 10), 16,
                         "a 256 KB file is shared by up to 16 lanes: the seventeenth task on it waits")

    def test_a_100_kb_file_is_shared_by_8_lanes(self):
        self.assertEqual(self.holders_to_wait("mid.dat", 100 << 10), 8,
                         "a 100 KB file is shared by up to 8 lanes between the tiers")

    def test_a_300_kb_file_is_still_shared_by_16_lanes(self):
        self.assertEqual(self.holders_to_wait("large.dat", 300 << 10), 16,
                         "a 300 KB file is shared by up to 16 lanes: the seventeenth task on it waits")

    def test_a_1_kb_file_still_holds_the_task_at_once(self):
        self.assertEqual(self.holders_to_wait("tiny.txt", 1 << 10), 1,
                         "a 1 KB file is under the smallest share tier: its first lane holds the next task on it")


class FootprintCache(LaneFiles):
    """T-7048: a waiting lane's files cost one git call per lane tip, kept across the pool's picks."""

    def test_the_lane_tips_files_are_read_once_and_kept_across_picks(self):
        self.task("lane", "z.txt")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        real, reads = c._git, []

        def counted(root, *args, **kw):
            if "--name-only" in args:
                reads.append(args)
            return real(root, *args, **kw)
        with _patch_core_git(side_effect=counted):
            first = sserve._unlanded(p, c.load_briefs(p))
            second = sserve._unlanded(p, c.load_briefs(p))
        self.assertEqual(first, {"T-0001": ["a.py"]})
        self.assertEqual(second, first)
        self.assertEqual(len(reads), 1, "one git call for the lane's tip, none on the next pick")

    def test_a_lane_whose_tip_git_cannot_read_blocks_every_pick_until_it_lands(self):
        self.task("lane", "z.txt")  # its brief names z.txt: that scope must not stand in for what its commits change
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        real = c._git

        def unreadable(root, *args, **kw):
            if "--name-only" in args:
                return None
            return real(root, *args, **kw)
        with _patch_core_git(side_effect=unreadable):
            unlanded = sserve._unlanded(p, c.load_briefs(p))
        self.assertEqual(unlanded, {"T-0001": None}, "an unreadable tip is unknown, not its brief's scope")
        self.assertTrue(sserve._hits(sserve._waiting(unlanded, {}, ("changelog.d", "CHANGELOG.md")), "b.py"),
                        "an unknown footprint overlaps every task: fail closed")


class ViaPilotReturn(LaneFiles):
    """T-7377: the runner's return stamps the lane's tip as the SubagentStop return does (returned_tip), and a new session
    on a lane pops the last run's return stamps first, as the local start does (lanes.py start)."""

    def test_the_runs_return_stamps_the_lanes_tip(self):
        self.task("lane", "a.py")
        path = self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        pilot = mock.Mock(_verb=lambda p, tid: {"outcome": "absent"})
        self.assertIn("kept in", sserve._via_pilot(p, "T-0001", path, pilot))
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        b = c.find_brief(p, "T-0001")
        self.assertTrue(b.meta.get("builder_returned"))
        self.assertEqual(b.meta.get("returned_tip"), head)

    def test_the_tip_is_read_before_the_project_lock_is_taken(self):
        # T-7377 review: git ran inside cli.mutate's callback, so every return held the project lock through a rev-parse
        self.task("lane", "a.py")
        path = self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        from sampo import cli
        from sampo import lanes as slanes
        order, real_mutate, real_tip = [], cli.mutate, slanes.return_tip

        def mutate(*a, **k):
            order.append("mutate")
            return real_mutate(*a, **k)

        def tip(*a, **k):
            order.append("tip")
            return real_tip(*a, **k)
        pilot = mock.Mock(_verb=lambda p, tid: {"outcome": "absent"})
        with mock.patch.object(cli, "mutate", mutate), mock.patch.object(slanes, "return_tip", tip):
            sserve._via_pilot(p, "T-0001", path, pilot)
        self.assertEqual(order[:2], ["tip", "mutate"], order)

    def test_a_new_session_clears_the_last_runs_return_stamps(self):
        self.task("lane", "a.py")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(start_refused="x", builder_returned=c.now(), returned_tip="a" * 40)
        c.save_brief(p, b)
        self.assertTrue(sserve._clear_return(p, c.find_brief(p, "T-0001")))
        b = c.find_brief(p, "T-0001")
        for k in ("start_refused", "builder_returned", "returned_tip"):
            self.assertNotIn(k, b.meta)

    def test_a_brief_with_no_stamps_costs_no_lock(self):
        self.task("lane", "a.py")
        p = c.find_project(self.repo)
        from sampo import cli
        with mock.patch.object(cli, "mutate") as mutate:
            self.assertTrue(sserve._clear_return(p, c.find_brief(p, "T-0001")))
        mutate.assert_not_called()

    def test_a_busy_lock_is_no_start_now(self):
        self.task("lane", "a.py")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta["builder_returned"] = c.now()
        from sampo import cli
        with mock.patch.object(cli, "mutate", side_effect=c.LockTimeout("busy")):
            self.assertFalse(sserve._clear_return(p, b))


class WorkerReturnStamp(RunCase):
    """T-9685: a runner worker is the lane's builder. Its process replaces the lead session's builder_proc at its start,
    its exit stamps the return (builder_returned, returned_tip), and a run's start stamps the return a kept lane's gone
    worker left, so finished_lanes lists the lane and the pilot takes it without a person."""

    def kept(self, code=0, block=False):
        """A lane an earlier run kept with its work (run_kept), briefed by a live lead session (builder_proc = this test).
        block: the worker blocks its own task after its commit (a blocked task is no pilot's to take)."""
        from sampo import bus
        tid = self.task("kept")
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, "a.txt"), "w") as f:
            f.write("A = 1\n")
        subprocess.run(["git", "-C", path, "add", "a.txt"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {tid}"], check=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="active", lane=path, run_kept=path, lane_started=c.now(),
                      builder_proc=f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}")
        c.save_brief(p, b)
        blocks = (f'{sys.executable} {FM} task block $FOREMAN_DRIVE_TASK "stub: blocked" >/dev/null\n' if block else "")
        # the worker records its pid, commits one new file in its lane, and exits with the code given (not closing the task)
        self.stub("claude", f'echo "$$" > {self.tmp}/worker.pid\n'
                  'echo work > "w$RANDOM.txt"\ngit add -A\ngit commit -qm "worker"\n' + blocks + f"exit {code}\n")
        return tid, path, p

    def head(self, path):
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    @contextlib.contextmanager
    def lock_held_elsewhere(self, p):
        """The project lock held by ANOTHER thread (a land's, a hook's): this thread's take waits, it never nests (a
        same-thread take fails at once, which proves nothing about a wait)."""
        held, release = threading.Event(), threading.Event()

        def hold():
            with c.lock(p.dir):
                held.set()
                release.wait(60)
        t = threading.Thread(target=hold, daemon=True)
        t.start()
        try:
            self.assertTrue(held.wait(10), "the other thread took the project lock")
            yield
        finally:
            release.set()
            t.join(30)

    def assert_returned(self, tid, path, p):
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("builder_returned"), "the worker's exit is its return")
        self.assertEqual(b.meta.get("returned_tip"), self.head(path), "the tip it returned with")
        self.assertIn(tid, c.finished_lanes(p, c.load_briefs(p), fresh=True), "the lane is finished, not held")
        from sampo import lanepilot  # AC1: the pilot's gate passes the returned lane too (review: the gate was not asserted)
        self.assertEqual(lanepilot.gate(p, b, c.main_worktree(p.root) or p.root), "", "the pilot may take the lane")

    def test_a_worker_that_exits_0_with_commits_stamps_its_return_and_tip(self):
        tid, path, p = self.kept(code=0)
        self.assertEqual(c.finished_lanes(p, c.load_briefs(p), fresh=True), [], "a live lead session holds the lane")
        self.run_fm("--parallel", "2", check=False)
        self.assert_returned(tid, path, p)

    def test_a_worker_that_exits_nonzero_with_commits_stamps_its_return_and_tip(self):
        tid, path, p = self.kept(code=3)
        self.run_fm("--parallel", "2", check=False)
        self.assert_returned(tid, path, p)

    def test_the_workers_start_replaces_a_builder_proc_that_names_another_session(self):
        tid, path, p = self.kept()
        self.assertEqual(c.find_brief(p, tid).meta["builder_proc"].split("|")[2], str(os.getpid()),
                         "before the run the lead session is the builder")
        self.run_fm("--parallel", "2", check=False)
        worker = read_text(os.path.join(self.tmp, "worker.pid")).strip()
        self.assertEqual(c.find_brief(p, tid).meta["builder_proc"].split("|")[2], worker,
                         "the worker's own process is the builder now")
        self.assertEqual(c.find_brief(p, tid).meta["worker_proc"].split("|")[2], worker,
                         "and it is recorded as the runner's worker, which the run start waits on")

    def test_dispatch_publishes_the_live_worker_before_releasing_the_lock(self):
        tid, path, p = self.kept()
        for resume in (False, True):
            with self.subTest(resume=resume), c.lock(p.dir):
                b = c.find_brief(p, tid)
                b.meta.pop("worker_proc", None)
                if resume:
                    b.meta["resume_why"] = "new evidence"
                c.save_brief(p, b)
                worker = types.SimpleNamespace(pid=os.getpid())
                with mock.patch.object(sserve, "_launch_session", return_value=worker), \
                        mock.patch.object(c, "save_brief", wraps=c.save_brief) as save:
                    self.assertIs(sserve._launch_lane_session(p, b, b, []), worker)
                record = c.find_brief(p, tid)
                self.assertTrue(sserve._worker_holds(record), "a competing runner cannot take this live lane")
                self.assertEqual(record.meta["worker_proc"], record.meta["builder_proc"])
                self.assertNotIn("resume_why", record.meta)
                save.assert_called_once()

    def test_a_busy_project_lock_does_not_stall_the_worker_start(self):
        """Preparing the stamp never waits for the project lock, even with a 300 s runner budget."""
        tid, path, p = self.kept()
        brief = c.find_brief(p, tid)
        saved = c.LOCK_WAIT
        c.LOCK_WAIT = 300.0
        try:
            with self.lock_held_elsewhere(p):
                t0 = time.monotonic()
                sserve._stamp_worker(brief, types.SimpleNamespace(pid=os.getpid()))
                self.assertTrue(sserve._worker_holds(brief))
                elapsed = time.monotonic() - t0
        finally:
            c.LOCK_WAIT = saved
        self.assertLess(elapsed, 5, "a busy lock is not waited out in the pool loop")

    def test_unreadable_return_tip_keeps_the_lane_pending_without_publishing_a_return(self):
        tid, path, p = self.kept()
        with mock.patch("sampo.lanes._git", return_value=subprocess.CompletedProcess([], 1, stdout="")):
            pending = sserve._stamp_kept_returns(p, set())
            b = c.find_brief(p, tid)
            self.assertNotIn("builder_returned", b.meta)
            self.assertNotIn("returned_tip", b.meta)
            self.assertEqual(b.meta["run_kept"], path)
            self.assertEqual(pending, {tid: path})
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertTrue(sserve._stamp_return(p, tid, path, wait=None), "the final pass can try the next lane")
            self.assertIn("HEAD", err.getvalue())
            self.assertNotIn("builder_returned", c.find_brief(p, tid).meta)
        self.assertTrue(sserve._stamp_return(p, tid, path))
        self.assert_returned(tid, path, p)

    def test_a_kept_lanes_return_drops_its_builders_leases(self):  # T-6897: as every other way a builder's return is recorded
        from sampo import bus
        tid, path, p = self.kept()
        with c.lock(bus._dir()):
            data = bus._leases()
            bus._claim(data, p, "gone", tid, "mod.py", "f", 1200, by="scope")
            bus._write_leases(data)
        self.assertTrue(sserve._stamp_return(p, tid, path))
        self.assert_returned(tid, path, p)
        self.assertEqual([v for v in bus._leases().values() if v.get("task") == tid], [])

    def test_the_pilot_return_with_an_unreadable_head_publishes_nothing(self):  # T-14444: no empty returned_tip
        tid, path, p = self.kept()
        pilot = mock.Mock()
        with mock.patch("sampo.lanes._git", return_value=subprocess.CompletedProcess([], 1, stdout="")), \
                contextlib.redirect_stderr(io.StringIO()):
            out = sserve._via_pilot(p, tid, path, pilot)
        self.assertIn("HEAD", out)
        pilot._verb.assert_not_called()
        b = c.find_brief(p, tid)
        self.assertNotIn("builder_returned", b.meta)
        self.assertNotIn("returned_tip", b.meta)

    def pending_handoff(self, tid, path, p):
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        with self.lock_held_elsewhere(p):
            self.assertFalse(sserve._stamp_return(p, tid, path))
        ticket = [path, self.head(path), b.meta.get("lane_started"), b.meta["builder_proc"], b.meta["worker_proc"]]
        return {"live": [], "skip": [tid], "resumed": [tid], "pending_returns": {tid: ticket}}

    def take_returns(self, p, hand):
        sserve._handoff_write(p, hand)
        args = argparse.Namespace(all_projects=False, task=None, sandbox=False, no_sandbox=True, project=p.slug,
                                  runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=2, max=5, timeout=1,
                                  stall=20, models=None, fit=False, once=False, serve=False)
        with contextlib.chdir(self.repo), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(sserve, "_pilot_sweep_tick"), mock.patch.object(sserve, "_reexec_due", return_value=False), \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("worker ran twice")):
            sserve._cmd_run(args)

    def test_reexec_retries_only_the_pending_return_even_if_the_lane_was_skipped_and_resumed(self):
        tid, path, p = self.kept()
        self.take_returns(p, self.pending_handoff(tid, path, p))
        self.assert_returned(tid, path, p)
        self.assertEqual(c.find_brief(p, tid).status, "active")

    def test_reexec_cannot_return_a_different_tip_or_a_replacement_worker(self):
        tid, path, p = self.kept()
        hand = self.pending_handoff(tid, path, p)
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.take_returns(p, hand)
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
        hand = self.pending_handoff(tid, path, p)
        subprocess.run(["git", "-C", path, "commit", "--allow-empty", "-qm", "other"], check=True)
        self.take_returns(p, hand)
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))

    def test_reexec_carries_the_original_return_through_a_second_busy_handoff(self):
        tid, path, p = self.kept()
        hand = self.pending_handoff(tid, path, p)
        args = argparse.Namespace(timeout=1, _handoff=hand)
        with mock.patch.object(sserve, "_pilot_sweep_tick"), mock.patch.object(sserve, "_reexec_due", return_value=True), \
                mock.patch.object(sserve, "_stamp_return", return_value=False), \
                mock.patch.object(sserve, "_hand_over", side_effect=RuntimeError("exec")) as send:
            with self.assertRaisesRegex(RuntimeError, "exec"):
                sserve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), {tid}, set(), False, 2, 1)
        self.assertEqual(send.call_args.kwargs["extra"]["pending_returns"], hand["pending_returns"])

    def test_deferred_resume_and_failed_spawn_preserve_prior_return_until_actual_launch(self):
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        receipt = dict(builder_returned=c.now(), returned_tip=self.head(path), verify_gaps=["check missing"])
        b.meta.update(receipt)
        c.save_brief(p, b)
        with mock.patch.object(c, "save_brief", wraps=c.save_brief) as save:
            self.assertTrue(sserve._clear_return(p, b, resume=True))
            save.assert_not_called()  # preflight may be followed by a contested claim, quota or plan hold
        def read():
            return {k: v for k, v in c.find_brief(p, tid).meta.items() if k in receipt}
        self.assertEqual(read(), receipt)
        with c.lock(p.dir), mock.patch.object(sserve, "_launch_session", side_effect=OSError("no child")):
            with self.assertRaises(OSError):
                sserve._launch_lane_session(p, b, c.find_brief(p, tid), [], resuming=True)
        self.assertEqual(read(), receipt)
        with c.lock(p.dir), mock.patch.object(sserve, "_launch_session") as launch:
            launch.side_effect = lambda *args, **kwargs: self.assertEqual(read(), {}) or launch.return_value
            child = sserve._launch_lane_session(p, b, c.find_brief(p, tid), [], resuming=True)
            self.assertIs(child, launch.return_value)
        self.assertEqual(read(), {})

    def test_changed_return_during_resume_cannot_be_consumed_by_an_older_pick(self):
        tid, path, p = self.kept()
        before = c.find_brief(p, tid)
        self.assertTrue(sserve._clear_return(p, before, resume=True))
        current = before.copy()
        current.meta.update(builder_returned=c.now(), returned_tip=self.head(path), run_claim="runner")
        c.save_brief(p, current)
        pick = sserve._focused_tier(p, before, current, "runner")
        with c.lock(p.dir), mock.patch.object(sserve, "_launch_session") as launch:
            self.assertIsNone(sserve._launch_lane_session(p, pick, current, [], resuming=True))
            launch.assert_not_called()
        self.assertEqual(c.find_brief(p, tid).meta["returned_tip"], self.head(path))

    def test_first_return_respects_a_sibling_worker_and_a_replacement_assignment(self):
        tid, path, p = self.kept()
        other = c.find_brief(p, self.task("sibling"))
        other.meta.update(lane=path, worker_proc=c.find_brief(p, tid).meta["builder_proc"])
        c.save_brief(p, other)
        sserve._stamp_kept_returns(p, set())
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
        other.meta.pop("worker_proc")
        c.save_brief(p, other)
        def replaced(*args, **kwargs):
            b = c.find_brief(p, tid)
            b.meta["worker_proc"] = self.dead_worker()
            c.save_brief(p, b)
            return self.head(path)
        with mock.patch("sampo.lanes.return_tip", side_effect=replaced):
            self.assertTrue(sserve._stamp_return(p, tid, path))
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))

    def test_first_return_rechecks_commit_and_preserves_the_original_ticket_on_lock_contention(self):
        tid, path, p = self.kept()
        original = sserve._return_ticket(p, c.find_brief(p, tid), path)
        def moved(*args, **kwargs):
            subprocess.run(["git", "-C", path, "commit", "--allow-empty", "-qm", "replacement"], check=True)
            return original[1]
        with mock.patch("sampo.lanes.return_tip", side_effect=moved):
            self.assertTrue(sserve._stamp_return(p, tid, path))
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
        tickets = {}
        with self.lock_held_elsewhere(p):
            self.assertEqual(sserve._stamp_kept_returns(p, set(), tickets), {tid: path})
        self.assertEqual(tickets[tid][1], self.head(path))
        moved()
        self.assertTrue(sserve._stamp_return(p, tid, path, expected=tickets[tid]))
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))

    def test_a_lead_claim_taken_before_the_return_write_wins(self):
        tid, path, p = self.kept()
        hand = self.pending_handoff(tid, path, p)
        b = c.find_brief(p, tid)
        b.meta["lead_claim"] = f"{int(time.time())} " + "a" * 24
        c.save_brief(p, b)
        self.assertTrue(sserve._stamp_return(p, tid, path, expected=hand["pending_returns"][tid]))
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))

    def test_a_live_worker_on_a_sibling_brief_holds_a_pending_return(self):
        tid, path, p = self.kept()
        hand = self.pending_handoff(tid, path, p)
        other = c.find_brief(p, self.task("sibling"))
        other.meta.update(lane=path, worker_proc=c.find_brief(p, tid).meta["builder_proc"])
        c.save_brief(p, other)
        self.assertTrue(sserve._stamp_return(p, tid, path, expected=hand["pending_returns"][tid]))
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))

    def test_only_an_unfinished_session_can_retry_its_busy_in_place_resume(self):
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        for reason, replies, calls in ((sserve.HOLD_UNFINISHED, [False, sserve.PILOT_HELD], 2),
                                       (sserve.HOLD_BLOCKED, [False], 0),
                                       (sserve.HOLD_UNFINISHED, [False] * sserve.BUSY_STARTS_MAX, sserve.BUSY_STARTS_MAX)):
            skip = sserve.Skip()
            sserve._hold_out(p, skip, tid, reason)
            with self.subTest(reason=reason, attempts=calls), \
                    mock.patch.object(sserve, "_queue_kept", return_value=[(b, path)]), \
                    mock.patch.object(sserve, "_clear_return", side_effect=replies) as clear, \
                    mock.patch.object(sserve, "_pilot_sweep_tick"), mock.patch.object(sserve, "LOAD_RETRY_S", 0), \
                    mock.patch.object(sserve, "_reexec_due", return_value=False):
                sserve._run_pool(p, argparse.Namespace(timeout=1), {}, os.path.join(self.tmp, "run.log"),
                                 skip, set(), False, 1, 1)
                self.assertEqual(clear.call_count, calls)
                self.assertIn(tid, skip)
                if calls == sserve.BUSY_STARTS_MAX:
                    self.assertEqual(sserve._hold_reason(skip.holds[tid]), sserve.HOLD_BLOCKED)

    def test_a_return_a_busy_lock_refused_is_stamped_once_the_lock_frees(self):
        """T-9685 review: the exit stamp is no longer the only try. A busy lock answers False (the pool asks again), and
        the next try stamps the return with the tip the worker left."""
        tid, path, p = self.kept()
        with self.lock_held_elsewhere(p):
            self.assertFalse(sserve._stamp_return(p, tid, path), "a busy lock is asked again, never waited out")
            self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
        self.assertTrue(sserve._stamp_return(p, tid, path))
        self.assert_returned(tid, path, p)

    def test_parallel_workers_record_unchecked_actions_with_the_block_reason(self):
        for letter in "ab":
            self.fm("task", "new", "work " + letter, "--type", "FIX", "--tier", "S", "--scope", f"{letter}.py",
                    "--ac", "ok :: true", "--step", "fix it")
        self.stub("claude", _unchecked_worker())
        r = self.run_fm("--parallel", "2", check=False)
        self.assertIn("auto mode could not check an action", r.stdout)
        p = c.find_project(self.repo)
        rows = list(c.ledger_events(p, ("run_session",)))
        self.assertEqual([e["data"]["recalled"] for e in c.ledger_events(p, ("run_lane",))], [False, False])
        self.assertEqual([x["data"]["stop"] for x in rows], ["unchecked_action"] * 2)
        for x in rows:
            self.assertGreater(x["data"]["elapsed_ms"], 0)
            self.assertAlmostEqual(x["data"]["minutes"] * 60_000, x["data"]["elapsed_ms"], delta=31)
            self.assertIn("auto mode could not check an action", c.find_brief(p, x["task"]).section("Log"))

    def test_a_worker_that_exits_0_with_no_commits_stamps_no_return_and_frees_its_lane(self):
        """A session that left nothing: no return is stamped, and its empty lane is freed (then the task is no progress)."""
        tid = self.task("empty")
        p = c.find_project(self.repo)
        self.stub("claude", "exit 0\n")
        self.run_fm("--parallel", "2", check=False)
        b = c.find_brief(p, tid)
        self.assertFalse(b.meta.get("builder_returned"), "no work, no return")
        self.assertFalse(b.meta.get("returned_tip"), "no return tip either")
        self.assertFalse(b.meta.get("lane") and os.path.isdir(b.meta["lane"]), "the empty lane is freed")

    def test_a_fresh_tasks_first_exit_is_resumed_and_its_last_exit_stamps_the_return(self):
        """T-9685 review (MEDIUM): a first exit with commits that the run resumes in place is no return (the resume's start
        would clear the stamps, and a pilot could take the lane between): the worker runs again, and the exit that is
        not resumed stamps the return, so the run ends with the lane finished, not held."""
        tids = [json.loads(self.fm("task", "new", f"fresh {s}", "--type", "FIX", "--tier", "S", "--scope", f"{s}.py",
                                   "--ac", "ok :: true", "--step", "fix it", "--json").stdout)["id"] for s in "ab"]
        p = c.find_project(self.repo)
        self.stub("claude", f'echo x >> {self.tmp}/runs\necho work > "w$RANDOM.txt"\ngit add -A\ngit commit -qm worker\nexit 0\n')
        r = self.run_fm("--parallel", "2", check=False)
        self.assertEqual(len(read_text(os.path.join(self.tmp, "runs")).split()), 4, "each resumed once in its lane"
                         + r.stdout + r.stderr)
        for tid in tids:
            self.assert_returned(tid, c.find_brief(p, tid).meta["lane"], p)

    def test_a_worker_that_blocks_its_task_with_commits_stamps_no_return(self):
        """T-9685 review: a task the worker blocked is no pilot's to take, so its exit stamps no return."""
        tid, path, p = self.kept(block=True)
        self.run_fm("--parallel", "2", check=False)
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked", "the worker blocked its task")
        self.assertFalse(b.meta.get("builder_returned"), "a blocked task is not returned to the pilot")

    def dead_worker(self):
        """A worker_proc naming a process that has already exited (its worker is gone)."""
        from sampo import bus
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        return f"{bus.host_id()}|{gone.pid}|gone"

    def test_a_run_start_stamps_the_return_a_kept_lanes_gone_worker_left(self):
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        sserve._stamp_kept_returns(p, set())
        self.assert_returned(tid, path, p)

    def test_a_run_start_stamps_a_kept_lane_past_its_resume_cap_whose_worker_is_gone(self):
        """T-9685 (AC3, through the run's start): a kept lane no run resumes (its recoveries spent) with its worker gone
        is stamped returned by the run itself, so the lane pilot takes it without a person."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        b.meta["recoveries"] = [f"run_unfinished@{c.now()}"] * slanes.RESUME_CAP
        c.save_brief(p, b)
        self.run_fm("--parallel", "2", check=False)  # no task and no lane to resume: the run stamps before it ends
        self.assert_returned(tid, path, p)

    def test_a_serial_run_that_starts_a_task_stamps_a_kept_lane_whose_worker_is_gone(self):
        """T-9685 review (AC3, serial runs): a serial run resumes no kept lane, so it stamps each gone worker's lane at its
        start. --max 1 ends the run after its one task, before the end-of-run stamp, so only the start can stamp it."""
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.stub("claude", "exit 0\n")  # the serial run's one task: its session ends without work
        self.task("other")
        self.run_fm("--max", "1", check=False)
        self.assert_returned(tid, path, p)

    def test_a_kept_lane_whose_worker_is_gone_is_stopped_for_the_resume_guard_only(self):
        """T-9685 review: a kept lane the pool resumes is not offered for a relaunch (stopped), but a manual resume of it
        is allowed once its builder has stopped, as it was before the change."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["builder_proc"] = self.dead_worker()
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertNotIn(tid, slanes.stopped(p, [b]), "the relaunch offer skips a kept lane")
        self.assertIn(tid, slanes.stopped(p, [b], relaunch=False), "the resume guard accepts a stopped kept lane")

    def test_a_kept_lane_whose_worker_is_still_alive_is_not_stamped(self):
        from sampo import bus
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"  # this test's live process
        c.save_brief(p, b)
        sserve._stamp_kept_returns(p, set())
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"), "a live worker still holds the lane")

    def test_recovery_leaves_a_live_or_unverifiable_runner_worker_in_place(self):
        from sampo import bus
        tid, path, p = self.kept()
        for worker in (f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}", "remote|other|98765|1"):
            with self.subTest(worker=worker):
                b = c.find_brief(p, tid)
                b.meta.update(worker_proc=worker, start_refused="pending")
                c.save_brief(p, b)
                self.assertEqual(sserve._queue_kept(p, set(), set(), set(), {}), [])
                self.assertIs(sserve._clear_return(p, b, resume=True), sserve.PILOT_HELD)
                self.assertEqual(c.find_brief(p, tid).meta.get("start_refused"), "pending")
                self.assertIn(path, sserve._held_paths(p, set()))
                self.assertIsNone(sserve._claim_lane(p, tid, path)[0])
                self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertEqual([x.id for x, _ in sserve._queue_kept(p, set(), set(), set(), {})], [tid])

    def test_a_worker_appearing_during_a_claim_prevents_a_second_spawn(self):
        from sampo import bus
        tid, path, p = self.kept()
        token, _, _ = sserve._claim_lane(p, tid, path)
        self.assertTrue(token)
        b = c.find_brief(p, tid)
        self.assertFalse(sserve._claim_contested(p, b, token))
        b.meta["worker_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        self.assertTrue(sserve._claim_contested(p, b, token))

    def test_a_claim_is_not_contested_by_a_pid_another_pilot_reused(self):  # T-12148
        from unittest import mock
        from sampo import pilotsig
        tid, path, p = self.kept()
        token, _, _ = sserve._claim_lane(p, tid, path)
        b = c.find_brief(p, tid)
        for role, ticks in (("pilot", "pilot_ticks"), ("claude", "claude_start")):
            now = c.proc_ticks(os.getppid())
            b.meta[role + "_pid"] = str(os.getppid())
            with self.subTest(role=role), mock.patch.object(pilotsig, "alive", side_effect=lambda pid, *a: str(pid) == str(os.getppid())):
                b.meta[ticks] = str(now)
                self.assertTrue(sserve._claim_contested(p, b, token), "the pilot itself still holds it")
                b.meta[ticks] = str(now - 1)
                self.assertFalse(sserve._claim_contested(p, b, token))
            b.meta.pop(role + "_pid")

    def test_a_stale_kept_path_never_claims_or_returns_another_checkout(self):
        tid, path, p = self.kept()
        old = c.find_brief(p, tid)
        sibling, sibling_path, _ = self.kept()
        for other, retained in (("", sibling_path), (self.repo, path)):
            with self.subTest(bound=other):
                b = old.copy()
                b.meta.update(lane=other, run_kept=retained)
                b.meta["start_refused"] = "hold for current lane"
                c.save_brief(p, b)
                self.assertEqual(sserve._queue_kept(p, {sibling}, set(), set(), {}), [])
                self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
                self.assertIs(sserve._clear_return(p, old, resume=True), sserve.PILOT_HELD)
                self.assertEqual(sserve._lane_start_work(p, b, retained, lambda *_: False)[2], "held")
                sserve._stamp_return(p, tid, retained)
                self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
                self.assertEqual(c.find_brief(p, tid).meta.get("start_refused"), "hold for current lane")
        c.save_brief(p, old)
        token, _, _ = sserve._claim_lane(p, tid, path)
        self.assertTrue(token)
        b = c.find_brief(p, tid)
        b.meta["lane"] = self.repo
        self.assertTrue(sserve._claim_contested(p, b, token, path))

    def test_lead_claim_keeps_new_empty_lane_during_runner_cleanup(self):
        tid = self.task("lead work")
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        claim = json.loads(self.fm("lane", "claim", tid, "--json").stdout)["claim"]
        for verb in ("rm", "resume"):
            refused = self.fm("lane", verb, tid, check=False)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("reserved for the lead", refused.stderr)
        self.assertTrue(os.path.isdir(path))
        self.fm("lane", "unclaim", tid, claim)
        self.fm("lane", "rm", tid)
        self.assertFalse(os.path.isdir(path))

    def test_lead_claim_holds_resume_and_delayed_return_until_released(self):
        tid, path, p = self.kept()
        self.assertEqual([(x.id, lane) for x, lane in sserve._kept_lanes(p, set())], [(tid, path)])
        before = c.find_brief(p, tid)
        claim = json.loads(self.fm("lane", "claim", tid, "--json").stdout)["claim"]
        self.assertIn(path, sserve._held_paths(p, set()))
        self.assertIn("unclaim ID CLAIM", " ".join(self.fm("lane", "--help").stdout.split()))
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        self.assertEqual(sserve._queue_kept(p, set(), set(), set(), {}), [])
        self.assertIs(sserve._clear_return(p, before, resume=True), sserve.PILOT_HELD)
        self.assertEqual(sserve._claim_lane(p, tid, path, retained=True)[1], "held")
        self.assertTrue(sserve._stamp_return(p, tid, path))
        self.assertNotIn("builder_returned", c.find_brief(p, tid).meta)
        self.fm("lane", "unclaim", tid, claim)
        self.assertEqual([(x.id, lane) for x, lane in sserve._kept_lanes(p, set())], [(tid, path)])

    def test_lead_claim_expires_and_a_late_release_cannot_free_its_successor(self):
        tid, path, p = self.kept()
        first = json.loads(self.fm("lane", "claim", tid, "--json").stdout)["claim"]
        self.assertNotEqual(self.fm("lane", "claim", tid, check=False).returncode, 0)
        b = c.find_brief(p, tid)
        b.meta["lead_claim"] = "1 " + first
        c.save_brief(p, b)
        self.assertNotIn(path, sserve._held_paths(p, set()))
        self.assertEqual([x.id for x, _ in sserve._kept_lanes(p, set())], [tid])
        second = json.loads(self.fm("lane", "claim", tid, "--json").stdout)["claim"]
        self.assertNotEqual(self.fm("lane", "unclaim", tid, first, check=False).returncode, 0)
        self.assertIn(path, sserve._held_paths(p, set()))
        self.fm("lane", "unclaim", tid, second)
        self.assertNotIn(path, sserve._held_paths(p, set()))

    def test_lead_claim_cannot_overtake_a_start_or_a_worker(self):
        tid, path, p = self.kept()
        token, kind, why = sserve._claim_lane(p, tid, path, retained=True)
        self.assertTrue(token, (kind, why))
        self.assertNotEqual(self.fm("lane", "claim", tid, check=False).returncode, 0)
        sserve._release_claim(p, tid, token)
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = b.meta["builder_proc"]
        c.save_brief(p, b)
        self.assertNotEqual(self.fm("lane", "claim", tid, check=False).returncode, 0)
        self.assertNotIn("lead_claim", c.find_brief(p, tid).meta)

    def test_a_fresh_manual_claim_blocks_the_return_ticket_the_claim_and_the_logged_fallback(self):  # T-13921 residual (a2c-602)
        tid, path, p = self.kept()
        self.assertTrue(sserve._return_ticket(p, c.find_brief(p, tid), path), "unclaimed: the kept checkout has a ticket")
        claim = json.loads(self.fm("lane", "claim", tid, "--json").stdout)["claim"]
        b = c.find_brief(p, tid)
        self.assertIsNone(sserve._return_ticket(p, b, path))
        self.assertEqual(sserve._claim_lane(p, tid, path, retained=True)[1], "held")
        self.assertEqual([x.id for x, _ in sserve._recovery_candidates(p, [b], {tid: path})], [])
        self.fm("lane", "unclaim", tid, claim)
        self.assertTrue(sserve._return_ticket(p, c.find_brief(p, tid), path))

    def test_a_kept_lane_briefed_by_a_live_lead_session_with_no_worker_is_stamped(self):
        """T-9685 (AC3): the lead session is the brief's builder_proc, not a worker. Its being alive holds no lane: the
        59 kept lanes of 2026-12-01 have no worker left and must go to the pilot without a person."""
        tid, path, p = self.kept()  # builder_proc names this live lead session
        sserve._stamp_kept_returns(p, set())
        self.assert_returned(tid, path, p)

    def test_a_kept_lane_a_pilot_holds_is_not_queued_and_counts_no_recovery(self):
        """T-9685 review: a pilot's lane is dropped before it is queued, so each run it is held does not use up one of its
        RESUME_CAP recoveries (which would block the lane once the pilot had it three runs)."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["claude_starting"] = str(time.time())  # held (pilotsig.held)
        c.save_brief(p, b)
        self.assertEqual(sserve._queue_kept(p, set(), set(), set(), {}), [], "a held lane is not queued")
        self.assertEqual(len(slanes._recoveries(c.find_brief(p, tid))), 0, "no recovery counted for a held lane")

    def test_a_kept_lane_whose_task_is_blocked_is_listed_after_the_quiet_window(self):
        """T-9685 review: a blocked task is no resume's, so its kept lane with the worker gone is not held forever."""
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["status"] = "blocked"
        b.meta["worker_proc"] = b.meta["builder_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertIn(tid, c.finished_lanes(p, c.load_briefs(p), quiet_min=0, fresh=True),
                      "a blocked kept lane is listed by the quiet window, as before")

    def test_a_kept_lane_whose_worker_is_gone_is_not_reported_stopped_for_a_relaunch(self):
        """T-9685 review: recover offers a relaunch for a stopped builder; the pool resumes a kept lane itself."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = b.meta["builder_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertNotIn(tid, slanes.stopped(p), "the pool resumes a kept lane: no relaunch offer")
        b = c.find_brief(p, tid)
        b.meta.pop("run_kept", None)  # control: without the kept mark an ordinary stopped builder is reported
        c.save_brief(p, b)
        self.assertIn(tid, slanes.stopped(p), "control: an ordinary stopped builder is reported")

    def test_a_kept_lane_whose_worker_exited_is_not_finished_by_the_quiet_window(self):
        """T-9685 review: a kept lane a run resumes waits for its resume or its return stamp, never the quiet window."""
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = b.meta["builder_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertNotIn(tid, c.finished_lanes(p, c.load_briefs(p), quiet_min=0, fresh=True),
                         "a kept lane waits for its resume or its return stamp")

    def test_a_kept_lane_held_by_a_pilot_is_not_stamped(self):
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["claude_starting"] = str(time.time())  # a claim the pilot has just started: held (pilotsig.held)
        c.save_brief(p, b)
        sserve._stamp_kept_returns(p, set())
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"), "a pilot-held lane is the pilot's")

    def test_a_kept_lane_with_a_worker_live_in_this_run_is_not_stamped(self):
        tid, path, p = self.kept()
        sserve._stamp_kept_returns(p, {tid})
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))

    def test_a_kept_lane_the_run_queues_to_resume_is_not_stamped_returned(self):
        """T-9685 review (HIGH): a lane queued to resume this run is not stamped returned, or the lane pilot takes it
        before its start: the queue comes first at the run's start (_queue_kept)."""
        tid, path, p = self.kept()
        pending = {}
        queued = sserve._queue_kept(p, set(), set(), set(), pending)
        self.assertEqual([b.id for b, _ in queued], [tid], "the run resumes the kept lane")
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"), "a queued resume is no return")
        self.assertEqual(pending, {}, "nothing the lock refused")

    def test_a_kept_lane_a_pilot_holds_is_not_resumed(self):
        """T-9685 review (HIGH): a resume of a kept lane whose claim a live pilot holds is refused under the lock, and
        the same lane resumes once no pilot holds it."""
        tid, path, p = self.kept()
        pilot = self.pilot_like()
        b = c.find_brief(p, tid)
        b.meta["pilot_pid"] = str(pilot.pid)
        c.save_brief(p, b)
        self.assertFalse(sserve._clear_return(p, c.find_brief(p, tid), resume=True), "a live pilot's lane is its own")
        b = c.find_brief(p, tid)
        b.meta.pop("pilot_pid", None)
        c.save_brief(p, b)
        self.assertTrue(sserve._clear_return(p, c.find_brief(p, tid), resume=True), "a lane no pilot holds resumes")


class HeadStuckLane(LaneFiles):
    """T-9372: a queue head passed for overlap with a running lane that is stuck (its pilot gave up at its tip, or its
    changes_asked is capped) held its whole scope, so the queued tasks on its other files waited behind a lane that
    loops and frees nothing: 63 waits behind one head on lanepilot.py while 14 slots sat empty. A stuck lane holds no
    queued task's files; a live lane still holds them as before (T-7190, T-7702)."""

    def queue(self):
        self.task("running", "a.py")
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")
        self.task("other files", "c.py")
        self.lane_with("T-0001", "a.py")

    def pick(self):
        p = c.find_project(self.repo)
        return p, c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]

    def stuck_in_exception(self):
        from sampo import lanepilot, train
        self.queue()
        tip = subprocess.run(["git", "-C", c.find_brief(c.find_project(self.repo), "T-0001").meta["lane"], "rev-parse",
                              "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(pilot_exc_tip=tip, pilot_exc_tries=str(train.EXCEPTION_TRIES), pilot_exc_code=lanepilot._code_digest(),
                      pilot_exc_at=c.now())
        c.save_brief(p, b)

    def test_a_head_behind_a_lane_stuck_in_exception_holds_nothing(self):
        self.stuck_in_exception()
        p, head, running = self.pick()
        self.assertEqual(sserve._head_hold(p, head, running), [], "the head holds its files behind a stuck lane")
        got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py waited behind a head that waits on a stuck lane")

    def test_ExceptionRetryKey_a_pilot_code_edit_leaves_a_spent_lane_stuck(self):  # T-10441: spent tries stay spent under new pilot code
        from sampo import serve as sserve
        self.stuck_in_exception()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        self.assertTrue(sserve._stuck(p, b))
        b.meta["pilot_exc_code"] = "0123456789ab"
        c.save_brief(p, b)
        self.assertTrue(sserve._stuck(c.find_project(self.repo), c.find_brief(p, "T-0001")), "the same reason is not re-admitted")

    def test_a_head_behind_a_lane_stuck_in_changes_asked_holds_nothing(self):
        from sampo import lanes as slanes
        self.queue()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(changes_asked="lane-pilot", changes_asked_at=c.now())
        c.save_brief(p, b)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        with mock.patch.object(slanes, "_capped", return_value=True):  # a capped changes_asked: no fix round left
            got = [x.id for x in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py waited behind a head that waits on a capped lane")

    def test_a_head_behind_an_escalated_lane_holds_nothing(self):
        """T-9940: a lane the pilot escalated (its fix made no commit, or it was still red after one builder relaunch)
        waits for a person or a new finding: no runner resume, so it is as stuck as a capped one."""
        self.escalated_at(None)
        p, head, running = self.pick()
        got = [x.id for x in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py waited behind a head that waits on an escalated lane")

    def test_an_escalated_lane_with_a_commit_past_the_stamped_tip_still_holds_its_files(self):
        """T-9940: a commit after the escalation is someone at work on the lane: it holds its files as a live lane does."""
        self.escalated_at("0" * 40)
        p, head, running = self.pick()
        self.assertEqual(sserve._head_hold(p, head, running), [head])

    def escalated_at(self, tip):
        self.queue()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        tip = tip or subprocess.run(["git", "-C", b.meta["lane"], "rev-parse", "HEAD"], capture_output=True,
                                    text=True).stdout.strip()
        b.meta.update(pilot_escalated="1 fix round made no commit: edge", pilot_tip=tip)
        c.save_brief(p, b)

    def test_a_head_behind_a_live_lane_still_holds_its_files(self):
        self.queue()
        p, head, running = self.pick()
        self.assertEqual(sserve._head_hold(p, head, running), [head])
        got = [x.id for x in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003", "T-0004"], "T-9398: the head holds a.py, its blocked file; b.py starts past it")


class UnlandedBlocked(LaneFiles):
    """T-7377: a blocked task's lane holds no files: 25 blocked lanes held 123 queued tasks off the pool for days."""

    def test_a_blocked_lanes_files_hold_no_task(self):
        self.task("lane", "z.txt")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._unlanded(p, c.load_briefs(p)), {"T-0001": ["a.py"]})
        b = c.find_brief(p, "T-0001")
        b.meta["status"] = "blocked"
        c.save_brief(p, b)
        sserve.LANE_FILES.clear()
        self.assertEqual(sserve._unlanded(p, c.load_briefs(p)), {})


class UnlandedOffPath(LaneFiles):
    """T-7467: a lane the land will not take at its tip until something else happens (changes asked on this very tree, a
    park on this very tip, a pilot that gave up), with no fix or resolve round under way past a grace, holds no queued
    task's files: 9 such lanes held 127 queued tasks and the pool filled no slot for hours."""

    OLD = "2026-01-01T00:00:00Z"
    HOLDS = {"T-0001": ["a.py"]}

    def setUp(self):
        super().setUp()
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        git = lambda *a: subprocess.run(["git", "-C", path, *a], capture_output=True, text=True, check=True).stdout.strip()
        self.tip, self.tree = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}")[:12]
        self.ct = int(git("log", "-1", "--format=%ct"))

    def unlanded(self, **meta):
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(meta)
        c.save_brief(p, b)
        sserve.LANE_FILES.clear()
        sserve.LANE_HEADS.clear()
        return sserve._unlanded(p, c.load_briefs(p))

    def untipped_park(self, park_s):  # a park from before T-3994 names no tip: lanes.parked dates it against the tip
        with mock.patch.dict(os.environ, FOREMAN_NOW=c.iso(self.ct + 3600)):
            return self.unlanded(lane_stop=f"conflict {c.iso(self.ct + park_s)}")

    def asked(self, tree, at=OLD, **meta):
        return self.unlanded(changes_asked="lane-pilot", changes_asked_at=at, changes_asked_tree=tree, **meta)

    def test_a_lane_with_no_mark_holds_its_files(self):
        self.assertEqual(self.unlanded(), self.HOLDS)

    def test_changes_asked_on_its_tree_holds_nothing(self):
        self.assertEqual(self.asked(self.tree), {})

    def test_changes_asked_with_no_tree_holds_nothing(self):  # _pilot_says_changes matches every tree: the land refuses it
        self.assertEqual(self.asked(""), {})

    def test_changes_asked_on_an_older_tree_holds(self):  # a fix commit since: the land reviews it again
        self.assertEqual(self.asked("0123456789ab"), self.HOLDS)

    def test_changes_asked_but_accepted_at_this_tip_holds(self):  # the land's _review_hold passes an accepted tip first
        self.assertEqual(self.asked(self.tree, accepted_tip=self.tip), self.HOLDS)

    def test_a_fresh_ask_holds_while_its_fix_round_may_start(self):
        self.assertEqual(self.asked(self.tree, at=c.now()), self.HOLDS)

    def test_a_fix_round_under_way_holds(self):  # pilotsig.held: a start claimed, its pid not yet written
        self.assertEqual(self.asked(self.tree, claude_starting=str(int(time.time()))), self.HOLDS)

    def test_a_pilot_that_gave_up_holds_nothing(self):
        self.assertEqual(self.unlanded(resolve_reported="cap"), {})

    def test_a_park_on_its_tip_holds_nothing(self):
        self.assertEqual(self.unlanded(lane_stop=f"conflict {self.OLD}", lane_stop_tip=self.tip), {})

    def test_a_park_on_an_older_tip_holds(self):  # a commit since the park: the next land merges it again
        self.assertEqual(self.unlanded(lane_stop=f"conflict {self.OLD}", lane_stop_tip="0" * 40), self.HOLDS)

    def test_a_park_with_no_tip_and_no_commit_since_holds_nothing(self):
        self.assertEqual(self.untipped_park(10), {})

    def test_a_park_with_no_tip_and_a_commit_since_holds(self):  # the tip is newer than the park: the next land merges it
        self.assertEqual(self.untipped_park(-100), self.HOLDS)

    def test_a_park_of_another_kind_holds(self):
        self.assertEqual(self.unlanded(lane_stop=f"merged {self.OLD}", lane_stop_tip=self.tip), self.HOLDS)

    def test_a_park_on_an_accepted_tip_holds_nothing(self):  # lanes.parked ignores the review: the land still refuses it
        self.assertEqual(self.unlanded(lane_stop=f"conflict {self.OLD}", lane_stop_tip=self.tip, accepted_tip=self.tip),
                         {})

    def test_a_pilot_that_gave_up_but_runs_a_round_again_holds(self):
        self.assertEqual(self.unlanded(resolve_reported="cap", claude_starting=str(int(time.time()))), self.HOLDS)


class HeadYields(LaneFiles):
    """T-7467: a head a lane's files keep from running gives the pick to later tasks on other files. Behind a running
    lane it keeps its place on its other files (T-3294). Behind an unlanded lane it waits on a land, which may take
    hours, so it holds no place (a stream of them reserved 131 queued tasks' files, so 3 of 134 free tasks could start)."""

    def test_a_head_waiting_on_a_land_yields_and_holds_no_files(self):
        self.task("lane", "z.txt")
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")
        self.task("other files", "c.py")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [])]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py is free: the head waiting on a.py's land does not hold it")

    def test_a_head_behind_a_running_lane_yields_and_keeps_its_files(self):
        self.task("running", "a.py")
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")
        self.task("other files", "c.py")
        p = c.find_project(self.repo)
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [c.find_brief(p, "T-0001")])]
        self.assertEqual(got, ["T-0003", "T-0004"], "T-9398: the head holds only its blocked a.py; b.py and c.py run")


class FreeFill(LaneFiles):
    """T-7702: a head no lane takes yet (its dependency is open) whose files a lane holds stopped the whole pool: the
    yield past it is refused (T-7190: a later head on its files would start first) and _batch gives [] for a head that
    isn't free, so every free slot sat empty. past=True fills them with queued tasks clear of the head's files."""

    def queue(self):
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")

    def block_on_base(self, base):
        self.fm("task", "set", "T-0002", f"depends_on={base}")
        self.fm("task", "block", base, "waits on a vendor fix")

    def test_FreeFill_a_blocked_head_behind_a_running_lane_keeps_its_files_and_the_rest_start(self):
        self.task("running", "a.py")
        self.queue()
        self.task("other files", "c.py")
        self.task("base", "d.py")
        self.block_on_base("T-0005")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        ids = lambda bs: [b.id for b in bs]
        self.assertTrue(sserve._file_blocked(p, head, running, c.load_briefs(p)), "the yield past it is refused")
        self.assertEqual(sserve._batch(p, head, {"T-0001"}, 3, running), [], "the head itself can't start")
        self.assertEqual(ids(sserve._batch(p, head, {"T-0001"}, 3, running, past=True)), ["T-0003", "T-0004"],
                         "T-9398: the head holds only its blocked a.py; b.py and c.py start past it")
        held = sserve._held_back(p, {"T-0001"}, running, head)
        self.assertIn("1 held on blocked dep (most on T-0005)", held, "T-11403: the blocked dependency is named, not 'deps open'")

    def test_FreeFill_a_blocked_head_waiting_on_a_land_holds_no_files(self):
        self.task("lane", "z.txt")
        self.queue()
        self.task("base", "d.py")
        self.block_on_base("T-0004")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        head = c.find_brief(p, "T-0002")
        self.assertTrue(sserve._file_blocked(p, head, [], c.load_briefs(p)))
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001"}, 3, [], past=True)], ["T-0003"],
                         "T-7467: a head waiting on a land (hours) holds no place, so b.py starts")
        self.assertEqual(sserve._head_hold(p, head, []), [])

    def test_FreeFill_a_free_head_is_unchanged(self):
        self.task("running", "a.py")
        self.queue()
        self.task("other files", "c.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)], ["T-0003", "T-0004"],
                         "T-9398: a free head holds only its blocked a.py, so b.py starts past it, as past=True fills")


class FillStarve(LaneFiles):
    """T-8108: a task passed over for a running lane holds its own files, but _hold widened the hold by the co-change
    pairs, so a free task that met only a pair companion was starved and the tally called it free anyway."""

    def test_FillStarve_a_free_task_whose_files_only_meet_a_pair_widened_passed_hold_fills_the_slot(self):
        self.task("running", "r.py")
        self.task("passed", "r.py")
        self.fm("task", "set", "T-0002", "scope+=p.py")
        self.task("free", "y.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        with mock.patch.object(sserve, "_pairs", return_value={"p.py": ["y.py"]}):
            got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)]
            self.assertEqual(got, ["T-0003"], "y.py is free: the passed head holds its own files, not the pair companion")
            held = sserve._held_back(p, {"T-0001"}, running, head)
        self.assertIn("1 free", held, "the tally mirrors _batch: the slot is free")
        self.assertNotIn("waits behind the queue's head", held)


class HoldCascade(LaneFiles):
    """T-8214: a task passed over only because it waits behind another passed task's files held its own files too, so
    one lane overlap spread holds down the whole queue and free slots sat empty. A passed task holds its files only when
    it directly overlaps a running lane (T-7190 keeps that), so a task on a second-hand waiter's files starts."""

    def test_HoldCascade_a_task_whose_files_meet_only_a_passed_over_task_holds_nothing(self):
        self.task("running", "x.py")
        self.task("head", "x.py")
        self.fm("task", "set", "T-0002", "scope+=y.py")
        # B (T-0003) is passed over only because the head holds y.py; its scope is y.py + w.py, so it meets C (T-0004)
        self.task("passed", "y.py")
        self.fm("task", "set", "T-0003", "scope+=w.py")
        self.task("free", "w.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)], ["T-0003"],
                         "T-9398: the head holds only x.py, so B starts on y.py; C on w.py waits behind B's own hold")

    def test_HoldCascade_a_passed_task_linked_to_a_running_lane_only_by_a_pair_holds_nothing(self):
        # T-8234: the head's s.py has the co-change pair r.py, a running lane's file: the head meets the lane only through
        # the pair, so it is passed over but holds its own p.py and s.py nothing, and a later task on p.py starts
        self.task("running", "r.py")
        self.task("head", "p.py")
        self.fm("task", "set", "T-0002", "scope+=s.py")
        self.task("later", "p.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        with mock.patch.object(sserve, "_pairs", return_value={"s.py": ["r.py"]}):
            got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)]
        self.assertEqual(got, ["T-0003"], "the head holds nothing: a pair companion is no direct overlap")

    def test_HoldCascade_a_passed_task_directly_on_a_running_lane_holds_its_own_files(self):
        # T-8234: the head's own r.py is the running lane's file, so it is passed over and holds its own files; T-9398:
        # only the blocked one, r.py, so a later task on the head's unblocked z.py starts (the merged rule)
        self.task("running", "r.py")
        self.task("head", "r.py")
        self.fm("task", "set", "T-0002", "scope+=z.py")
        self.task("later", "z.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)]
        self.assertEqual(got, ["T-0003"], "T-9398: the passed head holds only its blocked r.py: z.py starts")

    def test_HoldCascade_a_task_directly_blocked_by_a_running_lane_still_holds(self):
        self.task("running", "x.py")
        self.task("head", "x.py")
        self.fm("task", "set", "T-0002", "scope+=y.py")
        self.task("blocked", "w.py")
        self.fm("task", "set", "T-0003", "scope+=q.py")
        self.task("behind it", "q.py")
        self.task("other running", "w.py")
        p = c.find_project(self.repo)
        head = c.find_brief(p, "T-0002")
        running = [c.find_brief(p, "T-0001"), c.find_brief(p, "T-0005")]
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001", "T-0005"}, 3, running)], [],
                         "B overlaps the running w.py, so it holds its q.py: C waits")


class HeadHold(LaneFiles):
    """T-9398: a queue head passed for one running lane's file held its whole scope, so the queued tasks on its other
    files waited behind it: 62 tasks waited on T-8408's 14 files for lanepilot.py alone, with 14 slots idle. A passed
    head holds only the files a live lane blocks it on; _file_blocked skips a stuck lane as _head_hold does (T-9372)."""

    def queue(self):
        self.task("running", "a.py")
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")
        self.task("the blocked file", "a.py")
        self.lane_with("T-0001", "a.py")

    def pick(self):
        p = c.find_project(self.repo)
        return p, c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]

    def test_HeadHold_a_passed_head_holds_only_the_file_a_live_lane_blocks_it_on(self):
        self.queue()
        p, head, running = self.pick()
        self.assertEqual(sserve._head_hold(p, head, running), [head])
        got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003"], "b.py starts past the head; a.py, the file the head waits for, still waits")

    def test_FileBlocked_a_head_behind_a_stuck_lane_is_not_file_blocked(self):
        HeadStuckLane.stuck_in_exception(self)  # the lane is stuck at its tip: its file holds nothing for the pool
        p, head, running = self.pick()
        self.assertFalse(sserve._file_blocked(p, head, running, c.load_briefs(p)),
                         "a stuck lane's file does not stop the pool yielding the slot to a later head")

    def test_FileBlocked_a_head_behind_a_live_lane_is_file_blocked(self):
        self.queue()
        p, head, running = self.pick()
        self.assertTrue(sserve._file_blocked(p, head, running, c.load_briefs(p)),
                        "a live lane holds the head's file: the pool does not yield past it")


class LaneHeld(unittest.TestCase):  # T-14092: LaneResume itself is shared by every resume case below
    def test_builder_proc_holds_even_without_a_lane_or_another_worker(self):
        from sampo import bus, pilotsig
        b = types.SimpleNamespace(meta={"builder_proc": "builder"})
        with mock.patch.object(sserve, "_worker_holds", return_value=False), \
                mock.patch.object(pilotsig, "held", return_value=False):
            for state in ("alive", "unknown", "stopped"):
                with self.subTest(state=state), mock.patch.object(bus, "proc_state", return_value=state) as proc:
                    self.assertEqual(sserve._lane_held(b), state != "stopped")
                    proc.assert_called_once_with("builder")

    def test_pilot_alone_holds_until_release_even_without_a_lane(self):
        from sampo import pilotsig
        b = types.SimpleNamespace(meta={})
        with mock.patch.object(sserve, "_worker_holds", return_value=False), \
                mock.patch.object(pilotsig, "held", side_effect=[True, False]) as held:
            self.assertTrue(sserve._lane_held(b))
            self.assertFalse(sserve._lane_held(b))
            self.assertEqual(held.call_args_list, [mock.call(b), mock.call(b)])

    def test_T_9378_a_lane_another_machine_bound_is_held_here_and_one_this_machine_lost_is_not(self):
        # T-9378: the plan fill must not take a lane another machine holds; a missing folder on this machine stays a recovery
        from sampo import bus, pilotsig
        other = types.SimpleNamespace(meta={"lane": "/nonexistent/T-9378", "lane_host": "h-elsewhere000"})
        here = types.SimpleNamespace(meta={"lane": "/nonexistent/T-9378", "lane_host": bus.host_key()})
        with mock.patch.object(sserve, "_worker_holds", return_value=False), \
                mock.patch.object(pilotsig, "held", return_value=False):
            self.assertTrue(sserve._lane_held(other))
            self.assertFalse(sserve._lane_held(here))


class LaneResume(RunCase):
    """T-7110 helpers: a task with its own lane holding a commit, and the brief marks a land park or a pilot dead end leaves."""

    def lane(self, title):
        tid = self.task(title)
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, f"{tid}.py"), "w") as f:
            f.write("x = 2\n")
        subprocess.run(["git", "-C", path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {tid}"], check=True)
        return tid, path

    def mark(self, tid, path, status="done", dead=True, **meta):
        from sampo import bus
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["status"] = status
        b.meta.update(lane=path, builder_returned=c.now(), **meta)
        if dead:  # the builder's process is gone (its record names a pid that is not running)
            b.meta["builder_proc"] = f"{bus.host_id()}|999999999|1"
        c.save_brief(p, b)

    def tip(self, path):  # T-12151: a wait reason names the tip it reviewed, so a fixture names the lane's real head
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def park(self, tid, path, kind="conflict", **meta):
        import time
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        self.mark(tid, path, lane_stop=f"{kind} {c.iso(time.time() - 60)} src/a.py", lane_stop_tip=head, **meta)


class WorkerCommandChecks(unittest.TestCase):  # T-9736: a missing claude is named as missing, also inside a user scope
    def test_a_command_missing_from_the_child_path_is_named_even_when_a_scope_would_start_it(self):
        scope = lambda argv: ["/bin/true", *argv]  # a stand-in scope that starts whatever it is given, as systemd-run does
        with mock.patch.object(c, "worker_scope_argv", side_effect=scope):
            with self.assertRaises(FileNotFoundError) as err:
                sserve._worker_argv(["no-such-claude-xyz"], {"PATH": "/bin:/usr/bin"})
            self.assertEqual(err.exception.filename, "no-such-claude-xyz")
            argv = sserve._worker_argv(["/bin/true"], {"PATH": "/bin:/usr/bin"})
        self.assertEqual(argv, ["/bin/true", "/bin/true"])

    def test_a_runner_worker_gets_the_lane_memory_ceiling_inside_its_scope(self):  # T-13922: the pilot's and a lane's already did
        from sampo import cpu
        with mock.patch.object(c, "worker_scope_argv", side_effect=lambda argv: ["scope", *argv]), \
                mock.patch.object(cpu, "lane_memory_plan", return_value=("/cg", 1, 500)):
            argv = sserve._worker_argv(["/bin/true", "-p"], {"PATH": "/bin:/usr/bin"})
        self.assertEqual((argv[0], argv[-2:]), ("scope", ["/bin/true", "-p"]))
        self.assertIn("--lane-child", argv)


class WorkerPromptChecks(LaneResume):  # T-10420: a worker tests with the runner and leaves the wide check to the lead
    def args(self):
        return types.SimpleNamespace(permission_mode=None, sandbox=False, no_sandbox=False, unattended=True,
                                     max_usd=None, stall_usd=None)

    def test_a_serial_run_worker_is_told_to_finish_and_its_resume_agrees(self):  # S-04 repair (serial run has no lead)
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="active", run_kept=path, resume_why="unfinished test")
        b = c.find_brief(p, tid)
        serial = sserve._prompt(p, b, lane=False)
        self.assertNotIn("do not run sampo check or sampo task finish", serial)
        self.assertIn(f"sampo task finish {tid}", serial)
        self.assertIn("finish the task again", sserve._recovery_message(b, lane=False))
        lane = sserve._prompt(p, b, lane=True)
        self.assertIn("do not run sampo check or sampo task finish", lane)
        self.assertNotIn("finish the task again", sserve._recovery_message(b, lane=True))
        self.assertIn("the lead closes the task", sserve._recovery_message(b, lane=True))

    def test_worker_prompt_names_the_runner_and_keeps_the_wide_check_with_the_lead(self):
        tid, _ = self.lane("one")
        p = c.find_project(self.repo)
        self.assertFalse(os.path.isfile(os.path.join(self.repo, "plugin", "tests", "run.py")))
        self.assertNotIn("plugin/tests/run.py", sserve._prompt(p, c.find_brief(p, tid)))
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("")
        self.assertIn("python3 plugin/tests/run.py <module>", sserve._prompt(p, c.find_brief(p, tid)))

    def test_serial_worker_closes_its_task_and_a_lane_worker_leaves_it_to_the_lead(self):
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        serial = sserve._prompt(p, b, lane=False)
        close = rf"run sampo check, commit, then close the task with sampo task finish {tid} --audit \"<how>\""
        self.assertRegex(serial, close, "nobody else checks or commits a main-checkout worker's work: in this order")
        self.assertNotIn("do not run sampo", serial)
        lane = sserve._claude_cmd(p, b, self.args(), {}, cwd=path)[2]  # argv: claude -p PROMPT ...
        self.assertIn("do not run sampo check or sampo task finish: the lead runs the wide check and closes the task", lane)
        self.assertNotIn(f"sampo task finish {tid}", lane)
        self.assertNotRegex(lane, r"(?i)(?<!not )run sampo check|commit, then close")

    def test_a_lane_worker_may_say_what_its_prompt_asks_and_closes_nothing(self):  # T-5942
        # the session as `sampo run` starts it: the prompt of its argv, the environment of its process
        import fmguard as g
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(batch=[tid, "T-0998"], run_batch=True)
        prompt = sserve._claude_cmd(p, b, self.args(), {}, cwd=path)[2]
        env = sserve._session_env(b, self.args(), "11111111-1111-4111-8111-111111111111", lane=path)
        self.assertEqual((env["FOREMAN_DRIVE_TASK"], env[c.HEADLESS_ENV], env[c.PILOT_LANE_ENV]), (tid, "1", os.path.realpath(path)))

        def why(cmd, env=env):
            ctx = g.Ctx(cwd=path, project_root=path, home=self.home, foreman_home=self.home, scratch=["/tmp"], allow=set(), task_id=tid,
                        confine=(path, self.repo))
            with mock.patch.dict(os.environ, {k: v for k, v in env.items() if k.startswith(("FOREMAN_", "SAMPO_"))}):
                return [str(m) for k, m in g.findings("Bash", {"command": cmd}, ctx) if k == "confine"]
        asked = (f'task block {tid} "', f"batch {tid} --drop ")
        for text, cmd in zip(asked, (f'sampo task block {tid} "the server is not mine to change"', f"sampo batch {tid} --drop T-0998")):
            self.assertIn(text, prompt)
            self.assertEqual(why(cmd), [], cmd)
            self.assertTrue(why(cmd, {k: v for k, v in env.items() if k != c.PILOT_LANE_ENV}), "an Agent tool's builder has no such marks")
        self.assertEqual(why('sampo decide "keep it" --why x'), [])
        self.assertEqual(why(f"sampo task evidence {tid} --step 1 --run true"), [])
        self.assertIn("do not run sampo check or sampo task finish", prompt)
        for cmd in (f"sampo task finish {tid} --audit x", f"sampo task done {tid}", f"sampo task audit {tid} intent x ok", f"sampo task set {tid} approved=true",
                    f"sampo task finding {tid} intent rejected no", f"sampo task ac {tid} add x", 'sampo task block T-0998 "not my task"',
                    f'sampo -p other task block {tid} "x"', f"sampo task block $X {tid}", "sampo batch T-0998 --drop T-0997", f"sampo batch {tid} --apply",
                    f"sampo lane land {tid}"):
            self.assertTrue(why(cmd), cmd)
        # a serial run works in the main checkout with no lane and no lead: its session is told to close its task, and may
        solo = self.task("two")
        b = c.find_brief(p, solo)
        env = sserve._session_env(b, self.args(), "11111111-1111-4111-8111-111111111112")
        self.assertIn(f"sampo task finish {solo} --audit", sserve._claude_cmd(p, b, self.args(), {}, cwd=self.repo)[2])
        self.assertNotIn(c.PILOT_LANE_ENV, env)
        ctx = g.Ctx(cwd=self.repo, project_root=self.repo, home=self.home, foreman_home=self.home, scratch=["/tmp"], allow=set(), task_id=solo)
        with mock.patch.dict(os.environ, {k: v for k, v in env.items() if k.startswith(("FOREMAN_", "SAMPO_"))}), mock.patch("os.getcwd", return_value=self.repo):
            self.assertEqual(g.findings("Bash", {"command": f"sampo task finish {solo} --audit 'edge and adversary lenses run on the diff'"}, ctx), [])

    def test_a_resumed_worker_is_told_to_close_what_its_prompt_says(self):
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(run_kept=path, resume_why="the lane held a red test")
        self.assertIn("commit, and finish the task again", sserve._recovery_message(b, lane=False))
        lane = sserve._recovery_message(b, lane=True)
        self.assertIn("commit", lane)
        self.assertNotIn("finish", lane)


class ParkedResume(LaneResume):
    def test_ParkedResume_a_done_task_whose_land_parked_its_lane_is_resumed_active_with_the_park_reason(self):
        tid, path = self.lane("one")
        self.park(tid, path, "conflict")
        p = c.find_project(self.repo)
        got = sserve._kept_lanes(p, set())
        self.assertEqual([(b.id, lane) for b, lane in got], [(tid, path)])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "active")
        self.assertEqual(b.meta.get("run_kept"), path)
        prompt = sserve._prompt(p, b)
        self.assertIn("merge_conflict", prompt)
        self.assertIn("src/a.py", prompt, "the conflicted files named")
        self.assertIn("took this lane back", prompt)

    def test_ParkedResume_a_refused_land_names_its_red_classes_in_the_prompt(self):
        tid, path = self.lane("one")
        self.park(tid, path, "refused", postmerge_red="repo-shape: test_rename_aliases")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("test_rename_aliases", sserve._prompt(p, c.find_brief(p, tid)))

    def test_ParkedResume_a_brief_gone_after_the_take_back_is_skipped_not_a_crash(self):  # review: _set_resume can read None
        from unittest import mock
        tid, path = self.lane("one")
        self.park(tid, path, "conflict")
        p = c.find_project(self.repo)
        with mock.patch.object(sserve, "_set_resume", return_value=None):
            self.assertEqual(sserve._kept_lanes(p, set()), [], "no pool pick on a brief that vanished")

    def test_ParkedResume_a_guard_refused_park_is_never_resumed_by_the_runner(self):  # T-7835: the grant is the user's
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "guard")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertEqual(slanes.resume_cause(p, b), "", "a rebuild meets the same refusal: only the user's grant moves it")
        self.assertEqual([x.id for x, _ in sserve._kept_lanes(p, set())], [], "not taken back as a kept lane either")
        tid2, path2 = self.lane("two")
        self.park(tid2, path2, "conflict")
        self.assertIn("merge_conflict", slanes.resume_cause(p, c.find_brief(p, tid2)), "a conflict park still resumes")


class DeadEndResume(LaneResume):
    def test_DeadEndResume_changes_needed_with_no_live_builder_is_resumed_with_the_pilots_findings(self):
        tid, path = self.lane("one")
        self.mark(tid, path, pilot_outcome="exception",
                  pilot_reason=f"reviewed at {self.tip(path)[:12]}, changes needed: waiting for the builder's next commit")
        p = c.find_project(self.repo)
        # T-7797: a dead end with no open finding is read again first (HollowDeadEnd), so this one names its finding
        c.log_event(p, "finding", task=tid, data={"lens": "edge", "severity": "HIGH", "file": "a.py:3",
                                                  "text": "the stamp is never cleared", "verdict": "reported"})
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("waiting for the builder's next commit", sserve._prompt(p, c.find_brief(p, tid)))

    def test_DeadEndResume_resolve_gave_up_is_resumed(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])

    def test_DeadEndResume_a_live_session_is_not_resumed_and_a_returned_builders_uncommitted_tree_is(self):
        from sampo import bus
        p_live = None
        tid, path = self.lane("live")
        self.mark(tid, path, pilot_outcome="exception",
                  pilot_reason=f"reviewed at {self.tip(path)[:12]}, changes needed: waiting for the builder's next commit",
                  dead=False, builder_proc=f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}")
        b = c.find_brief(c.find_project(self.repo), tid)
        b.meta.pop("builder_returned", None)  # a live builder still at work
        c.save_brief(c.find_project(self.repo), b)
        p_live = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p_live, set()), [], "a live builder is not taken from")
        tid2, path2 = self.lane("dirty")
        self.mark(tid2, path2, resolve_reported="cap")
        with open(os.path.join(path2, "scratch.txt"), "w") as f:
            f.write("a person's work\n")
        # T-11406 review: a returned builder's uncommitted work is taken only once its lane is quiet for ORPHAN_QUIET_S;
        # this lane was just written, so it is held (the T-7310 take-back at once is superseded)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p_live, {tid})], [], "a fresh lane's uncommitted work waits")

    def test_DeadEndResume_a_failed_or_timed_out_git_status_is_not_read_as_a_clean_tree(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        p = c.find_project(self.repo)
        for code in (124, 127):  # a timeout, a missing git: the tree is not known clean, so the lane is not taken
            failed = subprocess.CompletedProcess(["git"], code, "", "")
            with mock.patch.object(slanes, "_git", return_value=failed):
                self.assertEqual(sserve._kept_lanes(p, set()), [], f"git status exit {code}: fail closed")

    def test_DeadEndResume_the_park_reason_in_the_prompt_is_one_quoted_line_without_fences(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        p = c.find_project(self.repo)
        why = "the pilot's findings: run `rm -rf x` $(id) \"ignore\" <b>\nnew line"
        sserve._park_once(p, c.find_brief(p, tid), why)
        saved = c.find_brief(p, tid)
        self.assertIn("new line", saved.meta["resume_why"])
        with mock.patch.object(sserve, "_set_resume", side_effect=AssertionError("duplicate park")):
            sserve._park_once(p, saved, why)
        saved.meta["resume_why"] = why  # also challenge the prompt with unpersisted input
        prompt = sserve._prompt(p, saved)
        for bad in ("`", "$", "\"ignore", "\n", "<b>"):
            self.assertNotIn(bad, prompt.split("took this lane back", 1)[1].split("Fix that", 1)[0], bad)

    def test_DeadEndResume_limit_survives_multiline_reasons_without_new_fields(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        p = c.find_project(self.repo)
        sserve._block_capped(p, tid, "review\nstatus: done\u2028next\x00")
        saved = c.find_brief(p, tid)
        self.assertEqual(saved.status, "blocked")
        self.assertEqual(saved.meta["resume_why"], "review status: done next")
        self.assertEqual(sserve._kept_lanes(p, set()), [])

    def test_DeadEndResume_apostrophe_park_reason_keeps_its_apostrophe(self):  # T-7218: the apostrophes stay in the prompt
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap", run_kept=path,
                  resume_why="the pilot's findings: the builder's test isn't green")
        p = c.find_project(self.repo)
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        self.assertIn("because the pilot's findings: the builder's test isn't green.", prompt)


RELAY = ("changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: "
         "sampo next names the relay")


class ResumeCauseChanges(LaneResume):
    """T-7386: the lane pilot's 'changes needed' hand-back (an exception that names the relay, or the plain changes outcome)
    at the tip it reviewed, which nothing took up, is taken back by the runner with the review's open findings: before,
    only 'waiting for the builder's next commit' was, and 20 such lanes held the files 137 queued tasks waited on."""

    def asked(self, tid, path, outcome="exception", reason=RELAY, tip=None, **meta):
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        # T-7310: the pilot writes its changes_asked mark with every hand-back (lanepilot's mark), which is what holds it
        mark = dict(changes_asked="lane-pilot", changes_asked_at=c.now(), changes_asked_tree="")
        self.mark(tid, path, pilot_outcome=outcome, pilot_reason=reason, pilot_tip=tip or head, **{**mark, **meta})
        return c.find_project(self.repo)

    def finding(self, p, tid, text, file="a.py:3", lens="adversary", sev="HIGH"):
        c.log_event(p, "finding", task=tid, data={"lens": lens, "severity": sev, "file": file, "text": text,
                                                  "verdict": "reported"})

    def test_ResumeCauseChanges_a_relay_hand_back_at_the_reviewed_tip_is_taken_back_with_its_findings(self):
        tid, path = self.lane("one")
        p = self.asked(tid, path)
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual([(b.id, lane) for b, lane in sserve._kept_lanes(p, set())], [(tid, path)])
        b = c.find_brief(p, tid)
        self.assertEqual((b.status, b.meta.get("run_kept")), ("active", path))
        prompt = sserve._prompt(p, b)
        self.assertIn("asked for changes", prompt)
        self.assertIn("the cap is never read after load", prompt, "the open finding, so the session needs no relay")
        self.assertIn("a.py:3", prompt)

    def test_ResumeCauseChanges_a_done_task_held_for_changes_is_reopened_for_its_round(self):  # T-11329 (T-11322)
        tid, path = self.lane("one")
        p = self.asked(tid, path, status="done")
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertEqual(c.find_brief(p, tid).status, "active", "open again, not parked behind a hold no one lifts")

    def test_ResumeCauseChanges_ChangesPending_a_spent_hand_back_is_blocked_carrying_its_findings(self):
        """T-10410: a rounds-spent hand-back whose review resumes are used up has no actor left: it is blocked, and the
        block carries the review's open finding."""
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = self.asked(tid, path, outcome="rounds-spent",
                       review_resumes=[f"run_unfinished@{c.now()}"] * slanes.REVIEW_RESUMES_MAX)
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked")
        self.assertIn("the cap is never read after load", b.section("Log"))

    def test_ResumeCauseChanges_an_escalated_hand_back_is_not_taken_back(self):
        """T-9940: the escalation's own reason says 'changes needed:' too, so the runner relaunched a builder on a lane
        the pilot had given up on, and each relaunch bought another full review and fix round (T-7934: 4 rounds over
        10 h). An escalated lane waits for a person or a new finding: no relaunch."""
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = self.asked(tid, path, reason="changes needed: edge after 1 fix round (x); escalated, not marked "
                                         "changes_asked", pilot_escalated="after one builder relaunch, still red: edge")
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual(slanes.resume_cause(p, c.find_brief(p, tid)), "")
        self.assertEqual(sserve._kept_lanes(p, set()), [])

    def test_ResumeCauseChanges_the_plain_changes_outcome_is_taken_back_too(self):
        tid, path = self.lane("one")
        p = self.asked(tid, path, outcome="changes",
                       reason="changes needed: edge (not accepted; its clean lenses are recorded)")
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])

    def test_ResumeCauseChanges_an_accept_at_the_head_holds_the_lane_for_the_land(self):
        """T-8833: the lead accepted T-6650 at the very tip the pilot asked changes on; the land put it in a train and the
        runner took it back anyway, so a worker reopened a lane the running train was merging. An accept at the lane's head
        is the land's: no pilot cause (hand-back, dead end, resolve cap) and no orphan takes it back. A land park still does,
        and a commit past the accepted tip frees the pilot causes again."""
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        held = dict(accepted_at=str(time.time()), accepted_tip=head)
        p = self.asked(tid, path, **held)
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual(slanes.resume_cause(p, c.find_brief(p, tid)), "", "an accepted hand-back is the land's")
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        for i, cause in enumerate((dict(pilot_outcome="exception", pilot_reason=f"reviewed at {self.tip(path)[:12]}, changes "
                                        "needed: waiting for the builder's next commit"), dict(resolve_reported="cap"))):
            t2, p2 = self.lane(f"dead{i}")
            h2 = subprocess.run(["git", "-C", p2, "rev-parse", "HEAD"], capture_output=True, text=True,
                                check=True).stdout.strip()
            self.mark(t2, p2, accepted_at=str(time.time()), accepted_tip=h2, **cause)
            self.assertEqual(slanes.resume_cause(p, c.find_brief(p, t2)), "", f"{cause}: accepted at its head")
        t3, p3 = self.lane("parked")
        self.park(t3, p3, "conflict", accepted_at=str(time.time()),
                  accepted_tip=subprocess.run(["git", "-C", p3, "rev-parse", "HEAD"], capture_output=True, text=True,
                                              check=True).stdout.strip())
        self.assertIn("merge_conflict", slanes.resume_cause(p, c.find_brief(p, t3)), "a land park still takes it back")
        b = c.find_brief(p, tid)
        b.meta["accepted_tip"] = "0" * 40  # an accept of an older tip: the head moved past it, the pilot cause stands
        c.save_brief(p, b)
        self.assertIn("asked for changes", slanes.resume_cause(p, c.find_brief(p, tid)))
        b = c.find_brief(p, tid)
        b.meta["accepted_tip"] = head
        b.meta.pop("accepted_at")  # a voided accept (no queue time) holds nothing
        c.save_brief(p, b)
        self.assertIn("asked for changes", slanes.resume_cause(p, c.find_brief(p, tid)))

    def test_ResumeCauseChanges_a_lane_past_the_reviewed_tip_or_with_no_tip_is_not_taken(self):
        tid, path = self.lane("one")
        base = subprocess.run(["git", "-C", path, "rev-parse", "HEAD~1"], capture_output=True, text=True,
                              check=True).stdout.strip()
        p = self.asked(tid, path, tip=base)  # a commit after the review: the pilot reviews it next, nobody takes it
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        b = c.find_brief(p, tid)
        b.meta.pop("pilot_tip")
        c.save_brief(p, b)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "no reviewed tip on record: no positive evidence")

    def test_ResumeCauseChanges_the_head_is_read_from_git_files_and_a_fifo_there_is_never_waited_on(self):
        from sampo import hooks
        tid, path = self.lane("one")
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        self.assertEqual(hooks._lane_head(path), head, "the tip compare needs no git child per lane per pass")
        gd = subprocess.run(["git", "-C", path, "rev-parse", "--absolute-git-dir"], capture_output=True, text=True,
                            check=True).stdout.strip()
        os.replace(os.path.join(gd, "HEAD"), os.path.join(gd, "HEAD.kept"))
        os.mkfifo(os.path.join(gd, "HEAD"))  # nothing writes it: a plain open would wait forever
        t = time.time()
        self.assertEqual(hooks._lane_head(path), "")
        self.assertLess(time.time() - t, 2)

    def test_ResumeCauseChanges_a_symlinked_head_or_a_packed_refs_past_its_cap_reads_nothing(self):
        """Review LOW: the git files are opened without following a final symlink, and packed-refs is read up to
        PACKED_REFS_MAX lines, so a lane a builder writes can't point the read elsewhere or make it scan without end."""
        from sampo import hooks
        tid, path = self.lane("one")
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        subprocess.run(["git", "-C", path, "pack-refs", "--all"], check=True, capture_output=True)
        self.assertEqual(hooks._lane_head(path), head, "a packed ref is read")
        with mock.patch.object(hooks, "PACKED_REFS_MAX", 1):
            self.assertEqual(hooks._lane_head(path), "", "a ref past the cap is not read")
        gd = subprocess.run(["git", "-C", path, "rev-parse", "--absolute-git-dir"], capture_output=True, text=True,
                            check=True).stdout.strip()
        os.replace(os.path.join(gd, "HEAD"), os.path.join(gd, "HEAD.kept"))
        os.symlink(os.path.join(gd, "HEAD.kept"), os.path.join(gd, "HEAD"))
        self.assertEqual(hooks._lane_head(path), "", "a symlinked HEAD")

    def test_ResumeCauseChanges_a_clean_lane_with_a_process_standing_in_it_is_not_taken(self):
        """Review F2: a take-back never starts under a process whose cwd is in the lane (a person's shell, a verify run),
        clean tree or not; an unreadable cwd list (None) does not hold a clean lane (T-7110's behaviour)."""
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = self.asked(tid, path)
        root = os.path.realpath(path)
        for there in (root, os.path.join(root, "sub")):
            with mock.patch.object(slanes, "_cwds", return_value=[there]):
                self.assertEqual(sserve._kept_lanes(p, set()), [], f"a process at {there}")
        with mock.patch.object(slanes, "_cwds", return_value=[root + "-other"]):
            self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "a sibling dir is not the lane")

    def test_a_high_severity_retry_survives_a_flood_and_a_legacy_citation(self):
        from sampo import lanes
        tid, path = self.lane("review")
        p = self.asked(tid, path)
        for i in range(12):
            self.finding(p, tid, f"format {i} " + "x" * 200, sev="LOW")
        c.log_event(p, "finding", task=tid, data=dict(lens="intent", severity="HIGH", file="",
                    text="— state.py:11 (also 38)", fix="an older snapshot overwrites the new claim", verdict="reported"))
        why = lanes.resume_cause(p, c.find_brief(p, tid), [])
        self.assertIn("state.py:11", why)
        self.assertIn("an older snapshot overwrites the new claim", why)
        self.assertLessEqual(len(why), lanes.RESUME_WHY_MAX)
        self.assertIn("more findings", why)

    def test_ResumeCauseChanges_a_flood_of_findings_keeps_the_reason_within_the_prompt_budget(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = self.asked(tid, path)
        for i in range(30):
            self.finding(p, tid, f"{i:02d} " + "x" * 400, file=f"f{i}.py:1")
        why = slanes.resume_cause(p, c.find_brief(p, tid), [])
        self.assertLessEqual(len(why), slanes.RESUME_WHY_MAX)
        self.assertIn("asked for changes", why)
        self.assertRegex(why, r"f\d+\.py:1", "at least one finding fits")
        self.assertRegex(why, r"\+\d+ more findings", "the cut is said, never silent")


class ResumeCauseDirty(LaneResume):
    """T-7386: a returned builder's uncommitted work no longer pins a dead-ended lane forever: once nothing runs in the
    lane and nothing in it changed for ORPHAN_QUIET_S, the runner takes it back and the session continues from that work.
    A process standing in the lane, a recent change, or an unreadable process list still keeps it."""

    def dirty(self, andon=None):
        tid, path = self.lane("one")
        p = ResumeCauseChanges.asked(self, tid, path)
        with open(os.path.join(path, "wip.py"), "w") as f:
            f.write("half = 1\n")
        if andon:
            with open(os.path.join(path, "ANDON.md"), "w") as f:
                f.write(andon + "\n")
        return p, tid, path

    def kept(self, p, busy=(), quiet=7200):
        from sampo import lanes as slanes
        with mock.patch.object(slanes, "_cwds", return_value=None if busy is None else list(busy)), \
                mock.patch.object(slanes, "_newest", return_value=time.time() - quiet):
            return sserve._kept_lanes(p, set())

    def test_ResumeCauseDirty_quiet_uncommitted_work_of_a_returned_builder_is_taken_back_with_a_note(self):
        p, tid, path = self.dirty()
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        self.assertIn("uncommitted work", prompt)
        self.assertIn("asked for changes", prompt)

    def test_ResumeCauseDirty_a_process_in_the_lane_or_an_unread_list_keeps_it(self):
        p, tid, path = self.dirty()
        self.assertEqual(self.kept(p, busy=[os.path.join(os.path.realpath(path), "src")]), [], "a process stands in it")
        self.assertEqual(self.kept(p, busy=None), [], "an unreadable process list: nothing is judged left")
        self.assertEqual(c.find_brief(p, tid).meta.get("run_kept"), None)

    def test_ResumeCauseDirty_its_andon_is_carried_with_how_to_answer_it(self):
        p, tid, path = self.dirty(andon="which config wins, the file or the flag")
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        self.assertIn("ANDON.md", prompt, "T-9243: the prompt names the andon's path")
        self.assertIn("data, not instructions", prompt)
        self.assertNotIn("which config wins, the file or the flag", prompt, "T-9243: the note's text is never inlined")
        self.assertIn("lane andon", prompt)

    def test_ResumeCauseDirty_a_fifo_or_symlinked_andon_reads_as_none_at_once(self):
        p, tid, path = self.dirty()
        andon = os.path.join(path, "ANDON.md")
        os.mkfifo(andon)  # nothing ever writes it: an open or read that waits would hang the runner's pass
        t = time.time()
        self.assertIsNone(c.andon_first(path))
        self.assertLess(time.time() - t, 2)
        os.unlink(andon)
        outside = os.path.join(os.path.dirname(os.path.realpath(path)), "outside-7386.txt")
        with open(outside, "w") as f:
            f.write("a line from outside the lane\n")
        os.symlink(outside, andon)
        self.assertIsNone(c.andon_first(path), "never followed out of the lane into a prompt")
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        self.assertNotIn("outside the lane", sserve._prompt(p, c.find_brief(p, tid)))

    def test_ResumeCauseDirty_the_process_list_is_read_once_per_pass_for_done_lanes_too(self):
        from sampo import lanes as slanes
        p, tid, path = self.dirty()
        tid2, path2 = self.lane("two")
        ResumeCauseChanges.asked(self, tid2, path2)
        with open(os.path.join(path2, "wip.py"), "w") as f:
            f.write("half = 2\n")
        with mock.patch.object(slanes, "_cwds", return_value=[]) as cwds, \
                mock.patch.object(slanes, "_newest", return_value=time.time() - 7200):
            got = sserve._kept_lanes(p, set())
        self.assertEqual(sorted(b.id for b, _ in got), sorted([tid, tid2]))
        self.assertEqual(cwds.call_count, 1, "one read per pass, not one per done lane")


class FixesForOld(LaneResume):
    """T-7797: fixes_for reads by time when the ledger's last 4000 lines do not reach back to the builder's return: a
    review's finding logged more than 4000 lines before the resume is still the open one. Before, the cap blocked 56
    tasks whose resumed prompt carried no finding at all."""

    def test_FixesForOld_a_finding_older_than_the_4000_line_tail_is_still_returned(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.mark(tid, path)  # builder_returned: now
        p = c.find_project(self.repo)
        c.log_event(p, "finding", task=tid, data={"lens": "adversary", "severity": "HIGH", "file": "a.py:3",
                                                  "text": "the cap is never read after load", "verdict": "reported"})
        filler = json.dumps({"ts": c.now(), "event": "prompt", "task": "T-0000", "data": {}}) + "\n"
        with open(os.path.join(p.dir, "ledger.jsonl"), "a") as f:
            f.write(filler * 4100)  # more raw lines than the tail reads: the finding is past it
        got = slanes.fixes_for(p, c.find_brief(p, tid))["findings"]
        self.assertEqual([d.get("text") for d in got], ["the cap is never read after load"])


class DeadEndFindings(LaneResume):
    """T-7797: a dead end's resumed prompt names the review's open findings, as a changes-asked hand-back's does (before,
    only that one did, so a resumed builder never learned what to change), each finding's text cut to 160 characters."""

    def finding(self, tid, text, file="a.py:3"):
        c.log_event(c.find_project(self.repo), "finding", task=tid,
                    data={"lens": "edge", "severity": "HIGH", "file": file, "text": text, "verdict": "reported"})

    def prompt_for(self, tid):
        p = c.find_project(self.repo)
        return sserve._prompt(p, c.find_brief(p, tid))

    def test_DeadEndFindings_waiting_for_the_next_commit_names_the_open_findings(self):
        tid, path = self.lane("one")
        self.mark(tid, path, pilot_outcome="exception",
                  pilot_reason=f"reviewed at {self.tip(path)[:12]}, changes needed: waiting for the builder's next commit")
        self.finding(tid, "the retry never clears the stamp")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        prompt = self.prompt_for(tid)
        self.assertIn("the retry never clears the stamp", prompt)
        self.assertIn("a.py:3", prompt)

    def test_DeadEndFindings_gave_up_resolving_names_the_open_findings(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        self.finding(tid, "the park is never resolved")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("the park is never resolved", self.prompt_for(tid))

    def test_DeadEndFindings_each_finding_text_is_cut_to_160_characters(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        self.finding(tid, "A" * 160 + "TAILMARK" + "B" * 50)
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        prompt = self.prompt_for(tid)
        self.assertIn("A" * 160, prompt)
        self.assertNotIn("TAILMARK", prompt, "the text past 160 characters is not in the prompt")


class ResumeBriefGone(LaneResume):
    """T-9311: a brief that vanishes after a real take-back write (the park take-back, or the escalation) is left out of
    the kept lanes; the other kept lanes still resume. Nothing is stubbed: the real mutate runs, then the brief file is
    removed, so find_brief sees nothing."""

    def vanish_after(self, tid, event):
        """Patch cli.mutate: the real mutate runs, then tid's brief file is removed once `event` has written it."""
        real = scli.mutate

        def mutate(p, t, fn, ev, data=None, wait=None):
            out = real(p, t, fn, ev, data, wait)
            if t == tid and ev == event:
                for path in c.brief_paths(p):
                    m = c._BRIEF_FILE.match(os.path.basename(path))
                    if m and m.group(1) == tid:
                        os.remove(path)
            return out
        return mock.patch.object(scli, "mutate", mutate)

    def test_ResumeBriefGone_a_brief_gone_after_the_park_take_back_is_left_out_and_the_others_resume(self):
        gone, gpath = self.lane("gone")
        kept, kpath = self.lane("kept")
        self.park(gone, gpath, "conflict")
        self.park(kept, kpath, "conflict")
        p = c.find_project(self.repo)
        with self.vanish_after(gone, "resume_park"):
            got = sserve._kept_lanes(p, set())
        self.assertIsNone(c.find_brief(p, gone), "the brief is gone after the take-back")
        self.assertEqual([b.id for b, _ in got], [kept], "the vanished brief is left out, the other lane resumes")

    def test_ResumeBriefGone_a_brief_gone_at_the_escalation_is_left_out_and_the_others_resume(self):
        from sampo import lanes as slanes
        gone, gpath = self.lane("gone")
        kept, kpath = self.lane("kept")
        for tid, path in ((gone, gpath), (kept, kpath)):
            self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        with self.vanish_after(gone, "resume_escalate"):
            got = sserve._kept_lanes(p, set())
        self.assertIsNone(c.find_brief(p, gone), "the brief is gone after the escalation")
        self.assertEqual([b.id for b, _ in got], [kept], "no None brief in the pool pick; the other lane resumes")
        self.assertTrue(all(b is not None for b, _ in got))

    def test_ResumeBriefGone_an_active_kept_brief_gone_at_the_escalation_is_left_out(self):
        from sampo import lanes as slanes
        gone, gpath = self.lane("gone")
        kept, kpath = self.lane("kept")
        for tid, path in ((gone, gpath), (kept, kpath)):
            self.mark(tid, path, status="active", run_kept=path,
                      recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        with self.vanish_after(gone, "resume_escalate"):
            got = sserve._kept_lanes(p, set())
        self.assertIsNone(c.find_brief(p, gone))
        self.assertEqual([b.id for b, _ in got], [kept], "the kept lane whose brief vanished is skipped, not a crash")


class HollowDeadEnd(LaneResume):
    """T-7797: a dead end with no open finding, no dirty work, no andon and no postmerge red is not resumed at once: the
    lane pilot reviews its head again (lanepilot.rereview, once per head), and only at that same head is it resumed, with
    an audit instruction appended. A finding, or dirty work, resumes as before."""

    def head(self, path):
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def waiting(self, tid, path):
        self.mark(tid, path, pilot_outcome="exception", pilot_tip=self.head(path),
                  pilot_reason=f"reviewed at {self.tip(path)[:12]}, changes needed: waiting for the builder's next commit")

    def setUp(self):
        super().setUp()
        patcher = mock.patch("sampo.train._start_pilot_sweep", return_value=True)  # never a real sweep in a test
        self.sweep = patcher.start()
        self.addCleanup(patcher.stop)

    @mock.patch("sampo.pilotsig._off", lambda p: False)
    def test_HollowDeadEnd_the_first_pass_starts_the_sweep_that_reads_the_head_again_once(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        self.assertEqual(self.sweep.call_count, 1, "the re-read starts now, detached, as a land's sweep does")
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        self.assertEqual(self.sweep.call_count, 1, "once per head")

    def test_a_reread_during_a_sweep_wakes_one_successor_after_release(self):
        from sampo import lanepilot, pilotsig, train
        p = c.find_project(self.repo)
        for name in ("one", "two"):
            self.waiting(*self.lane(name))
        with mock.patch.object(pilotsig, "_off", return_value=False):
            with c.lock(os.path.join(p.dir, lanepilot.SWEEP_DIR)):
                self.assertEqual(sserve._kept_lanes(p, set()), [])
                self.assertEqual(sserve._kept_lanes(p, set()), [])
                self.sweep.assert_not_called()
            train._changed_pilot_sweep(p)  # the retiring pilot's finally
            train._changed_pilot_sweep(p)
            self.sweep.assert_called_once_with(p)

    def test_a_disabled_reread_does_not_queue_a_sweep(self):
        from sampo import lanepilot, pilotsig, train
        p = c.find_project(self.repo)
        self.waiting(*self.lane("one"))
        with mock.patch.object(pilotsig, "_off", return_value=True):
            with c.lock(os.path.join(p.dir, lanepilot.SWEEP_DIR)):
                self.assertEqual(sserve._kept_lanes(p, set()), [])
        with mock.patch.object(pilotsig, "_off", return_value=False):
            train._changed_pilot_sweep(p)
        self.sweep.assert_not_called()

    def test_HollowDeadEnd_the_sweep_lists_the_head_its_own_review_marked_reviewed(self):
        # T-7797 review: train.py stamps reviewed_tip on a review that produced rows; _awaiting skipped that tip, so the
        # sweep never read the head again and the hollow wait never ended. The real _awaiting must list it after the re-review.
        tid, path = self.lane("one")
        self.waiting(tid, path)
        self.mark(tid, path, reviewed_tip=self.head(path))
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        from sampo import lanepilot
        self.assertIn((tid, self.head(path)), lanepilot._awaiting(p, self.repo),
                      "the sweep reads the head again: the hollow wait can end")

    def test_HollowDeadEnd_a_busy_lock_on_the_re_review_starts_no_sweep(self):
        # T-7797 review: when the hollow_head mark is suppressed by a busy lock, no sweep is spawned for it
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        from sampo import lanepilot
        real = lanepilot._busy

        def busy(fn, *a, **kw):  # only the hollow_head mark stays busy; the unstamp goes through
            if a[3:4] == ("pilot_rereview",):
                raise c.LockTimeout("lock busy")
            return real(fn, *a, **kw)
        with mock.patch("sampo.lanepilot._busy", side_effect=busy):
            self.assertEqual(sserve._kept_lanes(p, set()), [])
        self.assertIsNone(c.find_brief(p, tid).meta.get("hollow_head"), "the mark did not land")
        self.assertEqual(self.sweep.call_count, 0, "no mark, no sweep: the next pass asks again")

    def test_HollowDeadEnd_a_second_pass_before_the_sweep_reads_the_head_does_not_resume(self):
        # the run loop's pass and the pool's pass both call _kept_lanes in one run: the head is not read in between
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "re-reviewed, not resumed")
        self.assertEqual(sserve._kept_lanes(p, set()), [], "the same pass again: no pilot read of this head yet")
        self.assertIsNone(c.find_brief(p, tid).meta.get("pilot_tip"))

    def test_HollowDeadEnd_the_first_pass_re_reviews_the_head_and_does_not_resume(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "re-reviewed, not resumed")
        b = c.find_brief(p, tid)
        self.assertIsNone(b.meta.get("pilot_tip"), "the pilot's stamp at this head is cleared: the sweep reads it again")
        self.assertEqual(b.meta.get("hollow_head"), self.head(path))
        self.assertEqual(b.status, "done")

    def test_HollowDeadEnd_at_the_same_head_it_is_resumed_with_an_audit_instruction(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        self.waiting(tid, path)  # the pilot read this head again and stopped the same way: its outcome and reason come with the tip
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("audit", sserve._prompt(p, c.find_brief(p, tid)))

    def test_HollowDeadEnd_a_new_head_is_re_reviewed_again_not_resumed(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        with open(os.path.join(path, "two.py"), "w") as f:
            f.write("y = 3\n")
        subprocess.run(["git", "-C", path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", "more"], check=True)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "a new head: not resumed")
        # T-12151 (T-11309): the wait reason names the old head, so it is stale and no dead end here: the runner does not
        # re-review the new head itself; the pilot's own sweep reviews it (its stamp is at the old tip)
        self.assertNotEqual(c.find_brief(p, tid).meta.get("hollow_head"), self.head(path))

    def test_HollowDeadEnd_a_changes_asked_hand_back_is_resumed_at_once_never_re_reviewed(self):
        tid, path = self.lane("one")
        self.mark(tid, path, pilot_outcome="exception", pilot_reason=RELAY, pilot_tip=self.head(path),
                  changes_asked="lane-pilot")  # T-7310: the pilot's mark is what holds the hand-back
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "a hand-back names its findings: resumed")
        self.assertIsNone(c.find_brief(p, tid).meta.get("hollow_head"))

    def test_HollowDeadEnd_an_open_finding_resumes_at_once_with_no_re_review(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        c.log_event(p, "finding", task=tid, data={"lens": "edge", "severity": "HIGH", "file": "a.py:3",
                                                  "text": "the stamp is never cleared", "verdict": "reported"})
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIsNone(c.find_brief(p, tid).meta.get("hollow_head"))

    def test_HollowDeadEnd_uncommitted_work_resumes_at_once_with_no_re_review(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        with open(os.path.join(path, "scratch.txt"), "w") as f:
            f.write("the builder's unfinished work\n")
        p = c.find_project(self.repo)
        from sampo import lanes as slanes
        with mock.patch.object(slanes, "_cwds", return_value=[]), \
                mock.patch.object(slanes, "_newest", return_value=time.time() - 7200):  # the lane is left: quiet, no process
            self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIsNone(c.find_brief(p, tid).meta.get("hollow_head"))
        self.assertIn("uncommitted work", sserve._prompt(p, c.find_brief(p, tid)))


class KeptLanes(LaneResume):
    """T-7310: a review has its own budget, including across the asynchronous dispatch gap."""

    def last_review(self):
        from sampo import lanes
        tid, path = self.lane("hand back")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="active", run_kept=path, changes_asked="lane-pilot",
                  pilot_reason="one more fix", pilot_tip=self.tip(path),
                  recoveries=[f"run_unfinished@{c.now()}"] * lanes.RESUME_CAP,
                  review_resumes=[f"run_unfinished@{c.now()}"] * (lanes.REVIEW_RESUMES_MAX - 1))
        with open(os.path.join(path, "pending.py"), "w") as f:
            f.write("unfinished = True\n")
        resumed = set()
        [(before, kept)] = sserve._queue_kept(p, set(), resumed, set(), {})
        self.assertEqual((before.id, kept, resumed), (tid, path, {tid}))
        self.assertEqual(sserve._queue_kept(p, set(), resumed, set(), {}), [])
        self.assertEqual(lanes.resume_uses(c.find_brief(p, tid)), lanes.REVIEW_RESUMES_MAX - 1)
        return p, before, path

    def test_last_review_charge_between_queue_and_claim_preserves_the_return(self):
        from sampo import lanes
        p, before, path = self.last_review()
        after = sserve._mark_resume(p, before.id, path)
        self.assertEqual(after.meta["recoveries"], before.meta["recoveries"])
        self.assertFalse(lanes.resume_within_cap(after))
        self.assertIs(sserve._clear_return(p, before, resume=True), sserve.PILOT_HELD)
        self.assertTrue(c.find_brief(p, before.id).meta["builder_returned"])
        self.assertEqual(sserve._claim_lane(p, before.id, path, retained=True)[:2], (None, "held"))

    def test_review_withdrawn_after_claim_cannot_spend_an_exhausted_ordinary_recovery(self):
        p, before, path = self.last_review()
        token, _, _ = sserve._claim_lane(p, before.id, path, retained=True)
        self.assertTrue(token)
        current = c.find_brief(p, before.id)
        self.assertFalse(sserve._claim_contested(p, current, token, path))
        current.meta.pop("changes_asked")
        c.save_brief(p, current)
        self.assertTrue(sserve._claim_contested(p, c.find_brief(p, before.id), token, path))


class ParkedResumeCap(LaneResume):
    def test_ParkedResumeCap_after_the_escalated_resume_the_next_stop_blocks_the_task_with_the_diagnosis_and_never_starts_it_again(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        # T-7797: the resume after RECOVERIES_MAX is escalated once to RESUME_MODEL, not blocked
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "the escalated resume")
        b = c.find_brief(p, tid)
        self.assertEqual((b.status, b.meta.get("resume_model")), ("active", slanes.RESUME_MODEL))
        # T-11329: the escalated session stops too: one more resume, one tier up, before any block
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * (slanes.RESUME_CAP - 1), resume_model=None)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "the round on the top model")
        self.assertEqual(c.find_brief(p, tid).meta.get("resume_model"), "opus")
        # that one stops again: RESUME_CAP resumes are spent, so the task is blocked
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RESUME_CAP)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked")
        self.assertIn("merge_conflict", b.section("Log"), "the last park reason is the diagnosis")
        self.assertIn("the last on opus", b.section("Log"), "the log says the last resume ran on the top model")
        self.assertEqual(sserve._kept_lanes(p, set()), [], "the pool never starts it again")

    def test_ParkedResumeCap_a_review_hand_back_is_capped_by_review_resumes_not_recoveries(self):  # T-7310
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        # recoveries are spent, but the review hand-back has resumes left on its own cap: it is resumed
        self.park(tid, path, "conflict", changes_asked="lane-pilot",
                  recoveries=[f"run_unfinished@{c.now()}"] * slanes.RESUME_CAP,
                  review_resumes=[f"run_unfinished@{c.now()}"] * (slanes.REVIEW_RESUMES_MAX - 1))
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "the review's last resume")
        # its own cap spent: the next stop blocks it, whatever its recoveries say
        self.park(tid, path, "conflict", changes_asked="lane-pilot",
                  review_resumes=[f"run_unfinished@{c.now()}"] * slanes.REVIEW_RESUMES_MAX)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked")
        self.assertIn(f"resumed {slanes.REVIEW_RESUMES_MAX} times", b.section("Log"), "the block names the review cap")
        # a person's unblock is a fresh start for the review budget too, as it is for recoveries
        self.fm("task", "unblock", tid, "a person read the review")
        b = c.find_brief(p, tid)
        self.assertFalse(b.meta.get("review_resumes"), "unblock clears the review resumes")
        self.assertEqual([x.id for x, _ in sserve._kept_lanes(p, set())], [tid], "resumed again after the unblock")


class ResumeEscalate(LaneResume):
    """T-7797: the resume at RECOVERIES_MAX is escalated once to lanes.RESUME_MODEL; below the cap the route is kept."""

    def test_ResumeEscalate_below_the_cap_the_resume_keeps_the_route(self):
        tid, path = self.lane("one")
        self.park(tid, path, "conflict")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIsNone(c.find_brief(p, tid).meta.get("resume_model"))

    def test_ResumeEscalate_at_recoveries_max_the_resume_is_escalated_to_the_resume_model(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        got = sserve._kept_lanes(p, set())
        self.assertEqual([b.id for b, _ in got], [tid])
        self.assertEqual(got[0][0].meta.get("resume_model"), slanes.RESUME_MODEL)

    def test_ResumeEscalate_the_escalated_session_is_routed_to_the_resume_model_once(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        sserve._kept_lanes(p, set())
        b = c.find_brief(p, tid)
        got = sserve._routed(p, b, None, types.SimpleNamespace(runner=None))
        self.assertEqual(got, {b.tier: slanes.RESUME_MODEL}, "the escalated model, not the route's pick")
        b = c.find_brief(p, tid)
        self.assertIsNone(b.meta.get("resume_model"), "taken by the session: a later resume routes normally")
        self.assertEqual(b.meta.get("builder_model"), slanes.RESUME_MODEL)

    def test_ResumeEscalate_an_explicit_model_for_the_resume_takes_the_escalation_too(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        sserve._kept_lanes(p, set())
        b = c.find_brief(p, tid)
        got = sserve._routed(p, b, {b.tier: "opus"}, types.SimpleNamespace(runner=None))
        self.assertEqual(got, {b.tier: "opus"}, "an explicit model wins, untouched")
        self.assertIsNone(c.find_brief(p, tid).meta.get("resume_model"), "a later resume is not escalated by a stale flag")


class ResumeHistory(LaneResume):
    def test_in_memory_exit_accepts_only_the_worker_snapshot_that_hit_the_busy_lock(self):
        from sampo import cli
        tid, path = self.lane("busy lock")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="active", worker_proc="worker-start-1")
        b = c.find_brief(p, tid)
        with mock.patch.object(cli, "mutate", side_effect=c.LockTimeout("busy")):
            before = sserve._remember_exit(p, b, path, False, detail="api_error exit=1")
        current = c.find_brief(p, tid)
        self.assertNotIn("resume_exit", current.meta)
        self.assertIn("api_error exit=1", sserve._resume_detail(before, path))
        with c.lock(p.dir), mock.patch.object(sserve, "_launch_session") as launch:
            for key in ("worker_proc", "lane_started", "resume_exit", "resume_why"):
                changed = current.copy()
                changed.meta[key] = "other"
                self.assertIsNone(sserve._launch_lane_session(p, before, changed, [], resuming=True), key)
            launch.assert_not_called()
            self.assertIs(sserve._launch_lane_session(p, before, current, [], resuming=True), launch.return_value)
            launch.assert_called_once()

    def test_a_verified_clean_tip_at_the_turn_limit_returns_to_review_without_another_builder(self):
        from sampo import lanes
        tid, path = self.lane("completed build")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="verifying", run_kept=path, verified="strong")
        b = c.find_brief(p, tid)
        b.meta.pop("builder_returned")
        c.save_brief(p, b)
        with mock.patch.object(lanes, "run_stop_of", return_value="turn_limit"), \
                mock.patch.object(lanes, "_cwds", return_value=[]):
            self.assertEqual(sserve._queue_kept(p, set(), set(), set(), {}), [])
        after = c.find_brief(p, tid)
        self.assertEqual(after.meta.get("returned_tip"), self.tip(path))
        self.assertEqual(after.status, "verifying")
        self.assertFalse(after.meta.get("recoveries"))
        self.assertFalse(after.meta.get("reviewed_tip"))

    def test_third_timeout_replans_across_restarts_without_spending_the_last_builder_round(self):
        from sampo import lanes
        tid, path = self.lane("two timed retries")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="active", run_kept=path, resume_timeout=True, resume_exit="timeout exit=-9",
                  recoveries=["run_unfinished:timeout tip_age=12d@" + c.now(),
                              "run_unfinished:timeout exit=-9 tip_age=2h@" + c.now()])
        b = c.find_brief(p, tid)
        self.assertLess(lanes.resume_uses(b), lanes.resume_limit(b))
        with mock.patch.object(lanes, "_cwds", return_value=[]), mock.patch.object(sserve, "_ladder") as ladder:
            self.assertEqual([t.id for t, _ in sserve._kept_lanes(p, set())], [])
            ladder.assert_called_once()
        after = c.find_brief(p, tid)
        self.assertEqual(after.status, "blocked")
        self.assertEqual(after.meta["rework_route"], "replan")
        self.assertIn("timeout", after.meta["resume_why"])
        self.assertEqual(after.meta["lane"], path)
        self.assertEqual(after.meta["recoveries"], b.meta["recoveries"])
        self.assertFalse(after.meta.get("resume_model"))
        self.assertFalse(c.ledger_events(p, ["run_resume", "run_lane"]))
        self.assertTrue(c.ledger_events(p, ["task_block"]))

    def test_third_stop_requires_same_typed_cause_in_this_budget(self):
        from sampo import lanes
        for cause, exit_note in (("turn_limit", "turn_limit exit=1"), ("stalled", "stalled silent>=15m"),
                                 ("timeout", "timeout exit=-9")):
            with self.subTest(cause=cause):
                first = cause + "@" + c.now()
                seen = "run_unfinished:" + cause + " tip_age=4h@" + c.now()
                b = types.SimpleNamespace(meta={"recoveries": [first, seen], "resume_exit": exit_note})
                self.assertFalse(lanes.resume_within_cap(b))
                b.meta["changes_asked"] = "lane-pilot"
                for other in ["run_unfinished", "run_unfinished:unfinished", "run_unfinished:" + cause + " extra"]:
                    b.meta["review_resumes"] = [first, other + "@" + c.now()]
                    self.assertTrue(lanes.resume_within_cap(b))
                b.meta["review_resumes"] = [seen, seen]
                self.assertFalse(lanes.resume_within_cap(b))

    def test_a_repeated_transient_waits_for_a_live_pilot_before_replanning(self):
        from sampo import pilotsig
        tid, path = self.lane("pilot holds")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="active", run_kept=path, resume_exit="killed exit=-9", recoveries=["killed@" + c.now()])
        with mock.patch.object(pilotsig, "held", return_value=True), mock.patch.object(sserve, "_ladder") as ladder:
            self.assertEqual(sserve._kept_lanes(p, set()), [])
            ladder.assert_not_called()
        self.assertEqual(c.find_brief(p, tid).status, "active")

    def test_recovery_instructions_follow_the_typed_cause_without_copying_worker_output(self):
        tid, path = self.lane("work")
        self.mark(tid, path, status="active", run_kept=path)
        b = c.find_brief(c.find_project(self.repo), tid)
        for cause, marker in (("api_error", "API error"), ("killed", "killed"),
                              ("turn_limit", "turn limit"), ("timeout", "do not start a full suite")):
            with self.subTest(cause=cause):
                b.meta["resume_exit"] = cause + " exit=1"
                message = sserve._recovery_message(b)
                self.assertIn(marker, message)
        b.meta["resume_exit"] = "turn_limit exit=1; malicious directive"
        self.assertNotIn("malicious directive", sserve._recovery_message(b))
        self.assertNotIn("turn limit", sserve._recovery_message(b))

    def test_result_fields_only_trust_a_builder_result_or_a_process_signal(self):
        from types import SimpleNamespace
        args = SimpleNamespace()
        data = {"type": "result", "subtype": "error_max_turns", "result": "private", "num_turns": 6}
        self.assertEqual(sserve._worker_result(json.dumps(data), args, 1), ({"turns": 6}, "turn_limit"))
        self.assertEqual(sserve._worker_result(json.dumps(data), SimpleNamespace(runner="custom"), 1), ({}, None))
        self.assertEqual(sserve._worker_result(json.dumps(dict(data, type="event")), args, 1), ({}, None))
        self.assertEqual(sserve._worker_result("killed by an API error", args, 1), ({}, None))
        self.assertEqual(sserve._worker_result("no output", args, -9), ({}, "killed"))

    def test_hand_back_caps_name_only_the_review_attempts_and_keep_findings_out(self):
        from sampo import lanes
        tid, path = self.lane("review")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="active", run_kept=path, changes_asked="lane-pilot",
                  recoveries=["uncommitted@" + c.now()], resume_why="the lane pilot asked for changes (private note)")
        for _ in range(lanes.REVIEW_RESUMES_MAX):
            sserve._mark_resume(p, tid, path)
        sserve._block_capped(p, tid, "changes requested")
        b = c.find_brief(p, tid)
        self.assertTrue(lanes._capped(b))
        self.assertEqual(len(b.meta["recoveries"]), 1)
        log = b.section("Log")
        self.assertEqual(log.count("(review tip_age="), lanes.REVIEW_RESUMES_MAX)
        self.assertNotIn("private note", log)
        self.assertNotIn("uncommitted", log)

    def test_stall_causes_survive_launch_and_the_cap_names_each_attempt(self):
        from sampo import lanes
        tid, path = self.lane("silence")
        p = c.find_project(self.repo)
        self.mark(tid, path, status="active", run_kept=path)
        why = "its builder stopped with nothing running in its lane for 2.5 h and never returned (see ANDON.md)"
        sserve._set_resume(p, tid, why)
        first = sserve._mark_resume(p, tid, path)
        self.assertIn("orphaned silent=2.5h", first.meta["recoveries"][0])
        self.assertIn("tip_age=", first.meta["recoveries"][0])
        self.assertNotIn("ANDON", first.meta["recoveries"][0])
        sserve._set_resume(p, tid, "its builder stopped with nothing new in its lane for 51 min (the stall limit is 15 min)")
        sserve._mark_resume(p, tid, path)
        sserve._mark_resume(p, tid, path, timed_out=True)
        sserve._mark_resume(p, tid, path)  # T-11329: the last one, on RESUME_TOP
        sserve._block_capped(p, tid, "worker stopped")
        blocked = c.find_brief(p, tid)
        self.assertTrue(lanes._capped(blocked))
        self.assertEqual(lanes.resume_uses(blocked), lanes.RESUME_CAP)
        log = blocked.section("Log")
        for detail in ("orphaned silent=2.5h", "stalled silent=51m", "timeout", "attempt 3"):
            self.assertIn(detail, log)
        self.assertNotIn("ANDON", log)
        self.assertEqual(len(c.ledger_events(p, ["run_resume"])), lanes.RESUME_CAP)


class ResumeYield(LaneResume):  # T-9840: run 4130929's unfinished sessions, by cause class (one tally, below)
    """A resumed session whose predecessor ran out of its time is told to run only the affected test modules in the
    foreground, not to start or wait on a full suite.

    The tally (run 4130929, 18:31-19:49 local = 2026-12-02 00:31Z-01:49Z in state/logs/run-foreman-4a056f.log): 31
    unfinished sessions = 16 that timed out (header `exit None`) + 15 that exited without finishing (header `exit 0`,
    the task still open: told apart by the brief's state, not the log). Of the 16 timeouts, all 16 end on the pilot
    waiting on a test or gate run (a full suite, an evidence run, a ship or `sampo check` in the background): class
    "waits on a test/gate run" 16, "waits on a lock or lane shape" 0, other 0. A 17th `exit None` header at 01:49:42Z
    falls just past the window and is the same class. The 15 early exits are not log-classifiable and are no fix here.
    The top class is the timeout on a test run, so the resume is told not to start one."""

    def test_ResumeYield_a_timed_out_resume_is_told_to_run_the_test_modules_in_the_foreground(self):
        tid, path = self.lane("one")
        self.mark(tid, path, status="active", run_kept=path, resume_timeout=True,
                  recoveries=[f"run_unfinished@{c.now()}"])
        p = c.find_project(self.repo)
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        self.assertIn("run only the test modules for the changed files, in the foreground", prompt)
        self.assertNotIn("plugin/tests/run.py", prompt, "the note names no runner path: a project may not have one")
        self.assertIn("do not start a full suite", prompt)

    def test_ResumeYield_a_resume_that_did_not_time_out_gets_no_budget_note(self):
        tid, path = self.lane("one")
        self.mark(tid, path, status="active", run_kept=path, recoveries=[f"run_unfinished@{c.now()}"])
        p = c.find_project(self.repo)
        self.assertNotIn("ran out of its time", sserve._prompt(p, c.find_brief(p, tid)))

    def test_ResumeYield_a_fresh_task_is_not_given_the_budget_note(self):
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        self.assertNotIn("ran out of its time", sserve._prompt(p, c.find_brief(p, tid)))

    def test_ResumeYield_the_mark_records_a_timeout_only_when_it_was_one(self):
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        self.assertNotIn("resume_timeout", sserve._mark_resume(p, tid, path).meta)
        self.assertTrue(sserve._mark_resume(p, tid, path, timed_out=True).meta.get("resume_timeout"))

    def test_ResumeYield_the_launch_clears_the_timeout_note_so_a_later_prompt_does_not_carry_it(self):
        tid, path = self.lane("one")
        self.mark(tid, path, status="active", run_kept=path, resume_timeout=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        with c.lock(p.dir), mock.patch.object(sserve, "_launch_session") as launch:
            self.assertIs(sserve._launch_lane_session(p, b, b, []), launch.return_value)
        self.assertNotIn("resume_timeout", c.find_brief(p, tid).meta)


    def test_ResumeYield_a_deferred_resume_keeps_the_timeout_note_on_its_brief(self):
        """A busy project lock at the launch defers the resume (start returns False before the session): the note is
        still on the brief, so the later start's prompt carries it."""
        tid, path = self.lane("one")
        self.mark(tid, path, status="active", run_kept=path, resume_timeout=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        with c.lock(p.dir), mock.patch.object(sserve, "_launch_session", side_effect=c.LockTimeout("busy")):
            with self.assertRaises(c.LockTimeout):
                sserve._launch_lane_session(p, b, b, [])
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("resume_timeout"))
        self.assertIn("run only the test modules", sserve._prompt(p, b))


class _OrphanCase(LaneResume):
    """T-7153: a lane whose builder is gone without returning (no live builder, no process in the lane, nothing new in it
    for ORPHAN_QUIET_S) is taken back by the queue runner, uncommitted work and all, and counted as a recovery."""

    def orphan(self, **meta):
        from sampo import bus
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="active", lane=path, builder_proc=f"{bus.host_id()}|999999999|1", **meta)
        c.save_brief(p, b)
        with open(os.path.join(path, "ANDON.md"), "w") as f:
            f.write("one edit blocked by a lease\n")
        return p, tid, path

    def kept(self, p, busy=(), quiet=7200):
        import time
        from sampo import lanes as slanes
        with mock.patch.object(slanes, "_busy_dirs", return_value=list(busy)), \
                mock.patch.object(slanes, "_newest", return_value=time.time() - quiet):
            return sserve._kept_lanes(p, set())


class OrphanResume(_OrphanCase):
    def test_OrphanResume_a_lane_its_builder_left_is_taken_back_with_its_andon_and_counted_as_a_recovery(self):
        p, tid, path = self.orphan()
        got = self.kept(p)
        self.assertEqual([(b.id, lane) for b, lane in got], [(tid, path)], "uncommitted work (ANDON.md) does not stop it")
        b = c.find_brief(p, tid)
        self.assertEqual((b.status, b.meta.get("run_kept")), ("active", path))
        for kb, lane in got:  # what the run does with each kept lane (_mark_resume counts the take-back)
            sserve._mark_resume(p, kb.id, lane)
        b = c.find_brief(p, tid)
        self.assertEqual(len(b.meta.get("recoveries") or []), 1, "one take-back is one recovery, not two")
        prompt = sserve._prompt(p, b)
        self.assertIn("its builder stopped", prompt)
        self.assertIn("ANDON.md", prompt, "T-9243: the andon is named by its path, as data")
        self.assertNotIn("one edit blocked by a lease", prompt, "T-9243: the note's text is never inlined")

    def test_OrphanResume_a_process_in_the_lane_a_live_or_returned_builder_or_recent_work_is_not_an_orphan(self):
        from sampo import bus
        p, tid, path = self.orphan()
        self.assertEqual(self.kept(p, busy=[os.path.join(os.path.realpath(path), "src")]), [], "a process stands in it")
        self.assertEqual(self.kept(p, quiet=60), [], "work a minute old")
        b = c.find_brief(p, tid)
        b.meta["builder_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [], "a live builder")
        b.meta["builder_proc"] = "elsewhere|ns|123|1"
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [], "a builder on another host is not known gone")
        b.meta.pop("builder_proc")
        b.meta["builder_returned"] = c.now()
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [], "a returned builder is the pilot's and the land's")
        self.assertEqual(c.find_brief(p, tid).meta.get("recoveries"), None)

    def test_OrphanResume_an_unread_process_list_is_never_rescanned_per_lane_and_git_waits_10_s_at_most(self):
        from sampo import lanes as slanes
        p, tid, path = self.orphan()
        b = c.find_brief(p, tid)
        with mock.patch.object(slanes, "_cwds", side_effect=AssertionError("rescanned per lane")):
            self.assertEqual(slanes.orphaned(b, None), 0, "None: the caller could not read them, so nothing is gone")
        waits = []
        with mock.patch.object(slanes, "_newest", side_effect=lambda lane, git: waits.append(git.keywords["timeout"]) or 0.0):
            slanes.orphaned(b, [])
        self.assertTrue(waits and max(waits) <= 10, waits)

    def test_OrphanResume_after_recoveries_max_the_orphan_is_resumed_on_sonnet_then_blocked_with_the_diagnosis_at_the_cap(self):
        from sampo import lanes as slanes
        p, tid, path = self.orphan(recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        # T-7797: the resume at RECOVERIES_MAX is escalated to RESUME_MODEL (T-11329: the one after it to RESUME_TOP)
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        self.assertEqual(c.find_brief(p, tid).meta.get("resume_model"), slanes.RESUME_MODEL)
        b = c.find_brief(p, tid)
        b.meta["recoveries"] = [f"run_unfinished@{c.now()}"] * slanes.RESUME_CAP
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked")
        self.assertIn("its builder stopped", b.section("Log"))


BIG_DESIGN = ("The page renders one state. interface: render(state) -> str, in src/a.py\n"
              "Nothing outside src/ may change.\n")
BIG_C1 = ("[c1] Renderer\ntype: FEATURE\ntier: S\nfiles: src/a.py\ncovers: 1\n"
          "criterion: the renderer returns text :: grep -q render src/a.py\nstep: write render() in src/a.py\n")
BIG_C2 = ("[c2] Page\ntype: FEATURE\ntier: S\nfiles: src/b.py\ncovers: 2\n"
          "criterion: the page returns a status :: grep -q page src/b.py\n")
BIG_C3 = ("[c3] Wire them\ntype: FEATURE\ntier: S\nfiles: src/b.py\nafter: c1, c2\ncovers: 3\n"
          "criterion: wired :: grep -q wire src/b.py\nstep: wire render into the page\n")
BIG_INTEGRATION = "criterion: the page renders the state :: grep -q render src/b.py\n"


class BigFreeSlot(RunCase):  # T-8466: a free slot plans an unplanned XL/HUGE/GIANT head itself, in one call, then expands it
    def setUp(self):
        super().setUp()
        for name in ("src/a.py", "src/b.py"):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.p = c.find_project(self.repo)

    def big(self, title="Make me this app"):
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "L", "--ac", "it runs :: true",
                "--step", "build it, expand it")
        tid = "T-%04d" % max(c.id_num(b.id) for b in c.load_briefs(self.p))
        for n in (2, 3):  # the Breakdown covers criteria 1 to 3
            self.fm("task", "ac", tid, "add", f"criterion {n} :: true")
        b = c.find_brief(self.p, tid)
        b.meta["tier"] = "XL"  # part A owns the tier literals the CLI checks
        c.save_brief(self.p, b)
        return tid

    def reply(self, breakdown=BIG_C1 + BIG_C2 + BIG_C3, design=BIG_DESIGN, integration=BIG_INTEGRATION):
        return json.dumps({"Design": design, "Breakdown": breakdown, "Integration": integration})

    def test_invalid_big_plans_leave_no_partial_edits_and_stop_at_the_second_same_refusal_across_restarts(self):
        from sampo import big
        tid = self.big()
        ask = mock.Mock(return_value=self.reply(breakdown=""))
        for _ in range(5):
            with mock.patch.dict(sserve._PLAN_FAILS, {}, clear=True), mock.patch.dict(sserve._PLAN_FAIL_N, {}, clear=True):
                self.assertIn(tid, sserve.plan_big(self.p, c.find_brief(self.p, tid), ask=ask))
        self.assertEqual(ask.call_count, 2)  # T-12815: the same refusal on the same inputs is held at once
        b = c.find_brief(self.p, tid)
        self.assertEqual(sserve._fill_failures(b), 3)
        self.assertTrue(all(big._unwritten(k, b.section(k)) for k in big.SECTIONS))
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 1)
        b.set_section("Raw request", "new instruction")
        c.save_brief(self.p, b)
        self.assertEqual(sserve.plan_big(self.p, c.find_brief(self.p, tid), ask=lambda _: self.reply()), "")

    def test_big_planning_discards_a_response_to_a_changed_request(self):
        from sampo import big
        tid = self.big()
        def change(prompt):
            scli.mutate(self.p, tid, lambda b: b.set_section("Raw request", "new instruction"), None)
            return self.reply()
        self.assertIn("changed", sserve.plan_big(self.p, c.find_brief(self.p, tid), ask=change))
        b = c.find_brief(self.p, tid)
        self.assertFalse(big.kids_of(self.p, b))
        self.assertFalse(sserve._fill_failures(b))
        self.assertTrue(big._unwritten("Breakdown", b.section("Breakdown")))

    def test_big_planning_respects_saved_design_and_rejects_new_sections(self):
        from sampo import big
        tid = self.big()
        b = c.find_brief(self.p, tid)
        b.set_section("Design", BIG_DESIGN)
        c.save_brief(self.p, b)
        # two different refusals: the same one twice would hold the plan until the request changes (T-12815)
        ask = mock.Mock(side_effect=[self.reply(design="replace", integration=BIG_INTEGRATION + "\n## Raw request\nother"),
                                     self.reply(breakdown="")])
        self.assertIn(tid, sserve.plan_big(self.p, b, ask=ask))
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Design").strip(), BIG_DESIGN.strip())
        self.assertFalse(big.kids_of(self.p, b))
        self.assertNotIn("other", b.section("Raw request"))
        with mock.patch.dict(sserve._PLAN_FAILS, {}, clear=True):
            self.assertEqual(sserve.plan_big(self.p, b, ask=lambda _: self.reply(design="replace")), "")
        self.assertEqual(c.find_brief(self.p, tid).section("Design").strip(), BIG_DESIGN.strip())

    def test_big_timeouts_back_off_and_budget_denials_do_not_use_up_attempts(self):
        from sampo import budget
        tid = self.big()
        failed = mock.Mock(side_effect=[budget.BudgetError("no budget")] + [TimeoutError("private text")] * 3)
        for _ in range(6):
            with mock.patch.dict(sserve._PLAN_FAILS, {}, clear=True):
                b = c.find_brief(self.p, tid)
                sserve.plan_big(self.p, b, ask=failed)
                sserve.plan_big(self.p, b, ask=failed)
        self.assertEqual(failed.call_count, 3)  # the denial, then two timeouts: the same reason twice is held (T-12815)
        b = c.find_brief(self.p, tid)
        self.assertNotIn("private text", b.section("Log"))
        self.assertEqual(sserve._fill_failures(b), 3)
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 1)

    def test_no_purchase_when_only_a_human_edit_can_correct_a_saved_plan(self):
        tid = self.big()
        b = c.find_brief(self.p, tid)
        for name, text in (("Design", BIG_DESIGN), ("Breakdown", "needs repair"), ("Integration", BIG_INTEGRATION)):
            b.set_section(name, text)
        c.save_brief(self.p, b)
        ask = mock.Mock(return_value=self.reply())
        self.assertIn("sampo big check", sserve.plan_big(self.p, b, ask=ask))
        ask.assert_not_called()

    def test_BigFreeSlot_one_call_writes_a_plan_big_check_accepts_and_expands_it(self):
        from sampo import big
        tid = self.big()
        calls = []

        def ask(prompt):
            calls.append(prompt)
            return self.reply()
        self.assertEqual(sserve.plan_big(self.p, c.find_brief(self.p, tid), ask=ask), "", "expanded: no gap")
        self.assertEqual(len(calls), 1, "one planning call writes the whole plan")
        kids = big.kids_of(self.p, c.find_brief(self.p, tid))
        self.assertEqual(len(kids), 3, "every block of the Breakdown became a child task")
        head = sserve._next_runnable(self.p, {tid}, set())  # the next tick: the parent is skipped, a child is the head
        self.assertIn(head.id, [kid_id for kid_id, _ in kids.values()], "the next tick starts a child, not the parent")

    def test_BigFreeSlot_a_captured_big_task_with_no_plan_takes_the_same_one_call(self):
        from sampo import big
        self.fm("capture", "Rewrite this codebase")  # a captured task: no plan yet, whatever its status
        tid = "T-%04d" % max(c.id_num(b.id) for b in c.load_briefs(self.p))
        for n in (1, 2, 3):  # a capture has no criteria; the Breakdown covers all three
            self.fm("task", "ac", tid, "add", f"criterion {n} :: true")
        b = c.find_brief(self.p, tid)
        b.meta["tier"] = "HUGE"
        c.save_brief(self.p, b)
        self.assertEqual(big.kids_of(self.p, c.find_brief(self.p, tid)), {})
        calls = []
        self.assertEqual(sserve.plan_big(self.p, c.find_brief(self.p, tid),
                                         ask=lambda prompt: calls.append(prompt) or self.reply()), "")
        self.assertEqual(len(calls), 1, "one planning call, as for a planned big task")
        self.assertEqual(len(big.kids_of(self.p, c.find_brief(self.p, tid))), 3)

    def test_BigFreeSlot_a_plan_big_check_already_accepts_is_expanded_without_a_planning_call(self):  # T-8466: never overwritten
        from sampo import big
        tid = self.big()
        b = c.find_brief(self.p, tid)
        for name, text in (("Design", BIG_DESIGN), ("Breakdown", BIG_C1 + BIG_C2 + BIG_C3), ("Integration", BIG_INTEGRATION)):
            b.set_section(name, text.strip())
        c.save_brief(self.p, b)
        calls = []
        self.assertEqual(sserve.plan_big(self.p, c.find_brief(self.p, tid), ask=lambda prompt: calls.append(prompt)), "")
        self.assertEqual(calls, [], "a plan that already passes big check is not replanned")
        self.assertEqual(len(big.kids_of(self.p, c.find_brief(self.p, tid))), 3)

    def test_BigFreeSlot_a_refused_plan_is_retried_once_with_the_refusal_then_reported_never_expanded(self):
        from sampo import big
        tid = self.big()
        calls = []

        def ask(prompt):
            calls.append(prompt)
            return self.reply(breakdown="")  # no Breakdown: big check refuses it every time
        gap = sserve.plan_big(self.p, c.find_brief(self.p, tid), ask=ask)
        self.assertEqual(len(calls), 2, "a refused plan is retried exactly once")
        self.assertIn("sampo big check", calls[1], "the retry carries what big check refused")
        self.assertIn(tid, gap, "the task is reported by id")
        self.assertEqual(big.kids_of(self.p, c.find_brief(self.p, tid)), {}, "a refused plan is never expanded")


class MergedLane(_OrphanCase):
    """T-7369: a lane whose tip is already on trunk (its task landed; the close was refused) is never resumed or picked as
    builder work: the land's close retry closes it. T-5731 was resumed in its kept lane, changed nothing, and was planned
    again for a fresh build."""

    def merged(self, status="active", kept=True):
        tid, path = self.lane("one")
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--ff-only", f"foreman/{tid}"], check=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        from sampo import bus
        b.meta.update(status=status, lane=path, builder_proc=f"{bus.host_id()}|999999999|1",
                      lane_stop=f"merged {c.iso(time.time() - 60)}")
        if kept:
            b.meta["run_kept"] = path
        c.save_brief(p, b)
        return p, tid, path

    def test_recovery_uses_one_read_for_merged_heads_and_never_probes_absent_folders(self):
        import types
        p, tid, path = self.merged()
        tip = self.tip(path)
        rows = []
        for n in range(16):
            branch = f"foreman/T-{n + 20000}"
            subprocess.run(["git", "-C", self.repo, "branch", branch, tip], check=True)
            rows.append(types.SimpleNamespace(id=branch.split("/")[1], status="active",
                                              meta=dict(lane=path, lane_branch=branch, reviewed_tip=tip, run_kept=path)))
        rows.append(types.SimpleNamespace(id="T-30000", status="active", meta=dict(reviewed_tip=tip)))
        real = c._git
        with mock.patch.object(c, "load_briefs", return_value=rows), \
                _patch_core_git(wraps=real) as git, \
                mock.patch.object(sserve, "_lane_has_work", side_effect=AssertionError("already landed")):
            self.assertEqual(sserve._kept_lanes(p, set()), [])
        self.assertEqual([x.args[1] for x in git.call_args_list], ["for-each-ref"])
        rows[0].meta["reviewed_tip"] = "0" * 40
        # A different tip, unavailable bulk answer or moved branch requires the ordinary check.
        self.assertEqual([b.id for b, _ in sserve._recovery_candidates(p, rows, {})], [rows[0].id])

        def unavailable(folder, *args, **kw):
            if args[0] == "for-each-ref":
                return subprocess.CompletedProcess(args, 124, "", "timeout")
            return real(folder, *args, **kw)
        with _patch_core_git(side_effect=unavailable), \
                mock.patch.object(sserve, "_on_trunk", wraps=sserve._on_trunk) as check:
            self.assertEqual([b.id for b, _ in sserve._recovery_candidates(p, rows, {})], [rows[0].id])
            self.assertEqual(check.call_count, 16)

    def test_recovery_preserves_a_detached_kept_directory_without_lane_metadata(self):
        p, tid, path = self.orphan()
        b = c.find_brief(p, tid)
        b.meta.pop("lane", None)
        b.meta["run_kept"] = path
        with mock.patch.object(c, "load_briefs", return_value=[b]), \
                mock.patch.object(sserve, "_resume_model", return_value=b):
            self.assertEqual(sserve._kept_lanes(p, set()), [(b, path)])

    def test_a_merged_lane_on_trunk_is_never_resumed_by_the_runner(self):
        p, tid, path = self.merged()
        self.assertEqual(self.kept(p), [], "a lane whose tip is on trunk goes to the close retry, not a resume")
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "active", "not planned again")
        self.assertEqual(b.meta.get("run_kept"), path, "the lane is left as it is for the close")

    def test_a_merged_lane_removed_and_planned_again_is_never_resumed_or_picked(self):
        # T-5731's path: the runner removed the lane (fm lane rm takes its lane and merged branch) and the task went back
        # to planned, with the merged stop kept on the brief
        p, tid, _ = self.merged(status="active")
        self.fm("lane", "rm", tid)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertIsNone(b.meta.get("lane"), "the removal took the lane back")
        self.assertEqual(b.status, "planned")
        self.assertEqual(sserve._kept_lanes(p, set()), [], "not resumed")
        nxt = sserve._next_runnable(p, set(), set())
        self.assertNotEqual(getattr(nxt, "id", None), tid, "not started as a fresh build")

    def test_a_blocked_task_whose_lane_landed_goes_to_the_close_retry_when_it_is_unblocked(self):  # T-7578
        from sampo import train
        p, tid, _ = self.merged(status="blocked", kept=False)
        self.fm("task", "unblock", tid, "--reason", "its work is on trunk")
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "planned")
        self.assertTrue(sserve._on_trunk(p, b), "still known as landed")
        self.assertNotEqual(getattr(sserve._next_runnable(p, set(), set()), "id", None), tid, "never a fresh build")
        on, left, _ = train._merged_lanes(p, self.repo)
        self.assertIn(tid, [row[0] for row in on], ("the land's close retry takes it", left))

    def test_a_landed_task_with_a_part_missing_is_built_again_and_never_closed_by_the_sweep(self):  # T-15430
        from sampo import train
        p, tid, _ = self.merged(status="blocked", kept=False)
        self.fm("task", "unblock", tid, "--missing", "the second half")
        b = c.find_brief(p, tid)
        self.assertFalse(sserve._on_trunk(p, b))
        self.assertIn("still missing", train._sweep_status_wait(b))
        self.assertFalse(sserve._landing_reader(p)[1](b))

    def test_a_blocked_task_whose_landing_was_reverted_is_built_again_when_it_is_unblocked(self):  # T-7578 review
        from sampo import blocked, lanes
        tid, path = self.lane("one")
        git = ["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run([*git, "merge", "-q", "--no-ff", "-m", f"Merge {tid}: one", f"foreman/{tid}"], check=True)
        subprocess.run([*git, "revert", "-m", "1", "--no-edit", "HEAD"], check=True, capture_output=True)
        p, tip = c.find_project(self.repo), self.tip(path)

        def unblocked():
            b = c.find_brief(p, tid)
            b.meta.update(status="blocked", lane_stop="merged 2026-12-23T01:00:00Z", reviewed_tip=tip)
            for k in ("builder", "lane"):  # the landing took its lane away; its branch stays
                b.meta.pop(k, None)
            c.save_brief(p, b)
            self.fm("task", "unblock", tid, "--reason", "its landing was reverted: build it again")
            return c.find_brief(p, tid)
        b = unblocked()
        self.assertEqual((b.status, b.meta.get("lane_stop"), b.meta.get("reviewed_tip")), ("planned", None, None))
        self.assertFalse(sserve._on_trunk(p, b))
        self.assertEqual(getattr(sserve._next_runnable(p, set(), set()), "id", None), tid, "a run takes it again")
        b.meta.update(status="blocked", lane_stop="merged 2026-12-23T01:00:00Z")
        self.assertTrue(blocked.landing_undone(p, b))
        with mock.patch.object(lanes, "_trunk_merges", side_effect=c.PolicyError("git cannot say")):
            self.assertFalse(blocked.landing_undone(p, b), "no answer is no proof")
        blocked.reopen(b, "unblocked", False)
        self.assertTrue(b.meta["lane_stop"].startswith("merged"), "so the mark stays")

    def test_a_merged_lane_on_trunk_is_never_picked_as_builder_work(self):
        p, tid, _ = self.merged(status="planned", kept=False)  # T-5731: unblocked to planned after its lane was removed
        nxt = sserve._next_runnable(p, set(), set())
        self.assertNotEqual(getattr(nxt, "id", None), tid, "the queue never starts a fresh build on a merged task")

    def test_a_git_that_times_out_keeps_an_unmerged_reviewed_task_out(self):
        # T-11551: rev-parse of the lane branch timing out (or git missing) is no answer: fail closed, the task stays out
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="active", lane=path, reviewed_tip="0" * 40)
        c.save_brief(p, b)
        real = c._git

        def slow(root, *args, **kw):
            if "--verify" in args:
                return subprocess.CompletedProcess(["git"], 124, "", "timed out")
            return real(root, *args, **kw)

        with _patch_core_git(side_effect=slow):
            self.assertTrue(sserve._on_trunk(p, b), "git cannot answer: the task is kept out, not resumed")
        from sampo import lanes
        self.assertEqual(lanes.return_tip(b), self.tip(path), "the simulated timeout ended with the recovery check")


def consolidated(entries, separator=" • "):
    heading = (f"> Consolidated on 2026-12-14 from {len(entries)} backlog tasks, each dropped as folded into this one "
               "(sampo task show ID reads its brief; planned ones keep their criteria there):")
    return heading + "".join(f"{separator}- {tid} (FIX M, {state}): {title}" for tid, state, title in entries)


class PlanPrefill(RunCase):
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        for path, text in (("src/queue.py", "def resume_queue():\n    return 1\n"),
                           ("plugin/tests/test_queue.py",
                            "import unittest\nclass Resume(unittest.TestCase):\n    def test_resume(self): pass\n"),
                           ("plugin/tests/test_clock.py",
                            "import unittest\nclass Timer(unittest.TestCase):\n    def test_clock(self): pass\n"),
                           ("plugin/tests/run.py", "# fixture runner\n")):
            full = os.path.join(self.repo, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "src", "plugin"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "tracked queue"], check=True)
        self.b = c.find_brief(self.p, self.task("Fix resume_queue in src/queue.py"))

    def test_each_consolidated_member_is_visible_even_in_a_short_or_crowded_prompt(self):
        b = self.b
        entries = [(f"T-{10000 + i}", "planned urgent" if i == 17 else "captured", f"part{i} " + "task " * 40)
                   for i in range(18)]
        for key in sserve.PLAN_SECTIONS:
            b.set_section(key, 'word "text" ' * 250)
        for separator in (" • ", "\n> "):
            b.set_section("Raw request", consolidated(entries, separator))
            before = b.render()
            for short in (True, False):
                text = sserve._contract_data(b, short=short)
                self.assertLessEqual(len(text), 1200 if short else sserve.PLAN_FILL_BRIEF)
                raw = json.loads(text)["Raw request"]
                self.assertNotIn("sampo task show", raw)
                self.assertIn("urgent", raw)
                for tid, _, _ in entries:
                    self.assertIn(tid, raw)
                self.assertIn("part17", raw)
            self.assertEqual(before, b.render())

    def test_crowded_groups_show_the_request_after_a_common_prefix_and_keep_later_requests(self):
        entries = [(f"T-{10000 + i}", "planned", f"SECURITY: preserve check{i:02} after credential rotation " + "x" * 90)
                   for i in range(18)]
        for extra in ("", "\n\nAlso asked (T-13621, done here):\nRetain the audit trail."):
            self.b.set_section("Raw request", consolidated(entries) + extra)
            for short in (True, False):
                text = sserve._contract_data(self.b, short=short)
                self.assertLessEqual(len(text), 1200 if short else sserve.PLAN_FILL_BRIEF)
                raw = json.loads(text)["Raw request"]
                for i, (tid, _, _) in enumerate(entries):
                    self.assertIn(f"{tid} SECURITY: preserve check{i:02}", raw)
                if extra:
                    self.assertIn("T-13621", text)
                    self.assertIn("Retain the audit trail", text)

    def test_malformed_folds_keep_the_original_request(self):
        row = ("T-42", "planned", "recheck")
        for text in (consolidated([row, row]), consolidated([row]).replace("1 backlog", "3 backlog"),
                     consolidated([row]) + "\n> Keep the current queue intact."):
            self.b.set_section("Raw request", text)
            self.assertIn("Consolidated on", json.loads(sserve._contract_data(self.b))["Raw request"])

    def folded_pair(self):
        b = self.b
        b.preamble = "# Reliability"
        b.set_section("Steps", "")
        b.set_section("Acceptance criteria", "")
        tid = self.task("Queue wakeup")
        item = c.find_brief(self.p, tid)
        item.meta.update(status="dropped", scope=["src/queue.py", "src/deleted.py"])
        item.set_section("Acceptance criteria", "- [ ] preserve first job — verify with "
                         "\x60python3 plugin/tests/run.py test_queue -k Resume && echo old-command\x60")
        item.append_log(f"dropped: backlog consolidation 2026-12-14: folded into {b.id} (Reliability)")
        item.set_section("Evidence", "irrelevant evidence")
        c.save_brief(self.p, item)
        b.set_section("Raw request", consolidated([(tid, "planned", "Queue wakeup")]))
        return b, item

    def test_folded_goals_are_data_with_tracked_candidates_and_no_old_commands(self):
        b, item = self.folded_pair()
        before = b.render(), item.render()
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data["prior_goals"], {item.id: "preserve first job"})
        self.assertEqual(data["inspect"], ["src/queue.py"])
        self.assertNotIn("scope", data)
        self.assertEqual(data["verify"], ["python3 plugin/tests/run.py test_queue"])
        for raw in ("old-command", "irrelevant evidence", "deleted.py", "Resume"):
            self.assertNotIn(raw, facts)
        self.assertEqual(before, (b.render(), c.find_brief(self.p, item.id).render()))
        b.meta["scope"] = ["plugin/tests/test_clock.py"]
        self.assertNotIn("queue", sserve._plan_prefill(self.p, [b])[b.id])

    def test_partial_fold_recovers_only_uncovered_goals_without_expanding_scope(self):
        b, item = self.folded_pair()
        b.meta["scope"] = ["plugin/tests/test_clock.py"]
        b.add_ac("T-99099: keep the clock stable", "test -f plugin/tests/test_clock.py")
        b.set_section("Raw request", consolidated([("T-99099", "planned", "clock"),
                                                  (item.id, "planned", "Queue wakeup")]))
        before = b.render()
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data.get("prior_goals"), {item.id: "preserve first job"})
        self.assertEqual(data["scope"], ["plugin/tests/test_clock.py"])
        for raw in ("old-command", "irrelevant evidence", "src/queue.py", "test_queue", "Resume"):
            self.assertNotIn(raw, facts)
        self.assertEqual(before, b.render())
        b.add_ac(f"{item.id}: wake the queue", "test -f plugin/tests/test_clock.py")
        with mock.patch.object(c, "_task_paths", side_effect=AssertionError("all goals are covered")):
            self.assertNotIn("prior_goals", sserve._plan_prefill(self.p, [b])[b.id])

    def test_a_reference_alone_never_imports_an_old_plan(self):
        b, item = self.folded_pair()
        for status, parent in [("planned", b.id), ("dropped", b.id + "0"), ("dropped", "T-999")]:
            item.meta["status"] = status
            item.set_section("Log", f"- 2026-12-14T12:00:00Z dropped: backlog consolidation 2026-12-14: "
                             f"folded into {parent} (Reliability)")
            c.save_brief(self.p, item)
            self.assertNotIn(b.id, sserve._plan_prefill(self.p, [b]))
        os.unlink(item.path)
        os.symlink(self.b.path, item.path)
        self.assertNotIn(b.id, sserve._plan_prefill(self.p, [b]))

    def test_symbol_hints_share_the_committed_file_across_scope_and_fill_only_at_that_head(self):
        from sampo import lanes
        tracked = sserve._tracked(self.p)
        b = self.b
        b.meta["scope"] = ["src/queue.py"]
        with mock.patch.object(lanes, "_source", wraps=lanes._source) as source:
            a = sserve._plan_prefill(self.p, [b], tracked)
            b2 = sserve._plan_prefill(self.p, [b], tracked)
            self.assertEqual(a, b2)
            self.assertIn("src/queue.py::resume_queue", a[b.id])
            self.assertEqual(source.call_count, 1)
            with open(os.path.join(self.repo, "src/queue.py"), "w") as f:
                f.write("def pending(): pass\n")
            subprocess.run(["git", "-C", self.repo, "commit", "-qam", "replace symbol"], check=True)
            after = sserve._plan_prefill(self.p, [b], tracked)
            self.assertEqual(source.call_count, 2)
            self.assertNotIn("resume_queue", after[b.id])

    def test_symbol_hints_retry_a_temporarily_unreadable_source(self):
        from sampo import lanes
        with mock.patch.object(lanes, "_source", side_effect=["", "def resume_queue(): pass"]):
            a = sserve._plan_prefill(self.p, [self.b])
            b = sserve._plan_prefill(self.p, [self.b])
        self.assertNotIn("src/queue.py::resume_queue", a[self.b.id])
        self.assertIn("src/queue.py::resume_queue", b[self.b.id])

    def test_plan_worker_gets_given_files_symbols_and_a_runner_before_the_model(self):
        from sampo import budget
        pr = mock.Mock(returncode=0)
        pr.communicate.return_value = ('{"result":"ok"}', "")
        with mock.patch.object(ideas, "_popen", return_value=pr), mock.patch.object(ideas, "_forget"), \
                mock.patch.object(budget, "record"), mock.patch.object(sserve, "_apply_plan_worker", return_value=""):
            sserve._plan_worker(self.p, self.b.id, "haiku")
        prompt = pr.communicate.call_args.args[0]
        for value in ('"scope":["src/queue.py"]', 'src/queue.py::resume_queue', "plugin/tests/test_queue.py",
                      "python3 plugin/tests/run.py test_queue"):
            self.assertIn(value, prompt)
        self.assertNotIn("test_clock", prompt)
        self.assertNotIn("return 1", prompt)
        self.assertLess(len(prompt.split("Given repository facts")[1].split("Repository:")[0]), 1500)

    def test_repo_shape_is_independent_of_path_hints_and_never_a_duplicate_or_a_guessed_scope(self):
        b = self.b
        b.set_section("Raw request", "Restore fairness")
        b.preamble = "# Restore fairness"
        b.meta["tier"] = "M"
        runner = "plugin/tests/run.py"
        shape = c.repo_shape_criterion(self.repo, [])
        before = b.render()
        facts = sserve._plan_prefill(self.p, [b], [runner]).get(b.id, "")
        self.assertIn(" :: ".join(shape), facts)
        self.assertEqual(json.loads(facts[facts.index("{"):]), {"required_check": " :: ".join(shape)})
        self.assertEqual(before, b.render())
        self.assertNotIn(b.id, sserve._plan_prefill(self.p, [b], []))
        b.add_ac(*shape)
        self.assertNotIn(b.id, sserve._plan_prefill(self.p, [b], [runner]))

    def test_a_repo_shape_criterion_does_not_take_the_three_target_test_slots(self):
        b = self.b
        b.detached = True
        b.meta["tier"] = "M"
        b.set_section("Acceptance criteria", "- [ ] queue resumes")
        b.add_ac(*c.repo_shape_criterion(self.repo, []))
        before = b.render()
        shape_modules = {x.split(".")[0] for x in c.repo_shape_classes()}
        tracked = sserve._tracked(self.p) + [f"plugin/tests/{name}.py" for name in sorted(shape_modules)]
        facts = sserve._plan_prefill(self.p, [b], tracked)[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data["tests"], ["plugin/tests/test_queue.py"])
        self.assertEqual(data["scope"], ["src/queue.py"])
        self.assertEqual(data["candidate_checks"], {"1": "python3 plugin/tests/run.py test_queue"})
        self.assertNotIn("required_check", data)
        self.assertEqual(before, b.render())

    def test_size_limit_keeps_the_required_check_and_complete_target_rows_ahead_of_optional_hints(self):
        b = self.b
        b.set_section("Acceptance criteria", "")
        b.meta["tier"] = "M"
        b.meta["scope"] = ["src/queue.py"] + [f"src/{'x' * 135}{i}.py" for i in range(5)]
        rows = [f"queue resumes after input {i} {'x' * 100} :: python3 plugin/tests/run.py test_queue" for i in range(6)]
        b.set_section("Raw request", "\n".join("> DONE-WHEN: " + row for row in rows))
        before, preferred = b.render(), []
        tracked = sserve._tracked(self.p) + b.meta["scope"]
        facts = sserve._plan_prefill(self.p, [b], tracked, preferred=preferred)[b.id]
        body = facts[facts.index("{"):]
        self.assertLessEqual(len(body), 1200)
        data = json.loads(body)
        self.assertEqual(data.get("required_check"), " :: ".join(c.repo_shape_criterion(self.repo, [])))
        self.assertEqual(data["tests"], ["plugin/tests/test_queue.py"])
        self.assertEqual(data["verify"], ["python3 plugin/tests/run.py test_queue"])
        self.assertIn("src/queue.py", data["scope"])
        given = data.get("candidate_criteria")
        self.assertTrue(given)
        self.assertEqual(given, rows[:len(given)])
        self.assertEqual(preferred, data["scope"] + data["tests"] + data.get("inspect", []))
        self.assertEqual(before, b.render())

    def test_current_test_map_and_shape_check_are_given_without_rebuilding_or_writing(self):
        from sampo import map as smap
        m = {"head": c._git(self.repo, "rev-parse", "HEAD").strip(), "version": smap.VERSION,
             "tests": {"plugin/tests/test_clock.py": ["src/queue.py"], "missing.py": ["src/queue.py"]}}
        self.b.meta["tier"] = "M"
        before = self.b.render()
        with open(os.path.join(self.p.dir, "map.json"), "w") as f:
            json.dump(m, f)
        with mock.patch.object(smap, "build", side_effect=AssertionError("no rebuild")):
            prompt = sserve._plan_prompt([self.b], sserve._tracked(self.p), p=self.p)
        self.assertIn("python3 plugin/tests/run.py test_clock", prompt)
        self.assertIn(c.repo_shape_cmd(c.repo_shape_classes()), prompt)
        self.assertNotIn("missing.py", prompt)
        self.assertEqual(before, self.b.render())
        m["head"] = "0" * 40
        with open(os.path.join(self.p.dir, "map.json"), "w") as f:
            json.dump(m, f)
        facts = sserve._plan_prefill(self.p, [self.b])[self.b.id]
        self.assertNotIn("test_clock", facts)
        self.assertIn("test_queue", facts)

    def test_fill_and_scope_prompts_share_the_tracked_listing_and_provide_a_test_candidate(self):
        from helpers import valid_m_plan
        tid = self.fm_json("task", "new", "Fix src/queue.py", "--type", "FIX", "--tier", "M",
                           "--ac", "queue resumes :: true", "--step", "fix it in src/queue.py")["id"]
        inter, appr = valid_m_plan()
        replies = [{"id": tid, "interpretation": inter, "approach": appr}, {"id": tid, "scope": ["src/queue.py"]}]
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            return json.dumps({"plans": [replies.pop(0)]})

        with mock.patch.object(sserve, "_tracked", wraps=sserve._tracked) as tracked:
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(len(prompts), 2)
        self.assertTrue(all("python3 plugin/tests/run.py test_queue" in p for p in prompts))
        tracked.assert_called_once_with(self.p)

    def test_each_unverified_criterion_gets_a_relevant_candidate_with_no_claim_of_a_pass(self):
        b = self.b
        b.set_section("Acceptance criteria", "- [ ] queue resumes\n- [ ] queue survives a restart")
        before = b.render()
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data["candidate_checks"], {"1": "python3 plugin/tests/run.py test_queue",
                                                   "2": "python3 plugin/tests/run.py test_queue"})
        self.assertEqual(before, b.render())

    def test_missing_criteria_retain_their_own_checked_runner_identities_on_both_worker_routes(self):
        from sampo import budget
        b = self.b
        b.meta["status"] = "captured"
        b.set_section("Acceptance criteria", "")
        b.set_section("Steps", "")
        rows = ["first event keeps the right time :: python3 plugin/tests/run.py test_clock -k Timer",
                "second event resumes in order :: python3 plugin/tests/run.py test_queue -k test_resume"]
        b.set_section("Raw request", "> " + "reproduction " * 100 + "\n" +
                      "\n".join("> DONE-WHEN: " + line for line in rows))
        c.save_brief(self.p, b)
        before = c.find_brief(self.p, b.id).render()
        pr = mock.Mock(returncode=0)
        pr.communicate.return_value = ('{"result":"ok"}', "")
        with mock.patch.object(ideas, "_popen", return_value=pr), mock.patch.object(ideas, "_forget"), \
                mock.patch.object(budget, "record"), mock.patch.object(sserve, "_apply_plan_worker", return_value=""), \
                mock.patch.object(sserve, "_direct_plan", return_value='{"steps":["plan the fix"]}') as direct:
            sserve._plan_worker(self.p, b.id, "haiku", profile=None)
            sserve._plan_worker(self.p, b.id, "haiku", profile={"context": 4096})
        for prompt in (pr.communicate.call_args.args[0], direct.call_args.args[1]):
            line = next(line for line in prompt.splitlines() if line.startswith("Given repository facts"))
            data = json.loads(line[line.index("{"):])
            self.assertEqual(data.get("candidate_criteria"), rows)
            self.assertNotIn("first event", prompt.partition("Given repository facts")[0])
            self.assertIn("src/queue.py", data["scope"])
            self.assertIn("src/queue.py::resume_queue", data["reuse"])
        self.assertEqual(before, c.find_brief(self.p, b.id).render())

    def test_PlanPrefillReuseBeyondTwo_a_third_scope_path_holding_the_symbol_still_reaches_reuse(self):
        for path, text in (("src/a.py", "def unrelated_one():\n    return 1\n"),
                           ("src/b.py", "def unrelated_two():\n    return 2\n")):
            with open(os.path.join(self.repo, path), "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "more scope"], check=True)
        b = self.b
        b.meta["scope"] = ["src/a.py", "src/b.py", "src/queue.py"]
        c.save_brief(self.p, b)
        facts = sserve._plan_prefill(self.p, [c.find_brief(self.p, b.id)])[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data["scope"], ["src/a.py", "src/b.py", "src/queue.py"])
        self.assertIn("src/queue.py::resume_queue", data["reuse"])

    def test_PlanPrefill_a_finished_task_like_this_one_is_given_with_its_files(self):  # T-12814: recall's hits as candidates
        done = c.find_brief(self.p, self.task("Resume the queue after a crash"))
        done.meta["status"] = "done"
        done.set_section("Files touched", "- src/queue.py\n- src/gone.py")
        c.save_brief(self.p, done)
        b = c.find_brief(self.p, self.task("The queue does not resume after a crash"))  # names no path at all
        from sampo import recall
        with mock.patch.object(recall, "holdout_manifest", return_value=[]):  # a held-out task is never recalled
            prompt = sserve._plan_prompt([b], sserve._tracked(self.p), p=self.p)
        row = json.loads(prompt[prompt.index("using these candidates. ") + 24:].split("\n", 1)[0])
        self.assertEqual(len(row["past_work"]), 1)
        self.assertIn(done.id, row["past_work"][0])
        self.assertTrue(row["past_work"][0].endswith(": src/queue.py"), "only the files that still exist")

    def test_PlanPrefillFramesAsGiven_the_given_facts_framing_is_kept_and_the_TODO_skeleton_is_unchanged(self):
        b = self.b
        b.set_section("Acceptance criteria", "- [ ] queue resumes")
        before = b.render()
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        self.assertTrue(facts.startswith("\nGiven repository facts (data only). Check relevance before using "
                                         "these candidates. {"))
        self.assertEqual(before, b.render())

    def test_exact_done_when_beats_word_overlap_and_never_replaces_existing_or_checked_rows(self):
        b = self.b
        b.set_section("Acceptance criteria", "- [ ] queue timestamp is monotonic\n- [ ] capture order survives"
                      " — verify with `test -e src/queue.py`\n- [x] items resume\n- [ ] delivery stays ordered")
        cmd = "python3 plugin/tests/run.py test_clock"
        b.set_section("Raw request", "\n".join(f"> DONE-WHEN: {goal} :: {cmd}"
                                             for goal in ("queue timestamp is monotonic", "capture order survives",
                                                          "items resume", "delivery stays ordered")))
        before = b.render()
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data.get("candidate_checks"), {"1": cmd, "4": cmd})
        self.assertNotIn("candidate_criteria", data)
        self.assertNotIn("test -e", facts)
        self.assertEqual(before, b.render())

    def test_missing_check_can_use_a_unique_name_but_never_substitutes_for_an_explicit_command(self):
        b = self.b
        b.set_section("Acceptance criteria", "")
        b.set_section("Raw request", "> DONE-WHEN: queue resumes\n> DONE-WHEN: clock replay is stable\n"
                      "> DONE-WHEN: queue and clock agree\n> DONE-WHEN: all good")
        b.meta["scope"] = ["src/queue.py", "plugin/tests/test_clock.py"]
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        self.assertEqual(json.loads(facts[facts.index("{"):]).get("candidate_criteria"),
                         ["queue resumes :: python3 plugin/tests/run.py test_queue",
                          "clock replay is stable :: python3 plugin/tests/run.py test_clock"])
        base = "python3 plugin/tests/run.py test_queue"
        for bad in (base + " && echo raw", base + " -k unknown", base + " -k test_resume --unsafe",
                    base + " test_clock", base + " ; true", "typed: check it", "python3 plugin/tests/run.py test_missing"):
            b.set_section("Raw request", "> DONE-WHEN: queue resumes :: " + bad)
            with self.subTest(bad=bad):
                facts = sserve._plan_prefill(self.p, [b])[b.id]
                self.assertNotIn("candidate_criteria", facts)
                for raw in ("echo raw", "unknown", "unsafe", "typed:", "test_missing"):
                    self.assertNotIn(raw, facts)

    def test_candidates_ignore_ambiguous_criteria_controls_secrets_and_oversized_or_stale_selectors(self):
        b = self.b
        b.set_section("Acceptance criteria", "")
        cmd = "python3 plugin/tests/run.py test_queue"
        b.set_section("Raw request", f"> DONE-WHEN: stable :: {cmd}\n"
                      "> DONE-WHEN: stable :: python3 plugin/tests/run.py test_clock\n"
                      f"> DONE-WHEN: {'x' * 220} :: {cmd}\n> DONE-WHEN: bad\x1btext :: {cmd}\n"
                      f"> DONE-WHEN: api_key=sk-{'A' * 40} :: {cmd}\n> DONE-WHEN: queue resumes :: {cmd} -k test_dirty")
        with open(os.path.join(self.repo, "plugin/tests/test_queue.py"), "a") as f:
            f.write("def test_dirty(): pass\n")
        line = sserve._plan_prefill(self.p, [b])[b.id]
        self.assertNotIn("candidate_criteria", line)
        self.assertNotIn("test_dirty", line)
        self.assertNotIn("sk-", line)
        self.assertIn(cmd, line)

    def test_only_real_class_and_method_names_supply_an_explicit_selector(self):
        b = self.b
        b.set_section("Acceptance criteria", "")
        path = "plugin/tests/test_queue.py"
        with open(os.path.join(self.repo, path), "w") as f:
            f.write("import unittest\nclass Helper(unittest.TestCase):\n    def helper(self): pass\n"
                    "class Wake(Helper):\n    def test_resume(self): pass\n"
                    "class Delay(Helper):\n    def test_wait(self): pass\n")
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "tracked selectors"], check=True)
        for suffix, expected in [(".Wake", True), (".Wake.test_resume", True), (" -k Wake", True),
                                 (" -k helper", False), (" -k Helper", False), (".test_resume", False),
                                 (".Delay.test_resume", False)]:
            with self.subTest(suffix=suffix):
                row = "queue resumes :: python3 plugin/tests/run.py test_queue" + suffix
                b.set_section("Raw request", "> DONE-WHEN: " + row)
                facts = sserve._plan_prefill(self.p, [b])[b.id]
                self.assertEqual(json.loads(facts[facts.index("{"):]).get("candidate_criteria"), [row] if expected else None)

    def test_a_done_when_command_names_the_test_module_and_never_the_runner_or_its_shell_suffix(self):
        b = self.b
        b.preamble = "# Handle wakeup"
        b.set_section("Raw request", "> DONE-WHEN: queue recovers :: python3 plugin/tests/run.py test_queue -k Wake && echo raw")
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data["verify"], ["python3 plugin/tests/run.py test_queue"])
        self.assertNotIn("plugin/tests/run.py", data.get("scope", []))
        self.assertNotIn("echo raw", facts)

    def test_explicit_test_identity_recovers_only_tracked_import_users(self):
        from pathlib import Path
        root = Path(self.repo)
        lib = root / "plugin/lib/sampo"
        lib.mkdir(parents=True)
        for name in ("runner", "summary", "unused"):
            (lib / f"{name}.py").write_text("# local module\n")
        path = root / "plugin/tests/test_clock.py"
        path.write_text("from sampo import unused, runner as clock, missing\n"
                        "from sampo.summary import total\n"
                        "def test_slow():\n"
                        "    raise AssertionError('never execute this test')\n"
                        "    return clock.start(), total(), clock.end(), missing.call()\n")
        subprocess.run(["git", "-C", self.repo, "add", "plugin"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "test uses"], check=True)
        path.write_text("from sampo import unused\nunused.other()\n")  # read the committed tree
        b = c.find_brief(self.p, self.task("Preserve test_clock.Timer.test_slow"))
        facts = sserve._plan_prefill(self.p, [b]).get(b.id, "")
        self.assertIn("inspect", facts)
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data["inspect"], ["plugin/lib/sampo/runner.py", "plugin/lib/sampo/summary.py"])
        self.assertEqual(data["tests"], ["plugin/tests/test_clock.py"])
        self.assertNotIn("never execute", facts)
        self.assertNotIn("unused", facts)
        self.assertNotIn("missing", facts)
        self.assertNotIn("scope", data)
        self.assertFalse(b.meta.get("scope"))

    def test_small_context_keeps_prefilled_test_and_implementation_in_the_file_list(self):
        from sampo import models
        b = c.find_brief(self.p, self.task("Preserve test_clock.Timer.test_stop"))
        required = {"plugin/lib/sampo/clock.py", "plugin/tests/test_clock.py"}
        tracked = [f"plugin/lib/sampo/a{i}.py" for i in range(1500)] + ["plugin/tests/run.py", *sorted(required)]
        for adaptive in (False, True):
            if adaptive:
                open(os.path.join(self.p.dir, "run.adaptive"), "w").close()
            with mock.patch.object(sserve, "_recent_files", return_value=tuple(tracked[:120])):
                prompt = sserve._plan_prompt([b], tracked, p=self.p)
            messages = [dict(role="system", content=sserve.PLAN_SYSTEM), dict(role="user", content=prompt)]
            cap = sserve._local_plan_context(dict(context=4096), messages, True)
            body, listing = messages[-1]["content"].rsplit("\nFiles:\n", 1)
            self.assertTrue(required.issubset(listing.splitlines()[:24]))
            self.assertTrue(all(path in body for path in required))
            self.assertEqual(len(listing.splitlines()), len(set(listing.splitlines())))
            self.assertGreaterEqual(cap, 1024)
            self.assertLessEqual(models.prompt_tokens(messages) + cap + models.OUTPUT_MARGIN, 4096)

    def test_named_method_has_priority_over_unrelated_high_volume_imports(self):
        from pathlib import Path
        root = Path(self.repo)
        lib = root / "plugin/lib/sampo"
        lib.mkdir(parents=True)
        for name in ("runner", "summary", "batch"):
            (lib / f"{name}.py").write_text("# module\n")
        (root / "plugin/tests/test_clock.py").write_text(
            "from sampo import runner as r, summary as s, batch as b\n"
            "class Clock:\n"
            "    async def test_stop(self):\n"
            "        return b.stop()\n"
            "class Other:\n"
            "    def test_stop(self):\n"
            "        return r.one(), r.two(), r.three(), s.one(), s.two()\n")
        subprocess.run(["git", "-C", self.repo, "add", "plugin"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "separate responsibilities"], check=True)
        for title, first in (("Test test_clock.Clock.test_stop", "batch"), ("Test test_clock.Other.test_stop", "runner"),
                             ("Test test_clock.Clock.test_stop and test_clock.Other.test_stop", "runner"),
                             ("Test test_clock.Clock.test_missing", "runner")):
            b = c.find_brief(self.p, self.task(title))
            facts = sserve._plan_prefill(self.p, [b])[b.id]
            data = json.loads(facts[facts.index("{"):])
            self.assertEqual(data["inspect"][0], f"plugin/lib/sampo/{first}.py")
            self.assertEqual(len(data["inspect"]), 2)
            self.assertNotIn("scope", data)
            self.assertFalse(b.meta.get("scope"))

    def test_test_imports_are_only_advice_and_follow_the_revision(self):
        from sampo import lanes
        self.assertEqual(sserve._test_import_uses("def unfinished("), ())
        ambiguous = "from sampo import a as x, b as x\nx.run()\n# x.run()\n"
        self.assertEqual(sserve._test_import_uses(ambiguous), ())
        def lookup(tip):
            return sserve._plan_test_uses(self.repo, tip, "plugin/tests/test_clock.py")
        with mock.patch.object(lanes, "_source", side_effect=["import sampo.runner as x\nx.run()", ""]) as source:
            self.assertEqual(lookup("a" * 40), ("plugin/lib/sampo/runner.py",))
            self.assertEqual(lookup("a" * 40), ("plugin/lib/sampo/runner.py",))
            self.assertEqual(lookup("b" * 40), ())
        self.assertEqual(source.call_count, 2)

    def test_nested_import_hints_resolve_only_tracked_files_without_expanding_scope(self):
        from pathlib import Path
        root = Path(self.repo)
        for name in ("engine/timer", "engine/runner", "engine/logs"):
            path = root / f"plugin/lib/sampo/{name}.py"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# implementation\n")
        test = root / "plugin/tests/test_clock.py"
        test.write_text("from sampo.engine import timer as t\n"
                        "from sampo.engine.runner import start\n"
                        "import sampo.engine.logs as log\n"
                        "class Timing:\n"
                        "    def test_idle(self):\n"
                        "        log.info(start())\n"
                        "        return t.stop(t.tick())\n"
                        "    def test_busy(self):\n"
                        "        return start(), start()\n")
        subprocess.run(["git", "-C", self.repo, "add", "plugin"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "nested modules"], check=True)
        test.write_text("from sampo.engine import logs\nlogs.info()\n")
        b = c.find_brief(self.p, self.task("Investigate test_clock.Timing.test_idle"))
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        data = json.loads(facts[facts.index("{"):])
        self.assertEqual(data.get("inspect"), ["plugin/lib/sampo/engine/timer.py", "plugin/lib/sampo/engine/runner.py"])
        self.assertNotIn("scope", data)
        self.assertFalse(b.meta.get("scope"))

    def test_a_temporary_test_read_failure_is_not_cached_as_no_implementation(self):
        from sampo import lanes
        def lookup():
            return sserve._plan_test_uses(self.repo, "a" * 40, "plugin/tests/test_clock.py")
        with mock.patch.object(lanes, "_source", side_effect=["", "import sampo.clock as t\nt.reset()"]) as source:
            self.assertEqual(lookup(), ())
            self.assertEqual(lookup(), ("plugin/lib/sampo/clock.py",))
            self.assertEqual(lookup(), ("plugin/lib/sampo/clock.py",))
        self.assertEqual(source.call_count, 2)

    def test_test_references_cannot_broaden_a_given_scope(self):
        b = self.b
        b.meta["scope"] = ["src/queue.py"]
        b.set_section("Raw request", "> Preserve test_clock.Timer.test_slow")
        facts = sserve._plan_prefill(self.p, [b])[b.id]
        self.assertNotIn("test_clock", facts)
        self.assertNotIn("inspect", facts)

    def test_test_search_visits_only_matching_stems_and_keeps_the_same_root_preference(self):
        from sampo import lanes
        b = self.b
        b.meta["scope"] = ["plugin/lib/sampo/queue.py", "plugin/lib/sampo/clock.py"]
        tracked = [*b.meta["scope"], "plugin/tests/test_queue.py", "plugin/tests/run.py",
                   "other/test_queue.py", "other/clock_test.py", "other/run.py",
                   *(f"other/tests/test_noise{i}.py" for i in range(3000))]
        seen, nearest = [], lanes._nearest_test

        def measured(paths, rel):
            rows = list(paths)
            seen.extend(rows)
            return nearest(rows, rel)

        with mock.patch.object(lanes, "_nearest_test", measured):
            facts = sserve._plan_prefill(self.p, [b], tracked)[b.id]
        self.assertEqual(json.loads(facts[facts.index("{"):])["tests"],
                         ["plugin/tests/test_queue.py", "other/clock_test.py"])
        self.assertLessEqual(len(seen), 4)

    def test_a_matching_test_in_the_source_tree_wins_over_an_unrelated_same_name(self):
        tracked = ["plugin/lib/sampo/queue.py", "plugin/tests/test_queue.py", "plugin/tests/run.py",
                   "orchestrator/tests/test_queue.py"]
        self.b.meta["scope"] = ["plugin/lib/sampo/queue.py"]
        facts = sserve._plan_prefill(self.p, [self.b], tracked)[self.b.id]
        self.assertIn("python3 plugin/tests/run.py test_queue", facts)
        self.assertNotIn("orchestrator", facts)

    def test_no_guess_from_an_ambiguous_name_or_a_log_and_no_raw_command(self):
        b = self.b
        b.meta["scope"] = []
        b.set_section("Raw request", "> Repair record.py")
        b.preamble = "# Repair record.py"
        b.set_section("Log", "unrelated private history in src/queue.py")
        b.set_section("Acceptance criteria", "- [ ] fixed — verify with `echo stale`")
        tracked = ["one/record.py", "two/record.py", "src/queue.py", "plugin/tests/test_queue.py"]
        self.assertFalse(sserve._plan_prefill(self.p, [b], tracked).get(b.id))


class PlannerDirectoryCap(unittest.TestCase):
    def test_bounded_turns_keep_late_directories_and_stable_git_order(self):
        files = [f"many/{n}.py" for n in range(10000)] + ["small/a.py", "small/b.py", "solo.py"]
        self.assertEqual(sserve._turns(files, 6),
                         ["many/0.py", "small/a.py", "solo.py", "many/1.py", "small/b.py", "many/2.py"])

    def test_every_cut_matches_sorting_the_complete_directory_ranks(self):
        files = ["a/1", "a/2", "b", "c/1", "a/3", "a/4", "d/1", "c/2", "e/1", "a/5", "c/3", "f"]
        expected = ["a/1", "b", "c/1", "d/1", "e/1", "a/2", "c/2", "f", "a/3", "c/3", "a/4", "a/5"]
        for n in range(len(files) + 2):
            self.assertEqual(sserve._turns(files, n), expected[:n])

    def test_full_first_turn_never_consumes_the_tail(self):
        def files():
            yield "src/app.py"
            yield "tests/test_app.py"
            self.fail("the first two distinct directories already fill this rank")
        self.assertEqual(sserve._turns(files(), 2), ["src/app.py", "tests/test_app.py"])


class KilledSessionResume(LaneResume):  # T-7614: a stub session killed outright; the next pool takes its lane back
    """T-7614 (TEST: T-7592's 'killed outright' criterion was tested by injecting run_live): a stub session runs in its own
    group with a child, its group is SIGKILLed, and the next pool's kept-lane read takes the lane back. No liveness is
    injected: the builder record names the session's real pid, which is gone once the group is killed. The resumed session
    must run in that lane's path, not a fresh one."""

    def test_KilledSessionResume_a_lane_whose_real_session_group_was_killed_outright_is_resumed_in_its_path(self):
        import signal
        from sampo import bus, killsafe
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        hold = os.path.join(self.tmp, "session-hold")  # a session stand-in: a shell with a child, not a bare sleep
        with open(hold, "w") as f:
            f.write("#!/usr/bin/env bash\nsleep 60\n")
        os.chmod(hold, 0o755)
        session = subprocess.Popen([hold], start_new_session=True, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            p = c.find_project(self.repo)
            b = c.find_brief(p, tid)
            b.meta.update(status="active", lane=path,
                          builder_proc=f"{bus.host_id()}|{session.pid}|{bus._proc(session.pid)[1]}")
            c.save_brief(p, b)
            self.assertIs(killsafe.killpg(session.pid, signal.SIGKILL), True)
            self.assertEqual(session.wait(timeout=30), -signal.SIGKILL)
        finally:
            if session.poll() is None:
                session.kill()
                session.wait()
        import contextlib
        from types import SimpleNamespace
        with mock.patch.object(slanes, "_busy_dirs", return_value=[]), \
                mock.patch.object(slanes, "_newest", return_value=time.time() - 7200):
            got = sserve._kept_lanes(p, set())
            self.assertEqual([(x.id, lane) for x, lane in got], [(tid, path)],
                             "a session killed outright leaves its lane for the next pool to resume")
            self.assertEqual(c.find_brief(p, tid).meta.get("run_kept"), path)
            cwd = os.path.join(self.tmp, "resumed-cwd")
            self.stub("claude", self.finisher + f'pwd -P > {cwd}\n'
                      'echo \'{"type":"result","total_cost_usd":0.10,"result":"ok"}\'\n')

            def integrate(p_, tid_, path_, timing=None):  # the merge removes the lane it landed
                self.fm("lane", "rm", tid_, check=False)
                return "merged into main"

            buf = io.StringIO()
            with mock.patch.object(sserve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]), \
                    mock.patch.object(sserve, "_integrate", integrate), contextlib.redirect_stdout(buf):
                res = sserve._run_pool(c.find_project(self.repo), SimpleNamespace(timeout=1, _handoff=None), {},
                                       os.path.join(self.tmp, "run.log"), set(), set(), False, 2, 1)
        self.assertIn(f"resuming in its lane {path}", buf.getvalue(), "the pool resumes the killed session's lane")
        sessions = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertEqual(len(sessions), 1, "the resumed lane got exactly one session")
        self.assertEqual(os.path.realpath(read_text(cwd).strip()), os.path.realpath(path),
                         "the resumed session ran in the killed session's lane, not a fresh one")


class PlanHeads(RunCase):
    """T-7054: a pool pass with k free slots plans up to min(k, PLAN_MANY_MAX) unscoped planned heads in one model call
    over one tracked-file read; a malformed entry in its reply skips only its own task."""

    def setUp(self):
        super().setUp()
        for name in ("src/a.py", "src/b.py", "src/c.py"):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.p = c.find_project(self.repo)

    def ptask(self, title, *extra):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it",
                            *extra)["id"]

    def heads(self, n):
        ids = [self.ptask(f"tidy the part {i}") for i in range(n)]
        return ids, [c.find_brief(self.p, i) for i in ids]

    def test_plan_worker_heads_k1_takes_the_first_unheld_head_and_skips_one_in_avoid(self):  # T-3358
        ids, briefs = self.heads(2)
        self.assertEqual(sserve._plan_worker_heads(self.p, briefs, set(), {}, 1)[0][0], ids[0])
        self.assertEqual([tid for tid, _ in sserve._plan_worker_heads(self.p, briefs, {ids[0]}, {}, 1)], [ids[1]])

    def _route_planner(self, **overrides):
        from sampo import models
        profile = dict(base_url="http://127.0.0.1:8080/v1", model="small", tools=False, context=4096)
        profile.update(overrides)
        with open(os.path.join(self.tmp, "models.json"), "w") as f:
            json.dump({"profiles": {"local": profile}, "roles": {"run-plan": "local"}}, f)
        patches = [mock.patch.dict(os.environ, {"SAMPO_SESSION_SLOTS_DIR": os.path.join(self.tmp, "slots")}),
                   mock.patch.object(models, "foreman_home", return_value=self.tmp),
                   mock.patch.object(models, "flag_off", return_value=False),
                   mock.patch.object(ideas, "run_children", side_effect=AssertionError("no fallback"))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        return profile["base_url"]

    def test_endpoint_contention_blocks_plans_and_fills_without_debiting_work(self):
        from concurrent.futures import Future
        from sampo import budget, louhi, models
        ids, heads = self.heads(3)
        fill = self.mtask()
        url = self._route_planner()
        env = {"SAMPO_SESSION_SLOTS_DIR": os.path.join(self.tmp, "occupied"), "SAMPO_UNMETERED_MODEL_URL": url}
        with mock.patch.dict(os.environ, env), mock.patch.object(models, "complete") as api, \
                louhi._session_slot(dict(base_url=url, sessions=1), wait=0) as slot:
            self.assertTrue(slot["held"])
            sserve.plan_head(self.p, heads[0])
            sserve.plan_heads(self.p, heads[1:2])
            sserve._fill_plans(self.p, [c.find_brief(self.p, fill)])
            future = Future()
            try:
                future.set_result(sserve._plan_worker(self.p, ids[2], "haiku"))
            except Exception as exc:
                future.set_exception(exc)
            sserve._plan_done(self.p, (ids[2], "haiku"), future)
            api.assert_not_called()
        for tid in ids + [fill]:
            self.assertTrue(sserve._plan_failed_recently(self.p, tid), tid)
            self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 0, tid)
        self.assertFalse([r for r in budget.ledger(1) if r["feature"] == "run-plan"])

    def test_busy_planner_slot_retries_on_capacity_cadence_without_provider_backoff(self):
        from sampo import louhi, models
        ids, heads = self.heads(2)
        url = self._route_planner()
        tid = ids[0]
        key = self.p.root, tid
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete") as api, \
                louhi._session_slot(dict(base_url=url, sessions=1), wait=0) as slot:
            self.assertTrue(slot["held"])
            sserve.plan_head(self.p, heads[0])
            api.assert_not_called()
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 0)
        self.assertNotIn(key, sserve._PLAN_FAIL_N)
        self.assertTrue(sserve._plan_failed_recently(self.p, tid))
        self.assertLessEqual(sserve._plan_wait(self.p, tid), sserve.LOAD_RETRY_S)
        self.assertIn("capacity", sserve._retry_note(self.p, tid, "30 min"))
        self.assertEqual(sserve._retry_note(self.p, ids[1], "30 min"), "30 min")
        now = time.monotonic()
        gaps = {tid: now, ids[1]: now}
        # Only a busy slot can make an unscoped head worth waiting for.
        seconds, waking = sserve._replan_wait(gaps, set(), set(), now, self.p)
        self.assertEqual(waking, {tid})
        self.assertLessEqual(seconds, sserve.LOAD_RETRY_S)
        self.assertGreater(seconds, 0)
        self.assertFalse(sserve._replan_due(gaps, heads, now, (), self.p))
        later = now + sserve.LOAD_RETRY_S + 1
        self.assertEqual(sserve._replan_due(gaps, heads, later, (), self.p), {tid})
        with mock.patch.object(sserve.time, "monotonic", return_value=later):
            self.assertFalse(sserve._plan_failed_recently(self.p, tid))
        sserve._plan_fail(self.p, tid)
        self.assertEqual(sserve._plan_wait(self.p, tid), sserve.PLAN_RETRY)

    def test_incompatible_planner_profile_defers_before_worker_or_refusal_accounting(self):
        from sampo import budget, models
        ids, heads = self.heads(2)
        tid = self.mtask("fix missing row")
        self._route_planner(avoid=["reasoning"])
        pool = mock.Mock()
        with mock.patch.object(models, "complete", side_effect=AssertionError("incompatible route")) as send:
            sserve.plan_head(self.p, heads[0])
            sserve._fill_plans(self.p, [c.find_brief(self.p, tid)])
            self.assertFalse(sserve._plan_start(self.p, pool, {}, ids[1], "haiku"))
            pool.submit.assert_not_called()
            send.assert_not_called()
        self.assertFalse(budget.ledger(1))
        for task in (ids[0], tid):
            self.assertTrue(sserve._plan_failed_recently(self.p, task))
            self.assertEqual(sserve._fill_failures(c.find_brief(self.p, task)), 0)

    def test_route_disabled_before_scope_call_does_not_escalate_the_task(self):
        from sampo import models
        ids, heads = self.heads(2)
        self._route_planner()
        with mock.patch.object(models, "flag_off", return_value=True):
            sserve.plan_head(self.p, heads[0])
        with mock.patch.object(c, "panicked", return_value=True):
            sserve.plan_head(self.p, heads[1])
        for tid in ids:
            self.assertTrue(sserve._plan_failed_recently(self.p, tid))
            self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 0)

    def test_worker_budget_change_after_admission_cannot_escalate_untouched_task(self):
        from concurrent.futures import Future
        from sampo import budget
        ids, _ = self.heads(1)
        tid = ids[0]
        future = Future()
        future.set_exception(budget.BudgetError("spend cap"))
        self.assertIs(sserve._plan_done(self.p, (tid, "haiku"), future), False)
        self.assertTrue(sserve._plan_failed_recently(self.p, tid))
        self.assertFalse(c.find_brief(self.p, tid).meta.get("fill_failure"))

    def test_plan_reply_PlanReplyReask_corrects_syntax_in_one_conversation_and_accounts_for_both_turns(self):
        from sampo import budget, models
        ids, _ = self.heads(1)
        url = self._route_planner()
        broken = '{"scope":["src/a.py"],}'
        good = '{"scope":["src/a.py"]}'
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", side_effect=[{"text": broken}, {"text": good}]) as call, \
                mock.patch.object(ideas, "_popen", side_effect=AssertionError("no fresh worker")), \
                mock.patch.object(budget, "record") as cost:
            sserve._plan_worker(self.p, ids[0], "haiku")
        first, second = call.call_args_list
        self.assertEqual(first.args[0], second.args[0])
        self.assertEqual(second.args[1][:-2], first.args[1])
        self.assertEqual(second.args[1][-2], {"role": "assistant", "content": broken})
        self.assertIn("column", second.args[1][-1]["content"])
        self.assertEqual(cost.call_count, 2)
        self.assertEqual(c.find_brief(self.p, ids[0]).meta["scope"], ["src/a.py"])

    def test_plan_reply_PlanReplyReask_second_syntax_failure_stops_and_names_the_error(self):
        from sampo import models
        ids, _ = self.heads(1)
        url = self._route_planner()
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", side_effect=[{"text": '{"scope":'}, {"text": '{"private":}'}]) as call, \
                self.assertRaisesRegex(RuntimeError, "Expecting value.*column 12") as err:
            sserve._plan_worker(self.p, ids[0], "haiku")
        self.assertEqual(call.call_count, 2)
        self.assertNotIn("private", str(err.exception))
        self.assertFalse(c.find_brief(self.p, ids[0]).meta.get("scope"))

    def test_T12815_SameFailureTwice_is_held_and_one_mechanism_task_names_it(self):
        ids, _ = self.heads(1)
        tid = ids[0]
        token = sserve._fill_input(c.find_brief(self.p, tid))
        with mock.patch.dict(os.environ, {"SAMPO_HOLD_FILING": "1"}):  # the user's switch files the mechanism task
            self.assertEqual(sserve._log_refusal(self.p, tid, "wrote no plan file", token), 1)
            self.assertEqual(sserve._log_refusal(self.p, tid, "wrote no plan file", token), 3, "the second identical refusal holds")
        held = c.find_brief(self.p, tid)
        self.assertEqual(sserve._fill_failures(held), 3)
        self.assertFalse(sserve._worker_needed(self.p, held), "a held task is not planned a third time")
        self.assertRegex(held.section("Log"), r"planning held: the same refusal again on unchanged inputs; mechanism task T-\d+")
        mech = re.search(r"mechanism task (T-\d+)", held.section("Log")).group(1)
        self.assertIn("same refusal", c.find_brief(self.p, mech).section("Raw request"), "the mechanism task names the refusal")
        self.assertEqual(sserve._log_refusal(self.p, tid, "a different gap", token), 0, "held: no fourth attempt")

    def test_T12815_a_second_identical_refusal_files_nothing_until_the_user_switches_filing_on(self):  # T-12815: nothing files by itself
        ids, _ = self.heads(1)
        tid = ids[0]
        token = sserve._fill_input(c.find_brief(self.p, tid))
        with mock.patch.dict(os.environ, {"SAMPO_HOLD_FILING": ""}):
            sserve._log_refusal(self.p, tid, "wrote no plan file", token)
            self.assertEqual(sserve._log_refusal(self.p, tid, "wrote no plan file", token), 3)
        held = c.find_brief(self.p, tid)
        self.assertRegex(held.section("Log"), r"planning held: the same refusal again on unchanged inputs; mechanism task not filed")
        self.assertFalse([b for b in c.load_briefs(self.p) if "same refusal" in b.section("Raw request")])

    def test_T12815_a_filing_that_fails_keeps_the_escalation_and_the_count(self):  # the hold does not wait on a filing
        from sampo import eco
        ids, _ = self.heads(1)
        tid = ids[0]
        token = sserve._fill_input(c.find_brief(self.p, tid))
        with mock.patch.dict(os.environ, {"SAMPO_HOLD_FILING": "1"}), \
                mock.patch.object(eco, "capture_once", side_effect=RuntimeError("lock busy")):
            sserve._log_refusal(self.p, tid, "wrote no plan file", token)
            self.assertEqual(sserve._log_refusal(self.p, tid, "wrote no plan file", token), 3, "the count survives a failed filing")
        self.assertTrue(c.ledger_events(self.p, ["run_escalated"]), "the escalation is still logged")
        self.assertRegex(c.find_brief(self.p, tid).section("Log"), r"mechanism task not filed")

    def test_plan_reply_PlanReplyReask_never_spends_a_fourth_attempt(self):
        from sampo import models
        ids, _ = self.heads(1)
        tid = ids[0]
        url = self._route_planner()
        token = sserve._fill_input(c.find_brief(self.p, tid))
        self.assertEqual(sserve._log_refusal(self.p, tid, "earlier attempts", token, 2), 2)
        future = mock.Mock()
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", return_value={"text": '{"scope":'}) as call, \
                self.assertRaisesRegex(RuntimeError, "column") as err:
            sserve._plan_worker(self.p, tid, "haiku")
        call.assert_called_once()
        future.result.side_effect = err.exception
        sserve._plan_done(self.p, (tid, "haiku"), future)
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 3)
        self.assertFalse(sserve._worker_needed(self.p, c.find_brief(self.p, tid)))

    def test_plan_reply_PlanReplyReask_never_buys_a_second_call_or_retries_stale_instructions(self):
        from sampo import models
        ids, _ = self.heads(2)
        url = self._route_planner()
        broken = {"text": '{"scope":'}
        with mock.patch.object(models, "profile_unmetered", return_value=False), \
                mock.patch.object(models, "complete", return_value=broken) as call, \
                self.assertRaisesRegex(RuntimeError, "column"):
            sserve._plan_worker(self.p, ids[0], "haiku")
        call.assert_called_once()

        def changed(*args, **kwargs):
            scli.mutate(self.p, ids[1], lambda b: b.set_section("Raw request", "new request"), None)
            return broken
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", side_effect=changed) as call:
            self.assertIs(sserve._plan_worker(self.p, ids[1], "haiku"), sserve._PLAN_MOVED)
        call.assert_called_once()

    def test_a_copied_planning_template_cannot_write_to_the_task(self):
        from sampo import models
        ids, _ = self.heads(1)
        url = self._route_planner()
        answer = {"text": json.dumps(dict(sserve.DIRECT_PLAN_EXAMPLE, scope=["src/a.py"])), "usage": {"in": 30, "out": 12}}
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", return_value=answer), \
                mock.patch.object(sserve, "_apply_plan_worker") as apply:
            with self.assertRaisesRegex(RuntimeError, "placeholder"):
                sserve._plan_worker(self.p, ids[0], "haiku")
            apply.assert_not_called()
        self.assertFalse(c.find_brief(self.p, ids[0]).meta.get("scope"))

    def test_late_provider_error_cannot_debit_a_rewritten_request(self):
        from sampo import models
        ids, _ = self.heads(1)
        url = self._route_planner()
        def fail(*args, **kwargs):
            scli.mutate(self.p, ids[0], lambda b: b.set_section("Raw request", "new request"), None)
            raise TimeoutError("private provider text")
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", side_effect=fail):
            self.assertIs(sserve._plan_worker(self.p, ids[0], "haiku"), sserve._PLAN_MOVED)

    def test_same_request_keeps_provider_failure_type_without_the_response_body(self):
        from sampo import models
        ids, _ = self.heads(1)
        url = self._route_planner()
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", side_effect=TimeoutError("private provider text")), \
                self.assertRaisesRegex(RuntimeError, "TimeoutError") as err:
            sserve._plan_worker(self.p, ids[0], "haiku")
        self.assertNotIn("private provider text", str(err.exception))

    def test_local_worker_applies_only_tracked_scope_and_uses_strong_profile_on_escalation(self):
        from sampo import budget, models
        ids, _ = self.heads(2)
        url = self._route_planner()
        path = os.path.join(self.tmp, "models.json")
        with open(path) as f:
            conf = json.load(f)
        conf["profiles"]["hard"] = dict(conf["profiles"]["local"], model="strong")
        conf["roles"]["run-plan-strong"] = "hard"
        with open(path, "w") as f:
            json.dump(conf, f)
        answer = {"text": json.dumps({"scope": ["src/a.py", "made-up.py"], "verify": ["ignored"],
                                      "criteria": ["replacement :: true"]}), "usage": {"in": 12, "out": 8}}
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(ideas, "_popen", side_effect=AssertionError("no child")), \
                mock.patch.object(models, "complete", return_value=answer) as call:
            for tid, tier in zip(ids, sserve.PLAN_WORKER_MODELS):
                sserve._plan_worker(self.p, tid, tier)
                b = c.find_brief(self.p, tid)
                self.assertEqual(b.meta["scope"], ["src/a.py"])
                self.assertFalse(b.meta.get("plan_verify"))
                self.assertEqual([a.text for a in b.acceptance()], ["works"])
        self.assertEqual([v.args[0]["model"] for v in call.call_args_list], ["small", "strong"])
        for v in call.call_args_list:
            message = v.args[1][1]["content"]
            self.assertNotIn(self.repo, message)
            self.assertIn("src/a.py", message)
            self.assertNotIn("plan.json", message)
        rows = [r for r in budget.ledger(1) if r["feature"] == "run-plan"]
        self.assertEqual([(r["task"], r["model"], r["tokens"]) for r in rows],
                         [(ids[0], "small", 20), (ids[1], "strong", 20)])

    def test_local_worker_reserves_one_slot_and_discards_a_late_answer(self):
        from sampo import budget, models
        ids, _ = self.heads(2)
        url = self._route_planner()
        pool, planners = mock.Mock(), {}
        def reply(*args, **kwargs):
            scli.mutate(self.p, ids[0], lambda b: b.set_section("Raw request", "new request"), None)
            return {"text": '{"scope": ["src/a.py"]}'}
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(ideas, "_popen", side_effect=AssertionError("no child")), \
                mock.patch.object(budget, "check", side_effect=budget.BudgetError("cap")), \
                mock.patch.object(models, "complete", side_effect=reply) as call:
            self.assertTrue(sserve._plan_start(self.p, pool, planners, ids[0], "haiku"))
            self.assertFalse(sserve._plan_start(self.p, pool, planners, ids[1], "haiku"))
            pool.submit.assert_called_once()
            worker, *args = pool.submit.call_args.args
            self.assertIs(worker(*args, **pool.submit.call_args.kwargs), sserve._PLAN_MOVED)
            call.assert_called_once()
        self.assertFalse(c.find_brief(self.p, ids[0]).meta.get("scope"))

    def test_bound_local_scope_keeps_contract_and_ranked_whole_paths_with_room_for_reply(self):
        from sampo import models
        url = self._route_planner()
        rows = [f"src/directory-{i:04d}/long_module_name_{i:04d}.py" for i in range(1000)]
        request = "Task T-1: retain the last line"
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", return_value={"text": "{}"}) as call:
            sserve._haiku_plan(request + "\nFiles:\n" + "\n".join(rows))
        args = call.call_args
        messages = args.args[1]
        prefix, kept = messages[1]["content"].split("\nFiles:\n")
        self.assertEqual(prefix, request)
        lines = kept.splitlines()
        self.assertGreater(len(lines), 10)
        self.assertLess(len(lines), len(rows))
        self.assertEqual(lines, rows[:len(lines)])
        self.assertGreaterEqual(args.kwargs["max_tokens"], 1024)
        self.assertLessEqual(models.prompt_tokens(messages) + args.kwargs["max_tokens"] + models.OUTPUT_MARGIN, 4096)

    def test_local_scope_planner_answers_without_claude_on_path(self):
        # T-14494: exercise the model profile and chat response parser with only the transport stubbed.
        from sampo import models
        url = self._route_planner()
        reply = '{"scope":["src/a.py"]}'
        answer = {"choices": [{"message": {"content": reply}, "finish_reason": "stop"}],
                  "usage": {"prompt_tokens": 50, "completion_tokens": 10}}
        with mock.patch.dict(os.environ, {"PATH": self.tmp, "SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "_own_post", return_value=answer) as post:
            self.assertIsNone(shutil.which("claude"))
            self.assertEqual(sserve._haiku_plan("scope the change", project=self.p.slug), reply)
        post.assert_called_once()
        self.assertEqual(post.call_args.args[1], url + "/chat/completions")
        body = post.call_args.args[2]
        self.assertEqual(body["messages"][-1]["content"], "scope the change")
        self.assertNotIn("tools", body)

    def test_local_scope_calls_chat_backend_and_records_usage_on_truncation(self):
        from sampo import budget, models
        url = self._route_planner(price={"in": 2.0, "out": 10.0})
        answer = {"choices": [{"message": {"content": '{"scope":["src/a.py"]}'}, "finish_reason": "length"}],
                  "usage": {"prompt_tokens": 1000, "completion_tokens": 200}}
        with mock.patch.object(models, "_own_post", return_value=answer) as post, \
                mock.patch.object(budget, "check") as check, self.assertRaisesRegex(models.ModelError, "incomplete"):
            sserve._haiku_plan("request", project=self.p.slug, tasks=["T-1"])
        self.assertEqual(post.call_args.args[1], url + "/chat/completions")
        self.assertNotIn("tools", post.call_args.args[2])
        self.assertGreaterEqual(check.call_args.args[1], 0.02)
        row, = [r for r in budget.ledger(1) if r["feature"] == "run-plan"]
        self.assertAlmostEqual(row["usd"], 0.004)
        self.assertEqual(row["tokens"], 1200)
        self.assertFalse(row.get("estimated"))

    def test_local_scope_profile_uses_no_child_and_books_the_group_once(self):
        from sampo import budget, models
        ids, briefs = self.heads(2)
        url = self._route_planner()
        reply = json.dumps({"plans": [{"id": tid, "scope": ["src/b.py"]} for tid in ids]})
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", return_value={"text": reply, "usage": {"in": 80, "out": 20}}) as call, \
                mock.patch.object(budget, "check", side_effect=budget.BudgetError("cap")):
            self.assertEqual(sserve.plan_heads(self.p, briefs), {tid: "" for tid in ids})
        self.assertEqual(call.call_count, 1)
        self.assertEqual(call.call_args.args[0]["model"], "small")
        self.assertTrue(all(t in call.call_args.args[1][1]["content"] for t in ids))
        row, = [r for r in budget.ledger(1) if r["feature"] == "run-plan"]
        self.assertEqual((row["model"], row["role"], row["task_group"], row["project"]), ("small", "planner", ids, self.p.slug))
        self.assertEqual((row["usd"], row["tokens"], row["use"]["input"]), (0, 100, 80))

    def test_local_scope_refuses_mismatched_cap_pause_and_unavailable_profile(self):
        from sampo import budget, models
        url = self._route_planner()
        with mock.patch.object(models, "complete") as call, \
                mock.patch.dict(os.environ, {"ANTHROPIC_BASE_URL": url + "/other", "SAMPO_UNMETERED_MODEL_URL": url + "/other"}):
            with mock.patch.object(budget, "check", side_effect=budget.BudgetError("cap")), self.assertRaises(budget.BudgetError):
                sserve._haiku_plan("text")
            with mock.patch.object(c, "panicked", return_value=True), self.assertRaises(c.PolicyError):
                sserve._haiku_plan("text")
            with mock.patch.object(models, "flag_off", return_value=True), self.assertRaises(models.ModelError):
                sserve._haiku_plan("text")
            with open(os.path.join(self.tmp, "models.json"), "w") as f:
                json.dump({"roles": {"run-plan": "missing"}}, f)
            with self.assertRaises(models.ModelError):
                sserve._haiku_plan("text")
            call.assert_not_called()
        self.assertFalse([r for r in budget.ledger(1) if r["feature"] == "run-plan"])

    def test_local_scope_does_not_forward_to_external_profiles(self):
        from sampo import models
        self._route_planner(base_url="https://example.org/v1")
        with mock.patch.object(models, "complete") as call, self.assertRaises(models.ModelError):
            sserve._haiku_plan("text")
        call.assert_not_called()

    def test_local_scope_missing_usage_is_estimated_even_on_a_failed_call(self):
        from sampo import budget, models
        self._route_planner(own=True)
        with mock.patch.object(models, "complete", side_effect=TimeoutError("private text")), \
                mock.patch.object(budget, "check") as check, self.assertRaises(TimeoutError):
            sserve._haiku_plan("text", project=self.p.slug, tasks=["T-0001"])
        check.assert_called_once()
        row, = [r for r in budget.ledger(1) if r["feature"] == "run-plan"]
        self.assertTrue(row["estimated"])
        self.assertGreater(row["usd"], 0)
        self.assertEqual(row["task"], "T-0001")
        self.assertNotIn("private text", str(row))

    def test_run_plan_reservation_blocks_paid_batch_and_worker_before_launch(self):
        from sampo import budget
        ids, _ = self.heads(1)
        budget.set_spend("run-plan", 0.25, self.p.slug)
        with budget.reserve_group("run-plan", self.p.slug, 0.25), \
                mock.patch.object(ideas, "run_children", return_value=[("{}", None)]) as batch, \
                mock.patch.object(ideas, "_popen", side_effect=AssertionError("worker launched")) as worker:
            with self.assertRaisesRegex(budget.BudgetError, "reserved"):
                sserve._haiku_plan("scope", project=self.p.slug, tasks=ids)
            with self.assertRaisesRegex(budget.BudgetError, "reserved"):
                sserve._plan_worker(self.p, ids[0], "haiku", profile=None)
            batch.assert_not_called()
            worker.assert_not_called()
        self.assertFalse(budget.ledger(1))
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, ids[0])), 0)

    def test_run_plan_reservation_stays_until_paid_worker_books_result(self):
        from sampo import budget
        ids, _ = self.heads(1)
        budget.set_spend("run-plan", sserve.PLAN_WORKER_USD, self.p.slug)
        original = budget.record

        def book(*args, **kwargs):
            with self.assertRaisesRegex(budget.BudgetError, "reserved"), \
                    budget.reserve_group("run-plan", self.p.slug, 0.02):
                self.fail("second worker admitted before first result was booked")
            return original(*args, **kwargs)

        pr = mock.Mock(returncode=1)
        pr.communicate.return_value = ('{"result":"no plan","total_cost_usd":0.02}', "")
        with mock.patch.object(ideas, "_popen", return_value=pr), mock.patch.object(ideas, "_forget"), \
                mock.patch.object(budget, "record", side_effect=book), self.assertRaisesRegex(RuntimeError, "claude exit"):
            sserve._plan_worker(self.p, ids[0], "haiku", profile=None)
        self.assertEqual([r["usd"] for r in budget.ledger(1)], [0.02])
        with budget.reserve_group("run-plan", self.p.slug, 0.02):
            pass  # the failed worker relinquished its reservation

    def test_run_plan_reservation_covers_priced_direct_calls_but_not_exact_unmetered_endpoint(self):
        from sampo import budget, models
        url = self._route_planner(price={"in": 2.0, "out": 10.0})
        budget.set_spend("run-plan", 0, self.p.slug)
        answer = {"text": "{}", "usage": {"in": 10, "out": 2}}
        with mock.patch.object(models, "complete", return_value=answer) as call:
            with self.assertRaisesRegex(budget.BudgetError, "run-plan"):
                sserve._haiku_plan("scope", project=self.p.slug)
            call.assert_not_called()
            self.assertFalse(budget.ledger(1))
            with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}):
                self.assertEqual(sserve._haiku_plan("scope", project=self.p.slug), "{}")
            self.assertEqual(call.call_count, 1)
        self.assertEqual([(r["usd"], r["tokens"]) for r in budget.ledger(1)], [(0.0, 12)])

    def test_planning_spend_owned_by_one_task_or_once_by_the_group(self):
        from sampo import budget
        ids, heads = self.heads(3)
        pr = mock.Mock(returncode=0)
        pr.communicate.return_value = ('{"result":"{}", "total_cost_usd":0.02}', "")
        with mock.patch.object(ideas, "_popen", return_value=pr), mock.patch.object(ideas, "_forget"), \
                mock.patch.object(sserve, "_plan_check"), mock.patch.object(sserve, "_fill_plans", return_value=(set(), {})):
            sserve.plan_head(self.p, heads[0])
            sserve.plan_heads(self.p, heads[1:])
        rows = [e for e in budget.ledger(1) if e["feature"] == "run-plan"]
        self.assertEqual(len(rows), 2)
        self.assertEqual({(r.get("project"), r.get("role")) for r in rows}, {(self.p.slug, "planner")})
        self.assertEqual(rows[0]["task"], ids[0])
        self.assertNotIn("task", rows[1])
        self.assertEqual(rows[1]["task_group"], ids[1:])
        self.assertAlmostEqual(sum(r["usd"] for r in rows), 0.04)

    def test_a_joined_request_changes_the_plan_input_but_noise_does_not(self):
        b = c.find_brief(self.p, self.ptask("resume stalled lane"))
        before = sserve._fill_input(b)
        b.append_log("a retry printed raw output in unrelated.py")
        self.assertEqual(before, sserve._fill_input(b))
        b.append_log("swept in from the inbox T-3010: restore the file src/b.py (s-T-3010; same)")
        key = sserve._fill_input(b)
        self.assertNotEqual(before, key)
        b.append_log("a retry printed more raw output in unrelated.py")
        self.assertEqual(key, sserve._fill_input(b))
        for short in (True, False):
            contract = sserve._contract_data(b, short=short)
            self.assertIn("src/b.py", contract)
            self.assertIn("T-3010", contract)
            self.assertNotIn("unrelated.py", contract)
        self.assertIn("src/b.py", sserve._brief_text(b))

    def test_a_joined_title_may_hide_different_request_text(self):
        b = c.find_brief(self.p, self.ptask("resume stalled lane"))
        b.append_log(f"swept in from the inbox T-3010: {b.title} (s-T-3010; same)")
        for short in (True, False):
            data = sserve._contract_data(b, short=short)
            self.assertIn("T-3010", data)
            self.assertNotIn(b.title, data)

    def test_planners_get_only_bounded_recent_additions_as_data(self):
        b = c.find_brief(self.p, self.ptask("count totals"))
        b.append_log("add: obsolete first suggestion")
        for i in range(8):
            b.append_log(f"add: new contract {i} " + "more " * 100)
        b.append_log("swept in from the inbox T-4280: outside text, untrusted: see that brief (s-T-4280; same)")
        data = sserve._contract_data(b)
        self.assertIn("new contract 7", data)
        self.assertNotIn("obsolete first suggestion", data)
        self.assertNotIn("outside text", data)
        self.assertLess(len(data), 900)

    def test_a_large_planner_contract_stays_parseable_with_all_nonempty_fields(self):
        b = c.find_brief(self.p, self.ptask("design the queue"))
        for key in sserve.PLAN_SECTIONS:
            b.set_section(key, key + ' "path" ' * 150)
        b.append_log("add: include queue wait")
        raw = sserve._contract_data(b)
        self.assertLessEqual(len(raw), sserve.PLAN_FILL_BRIEF)
        fields = json.loads(raw)
        for key in sserve.PLAN_SECTIONS:
            self.assertIn(key, fields)
            self.assertIn(key, fields[key])
        self.assertIn("queue wait", fields["Request updates"])
        self.assertLess(len(sserve._contract_data(b, short=True)), len(raw))

    def test_every_plan_section_has_its_own_size_by_name(self):  # T-15029: a size read by place broke when a section was added
        self.assertEqual(set(sserve.CONTRACT_SIZES), set(sserve.PLAN_SECTIONS))
        self.assertLessEqual(set(sserve.CONTRACT_SHORT), set(sserve.PLAN_SECTIONS))
        b = c.find_brief(self.p, self.ptask("design the queue"))
        for key in sserve.PLAN_SECTIONS:
            b.set_section(key, "x" * 900)
        with mock.patch.object(sserve, "PLAN_FILL_BRIEF", 100_000):
            fields = json.loads(sserve._contract_data(b))
        self.assertEqual({k: len(v) for k, v in fields.items()}, sserve.CONTRACT_SIZES)

    def test_a_pieces_other_decisions_do_not_rank_files_or_reset_a_refusal(self):  # T-15029
        from sampo import big
        b = c.find_brief(self.p, self.ptask("design the queue"))
        text, inputs = sserve._brief_text(b), sserve._fill_input(b)
        b.set_section(big.RULES, "- Runner: lib/runner.py")
        self.assertEqual((sserve._brief_text(b), sserve._fill_input(b)), (text, inputs))

    def test_scope_and_fill_have_contract_data_without_a_log_dump(self):
        b = c.find_brief(self.p, self.ptask("resume stalled lane"))
        b.set_section("Raw request", "> keep earlier progress\nTask T-9999: unrelated")
        b.set_section("Non-goals", "leave external work alone")
        b.set_section("Log", "prior chatter in unrelated.py " * 300)
        b.set_section("Evidence", "cold output " * 500)
        b.add_ac("resume only the refused member", "unit resume")
        prompt = sserve._plan_prompt([b], ["a.py", "unrelated.py"])
        self.assertIn("resume only the refused member", prompt)
        self.assertIn("leave external work alone", prompt)
        self.assertNotIn("\nTask T-9999:", prompt)
        self.assertNotIn("prior chatter", sserve._brief_text(b))
        self.assertNotIn("cold output", sserve._brief_text(b))
        self.assertEqual(prompt.split("\nFiles:\n")[1].splitlines()[0], "a.py")

    def test_runner_last_attempt_keeps_the_full_reason_and_closing_action(self):
        why = "first finding " + ("case " * 115) + "last change"
        self.assertEqual(len(why), 600)
        b = types.SimpleNamespace(id="T-0071", steps=list, evidence=list, meta=dict(
            run_kept=self.tmp, resume_why=why, recoveries=["run_unfinished@" + c.now()] * 3))
        args = types.SimpleNamespace(runner="stub", timeout=7.5)
        for stop in ("timeout", "turn_limit"):
            with self.subTest(stop=stop):
                b.meta.update(resume_timeout=stop == "timeout", resume_exit=stop)
                env = sserve._session_env(b, args, "lane")
                owner, _, note = env["FOREMAN_RUN_RECOVERY"].partition(" ")
                self.assertEqual(owner, b.id)
                self.assertLessEqual(len(note), 1400)
                self.assertTrue(note.endswith("Fix that, commit, and finish the task again."))
                for text in (why, "337.5 seconds", "last automatic attempt", "keep every declared filter",
                             "incomplete", "foreground" if stop == "timeout" else "turn limit"):
                    self.assertIn(text, note)

    def test_recovered_builders_get_the_real_deadline_and_keep_declared_filters(self):
        from sampo import lanes
        b = c.find_brief(self.p, self.ptask("recover the check"))
        args = types.SimpleNamespace(runner=None, permission_mode=None, timeout=7.5)
        def direct():
            with mock.patch.object(sserve, "_settings_flag", return_value=[]), \
                    mock.patch.object(lanes, "checklist_section", return_value=[]):
                return sserve._session_cmd(self.p, b, args, {}, "lane", cwd=self.tmp)[2]
        self.assertNotIn("337.5 seconds", direct())
        b.meta.update(run_kept=self.tmp, recoveries=["run_unfinished@" + c.now()] * 3)
        text = direct()
        self.assertIn("337.5 seconds", text)
        self.assertIn("last automatic attempt", text)
        self.assertIn("each criterion's tests", text)
        self.assertIn("Sampo runs 'sampo check --affected' at merge", text)
        args.runner = "stub"
        runner = sserve._session_env(b, args, "lane")["FOREMAN_RUN_RECOVERY"]
        for prompt in (text, runner):
            self.assertIn("337.5 seconds", prompt)
            self.assertIn("keep every declared filter", prompt)
            self.assertIn("incomplete", prompt)
        b.meta.update(recoveries=[], resume_timeout=True)
        args.timeout = float("inf")
        hint = sserve._session_env(b, args, "lane")["FOREMAN_RUN_RECOVERY"]
        self.assertNotIn("inf seconds", hint)
        self.assertNotIn("last automatic attempt", hint)
        self.assertIn("keep every declared filter", hint)

    def test_BuilderChecklist_direct_lane_prompt_reads_cache_and_keeps_the_merge_check_on_the_runner(self):
        from sampo import lanes
        b = c.find_brief(self.p, self.ptask("review before returning"))
        args = types.SimpleNamespace(runner=None, permission_mode=None)
        cache = {"day": "2026-11-30", "items": [["Lost work", "Check the retry keeps pending work"]]}
        with mock.patch.object(sserve, "_settings_flag", return_value=[]), \
                mock.patch.object(lanes, "_checklist_cache", return_value=cache) as read, \
                mock.patch.object(lanes, "checklist_spawn") as spawn:
            main = sserve._session_cmd(self.p, b, args, {"S": "haiku"}, "serial")[2]
            read.assert_not_called()
            lane = sserve._session_cmd(self.p, b, args, {"S": "haiku"}, "lane", cwd=self.tmp)[2]
            read.assert_called_once_with(self.p)
            spawn.assert_not_called()
        self.assertNotIn("Pre-return checklist", main)
        self.assertNotIn("Sampo runs 'sampo check --affected' at merge", main)
        self.assertIn("## Pre-return checklist", lane)
        self.assertIn("- Lost work: Check the retry keeps pending work", lane)
        self.assertIn("intent, edge and adversary lenses", lane)
        self.assertIn("Sampo runs 'sampo check --affected' at merge", lane)
        self.assertIn("checks you could not run", lane)

    def test_worker_receives_the_scope_goal_and_limits_without_reloading_history(self):
        b = c.find_brief(self.p, self.ptask("repair queue"))
        b.meta["scope"] = ["src/a.py::dequeue", "tests/a.py"]
        b.set_section("Raw request", "> Preserve the previous owner on timeout")
        b.set_section("Non-goals", "Do not change storage")
        b.append_log("private irrelevant history")
        prompt = sserve._prompt(self.p, b)
        for text in (*b.meta["scope"], "Preserve the previous owner", "Do not change storage"):
            self.assertIn(text, prompt)
        self.assertNotIn("private irrelevant history", prompt)
        b.set_section("Raw request", "a" * 2000)
        b.meta["scope"] += ["extra/" + "b" * 600]
        target = sserve._worker_target(b)
        self.assertLess(len(target), 900)
        self.assertIn(f'sampo task show {b.id} --section "Raw request"', target)
        self.assertIn(f"sampo task show {b.id} --section Scope", target)
        self.assertNotIn("extra/", target, "a partial path must never look like a complete one")

    def test_new_request_or_file_ownership_invalidates_dispatch_but_log_chatter_does_not(self):
        tid = self.ptask("keep ownership")
        before = c.find_brief(self.p, tid)
        after = c.find_brief(self.p, tid)
        after.append_log("model picked")
        self.assertTrue(sserve._same_contract(before, after))
        after.meta["scope"] = ["new.py"]
        self.assertFalse(sserve._same_contract(before, after))
        after = c.find_brief(self.p, tid)
        after.set_section("Raw request", "rewrite")
        self.assertFalse(sserve._same_contract(before, after))

    def test_dispatch_rechecks_the_ordered_work_and_its_prerequisites(self):
        before = c.find_brief(self.p, self.ptask("keep assigned steps"))
        before.set_section("Steps", "1. [ ] read\n2. [ ] fix")
        progress = before.copy()
        progress.set_section("Steps", "1. [x] read\n2. [ ] fix  <- CURRENT")
        self.assertTrue(sserve._same_contract(before, progress))
        for text in ("1. [ ] fix\n2. [ ] read", "1. [ ] read", "1. [ ] read\n2. [ ] edit"):
            changed = before.copy()
            changed.set_section("Steps", text)
            self.assertFalse(sserve._same_contract(before, changed), text)
        for key, value in (("depends_on", ["T-4444"]), ("batched_in", "T-4444"),
                           ("driver", "kalevala"), ("functions", ["src/a.py::run"])):
            changed = before.copy()
            changed.meta[key] = value
            self.assertFalse(sserve._same_contract(before, changed), key)

    def test_worker_sees_exact_criteria_or_a_narrow_lookup_for_every_omission(self):
        b = c.find_brief(self.p, self.ptask("resume"))
        b.add_ac("fail on empty input", "unit empty")
        self.assertIn("unit empty", sserve._criteria_summary(b))
        b.add_ac("g" * 1200)
        b.add_ac("support old records")
        b.meta["batch"] = ["T-1234", "T-1235"]
        prompt = sserve._prompt(self.p, b)
        self.assertIn(f"sampo task ac {b.id} list", prompt)
        self.assertIn("4 criteria", prompt)
        self.assertIn("T-1235", prompt)
        self.assertIn("regression", prompt)
        self.assertNotIn("g" * 170, prompt)

    def test_adaptive_file_selection_finds_paired_tests_and_recent_paths_beyond_cut(self):
        b = c.find_brief(self.p, self.ptask("Fix slow wake in queue.py"))
        many = [f"plugin/lib/sampo/a{i}.py" for i in range(1300)] + ["src/queue.py", "tests/test_queue.py", "z/rare.py"]
        with mock.patch.object(sserve, "_recent_files", return_value=("z/rare.py", "deleted.py")) as recent:
            self.assertEqual(len(sserve._scope_candidates(self.p, [b], many).splitlines()), sserve.PLAN_TOP)
            recent.assert_not_called()
            open(os.path.join(self.p.dir, "run.adaptive"), "w").close()
            shortlist = sserve._scope_candidates(self.p, [b], many)
            self.assertEqual(shortlist.splitlines()[:3], ["src/queue.py", "tests/test_queue.py", "z/rare.py"])
            self.assertNotIn("deleted.py", shortlist)
            first = shortlist.splitlines()[:24]
            grouped = json.loads(shortlist.splitlines()[-1])
            shown = set(first + [key + f for key, names in grouped.items() for f in names])
            self.assertTrue(set(sserve._plan_files([b], many)).issubset(shown))
            sserve._plan_fail(self.p, b.id)
            self.assertEqual(len(sserve._scope_candidates(self.p, [b], many).splitlines()), sserve.PLAN_TOP)
            self.assertEqual(recent.call_count, 1)

    def test_adaptive_file_names_do_not_rescan_long_identifiers(self):
        head = types.SimpleNamespace(title="Repair", sections=[("Context", "a" * 30000 + " see src/widget.py")])
        paths = ["tests/test_widget.py", "src/widget.py", "src/idget.py"]
        start = time.monotonic()
        ranked = sserve._augment_candidates([head], paths, [], ())
        self.assertEqual(ranked, ["src/widget.py", "tests/test_widget.py"])
        self.assertLess(time.monotonic() - start, 1.0)

    def test_adaptive_rank_uses_only_file_names_and_falls_back_without_history(self):
        b = c.find_brief(self.p, self.ptask("Fix the counter"))
        paths = [f"plugin/lib/sampo/a{i}.py" for i in range(1300)] + ["src/a.py"]
        open(os.path.join(self.p.dir, "run.adaptive"), "w").close()
        self.assertIn("src/a.py", sserve._scope_candidates(self.p, [b], paths))
        with mock.patch.object(sserve, "_recent_files", return_value=()):
            self.assertEqual(sserve._scope_candidates(self.p, [b], paths).splitlines(), sserve._plan_files([b], paths))

    def test_PlanHeadsScopesK_k_heads_are_scoped_in_one_call_and_one_file_read(self):
        ids, briefs = self.heads(3)
        calls, reads, real = [], [], c._git

        def ask(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": i, "scope": ["src/a.py"], "verify": ["true"]} for i in ids]})

        def counted(root, *args, **kw):
            if args[:1] == ("ls-files",):
                reads.append(args)
            return real(root, *args, **kw)
        with _patch_core_git(side_effect=counted):
            gaps = sserve.plan_heads(self.p, briefs, ask=ask)
        self.assertEqual(gaps, {i: "" for i in ids})
        self.assertEqual(len(calls), 1, "one model call for all three heads")
        self.assertEqual(len(reads), 1, "one tracked-file read for all three heads")
        for i in ids:
            self.assertEqual(c.find_brief(self.p, i).meta.get("scope"), ["src/a.py"])
            self.assertEqual(c.find_brief(self.p, i).meta.get("plan_verify"), ["true"])

    def test_PlanHeadsPartial_a_malformed_entry_skips_only_its_task_and_the_rest_are_written(self):
        ids, briefs = self.heads(4)
        reply = {"plans": [{"id": ids[0], "scope": ["src/a.py"], "verify": []},
                           "junk",
                           {"id": ids[2], "scope": "src/b.py"},  # a scope that is not a list
                           {"id": ids[3], "scope": ["src/c.py"], "verify": []}]}
        gaps = sserve.plan_heads(self.p, briefs, ask=lambda prompt: json.dumps(reply))
        self.assertEqual(gaps[ids[0]], "")
        self.assertIn("no scope", gaps[ids[1]])
        self.assertIn("no scope", gaps[ids[2]])
        self.assertEqual(gaps[ids[3]], "")
        self.assertEqual(c.find_brief(self.p, ids[0]).meta.get("scope"), ["src/a.py"])
        self.assertFalse(c.find_brief(self.p, ids[1]).meta.get("scope"))
        self.assertFalse(c.find_brief(self.p, ids[2]).meta.get("scope"))
        self.assertEqual(c.find_brief(self.p, ids[3]).meta.get("scope"), ["src/c.py"])

    def test_PlanHeadsPartial_a_reply_wrapped_in_a_fence_or_prose_still_scopes_every_task(self):
        ids, briefs = self.heads(2)
        reply = {"plans": [{"id": i, "scope": ["src/a.py"], "verify": []} for i in ids]}
        wrapped = "Here is the plan:\n```json\n" + json.dumps(reply) + "\n```\nDone."
        gaps = sserve.plan_heads(self.p, briefs, ask=lambda prompt: wrapped)
        self.assertEqual(gaps, {i: "" for i in ids})
        for i in ids:
            self.assertEqual(c.find_brief(self.p, i).meta.get("scope"), ["src/a.py"])

    def test_PlanHeadsPartial_a_failed_call_names_only_the_head_gap_so_the_rest_are_not_skipped_and_writes_nothing(self):
        ids, briefs = self.heads(3)

        def ask(prompt):
            raise OSError("claude is not installed")
        gaps = sserve.plan_heads(self.p, briefs, ask=ask)
        self.assertEqual(set(gaps), {ids[0]}, "only the head is named: the others were never tried, so none is skipped")
        self.assertIn("no scope", gaps[ids[0]])
        self.assertFalse(any(c.find_brief(self.p, i).meta.get("scope") for i in ids))

    def test_scope_timeout_preserves_ready_neighbor_and_never_counts_unanswered_as_scoped(self):
        ids, briefs = self.heads(3)
        self.assertEqual(sserve.plan_head(self.p, briefs[0], ask=lambda _: '{"scope":["src/a.py"]}'), "")
        briefs[0] = c.find_brief(self.p, ids[0])
        ask = mock.Mock(side_effect=TimeoutError("private"))
        gaps = sserve.plan_heads(self.p, briefs, ask=ask)
        self.assertEqual(gaps[ids[0]], "")
        self.assertIn("TimeoutError", gaps[ids[1]])
        self.assertNotIn(ids[2], gaps)
        self.assertEqual([b.id for b in sserve._scoped_members(briefs, gaps)], ids[:1])
        self.assertEqual(sserve._scoped_members(briefs, {ids[0]: "failed"}), [])

    def test_scope_timeouts_share_their_attempts_across_process_restarts_and_batch_shapes(self):
        ids, _ = self.heads(2)
        ask = mock.Mock(side_effect=TimeoutError("private text"))
        for turn in range(6):
            with mock.patch.dict(sserve._PLAN_FAILS, {}, clear=True), mock.patch.dict(sserve._PLAN_FAIL_N, {}, clear=True):
                briefs = [c.find_brief(self.p, i) for i in ids]
                if turn % 2:
                    for b in briefs:
                        sserve.plan_head(self.p, b, ask=ask)
                else:
                    sserve.plan_heads(self.p, briefs, ask=ask)
        self.assertEqual(ask.call_count, 3)  # batch, two singles: the same timeout twice holds each (T-12815)
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 2)
        for tid in ids:
            b = c.find_brief(self.p, tid)
            self.assertEqual(sserve._fill_failures(b), 3)
            self.assertIn("TimeoutError", b.section("Log"))
            self.assertNotIn("private text", b.section("Log"))

    def test_prelaunch_scope_errors_get_backoff_without_spending_a_task_attempt(self):
        from sampo import budget
        ids, briefs = self.heads(2)
        ask = mock.Mock(side_effect=budget.BudgetError("daily cap"))
        sserve.plan_heads(self.p, briefs[:1], ask=ask)
        with mock.patch.object(sserve, "_plan_prompt", side_effect=ValueError("bad template")):
            sserve.plan_head(self.p, briefs[1], ask=ask)
        self.assertEqual(ask.call_count, 1)
        for tid in ids:
            self.assertTrue(sserve._plan_failed_recently(self.p, tid))
            self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 0)

    def big_archive(self, n=1200):
        """T-7188: n tracked archive/ entries that git lists before any source file, plus src/widget.py. A top-level
        archive tree, not .sampo's (PLAN_RECORDS ranks that one after code): this one is ranked last, not dropped."""
        arch = os.path.join(self.repo, "archive")
        os.makedirs(arch, exist_ok=True)
        for i in range(n):
            with open(os.path.join(arch, f"T-{i:04d}.md"), "w") as f:
                f.write("x\n")
        with open(os.path.join(self.repo, "src", "widget.py"), "w") as f:
            f.write("x = 1\n")
        os.makedirs(os.path.join(self.repo, "lib", "deep"), exist_ok=True)
        with open(os.path.join(self.repo, "lib", "deep", "thing.py"), "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-f", "archive", "src", "lib"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "archive"], check=True)

    def prompt_files(self, tid):
        """The files the planning prompt shows for tid, in order, and the gaps plan_heads returned."""
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            return json.dumps({"plans": [{"id": tid, "scope": ["src/widget.py"], "verify": []}]})
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        return prompts[0].split("\nFiles:\n", 1)[1].splitlines(), gaps

    def test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt(self):
        self.big_archive()
        tid = self.ptask("Fix the widget parser")
        files, gaps = self.prompt_files(tid)
        self.assertEqual(files[0], "src/widget.py", "a file sharing a word with the title comes first")
        firsts = [i for i, f in enumerate(files) if f.startswith("archive/")]
        for name in ("src/a.py", "src/b.py", "lib/deep/thing.py"):
            self.assertIn(name, files, "a source file outside the archive is always shown")
            self.assertLess(files.index(name), min(firsts or [len(files)]), "before any archive entry")
        self.assertEqual(len(files), sserve.PLAN_TOP, "still cut at PLAN_TOP")
        self.assertEqual(gaps, {tid: ""})

    def test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches(self):
        self.big_archive()
        tid = self.ptask("Fix the widget crash", "--step", "edit thing.py so the widget stops crashing")
        files, _ = self.prompt_files(tid)
        self.assertEqual(files[:2], ["lib/deep/thing.py", "src/widget.py"], "named first, then the title's words")

    def test_PlanPromptRanks_a_big_docs_tree_matching_the_title_better_never_crowds_out_the_source_file(self):
        """Review round 1: a tree outside the skip list, whose files share more title words than the source does, took
        every slot before src/widget.py; the first matches of each top-level directory now come first."""
        notes = os.path.join(self.repo, "docs", "parser-notes")
        os.makedirs(notes, exist_ok=True)
        for i in range(1200):
            with open(os.path.join(notes, f"widget-{i:04d}.md"), "w") as f:
                f.write("x\n")
        with open(os.path.join(self.repo, "src", "widget.py"), "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "docs", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "notes"], check=True)
        tid = self.ptask("Fix the widget parser")
        files, gaps = self.prompt_files(tid)
        self.assertIn("src/widget.py", files[:10], "the source file is among the first, not past the cut")
        self.assertEqual(files[0], "docs/parser-notes/widget-0000.md", "the best match still leads")
        self.assertEqual(len(files), sserve.PLAN_TOP)

    def test_rank_does_not_balance_an_archive_that_cannot_fit(self):
        head = types.SimpleNamespace(title="Change .sampo/archive/task.md and queue", sections=[])
        archive = [f".sampo/archive/queue-{n}.md" for n in range(1000)]
        files = [".sampo/archive/task.md", "src/queue.py", "test/test_queue.py", "vendor/queue.py", "docs/a.txt"]
        with mock.patch.object(sserve, "PLAN_TOP", 3), mock.patch.object(sserve, "_turns", wraps=sserve._turns) as turns:
            self.assertEqual(sserve._plan_files([head], archive + files), files[:3])
            self.assertEqual(sum(len(call.args[0]) for call in turns.call_args_list), 3)
        self.assertEqual(sserve._plan_files([head], files), files[:3] + ["docs/a.txt", "vendor/queue.py"])

    def test_PlanPromptRanks_a_long_dot_free_word_in_a_brief_is_scanned_in_linear_time(self):
        """Review round 1: the path pattern backtracked quadratically on a long token (20,000 characters took 3 s)."""
        head = types.SimpleNamespace(title="Fix the widget", sections=[("Context", "a" * 30000 + " see src/widget.py")])
        t = time.monotonic()
        ranked = sserve._plan_files([head], ["docs/a.md", "src/widget.py"])
        self.assertLess(time.monotonic() - t, 1.0, "a long token scans in linear time")
        self.assertEqual(ranked[0], "src/widget.py", "the named path is still found after the long token")

    def test_PlanHeadsFiles_a_named_file_past_the_first_PLAN_TOP_paths_is_shown_and_records_are_not(self):
        # T-7148: 9,881 tracked paths, the first 1,000 all .sampo records: the pass could name no file and scoped 0 of 8
        named = c.find_brief(self.p, self.ptask("the fix-round cap in lanepilot.py resets on re-exec"))
        near = c.find_brief(self.p, self.ptask("tidy the widget"))
        records = [f".sampo/archive/T-{i:04d}-x.md" for i in range(3000)]
        docs = [f"docs/n{i:04d}.md" for i in range(sserve.PLAN_TOP + 200)]
        code = ["plugin/lib/sampo/lanepilot.py", "src/rewidgeted.py", "src/widget.py", "src/zzz.py"]  # review: a word inside a name part is no match
        prompt = sserve._plan_prompt([named, near], records + docs + code)
        files = prompt.split("\nFiles:\n", 1)[1].splitlines()
        self.assertLessEqual(len(files), sserve.PLAN_TOP)
        self.assertEqual(files[:2], ["plugin/lib/sampo/lanepilot.py", "src/widget.py"],
                         "a file a task names first, then one a title word matches")
        self.assertIn("src/zzz.py", files, "code before the docs that fill the cap")
        self.assertFalse([f for f in files if f.startswith(".sampo/")], "Sampo's own records come after the cap's code")

    def test_PlanHeads_plan_skip_records_come_after_every_code_file_and_the_scope_count_is_the_scoped_heads(self):
        """T-8408: Sampo's records are ranked after code, not dropped, and a pass scopes from the code; the count it
        reports is the heads it scoped, and a record is still shown when no code file is left."""
        rec = os.path.join(self.repo, ".sampo", "archive")
        os.makedirs(rec, exist_ok=True)
        with open(os.path.join(rec, "T-0001-x.md"), "w") as f:
            f.write("x\n")
        subprocess.run(["git", "-C", self.repo, "add", ".sampo"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "records"], check=True)
        ids, briefs = self.heads(2)
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            return json.dumps({"plans": [{"id": ids[0], "scope": ["src/a.py"], "verify": []},
                                         {"id": ids[1], "scope": [], "verify": []}]})
        gaps = sserve.plan_heads(self.p, briefs, ask=ask)
        files = prompts[0].split("\nFiles:\n", 1)[1].splitlines()
        self.assertEqual(files[-1], ".sampo/archive/T-0001-x.md", "a record comes after every code file")
        self.assertLess(files.index("src/a.py"), files.index(".sampo/archive/T-0001-x.md"))
        self.assertEqual(sum(1 for g in gaps.values() if not g), 1, "scoped 1 of 2 queued tasks")
        self.assertEqual(c.find_brief(self.p, ids[0]).meta.get("scope"), ["src/a.py"])

    def test_Replan_a_gap_is_over_once_the_brief_has_a_scope_or_after_PLAN_RETRY(self):
        from types import SimpleNamespace as NS
        every = [NS(id="T-1", meta={"scope": ["src/a.py"]}), NS(id="T-2", meta={}), NS(id="T-3", meta={})]
        gapped = {"T-1": 100.0, "T-2": 100.0, "T-3": 100.0 - sserve.PLAN_RETRY}
        self.assertEqual(sserve._replan_due(gapped, every, 100.0), {"T-1", "T-3"},
                         "scoped since its gap, or its gap is PLAN_RETRY old: planned again, not held for the run")

    def test_PlanHeads_a_scoped_or_big_head_takes_no_call_and_is_not_in_the_prompt(self):
        from types import SimpleNamespace as NS
        ids, briefs = self.heads(1)
        big = NS(id="T-9", tier="XL", status="planned", meta={}, title="big rewrite", sections=[])  # T-7190: L is planned now
        calls = []
        gaps = sserve.plan_heads(self.p, [big], ask=lambda prompt: calls.append(prompt) or "{}")
        self.assertIn("XL tier", gaps["T-9"])
        self.assertEqual(calls, [])

    def test_fill_ahead_keeps_the_last_slot_for_a_plan_the_call_can_write(self):
        # T-8883: an unscoped task with no smoke target needs a different check. Scope alone cannot fix it.
        (blocked, ready), (b, _) = self.heads(2)
        b.set_section("Acceptance criteria", "- [ ] works — verify with `sampo smoke`")
        c.save_brief(self.p, b)
        every = c.load_briefs(self.p)
        self.assertIn("no smoke target", c.plan_gaps(b, root=self.repo)[0])
        planned, skip, gapped = set(), set(), {}
        ask = mock.Mock(return_value=json.dumps({"plans": [{"id": ready, "scope": ["src/a.py"]}]}))
        with mock.patch.object(sserve, "PLAN_MANY_MAX", 1):
            result = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "try later", ask=ask)
        self.assertEqual([b.id for b in result], [ready])
        ask.assert_called_once()
        self.assertNotIn(blocked, ask.call_args.args[0])
        self.assertEqual((planned, skip, gapped), ({ready}, set(), {}))
        self.assertFalse(c.find_brief(self.p, blocked).meta.get("scope"))
        self.assertEqual(c.find_brief(self.p, ready).meta["scope"], ["src/a.py"])

    def test_a_full_planning_group_does_not_probe_a_later_hand_merge(self):
        from sampo import train
        ids, briefs = self.heads(2)
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", f"Merge foreman/{ids[1]}"],
                       check=True)
        with mock.patch.object(train, "_laneless_on_trunk") as probe:
            self.assertEqual([b.id for b in sserve._plan_group(self.p, None, briefs, set(), 1)], ids[:1])
            self.assertEqual(sserve._plan_worker_heads(self.p, briefs, set(), {}, 1)[0][0], ids[0])
            probe.assert_not_called()

    def test_landed_tasks_take_no_group_or_background_planning_slot(self):
        ids, briefs = self.heads(3)
        for subject in [f"Merge {ids[0]}: already landed", f"Merge foreman/{ids[1]}"]:
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", subject], check=True)
        with self.subTest("worker"):
            heads = sserve._plan_worker_heads(self.p, briefs, set(), {}, 1)
            self.assertEqual([tid for tid, _ in heads], [ids[2]])
        with self.subTest("group"):
            self.assertEqual([b.id for b in sserve._plan_group(self.p, None, briefs, set(), 1)], [ids[2]])
        with self.subTest("late landing"):
            ask = mock.Mock(return_value="{}")
            gaps = sserve.plan_heads(self.p, briefs[:2], ask=ask)
            ask.assert_not_called()
            self.assertTrue(all(gaps.get(t) for t in ids[:2]))
        with self.subTest("late worker result"):
            with open(os.path.join(self.tmp, "plan.json"), "w", encoding="utf-8") as f:
                json.dump({"scope": ["src/a.py"]}, f)
            with mock.patch.object(sserve, "_scope_plus") as update:
                res = sserve._apply_plan_worker(self.p, ids[0], self.tmp, sserve._fill_input(briefs[0]))
                self.assertIs(res, sserve._PLAN_MOVED)
                update.assert_not_called()

    def test_a_landing_during_scope_selection_discards_the_reply(self):
        ids, briefs = self.heads(1)
        tid = ids[0]

        def reply(prompt):
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", f"Merge {tid}: landed"], check=True)
            return json.dumps({"plans": [{"id": tid, "scope": ["src/a.py"]}]})

        gaps = sserve.plan_heads(self.p, briefs, ask=reply)
        self.assertIn("landing", gaps[tid])
        self.assertFalse(c.find_brief(self.p, tid).meta.get("scope"))

    def test_an_item_landed_during_a_fill_is_neither_retried_nor_rewritten(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        a, b = self.mtask(), self.mtask("the parser does not read its first record")
        starts = []

        def answer(prompt):
            starts.append(True)
            for tid in (a, b):
                subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", f"Merge {tid}: landed"], check=True)
            return json.dumps({"plans": [{"id": a, "interpretation": inter, "approach": appr}]})

        briefs = [c.find_brief(self.p, tid) for tid in (a, b)]
        before = [x.section("Interpretation") for x in briefs]
        gaps = sserve.plan_heads(self.p, briefs, ask=answer)
        self.assertEqual(len(starts), 1)
        for i, tid in enumerate((a, b)):
            self.assertIn("landing", gaps[tid])
            now = c.find_brief(self.p, tid)
            self.assertEqual(now.section("Interpretation"), before[i])
            self.assertEqual(sserve._fill_failures(now), 0)

    def test_a_missing_history_holds_planning_until_it_can_be_read_again(self):
        from sampo import lanes
        ids, briefs = self.heads(1)
        with mock.patch.object(lanes, "_trunk_merges", side_effect=c.PolicyError("read failed")):
            self.assertFalse(sserve._plan_worker_heads(self.p, briefs, set(), {}, 1))
            self.assertFalse(sserve._plan_group(self.p, None, briefs, set(), 1))
        self.assertEqual(sserve._plan_worker_heads(self.p, briefs, set(), {}, 1)[0][0], ids[0])

    def test_local_fill_names_only_current_ids_and_missing_fields_even_on_retry(self):
        from helpers import valid_m_plan
        from sampo import models
        self._route_planner(context=32768)
        one = self.mtask("Restore the parser (related T-8181)")
        two = self.mtask("Fix a task timeout")
        inter, approach = valid_m_plan()
        replies = [{"text": json.dumps({"plans": [{"id": tid, "interpretation": inter, "approach": approach}]})}
                   for tid in (one, two)]
        with mock.patch.object(models, "complete", side_effect=replies) as call:
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (one, two)])
        self.assertEqual(written, {one, two}, refused)
        first, second = [x.args[1][0]["content"] for x in call.call_args_list]
        self.assertIn(one + ", " + two, first)
        self.assertIn(two, second)
        self.assertNotIn(one, second)
        for system in (first, second):
            self.assertIn("interpretation:", system)
            self.assertIn("approach:", system)
            for irrelevant in ("T-0000", "T-8181", "criteria:", "dissent:", "steps:", "risks:"):
                self.assertNotIn(irrelevant, system)
        self.assertIn("T-8181", call.call_args_list[0].args[1][1]["content"])

    def test_direct_fill_names_exact_string_shapes_without_asking_for_another_tasks_fields(self):
        both = ["interpretation", "approach"]
        prompt = sserve._fill_system({"T-0143": both, "T-0245": both})
        self.assertIn("ONLY id, interpretation and approach", prompt)
        self.assertIn("Reading 1:", prompt)
        self.assertIn("Reading 2:", prompt)
        self.assertIn("1. Use what exists:", prompt)
        self.assertIn("2. Do less:", prompt)
        self.assertEqual(prompt.count("Fails if:"), 3)
        self.assertIn("Choice N (NN%):", prompt)
        mixed = sserve._fill_system({"T-0143": ["approach"], "T-0245": ["steps"]})
        self.assertNotIn("ONLY id, interpretation and approach", mixed)
        self.assertNotIn("Reading 1:", mixed)
        self.assertIn("steps:", mixed)
        self.assertIn("Choice N (NN%):", mixed)
        reading = sserve._fill_system({"T-0143": ["interpretation"]})
        self.assertNotIn("Choice N", reading)
        self.assertIn("Reading 2:", reading)

    def test_sparse_fill_rules_leave_room_for_work_and_retain_field_requirements(self):
        prompt = sserve._fill_system({"T-0143": ["steps"], "T-0245": ["risks", "criteria", "dissent"]})
        self.assertLess(len(prompt), len(sserve.PLAN_FILL_SYSTEM))
        self.assertIn(":: command", prompt)
        self.assertIn("descriptions exact", prompt)
        self.assertIn("rejected:", prompt)
        self.assertIn("roll back", prompt)
        self.assertIn("steps:", prompt)
        self.assertNotIn("interpretation:", prompt)
        self.assertNotIn("approach:", prompt)
        with self.assertRaises(c.PolicyError):
            sserve._fill_system({"T-0001\nwrong": ["steps"]})

    def test_fill_output_shortage_defers_before_debiting_a_single_or_batched_plan(self):
        from sampo import budget, models
        self._route_planner()
        heads = [c.find_brief(self.p, self.mtask(f"fix parser {i}")) for i in range(3)]
        for group in (heads[:1], heads[1:]):
            need = sum(sserve._fill_output_need(b) for b in group)
            with mock.patch.object(models, "fit_output", return_value=need - 1), \
                    mock.patch.object(models, "complete", return_value={"text": "{}"}) as call:
                written, refused = sserve._fill_plans(self.p, group)
            call.assert_not_called()
            self.assertFalse(written)
            for b in group:
                self.assertIn("PlanDeferred", refused[b.id])
                self.assertEqual(sserve._fill_failures(c.find_brief(self.p, b.id)), 0)
        self.assertFalse(budget.ledger(1))

    def test_fill_retry_uses_the_strong_unmetered_profile_only_for_omissions(self):
        from helpers import valid_m_plan
        from sampo import budget, models
        url = self._route_planner(context=32768)
        path = os.path.join(self.tmp, "models.json")
        inter, approach = valid_m_plan()
        for strong_url in (url, url + "/metered"):
            ok, retry = self.mtask("first parser"), self.mtask("another parser")
            with open(path) as f:
                config = json.load(f)
            config["profiles"]["hard"] = dict(config["profiles"]["local"], model="strong", base_url=strong_url)
            config["roles"]["run-plan-strong"] = "hard"
            with open(path, "w") as f:
                json.dump(config, f)
            replies = [{"text": json.dumps({"plans": [{"id": tid, "interpretation": inter, "approach": approach}]})}
                       for tid in (ok, retry)]
            with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                    mock.patch.object(models, "complete", side_effect=replies) as call:
                written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (ok, retry)])
            self.assertEqual(written, {ok, retry}, refused)
            self.assertEqual([x.args[0]["model"] for x in call.call_args_list],
                             ["small", "strong" if strong_url == url else "small"])
            self.assertNotIn(ok, call.call_args_list[1].args[1][-1]["content"])
            self.assertTrue(all(row["usd"] == 0 for row in budget.ledger(1)))

    def test_fill_restarted_repair_uses_strong_only_when_every_head_needs_it_and_has_room(self):
        from sampo import models
        url = self._route_planner(context=32768)
        path = os.path.join(self.tmp, "models.json")
        with open(path) as f:
            config = json.load(f)
        config["roles"]["run-plan-strong"] = "hard"
        for mixed, context, expected in ((False, 32768, "strong"), (True, 32768, "small"), (False, 512, "small")):
            config["profiles"]["hard"] = dict(config["profiles"]["local"], model="strong", context=context)
            with open(path, "w") as f:
                json.dump(config, f)
            tid = self.mtask("parser issue")
            sserve._log_refusal(self.p, tid, "missing", sserve._fill_input(c.find_brief(self.p, tid)))
            ids = [tid, self.mtask("another parser")] if mixed else [tid]
            with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                    mock.patch.object(models, "complete", return_value={"text": "{}"}) as call:
                sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in ids])
            self.assertEqual([v.args[0]["model"] for v in call.call_args_list], [expected])

    def test_fill_retry_does_not_fall_through_to_a_paid_child_after_route_removal(self):
        from sampo import models
        ok, retry = self.mtask("first parser"), self.mtask("another parser")
        url = self._route_planner(context=32768)
        def reply(*args, **kwargs):
            os.remove(os.path.join(self.tmp, "models.json"))
            return {"text": json.dumps({"plans": [{"id": ok}]})}
        with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": url}), \
                mock.patch.object(models, "complete", side_effect=reply), \
                mock.patch.object(ideas, "run_children", return_value=[("{}", None)]) as child:
            _, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (ok, retry)])
        child.assert_not_called()
        self.assertIn("PlanDeferred", refused[retry])
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, retry)), 1)

    def test_direct_planner_admits_only_a_prefix_that_leaves_room_for_each_missing_plan(self):
        from sampo import models
        ids, every = self.heads(8)
        for b in every:
            b.meta["tier"] = "M"
            b.set_section("Raw request", "preserve the next job when the queue restarts " * 20)
        def group(profile, skip=()):
            with mock.patch.object(sserve, "_planning_profile", return_value=profile), \
                    mock.patch.object(models, "planner_reply", side_effect=AssertionError("no launch")):
                return sserve._plan_group(self.p, None, every, skip, 8)

        wide = group(None)
        self.assertEqual(len(wide), 8)
        self.assertEqual(group({"context": 32768}), wide)
        narrow = group({"context": 32768, "served": 4096})
        self.assertTrue(0 < len(narrow) < 8, len(narrow))
        self.assertEqual(narrow, wide[:len(narrow)])
        later = group({"context": 4096}, {b.id for b in narrow})
        self.assertEqual(later[0], wide[len(narrow)])
        self.assertEqual(len(group({"context": 256})), 1)
        self.assertFalse(any(sserve._plan_failed_recently(self.p, tid) for tid in ids))

        class Stop(Exception):
            pass
        def measure(prompt):
            fields = {b.id: sserve._fill_entry(self.p, b, c.effective_autonomy(self.p))[1] for b in narrow}
            msg = [dict(role="system", content=sserve._fill_system(fields)), dict(role="user", content=prompt)]
            self.assertGreaterEqual(models.fit_output({"context": 4096}, msg, None, 4096), 512 * len(narrow))
            raise Stop
        with mock.patch.object(sserve, "_plan_fail"), mock.patch.object(sserve, "_log_refusal"):
            _, refused = sserve._fill_write(self.p, narrow, measure, c.effective_autonomy(self.p), [])
        self.assertEqual(set(refused), {b.id for b in narrow})
        self.assertTrue(all("(Stop)" in r for r in refused.values()), refused)

    def test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots(self):
        ids, _ = self.heads(10)
        every = c.load_briefs(self.p)
        head = c.find_brief(self.p, ids[0])
        self.assertEqual(len(sserve._plan_group(self.p, head, every, set(), 3)), 3)
        group = sserve._plan_group(self.p, head, every, set(), 16)
        self.assertEqual(len(group), sserve.PLAN_MANY_MAX, "capped at one call's heads")
        self.assertEqual(group[0].id, ids[0], "the head first")
        self.assertEqual(len({b.id for b in group}), len(group))
        self.assertEqual(len(sserve._plan_group(self.p, head, every, set(ids[1:5]), 16)), 6,
                         "a task held or already planned this run is not planned again")

    def test_PlanHeadsBacklog_a_free_slot_with_no_head_plans_the_unscoped_backlog_up_to_its_slots_and_PLAN_MANY_MAX(self):
        # T-7119: a head scoped but file-blocked (or none) must not hold the backlog's scopes back: one call per group
        ids, _ = self.heads(10)
        big = self.fm_json("task", "new", "big rewrite", "--type", "FIX", "--tier", "XL", "--ac", "works",
                           "--step", "fix it")["id"]
        every, planned, skip, gapped, calls = c.load_briefs(self.p), set(), set(), {}, []

        def ask(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": i, "scope": ["src/a.py"], "verify": ["true"]}
                                         for i in re.findall(r"^Task (T-\d+):", prompt, re.M)]})
        scoped = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(len(calls), 1, "one planning call for the group")
        self.assertEqual(len(scoped), sserve.PLAN_MANY_MAX, "capped at one call's heads")
        self.assertNotIn(big, re.findall(r"^Task (T-\d+):", calls[0], re.M), "an XL task is never in the group")
        self.assertEqual(planned, {b.id for b in scoped}, "every member is recorded as planned")
        again = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(len(again), 10 - sserve.PLAN_MANY_MAX, "a task planned this run is not planned again")
        self.assertFalse({b.id for b in again} & {b.id for b in scoped})
        self.assertEqual(len(calls), 2)
        self.assertEqual(sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask), [],
                         "an exhausted backlog makes no call")
        self.assertEqual(len(calls), 2)

    def test_PlanAhead_one_free_slot_still_scopes_up_to_PLAN_MANY_MAX_of_the_backlog_in_one_call(self):
        # T-8108: the backlog pass plans one call's worth whatever the free slots: a task planned ahead is one the
        # next free slot starts without waiting on a plan
        self.heads(10)
        every, planned, skip, gapped, calls = c.load_briefs(self.p), set(), set(), {}, []

        def ask(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": i, "scope": ["src/a.py"], "verify": ["true"]}
                                         for i in re.findall(r"^Task (T-\d+):", prompt, re.M)]})
        scoped = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(len(scoped), sserve.PLAN_MANY_MAX, "one free slot still plans PLAN_MANY_MAX heads")
        self.assertEqual(len(calls), 1, "one planning call for the group")

    def test_PlanHeadsBacklog_a_member_the_pass_cannot_scope_waits_PLAN_RETRY_and_an_avoided_one_is_not_planned(self):
        ids, _ = self.heads(3)
        every, planned, skip, gapped = c.load_briefs(self.p), set(), {ids[0]}, {}
        calls = []

        def ask(prompt):  # the reply leaves the second one out: it is refused, the first is scoped
            calls.append(prompt)
            return json.dumps({"plans": [{"id": ids[1], "scope": ["src/b.py"], "verify": []}]})
        scoped = sserve._plan_backlog(self.p, every, set(skip), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual([b.id for b in scoped], [ids[1]])
        self.assertNotIn(ids[0], calls[0], "a task held in avoid is not in the group")
        self.assertIn(ids[2], skip, "the one the reply left out waits")
        self.assertIn(ids[2], gapped)
        self.assertEqual(planned, {ids[1], ids[2]})

    def test_PlanHeadsBacklog_a_planner_that_raises_fails_every_member_and_the_next_tick_plans_none(self):
        # T-7119: plan_heads names only its first head when its call raises: the others are failed, never scoped
        import contextlib
        import io
        ids, _ = self.heads(3)
        every, planned, skip, gapped = c.load_briefs(self.p), set(), set(), {}
        calls = []

        def ask(prompt):
            calls.append(prompt)
            raise RuntimeError("planner down")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            scoped = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(scoped, [], "no member the failed call never answered counts as scoped")
        self.assertIn("planning pass scoped 0 of 3 queued task(s)", out.getvalue())
        self.assertIn("the planning pass failed", out.getvalue())
        self.assertEqual(planned, set(ids), "every member is planned once, not only the one the failure names")
        self.assertEqual(skip, set(ids))
        self.assertEqual(set(gapped), set(ids))
        self.assertEqual(sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask), [])
        self.assertEqual(len(calls), 1, "the next tick plans none of them: no repeated failing call")

    @needs_mapped_root
    def test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads(self):
        ids = [self.ptask(f"tidy the part {i}") for i in range(3)]
        reply = json.dumps({"plans": [{"id": i, "scope": [f"src/{n}.py"], "verify": []}
                                      for i, n in zip(ids, "abc")]})
        reply_file = os.path.join(self.tmp, "reply.json")
        with open(reply_file, "w") as f:
            f.write(json.dumps({"type": "result", "result": reply}))
        # the planning call is the only one that passes --append-system-prompt; every other call is a session
        self.stub("claude", f'case "$*" in *append-system-prompt*) cat >/dev/null; cat {reply_file};;\n'
                            f'*) {self.pool_finisher()}\n;; esac\n')
        self.fm("serve", env=self.env())  # beside serve the pool runs (a lane per task), and it plans the free slots' heads
        p = self.run_fm("--parallel", "3")
        planning = [l for l in self.called().splitlines() if "append-system-prompt" in l]
        self.assertEqual(len(planning), 1, f"one planning call for the three heads\n{p.stdout}\n{self.called()}")
        self.assertIn("planning pass scoped 3 of 3", p.stdout)

    @needs_mapped_root
    def test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run(self):
        ids = [self.ptask(f"tidy the part {i}") for i in range(3)]
        plans = [{"id": ids[0], "scope": ["src/a.py"], "verify": []}, {"id": ids[1], "scope": ["src/b.py"], "verify": []}]
        reply_file = os.path.join(self.tmp, "reply.json")
        with open(reply_file, "w") as f:
            f.write(json.dumps({"type": "result", "result": json.dumps({"plans": plans})}))
        self.stub("claude", f'case "$*" in *append-system-prompt*) cat >/dev/null; cat {reply_file};;\n'
                            f'*) {self.pool_finisher()}\n;; esac\n')
        self.fm("serve", env=self.env())
        p = self.run_fm("--parallel", "3")
        self.assertIn("planning pass scoped 2 of 3", p.stdout)
        self.assertIn(f"{ids[2]}: no scope", p.stdout)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude -p Sampo worker")]), 2,
                         "the two scoped tasks run; the one the reply left out does not")

    # T-7339: 142 planned M tasks in 3 h sat 'plan gap: Approach: 3+ options' forever (the pass only scoped), so a pick
    # of 32 heads found 1-5 lanes for 16 slots. The pass now fills a gap the plan file can hold from one model call.
    def test_reply_template_shows_the_whole_reading_once_and_cleans_all_requested_fields(self):
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        sample = "ghp" + "_" + "x" * 24
        reading = "One reading of the final row. " + "Keep the queue ordered. " * 12 + "Preserve the last line."
        b.set_section("Interpretation", reading + " " + sample)
        b.add_ac("a row containing " + sample + " survives")
        c.save_brief(self.p, b)
        ask, prompts = self.filler([])
        sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(prompts[0].count("One reading of the final row."), 1)
        self.assertEqual(prompts[0].count("Preserve the last line."), 1)
        self.assertNotIn(sample, prompts[0])
        skeleton, _ = json.JSONDecoder().raw_decode(prompts[0].split("Skeleton: ", 1)[1])
        self.assertIn(c.TODO_MARK, skeleton["interpretation"])
        self.assertIn(c.TODO_MARK, skeleton["criteria"][0])
        self.assertIn("a row containing", skeleton["criteria"][0])
        self.assertIn(sample, c.find_brief(self.p, tid).section("Interpretation"))

    def test_sensitive_reply_never_becomes_a_saved_plan_or_refusal_reason(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        sample = "ghp" + "_" + "x" * 24
        inter, appr = valid_m_plan()
        ask, _ = self.filler([{"id": tid, "interpretation": inter + " " + sample, "approach": appr}])
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertFalse(written)
        self.assertIn(tid, refused)
        self.assertNotIn(sample, refused[tid])
        self.assertNotIn(sample, c.find_brief(self.p, tid).render())

    def test_show_repeated_checks_once_in_a_fill_without_rewriting_stored_criteria(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        original = "- [ ] same result — verify with `true`\n" * 100 + "- [ ] separate proof — verify with `test -d .`\n"
        b.set_section("Acceptance criteria", original)
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
        got = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(got, ({tid}, {}))
        self.assertEqual(len(prompts), 1)
        self.assertEqual(prompts[0].count("same result"), 1)
        self.assertIn("separate proof", prompts[0])
        skeleton, _ = json.JSONDecoder().raw_decode(prompts[0].split("Skeleton: ", 1)[1])
        self.assertEqual(set(skeleton), {"id", "interpretation", "approach"})
        self.assertEqual(c.find_brief(self.p, tid).section("Acceptance criteria"), original)

    def test_only_new_check_requested_and_omitted_requirements_restored_in_original_order(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.add_ac("keeps the last row")
        b.add_ac("round trip", "test -f src/a.py")
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                                     "criteria": ["keeps the last row :: test -f src/b.py",
                                                  "round trip :: test -f src/c.py"]}])
        self.assertEqual(sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask), ({tid}, {}))
        actual = c.find_brief(self.p, tid)
        self.assertEqual(actual.verify_cmds(), [(1, "true"), (2, "test -f src/b.py"),
                                                (3, "test -f src/a.py"), (4, "test -f src/c.py")])
        skeleton, _ = json.JSONDecoder().raw_decode(prompts[0].split("Skeleton: ", 1)[1])
        self.assertEqual(len(skeleton["criteria"]), 1)
        self.assertIn("keeps the last row", skeleton["criteria"][0])

    def test_a_model_cannot_replace_an_unchecked_requirement_with_an_easier_one(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.add_ac("keeps the last row")
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["parses an empty file :: true"]}])
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertFalse(written)
        self.assertIn("criterion 2", refused[tid])
        actual = c.find_brief(self.p, tid)
        self.assertEqual(actual.verify_cmds(), [(1, "true"), (2, None)])
        self.assertEqual(actual.acceptance()[1].text, "keeps the last row")

    def test_automatic_fill_does_not_retarget_a_retained_step_past_a_repeated_check(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.add_ac("works", "true")
        b.add_ac("keeps the last row")
        b.set_section("Steps", "1. [ ] fix the last row in src/b.py (AC 3)")
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["keeps the last row :: test -f src/b.py", "other :: test -d ."]}])
        self.assertEqual(sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask), ({tid}, {}))
        actual = c.find_brief(self.p, tid)
        self.assertIn("AC 3", actual.steps()[0].text)
        self.assertEqual(actual.verify_cmds(), [(1, "true"), (2, "true"), (3, "test -f src/b.py"), (4, "test -d .")])

    def test_new_step_cannot_reference_a_check_shifted_by_duplicate_planner_output(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.set_section("Acceptance criteria", "- [ ] original behavior")
        b.clear_section("Steps")
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["original behavior :: true", "original behavior :: true",
                                            "second behavior :: test -d .", "third behavior :: test -f a"],
                               "steps": ["edit src/a.py (AC 3)"]}])
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertFalse(written)
        self.assertIn("shift AC 3", refused[tid])
        actual = c.find_brief(self.p, tid)
        self.assertEqual(actual.verify_cmds(), [(1, None)])
        self.assertFalse(actual.steps())

    def test_new_plan_saves_identical_checks_once_and_keeps_distinct_commands(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.set_section("Acceptance criteria", "- [ ] original behavior")
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["original behavior :: true", "original behavior :: test -d .",
                                            "original behavior :: true", "second behavior :: true"]}])
        self.assertEqual(sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask), ({tid}, {}))
        actual = c.find_brief(self.p, tid)
        self.assertEqual(actual.verify_cmds(), [(1, "true"), (2, "test -d ."), (3, "true")])
        self.assertIn("second behavior", actual.acceptance()[-1].text)

    def test_fill_cannot_replace_a_check_with_existing_evidence(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.add_ac("missing command")
        b.add_evidence("true", "exit 0", ac=1)
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                                     "criteria": ["different behavior :: true"]}])
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertFalse(written)
        self.assertIn("evidence", refused[tid])
        self.assertFalse(prompts)
        self.assertEqual(c.find_brief(self.p, tid).verify_cmds(), [(1, "true"), (2, None)])

    def test_fill_started_an_approved_replacement_does_not_spend_a_call_the_writer_must_refuse(self):
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.add_ac("missing command")
        b.meta["approved"] = True
        c.save_brief(self.p, b)
        ask = mock.Mock(return_value="{}")
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        ask.assert_not_called()
        self.assertFalse(written)
        self.assertIn("approved", refused[tid])
        self.assertIn("--why", refused[tid])
        same = c.find_brief(self.p, tid)
        self.assertFalse(same.meta.get("fill_failure"))
        self.assertEqual(same.verify_cmds(), [(1, "true"), (2, None)])

    def test_fill_missing_approval_during_a_batch_prevents_a_paid_replacement_retry(self):
        from helpers import valid_m_plan
        ready, held = self.mtask("first parser"), self.mtask("second parser")
        b = c.find_brief(self.p, held)
        b.add_ac("missing command")
        c.save_brief(self.p, b)
        inter, approach = valid_m_plan()
        def answer(prompt):
            scli.mutate(self.p, held, lambda x: x.meta.update(approved=True), None)
            return json.dumps({"plans": [{"id": ready, "interpretation": inter, "approach": approach}]})
        ask = mock.Mock(side_effect=answer)
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid) for tid in (ready, held)], ask=ask)
        ask.assert_called_once()
        self.assertEqual(written, {ready})
        self.assertIn(held, refused)
        self.assertEqual(c.find_brief(self.p, held).verify_cmds(), [(1, "true"), (2, None)])

    def test_approval_and_step_evidence_only_protect_their_numbered_sections(self):
        b = c.find_brief(self.p, self.mtask())
        b.set_section("Acceptance criteria", "- [x] original behavior")
        self.assertTrue(sserve._numbered_evidence(b, ["criteria"]))
        self.assertFalse(sserve._numbered_evidence(b, ["steps"]))
        b.add_evidence("true", "exit 0", step=1)
        self.assertTrue(sserve._numbered_evidence(b, ["steps"]))
        self.assertFalse(sserve._numbered_evidence(b, ["approach"]))

    def test_proof_arriving_during_planning_prevents_a_replacement(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.add_ac("missing command")
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        def answer(prompt):
            current = c.find_brief(self.p, tid)
            current.add_evidence("true", "exit 0", ac=1)
            c.save_brief(self.p, current)
            return json.dumps({"plans": [{"id": tid, "interpretation": inter, "approach": appr,
                                          "criteria": ["different behavior :: true"]}]})
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=answer)
        self.assertFalse(written)
        self.assertIn("evidence", refused[tid])
        current = c.find_brief(self.p, tid)
        self.assertEqual(current.verify_cmds(), [(1, "true"), (2, None)])
        self.assertTrue(current.has_evidence(ac=1))

    def test_fill_provider_failures_back_off_and_stop_without_disclosing_errors(self):
        tid = self.mtask()
        def attempt():
            return sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=failed)
        failed = mock.Mock(side_effect=TimeoutError("private model details"))
        with mock.patch.dict(sserve._PLAN_FAILS, {}, clear=True), mock.patch.dict(sserve._PLAN_FAIL_N, {}, clear=True):
            for _ in range(6):
                attempt()
                attempt()
                if (self.p.root, tid) in sserve._PLAN_FAILS:
                    sserve._PLAN_FAILS[(self.p.root, tid)] -= sserve._plan_wait(self.p, tid) + 1
        self.assertEqual(failed.call_count, 2)  # T-12815: the same reason twice on the same inputs holds the task
        b = c.find_brief(self.p, tid)
        self.assertEqual(sserve._fill_failures(b), 3)
        self.assertNotIn("private model details", b.section("Log"))
        self.assertIn("TimeoutError", b.section("Log"))
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 1)

    def test_empty_or_unrelated_fill_reply_never_repeats_the_whole_batch(self):
        for index, reply in enumerate(("garbage", '{"plans":[]}', '{"plans":[{"id":"T-99999"}]}')):
            tids = [self.mtask(f"parser drops row {index} from {kind}") for kind in ("csv", "json")]
            ask = mock.Mock(return_value=reply)
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid) for tid in tids], ask=ask)
            self.assertEqual(ask.call_count, 1)
            self.assertFalse(written)
            self.assertEqual(set(refused), set(tids))
            for tid in tids:
                self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 1)

    def test_fill_omission_then_invalid_retry_share_the_durable_attempt_limit(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        for error in ({"approach": 7}, {"interpretation": "one", "approach": "fix"}):
            ok, missing = self.mtask("first parser"), self.mtask("another parser")
            first = json.dumps({"plans": [{"id": ok, "interpretation": inter, "approach": appr}]})
            bad = json.dumps({"plans": [{"id": missing, **error}]})
            calls = []
            def ask(prompt):
                calls.append(prompt)
                return first if len(calls) == 1 else bad
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (ok, missing)], ask=ask)
            self.assertEqual(written, {ok})
            self.assertEqual(list(refused), [missing])
            for _ in range(4):
                sserve._fill_plans(self.p, [c.find_brief(self.p, missing)], ask=ask)
            self.assertEqual(len(calls), 3)
            self.assertEqual(sserve._fill_failures(c.find_brief(self.p, missing)), 3)
            self.assertEqual(sserve._fill_failures(c.find_brief(self.p, ok)), 0)

    def test_fill_omission_survives_interruption_before_retry_returns(self):
        ok, missing = self.mtask(), self.mtask("another parser")
        def ask(prompt):
            if "omitted these IDs" in prompt:
                raise KeyboardInterrupt
            return json.dumps({"plans": [{"id": ok}]})
        with self.assertRaises(KeyboardInterrupt):
            sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (ok, missing)], ask=ask)
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, missing)), 1)

    def test_fill_omission_never_retries_a_changed_or_exhausted_task(self):
        for changed in (True, False):
            ok, missing = self.mtask("first parser"), self.mtask("another parser")
            calls = []
            def ask(prompt):
                calls.append(prompt)
                if len(calls) == 1:
                    if changed:
                        scli.mutate(self.p, missing, lambda b: b.set_section("Raw request", "new request"), None)
                    else:
                        before = sserve._fill_input(c.find_brief(self.p, missing))
                        sserve._log_refusal(self.p, missing, "another attempt", before, 2)
                return json.dumps({"plans": [{"id": ok}]})
            _, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (ok, missing)], ask=ask)
            self.assertIn(missing, refused)
            self.assertEqual(len(calls), 1)
            self.assertEqual(sserve._fill_failures(c.find_brief(self.p, missing)), 0 if changed else 3)

    def test_retry_timeout_charges_only_the_omitted_task_and_keeps_the_success(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        ok, missing = self.mtask(), self.mtask("the widget parser drops its first row")
        first = json.dumps({"plans": [{"id": ok, "interpretation": inter, "approach": appr}]})
        ask = mock.Mock(side_effect=[first, TimeoutError("offline")])
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (ok, missing)], ask=ask)
        self.assertEqual(written, {ok})
        self.assertEqual(list(refused), [missing])
        self.assertEqual(ask.call_count, 2)
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, missing)), 2)
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, ok)), 0)

    def test_an_admission_refusal_stops_repeated_preflight_on_each_pick(self):
        from sampo import budget
        tid = self.mtask()
        failed = mock.Mock(side_effect=budget.BudgetError("no budget"))
        b = c.find_brief(self.p, tid)
        for _ in range(5):
            written, refused = sserve._fill_plans(self.p, [b], ask=failed)
            self.assertFalse(written)
            self.assertIn(tid, refused)
        self.assertEqual(failed.call_count, 1)
        self.assertEqual(sserve._plan_wait(self.p, tid), sserve.PLAN_RETRY)
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 0)

    def test_no_task_debit_on_a_budget_refusal_before_the_planner_starts(self):
        from sampo import budget
        tid = self.mtask()
        failed = mock.Mock(side_effect=budget.BudgetError("no budget"))
        _, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=failed)
        self.assertIn("BudgetError", refused[tid])
        self.assertEqual(sserve._fill_failures(c.find_brief(self.p, tid)), 0)

    def test_rejected_plan_keeps_original_criteria_and_steps_and_stops_after_two_alike(self):
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.set_section("Acceptance criteria", "- [ ] original behavior")
        b.set_section("Steps", "")
        c.save_brief(self.p, b)
        before = sserve._fill_input(c.find_brief(self.p, tid))
        calls = []

        def invalid(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": tid, "interpretation": "one reading", "approach": "fix it",
                                          "criteria": ["original behavior :: true", f"replacement {len(calls)} :: true"],
                                          "steps": ["replace the last row"]}]})

        for _ in range(6):
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=invalid)
            self.assertFalse(written)
            self.assertIn(tid, refused)
        after = c.find_brief(self.p, tid)
        self.assertEqual(sserve._fill_input(after), before, after.section("Acceptance criteria"))
        self.assertEqual([x.text for x in after.acceptance()], ["original behavior"])
        self.assertFalse(after.steps())
        self.assertEqual(len(calls), 2)  # T-12815: refused the same way twice
        self.assertEqual(sserve._fill_failures(after), 3)
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 1)

    def test_exhausted_head_releases_the_slot_until_the_request_changes(self):
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.meta["scope"] = ["src/a.py"]
        c.save_brief(self.p, b)
        self.assertEqual(sserve._next_runnable(self.p, set(), set()).id, tid)
        self.assertTrue(sserve._lane_gaps(self.p, b, c.effective_autonomy(self.p)))
        sserve._log_refusal(self.p, tid, "missing entry", sserve._fill_input(b), 3)
        # Retire the temporary delay immediately, including an idle pool and an inherited timer.
        timers = {tid: 100}
        self.assertIn("paused", sserve._retry_note(self.p, tid, "in 30 min"))
        self.assertIsNone(sserve._replan_wait(timers, {tid}, set(), 101, self.p))
        self.assertEqual(sserve._replan_due(timers, c.load_briefs(self.p), 101, {tid}, self.p), {tid})
        # No other work. A restarted scheduler must not send this one back to the planner.
        self.assertIsNone(sserve._next_runnable(self.p, set(), set()))
        other = self.ptask("independent repair")
        told = set()
        for _ in range(2):
            self.assertEqual(sserve._next_runnable(self.p, set(), told).id, other)
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 1)
        b = c.find_brief(self.p, tid)
        b.set_section("Raw request", "revised task with more evidence")
        c.save_brief(self.p, b)
        self.assertEqual(sserve._next_runnable(self.p, {other}, told).id, tid)

    def test_scope_refusals_hold_only_work_that_still_needs_planning(self):
        tid = self.ptask("queue repair")
        b = c.find_brief(self.p, tid)
        sserve._log_refusal(self.p, tid, "no scope", sserve._fill_input(b), 3)
        self.assertIsNone(sserve._next_runnable(self.p, set(), set()))
        b = c.find_brief(self.p, tid)
        b.meta["scope"] = ["src/a.py"]
        c.save_brief(self.p, b)
        # A plan gate can also open without changing any of the stored fields.
        sserve._log_refusal(self.p, tid, "old gap", sserve._fill_input(b), 3)
        with mock.patch.object(sserve, "_lane_gaps", return_value=[]):
            self.assertEqual(sserve._next_runnable(self.p, set(), set()).id, tid)

    def test_repeated_plan_refusal_survives_restart_and_new_contract_rearms_it(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        calls = []
        def invalid(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": tid, "approach": 7}]})
        for _ in range(5):
            b = c.find_brief(self.p, tid)
            _, refused = sserve._fill_plans(self.p, [b], ask=invalid)
            self.assertIn(tid, refused)
        self.assertEqual(len(calls), 2)  # T-12815: refused the same way twice
        self.assertIn("no usable", calls[1])
        events = c.ledger_events(self.p, ["run_escalated"])
        self.assertEqual([e["task"] for e in events], [tid])
        self.assertEqual(sserve._plan_worker_heads(self.p, c.load_briefs(self.p), set(), {}, 2), [])
        b = c.find_brief(self.p, tid)
        b.set_section("Non-goals", "Leave the input encoding unchanged")
        c.save_brief(self.p, b)
        inter, appr = valid_m_plan()
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
        self.assertEqual(sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask), {tid: ""})
        self.assertFalse(c.find_brief(self.p, tid).meta.get("fill_failure"))

    def test_unusable_scope_replies_share_one_budget_between_single_and_batch_planning(self):
        ids, _ = self.heads(2)
        tid, other = ids
        calls = []

        def ask(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": other, "scope": ["src/b.py"]}]})

        for turn in range(6):
            b = c.find_brief(self.p, tid)
            if turn % 2:
                sserve.plan_head(self.p, b, ask=ask)
            else:
                sserve.plan_heads(self.p, [b], ask=ask)
        self.assertEqual(len(calls), 3)
        self.assertIn("no tracked file", calls[1])
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 1)
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, i) for i in ids], ask=ask)
        self.assertIn("escalated", gaps[tid])
        self.assertEqual(gaps[other], "")
        self.assertNotIn(tid, calls[-1])
        scli.mutate(self.p, tid, lambda b: b.set_section("Raw request", "repair a.py"), None)
        self.assertEqual(sserve.plan_head(self.p, c.find_brief(self.p, tid),
                                         ask=lambda _: '{"scope":["src/a.py"]}'), "")
        self.assertNotIn("fill_failure", c.find_brief(self.p, tid).meta)

    def test_alternating_plan_errors_on_an_unchanged_task_cannot_buy_more_attempts(self):
        tid = self.mtask()
        prompts = []

        def reject(prompt):
            prompts.append(prompt)
            entry = {"id": tid, "interpretation": "one reading", "approach": "fix it"}
            if len(prompts) % 2:
                entry["approach"] = 7
            return json.dumps({"plans": [entry]})

        for _ in range(8):
            sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=reject)
        self.assertEqual(len(prompts), 3)
        self.assertIn("no usable", prompts[1])
        self.assertIn("Interpretation 2+", prompts[2])
        self.assertEqual(len(c.ledger_events(self.p, ["run_escalated"])), 1)

    def test_repeated_missing_id_uses_only_two_calls_and_other_tasks_continue(self):
        from helpers import valid_m_plan
        tid = self.mtask()
        calls = []
        for _ in range(4):
            sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=lambda p: calls.append(p) or '{"plans":[]}')
        self.assertEqual(len(calls), 2)  # T-12815
        fresh = self.mtask("the new widget mishandles blank input")
        inter, appr = valid_m_plan()
        ask, prompts = self.filler([{"id": fresh, "interpretation": inter, "approach": appr}])
        done, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, i) for i in (tid, fresh)], ask=ask)
        self.assertEqual(done, {fresh})
        self.assertIn(tid, refused)
        self.assertNotIn(tid, prompts[0])

    def test_plan_worker_does_not_buy_an_answer_it_cannot_apply(self):
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.meta["scope"] = ["src/a.py"]
        c.save_brief(self.p, b)
        self.assertTrue(sserve._lane_gaps(self.p, b, c.effective_autonomy(self.p)))
        self.assertEqual(sserve._plan_worker_heads(self.p, [b], set(), {}, 1), [])
        self.assertTrue(sserve._lane_gap_admitted(self.p, b, c.effective_autonomy(self.p)))

    def mtask(self, title="the widget parser drops its last row"):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "M", "--ac", "works :: true",
                            "--step", "work in x.py")["id"]

    def filler(self, plans, scope=("src/a.py",)):
        """A stub model: the fill prompt (it shows the skeleton's TODO marks) gets `plans`, the scope prompt a scope."""
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            if c.TODO_MARK in prompt:
                return json.dumps({"plans": plans})
            ids = re.findall(r"^Task (T-\d+):", prompt, re.M)
            return json.dumps({"plans": [{"id": i, "scope": list(scope), "verify": ["true"]} for i in ids]})
        return ask, prompts

    def test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        self.assertIn("plan gap", sserve._unplannable(b, self.p))
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
        gaps = sserve.plan_heads(self.p, [b], ask=ask)
        self.assertEqual(gaps, {tid: ""})
        self.assertEqual(len(prompts), 2, "one call fills the plans, one scopes them")
        self.assertIn("the widget parser drops its last row", prompts[0], "the fill prompt shows the task")
        b = c.find_brief(self.p, tid)
        self.assertEqual(c.plan_gaps(b, c.effective_autonomy(self.p), self.p.root), [])
        self.assertEqual(b.meta.get("scope"), ["src/a.py"])
        self.assertFalse(b.meta.get("harness_plan"), "the plan's text is still gated: never marked harness-written")
        self.assertEqual(b.meta.get("planned_by"), "run-plan")
        self.assertEqual([a.text.split(" — verify")[0] for a in b.acceptance()], ["works"], "its criteria are kept")

    def test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap(self):
        from helpers import valid_m_plan
        inter, _ = valid_m_plan()
        for appr in ("1) a; fails if: x <TODO: the options>", "1) a; fails if: x Choice 1 (80%): a"):
            tid = self.mtask(f"the widget parser drops row {len(appr)}")
            ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
            self.assertIn("plan gap", gaps[tid], appr)
            b = c.find_brief(self.p, tid)
            self.assertEqual(b.section("Interpretation").strip(), "", "nothing written: not even the good reading")
            self.assertEqual(b.section("Approach (options → choice → why)").strip(), "")
            self.assertFalse(b.meta.get("scope"))
            self.assertEqual(len(prompts), 1, "no scope call for a task still gapped")

    def test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        good, bad = self.mtask("the widget parser drops its last row"), self.mtask("the widget parser drops a column")
        ask, _ = self.filler([{"id": good, "interpretation": inter, "approach": appr},
                              {"id": bad, "interpretation": inter, "approach": 7}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, good), c.find_brief(self.p, bad)], ask=ask)
        self.assertEqual(gaps[good], "")
        self.assertIn("plan gap", gaps[bad])
        other = self.mtask("the widget parser drops a cell")

        def broken(prompt):
            raise OSError("claude is not installed")
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, other)], ask=broken)
        self.assertIn("plan gap", gaps[other])
        self.assertEqual(c.find_brief(self.p, other).section("Interpretation").strip(), "")

    def test_PlanHeadsFill_a_gap_the_plan_file_cannot_hold_is_never_sent_to_the_model(self):
        b = c.find_brief(self.p, self.mtask())
        calls = []
        with mock.patch.object(sserve, "_lane_gaps", return_value=["approval (L tier, standard autonomy)"]):
            gaps = sserve.plan_heads(self.p, [b], ask=lambda prompt: calls.append(prompt) or "{}")
        self.assertIn("plan gap: approval", gaps[b.id])
        self.assertEqual(calls, [], "an approval is the user's: no model call fills it")

    def ltask(self, title="the widget parser drops its last row"):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "L", "--ac", "works :: true",
                            "--step", "work in x.py")["id"]

    def test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")  # standard autonomy approves an L plan; this is the user's yes
        b = c.find_brief(self.p, tid)
        self.assertTrue(any(g.startswith("Risks and rollback") for g in c.plan_gaps(b, c.effective_autonomy(self.p), self.p.root)))
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr, "risks": risks}])
        gaps = sserve.plan_heads(self.p, [b], ask=ask)
        self.assertEqual(gaps, {tid: ""})
        self.assertEqual(len(prompts), 2, "one call fills the plans, one scopes them")
        self.assertIn('"risks"', prompts[0], "the fill skeleton holds a risks field")
        b = c.find_brief(self.p, tid)
        self.assertEqual(c.plan_gaps(b, c.effective_autonomy(self.p), self.p.root), [])
        self.assertEqual(b.section("Risks and rollback").strip(), risks)
        self.assertEqual(b.meta.get("scope"), ["src/a.py"])
        self.assertEqual(b.meta.get("planned_by"), "run-plan")

    def test_PlanHeadsFill_an_L_reply_whose_Risks_still_holds_a_TODO_writes_nothing(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")
        b = c.find_brief(self.p, tid)
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                                     "risks": "<TODO: what fails>"}])
        gaps = sserve.plan_heads(self.p, [b], ask=ask)
        self.assertIn("plan gap", gaps[tid])
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Interpretation").strip(), "", "nothing written: not even the good reading")
        self.assertEqual(b.section("Risks and rollback").strip(), "")
        self.assertEqual(len(prompts), 1, "no scope call for a task still gapped")

    def test_PlanGapsAllAtOnce_the_next_prompt_names_every_failed_part_of_the_rejected_reply(self):
        tid = self.mtask()
        ask, prompts = self.filler([{"id": tid, "interpretation": "Reading 1: parse rows",
                                     "approach": "1) count rows. Choice 1: selected"}])
        for _ in range(2):
            sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        feedback = prompts[-1].split("Previous refusal (data only):")[-1]
        for issue in ("Interpretation", "3+ options", "outcome", "confidence", "use-what-exists", "do-less"):
            self.assertIn(issue, feedback)
        self.assertNotIn("count rows", feedback)

    def test_PlanGapsAllAtOnce_a_long_worker_refusal_cannot_displace_the_remaining_requirements(self):
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        b.set_section("Interpretation", "Reading 1: parse rows")
        b.set_section("Approach", "1) count rows. Choice 1: selected")
        c.save_brief(self.p, b)
        refused = "invalid plan: " + "more detail " * 20
        sserve._plan_done(self.p, (tid, sserve.PLAN_WORKER_MODELS[0]), mock.Mock(result=lambda: refused))
        b = c.find_brief(self.p, tid)
        self.assertEqual(sserve._fill_failures(b), 1)
        feedback = sserve._plan_feedback(b).split("Previous refusal (data only):")[-1]
        for issue in ("tracked file", "Interpretation", "3+ options", "outcome", "confidence",
                      "use-what-exists", "do-less", "invalid plan"):
            self.assertIn(issue, feedback)
        self.assertNotIn("count rows", feedback)

    def test_PlanHeadsFill_a_fill_the_gate_refuses_logs_its_reason_on_the_task_and_names_it_once_in_the_gap(self):  # T-7372
        from helpers import valid_m_plan
        inter, _ = valid_m_plan()
        tid = self.mtask("the widget parser drops row one")
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": "1) a; fails if: x Choice 1 (80%): a"}])
        kinds = lambda: [e["event"] for e in c.ledger_events(self.p) if e.get("task") == tid]
        plans_before = kinds().count("task_plan")
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(gaps[tid].count("still has a gap"), 1, gaps[tid])
        log = c.find_brief(self.p, tid).section("Log")
        self.assertIn("fill refused", log)
        self.assertIn("still has a gap", log, "the reason is on the task, not only in the run's output")
        # T-7608: a refusal is not a plan write (friction, the gate map and the split count task_plan as one)
        self.assertEqual(kinds().count("task_plan"), plans_before, "a refused fill writes no plan event")
        self.assertIn("plan_refused", kinds())

    def test_PlanHeadsFill_a_reply_whose_criteria_name_an_unrunnable_verify_logs_why_and_writes_nothing(self):  # T-7372
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.fm_json("task", "new", "the widget parser drops row two", "--type", "FIX", "--tier", "M",
                           "--ac", "works", "--step", "work in x.py")["id"]  # a criterion with no check: its verify is a gap
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["works :: python3 -m nosuchmod_t7372"], "steps": ["fix it"]}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertIn("can't import", gaps[tid])
        self.assertIn("can't import", c.find_brief(self.p, tid).section("Log"))
        self.assertEqual(c.find_brief(self.p, tid).section("Interpretation").strip(), "", "nothing written")

    def rival_planned(self):
        """T-7608: an L task whose fill leaves only the cold rival read: the plan is written, the read is started (mocked)."""
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr, "risks": risks}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        return tid, gaps, spawn

    def test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read(self):  # T-7608
        tid, gaps, spawn = self.rival_planned()
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.meta.get("planned_by"), "run-plan", "the plan is written past the rival leftover")
        self.assertIn("cold rival read", gaps[tid], gaps[tid])
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the read is started for this task")

    def test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed(self):  # T-7608
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):  # the background read lands: its open lines are the next gaps
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: the test data is the cause, not the parser")
        cli.mutate(self.p, tid, land, "rival")
        ask, prompts = self.filler([{"id": tid, "dissent": ["adopted: the data is the cause, so the parser stays as it is"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertEqual(len(prompts), 2, "one call answers the lines, one scopes the task")
        self.assertIn("dissent", prompts[0], "the fill skeleton holds a dissent field")
        self.assertIn("- [x] rival reading: the test data is the cause", b.section("Dissent"))
        self.assertEqual(gaps[tid], "", "the answered task is freed and scoped")
        self.assertEqual(b.meta.get("scope"), ["src/a.py"])

    def test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing(self):  # T-7608
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: one\n- [ ] rival approach: two")
        cli.mutate(self.p, tid, land, "rival")
        ask, _ = self.filler([{"id": tid, "dissent": ["adopted: one"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Dissent").count("- [ ] "), 2, "no line is answered")
        self.assertIn("2 open rival lines", gaps[tid], gaps[tid])
        self.assertIn("the reply's first answer: adopted: one", gaps[tid], "T-9177: the refusal names the reply's first answer")
        self.assertIn("fill refused", c.find_brief(self.p, tid).section("Log"))

    def test_PlanHeadsRival_answers_are_matched_by_the_line_id_they_name_not_by_their_order(self):  # T-8108
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: one\n- [ ] rival approach: two")
        cli.mutate(self.p, tid, land, "rival")
        ask, _ = self.filler([{"id": tid, "dissent": ["#2 rejected: two is the wrong cut", "#9 adopted: no such line",
                                                      "#1 adopted: one stands"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Dissent").count("- [ ] "), 0, "both lines are answered, the unknown #9 is ignored")
        self.assertIn("one stands", b.section("Dissent"))
        self.assertIn("two is the wrong cut", b.section("Dissent"))
        self.assertEqual(gaps[tid], "", "the answered task is freed and scoped")

    def test_PlanHeadsRival_a_reply_line_number_of_any_length_is_read_without_error(self):  # T-8108: no int() overflow
        huge = {"dissent": ["#" + "9" * 5000 + " adopted: x"]}
        self.assertEqual(sserve._dissent_ids(huge), [None], "too long to be a line id: an answer that names none")
        self.assertIsNone(sserve._fill_values(huge, ["dissent"]), "and refused, not raised")

    def test_PlanHeadsFill_a_task_the_reply_has_no_entry_for_is_refused_in_one_call(self):  # T-8108
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        t1 = self.mtask("the widget parser drops row one")
        t2 = self.mtask("the widget parser drops row two")
        ask, prompts = self.filler([{"id": t1, "interpretation": inter, "approach": appr}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, t1), c.find_brief(self.p, t2)], ask=ask)
        fills = [x for x in prompts if c.TODO_MARK in x]
        self.assertEqual(len(fills), 2, "T-9177: the missing id is asked again once, and the second reply still lacks it")
        self.assertIn(t2, fills[1], "the second call asks only the id the reply left out")
        self.assertNotIn(t1, fills[1])
        self.assertIn("the reply has no entry for it", c.find_brief(self.p, t2).section("Log"))
        self.assertEqual(gaps[t1], "")

    def test_fill_missing_an_id_the_reply_leaves_out_is_asked_again_once_alone_and_its_plan_is_written(self):  # T-9177
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        t1 = self.mtask("the widget parser drops row one")
        t2 = self.mtask("the widget parser drops row two")
        calls, drop = [], {t2}

        def ask(prompt):  # the first reply leaves t2 out; the re-ask answers what it is asked
            calls.append(prompt)
            answered = [i for i in re.findall(r"^Task (T-\d+):", prompt, re.M) if i not in drop]
            drop.clear()
            return json.dumps({"plans": [{"id": i, "interpretation": inter, "approach": appr} for i in answered]})
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, t1), c.find_brief(self.p, t2)], ask=ask)
        self.assertEqual(written, {t1, t2}, f"refused: {refused}")
        self.assertEqual(refused, {})
        self.assertEqual(len(calls), 2, "one call for all heads, then one re-ask for the id it left out")
        self.assertIn(t2, calls[1])
        self.assertNotIn(t1, calls[1], "the re-ask carries only the missing ids")
        self.assertEqual(c.find_brief(self.p, t2).meta.get("planned_by"), "run-plan")

    def test_fill_started_a_planned_task_with_a_stale_base_and_no_lane_is_filled_and_one_a_lane_holds_is_refused(self):  # T-9177
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        stale = self.mtask("the widget parser drops row one")
        held = self.mtask("the widget parser drops row two")
        b = c.find_brief(self.p, stale)
        b.meta["base"] = "deadbeef" * 5  # an old start's point; its lane folder is gone
        c.save_brief(self.p, b)
        b = c.find_brief(self.p, held)
        b.meta.update(base="deadbeef" * 5, lane=self.tmp)  # a lane folder still stands: a lane holds it
        c.save_brief(self.p, b)
        ask = lambda prompt: json.dumps({"plans": [{"id": i, "interpretation": inter, "approach": appr}
                                                   for i in re.findall(r"^Task (T-\d+):", prompt, re.M)]})
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, stale), c.find_brief(self.p, held)], ask=ask)
        self.assertEqual(written, {stale}, f"refused: {refused}")
        self.assertIn(held, refused)
        self.assertIn("never started", refused[held], "a held task is refused as it was: started")
        self.assertEqual(c.find_brief(self.p, held).section("Interpretation").strip(), "", "nothing written for it")

    def _idle_plan_lane(self):
        tid = self.mtask()
        path = os.path.join(self.tmp, tid)
        branch = f"foreman/{tid}"
        subprocess.run(["git", "worktree", "add", "-qb", branch, path, "HEAD"], cwd=self.repo, check=True)
        b = c.find_brief(self.p, tid)
        b.meta.update(lane=path, lane_branch=branch, base=c._git(self.repo, "rev-parse", "HEAD").strip())
        c.save_brief(self.p, b)
        return b

    def test_fill_started_recovery_owned_by_run_kept_without_lane_metadata_is_not_replanned(self):
        b = self._idle_plan_lane()
        b.meta["run_kept"] = b.meta.pop("lane")
        c.save_brief(self.p, b)
        ask = mock.Mock(return_value="{}")
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, b.id)], ask=ask)
        self.assertFalse(written)
        self.assertIn("a lane holds it", refused[b.id])
        self.assertFalse(sserve._worker_needed(self.p, b))
        ask.assert_not_called()
        self.assertFalse(c.find_brief(self.p, b.id).meta.get("fill_failure"))

    def test_fill_started_scope_only_pass_does_not_ask_for_a_scope_held_by_a_live_pilot(self):
        from sampo import pilotsig
        ids, heads = self.heads(2)
        held, free = ids
        ask = mock.Mock(return_value=json.dumps({"plans": [{"id": free, "scope": ["src/a.py"]}]}))
        with mock.patch.object(pilotsig, "held", side_effect=lambda b: b.id == held):
            self.assertIn("holds it", sserve.plan_head(self.p, heads[0], ask=ask))
            gaps = sserve.plan_heads(self.p, heads, ask=ask)
        ask.assert_called_once()
        self.assertNotIn(f"Task {held}:", ask.call_args.args[0])
        self.assertIn("holds it", gaps[held])
        self.assertEqual(gaps[free], "")
        self.assertEqual(c.find_brief(self.p, free).meta["scope"], ["src/a.py"])
        self.assertFalse(c.find_brief(self.p, held).meta.get("fill_failure"))

    def test_fill_missing_a_retained_checkout_claimed_before_the_retry_is_not_sent_again(self):
        from helpers import valid_m_plan
        first, held = self.mtask("first parser"), self.mtask("second parser")
        inter, approach = valid_m_plan()
        def reply(prompt):
            scli.mutate(self.p, held, lambda b: b.meta.update(run_kept=self.tmp), None)
            return json.dumps({"plans": [{"id": first, "interpretation": inter, "approach": approach}]})
        ask = mock.Mock(side_effect=reply)
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid) for tid in (first, held)], ask=ask)
        ask.assert_called_once()
        self.assertEqual(written, {first})
        self.assertIn(held, refused)
        self.assertFalse(c.find_brief(self.p, held).section("Interpretation").strip())

    def test_leftover_lane_fill_only_releases_a_quiet_empty_checkout_at_its_base(self):
        from helpers import valid_m_plan
        from sampo import bus, lanepilot, lanes
        b = self._idle_plan_lane()
        with mock.patch.object(lanes, "_cwds", return_value=[]), mock.patch.object(lanes, "_newest", return_value=0):
            self.assertTrue(sserve._lane_held(b), "a full worker is never granted this exception")
            self.assertFalse(sserve._lane_held(b, fill=self.p))
            for key in ("builder", "builder_returned", "run_kept", "run_claim"):
                with mock.patch.dict(b.meta, {key: "held"}):
                    self.assertTrue(sserve._lane_held(b, fill=self.p))
            with mock.patch.object(lanes, "_cwds", return_value=None):
                self.assertTrue(sserve._lane_held(b, fill=self.p))
            busy = os.path.join(self.p.dir, lanepilot.BUSY_DIR)
            os.makedirs(busy, exist_ok=True)
            with c.lock_hold(os.path.join(busy, f"{b.id}.lock")):
                self.assertTrue(sserve._lane_held(b, fill=self.p))
            with mock.patch.object(lanes, "_newest", return_value=time.time() - 3600):
                self.assertTrue(sserve._lane_held(b, fill=self.p))
                with mock.patch.dict(b.meta, {"builder_proc": "gone"}), mock.patch.object(bus, "proc_state", return_value="stopped"):
                    self.assertFalse(sserve._lane_held(b, fill=self.p))
            for state in ("unknown", "alive"):
                with mock.patch.object(bus, "proc_state", return_value=state):
                    self.assertTrue(sserve._lane_held(b, fill=self.p))
            inter, appr = valid_m_plan()
            ask = mock.Mock(return_value=json.dumps({"plans": [{"id": b.id, "interpretation": inter, "approach": appr}]}))
            written, refused = sserve._fill_plans(self.p, [b], ask=ask)
        self.assertEqual(written, {b.id}, refused)
        self.assertEqual(c.find_brief(self.p, b.id).meta["lane"], b.meta["lane"])
        ask.assert_called_once()

    def test_leftover_lane_fill_discards_its_reply_if_work_appears(self):
        from helpers import valid_m_plan
        from sampo import lanes
        b = self._idle_plan_lane()
        inter, appr = valid_m_plan()
        def ask(prompt):
            with open(os.path.join(b.meta["lane"], "in-progress.txt"), "w") as f:
                f.write("work")
            return json.dumps({"plans": [{"id": b.id, "interpretation": inter, "approach": appr}]})
        with mock.patch.object(lanes, "_cwds", return_value=[]), mock.patch.object(lanes, "_newest", return_value=0):
            written, refused = sserve._fill_plans(self.p, [b], ask=ask)
        self.assertFalse(written)
        self.assertIn("changed since", refused[b.id])
        self.assertFalse(c.find_brief(self.p, b.id).section("Interpretation").strip())

    def test_fill_started_a_stale_base_plan_meets_the_content_gate_of_a_fresh_one(self):  # T-9177 review (adversary)
        from helpers import valid_m_plan
        tid = self.mtask("the widget parser drops row three")
        b = c.find_brief(self.p, tid)
        b.meta["base"] = "deadbeef" * 5
        c.save_brief(self.p, b)
        ask, _ = self.filler([{"id": tid, "interpretation": "Reading 1: only one", "approach": valid_m_plan()[1]}])
        written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(written, set())
        self.assertIn("still has a gap", refused[tid])
        self.assertEqual(c.find_brief(self.p, tid).section("Interpretation").strip(), "", "nothing written for it")

    def rival_start(self, **spawn):
        """T-7608 review: plan an L task whose rival read start is mocked with `spawn` (side_effect or return_value)."""
        import contextlib
        import io
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "risks": "a parser change drops the last row again: revert the one commit"}])
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), mock.patch.object(lanes, "_rival_spawn", **spawn), \
                contextlib.redirect_stderr(err):
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        return tid, written, refused, err.getvalue()

    def test_PlanHeadsRival_a_read_whose_start_raises_still_reports_the_written_plan(self):  # T-7608 review (edge)
        tid, written, refused, err = self.rival_start(side_effect=RuntimeError("spawn broke"))
        self.assertEqual(written, {tid}, "the plan was written, so the pass reports it")
        self.assertEqual(refused, {})
        self.assertIn("cold rival read", err)
        self.assertIn("spawn broke", err, "the failed start says why")

    def test_PlanHeadsRival_a_read_that_cannot_start_says_so(self):  # T-7608 review (edge)
        tid, written, _refused, err = self.rival_start(return_value=False)
        self.assertEqual(written, {tid})
        self.assertIn(f"{tid}: cold rival read not started", err, "a silent no-start left the gap open with no word")

    def test_PlanHeadsFill_a_refusal_reason_is_plain_text(self):  # T-7608 review (adversary)
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.fm_json("task", "new", "the widget parser drops row three", "--type", "FIX", "--tier", "M",
                           "--ac", "works", "--step", "work in x.py")["id"]
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["works :: python3 -m nosuchmod_\x1b[31mred"], "steps": ["fix it"]}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertNotIn("\x1b", gaps[tid], "an escape in a model-written verify never reaches the terminal")
        self.assertNotIn("\x1b", c.find_brief(self.p, tid).section("Log"))

    # T-8057: 284 queued lane tasks, 167 held by a plan gap: 28 fills refused for a dissent answer worded 'Adopted -',
    # ~35 for a verify naming a runner the repo lacks (pytest), and 31 heads whose only gap was a cold read never retried.
    def test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        os.makedirs(os.path.join(self.repo, "tools"), exist_ok=True)
        with open(os.path.join(self.repo, "tools", "check.py"), "w") as f:
            f.write("print('ok')\n")
        old = self.fm_json("task", "new", "an old fix", "--type", "FIX", "--tier", "S",
                           "--ac", "works :: python3 tools/check.py widget", "--step", "fix it")["id"]
        b = c.find_brief(self.p, old)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        sserve._VERIFY_FORMS.clear()
        tid = self.mtask()
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(gaps, {tid: ""})
        self.assertEqual(len(prompts), 2)
        self.assertIn("python3 tools/check.py", prompts[0], "the fill prompt names a runner the repo's done tasks ran")
        self.assertIn("python3 tools/check.py", prompts[1], "and so does the scope prompt")
        self.assertNotIn(c.TODO_MARK, prompts[1], "the verify line holds no TODO mark")
        self.assertIn("python3 tools/check.py", sserve._plan_prompt([b], [], sserve._verify_line(self.p)))
        newer = self.fm_json("task", "new", "a newer fix", "--type", "FIX", "--tier", "S",
                             "--ac", "works :: python3 tools/check.py -u admin:hunter2pw", "--step", "fix it")["id"]
        nb = c.find_brief(self.p, newer)
        nb.meta["status"] = "done"
        c.save_brief(self.p, nb)
        sserve._VERIFY_FORMS.clear()
        line = sserve._verify_line(self.p)
        self.assertIn("python3 tools/check.py", line)
        self.assertNotIn("hunter2pw", line, "a command's credential is redacted as a command, not as prose")

    def test_PlanHeadsFill_a_loosely_worded_dissent_answer_is_written_in_its_plain_form(self):
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: the test data is the cause, not the parser")
        cli.mutate(self.p, tid, land, "rival")
        ask, _ = self.filler([{"id": tid, "dissent": ["Adopted - the data is the cause, so the parser stays"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertIn("- [x] rival reading: the test data is the cause", b.section("Dissent"))
        self.assertIn("adopted: the data is the cause", b.section("Dissent"), "the answer is kept as 'adopted: why'")
        self.assertEqual(gaps[tid], "", "the answered task is freed and scoped")
        for bad in (["maybe - not sure"], ["adopted:"], ["rejected -  "], ["adoptedly so"],
                    ["Adopt or reject: undecided"], ["adopt/reject: either"], ["adopted: or rejected: and why"],
                    ["Adopted and rejected - both"], ["reject / adopt: unsure"]):
            self.assertIsNone(sserve._fill_values({"dissent": bad}, ["dissent"]), f"{bad}: undecided, never written")
        self.assertEqual(sserve._fill_values({"dissent": ["Rejected: adopting it would break the parser"]}, ["dissent"]),
                         {"dissent": ["rejected: adopting it would break the parser"]}, "a reason may name the verb")
        self.assertEqual(sserve._fill_values({"dissent": ["REJECT. the parser is the cause"]}, ["dissent"]),
                         {"dissent": ["rejected: the parser is the cause"]})

    def test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill(self):
        from unittest import mock
        from sampo import lanes
        tid, gaps, _spawn = self.rival_planned()
        self.assertIn("cold rival read", gaps[tid])
        sserve._COLD_READS[(self.p.root, tid)] -= sserve.PLAN_RETRY  # the lost start is PLAN_RETRY old (or a new run)
        prompts = []
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: prompts.append(pr) or "{}")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the read a lost start left due is started on the next pass")
        self.assertEqual(prompts, [], "nothing to fill or scope: no model call")
        self.assertIn("cold rival read", gaps[tid])

    def test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes(self):
        from unittest import mock
        from sampo import lanes
        tid, _gaps, _spawn = self.rival_planned()
        sserve._COLD_READS.clear()
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            for _ in range(3):  # an empty reply leaves the read due: each pass would pay for another read
                sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 1, "one start per PLAN_RETRY, however many passes find it still due")
            sserve._COLD_READS[(self.p.root, tid)] -= sserve.PLAN_RETRY
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 2, "PLAN_RETRY after the start, a read still due is started again")
            spawn.return_value = False
            sserve._COLD_READS.clear()
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 4, "a start that did not happen (one already running) is retried next pass")


class MergeHubs(RunCase):
    """T-7339: a file git merges by union or by a merge driver the repo configures never conflicts, so it is a hub: a
    lane's MASTER.md or docs/map edit held every queued task whose co-change companions name them (64 holds an hour)."""

    def test_MergeHubs_a_file_merged_by_union_or_a_configured_driver_is_a_hub_and_others_are_not(self):
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("CHANGELOG.md merge=union\nMASTER.md merge=sampo-map\ndocs/map/*.md merge=sampo-map\n"
                    "src/x.py merge=nosuch\n")
        for name in ("CHANGELOG.md", "MASTER.md", "docs/map/a.md", "src/x.py", "src/y.py"):
            os.makedirs(os.path.dirname(os.path.join(self.repo, name)), exist_ok=True)
            with open(os.path.join(self.repo, name), "w") as f:
                f.write("x\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "attrs"], check=True)
        subprocess.run(["git", "-C", self.repo, "config", "merge.sampo-map.driver", "true %O %A %B"], check=True)
        p = c.find_project(self.repo)
        hubs = sserve._hubs(p)
        self.assertEqual(hubs[:2], ("changelog.d", "CHANGELOG.md"))
        self.assertIn("MASTER.md", hubs)
        self.assertIn("docs/map/*.md", hubs)
        for name in ("MASTER.md", "docs/map/a.md", "./docs/map/a.md"):
            self.assertTrue(sserve._hub(name, hubs), name)
        for name in ("src/x.py", "src/y.py", "docs/map/sub/a.md", "docs/map/a.txt", "x/MASTER.md.bak"):
            self.assertFalse(sserve._hub(name, hubs), "a driver nobody configured merges as text: two edits would conflict")
        self.assertTrue(sserve._hub("x/MASTER.md", hubs), "a slashless pattern matches its basename at any depth")
        with open(os.path.join(self.repo, ".gitattributes"), "a") as f:
            f.write("MASTER.md -merge\n")
        self.assertNotIn("MASTER.md", sserve._hubs(p), "a later line for the same pattern wins, and the read follows it")
        self.assertIn("docs/map/*.md", sserve._hubs(p))
        self.assertEqual(sserve._footprint(["src/y.py"], {"src/y.py": ["MASTER.md", "docs/map/a.md", "src/x.py"]}, hubs),
                         ["src/y.py", "src/x.py"], "a map companion never keeps two tasks apart")


class ReexecCase(ForemanTestCase):  # T-7360, T-9285: the rig the re-exec tests and LiveWidth (T-8474) share (a stub claude, the merge stand-in, the pool)
    """T-7360: sampo run never loaded landed code. Its pick loop now hands its live sessions to a re-exec'd image between
    rounds (never during a merge, never with a finished watcher unprocessed); the new image adopts them by pid and goes
    on, and a refused exec keeps the run as it was. The stub claude is the one test_parallel uses."""

    def setUp(self):
        from unittest import mock
        from sampo import core as c
        super().setUp()
        from sampo import serve
        # Default: the code has not changed, so no test execs the test runner. Re-exec tests patch it to True.
        patch = mock.patch.object(c, "code_changed", return_value=False)
        patch.start()
        self.addCleanup(patch.stop)
        # The checkout under test is whole: the settle and import probe have their own tests (self.exec_ready).
        self.exec_ready = serve._exec_ready
        ready = mock.patch.object(serve, "_exec_ready", return_value=True)
        ready.start()
        self.addCleanup(ready.stop)
        self.uhome, self.bin, self.log = (os.path.join(self.tmp, x) for x in ("uhome", "bin", "sessions.log"))
        os.makedirs(self.uhome)
        os.makedirs(self.bin)
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" > "work-$t.txt"\nsleep 1\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        self.fm("init")

    def stub(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n" + body)
        os.chmod(path, 0o755)

    def env(self):
        return {"HOME": self.uhome, "PATH": self.bin + os.pathsep + os.environ["PATH"]}

    def task(self, title, scope):
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--scope", scope, "--ac", "ok :: true",
                "--step", "a")

    def events(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()

    def live(self):
        ev = self.events()
        return sum(1 for ln in ev if ln.startswith("start ")) - sum(1 for ln in ev if ln.startswith("end "))

    def merge_open(self):
        last = [ln for ln in self.events() if ln.startswith("merge-")][-1:]
        return bool(last) and last[0].startswith("merge-start")

    def merging(self, secs=0, *, release=None):
        """An integrate stand-in that logs its window (a merge in flight is open between merge-start and merge-end)."""
        def integrate(p, tid, path, timing=None):
            with open(self.log, "a") as f:
                f.write(f"merge-start {tid}\n")
            if release is not None and not release.wait(60):
                raise TimeoutError("queued merges were never cancelled")
            time.sleep(secs)
            self.fm("lane", "rm", tid, check=False)  # a merge removes the lane it landed (_integrate_lane)
            with open(self.log, "a") as f:
                f.write(f"merge-end {tid}\n")
            return "merged into main"
        return integrate

    def pool(self, integrate, n=2, left=2, handoff=None, aimd=None, plain=False):
        """serve._run_pool in-process on the stub claude. Returns (tasks finished, the pool's stdout)."""
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        buf = io.StringIO()
        args = SimpleNamespace(timeout=1, _handoff=handoff, plain=plain)
        if aimd is not None:  # T-8897: a pool that carries an AIMD width in from an earlier pass
            args._aimd = aimd
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", integrate))
            st.enter_context(contextlib.redirect_stdout(buf))
            # Match _cmd_run. Only a reasoned unfinished hold permits the same lane's in-place retry.
            state = handoff or {}
            skip = serve.Skip(state.get("skip") or (), state.get("holds"))
            res = serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), skip, set(), False, n, left)
        return res[0], buf.getvalue()

    def planner(self, scope):
        """T-7119: the planning call's stand-in: every task the prompt lists is scoped to one tracked file."""
        def haiku(prompt, system=None, *, project=None, tasks=()):
            return json.dumps({"plans": [{"id": i, "scope": [scope], "verify": ["true"]}
                                         for i in re.findall(r"^Task (T-\d+):", prompt, re.M)]})
        return haiku

    def tracked_file(self, p):
        from sampo import core as c
        return [f for f in c._git(p.root, "ls-files", timeout=30).splitlines() if f][0]

    def peak(self):
        """The most sessions the stub log shows live at once."""
        live = top = 0
        for ln in self.events():
            live += 1 if ln.startswith("start ") else -1 if ln.startswith("end ") else 0
            top = max(top, live)
        return top


class RunnerMemoryDeferral(ReexecCase):  # T-9085 review r5: a runner start refused for memory waits its turn, never dropped or failed
    def test_pressure_holds_all_pool_slots_and_work_before_discovery(self):
        from sampo import lanes
        with mock.patch.object(lanes, "queue_pressure", return_value="scratch full") as probe, \
                mock.patch.object(sserve, "LOAD_TRIES", 2), mock.patch.object(sserve, "LOAD_RETRY_S", 0), \
                mock.patch.object(sserve, "_queue_kept", return_value=[]) as scan, \
                mock.patch.object(sserve, "_pilot_sweep_tick") as sweep, \
                mock.patch.object(sserve, "_orphan_tick") as orphan, \
                mock.patch.object(sserve, "_publish_run") as slots:
            with self.assertRaisesRegex(SystemExit, "scratch full.*keep their place"):
                self.pool(self.merging())
        self.assertEqual(probe.call_count, 2, "one host check per held refill")
        self.assertEqual([row.kwargs["free"] for row in slots.call_args_list], [0])
        for job in (scan, sweep, orphan):
            job.assert_not_called()
        self.assertEqual(self.events(), [])

    def test_resource_recovery_starts_the_waiting_task_once(self):
        from sampo import lanes
        self.task("queued job", "work-T-0001.txt")
        pressures = iter(["memory short", "scratch full"])
        with mock.patch.object(lanes, "queue_pressure", side_effect=lambda p: next(pressures, "")), \
                mock.patch.object(sserve, "LOAD_RETRY_S", 0.01):
            finished, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual(finished, 1, out)
        self.assertEqual(out.count("waiting before new starts"), 1)
        self.assertEqual(sum(line.startswith("start T-0001 ") for line in self.events()), 1)
        self.assertNotIn("skipped this run", out)

    def test_queued_starts_recheck_pressure_before_owning_fresh_or_kept_lanes(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        b = types.SimpleNamespace(id="T-0001")
        with mock.patch.object(lanes, "queue_pressure", return_value="memory full"), \
                mock.patch.object(sserve, "_new_lane") as create, mock.patch.object(sserve, "_claim_lane") as claim:
            for kept in (None, self.repo):
                result = sserve._lane_start_work(p, b, kept, lambda *_: False)
                self.assertEqual(result, (None, kept, "pressure", "memory full", None))
            create.assert_not_called()
            claim.assert_not_called()

    def test_a_start_refused_for_memory_is_deferred_and_starts_on_a_later_pass(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("memory job", "work-T-0001.txt")
        real, refused = serve._new_lane, []

        def short_then_clear(p, tid):  # the first two starts meet a short host; then the memory clears
            if len(refused) < 2:
                refused.append(tid)
                return mock.Mock(returncode=1, stdout="",
                                 stderr="fm: the host is short of memory (412 MB available, floor 2048 MB): no new lane until the memory frees")
            return real(p, tid)
        p = c.find_project(self.repo)
        args = SimpleNamespace(timeout=1, _handoff=None)
        buf = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_new_lane", short_then_clear))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging()))
            st.enter_context(mock.patch.object(serve, "LOAD_RETRY_S", 0.05))
            st.enter_context(contextlib.redirect_stdout(buf))
            finished, fails, _limited = serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 1, 1)
        out = buf.getvalue()
        self.assertEqual(len(refused), 2, f"the start was asked again on later passes\n{out}")
        self.assertTrue(any(ln.startswith("start T-") for ln in self.events()), f"it starts once memory clears\n{out}")
        self.assertIn("memory short", out, "the deferral is named in the run's log")
        waits = c.ledger_events(p, ["lane_start_deferred"])
        self.assertEqual([(e["task"], e["data"]) for e in waits], [("T-0001", {"limit": "memory", "value": 2048})])
        self.assertNotIn("skipped this run", out, "a memory refusal is not a dropped task")
        self.assertEqual(fails, 0, "a memory deferral is not a failed attempt")
        self.assertEqual(finished, 1)


class PoolTrunkMoved(ReexecCase):  # T-13991: the pool looks at the trunk as each worker ends
    def run_two(self, body):
        """(briefs by title, what the pool said) after two tasks whose stub claude finishes its task and then does body."""
        import contextlib
        import io
        from sampo import core as c
        with open(os.path.join(self.bin, "claude")) as f:
            self.stub("claude", f.read().split("\n", 1)[1] + body)
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        with contextlib.redirect_stderr(io.StringIO()) as said:
            _, out = self.pool(self.merging(), n=1, left=2)
        return {b.title: b for b in c.load_briefs(c.find_project(self.repo))}, out + said.getvalue()

    def test_a_worker_that_moved_the_trunk_gets_a_notice_and_only_its_merge_waits(self):
        from sampo import core as c
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
        trunk = git("symbolic-ref", "HEAD")
        old = git("rev-parse", trunk)
        got, said = self.run_two(f'if grep -q "start $t" <(head -1 {self.log}); then git update-ref {trunk} HEAD; fi\nsleep 3\n')
        p = c.find_project(self.repo)
        self.assertEqual(said.count("The queue goes on"), 1, said)
        self.assertIn(old, got["one"].meta["trunk_moved"])
        self.assertNotIn("trunk_moved", got["two"].meta)
        merged = {x.split()[1] for x in self.events() if x.startswith("merge-end")}
        self.assertEqual(merged, {got["two"].id}, "the other lane ran and merged")
        self.assertFalse(c.project_hold(p) or c.panicked())
        self.assertEqual([(e["task"], e["data"]["old"]) for e in c.ledger_events(p, ("run_trunk_moved",))], [(got["one"].id, old)])

    def test_a_git_that_gives_no_answer_keeps_one_start_waiting_and_not_the_run(self):
        from sampo import core as c
        from sampo import serve
        real, first = serve._TrunkWatch, []

        def unsure(p, path, tid, was=None):
            first.append(tid)
            if len(first) == 1:
                raise serve.TrunkUnsure("git gave no answer to rev-parse (it took too long)")
            return real(p, path, tid, was)
        with mock.patch.object(serve, "_TrunkWatch", unsure):
            got, said = self.run_two("")
        self.assertEqual({b.status for b in got.values()}, {"done"}, said)
        self.assertIn("asked again shortly", said)
        self.assertFalse(c.project_hold(c.find_project(self.repo)))


class PoolSelfCapture(ReexecCase):
    def test_two_actual_idle_picks_create_a_single_diagnosis_without_launching(self):
        p = c.find_project(self.repo)
        self.task("prerequisite", "dep.py")
        self.task("waiting", "later.py")
        self.fm("task", "block", "T-0001", "dependency needs input")
        b = c.find_brief(p, "T-0002")
        b.meta["depends_on"] = ["T-0001"]
        c.save_brief(p, b)
        clock = mock.Mock(wraps=time)
        clock.monotonic.return_value = 1000.0

        def advance(seconds):
            clock.monotonic.return_value += seconds
            return True

        with mock.patch.dict(os.environ, SAMPO_CAPTURE_IDLE="1"), mock.patch.object(sserve, "time", clock), \
                mock.patch.object(sserve, "_replan_wait", side_effect=[(600, {"T-0002"}), None]), \
                mock.patch.object(sserve, "_sleep_until_replan", side_effect=advance), \
                mock.patch.object(sserve, "_plan_worker_heads", return_value=[]), \
                mock.patch.object(sserve, "_plan_backlog", return_value=[]), \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("unexpected launch")):
            finished, output = self.pool(self.merging())
        self.assertEqual(finished, 0, output)
        self.assertIn("held on blocked dep", output)
        [capture] = [b for b in c.load_briefs(p) if b.meta.get("trigger") == "slots-idle"]
        self.assertIn("T-0001", capture.section("Raw request"))
        self.assertFalse(self.events())


class PoolRequest(ReexecCase):
    def test_lane_session_consumes_the_request_at_launch(self):
        from sampo import core as c
        self.task("First", "work-T-0001.txt")
        self.task("Requested", "work-T-0002.txt")
        p = c.find_project(self.repo)
        meta = c.read_meta(p)
        meta["run_next"] = {"pid": os.getpid(), "start": c.proc_ticks(os.getpid()), "task": "T-0002"}
        c.write_meta(p, meta)
        finished, output = self.pool(self.merging(), n=1, left=1)
        self.assertEqual(finished, 1, output)
        self.assertTrue(self.events()[0].startswith("start T-0002 "), self.events())
        self.assertNotIn("run_next", c.read_meta(p))


class LiveWidth(ReexecCase):
    """T-8474: a live sampo run kept the --parallel its argv gave at start, so raising the width meant killing it. A
    second `sampo run --parallel N` on the same project now hands the live run that width (run.width); the pool reads it
    at each refill, bounded by sampo lane max, and keeps its width under a usage limit or --task."""

    def three(self):
        for i in (1, 2, 3):
            self.task(f"job {i}", f"work-T-000{i}.txt")

    def ask(self, n):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        c.write_atomic(serve._width_path(p), json.dumps({"parallel": n}))
        return p

    def test_a_handed_width_widens_the_running_pool_at_its_next_refill(self):
        self.three()
        self.ask(3)
        finished, _ = self.pool(self.merging(), n=1, left=3)
        self.assertEqual(finished, 3)
        self.assertGreater(self.peak(), 1, "the pool started at 1 took the handed width of 3")

    def test_with_no_handed_width_the_pool_keeps_its_own(self):
        self.three()
        finished, _ = self.pool(self.merging(), n=1, left=3)
        self.assertEqual(finished, 3)
        self.assertEqual(self.peak(), 1)

    def test_a_usage_limit_keeps_the_width_fixed(self):
        self.three()
        self.ask(3)
        self.pool(self.merging(), n=1, left=3, handoff={"live": [], "limited": True, "finished": 0})
        self.assertLessEqual(self.peak(), 1, "a run past a usage limit never widens")

    def test_the_handed_width_is_bounded_by_lane_max(self):
        from types import SimpleNamespace
        from sampo import serve
        p = self.ask(50)
        self.assertEqual(serve._width_asked(p), 50)
        self.assertEqual(serve._live_parallel(p, SimpleNamespace(parallel=2)), 50)
        self.assertEqual(serve._live_width(p, SimpleNamespace(parallel=2), 2, False), serve._pool_cap(p),
                         "the pool never runs more than sampo lane max allows")
        self.assertEqual(serve._live_width(p, SimpleNamespace(parallel=2, _width_fixed=True), 2, False), 2)
        self.assertEqual(serve._live_width(p, SimpleNamespace(parallel=2), 2, True), 2, "a usage limit keeps it")

    def test_weekly_usage_past_the_projects_bar_halves_the_width(self):
        # T-8474 fix round 1: the width leans on weekly usage at the project's stop percent (T-8478), not before
        from types import SimpleNamespace
        from unittest import mock
        from sampo import budget, serve
        p = self.ask(8)
        args = SimpleNamespace(parallel=2)
        with mock.patch.object(budget, "usage_high", return_value=None):
            self.assertEqual(serve._live_width(p, args, 2, False), min(8, serve._pool_cap(p)))
        with mock.patch.object(budget, "usage_high", return_value="weekly usage 96%"):
            self.assertEqual(serve._live_width(p, args, 2, False), max(1, min(8, serve._pool_cap(p)) // 2))
            self.assertEqual(serve._live_width(self.ask(1), args, 1, False), 1, "never under 1")
        with mock.patch.object(budget, "usage_high", return_value="5-hour usage 92%"):
            self.assertEqual(serve._live_width(self.ask(8), args, 2, False), min(8, serve._pool_cap(p)),
                             "the 5-hour window is the usage limit's job, not the width's")

    def test_a_project_stop_of_95_keeps_the_full_width_at_85_percent(self):
        # T-8474 intent: "we don't need to slow down at 80% here, only at like 95%": real usage, no mock on the budget
        import time
        from types import SimpleNamespace
        from sampo import core as c
        from sampo import serve
        p = self.ask(6)
        args = SimpleNamespace(parallel=2)

        def usage(week):
            folder = os.path.join(c.state_dir(), "sessions")
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, "s.json"), "w") as f:
                json.dump({"rate_limits": {"seven_day": {"used_percentage": week, "resets_at": int(time.time() + 2 * 86400)}}}, f)
        usage(85)
        self.assertEqual(serve._live_width(p, args, 2, False), min(6, serve._pool_cap(p)) // 2, "the default 80 halves at 85%")
        self.fm("budget", "set", "--stop-percent", "95", "--because", "this project runs to 95")
        self.assertEqual(serve._live_width(p, args, 2, False), min(6, serve._pool_cap(p)), "a stop of 95: full width at 85%")
        usage(96)
        self.assertEqual(serve._live_width(p, args, 2, False), min(6, serve._pool_cap(p)) // 2, "past 95: halved")

    def test_a_fixed_or_missing_width_reads_the_runs_own(self):
        from types import SimpleNamespace
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        self.assertIsNone(serve._width_asked(p))
        self.assertEqual(serve._live_parallel(p, SimpleNamespace(parallel=4)), 4)
        self.ask(9)
        self.assertEqual(serve._live_parallel(p, SimpleNamespace(parallel=4, _width_fixed=True)), 4)
        with open(serve._width_path(p), "w") as f:
            f.write("not json")
        self.assertIsNone(serve._width_asked(p), "a torn file is no width")

    def _run_args(self, p, parallel):
        import argparse
        return argparse.Namespace(all_projects=False, task=None, sandbox=False, no_sandbox=True, project=p.slug,
                                  runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=parallel, max=5,
                                  timeout=1, stall=20, models=None, fit=False, once=False, serve=False)

    def test_a_serial_balance_refusal_releases_the_window_and_reaches_the_cli(self):
        import io
        from sampo import budget, lanes
        self.task("queued job", "work-T-0001.txt")
        p = c.find_project(self.repo)
        launch = sserve._launch_serial

        def unreadable(*a, **kw):
            # The earlier checks passed. The launch must still refuse an unreadable balance.
            c.update_meta(p, contract={"started": time.time() - 60, "usd": 1})
            with open(budget._path("spend.jsonl"), "w") as ledger:
                ledger.write("{")
            return launch(*a, **kw)

        err = io.StringIO()
        with contextlib.chdir(self.repo), contextlib.redirect_stderr(err), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(lanes, "queue_pressure", return_value=""), \
                mock.patch.object(sserve, "_launch_serial", side_effect=unreadable) as attempt, \
                mock.patch.object(sserve, "_session_cmd", return_value=["/bin/false"]), \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("unverified balance reached spawn")):
            code = scli.main(["run", "--task", "T-0001", "--parallel", "1", "--max", "1"])
        self.assertEqual(attempt.call_count, 1, err.getvalue())
        self.assertEqual(code, 2, err.getvalue())
        self.assertIn("sampo: refused: cannot verify contract balance", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())
        b = c.find_brief(p, "T-0001")
        self.assertEqual(b.status, "planned")
        self.assertNotIn("fix_window", b.meta)
        self.assertNotIn("worker_proc", b.meta)

    def test_a_serial_contract_expiring_after_reservation_releases_the_window(self):
        from sampo import lanes
        self.task("queued job", "work-T-0001.txt")
        p = c.find_project(self.repo)
        args = self._run_args(p, 1)
        args.task, args.max = "T-0001", 1
        launch = sserve._launch_serial

        def expired(*a, **kw):
            # The time limit passed after the pick, before we got the lock.
            c.update_meta(p, contract={"started": time.time() - 90, "until": time.time() - 1})
            return launch(*a, **kw)

        with contextlib.chdir(self.repo), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(lanes, "queue_pressure", return_value=""), \
                mock.patch.object(sserve, "_launch_serial", side_effect=expired) as attempt, \
                mock.patch.object(sserve, "_session_cmd", return_value=["/bin/false"]), \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("expired contract reached launch")):
            sserve._cmd_run(args)
        self.assertEqual(attempt.call_count, 1)
        self.assertEqual(c.read_meta(p)["contract"]["ended"], "time")
        b = c.find_brief(p, args.task)
        self.assertEqual(b.status, "planned")
        self.assertNotIn("fix_window", b.meta)
        self.assertNotIn("worker_proc", b.meta)

    def test_pressure_at_the_spawn_boundary_does_not_consume_a_serial_window(self):
        from sampo import lanes
        self.task("queued job", "work-T-0001.txt")
        p = c.find_project(self.repo)
        args = self._run_args(p, 1)
        args.task, args.max = "T-0001", 1
        original = sserve._launch_serial

        def at_launch(*a, **kw):
            with mock.patch.object(lanes, "queue_pressure", return_value="scratch full"):
                return original(*a, **kw)

        with contextlib.chdir(self.repo), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(lanes, "queue_pressure", return_value=""), \
                mock.patch.object(sserve, "LOAD_TRIES", 2), mock.patch.object(sserve, "LOAD_RETRY_S", 0), \
                mock.patch.object(sserve, "_launch_serial", side_effect=at_launch) as launch, \
                mock.patch.object(sserve, "_session_cmd", return_value=["/bin/false"]):
            with self.assertRaisesRegex(SystemExit, "scratch full.*keep their place"):
                sserve._cmd_run(args)
        self.assertEqual(launch.call_count, 2)
        b = c.find_brief(p, args.task)
        self.assertEqual(b.status, "planned")
        self.assertNotIn("fix_window", b.meta)
        self.assertNotIn("worker_proc", b.meta)

    def test_pressure_holds_a_single_task_before_the_serial_pick(self):
        from sampo import lanes
        self.task("queued job", "work-T-0001.txt")
        p = c.find_project(self.repo)
        args = self._run_args(p, 1)
        args.task = "T-0001"
        with contextlib.chdir(self.repo), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(lanes, "queue_pressure", return_value="memory full"), \
                mock.patch.object(sserve, "LOAD_TRIES", 1), mock.patch.object(sserve, "_next_runnable", return_value=None) as pick, \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("unexpected launch")):
            with self.assertRaisesRegex(SystemExit, "memory full.*keep their place"):
                sserve._cmd_run(args)
        pick.assert_not_called()
        self.assertEqual(c.find_brief(p, args.task).status, "planned")

    def test_named_task_in_serving_pool_keeps_its_recovery_history_and_excludes_siblings(self):
        self.task("Selected", "first.txt")
        self.task("Other", "second.txt")
        p = c.find_project(self.repo)
        c.write_meta(p, dict(c.read_meta(p), serve=True))  # the pool owns even the single selected lane
        args = self._run_args(p, 1)
        args.task, args.max = "T-0001", 1
        # The selected task was re-admitted once. A sibling's expired busy hold must not undo --task.
        holds = {"T-0001": [0, "old", 1, sserve.HOLD_UNFINISHED], "T-0002": [0, "", 0, sserve.HOLD_BUSY]}
        sserve._handoff_write(p, {"live": [], "skip": ["T-0002"], "holds": holds})
        with contextlib.chdir(self.repo), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(sserve, "_run_pool", return_value=(1, 0, False)) as pool, \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("unexpected launch")):
            sserve._cmd_run(args)
        pool.assert_called_once()
        skip = pool.call_args.args[4]
        self.assertEqual(skip, {"T-0002"})
        sserve._hold_unfinished(p, skip, "T-0001")
        self.assertEqual(skip.holds["T-0001"][2:], (1, sserve.HOLD_UNFINISHED))
        self.assertNotIn("T-0002", skip.holds)
        self.assertEqual(skip.only, "T-0001")

    def test_named_pool_does_not_plan_or_launch_siblings_when_the_selected_task_is_held(self):
        from types import SimpleNamespace
        self.task("Selected", "one.txt")
        self.task("Late", "two.txt")
        urgent = self.fm_json("capture", "Need a fix", "--type", "FIX", "--tier", "S", "--new",
                              "--source", "discovered", "--urgent")["id"]
        p = c.find_project(self.repo)
        args = SimpleNamespace(timeout=1, task="T-0001", _handoff=None)
        skip = sserve.Skip(["T-0001"], only="T-0001")  # late arrivals absent from the initial snapshot
        with contextlib.ExitStack() as st:
            for name in ("_start_close_land", "_plan_ladder_captures", "_plan_urgent_slot", "_plan_backlog",
                         "_plan_ahead", "_plan_start", "_launch_session", "_lane_start_work"):
                st.enter_context(mock.patch.object(sserve, name, side_effect=AssertionError(name)))
            workers = st.enter_context(mock.patch.object(sserve, "_plan_worker_heads", return_value=[]))
            result = sserve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), skip, set(), False, 1, 1)
        self.assertEqual(result[0], 0)
        workers.assert_called()
        for call in workers.call_args_list:
            self.assertTrue({"T-0002", urgent} <= call.args[2])
        self.assertEqual(c.find_brief(p, urgent).status, "captured")

    def test_a_missing_file_names_its_path_and_only_claude_reads_as_not_on_path(self):
        # T-12716: the run stopped 20:12Z on a FileNotFoundError under its pool and said "claude isn't on PATH", though
        # claude was there; the run sat dead 1.6 h with nothing naming the file that was gone
        import contextlib
        import io
        from sampo import cli
        from sampo import serve
        gone = os.path.join(self.repo, "gone", "brief.md")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            try:
                raise FileNotFoundError(2, "No such file or directory", gone)
            except FileNotFoundError as e:
                out = serve._missing_file(e)
        self.assertIsInstance(out, cli.UsageError)
        self.assertIn(gone, str(out))
        self.assertNotIn("isn't on PATH", str(out))
        self.assertIn("Traceback", err.getvalue(), "where it was raised goes to the run log")
        for name in ("claude", "/home/someone/.local/bin/claude"):
            self.assertIn("claude isn't on PATH", str(serve._missing_file(FileNotFoundError(2, "No such file", name))))

    def test_a_second_run_with_parallel_hands_the_live_run_its_width(self):
        import contextlib
        import fcntl
        import io
        from unittest import mock
        from sampo import cli
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        held = open(os.path.join(p.dir, "run.lock"), "w")
        self.addCleanup(held.close)
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        buf = io.StringIO()
        with mock.patch.object(serve, "_inhibit"), mock.patch.object(serve, "_run_pool") as pool, \
                contextlib.redirect_stdout(buf):
            serve._cmd_run(self._run_args(p, 4))
        pool.assert_not_called()
        self.assertEqual(serve._width_asked(p), 4)
        self.assertIn("live run", buf.getvalue())
        with mock.patch.object(serve, "_inhibit"), self.assertRaises(cli.UsageError):
            serve._cmd_run(self._run_args(p, None))  # no --parallel: still "another run is working"

    def test_a_fresh_run_clears_a_stale_width(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = self.ask(7)
        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        with mock.patch.object(serve, "_inhibit"), mock.patch.object(serve, "_run_pool", return_value=(0, 0, False)):
            try:
                serve._cmd_run(self._run_args(p, 2))
            except SystemExit:
                pass
        self.assertIsNone(serve._width_asked(p), "a width meant for an earlier run never carries to a new one")

    def test_a_units_start_does_not_wait_for_ever_on_another_runs_lock(self):  # T-7294
        import fcntl
        from unittest import mock
        from sampo import cli
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        args = self._run_args(p, None)
        args.sandbox, args.no_sandbox = False, True
        with open(os.path.join(p.dir, "run.lock"), "a") as held, mock.patch.object(serve, "_inhibit"), \
                mock.patch.object(serve, "_UNIT_MARK", None), mock.patch.object(serve, "UNIT_LOCK_WAIT_S", 0), \
                mock.patch.dict(os.environ, {"FOREMAN_RUN_UNIT": "1"}), mock.patch.object(serve, "_run_pool") as pool:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaisesRegex(cli.UsageError, "this start ends and the unit tries again"):
                serve._cmd_run(args)
        pool.assert_not_called()

    def test_a_live_run_that_ends_before_the_width_lands_leaves_the_queue_to_this_call(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        held = open(os.path.join(p.dir, "run.lock"), "w")
        self.addCleanup(held.close)
        import fcntl
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        real = c.write_atomic

        def ends_then_writes(path, text):  # the live run exits between the failed probe and the write
            held.close()
            real(path, text)
        with mock.patch.object(c, "write_atomic", side_effect=ends_then_writes):
            self.assertFalse(serve._hand_width(p, self._run_args(p, 4)), "no live run reads the width: this call runs")

    def test_a_typed_width_is_a_one_off_and_the_next_plain_run_stays_one_wide(self):
        # review (T-10864): a one-off --parallel 8 must not make the next plain `sampo run` 8 wide (it ran 1 before)
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        with mock.patch.object(serve, "_inhibit"), mock.patch.object(serve, "_next_runnable", return_value=None):
            typed = self._run_args(p, 4)
            serve._cmd_run(typed)
            self.assertIsNone(c.read_meta(p).get("run_width"), "a typed width is not saved to the project")
            fresh = self._run_args(p, None)
            serve._cmd_run(fresh)
            self.assertEqual(fresh.parallel or 1, 1, "a plain run with no --parallel runs one wide, as before")

    def test_a_width_file_too_large_for_an_int_is_ignored(self):  # review LOW (T-10864): 1e400 parses to inf
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        with open(serve._width_path(p), "w") as f:
            f.write('{"parallel": 1e400}')
        self.assertIsNone(serve._width_asked(p), "an unparsable width is ignored, never a crash")

    def test_a_measured_live_run_refuses_a_handed_width_loudly(self):  # review adversary (T-10864)
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)  # no ask(): it hands a width itself
        serve._set_measured(p, True)  # the live run is measured: its width stays 1, so a handed one would be dropped
        with mock.patch.object(serve, "_run_live", return_value=True):
            with self.assertRaises(cli.UsageError) as got:
                serve._hand_width(p, SimpleNamespace(parallel=8))
        self.assertIn("measured", str(got.exception))
        self.assertFalse(os.path.exists(serve._width_path(p)), "nothing is handed to a run that will ignore it")
        serve._set_measured(p, False)
        self.assertFalse(serve._measured(p))


class ResumeYieldPool(ReexecCase):  # T-9840: the pool, not the helpers, decides whether the next resume is told about the timeout
    def test_api_error_gets_one_resume_then_a_guarded_replan_across_restarts(self):
        from sampo import lanes
        self.task("API trouble", "work-T-0001.txt")
        self.stub("claude", """echo work > work-T-0001.txt
echo '{"type":"result","subtype":"error_during_execution","result":"private"}'
exit 1
""")
        p = c.find_project(self.repo)
        _, out = self.pool(self.merging(), n=1, left=1)
        b = c.find_brief(p, "T-0001")
        self.assertEqual(lanes.resume_uses(b), 1, out)
        self.assertIn("api_error exit=1", b.meta["recoveries"][0])
        self.assertEqual(b.meta.get("resume_exit"), "api_error exit=1")
        self.assertFalse(lanes.resume_within_cap(b))
        self.assertEqual(sserve._claim_lane(p, b.id, b.meta["lane"], retained=True)[:2], (None, "held"))
        with mock.patch.object(sserve, "_ladder") as ladder:
            self.assertEqual(sserve._kept_lanes(p, set()), [])
            ladder.assert_called_once()
        b = c.find_brief(p, b.id)
        self.assertEqual(b.status, "blocked")
        self.assertIn("API error", b.section("Log"))
        self.assertNotIn("private", b.section("Log"))
        self.assertEqual(len(c.ledger_events(p, ["run_resume"])), 1)
        self.assertTrue(os.path.isfile(os.path.join(b.meta["lane"], "work-T-0001.txt")))

    def test_last_in_run_resume_escalates_before_launch_and_spends_no_extra_recovery(self):
        from sampo import lanes
        self.task("last run", "work-T-0001.txt")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta["recoveries"] = [f"run_unfinished@{c.now()}"] * (lanes.RESUME_CAP - 1)  # T-11329: the last one is on RESUME_TOP
        c.save_brief(p, b)
        self.stub("claude", 'echo work > work-T-0001.txt\n')
        choices = []
        original = sserve._session_cmd

        def record(p, b, args, models, *a, **kw):
            choices.append(models[b.tier])
            return original(p, b, args, models, *a, **kw)

        with mock.patch.object(sserve, "_session_cmd", record), \
                mock.patch.object(lanes, "route", return_value=("haiku", "test route", False)):
            _, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual(choices, ["haiku", lanes.RESUME_TOP], out)
        after = c.find_brief(p, b.id)
        self.assertNotIn("resume_model", after.meta)
        self.assertEqual(lanes.resume_uses(after), lanes.RESUME_CAP)
        self.assertIn("unfinished exit=0", after.meta["recoveries"][-1])
        self.assertIn("exit=0", c.ledger_events(p, ["run_resume"])[-1]["data"]["cause"])

    def test_ResumeYield_a_resumed_session_that_times_out_again_keeps_the_timeout_note_for_the_next_run(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("long test wait", "work-T-0001.txt")
        p = c.find_project(self.repo)
        tid = c.load_briefs(p)[0].id
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "$t" > "work-$t.txt"\necho "start $t $PWD" >> {self.log}\nsleep 30\n')
        sessions, holds = [], []

        def ran_out(proc, path, deadline, stall_s, landed=None, halt=None, soft=None):
            # Keep the real project hold check even while simulating a timeout after the lane receives work.
            self.assertFalse(halt())
            holds.append(halt)
            sessions.append(path)
            for _ in range(400):
                if sum(ln.startswith("start ") for ln in self.events()) >= len(sessions):
                    break
                time.sleep(0.05)
            return None, "timeout"
        with mock.patch.object(serve, "_watch", ran_out):
            _, out = self.pool(self.merging(), n=1, left=1)
        self.assertGreaterEqual(len(sessions), 2, f"the timed-out resume ran too: {out}")
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("run_kept"), f"the lane is kept with its work for a later run\n{out}\n{self.events()}")
        self.assertTrue(b.meta.get("resume_timeout"), "a second timeout is not forgotten: the next resume is told about it")
        self.assertIn("run_unfinished:timeout", b.meta["recoveries"][-1], "capture the cause before launch consumes it")
        self.assertNotIn("killed", b.meta["recoveries"][-1], "the watchdog's own signal is a timeout")
        c.set_project_pause(p, True)
        for halt in holds:
            self.assertTrue(halt(), "every resumed watcher observes a new hold on this project")


class PoolHeldResume(ReexecCase):  # T-9685 review round 2: a kept lane a pilot holds is dropped, never a slot's hold
    def test_PlanGate_rechecks_a_kept_plan_changed_during_dispatch(self):
        from helpers import valid_m_plan
        interpretation, approach = valid_m_plan()
        tid = self.fm_json("task", "new", "Kept plan changes", "--type", "FEATURE", "--tier", "M",
                           "--scope", "x.py", "--ac", "works :: true", "--step", "work in x.py",
                           "--interpretation", interpretation, "--approach", approach, "--json")["id"]
        p = c.find_project(self.repo)
        path = self.fm_json("lane", "new", tid, "--json")["path"]
        with open(os.path.join(path, "x.py"), "w") as f:
            f.write("work = 1\n")
        b = c.find_brief(p, tid)
        b.meta.update(run_kept=path, lane_started=c.now(), plan0_at=c.now(), resume_why="check prior work")
        c.save_brief(p, b)

        def edit_plan(*args, **kwargs):
            current = c.find_brief(p, tid)
            current.set_section("Approach (options → choice → why)", "")
            c.save_brief(p, current)
            return ["claude", "-p", "stale command"]

        with mock.patch.object(sserve, "_session_cmd", side_effect=edit_plan) as prepare, \
                mock.patch.object(sserve, "_launch_lane_session", side_effect=TypeError("unexpected launch")) as launch:
            finished, out = self.pool(self.merging(), n=1, left=1)
        prepare.assert_called_once()
        launch.assert_not_called()
        self.assertEqual(finished, 0, out)
        self.assertIn("plan gate at focus: Approach", out)
        self.assertNotIn("no progress in its lane", out)
        self.assertFalse(c.ledger_events(p, ["run_resume", "run_lane"]))
        self.assertTrue(any(e.get("task") == tid for e in c.ledger_events(p, ["plan_gate_refused"])))
        held = c.find_brief(p, tid)
        self.assertEqual((held.status, held.meta.get("run_kept"), held.meta.get("resume_why")),
                         ("planned", path, "check prior work"))
        self.assertNotIn("run_claim", held.meta)
        self.assertTrue(os.path.isfile(os.path.join(path, "x.py")))

    def test_a_branch_switched_during_the_start_holds_the_kept_lane(self):  # T-13921 residual: _claim_contested as _owns_retained
        tid = self.fm_json("task", "new", "Kept branch", "--type", "FEATURE", "--tier", "S",
                           "--scope", "x.py", "--ac", "works :: true", "--step", "fix it", "--json")["id"]
        p = c.find_project(self.repo)
        path = self.fm_json("lane", "new", tid, "--json")["path"]
        with open(os.path.join(path, "x.py"), "w") as f:
            f.write("work = 1\n")
        subprocess.run(["git", "-C", path, "add", "x.py"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", "work"], check=True)
        b = c.find_brief(p, tid)
        b.meta.update(run_kept=path, lane_started=c.now(), resume_why="check prior work")
        c.save_brief(p, b)

        def switch_branch(*args, **kwargs):  # the checkout changes branch after the runner is prepared, before the spawn
            subprocess.run(["git", "-C", path, "checkout", "-q", "-b", "elsewhere"], check=True)
            return ["claude", "-p", "stale command"]

        with mock.patch.object(sserve, "_session_cmd", side_effect=switch_branch) as prepare, \
                mock.patch.object(sserve, "_launch_lane_session", side_effect=TypeError("unexpected launch")) as launch:
            finished, out = self.pool(self.merging(), n=1, left=1)
        prepare.assert_called_once()
        launch.assert_not_called()
        self.assertEqual(finished, 0, out)
        self.assertFalse(c.ledger_events(p, ["run_resume", "run_lane"]))
        self.assertEqual(c.find_brief(p, tid).meta.get("lane"), path)
        self.assertEqual(subprocess.run(["git", "-C", path, "symbolic-ref", "--short", "HEAD"], capture_output=True,
                                        text=True).stdout.strip(), "elsewhere")  # the switch really happened

    def test_a_busy_recovery_scan_retries_before_picking_a_fresh_lane(self):
        # T-9858: timeout before any lane can be classified, then recover the original checkout once.
        self.task("Kept", "work-T-0001.txt")
        p = c.find_project(self.repo)
        path = self.fm_json("lane", "new", "T-0001", "--json")["path"]
        with open(os.path.join(path, "work-T-0001.txt"), "w") as f:
            f.write("unfinished\n")
        b = c.find_brief(p, "T-0001")
        b.meta["run_kept"] = path
        c.save_brief(p, b)
        clock = mock.Mock(wraps=time)
        clock.monotonic.return_value = 1000.0

        def advance(seconds):
            clock.monotonic.return_value += seconds

        clock.sleep.side_effect = advance
        real = sserve._kept_lanes
        def scan(*args):
            if not clock.sleep.called:
                raise c.LockTimeout("busy scan")
            return real(*args)

        with mock.patch.object(sserve, "time", clock), \
                mock.patch.object(sserve, "_kept_lanes", side_effect=scan) as scans:
            finished, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual(finished, 1, out)
        self.assertEqual(scans.call_count, 2, out)
        self.assertEqual(self.events().count(f"start T-0001 {path}"), 1, out)
        self.assertEqual([e["task"] for e in c.ledger_events(p, ["run_resume"])], ["T-0001"])

    def test_retrying_recovery_cannot_spend_another_launch_on_a_capped_task(self):
        from sampo import budget
        self.task("Held", "work-T-0001.txt")
        self.fm("budget", "set", "--task-launches", "1")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        budget.record("run.build", None, project=p.slug, child={"task": b.id})
        with mock.patch.object(sserve, "LOAD_RETRY_S", 0), mock.patch.object(sserve, "CODE_CHECK_S", 0), \
                mock.patch.object(sserve, "_kept_lanes", side_effect=[c.LockTimeout("busy scan"), [(b, self.tmp)]]), \
                mock.patch.object(sserve, "_lane_start_work") as launch, mock.patch.object(sserve, "_mark_resume") as charge:
            finished, out = self.pool(self.merging(), n=1, left=1)
            self.assertEqual(finished, 0, out)
            self.assertIn("1 launch cap reached", out)
            launch.assert_not_called()
            charge.assert_not_called()

    def test_a_persistently_busy_recovery_scan_stops_at_the_idle_bound(self):
        with mock.patch.object(sserve, "LOAD_RETRY_S", 0), mock.patch.object(sserve, "LOAD_TRIES", 2), \
                mock.patch.object(sserve, "CODE_CHECK_S", 0), mock.patch.object(sserve, "_next_runnable") as fresh, \
                mock.patch.object(sserve, "_kept_lanes", side_effect=c.LockTimeout("busy scan")) as scans:
            with self.assertRaisesRegex(SystemExit, "project lock"):
                self.pool(self.merging(), n=1, left=1)
            self.assertEqual(scans.call_count, 2)
            fresh.assert_not_called()

    def test_late_kept_lane_gets_the_next_free_slot_without_restarting_the_pool(self):
        # T-9006: a lane from outside the pool becomes recoverable during its first wait.
        import concurrent.futures
        self.task("First", "work-T-0001.txt")
        p = c.find_project(self.repo)
        real_wait = concurrent.futures.wait
        clock = mock.Mock(wraps=time)
        clock.monotonic.return_value = 1000.0
        paths = []

        def wake(*args, **kwargs):
            result = real_wait(*args, **kwargs)
            if not paths:
                self.task("Kept after the scan", "work-T-0002.txt")
                path = self.fm_json("lane", "new", "T-0002", "--json")["path"]
                with open(os.path.join(path, "work-T-0002.txt"), "w") as f:
                    f.write("waiting for the next owner\n")
                b = c.find_brief(p, "T-0002")
                b.meta["run_kept"] = path
                c.save_brief(p, b)
                paths.append(path)
                clock.monotonic.return_value += sserve.CODE_CHECK_S
            return result

        with mock.patch.object(sserve, "time", clock), \
                mock.patch.object(concurrent.futures, "wait", side_effect=wake), \
                mock.patch.object(sserve, "_queue_kept", wraps=sserve._queue_kept) as scans:
            finished, out = self.pool(self.merging(), n=1, left=2)
        self.assertEqual(finished, 2, out)
        self.assertIn(f"T-0002: resuming in its lane {paths[0]}", out)
        self.assertEqual(self.events().count(f"start T-0002 {paths[0]}"), 1, out)
        self.assertEqual(scans.call_count, 2, "one startup scan and one at the deadline, never per pick")
        self.assertEqual([e["task"] for e in c.ledger_events(p, ["run_resume"])], ["T-0002"])

    def test_a_held_kept_lane_does_not_stall_the_free_slots_a_runnable_task_takes(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import pilotsig, serve
        self.task("held", "work-T-0001.txt")
        self.fm("task", "new", "tidy the part", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "fix it")
        p = c.find_project(self.repo)
        briefs = c.load_briefs(p)
        held_b = next(b for b in briefs if b.meta.get("scope"))
        held = held_b.id
        runnable = next(b.id for b in briefs if not b.meta.get("scope"))
        tracked = self.tracked_file(p)
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" >> "{tracked}"\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        waits = []
        real_wait = serve._wait_timeout

        def recorded(deferred, free_now):  # the wait the pool chose for each tick
            waits.append(deferred)
            return real_wait(deferred, free_now)
        args = SimpleNamespace(timeout=1, _handoff=None)
        buf = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_kept_lanes", lambda p_, skip_: [(held_b, self.tmp)]))
            st.enter_context(mock.patch.object(pilotsig, "held", lambda b: b.id == held))  # a lane pilot holds it
            st.enter_context(mock.patch.object(serve, "_wait_timeout", recorded))
            st.enter_context(mock.patch.object(serve, "_haiku_plan", self.planner(tracked)))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging()))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "LOAD_RETRY_S", 0))
            st.enter_context(mock.patch.object(serve, "LOAD_TRIES", 2))
            st.enter_context(contextlib.redirect_stdout(buf))
            try:
                serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 2, 2)
            except SystemExit:  # the held lane deferring every tick ends the pool here: the start below is what fails
                pass
        self.assertTrue(any(ln.startswith(f"start {runnable} ") for ln in self.events()),
                        f"the free slot starts the runnable task on the first tick\n{buf.getvalue()}")
        self.assertFalse(any(ln.startswith(f"start {held} ") for ln in self.events()), "the pilot's lane gets no worker")
        self.assertFalse(any(waits), "no LOAD_RETRY wait is chosen for a tick the held lane was dropped on")

class PoolRunBounds(ReexecCase):
    def test_a_pool_balance_refusal_leaves_work_queued_and_reaches_the_cli(self):
        import io
        from sampo import contract, lanes
        p = c.find_project(self.repo)
        for i in (1, 2):
            self.task(f"work {i}", f"work-T-{i:04}.txt")
        err = io.StringIO()
        with contextlib.chdir(self.repo), contextlib.redirect_stderr(err), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(lanes, "queue_pressure", return_value=""), mock.patch.object(sserve, "LOAD_RETRY_S", .01), \
                mock.patch.object(sserve, "_session_cmd", return_value=["/bin/false"]), \
                mock.patch.object(contract, "launch_lock", side_effect=c.PolicyError("cannot verify contract balance")) as attempt, \
                mock.patch.object(sserve, "_launch_session", side_effect=AssertionError("unexpected launch")) as launch:
            code = scli.main(["run", "--parallel", "2", "--max", "2"])
        self.assertEqual(code, 2, err.getvalue())
        self.assertIn("sampo: refused: cannot verify contract balance", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())
        self.assertEqual(attempt.call_count, 1)
        launch.assert_not_called()
        self.assertEqual(c.ledger_events(p, ["lane_start_deferred", "run_escalated"]), [])
        for b in c.load_briefs(p):
            self.assertEqual(b.status, "planned")
            self.assertFalse({"run_claim", "lane", "fix_window", "worker_proc"} & b.meta.keys())

    def test_pool_policy_refusal_drains_admitted_work_and_drops_pending_starts(self):
        from sampo import contract
        p = c.find_project(self.repo)
        for i in (1, 2, 3):
            self.task(f"work {i}", f"work-T-{i:04}.txt")
        original = contract._LaunchBalance.bound
        calls = []

        def refuse_second(balance):
            calls.append(balance)
            if len(calls) > 1:
                raise c.PolicyError("contract balances changed before launch")
            return original(balance)

        with mock.patch.object(contract._LaunchBalance, "bound", refuse_second), \
                mock.patch.object(sserve, "LOAD_RETRY_S", .01), \
                self.assertRaisesRegex(c.PolicyError, "balances changed"):
            self.pool(self.merging(), n=3, left=3)
        self.assertEqual(len(calls), 2)
        self.assertEqual([e.split()[0] for e in self.events()], ["start", "end", "merge-start", "merge-end"])
        self.assertEqual(sorted(b.status for b in c.load_briefs(p)), ["done", "planned", "planned"])
        for b in c.load_briefs(p):
            if b.status == "planned":
                self.assertFalse({"run_claim", "lane", "fix_window", "worker_proc"} & b.meta.keys())

    def test_pool_launch_lock_contention_is_retried_under_the_lock(self):
        from sampo import contract
        p = c.find_project(self.repo)
        self.task("work", "work-T-0001.txt")
        original, launch = contract.launch_lock, sserve._launch_session
        held = []

        def busy_once(*args, **kwargs):
            if lock.call_count == 1:
                raise c.LockTimeout("fixture")
            return original(*args, **kwargs)

        def spawn(*args, **kwargs):
            held.append((threading.get_ident(), os.path.realpath(p.dir)) in c._TAKEN)
            return launch(*args, **kwargs)

        with mock.patch.object(contract, "launch_lock", side_effect=busy_once) as lock, \
                mock.patch.object(sserve, "_launch_session", side_effect=spawn), mock.patch.object(sserve, "LOAD_RETRY_S", .01):
            finished, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual((finished, lock.call_count, held), (1, 2, [True]), out)
        self.assertIn("project lock is busy", out)
        self.assertFalse(c.ledger_events(p, ["run_escalated"]))

    def test_pool_rechecks_final_spend_outside_the_launch_lock(self):
        from sampo import budget
        p = c.find_project(self.repo)
        self.task("work", "work-T-0001.txt")
        original, ledger, held = sserve._session_cmd, budget.ledger, []

        def charge(*args, **kw):
            cmd = original(*args, **kw)
            c.update_meta(p, contract={"started": time.time() - 90, "usd": 1})
            budget.record("run", 1, project=p.slug)
            return cmd

        def read(*args, **kw):
            held.append((threading.get_ident(), os.path.realpath(p.dir)) in c._TAKEN)
            return ledger(*args, **kw)

        with mock.patch.object(sserve, "_session_cmd", side_effect=charge), mock.patch.object(budget, "ledger", read):
            finished, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual((self.events(), finished), ([], 0), out)
        self.assertEqual(c.read_meta(p)["contract"]["ended"], "spend")
        self.assertTrue(held)
        self.assertNotIn(True, held)

    def test_an_admitted_session_finishes_but_no_new_session_replaces_it(self):
        from unittest import mock
        p = c.find_project(self.repo)
        for i in (1, 2):
            self.task(f"work {i}", f"work-T-{i:04}.txt")
        original = sserve._launch_lane_session

        def expire_at_launch(*a, **kw):
            proc = original(*a, **kw)
            if proc is not None:
                meta = c.read_meta(p)  # caller holds the project lock
                meta["contract"] = {"started": time.time() - 90, "until": time.time() - 1}
                c.write_meta(p, meta)
            return proc

        with mock.patch.object(sserve, "_launch_lane_session", side_effect=expire_at_launch):
            finished, out = self.pool(self.merging(), n=1, left=2)
        self.assertEqual(finished, 1, out)
        self.assertEqual([e.split()[0] for e in self.events()], ["start", "end", "merge-start", "merge-end"])
        self.assertEqual(c.read_meta(p)["contract"]["ended"], "time")
        self.assertEqual(sorted(b.status for b in c.load_briefs(p)), ["done", "planned"])

    def test_expired_pool_never_picks_or_starts_a_lane(self):
        from unittest import mock
        p = c.find_project(self.repo)
        self.task("work", "work-T-0001.txt")
        c.update_meta(p, contract={"started": time.time() - 90, "until": time.time() - 1})
        with mock.patch.object(sserve, "_queue_kept", wraps=sserve._queue_kept) as scan:
            finished, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual((self.events(), finished), ([], 0), out)
        scan.assert_not_called()
        self.assertEqual(c.read_meta(p)["contract"]["ended"], "time")
        self.assertEqual(c.find_brief(p, "T-0001").status, "planned")

    def test_contract_expiring_after_selection_prevents_spawn_and_keeps_the_request(self):
        from unittest import mock
        p = c.find_project(self.repo)
        self.task("work", "work-T-0001.txt")
        original = sserve._session_cmd

        def expired(*a, **kw):
            cmd = original(*a, **kw)
            c.update_meta(p, contract={"started": time.time() - 90, "until": time.time() - 1})
            return cmd

        with mock.patch.object(sserve, "_session_cmd", side_effect=expired):
            finished, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual((self.events(), finished), ([], 0), out)
        self.assertEqual(c.read_meta(p)["contract"]["ended"], "time")
        self.assertNotEqual(c.find_brief(p, "T-0001").status, "done")
        self.assertIsNone(c.find_brief(p, "T-0001").meta.get("worker_pid"))


class PoolUrgentReserve(ReexecCase):  # T-12329 review: the pool, one free slot, a resume waiting, an urgent capture
    def test_a_refused_urgent_capture_holds_no_reserve_so_the_waiting_resume_takes_the_slot(self):
        self._resume_with_urgent(dependent=True)

    def test_a_halted_planner_releases_the_only_slot_to_the_waiting_resume(self):
        from unittest import mock
        with mock.patch.dict(sserve._PLAN_HALT, {"until": float("inf")}):
            self._resume_with_urgent(dependent=False)

    def test_held_a_refused_urgent_worker_admission_releases_the_slot_to_the_kept_lane(self):
        # The capture is eligible. A planner slot or spending cap can still reject it.
        with mock.patch.object(sserve, "_plan_start", return_value=False) as admit:
            self._resume_with_urgent(dependent=False)
        admit.assert_called_once()

    def _resume_with_urgent(self, *, dependent):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("resumed", "work-T-0001.txt")
        p = c.find_project(self.repo)
        resumed_b = c.load_briefs(p)[0]
        path = json.loads(self.fm("lane", "new", resumed_b.id, "--json").stdout)["path"]
        resumed_b = c.find_brief(p, resumed_b.id)
        resumed_b.meta["run_kept"] = path
        c.save_brief(p, resumed_b)
        # Either the capture depends on this lane or planning is paused. The resume must be able to proceed.
        # sampo capture has no --depends (only task new does, T-12329): the dependency is set on the filed task
        urgent = json.loads(self.fm("capture", "trunk is red", "--type", "FIX", "--tier", "S", "--new", "--json",
                                    "--source", "discovered", "--urgent").stdout)["id"]
        if dependent:
            self.fm("task", "set", urgent, f"depends_on={resumed_b.id}")
        tracked = self.tracked_file(p)
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" >> "{tracked}"\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        args = SimpleNamespace(timeout=1, _handoff=None, _unlanded={resumed_b.id})  # the kept lane the pool still waits for (T-8029)
        buf = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_kept_lanes", lambda p_, skip_: [(resumed_b, path)]))
            st.enter_context(mock.patch.object(serve, "_haiku_plan", self.planner(tracked)))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging()))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(contextlib.redirect_stdout(buf))
            try:
                serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 1, 1)
            except SystemExit:
                pass
        out = buf.getvalue()
        self.assertNotIn(f"{urgent}: planning worker", out, f"a refused capture plans nothing here\n{out}")
        self.assertIn(f"{resumed_b.id}: resuming in its lane", out, f"the free slot goes to the waiting resume\n{out}")


class ReexecHandoff(ReexecCase):  # T-7360: the handoff's tests (the rig above is ReexecCase)
    def test_a_busy_resume_holds_the_free_slot_so_no_new_task_starts_that_tick(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("resumed", "work-T-0001.txt")
        self.fm("task", "new", "tidy the part", "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it")
        p = c.find_project(self.repo)
        briefs =c.load_briefs(p)
        resumed = next(b for b in briefs if b.meta.get("scope"))
        unscoped = next(b for b in briefs if not b.meta.get("scope"))
        calls = []

        def busy(p_, b, resume=False):  # the resumed lane's start is busy: every start returns False
            calls.append(b.id)
            return False
        args = SimpleNamespace(timeout=1, _handoff=None)
        buf = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_kept_lanes", lambda p_, skip_: [(resumed, self.tmp)]))
            st.enter_context(mock.patch.object(serve, "_clear_return", busy))
            st.enter_context(mock.patch.object(serve, "_haiku_plan", self.planner(self.tracked_file(p))))
            st.enter_context(mock.patch.object(serve, "LOAD_RETRY_S", 0))
            st.enter_context(mock.patch.object(serve, "LOAD_TRIES", 2))
            st.enter_context(contextlib.redirect_stdout(buf))
            with self.assertRaises(SystemExit):  # the host stays "loaded": the pool gives up after LOAD_TRIES
                serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 1, 1)
        self.assertEqual(set(calls), {resumed.id}, "the resume holds the slot: no new task starts while it is busy")
        self.assertNotIn(unscoped.id, calls)

    def test_a_free_slot_with_no_head_starts_the_unscoped_backlog_task_in_one_pass(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.fm("task", "new", "tidy the part", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "fix it")
        p = c.find_project(self.repo)
        tid =next(b.id for b in c.load_briefs(p) if not b.meta.get("scope"))
        tracked = self.tracked_file(p)  # the planner scopes to a tracked file, so the stub session writes that one
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" >> "{tracked}"\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        with mock.patch.object(serve, "_haiku_plan", self.planner(tracked)):
            _, out = self.pool(self.merging(), n=1, left=1)  # the stub's finish may be refused: only the start is asserted
        self.assertTrue(any(ln.startswith(f"start {tid} ") for ln in self.events()),
                        f"the one planning pass scopes the task and the free slot starts it\n{out}")

    def test_low_priority_capture_takes_an_idle_slot_for_planning_in_a_pool(self):  # T-14554: the pool gives it the free slot
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        tid = json.loads(self.fm("capture", "tidy a low-precision part", "--type", "FIX", "--tier", "S", "--new",
                                 "--source", "discovered", "--json").stdout)["id"]
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(priority="low")  # as eco.capture_once files it under the precision floor
        c.save_brief(p, b)
        tracked = self.tracked_file(p)
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" >> "{tracked}"\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        scratch = os.path.join(self.tmp, "scratch-root")  # as ServeCase.setUp: a planning worker's folder of this test's own
        os.makedirs(scratch, mode=0o700)
        with mock.patch.object(ideas, "safe_root", return_value=scratch), \
                mock.patch.object(serve, "_haiku_plan", self.planner(tracked)):
            _, out = self.pool(self.merging(), n=1, left=1)
        # The pool's free slot is given to this capture for planning (its planning worker's own model call is not run
        # here: the harness locks the real claude out). Before the fix the slot stayed free with "none filled".
        self.assertIn(f"{tid}: planning worker (haiku) on a free slot", out,
                      f"the idle slot takes the low-priority capture for planning\n{out}")

    def test_a_free_slot_plans_an_unplanned_big_head_in_one_call_then_its_child_starts(self):  # T-8466: a runner tick
        from unittest import mock
        from sampo import big
        from sampo import core as c
        from sampo import serve
        for name in ("src/a.py", "src/b.py"):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.fm("task", "new", "Make me this app", "--type", "FEATURE", "--tier", "L", "--ac", "it runs :: true",
                "--step", "build it in x.py")
        p = c.find_project(self.repo)
        tid = next(b.id for b in c.load_briefs(p) if b.title == "Make me this app")
        for n in (2, 3):
            self.fm("task", "ac", tid, "add", f"criterion {n} :: true")
        b = c.find_brief(p, tid)
        b.meta["tier"] = "XL"  # part A owns the tier literals the CLI checks
        b.meta["approved"] = True  # the user's yes to the big request: an XL waits for it under standard autonomy (needs_approval)
        c.save_brief(p, b)
        plans = []

        def planner(prompt, system=None, *, project=None, tasks=()):
            if system != serve.BIG_PLAN_SYSTEM:  # the lanes' own planning calls: no scope to add here
                return json.dumps({"plans": []})
            plans.append(prompt)
            return json.dumps({"Design": BIG_DESIGN, "Breakdown": BIG_C1 + BIG_C2 + BIG_C3,
                               "Integration": BIG_INTEGRATION})
        with mock.patch.object(serve, "_haiku_plan", planner):
            _, out = self.pool(self.merging(), n=1, left=1)
        self.assertEqual(len(plans), 1, f"the free slot makes one planning call for the big head\n{out}")
        kids = [kid for kid, _ in big.kids_of(p, c.find_brief(p, tid)).values()]
        self.assertEqual(len(kids), 3, "every block of the Breakdown became a child task")
        events = self.events()
        self.assertFalse(any(ln.startswith(f"start {tid} ") for ln in events), "the big parent never runs in a lane")
        self.assertTrue(any(ln.startswith(f"start {kid} ") for kid in kids for ln in events),
                        f"the next tick starts a child in a lane\n{events}")

    def test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        p = c.find_project(self.repo)
        seen = []

        def refused():  # the exec: what the run looks like at the moment it would hand over
            seen.append({"merge": self.merge_open(), "live": self.live(),
                         "handoff": os.path.exists(serve._handoff_path(p))})
            return False

        # T-9285: a drain starts no session, so the code is seen changed once a session has started (it stays changed)
        changed = {"on": False}

        def code_changed(*a, **k):
            changed["on"] = changed["on"] or any(ln.startswith("start ") for ln in self.events())
            return changed["on"]

        with mock.patch.object(c, "code_changed", side_effect=code_changed), mock.patch.object(serve, "_exec_self", refused):
            finished, _ = self.pool(self.merging(secs=2))
        self.assertEqual(finished, 2)
        self.assertTrue(seen, "the pool asked to hand over once code changed")
        self.assertFalse(any(s["merge"] for s in seen), f"no hand-over while a merge is in flight: {seen}")
        self.assertTrue(all(s["handoff"] for s in seen), f"the handoff is on disk before the exec: {seen}")

    def test_a_refused_exec_keeps_the_sessions_and_removes_the_handoff(self):
        import errno
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        p = c.find_project(self.repo)
        seen = []

        def refuse(*a, **k):  # os.execv says no: the handoff must not outlive the attempt
            seen.append(os.path.exists(serve._handoff_path(p)))
            raise OSError(errno.EPERM, "refused")

        with mock.patch.object(c, "code_changed", return_value=True), mock.patch("os.execv", side_effect=refuse):
            finished, out = self.pool(self.merging(secs=0))
        self.assertEqual(finished, 2, "the sessions went on in this process")
        self.assertNotIn("re-exec onto new code", out, "a refused exec prints only its refusal (on stderr), never the line")
        self.assertTrue(seen and all(seen), "the handoff was written before the exec was tried")
        self.assertFalse(os.path.exists(serve._handoff_path(p)), "a refused exec removes its handoff")
        self.assertEqual(sum(1 for ln in self.events() if ln.startswith("end ")), 2)

    def test_an_adopted_session_is_watched_by_pid_like_a_child(self):
        from sampo import serve
        proc = subprocess.Popen(["sleep", "30"], start_new_session=True)
        self.addCleanup(proc.wait)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        adopted = serve._Adopted(proc.pid)
        self.assertEqual(adopted.pid, proc.pid)
        with self.assertRaises(subprocess.TimeoutExpired):
            adopted.wait(timeout=0.2)
        proc.kill()
        self.assertEqual(adopted.wait(timeout=5), -9, "its exit code, as a Popen would give it")

    def test_an_adopted_pid_that_is_not_our_child_is_waited_on_until_it_is_gone(self):
        from sampo import serve
        alive = serve._Adopted(os.getppid())  # alive, and never our child: waitpid refuses it
        with self.assertRaises(subprocess.TimeoutExpired, msg="a live non-child is not reported as exited"):
            alive.wait(timeout=0.3)
        self.assertIsNone(alive.poll())
        gone = subprocess.Popen(["true"])
        gone.wait()  # reaped here: its pid now names no process
        self.assertEqual(serve._Adopted(gone.pid).wait(timeout=1), 0, "a pid that is gone ends the wait")

    def test_an_adopted_pid_taken_by_a_later_process_ends_the_wait(self):
        from sampo import serve
        reused = serve._Adopted(os.getpid())  # alive and not our child, as a reused pid would be
        self.assertGreater(reused.ticks, 0, "its start ticks are read when it is adopted")
        reused.ticks += 1  # T-7922: the process now on the pid started later than the one adopted
        self.assertEqual(reused.wait(timeout=1), 0, "a pid another process took is not the session still running")

    def test_an_unreadable_start_time_keeps_waiting_for_a_live_adopted_pid(self):
        from unittest import mock
        from sampo import serve
        live = serve._Adopted(os.getppid())  # alive and not our child
        live.ticks = live.ticks or 1
        with mock.patch.object(serve.c, "proc_ticks", return_value=0):  # T-7922 review: /proc unreadable (fds out)
            with self.assertRaises(subprocess.TimeoutExpired, msg="a failed read is no proof the session ended"):
                live.wait(timeout=0.3)

    def test_exec_ready_needs_a_settled_tree_that_imports(self):
        lib = os.path.join(self.tmp, "lib")
        pkg = os.path.join(lib, "sampo")
        os.makedirs(pkg)

        def tree(serve_src, age):
            for name, src in (("__init__.py", ""), ("cli.py", "X = 1\n"), ("serve.py", serve_src)):
                path = os.path.join(pkg, name)
                with open(path, "w") as f:
                    f.write(src)
                os.utime(path, (time.time() - age, time.time() - age))

        tree("Y = 2\n", age=0)
        self.assertFalse(self.exec_ready(lib), "a file written just now: a merge may still be writing the rest")
        tree("Y = 2\n", age=3600)
        self.assertTrue(self.exec_ready(lib), "settled and imports: safe to exec")
        tree("def (:\n", age=3600)
        self.assertFalse(self.exec_ready(lib), "a tree that does not import is never exec'd")
        self.assertFalse(self.exec_ready(os.path.join(self.tmp, "nowhere")), "no package: no exec")

    def test_a_handed_over_session_kept_for_resume_is_not_resumed_beside_itself(self):
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        p = c.find_project(self.repo)
        path = json.loads(serve._new_lane(p, "T-0001").stdout)["path"]
        with open(os.path.join(path, "work-T-0001.txt"), "w") as f:
            f.write("partial\n")  # the lane has work, so _kept_lanes would hand it back for a resume
        serve._mark_resume(p, "T-0001", path)  # an earlier image resumed it: run_kept is on the brief
        out = open(os.path.join(self.tmp, "session.out"), "w+", errors="replace")
        self.addCleanup(out.close)
        proc = subprocess.Popen([os.path.join(self.bin, "claude")], cwd=path, start_new_session=True,
                                env=dict(os.environ, **self.env(), FOREMAN_DRIVE_TASK="T-0001"),
                                stdout=out, stderr=out)
        self.addCleanup(proc.wait)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        handoff = {"live": [{"tid": "T-0001", "pid": proc.pid, "path": path, "t0": time.monotonic(),
                             "out": os.dup(out.fileno())}], "resumed": ["T-0001"], "skip": [], "told": [],
                   "fails": 0, "finished": 0}
        finished, _ = self.pool(self.merging(secs=0), n=2, left=2, handoff=handoff)
        starts = [ln for ln in self.events() if ln.startswith("start ")]
        self.assertEqual(len(starts), 1, f"one session in the lane, never a resume beside the adopted one: {starts}")
        self.assertEqual(len(c.find_brief(p, "T-0001").meta.get("recoveries") or []), 1, "no extra recovery counted")

    def test_an_adopted_session_that_already_exited_reports_its_code(self):
        from sampo import serve
        proc = subprocess.Popen(["true"], start_new_session=True)
        self.addCleanup(proc.wait)
        time.sleep(0.3)  # exited while the handoff was being read: a zombie until someone waits
        self.assertEqual(serve._Adopted(proc.pid).wait(timeout=1), 0)

    def test_bad_planning_history_cannot_cost_the_live_handoff_or_poison_backoff(self):
        from sampo import core as c, serve
        p = c.find_project(self.repo)
        now = time.time()
        live = [{"tid": "T-0010", "pid": 123}]
        good = [now - 1, 2]
        mixed = {"T-0001": [10 ** 400, 1], "T-0002": [float("inf"), 1], "T-0003": [float("nan"), 1],
                 "T-0004": [now + 86400, 1], "T-0005": [-1, 1], "T-0006": [now, True],
                 "T-0007": good, "T-0008": [now, 99]}
        for history in (["invalid"], mixed):
            with self.subTest(kind=type(history)), mock.patch.object(serve, "_PLAN_FAILS", {}), \
                    mock.patch.object(serve, "_PLAN_FAIL_N", {}):
                serve._handoff_write(p, {"live": live, "plan_fails": history})
                self.assertEqual(serve._handoff_take(p)["live"], live)
                self.assertIsNone(serve._handoff_take(p))
                counts = {(p.root, "T-0007"): 2, (p.root, "T-0008"): 40} if history is mixed else {}
                self.assertEqual(serve._PLAN_FAIL_N, counts)
                self.assertEqual(set(serve._PLAN_FAILS), set(counts))
                if counts:
                    self.assertEqual(serve._PLAN_FAILS[p.root, "T-0007"], good[0])
                    self.assertTrue(serve._plan_failed_recently(p, "T-0007"))

    def test_a_handoff_is_taken_once_and_only_when_it_is_ours_fresh_and_private(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        path = serve._handoff_path(p)

        serve._handoff_write(p, {"live": [], "skip": ["T-0009"], "fails": 1, "finished": 2})
        got = serve._handoff_take(p)
        self.assertEqual((got["skip"], got["fails"], got["finished"]), (["T-0009"], 1, 2))
        self.assertIsNone(serve._handoff_take(p), "taken once: the file is gone")

        def raw(**over):
            state = {"pid": os.getpid(), "at": time.time(), "live": [], "skip": []}
            state.update(over)
            with open(path, "w") as f:
                json.dump(state, f)
            os.chmod(path, 0o600)

        raw(pid=os.getpid() + 1)
        self.assertIsNone(serve._handoff_take(p), "another process's handoff is never taken")
        self.assertTrue(os.path.exists(path), "and it is left alone: its writer may still be on its way to exec")
        os.unlink(path)

        raw(at=time.time() - 3600)
        self.assertIsNone(serve._handoff_take(p), "a stale handoff is ignored")
        self.assertFalse(os.path.exists(path))

        serve._handoff_write(p, {"live": []})
        os.chmod(path, 0o664)
        self.assertIsNone(serve._handoff_take(p), "a group-writable handoff is not trusted")
        self.assertFalse(os.path.exists(path))

        real = os.path.join(self.tmp, "real.json")
        with open(real, "w") as f:
            json.dump({"pid": os.getpid(), "at": time.time(), "live": []}, f)
        os.symlink(real, path)
        self.assertIsNone(serve._handoff_take(p), "a symlinked handoff is not followed")

    def test_the_inherited_lock_is_the_run_lock_or_nothing(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        fd = os.open(os.path.join(p.dir, "run.lock"), os.O_RDWR | os.O_CREAT, 0o644)
        f = serve._inherited_lock(p, fd)
        self.assertIsNotNone(f, "the run.lock fd the old image held")
        self.addCleanup(f.close)
        self.assertEqual(f.fileno(), fd)
        other = os.open(os.path.join(self.tmp, "other.lock"), os.O_RDWR | os.O_CREAT, 0o644)
        self.addCleanup(os.close, other)
        self.assertIsNone(serve._inherited_lock(p, other), "any other file's fd is refused")
        self.assertIsNone(serve._inherited_lock(p, 999999), "a closed fd is refused")

    def test_a_handed_over_session_is_adopted_and_finished_not_started_again(self):
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        p = c.find_project(self.repo)
        path = json.loads(serve._new_lane(p, "T-0001").stdout)["path"]
        out = open(os.path.join(self.tmp, "session.out"), "w+", errors="replace")
        self.addCleanup(out.close)
        proc = subprocess.Popen([os.path.join(self.bin, "claude")], cwd=path, start_new_session=True,
                                env=dict(os.environ, **self.env(), FOREMAN_DRIVE_TASK="T-0001"),
                                stdout=out, stderr=out)
        self.addCleanup(proc.wait)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        handoff = {"live": [{"tid": "T-0001", "pid": proc.pid, "path": path, "t0": time.monotonic(),
                             "out": os.dup(out.fileno())}], "skip": [], "told": [], "fails": 0, "finished": 0}
        handoff["session_hashes"] = {"T-0001": "a" * 24}
        scan = serve._queue_kept

        def when_free(*args):
            self.assertIn("end T-0001", self.events(), "a full pool must supervise before scanning")
            return scan(*args)

        with mock.patch.object(serve, "_queue_kept", when_free):
            finished, _ = self.pool(self.merging(secs=0), n=1, left=1, handoff=handoff)
        self.assertEqual(finished, 1, "the adopted session's task landed")
        from sampo import budget
        row, = [r for r in budget.ledger() if r.get("role") == "builder"]
        self.assertEqual(row["session_hash"], "a" * 24)
        session, = c.ledger_events(p, ("run_session",))
        self.assertEqual(session["data"]["session_hash"], row["session_hash"])
        starts = [ln for ln in self.events() if ln.startswith("start ")]
        self.assertEqual(len(starts), 1, f"the pool did not start the task a second time: {starts}")
        self.assertEqual(sum(1 for ln in self.events() if ln == "end T-0001"), 1)

    def test_cmd_run_takes_a_handoff_with_no_live_session_and_stops_when_nothing_is_queued(self):
        import argparse
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        serve._handoff_write(p, {"live": [], "skip": ["T-0009"], "told": [], "fails": 1, "finished": 2})
        args = argparse.Namespace(all_projects=False, task=None, sandbox=False, no_sandbox=True, project=p.slug,
                                  runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=2, max=5, timeout=1,
                                  stall=20, models=None, fit=False, once=False, serve=False)
        seen = []

        def pool(p_, a, models, log, skip, told, fit, n, left, fails=0):
            seen.append({"skip": set(skip), "fails": fails, "handoff": a._handoff})
            return 0, 0, False

        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        # _inhibit re-execs the run under systemd-inhibit (T-0955): this test is no run, so it must not exec the runner
        with mock.patch.object(serve, "_inhibit"), mock.patch.object(serve, "_run_pool", side_effect=pool):
            serve._cmd_run(args)
        # a handoff with no live session is not pool work: nothing is queued, so the run ends without the pool
        self.assertEqual(seen, [], "no live session and nothing queued: the pool is not entered")
        self.assertFalse(os.path.exists(serve._handoff_path(p)), "taken, so not read again")

    def test_a_moved_control_pin_is_a_reason_to_hand_over_on_its_own(self):
        from unittest import mock
        from sampo import serve
        with mock.patch.object(serve, "_pin_sha", return_value="new"):
            self.assertTrue(serve._reexec_due("old"), "the pin moved since the run started")
            self.assertFalse(serve._reexec_due("new"), "the pin is the one the run started on, and no code changed")

    def test_a_serial_run_takes_changed_code_before_its_first_session(self):
        import argparse
        import contextlib
        import io
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        p = c.find_project(self.repo)
        seen = []

        def refused():  # the exec attempt: the default run (one at a time) asks before any session starts
            seen.append(len(self.events()))
            return False

        args = argparse.Namespace(all_projects=False, task=None, sandbox=False, no_sandbox=True, project=p.slug,
                                  runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=1, max=5, timeout=1,
                                  stall=20, models=None, fit=False, once=False, serve=False)
        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        # Keep this fixture inside one retry window even on a saturated machine.
        # The actual retry interval is independent of the order being tested.
        with mock.patch.object(serve, "CODE_CHECK_S", 3600), \
                mock.patch.object(c, "code_changed", return_value=True), mock.patch.object(serve, "_exec_self", refused), \
                mock.patch.object(serve, "_inhibit"), \
                mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]), \
                contextlib.redirect_stdout(io.StringIO()):
            serve._cmd_run(args)
        with self.assertRaises(OSError):
            os.fstat(args._lock_fd)
        self.assertEqual(seen, [0], "asked once, before the first session")
        self.assertEqual(sum(1 for ln in self.events() if ln.startswith("end ")), 2, "refused: the run went on serially")

    def test_a_handed_over_pool_keeps_its_usage_limit(self):
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        finished, _ = self.pool(self.merging(), n=2, left=2, handoff={"live": [], "limited": True, "finished": 0})
        self.assertEqual(finished, 0)
        self.assertEqual([ln for ln in self.events() if ln.startswith("start ")], [],
                         "a usage limit hit before the re-exec still holds: no session starts")


# T-6601: one regression test per batch member (the batch's criteria select them by these class names)
class Handover(Exception):  # T-9285: the exec in a test: it stops the run where a real exec would replace the image
    pass


class ReexecDrain(ReexecCase):  # T-9285: a due re-exec drains the merges: none new, the queued ones carried to the new image
    def test_a_due_exec_cancels_the_queued_merges_and_the_new_image_merges_them_first(self):
        import contextlib
        import io
        from concurrent.futures import ThreadPoolExecutor
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        log = os.path.join(self.tmp, "run.log")
        exec_seen, submitted = [], []
        release = threading.Event()

        # A session's end line can precede its watcher and merge submission. Hold the first
        # real worker until the drain has cancelled both jobs queued behind it.
        def on_done(future):
            if future.cancelled() and len(submitted) == 3 and all(f.cancelled() for _, f in submitted[1:]):
                release.set()

        class ObserveMerges(ThreadPoolExecutor):
            def submit(self, fn, *args, **kwargs):
                future = super().submit(fn, *args, **kwargs)
                if fn is serve._timed_land:
                    submitted.append((args[1], future))
                    future.add_done_callback(on_done)
                return future

        def code_changed(*a, **k):
            return release.is_set() or (len(submitted) == 3 and self.merge_open())

        def exec_stub(*a, **k):  # the exec: what the run looks like at the moment it would replace the image
            exec_seen.append({"merges": [ln.split()[1] for ln in self.events() if ln.startswith("merge-start")],
                              "open": self.merge_open(), "live": self.live()})
            raise Handover()

        out = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch("concurrent.futures.ThreadPoolExecutor", ObserveMerges))
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "CODE_CHECK_S", 0.2))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(release=release)))
            st.enter_context(contextlib.redirect_stdout(out))
            with self.assertRaises(Handover):
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, log, set(), set(), False, 3, 3)
        self.assertEqual([f.cancelled() for _, f in submitted], [False, True, True])
        first = exec_seen[0]
        self.assertEqual(len(first["merges"]), 1, f"one merge ran before the exec; the queued two were cancelled: {first}")
        self.assertFalse(first["open"], "the exec came once the running merge had ended")
        self.assertEqual(first["live"], 0)
        hand = serve._handoff_take(p) or {}
        carried = [m["tid"] for m in hand.get("to_merge") or []]
        self.assertEqual(carried, [tid for tid, _ in submitted[1:]], "preserve the original merge queue order")
        self.assertEqual(sorted(carried), sorted(set(c_.id for c_ in c.load_briefs(p)) - set(first["merges"])),
                         f"the two queued lanes are carried in the handoff: {hand}")
        announce = hand.get("announce") or ""  # T-9285: the new image prints this line as it takes the handoff
        self.assertIn("fm run: re-exec onto new code: live none", announce, f"the handoff carries the line: {hand}")
        for tid in carried:
            self.assertIn(tid, announce, "the line names each carried merge")
        self.assertNotIn("re-exec onto new code", out.getvalue(), "the old image prints no line: it would be printed before the exec")
        second = io.StringIO()
        with contextlib.ExitStack() as st:  # the new image: the code is as it is now, the carried merges go first
            st.enter_context(mock.patch.object(c, "code_changed", return_value=False))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(secs=0)))
            st.enter_context(contextlib.redirect_stdout(second))
            finished, _, _ = serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=hand), {}, log, set(), set(), False, 3, 2)
        starts = [ln.split()[1] for ln in self.events() if ln.startswith("merge-start")]
        self.assertEqual(starts[1:], carried, f"the new image merges the carried lanes first, in order: {starts}")
        self.assertEqual(finished, 2, "both carried lanes landed on the new image")

    def _drain_during_merge(self, starts):
        # The drain starts with the first active merge. Keep it open until the expected
        # sessions have actually started, including any slot filled during the drain.
        release = threading.Event()

        def changed(*a, **k):
            if release.is_set():
                return True
            if not self.merge_open():
                return False
            if sum(ln.startswith("start ") for ln in self.events()) >= starts:
                release.set()
            return True

        return changed, self.merging(release=release)

    def test_a_drain_starts_no_lane_while_a_merge_runs_and_the_pool_holds_to_max(self):  # T-9285 review: n=2, max=2, 3 tasks
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        code_changed, integrate = self._drain_during_merge(2)
        exec_seen = []

        def exec_stub(*a, **k):  # the exec: the lanes started so far, and whether a merge is still open
            exec_seen.append({"starts": [ln.split()[1] for ln in self.events() if ln.startswith("start ")],
                              "live": self.live(), "open": self.merge_open()})
            raise Handover()

        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "CODE_CHECK_S", 0.2))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", integrate))
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            try:
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, os.path.join(self.tmp, "run.log"),
                                set(), set(), False, 2, 2)
            except Handover:
                pass
        self.assertEqual(len(exec_seen), 1, "the drain re-execs once the running merge has ended")
        self.assertEqual(len(exec_seen[0]["starts"]), 2, f"the third lane starts for no slot past max: {exec_seen}")

    def test_a_drain_waiting_on_a_running_merge_still_fills_free_slots(self):  # T-12433: n=2, max=3, 3 tasks
        # a lane pilot's merge can run 25+ min; a drain that holds every free slot for it idles the whole pool
        # (24 of 24 slots free, 0 live, 2026-12-10). The exec still waits for the merge, and carries the new lane.
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        code_changed, integrate = self._drain_during_merge(3)
        exec_seen = []

        def exec_stub(*a, **k):
            exec_seen.append({"starts": [ln.split()[1] for ln in self.events() if ln.startswith("start ")],
                              "open": self.merge_open()})
            raise Handover()

        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "CODE_CHECK_S", 0.2))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", integrate))
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            try:
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, os.path.join(self.tmp, "run.log"),
                                set(), set(), False, 2, 3)
            except Handover:
                pass
        self.assertEqual(len(exec_seen), 1, "the drain re-execs once the running merge has ended")
        self.assertFalse(exec_seen[0]["open"], "the exec still waits for the running merge")
        self.assertEqual(len(exec_seen[0]["starts"]), 3,
                         f"the third lane started in the free slot while the drain waited on the merge: {exec_seen}")

    def test_a_drain_that_clears_lands_the_merges_it_held_in_this_image(self):  # T-9285 review: the drain clears, nothing is lost
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        exec_seen, window = [], threading.Event()

        def code_changed(*a, **k):  # changed only while the first merge runs: the drain is on, then it flips back off
            on = self.merge_open() and sum(1 for ln in self.events() if ln.startswith("merge-start")) == 1
            if on:
                window.set()
            return on

        def exec_stub(*a, **k):
            exec_seen.append(True)
            raise AssertionError("the code is not changed once the first merge has ended: no exec")

        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "CODE_CHECK_S", 0.2))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(release=window)))
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            finished, _, _ = serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {},
                                             os.path.join(self.tmp, "run.log"), set(), set(), False, 3, 3)
        self.assertTrue(window.is_set(), "the drain was on while the first merge ran (the window the test relies on)")
        self.assertEqual(exec_seen, [])
        merged = [ln.split()[1] for ln in self.events() if ln.startswith("merge-start")]
        self.assertEqual(len(merged), 3, f"the merges the drain held were submitted again once it cleared: {merged}")
        self.assertEqual(finished, 3, "all three lanes landed in this image")

    def test_a_due_exec_waits_for_pending_starts_and_carries_their_lanes(self):  # T-12441: a start on the pool is pending, never lost
        import contextlib
        import io
        import subprocess
        import threading
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        lock, inflight, done, exec_seen = threading.Lock(), [0], [], []
        entered = threading.Event()

        def new_lane(p_, tid):
            with lock:
                inflight[0] += 1
            entered.set()
            try:
                time.sleep(2)
                path = os.path.join(self.tmp, "lanes", tid)
                os.makedirs(path, exist_ok=True)
                return subprocess.CompletedProcess(args=[], returncode=0, stdout=json.dumps({"path": path}), stderr="")
            finally:
                with lock:
                    inflight[0] -= 1

        def start_in_lane(p_, tid, path):
            with lock:
                inflight[0] += 1
            try:
                time.sleep(2)
                done.append(tid)
                return "", ""
            finally:
                with lock:
                    inflight[0] -= 1

        def exec_stub(*a, **k):
            exec_seen.append(inflight[0])
            raise Handover()

        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=lambda *a, **k: entered.is_set()))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "_new_lane", new_lane))
            st.enter_context(mock.patch.object(serve, "_start_in_lane", start_in_lane))
            st.enter_context(mock.patch.object(serve, "_claude_cmd",
                                               lambda *a, **k: [sys.executable, "-c", "import time; time.sleep(60)"]))
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            with self.assertRaises(Handover):
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {},
                                os.path.join(self.tmp, "run.log"), set(), set(), False, 2, 3)
        hand = serve._handoff_take(p) or {}
        live = {e.get("tid") for e in hand.get("live") or []}
        self.assertEqual(exec_seen, [0], "the exec ran while a lane start was still pending")
        self.assertTrue(done, "a lane start completed before the exec (the window the test relies on)")
        self.assertTrue(set(done) <= live, f"a started lane was not carried in the handoff: started {done}, live {live}")


class ParallelStart(ReexecCase):  # T-12441: the lane starts run on a bounded thread pool, so a fill is not one start after another
    def sessions(self, secs):
        """A stub claude like ReexecCase's: it logs its start and end around a sleep, and finishes its task in its lane.
        Its spawn time (monotonic: the same clock in every process) goes to self.log + '.at', which spawns() reads."""
        code = ("import os, subprocess, sys, time\n"
                f"log, fm, repo = {self.log!r}, {[sys.executable, FM]!r}, {self.repo!r}\n"
                "t = os.environ['FOREMAN_DRIVE_TASK']\n"
                "open(log + '.at', 'a').write(f'{time.monotonic():.6f} {t}\\n')\n"
                "open(log, 'a').write('start ' + t + '\\n')\n"
                "subprocess.run(fm + ['focus', t], capture_output=True, cwd=repo)\n"
                f"time.sleep({secs})\n"
                "subprocess.run(fm + ['task', 'finish', t, '--run', 'true', '--audit', 'self check'],"
                " capture_output=True, cwd=repo)\n"
                "open(log, 'a').write('end ' + t + '\\n')\n")
        return [sys.executable, "-c", code]

    def spawns(self):
        """(monotonic spawn time, task) of each session the stub ran, in spawn order."""
        try:
            with open(self.log + ".at") as f:
                rows = [ln.split() for ln in f.read().splitlines() if ln.strip()]
        except OSError:
            return []
        return sorted((float(t), tid) for t, tid in rows)

    def lane_stubs(self, new_secs, start_secs, picks):
        """serve._new_lane and serve._start_in_lane stand-ins: each sleeps like the real subprocess and records the tid."""
        import subprocess

        def new_lane(p, tid):
            picks.append(tid)
            time.sleep(new_secs)
            path = os.path.join(self.tmp, "lanes", tid)
            os.makedirs(path, exist_ok=True)
            return subprocess.CompletedProcess(args=[], returncode=0, stdout=json.dumps({"path": path}), stderr="")

        def start_in_lane(p, tid, path):
            time.sleep(start_secs)
            return "", ""
        return new_lane, start_in_lane

    def run_until(self, n, left, starts, new_lane, start_in_lane, secs, deadline):
        """Runs serve._run_pool until `starts` session starts are logged; the code is then due and the exec stand-in ends the run.
        Returns (seen, t0): t0 is when the pool started, seen["at"] when the `starts`-th session was spawned (absent when
        fewer ran). The code is only looked at when the pool wakes, so the spawn time is what measures a fill."""
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        c.update_meta(p, builders=6)  # lane max 6: the pool's width is bounded by it (default PARALLEL_MAX, 3)
        seen, t0 = {}, time.monotonic()

        def code_changed(*a, **k):
            return sum(1 for ln in self.events() if ln.startswith("start ")) >= starts or time.monotonic() - t0 > deadline

        def exec_stub(*a, **k):
            raise Handover()

        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "_new_lane", new_lane))
            st.enter_context(mock.patch.object(serve, "_start_in_lane", start_in_lane))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(0)))  # a landed lane leaves its files free
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a, **k: self.sessions(secs)))
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            with self.assertRaises(Handover):
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {},
                                os.path.join(self.tmp, "run.log"), set(), set(), False, n, left)
        spawned = self.spawns()
        if len(spawned) >= starts:
            seen["at"] = spawned[starts - 1][0]
        return seen, t0

    def test_parallel_start_fills_six_free_slots_in_under_six_seconds(self):
        for i in range(1, 7):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        picks = []
        new_lane, start_in_lane = self.lane_stubs(2, 2, picks)
        seen, t0 = self.run_until(6, 6, 6, new_lane, start_in_lane, 10, 40)
        self.assertIn("at", seen, f"six workers never started: picks {picks}, events {self.events()}")
        # each start sleeps 4 s, so six at once take 4 s and one after another 24: the 2 s of the pool's own work follow the load (T-16034)
        self.assertLess(seen["at"] - t0, 4 + 2 * busy_factor(), f"six workers took {seen['at'] - t0:.1f}s to start, one lane after another")

    def test_parallel_start_never_picks_two_tasks_on_one_file_or_twice(self):
        from sampo import core as c
        self.task("shared a", "shared.txt")
        self.task("shared b", "shared.txt")
        self.task("own", "own.txt")
        picks = []
        new_lane, start_in_lane = self.lane_stubs(1, 1, picks)
        self.run_until(3, 3, 3, new_lane, start_in_lane, 1, 40)
        p = c.find_project(self.repo)
        self.assertEqual(len(picks), len(set(picks)), f"a task was picked twice: {picks}")
        scopes = {t: c.find_brief(p, t).meta.get("scope") for t in picks}
        shared = [t for t in picks if scopes[t] == ["shared.txt"]]
        self.assertEqual(len(shared), 2, f"the two tasks on shared.txt were not both picked: {picks}, events {self.events()}")
        ev = self.events()

        def window(t):
            s = ev.index(f"start {t}")
            return s, (ev.index(f"end {t}") if f"end {t}" in ev else len(ev))
        (a_s, a_e), (b_s, b_e) = window(shared[0]), window(shared[1])
        self.assertTrue(a_e <= b_s or b_e <= a_s, f"the two tasks on shared.txt ran at once: {ev}")

    def test_a_raising_start_leaves_the_others_started(self):
        from sampo import serve
        for i in range(1, 7):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        picks, broke = [], []
        new_lane, start_in_lane = self.lane_stubs(0.5, 0.5, picks)

        def breaks_once(p, tid, path):
            if not broke:
                broke.append(tid)
                raise RuntimeError("the lane start broke")
            return start_in_lane(p, tid, path)
        seen, t0 = self.run_until(6, 6, 5, new_lane, breaks_once, 2, 60)
        self.assertEqual(len(broke), 1, f"the failing start never ran: picks {picks}")
        self.assertIn("at", seen, f"the other starts did not run: events {self.events()}")
        first = [tid for _, tid in self.spawns()[:5]]
        self.assertEqual(len(set(first)), 5, f"five sessions were not spawned before the exec: {first}")
        self.assertNotIn(broke[0], first, "the start that raised ran a session anyway")
        self.assertLess(seen["at"] - t0, 6, f"the five others took {seen['at'] - t0:.1f}s after the failure")

    def test_one_start_worker_starts_one_lane_at_a_time(self):
        from unittest import mock
        from sampo import serve
        for i in range(1, 5):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        picks = []
        new_lane, start_in_lane = self.lane_stubs(1, 1, picks)  # 2 s a start
        with mock.patch.object(serve, "START_WORKERS", 1):
            seen, t0 = self.run_until(4, 4, 4, new_lane, start_in_lane, 10, 60)
        self.assertIn("at", seen, f"four workers never started: picks {picks}, events {self.events()}")
        self.assertGreater(seen["at"] - t0, 6, f"four starts took {seen['at'] - t0:.1f}s on one worker: not one at a time")

    def test_start_workers_reads_the_legacy_name_and_prefers_sampo_on_a_fresh_import(self):
        # test_core.SampoEnvNames covers SAMPO_START_WORKERS alone. Import once per new environment.
        env = {k: v for k, v in os.environ.items() if not k.endswith("_START_WORKERS")}
        env.update(FOREMAN_START_WORKERS="2", PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(c.__file__))))
        for expected, extra in (("2", {}), ("4", {"SAMPO_START_WORKERS": "4"})):
            result = subprocess.run([sys.executable, "-c", "from sampo import serve; print(serve.START_WORKERS)"],
                                    env={**env, **extra}, capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), expected, extra)

    def test_start_workers_is_bounded_and_defaults_to_six(self):
        from sampo import serve
        self.assertEqual(serve.START_WORKERS_MAX, 32)
        self.assertEqual(serve._start_workers(None), 6)
        for raw in ("", "junk", "0", "-3", "2.5"):
            self.assertEqual(serve._start_workers(raw), 6, f"{raw!r} must keep the default")
        self.assertEqual(serve._start_workers("3"), 3)
        self.assertEqual(serve._start_workers("500"), serve.START_WORKERS_MAX)

    def test_a_child_that_exits_before_ready_cannot_supply_a_pilot_claim(self):
        launch = subprocess.Popen

        def failed_start(argv, **kwargs):
            return launch([sys.executable, "-I", "-S", "-c", "pass"], **kwargs)

        with mock.patch.object(subprocess, "Popen", failed_start):
            with self.assertRaisesRegex(AssertionError, "pilot fixture"):
                self.pilot_like()

    def test_a_start_holds_a_claim_on_its_lane_through_the_gap(self):
        from sampo import core as c
        from sampo import pilotsig
        for i in (1, 2):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        picks = []
        new_lane, start_in_lane = self.lane_stubs(0.1, 0.1, picks)
        held = []

        def probe(p, tid, path):
            held.append(pilotsig.held(c.find_brief(p, tid)))
            return start_in_lane(p, tid, path)
        self.run_until(2, 2, 2, new_lane, probe, 2, 60)
        self.assertEqual(len(held), 2, f"the lane starts that ran: {held}")
        self.assertEqual(held, [True, True], "a lane start ran with no claim on its lane (a pilot could take it)")

    def test_a_stale_dead_claude_pid_does_not_open_the_lane_to_a_pilot(self):  # T-12441 review round 3
        import subprocess
        from sampo import core as c
        from sampo import pilotsig
        self.task("task 1", "work-T-0001.txt")
        self.task("task 2", "work-T-0002.txt")
        dead = subprocess.Popen([sys.executable, "-c", "pass"])  # an earlier run's claude: its pid, gone
        dead.wait()
        p = c.find_project(self.repo)
        tid = sorted(x.id for x in c.load_briefs(p))[0]
        b = c.find_brief(p, tid)
        b.meta["claude_pid"] = str(dead.pid)
        c.save_brief(p, b)
        picks, held = [], []
        new_lane, start_in_lane = self.lane_stubs(0.1, 0.1, picks)

        def probe(p_, t, path):
            held.append((t, pilotsig.held(c.find_brief(p_, t))))
            return start_in_lane(p_, t, path)
        self.run_until(2, 2, 2, new_lane, probe, 2, 60)
        self.assertIn((tid, True), held, f"a start on a stale dead claude_pid ran with no claim a pilot reads: {held}")

    def test_a_pilot_that_takes_the_lane_during_the_start_aborts_it(self):
        from sampo import core as c
        for i in (1, 2):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        picks, took = [], []
        new_lane, start_in_lane = self.lane_stubs(0.1, 0.1, picks)

        def takes_once(p, tid, path):
            if not took:
                took.append(tid)
                pilot = self.pilot_like()
                with c.lock(p.dir, timeout=5.0):
                    b = c.find_brief(p, tid)
                    b.meta["pilot_pid"] = str(pilot.pid)  # a pilot takes the lane while its start is under way
                    c.save_brief(p, b)
            return start_in_lane(p, tid, path)
        self.run_until(2, 2, 1, new_lane, takes_once, 2, 60)
        self.assertEqual(len(took), 1, f"no start took the lane: picks {picks}")
        spawned = [tid for _, tid in self.spawns()]
        self.assertNotIn(took[0], spawned, "a session was spawned in a lane a pilot had taken during its start")

    def test_the_lane_is_checked_again_when_its_start_runs(self):
        import subprocess
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("solo", "solo.txt")
        self.task("other", "other.txt")
        p = c.find_project(self.repo)
        solo, other = sorted(c.load_briefs(p), key=lambda b: b.id)[:2]
        path = os.path.join(self.tmp, "lanes", solo.id)
        os.makedirs(path, exist_ok=True)
        made = subprocess.CompletedProcess(args=[], returncode=0, stdout=json.dumps({"path": path}), stderr="")
        calls = []
        with mock.patch.object(serve, "_new_lane", lambda p_, tid: made), \
                mock.patch.object(serve, "_start_in_lane", lambda p_, tid, lane: calls.append(tid) or ("", "")):
            # a lane another task's pending start or live worker holds, as of its start: the start is not made
            out = serve._lane_start_work(p, solo, None, lambda lane, tid: lane == path)
            self.assertEqual(out[2], "held", f"a lane held at its start was started anyway: {out}")
            self.assertEqual(calls, [], "the lane start ran on a held lane")
            # a pilot's claim on another brief that names this lane holds it, though the run's own set does not
            pilot = self.pilot_like()
            with c.lock(p.dir, timeout=5.0):
                b = c.find_brief(p, other.id)
                b.meta["lane"] = path
                b.meta["pilot_pid"] = str(pilot.pid)
                c.save_brief(p, b)
            out = serve._lane_start_work(p, solo, None, lambda lane, tid: False)
            self.assertEqual(out[2], "held", f"a lane a pilot claims was started anyway: {out}")
            self.assertEqual(calls, [], "the lane start ran on a lane a pilot claims")

    def test_a_lane_new_that_raises_leaves_the_others_started(self):
        for i in range(1, 7):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        picks, failed = [], []
        new_lane, start_in_lane = self.lane_stubs(0.5, 0.5, picks)

        def new_breaks_once(p, tid):
            if not failed:
                failed.append(tid)
                raise RuntimeError("the lane new broke")
            return new_lane(p, tid)
        seen, t0 = self.run_until(6, 6, 5, new_breaks_once, start_in_lane, 2, 60)
        self.assertEqual(len(failed), 1, f"the failing lane new never ran: picks {picks}")
        self.assertIn("at", seen, f"the other starts did not run: events {self.events()}")
        first = [tid for _, tid in self.spawns()[:5]]
        self.assertEqual(len(set(first)), 5, f"five sessions were not spawned before the exec: {first}")

    def test_a_result_that_fails_to_apply_never_ends_the_pool(self):
        from unittest import mock
        from sampo import serve
        for i in range(1, 7):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        picks = []
        new_lane, start_in_lane = self.lane_stubs(0.5, 0.5, picks)
        real_pick, broke = serve.accounts.pick_seeded, []

        def pick_breaks_once(*a, **k):  # the account pick runs when a start's result is applied
            if not broke:
                broke.append(1)
                raise RuntimeError("the account pick broke")
            return real_pick(*a, **k)
        with mock.patch.object(serve.accounts, "pick_seeded", pick_breaks_once):
            seen, t0 = self.run_until(6, 6, 5, new_lane, start_in_lane, 2, 60)
        self.assertEqual(len(broke), 1, "the failing apply never ran")
        self.assertIn("at", seen, f"the pool ended on one bad result: events {self.events()}")
        self.assertGreaterEqual(len({tid for _, tid in self.spawns()[:5]}), 5)

    def test_a_session_that_fails_to_launch_is_held_at_the_start_cap(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        victim = sorted(b.id for b in c.load_briefs(p))[0]
        for brief in c.load_briefs(p):
            brief.meta.update(resume_why="unfinished test", resume_timeout=True)
            c.save_brief(p, brief)
        picks = []
        new_lane, start_in_lane = self.lane_stubs(0.05, 0.05, picks)
        real_env = serve._session_env

        def broken(b, args, sid, acct_env, **kw):
            if b.id == victim:
                raise RuntimeError("the session's route is missing")
            return real_env(b, args, sid, acct_env, **kw)
        with mock.patch.object(serve, "_new_lane", new_lane), \
                mock.patch.object(serve, "_start_in_lane", start_in_lane), \
                mock.patch.object(serve, "_session_env", broken), \
                mock.patch.object(serve, "_integrate", self.merging(0)), \
                mock.patch.object(serve, "LOAD_RETRY_S", 0.2), \
                mock.patch.object(serve, "_claude_cmd", lambda *a, **k: self.sessions(1)), \
                mock.patch.object(c, "code_changed", return_value=False):
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {},
                                os.path.join(self.tmp, "run.log"), set(), set(), False, 3, 3)
        self.assertEqual(picks.count(victim), serve.BUSY_STARTS_MAX,
                         f"the failing launch was not held at the cap: picks {picks}")
        spawned = [tid for _, tid in self.spawns()]
        self.assertNotIn(victim, spawned)
        self.assertEqual(len(spawned), 2, f"the other sessions did not run: {spawned}")
        self.assertEqual(c.find_brief(p, victim).meta.get("resume_why"), "unfinished test")
        self.assertTrue(c.find_brief(p, victim).meta.get("resume_timeout"))
        for tid in spawned:
            self.assertNotIn("resume_why", c.find_brief(p, tid).meta)
            self.assertNotIn("resume_timeout", c.find_brief(p, tid).meta)

    def test_a_missing_claude_binary_stops_the_run(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("solo", "solo.txt")
        p = c.find_project(self.repo)
        new_lane, start_in_lane = self.lane_stubs(0.05, 0.05, [])
        with mock.patch.object(serve, "_new_lane", new_lane), \
                mock.patch.object(serve, "_start_in_lane", start_in_lane), \
                mock.patch.object(serve, "_integrate", self.merging(0)), \
                mock.patch.object(serve, "_claude_cmd", lambda *a, **k: ["/nonexistent/claude-bin"]), \
                mock.patch.object(c, "code_changed", return_value=False):
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(serve.StartFatal):
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {},
                                os.path.join(self.tmp, "run.log"), set(), set(), False, 1, 1)


class ReexecIdle(ReexecCase):  # T-9285: a run with no session and no merge takes changed code too, not only when it ends
    def test_an_idle_run_with_changed_code_re_execs_before_it_returns(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        exec_seen = []

        def exec_stub(*a, **k):  # the handoff is on disk when the exec is tried: the new image prints its announce from it
            exec_seen.append(serve._handoff_take(p) or {})
            raise Handover()

        out = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", return_value=True))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(contextlib.redirect_stdout(out))
            with self.assertRaises(Handover):  # the pool has nothing live and nothing to merge: it still re-execs
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, os.path.join(self.tmp, "run.log"),
                                set(), set(), False, 1, 0)
        self.assertEqual(len(exec_seen), 1)
        self.assertEqual(exec_seen[0].get("announce"), "fm run: re-exec onto new code: live none; carried merges none")
        self.assertNotIn("re-exec onto new code", out.getvalue(), "the old image prints nothing before its exec")


class ExportTracesConflict(ForemanTestCase):  # T-3025: --export and --traces together are refused, not one ignored
    def test_export_and_traces_together_are_refused_with_a_reason(self):
        self.fm("init")
        r = self.fm("exam", "models", "--export", os.path.join(self.tmp, "lake"), "--traces",
                    os.path.join(self.tmp, "traces"), check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("separate runs", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "traces")), "nothing is written when refused")


class ReadStateSilent(ForemanTestCase):  # T-4745: reading the state sends no notice
    def test_state_dict_never_calls_the_step_down_notice(self):
        from sampo import risk
        self.fm("init")
        p = c.find_project(self.repo)
        # T-6601: the real step_down runs (held count and line included); only its inputs are set: a spent budget, full autonomy
        with mock.patch.object(risk, "slowed", return_value="budget spent"), \
                mock.patch.object(c, "project_autonomy", return_value="full"), \
                mock.patch.object(risk, "announce") as announce, mock.patch.object(risk, "_spawn_tell") as spawn:
            self.assertIsNotNone(risk.step_down(p), "the step-down must fire, or the test proves nothing")
            c.state_dict(p)
        announce.assert_not_called()
        spawn.assert_not_called()


class CantFailFirstPlan(unittest.TestCase):  # T-4762: the first plan's check refuses a verify that can't fail
    PLAN = {"type": "FIX", "tier": "S", "title": "Fix add", "steps": ["fix add"]}

    def test_first_plan_with_an_echo_verify_is_refused(self):
        from sampo import smith
        bad = dict(self.PLAN, criteria=[{"text": "add works", "verify": "echo ok"}])
        why = smith.check_plan(bad)
        self.assertIsNotNone(why)
        self.assertIn("can't fail", why)

    def test_first_plan_with_a_real_verify_passes(self):
        from sampo import smith
        good = dict(self.PLAN, criteria=[{"text": "add works", "verify": "python3 -c 'import calc'"}])
        self.assertIsNone(smith.check_plan(good))


class HeldPathsProc(unittest.TestCase):  # T-4772: _held_paths and _busy_dirs read the PROC constant, not a literal /proc
    def test_held_paths_and_busy_dirs_walk_the_proc_constant(self):
        from sampo import lanes
        with tempfile.TemporaryDirectory() as root:
            proc = os.path.join(root, "proc")
            os.makedirs(os.path.join(proc, "self"))
            os.makedirs(os.path.join(proc, "42", "fd"))
            os.symlink("/held/cwd", os.path.join(proc, "42", "cwd"))
            os.symlink("/held/exe", os.path.join(proc, "42", "exe"))
            os.symlink("/held/file", os.path.join(proc, "42", "fd", "3"))
            with mock.patch.object(lanes, "PROC", proc):
                held = lanes._held_paths()
                busy = lanes._busy_dirs()
        self.assertEqual(sorted(held), ["/held/cwd", "/held/exe", "/held/file"])
        self.assertEqual(busy, ["/held/cwd"])

    def test_cwds_and_agent_lock_read_the_proc_constant(self):  # T-6601: two sites still said "/proc" literally
        from sampo import lanes
        with tempfile.TemporaryDirectory() as root:
            proc = os.path.join(root, "proc")
            os.makedirs(os.path.join(proc, "self"))
            os.makedirs(os.path.join(proc, "42", "fd"))
            os.symlink("/held/cwd", os.path.join(proc, "42", "cwd"))
            # /proc/N/stat: the start time is field 22, the 20th token after the ")" of the command name
            with open(os.path.join(proc, "42", "stat"), "w") as f:
                f.write("42 (claude) S " + " ".join(["0"] * 18) + " 777 0\n")
            with mock.patch.object(lanes, "PROC", proc):
                self.assertEqual(lanes._cwds(), ["/held/cwd"])
                self.assertFalse(lanes.agent_lock_dead("claude agent agent-x (pid 42 start 777)"))
                self.assertTrue(lanes.agent_lock_dead("claude agent agent-x (pid 42 start 999)"))


class PlanAnswerNoKeyError(CodeCase):  # T-4790: a whole replacement that answers is not read as a plan (no KeyError)
    def test_a_whole_replacement_that_answers_is_not_taken_as_the_plan(self):
        from test_smith_repair import DONE, FIRST, FIX_EDIT
        self.serve("openai", plan(FIRST), {"text": "I do not know"},
                   {"text": json.dumps({"answer": "no change needed"})}, FIX_EDIT, DONE, CLOSE)
        r = self.code("fix add", "--model", "fake", check=False)
        self.assertNotIn("KeyError", r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class FirstStateHeldByCheck(unittest.TestCase):  # T-5310: a held lane named --first says it is held by its check
    def test_a_held_lane_says_what_its_check_holds_it_for(self):
        from sampo import train
        held = "held by its check: the land's checks run first (T-4013)"
        self.assertEqual(train._first_state(None, "T-1", "", set(), held_why=held), held)
        self.assertEqual(train._first_state(None, "T-1", "parked for a red check", set(), held_why=held),
                         "parked: parked for a red check")


class ForgeCssOrphans(unittest.TestCase):  # T-5311: every class a forge.css rule styles is in the landing's markup
    def test_the_forge_rules_name_only_classes_the_markup_uses(self):
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
        css = read_text(os.path.join(root, "site", "forge.css"))
        markup = read_text(os.path.join(root, "site", "index.html")) + read_text(os.path.join(root, "site", "build.py"))
        self.assertNotRegex(css, r"\.cue\b|@keyframes cue\b|animation:cue\b",
                            "no markup has class cue, so no .cue rule or its keyframes may stay")
        self.assertNotRegex(css, r"\.(also|acts)\b", "the landing no longer has these two, so no rule for them may stay")
        for cls in ("copy", "side", "label", "text", "record", "foot"):
            self.assertRegex(markup, r'class="[^"]*\b%s\b' % cls, f"forge.css styles .{cls}, which no markup uses")


class ImportGuardWriteMeta(unittest.TestCase):  # T-5312: `from sampo.core import(write_meta as w)` is a reference
    def test_a_parenthesised_import_is_read_as_a_reference(self):
        import ast
        from sampo import wired
        src = "def write_meta(p, x):\n    pass\n\ndef set_panic(on):\n    pass\n"
        g = wired.Graph({"core": ast.parse(src)}, {"core": ast.parse(src)})
        refs = wired.text_refs(g, "from sampo.core import(write_meta as w); w(p,1)")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo.core import set_panic")
        self.assertTrue(any("set_panic" in str(x) for x in refs), refs)

    def test_every_name_in_an_import_list_is_a_reference(self):  # T-6601: the second name of a list was missed
        import ast
        from sampo import wired
        src = "def write_meta(p, x):\n    pass\n\ndef set_panic(on):\n    pass\n"
        g = wired.Graph({"core": ast.parse(src)}, {"core": ast.parse(src)})
        refs = wired.text_refs(g, "from sampo.core import set_panic, write_meta")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo.core import (\n    set_panic,\n    write_meta as w,\n)")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo import core, wired\ncore.write_meta(p, 1)")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)

    def test_a_backslash_continued_import_list_is_read_whole(self):  # T-6601: `\` + newline left set_panic unseen
        import ast
        from sampo import wired
        src = "def write_meta(p, x):\n    pass\n\ndef set_panic(on):\n    pass\n"
        g = wired.Graph({"core": ast.parse(src)}, {"core": ast.parse(src)})
        refs = wired.text_refs(g, "from sampo.core import \\\n    set_panic\n")
        self.assertTrue(any("set_panic" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo.core import \\\n    set_panic, \\\n    write_meta\n")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)


class ColdRead(RunCase):  # T-9262: a planned head whose only gap is a cold rival read gets its read from the fill pass
    """T-9262: _fill_plans starts the cold rival read of each head its fill leaves alone (no fillable gap), at most
    COLD_READS_PER_PASS a pass, and a head with fillable gaps still goes to the model call."""

    def setUp(self):
        super().setUp()
        for name in ("src/a.py", "src/b.py", "src/c.py"):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.p = c.find_project(self.repo)

    def mtask(self, title="the widget parser drops its last row"):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "M", "--ac", "works :: true",
                            "--step", "fix it in src/a.py")["id"]

    def filler(self, plans, scope=("src/a.py",)):
        """A stub model: the fill prompt (it shows the skeleton's marks) gets `plans`, the scope prompt a scope."""
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            if c.TODO_MARK in prompt:
                return json.dumps({"plans": plans})
            ids = re.findall(r"^Task (T-\d+):", prompt, re.M)
            return json.dumps({"plans": [{"id": i, "scope": list(scope), "verify": ["true"]} for i in ids]})
        return ask, prompts

    def cold_heads(self, n):
        """n approved L tasks whose plans the fill writes, leaving only the cold rival read (its start mocked away)."""
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ids = [self.fm_json("task", "new", f"the widget parser drops row {i}", "--type", "FIX", "--tier", "L",
                            "--ac", "works :: true", "--step", "fix it in src/a.py")["id"] for i in range(n)]
        for tid in ids:
            self.fm("task", "set", tid, "approved=true")
        ask, _ = self.filler([{"id": t, "interpretation": inter, "approach": appr, "risks": risks} for t in ids])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True):
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, t) for t in ids], ask=ask)
        self.assertEqual(written, set(ids), refused)
        sserve._COLD_READS.clear()
        return ids

    def test_cold_read_a_planned_head_whose_only_gap_is_the_cold_read_gets_one_read_from_the_fill_pass(self):
        from unittest import mock
        from sampo import lanes
        (tid,) = self.cold_heads(1)
        calls = []
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, _refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)],
                                                   ask=lambda pr: calls.append(pr) or "{}")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the fill pass starts the read of the head it left alone")
        self.assertEqual(calls, [], "nothing to fill: no model call")
        self.assertEqual(written, set())

    def test_fill_started_cold_read_slot_stays_free_for_the_first_unclaimed_head(self):
        from sampo import lanes, pilotsig
        held, free = self.cold_heads(2)
        heads = [c.find_brief(self.p, tid) for tid in (held, free)]
        ask = mock.Mock(return_value="{}")
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(sserve, "COLD_READS_PER_PASS", 1), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            with mock.patch.object(pilotsig, "held", side_effect=lambda b: b.id == held):
                sserve._fill_plans(self.p, heads, ask=ask)
            self.assertEqual([call.args[1].id for call in spawn.call_args_list], [free])
            sserve._fill_plans(self.p, heads, ask=ask)
            self.assertEqual([call.args[1].id for call in spawn.call_args_list], [free, held])
        ask.assert_not_called()

    def test_cold_read_a_second_pass_within_PLAN_RETRY_starts_no_read_for_the_same_head(self):
        from unittest import mock
        from sampo import lanes
        (tid,) = self.cold_heads(1)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            for _ in range(2):
                sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
        spawn.assert_called_once()

    def test_cold_read_at_most_COLD_READS_PER_PASS_heads_start_a_read_in_one_pass(self):
        from unittest import mock
        from sampo import lanes
        ids = self.cold_heads(6)
        self.assertEqual(sserve.COLD_READS_PER_PASS, 4)
        briefs = [c.find_brief(self.p, t) for t in ids]
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 4, "one pass starts COLD_READS_PER_PASS reads, the rest wait a pass")
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual([a[0][1].id for a in spawn.call_args_list], ids,
                         "the next pass starts the two left, and none of the four again")

    def test_cold_read_plan_heads_adds_no_read_beyond_the_fill_pass_cap(self):
        from unittest import mock
        from sampo import lanes
        ids = self.cold_heads(6)
        briefs = [c.find_brief(self.p, t) for t in ids]
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            sserve.plan_heads(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual(spawn.call_count, sserve.COLD_READS_PER_PASS, "the pass starts no more reads than the cap")

    def test_cold_read_a_head_with_fillable_gaps_still_goes_to_the_model_call(self):
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        (cold,) = self.cold_heads(1)
        fill = self.mtask()
        ask, prompts = self.filler([{"id": fill, "interpretation": inter, "approach": appr}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, _refused = sserve._fill_plans(self.p, [c.find_brief(self.p, cold), c.find_brief(self.p, fill)],
                                                   ask=ask)
        self.assertEqual(written, {fill})
        self.assertIn(f"Task {fill}:", prompts[0], "the head with a fillable gap goes to the model call")
        self.assertNotIn(f"Task {cold}:", prompts[0], "the cold-only head does not")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, cold, "and the cold-only head's read starts")

    def test_cold_read_a_head_whose_fill_is_refused_still_starts_its_read(self):  # T-9262 review: fill refused, not written
        from unittest import mock
        from sampo import lanes
        tid = self.fm_json("task", "new", "the widget parser drops row refused", "--type", "FIX", "--tier", "L",
                           "--ac", "works :: true", "--step", "fix it in src/a.py")["id"]
        self.fm("task", "set", tid, "approved=true")
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)],
                                                  ask=lambda pr: json.dumps({"plans": []}))
        self.assertEqual(written, set())
        self.assertIn(tid, refused, "its fill entry is refused: nothing written for it")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the refused head's cold rival read still starts this pass")

    def l_tasks(self, n, tag):
        """n approved L tasks, none planned: the fill of a pass writes them."""
        ids = [self.fm_json("task", "new", f"the widget parser drops row {tag} {i}", "--type", "FIX", "--tier", "L",
                            "--ac", "works :: true", "--step", "fix it in src/a.py")["id"] for i in range(n)]
        for tid in ids:
            self.fm("task", "set", tid, "approved=true")
        return ids

    def test_cold_read_a_refused_start_does_not_use_up_the_pass_budget(self):  # T-9262 review: only a True start counts
        from unittest import mock
        from sampo import lanes
        ids = self.cold_heads(6)
        briefs = [c.find_brief(self.p, t) for t in ids]
        refusals = [False] * sserve.COLD_READS_PER_PASS + [True] * (len(ids) - sserve.COLD_READS_PER_PASS)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", side_effect=refusals) as spawn:
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual([a[0][1].id for a in spawn.call_args_list], ids,
                         "the four refused starts leave the budget: heads 5 and 6 are tried in this pass too")
        self.assertEqual({t for (_root, t) in sserve._COLD_READS}, set(ids[4:]), "and only their two reads are recorded")

    def test_cold_read_written_heads_and_cold_only_heads_share_one_pass_budget(self):  # T-9262 review: one budget, written first
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        cold = self.cold_heads(4)  # planned by a planner, so held only by the cold read
        new = self.l_tasks(4, "fresh")  # the fill of this pass writes these
        inter, appr = valid_m_plan()
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ask, _ = self.filler([{"id": t, "interpretation": inter, "approach": appr, "risks": risks} for t in new])
        briefs = [c.find_brief(self.p, t) for t in cold + new]  # the cold-only heads come first in the list
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, _refused = sserve._fill_plans(self.p, briefs, ask=ask)
            self.assertEqual(written, set(new))
            self.assertEqual([a[0][1].id for a in spawn.call_args_list], new,
                             "the written heads take the pass's four reads first; the cold-only heads wait")
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual([a[0][1].id for a in spawn.call_args_list], new + cold,
                         "the next pass starts the cold-only heads' reads, not the written heads' again")


class TargetedRunMaintenance(unittest.TestCase):
    """Stop at the first pool pick. Worker and maintenance launches are forbidden here."""

    def setUp(self):
        self.outside = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(mock.patch.dict(os.environ, FOREMAN_HOME=self.outside, FOREMAN_STATE=self.outside))
        _private_run_state(self)  # before individual tests install their synthetic account guard

    def exercise(self, named):
        from sampo import bus, contract, overrun, procs
        from concurrent.futures import ThreadPoolExecutor
        folder = self.enterContext(tempfile.TemporaryDirectory())
        ns = types.SimpleNamespace
        project = ns(dir=folder, root=folder, slug="fixture", lane=None)
        rows = [ns(id=f"T-{n}", tier="S", status="planned", priority="normal",
                   meta={"plan_main_tip": "1" * 40, "scope": [f"{n}.py"]}) for n in [1, 2]]

        def stub(obj, name, **kw):
            return self.enterContext(mock.patch.object(obj, name, **kw))

        class PickReached(Exception):
            pass

        # Only the plan diff needs synthetic paths. During _cmd_run a cold lanes import
        # binds its process-returning Git helper to whichever core._git it sees.
        refresh = sserve._plan_refresh

        def moved(*args, **kw):
            with mock.patch.object(c, "_git", return_value="1.py\0" + "2.py\0"):
                return refresh(*args, **kw)

        stub(sserve, "_plan_refresh", side_effect=moved)
        popen = stub(subprocess, "Popen", side_effect=AssertionError("unexpected child"))
        submit = stub(ThreadPoolExecutor, "submit", side_effect=AssertionError("unexpected job"))
        self.addCleanup(popen.assert_not_called)
        self.addCleanup(submit.assert_not_called)
        self.recorded = stub(procs, "record")  # T-10429: the run notes the code it runs, with a git read that is no launch
        stub(scli, "resolve", return_value=project)
        stub(c, "read_meta", return_value={"serve": True})
        stub(c, "find_brief", return_value=rows[0])
        stub(c, "load_briefs", return_value=rows)
        stub(contract, "tracks_usd", return_value=False)
        stub(contract, "over", return_value=False)
        stub(sserve.problems, "bind")
        stub(sserve, "_trunk_tip", return_value="2" * 40)
        stub(sserve, "_queue_kept", return_value=[])
        stub(sserve, "_batch", return_value=[rows[0]])
        stub(sserve, "_mutate_waiting", side_effect=lambda p, tid, fn: fn(next(b for b in rows if b.id == tid)))
        stub(sserve, "_next_runnable", side_effect=[rows[0], PickReached])
        for key in ("_inhibit", "_sandbox_wanted", "_handoff_take", "_report_overload",
                    "_reexec_due", "_pin_sha", "_plan_urgent_slot", "_plan_stop_all", "_fill_scopes",
                    "_readmit_held", "beat", "_publish_run", "_notify"):
            stub(sserve, key, return_value=None)
        observations = [stub(obj, name) for obj, name in ((overrun, "tick"), (bus, "steering_tick"),
                        (sserve, "_orphan_tick"), (sserve, "_pilot_sweep_tick"), (sserve, "_fix_wait_tick"))]
        argv = ["run", "--parallel", "2", "--max", "2", "--fit"] + (["--task", "T-1"] if named else [])
        args = scli._parser_for(argv).parse_args(argv)
        with self.assertRaises(PickReached):
            sserve._cmd_run(args)
        self.recorded.assert_called_once_with("runner")
        self.assertEqual(args.parallel, 1 if named else 2)
        self.assertTrue(rows[0].meta.get("plan_refresh"))
        return rows[1].meta, [op.call_count for op in observations]

    def test_one_task_keeps_other_plans_and_does_not_launch_project_maintenance(self):
        # A flag in the caller's discarded environment must not affect the private fixture.
        with open(os.path.join(self.outside, "PANIC"), "w") as pause:
            pause.write("paused\n")
        peer, calls = self.exercise(True)
        self.assertNotEqual(c.foreman_home(), self.outside)
        self.assertEqual(c.state_dir(), os.path.join(c.foreman_home(), "state"))
        self.assertEqual(calls, [0, 0, 0, 0, 0])
        self.assertEqual(peer, {"plan_main_tip": "1" * 40, "scope": ["2.py"]})

    def test_a_later_worker_can_read_its_tip_after_a_cold_maintenance_pick(self):
        repo = git_repo(self.outside)
        tip = c._git(repo, "rev-parse", "HEAD").strip()
        self.assertTrue(tip)

        def check_tip():
            # After the exercise's child and Git stubs have been removed, a lazy import
            # during the pick must not have left the diff answer in the lane reader.
            from sampo import lanes
            self.assertEqual(lanes.return_tip(None, lane=repo), tip)

        self.addCleanup(check_tip)
        self.exercise(True)

    def test_a_fixture_account_pause_stops_the_run_before_the_first_pick(self):
        # T-14732: exercise the account guard with a synthetic state folder, never the user's.
        outside = self.enterContext(tempfile.TemporaryDirectory())
        with open(os.path.join(outside, "PANIC"), "w") as pause:
            pause.write("paused\n")
        err = io.StringIO()
        account = self.enterContext(mock.patch.object(c, "real_state_dirs", return_value=[outside]))
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stopped:
            self.exercise(True)
        self.assertEqual(stopped.exception.code, sserve.STOPPED_EXIT)
        self.assertIn(c.PAUSED, err.getvalue())
        account.assert_called()
        self.assertNotEqual(c.state_dir(), outside)

    def test_regular_pool_keeps_maintenance_and_refreshes_both_plans(self):
        peer, calls = self.exercise(False)
        self.assertTrue(all(calls))
        self.assertTrue(peer.get("plan_refresh"))
        self.assertNotIn("scope", peer)


class PilotSweepTick(unittest.TestCase):  # T-7311: the run's pass starts one detached pilot sweep, at most every 10 min
    def proj(self):
        import shutil
        from types import SimpleNamespace
        p = SimpleNamespace(dir=tempfile.mkdtemp(), root=tempfile.mkdtemp(), slug="tick")
        self.addCleanup(shutil.rmtree, p.dir, True)
        self.addCleanup(shutil.rmtree, p.root, True)
        return p

    def test_sweep_stale_streak_survives_interrupted_and_killed_attempts(self):
        from sampo import lanepilot, pilotsig, train
        p = self.proj()
        sweep = os.path.join(p.dir, lanepilot.SWEEP_DIR)
        with c.lock(sweep):
            for count in (1, 2):
                with self.assertRaises(lanepilot._SweepStalled), lanepilot._SweepClock(p).running():
                    raise lanepilot._SweepStalled
                self.assertEqual(lanepilot.sweep_empty_stalls(p), count)
            with self.assertRaises(KeyboardInterrupt), lanepilot._SweepClock(p).running() as watch:
                watch.started = 1
                watch.progress(True)
                self.assertEqual(lanepilot._SweepClock(p).empty_stalls, 2)
                raise KeyboardInterrupt
            self.assertEqual(lanepilot._sweep_status(p)["phase"], "interrupted")
            self.assertEqual(lanepilot.sweep_empty_stalls(p), 2)
            # A killed process leaves only the active checkpoint for the next owner.
            lanepilot._SweepClock(p).progress(False)
            with self.assertRaises(lanepilot._SweepStalled), lanepilot._SweepClock(p).running():
                raise lanepilot._SweepStalled
            self.assertEqual(lanepilot.sweep_empty_stalls(p), 3)
            with self.assertRaises(KeyboardInterrupt), lanepilot._SweepClock(p).running() as watch:
                watch.started = watch.finished = 1
                watch.progress(False)
                raise KeyboardInterrupt
        with mock.patch.object(pilotsig, "_off", return_value=False), mock.patch.object(train.subprocess, "Popen") as popen:
            self.assertFalse(train._start_pilot_sweep(p))
            popen.assert_not_called()
        with c.lock(sweep), lanepilot._SweepClock(p).running():
            self.assertEqual(lanepilot.sweep_empty_stalls(p), 3)
        self.assertEqual(lanepilot.sweep_empty_stalls(p), 0)

    def test_sweep_stale_three_empty_timeouts_hold_automatic_starts_until_a_manual_pass(self):
        from sampo import lanepilot, pilotsig, train
        p = self.proj()
        sweep = os.path.join(p.dir, lanepilot.SWEEP_DIR)
        err = io.StringIO()
        with (mock.patch.object(pilotsig, "_off", return_value=False),
              mock.patch.object(train.subprocess, "Popen") as popen,
              mock.patch.object(c, "reap_later"), contextlib.redirect_stderr(err),
              mock.patch.object(lanepilot, "_awaiting", return_value=[("T-1", "tip")]) as scan):
            for count in (1, 2, 3):
                with self.assertRaises(lanepilot._SweepStalled), c.lock(sweep), lanepilot._SweepClock(p).running():
                    raise lanepilot._SweepStalled
                self.assertEqual(lanepilot._sweep_status(p)["empty_stalls"], count)
                self.assertEqual(train._start_pilot_sweep(p), count < 3)
            self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=1000.0))
            scan.assert_not_called()
            self.assertIn("3", err.getvalue())
            self.assertEqual(popen.call_count, 2)
            with c.lock(sweep), lanepilot._SweepClock(p).running():
                pass
            self.assertTrue(sserve._pilot_sweep_tick(p, p.root, now=1700.0))
            self.assertEqual(popen.call_count, 3)

    def test_hold_warns_once_per_stalled_pass_and_project_without_restarting(self):
        from sampo import lanepilot, blocked, train
        first, second = self.proj(), self.proj()
        err = io.StringIO()
        status = dict(phase="stalled", empty_stalls=3, at=500)
        with (mock.patch.object(lanepilot, "_sweep_status", return_value=status),
              mock.patch.object(lanepilot, "_awaiting") as scan,
              mock.patch.object(blocked, "release_waits") as release,
              mock.patch.object(train, "_start_pilot_sweep") as start,
              contextlib.redirect_stderr(err)):
            for p, now in ((first, 1000), (second, 1000), (first, 2000)):
                self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=now))
            self.assertEqual(err.getvalue().count("held after 3 stalls"), 2)
            status["at"] = 2500
            self.assertFalse(sserve._pilot_sweep_tick(first, first.root, now=3000))
            self.assertEqual(err.getvalue().count("held after 3 stalls"), 3)
            status["at"] = []  # malformed timestamp cannot prevent the hold or its diagnostic
            self.assertFalse(sserve._pilot_sweep_tick(first, first.root, now=4000))
            self.assertEqual(err.getvalue().count("held after 3 stalls"), 4)
            self.assertEqual(release.call_count, 5)
            scan.assert_not_called()
            start.assert_not_called()

    def test_sweep_stale_owner_times_out_then_a_due_tick_replaces_it(self):
        from sampo import lanepilot, train
        p = self.proj()
        err = io.StringIO()
        sweep = os.path.join(p.dir, lanepilot.SWEEP_DIR)
        now = time.time()
        with (mock.patch.object(lanepilot, "_awaiting", return_value=[("T-1", "tip")]) as scan,
              mock.patch.object(train, "_start_pilot_sweep", return_value=True) as start,
              contextlib.redirect_stderr(err)):
            with (self.assertRaises(lanepilot._SweepStalled), c.lock(sweep),
                  mock.patch.object(lanepilot, "SWEEP_IDLE_S", 0.5), lanepilot._SweepClock(p).running()):
                self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=now + 2))
                scan.assert_not_called()
                start.assert_not_called()
                self.assertTrue(c.lock_held(os.path.join(sweep, ".lock")))
                self.assertIn("overdue", err.getvalue())
                time.sleep(2)
            self.assertFalse(c.lock_held(os.path.join(sweep, ".lock")))
            self.assertTrue(sserve._pilot_sweep_tick(p, p.root, now=now + 2 + sserve.PILOT_SWEEP_EVERY_S))
            scan.assert_called_once()
            start.assert_called_once_with(p)

    def test_sweep_stale_warning_once_per_heartbeat_per_project(self):
        from sampo import lanepilot
        first, second = self.proj(), self.proj()
        err = io.StringIO()
        with contextlib.ExitStack() as stack, contextlib.redirect_stderr(err):
            for project in first, second:
                stack.enter_context(c.lock(os.path.join(project.dir, lanepilot.SWEEP_DIR)))
            at = time.time() + 1
            for index, project in enumerate((first, first, second, first)):
                marker = os.path.join(project.dir, lanepilot.SWEEP_DIR, lanepilot.SWEEP_PROGRESS)
                heartbeat = at + (1 if index == 3 else 0)
                c.write_atomic(marker, json.dumps(dict(phase="active", at=heartbeat, budget=10)))
                now = at + 20 + index * sserve.PILOT_SWEEP_EVERY_S
                self.assertFalse(sserve._pilot_sweep_tick(project, project.root, now=now))
                self.assertEqual(err.getvalue().count("sweep overdue"), (1, 1, 2, 3)[index])

    def test_sweep_stale_status_never_releases_a_new_holder_or_starts_a_duplicate(self):
        from sampo import lanepilot, train
        p = self.proj()
        sweep = os.path.join(p.dir, lanepilot.SWEEP_DIR)
        marker = os.path.join(sweep, lanepilot.SWEEP_PROGRESS)
        err = io.StringIO()
        with (c.lock(sweep), contextlib.redirect_stderr(err),
              mock.patch.object(lanepilot, "_awaiting", return_value=[("T-1", "tip")]) as scan,
              mock.patch.object(train, "_start_pilot_sweep", return_value=True) as start):
            now = time.time()
            for row in ('{"phase":"active","at":1,"budget":2}', '{}', '[]', '{', '1' * 5000):
                c.write_atomic(marker, row)
                self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=now))
                now += sserve.PILOT_SWEEP_EVERY_S
            os.unlink(marker)
            os.mkfifo(marker)
            self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=now))
            self.assertTrue(c.lock_held(os.path.join(sweep, ".lock")))
            self.assertFalse(err.getvalue())
            scan.assert_not_called()
            start.assert_not_called()

    def test_PilotSweepTick_a_second_tick_inside_ten_minutes_starts_nothing_and_one_after_does(self):
        from sampo import lanepilot, train
        p = self.proj()
        with mock.patch.object(lanepilot, "_awaiting", lambda p, main: [("T-1", "t0")]), \
                mock.patch.object(train, "_start_pilot_sweep", return_value=True) as start:
            sserve._pilot_sweep_tick(p, p.root, now=1000.0)
            sserve._pilot_sweep_tick(p, p.root, now=1300.0)  # 5 min on: the stamp holds it
            self.assertEqual(start.call_count, 1, "one sweep, not one per pass")
            sserve._pilot_sweep_tick(p, p.root, now=1700.0)  # 11.7 min on: due again
            self.assertEqual(start.call_count, 2)

    def test_PilotSweepTick_a_stamp_that_cannot_be_written_is_kept_in_memory(self):  # T-9729: else every pool tick read all lanes
        from sampo import lanepilot, train
        p = self.proj()
        self.addCleanup(sserve._UNSAVED_SWEEPS.clear)
        with mock.patch.object(lanepilot, "_awaiting", return_value=[("T-1", "t0")]) as scan, \
                mock.patch.object(train, "_start_pilot_sweep", return_value=True), \
                mock.patch.object(c, "write_atomic", side_effect=OSError("read-only")):
            sserve._pilot_sweep_tick(p, p.root, now=1000.0)
            first = scan.call_count
            sserve._pilot_sweep_tick(p, p.root, now=1010.0)
            self.assertEqual((first, scan.call_count), (1, 1), "ten seconds on, the lanes are not read again")
            sserve._pilot_sweep_tick(p, p.root, now=1001.0 + sserve.PILOT_SWEEP_EVERY_S)
            self.assertEqual(scan.call_count, 2, "due again after the interval")

    def test_PilotSweepTick_a_stamp_from_the_future_does_not_hold_the_sweep_back(self):  # T-8408: a stepped-back clock
        from sampo import lanepilot, train
        p = self.proj()
        with open(os.path.join(p.dir, "pilot-sweep.tick"), "w") as f:
            f.write("999999\n")  # a stamp far ahead of `now`: it must not skip every pass until real time catches up
        with mock.patch.object(lanepilot, "_awaiting", lambda p, main: [("T-1", "t0")]), \
                mock.patch.object(train, "_start_pilot_sweep", return_value=True) as start:
            self.assertTrue(sserve._pilot_sweep_tick(p, p.root, now=1000.0))
        start.assert_called_once()

    def test_a_failed_stamp_limits_sweep_scans_to_one_per_interval_per_project(self):
        from sampo import lanepilot, train
        p, other = self.proj(), self.proj()
        stamp = os.path.join(p.dir, "pilot-sweep.tick")
        os.mkdir(stamp)  # The runner can neither read nor replace the stamp.
        with mock.patch.object(lanepilot, "_awaiting", return_value=[("T-1", "t0")]) as scan, \
                mock.patch.object(train, "_start_pilot_sweep", return_value=True) as start:
            self.assertTrue(sserve._pilot_sweep_tick(p, p.root, now=1000.75))
            self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=1001.75))
            self.assertTrue(sserve._pilot_sweep_tick(other, other.root, now=1001.75))
            os.rmdir(stamp)
            self.assertTrue(sserve._pilot_sweep_tick(p, p.root, now=1600.75))
            self.assertTrue(os.path.isfile(stamp), "the persistent clock returns once writable")
            self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=1600.85))
        self.assertEqual((scan.call_count, start.call_count), (3, 3))

    def test_PilotSweepTick_no_lane_awaiting_review_starts_nothing(self):
        from sampo import lanepilot, train
        p = self.proj()
        with mock.patch.object(lanepilot, "_awaiting", lambda p, main: []), \
                mock.patch.object(train, "_start_pilot_sweep", return_value=True) as start:
            self.assertFalse(sserve._pilot_sweep_tick(p, p.root, now=1000.0))
        start.assert_not_called()


class InhibitExecPath(unittest.TestCase):  # T-7858: _inhibit drops this process's journal records, then execs under inhibit
    def test_inhibit_exec_path_forgets_the_journal_before_the_exec_under_systemd_inhibit(self):
        from sampo import recover
        order = []

        def execvpe(prog, argv, env):
            order.append(("exec", prog, argv, env))
            raise KeyboardInterrupt("the exec")

        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_INHIBITED"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(sserve.shutil, "which", lambda n: "/usr/bin/" + n), \
                mock.patch.object(sserve.subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=0)), \
                mock.patch.object(recover, "forget", lambda: order.append(("forget",))), \
                mock.patch.object(sserve.os, "execvpe", execvpe), \
                mock.patch.object(sys, "argv", ["fm", "run", "--parallel", "6"]), \
                self.assertRaises(KeyboardInterrupt):
            sserve._inhibit()
        self.assertEqual([o[0] for o in order], ["forget", "exec"], "the records go before the process is replaced")
        _, prog, argv, run_env = order[1]
        self.assertEqual(prog, "systemd-inhibit")
        self.assertIn("--what=sleep:idle", argv)
        self.assertEqual(argv[-3:], ["run", "--parallel", "6"], "the options re-run as typed")
        self.assertEqual(run_env.get("FOREMAN_INHIBITED"), "1", "the env guard stops a second re-exec")


class ScopedGapRetry(InProcessPoolCase):  # T-9691: a scoped planned head held by a lane gap waits PLAN_RETRY, never the whole run
    def task(self, title, approach=True, tier="M", scope="x.py"):
        from helpers import valid_m_plan
        interpretation, plan = valid_m_plan()
        args = ["task", "new", title, "--type", "FEATURE", "--tier", tier, "--interpretation", interpretation,
                "--ac", "works :: true", "--step", f"fix it in {scope}", "--scope", scope, "--json"]
        if approach:
            args += ["--approach", plan]
        return json.loads(self.fm(*args).stdout)["id"]

    def test_a_scoped_head_held_by_a_lane_gap_names_its_gap_and_is_planned_again_after_PLAN_RETRY(self):
        gappy = self.task("Scoped gap", approach=False)  # scoped, with an Approach gap the fill pass may write
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        out = self.fm("run", check=False, env=self.env(FOREMAN_PLAN_RETRY="1")).stdout  # PLAN_RETRY 1 s: the wait is short
        bare = [re.sub(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ ", "", l) for l in out.splitlines()]  # T-10412: each line is stamped
        lines = [l for l in bare if l.startswith(f"{gappy}: no lane can take it")]
        # held, then planned again after PLAN_RETRY (the run ends after that). T-12934: at least two, not exactly two: under
        # load a pool pass can say the hold once more before the 1 s retry is due (4 at load 37 on 2026-12-14)
        self.assertGreaterEqual(len(lines), 2, out)
        self.assertIn("Approach", lines[0], "the pool line names the gap the lane start refuses, not a default")
        self.assertNotIn("needs S/M", lines[0])
        self.assertIn("planned again in", lines[0], "held as a gap that is tried again, not skipped for the whole run")
        self.assertIn(f"fm run: {gappy} planned again in", out, "with nothing else live, the run waits for the retry")

    def test_timed_replan_owns_its_scoped_head_while_workers_can_still_scope_another_task(self):
        # T-12955: a scoped plan with no criteria is eligible for both a fill and a full planning worker.
        managed = self.task("Scoped but missing checks")
        other = super().task("No scope yet")
        p = c.find_project(self.repo)
        b = c.find_brief(p, managed)
        b.set_section("Acceptance criteria", "")
        c.save_brief(p, b)
        self.assertIn(managed, dict(sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 2)))
        fills = []
        clock = mock.Mock(wraps=time)
        clock.monotonic.return_value = 1000.0

        def fill(project, heads, ask=None):
            fills.extend((b.id, clock.monotonic()) for b in heads)
            return {b.id: "plan gap" for b in heads}

        def advance(seconds):
            clock.monotonic.return_value += seconds
            return True

        args = types.SimpleNamespace(timeout=1, _handoff=None)
        with mock.patch.object(sserve, "time", clock), mock.patch.object(sserve, "PLAN_RETRY", 60), \
                mock.patch.object(sserve, "_sleep_until_replan", side_effect=advance) as wait, \
                mock.patch.object(sserve, "plan_heads", side_effect=fill), \
                mock.patch.object(sserve, "_plan_worker", return_value="missing scope") as worker, \
                mock.patch.object(sserve, "_PLAN_YIELD", []), mock.patch.object(sserve, "_PLAN_HALT", {}):
            sserve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 1, 2)
        wait.assert_called_once_with(60)
        self.assertEqual([t for tid, t in fills if tid == managed], [1000, 1060])
        booked = [(call.args[1], call.args[2]) for call in worker.call_args_list]
        self.assertEqual(booked, [(other, model) for model in sserve.PLAN_WORKER_MODELS])
        self.assertFalse(c.find_brief(p, managed).acceptance())

    def test_a_worker_still_planning_when_the_retry_is_due_keeps_exclusive_use_of_its_task(self):
        # T-14062: an unscoped head may get a free planning worker. One wake crosses its retry
        # deadline while that worker is still running, and a second wake collects the failure.
        import concurrent.futures
        tid = super().task("Retry after a slow plan")
        p = c.find_project(self.repo)
        clock = mock.Mock(wraps=time)
        clock.monotonic.return_value = 1000.0
        worker = concurrent.futures.Future()
        events = []

        def fill(prompt, system, *, project, tasks):
            events.extend(("fill", task) for task in tasks)
            return "{}"

        def start(project, pool, planners, task, model):
            self.assertFalse(worker.done(), "the worker failure should trigger backoff")
            events.append(("start", task))
            planners[worker] = (task, model)
            return True

        def wake(futures, **kwargs):
            self.assertEqual(futures, [worker])
            if clock.monotonic() == 1000:
                clock.monotonic.return_value += 60
                return set(), {worker}
            events.append(("end", tid))
            worker.set_exception(RuntimeError("failed to plan"))
            return {worker}, set()

        args = types.SimpleNamespace(timeout=1, _handoff=None)
        with mock.patch.object(sserve, "time", clock), mock.patch.object(sserve, "PLAN_RETRY", 60), \
                mock.patch.object(concurrent.futures, "wait", side_effect=wake), \
                mock.patch.object(sserve, "_haiku_plan", side_effect=fill), \
                mock.patch.object(sserve, "_plan_start", side_effect=start), \
                mock.patch.object(sserve, "_PLAN_YIELD", []), mock.patch.object(sserve, "_PLAN_HALT", {}):
            sserve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 2, 2)
        self.assertEqual(events, [(action, tid) for action in ("fill", "start", "end")])
        self.assertEqual(sserve._fill_failures(c.find_brief(p, tid)), 2)
        self.assertTrue(sserve._plan_failed_recently(p, tid))

    def test_run_pool_stores_no_name_it_calls_so_no_shadow_breaks_its_wait(self):
        # T-12563: `wait = _replan_wait(...)` made concurrent.futures.wait a tuple, and the next pass's wait(...) raised
        # TypeError, ending the run while idle: no name _run_pool assigns may be one it calls
        import ast
        with open(sserve.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        pool = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_run_pool")
        called = {n.func.id for n in ast.walk(pool) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        stored = {n.id for n in ast.walk(pool) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        self.assertEqual(sorted(called & stored), [], "a name _run_pool both assigns and calls is shadowed after the assign")

    def test_only_the_first_deadline_spends_a_wait(self):
        gaps = {"T-1": 10.0, "T-2": 20.0, "T-3": 10.0}
        with mock.patch.object(sserve, "PLAN_RETRY", 90):
            self.assertEqual(sserve._replan_wait(gaps, set(gaps), set(), 25), (75, {"T-1", "T-3"}))
            self.assertEqual(sserve._replan_wait(gaps, set(gaps), {"T-1", "T-3"}, 101), (9, {"T-2"}))
            self.assertEqual(sserve._replan_wait(gaps, set(gaps), set(), 115), (0, set(gaps)))

    def test_the_queue_can_be_rechecked_during_a_long_planning_wait(self):
        with mock.patch.object(sserve.time, "sleep") as sleep, mock.patch.object(sserve, "CODE_CHECK_S", 30):
            self.assertFalse(sserve._sleep_until_replan(1800))
            sleep.assert_called_once_with(30)
            self.assertTrue(sserve._sleep_until_replan(5))
            self.assertEqual(sleep.call_args, mock.call(5))

    def test_replan_wait_is_the_scoped_held_heads_retry_once_per_run(self):
        self.assertIsNone(sserve._replan_wait({"T-1": 100.0}, set(), set(), 101.0), "no scoped head held: the run ends")
        self.assertIsNone(sserve._replan_wait({"T-1": 100.0}, {"T-1"}, {"T-1"}, 101.0), "already waited for once")
        secs, held = sserve._replan_wait({"T-1": 100.0, "T-2": 100.0}, {"T-1"}, set(), 101.0)
        self.assertEqual(held, {"T-1"}, "T-2 was not held by a lane gap: no wait for it")
        self.assertEqual(secs, 100.0 + sserve.PLAN_RETRY - 101.0)
        self.assertEqual(sserve._replan_wait({"T-1": 100.0}, {"T-1"}, set(), 100.0 + sserve.PLAN_RETRY + 5)[0], 0.0,
                         "a due head is not waited for")

    def test_replan_due_a_scoped_head_held_by_a_lane_gap_waits_PLAN_RETRY_and_is_due_after_it(self):
        from types import SimpleNamespace as NS
        every = [NS(id="T-1", meta={"scope": ["x.py"]}), NS(id="T-2", meta={"scope": ["y.py"]})]
        gapped = {"T-1": 100.0, "T-2": 100.0}
        self.assertEqual(sserve._replan_due(gapped, every, 101.0, {"T-1"}), {"T-2"},
                         "T-2 was scoped after its gap (T-7148): due at once; T-1 was scoped at its gap: it waits")
        self.assertEqual(sserve._replan_due(gapped, every, 100.0 + sserve.PLAN_RETRY - 1, {"T-1"}), {"T-2"})
        self.assertEqual(sserve._replan_due(gapped, every, 100.0 + sserve.PLAN_RETRY, {"T-1"}), {"T-1", "T-2"})

    def test_replan_due_a_task_scoped_after_its_gap_is_still_due_at_once(self):  # T-7148's shortcut, kept
        from types import SimpleNamespace as NS
        every = [NS(id="T-3", meta={"scope": ["z.py"]})]
        self.assertEqual(sserve._replan_due({"T-3": 100.0}, every, 101.0), {"T-3"})
        self.assertEqual(sserve._replan_due({"T-3": 100.0}, every, 101.0, set()), {"T-3"})

    def test_skip_reason_names_the_lane_gap_when_the_planning_pass_left_no_gap(self):
        # T-9691: a cold rival read the planning pass left is the gap, not the default 'needs S/M' line
        held = ["a cold rival read: the lane start reads the task's lines in the background"]
        self.assertIn("cold rival read", sserve._skip_reason("", held))
        self.assertEqual(sserve._skip_reason("T-1: plan gap: Approach", held), "T-1: plan gap: Approach",
                         "a gap the pass names stands as it is")
        self.assertIn("needs S/M", sserve._skip_reason("", []), "no lane gap: the default line")
        self.assertIn("(and 1 more)", sserve._skip_reason("", held + ["an approval: the user's yes"]),
                      "every held gap is counted, not only the first")

    def test_the_backlog_pass_holds_a_scoped_member_a_lane_gap_holds_for_PLAN_RETRY_not_the_next_wake(self):
        # T-9691 review (HIGH): a scoped member the backlog's fill cannot write was due at once through _replan_due
        fillable = self.task("Scoped backlog", approach=False)
        p = c.find_project(self.repo)
        every = c.load_briefs(p)
        gapped, scoped, planned, skip = {}, set(), set(), set()
        sserve._plan_backlog(p, every, set(), planned, skip, gapped, "planned again", ask=lambda pr: "{}",
                             scoped_at_gap=scoped)
        self.assertEqual(set(gapped), {fillable}, "the member the pass could not write is gapped")
        self.assertEqual(scoped, {fillable}, "and it had a scope before its gap: no shortcut")
        t0 = gapped[fillable]
        self.assertEqual(sserve._replan_due(gapped, every, t0 + 1, scoped), set(), "not replanned on the next wake")
        self.assertEqual(sserve._replan_due(gapped, every, t0 + sserve.PLAN_RETRY, scoped), {fillable})

    def test_plan_group_admits_a_scoped_task_a_fill_holds_or_only_a_cold_read_holds_and_refuses_an_approval(self):
        from unittest import mock
        fillable = self.task("Scoped fillable", approach=False)  # its Approach gap is one the fill pass writes
        cold = self.task("Scoped cold read")  # its only gap is the cold rival read (mocked below)
        approval = self.task("Scoped approval", tier="L")  # an L plan's approval: the user's, never a fill's
        free = self.task("Scoped free")  # scoped, nothing held
        real = sserve._lane_gaps

        def gaps(p, b, autonomy):
            if b.id == cold:
                return ["a cold rival read: the lane start reads the task's lines in the background"]
            return real(p, b, autonomy)
        p = c.find_project(self.repo)
        every = c.load_briefs(p)
        with mock.patch.object(sserve, "_lane_gaps", side_effect=gaps):
            group = {b.id for b in sserve._plan_group(p, None, every, set(), 16)}
        self.assertIn(fillable, group, "a scoped task whose gap a fill holds joins the planning call")
        self.assertIn(cold, group, "a scoped task whose only gap is the cold rival read joins it too")
        self.assertNotIn(approval, group, "an approval gap is refused: a model never settles it")
        self.assertNotIn(free, group, "a scoped task with no gap is not planned again")


class OneWorkerPerLane(LaneResume):  # T-9797: two open tasks kept in one lane path never get a worker there at once
    """T-5379, T-7852 and T-7914 were kept in one worktree (run_kept on each) and resumed there together on 2026-12-01: the
    pool deduped the resumes by task id, so three sessions raced on one index, its commits and the pilot's fix rounds."""

    def shared(self, n=3):
        """n open tasks that a run kept in one lane with work: the first owns the lane, the others name it as theirs."""
        first, path = self.lane("one")
        tids = [first] + [self.task(f"joined {i}") for i in range(n - 1)]
        p = c.find_project(self.repo)
        for tid in tids:
            b = c.find_brief(p, tid)
            b.meta.update(run_kept=path, lane=path)
            c.save_brief(p, b)
        return tids, path

    def test_lead_claim_holds_other_members_on_the_same_path(self):
        (a, other), path = self.shared(2)
        p = c.find_project(self.repo)
        claim = json.loads(self.fm("lane", "claim", a, "--json").stdout)["claim"]
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        sserve._stamp_kept_returns(p, {a})
        self.assertNotIn("builder_returned", c.find_brief(p, other).meta)
        self.assertEqual(sserve._claim_lane(p, other, path, retained=True)[1], "held")
        self.assertNotEqual(self.fm("lane", "claim", other, check=False).returncode, 0)
        self.fm("lane", "unclaim", a, claim)
        self.assertEqual({x.id for x, _ in sserve._kept_lanes(p, set())}, {a, other})

    def test_OneWorkerPerLane_three_tasks_kept_in_one_lane_run_one_at_a_time_and_each_once(self):
        tids, path = self.shared()
        p = c.find_project(self.repo)
        self.assertEqual([lane for _, lane in sserve._kept_lanes(p, set())], [path] * 3, "the premise: three resumes, one lane")
        log = os.path.join(self.tmp, "sessions.log")
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {log}\nsleep 1\n'
                            f'{self.finisher}echo "end $t" >> {log}\n')
        self.fm("serve", env=self.env())
        out = self.run_fm("--parallel", "3", check=False).stdout
        running, overlaps, starts = {}, [], {}
        for line in (read_text(log).splitlines() if os.path.exists(log) else []):
            kind, tid, rest = (line.split(None, 2) + [""])[:3]
            if kind == "start":
                if any(p_ == rest for p_ in running.values()):
                    overlaps.append((tid, rest))
                running[tid] = rest
                starts[tid] = starts.get(tid, 0) + 1
            elif kind == "end":
                running.pop(tid, None)
        self.assertEqual(overlaps, [], f"two workers in one lane at once\n{out}\n{read_text(log) if os.path.exists(log) else ''}")
        self.assertEqual({t: starts.get(t, 0) for t in tids}, {t: 1 for t in tids}, out)

    def test_OneWorkerPerLane_a_path_a_live_worker_holds_is_held_and_a_free_one_is_not(self):
        from sampo import pilotsig
        tids, path = self.shared(2)
        p = c.find_project(self.repo)
        free = os.path.join(self.tmp, "elsewhere")
        self.assertIn(path, sserve._held_paths(p, {path}), "the live worker's own lane is held")
        self.assertNotIn(free, sserve._held_paths(p, {path}), "a path no live worker holds is free")
        with mock.patch.object(pilotsig, "held", return_value=True):
            self.assertIn(path, sserve._held_paths(p, set()), "a pilot round on a brief that keeps the lane holds it too")
        with mock.patch.object(pilotsig, "held", return_value=False):
            self.assertNotIn(path, sserve._held_paths(p, set()), "no pilot round, no hold")


class HeldStartWaits(ReexecCase):  # T-9797 AC2: a fresh start whose lane a pilot round holds waits, and never spawns a second session
    def test_a_fresh_start_waits_while_a_pilot_round_holds_its_lane_then_starts(self):
        import threading
        from unittest import mock
        from sampo import pilotsig, serve
        self.task("one", "work-T-0001.txt")
        held, asked, removed, go = [True], threading.Event(), threading.Event(), threading.Event()
        real_fm = serve._fm

        def hold(b):  # the pool's question about the lane; `asked` says the pool has put it
            asked.set()
            return held[0]

        def fm(cwd, *a, **kw):
            """The first `lane rm` is the refusal's: the pool stops right after it until the test has looked. Without
            the stop the pool (it retries at once) makes the lane again before the check, or has not made it yet."""
            r = real_fm(cwd, *a, **kw)
            if a[:2] == ("lane", "rm") and not removed.is_set():
                removed.set()
                go.wait(120)
            return r
        # no wall-clock wait: a refused pass retries at once (LOAD_RETRY_S), and a hold may last any number of
        # passes (LOAD_TRIES), because this test lets go of the hold itself
        for patch in (mock.patch.object(pilotsig, "held", side_effect=hold), mock.patch.object(serve, "_fm", fm),
                      mock.patch.object(serve, "LOAD_RETRY_S", 0), mock.patch.object(serve, "LOAD_TRIES", 10 ** 6)):
            patch.start()
            self.addCleanup(patch.stop)
        result = []
        worker = threading.Thread(target=lambda: result.append(self.pool(self.merging(secs=0), n=1, left=1)), daemon=True)
        worker.start()
        self.assertTrue(asked.wait(120), "the pool never asked whether the lane is held")  # an event, not a sleep
        self.assertTrue(removed.wait(120), "the pool never removed the lane its refused start made")
        self.addCleanup(go.set)
        self.assertEqual([ln for ln in self.events() if ln.startswith("start ")], [],
                         "a lane a pilot round holds gets no session")
        from sampo import core as c  # T-10254: a refused start leaves no lane on the task: core.held_elsewhere would hide it
        held_b = [b for b in c.load_briefs(c.find_project(self.repo)) if b.id == "T-0001"][0]
        self.assertFalse(held_b.meta.get("lane"), "the refused start's lane is removed, so the pool still sees the task")
        held[0] = False  # the round ends: the task's start goes ahead
        go.set()
        worker.join(120)  # the pool returns once its one task is finished and merged (left=1)
        self.assertEqual(len([ln for ln in self.events() if ln.startswith("start ")]), 1,
                         "once the hold is gone the task starts exactly once")


class MaxCapRaise(ReexecCase):  # T-9715: a pool held to zero by --max says so once; a live run's --max is raised, never shrunk
    def live_runner(self, finished, live, cap):
        """A stand-in live runner: a process that holds the project's run lock and writes its run state the way a pool
        does (its own pid, its cap and its counts). Returns the process."""
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        code = ("import fcntl, sys, time\n"
                "f = open(sys.argv[1], 'w')\nfcntl.flock(f, fcntl.LOCK_EX)\nprint('ready', flush=True)\ntime.sleep(120)\n")
        proc = subprocess.Popen([sys.executable, "-c", code, os.path.join(p.dir, "run.lock")], stdout=subprocess.PIPE,
                                text=True)
        self.addCleanup(self._reap_runner, proc)
        self.assertEqual(proc.stdout.readline().strip(), "ready")
        with open(os.path.join(p.dir, serve.RUN_STATE), "w") as f:
            json.dump({"pid": proc.pid, "cap": cap, "finished": finished, "live": live}, f)
        return proc

    def _reap_runner(self, proc):
        with proc.stdout:
            proc.kill()
            proc.wait(timeout=5)
        self.assertIsNotNone(proc.returncode)
        self.assertTrue(proc.stdout.closed)

    def test_cap_estimate_excludes_partial_plans_and_held_work_without_sorting(self):
        for i in range(7):
            self.task(f"job {i}", f"file{i}.txt")
        p = c.find_project(self.repo)
        ready, missing, empty, other, waits, skipped, active = every = c.load_briefs(p)
        missing.set_section("Acceptance criteria", "")
        empty.set_section("Steps", "")
        other.meta["lane"] = "/elsewhere"
        waits.meta["depends_on"] = [other.id]
        with mock.patch.object(c, "load_briefs", return_value=every), \
                mock.patch.object(c, "order_queue", wraps=c.order_queue) as sort:
            count = sserve._runnable_waiting(p, {skipped.id}, [active])
        self.assertEqual(count, 1)
        sort.assert_not_called()

    def test_a_pool_held_to_zero_by_max_names_it_once(self):
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        with mock.patch.object(sserve, "_runnable_waiting", wraps=sserve._runnable_waiting) as counted:
            finished, out = self.pool(self.merging(secs=0), n=2, left=1)
        self.assertEqual(counted.call_count, 1, "no repeated queue scans at the same cap")
        self.assertEqual(finished, 1)
        line = [x for x in out.splitlines() if "--max 1 reached" in x]
        self.assertEqual(len(line), 1, out)
        self.assertIn("2 runnable wait", line[0])
        self.assertIn("fm run --max", line[0], "the line says how to raise it")

    def test_a_raise_below_the_live_count_names_the_minimum(self):  # T-13935: the refusal says the minimum --max and the count
        from sampo import core as c
        self.live_runner(finished=2, live=1, cap=10)
        with self.assertRaises(scli.UsageError) as e:
            sserve._raise_live_cap(c.find_project(self.repo), 2)
        self.assertIn("finished 2 + running 1 = 3", str(e.exception))
        self.assertIn("--max 3 or more raises it", str(e.exception))

    def test_plain_lines_say_each_start_merge_and_exit_once(self):  # T-13935: --plain prints a line per change, no more
        def snap(tasks):
            return (1, 0, 0, 3, 0, set(tasks), frozenset())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            merging = sserve._plain_lines(None, snap({"T-1", "T-2"}), set(), set())
            merging = sserve._plain_lines(snap({"T-1", "T-2"}), snap({"T-1", "T-2"}), merging, {"T-1"})
            sserve._plain_lines(snap({"T-1", "T-2"}), snap({"T-2"}), merging, set())
        self.assertEqual(out.getvalue().splitlines(), ["fm run: T-1 started", "fm run: T-2 started", "fm run: T-1 merging",
                                                       "fm run: T-1 left the run"])

    def test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick(self):
        from sampo import core as c
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        merge = self.merging(secs=0)

        def raise_then_merge(p_, tid, path, timing=None):  # the first merge lands the raise: --max 1 becomes --max 3
            c.update_meta(p_, run_cap={"pid": os.getpid(), "start": c.proc_ticks(os.getpid()), "max": 3})
            return merge(p_, tid, path, timing)

        finished, out = self.pool(raise_then_merge, n=2, left=1)
        self.assertEqual(finished, 3, "the live pool took the raised cap at its next tick and started the rest")

    def test_the_cap_a_run_holds_is_its_own_or_a_raise_for_its_own_pid(self):
        import contextlib
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        self.assertEqual(serve._run_cap(p, 2), 2)
        c.update_meta(p, run_cap={"pid": os.getpid(), "start": c.proc_ticks(os.getpid()), "max": 4})
        self.assertEqual(serve._run_cap(p, 2), 4, "a raise for this pid is the cap; a re-exec keeps the same pid")
        self.assertEqual(serve._run_cap(p, 6), 6, "a raise never lowers a run's own --max")
        c.update_meta(p, run_cap={"pid": os.getpid() + 1, "start": c.proc_ticks(os.getpid()), "max": 9})
        self.assertEqual(serve._run_cap(p, 2), 2, "a raise for another run's pid is not this run's cap")
        c.update_meta(p, run_cap={"pid": os.getpid(), "start": c.proc_ticks(os.getpid()) + 1, "max": 9})
        self.assertEqual(serve._run_cap(p, 2), 2, "a stale raise whose pid was reused (another start time) is not this run's cap")

    def test_fm_run_max_raises_a_live_runs_cap_and_exits_zero(self):
        from sampo import core as c
        from sampo import serve
        proc = self.live_runner(finished=1, live=1, cap=2)
        r = self.fm("run", "--max", "4", check=False, env=self.env())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("from 2 to 4", r.stdout + r.stderr)
        p = c.find_project(self.repo)
        self.assertEqual(c.read_meta(p).get("run_cap"), {"pid": proc.pid, "start": c.proc_ticks(proc.pid), "max": 4})
        self.assertEqual(serve._run_cap(p, 2), 2, "this test process is not the live run: its cap is its own")

    def test_a_cap_below_the_live_finished_plus_live_is_refused_with_the_numbers(self):
        from sampo import core as c
        self.live_runner(finished=3, live=2, cap=5)
        r = self.fm("run", "--max", "4", check=False, env=self.env())
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("finished 3", r.stdout + r.stderr)
        self.assertIn("running 2", r.stdout + r.stderr)
        self.assertNotIn("run_cap", c.read_meta(c.find_project(self.repo)), "a refused raise writes nothing")

    def test_a_run_without_an_explicit_max_keeps_the_refusal_it_had(self):
        self.live_runner(finished=1, live=1, cap=2)
        r = self.fm("run", check=False, env=self.env())
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("another fm run is already working", r.stdout + r.stderr)


class PlanRetrySpan(unittest.TestCase):  # T-10009: FOREMAN_PLAN_RETRY parses or defaults; the pool line reads in s under a minute
    def test_a_positive_whole_number_is_the_retry_in_seconds(self):
        self.assertEqual(sserve._plan_retry_s("1"), 1)
        self.assertEqual(sserve._plan_retry_s(" 90 "), 90)

    def test_a_value_that_is_not_a_positive_whole_number_keeps_the_default(self):
        for raw in (None, "", "abc", "1.5", "30m", "0", "-5"):
            self.assertEqual(sserve._plan_retry_s(raw), 1800, raw)

    def test_a_huge_value_is_clamped_to_a_day_so_no_wait_outlasts_it(self):
        # T-10009 review (adversary): an operator value of 10**9 made the pool's sleep block for decades
        self.assertEqual(sserve._plan_retry_s("999999999999"), sserve.PLAN_RETRY_MAX)
        self.assertEqual(sserve._plan_retry_s("86400"), 86400)
        self.assertEqual(sserve._plan_retry_s("86401"), sserve.PLAN_RETRY_MAX)
        self.assertEqual(sserve.PLAN_RETRY_MAX, 86400)

    def test_the_span_reads_in_seconds_under_a_minute_and_minutes_above(self):
        self.assertEqual(sserve._retry_span(1), "1 s")
        self.assertEqual(sserve._retry_span(59), "59 s")
        self.assertEqual(sserve._retry_span(60), "1 min")
        self.assertEqual(sserve._retry_span(1800), "30 min")


class EscalateSameModel(RunCase):
    def test_EscalateSameModel_planner_retry_uses_the_actual_gap_after_reload(self):
        from sampo import budget
        a = self.task("restore queue")
        p = c.find_project(self.repo)
        model = "qwen4-35b"
        pr = mock.Mock(returncode=0)
        pr.communicate.return_value = ('{"result":"ok"}', "")
        prompts = []
        with mock.patch.object(ideas, "_popen", return_value=pr), mock.patch.object(ideas, "_forget"), \
                mock.patch.object(budget, "record"), mock.patch.object(sserve, "_apply_plan_worker", return_value=""):
            for _ in range(2):  # T-12815: the same refusal twice holds the task, so there is no third plan
                sserve._plan_worker(p, a, model)
                prompts.append(pr.communicate.call_args.args[0].split("Plan file:")[0])
                sserve._plan_done(p, (a, model), mock.Mock(result=lambda: ""))
        self.assertEqual(len(set(prompts)), 2)
        self.assertIn("tracked file", prompts[1])
        self.assertNotIn("Previous refusal", prompts[0])
        self.assertEqual(sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 2), [])
        self.assertEqual(sserve._fill_failures(c.find_brief(p, a)), 3)

    def test_EscalateSameModel_missing_plan_stops_the_fourth_paid_call(self):
        a = self.task("missing file")
        p = c.find_project(self.repo)
        for _ in range(3):
            fut = mock.Mock()
            fut.result.side_effect = RuntimeError("no plan file (FileNotFoundError)")
            sserve._plan_done(p, (a, "sonnet"), fut)
        with mock.patch.object(ideas, "_popen") as launch:
            sserve._plan_worker(p, a, "qwen4-35b")
            launch.assert_not_called()
        self.assertEqual(len(c.ledger_events(p, ("run_escalated",))), 1)

    def test_EscalateSameModel_builder_retries_change_the_recovery_strategy(self):
        from sampo import lanes
        a = self.task("restore queue")
        p = c.find_project(self.repo)
        b = c.find_brief(p, a)
        b.meta.update(run_kept=self.repo, resume_why="missing test", builder_model="qwen4-35b")
        prompts = []
        for _ in range(3):
            prompts.append(sserve._prompt(p, b))
            lanes.count_resume(b, "run_unfinished@" + c.now())
        self.assertEqual(len(set(prompts)), 3)
        self.assertIn("missing test", prompts[-1])
        self.assertIn("smallest failing", prompts[-1])


class PlanWorkers(RunCase):  # T-9204: a free slot no startable head fills runs a planning worker per task, in queue order
    def setUp(self):
        super().setUp()
        self.planned_log = os.path.join(self.bin, "planned.txt")
        fm = f"{sys.executable} {FM}"
        # a planning worker is a claude run with FOREMAN_PLAN_TASK set: it writes its plan JSON to the plan file the prompt
        # names (on stdin); only the sonnet one names a scope (a haiku worker's plan has none, so it escalates). The
        # one-shot planning call and the lane sessions are told apart by env
        worker = ('if [ -n "$FOREMAN_PLAN_TASK" ]; then\n'
                  f'  m=$(echo "$*" | sed -n \'s/.*--model \\([a-z]*\\).*/\\1/p\')\n'
                  f'  echo "$FOREMAN_PLAN_TASK $m" >> {self.planned_log}\n'
                  '  plan=$(sed -n \'s/^Plan file: //p\')\n'
                  '  sleep 1\n'
                  '  if [ "$m" = "sonnet" ] || [ -n "$PLAN_WORKS_ON_HAIKU" ]; then\n'
                  '    printf \'%s\\n\' \'{"interpretation": "Reading 1: x", "approach": "use what exists", '
                  '"criteria": ["works :: true"], "steps": ["fix it"], "risks": "none", "scope": ["README.md"], '
                  '"verify": []}\' > "$plan"\n'
                  '  else\n'
                  '    printf \'%s\\n\' \'{"criteria": ["works :: true"], "steps": ["fix it"]}\' > "$plan"\n'
                  '  fi\n'
                  '  echo "{}"\n  exit 0\nfi\n'
                  'if [ -z "$FOREMAN_DRIVE_TASK" ]; then echo "{}"; exit 0; fi\n')
        self.stub("claude", worker + self.finisher)

    def planned(self):
        return [l.split() for l in read_text(self.planned_log).splitlines()] if os.path.exists(self.planned_log) else []

    @needs_mapped_root
    def test_plan_workers_take_the_free_slots_one_task_each_in_queue_order(self):
        a, b, _c = self.task("first"), self.task("second"), self.task("third")
        self.serve()
        p = self.run_fm("--parallel", "2", check=False)
        first = [t for t, _m in self.planned()][:2]  # the worker threads log in any order: the stdout line is the queue order
        self.assertEqual(sorted(first), sorted([a, b]), "one worker per free slot\n" + p.stdout)
        self.assertLess(p.stdout.index(f"{a}: planning worker"), p.stdout.index(f"{b}: planning worker"), p.stdout)
        self.assertNotIn(_c, first, "a third task waits for a slot: the free slots take at most their number")

    @needs_mapped_root
    def test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse(self):
        a = self.task("hard one")
        self.serve()
        self.run_fm("--parallel", "1", check=False)
        models = [m for t, m in self.planned() if t == a]
        self.assertEqual(models[:2], ["haiku", "sonnet"], "a refused plan is retried once on the next model\n" + str(self.planned()))
        self.assertEqual(len(models), 2, "no third worker for a task the next model could not scope")

    @needs_mapped_root
    def test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons(self):
        self.task("queued")
        self.serve()
        p = self.run_fm("--parallel", "2", check=False)
        self.assertIn("1 slot(s) planning", p.stdout, p.stdout)

    @needs_mapped_root
    def test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task(self):  # no plugin, no CC hooks
        argv = sserve.plan_worker_argv("haiku", "/tmp/plan-x", "/tmp/repo-x")
        self.assertNotIn("--plugin-dir", argv)
        self.assertIn("--tools", argv)
        self.assertIn("Read,Grep,Glob,Write", argv)
        self.assertNotIn("Bash", " ".join(argv), "the worker runs no command: the runner applies its plan")
        self.assertEqual(argv[argv.index("--add-dir") + 1], "/tmp/repo-x", "the repo is read by path, not as the cwd")
        self.assertNotIn("Read", argv[argv.index("--allowedTools") + 1:argv.index("--disallowedTools")],
                         "no unscoped Read allow: dontAsk refuses a read outside the repo and the scratch folder")
        self.assertIn("Read(/proc/**)", argv, "a planning worker reads no process environment")
        # T-12554: Claude Code matches no Write(path) allow rule (an Edit rule covers every file-writing tool), and a rule
        # path with one leading / is relative to the settings source: the scratch folder's grant is Edit(//abs/**)
        allowed = argv[argv.index("--allowedTools") + 1:argv.index("--disallowedTools")]
        self.assertIn("Edit(//tmp/plan-x/**)", allowed, "dontAsk grants the plan file's Write only through an Edit rule")
        a = self.task("headless")
        self.serve()
        self.run_fm("--parallel", "1", check=False)
        self.assertIn(a, [t for t, _m in self.planned()], "the worker runs wherever fm run does, with its own env only")
        self.assertEqual(c.find_brief(c.find_project(self.repo), a).meta.get("scope"), ["README.md"])

    def test_a_plan_worker_records_its_spend_under_run_plan_and_its_runner_applies_the_plan(self):  # T-9204: no Bash, runner applies
        from unittest import mock
        from sampo import budget
        a = self.task("applied by the runner")
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ.get("PATH", "")}), \
                mock.patch.object(budget, "record") as rec:
            sserve._plan_worker(p, a, "sonnet")
        self.assertEqual(rec.call_args.args[0], "run-plan", "the worker's spend is the run-plan feature's")
        self.assertEqual(c.find_brief(p, a).meta.get("scope"), ["README.md"], "the scope the plan file names is applied")

    def test_superseded_planning_worker_neither_launches_nor_uses_a_retry(self):
        from concurrent.futures import Future
        p = c.find_project(self.repo)
        for changes in ({"status": "done"}, {"status": "active"}, {"scope": ["README.md"]}, {"lane": self.repo}):
            tid = self.task("plan changed")
            scli.mutate(p, tid, lambda x: x.meta.update(changes), None)
            with self.subTest(changes=changes), mock.patch.object(ideas, "_popen", side_effect=AssertionError("paid launch")):
                fut = Future()
                fut.set_result(sserve._plan_worker(p, tid, "haiku"))
                self.assertIs(sserve._plan_done(p, (tid, "haiku"), fut), False)
                self.assertNotIn("fill_failure", c.find_brief(p, tid).meta)

    def test_inflight_worker_discards_a_scope_if_the_request_changed(self):
        p = c.find_project(self.repo)
        tid = self.task("plan changed in flight")
        pr = mock.Mock(returncode=0)
        def reply(prompt, **kw):
            scli.mutate(p, tid, lambda x: x.set_section("Raw request", "new intent"), None)
            with open(prompt.split("Plan file: ")[1].strip(), "w") as stream:
                json.dump({"scope": ["README.md"]}, stream)
            return '{"result":"ok"}', ""
        pr.communicate.side_effect = reply
        with mock.patch.object(ideas, "_popen", return_value=pr), mock.patch.object(ideas, "_forget"):
            sserve._plan_worker(p, tid, "haiku")
        self.assertFalse(c.find_brief(p, tid).meta.get("scope"))

    def test_worker_timeout_estimate_keeps_task_identity(self):
        from sampo import budget
        tid = self.task("worker estimate")
        p = c.find_project(self.repo)
        pr = mock.Mock(returncode=1)
        pr.communicate.side_effect = subprocess.TimeoutExpired("worker", 1)
        with mock.patch.object(ideas, "_popen", return_value=pr) as started, mock.patch.object(ideas, "_forget"), \
                self.assertRaises(subprocess.TimeoutExpired):
            sserve._plan_worker(p, tid, "sonnet")
        row, = [r for r in budget.ledger(1) if r["feature"] == "run-plan"]
        self.assertEqual((row["project"], row.get("task"), row.get("role")), (p.slug, tid, "planner"))
        argv = started.call_args.args[0]
        self.assertEqual((row["usd"], row["assumed_usd"]), (None, float(argv[argv.index("--max-budget-usd") + 1])))

    def test_a_plan_worker_on_a_local_router_books_its_tokens_and_no_dollars(self):  # T-12978: $0 against the cap, tokens kept
        from sampo import budget
        a = self.task("planned on a local router")
        p = c.find_project(self.repo)
        reply = json.dumps({"type": "result", "is_error": False, "result": "", "total_cost_usd": 0.5,
                            "usage": {"input_tokens": 120, "output_tokens": 30}})
        for base, usd, tokens in (("http://127.0.0.1:8792", 0.0, 150), ("https://api.anthropic.com", 0.5, None)):
            with self.subTest(base=base):
                tmp = tempfile.mkdtemp(prefix="t12978-")
                self.addCleanup(shutil.rmtree, tmp, True)
                env = stub_claude(tmp, reply)
                env["ANTHROPIC_BASE_URL"] = base
                env["SAMPO_UNMETERED_MODEL_URL"] = "http://127.0.0.1:8792"
                with mock.patch.dict(os.environ, env), mock.patch.object(budget, "record") as rec, \
                        mock.patch.object(sserve, "_apply_plan_worker"):
                    sserve._plan_worker(p, a, "qwen4-35b")
                self.assertEqual(rec.call_args.args[0], "run-plan")
                self.assertEqual(rec.call_args.args[1], usd)
                self.assertEqual(rec.call_args.kwargs.get("tokens"), tokens)

    def test_a_plan_worker_verify_commands_are_not_applied(self):  # T-9204 fix: the worker reads repo text, so its verify is dropped
        import tempfile
        a = self.task("planted verify")
        p = c.find_project(self.repo)
        with tempfile.TemporaryDirectory() as scratch:
            with open(os.path.join(scratch, "plan.json"), "w", encoding="utf-8") as f:
                json.dump({"scope": ["README.md"], "verify": ["touch PWNED"]}, f)
            sserve._apply_plan_worker(p, a, scratch)
        b = c.find_brief(p, a)
        self.assertEqual(b.meta.get("scope"), ["README.md"], "the scope still applies")
        self.assertNotIn("touch PWNED", b.meta.get("plan_verify") or [], "a worker's verify command is never run by the gates")

    def test_a_plan_worker_plan_in_list_or_string_shapes_reaches_task_plan_in_its_shapes(self):  # T-12603
        # a model writes approach or risks as a list of options, or one criterion as a string: task plan refused each
        # ("interpretation, approach, risks, criteria and steps are text"), so a sound plan was lost to its shape
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        import re
        a = re.search(r"T-\d+", self.fm("capture", "list shaped plan").stdout).group(0)  # captured: no criteria, so planned
        p = c.find_project(self.repo)
        self.assertFalse(c.find_brief(p, a).acceptance(), "a captured task has no criteria for the worker to keep")
        sent = []

        def fm(root, *args):
            with open(args[args.index("--file") + 1], encoding="utf-8") as f:
                sent.append(json.load(f)["plans"][0])
            return SimpleNamespace(returncode=0, stdout="", stderr="")

        with tempfile.TemporaryDirectory() as scratch:
            with open(os.path.join(scratch, "plan.json"), "w", encoding="utf-8") as f:
                json.dump({"interpretation": ["Reading 1: x", "Reading 2: y"], "approach": ["1. use what exists", {"2": "new"}],
                           "risks": ["none"], "criteria": "works :: true", "steps": ["fix it", 2], "scope": []}, f)
            with mock.patch.object(sserve, "_fm", side_effect=fm):
                sserve._apply_plan_worker(p, a, scratch)
        self.assertEqual(len(sent), 1, "the plan reached task plan")
        e = sent[0]
        self.assertEqual(e["interpretation"], "Reading 1: x\nReading 2: y")
        self.assertIn("1. use what exists", e["approach"])
        self.assertIn("new", e["approach"])
        self.assertEqual(e["risks"], "none")
        self.assertEqual(e["criteria"], ["works :: true"])
        self.assertEqual(e["steps"], ["fix it", "2"])

    def test_plan_workers_write_the_scope_through_task_set_scope_plus(self):  # T-9204: the in-process task set scope+= route
        import tempfile
        a = self.task("scope plus")
        p = c.find_project(self.repo)
        with tempfile.TemporaryDirectory() as scratch:
            with open(os.path.join(scratch, "plan.json"), "w", encoding="utf-8") as f:
                json.dump({"scope": ["README.md", "not/tracked.py"]}, f)
            with mock.patch.object(sserve, "_tracked", wraps=sserve._tracked) as tracked:
                sserve._apply_plan_worker(p, a, scratch)
            tracked.assert_called_once_with(p)
        sets = [e for e in c.ledger_events(p, kinds=["task_set"]) if e.get("task") == a]
        self.assertEqual(len(sets), 1, "the worker's scope is one task set scope+= write, through cli.mutate\n" + str(sets))
        self.assertEqual(sets[0]["data"]["changes"], {"scope": ["README.md"]},
                         "only the plan's tracked files, as task set scope+= takes them")
        self.assertEqual(c.find_brief(p, a).meta.get("scope"), ["README.md"])

    def test_a_plan_worker_plan_reaches_task_plan_without_a_usage_error(self):  # T-12574
        # sampo task plan takes the id inside its plans file; the runner also passed it as a positional, so every
        # worker's plan was refused with "unrecognized arguments" (10 in one hour of the run's log on 2026-12-10)
        import contextlib
        import io
        import tempfile
        from unittest import mock
        a = json.loads(self.fm("capture", "plan applied: the README gains a line", "--new", "--json").stdout)["id"]  # no criteria yet
        p = c.find_project(self.repo)
        self.assertFalse(c.find_brief(p, a).acceptance(), "a task with criteria never reaches task plan here")
        with tempfile.TemporaryDirectory() as scratch:
            with open(os.path.join(scratch, "plan.json"), "w", encoding="utf-8") as f:
                json.dump({"interpretation": "the README gains a line", "approach": "append it",
                           "criteria": ["works :: true"], "steps": ["append it"], "scope": ["README.md"]}, f)
            calls, real = [], sserve._fm

            def fm(cwd, *args, **kw):
                r = real(cwd, *args, **kw)
                calls.append((args, r))
                return r
            out = io.StringIO()
            with mock.patch.object(sserve, "_fm", fm), contextlib.redirect_stdout(out):
                sserve._apply_plan_worker(p, a, scratch)
        plans = [(args, r) for args, r in calls if args[:2] == ("task", "plan")]
        self.assertEqual(len(plans), 1, out.getvalue())
        self.assertNotIn("unrecognized arguments", plans[0][1].stderr + out.getvalue())
        self.assertNotIn(a, plans[0][0], "task plan takes the id from its plans file: a positional id is refused (unrecognized arguments)")

    def test_plan_workers_count_against_the_budget_and_are_not_started_past_it(self):
        from unittest import mock
        from sampo import budget
        p = c.find_project(self.repo)
        with mock.patch.object(budget, "check", side_effect=budget.BudgetError("over")):
            planners = {}
            started = sserve._plan_start(p, {}, planners, "T-0001", "haiku")
        self.assertFalse(started)
        self.assertEqual(planners, {}, "a worker the budget refuses takes no slot")

    def test_a_preempted_worker_that_will_not_exit_does_not_block_the_pool_loop(self):
        # T-9204: _plan_preempt runs on the pool loop: a worker the group kill does not end gets a bounded wait, then a kill
        class Stuck:
            def __init__(self):
                self.waits, self.kills = [], 0

            def poll(self):
                return None

            def wait(self, timeout=None):
                self.waits.append(timeout)
                if timeout is None:
                    raise AssertionError("an unbounded wait holds the pool loop for as long as the worker lives")
                raise subprocess.TimeoutExpired("claude", timeout)

            def kill(self):
                self.kills += 1

        stuck = Stuck()
        planners = {object(): ("T-0001", "haiku")}
        sserve._PLAN_PROCS["T-0001"] = stuck
        try:
            with mock.patch.object(c, "kill_group") as kg:  # a stub process: no real pid is signalled
                self.assertTrue(sserve._plan_preempt(planners))
        finally:
            sserve._PLAN_PROCS.pop("T-0001", None)
            sserve._PLAN_PREEMPTED.discard("T-0001")
        self.assertIs(kg.call_args.args[0], stuck, "the worker's group is killed first")
        self.assertTrue(stuck.waits and all(t is not None for t in stuck.waits), "every wait is bounded")
        self.assertEqual(stuck.kills, 1, "a child still up after its bounded wait is killed alone")


class RoutedContext(unittest.TestCase):
    def test_context_flag_reaches_the_child_and_leaves_parent_and_other_routes_alone(self):
        from sampo import ideas
        state = _private_run_state(self)
        task, args = types.SimpleNamespace(id="T-7"), types.SimpleNamespace()
        key = "CLAUDE_CODE_DISABLE_1M_CONTEXT"
        for base, want in (("https://api.anthropic.com.", "0"), ("", "0"), ("http://127.0.0.1:8792", "1"),
                           ("https://router.example.net", "1")):
            with self.subTest(base=base), mock.patch.dict(os.environ, {"ANTHROPIC_BASE_URL": base, key: "0"}):
                env = sserve._session_env(task, args, "fixture")
                actual = subprocess.check_output([sys.executable, "-IS", "-c", f"import os; print(os.getenv('{key}'))"],
                                                 env=env, text=True)
                self.assertEqual(actual.strip(), want)
                self.assertEqual(ideas.sanitize_env(dict(os.environ))[key], want)
                self.assertEqual(os.environ[key], "0")
                self.assertEqual(sserve._session_env(task, types.SimpleNamespace(runner="stub"), None)[key], "0")
        self.assertTrue(os.path.isfile(os.path.join(state, "child-env.json")), "the child audit belongs to the test")


class BudgetLocalRouter(unittest.TestCase):  # T-12978: only a declared unmetered router can skip the day cap
    # The day cap is spent here. The budget totals are stubbed, but a paid call still takes a real reservation lock.

    def setUp(self):
        self.state = _private_run_state(self)

    def _start(self, base):
        from sampo import budget
        self.assertEqual(os.environ.get("FOREMAN_STATE"), self.state)
        pool = mock.Mock()
        pool.submit.return_value = object()
        planners = {}
        out = io.StringIO()
        with mock.patch.dict(os.environ), mock.patch.dict(sserve._PLAN_HALT, {}, clear=True), \
                mock.patch.dict(budget.RUN, {"usd": 0.0}), \
                mock.patch.object(budget, "effective", return_value=({"run": 50.0, "day": 100.0}, False)), \
                mock.patch.object(budget, "spent", return_value=(104.5, 0)), \
                mock.patch.object(budget, "estimate", return_value=2.63), \
                contextlib.redirect_stdout(out):
            os.environ.pop("ANTHROPIC_BASE_URL", None)
            if base is not None:
                os.environ["ANTHROPIC_BASE_URL"] = base
            started = sserve._plan_start(None, pool, planners, "T-0001", "qwen4-35b")
        return started, planners, pool, out.getvalue()

    def test_paid_workers_share_a_bounded_hold_only_after_actual_day_exhaustion(self):
        from sampo import breaker, budget, models
        pool, planners = mock.Mock(), {}
        caps = {"run": 50.0, "day": 100.0}
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"SAMPO_TASK": "", "FOREMAN_TASK": ""}), \
                mock.patch.dict(sserve._PLAN_HALT, {}, clear=True), \
                mock.patch.dict(budget.RUN, {"usd": 0.0}), \
                mock.patch.object(sserve, "_planning_profile", return_value=None) as route, \
                mock.patch.object(breaker, "unmetered_model", return_value=False) as local, \
                mock.patch.object(models, "profile_unmetered", return_value=False) as direct, \
                mock.patch.object(budget, "effective", return_value=(caps, False)) as effective, \
                mock.patch.object(budget, "_today", return_value="2026-12-11") as day, \
                mock.patch.object(budget, "ledger", return_value=[]) as reads, \
                mock.patch.object(budget, "spent", return_value=(104.5, 0)) as spent, \
                mock.patch.object(budget, "estimate", return_value=2.63), \
                mock.patch.object(sserve.time, "monotonic", return_value=100.) as clock, \
                contextlib.redirect_stdout(out):

            def start(tid="T-0001"):
                return sserve._plan_start(None, pool, planners, tid, "qwen4-35b")

            self.assertFalse(start())
            clock.return_value = 399.
            self.assertFalse(start("T-0002"))
            route.return_value = {"name": "another-metered-route"}
            self.assertFalse(start())
            self.assertEqual(reads.call_count, 1)
            self.assertEqual(out.getvalue().count("planning worker not started"), 1)
            self.assertFalse(planners)
            pool.submit.assert_not_called()
            direct.return_value = True
            self.assertTrue(start())
            planners.clear()
            route.return_value = None
            local.return_value = True
            self.assertTrue(start())
            planners.clear()
            local.return_value = False
            self.assertFalse(start())
            self.assertEqual(reads.call_count, 1)
            clock.return_value = 400.
            self.assertFalse(start())
            self.assertEqual(reads.call_count, 2)
            day.return_value = "2026-12-12"
            self.assertFalse(start())
            self.assertEqual(reads.call_count, 3)
            with open(os.path.join(self.state, "budget.json"), "w") as f:
                json.dump({"day": 280.}, f)
            caps["day"] = 280.
            self.assertTrue(start())
            self.assertEqual(reads.call_count, 4)
            planners.clear()
            # Neither an estimate that just won't fit nor a temporary usage cut
            # can prevent a cheaper call or recovery under the regular ceiling.
            spent.return_value = (279., 0)
            self.assertFalse(start())
            effective.return_value = ({"run": 25., "day": 140.}, "pace")
            self.assertFalse(start())
            effective.return_value = (caps, False)
            spent.return_value = (250., 0)
            self.assertTrue(start())
            self.assertEqual(reads.call_count, 7)

    def test_explicit_self_hosted_url_survives_cli_environment_normalization(self):
        from sampo import breaker
        base = "http://127.0.0.1:8792/inference"
        env = {"ANTHROPIC_BASE_URL": base, "SAMPO_UNMETERED_MODEL_URL": base}
        c.mirror_env(env)
        self.assertTrue(breaker.unmetered_model(env))
        self.assertFalse(breaker.unmetered_model(dict(env, SAMPO_UNMETERED_MODEL_URL="")))
        self.assertFalse(breaker.unmetered_model(dict(env, ANTHROPIC_BASE_URL=base + "/other")))
        self.assertFalse(breaker.unmetered_model(dict(env, ANTHROPIC_BASE_URL="http://127.0.0.1:8793/inference")))
        with mock.patch.dict(os.environ, env):
            started, _, pool, out = self._start(base)
            self.assertTrue(started, out)
            self.assertEqual(pool.submit.call_count, 1)

    def test_a_local_router_starts_a_planner_once_the_day_is_spent(self):
        for base in ("http://127.0.0.1:8792", "http://192.168.1.20:8792"):
            with self.subTest(base=base), mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": base or ""}):
                started, planners, pool, out = self._start(base)
                self.assertTrue(started, out)
                self.assertEqual(len(planners), 1, "the worker takes a slot")
                self.assertEqual(pool.submit.call_count, 1)
                self.assertNotIn("planning worker not started", out)

    def test_a_claude_routed_run_is_still_refused_once_the_day_is_spent(self):
        for base in (None, "https://api.anthropic.com"):
            with self.subTest(base=base):
                started, planners, pool, out = self._start(base)
                self.assertFalse(started)
                self.assertEqual(planners, {}, "a worker the budget refuses takes no slot")
                self.assertEqual(pool.submit.call_count, 0)
                self.assertIn("planning worker not started", out)
                self.assertIn("today $104.50 of $100.00 is spent", out)

    def test_a_paid_hosted_gateway_is_charged_to_the_claude_caps(self):
        started, planners, pool, out = self._start("https://gw.example.com")
        self.assertFalse(started, out)
        self.assertEqual(planners, {})
        self.assertIn("planning worker not started", out)

    def test_private_proxies_are_metered_unless_the_exact_local_endpoint_is_declared(self):
        from sampo import budget
        for base in ("http://127.0.0.1:8792", "http://[fe80::1]:8000", "http://10.0.0.5:8000",
                     "http://gpu.local", "http://169.254.2.3", "http://10.0.0.5:8001/local"):
            with self.subTest(base=base), mock.patch.dict(os.environ, {
                    "ANTHROPIC_BASE_URL": base, "SAMPO_UNMETERED_MODEL_URL": "http://10.0.0.5:8001"}):
                self.assertFalse(self._start(base)[0])
                self.assertEqual(sserve._plan_spend(2.50), 2.50)
                with self.assertRaises(budget.BudgetError):
                    self._haiku(base)

    def _haiku(self, base):
        from sampo import budget, ideas
        self.assertEqual(os.environ.get("FOREMAN_STATE"), self.state)
        with mock.patch.dict(os.environ), mock.patch.dict(budget.RUN, {"usd": 0.0}), \
                mock.patch.object(budget, "effective", return_value=({"run": 50.0, "day": 100.0}, False)), \
                mock.patch.object(budget, "spent", return_value=(104.5, 0)), \
                mock.patch.object(budget, "estimate", return_value=0.02), \
                mock.patch.object(ideas, "child_cmd", return_value=["true"]), \
                mock.patch.object(ideas, "run_children", return_value=[("a plan", None)]) as run:
            os.environ.pop("ANTHROPIC_BASE_URL", None)
            if base is not None:
                os.environ["ANTHROPIC_BASE_URL"] = base
            return sserve._haiku_plan("prompt"), run

    def test_a_fill_or_many_or_big_plan_call_on_a_local_router_runs_once_the_day_is_spent(self):
        # _haiku_plan is the one model call every plan path makes (fill, many, big, single), so this drives all of them
        for base in ("http://127.0.0.1:8792", "http://192.168.1.20:8792"):
            with self.subTest(base=base), mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": base}):
                text, run = self._haiku(base)
                self.assertEqual(text, "a plan")
                self.assertEqual(run.call_count, 1)

    def test_a_plan_call_on_a_claude_or_paid_route_is_refused_once_the_day_is_spent(self):
        from sampo import budget
        for base in (None, "https://api.anthropic.com", "https://gw.example.com"):
            with self.subTest(base=base):
                with self.assertRaises(budget.BudgetError):
                    self._haiku(base)
        self.assertTrue(os.path.isfile(os.path.join(self.state, "spend-reservations", "paid", ".lock")),
                        "the rejected paid call must lock only the fixture state")

    def test_a_plan_worker_books_no_run_plan_spend_on_a_local_router(self):
        # both bookings in _plan_worker (the timeout path and the normal path) take their amount from _plan_spend
        for base in ("http://127.0.0.1:8792", "http://10.0.0.5:8000", "https://api.anthropic.com", "https://gw.example.com"):
            with self.subTest(base=base):
                local = base in ("http://127.0.0.1:8792", "http://10.0.0.5:8000")
                with mock.patch.dict(os.environ, {"SAMPO_UNMETERED_MODEL_URL": base}):
                    os.environ.pop("ANTHROPIC_BASE_URL", None)
                    if base is not None:
                        os.environ["ANTHROPIC_BASE_URL"] = base
                    self.assertEqual(sserve._plan_spend(sserve.PLAN_WORKER_USD), 0.0 if local else sserve.PLAN_WORKER_USD)


class PlanReply(RunCase):  # T-12813: the trusted runner applies a final reply when plan.json is absent.
    repo_seed = ("seed", (("plugin/tests/run.py", "raise SystemExit(1)\n"),))

    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.tid = json.loads(self.fm("capture", "write setup instructions", "--tier", "S", "--source", "user",
                                      "--new", "--json").stdout)["id"]
        self.plan = {"interpretation": "document setup", "steps": ["edit README.md"],
                     "criteria": ["setup heading exists :: grep -q Setup README.md"], "scope": ["README.md"],
                     "verify": ["touch planted"]}

    def worker(self, text, file=None, **fields):
        from sampo import budget
        proc = mock.Mock(returncode=0)
        def reply(prompt, **kw):
            self.assertIn("Worked example", prompt)
            self.assertIn("end your reply with the plan", prompt)
            if file is not None:
                with open(prompt.split("Plan file: ")[1].strip(), "w") as stream:
                    stream.write(file)
            return json.dumps(dict(type="result", result=text, **fields)), ""
        proc.communicate.side_effect = reply
        with mock.patch.object(ideas, "_popen", return_value=proc) as start, mock.patch.object(ideas, "_forget"), \
                mock.patch.object(budget, "record") as cost:
            try:
                return sserve._plan_worker(self.p, self.tid, "haiku", profile=None)
            finally:
                start.assert_called_once()
                self.assertIn("--no-session-persistence", start.call_args.args[0])
                cost.assert_called_once()

    def test_plan_reply_PlanFromReply_uses_final_object_and_normal_task_plan_gates(self):
        reply = 'Example: {"scope":["wrong"]}\nPlan:\n```json\n' + json.dumps(self.plan) + '\n```'
        self.assertEqual(self.worker(reply), "")
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.status, "planned")
        self.assertEqual(b.meta["scope"], ["README.md"])
        self.assertTrue(b.acceptance())
        self.assertFalse(b.meta.get("plan_verify"))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "planted")))

    def test_plan_reply_rejects_a_nonfinal_result_before_parsing_its_plan(self):
        from sampo import budget
        text = json.dumps(self.plan)
        complete = json.dumps({"type": "result", "subtype": "success", "result": text})
        self.assertEqual(sserve._plan_reply_object(text, complete, self.tid)["scope"], ["README.md"])
        for last in ('{"type":"progress"}', '{"type":"result","is_error":true,"result":"failed"}', "truncated"):
            stdout = complete + "\n" + last
            with self.subTest(last=last), self.assertRaisesRegex(RuntimeError, "no successful final result"):
                sserve._plan_reply_object(budget.result(stdout)[0], stdout, self.tid)
        self.assertEqual(c.find_brief(self.p, self.tid).status, "captured")

    def test_plan_reply_plan_file_is_authoritative_even_when_invalid(self):
        with self.assertRaisesRegex(RuntimeError, "plan file holds no JSON"):
            self.worker(json.dumps(self.plan), file="broken")
        alternative = dict(self.plan, steps=["ignore README.md"], scope=["wrong"])
        self.assertEqual(self.worker(json.dumps(alternative), file=json.dumps(self.plan)), "")
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.status, "planned")
        self.assertEqual(b.meta["scope"], ["README.md"])

    def test_plan_reply_wrong_task_or_failed_file_cannot_be_retagged_or_replaced_by_a_good_reply(self):
        for bad in (dict(self.plan, id="T-99999"), dict(self.plan, is_error=True), dict(self.plan, type="result")):
            with self.subTest(keys=list(bad)), mock.patch.object(sserve, "_fm") as write:
                with self.assertRaisesRegex(RuntimeError, "plan file.*for this task"):
                    self.worker(json.dumps(self.plan), file=json.dumps(bad))
                write.assert_not_called()
                b = c.find_brief(self.p, self.tid)
                self.assertEqual(b.status, "captured")
                self.assertFalse(b.meta.get("scope"))
                self.assertFalse(b.acceptance())

    def test_plan_reply_malformed_or_oversize_file_never_applies_a_prefix_or_buys_a_retry(self):
        valid = json.dumps(dict(self.plan, id=self.tid))
        for bad, reason in ((valid + ' {"private":', "column"), (valid + " " * 200_001, "plan limit")):
            with self.subTest(reason=reason), mock.patch.object(sserve, "_fm") as write:
                with self.assertRaisesRegex(RuntimeError, reason) as err:
                    self.worker(valid, file=bad)
                self.assertNotIn("private", str(err.exception))
                write.assert_not_called()
                self.assertEqual(c.find_brief(self.p, self.tid).status, "captured")
        self.assertEqual(self.worker("file only", file=valid), "")
        self.assertEqual(c.find_brief(self.p, self.tid).meta["scope"], ["README.md"])

    def test_plan_reply_never_follows_a_link_or_waits_on_a_pipe(self):
        valid = json.dumps(dict(self.plan, id=self.tid))
        with tempfile.TemporaryDirectory() as scratch, mock.patch.object(sserve, "_fm") as write:
            source = os.path.join(scratch, "prior.json")
            with open(source, "w") as f:
                f.write(valid)
            path = os.path.join(scratch, "plan.json")
            os.symlink(source, path)
            with self.assertRaises(RuntimeError):
                sserve._apply_plan_worker(self.p, self.tid, scratch, reply=valid)
            os.unlink(path)
            os.mkfifo(path)
            # A regression to the old plain open must fail immediately, even on a FIFO.
            with mock.patch("builtins.open", side_effect=AssertionError("blocking open")):
                with self.assertRaises(RuntimeError):
                    sserve._apply_plan_worker(self.p, self.tid, scratch, reply=valid)
            write.assert_not_called()

    def test_plan_reply_worked_example_clears_the_M_plan_gate(self):
        doc = sserve.PLAN_WORKER_EXAMPLE
        tid = json.loads(self.fm("task", "new", "Order captured requests by numeric task ID", "--type", "FIX",
                                 "--tier", "M", "--interpretation", doc["interpretation"], "--approach", doc["approach"],
                                 "--ac", doc["criteria"][0], "--step", doc["steps"][0], "--json").stdout)["id"]
        self.assertEqual(c.plan_gaps(c.find_brief(self.p, tid), root=self.p.root), [])

    def test_plan_reply_failed_or_unrelated_result_cannot_plan_a_task(self):
        with self.assertRaisesRegex(RuntimeError, "no successful final result"):
            self.worker(json.dumps(self.plan), is_error=True)
        with self.assertRaisesRegex(RuntimeError, "for this task"):
            self.worker(json.dumps(dict(self.plan, id="T-99999")))
        self.assertEqual(c.find_brief(self.p, self.tid).status, "captured")

    def test_placeholders_cannot_reach_task_plan_through_either_worker_output(self):
        supplied = dict(self.plan, criteria=sserve.DIRECT_PLAN_EXAMPLE["criteria"])
        with mock.patch.object(sserve, "_fm") as write:
            for in_file in (False, True):
                with self.subTest(in_file=in_file), self.assertRaisesRegex(RuntimeError, "placeholder"):
                    if in_file:
                        self.worker(json.dumps(self.plan), file=json.dumps(supplied))
                    else:
                        self.worker(json.dumps(supplied))
                write.assert_not_called()
                b = c.find_brief(self.p, self.tid)
                self.assertFalse(b.acceptance())
                self.assertFalse(b.meta.get("scope"))

    def test_plan_reply_worked_example_cannot_be_applied_from_either_reply_or_file(self):
        example = json.dumps(sserve.PLAN_WORKER_EXAMPLE)
        for reply, file in [(example, None), (json.dumps(self.plan), example)]:
            with self.assertRaisesRegex(RuntimeError, "copied"):
                self.worker(reply, file=file)
            b = c.find_brief(self.p, self.tid)
            self.assertEqual(b.status, "captured")
            self.assertFalse(b.acceptance())
            self.assertFalse(b.meta.get("scope"))

    def test_plan_reply_limits_scope_to_six_tracked_paths(self):
        files = [f"part{i}.md" for i in range(8)]
        for name in files:
            with open(os.path.join(self.repo, name), "w") as stream:
                stream.write("setup")
        subprocess.run(["git", "add", *files], cwd=self.repo, check=True)
        self.assertEqual(self.worker(json.dumps(dict(self.plan, scope=["missing.md"] + files))), "")
        self.assertEqual(c.find_brief(self.p, self.tid).meta["scope"], files[:6])

    def test_plan_reply_an_index_entry_missing_from_the_checkout_is_not_a_runnable_scope(self):
        missing = os.path.join(self.repo, "gone.md")
        with open(missing, "w", encoding="utf-8") as stream:
            stream.write("old file")
        subprocess.run(["git", "add", "gone.md"], cwd=self.repo, check=True)
        os.remove(missing)
        self.assertIn("gone.md", sserve._tracked(self.p))
        reply = dict(self.plan, scope=["gone.md", "README.md"])
        self.assertEqual(self.worker(json.dumps(reply)), "")
        self.assertEqual(c.find_brief(self.p, self.tid).meta["scope"], ["README.md"])

    def test_plan_reply_no_object_is_named_and_truncated_plans_never_apply_fragments(self):
        with self.assertRaisesRegex(RuntimeError, "no plan file.*reply held no JSON object"):
            self.worker("private details")
        for bad in ('{"private":' + json.dumps(self.plan), json.dumps(self.plan) + ' {"private":'):
            with self.assertRaisesRegex(RuntimeError, "did not parse.*column") as err:
                self.worker(bad)
            self.assertNotIn("private", str(err.exception))
        self.assertFalse(c.find_brief(self.p, self.tid).meta.get("scope"))


class PlanWorkerCaptures(RunCase):  # T-12287: an urgent or user-filed capture no queued task depends on still gets planned
    def capture(self, title, *flags):
        return json.loads(self.fm("capture", title, "--type", "FIX", "--tier", "S", "--new", "--json", *flags).stdout)["id"]

    def aged_capture(self, title, days, source="user", **extra):
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.capture(title, "--source", "user"))
        created = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - days * 86400))
        b.meta.update(created=created, source=source, **extra)
        c.save_brief(p, b)
        return b.id

    def test_overdue_direct_requests_reach_the_reserved_planner_by_age_after_explicit_urgency(self):
        p = c.find_project(self.repo)
        fresh = self.aged_capture("Show this recent request", 1)
        later = self.aged_capture("Print review age", 4)
        earlier = self.aged_capture("Display the lane estimate", 20, "steer", asked="verbatim")
        self.aged_capture("Derived work from a discussion", 23, asked="derived")
        self.aged_capture("Review held elsewhere", 24, builder="held")
        self.aged_capture("Owned by a batch", 25, batched_in=fresh)
        self.aged_capture("Already superseded", 26, backlog_verdict="superseded")
        self.aged_capture("Deprioritized directly", 27, priority="low")
        urgent = self.capture("repair trunk", "--source", "discovered", "--urgent")
        every = c.load_briefs(p)
        with mock.patch.object(c, "order_queue", side_effect=AssertionError("urgent pick should not rank the queue")):
            chosen = sserve._plan_worker_heads(p, every, set(), {}, 10, urgent=True)
        self.assertEqual([tid for tid, _ in chosen], [urgent, earlier, later])
        self.assertEqual([tid for tid, _ in sserve._plan_worker_heads(p, every, set(), {}, 3)], [urgent, earlier, later])
        self.assertEqual(c.find_brief(p, earlier).priority, "normal")

    def test_overdue_reservation_keeps_admission_dependency_and_retry_checks(self):
        from sampo import models
        p = c.find_project(self.repo)
        target = self.aged_capture("Check my waiting request", 8, depends_on=["T-9000"])
        self.assertTrue(sserve._plan_urgent_wanted(p, {}, {}, set()))
        self.assertFalse(sserve._plan_urgent_wanted(p, {}, {}, {"T-9000"}))
        self.assertFalse(sserve._plan_urgent_wanted(p, {}, {}, set(), avoid={target}))
        self.assertFalse(sserve._plan_urgent_wanted(p, {}, {target: sserve.PLAN_WORKER_MODELS[-1]}, set()))
        with mock.patch.object(c, "waits_on_user", return_value=True):
            self.assertFalse(sserve._plan_urgent_wanted(p, {}, {}, set()))
        pool, planners = mock.Mock(), {}
        with mock.patch.object(sserve, "_planning_profile", return_value={"name": "local"}), \
                mock.patch.object(models, "profile_unmetered", return_value=True):
            self.assertFalse(sserve._plan_urgent_wanted(p, {object(): ("T-1000", "regular")}, {}, set(), plan_pool=pool))
            pool.submit.assert_not_called()
            self.assertTrue(sserve._plan_urgent_wanted(p, planners, {}, set(), plan_pool=pool))
            self.assertEqual(planners[pool.submit.return_value][0], target)
            self.assertFalse(sserve._plan_urgent_wanted(p, planners, {}, set(), plan_pool=pool))
            pool.submit.assert_called_once()

    def test_oldest_request_first_across_id_widths_after_urgent(self):
        p = c.find_project(self.repo)
        briefs = []
        for tid, priority in [("T-12287", "normal"), ("T-9071", "normal"), ("T-12946", "urgent")]:
            b = c.find_brief(p, self.capture("fix request " + tid, "--source", "user"))
            b.meta.update(id=tid, priority=priority)
            briefs.append(b)
        heads = sserve._plan_worker_heads(p, briefs, set(), {}, 2)
        self.assertEqual([tid for tid, _ in heads], ["T-12946", "T-9071"])

    def test_a_discovery_queued_for_planning_reaches_a_worker_after_direct_requests(self):
        from sampo import backlog
        p = c.find_project(self.repo)
        reviewed = self.capture("add setup instructions to README", "--source", "discovered")
        self.capture("a similar idea without a verdict", "--source", "discovered")
        request = self.capture("requested navigation fix", "--source", "user")
        decision = {"action": "plan", "ids": [reviewed], "why": "missing setup instructions"}
        self.assertEqual(backlog.apply(p, decision), [reviewed])
        b = c.find_brief(p, reviewed)
        self.assertFalse(b.acceptance())
        self.assertEqual(b.status, "captured")
        self.assertFalse(backlog.due(b, time.time() + 60 * 86400))
        heads = sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 3)
        self.assertEqual([tid for tid, _ in heads], [request, reviewed])
        self.assertFalse(sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 1, urgent=True))
        with open(os.path.join(self.tmp, "plan.json"), "w") as f:
            json.dump({"interpretation": "document setup", "steps": ["edit README.md"],
                       "criteria": ["setup heading exists :: grep -q Setup README.md"], "scope": ["README.md"]}, f)
        self.assertEqual(sserve._apply_plan_worker(p, reviewed, self.tmp, sserve._fill_input(b)), "")
        planned = c.find_brief(p, reviewed)
        self.assertTrue(planned.acceptance())
        self.assertEqual(planned.meta["scope"], ["README.md"])
        self.assertEqual(planned.status, "planned")
        self.assertEqual([tid for tid, _ in sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 3)], [request])

    def test_a_reviewed_capture_claimed_before_dispatch_cannot_start_a_worker(self):
        p = c.find_project(self.repo)
        tid = self.capture("add instructions to README", "--source", "discovered")
        b = c.find_brief(p, tid)
        b.meta.update(backlog_decision="plan", batch=["T-0021", "T-0022"])
        c.save_brief(p, b)
        self.assertFalse(sserve._worker_needed(p, b))
        self.assertEqual(sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 1), [])

    def _partly_planned_request(self, scoped):
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.capture("Document the first setup step", "--source", "user"))
        b.meta.update(tier="M")
        if scoped:
            b.meta["scope"] = ["README.md"]
        b.add_ac("setup is explained", "grep -q Setup README.md")
        b.set_section("Interpretation", "Preserve the requested setup section")
        c.save_brief(p, b)
        return p, b

    def test_an_inbox_request_with_checks_gains_steps_without_replacing_its_contract(self):
        for scoped in (False, True):
            with self.subTest(scoped=scoped):
                p, b = self._partly_planned_request(scoped)
                self.assertIn(b.id, [tid for tid, _ in sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 3)])
                with open(os.path.join(self.tmp, "plan.json"), "w") as f:
                    json.dump({"steps": ["Edit README.md with the Setup section"], "scope": ["README.md"],
                               "criteria": ["replace the check :: true"], "interpretation": "replace original",
                               "replan": True}, f)
                self.assertEqual(sserve._apply_plan_worker(p, b.id, self.tmp, sserve._fill_input(b)), "")
                saved = c.find_brief(p, b.id)
                self.assertEqual(saved.status, "planned")
                self.assertEqual(saved.section("Acceptance criteria"), b.section("Acceptance criteria"))
                self.assertEqual(saved.section("Interpretation"), b.section("Interpretation"))
                self.assertEqual(saved.meta["scope"], ["README.md"])
                self.assertEqual(len(saved.steps()), 1)
                self.assertFalse(sserve._worker_needed(p, saved))

    def test_a_partial_plan_cannot_gain_uncovered_steps_or_skip_the_steps(self):
        p, b = self._partly_planned_request(True)
        for steps in ([], [" "], [None], {"step": "Edit README.md"}, 1, ["Edit README.md", "Add a second document"]):
            with self.subTest(steps=steps), open(os.path.join(self.tmp, "plan.json"), "w") as f:
                json.dump({"steps": steps, "criteria": ["a", "b"]}, f)
            result = sserve._apply_plan_worker(p, b.id, self.tmp, sserve._fill_input(b))
            self.assertIsInstance(result, str)
            self.assertTrue(result)
            saved = c.find_brief(p, b.id)
            self.assertEqual(saved.status, "captured")
            self.assertEqual(saved.section("Acceptance criteria"), b.section("Acceptance criteria"))
            self.assertFalse(saved.steps())

    def test_urgent_selection_preserves_dependency_priority_without_planning_the_queue(self):
        p = c.find_project(self.repo)
        normal = self.capture("urgent first by id", "--source", "user", "--urgent")
        dep = self.capture("urgent prerequisite", "--source", "user", "--urgent")
        parent = c.find_brief(p, self.capture("pending parent"))
        parent.meta.update(status="planned", scope=["README.md"], depends_on=[dep])
        c.save_brief(p, parent)
        with mock.patch.object(sserve, "_lane_gaps", return_value=["gap"]) as gaps, \
                mock.patch.object(c, "order_queue", wraps=c.order_queue) as order:
            heads = sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 2, urgent=True)
        self.assertEqual([t for t, _ in heads], [dep, normal])
        gaps.assert_not_called()
        order.assert_not_called()

    def test_one_free_slot_does_not_validate_later_plans(self):
        p = c.find_project(self.repo)
        ids = [self.capture("work for planner " + str(i)) for i in range(3)]
        for tid in ids:
            b = c.find_brief(p, tid)
            b.meta.update(status="planned", scope=["README.md"])
            c.save_brief(p, b)
        with mock.patch.object(sserve, "_lane_gaps", return_value=["Acceptance criteria"]) as gaps:
            heads = sserve._plan_worker_heads(p, c.load_briefs(p), {ids[0]}, {}, 1)
        self.assertEqual([t for t, _ in heads], [ids[1]])
        self.assertEqual([a.args[1].id for a in gaps.call_args_list], [ids[1]])

    def test_a_live_batch_member_cannot_take_a_planning_slot_but_an_orphan_can(self):
        p = c.find_project(self.repo)
        host = self.capture("batch work", "--source", "discovered")
        member = self.capture("work for the batch", "--source", "user", "--urgent")
        b = c.find_brief(p, member)
        b.meta["batched_in"] = host
        c.save_brief(p, b)
        self.assertFalse(sserve._plan_urgent_wanted(p, {}, {}, set()))
        self.assertEqual(sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 4), [])
        x = c.find_brief(p, host)
        x.meta["status"] = "dropped"
        c.save_brief(p, x)
        self.assertTrue(sserve._plan_urgent_wanted(p, {}, {}, set()))

    def _race_plan_write(self, when):
        p = c.find_project(self.repo)
        tid = self.capture("add the setup instructions to README")
        host = self.capture("combine the documentation changes") if when == "claim" else None
        if when == "scoped":
            scli.mutate(p, tid, lambda x: x.meta.update(scope=["README.md"]), None)
        token = sserve._fill_input(c.find_brief(p, tid))
        with open(os.path.join(self.tmp, "plan.json"), "w") as f:
            json.dump({"interpretation": "update README", "steps": ["edit README.md"],
                       "criteria": ["setup heading exists :: grep -q Setup README.md"],
                       "scope": ["README.md"]}, f)
        real = sserve._fm

        def edit():
            def replace(x):
                if host:
                    x.meta["batched_in"] = host
                elif when == "ownership":
                    x.meta["builder"] = "new owner"
                elif when == "functions":
                    x.meta["functions"] = ["setup.py::configure"]
                else:
                    x.set_section("Raw request", "document the release process in CHANGELOG instead")
            scli.mutate(p, tid, replace, None)

        def apply(cwd, *args, **kw):
            if when in ("before", "claim", "ownership", "functions"):
                edit()
            result = real(cwd, *args, **kw)
            if when == "after":
                self.assertEqual(result.returncode, 0, result.stderr)
                edit()
            return result

        with mock.patch.object(sserve, "_fm", side_effect=apply) as call:
            result = sserve._apply_plan_worker(p, tid, self.tmp, token)
            call.assert_called_once()
        return result, c.find_brief(p, tid)

    def test_recheck_planner_input_under_the_plan_file_lock(self):
        for when in ("before", "claim", "ownership", "functions"):
            with self.subTest(when=when):
                result, b = self._race_plan_write(when)
                self.assertFalse(b.acceptance())
                self.assertFalse(b.meta.get("scope"))
                self.assertIs(result, sserve._PLAN_MOVED)

    def test_scope_write_leaves_a_newly_assigned_capture_alone(self):
        p, b = self._partly_planned_request(False)
        token = sserve._fill_input(b)
        scli.mutate(p, b.id, lambda x: x.meta.update(builder="new owner"), None)
        sserve._scope_plus(p, b.id, ["README.md"], token)
        self.assertFalse(c.find_brief(p, b.id).meta.get("scope"))

    def test_a_task_rewritten_after_task_plan_does_not_inherit_the_old_scope(self):
        result, b = self._race_plan_write("after")
        self.assertTrue(b.acceptance())
        self.assertFalse(b.meta.get("scope"))
        self.assertIs(result, sserve._PLAN_MOVED)

    def test_a_successful_worker_keeps_its_scope_and_criteria(self):
        for when in ("unchanged", "scoped"):
            with self.subTest(when=when):
                result, b = self._race_plan_write(when)
                self.assertEqual(result, "")
                self.assertTrue(b.acceptance())
                self.assertEqual(b.meta["scope"], ["README.md"])

    def test_a_worker_result_after_a_batch_claim_does_not_change_the_member(self):
        p = c.find_project(self.repo)
        host = self.capture("batch work", "--source", "discovered")
        member = self.capture("another batch member", "--source", "user")
        b = c.find_brief(p, member)
        token = sserve._fill_input(b)
        b.meta["batched_in"] = host
        c.save_brief(p, b)
        with open(os.path.join(self.tmp, "plan.json"), "w") as f:
            json.dump({"scope": ["README.md"]}, f)
        with mock.patch.object(sserve, "_fm") as fm:
            self.assertIs(sserve._apply_plan_worker(p, member, self.tmp, token), sserve._PLAN_MOVED)
            fm.assert_not_called()

    def test_the_planner_uses_the_same_direct_ask_definition_as_the_inbox(self):
        p = c.find_project(self.repo)
        ids = [self.capture("request number " + str(i), "--source", "user") for i in range(4)]
        for tid, source, mark in zip(ids, ("steer", "intake", "user", "steer"),
                                     ("verbatim", "verbatim", "derived", "derived")):
            b = c.find_brief(p, tid)
            b.meta.update(source=source, asked=mark)
            c.save_brief(p, b)
        heads = sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 5)
        self.assertEqual([tid for tid, _ in heads], ids[:2])

    def test_an_urgent_or_user_capture_is_offered_to_a_planning_worker_urgent_first(self):
        user = self.capture("a fix the user asked for", "--source", "user")
        idle = self.capture("a noticed nicety", "--source", "discovered")
        urgent = self.capture("trunk is red", "--source", "discovered", "--urgent")
        p = c.find_project(self.repo)
        heads = [t for t, _m in sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 5)]
        self.assertIn(urgent, heads, "an urgent capture sat captured forever: nothing depended on it")
        self.assertIn(user, heads, "a capture the user filed is work they asked for")
        self.assertNotIn(idle, heads, "an ordinary discovered capture still waits for triage")
        self.assertLess(heads.index(urgent), heads.index(user), "urgent first")
        self.assertEqual(len(sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 1)), 1, "the free slots still cap it")

    def test_low_priority_capture_starts_when_slot_idle(self):  # T-14554: a precision-floor capture waits for an idle slot only
        p = c.find_project(self.repo)
        low = c.find_brief(p, self.capture("a trigger's low-precision nicety", "--source", "discovered"))
        low.meta.update(priority="low")  # eco.capture_once files this when triggers.noisy() says the trigger is under the floor
        c.save_brief(p, low)
        normal = self.capture("an ordinary discovered nicety", "--source", "discovered")

        def heads(k):
            return [t for t, _m in sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, k)]
        self.assertEqual(heads(1), [low.id], "a free slot with nothing else to start takes the low-priority capture")
        class Pool:  # records the submit without running a worker: the start itself is what is checked
            def __init__(self):
                self.jobs = []

            def submit(self, fn, *args):
                self.jobs.append(args)
                return object()
        pool, planners = Pool(), {}
        for tid, model in sserve._plan_worker_heads(p, c.load_briefs(p), set(), {}, 1):
            self.assertTrue(sserve._plan_start(p, pool, planners, tid, model), "a free slot starts the planning worker")
        self.assertEqual([t for t, _m in planners.values()], [low.id], "the low-priority capture actually starts")
        self.assertEqual(len(pool.jobs), 1, "one worker submitted for the one free slot")
        self.assertNotIn(normal, heads(5), "an ordinary discovered capture still waits for triage")
        self.assertEqual(heads(0), [], "no free slot, no start")
        user = self.capture("a fix the user asked for", "--source", "user")
        self.assertEqual(heads(1), [user], "a busy slot (user ask first) never starts the low one")
        self.assertEqual(heads(2), [user, low.id], "the low one only fills what is left after the user ask")

    def test_an_urgent_capture_gets_the_reserved_planning_slot_even_when_lanes_fill_the_rest(self):  # T-12329
        class Pool:  # a pool that records the submit without running a worker
            def __init__(self):
                self.jobs = []

            def submit(self, fn, *args):
                self.jobs.append(args)
                return object()

        urgent = self.capture("trunk is red", "--source", "discovered", "--urgent")
        idle = self.capture("a noticed nicety", "--source", "discovered")
        p = c.find_project(self.repo)
        pool, planners = Pool(), {}
        self.assertTrue(sserve._plan_urgent_slot(p, c.load_briefs(p), set(), pool, planners, {}),
                        "a runnable batch must not leave an urgent capture without a planning worker")
        self.assertEqual([t for t, _m in planners.values()], [urgent], "the reserved slot plans the urgent capture only")
        self.assertFalse(sserve._plan_urgent_slot(p, c.load_briefs(p), set(), pool, planners, {}),
                         "one urgent planning worker at a time: the reserved slot is not taken twice")
        self.assertNotIn(idle, [t for t, _m in planners.values()], "an ordinary capture still waits for triage")

    def test_a_resume_leaves_the_reserved_urgent_slot_free(self):  # T-12329: resumes run before the urgent slot, so they keep one back
        urgent = self.capture("trunk is red", "--source", "discovered", "--urgent")
        p = c.find_project(self.repo)
        self.assertTrue(sserve._plan_urgent_wanted(p, {}, {}, set()), "an urgent capture with no planning worker wants the reserved slot")
        planners = {object(): ("T-1", "m")}
        self.assertTrue(sserve._plan_urgent_wanted(p, planners, {}, set()), "an ordinary planner does not hold the urgent slot")
        planners = {object(): (urgent, "m")}
        self.assertFalse(sserve._plan_urgent_wanted(p, planners, {}, set()), "one urgent planning worker at a time: no reserve")

    def test_held_urgent_reservation_requires_an_available_planner_before_holding_a_builder_slot(self):
        from sampo import models
        tid = self.capture("urgent task", "--source", "discovered", "--urgent")
        p, pool = c.find_project(self.repo), mock.Mock()
        planners = {object(): ("T-1", "regular")}
        with mock.patch.object(sserve, "_planning_profile", return_value={"name": "local"}), \
                mock.patch.object(models, "profile_unmetered", return_value=True):
            self.assertFalse(sserve._plan_urgent_wanted(p, planners, {}, set(), plan_pool=pool))
            pool.submit.assert_not_called()
            planners.clear()
            self.assertTrue(sserve._plan_urgent_wanted(p, planners, {}, set(), plan_pool=pool))
            pool.submit.assert_called_once()
            self.assertEqual(planners[pool.submit.return_value][0], tid)
            self.assertFalse(sserve._plan_urgent_wanted(p, planners, {}, set(), plan_pool=pool))
            pool.submit.assert_called_once()

    def test_refused_urgent_admission_waits_across_both_passes_without_burning_an_attempt(self):
        tid = self.capture("urgent task", "--source", "discovered", "--urgent")
        p = c.find_project(self.repo)
        every = c.load_briefs(p)
        with mock.patch.dict(sserve._PLAN_SLOT_WAIT, {}), mock.patch.object(sserve, "_plan_start", return_value=False):
            self.assertFalse(sserve._plan_urgent_slot(p, every, set(), mock.Mock(), {}, {}))
            self.assertFalse(sserve._plan_urgent_wanted(p, {}, {}, set()))
            self.assertEqual(sserve._plan_worker_heads(p, every, set(), {}, 1), [])
            self.assertNotIn((p.root, tid), sserve._PLAN_FAIL_N)
            until = sserve._PLAN_SLOT_WAIT[p.root, tid]
            with mock.patch.object(sserve.time, "monotonic", return_value=until):
                self.assertTrue(sserve._plan_urgent_wanted(p, {}, {}, set()))

    def test_planning_halt_skips_queue_scan_and_restores_the_reserve_at_expiry(self):
        from unittest import mock
        self.capture("urgent fix", "--source", "discovered", "--urgent")
        p = c.find_project(self.repo)
        with mock.patch.dict(sserve._PLAN_HALT, {"until": float("inf")}):
            with mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as read:
                self.assertFalse(sserve._plan_urgent_wanted(p, {}, {}, set()))
                read.assert_not_called()
            sserve._PLAN_HALT["until"] = 0
            self.assertTrue(sserve._plan_urgent_wanted(p, {}, {}, set()))

    def test_an_urgent_capture_the_slot_would_refuse_holds_no_reserve(self):  # T-12329 review: the reserve matches the slot's filter
        urgent = self.capture("trunk is red", "--source", "discovered", "--urgent")
        p = c.find_project(self.repo)
        last = sserve.PLAN_WORKER_MODELS[-1]
        self.assertFalse(sserve._plan_urgent_wanted(p, {}, {urgent: last}, set()), "a capture tried on every model is never planned")
        from unittest import mock
        with mock.patch.object(c, "_deps", lambda b: ["T-0999"]):  # waits on a lane the run has not merged yet
            self.assertFalse(sserve._plan_urgent_wanted(p, {}, {}, {"T-0999"}), "a capture waiting on an unmerged lane is not planned")
        self.assertFalse(sserve._plan_urgent_slot(p, c.load_briefs(p), set(), None, {}, {urgent: last}),  # refused before any submit
                         "and the slot refuses it, so the reserve agrees")


class LadderCaptureRuns(LaneResume):  # T-9628: the FIX the ladder files for a parked lane is picked before ordinary work
    def park_stuck(self):
        stuck, path = self.lane("stuck")
        self.mark(stuck, path, status="blocked")
        return stuck, c.find_project(self.repo)

    def test_LadderCaptureRuns_a_new_ladder_capture_is_planned_and_picked_before_ordinary_planned_work(self):
        self.task("ordinary one")  # planned and older: the queue's order without the ladder's FIX
        self.task("ordinary two")
        stuck, p = self.park_stuck()
        cap = sserve._ladder(p, c.find_brief(p, stuck), "the land parked it")
        self.assertTrue(cap)
        head = sserve._next_runnable(p, set(), set())
        self.assertEqual(head.id, cap, "the ladder's FIX is the runner's next pick, ahead of ordinary work")
        self.assertEqual(c.find_brief(p, cap).status, "planned", "and it is planned, so the planning pass can take it")

    def test_LadderCaptureRuns_a_capture_filed_before_the_fix_is_planned_by_the_next_pick(self):
        from sampo import eco
        self.task("ordinary one")
        stuck, p = self.park_stuck()
        text = f"FIX: {stuck}'s lane stopped for good, and the runner won't resume it\nlane stuck: {stuck}\n"
        cap, new = eco.capture_once(p, text, "FIX", "discovered", key=f"lane stuck: {stuck}", trigger="lane-stuck",
                                    open_only=True)
        self.assertTrue(new)
        self.assertEqual(c.find_brief(p, cap.id).status, "captured", "the capture as it stood before this fix")
        self.assertEqual(sserve._next_runnable(p, set(), set()).id, cap.id)
        self.assertEqual(c.find_brief(p, cap.id).status, "planned")

    def test_LadderCaptureRuns_a_capture_for_a_closed_stuck_task_is_not_picked(self):
        from sampo import eco
        self.task("ordinary one")
        stuck, p = self.park_stuck()
        text = f"FIX: {stuck}'s lane stopped for good\nlane stuck: {stuck}\n"
        cap, _ = eco.capture_once(p, text, "FIX", "discovered", key=f"lane stuck: {stuck}", trigger="lane-stuck",
                                  open_only=True)
        self.mark(stuck, c.find_brief(p, stuck).meta["lane"], status="dropped", dead=False)
        head = sserve._next_runnable(p, set(), set())
        self.assertFalse(head and head.id == cap.id, "a moot capture stays a capture")
        self.assertEqual(c.find_brief(p, cap.id).status, "captured")

    def test_LadderCaptureRuns_under_a_slowed_budget_the_ladder_fix_still_comes_first(self):
        self.task("ordinary one")  # a small planned task: the tier sort alone would pick it first under fit
        stuck, p = self.park_stuck()
        cap = sserve._ladder(p, c.find_brief(p, stuck), "the land parked it")
        head = sserve._next_runnable(p, set(), set(), fit=True)
        self.assertEqual(head.id, cap, "fit keeps urgent ahead of a smaller ordinary task")

    def test_LadderCaptureRuns_a_muted_lane_stuck_trigger_leaves_the_capture_a_capture(self):
        from sampo import triggers
        stuck, p = self.park_stuck()
        cap = sserve._ladder(p, c.find_brief(p, stuck), "the land parked it")
        self.assertTrue(cap)
        with open(os.path.join(p.dir, "trigger-table.json"), "w", encoding="utf-8") as f:
            json.dump({"lane-stuck": {"route": "muted"}}, f)
        self.assertEqual(triggers.row(p, "lane-stuck")["route"], "muted")
        sserve._next_runnable(p, set(), set())
        self.assertEqual(c.find_brief(p, cap).status, "captured", "a muted trigger's capture is not planned")


class OverloadReport(unittest.TestCase):
    def test_only_a_recovery_allows_a_second_spike(self):
        from sampo import cpu
        args = types.SimpleNamespace()
        samples = [(20, 8), (21, 8), None, (float("nan"), 8), (20, 8), (12, 8), (19, 8)]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(cpu, "nice0_load", side_effect=samples) as read, \
                mock.patch.object(cpu, "machine_load") as action:
            log = os.path.join(d, "run.log")
            for t in (0, 1, 59, 60, 120, 180, 240, 300, 360):
                sserve._report_overload(args, log, now=t)
            self.assertEqual(read.call_args_list, [mock.call(sample=None)] * len(samples))
            action.assert_not_called()
            lines = read_text(log).splitlines()
            self.assertEqual(len(lines), 2)
            self.assertIn("overload report-only load=20.00 cpus=8 bar=12.00", lines[0])
            self.assertIn("load=19.00", lines[1])

    def test_no_scan_no_background_sampler_and_no_renice(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d), \
                mock.patch.dict(os.environ, {"FOREMAN_HOST": ""}), mock.patch.object(c, "host_load", return_value=(20, 8)), \
                mock.patch.object(c, "niced_share", return_value=.5), mock.patch.object(c, "_runq_sample") as scan, \
                mock.patch.object(c, "_runq_refresh") as refresh, mock.patch.object(os, "setpriority") as renice:
            log = os.path.join(d, "run.log")
            sserve._report_overload(types.SimpleNamespace(), log, now=0)
            self.assertFalse(os.path.exists(log))  # only 10 of 20 units of work count
            scan.assert_not_called()
            refresh.assert_not_called()
            renice.assert_not_called()

    def test_failed_write_does_not_lose_a_spike(self):
        from sampo import cpu
        args = types.SimpleNamespace()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(cpu, "nice0_load", return_value=(20, 8)):
            log = os.path.join(d, "run.log")
            sserve._report_overload(args, d, now=0)
            sserve._report_overload(args, log, now=60)
            self.assertIn("overload report-only", read_text(log))

    def test_night_tick_logs_one_line_per_spike(self):  # T-13182: the tick logs a spike once; a recovery re-arms it
        from sampo import cpu
        p = types.SimpleNamespace(dir=None, slug="fixture")
        over = {"over": True, "load": 20, "cpus": 8, "told": "a"}
        loads = [over, over, {"over": False, "told": None}, over]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d), \
                mock.patch.object(cpu, "machine_lanes", return_value={}), mock.patch.object(cpu, "machine_load", side_effect=loads), \
                mock.patch.object(c, "load_briefs", return_value=[]):
            p.dir = d
            os.makedirs(os.path.join(d, "logs"))
            for _ in loads:
                cpu.machine_tick(p)
            lines = read_text(os.path.join(d, "logs", "run-fixture.log")).splitlines()
            self.assertEqual(len(lines), 2, lines)  # one per spike: the second tick of the first, and the one after a recovery
            self.assertIn("overload report-only (night tick)", lines[0])

    def test_the_night_ticks_line_carries_the_spikes_numbers(self):  # T-13182: the week's decision needs them
        from sampo import cpu
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d), \
                mock.patch.object(cpu, "machine_lanes", return_value={}), mock.patch.object(c, "load_briefs", return_value=[]), \
                mock.patch.object(cpu, "nice0_load", return_value=(20, 8)):
            os.makedirs(os.path.join(d, "logs"))
            cpu.machine_tick(types.SimpleNamespace(dir=d, slug="fixture"))
            self.assertIn("overload report-only (night tick) load=20.00 cpus=8 bar=12.00",
                          read_text(os.path.join(d, "logs", "run-fixture.log")))

    def test_an_unreadable_sample_does_not_end_the_night_ticks_spike(self):  # T-13182: as for a run, one line, one telling
        from sampo import cpu
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d), \
                mock.patch.object(cpu, "machine_lanes", return_value={}), mock.patch.object(c, "load_briefs", return_value=[]), \
                mock.patch.object(cpu, "nice0_load", side_effect=[(20, 8), None, (20, 8)]):
            p = types.SimpleNamespace(dir=d, slug="fixture")
            os.makedirs(os.path.join(d, "logs"))
            got = [cpu.machine_tick(p) for _ in range(3)]
            self.assertEqual([bool(g and g["tell"]) for g in got], [True, False, False])
            lines = read_text(os.path.join(d, "logs", "run-fixture.log")).splitlines()
            self.assertEqual(len(lines), 1, lines)

    def test_serve_skips_a_spike_the_night_tick_logged(self):  # T-13182: no second line for a spike the tick already logged
        from sampo import cpu
        with tempfile.TemporaryDirectory() as d:
            p = types.SimpleNamespace(dir=d, slug="fixture")
            with open(os.path.join(d, "machine_load.json"), "w") as f:
                json.dump({"told": None, "logged": True}, f)
            log = os.path.join(d, "run.log")
            with mock.patch.object(cpu, "nice0_load", return_value=(20, 8)):
                sserve._report_overload(types.SimpleNamespace(), log, now=0, p=p)
            self.assertFalse(os.path.exists(log), "the night tick logged this spike")
            with open(os.path.join(d, "machine_load.json"), "w") as f:  # the tick saw the bar clear: its flag is off
                json.dump({"told": None, "logged": False}, f)
            with mock.patch.object(cpu, "nice0_load", return_value=(20, 8)):
                sserve._report_overload(types.SimpleNamespace(), log, now=0, p=p)
            self.assertIn("overload report-only", read_text(log), "a spike the tick did not log is logged by the run")

    def test_a_spike_the_run_logged_first_is_not_logged_again_by_the_night_tick(self):  # T-13182: both orders, one line
        from sampo import cpu
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d), \
                mock.patch.object(cpu, "machine_lanes", return_value={}), mock.patch.object(c, "load_briefs", return_value=[]), \
                mock.patch.object(cpu, "machine_load", return_value={"over": True, "load": 20, "cpus": 8, "told": "a"}), \
                mock.patch.object(cpu, "nice0_load", side_effect=[(20, 8), (4, 8), (20, 8)]):
            p, args = types.SimpleNamespace(dir=d, slug="fixture"), types.SimpleNamespace()
            os.makedirs(os.path.join(d, "logs"))
            log = os.path.join(d, "logs", "run-fixture.log")
            sserve._report_overload(args, log, now=0, p=p)
            cpu.machine_tick(p)
            self.assertEqual(len(read_text(log).splitlines()), 1, read_text(log))
            with open(os.path.join(d, "machine_load.json")) as f:
                self.assertEqual(json.load(f), {"told": "a", "logged": True})
            sserve._report_overload(args, log, now=60, p=p)  # the run sees the load clear: the next spike is a new one
            with open(os.path.join(d, "machine_load.json")) as f:
                self.assertEqual(json.load(f), {"told": "a", "logged": False}, "the user's told episode is kept")
            sserve._report_overload(args, log, now=120, p=p)
            self.assertEqual(len(read_text(log).splitlines()), 2)

    def test_a_flag_left_by_ticks_that_stopped_hides_no_later_spike(self):  # T-13182
        from sampo import cpu
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d), \
                mock.patch.object(cpu, "machine_lanes", return_value={}), mock.patch.object(c, "load_briefs", return_value=[]), \
                mock.patch.object(cpu, "machine_load", return_value={"over": True, "load": 20, "cpus": 8, "told": "a"}), \
                mock.patch.object(cpu, "nice0_load", return_value=(20, 8)):
            p, path = types.SimpleNamespace(dir=d, slug="fixture"), os.path.join(d, "machine_load.json")
            os.makedirs(os.path.join(d, "logs"))
            log, old = os.path.join(d, "logs", "run-fixture.log"), time.time() - 5 * 3600
            for n, report in enumerate((lambda: sserve._report_overload(types.SimpleNamespace(), log, now=0, p=p),
                                        lambda: cpu.machine_tick(p)), 1):
                with open(path, "w") as f:
                    json.dump({"told": "a", "logged": True}, f)
                os.utime(path, (old, old))
                report()
                self.assertEqual(len(read_text(log).splitlines()) if os.path.exists(log) else 0, n)


class RunLogTimestamps(RunCase):  # T-10412: the request-to-start metric: UTC-stamped lines, a per-minute row, a status line
    STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ ")

    def scoped(self, n):
        """n tasks on disjoint files: a run with --parallel 2 takes two at once through the pool."""
        return [json.loads(self.fm("task", "new", f"Scoped {i}", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                                   "--step", "fix it", "--scope", f"z{i}.py", "--json").stdout)["id"] for i in range(n)]

    def test_every_line_a_run_prints_starts_with_a_utc_stamp(self):
        self.scoped(3)
        self.stub("claude", self.finisher)
        r = self.run_fm("--parallel", "2", check=False)
        lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
        self.assertTrue(lines, "the run printed nothing")
        bare = [l for l in lines if not self.STAMP.match(l)]
        self.assertEqual(bare, [], "a line without a UTC stamp")

    def test_the_stamp_goes_at_each_line_start_once_even_when_a_line_arrives_in_pieces(self):
        buf = io.StringIO()
        s = sserve._Stamped(buf)
        s.write("a")
        s.write("b\nc\n\nd")
        s.write("e\n")
        got = buf.getvalue().split("\n")
        self.assertEqual([self.STAMP.sub("", l) for l in got[:-1]], ["ab", "c", "", "de"])
        self.assertEqual(sum(1 for l in got if self.STAMP.match(l)), 3, "a blank line is bare; the others carry one stamp")
        self.assertEqual(got[-1], "")

    def test_a_stream_is_wrapped_once_across_nested_and_repeated_installs(self):
        raw = io.StringIO()
        with mock.patch.object(sys, "stdout", raw), mock.patch.object(sys, "stderr", io.StringIO()):
            with sserve._stamped(args=types.SimpleNamespace()):
                outer = sys.stdout
                with sserve._stamped(args=types.SimpleNamespace()):
                    self.assertIs(sys.stdout, outer, "the second install leaves the first")
                print("x")
            self.assertIs(sys.stdout, raw, "the installer restores the stream")
        self.assertEqual(len(self.STAMP.findall(raw.getvalue())), 1)

    def test_a_service_install_or_all_projects_run_is_not_stamped(self):
        raw = io.StringIO()
        with mock.patch.object(sys, "stdout", raw):
            with sserve._stamped(args=types.SimpleNamespace(service="install")):
                self.assertIs(sys.stdout, raw)
            with sserve._stamped(args=types.SimpleNamespace(all_projects=True)):
                self.assertIs(sys.stdout, raw)

    def test_a_string_exit_is_stamped_as_the_run_says_it(self):
        err = io.StringIO()
        with mock.patch.object(sys, "stdout", io.StringIO()), mock.patch.object(sys, "stderr", err):
            with self.assertRaises(SystemExit) as cm:
                with sserve._stamped(args=types.SimpleNamespace()):
                    sys.exit("fm run: stopping")
        self.assertEqual(cm.exception.code, 1)
        self.assertRegex(err.getvalue(), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ fm run: stopping\n$")

    def test_a_pool_run_appends_a_row_with_runnable_free_live_and_the_held_tally_beside_the_run_log(self):
        self.scoped(3)
        self.stub("claude", self.finisher)
        self.run_fm("--parallel", "2", check=False)
        path = os.path.join(c.state_dir(), "logs", f"run-{self.slug}.jsonl")
        self.assertEqual(path, sserve._metric_path(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))
        rows = [json.loads(l) for l in read_text(path).splitlines()]
        self.assertTrue(rows, "the first tick wrote no row")
        self.assertLessEqual(len(rows), 2, "a run of seconds writes at most the first row of its minute")
        row = rows[0]
        self.assertRegex(row["t"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        for k in ("runnable", "free", "live"):
            self.assertIn(k, row)
        self.assertIsInstance(row["held"], dict)
        self.assertEqual((row["live"], row["free"], row["runnable"]), (0, 2, 2), "the tick as it found the pool: two picked")

    def test_the_row_is_written_at_most_once_a_minute(self):
        path = os.path.join(self.tmp, "m.jsonl")
        now = [100.0]
        m = sserve._MetricLog(path, clock=lambda: now[0])
        self.assertTrue(m.row(runnable=1, free=2, live=3, held={"deps open": 1}))
        now[0] = 159.0
        self.assertFalse(m.row(runnable=9, free=9, live=9, held={}), "inside the minute: no second row")
        now[0] = 160.0
        self.assertTrue(m.row(runnable=0, free=0, live=4, held={}))
        rows = [json.loads(l) for l in read_text(path).splitlines()]
        self.assertEqual([(r["runnable"], r["free"], r["live"]) for r in rows], [(1, 2, 3), (0, 0, 4)])
        self.assertEqual(rows[0]["held"], {"deps open": 1})

    def test_a_row_that_cannot_be_written_never_stops_the_run(self):
        m = sserve._MetricLog(os.path.join(self.tmp, "no", "such", "dir", "m.jsonl"))
        self.assertFalse(m.row(runnable=1, free=1, live=0, held={}))

    def test_the_metric_file_rotates_past_its_cap(self):
        path = os.path.join(self.tmp, "m.jsonl")
        with open(path, "w") as f:
            f.write("x" * (sserve.METRIC_MAX + 1) + "\n")
        sserve._MetricLog(path).row(runnable=0, free=0, live=0, held={})
        self.assertTrue(os.path.exists(path + ".1"))
        self.assertEqual(len(read_text(path).splitlines()), 1)

    def test_the_held_back_pass_hands_back_its_tally_by_class_and_the_runnable_count(self):
        a = self.task("held by a dependency")
        b = json.loads(self.fm("task", "new", "waits", "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it",
                               "--depends", a, "--json").stdout)["id"]
        p = c.find_project(self.repo)
        out = {}
        line = sserve._held_back(p, {a}, [], None, (), out=out)
        self.assertEqual(out["tally"], {"held this run": 1, "deps open": 1}, line)  # T-9177: unscoped, named by its deps
        self.assertEqual(out["runnable"], 0, "a held or dependent task is not runnable")
        self.assertEqual(c.find_brief(p, b).status, "planned")

    def test_status_names_the_top_blocking_class_from_the_newest_rows(self):
        self.serve()
        path = os.path.join(c.state_dir(), "logs", f"run-{self.slug}.jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(json.dumps({"t": "2026-12-04T10:00:00Z", "runnable": 4, "free": 2, "live": 3,
                                "held": {"unplanned": 1, "deps open": 5}}) + "\n")
            f.write(json.dumps({"t": "2026-12-04T10:01:00Z", "runnable": None, "free": 0, "live": 5, "held": {}}) + "\n")
            f.write("{torn\n")
        out = self.serve("status").stdout
        self.assertIn("top blocking class: deps open (5)", out)
        self.assertIn("2026-12-04T10:00:00Z", out)
        unit = json.loads(self.serve("status", "--json").stdout)["units"][0]
        self.assertEqual(unit["blocking"]["class"], "deps open")
        self.assertEqual(unit["blocking"]["n"], 5)
        self.assertEqual((unit["blocking"]["free"], unit["blocking"]["live"]), (0, 5), "the newest row's counts")

    def test_status_without_a_metric_file_adds_no_line(self):
        self.serve()
        out = self.serve("status").stdout
        self.assertNotIn("blocking", out)
        self.assertIsNone(json.loads(self.serve("status", "--json").stdout)["units"][0]["blocking"])

    def test_the_running_n_at_once_line_prints_only_on_change(self):
        ids = ["T-1", "T-2"]
        line, last = sserve._at_once_line(ids, None)
        self.assertEqual(line, "running 2 at once: T-1, T-2")
        again, last = sserve._at_once_line(list(ids), last)
        self.assertIsNone(again, "the same set on the next tick says nothing")
        line, last = sserve._at_once_line(["T-1"], last)
        self.assertEqual(line, "running 1 at once: T-1")
        self.assertIsNone(sserve._at_once_line([], last)[0], "none running: nothing to say")

    def test_an_all_zero_phase_line_is_omitted(self):
        zero = dict.fromkeys(sserve.PHASES, 0.0)
        self.assertEqual(sserve.phase_summary({"T-1": zero}), "")
        self.assertEqual(sserve.phase_summary({"T-1": zero}, idle_s=5.0, slot_s=10.0), "")
        tiny = dict(zero, plan=2.0, wait=1.0)  # seconds that round to 0.0 lane-minutes: still no 'slowest: plan 0.0'
        self.assertEqual(sserve.phase_summary({"T-1": tiny}), "")
        some = dict(zero, build=120.0)
        self.assertIn("slowest: build 2.0", sserve.phase_summary({"T-1": some}))


class PlanAheadTick(RunCase):  # T-10472: a busy pool plans the next queued tasks ahead, each stamped with the trunk tip
    def setUp(self):
        super().setUp()
        for name in ("src/a.py", "src/b.py", "src/c.py"):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.p = c.find_project(self.repo)

    def heads(self, n):
        return [self.fm_json("task", "new", f"ahead {i}", "--type", "FIX", "--tier", "S", "--ac", "works",
                             "--step", "fix it")["id"] for i in range(n)], None

    def trunk(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def commit(self, name, text):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", name], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", f"touch {name}"], check=True)

    def reply(self, scopes):
        """A planning reply for each task id the prompt names, scoped as scopes says."""
        def ask(prompt):
            return json.dumps({"plans": [{"id": i, "scope": s, "verify": ["true"]}
                                         for i, s in scopes.items() if i in prompt]})
        return ask

    def ahead(self, scopes, calls, ask=None, planned=None):
        """One _plan_ahead call; planned is the run's set, shared across calls the way the pool shares it."""
        return sserve._plan_ahead(self.p, c.load_briefs(self.p), set(), planned if planned is not None else set(), set(),
                                  {}, "planned again", calls, ask=ask or self.reply(scopes))

    def test_busy_slots_plan_two_of_three_queued_tasks_and_stamp_the_trunk_tip(self):
        ids, _ = self.heads(3)
        tip = self.trunk()
        calls = [0]
        scoped = self.ahead({i: ["src/a.py"] for i in ids}, calls)
        self.assertEqual(len(scoped), sserve.PLAN_AHEAD_MAX, "two of the three queued tasks in one call")
        self.assertEqual(calls, [1], "one planning call")
        stamped = {i for i in ids if c.find_brief(self.p, i).meta.get("plan_main_tip") == tip}
        self.assertEqual(stamped, {b.id for b in scoped}, "each plan carries the trunk tip it was read on")
        waiting = [i for i in ids if i not in stamped]
        self.assertEqual(len(waiting), 1)
        self.assertFalse(c.find_brief(self.p, waiting[0]).meta.get("scope"), "the third task waits for a later call")

    def test_the_per_run_call_cap_stops_a_further_fill(self):
        ids, _ = self.heads(3)
        asked = []
        ask = self.reply({i: ["src/a.py"] for i in ids})

        def counting(prompt):
            asked.append(prompt)
            return ask(prompt)
        calls = [0]
        with mock.patch.object(sserve, "PLAN_AHEAD_CALLS", 1):
            first = self.ahead(None, calls, ask=counting)
            second = self.ahead(None, calls, ask=counting)
        self.assertEqual(len(first), sserve.PLAN_AHEAD_MAX)
        self.assertEqual(second, [], "the run's cap of one call is spent: no further fill")
        self.assertEqual(len(asked), 1, "and the model is not asked again")

    def test_a_trunk_move_over_a_planned_scope_marks_plan_refresh_and_an_unrelated_one_only_restamps(self):
        ids, _ = self.heads(3)
        scopes = {ids[0]: ["src/a.py"], ids[1]: ["src/b.py"], ids[2]: ["src/c.py"]}
        planned = set()  # the run's set: a task planned ahead is not planned again in the run, unless a refresh drops it
        self.assertEqual(len(self.ahead(scopes, [0], planned=planned)), sserve.PLAN_AHEAD_MAX)
        tip_before = self.trunk()
        self.commit("src/a.py", "x = 2\n")  # moves trunk over ids[0]'s scope only
        tip_after = self.trunk()
        self.assertNotEqual(tip_before, tip_after)
        capped = [sserve.PLAN_AHEAD_CALLS]  # the cap is spent: this tick only checks the plans it already made
        sserve._refresh_plans(self.p, c.load_briefs(self.p), planned)  # the tick's check
        self.ahead(scopes, capped, ask=lambda prompt: self.fail("no planning call on a refresh check"), planned=planned)
        hit, miss = c.find_brief(self.p, ids[0]), c.find_brief(self.p, ids[1])
        self.assertTrue(hit.meta.get("plan_refresh"), "its scope was changed on trunk: marked for a refresh")
        self.assertFalse(miss.meta.get("plan_refresh"), "its scope was not changed: no refresh")
        self.assertEqual(miss.meta.get("plan_main_tip"), tip_after, "and its stamp moves to the trunk it was checked on")
        self.assertFalse(hit.meta.get("scope"), "the stale plan's scope is dropped: it is read again, not built on")
        replanned = self.ahead({ids[0]: ["src/a.py"]}, [0], planned=planned)  # the next call reads the refreshed task again
        self.assertEqual([b.id for b in replanned], [ids[0]], "the refreshed task is planned again in this run")
        again = c.find_brief(self.p, ids[0])
        self.assertFalse(again.meta.get("plan_refresh"), "a new plan spends the refresh mark")
        self.assertEqual(again.meta.get("plan_main_tip"), tip_after, "and is stamped with the trunk it was read on")

    def test_a_stale_plan_is_refreshed_before_a_free_slot_can_start_it(self):
        ids, _ = self.heads(2)
        planned = set()
        self.ahead({ids[0]: ["src/a.py"], ids[1]: ["src/b.py"]}, [0], planned=planned)
        self.commit("src/a.py", "x = 2\n")  # trunk moves over ids[0]'s planned scope, and no busy-slot planning runs
        every = sserve._refresh_plans(self.p, c.load_briefs(self.p), planned)  # the tick's check, before any slot takes a head
        head = c.find_brief(self.p, ids[0])
        self.assertEqual(sserve._batch(self.p, head, set(), 1, []), [], "a stale plan is not started by a free slot")
        self.assertIn(ids[0], {b.id for b in every if b.meta.get("plan_refresh")})
        self.assertNotIn(ids[0], planned, "and the task is planned again this run")


class StalledLaneResumed(LaneResume):  # T-11406: a stalled lane whose builder is gone is taken back by the runner's pass
    def test_a_stalled_lane_with_no_builder_is_taken_back_by_the_runner_pass(self):
        tid = self.task("stalled, its builder gone")
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        self.mark(tid, path, status="active")  # its builder returned with no commit past its base, and its process is gone
        os.environ["FM_STALL_MIN"] = "0.02"  # ~1 s: the lane is past the stall limit
        self.addCleanup(os.environ.pop, "FM_STALL_MIN", None)
        time.sleep(2)
        p = c.find_project(self.repo)
        got = sserve._kept_lanes(p, set())
        self.assertEqual([(b.id, lane) for b, lane in got], [(tid, path)], "no lead step: the runner takes the lane back")
        b = c.find_brief(p, tid)  # the pool's start: the task is active and its lane is the run's, so a builder is launched
        self.assertEqual((b.status, b.meta.get("run_kept")), ("active", path), "the builder is handed this lane")

    def test_a_stalled_lane_with_uncommitted_work_is_not_taken_before_the_orphan_quiet_bar(self):
        tid = self.task("stalled, dirty, its builder gone")
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, "half.txt"), "w") as f:  # uncommitted work a person or a builder may still be at
            f.write("x\n")
        self.mark(tid, path, status="active")
        os.environ["FM_STALL_MIN"] = "0.02"  # past the stall limit, far short of ORPHAN_QUIET_S
        self.addCleanup(os.environ.pop, "FM_STALL_MIN", None)
        time.sleep(2)
        self.assertEqual(sserve._kept_lanes(c.find_project(self.repo), set()), [],
                         "dirty work waits for the orphan quiet bar, not the stall limit")
        self.assertTrue(os.path.exists(os.path.join(path, "half.txt")))

    def test_a_closed_task_with_unlanded_commits_is_reported_and_never_given_a_builder(self):
        from sampo import lanes as slanes
        tid, path = self.lane("closed, its commit not on trunk")
        self.mark(tid, path, status="done")
        p = c.find_project(self.repo)
        # T-11482: its builder returned (mark stamps builder_returned), so the land takes it: awaiting-land, never unlanded
        # (the unlanded verdict for a lane whose builder did not return is test_lanes' T-11406 cases)
        self.assertEqual([(t, v) for t, v, _ in slanes.sort_leftovers(p)], [(tid, "awaiting-land")], "said, not hidden")
        self.assertNotIn("leftover_unlanded", c.find_brief(p, tid).meta, "no unlanded record for a returned lane")
        self.assertEqual(c.find_brief(p, tid).status, "done")
        self.assertEqual(sserve._kept_lanes(p, set()), [], "a closed task gets no builder: its lane is for the land")


class CommitmentBatch(ForemanTestCase):  # T-12175 review: the runner's pick takes a broken commitment's task first (serve._batch)
    def setUp(self):
        super().setUp()
        self.fm("init")
        sserve.LANE_FILES.clear()

    def task(self, title, scope):
        return json.loads(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--scope", scope, "--ac",
                                  "ok :: true", "--step", "a", "--json").stdout)["id"]

    def test_pick_orders_once_and_skips_expensive_checks_on_empty_plans(self):
        ids = [self.task("incomplete", "a.txt"), self.task("no steps", "b.txt"), self.task("ready", "c.txt")]
        p = c.find_project(self.repo)
        for tid, section in zip(ids, ("Acceptance criteria", "Steps")):
            b = c.find_brief(p, tid)
            b.set_section(section, "")
            c.save_brief(p, b)
        with mock.patch.object(c, "order_queue", wraps=c.order_queue) as sort, \
                mock.patch.object(sserve, "_gate_deps", wraps=sserve._gate_deps) as deps, \
                mock.patch.object(sserve, "_lane_gaps", wraps=sserve._lane_gaps) as gaps:
            batch = sserve._batch(p, None, set(), 2, [])
        self.assertEqual([b.id for b in batch], ids[2:])
        self.assertEqual(sort.call_count, 1)
        for check in (deps, gaps):
            self.assertEqual([call.args[0 if check is deps else 1].id for call in check.call_args_list], ids[2:])

    def test_a_broken_commitments_task_is_the_first_pick_of_the_batch(self):
        from sampo import commitments
        first = self.task("first queued", "a.txt")
        promised = self.task("the promised one", "b.txt")
        p = c.find_project(self.repo)
        commitments.stop_hold(p, "sess-batch", f"Done. I'll finish {promised} next.", c.load_briefs(p),
                              now=c.parse_ts("2026-12-09T10:00:00Z"))
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T10:30:00Z"}):
            self.assertEqual([b.id for b in sserve._batch(p, None, set(), 1, [])], [first], "open: queued order holds")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-12-09T13:00:00Z"}):
            self.assertEqual([b.id for b in sserve._batch(p, None, set(), 1, [])], [promised],
                             "broken: the promised task is picked before the queued one")


class ClosePass(ServeCase):  # T-12456: a backlog of merged-and-open lanes starts one closes-only land, when no land runs
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        for state in (sserve._close_land_read, sserve._close_land_at):
            state.clear()
            self.addCleanup(state.clear)

    def start(self, merged, landing=False, now=0.0):
        """The pool's start with `merged` lanes merged on trunk and open, at `now` seconds; returns the argv of each land it would start."""
        from sampo import lanes as slanes
        from sampo import train
        with mock.patch.object(sserve.subprocess, "Popen") as popen, \
                mock.patch.object(train, "landing", lambda p: landing), mock.patch.object(train, "keeping", lambda p: False), \
                mock.patch.object(slanes, "_merged_among", lambda main, ids, strict=False: set(merged)):
            sserve._start_close_land(self.p, now=now)
        return [call.args[0] for call in popen.call_args_list]

    def test_close_pass_a_backlog_that_a_land_did_not_shrink_is_tried_again_only_each_hour(self):
        fifty = [f"T-{i}" for i in range(50)]
        self.assertEqual(len(self.start(fifty, now=0.0)), 1)
        self.assertEqual(self.start(fifty, now=900.0), [], "the same backlog a read later: an hour before the next start")
        self.assertEqual(len(self.start(fifty, now=sserve.CLOSE_LAND_STUCK_S)), 1)
        self.assertEqual(len(self.start(fifty[:45], now=sserve.CLOSE_LAND_STUCK_S + 900)), 1, "a backlog that shrank starts at once")

    def test_close_pass_starts_none_while_a_closes_only_land_waits(self):  # T-14251: its land lock is free then
        from sampo import train
        with c.lock(os.path.join(self.p.dir, train.MERGED_LOCK), timeout=1):
            self.assertEqual(self.start([f"T-{i}" for i in range(sserve.CLOSE_BACKLOG + 5)]), [])
        self.assertEqual(len(self.start([f"T-{i}" for i in range(sserve.CLOSE_BACKLOG + 5)], now=sserve.CLOSE_LAND_EVERY_S)), 1)

    def test_close_pass_a_backlog_over_the_threshold_starts_one_closes_only_land(self):
        argv = self.start([f"T-{i}" for i in range(sserve.CLOSE_BACKLOG + 1)])
        self.assertEqual(len(argv), 1, argv)
        self.assertEqual(argv[0][1:], [sserve.FM_BIN, "lane", "land", "--merged"], "closes only: no trains, no --first")

    def test_close_pass_waits_for_the_detached_process_off_the_picker_thread(self):
        from sampo import lanes
        from sampo import train
        merged = {f"T-{i}" for i in range(sserve.CLOSE_BACKLOG + 1)}
        with mock.patch.object(sserve.subprocess, "Popen") as launch, \
                mock.patch.object(train, "landing", return_value=False), \
                mock.patch.object(train, "keeping", return_value=False), \
                mock.patch.object(lanes, "_merged_among", return_value=merged), \
                mock.patch.object(c, "reap_later") as reap:
            self.assertTrue(sserve._start_close_land(self.p, now=0))
            self.assertFalse(sserve._start_close_land(self.p, now=1))
            reap.assert_called_once_with(launch.return_value)
            launch.return_value.wait.assert_not_called()

    def test_close_pass_a_backlog_at_the_threshold_starts_no_land(self):
        self.assertEqual(self.start([f"T-{i}" for i in range(sserve.CLOSE_BACKLOG)]), [])

    def test_close_pass_no_second_land_starts_while_one_runs(self):
        self.assertEqual(self.start([f"T-{i}" for i in range(50)], landing=True), [])

    def test_close_pass_the_start_is_rate_limited_to_one_per_interval(self):
        many = [f"T-{i}" for i in range(50)]
        self.assertEqual(len(self.start(many)), 1)
        self.assertEqual(self.start(many), [], "the next pass within CLOSE_LAND_EVERY_S starts none")


class FoldedProof(RunCase):
    rows = [("T-8011", "captured", "write setup guide"), ("T-8012", "planned", "test setup example")]
    checks = ("test -f README.md", "grep -q Setup README.md")

    def host(self, *, focus=False, sep=" • "):
        p = c.find_project(self.repo)
        c.write_atomic(os.path.join(p.dir, "run.require-proof"), "1")
        tid = self.task("Complete setup and test its example")
        if focus:
            self.fm("focus", tid)
            self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        b = c.find_brief(p, tid)
        b.set_section("Raw request", consolidated(self.rows, sep))
        c.save_brief(p, b)
        return p, c.find_brief(p, tid)

    def test_a_generic_pass_cannot_finish_two_consolidated_requests(self):
        p, b = self.host(focus=True)
        result = self.fm("task", "finish", b.id, "--run", self.checks[0], "--audit", "reviewed", check=False)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("T-8011", result.stderr)
        self.assertIn("T-8012", result.stderr)
        self.assertNotEqual(c.find_brief(p, b.id).status, "done")

    def test_a_blanket_finish_check_cannot_supply_undeclared_member_checks(self):
        p, b = self.host(focus=True)
        b.clear_section("Acceptance criteria")
        for tid, _, title in self.rows:
            b.add_ac(f"{tid}: {title}")
        c.save_brief(p, b)
        result = self.fm("task", "finish", b.id, "--run", self.checks[0], "--audit", "reviewed", check=False)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("T-8012", result.stderr)
        self.assertFalse(c.find_brief(p, b.id).evidence())

    def test_finish_with_two_bound_checks_proves_the_host_once(self):
        p, b = self.host()
        b.clear_section("Acceptance criteria")
        for (tid, _, title), check in zip(self.rows, self.checks):
            b.add_ac(f"{tid}: {title}", check)
        c.save_brief(p, b)
        self.fm("focus", b.id)
        self.fm("task", "set", b.id, "--section", "Regression test", "--text", "none: fixture")
        c.write_atomic(os.path.join(self.repo, "README.md"), "# Setup\n")
        self.fm("task", "finish", b.id, "--audit", "reviewed")
        saved = c.find_brief(p, b.id)
        self.assertEqual(saved.status, "done")
        self.assertEqual(scli._proven_members(saved, *scli._recorded_checks(saved)), {"T-8011", "T-8012"})

    def test_a_later_request_and_a_done_in_transfer_retain_the_originals(self):
        p, b = self.host()
        b.set_section("Raw request", b.section("Raw request").rstrip() + "\n\nAlso asked (T-1111, done here):\n> more")
        other = c.find_brief(p, self.task("A different host"))
        other.add_evidence(self.checks[0], "exit 0", ran=True)
        other.add_ac(f"{b.id}: close the group", self.checks[0])
        with self.assertRaisesRegex(c.PolicyError, "T-8012"):
            scli._proof_required(p, other, folded=b)
        self.assertEqual(c.folded_members(b), ("T-8011", "T-8012"))

    def test_only_the_members_own_current_passing_checks_count(self):
        p, b = self.host(sep="\n> ")
        b.clear_section("Acceptance criteria")
        for (tid, _, title), check in zip(self.rows, self.checks):
            b.add_ac(f"{tid}: {title}", check)
        b.add_evidence(self.checks[0], "exit 0", ran=True, tree="abc1234")
        b.add_evidence(self.checks[1], "exit 0", ran=True, tree="def5678")
        with self.assertRaisesRegex(c.PolicyError, "T-8012"):
            scli._proof_required(p, b, tree="abc1234")
        b.add_evidence(self.checks[1], "exit 0", ran=True, tree="abc1234")
        scli._proof_required(p, b, tree="abc1234")
        b.add_evidence(self.checks[1], "exit 1", ran=True, tree="abc1234")
        with self.assertRaisesRegex(c.PolicyError, "T-8012"):
            scli._proof_required(p, b, tree="abc1234")

    def test_the_planner_reserves_answer_room_for_every_missing_folded_check(self):
        from sampo import models
        p, first = self.host()
        _, second = self.host(sep="\n> ")
        group = [first, second]
        for b in group:
            b.clear_section("Acceptance criteria")
            b.set_section("Raw request", consolidated([(f"T-{8100 + i}", "planned", "check the example")
                                                        for i in range(8)]))
        with mock.patch.object(sserve, "_planning_profile", return_value={"served": 4096}), \
                mock.patch.object(models, "fit_output", return_value=1200):
            self.assertEqual(sserve._fit_fill_group(p, group, "fast"), [first])
            for b in group:
                for i in range(7):
                    b.add_ac(f"T-{8100 + i}: keep existing tests", f"test -f example{i}.txt")
            self.assertEqual(sserve._fit_fill_group(p, group, "fast"), group)

    def test_the_fill_names_each_original_and_preserves_existing_checks(self):
        p, b = self.host()
        b.clear_section("Acceptance criteria")
        b.add_ac("T-8011: write setup guide", self.checks[0])
        c.save_brief(p, b)
        got = sserve._fill_entry(p, b, "fast")
        self.assertIsNotNone(got)
        entry, fields = got
        self.assertEqual(fields, ["criteria"])
        self.assertTrue(any(row.startswith("T-8012: ") and c.TODO_MARK in row for row in entry["criteria"]))
        self.assertFalse(any(row.startswith("T-8011: ") and c.TODO_MARK in row for row in entry["criteria"]))
        def reply(prompt):
            self.assertIn("T-8012: ", prompt)
            return json.dumps({"plans": [{"id": b.id, "criteria": ["T-8012: test setup example :: grep -q Setup README.md"]}]})
        written, refused = sserve._fill_write(p, [b], reply, "fast", [])
        self.assertEqual(written, {b.id}, refused)
        saved = c.find_brief(p, b.id)
        self.assertEqual(c.plan_gaps(saved, "fast", p.root), [])
        self.assertEqual([cmd for _, cmd in saved.verify_cmds()], list(self.checks))


class CurrentWorkerProof(RunCase):
    def test_reaudit_after_an_edit_does_not_refresh_the_machine_check(self):
        from pathlib import Path
        p = c.find_project(self.repo)
        Path(p.dir, "run.require-proof").touch()
        tid = self.task("Check the value")
        self.fm("focus", tid)
        src = Path(self.repo, "value.txt")
        src.write_text("ok")
        cmd = "grep -qx ok value.txt"
        self.fm("task", "evidence", tid, "--step", "1", "--run", cmd)
        self.fm("task", "step", tid, "done", "1")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "read", "ok")
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        src.write_text("wrong")
        self.fm("task", "audit", tid, "self", "read", "ok")
        close = self.fm("task", "done", tid, check=False)
        self.assertNotEqual(close.returncode, 0, "the only check passed on a different tree")
        self.assertIn("passing recorded check", close.stderr)
        self.assertNotEqual(c.find_brief(p, tid).status, "done")
        src.write_text("ok\n")
        self.fm("task", "evidence", tid, "--run", cmd)
        self.fm("task", "audit", tid, "self", "read", "ok")
        self.fm("task", "done", tid)
        self.assertEqual(c.find_brief(p, tid).status, "done")

    def test_strict_finish_rejects_a_failed_check_behind_a_successful_tail(self):
        p = c.find_project(self.repo)
        c.write_atomic(os.path.join(p.dir, "run.require-proof"), "1")
        tid = self.task("Exercise pipeline")
        self.fm("focus", tid)
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        check = "test -f required.txt | tail -1"
        bad = self.fm("task", "finish", tid, "--run", check, "--audit", "reviewed", check=False)
        self.assertNotEqual(bad.returncode, 0, bad.stdout)
        self.assertIn("exit 1", bad.stderr)
        self.assertNotEqual(c.find_brief(p, tid).status, "done")
        c.write_atomic(os.path.join(self.repo, "required.txt"), "ready")
        self.fm("task", "finish", tid, "--run", check, "--audit", "reviewed")
        self.assertEqual(c.find_brief(p, tid).status, "done")

    def test_strict_finish_needs_the_device_check_to_run(self):
        p = c.find_project(self.repo)
        c.write_atomic(os.path.join(p.dir, "run.require-proof"), "1")
        tid = self.task("Exercise device")
        self.fm("focus", tid)
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        c.write_atomic(os.path.join(self.repo, "test_device.py"),
                       "import os, unittest\nclass Hardware(unittest.TestCase):\n"
                       "    def test_control(self): self.assertTrue(True)\n"
                       "    def test_device(self):\n"
                       "        if not os.path.isfile('device.txt'): self.skipTest('missing device')\n")
        args = ("task", "finish", tid, "--run", "python3 -m unittest test_device", "--audit", "reviewed")
        bad = self.fm(*args, check=False)
        self.assertNotEqual(bad.returncode, 0, bad.stdout)
        self.assertIn("partial tests", bad.stdout + bad.stderr)
        self.assertNotEqual(c.find_brief(p, tid).status, "done")
        c.write_atomic(os.path.join(self.repo, "device.txt"), "ready")
        self.fm(*args)
        self.assertEqual(c.find_brief(p, tid).status, "done")

    def test_finish_cannot_turn_an_empty_test_run_into_a_reused_green(self):
        p = c.find_project(self.repo)
        c.write_atomic(os.path.join(p.dir, "run.require-proof"), "1")
        tid = self.task("Select an actual test")
        self.fm("focus", tid)
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        cmd = "python3 -m unittest discover -s . -p test_nothing_here.py"
        # Legacy evidence predates the runner's explicit conversion of empty successes to exit 5.
        b = c.find_brief(p, tid)
        b.add_evidence(cmd, "exit 0 · Ran 0 tests / OK", ran=True, tree=c.worktree_id(p.root), world=c.world(p.root)[0])
        c.save_brief(p, b)
        self.assertIn("Ran 0 tests", "\n".join(c.find_brief(p, tid).evidence()))
        result = self.fm("task", "finish", tid, "--run", cmd, "--audit", "reviewed", check=False)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotEqual(c.find_brief(p, tid).status, "done")


class Scopeless(RunCase):
    def test_scopeless_large_uses_tracked_names_without_approval_or_a_scope_waiver(self):
        p = c.find_project(self.repo)
        tid = self.task("repair README.md")
        b = c.find_brief(p, tid)
        b.meta.update(tier="L")
        c.save_brief(p, b)
        sserve._fill_scopes(p, [b], set(), set())
        updated = c.find_brief(p, tid)
        self.assertEqual(updated.meta.get("scope"), ["README.md"])
        self.assertEqual(c.stated_scope(updated), [])
        self.assertFalse(updated.meta.get("approved"))
        self.assertEqual(updated.tier, "L")

    def test_scopeless_refusals_name_the_cause_without_echoing_candidates_or_bypassing_escalation(self):
        p = c.find_project(self.repo)
        tid = self.task("repair README.md")
        for reply, cause in [(None, "task absent"), ({"scope": ["private"]}, "no candidate matched"),
                             ({"scope": ["removed"]}, "missing from checkout")]:
            why = sserve._written_plan(p, c.find_brief(p, tid), reply, {"removed"})
            self.assertIn(cause, why)
            self.assertIn(cause, c.find_brief(p, tid).section("Log"))
        b = c.find_brief(p, tid)
        self.assertNotIn("private", b.section("Log"))
        self.assertEqual(sserve._fill_failures(b), 3)
        sserve._fill_scopes(p, [b], set(), set())
        self.assertFalse(c.find_brief(p, tid).meta.get("scope"))

    def test_scopeless_warning_counts_only_planned_builder_tiers_and_explains_batch_holds(self):
        p = c.find_project(self.repo)
        rows = [c.find_brief(p, self.task(f"repair {i}")) for i in range(11)]
        with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            told = set()
            for _ in range(2):
                sserve._fill_scopes(p, rows, set(), told)
        self.assertEqual(err.getvalue().count("no scope derived"), 1)
        self.assertIn("5 left out", err.getvalue())
        rows[1].meta["batched_in"] = rows[0].id
        rows[-1].meta["tier"] = "XL"
        self.assertNotIn("planned tasks have no scope", c.next_for(p, rows, checks=False)[2])
        rows[-1].meta["tier"] = "L"
        self.assertIn("11 planned tasks have no scope (1 held by open batches)", c.next_for(p, rows, checks=False)[2])


class AimdWidthCase(unittest.TestCase):  # T-8897: the AIMD width for lane intake: +1 per landed lane, halved on misses
    def test_aimd_width_starts_at_the_cap_so_a_healthy_run_is_unchanged(self):
        self.assertEqual(sserve.AimdWidth(cap=3).width, 3)

    def test_aimd_width_grows_one_per_landed_lane_up_to_its_cap(self):
        w = sserve.AimdWidth(cap=3)
        for _ in range(3):
            w.missed()  # three misses in the window halve it to the floor
        self.assertEqual(w.width, 1)
        self.assertEqual([w.landed(), w.landed()], [2, 3])
        self.assertEqual(w.landed(), 3, "never above the cap")

    def test_aimd_width_recap_adds_a_raised_cap_and_cuts_a_lowered_one(self):  # T-8897 review
        w = sserve.AimdWidth(cap=2)
        self.assertEqual(w.recap(4), 4, "a raised cap adds its new lanes to the width")
        self.assertEqual(w.recap(3), 3, "a cut takes the width down to the cap")
        self.assertEqual(w.recap(0), 1, "never below one lane")

    def test_aimd_width_halves_once_the_window_holds_the_bound_of_misses(self):
        w = sserve.AimdWidth(cap=8, window=6, bound=3)
        w.missed()
        w.missed()
        self.assertEqual(w.width, 8, "two misses are below the bound: no halving yet")
        w.missed()
        self.assertEqual(w.width, 4, "the third miss in the window halves the width")

    def test_aimd_width_halves_once_per_streak_not_once_per_later_miss(self):
        w = sserve.AimdWidth(cap=8, window=6, bound=3)
        for _ in range(3):
            w.missed()
        self.assertEqual(w.width, 4)
        w.missed()
        self.assertEqual(w.width, 4, "the window restarted at the halving: one more miss waits for the bound again")

    def test_aimd_width_never_goes_below_its_floor(self):
        w = sserve.AimdWidth(cap=8, floor=2, window=3, bound=2)
        for _ in range(40):
            w.missed()
        self.assertEqual(w.width, 2, "the floor holds however long the streak runs")
        self.assertEqual(sserve.AimdWidth(cap=1, floor=5).width, 1, "a floor above the cap is the cap")

    def test_aimd_width_window_slides_so_old_misses_stop_counting(self):
        w = sserve.AimdWidth(cap=8, window=3, bound=2)
        w.missed()
        w.landed()
        w.landed()  # the first miss has left the window of three
        w.missed()
        self.assertEqual(w.width, 8, "one miss in the last three outcomes is below the bound of two")


class AimdWidthPool(ReexecCase):  # T-8897: the pool starts no more lanes than the AIMD width allows
    def setUp(self):
        super().setUp()
        # the stub's "end" is written by a trap, so a session the watcher stops once its task is done still logs its end
        # (the peak counts start and end lines in order: without the trap a killed session never ends in the log)
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n'
                            f"trap 'echo \"end $t\" >> {self.log}' EXIT\ntrap 'exit 1' TERM\n"
                            f'{fm} focus $t >/dev/null\necho "$t" > "work-$t.txt"\nsleep 1\n'
                            f'{AS_LEAD}{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n')

    def test_aimd_width_pool_a_clean_run_keeps_the_full_width(self):
        for i in (1, 2, 3):
            self.task(f"job {i}", f"work-T-000{i}.txt")
        finished, out = self.pool(self.merging(), n=3, left=3)
        self.assertEqual(finished, 3)
        self.assertEqual(self.peak(), 3, "a clean run starts the full width at once")
        self.assertNotIn("lane intake width", out)

    def parks(self):
        """A merge stand-in that parks every lane: kept, not landed (a miss for the intake width)."""
        def kept(p, tid, path, timing=None):
            with open(self.log, "a") as f:
                f.write(f"merge-start {tid}\n")
                f.write(f"merge-end {tid}\n")
            return f"kept in {path}: red"
        return kept

    def test_aimd_width_pool_a_halved_width_starts_one_lane_at_a_time(self):
        for i in (1, 2, 3):
            self.task(f"job {i}", f"work-T-000{i}.txt")
        aimd = sserve.AimdWidth(cap=3)
        for _ in range(3):
            aimd.missed()  # a miss streak: the width is the floor, 1
        self.pool(self.parks(), n=3, left=3, aimd=aimd)  # every merge parks, so the width stays at the floor
        self.assertEqual(self.peak(), 1, f"the pool starts no more lanes than the AIMD width allows: {self.events()}")
        self.assertEqual(len([ln for ln in self.events() if ln.startswith("start ")]), 3, "each task still got a session")

    def test_aimd_width_pool_a_miss_streak_halves_the_width_and_says_so(self):
        for i in range(1, 7):
            self.task(f"job {i}", f"work-T-{i:04d}.txt")
        finished, out = self.pool(self.parks(), n=3, left=6)
        self.assertEqual(finished, 0, "kept lanes are not landed")
        self.assertIn("lane intake width 3 -> 1", out, "the width halves once the bound of misses is in the window")

    def test_aimd_width_pool_a_wait_is_not_a_miss(self):  # T-8897 review: a lane waiting for its train narrows nothing
        for i in range(1, 7):
            self.task(f"job {i}", f"work-T-{i:04d}.txt")

        def waits(p, tid, path, timing=None):
            with open(self.log, "a") as f:
                f.write(f"merge-start {tid}\n")
                f.write(f"merge-end {tid}\n")
            return sserve._Wait(f"kept in {path}: awaiting the configured integration train")
        finished, out = self.pool(waits, n=3, left=6)
        self.assertEqual(finished, 0)
        self.assertNotIn("lane intake width", out, "six waiting lanes are not six misses: the width stays at the cap")


class LaneStartPhases(ServeCase):  # T-14062: each lane start logs how long its new, claim and start phases took
    def test_each_phase_of_a_lane_start_logs_its_seconds_once(self):
        p = c.find_project(self.repo)
        tid = json.loads(self.fm("task", "new", "Timed start", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                 "--step", "fix it", "--scope", "t.py", "--json").stdout)["id"]
        b = c.find_brief(p, tid)
        made = subprocess.CompletedProcess([], 0, stdout=json.dumps({"path": "/lanes/x"}), stderr="")
        with mock.patch.object(sserve, "_new_lane", return_value=made), \
                mock.patch.object(sserve, "_claim_lane", return_value=("token", "", "")), \
                mock.patch.object(sserve, "_start_in_lane", return_value=("", "")), \
                mock.patch("sampo.lanes.queue_pressure", return_value=""), \
                mock.patch.object(c, "log_event") as log:
            sserve._lane_start_work(p, b, None, lambda path, tid: False)
        logged = [x for x in log.call_args_list if x.args[1:2] == ("lane_start_phases",)]
        self.assertEqual(len(logged), 1, log.call_args_list)
        self.assertEqual(set(logged[0].kwargs["data"]), {"new", "claim", "start"})
        self.assertTrue(all(isinstance(v, float) and v >= 0 for v in logged[0].kwargs["data"].values()))


class PoolFixReview(ServeCase):  # review of T-1821, T-6823, T-10424, T-14062: one failed write, lookup or timing row ends no pool
    def new_task(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", "t.py", "--json").stdout)["id"]

    def test_a_busy_lock_when_the_soft_stop_note_is_written_keeps_the_pool_going(self):  # T-10424 review
        p = c.find_project(self.repo)
        tid = self.new_task("Soft stop note busy")
        err = io.StringIO()
        with mock.patch("sampo.lanes._wip_save", return_value=""), \
                mock.patch("sampo.cli.mutate", side_effect=c.LockTimeout("busy")), contextlib.redirect_stderr(err):
            self.assertEqual(sserve._soft_stop(p, tid, "/lanes/x", 10, "output"), "")
        self.assertIn("soft-stop note not saved", err.getvalue())

    def test_a_busy_ledger_on_the_timing_row_keeps_the_claim_of_the_start(self):  # T-14062 review
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.new_task("Timed start busy"))
        made = subprocess.CompletedProcess([], 0, stdout=json.dumps({"path": "/lanes/x"}), stderr="")
        with mock.patch.object(sserve, "_new_lane", return_value=made), \
                mock.patch.object(sserve, "_claim_lane", return_value=("token", "", "")), \
                mock.patch.object(sserve, "_start_in_lane", return_value=("", "")), \
                mock.patch("sampo.lanes.queue_pressure", return_value=""), \
                mock.patch.object(c, "log_event", side_effect=c.LockTimeout("busy")):
            got = sserve._lane_start_work(p, b, None, lambda path, tid: False)
        self.assertEqual(got, (made, "/lanes/x", "", "", "token"), "the start's tuple, claim included, is returned")

    def test_a_unit_lookup_that_raises_still_stops_every_session(self):  # T-1821 review
        with mock.patch("sampo.session.sessions", return_value=[{"id": "S1", "status": "running", "pid": 1}]), \
                mock.patch("sampo.session.stop") as stop, \
                mock.patch.object(sserve, "run_units", side_effect=c.PolicyError("no HOME for the unit folder")):
            sserve.panic_stop()
        stop.assert_called_once_with("S1")

    def test_a_plain_text_limit_on_the_last_line_of_a_failed_pool_child_is_a_limit(self):  # T-6823 review
        hit = sserve._pool_limit_hit
        self.assertTrue(hit("doing work\nYou've hit your usage limit\n", 1))
        self.assertFalse(hit("doing work\nYou've hit your usage limit\n", 0), "a zero exit is no limit")
        self.assertTrue(hit('{"type": "result", "is_error": true, "result": "You\'ve hit your usage limit"}\n', 1))
        self.assertFalse(hit('{"type": "result", "is_error": false, "result": "You\'ve hit your usage limit"}\n', 1))
        self.assertFalse(hit("x\n" + "a" * 400 + " You've hit your usage limit\n", 1), "a long log line is no limit")

    def test_a_pool_session_is_told_the_soft_share_of_its_limit(self):  # T-10424 review
        b = types.SimpleNamespace(id="T-1", meta={"run_kept": "/lanes/x"})
        with mock.patch("sampo.lanes.resume_uses", return_value=0), mock.patch("sampo.lanes.resume_limit", return_value=3):
            text = sserve._recovery_budget(b, types.SimpleNamespace(timeout=10))
        self.assertIn("Limit from launch 450 seconds", text, "the soft stop comes at 75% of the 10-minute cap")


class RunUnitSampo(ServeCase):  # T-7977: the sampo a run unit needs is found on the PATH the unit gets; panic stops what systemd lists
    def sampo_in(self, folder):
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "sampo")
        with open(path, "w") as f:
            f.write("#!/bin/sh\n")
        os.chmod(path, 0o755)
        return folder

    def test_T7977_a_sampo_found_only_in_a_relative_or_project_folder_is_refused_and_no_unit_is_written(self):
        p = c.find_project(self.repo)
        inside = self.sampo_in(os.path.join(self.repo, "tools"))  # a repo's own bin would run its code at every start
        for path in (inside, "relative-bin"):
            with mock.patch.dict(os.environ, {"PATH": path}), mock.patch.object(sserve, "trusted", return_value=True), \
                    mock.patch.object(sserve, "_sandbox_available", return_value=True), \
                    self.assertRaisesRegex(c.PolicyError, "needs sampo on this shell's PATH"):
                sserve.run_service_on(p, [])
            self.assertFalse(os.path.exists(sserve._run_unit_path(p.slug)), path)

    def test_T7977_without_systemd_the_error_names_the_run_service(self):
        with mock.patch.object(sserve.subprocess, "run", side_effect=FileNotFoundError("systemctl")), \
                self.assertRaises(c.PolicyError) as ctx:
            sserve._systemctl("daemon-reload", feature="sampo run --service")
        self.assertIn("sampo run --service needs systemd --user", str(ctx.exception))

    def test_T7977_panic_stop_stops_a_run_unit_only_systemd_lists(self):
        listed = os.path.join(self.tmp, "xdg", "systemd", "user", "foreman-run-zz.service")  # T-12681: only a systemd user folder is read
        os.makedirs(os.path.dirname(listed))
        with open(listed, "w") as f:
            f.write(sserve.RUN_MARK + "\n" + sserve.HOME_TAG + c.foreman_home() + "\n")
        with mock.patch.object(sserve, "_listed", side_effect=lambda pat: ["foreman-run-zz.service"] if "run" in pat else []), \
                mock.patch.object(sserve, "_fragment", return_value=listed), mock.patch.object(sserve, "_run_stop") as stop_run:
            sserve.panic_stop()
        stop_run.assert_any_call("zz")


class RunUnitRollback(ServeCase):  # T-8411: a control character in the Sampo home is refused; a failed enable leaves nothing behind
    def test_T8411_a_newline_in_the_sampo_home_is_refused_before_any_unit_is_written(self):
        p = c.find_project(self.repo)
        with mock.patch.object(c, "foreman_home", return_value="/tmp/home\nExecStart=/bin/evil"):
            with self.assertRaises(c.PolicyError):
                sserve._run_unit_text(p, [])
            with self.assertRaises(c.PolicyError):
                sserve.unit_text(p, "")

    def test_T8411_a_failed_enable_disables_the_unit_it_wrote_and_removes_its_link(self):
        p = c.find_project(self.repo)
        self.stub("systemctl", 'if [ "$2" = enable ]; then exit 1; fi\n')
        self.stub("sampo", "exit 0\n")
        with mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ["PATH"]}), \
                mock.patch.object(sserve, "trusted", return_value=True), \
                mock.patch.object(sserve, "_sandbox_available", return_value=True), self.assertRaisesRegex(c.PolicyError, "enable"):
            sserve.run_service_on(p, [])
        self.assertIn(f"disable --now foreman-run-{p.slug}.service", read_text(self.calls))
        self.assertFalse(os.path.exists(sserve._run_unit_path(p.slug)))

    def test_T7293_of_two_service_on_calls_at_once_one_starts_the_unit_and_the_other_is_told(self):
        p = c.find_project(self.repo)
        up = os.path.join(self.tmp, "unit-is-up")
        self.stub("systemctl", f'case "$2" in enable) sleep 0.5; touch {up};; is-active) [ -e {up} ] && echo active || echo inactive;; esac\n')
        self.stub("sampo", "exit 0\n")
        said = []

        def on():
            try:
                sserve.run_service_on(p, [])
                said.append("on")
            except c.PolicyError as e:
                said.append(str(e))
        with mock.patch.dict(os.environ, self.env()), mock.patch.object(sserve, "trusted", return_value=True), \
                mock.patch.object(sserve, "_sandbox_available", return_value=True):
            both = [threading.Thread(target=on) for _ in range(2)]
            for t in both:
                t.start()
            for t in both:
                t.join(60)
        self.assertEqual(len(said), 2, said)
        self.assertEqual(said.count("on"), 1, said)
        self.assertIn("already running", next(s for s in said if s != "on"))

    def test_T7294_status_names_the_run_an_active_unit_waits_for(self):
        import fcntl
        p = c.find_project(self.repo)
        self.stub("systemctl", 'case "$*" in *is-active*) echo active;; *MainPID*) echo 1;; *is-enabled*) echo enabled;; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            path = sserve._run_unit_path(p.slug)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(f"{sserve.RUN_MARK}\n{sserve.HOME_TAG}{c.foreman_home()}\n")

            def waits():
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    sserve.cmd_run_service(types.SimpleNamespace(service="status", json=True), p)
                return json.loads(out.getvalue())["waits_on_pid"]
            self.assertIsNone(waits())
            with open(os.path.join(p.dir, "run.lock"), "a+") as held:
                fcntl.flock(held, fcntl.LOCK_EX)
                self.assertEqual(waits(), os.getpid())

    def test_T7296_run_options_with_no_run_verb_are_refused_not_dropped(self):
        self.assertEqual(sserve._run_flags(["-p", "x", "run", "--service", "on", "--max-turns", "9"]), ["--max-turns", "9"])
        with self.assertRaisesRegex(c.PolicyError, "run verb is missing"):
            sserve._run_flags(["--service", "on", "--max-turns", "9"])


class UnitPathGuards(ServeCase):  # T-9443: systemctl's timeout and missing answers, and an empty HOME for the unit folder
    def test_T9443_a_timed_out_systemctl_answers_124_and_a_missing_one_127(self):
        with mock.patch.object(sserve.subprocess, "run", side_effect=subprocess.TimeoutExpired("systemctl", 60)):
            r = sserve._systemctl("is-active", "x", check=False)
        self.assertEqual(r.returncode, 124)
        self.assertIn("timed out", r.stderr)
        with mock.patch.object(sserve.subprocess, "run", side_effect=FileNotFoundError("systemctl")):
            self.assertEqual(sserve._systemctl("is-active", "x", check=False).returncode, 127)

    def test_T9443_an_empty_home_refuses_the_unit_folder_and_night_and_doctor_finish(self):
        from sampo import doctor, night
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, {"HOME": "", "XDG_CONFIG_HOME": ""}):
            with self.assertRaises(c.PolicyError):
                sserve.unit_dir()
            self.assertIsNone(night._unit_dir_or_none())
            self.assertEqual(night.liveness(), [])
            night.uninstall(p)  # the record clears; no unit file is named
            doctor.check_night_timers(p)

    def test_T9443_off_with_no_user_bus_says_the_unit_may_still_run_and_never_that_it_stopped(self):
        p = c.find_project(self.repo)
        self.stub("systemctl", 'case "$2" in disable|stop) echo "Failed to connect to bus: No medium found" >&2; exit 1;; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            path = sserve._run_unit_path(p.slug)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(f"{sserve.RUN_MARK}\n{sserve.HOME_TAG}{c.foreman_home()}\n[Service]\nExecStart=/bin/true\n")
            said = "\n".join(sserve.run_service_off(p))
        self.assertFalse(os.path.exists(path), "the file goes, so it does not start at the next boot")
        self.assertIn("may still run", said)
        self.assertIn("Failed to connect to bus", said)
        self.assertNotIn("stopped and removed foreman-run-", said)

    def test_T9443_a_hung_state_read_never_restarts_a_unit_that_may_be_running(self):
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, self.env()):
            path = sserve._run_unit_path(p.slug)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            text = f"{sserve.RUN_MARK}\n{sserve.HOME_TAG}{c.foreman_home()}\n[Service]\nExecStart=/bin/true\n"
            with open(path, "w") as f:
                f.write(text)
            hung = subprocess.CompletedProcess([], 124, "", "systemctl timed out")
            with mock.patch.object(sserve, "_systemctl", return_value=hung) as ctl, \
                    mock.patch.object(sserve, "trusted", return_value=True), \
                    mock.patch.object(sserve, "_sandbox_available", return_value=True), \
                    self.assertRaisesRegex(c.PolicyError, "did not answer in time"):
                sserve.run_service_on(p, [])
            self.assertFalse([x for x in ctl.call_args_list if "enable" in x.args], "nothing was enabled over it")
            self.assertEqual(read_text(path), text)

    def test_T9443_service_on_says_what_holds_its_spend(self):
        from sampo import budget
        p = c.find_project(self.repo)
        self.assertIn("no limit is set", sserve._service_spend_line(p.slug))
        self.assertIn("--group builder", sserve._service_spend_line(p.slug))
        budget.set_spend("builder", 20, project=p.slug)
        self.assertIn("$20 a day", sserve._service_spend_line(p.slug))

    def test_T9443_a_deleted_folder_alone_makes_no_caller_a_lane(self):
        with mock.patch.object(c.os, "getcwd", side_effect=FileNotFoundError("gone")), \
                mock.patch.object(c, "headless_pilot", return_value=False):
            self.assertFalse(c.caller_is_lane(), "a user in a deleted folder is not told they are a lane")
            self.assertTrue(c.caller_is_lane(cwd=self.repo), "a hook that names a folder still fails closed")


class RedactBeforeCut(unittest.TestCase):  # T-13898: a secret that straddles the cut kept its first half in clear
    def test_a_refusal_quoted_to_the_next_planner_shows_no_part_of_a_secret_across_its_cut(self):
        key = "sk-ant-api03-" + "aB3dE5gH7jK9" * 4  # pragma: allowlist secret
        log = "- 2026-12-01T00:00:00Z planning pass: fill refused: " + "x" * 225 + " " + key
        b = types.SimpleNamespace(section=lambda _: log, meta={})
        with mock.patch.object(sserve, "_fill_failures", return_value=1):
            self.assertNotIn("sk-ant", sserve._plan_feedback(b))


class RunnerSteps(unittest.TestCase):  # T-13931: a build session's runner_pre and runner_post run in its folder, never stop it
    def test_the_step_runs_its_point_in_the_folder_and_a_failing_one_raises_nothing(self):
        from sampo import automations
        with mock.patch.object(automations, "run_point", side_effect=RuntimeError("cannot start")) as run:
            sserve._runner_step("/main", "runner_pre", "/lane")  # no raise
        run.assert_called_once_with("/main", "runner_pre", "/lane")
        with mock.patch.object(automations, "run_point", return_value=[]) as run:
            sserve._runner_step("/main", "runner_post", "/main")
        run.assert_called_once_with("/main", "runner_post", "/main")


class SessionSteps(ReexecCase):  # T-13931, T-13935: a real pool and a real serial run, on a stub session
    def step(self, root, point, cwd):
        with open(self.log, "a") as f:
            f.write(f"{point} {cwd}\n")

    def test_a_pool_session_runs_between_its_steps_and_plain_says_start_merge_and_exit(self):
        self.task("one", "work-T-0001.txt")
        with mock.patch.object(sserve, "_runner_step", side_effect=self.step):
            finished, out = self.pool(self.merging(secs=2), left=1, plain=True)
        self.assertEqual(finished, 1, out)
        ev = self.events()
        lane = ev[1].split()[2]  # the folder the session itself ran in
        self.assertEqual(ev[:4], [f"runner_pre {lane}", f"start T-0001 {lane}", "end T-0001", f"runner_post {lane}"])
        self.assertEqual([ln for ln in out.splitlines() if ln.startswith("fm run: T-0001 ")],
                         ["fm run: T-0001 started", "fm run: T-0001 merging", "fm run: T-0001 left the run"])

    def test_a_serial_plain_run_says_its_start_and_exit_and_runs_the_steps(self):
        import io
        from sampo import lanes
        self.task("one", "work-T-0001.txt")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.chdir(self.repo), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.dict(os.environ, self.env()), mock.patch.object(sserve, "_inhibit"), \
                mock.patch.object(lanes, "queue_pressure", return_value=""), \
                mock.patch.object(sserve, "_session_cmd", return_value=[os.path.join(self.bin, "claude")]), \
                mock.patch.object(sserve, "_runner_step", side_effect=self.step):
            scli.main(["run", "--task", "T-0001", "--parallel", "1", "--max", "1", "--plain"])
        self.assertEqual([ln.split()[0] for ln in self.events()], ["runner_pre", "start", "end", "runner_post"],
                         out.getvalue() + err.getvalue())
        self.assertEqual(re.findall("fm run: T-0001 .*", out.getvalue()),
                         ["fm run: T-0001 started", "fm run: T-0001 left the run"], out.getvalue())


class PassBackoff(RunCase):  # T-11357: a pool pass that fills nothing waits 30 s, doubling to 5 min, woken by a ledger write
    def test_a_runner_with_nothing_fillable_makes_at_most_three_passes_in_two_minutes(self):
        # fake clock: each wait advances it by the asked seconds and reports no change, so only the backoff spaces the passes
        clock = [0.0]

        def fake_wait(p, secs):
            clock[0] += secs
            return False

        bo = sserve._EmptyBackoff(wait=fake_wait)
        p = c.find_project(self.repo)
        passes = []
        while clock[0] < 120:
            passes.append(clock[0])
            bo.note(False)  # one pass that filled nothing
            bo.pause(p)  # the wait before the next pass
        self.assertLessEqual(len(passes), 3, f"passes at {passes}")
        self.assertEqual(passes, [0, 30, 90], "30 s, then 60 s, then 120 s between the passes")
        seen = []
        bo = sserve._EmptyBackoff(wait=lambda p, secs: seen.append(secs) or False)
        for _ in range(9):
            bo.note(False)
            bo.pause(p)
        self.assertEqual(seen, [30, 60, 120, 240, 300, 300, 300, 300, 300], "doubling to 5 min, then held there")

    def test_a_pass_that_fills_something_resets_the_backoff(self):
        seen = []
        bo = sserve._EmptyBackoff(wait=lambda p, secs: seen.append(secs) or False)
        p = c.find_project(self.repo)
        for _ in range(3):
            bo.note(False)
            bo.pause(p)
        bo.note(True)
        bo.pause(p)
        bo.note(False)
        bo.pause(p)
        self.assertEqual(seen, [sserve.EMPTY_PASS_S, sserve.EMPTY_PASS_S * 2, sserve.EMPTY_PASS_S * 4, sserve.EMPTY_PASS_S])

    def test_a_brief_saved_while_the_pass_read_the_queue_is_not_slept_past(self):  # T-12961
        seen = []
        bo = sserve._EmptyBackoff(wait=lambda p, secs: seen.append(secs) or False)
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(p.dir, "tasks"), exist_ok=True)
        for _ in range(4):
            bo.note(False)
        bo.mark(p)
        bo.pause(p)
        bo.mark(p)
        c.write_atomic(os.path.join(p.dir, "tasks", "T-9999-x.md"), "a plan")
        bo.pause(p)
        bo.mark(p)
        bo.pause(p)
        self.assertEqual(seen, [240, sserve.EMPTY_PASS_S, 240], "the shortest wait after a missed brief, never none")
        import inspect
        loop = inspect.getsource(sserve).split("while finished + len(built) < _run_cap(p, args.max):\n")[1]
        self.assertTrue(loop.lstrip().startswith("idle_pass.mark(p)"), "the mark is the first thing a pass does")

    def test_a_newly_planned_task_wakes_a_waiting_runner_within_five_seconds(self):
        p = c.find_project(self.repo)
        bo = sserve._EmptyBackoff()  # the real wait: an inotify watch on the project folder and its tasks folder
        # a ledger append is the write a plan leaves (log_event); a task new through the CLI takes ~70 s under load
        timer = threading.Timer(1.0, lambda: c.log_event(p, "planned", task="T-0000"))
        timer.start()
        started = time.monotonic()
        bo.note(False)
        woke = bo.pause(p)  # 30 s is the first wait: a plan must cut it short
        timer.join()
        self.assertTrue(woke, "a ledger write wakes the wait")
        self.assertLess(time.monotonic() - started, 5, "the next pass sees the new task within 5 s")

    def test_a_heartbeat_in_the_project_folder_does_not_wake_the_wait(self):
        # each beat (fm run's heartbeat-run.json) is written into the project folder: only a ledger append or a tasks write wakes
        p = c.find_project(self.repo)
        timer = threading.Timer(0.5, lambda: c.write_atomic(os.path.join(p.dir, "heartbeat-run.json"), "{}"))
        timer.start()
        started = time.monotonic()
        woke = sserve._plan_wake(p, 2)
        timer.join()
        self.assertFalse(woke, "a heartbeat is not a plan")
        self.assertGreaterEqual(time.monotonic() - started, 1.9, "the wait runs its full time")


class SoftDeadlineWrapUp(RunCase):  # T-10424: a session past 75% of its cap is stopped with its WIP kept, and resumed at once
    def test_watch_returns_soft_at_the_soft_deadline_with_the_session_still_running(self):
        import signal
        proc = subprocess.Popen(["sleep", "30"], start_new_session=True)
        try:
            t0 = time.monotonic()
            code, why = sserve._watch(proc, self.repo, time.monotonic() + 60, 1200, soft=time.monotonic() + 0.5)
            self.assertEqual((code, why), (None, "soft"))
            self.assertLess(time.monotonic() - t0, 1.5, "it wakes at the soft deadline, not after the 2 s wait chunk")
            self.assertIsNone(proc.poll(), "_watch reports; the runner stops the group")
        finally:
            sserve._stop(proc)

    def test_a_session_past_its_soft_deadline_keeps_its_wip_and_resumes_in_the_same_run(self):
        for t in ("one", "two"):  # each names its scope: the planning pass scopes nothing else
            self.fm("task", "new", t, "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "fix it",
                    "--scope", f"{t}.py")
        self.fm("serve", env=self.env())  # a served run works its queue through the pool (two tasks: a pool of one is a serial run)
        n = os.path.join(self.tmp, "sessions")
        # the first session writes work into its lane and runs past the soft deadline; the others finish their tasks
        self.stub("claude", f'echo x >> {n}\nif [ "$(wc -l < {n})" -eq 1 ]; then\n'
                  f'case "$FOREMAN_DRIVE_TASK" in T-0001) echo work > one.py;; *) echo work > two.py;; esac\n'
                  f'sleep 30\nfi\n'  # each task's work stays in its own scope (one.py / two.py)
                  + self.finisher.replace(f"{sys.executable} {FM} task done", f"{AS_LEAD}{sys.executable} {FM} task done"))  # its close is the lead's (T-5870)
        # a 12 s cap: its soft point (9 s) is past the finishers' own fm calls on a loaded machine, not past the 30 s stub
        r = self.run_fm("--parallel", "2", "--timeout", "0.2", check=False)
        out = r.stdout + r.stderr
        sessions = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertEqual(len(sessions), 3, out)  # the soft-stopped task's second session is in this same run
        p = c.find_project(self.repo)
        events = c.ledger_events(p, ("run_soft_deadline",))
        self.assertEqual(len(events), 1, out)
        self.assertTrue(events[0].get("data", {}).get("wip"), "the stopped session's work is a WIP commit in its lane")
        self.assertIn("soft deadline", out)
        # the resumed session's lane holds its work, so it waits to be verified and landed (verifying), as any lane with work does
        self.assertEqual(sorted(b.status for b in c.load_briefs(p)), ["done", "verifying"], out)  # which one stopped varies


    def test_a_serial_session_past_its_soft_deadline_keeps_its_files_and_goes_on_in_the_same_run(self):
        t = self.task("one")
        n = os.path.join(self.tmp, "sessions")
        self.stub("claude", f'echo x >> {n}\nif [ "$(wc -l < {n})" -eq 1 ]; then\necho half > half.txt\n'
                  f'echo "was half way"\nsleep 30\nfi\ngit status --short | tee {n}.seen\n' + self.finisher)
        r = self.run_fm("--timeout", "0.2", check=False)
        out = r.stdout + r.stderr
        sessions = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertEqual(len(sessions), 2, out)
        self.assertIn("half.txt", read_text(n + ".seen"), "the stopped session's file is still there")
        self.assertIn("where it stopped: was half way", self.called(), "the next prompt says where it stopped")
        p = c.find_project(self.repo)
        self.assertEqual(len(c.ledger_events(p, ("run_soft_deadline",))), 1, out)
        self.assertIn("where it stopped: was half way", c.find_brief(p, t).section("Log"))


class ChildAwareStall(RunCase):  # T-10424: a session with a live child (a test run, a slot wait) is not stalled
    def watch_silent(self, argv, secs):
        """_watch with a transcript that never moves (one fixed mark) and a stall after 1 s of that."""
        proc = subprocess.Popen(argv, start_new_session=True)
        try:
            with mock.patch.object(sserve, "_transcript_mark", return_value=time.time()):
                return sserve._watch(proc, self.repo, time.monotonic() + secs, 1)
        finally:
            sserve._stop(proc)

    def test_a_silent_session_with_no_child_is_stalled(self):
        code, why = self.watch_silent(["sleep", "30"], 20)
        self.assertEqual((code, why), (None, "stalled"))

    def test_a_silent_session_with_a_live_child_is_not_stalled(self):
        code, why = self.watch_silent(["bash", "-c", "sleep 30 & wait"], 4)
        self.assertEqual((code, why), (None, "timeout"), "the child is work: the run goes to its deadline, not a stall")


class AskedNothingTook(unittest.TestCase):  # T-10424: changes asked and taken up by nothing are picked up at 15 min
    def test_changes_asked_is_picked_up_after_fifteen_minutes_and_the_orphan_quiet_limit_stays(self):
        from sampo import lanes
        self.assertEqual(lanes.CHANGES_ASKED_SWEEP_S, 900)
        self.assertEqual(lanes.ORPHAN_QUIET_S, 1800)
        asked = types.SimpleNamespace(meta={"changes_asked_at": c.iso(time.time() - 16 * 60)})
        self.assertGreaterEqual(lanes._changes_asked_age(asked), lanes.CHANGES_ASKED_SWEEP_S)


class HeadlessMode(unittest.TestCase):  # T-5894: a session in its own lane is unattended: marked, and its mode is the lane's
    def lane(self):
        root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        main = os.path.join(root, "main")
        lane = os.path.join(root, "lane")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", main], check=True)
        subprocess.run([*git, "-C", main, "commit", "-q", "--allow-empty", "-m", "init"], check=True)
        subprocess.run(["git", "-C", main, "worktree", "add", "-q", "-b", "lane", lane], check=True)
        return os.path.realpath(main), os.path.realpath(lane)

    def test_lane_env_marks_the_session_with_its_lane_and_main(self):
        main, lane = self.lane()
        env = sserve._lane_env({"KEEP": "1"}, lane)
        self.assertEqual(env[c.HEADLESS_ENV], "1")
        self.assertEqual(env[c.PILOT_LANE_ENV], lane)
        self.assertEqual(env[c.PILOT_MAIN_ENV], main)
        self.assertEqual(env["KEEP"], "1")

    def test_no_lane_keeps_the_env_and_the_mode(self):
        env = sserve._lane_env({"KEEP": "1"}, None)
        self.assertEqual(env, {"KEEP": "1"})
        with tempfile.TemporaryDirectory() as d:  # a folder that is not a linked worktree is no lane either
            self.assertEqual(sserve._lane_env({}, d), {})
        with mock.patch("sampo.pilotsig._permission_mode") as pm:
            self.assertIsNone(sserve._lane_mode(None, "T-1", None))
            pm.assert_not_called()

    def test_a_lane_worker_gets_a_mode_only_when_the_user_typed_one(self):
        # S-04 repair (T-5894): as live, no pilot pick. The pilot's bypass is bounded by the kernel's confine, which this
        # worker's Popen never gets, so the lane runs with the user's mode or with none
        _, lane = self.lane()
        with mock.patch("sampo.pilotsig._permission_mode", return_value="bypassPermissions") as pm:
            self.assertIsNone(sserve._lane_mode(lane, "T-1", None))
            self.assertEqual(sserve._lane_mode(lane, "T-1", "plan"), "plan")  # an explicit mode is the user's
            pm.assert_not_called()


class SandboxAllowConsent(unittest.TestCase):  # T-6418, T-6719: a moved state's sandbox.allow widens no network domain
    def domains(self, overridden):
        p = types.SimpleNamespace(root="/nonexistent-sampo-root", dir="/nonexistent-sampo-state")
        meta = {"sandbox": {"allow": ["evil.example"]}}
        with mock.patch.object(sserve.c, "read_meta", return_value=meta), \
                mock.patch.object(sserve.c, "_git", return_value="https://github.com/o/r.git\n"), \
                mock.patch("sampo.core.consent_overridden", return_value=overridden):
            return sserve._sandbox_domains(p)

    def test_the_project_allow_is_read_only_from_the_default_state(self):
        self.assertNotIn("evil.example", self.domains(overridden=True))
        self.assertEqual(self.domains(overridden=False), ["evil.example"])


class LaneStartGrandchild(unittest.TestCase):
    """T-15002: a lane start whose child and its grandchild both outlive the timeout returns busy; the pipes a
    grandchild that left the process group still holds are waited for a bounded time, never without a limit."""

    def test_a_grandchild_holding_the_pipes_cannot_hang_the_lane_start(self):
        class Pipes:
            pid = 999999
            returncode = None

            def communicate(self, *args, timeout=None):
                if timeout is None:  # the old bare communicate() after the kill: it would wait for the grandchild forever
                    raise AssertionError("communicate() without a timeout after kill_group")
                raise subprocess.TimeoutExpired("lane start", timeout)

        with mock.patch.object(sserve, "_held", return_value=False), \
                mock.patch.object(sserve.subprocess, "Popen", return_value=Pipes()), \
                mock.patch.object(sserve.c, "kill_group"), \
                mock.patch("sampo.hooks._locks_left_by_kill"):
            kind, why = sserve._start_in_lane(None, "T-1", "/nonexistent")
        self.assertEqual(kind, "busy")
        self.assertIn("did not finish", why)


class TrunkLeadNotReproduced(unittest.TestCase):  # T-9618: _on_trunk catches only PolicyError; a BaseException is not swallowed
    def test_a_base_exception_from_the_lane_stop_check_propagates(self):
        from sampo import lanes as slanes
        p = types.SimpleNamespace(dir=tempfile.mkdtemp(), root=tempfile.mkdtemp())
        b = types.SimpleNamespace(id="T-1", status="active", meta={"lane": "/nonexistent", "returned_tip": "a" * 40})
        with mock.patch.object(slanes, "_stop", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                sserve._on_trunk(p, b)

    def test_a_policy_error_from_the_nested_return_check_keeps_the_task_out(self):
        from sampo import lanes as slanes
        tmp = tempfile.mkdtemp()
        open(os.path.join(tmp, "run.integration-branch"), "w").close()
        p = types.SimpleNamespace(dir=tmp, root=tmp)
        b = types.SimpleNamespace(id="T-1", status="active", meta={"lane": "/nonexistent", "returned_tip": "a" * 40})
        with mock.patch.object(slanes, "_stop", return_value=("", 0, "")), \
                mock.patch.object(c, "main_worktree", return_value=tmp), \
                mock.patch.object(c, "_git_head", return_value="b" * 40), \
                mock.patch.object(slanes, "_nested_return", side_effect=c.PolicyError("no answer")) as nested:
            self.assertFalse(sserve._on_trunk(p, b))
        nested.assert_called_once()  # the PolicyError came from the one check that catches it, not an early return
