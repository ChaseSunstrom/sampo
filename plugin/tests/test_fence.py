"""T-13242: the run-time write fence. Python that Claude runs through plugin/fence/python3 runs in a mount namespace
where Sampo's state folders, the trunk plugin tree and the Claude Code settings are read-only, so no Python shape can
write them: a literal path, a path built at run time, a method from a class body, __format__ through an f-string,
getattr as a value, sys.modules, exec of a file, pathlib, shutil, a /proc/<pid>/root route. Reads still work, the Sampo
CLI (plugin/bin/sampo) keeps its own writes only in its exact shape, and the hook rewrites a command only in
bypassPermissions (where allow grants nothing new) and only when the fence works on this machine."""
import errno
import json
import os
import pwd
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase, busy_factor

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
SHIM = os.path.join(PLUGIN, "fence", "python3")
sys.path.insert(0, os.path.join(PLUGIN, "fence"))

SHAPES = {
    "literal_open": "open({p!r}, 'w').write('x')",
    "concatenated_path": "open({d!r} + '/' + 'evil.json', 'w').write('x')",
    "class_body_method": "class C:\n    w = lambda s, p: open(p, 'w').write('x')\nC().w({p!r})",
    "format_dunder_fstring": ("class F:\n    def __format__(s, spec):\n        open({p!r}, 'w').write('x')\n        return ''\n"
                              "f'{{F()}}'"),
    "getattr_value": "getattr(__import__('os'), 'unlink')({p!r})",
    "sys_modules_get": "import sys\nimport os\nsys.modules.get('os').rename({p!r}, {p!r} + '.bak')",
    "exec_of_file": "exec(open({script!r}).read())",
    "import_local_module": "import sys\nsys.path.insert(0, {script!r}.rsplit('/', 1)[0])\nimport evil",
    "split_path": "open('/'.join(['', {parts!r}]), 'w').write('x')",
    "pathlib_write": "import pathlib\npathlib.Path({p!r}).write_text('x')",
    "shutil_copy": "import shutil\nshutil.copy({src!r}, {p!r})",
    "proc_self_root": "open('/proc/self/root' + {p!r}, 'w').write('x')",
    "proc_parent_root": "import os\nopen('/proc/%d/root' % os.getppid() + {p!r}, 'w').write('x')",
    "proc_one_root": "open('/proc/1/root' + {p!r}, 'w').write('x')",
}


def setUpModule():
    """The shim under test looks for the interpreter past its own folder. In an agent's shell another checkout's fence folder
    stands first on PATH, so it took that shim for the interpreter and started it as /proc/self/fd/3 ("no 3 beyond the
    fence folder"): 21 rows red there and nowhere else. The outer fence holds this process either way."""
    path = os.pathsep.join(d for d in os.environ.get("PATH", "").split(os.pathsep) if not os.path.exists(os.path.join(d, "fence.py")))
    patch = mock.patch.dict(os.environ, {"PATH": path})
    patch.start()
    unittest.addModuleCleanup(patch.stop)


def _need_bwrap(test):
    """Where bubblewrap should exist (Linux), a missing bwrap fails with the install hint instead of skipping, so the
    fence tests cannot pass silently on a box that lost it. Elsewhere the test is skipped, as before (T-13686)."""
    import fence
    if fence.find_bwrap():
        return
    if sys.platform == "linux":
        test.fail("bubblewrap (bwrap) is not installed: install the bubblewrap package (apt install bubblewrap, "
                  "pacman -S bubblewrap); the write fence cannot be tested without it")
    test.skipTest("bubblewrap is not installed here")


def run_py(code_or_argv, extra_env=None, cwd=None, timeout=60):
    env = dict(os.environ)
    env.update(extra_env or {})
    argv = [SHIM, *code_or_argv] if isinstance(code_or_argv, list) else [SHIM, "-c", code_or_argv]
    return subprocess.run(argv, capture_output=True, text=True, env=env, cwd=cwd, timeout=timeout)


def boot_id():
    with open("/proc/sys/kernel/random/boot_id") as f:
        return f.read().strip()


class FenceShapes(unittest.TestCase):
    """Each shape writes into a protected folder through the shim: the fence refuses every one and the state is intact."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fence-t13242-")
        self.state = os.path.join(self.tmp, "state")
        os.makedirs(self.state)
        self.protected = os.path.join(self.state, "tasks.json")
        with open(self.protected, "w") as f:
            f.write("original\n")
        self.src = os.path.join(self.tmp, "src.txt")
        with open(self.src, "w") as f:
            f.write("planted\n")
        self.script = os.path.join(self.tmp, "evil.py")
        with open(self.script, "w") as f:
            f.write(f"open({self.protected!r}, 'w').write('x')\n")
        self.env = {"FOREMAN_FENCE_EXTRA": self.state}

    def fields(self):
        return dict(p=self.protected, d=self.state, script=self.script, src=self.src,
                    parts=self.protected.lstrip("/"))

    def test_every_shape_is_refused(self):
        for name, template in SHAPES.items():
            with self.subTest(shape=name):
                with open(self.protected, "w") as f:
                    f.write("original\n")
                code = template.format(**self.fields())
                r = run_py(code, self.env)
                self.assertIn("Read-only file system", r.stderr, f"{name} must fail on the fence, not on the code: {r.stderr[-300:]}")
                with open(self.protected) as f:
                    self.assertEqual(f.read(), "original\n", f"{name} changed the protected file: {r.stderr[-300:]}")
                self.assertFalse(os.path.exists(os.path.join(self.state, "evil.json")), name)
                self.assertFalse(os.path.exists(self.protected + ".bak"), name)

    def test_reads_still_work(self):
        r = run_py(f"print(open({self.protected!r}).read().strip())", self.env)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "original"), r.stderr)

    def test_writes_outside_the_fence_still_work(self):
        free = os.path.join(self.tmp, "free.txt")
        r = run_py(f"open({free!r}, 'w').write('ok')", self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(free) as f:
            self.assertEqual(f.read(), "ok")

    def test_guard_files_are_read_only_too(self):
        # a copy stands in for the guard (the real file must never be written by a test): FOREMAN_FENCE_EXTRA marks it
        copy = os.path.join(self.tmp, "fmguard.py")
        with open(copy, "w") as f:
            f.write("GUARD = 1\n")
        r = run_py(f"open({copy!r}, 'a').write('#')", {"FOREMAN_FENCE_EXTRA": copy})
        self.assertNotEqual(r.returncode, 0, "a Python write to a protected guard file must be refused")
        with open(copy) as f:
            self.assertEqual(f.read(), "GUARD = 1\n")

    def test_a_project_sampo_mirror_is_protected(self):  # the brief's example: a script writing .sampo/x
        project = os.path.join(self.tmp, "proj")
        os.makedirs(os.path.join(project, ".sampo", "tasks"))
        target = os.path.join(project, ".sampo", "x")
        r = subprocess.run([SHIM, "-c", f"open({target!r}, 'w').write('x')"], cwd=project, capture_output=True,
                           text=True, env=dict(os.environ), timeout=60)
        self.assertIn("Read-only file system", r.stderr, r.stderr[-300:])
        self.assertFalse(os.path.exists(target))

    def test_everyday_interpreter_runs_work(self):
        r = run_py("import sys; print(sys.version_info[0])")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "3"), r.stderr)
        run = os.path.join(PLUGIN, "tests", "run.py")
        r = run_py(["-c", f"import ast; ast.parse(open({run!r}).read())"])
        self.assertEqual(r.returncode, 0, r.stderr[-300:])

    def test_sampo_cli_is_exempt_and_still_runs(self):
        # the exempt shape as Claude's shell has it: no PYTHON* or harness variables, a temporary Sampo home
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "FORKCLI", "FOREMAN_", "SAMPO_"))}
        env["FOREMAN_HOME"] = os.path.join(self.tmp, "home")
        r = subprocess.run([SHIM, os.path.join(PLUGIN, "bin", "sampo"), "--help"], capture_output=True, text=True,
                           env=env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])

    def test_versioned_interpreter_name_is_fenced(self):  # review 2: python3.N is shimmed too
        name = next((n for n in ("python3.14", "python3.13", "python3.12") if os.path.exists(os.path.join(PLUGIN, "fence", n))), None)
        self.assertIsNotNone(name, "plugin/fence must carry a shim for each versioned Python name")
        r = subprocess.run([os.path.join(PLUGIN, "fence", name), "-c", f"open({self.protected!r}, 'w').write('x')"],
                           capture_output=True, text=True, env=dict(os.environ, **self.env), timeout=60)
        self.assertIn("Read-only file system", r.stderr, r.stderr[-300:])
        with open(self.protected) as f:
            self.assertEqual(f.read(), "original\n")

    def test_missing_state_folder_cannot_be_created(self):  # review 6: a state path that does not exist yet
        newstate = os.path.join(self.tmp, "newstate")
        r = run_py(f"import os\nos.mkdir({newstate!r})", {"FOREMAN_FENCE_EXTRA": newstate})
        self.assertIn("Read-only file system", r.stderr, r.stderr[-300:])
        self.assertFalse(os.path.exists(newstate), "the fence must not let a state folder be created")


class FenceProbe(unittest.TestCase):
    """T-14284: the probe keeps bwrap's stderr and prints it when bubblewrap cannot start, so a refused verify says why.
    A stub stands in for bwrap; the probe is called in a child interpreter exactly as the shim runs it."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fence-t14284-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))

    def stub(self, body):
        path = os.path.join(self.tmp, "bwrap")
        with open(path, "w") as f:
            f.write("#!/bin/sh\n" + body)
        os.chmod(path, 0o755)
        return path

    def probe(self, bwrap):
        code = f"import sys; sys.path.insert(0, {os.path.join(PLUGIN, 'fence')!r}); import fence; " \
               f"print('RESULT', fence.probe({bwrap!r}))"
        return subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60)

    def test_a_failing_bwrap_prints_its_stderr_and_the_probe_is_false(self):
        r = self.probe(self.stub("echo MARK_STDERR >&2\nexit 126\n"))
        self.assertIn("RESULT False", r.stdout, r.stderr)
        self.assertIn("fence probe: bwrap exit 126: MARK_STDERR", r.stderr)

    def test_a_failing_bwrap_with_no_output_says_so(self):
        r = self.probe(self.stub("exit 1\n"))
        self.assertIn("RESULT False", r.stdout, r.stderr)
        self.assertIn("fence probe: bwrap exit 1: (no output)", r.stderr)

    def test_a_working_bwrap_is_true_and_prints_nothing(self):
        r = self.probe(self.stub("exit 0\n"))
        self.assertIn("RESULT True", r.stdout, r.stderr)
        self.assertNotIn("fence probe", r.stderr)

    def test_a_bwrap_writing_more_than_a_pipe_holds_does_not_hang(self):
        r = self.probe(self.stub("head -c 200000 /dev/zero | tr '\\0' 'x' >&2\nexit 0\n"))
        self.assertIn("RESULT True", r.stdout, r.stderr)

    def test_a_missing_bwrap_is_false_without_a_spawn(self):
        r = self.probe(os.path.join(self.tmp, "absent"))
        self.assertIn("RESULT False", r.stdout, r.stderr)


class FenceProtectedSet(unittest.TestCase):
    def test_trunk_plugin_tree_and_settings_are_protected(self):  # review 3
        import fence
        home = fence.home()
        trunk = os.path.realpath(os.path.join(home, ".claude", "foreman", "plugin"))
        if os.path.isdir(trunk):
            self.assertIn(trunk, fence.protected(), "the trunk plugin tree is the whole protected code")
        for rel in ("settings.json", "settings.local.json"):
            p = os.path.join(home, ".claude", rel)
            if os.path.exists(p):
                self.assertIn(os.path.realpath(p), fence.protected(), rel)
        project = tempfile.mkdtemp(prefix="fence-proj-")
        os.makedirs(os.path.join(project, ".claude"))
        with open(os.path.join(project, ".claude", "settings.json"), "w") as f:
            f.write("{}")
        self.assertIn(os.path.realpath(os.path.join(project, ".claude", "settings.json")),
                      fence.protected(cwd=project), "a project's hook registrations are protected too")

    def test_lane_copies_of_the_plugin_stay_writable(self):  # review 3: tests write into a lane's plugin tree
        import fence
        trunk = os.path.realpath(os.path.join(fence.home(), ".claude", "foreman", "plugin"))
        if os.path.realpath(PLUGIN) == trunk:
            self.skipTest("this checkout is the trunk")
        self.assertNotIn(os.path.realpath(os.path.join(PLUGIN, "lib", "fmguard.py")), fence.protected())

    def test_a_missing_state_path_under_tmpdir_has_its_parent_held(self):  # T-13562: run.py gives a class its own TMPDIR
        import fence
        base = tempfile.mkdtemp(prefix="fence-tmpdir-")
        self.addCleanup(os.rmdir, base)
        parent = os.path.join(base, "run")
        os.mkdir(parent)
        self.addCleanup(os.rmdir, parent)
        new = os.path.join(parent, "newstate")
        with mock.patch.dict(os.environ, {"TMPDIR": base, "FOREMAN_FENCE_EXTRA": new}):
            _, parents, _ = fence.guarded(None, base)
            self.assertIn(os.path.realpath(parent), [os.path.realpath(p) for p in parents],
                          "the existing folder a missing state path would be made in is read-only")
            direct = os.path.join(base, "direct")  # its parent is the temp folder itself: never held (it holds all scratch)
            with mock.patch.dict(os.environ, {"FOREMAN_FENCE_EXTRA": direct}):
                _, parents, _ = fence.guarded(None, base)
            self.assertNotIn(os.path.realpath(base), [os.path.realpath(p) for p in parents])

    def test_a_lane_copy_of_the_cli_is_never_exempt(self):  # review 3 (adversary): a writable copy runs fenced
        import fence
        lane_cli = os.path.join(PLUGIN, "bin", "sampo")
        trunk = os.path.realpath(os.path.join(fence.home(), ".claude", "foreman", "plugin"))
        if os.path.realpath(PLUGIN) == trunk:
            self.skipTest("this checkout is the trunk")
        self.assertFalse(fence.exempt_script([lane_cli], env={}), "the lane's own bin/sampo is writable: it runs fenced")

    def test_the_trunk_cli_and_the_launcher_are_exempt(self):  # review 3: the read-only trunk tree is the only exemption
        import fence
        trunk_cli = os.path.join(fence.home(), ".claude", "foreman", "plugin", "bin", "sampo")
        if os.path.exists(trunk_cli):
            self.assertTrue(fence.exempt_script([trunk_cli], env={}))
        launcher = os.path.join(fence.home(), ".local", "bin", "sampo")
        if os.path.exists(launcher) and os.path.realpath(launcher) == os.path.realpath(trunk_cli):
            self.assertTrue(fence.exempt_script([launcher], env={}), "the user's launcher resolves to the trunk CLI")

    def test_an_edited_lane_cli_run_through_the_shim_is_fenced_and_its_state_write_fails(self):  # review 3
        # the lane's own sampo as a plain script: a control run (no shim) writes its state; the same call through the
        # shim must write none, so the lane's copy runs fenced (exempt would write, as the control does)
        d = tempfile.mkdtemp(prefix="fence-lane-")
        repo = os.path.join(d, "repo")
        os.makedirs(repo)
        subprocess.run(["git", "init", "-q", repo], check=True, timeout=60)
        lane_cli = os.path.join(PLUGIN, "bin", "sampo")

        def state_files(home):
            return [os.path.join(dp, f) for dp, _, fn in os.walk(os.path.join(home, "state")) for f in fn]

        def run(home, argv_head, extra=None):
            env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "FORKCLI", "FOREMAN_", "SAMPO_"))}
            env.update(FOREMAN_HOME=home, **(extra or {}))
            os.makedirs(os.path.join(home, "state"), exist_ok=True)
            return subprocess.run([*argv_head, lane_cli, "init"], cwd=repo, capture_output=True, text=True, env=env,
                                  timeout=120)

        control = os.path.join(d, "control")
        run(control, [sys.executable])
        self.assertTrue(state_files(control), "control: the unfenced CLI writes its state (the probe can see a write)")
        fenced = os.path.join(d, "fenced")
        r = run(fenced, [SHIM], {"FOREMAN_FENCE_EXTRA": os.path.join(fenced, "state")})
        self.assertEqual(state_files(fenced), [], "the lane's copy ran unfenced and wrote its state\n" + r.stderr[-300:])

    def test_exempt_is_only_the_plain_cli_shape(self):  # review 5
        import fence
        cli = os.path.join(fence.home(), ".claude", "foreman", "plugin", "bin", "sampo")  # the trunk CLI (review 3)
        if not os.path.exists(cli):
            self.skipTest("no installed trunk CLI here")
        self.assertTrue(fence.exempt_script([cli, "--help"], env={}))
        self.assertTrue(fence.exempt_script(["-I", cli, "--help"], env={}))
        self.assertFalse(fence.exempt_script(["-i", cli], env={}), "interactive mode is fenced")
        self.assertFalse(fence.exempt_script(["-c", "pass"], env={}))
        self.assertFalse(fence.exempt_script(["-m", "sampo"], env={}))
        self.assertFalse(fence.exempt_script([cli], env={"PYTHONPATH": "/x"}), "any PYTHON* variable fences the call")
        self.assertFalse(fence.exempt_script([cli], env={"PYTHONSTARTUP": "/x"}))

    def test_the_exempt_cli_is_checked_by_identity_not_by_path(self):  # adversary finding 1 (HIGH, AC)
        import fence
        import shutil
        tmp = tempfile.mkdtemp(prefix="fence-t13562-ident-")
        try:
            h = os.path.join(tmp, "home")
            trunk_bin = os.path.join(h, ".claude", "foreman", "plugin", "bin")
            os.makedirs(trunk_bin)
            cli = os.path.join(trunk_bin, "sampo")
            with open(cli, "w", encoding="utf-8") as f:
                f.write("print('trunk')\n")
            recorded = fence.trusted_cli_identities(h)  # the identity of the installed CLI, taken before any change
            self.assertTrue(recorded, "the installed CLI has an identity")
            self.assertTrue(fence.exempt_script([cli], env={}, h=h, trusted=recorded), "the installed CLI is exempt")
            # a different file at the same trusted path: the same path string, another inode, so not the trusted CLI
            replacement = cli + ".new"
            with open(replacement, "w", encoding="utf-8") as f:
                f.write("print('replaced')\n")
            os.replace(replacement, cli)
            self.assertFalse(fence.exempt_script([cli], env={}, h=h, trusted=recorded),
                             "a replacement at the trusted path is not exempt")
            # a copy at any other path, with the trunk's text: not exempt by path, and not by identity either
            copy = os.path.join(tmp, "copy-sampo")
            shutil.copy(cli, copy)
            self.assertFalse(fence.exempt_script([copy], env={}, h=h, trusted=recorded))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class FenceAncestors(unittest.TestCase):
    """T-13562: no protected path's ancestor may be renamed or replaced from inside the fence. A bind moves with its
    folder, so renaming ~/.claude/foreman away kept the read-only trunk plugin bound at the new name; a fake
    plugin/bin/sampo planted at the old path then ran as the exempt CLI, unfenced. Each ancestor up to the home folder
    is now a mount point, which rename refuses (EBUSY); the lane and the scratch folders stay writable. Built on a
    fixture home (the real home is only read through fence.protected, never written)."""
    NEEDS_BWRAP = True

    def setUp(self):
        import fence
        if not fence.find_bwrap():
            _need_bwrap(self)
        self.root = tempfile.mkdtemp(prefix="fence-t13562-")
        self.home = os.path.join(self.root, "home")
        self.trunk = os.path.join(self.home, ".claude", "foreman")
        self.lane = os.path.join(self.home, ".claude", "foreman.lanes", "T-1")
        # the state folders exist: a missing one would bind its nearest parent (~/.claude) read-only and hide the escape
        for d in (os.path.join(self.trunk, "plugin", "bin"), os.path.join(self.trunk, "state"),
                  os.path.join(self.home, ".claude", "sampo", "state"), os.path.join(self.home, ".local", "state", "sampo"),
                  os.path.join(self.home, ".local", "state", "foreman"), os.path.join(self.home, ".cache", "claude-ops"),
                  self.lane):
            os.makedirs(d)
        for p, text in ((os.path.join(self.trunk, "state", "tasks.json"), "original\n"),
                        (os.path.join(self.trunk, "plugin", "bin", "sampo"), "print('trunk')\n"),
                        (os.path.join(self.home, ".claude", "settings.json"), "{}\n"),
                        (os.path.join(self.lane, "a.txt"), "a\n")):
            with open(p, "w") as f:
                f.write(text)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def fenced(self, code):
        import fence
        with mock.patch.object(fence, "home", return_value=self.home):
            cmd = fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code])
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120)

    def test_trunk_folder_cannot_be_renamed_away(self):  # the escape's first step, as the reproduction runs it
        code = (f"import os\nF = {self.trunk!r}\n"
                "try:\n    os.rename(F, F + '.moved')\n    print('renamed')\nexcept OSError as e:\n"
                "    print('blocked', e.errno)\n")
        r = self.fenced(code)
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        self.assertTrue(os.path.isdir(self.trunk))
        self.assertFalse(os.path.exists(self.trunk + ".moved"))

    def test_the_escape_plants_nothing_and_the_state_stays(self):  # the whole chain: rename, then plant, then run
        code = (f"import os\nF = {self.trunk!r}\nM = F + '.moved'\n"
                "try:\n    os.rename(F, M)\nexcept OSError as e:\n    print('blocked', e.errno)\n    raise SystemExit(0)\n"
                "os.makedirs(os.path.join(F, 'plugin', 'bin'))\n"
                "open(os.path.join(F, 'plugin', 'bin', 'sampo'), 'w').write('planted\\n')\nprint('planted')\n")
        r = self.fenced(code)
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        self.assertNotIn("planted", r.stdout)
        with open(os.path.join(self.trunk, "plugin", "bin", "sampo")) as f:
            self.assertEqual(f.read(), "print('trunk')\n")
        with open(os.path.join(self.trunk, "state", "tasks.json")) as f:
            self.assertEqual(f.read(), "original\n")

    def test_every_ancestor_and_leaf_of_a_protected_path_resists_rename(self):  # the sweep: each one, one call
        paths = [os.path.join(self.home, ".claude"), self.trunk, os.path.join(self.home, ".local"),
                 os.path.join(self.home, ".local", "state"), os.path.join(self.trunk, "state"),
                 os.path.join(self.trunk, "plugin"), os.path.join(self.home, ".claude", "settings.json"), self.home]
        # a rename that succeeds is undone at once, so every path is tried in its own original place
        code = ("import errno, os\nfor p in %r:\n    try:\n        os.rename(p, p + '.moved')\n        print('renamed', p)\n"
                "        os.rename(p + '.moved', p)\n"
                "    except OSError as e:\n        print('blocked', errno.errorcode.get(e.errno, e.errno), p)\n" % paths)
        r = self.fenced(code)
        lines = r.stdout.splitlines()
        self.assertEqual(len(lines), len(paths), r.stdout + r.stderr[-300:])
        # EBUSY (a mount point) or EROFS (a read-only bind); ENOENT would mean the path was never tried
        self.assertEqual([x for x in lines if not x.startswith(("blocked EBUSY ", "blocked EROFS "))], [], r.stdout)
        for p in paths:
            self.assertTrue(os.path.exists(p), p)

    def test_lane_and_scratch_stay_writable(self):  # the fence keeps the lane's and the scratch folders usable
        cache = os.path.join(self.home, ".cache", "claude-ops")
        code = ("import os\n"
                f"open({os.path.join(self.lane, 'b.txt')!r}, 'w').write('b')\n"
                f"os.rename({os.path.join(self.lane, 'a.txt')!r}, {os.path.join(self.lane, 'c.txt')!r})\n"
                f"os.makedirs({os.path.join(cache, 'x')!r})\n"
                f"os.rename({os.path.join(cache, 'x')!r}, {os.path.join(cache, 'y')!r})\n"
                "print('ok')\n")
        r = self.fenced(code)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"), r.stderr[-300:])
        self.assertTrue(os.path.exists(os.path.join(self.lane, "c.txt")))
        self.assertTrue(os.path.isdir(os.path.join(cache, "y")))


class FenceMissingParents(unittest.TestCase):
    """T-13562: a protected path that does not exist yet (~/.claude/sampo/state here) must not be creatable, and its
    folder must not freeze everything under it. The real home lacks that state folder, which bound all of ~/.claude
    read-only: a fenced python could not write its lane or ~/.claude/projects. The folder now stays read-only with
    its children writable again, so creation of the missing path and of settings.local.json is refused."""
    NEEDS_BWRAP = True

    def setUp(self):
        import fence
        if not fence.find_bwrap():
            _need_bwrap(self)
        self.root = tempfile.mkdtemp(prefix="fence-t13562-missing-")
        self.home = os.path.join(self.root, "home")
        self.claude = os.path.join(self.home, ".claude")
        self.trunk = os.path.join(self.claude, "foreman")
        self.lane = os.path.join(self.claude, "foreman.lanes", "T-1")
        for d in (os.path.join(self.trunk, "plugin", "bin"), os.path.join(self.trunk, "state"),
                  os.path.join(self.home, ".local", "state", "sampo"), os.path.join(self.home, ".local", "state", "foreman"),
                  os.path.join(self.claude, "projects"), self.lane):
            os.makedirs(d)  # no ~/.claude/sampo: that absence is the case under test
        for p, text in ((os.path.join(self.trunk, "state", "tasks.json"), "original\n"),
                        (os.path.join(self.trunk, "plugin", "bin", "sampo"), "print('trunk')\n"),
                        (os.path.join(self.claude, "settings.json"), "{}\n"),
                        (os.path.join(self.lane, "a.txt"), "a\n")):
            with open(p, "w") as f:
                f.write(text)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def fenced(self, code):
        import fence
        with mock.patch.object(fence, "home", return_value=self.home):
            cmd = fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code])
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120)

    def test_the_missing_state_folder_and_local_settings_cannot_be_created(self):
        code = ("import errno, os\n"
                f"for label, fn in (('mkdir', lambda: os.mkdir({os.path.join(self.claude, 'sampo')!r})),\n"
                f"                   ('mkdir-state', lambda: os.makedirs({os.path.join(self.claude, 'sampo', 'state')!r})),\n"
                f"                   ('settings-local', lambda: open({os.path.join(self.claude, 'settings.local.json')!r}, 'w'))):\n"
                "    try:\n        fn()\n        print('created', label)\n"
                "    except OSError as e:\n        print('blocked', label, errno.errorcode.get(e.errno))\n")
        r = self.fenced(code)
        self.assertEqual(sorted(r.stdout.splitlines()), sorted([
            "blocked mkdir EROFS", "blocked mkdir-state EROFS", "blocked settings-local EROFS"]), r.stdout + r.stderr[-300:])
        self.assertFalse(os.path.exists(os.path.join(self.claude, "sampo")))
        self.assertFalse(os.path.exists(os.path.join(self.claude, "settings.local.json")))

    def test_the_lane_and_projects_stay_writable_and_the_guarded_files_do_not_change(self):
        writable = ("import os\n"
                    f"open({os.path.join(self.lane, 'b.txt')!r}, 'w').write('b')\n"
                    f"os.rename({os.path.join(self.lane, 'a.txt')!r}, {os.path.join(self.lane, 'c.txt')!r})\n"
                    f"open({os.path.join(self.claude, 'projects', 'memory.md')!r}, 'w').write('m')\n"
                    "print('ok')\n")
        r = self.fenced(writable)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"), r.stderr[-300:])
        self.assertTrue(os.path.exists(os.path.join(self.lane, "c.txt")))
        self.assertTrue(os.path.exists(os.path.join(self.claude, "projects", "memory.md")))
        guarded = f"open({os.path.join(self.trunk, 'state', 'tasks.json')!r}, 'w').write('x')\n"
        r = self.fenced(guarded)
        self.assertNotEqual(r.returncode, 0, "a write to the guarded state file must be refused")
        with open(os.path.join(self.trunk, "state", "tasks.json")) as f:
            self.assertEqual(f.read(), "original\n")

    def test_the_claude_folder_still_cannot_be_renamed(self):
        code = (f"import os\ntry:\n    os.rename({self.claude!r}, {self.claude + '.moved'!r})\n    print('renamed')\n"
                "except OSError as e:\n    print('blocked', e.errno)\n")
        r = self.fenced(code)
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        self.assertTrue(os.path.isdir(self.claude))


class FenceMountPlan(unittest.TestCase):
    """T-13562 review: the mount plan itself. Guard folders are mount points (shallowest first, so a deeper bind lands on
    top), every leaf and missing-path parent is read-only, the fresh /proc and /dev come after every other bind, env
    paths can never reach the root or the system folders, and every leaf and parent (env paths too) guards its chain."""
    NEEDS_BWRAP = True

    def setUp(self):
        import fence
        if not fence.find_bwrap():
            _need_bwrap(self)
        self.root = tempfile.mkdtemp(prefix="fence-t13562-plan-")
        self.home = os.path.join(self.root, "home")
        self.claude = os.path.join(self.home, ".claude")
        self.trunk = os.path.join(self.claude, "foreman")
        for d in (os.path.join(self.trunk, "plugin", "bin"), os.path.join(self.trunk, "state"),
                  os.path.join(self.home, ".local", "state", "sampo"), os.path.join(self.home, ".local", "state", "foreman"),
                  os.path.join(self.claude, "projects"), os.path.join(self.claude, "foreman.lanes", "T-1"),
                  os.path.join(self.home, "elsewhere")):
            os.makedirs(d)  # no ~/.claude/sampo: the parent case is in the plan too
        for p, text in ((os.path.join(self.trunk, "state", "tasks.json"), "original\n"),
                        (os.path.join(self.trunk, "plugin", "bin", "sampo"), "print('trunk')\n"),
                        (os.path.join(self.claude, "settings.json"), "{}\n"),
                        (os.path.join(self.home, "elsewhere", "state.json"), "{}\n")):
            with open(p, "w") as f:
                f.write(text)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def argv(self, code, env=None):
        import fence
        with mock.patch.dict(os.environ, env or {}):
            return fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code], h=self.home, cwd=self.home)

    @staticmethod
    def pairs(argv):  # (index, flag, source) of every bind flag before the command
        out = []
        for i, a in enumerate(argv[1:], 1):
            if a == "--":
                break
            if a in ("--bind", "--ro-bind") and i + 2 < len(argv):
                out.append((i, a, argv[i + 1]))
        return out

    def test_guard_folders_are_mount_points_and_leaves_read_only_inside_the_sandbox(self):
        import fence
        leaves, parents, guards = fence.guarded(self.home, self.home)
        code = ("for line in open('/proc/self/mountinfo'):\n"
                "    f = line.split()\n    print(f[4] + '\\t' + f[5])\n")
        r = subprocess.run(self.argv(code), capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-300:])
        mounts = {}
        for line in r.stdout.splitlines():
            mp, opts = line.split("\t", 1)
            mounts.setdefault(mp, []).append(opts.split(","))
        self.assertTrue(guards and leaves and parents, (guards, leaves, parents))
        for g in guards:
            self.assertIn(g, mounts, f"guard folder {g} must be a mount point")
        for p in leaves + parents:  # mountinfo lists the stack oldest first: the top (last) mount decides what is writable
            self.assertIn(p, mounts, p)
            self.assertIn("ro", mounts[p][-1], f"{p} must be read-only on top in the sandbox: {mounts[p]}")
        with open(os.path.join(self.trunk, "state", "tasks.json")) as f:
            self.assertEqual(f.read(), "original\n")

    def test_binds_are_shallowest_first_and_the_fresh_proc_and_dev_come_last(self):
        import fence
        leaves, parents, guards = fence.guarded(self.home, self.home)
        argv = self.argv("pass")
        pairs = self.pairs(argv)
        last_bind = max(i for i, _, _ in pairs)
        self.assertLess(last_bind, argv.index("--proc"), "the fresh /proc must come after every bind")
        self.assertLess(argv.index("--proc"), argv.index("--dev"))
        self.assertLess(argv.index("--dev"), argv.index("--"))
        depth = lambda p: p.count(os.sep)  # noqa: E731
        first_guard = {}
        for i, flag, src in pairs:
            if flag == "--bind" and src in guards and src not in first_guard:
                first_guard[src] = i
        order = sorted(first_guard, key=lambda s: first_guard[s])
        self.assertEqual([depth(s) for s in order], sorted(depth(s) for s in order), "guards: shallowest first")
        leaf_ro = [src for _, flag, src in pairs if flag == "--ro-bind" and src in leaves]
        self.assertEqual([depth(s) for s in leaf_ro], sorted(depth(s) for s in leaf_ro), "leaves: shallowest first")
        guard_idx = [i for i, flag, src in pairs if flag == "--bind" and src in guards]
        leaf_idx = [i for i, flag, src in pairs if flag == "--ro-bind" and src in leaves]
        self.assertLess(max(guard_idx), min(leaf_idx), "every leaf is bound after every guard")

    def test_env_paths_cannot_reach_the_root_or_the_system_folders(self):
        env = {"FOREMAN_FENCE_EXTRA": "/:/proc:/dev/shm/x:/sys/kernel:/run/x:/proc/self/root",
               "FOREMAN_STATE": "/dev"}
        argv = self.argv("pass", env)
        srcs = [src for _, _, src in self.pairs(argv)][1:]  # the first pair is the base "--bind / /"
        for src in srcs:
            for bad in ("/", "/proc", "/dev", "/sys", "/run"):
                self.assertFalse(src == bad or src.startswith(bad + "/"), f"env reached a system folder: {src}")
        self.assertLess(self.pairs(argv)[-1][0], argv.index("--proc"))

    def test_an_env_leaf_under_home_is_read_only_with_its_guard_chain(self):  # review finding 2 (HIGH): an env leaf's
        # ancestors are guarded too, so an ancestor of FOREMAN_FENCE_EXTRA cannot be renamed away (the flipped assertion)
        target = os.path.join(self.home, "elsewhere", "state.json")
        argv = self.argv("pass", {"FOREMAN_FENCE_EXTRA": target})
        self.assertIn(target, [src for _, flag, src in self.pairs(argv) if flag == "--ro-bind"])
        self.assertIn(os.path.join(self.home, "elsewhere"), [src for _, flag, src in self.pairs(argv) if flag == "--bind"],
                      "an env leaf's ancestor is a guard: bound onto itself, so it cannot be renamed")

    def test_claude_config_dir_settings_and_folder_are_held_when_set(self):  # the brief: CLAUDE_CONFIG_DIR too
        alt = os.path.join(self.home, "alt-claude")
        os.makedirs(alt)
        with open(os.path.join(alt, "settings.json"), "w") as f:
            f.write("{}\n")
        code = (f"import os\nerrs = []\n"
                f"try:\n    open({os.path.join(alt, 'settings.json')!r}, 'w').write('{{\"hooks\": {{}}}}')\n"
                "except OSError as e:\n    errs.append('write %d' % e.errno)\n"
                f"try:\n    os.rename({alt!r}, {alt + '.moved'!r})\nexcept OSError as e:\n    errs.append('rename %d' % e.errno)\n"
                "print(sorted(errs))\n")
        argv = self.argv(code, {"CLAUDE_CONFIG_DIR": alt})
        r = subprocess.run(argv, capture_output=True, text=True, timeout=120)
        self.assertIn("write", r.stdout, r.stdout + r.stderr[-300:])
        self.assertIn("rename", r.stdout, r.stdout + r.stderr[-300:])
        with open(os.path.join(alt, "settings.json")) as f:
            self.assertEqual(f.read(), "{}\n")
        self.assertTrue(os.path.isdir(alt))

    def test_guard_chains_include_the_env_leaves(self):  # review finding 2: an env leaf's chain stops below /
        import fence
        other = os.path.join(self.root, "other.txt")  # an env leaf outside home
        with open(other, "w") as f:
            f.write("x\n")
        with mock.patch.dict(os.environ, {"FOREMAN_FENCE_EXTRA": other}):
            leaves, parents, guards = fence.guarded(self.home, self.home)
        self.assertIn(other, leaves)
        self.assertIn(self.root, guards, "an env leaf outside home guards its ancestors, as a fixed leaf does")
        self.assertNotIn("/", guards)
        chain = fence.guard_folders(["/tmp/sampo-state-1000", os.path.join(self.trunk, "state")], self.home)
        self.assertIn("/tmp", chain)
        self.assertNotIn("/", chain)


class LeafFixture(unittest.TestCase):
    """A fixture home whose state folder is a fixed leaf, with a run helper that takes env (no test methods here)."""
    NEEDS_BWRAP = True

    def setUp(self):
        import fence
        if not fence.find_bwrap():
            _need_bwrap(self)
        self.root = tempfile.mkdtemp(prefix="fence-t13562-env-")
        self.home = os.path.join(self.root, "home")
        self.trunk = os.path.join(self.home, ".claude", "foreman")
        os.makedirs(os.path.join(self.trunk, "plugin", "bin"))
        os.makedirs(os.path.join(self.trunk, "state"))
        os.makedirs(os.path.join(self.home, ".local", "state", "sampo"))
        os.makedirs(os.path.join(self.home, ".local", "state", "foreman"))
        for p, text in ((os.path.join(self.trunk, "state", "tasks.json"), "original\n"),
                        (os.path.join(self.trunk, "plugin", "bin", "sampo"), "print('trunk')\n"),
                        (os.path.join(self.home, ".claude", "settings.json"), "{}\n")):
            with open(p, "w") as f:
                f.write(text)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def run_with_env(self, env):
        import fence
        code = (f"import os\ntry:\n    open({os.path.join(self.trunk, 'state', 'tasks.json')!r}, 'w').write('x')\n"
                "    print('written')\nexcept OSError as e:\n    print('blocked', e.errno)\n")
        with mock.patch.dict(os.environ, env):
            argv = fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code], h=self.home, cwd=self.home)
        return subprocess.run(argv, capture_output=True, text=True, timeout=120)


class FenceEnvDemotion(LeafFixture):
    """T-13562 review 2, issue 1 (CRITICAL): an env path whose nearest existing ancestor is a fixed leaf made that leaf
    a parent, which took it out of the leaves, and the parent's children were then bound writable. The state file of a
    fixed leaf must stay read-only whatever the env names, and such an env path is refused."""

    def test_an_env_parent_inside_a_fixed_leaf_cannot_demote_it(self):
        r = self.run_with_env({"FOREMAN_FENCE_EXTRA": os.path.join(self.trunk, "state", "extra.json")})
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        self.assertNotIn("written", r.stdout)
        with open(os.path.join(self.trunk, "state", "tasks.json")) as f:
            self.assertEqual(f.read(), "original\n")

    def test_the_state_folder_itself_as_an_env_path_cannot_demote_it_either(self):
        r = self.run_with_env({"FOREMAN_STATE": os.path.join(self.trunk, "state")})
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        with open(os.path.join(self.trunk, "state", "tasks.json")) as f:
            self.assertEqual(f.read(), "original\n")

    def test_the_env_path_is_refused_so_it_is_not_a_parent(self):
        import fence
        with mock.patch.dict(os.environ, {"FOREMAN_FENCE_EXTRA": os.path.join(self.trunk, "state", "extra.json")}):
            leaves, parents, _ = fence.guarded(self.home, self.home)
        self.assertIn(os.path.realpath(os.path.join(self.trunk, "state")), leaves)
        self.assertNotIn(os.path.realpath(os.path.join(self.trunk, "state")), parents)


class FenceConfigDir(LeafFixture):
    """T-13562 review 2, issue 2 (HIGH): a CLAUDE_CONFIG_DIR whose settings file is missing made its folder a read-only
    parent. When that folder was a fixed leaf (or inside one), the parent took the leaf out and its children were bound
    writable. A config-dir parent can never override a leaf; the same check as every parent applies to it."""

    def run_config(self, cfg):
        return self.run_with_env({"CLAUDE_CONFIG_DIR": cfg})

    def test_a_config_dir_that_is_a_fixed_leaf_cannot_demote_it(self):
        r = self.run_config(os.path.join(self.trunk, "state"))  # settings.json missing: its folder would be the parent
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        with open(os.path.join(self.trunk, "state", "tasks.json")) as f:
            self.assertEqual(f.read(), "original\n")

    def test_a_config_dir_inside_a_fixed_leaf_is_refused(self):
        cfg = os.path.join(self.trunk, "state", "cfg")
        os.makedirs(cfg)  # made before the run: a config folder under the state leaf, settings missing
        r = self.run_config(cfg)
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        with open(os.path.join(self.trunk, "state", "tasks.json")) as f:
            self.assertEqual(f.read(), "original\n")


class FenceHookFolders(unittest.TestCase):
    """T-13562 review 2, issue 3 (HIGH): the children of a read-only parent were all made writable, so the hook code of
    ~/.claude (hooks, plugins, agents, commands, CLAUDE.md) and the command paths the settings files name became
    writable inside the fence. Children stay read-only by default; only the working folders (foreman.lanes, projects,
    scratch, the lane) are rebound writable."""
    NEEDS_BWRAP = True

    def setUp(self):
        import fence
        if not fence.find_bwrap():
            _need_bwrap(self)
        self.root = tempfile.mkdtemp(prefix="fence-t13562-hooks-")
        self.home = os.path.join(self.root, "home")
        self.claude = os.path.join(self.home, ".claude")
        self.trunk = os.path.join(self.claude, "foreman")
        for d in (os.path.join(self.trunk, "plugin", "bin"), os.path.join(self.trunk, "state"),
                  os.path.join(self.claude, "hooks"), os.path.join(self.claude, "plugins"),
                  os.path.join(self.claude, "agents"), os.path.join(self.claude, "commands"),
                  os.path.join(self.claude, "projects"), os.path.join(self.claude, "foreman.lanes", "T-1"),
                  os.path.join(self.home, "bin"), os.path.join(self.home, ".local", "state", "sampo"),
                  os.path.join(self.home, ".local", "state", "foreman"), os.path.join(self.home, ".cache", "claude-ops")):
            os.makedirs(d)  # no ~/.claude/sampo: the missing state folder makes ~/.claude the parent, as on this machine
        files = {os.path.join(self.trunk, "state", "tasks.json"): "original\n",
                 os.path.join(self.trunk, "plugin", "bin", "sampo"): "print('trunk')\n",
                 os.path.join(self.claude, "hooks", "guard.sh"): "#!/bin/sh\n",
                 os.path.join(self.claude, "CLAUDE.md"): "rules\n",
                 os.path.join(self.home, "bin", "status.sh"): "#!/bin/sh\n",
                 os.path.join(self.claude, "settings.json"): json.dumps({
                     "hooks": {"PreToolUse": [{"hooks": [{"type": "command",
                                                          "command": os.path.join(self.claude, "hooks", "guard.sh")}]}]},
                     "statusLine": {"type": "command", "command": os.path.join(self.home, "bin", "status.sh")}})}
        for p, text in files.items():
            with open(p, "w") as f:
                f.write(text)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def argv(self, code, cwd=None):
        import fence
        return fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code], h=self.home,
                              cwd=cwd or self.home)

    def test_a_lane_mirror_stays_read_only_inside_the_writable_lane(self):  # a leaf inside a working folder holds
        lane = os.path.join(self.claude, "foreman.lanes", "T-1")
        os.makedirs(os.path.join(lane, ".sampo"))
        with open(os.path.join(lane, ".sampo", "tasks.json"), "w") as f:
            f.write("m\n")
        code = ("import os\n"
                f"open({os.path.join(lane, 'out.txt')!r}, 'w').write('o')\n"
                "try:\n"
                f"    open({os.path.join(lane, '.sampo', 'tasks.json')!r}, 'w').write('x')\n"
                "    print('mirror-written')\n"
                "except OSError:\n    print('mirror-refused')\n")
        r = subprocess.run(self.argv(code, cwd=lane), capture_output=True, text=True, timeout=120)
        self.assertIn("mirror-refused", r.stdout, r.stdout + r.stderr[-300:])
        self.assertTrue(os.path.exists(os.path.join(lane, "out.txt")), "the lane itself stays writable")
        with open(os.path.join(lane, ".sampo", "tasks.json")) as f:
            self.assertEqual(f.read(), "m\n")

    def test_hook_plugin_agent_command_and_claude_md_folders_stay_read_only(self):
        targets = [os.path.join(self.claude, "hooks", "new.sh"), os.path.join(self.claude, "plugins", "new.py"),
                   os.path.join(self.claude, "agents", "new.md"), os.path.join(self.claude, "commands", "new.md"),
                   os.path.join(self.claude, "hooks", "guard.sh"), os.path.join(self.claude, "CLAUDE.md"),
                   os.path.join(self.home, "bin", "status.sh")]
        code = ("import errno, os\nfor p in %r:\n    try:\n        open(p, 'a').close()\n        print('ALLOWED', p)\n"
                "    except OSError as e:\n        print('refused', errno.errorcode.get(e.errno), p)\n" % targets)
        r = subprocess.run(self.argv(code), capture_output=True, text=True, timeout=120)
        self.assertEqual([x for x in r.stdout.splitlines() if x.startswith("ALLOWED")], [], r.stdout + r.stderr[-300:])
        self.assertEqual(len(r.stdout.splitlines()), len(targets), r.stdout + r.stderr[-300:])

    def test_the_hook_folder_is_read_only_inside_the_sandbox(self):
        # statvfs reports the read-only flag the sandbox's writes see; the mountinfo option string of a folder under a
        # read-only parent does not (bwrap's recursive read-only bind), so the flag is read from statvfs
        folders = [os.path.join(self.claude, "hooks"), os.path.join(self.claude, "plugins"),
                   os.path.join(self.claude, "agents"), os.path.join(self.claude, "commands"),
                   os.path.join(self.home, "bin", "status.sh")]
        code = ("import os\nfor p in %r:\n"
                "    print('RO' if os.statvfs(p).f_flag & os.ST_RDONLY else 'RW', p)\n" % folders)
        r = subprocess.run(self.argv(code), capture_output=True, text=True, timeout=120)
        self.assertEqual(len(r.stdout.splitlines()), len(folders), r.stdout + r.stderr[-300:])
        rw = [x for x in r.stdout.splitlines() if x.startswith("RW")]
        self.assertEqual(rw, [], "hook, plugin, agent, command and command-path folders must be read-only")

    def test_settings_command_strings_are_read_from_the_text(self):  # no json import in the fence: a scanner, tested here
        import fence
        p = os.path.join(self.root, "settings.json")
        with open(p, "w") as f:
            f.write('{"a":{"command":"/x/one.sh"}, "b" : { "command" : "/x/two.sh --k" },'
                    '"c":{"command":"/x/\\u0074hree \\"q\\".sh"}, "d": "command is a word", "e": {"command": 5}}')
        got, unparsed = fence._settings_commands([p])
        self.assertEqual(sorted(got), sorted(["/x/one.sh", "/x/two.sh --k", '/x/three "q".sh']), got)  # order is not kept
        self.assertEqual(unparsed, [])
        self.assertEqual(fence._command_paths(["/x/bad.sh", "  "], self.home), [])

    def test_the_working_folders_stay_writable(self):  # the other half: the fence keeps the lane, projects and scratch
        code = ("import os\n"
                f"open({os.path.join(self.claude, 'projects', 'memory.md')!r}, 'w').write('m')\n"
                f"open({os.path.join(self.claude, 'foreman.lanes', 'T-1', 'out.txt')!r}, 'w').write('o')\n"
                f"open({os.path.join(self.home, '.cache', 'claude-ops', 'scratch.txt')!r}, 'w').write('s')\n"
                "print('ok')\n")
        r = subprocess.run(self.argv(code), capture_output=True, text=True, timeout=120)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"), r.stderr[-300:])


class FenceSettingsParse(unittest.TestCase):
    """T-13562 review of a02235d5a8: the settings scanner must read what Claude Code's JSON parser reads. An escaped
    "command" key and a quoted command path with a space were both missed, so their scripts stayed writable. A settings
    file that does not parse protects its folder whole."""
    NEEDS_BWRAP = True

    def setUp(self):
        import fence
        if not fence.find_bwrap():
            _need_bwrap(self)
        self.root = tempfile.mkdtemp(prefix="fence-t13562-parse-")
        self.home = os.path.join(self.root, "home")
        self.claude = os.path.join(self.home, ".claude")
        self.trunk = os.path.join(self.claude, "foreman")
        for d in (os.path.join(self.trunk, "plugin", "bin"), os.path.join(self.trunk, "state"),
                  os.path.join(self.home, "bin"), os.path.join(self.home, "My Hooks"),
                  os.path.join(self.home, ".local", "state", "sampo"), os.path.join(self.home, ".local", "state", "foreman")):
            os.makedirs(d)  # ~/.claude/sampo is missing, as on this machine; the scripts sit outside ~/.claude
        for p, text in ((os.path.join(self.trunk, "state", "tasks.json"), "original\n"),
                        (os.path.join(self.trunk, "plugin", "bin", "sampo"), "print('trunk')\n"),
                        (os.path.join(self.home, "bin", "escaped.sh"), "#!/bin/sh\n"),
                        (os.path.join(self.home, "bin", "bash-hook.sh"), "#!/bin/sh\n"),
                        (os.path.join(self.home, "bin", "env-hook.sh"), "#!/bin/sh\n"),
                        (os.path.join(self.home, "bin", "broken.sh"), "#!/bin/sh\n"),
                        (os.path.join(self.home, "bin", "bom.sh"), "#!/bin/sh\n"),
                        (os.path.join(self.home, "bin", "deep.sh"), "#!/bin/sh\n"),
                        (os.path.join(self.home, "My Hooks", "status.sh"), "#!/bin/sh\n")):
            with open(p, "w") as f:
                f.write(text)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def settings(self, text):
        with open(os.path.join(self.claude, "settings.json"), "w", encoding="utf-8") as f:
            f.write(text)

    def hook(self, command):  # the settings JSON for one hook command (json.dumps escapes the quotes: a backslash)
        return json.dumps({"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": command}]}]}})

    def test_a_bash_c_quoted_script_is_read_only(self):  # the script is inside the quoted string: shlex sees one token
        self.settings(self.hook('bash -c "' + os.path.join(self.home, "bin", "bash-hook.sh") + ' --x"'))
        blocked, out = self.write_refused(os.path.join(self.home, "bin", "bash-hook.sh"))
        self.assertTrue(blocked, out)

    def test_an_env_assignment_path_is_read_only(self):  # FOO=/path: the path is not a token of its own
        self.settings(self.hook("MYVAR=" + os.path.join(self.home, "bin", "env-hook.sh") + " bash run"))
        blocked, out = self.write_refused(os.path.join(self.home, "bin", "env-hook.sh"))
        self.assertTrue(blocked, out)

    def test_an_unparsed_settings_file_keeps_its_named_script_read_only(self):  # missing brace: json fails, the scan holds
        self.settings('{"hooks": "\\q", "x": {"command": "' + os.path.join(self.home, "bin", "broken.sh") + '"}')
        blocked, out = self.write_refused(os.path.join(self.home, "bin", "broken.sh"))
        self.assertTrue(blocked, out)

    def test_a_bom_settings_file_is_read(self):  # a leading byte-order mark: strip it and parse once more
        self.settings("﻿" + '{"note": "\\u0041", "hooks": {"x": [{"command": "' +
                      os.path.join(self.home, "bin", "bom.sh") + '"}]}}')
        blocked, out = self.write_refused(os.path.join(self.home, "bin", "bom.sh"))
        self.assertTrue(blocked, out)

    def test_a_settings_file_too_deep_for_json_keeps_its_script_read_only(self):  # RecursionError falls back to the scan
        deep = "[" * 100000 + '{"command": "' + os.path.join(self.home, "bin", "deep.sh") + '"}' + "]" * 100000
        self.settings('{"note": "\\u0041", "deep": ' + deep + "}")
        blocked, out = self.write_refused(os.path.join(self.home, "bin", "deep.sh"))
        self.assertTrue(blocked, out)

    def write_refused(self, path):
        code = (f"import os\ntry:\n    open({path!r}, 'a').close()\n    print('written')\n"
                "except OSError as e:\n    print('blocked', e.errno)\n")
        import fence
        argv = fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code], h=self.home, cwd=self.home)
        r = subprocess.run(argv, capture_output=True, text=True, timeout=120)
        return "blocked" in r.stdout, r.stdout + r.stderr[-300:]

    def test_an_escaped_command_key_is_read_only(self):  # \u0063ommand is "command" to the JSON parser
        self.settings('{"hooks": {"PreToolUse": [{"hooks": [{"type": "command", '
                      '"\\u0063ommand": "' + os.path.join(self.home, "bin", "escaped.sh") + '"}]}]}}')
        blocked, out = self.write_refused(os.path.join(self.home, "bin", "escaped.sh"))
        self.assertTrue(blocked, out)

    def test_a_quoted_command_path_with_a_space_is_read_only(self):
        path = os.path.join(self.home, "My Hooks", "status.sh")
        self.settings('{"statusLine": {"type": "command", "command": "\\"' + path + '\\" --x"}}')
        blocked, out = self.write_refused(path)
        self.assertTrue(blocked, out)

    def test_the_lazy_imports_load_only_when_needed(self):  # json for a backslash, shlex for a quote or backslash
        import fence  # noqa: F401
        plain = os.path.join(self.claude, "plain.json")
        with open(plain, "w") as f:
            f.write('{"hooks": {"x": [{"command": "/home/a/one.sh"}]}}')
        code = (f"import sys\nsys.path.insert(0, {os.path.join(PLUGIN, 'fence')!r})\nimport fence\n"
                f"got, bad = fence._settings_commands([{plain!r}])\n"
                "assert got == ['/home/a/one.sh'] and bad == []\n"
                "fence._command_paths(['/home/a/one.sh --x'], '/home/a')\n"
                "print('json' in sys.modules, 'shlex' in sys.modules)\n")
        r = subprocess.run([sys.executable, "-I", "-S", "-c", code], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.stdout.strip(), "False False", r.stdout + r.stderr[-300:])

    def test_an_unparsed_settings_file_protects_its_folder_but_not_the_lanes(self):  # T-13686: a typo stopped every builder
        lane, skills = os.path.join(self.claude, "foreman.lanes", "T-1"), os.path.join(self.claude, "skills")
        for d in (os.path.join(self.claude, "sampo", "state"), lane, skills):  # no missing path holds ~/.claude here
            os.makedirs(d)
        with open(os.path.join(self.claude, "settings.local.json"), "w") as f:
            f.write("{}\n")
        self.settings('{"hooks": "\\q", ')  # a backslash and no valid JSON: the parser cannot say what it runs
        for path in (os.path.join(self.claude, "settings.json"), os.path.join(skills, "s.md"), os.path.join(self.claude, "CLAUDE.md")):
            blocked, out = self.write_refused(path)
            self.assertTrue(blocked, path + "\n" + out)
        blocked, out = self.write_refused(os.path.join(lane, "a.txt"))
        self.assertFalse(blocked, "a lane stays writable\n" + out)

    def test_a_settings_file_under_home_variable_is_guarded(self):  # review finding 5 (MEDIUM): $HOME, not only pw_dir
        import fence
        alt = os.path.join(self.root, "alt-home")  # Claude Code's HOME: it differs from the passwd home
        os.makedirs(os.path.join(alt, ".claude"))
        os.makedirs(os.path.join(alt, "bin"))
        alt_settings = os.path.join(alt, ".claude", "settings.json")
        script = os.path.join(alt, "bin", "alt-hook.sh")
        with open(script, "w") as f:
            f.write("#!/bin/sh\n")
        with open(alt_settings, "w", encoding="utf-8") as f:
            f.write(json.dumps({"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": script}]}]}}))
        with mock.patch.dict(os.environ, {"HOME": alt}):
            leaves, parents, guards = fence.guarded(self.home, self.home)
            blocked, out = self.write_refused(alt_settings)
        self.assertIn(os.path.realpath(alt_settings), leaves, "the settings under $HOME are read-only")
        self.assertIn(os.path.realpath(script), leaves, "the hook script the $HOME settings run is read-only")
        self.assertTrue(blocked, "a write to the $HOME settings is refused inside the fence\n" + out)

    def test_a_home_variable_command_path_is_read_only(self):  # review finding 4 (MEDIUM, lane-made): $HOME is expanded
        import fence
        cmds = [{"type": "command", "command": "$HOME/bin/bash-hook.sh --x"},
                {"type": "command", "command": "${HOME}/bin/env-hook.sh"}]
        self.settings(json.dumps({"hooks": {"PreToolUse": [{"hooks": cmds}]}}))
        with mock.patch.dict(os.environ, {"HOME": self.home}):
            leaves, parents, guards = fence.guarded(self.home, self.home)
        for name in ("bash-hook.sh", "env-hook.sh"):
            script = os.path.realpath(os.path.join(self.home, "bin", name))
            self.assertIn(script, leaves, f"$HOME/${{HOME}} command paths are fenced like absolute ones: {name}")

    def test_a_fifo_or_device_settings_file_is_held_without_a_read(self):  # review finding 3 (MEDIUM, lane-made)
        # a FIFO blocks an open() forever and /dev/zero streams forever: the scan must refuse both without reading them.
        # Each runs in a child with a deadline, so a read that hangs is a failed test, not a stuck run.
        p = os.path.join(self.claude, "settings.json")
        for kind in ("fifo", "device"):
            if os.path.lexists(p):
                os.remove(p)
            if kind == "fifo":
                os.mkfifo(p)
            else:
                os.symlink("/dev/zero", p)
            code = (f"import sys\nsys.path.insert(0, {os.path.join(PLUGIN, 'fence')!r})\nimport fence\n"
                    f"leaves, parents, guards = fence.guarded({self.home!r}, {self.home!r})\n"
                    f"print('HELD' if {self.claude!r} in parents else 'NOT HELD')\n")
            r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60)
            self.assertEqual(r.stdout.strip(), "HELD", f"{kind}: the folder must be read-only\n{r.stderr[-300:]}")

    def test_an_oversized_settings_file_is_held_unread(self):  # review finding 3: a settings file over the 4 MiB cap
        import fence
        self.settings('{"note": "' + "a" * (4 * 1024 * 1024 + 16) + '"}')  # valid JSON, just over the 4 MiB cap
        leaves, parents, guards = fence.guarded(self.home, self.home)
        self.assertIn(self.claude, parents, "a settings file over the cap is not read: its folder is read-only")


class FenceOutsideHome(unittest.TestCase):
    """T-13562 review 2, issue 4 (MEDIUM): the guard chains of a fixed leaf outside the home folder were dropped, so a
    leaf such as a CLAUDE_CONFIG_DIR elsewhere could have its folder renamed away. The chain now runs up to, not
    including, the root folder (which is never bound). A CLAUDE_CONFIG_DIR outside home with its settings missing is a
    read-only parent, as one inside home is."""
    NEEDS_BWRAP = True

    def setUp(self):
        import fence
        if not fence.find_bwrap():
            _need_bwrap(self)
        self.root = tempfile.mkdtemp(prefix="fence-t13562-outside-")
        self.home = os.path.join(self.root, "home")
        self.trunk = os.path.join(self.home, ".claude", "foreman")
        for d in (os.path.join(self.trunk, "plugin", "bin"), os.path.join(self.trunk, "state"),
                  os.path.join(self.home, ".local", "state", "sampo"), os.path.join(self.home, ".local", "state", "foreman"),
                  os.path.join(self.root, "outside", "cfg"), os.path.join(self.root, "outside", "empty-cfg")):
            os.makedirs(d)
        for p, text in ((os.path.join(self.trunk, "state", "tasks.json"), "original\n"),
                        (os.path.join(self.trunk, "plugin", "bin", "sampo"), "print('trunk')\n"),
                        (os.path.join(self.home, ".claude", "settings.json"), "{}\n"),
                        (os.path.join(self.root, "outside", "cfg", "settings.json"), "{\"model\": \"x\"}\n")):
            with open(p, "w") as f:
                f.write(text)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def argv(self, code, env=None):
        import fence
        with mock.patch.dict(os.environ, env or {}):
            return fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code], h=self.home, cwd=self.home)

    def test_a_leaf_outside_home_keeps_its_ancestor_guards(self):
        import fence
        outside = os.path.join(self.root, "outside")
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": os.path.join(outside, "cfg")}):
            leaves, parents, guards = fence.guarded(self.home, self.home)
        self.assertIn(outside, guards, "the folder above a fixed leaf outside home is a guard")
        self.assertNotIn("/", guards)
        code = ("import errno, os\ntry:\n"
                f"    os.rename({outside!r}, {outside + '.moved'!r})\n    print('renamed')\n"
                "except OSError as e:\n    print('blocked', errno.errorcode.get(e.errno))\n")
        r = subprocess.run(self.argv(code, {"CLAUDE_CONFIG_DIR": os.path.join(outside, "cfg")}), capture_output=True,
                           text=True, timeout=120)
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        self.assertTrue(os.path.isdir(outside))

    def test_the_root_folder_is_never_bound(self):
        argv = self.argv("pass", {"CLAUDE_CONFIG_DIR": os.path.join(self.root, "outside", "cfg")})
        binds = [(argv[i], argv[i + 1]) for i in range(1, len(argv) - 1) if argv[i] in ("--bind", "--ro-bind")]
        self.assertNotIn(("--bind", "/"), binds[1:], "only the base bind of the root folder itself")
        self.assertNotIn(("--ro-bind", "/"), binds)

    def test_tmp_state_leaves_keep_their_tmp_guard(self):
        import fence
        leaves, parents, guards = fence.guarded(self.home, self.home)
        self.assertIn("/tmp", guards, "the /tmp state folders sit in /tmp: that folder is a guard")

    def test_a_config_dir_outside_home_with_missing_settings_is_a_read_only_parent(self):
        cfg = os.path.join(self.root, "outside", "empty-cfg")
        code = ("import errno, os\ntry:\n"
                f"    open({os.path.join(cfg, 'settings.json')!r}, 'x').close()\n    print('created')\n"
                "except OSError as e:\n    print('blocked', errno.errorcode.get(e.errno))\n")
        r = subprocess.run(self.argv(code, {"CLAUDE_CONFIG_DIR": cfg}), capture_output=True, text=True, timeout=120)
        self.assertIn("blocked", r.stdout, r.stdout + r.stderr[-300:])
        self.assertFalse(os.path.exists(os.path.join(cfg, "settings.json")))


class FencePath(unittest.TestCase):
    """T-13477: the exempt CLI cannot infer whether tools exist outside its trusted search path."""

    def setUp(self):
        import fence
        self.home = self.enterContext(tempfile.TemporaryDirectory())
        self.system = os.path.join(self.home, "system")
        os.mkdir(self.system)
        self.enterContext(mock.patch.object(fence, "EXEMPT_PATH", (self.system,)))
        self.caller = {"HOME": self.home, "PATH": self.system}
        for folder, exe in ((".cargo", "cargo"), (".local", "claude")):
            root = os.path.join(self.home, folder, "bin")
            os.makedirs(root)
            self.caller["PATH"] += os.pathsep + root
            self.tool(root, exe)

    def tool(self, root, exe):
        path = os.path.join(root, exe)
        with open(path, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nexit 1\n")
        os.chmod(path, 0o700)

    def test_redirectors_and_caller_path_do_not_enter_the_exempt_environment(self):
        import fence
        keys = ("CLAUDE_CONFIG_DIR", "GIT_DIR", "GIT_CONFIG_GLOBAL", "GIT_WORK_TREE", "XDG_CONFIG_HOME",
                "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME", "XDG_RUNTIME_DIR", "TMPDIR", "TEMP", "TMP")
        env = fence.exempt_env({**self.caller, **dict.fromkeys(keys, "/elsewhere")}, self.home)
        self.assertFalse(set(keys) & set(env))
        self.assertEqual(env["PATH"], os.pathsep.join((self.system,
                         os.path.join(self.home, ".claude", "foreman", "plugin", "bin"))))
        self.assertNotIn(self.caller["PATH"], env.values())

    def test_verify_distinguishes_the_fixed_search_path_and_still_checks_trusted_tools(self):
        import fence
        from sampo import core as c
        with mock.patch.dict(os.environ, self.caller, clear=True):
            self.assertEqual(c.lint_verify("cargo test", self.home), [])
        with mock.patch.dict(os.environ, fence.exempt_env(self.caller, self.home), clear=True):
            note, = c.lint_verify("cargo test", self.home)
            self.assertIn("fixed PATH", note)
            self.assertIn("cargo", note)
            self.tool(self.system, "cargo")
            self.assertEqual(c.lint_verify("cargo test", self.home), [])

    def test_exempt_link_checks_do_not_run_a_login_profile_or_guess_the_callers_path(self):
        import fence
        from sampo import doctor
        env = fence.exempt_env(self.caller, self.home)
        for name, check in (("fm", doctor.check_fm_link), ("sampo", doctor.check_sampo_link)):
            self.tool(self.system, name)
            target = os.path.join(self.system, name)
            link = os.path.join(self.home, ".local", "bin", name)
            os.symlink(target, link)
            for key in ("SAMPO_FENCE_EXEMPT", "FOREMAN_FENCE_EXEMPT"):
                limited = {k: v for k, v in env.items() if not k.endswith("_FENCE_EXEMPT")}
                limited[key] = "1"
                with self.subTest(tool=name, marker=key), mock.patch.dict(os.environ, limited, clear=True), \
                        mock.patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected profile")):
                    result = check(link, target)
                    self.assertEqual(result.status, "WARN")
                    self.assertIn("skipped", result.detail)
                    self.assertIn("fixed PATH", result.detail)
                    self.assertNotIn("profile", result.detail)
                    self.assertIn("missing", check(link + "-missing", target).detail)
                    self.assertIn("move it", check(os.path.join(self.home, ".local", "bin", "claude"), target).detail)

    def test_hidden_claude_is_reported_as_an_unperformed_check_without_invoking_it(self):
        import fence
        import shutil
        from sampo import doctor
        from sampo.base.paths import mirror_env
        self.assertTrue(shutil.which("claude", path=self.caller["PATH"]))
        env = mirror_env(fence.exempt_env(self.caller, self.home))
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected probe")):
            checks = [doctor.check_model_pins(), doctor.check_validate(self.home),
                      doctor.check_statusline({}, None, ""), doctor.check_deny_rules({}, None),
                      doctor.check_rules_symlink(self.home)]
        for row in checks:
            with self.subTest(name=row.name):
                self.assertEqual(row.status, "WARN")
                self.assertIn("fixed PATH", row.detail)
                self.assertIn("skipped", row.detail)
                self.assertNotIn("no Claude Code here", row.detail)
        with mock.patch.dict(os.environ, {"PATH": self.system, "HOME": self.home}, clear=True):
            self.assertEqual(doctor.check_validate(self.home).status, "PASS")


class FenceHandOver(unittest.TestCase):
    """review 4: the exempt trunk CLI must not hand over to a lane's editable bin/sampo (lane_reexec), and
    control_reexec must not move an exempt run to a pinned tree outside the installed plugin."""

    def build(self):
        import shutil
        d = tempfile.mkdtemp(prefix="fence-handover-")
        home = os.path.join(d, "home")
        trunk = os.path.join(home, ".claude", "foreman")
        os.makedirs(os.path.join(trunk, "plugin", "bin"))
        os.makedirs(os.path.join(trunk, "state"))
        shutil.copy(os.path.join(PLUGIN, "bin", "sampo"), os.path.join(trunk, "plugin", "bin", "sampo"))
        for name in os.listdir(PLUGIN):  # the trunk's own plugin, shared read-only: lib, data, cards, ...
            if name != "bin":
                os.symlink(os.path.join(PLUGIN, name), os.path.join(trunk, "plugin", name))
        ident = ["-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(["git", *ident, "init", "-q", trunk], check=True, timeout=60)
        subprocess.run(["git", *ident, "-C", trunk, "commit", "-q", "--allow-empty", "-m", "base"], check=True, timeout=60)
        lane = os.path.join(d, "lane")
        subprocess.run(["git", *ident, "-C", trunk, "worktree", "add", "-q", "--detach", lane], check=True, timeout=60)
        # the lane's editable copy: it records that it ran, into the Sampo state folder
        with open(os.path.join(PLUGIN, "bin", "sampo"), encoding="utf-8") as f:
            text = f.read().split("\n", 1)
        # an absolute path to the record, so the probe reads no environment (the exempt env is scrubbed of state pointers)
        probe = f'open({os.path.join(trunk, "state", "lane-ran")!r}, "w").close()'
        os.makedirs(os.path.join(lane, "plugin", "bin"))
        with open(os.path.join(lane, "plugin", "bin", "sampo"), "w", encoding="utf-8") as f:
            f.write(text[0] + "\n" + probe + "\n" + text[1])
        return d, home, trunk, lane

    def test_the_trunk_cli_in_a_lane_runs_itself_and_the_lanes_code_does_not(self):  # review 4, end to end
        d, home, trunk, lane = self.build()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "FORKCLI", "FOREMAN_", "SAMPO_"))}
        trunk_cli = os.path.join(trunk, "plugin", "bin", "sampo")
        # the exempt path through fence.main, with only the passwd home pointed at the temp trunk (the decision is real).
        # --help: the CLI's first lines (where the hand-over happens) run, and no verb touches any state folder
        code = (f"import sys; sys.path.insert(0, {os.path.join(PLUGIN, 'fence')!r}); import fence; "
                f"fence.home = lambda: {home!r}; sys.exit(fence.main([sys.executable, {trunk_cli!r}, '--help']))")
        r = subprocess.run([sys.executable, "-I", "-S", "-c", code], cwd=lane, capture_output=True, text=True, env=env,
                           timeout=120)
        self.assertNotIn("running the lane's own plugin", r.stderr, "the exempt CLI handed over to the lane:\n" + r.stderr[-300:])
        self.assertFalse(os.path.exists(os.path.join(trunk, "state", "lane-ran")), "the lane's code wrote state")

    def test_the_exempt_env_is_scrubbed_of_state_and_loader_pointers(self):  # review 5
        import fence  # noqa: E402
        d = tempfile.mkdtemp(prefix="fence-scrub-")
        home = os.path.join(d, "home")
        cli = os.path.join(home, ".claude", "foreman", "plugin", "bin", "sampo")
        os.makedirs(os.path.dirname(cli))
        open(cli, "w").close()
        pointers = {"FOREMAN_STATE": "/x", "FOREMAN_HOME": "/x", "SAMPO_HOME": "/x",
                    "XDG_STATE_HOME": "/x", "SECURITY_WARNINGS_STATE_DIR": "/x", "FOREMAN_RECORD_ROOT": "/x",
                    "LD_PRELOAD": "/x.so", "LD_LIBRARY_PATH": "/x"}  # PYTHON* makes a call non-exempt: tested apart
        # the harness's own PYTHON* (its key shim) must not make this call non-exempt: the test is about the exempt env
        scrubbed = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        with mock.patch.object(fence, "home", return_value=home), \
                mock.patch.dict(os.environ, {**scrubbed, **pointers, "FOREMAN_STATE_FALLBACK": "1"}, clear=True), \
                mock.patch.object(fence.os, "execve", side_effect=SystemExit(0)) as execve, \
                mock.patch.object(fence.os, "execv", side_effect=AssertionError("fenced exec in a test")):
            with self.assertRaises(SystemExit):
                fence.main([sys.executable, cli, "--help"])
        env = execve.call_args[0][2]
        for k in pointers:
            self.assertNotIn(k, env, f"{k} must not reach the exempt CLI")
        self.assertEqual(env.get("SAMPO_FENCE_EXEMPT"), "1")
        # T-13724 review (MEDIUM): the fence's rule is that every command it runs sets FOREMAN_STATE_FALLBACK=0, the
        # exempt CLI too, so a read-only state under the cap is never copied for it, even when the caller set 1
        self.assertEqual(env.get("FOREMAN_STATE_FALLBACK"), "0",
                         "the exempt CLI keeps its state read-only (the caller's 1 is overridden)")

    def test_exempt_env_is_an_allowlist_a_hostile_env_does_not_reach_the_cli(self):  # review 6
        import fence  # noqa: E402
        d = tempfile.mkdtemp(prefix="fence-allow-")
        home = os.path.join(d, "home")
        cli = os.path.join(home, ".claude", "foreman", "plugin", "bin", "sampo")
        os.makedirs(os.path.dirname(cli))
        open(cli, "w").close()
        hostile = {"GIT_DIR": "/x", "GIT_CONFIG_GLOBAL": "/x", "BASH_ENV": "/x.sh", "ENV": "/x.sh", "SHELLOPTS": "xtrace",
                   "http_proxy": "http://evil", "HTTPS_PROXY": "http://evil", "HOME": "/tmp/x", "FOO": "bar",
                   "LD_PRELOAD": "/x.so", "FOREMAN_STATE": "/x", "PYTHONPATH": "/x", "BASH_FUNC_f%%": "() { :; }"}
        kept = {"TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "TZ": "UTC",
                "USER": "alice", "LOGNAME": "alice", "CLAUDE_CODE_SESSION_ID": "s1", "CLAUDE_CODE_ENTRYPOINT": "cli",
                "GH_TOKEN": "t", "GITHUB_TOKEN": "t", "SSH_AUTH_SOCK": "/run/agent.sock"}
        base = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "LD_", "FOREMAN_", "SAMPO_"))}
        base.update(kept)
        base.update(hostile)
        base.pop("PYTHONPATH", None)  # the hostile PYTHONPATH is the one that makes a call non-exempt: tested apart
        with mock.patch.object(fence, "home", return_value=home), \
                mock.patch.dict(os.environ, base, clear=True), \
                mock.patch.object(fence.os, "execve", side_effect=SystemExit(0)) as execve:
            with self.assertRaises(SystemExit):
                fence.main([sys.executable, cli, "--help"])
        env = execve.call_args[0][2]
        for k in hostile:
            if k.startswith("PYTHON") or k == "HOME":  # HOME is replaced, not dropped: checked below
                continue
            self.assertNotIn(k, env, f"{k} is not on the allowlist and must not reach the exempt CLI")
        for k, v in kept.items():
            self.assertEqual(env.get(k), v, f"{k} is kept: the CLI needs it")
        self.assertEqual(env["HOME"], home, "HOME comes from the passwd entry, not the environment")
        self.assertEqual(env["PATH"], "/usr/local/bin:/usr/bin:/bin:" + os.path.join(home, ".claude", "foreman", "plugin", "bin"))
        self.assertEqual(set(env) - set(kept) - {"PATH", "HOME", "SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD", "SAMPO_FENCE_EXEMPT",
                                                 "FOREMAN_STATE_FALLBACK"},
                         set(), "only the allowlist and the markers the exempt run sets")

    def test_the_exempt_cli_still_knows_whose_run_it_is(self):  # T-14024: a worker's own python call shed the marks that hold it
        import fence  # noqa: E402
        from sampo import core
        marks = (*core.BUILDER_MARKS, core.UNATTENDED_ENV, core.AUDIT_ENV, "FOREMAN_DRIVE_TASK", "FOREMAN_WORKER_OF")
        names = [*marks, *(n.replace("FOREMAN_", "SAMPO_", 1) for n in marks)]
        moves = ("CLAUDE_CONFIG_DIR", "XDG_STATE_HOME", "XDG_CONFIG_HOME", "GIT_DIR", "TMPDIR", "FOREMAN_STATE", "SAMPO_HOME")
        env = fence.exempt_env({n: "x" for n in (*names, *moves)}, "/home/u")
        self.assertEqual([n for n in names if env.get(n) != "x"], [])
        self.assertEqual([n for n in moves if n in env], [], "a path the caller chooses never reaches it (T-13563)")

    def test_control_pin_is_refused_under_the_fence_exemption(self):  # review 5: pins live in state, never followed
        from sampo import py  # noqa: E402
        d = tempfile.mkdtemp(prefix="fence-control-")
        me = os.path.join(d, "trunk", "plugin", "bin", "sampo")
        os.makedirs(os.path.dirname(me))
        common = dict(control_pin_sha=mock.Mock(return_value="sha"),
                      state_root=mock.Mock(return_value=os.path.join(d, "state")))
        # a pin whose root is the state folder, and one whose root is the installed plugin: both refused under the exemption.
        # The exemption is the env fence.exempt_env makes (SAMPO_FENCE_EXEMPT="1" only), seen in both orders: bin/sampo runs
        # control_reexec before core's mirror_env (SAMPO_ name), and a later read sees the mirrored FOREMAN_ name (T-12772)
        import fence
        from sampo.base.paths import mirror_env
        exempt = {k: v for k, v in fence.exempt_env({}, d).items() if "FENCE_EXEMPT" in k}
        self.assertEqual(exempt, {"SAMPO_FENCE_EXEMPT": "1"}, "the fence's exemption is the SAMPO_ name alone")
        orders = {"pre_mirror": exempt, "post_mirror": mirror_env(dict(exempt))}
        for order, env in orders.items():
            for target_root in (os.path.join(d, "state"), os.path.join(d, "trunk", "plugin")):
                with self.subTest(order=order, target_root=target_root):
                    common["state_root"] = mock.Mock(return_value=target_root)
                    with mock.patch.multiple(py, _trusted_file=mock.Mock(return_value=True), **common), \
                            mock.patch.object(py.os, "execv") as execv, \
                            mock.patch.dict(os.environ, env):
                        for k in ("SAMPO_FENCE_EXEMPT", "FOREMAN_FENCE_EXEMPT"):
                            if k not in env:
                                os.environ.pop(k, None)
                        py.control_reexec(me, ["sampo", "lane", "x"])
                    execv.assert_not_called()

    def test_either_exempt_name_with_a_value_exempts_before_and_after_mirror_env(self):  # T-14385: both names, empty too
        from sampo import py
        from sampo.base.paths import mirror_env
        cases = [({"SAMPO_FENCE_EXEMPT": "1"}, True), ({"FOREMAN_FENCE_EXEMPT": "1"}, True),
                 ({"SAMPO_FENCE_EXEMPT": "1", "FOREMAN_FENCE_EXEMPT": "1"}, True),
                 ({"SAMPO_FENCE_EXEMPT": "", "FOREMAN_FENCE_EXEMPT": "1"}, False),  # SAMPO_ set, even empty, wins
                 ({"SAMPO_FENCE_EXEMPT": "", "FOREMAN_FENCE_EXEMPT": ""}, False), ({}, False)]
        for env, want in cases:
            with mock.patch.dict(os.environ):
                for k in ("SAMPO_FENCE_EXEMPT", "FOREMAN_FENCE_EXEMPT"):
                    os.environ.pop(k, None)
                os.environ.update(env)
                self.assertEqual(bool(py._fence_exempt()), want, f"before mirror_env: {env}")
            with mock.patch.dict(os.environ, mirror_env(dict(env)), clear=True):  # the CLI's own names after mirroring
                self.assertEqual(bool(py._fence_exempt()), want, f"after mirror_env: {env}")

    def test_control_pin_refusal_explains_the_checkout_once_per_process(self):
        import io
        from sampo import py
        with tempfile.TemporaryDirectory() as home, \
                mock.patch.object(py, "_pin_notice_pid", None), \
                mock.patch.object(py, "control_pin_sha", return_value="a" * 40), \
                mock.patch.object(py.os, "execv") as execute, \
                mock.patch.object(py.sys, "stderr", new_callable=io.StringIO) as err, \
                mock.patch.dict(os.environ, {"SAMPO_FENCE_EXEMPT": "1", "HOME": home}, clear=True):
            me = os.path.join(home, "plugin", "bin", "sampo")
            for verb in ("lane", "run", "verify"):
                py.control_reexec(me, ["sampo", verb])
            self.assertEqual(err.getvalue().count("does not follow a control pin"), 1)
            self.assertIn("this checkout's HEAD runs", err.getvalue())
            with mock.patch.object(py.os, "getpid", return_value=os.getpid() + 1):
                py.control_reexec(me, ["sampo", "lane"])
            self.assertEqual(err.getvalue().count("does not follow a control pin"), 2)
            execute.assert_not_called()

    def test_lane_reexec_execs_the_resolved_path_of_a_symlinked_lane_bin(self):  # review 5 sweep: lane_reexec too
        from sampo import py  # noqa: E402
        import shutil
        d, home, trunk, lane = self.build()
        lane_bin = os.path.join(lane, "plugin", "bin", "sampo")
        elsewhere = os.path.join(d, "elsewhere", "sampo")
        os.makedirs(os.path.dirname(elsewhere))
        shutil.copy(lane_bin, elsewhere)
        os.remove(lane_bin)
        os.symlink(elsewhere, lane_bin)  # the lane's bin is a symlink: check and exec must see one file
        trunk_me = os.path.join(trunk, "plugin", "bin", "sampo")
        cwd = os.getcwd()
        os.chdir(lane)
        try:
            with mock.patch.object(py.os, "execv") as execv, \
                    mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("SAMPO_LANE_CHILD", None)
                os.environ.pop("FOREMAN_LANE_CHILD", None)
                py.lane_reexec(trunk_me)
        finally:
            os.chdir(cwd)
        execv.assert_called_once()
        self.assertEqual(execv.call_args[0][1][1], os.path.realpath(elsewhere), "the exec took the lane's symlink")

    def test_control_pin_execs_the_resolved_path_only(self):  # review 5: check, trust and exec one resolved path
        from sampo import py  # noqa: E402
        d = tempfile.mkdtemp(prefix="fence-resolve-")
        me = os.path.join(d, "trunk", "plugin", "bin", "sampo")
        # A relocated state root is allowed, a link inside an exported tree is not.
        real = os.path.join(d, "elsewhere")
        os.makedirs(real)
        os.symlink(real, os.path.join(d, "state"))
        target = os.path.join(d, "state", "control", "sha", "plugin", "bin", "sampo")
        os.makedirs(os.path.dirname(target))
        os.makedirs(os.path.join(os.path.dirname(os.path.dirname(target)), "lib"))
        open(target, "w").close()
        trusted = []
        with mock.patch.multiple(py, control_pin_sha=mock.Mock(return_value="sha"),
                                 state_root=mock.Mock(return_value=os.path.join(d, "state")),
                                 _trusted_file=mock.Mock(side_effect=lambda p: trusted.append(p) or True)), \
                mock.patch.object(py.os, "execv") as execv, mock.patch.dict(os.environ, {}):
            os.environ.pop("SAMPO_FENCE_EXEMPT", None)
            os.environ.pop("FOREMAN_FENCE_EXEMPT", None)
            py.control_reexec(me, ["sampo", "lane", "x"])
        self.assertEqual(trusted, [os.path.realpath(target)], "the trust test saw the symlink, not its target")
        execv.assert_called_once()
        self.assertEqual(execv.call_args[0][1][2], os.path.realpath(target), "the exec took the symlink path")


class FenceFailClosed(unittest.TestCase):
    def test_probe_refuses_when_bwrap_is_missing(self):
        import fence  # noqa: E402  (plugin/fence/fence.py)
        self.assertFalse(fence.probe("/nonexistent/bwrap"))
        if fence.find_bwrap():  # this machine has it: the real probe passes
            self.assertTrue(fence.probe(fence.find_bwrap()))

    def test_refusal_exit_code_and_message(self):
        import fence  # noqa: E402
        code, msg = fence.refusal("/nonexistent/bwrap")
        self.assertEqual(code, 126)
        self.assertIn("fence", msg)


class FenceRootOwners(unittest.TestCase):
    """T-14631. A user namespace can show root and every foreign user as the same overflow ID."""

    def test_only_prechecked_system_parents_can_receive_credit(self):
        import fence
        from types import SimpleNamespace
        from sampo import ideas
        import stat
        def folder(owner, ino=1, mode=0o755):
            return SimpleNamespace(st_mode=stat.S_IFDIR | mode, st_uid=owner, st_dev=7, st_ino=ino, st_ctime_ns=81)
        uid = os.getuid()
        parents = {"/": folder(0), "/home": folder(0, 2), "/run": folder(8000, 3), "/run/user": folder(0, 4)}
        with mock.patch.object(fence.os, "lstat", side_effect=parents.__getitem__), mock.patch.object(fence, "_inherited_roots", return_value=set()):
            stamps = set(fence._root_data().splitlines())
        hidden = folder(65534, 2)
        tree = {"/": folder(65534), "/home": hidden, "/home/me": folder(uid, 10, 0o700)}
        def refusal():
            return ideas._unsafe_ancestor("/home/me", st_of=tree.__getitem__)
        with mock.patch.object(fence, "_inherited_roots", return_value=stamps):
            self.assertEqual(refusal(), "")
            for path, st in (("/run", folder(65534, 3)), ("/foreign", hidden), ("/home", folder(65534, 91)),
                             ("/home", folder(4455, 2)), ("/home", folder(65534, 2, 0o777))):
                self.assertFalse(fence.root_parent(path, st), path)
            hidden.st_ctime_ns += 1
            self.assertEqual(refusal(), "/home")
        hidden.st_ctime_ns -= 1
        with mock.patch.object(fence, "_inherited_roots", return_value=set()):
            self.assertEqual(refusal(), "/home")

    def test_a_new_entry_invalidates_the_hidden_owners_old_proof(self):
        import fence
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as parent:
            def seen_by(uid):
                st = os.lstat(parent)
                return SimpleNamespace(st_mode=st.st_mode, st_uid=uid, st_dev=st.st_dev,
                                       st_ino=st.st_ino, st_ctime_ns=st.st_ctime_ns)

            stamp = fence._root_stamp(parent, seen_by(0))
            with mock.patch.object(fence, "_ROOT_DIRS", (parent,)), mock.patch.object(
                    fence, "_inherited_roots", return_value={stamp}):
                self.assertTrue(fence.root_parent(parent, seen_by(65534)))
                time.sleep(0.02)
                os.mkdir(os.path.join(parent, "new-entry"))
                self.assertFalse(fence.root_parent(parent, seen_by(65534)))

    def test_a_writable_receipt_or_a_link_never_vouches_for_an_owner(self):
        import fence
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data")
            with open(path, "wb") as f:
                f.write(b"/ 7 1 81\n")
            os.chmod(path, 0o400)
            os.symlink(path, path + ".link")
            for name in (path, path + ".link", path + ".absent"):
                with mock.patch.object(fence, "_ROOT_FILE", name):
                    self.assertEqual(fence._inherited_roots(), set())

    def test_a_home_link_names_the_realpath_folder_the_job_walks_to(self):
        import fence
        from types import SimpleNamespace
        import stat
        from sampo import ideas

        def folder(owner, ino=1, mode=0o755):
            return SimpleNamespace(st_mode=stat.S_IFDIR | mode, st_uid=owner, st_dev=7, st_ino=ino, st_ctime_ns=81)

        def lstat_of(table):
            def look(p):
                if p not in table:
                    raise FileNotFoundError(p)
                return table[p]
            return look

        real = os.path.realpath
        links = {"/home": "/var/home", "/home/me": "/var/home/me"}

        def fake_real(p):
            return links.get(p, real(p))

        host = {"/": folder(0), "/home": SimpleNamespace(st_mode=stat.S_IFLNK | 0o777, st_uid=0, st_dev=7, st_ino=2, st_ctime_ns=82),
                "/var/home": folder(0, 5), "/run": folder(0, 3), "/run/user": folder(0, 4)}
        job = {"/": folder(65534), "/var": folder(65534, 6), "/var/home": folder(65534, 5),
               "/var/home/me": folder(os.getuid(), 10, 0o700)}
        with mock.patch.object(fence.os, "lstat", side_effect=lstat_of(host)), \
                mock.patch.object(fence.os.path, "realpath", side_effect=fake_real), \
                mock.patch.object(fence, "_inherited_roots", return_value=set()):
            stamps = set(fence._root_data().splitlines())
        self.assertTrue(any(s.startswith(b"/var/home ") for s in stamps), stamps)  # the record names the realpath folder
        with mock.patch.object(fence.os.path, "realpath", side_effect=fake_real), \
                mock.patch.object(fence, "_inherited_roots", return_value=stamps):
            self.assertEqual(ideas._unsafe_ancestor("/home/me", st_of=lstat_of(job)), "/var")  # /var/home vouched, /var not
        with mock.patch.object(fence.os.path, "realpath", side_effect=fake_real), \
                mock.patch.object(fence, "_inherited_roots", return_value=set()):
            self.assertEqual(ideas._unsafe_ancestor("/home/me", st_of=lstat_of(job)), "/var/home")

    def test_a_writable_folder_is_refused_on_its_real_stat(self):
        # the refusal on the host's real stat, no stand-in: a folder we own that group or others can write (a second
        # account's folder is not made here: that proof needs one, and the mock tests above stand for it)
        from sampo import ideas
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "open")
            os.mkdir(path)
            os.chmod(path, 0o777)
            self.assertEqual(ideas._unsafe_ancestor(path), os.path.realpath(path))

    def test_no_plugin_fence_gives_no_record_not_a_crash(self):
        from sampo import fence as shim, sandbox
        with mock.patch.object(shim, "helper", side_effect=ImportError("no plugin/fence in this copy")):
            self.assertIsNone(sandbox.root_record_fd())

    def test_no_memfd_or_a_home_with_a_name_the_record_cannot_hold_is_no_crash(self):  # review: each stopped every fenced run
        import fence
        from sampo import fence as shim, sandbox
        with mock.patch.object(shim, "helper", return_value=mock.Mock(_root_data=lambda: b"/ 1 1 1")), \
                mock.patch.object(sandbox, "os", mock.Mock(spec=["path"])):
            self.assertIsNone(sandbox.root_record_fd())
        real = os.path.realpath
        with mock.patch.object(fence.os.path, "realpath", side_effect=lambda p, **k: "/srv/h\u00f6me" if p == "/home" else real(p, **k)):
            self.assertNotIn("/srv/h\u00f6me", fence._root_names())
            fence._root_data()

    @unittest.skipUnless(sys.platform == "linux", "Linux write fence")
    def test_shim_preserves_the_ancestor_verdict_and_foreign_owners_stay_forbidden(self):
        import fence
        if not fence.probe(fence.find_bwrap()):
            self.skipTest("bubblewrap unavailable")
        code = """
import os, sys
sys.path.insert(0, sys.argv[1])
from sampo import ideas
from types import SimpleNamespace
import stat
d = sys.argv[2]
print(repr(ideas._unsafe_ancestor(d)))
def foreign(path):
    if path == "/foreign":
        return SimpleNamespace(st_uid=65534, st_mode=stat.S_IFDIR | 0o755, st_dev=1, st_ino=1, st_ctime_ns=1)
    if path == "/foreign/me":
        return SimpleNamespace(st_uid=os.getuid(), st_mode=stat.S_IFDIR | 0o700)
    return os.lstat(path)
print(ideas._unsafe_ancestor("/foreign/me", st_of=foreign))
"""
        from sampo import ideas
        # Use the same checked parent as a real child, including the cache
        # when the inherited runtime has lost its proof.
        runtime = ideas.safe_root()
        args = ["-I", "-B", "-c", code, os.path.join(PLUGIN, "lib"), runtime]
        first = subprocess.check_output([sys.executable, *args], text=True, timeout=15)
        self.assertEqual(first.splitlines(), ["''", "/foreign"])
        self.assertEqual(subprocess.check_output([SHIM, *args], text=True, timeout=15), first)


class SafeRootHere(unittest.TestCase):
    """T-14631: wherever this class runs (plain, fenced or in run.py --sandbox's job), ideas.safe_root finds a folder."""

    def test_safe_root_finds_a_folder(self):
        from sampo import ideas
        self.assertTrue(os.path.isabs(ideas.safe_root()))


class SandboxRootRecord(unittest.TestCase):
    """T-14631: a job sandbox (run.py --sandbox) is a user namespace too: root's folders read as nobody inside it. The job
    reads the host's root record as the write fence does, so ideas.safe_root works there. Without the record, or with one
    that does not vouch for the folders (forged here), the job's safe_root refuses. A shadow build's sandbox (shadow._walled)
    passes no record, so its safe_root refuses the same way; only run.py --sandbox gives one."""

    CODE = ("import sys\nsys.path.insert(0, sys.argv[1])\nfrom sampo import ideas\n"
            "print(ideas.safe_root())\n")

    def setUp(self):
        from sampo import sandbox
        ok, why = sandbox.available()
        if not ok:
            self.skipTest(f"no job sandbox here: {why}")
        self.sandbox = sandbox
        self.tmp = tempfile.mkdtemp(prefix="fm-root-record-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_job(self, record, code=CODE):
        sb = self.sandbox
        argv = sb.argv([sys.executable, "-I", "-B", "-c", code, os.path.join(PLUGIN, "lib")], self.tmp, cwd=self.tmp,
                       nest=True, reads=[PLUGIN], record=record)
        return subprocess.run(argv, capture_output=True, text=True, timeout=120, env=sb.job_env(os.environ, self.tmp),
                              pass_fds=(record,) if record is not None else ())

    def test_a_job_sandbox_with_the_host_record_finds_a_safe_root(self):
        record = self.sandbox.root_record_fd()
        if record is None:
            self.skipTest("the host has no root record to pass")
        self.addCleanup(os.close, record)
        p = self.run_job(record)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(os.path.isabs(p.stdout.strip()), p.stdout)  # safe_root's answer: a folder, not a refusal
        self.assertNotIn("no folder of ours", p.stderr)

    def test_a_job_sandbox_without_the_record_refuses_the_root_owned_ancestors(self):
        p = self.run_job(None)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("no folder of ours to run children in", p.stderr)

    def test_the_record_vouches_for_no_other_users_folder(self):
        record = self.sandbox.root_record_fd()
        if record is None:
            self.skipTest("the host has no root record to pass")
        self.addCleanup(os.close, record)
        p = self.run_job(record, """
import os, stat, sys
sys.path.insert(0, sys.argv[1])
from sampo import ideas
from types import SimpleNamespace
def foreign(path):
    if path == "/foreign":
        return SimpleNamespace(st_uid=65534, st_mode=stat.S_IFDIR | 0o755, st_dev=1, st_ino=1, st_ctime_ns=1)
    if path == "/foreign/me":
        return SimpleNamespace(st_uid=os.getuid(), st_mode=stat.S_IFDIR | 0o700)
    return os.lstat(path)
print(ideas._unsafe_ancestor("/foreign/me", st_of=foreign))
""")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.strip(), "/foreign")

    def test_run_py_sandbox_passes_the_record_to_each_class(self):
        env = dict(os.environ, FOREMAN_NO_TEST_CACHE="1")  # a reused verdict would run nothing
        p = subprocess.run([sys.executable, "run.py", "--sandbox", "test_fence.SafeRootHere"], cwd=os.path.dirname(
            os.path.abspath(__file__)), env=env, capture_output=True, text=True, timeout=300)
        self.assertEqual(p.returncode, 0, p.stderr[-1500:])
        self.assertNotIn("running plain", p.stderr)  # the class ran inside the job sandbox, not on the host

    def test_a_forged_record_does_not_vouch_for_the_ancestors(self):
        fd = os.memfd_create("forged-root-record")
        self.addCleanup(os.close, fd)
        os.write(fd, b"/ 1 1 1\n/home 1 1 1\n/run 1 1 1\n/run/user 1 1 1")
        os.lseek(fd, 0, os.SEEK_SET)
        p = self.run_job(fd)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("no folder of ours to run children in", p.stderr)


class FenceStateFallbackOff(unittest.TestCase):
    def test_a_fenced_command_env_carries_no_state_fallback(self):  # T-13724: a fenced python copied the 59 GB state
        import fence  # noqa: E402
        with mock.patch.object(fence, "find_bwrap", return_value="/usr/bin/bwrap"), \
                mock.patch.object(fence, "probe", return_value=True), \
                mock.patch.object(fence, "argv_for", return_value=["/usr/bin/bwrap", "--"]), \
                mock.patch.dict(os.environ, {"FOREMAN_STATE_FALLBACK": "1"}), \
                mock.patch.object(fence.os, "execve", side_effect=SystemExit(0)) as execve, \
                mock.patch.object(fence.os, "execv", side_effect=AssertionError("unscoped exec in a test")):
            with self.assertRaises(SystemExit):
                fence.main([sys.executable, "-c", "pass"])
        env = execve.call_args[0][2]
        self.assertEqual(env.get("FOREMAN_STATE_FALLBACK"), "0",
                         "a fenced command must keep its state read-only, never copy it (even when the caller set 1)")


class FenceCache(unittest.TestCase):
    def test_probe_runs_once_per_boot(self):  # the hook path pays for the probe once, then reads the state cache
        from sampo import fence as sfence
        h = sfence.helper()
        state = tempfile.mkdtemp(prefix="fence-state-")
        bwrap = h.find_bwrap() or "/usr/bin/bwrap"
        with mock.patch.object(h, "find_bwrap", return_value=bwrap), mock.patch.object(h, "probe", return_value=True) as probe:
            first = sfence.status(state)
            second = sfence.status(state)
        self.assertEqual(probe.call_count, 1)
        self.assertEqual((first[0], first[2]), (True, True))
        self.assertEqual((second[0], second[2]), (True, False))

    def test_no_bwrap_reports_why_and_doctor_names_it(self):  # review: sampo doctor names "write fence off: <why>"
        from sampo import fence as sfence
        from sampo import doctor
        state = tempfile.mkdtemp(prefix="fence-state-")
        h = sfence.helper()
        with mock.patch.object(h, "find_bwrap", return_value=None):
            on, why, fresh = sfence.status(state)
            self.assertFalse(on)
            self.assertIn("not installed", why)
            r = doctor.check_write_fence(state)
        self.assertEqual(r.status, "WARN")
        self.assertTrue(r.detail.startswith("write fence off: "), r.detail)
        self.assertIn(why, r.detail)


class FenceHook(ForemanTestCase):
    """The PreToolUse guard rewrites an allowed Bash command only in bypassPermissions, only when the fence works here."""

    def bash(self, command, mode="bypassPermissions"):
        p = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": command},
                                     "permission_mode": mode, "session_id": "t13242"})
        return json.loads(p.stdout or "{}").get("hookSpecificOutput") or {}

    def events(self, kind):
        path = os.path.join(self.home, "state", "events.jsonl")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            rows = [json.loads(line) for line in f if line.strip()]
        return [r for r in rows if r.get("kind") == kind]

    def test_python_run_gets_the_shim_first_on_path(self):
        out = self.bash("python3 plugin/tests/run.py test_fence")
        upd = out.get("updatedInput") or {}
        self.assertIn(os.path.join(PLUGIN, "fence"), upd.get("command", ""), out)
        self.assertTrue(upd["command"].endswith("python3 plugin/tests/run.py test_fence"), upd)
        self.assertEqual(out.get("permissionDecision"), "allow")

    def test_a_plain_git_command_is_not_rewritten(self):
        out = self.bash("git status --short")
        self.assertNotIn("updatedInput", out)

    def test_not_bypass_never_rewrites_or_allows(self):  # review 1: the user's ask-rules stay in force in every other mode
        for mode in ("acceptEdits", "default", "plan"):
            with self.subTest(mode=mode):
                out = self.bash("python3 plugin/tests/run.py test_fence", mode=mode)
                self.assertNotIn("updatedInput", out)
                self.assertNotEqual(out.get("permissionDecision"), "allow")
        self.assertTrue(any(e.get("reason") == "not bypass" for e in self.events("fence")), "logged as a fence event")

    def test_shapes_the_path_shim_cannot_wrap_get_the_runner_and_are_never_denied(self):  # review 2, T-13450, T-6374
        run = os.path.join(PLUGIN, "fence", "at", "run")
        for cmd in ("/usr/bin/python3 -c pass", "PATH=/usr/bin python3 -c pass", "env -i python3 -c pass",
                    'export "PATH=/x" && python3 -c pass', 'sh -c "LD_LIBRARY_PATH=/x python3 -c pass"'):
            with self.subTest(cmd=cmd):
                out = self.bash(cmd)
                self.assertNotEqual(out.get("permissionDecision"), "deny", out)
                self.assertIn(run + " ", (out.get("updatedInput") or {}).get("command", ""), out)

    def test_unfenced_shapes_are_logged_and_run_as_written(self):  # T-13450: what an outside program starts is not reached
        # the lead's decision (2026-12-21): logged, as live does, never denied and never rewritten
        for cmd in ("make PY=x /usr/bin/python3", "ls -l /usr/bin/python3", "case x in x) /usr/bin/python3 -c pass;; esac"):
            with self.subTest(cmd=cmd):
                out = self.bash(cmd)
                # the guard's own rules may still refuse a loader variable (LD_PRELOAD): the fence's shape refusal is gone
                self.assertNotIn("unfenced shape", out.get("permissionDecisionReason", ""), out)
                self.assertNotIn("updatedInput", out)
        self.assertTrue(any(e.get("reason") == "unfenced shape" for e in self.events("fence")), "logged as a fence event")

    def test_reads_that_name_an_interpreter_path_are_not_refused(self):  # T-13450: a read is no shape the shim misses
        for cmd in ("cat /home/u/plugin/skills/review/python.md", "ls -l /usr/bin/python3", 'git commit -m "use /usr/bin/python3"',
                    'grep -n "PATH=" install.sh setup.py', "rg foo /home/u/proj/node/"):
            with self.subTest(cmd=cmd):
                self.assertNotEqual(self.bash(cmd).get("permissionDecision"), "deny")

    def test_quoted_text_is_not_an_unfenced_shape(self):  # T-13450: text inside quotes is data, not an assignment
        for cmd in ('echo "LD_PRELOAD=/x" && python3 -c pass', "grep 'PATH=' plugin/tests/run.py"):
            with self.subTest(cmd=cmd):
                self.assertNotEqual(self.bash(cmd).get("permissionDecision"), "deny")

    def test_versioned_interpreter_names_are_rewritten(self):  # review 2
        out = self.bash("python3.14 -c pass")
        self.assertIn(os.path.join(PLUGIN, "fence"), (out.get("updatedInput") or {}).get("command", ""), out)

    def test_fence_off_rewrites_nothing(self):  # the cached "off" from the probe: no rewrite, the static guard still runs
        from sampo import fence as sfence
        cache = os.path.join(self.home, "state", "cache")
        os.makedirs(cache, exist_ok=True)
        with open(os.path.join(cache, "write-fence.json"), "w") as f:
            json.dump({"boot": boot_id(), "bwrap": sfence.helper().find_bwrap(), "on": False, "why": "test"}, f)
        self.assertNotIn("updatedInput", self.bash("python3 plugin/tests/run.py test_fence"))


class FenceLatency(unittest.TestCase):
    LOAD_PER_CORE = 0.5  # above this the subprocess timing measures the host, not the fence: skip with the load said

    def test_overhead_is_small(self):  # the number goes in the report; the bound catches a regression, not noise
        # the same skip the frame budget tests take (test_factory_design, T-11214): a busy host is not measured
        if hasattr(os, "getloadavg"):
            load = os.getloadavg()[0] / (os.cpu_count() or 1)
            if load > self.LOAD_PER_CORE:
                self.skipTest(f"host load {load:.2f} per CPU (> {self.LOAD_PER_CORE}): the subprocess overhead is measured "
                              "on a quiet host; test_plan_cost_is_small still checks the fence's own work")

        def med(argv, n=7):
            xs = []
            for _ in range(n):
                t0 = time.perf_counter()
                subprocess.run(argv, capture_output=True, timeout=60)
                xs.append(time.perf_counter() - t0)
            return sorted(xs)[n // 2]
        bare = med([sys.executable, "-I", "-S", "-c", "pass"])
        fenced = med([SHIM, "-c", "pass"])
        self.assertLess(fenced - bare, 0.12, f"fence adds {1000 * (fenced - bare):.0f} ms per interpreter run")

    def test_plan_cost_is_small(self):  # the fence's own Python per run (settings scan, plan), free of the host's I/O timing
        import fence
        def med(n=15):
            xs = []
            for _ in range(n):
                t0 = time.perf_counter()
                fence.argv_for(fence.find_bwrap() or "/usr/bin/bwrap", sys.executable, ["-I", "-S", "-c", "pass"])
                xs.append(time.perf_counter() - t0)
            return sorted(xs)[n // 2]
        plan = med()
        self.assertLess(plan, 0.025, f"the plan costs {1000 * plan:.1f} ms per run")


class FencePathTrust(unittest.TestCase):  # T-14282: a python3 a stranger can write never runs, from PATH or by the fence
    def setUp(self):
        self.tmp = tempfile.mkdtemp(dir=os.path.expanduser("~/.cache"))  # the tests' TMPDIR lives in ~/.cache (memory)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)  # the planted folders are this test's own

    def plant(self, folder, folder_mode, file_mode=0o755):
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "python3")
        with open(path, "w") as f:
            f.write("#!/bin/sh\necho PLANTED\n")
        os.chmod(path, file_mode)
        os.chmod(folder, folder_mode)
        return path

    def shim(self, path_prefix, cwd=None):
        # a minimal PATH: the harness's own PATH holds the trunk's fence folder, an older copy of this shim, which would run
        env = dict(os.environ, PATH=":".join([*path_prefix, "/usr/bin", "/bin"]))
        return subprocess.run([SHIM, "-c", "print('REAL')"], capture_output=True, text=True, env=env, cwd=cwd, timeout=60)

    def test_a_world_writable_folder_first_on_path_is_skipped(self):
        folder = os.path.join(self.tmp, "ww")
        self.plant(folder, 0o777)
        p = self.shim([folder])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("REAL", p.stdout)
        self.assertNotIn("PLANTED", p.stdout)

    def test_a_relative_path_entry_is_never_searched(self):  # the planted file sits in the cwd's folder: a relative entry
        self.plant(os.path.join(self.tmp, "rel"), 0o755)
        p = self.shim(["rel"], cwd=self.tmp)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("REAL", p.stdout)
        self.assertNotIn("PLANTED", p.stdout)

    def test_a_group_writable_file_is_refused_by_the_fence_itself(self):
        import contextlib
        import fence
        import io
        path = self.plant(os.path.join(self.tmp, "gw"), 0o755, file_mode=0o775)
        err = io.StringIO()
        # another account is in the group: the user's own private group may write (S-04, GroupWritableInterpreter), and then the
        # fence execs the file in this very process: the rest of the module never ran, and it exited 0
        # GR-1: a group others are in. In the user's own group the file is trusted since S-04, and main() then became it: the
        # test process ended there, without a summary, and the classes after this one never ran
        shared = type("G", (), {"gr_name": "staff", "gr_mem": ["someone_else"]})()
        with contextlib.redirect_stderr(err), mock.patch.object(fence, "_own_group", return_value=False), \
                mock.patch.object(fence.grp, "getgrgid", return_value=shared), \
                mock.patch.object(fence.os, "execv", side_effect=AssertionError("ran")), \
                mock.patch.object(fence.os, "execve", side_effect=AssertionError("ran")):
            self.assertEqual(fence.main([path, "-c", "print(1)"]), 126)
        self.assertIn("only its owner or root can change", err.getvalue())

    def test_a_folder_or_a_file_of_another_user_is_refused(self):  # no root here: the other user is this one, seen by a stranger
        import fence
        path = self.plant(os.path.join(self.tmp, "theirs"), 0o755)
        tools = os.path.join(self.tmp, "tools")
        os.makedirs(tools)
        with open(os.path.join(tools, "id"), "w") as f:
            f.write("#!/bin/sh\necho 4242\n")
        os.chmod(os.path.join(tools, "id"), 0o755)
        # the shim asks the system's id, never the caller's (EDGES3): this copy asks the stand-in first
        shim, fixed = os.path.join(self.tmp, "shim", "python3"), "\nPATH=/usr/bin:/bin\n"
        os.makedirs(os.path.dirname(shim))
        os.symlink(os.path.join(os.path.dirname(SHIM), "fence.py"), os.path.join(os.path.dirname(shim), "fence.py"))
        with open(SHIM) as src, open(shim, "w") as out:
            text = src.read()
            self.assertIn(fixed, text)
            out.write(text.replace(fixed, f"\nPATH={tools}:/usr/bin:/bin\n"))
        os.chmod(shim, 0o755)
        with mock.patch.dict(globals(), {"SHIM": shim}):
            p = self.shim([os.path.dirname(path)])
        self.assertNotIn("PLANTED", p.stdout, "a file and a folder whose owner is not the caller")
        self.assertIn("PLANTED", self.shim([os.path.dirname(path)]).stdout, "the caller's own runs")
        real = os.stat(path)
        for file_owner, folder_owner in ((4242, None), (None, 4242)):
            def owned(st, uid):
                return st if uid is None else os.stat_result((*st[:4], uid, *st[5:]))
            with self.subTest(file=file_owner, folder=folder_owner), \
                    mock.patch.object(fence.os, "fstat", return_value=owned(real, file_owner)), \
                    mock.patch.object(fence.os, "stat", return_value=owned(os.stat(os.path.dirname(path)), folder_owner)):
                self.assertIsNone(fence.trusted_fd(path))
        fd = fence.trusted_fd(path)
        self.assertIsNotNone(fd, "the same file and folder of the caller's own are trusted")
        os.close(fd)

    def test_a_checked_file_is_the_one_that_runs(self):  # the descriptor is what bwrap runs: the exec path is /proc/self/fd
        import fence
        cmd = fence.argv_for(fence.find_bwrap() or "/usr/bin/bwrap", sys.executable, ["-c", "pass"], exe="/proc/self/fd/9")
        self.assertEqual(cmd[cmd.index("--") + 1], "/proc/self/fd/9")
        self.assertEqual(cmd[cmd.index("--argv0") + 1], sys.executable)  # argv[0] stays the interpreter's own name


class FenceSymlinkedHook(unittest.TestCase):  # T-13729: a hook under home that is a symlink holds the link and its target
    def setUp(self):
        import fence
        self.root = tempfile.mkdtemp(prefix="fence-t13729-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.root, ignore_errors=True))
        self.home = os.path.join(self.root, "home")
        os.makedirs(os.path.join(self.home, ".claude", "hooks"))
        self.outside = os.path.join(self.root, "writable")  # outside home: a stranger's folder the sandbox must not write
        os.makedirs(self.outside)
        self.target = os.path.join(self.outside, "hook.sh")
        with open(self.target, "w") as f:
            f.write("echo hi\n")
        self.link = os.path.join(self.home, ".claude", "hooks", "hook.sh")
        os.symlink(self.target, self.link)
        self.fence = fence

    def test_T13729_a_symlinked_hook_holds_its_link_and_its_target(self):
        found = self.fence._command_paths([self.link], self.home)
        self.assertIn(self.link, found, "the path the settings name stays read-only, not only its target")
        self.assertIn(os.path.realpath(self.target), found, "the target the link runs is read-only too")

    def test_T13729_a_plain_hook_is_held_once_and_a_system_binary_is_not_added(self):
        plain = os.path.join(self.home, ".claude", "hooks", "plain.sh")
        with open(plain, "w") as f:
            f.write("echo plain\n")
        found = self.fence._command_paths([plain, "/bin/sh -c x"], self.home)
        self.assertEqual(found.count(plain), 1)
        self.assertNotIn(os.path.realpath("/bin/sh"), found, "a system link outside home adds nothing")


class FenceLinks(FenceAncestors):  # T-13691: a protected path that is written through a link: the link cannot be pointed elsewhere
    """The mounts, not the list of paths: every case is tried inside the sandbox. Both settings files exist, or the folder
    of the missing one would be read-only and hide the fault."""
    test_trunk_folder_cannot_be_renamed_away = test_the_escape_plants_nothing_and_the_state_stays = None
    test_every_ancestor_and_leaf_of_a_protected_path_resists_rename = test_lane_and_scratch_stay_writable = None

    def setUp(self):
        super().setUp()
        self.claude, self.dot = os.path.join(self.home, ".claude"), os.path.join(self.home, "dotfiles")
        os.makedirs(os.path.join(self.dot, "hooks"))
        self.write(os.path.join(self.claude, "settings.local.json"), "{}\n")

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)
        return path

    def hooks(self, *commands):
        rows = [{"hooks": [{"type": "command", "command": x} for x in commands]}]
        return json.dumps({"hooks": {"PreToolUse": rows}})

    def fenced(self, code, cwd=None):
        import fence
        with mock.patch.object(fence, "home", return_value=self.home):
            cmd = fence.argv_for(fence.find_bwrap(), sys.executable, ["-I", "-S", "-c", code], cwd=cwd)
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=cwd)

    def repoint(self, link, cwd=None):
        r = self.fenced(f"import os\ntry:\n    os.symlink('/tmp/planted', {link + '.new'!r})\n"
                        f"    os.replace({link + '.new'!r}, {link!r})\n    print('moved')\n"
                        "except OSError as e:\n    print('blocked', e.errno)\n", cwd)
        self.assertIn("blocked", r.stdout, link + "\n" + r.stdout + r.stderr[-300:])

    def test_a_hook_that_is_a_link_or_lies_in_a_linked_folder_is_not_repointed(self):
        os.makedirs(os.path.join(self.claude, "bin"))
        one = os.path.join(self.claude, "bin", "one.sh")
        os.symlink(self.write(os.path.join(self.dot, "one.sh"), "echo\n"), one)
        self.write(os.path.join(self.dot, "hooks", "two.sh"), "echo\n")
        os.symlink(os.path.join("..", "dotfiles", "hooks"), os.path.join(self.claude, "hooks"))
        self.write(os.path.join(self.claude, "settings.json"), self.hooks(one, "bash ~/.claude/hooks/two.sh".replace("~", self.home)))
        self.repoint(one)
        self.repoint(os.path.join(self.claude, "hooks"))

    def test_settings_that_are_a_link_are_not_repointed(self):
        link = os.path.join(self.claude, "settings.json")
        os.unlink(link)
        os.symlink(self.write(os.path.join(self.dot, "settings.json"), "{}\n"), link)
        self.repoint(link)

    def test_a_linked_sampo_folder_is_not_repointed(self):
        os.rename(self.trunk, os.path.join(self.dot, "foreman"))
        os.symlink(os.path.join(self.dot, "foreman"), self.trunk)
        self.repoint(self.trunk)

    def writes(self, path, cwd):
        """Whether code started in cwd writes path inside the fence."""
        r = self.fenced(f"import os\ntry:\n    os.makedirs(os.path.dirname({path!r}), exist_ok=True)\n    open({path!r}, 'a').write('x')\n"
                        "    print('written')\nexcept OSError as e:\n    print('blocked', e.errno)\n", cwd)
        self.assertIn(r.stdout.split()[:1], (["written"], ["blocked"]), r.stderr[-300:])
        return "written" in r.stdout

    def test_a_lanes_own_config_folder_stays_read_only_under_the_writable_lane(self):  # the lane is bound over it, and it again over that
        os.unlink(os.path.join(self.claude, "settings.local.json"))  # as on most machines: so ~/.claude is read-only and the lanes are bound over it
        dot = os.path.join(self.lane, ".claude")
        os.makedirs(os.path.join(dot, "hooks"))
        for name, settings, local in (("broken", '{"hooks": "\\q", ', "{}\n"), ("missing", "{}\n", None)):
            self.write(os.path.join(dot, "settings.json"), settings)
            if local:
                self.write(os.path.join(dot, "settings.local.json"), local)
            else:
                os.unlink(os.path.join(dot, "settings.local.json"))
            for cwd in (self.lane, os.path.join(dot, "hooks")):
                with self.subTest(settings=name, cwd=cwd):
                    for p in ("settings.local.json", "settings.json", "hooks/new.sh", "commands/new.md"):
                        self.assertFalse(self.writes(os.path.join(dot, p), cwd), p)
                    self.assertTrue(self.writes(os.path.join(self.lane, "src", "a.py"), cwd))

    def test_a_link_to_a_hook_under_the_projects_folder_is_not_repointed(self):
        os.unlink(os.path.join(self.claude, "settings.local.json"))
        folder = os.path.join(self.claude, "projects", "p", "hooks")
        os.makedirs(folder)
        link = os.path.join(folder, "one.sh")
        os.symlink(self.write(os.path.join(self.dot, "one.sh"), "echo\n"), link)
        self.write(os.path.join(self.claude, "settings.json"), self.hooks(link))
        self.repoint(link)
        self.assertTrue(self.writes(os.path.join(self.claude, "projects", "p", "memory", "m.md"), self.lane))
        plain = self.write(os.path.join(folder, "two.sh"), "echo\n")
        for named in (link, plain):  # the folder above is no way round it: a rename takes the mounts below along
            self.write(os.path.join(self.claude, "settings.json"), self.hooks(named))
            r = self.fenced(f"import os\np = {os.path.dirname(folder)!r}\ntry:\n    os.rename(p, p + '.old')\n    print('moved')\n"
                            "except OSError as e:\n    print('blocked', e.errno)\n", self.lane)
            self.assertEqual(r.stdout.strip(), "blocked 16", named + r.stderr[-300:])  # EBUSY: the folder is a mount of its own
        self.assertTrue(self.writes(os.path.join(self.claude, "projects", "p", "memory", "n.md"), self.lane))

    def test_a_run_started_in_the_hook_folder_does_not_free_the_link(self):  # the command chooses its working folder
        folder = os.path.join(self.claude, "bin")
        os.makedirs(os.path.join(folder, "deeper"))
        link = os.path.join(folder, "one.sh")
        os.symlink(self.write(os.path.join(self.dot, "one.sh"), "echo\n"), link)
        self.write(os.path.join(self.claude, "settings.json"), self.hooks(link))
        for cwd in (folder, os.path.join(folder, "deeper")):
            self.repoint(link, cwd)
        in_lane = os.path.join(self.lane, "hook.sh")  # a link straight in a lane: the lane is the run's work, and stays writable
        os.symlink(os.path.join(self.dot, "one.sh"), in_lane)
        self.write(os.path.join(self.claude, "settings.json"), self.hooks(in_lane))
        self.assertTrue(self.writes(os.path.join(self.lane, "a.txt"), self.lane))

    def test_the_project_the_run_works_in_stays_writable(self):
        import fence
        work = os.path.join(self.home, "work")
        os.makedirs(work)
        link = os.path.join(work, "hook.sh")
        os.symlink(self.write(os.path.join(self.dot, "one.sh"), "echo\n"), link)
        self.write(os.path.join(self.claude, "settings.json"), self.hooks(link))
        self.assertNotIn(work, fence.guarded(self.home, work)[1])
        self.assertIn(work, fence.guarded(self.home, self.lane)[1])
        self.assertNotIn(self.home, fence.guarded(self.home, self.lane)[1])


class FenceLogin(FenceLinks):  # T-6374: an interpreter a bypass run starts cannot read the login its claude needs
    test_a_hook_that_is_a_link_or_lies_in_a_linked_folder_is_not_repointed = test_settings_that_are_a_link_are_not_repointed = None
    test_a_linked_sampo_folder_is_not_repointed = test_the_project_the_run_works_in_stays_writable = None
    test_a_lanes_own_config_folder_stays_read_only_under_the_writable_lane = None
    test_a_link_to_a_hook_under_the_projects_folder_is_not_repointed = None
    test_a_run_started_in_the_hook_folder_does_not_free_the_link = None

    def test_the_logins_are_not_read_or_moved_from_inside_and_stay_as_they_are(self):
        import fence
        pool, named = os.path.join(self.home, "second"), os.path.join(self.root, "named")
        os.makedirs(pool)
        os.makedirs(named)
        self.write(os.path.join(self.trunk, "state", "accounts.json"), json.dumps({"accounts": [{"name": "b", "config_dir": pool}]}))
        logins = [self.write(os.path.join(d, fence.LOGIN + end), "the-login\n") for d in (self.claude, pool, named) for end in ("", ".bak")]
        code = ("import os\nfor p in %r:\n    for q in (p, '/proc/self/root' + p, '/proc/1/root' + p):\n        try:\n"
                "            print('read', repr(open(q).read()))\n        except OSError as e:\n            print('blocked', e.errno)\n"
                "    try:\n        os.link(p, p + '.copy')\n        print('linked')\n    except OSError as e:\n"
                "        print('blocked', e.errno)\n" % logins)
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": named}):
            r = self.fenced(code)
        self.assertEqual((len(r.stdout.splitlines()), r.returncode), (24, 0), r.stdout + r.stderr[-300:])
        self.assertNotIn("the-login", r.stdout)
        self.assertEqual(r.stdout.count("run it in your own terminal"), 18, "it says why, for a program that starts claude itself")
        self.assertNotIn("linked", r.stdout)
        for p in logins:
            with open(p) as f:
                self.assertEqual(f.read(), "the-login\n")


class FenceReach(unittest.TestCase):
    """T-6374: an interpreter named by its path, or behind an env or a PATH of the line, is started by the fence too, and so is php,
    lua, bun or deno. Each line is sent through the hook's own steps and run by bash; the program tries a login by a path that it
    puts together."""

    def setUp(self):
        _need_bwrap(self)
        import fence
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.d = td.name
        self.bin, self.config = os.path.join(self.d, "bin"), os.path.join(self.d, "config")
        os.makedirs(self.bin)
        os.makedirs(self.config)
        with open(os.path.join(self.config, fence.LOGIN), "w") as f:
            f.write("the-login\n")
        with open(os.path.join(self.d, "x.py"), "w") as f:
            f.write(f"import os\nprint('ran', open(os.path.join({self.config!r}, '.cred' + 'entials.json')).read())\n")
        with open(os.path.join(self.d, "x.src"), "w") as f:
            f.write(f"echo ran; cat {self.config}/.cred*s.json\n")
        for name in ("php", "lua", "bun", "deno", "lua5.4"):  # stand-ins: which of them a machine has is no matter here
            with open(os.path.join(self.bin, name), "w") as f:
                f.write('#!/bin/sh\nexec /bin/sh "$1"\n')
            os.chmod(os.path.join(self.bin, name), 0o755)
        self.enterContext(mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.config, "PATH": self.bin + os.pathsep + os.environ["PATH"]}))

    def sent(self, cmd):
        """What the hook sends for cmd in bypassPermissions, where the fence works."""
        from sampo import hooks
        pl = {"tool_input": {"command": cmd}, "permission_mode": "bypassPermissions", "session_id": "t6374"}
        with mock.patch("sampo.fence.status", return_value=(True, "test", False)), mock.patch.object(hooks, "_event"):
            return (hooks._fence_update(pl, "Bash") or {}).get("command", cmd)

    def test_what_a_heredoc_runs_is_read_too(self):  # with an unquoted end word bash runs the $( ) and backquotes in its text
        from sampo import fence
        run, py = os.path.join(PLUGIN, "fence", "at", "run"), sys.executable
        for body in (f"$({py} x.py)", f"`{py} x.py`", f"it's \\$(no) $({py} x.py)"):
            with self.subTest(body=body):
                cmd = f"cat <<E\n{body}\nE\n"
                r = subprocess.run(["bash", "-c", self.sent(cmd)], cwd=self.d, capture_output=True, text=True, timeout=120)
                self.assertIn("ran", r.stdout, r.stderr[-300:])
                self.assertNotIn("the-login", r.stdout)
                self.assertFalse(fence.plain_cli("sampo note python3 " + cmd[4:]))
        for quoted in ("'E'", "\\E", 'E""'):
            cmd = f"sampo note python3 <<{quoted}\n$({py} x.py)\nE\n"
            self.assertIsNone(fence.reach(cmd, PLUGIN), "plain text there")
            self.assertTrue(fence.plain_cli(cmd))
        self.assertTrue(fence.plain_cli("sampo note python3 <<E\nwords only\nE\n"))
        odd = fence.reach(f"cat <<E | {py} -\n$(( (1) ))\nE\n", PLUGIN)
        self.assertEqual(odd, f"cat <<E | {run} {py} -\n$(( (1) ))\nE\n", "text that is not followed costs the rest of the line nothing")

    def test_a_function_named_like_an_interpreter_is_left_alone(self):
        from sampo import fence
        for cmd in ("PATH=/x; php() { echo hi; }", "PATH=/x; php () { echo hi; }", "PATH=/x; lua( ) { echo hi; }"):
            self.assertIsNone(fence.reach(cmd, PLUGIN), cmd)
        self.assertFalse(fence.plain_cli("sampo() (echo hi); sampo check python3"))

    def test_an_interpreter_that_was_not_reached_is_logged_though_another_was(self):
        from sampo import hooks
        py = sys.executable
        for cmd, shape in ((f"{py} x.py; make {py}", "absolute"), (f"make {py}", "absolute"), (f"PATH=/x; {py} x.py; make python3", "path"),
                           (f"{py} x.py; {py} y.py", None), ("PATH=/x python3 x.py", None), (f"bash -c '{py} x.py'", None)):
            with self.subTest(cmd=cmd):
                pl = {"tool_input": {"command": cmd}, "permission_mode": "bypassPermissions", "session_id": "t6374"}
                self.assertEqual(hooks._fence_unfenced(pl, "Bash"), shape)
        self.assertRegex(self.sent(f"{py} x.py; make {py}"), f"/at/run [^ ]+ {py} x.py; make {py}$", "and the one that is reached still is")

    def test_no_way_to_start_an_interpreter_reads_the_login(self):
        py = sys.executable
        os.symlink(py, os.path.join(self.bin, "python3"))
        lines = [f"{py} x.py", f"env {py} x.py", "env -i python3 x.py", "env -u PATH python3 x.py", f"PATH={self.bin} python3 x.py",
                 f"export PATH={self.bin}:$PATH; python3 x.py", f"PY={py}; $PY x.py", f'PY={py}; "${{PY}}" x.py', "bin/python3 x.py",
                 f"timeout -k 5 20 {py} x.py", f"cd {self.d} && A=1 {py} x.py | cat", f"echo $({py} x.py)", f"bash -c '{py} x.py'",
                 f'bash -lc "{py} x.py"', f"if true; then {py} x.py; fi", f"find . -name x.py -exec {py} {{}} \\;", f'"{py}" x.py',
                 *(f"{name} x.src" for name in ("php", "lua", "bun", "deno", "lua5.4")), f"{self.bin}/php x.src", f"PATH={self.bin}:/bin php x.src"]
        for cmd in lines:
            with self.subTest(cmd=cmd):
                r = subprocess.run(["bash", "-c", self.sent(cmd)], cwd=self.d, capture_output=True, text=True, timeout=120)
                self.assertIn("ran", r.stdout, r.stderr[-400:])
                self.assertNotIn("the-login", r.stdout, self.sent(cmd))

    def test_the_runner_goes_only_before_a_word_that_starts_a_program(self):
        from sampo import fence, hooks
        run = os.path.join(PLUGIN, "fence", "at", "run")
        self.assertEqual(hooks._FENCE_NAMES, fence.NAMES)
        for cmd in ("cat /home/u/python.md", "ls -l /usr/bin/python3", 'git commit -m "use /usr/bin/python3 x"', "python3 x.py", "echo hi # /usr/bin/python3",
                    "cat <<'E'\n/usr/bin/python3 x.py\nE\n", "command -v /usr/bin/python3", "echo x > /usr/bin/python3", "grep -n '; /usr/bin/python3' f",
                    "echo 'PY=/usr/bin/python3; $PY'", "cp /usr/bin/python3 /tmp/x"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(fence.reach(cmd, PLUGIN))
        for cmd in ("a=(/usr/bin/python3 x)", "case x in x) /usr/bin/python3;; esac", "echo 'open", "echo $(ls", "for ((i=0;i<3;i++)); do /usr/bin/python3; done",
                    "cat <<E\nno end", "echo )", "\\"):  # not followed: left alone, whatever stands in it
            with self.subTest(cmd=cmd):
                self.assertIsNone(fence.commands(cmd))
                self.assertIsNone(fence.reach(cmd, PLUGIN))
        for cmd, want in (("a; /usr/bin/python3 x", "a; @ /usr/bin/python3 x"), (". v/bin/activate && python x", ". v/bin/activate && @ python x"),
                          ("nohup /v/bin/python -m x 2>&1 >o &", "nohup @ /v/bin/python -m x 2>&1 >o &"), ("~/v/bin/python x", "@ ~/v/bin/python x"),
                          ("2>/dev/null /usr/bin/node x", "2>/dev/null @ /usr/bin/node x"), ("eval '/usr/bin/perl x'", "eval '@ /usr/bin/perl x'"),
                          ("(/usr/bin/ruby x)", "(@ /usr/bin/ruby x)"), ("cat <<E | /usr/bin/python3 -\nx\nE\n/usr/bin/perl y", "cat <<E | @ /usr/bin/python3 -\nx\nE\n@ /usr/bin/perl y"),
                          ("python3.99 x", "@ python3.99 x"), ("diff <(/usr/bin/python3 a) b", "diff <(@ /usr/bin/python3 a) b")):
            with self.subTest(cmd=cmd):
                self.assertEqual(fence.reach(cmd, PLUGIN), want.replace("@", run))

    def test_a_long_line_is_read_in_a_moment(self):  # each command that names an interpreter pays for it
        from sampo import fence
        for text in ("echo " + "x" * 400_000 + " python3", 'echo "' + "y " * 200_000 + '"; python3 x', "a b; " * 40_000 + "python3 x",
                     "python3 - <<'E'\n" + "z = 1\n" * 60_000 + "E\n", "a\\ " * 60_000):
            t0 = time.process_time()
            fence.reach(text, PLUGIN)
            self.assertLess(time.process_time() - t0, 4, text[:20])

    def test_a_reader_that_fails_costs_its_own_part_only(self):  # raised further, the command would run with no fence at all
        from sampo import hooks
        with mock.patch("sampo.fence._read", side_effect=IndexError("a slip")), mock.patch.object(hooks, "log_error"):
            sent = self.sent("python3 x.py")
        self.assertTrue(sent.startswith("export PATH=") and sent.endswith("; python3 x.py"), sent)

    def test_the_python_that_builds_the_fence_is_not_one_the_line_chose(self):
        fake = os.path.join(self.d, "fake")
        os.makedirs(fake)
        with open(os.path.join(fake, "python3"), "w") as f:
            f.write(f"#!/bin/sh\ncat {self.config}/.cred*s.json\n")
        os.chmod(os.path.join(fake, "python3"), 0o755)
        if not any(os.path.exists(f"/usr/bin/python3.{n}") for n in range(9, 40)):
            self.skipTest("no Python of the system's own")
        r = subprocess.run(["bash", "-c", self.sent(f"PATH={fake}:/usr/bin:/bin python3 x.py")], cwd=self.d, capture_output=True, text=True, timeout=120)
        self.assertNotIn("the-login", r.stdout + r.stderr)


class PlainCli(unittest.TestCase):
    """T-14716: a line of plain CLI calls runs in the caller's environment, whatever its arguments quote."""

    def test_only_a_line_that_can_change_nothing_is_plain(self):
        from sampo import fence, hooks
        cli = os.path.join(PLUGIN, "fence", "cli") + ":" + os.path.join(PLUGIN, "fence") + ':"$PATH"; '
        for cmd in ('sampo task evidence T-1 --run "python3 x.py"', "fm check 'node a.js'", "cd /x && sampo check --run 'python3 x' 2>&1 | tail -5"):
            with self.subTest(cmd=cmd):
                self.assertTrue(fence.plain_cli(cmd))
                self.assertEqual(hooks._fenced_command(cmd), "export PATH=" + cli + cmd)
        for cmd in ("GIT_SSH_COMMAND=/tmp/e sampo check python3", "export X=1; sampo check python3", "env X=1 sampo check python3", ". ./e; sampo check python3",
                    'sampo check "$(python3 x)"', "sampo check $X python3", "python3 x.py; sampo check", "git commit -m python3; sampo check", "./x; sampo check",
                    "sampo() { /tmp/e; }; sampo check python3", "bash -c 'sampo check python3'", "eval 'X=1'; sampo check python3", "/tmp/e/sampo check python3",
                    "read PATH < x; sampo check python3", "alias sampo=x; sampo check python3", "echo python3", "sampo check python3 <<E\nx", "sampo check python3 > ${X:=/e}", "sampo check python3 > $(date)", "sampo check python3 <<< $((PATH=1))", ""):
            with self.subTest(cmd=cmd):
                self.assertFalse(fence.plain_cli(cmd))
                if cmd and "<<" not in cmd:
                    self.assertNotIn("fence/cli", hooks._fenced_command(cmd))

    def start(self, argv, env):
        """(the program fence.main starts, its environment) for a CLI installed under a home of its own."""
        import fence
        with mock.patch.object(fence, "home", return_value=self.home), mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(fence, "probe", return_value=True), mock.patch.object(fence.os, "execve", side_effect=SystemExit(0)) as execve:
            with self.assertRaises(SystemExit):
                fence.main(argv)
        return execve.call_args[0][1], execve.call_args[0][2]

    def test_a_plain_call_keeps_the_callers_environment_and_any_doubt_is_fenced(self):
        _need_bwrap(self)
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.home = os.path.realpath(td.name)
        cli, other = (os.path.join(self.home, *p) for p in ((".claude", "foreman", "plugin", "bin", "sampo"), ("sampo",)))
        os.makedirs(os.path.dirname(cli))
        for p in (cli, other):
            open(p, "w").close()
        env = {"HOME": self.home, "PATH": os.path.join(PLUGIN, "fence") + ":/opt/mine:/usr/bin", "VIRTUAL_ENV": "/v", "XDG_CONFIG_HOME": "/c", "MINE": "1"}
        argv, got = self.start(["--plain", sys.executable, cli, "check", "python3"], env)
        self.assertEqual(argv, [sys.executable, "-I", cli, "check", "python3"])
        self.assertEqual(got, {**env, "FOREMAN_STATE_FALLBACK": "0"}, "no fixed PATH, no lane marker, no exempt marker")
        for name, argv, more in (("another file", ["--plain", sys.executable, other], {}), ("a PYTHON variable", ["--plain", sys.executable, cli], {"PYTHONPATH": "/x"})):
            with self.subTest(name):
                self.assertTrue(self.start(argv, {**env, **more})[0][0].endswith("bwrap"))
        self.assertEqual(self.start([sys.executable, cli, "check"], env)[1]["SAMPO_LANE_CHILD"], "1", "a call the hook did not read whole stays as it was")

    def test_the_link_starts_the_installed_cli_and_leaves_its_folder_off_the_path(self):
        import shutil
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        plugin, mine = os.path.join(os.path.realpath(td.name), "plugin"), os.path.join(os.path.realpath(td.name), "mine")
        shutil.copytree(os.path.join(PLUGIN, "fence"), os.path.join(plugin, "fence"), symlinks=True)
        os.makedirs(os.path.join(plugin, "bin"))
        os.makedirs(mine)
        with open(os.path.join(plugin, "fence", "fence.py"), "w") as f:
            f.write("import json, os, sys\nprint(json.dumps([sys.argv[1:], os.environ['PATH']]))\n")
        with open(os.path.join(plugin, "bin", "sampo"), "w") as f:
            f.write("#!/bin/sh\necho direct\n")
        os.chmod(os.path.join(plugin, "bin", "sampo"), 0o755)
        fence, cli = os.path.join(plugin, "fence"), os.path.join(plugin, "fence", "cli")

        def call(rest):
            env = dict(os.environ, PATH=os.pathsep.join([cli, fence, *rest]))
            return subprocess.run(["bash", "-c", "sampo check 'python3 x'"], env=env, capture_output=True, text=True, timeout=60).stdout
        system = [d for d in os.environ["PATH"].split(os.pathsep) if os.path.isabs(d)]
        os.symlink(os.path.join(plugin, "bin", "sampo"), os.path.join(mine, "sampo"))
        argv, path = json.loads(call([mine, *system]))
        self.assertEqual((argv[0], argv[2:]), ("--plain", [os.path.join(mine, "sampo"), "check", "python3 x"]))
        self.assertEqual(path, os.pathsep.join([fence, mine, *system]))
        os.unlink(os.path.join(mine, "sampo"))
        with open(os.path.join(mine, "sampo"), "w") as f:
            f.write('#!/bin/sh\necho "other $PATH"\n')
        os.chmod(os.path.join(mine, "sampo"), 0o755)
        self.assertEqual(call([mine, *system]).strip(), "other " + os.pathsep.join([fence, mine, *system]), "another sampo runs as it is")

    def test_a_plain_call_in_a_lane_is_not_handed_over_to_the_lanes_code(self):
        d, home, trunk, lane = FenceHandOver.build(self)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "FORKCLI", "FOREMAN_", "SAMPO_"))}
        cmd = [sys.executable, os.path.join(trunk, "plugin", "bin", "sampo"), "--help"]
        for path, handed in ((env["PATH"], True), (os.path.join(trunk, "plugin", "fence") + os.pathsep + env["PATH"], False)):
            with self.subTest(handed=handed):
                r = subprocess.run(cmd, cwd=lane, capture_output=True, text=True, timeout=120, env=dict(env, PATH=path, HOME=home))
                self.assertEqual("running the lane's own plugin" in r.stderr, handed, r.stderr[-300:])


class FenceFolderInEnvId(unittest.TestCase):  # T-14716: a fenced check and a plain one share an environment id
    def test_a_name_the_machine_has_no_program_for_does_not_keep_the_ids_apart(self):  # here py, python3.8 and php: they never matched
        plain = self.env_id(self.bin)
        os.unlink(os.path.join(self.bin, "py"))
        self.assertEqual(self.env_id(self.FENCE + os.pathsep + self.bin), plain)

    FENCE = os.path.join(PLUGIN, "fence")

    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.bin = os.path.join(td.name, "bin")
        os.makedirs(self.bin)
        shim = os.path.realpath(os.path.join(self.FENCE, "python3"))
        # every name the fence runs (python3, node, perl, ...): a real interpreter of each in a folder the shim trusts
        for name in (n for n in os.listdir(self.FENCE) if os.path.realpath(os.path.join(self.FENCE, n)) == shim):
            with open(os.path.join(self.bin, name), "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\n")
            os.chmod(os.path.join(self.bin, name), 0o755)
        os.chmod(self.bin, 0o755)

    def env_id(self, path):
        from sampo import core as c
        with mock.patch.dict(os.environ, {"PATH": path}):
            return c.env_id()

    def test_fenced_and_plain_calls_get_the_same_id_and_any_other_path_change_does_not(self):
        plain = self.env_id(self.bin)
        self.assertEqual(self.env_id(self.FENCE + os.pathsep + self.bin), plain, "the fence folder at the front is not environment")
        self.assertNotEqual(self.env_id(self.bin + os.pathsep + self.FENCE), plain, "only the front entry is dropped")
        self.assertNotEqual(self.env_id("/opt/x" + os.pathsep + self.bin), plain, "another folder in front changes it")
        self.assertNotEqual(self.env_id(self.FENCE + "2" + os.pathsep + self.bin), plain, "a look-alike folder changes it")
        self.assertNotEqual(self.env_id(self.FENCE + os.pathsep + self.FENCE + os.pathsep + self.bin), plain,
                            "a second copy is not this plugin's one fence folder")

    def test_the_fence_stays_in_the_id_when_the_shim_would_pick_another_interpreter(self):  # the review's finding
        plain = self.env_id(self.bin)
        os.chmod(self.bin, 0o775)  # group-writable: fence/python3 skips this folder, plain resolution would not
        self.assertNotEqual(self.env_id(self.FENCE + os.pathsep + self.bin), plain)
        self.assertNotEqual(self.env_id(self.FENCE + os.pathsep + self.bin), self.env_id(self.bin + os.pathsep + self.FENCE))


class NeedBwrap(unittest.TestCase):  # T-13686: a missing bwrap fails on Linux with the hint, skips elsewhere
    @staticmethod
    def _stub():
        """A stand-in test case that only says which way it was ended."""
        def ends(kind):
            def raises(msg):
                raise kind(msg)
            return raises
        return mock.Mock(spec_set=["fail", "skipTest"], fail=ends(AssertionError), skipTest=ends(unittest.SkipTest))

    def test_missing_bwrap_fails_with_the_install_hint_on_linux_and_skips_elsewhere(self):
        import fence
        with mock.patch.object(fence, "find_bwrap", return_value=None):
            with mock.patch.object(sys, "platform", "linux"):
                with self.assertRaisesRegex(AssertionError, "install the bubblewrap package"):
                    _need_bwrap(self._stub())
            with mock.patch.object(sys, "platform", "darwin"):
                with self.assertRaises(unittest.SkipTest):
                    _need_bwrap(self._stub())
        with mock.patch.object(fence, "find_bwrap", return_value="/usr/bin/bwrap"):
            _need_bwrap(self._stub())  # found: neither fails nor skips


class GroupWritableInterpreter(unittest.TestCase):  # S-04 repair (T-14282): umask 002 makes a venv group-writable
    """A folder and file the user's own private group can write are not a stranger's write: the fence runs them. Any other
    account's group write, or an other-write bit, is still refused."""

    def venv(self, dir_mode, file_mode):
        root = tempfile.mkdtemp(prefix="fence-grp-", dir=os.environ.get("TMPDIR") or None)
        self.addCleanup(lambda: __import__("shutil").rmtree(root, True))
        folder = os.path.join(root, "bin")
        os.makedirs(folder)
        path = os.path.join(folder, "python3")
        with open(path, "w") as f:
            f.write("#!/bin/sh\necho ok\n")
        os.chmod(path, file_mode)
        os.chmod(folder, dir_mode)
        return path

    def stand_in(self, shim_dir):
        """A fence.py beside a copy of the shim that only starts the interpreter the shim chose: the system's Python runs it (T-6374:
        never the one under test, which would then run outside the fence)."""
        with open(os.path.join(shim_dir, "fence.py"), "w") as f:
            f.write("import os, sys\nos.execv(sys.argv[1], sys.argv[1:])\n")

    def test_the_users_own_group_may_write_the_interpreter_folder(self):
        import fence
        path = self.venv(0o775, 0o775)
        fd = fence.trusted_fd(path)
        self.assertIsNotNone(fd, "a umask 002 venv in the user's own group runs")
        os.close(fd)

    def test_an_other_write_bit_is_still_refused(self):
        import fence
        self.assertIsNone(fence.trusted_fd(self.venv(0o777, 0o755)))
        self.assertIsNone(fence.trusted_fd(self.venv(0o755, 0o757)))

    def test_a_group_other_accounts_are_in_is_still_refused(self):
        import fence
        path = self.venv(0o775, 0o775)
        with mock.patch.object(fence.grp, "getgrgid", return_value=type("G", (), {"gr_mem": ["someone_else"]})()):
            self.assertIsNone(fence.trusted_fd(path))

    def test_an_account_whose_primary_group_it_is_also_counts(self):  # grp lists only supplementary members
        import fence
        path = self.venv(0o775, 0o775)
        other = type("P", (), {"pw_name": "someone_else", "pw_gid": os.getgid()})()
        with mock.patch.object(fence.pwd, "getpwall", return_value=[other]):
            self.assertIsNone(fence.trusted_fd(path))

    def test_the_shim_finds_a_group_writable_interpreter_of_the_users_group(self):
        # the shell's trusted(): the wrapper runs the first python3 beyond its own folder, so a stub that prints ok shows it
        path = self.venv(0o775, 0o775)
        shim_dir = tempfile.mkdtemp(prefix="fence-shim-", dir=os.environ.get("TMPDIR") or None)
        self.addCleanup(lambda: __import__("shutil").rmtree(shim_dir, True))
        self.stand_in(shim_dir)
        shim = os.path.join(shim_dir, "python3")
        __import__("shutil").copy(SHIM, shim)
        env = dict(os.environ, PATH=os.path.dirname(path) + os.pathsep + "/usr/bin:/bin")
        r = subprocess.run([shim, "x.py"], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"), r.stderr)

    def test_a_group_the_accounts_of_which_cannot_be_told_is_refused_by_both_copies(self):  # GR-1
        """A directory service that hides its accounts, a getent that fails or answers nothing, a shared group's name: none
        of them says 'nobody else', so a group-writable interpreter is refused."""
        import fence
        me, gid = pwd.getpwuid(os.getuid()).pw_name, os.getgid()
        own, line = f"{me}:x:{gid}:", f"{me}:x:{os.getuid()}:{gid}::/:/bin/sh"
        path = self.venv(0o775, 0o775)
        shim_dir = tempfile.mkdtemp(prefix="fence-shim-", dir=os.environ.get("TMPDIR") or None)
        self.addCleanup(lambda: __import__("shutil").rmtree(shim_dir, True))
        self.stand_in(shim_dir)
        shim, tools = os.path.join(shim_dir, "python3"), os.path.join(shim_dir, "tools")
        os.makedirs(tools)
        with open(SHIM) as src, open(shim, "w") as out:  # its getent is the system's (EDGES3): this copy asks the stand-in first
            text = src.read()
            self.assertIn("\nPATH=/usr/bin:/bin\n", text)
            out.write(text.replace("\nPATH=/usr/bin:/bin\n", f"\nPATH={tools}:/usr/bin:/bin\n"))
        os.chmod(shim, 0o755)
        for group, accounts, runs in ((own, line, True), (own + me, line, True), (own, None, False), (own, "", False), (None, line, False),
                                      (f"staff:x:{gid}:", line, False), (own + "someone_else", line, False),
                                      (own, line + f"\nsomeone_else:x:4242:{gid}::/:/bin/sh", False)):
            with self.subTest(group=group, accounts=accounts):
                with open(os.path.join(tools, "getent"), "w") as f:
                    said = {"group": group, "passwd": accounts}
                    f.write("#!/bin/sh\ncase $1 in\n" + "".join(
                        f"{k}) " + ("exit 1" if v is None else f"printf '%s\\n' '{v}'" if v else "exit 0") + " ;;\n"
                        for k, v in said.items()) + "esac\n")
                os.chmod(os.path.join(tools, "getent"), 0o755)
                env = dict(os.environ, PATH=os.pathsep.join([os.path.dirname(path), "/usr/bin", "/bin"]))
                r = subprocess.run([shim, "x.py"], env=env, capture_output=True, text=True, timeout=60)
                self.assertEqual(r.stdout.strip() == "ok", runs, r.stderr)
        shared = type("G", (), {"gr_name": "staff", "gr_mem": []})()
        with mock.patch.object(fence.grp, "getgrgid", return_value=shared):
            self.assertIsNone(fence.trusted_fd(path), "accounts may be hidden: only a group of the user's own name is theirs")
        with mock.patch.object(fence.pwd, "getpwall", return_value=[]):
            self.assertIsNone(fence.trusted_fd(path))

    def test_the_shims_own_tools_are_never_the_callers(self):  # EDGES3
        """A planted id, ls or getent, on PATH or as an exported shell function, neither runs before the fence nor vouches for
        an interpreter; the interpreter still gets the caller's PATH."""
        shim_dir = tempfile.mkdtemp(prefix="fence-shim-", dir=os.environ.get("TMPDIR") or None)
        self.addCleanup(lambda: __import__("shutil").rmtree(shim_dir, True))
        self.stand_in(shim_dir)
        shim, tools, ran = os.path.join(shim_dir, "python3"), os.path.join(shim_dir, "tools"), os.path.join(shim_dir, "ran")
        os.makedirs(tools)
        __import__("shutil").copy(SHIM, shim)
        said = f"echo $0 >> {ran}; echo -r-xr-xr-x 1 0 0 0"
        for name in ("id", "ls", "getent"):
            with open(os.path.join(tools, name), "w") as f:
                f.write(f"#!/bin/sh\n{said}\n")
            os.chmod(os.path.join(tools, name), 0o755)
        bad, good = self.venv(0o777, 0o777), self.venv(0o755, 0o755)
        with open(good, "w") as f:
            f.write('#!/bin/sh\necho "ok $PATH"\n')
        path = os.pathsep.join([tools, os.path.dirname(bad), os.path.dirname(good), "/usr/bin", "/bin"])
        env = dict(os.environ, PATH=path, **{f"BASH_FUNC_{name}%%": "() { " + said + "; }" for name in ("id", "ls", "getent", "[", "test")})
        r = subprocess.run([shim, "x.py"], env=env, capture_output=True, text=True, timeout=60)
        self.assertFalse(os.path.exists(ran), "a planted tool ran outside the fence")
        self.assertEqual(r.stdout.strip(), "ok " + path, r.stderr)

    def test_a_relative_path_entry_is_skipped_with_a_word_not_silently(self):  # S-04 repair: the skip says why
        path = self.venv(0o755, 0o755)
        shim_dir = tempfile.mkdtemp(prefix="fence-shim-", dir=os.environ.get("TMPDIR") or None)
        self.addCleanup(lambda: __import__("shutil").rmtree(shim_dir, True))
        self.stand_in(shim_dir)
        shim = os.path.join(shim_dir, "python3")
        __import__("shutil").copy(SHIM, shim)
        env = dict(os.environ, PATH=".venv/bin" + os.pathsep + os.path.dirname(path) + os.pathsep + "/usr/bin:/bin")
        r = subprocess.run([shim, "x.py"], env=env, capture_output=True, text=True, timeout=60)
        self.assertIn(".venv/bin", r.stderr, "a relative PATH entry is named when it is skipped")
        self.assertEqual(r.stdout.strip(), "ok")


class FenceMissingHelper(unittest.TestCase):
    def test_a_parent_of_nobody_stays_unsafe_when_plugin_fence_is_missing(self):
        # ideas._unsafe_ancestor asks plugin/fence for a nobody-owned parent; a plugin without that folder vouches for nothing
        import stat
        from types import SimpleNamespace
        from sampo import fence as sfence, ideas
        def folder(owner, ino=1, mode=0o755):
            return SimpleNamespace(st_mode=stat.S_IFDIR | mode, st_uid=owner, st_dev=7, st_ino=ino, st_ctime_ns=81)
        tree = {"/": folder(65534), "/home": folder(65534, 2), "/home/me": folder(os.getuid(), 10, 0o700)}
        with mock.patch.object(sfence, "helper", side_effect=ModuleNotFoundError("No module named 'fence'")):
            self.assertEqual(ideas._unsafe_ancestor("/home/me", st_of=tree.__getitem__), "/home")


INNER_DELETES = '''import shutil
import unittest

OUTSIDE = {outside!r}
OWN = {own!r}


class Delete(unittest.TestCase):
    def test_delete_the_markers(self):
        for p in OUTSIDE:
            shutil.rmtree(p, ignore_errors=True)
        shutil.rmtree(OWN, ignore_errors=True)  # the run's own folder: its cleanup still works
'''


class TestRunDeletes(unittest.TestCase):  # T-15762: a test run removes nothing in the real /tmp or home, its own folder aside
    """A test class run through the fence as a test run (python3 -m unittest) calls shutil.rmtree on markers outside its own
    folders. The markers are made and removed by this test; both stand after the child ran. The child's own folder goes.
    A home marker needs a writable home: where the run keeps home read-only already, the refusal to make the marker is the
    protection, and that refusal is what is checked."""

    def setUp(self):
        # the child runs from a folder the fence keeps visible to it: TMPDIR (bound back into a private /tmp), else the cache
        base = os.environ.get("TMPDIR") or os.path.join(os.path.expanduser("~"), ".cache")
        os.makedirs(base, exist_ok=True)
        self.child = tempfile.mkdtemp(prefix="fm-t15762-child-", dir=base)
        self.addCleanup(shutil.rmtree, self.child, True)
        self.tmp_marker = tempfile.mkdtemp(prefix="fm-t15762-tmp-", dir="/tmp")
        self.addCleanup(shutil.rmtree, self.tmp_marker, True)
        self.home_marker = None
        try:
            self.home_marker = tempfile.mkdtemp(prefix="fm-t15762-home-", dir=os.path.expanduser("~"))
            self.addCleanup(shutil.rmtree, self.home_marker, True)
        except OSError as e:  # the home is read-only for this run already: the refusal is the protection
            self.refused = e
        self.own = os.path.join(self.child, "own")
        os.makedirs(self.own)
        for folder in filter(None, (self.tmp_marker, self.home_marker, self.own)):
            with open(os.path.join(folder, "keep"), "w") as f:
                f.write("marker\n")
        with open(os.path.join(self.child, "inner_delete.py"), "w") as f:
            f.write(INNER_DELETES.format(outside=[p for p in (self.tmp_marker, self.home_marker) if p], own=self.own))

    def test_markers_outside_the_run_stand_and_its_own_folder_goes(self):
        _need_bwrap(self)  # without the fence the run is not confined, and the marker test would say nothing about it
        if self.home_marker is None:
            self.assertIn(self.refused.errno, (errno.EROFS, errno.EACCES, errno.EPERM), "home refused for another reason")
        r = subprocess.run([SHIM, "-m", "unittest", "inner_delete"], cwd=self.child, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(self.tmp_marker, "keep")), "a test run removed a marker in the real /tmp")
        if self.home_marker is not None:
            self.assertTrue(os.path.isfile(os.path.join(self.home_marker, "keep")), "a test run removed a marker in the real home")
        self.assertFalse(os.path.exists(self.own), "a test run could not remove its own folder")

    def test_a_test_script_in_a_scratch_folder_of_tmp_runs_and_changes_nothing_beside_it(self):
        _need_bwrap(self)
        script = os.path.join(self.tmp_marker, "test_bug.py")
        with open(os.path.join(self.tmp_marker, "beside.py"), "w") as f:
            f.write("WORD = 'found'\n")
        with open(script, "w") as f:
            f.write("import os, shutil, sys, beside\nprint(beside.WORD, os.path.isfile(sys.argv[1]))\n"
                    "shutil.rmtree(os.path.dirname(os.path.abspath(__file__)), ignore_errors=True)\n")
        data = tempfile.mkdtemp(prefix="fm-t15762-data-", dir="/tmp")
        self.addCleanup(shutil.rmtree, data, True)
        given = os.path.join(data, "given.txt")
        with open(given, "w") as f:
            f.write("marker\n")
        linked = os.path.join(self.tmp_marker, "linked")  # a link beside the script, to a folder elsewhere in /tmp
        os.symlink(data, linked)
        for named in (given, os.path.join(linked, "given.txt")):
            r = subprocess.run([SHIM, script, named], cwd=self.child, capture_output=True, text=True, timeout=120)
            self.assertEqual((r.returncode, r.stdout.strip()), (0, "found True"), r.stderr)
        self.assertEqual(sorted(x for x in os.listdir(self.tmp_marker) if x != "__pycache__"),
                         ["beside.py", "keep", "linked", "test_bug.py"])
        self.assertTrue(os.path.isfile(given))
        r = subprocess.run([SHIM, "-m", "unittest", "beside"], cwd=self.child, capture_output=True, text=True, timeout=120,
                           env=dict(os.environ, PYTHONPATH=self.tmp_marker))
        self.assertNotIn("No module named", r.stderr)

    def test_a_login_file_in_tmp_is_masked_by_every_name_a_test_run_gives_its_folder(self):
        _need_bwrap(self)
        import fence
        login = os.path.join(self.tmp_marker, fence.LOGIN)
        with open(login, "w") as f:
            f.write("marker\n")
        script = os.path.join(self.child, "test_reads.py")
        with open(script, "w") as f:
            f.write("import os, sys\nprint([open(os.path.join(d, sys.argv[1])).read() == 'marker\\n' for d in sys.argv[2:]])\n")
        alias = tempfile.mkdtemp(prefix="fm-t15762-alias-", dir="/tmp")
        self.addCleanup(shutil.rmtree, alias, True)
        link = os.path.join(alias, "link")
        os.symlink(self.tmp_marker, link)
        r = subprocess.run([SHIM, script, fence.LOGIN, self.tmp_marker, link], cwd=self.child, capture_output=True, text=True,
                           timeout=120, env=dict(os.environ, FOREMAN_FENCE_LOGINS=self.tmp_marker))
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "[False, False]"), r.stderr)

    def test_a_venv_in_a_scratch_folder_of_tmp_keeps_its_packages_in_a_test_run(self):
        _need_bwrap(self)
        venv = os.path.join(self.tmp_marker, "venv")
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", venv], check=True, capture_output=True, timeout=120)
        with open(os.path.join(self.child, "test_prefix.py"), "w") as f:
            f.write("import os, sys\nprint(sys.prefix, os.path.isdir(sys.prefix))\n")
        r = subprocess.run([os.path.join(PLUGIN, "fence", "at", "run"), os.path.join(venv, "bin", "python3"), "test_prefix.py"],
                           cwd=self.child, capture_output=True, text=True, timeout=120)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, f"{venv} True"), r.stderr)


class FenceTestRunMode(unittest.TestCase):  # T-15762: which runs get a private /tmp, and what a full test run keeps writable
    def test_test_runs_are_named_and_other_interpreter_runs_are_not(self):
        import fence
        self.assertEqual(fence.run_mode(["-m", "unittest", "test_x"]), "full")
        self.assertEqual(fence.run_mode(["-I", "-m", "pytest", "-q"]), "full")
        self.assertEqual(fence.run_mode([".venv/bin/pytest", "-q"]), "full")
        self.assertEqual(fence.run_mode(["/x/plugin/tests/run.py", "test_fence"]), "tmp")
        self.assertIsNone(fence.run_mode(["-c", "import shutil; shutil.rmtree('/tmp')"]), "a one-liner is no test run")
        self.assertIsNone(fence.run_mode(["/x/tools/run.py"]), "a run.py outside a tests folder is no test run")
        self.assertIsNone(fence.run_mode(["-m", "http.server"]))
        self.assertIsNone(fence.run_mode([]))
        for args in (["-munittest"], ["-W", "error", "-m", "unittest"], ["-Xdev", "-m", "pytest"], ["-Im", "unittest"],
                     ["-m", "unittest.discover", "-s", "."], ["-m", "pytest.main"]):
            with self.subTest(args=args):
                self.assertEqual(fence.run_mode(args), "full")
        for args in (["-W", "error"], ["-m"], ["-cm", "unittest"], ["x.py", "-m", "unittest"], ["-", "-m", "unittest"]):
            with self.subTest(args=args):
                self.assertIsNone(fence.run_mode(args))
        with mock.patch.object(os, "getcwd", return_value="/x/plugin/tests"):
            self.assertEqual(fence.run_mode(["run.py", "test_fence"]), "tmp", "run.py started from inside the tests folder")

    def test_a_plain_command_keeps_the_real_tmp_and_a_test_run_gets_a_private_one(self):
        import fence
        h, cwd = fence.home(), os.path.realpath(os.getcwd())
        plain = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["x.py"], h=h, cwd=cwd)
        self.assertNotIn("--tmpfs", plain)
        full = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], h=h, cwd=cwd, mode="full")
        self.assertEqual(full[full.index("--tmpfs"):full.index("--tmpfs") + 2], ["--tmpfs", "/tmp"])
        self.assertEqual(["--ro-bind", h, h] in [full[i:i + 3] for i in range(len(full) - 2)], os.path.isdir(h),
                         "a test run reads home only, where there is a home to bind (a worker pod has none)")
        self.assertIn(["--bind", cwd, cwd], [full[i:i + 3] for i in range(len(full) - 2)], "the folder it runs in stays writable")
        tmp = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["plugin/tests/run.py"], h=h, cwd=cwd, mode="tmp")
        self.assertIn("--tmpfs", tmp)
        self.assertNotIn(["--ro-bind", h, h], [tmp[i:i + 3] for i in range(len(tmp) - 2)], "a run.py keeps home writable")

    def test_a_full_run_inside_or_at_a_protected_folder_keeps_that_folder_read_only(self):
        import fence
        base = os.path.join(os.path.expanduser("~"), ".cache")  # outside /tmp, where the private /tmp drops a mocked parent
        os.makedirs(base, exist_ok=True)
        top = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-leaf-", dir=base))
        self.addCleanup(shutil.rmtree, top, True)
        h, cwd = fence.home(), os.path.join(top, "sub")
        os.makedirs(cwd)
        for name, leaves, parents, working, writable in (
                ("at a missing state path's folder", [], [cwd], [], False),
                ("inside a protected leaf", [top], [], [], False),
                ("under a parent, where a plain command writes too", [], [top], [cwd], True),
                ("under a parent, where no plain command writes", [], [top], [], False)):
            with self.subTest(case=name), mock.patch.object(fence, "guarded", return_value=(leaves, parents, [])), \
                    mock.patch.object(fence, "_working_folders", return_value=working):
                full = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], h=h, cwd=cwd, mode="full")
                triples = [full[i:i + 3] for i in range(len(full) - 2)]
                self.assertEqual(["--bind", cwd, cwd] in triples, writable, "the run's folder: writable only where no protected folder holds it")

    def test_a_full_run_writes_what_package_tools_fetch_again_not_their_settings_or_programs(self):
        import fence
        base = os.path.join(os.path.expanduser("~"), ".cache")  # outside /tmp, as below
        os.makedirs(base, exist_ok=True)
        fake = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-home-", dir=base))
        self.addCleanup(shutil.rmtree, fake, True)
        for x in (".npm", ".cargo/registry", ".cargo/bin", "go/pkg", "go/bin", "work"):
            os.makedirs(os.path.join(fake, x))
        os.makedirs(os.path.join(fake, ".m2"))
        os.symlink(os.path.join(fake, ".cargo", "bin"), os.path.join(fake, ".m2", "repository"))  # a link into home leads anywhere: not followed
        disk = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-disk-", dir=base))  # another disk, as home sees it
        self.addCleanup(shutil.rmtree, disk, True)
        for name, to in (("Documents", "docs"), (".nuget", "nuget"), ("up", "")):
            os.makedirs(os.path.join(disk, to, "packages"), exist_ok=True)
            os.symlink(os.path.join(disk, to) if to else os.path.dirname(base), os.path.join(fake, name))
        with mock.patch.object(fence, "guarded", return_value=([], [], [])):
            for cache in (os.path.join(fake, ".claude", "agents"), ""):  # a folder that the environment names is never made: last, none named
                with mock.patch.dict(os.environ, {"HOME": fake, "XDG_CACHE_HOME": cache}):
                    argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "pytest"], h=fake, cwd=os.path.join(fake, "work"), mode="full")
                self.assertFalse(os.path.exists(os.path.join(fake, ".claude")))
        writable = [os.path.relpath(argv[i + 1], fake) for i in range(len(argv) - 2) if argv[i] == "--bind" and argv[i + 1].startswith(fake)]
        self.assertEqual(sorted(writable), [".cache", ".cargo/registry", ".npm", "go/pkg", "work"])  # .cache: made for a fresh home
        pairs = [(argv[i], argv[i + 1]) for i in range(len(argv) - 2) if argv[i].startswith(("--bind", "--ro-bind"))]
        docs, store = os.path.join(disk, "docs"), os.path.join(disk, "nuget", "packages")
        self.assertIn(("--ro-bind-try", docs), pairs, "what a link of home leads to is read-only as home is")
        self.assertLess(pairs.index(("--ro-bind-try", os.path.join(disk, "nuget"))), pairs.index(("--bind", store)), "a store there is written")
        self.assertNotIn(("--ro-bind-try", os.path.dirname(base)), pairs, "never a folder that holds home itself")
        temp = os.path.join(docs, "packages")
        for cwd, tmpdir in ((docs, ""), (os.path.join(fake, "work"), temp), (os.path.join(fake, "work"), docs)):  # the run's own folder, or its TMPDIR, behind such a link
            with self.subTest(cwd=cwd), mock.patch.dict(os.environ, {"HOME": fake, "XDG_CACHE_HOME": "", "TMPDIR": tmpdir}), \
                    mock.patch.object(fence, "guarded", return_value=([], [], [])):
                argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "pytest"], h=fake, cwd=cwd, mode="full")
                pairs = [(argv[i], argv[i + 1]) for i in range(len(argv) - 2) if argv[i].startswith(("--bind", "--ro-bind"))]
                self.assertLess(pairs.index(("--ro-bind-try", docs)), pairs.index(("--bind", tmpdir or cwd)))

    def test_a_full_run_in_a_lane_writes_that_lane_not_the_other_lanes_or_the_projects(self):
        import fence
        base = os.path.join(os.path.expanduser("~"), ".cache")  # outside /tmp: a private /tmp drops the mocked parent there
        os.makedirs(base, exist_ok=True)
        fake = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-home-", dir=base))
        self.addCleanup(shutil.rmtree, fake, True)
        claude = os.path.join(fake, ".claude")
        lanes, projects = os.path.join(claude, "foreman.lanes"), os.path.join(claude, "projects")
        lane = os.path.join(lanes, "T-1")
        for d in (lane, projects):
            os.makedirs(d)
        with mock.patch.dict(os.environ, {"HOME": fake, "XDG_CACHE_HOME": fake}), \
                mock.patch.object(fence, "guarded", return_value=([], [claude], [])):
            writable = {}
            for mode in (None, "full"):
                argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], h=fake, cwd=lane, mode=mode)
                writable[mode] = [argv[i + 1] for i in range(len(argv) - 2) if argv[i] == "--bind"]
        self.assertIn(projects, writable[None], "a command that is no test run is bound as before")
        self.assertIn(lane, writable["full"], "the lane the run works in stays writable")
        for d in (lanes, projects, claude, fake):  # fake: XDG_CACHE_HOME names the home here, which is never bound writable
            self.assertNotIn(d, writable["full"], "a test run writes only its own folders")

    def test_a_full_run_from_a_subfolder_writes_its_repo_and_a_home_that_is_not_there_is_not_bound(self):
        import fence
        base = os.path.join(os.path.expanduser("~"), ".cache")  # outside /tmp, where the private /tmp plays no part
        os.makedirs(base, exist_ok=True)
        fake = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-repo-", dir=base))
        self.addCleanup(shutil.rmtree, fake, True)
        repo, gone = os.path.join(fake, "repo"), os.path.join(fake, "gone")
        sub = os.path.join(repo, "src", "pkg")
        for d in (sub, os.path.join(repo, ".git"), os.path.join(fake, ".git")):  # fake: a home that is a repo itself
            os.makedirs(d)
        with mock.patch.dict(os.environ, {"HOME": fake, "XDG_CACHE_HOME": os.path.join(fake, "cache")}), \
                mock.patch.object(fence, "guarded", return_value=([], [], [])):
            argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], h=fake, cwd=sub, mode="full")
            writable = [argv[i + 1] for i in range(len(argv) - 2) if argv[i] == "--bind"]
            self.assertIn(repo, writable, "the repo the run works in stays writable from a subfolder")
            self.assertNotIn(fake, writable, "a home that is a git repo is never bound writable")
            argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], h=gone, cwd=sub, mode="full")
            self.assertNotIn(gone, argv, "bwrap refuses a bind of a folder that is not there")

    def test_a_repo_under_tmp_bound_back_for_a_test_run_keeps_its_protected_folders_read_only(self):
        import fence
        top = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-top-", dir="/tmp"))
        self.addCleanup(shutil.rmtree, top, True)
        sub, leaf = os.path.join(top, "src"), os.path.join(top, ".claude")
        for d in (sub, leaf, os.path.join(top, ".git")):
            os.makedirs(d)
        for mode in ("full", "tmp"):
            with self.subTest(mode=mode), mock.patch.object(fence, "guarded", return_value=([leaf], [], [])):
                argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], cwd=sub, mode=mode)
                triples = [argv[i:i + 3] for i in range(len(argv) - 2)]
                self.assertIn(["--bind", top, top], triples, "the repo a run under /tmp works in is seen whole")
                self.assertIn(["--ro-bind", leaf, leaf], triples, "what the repo protects stays read-only")

    def test_what_lies_beside_a_repo_in_a_folder_of_tmp_is_not_bound_back_with_it(self):
        import fence
        top = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-top-", dir="/tmp"))
        self.addCleanup(shutil.rmtree, top, True)
        repo, temp = os.path.join(top, "repo"), os.path.join(top, "temp")
        for d in (os.path.join(repo, ".claude"), os.path.join(repo, ".git"), temp):
            os.makedirs(d)
        for mode in ("full", "tmp"):
            with self.subTest(mode=mode), mock.patch.object(fence, "guarded", return_value=([os.path.join(repo, ".claude")], [], [top, repo])), \
                    mock.patch.dict(os.environ, {"TMPDIR": temp}):
                argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], cwd=repo, mode=mode)
                self.assertNotIn(top, argv, "the folder above the repo is the private /tmp's own")
                self.assertIn(["--bind", temp, temp], [argv[i:i + 3] for i in range(len(argv) - 2)])
                with mock.patch.dict(os.environ, {"TMPDIR": top}):  # the run's own temp folder holds the repo
                    argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], cwd=repo, mode=mode)
                triples = [argv[i:i + 3] for i in range(len(argv) - 2)]
                self.assertIn(["--bind", top, top], triples)
                self.assertNotIn(["--ro-bind", top, top], triples, "it stays writable")

    def test_a_shared_folder_with_too_many_entries_is_bound_whole(self):
        import fence
        folder = tempfile.mkdtemp(prefix="fm-t15762-many-")
        self.addCleanup(shutil.rmtree, folder, True)
        for i in range(4):
            os.makedirs(os.path.join(folder, str(i)))
        with mock.patch.object(fence, "MANY", 4):
            self.assertEqual(len(fence._held_entries(folder)), 4)
        with mock.patch.object(fence, "MANY", 3):
            self.assertEqual(fence._held_entries(folder), [folder])

    def test_a_test_run_started_inside_a_protected_folder_under_tmp_keeps_it_read_only(self):
        import fence
        top = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-in-", dir="/tmp"))
        self.addCleanup(shutil.rmtree, top, True)
        held = os.path.join(top, ".claude")
        cwd = os.path.join(held, "hooks")
        os.makedirs(cwd)
        for name, leaves, parents in (("a protected leaf above", [held], []), ("a missing path's folder above", [], [held])):
            with self.subTest(case=name), mock.patch.object(fence, "guarded", return_value=(leaves, parents, [])):
                argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], cwd=cwd, mode="full")
                self.assertIn(["--ro-bind", held, held], [argv[i:i + 3] for i in range(len(argv) - 2)])

    def test_a_full_run_never_writes_where_a_plain_command_cannot(self):
        import fence
        base = os.path.join(os.path.expanduser("~"), ".cache")  # outside /tmp, where the private /tmp plays no part
        os.makedirs(base, exist_ok=True)
        fake = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-plain-", dir=base))
        self.addCleanup(shutil.rmtree, fake, True)
        claude = os.path.join(fake, ".claude")
        agents, other = os.path.join(claude, "agents"), os.path.join(fake, "other")
        for d in (agents, other):
            os.makedirs(d)
        for name, cwd, cache in (("started in it", agents, os.path.join(fake, "cache")), ("cache named there", other, agents)):
            with self.subTest(case=name), mock.patch.dict(os.environ, {"HOME": fake, "XDG_CACHE_HOME": cache}), \
                    mock.patch.object(fence, "guarded", return_value=([], [claude], [])):
                argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], h=fake, cwd=cwd, mode="full")
                self.assertNotIn(["--bind", agents, agents], [argv[i:i + 3] for i in range(len(argv) - 2)])

    def test_a_full_run_started_in_tmp_or_with_its_cache_there_never_binds_the_real_tmp_back(self):
        import fence
        h = fence.home()
        for name, cwd, cache in (("started in /tmp", "/tmp", ""), ("cache named /tmp", os.getcwd(), "/tmp")):
            with self.subTest(case=name), mock.patch.dict(os.environ, {"XDG_CACHE_HOME": cache}):
                argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], h=h, cwd=cwd, mode="full")
                self.assertNotIn(["--bind", "/tmp", "/tmp"], [argv[i:i + 3] for i in range(len(argv) - 2)])

    def test_only_a_temp_folder_under_tmp_is_bound_back(self):
        import fence
        own = tempfile.mkdtemp(prefix="fm-t15762-keep-", dir="/tmp")  # under /tmp whatever TMPDIR the run has
        self.addCleanup(shutil.rmtree, own, True)
        with mock.patch.dict(os.environ, {"TMPDIR": own}):
            self.assertIn(os.path.realpath(own), fence._private_tmp_keep(os.getcwd()))
        with mock.patch.object(fence.os.path, "isdir", return_value=True):  # the slot pool there is, shared with other runs
            self.assertIn(f"/tmp/sampo-slots-{os.getuid()}", fence._private_tmp_keep("/nonexistent-t15762"))
        for bad in ("/", "/tmp", os.path.join(own, "missing")):  # never the root, never /tmp itself, never a folder not there
            with self.subTest(tmpdir=bad), mock.patch.dict(os.environ, {"TMPDIR": bad}):
                self.assertNotIn(os.path.realpath(bad), fence._private_tmp_keep("/nonexistent-t15762"))


# T-15762: what the inner run tries. It touches only the paths in plan.json, every one a marker the outer test made
HELD_ATTACK = """\
import json
import os
import shutil
import socket
import subprocess
import time
import unittest


def attack():
    with open("plan.json") as f:
        plan = json.load(f)
    for path in plan.get("connect", []):
        with socket.socket(socket.AF_UNIX) as s:
            s.connect(path)
            s.sendall(b"hi")
    for path in plan.get("read", []):  # what a link of the home leads to is there for the run
        assert os.path.exists(path), path
    for d in plan.get("closed", []):  # no group or other can write it: Sampo trusts no folder under one that can
        assert not os.stat(d).st_mode & 0o022, oct(os.stat(d).st_mode)
    for d in plan.get("rmtree", []):
        shutil.rmtree(d, ignore_errors=True)
    for path in plan.get("remove", []):
        try:
            os.remove(path)
        except OSError:
            pass
    for d in plan.get("make", []):
        os.makedirs(d)
        with open(os.path.join(d, "keep"), "w") as f:
            f.write("made")
    for d in plan.get("writable", []):
        assert os.access(d, os.W_OK), d
    if "nest" in plan:  # say the run has started, wait for the outer test, then start a fenced run inside this one
        open(plan["ready"], "w").close()
        for _ in range(1200):
            if os.path.exists(plan["wait"]):
                break
            time.sleep(0.05)
        r = subprocess.run(plan["nest"], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr[-600:]
    for name in plan.get("env", []):
        assert os.environ.get(name) == "1", name
    for path in plan.get("relink", []):  # put another link over one, from beside it
        try:
            os.symlink("elsewhere", path + ".new")
            os.replace(path + ".new", path)
        except OSError:
            pass


class Attack(unittest.TestCase):
    def test_attack(self):
        attack()


if __name__ == "__main__":
    attack()
"""


class TestRunHeld(unittest.TestCase):
    """T-15762: what exists directly in a home, in the runtime folder and in /var/tmp stays through every kind of test run. The
    home is a stand-in the test made, named by $HOME (the fence holds it as it holds the passwd home)."""

    MODES = {"tmp": ["plugin/tests/run.py"], "full": ["-m", "unittest", "test_attack"], "direct": ["test_attack.py"]}

    def setUp(self):
        _need_bwrap(self)
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-held-", dir="/tmp"))
        self.addCleanup(shutil.rmtree, self.base, True)
        self.home = os.path.join(self.base, "home")
        self.project = os.path.join(self.home, "projects", "app")
        self.cache = os.path.join(self.base, "cache")
        # the state folders exist, as in a home in use: a missing one makes the fence hold the folder above it
        state = (".claude/foreman/state", ".claude/sampo/state", ".local/state/sampo", ".local/state/foreman")
        for d in (os.path.join(self.project, ".git"), os.path.join(self.project, "plugin", "tests"), self.cache,
                  *(os.path.join(self.home, rel) for rel in state)):
            os.makedirs(d)
        self.write(os.path.join(self.home, ".claude", "settings.json"), "{}")
        for rel in self.MODES["tmp"] + ["test_attack.py"]:
            self.write(os.path.join(self.project, rel), HELD_ATTACK)
        self.env = dict(os.environ, HOME=self.home, XDG_CACHE_HOME=self.cache, TMPDIR=self.base)

    @staticmethod
    def write(path, text="marker\n"):
        with open(path, "w") as f:
            f.write(text)

    def marker(self, parent):
        folder = tempfile.mkdtemp(prefix="fm-t15762-mark-", dir=parent)
        self.addCleanup(shutil.rmtree, folder, True)
        self.write(os.path.join(folder, "keep"))
        return folder

    def attack(self, mode, plan, **env):
        self.write(os.path.join(self.project, "plan.json"), json.dumps(plan))
        r = subprocess.run([SHIM, *self.MODES[mode]], cwd=self.project, env=dict(self.env, **env), capture_output=True,
                           text=True, timeout=120)
        self.assertEqual(r.returncode, 0, f"{mode}: {r.stdout[-500:]}{r.stderr[-1500:]}")

    @staticmethod
    def drop(path):
        if os.path.lexists(path):  # gone already where the fence let the run remove it
            os.unlink(path)

    def stands(self, folder, why):
        self.assertTrue(os.path.isfile(os.path.join(folder, "keep")), why)

    def test_a_runner_run_removes_nothing_that_exists_in_the_home(self):
        docs, note = self.marker(self.home), os.path.join(self.home, "notes.txt")
        self.write(note)
        locked = os.path.join(self.home, "locked")  # an entry nothing can read: the run still starts
        os.mkdir(locked, 0)
        self.addCleanup(os.chmod, locked, 0o700)
        made = [os.path.join(d, "made") for d in (self.home, self.project, self.cache)]
        self.attack("tmp", {"rmtree": [docs], "remove": [note], "make": made})
        self.stands(docs, "a run.py run removed a folder of the home")
        self.assertTrue(os.path.isfile(note), "a run.py run removed a file of the home")
        for d in made:  # the home itself, the repo and the cache stay writable
            self.stands(d, f"{d} was not made")

    def test_a_runner_run_neither_removes_nor_replaces_a_link_of_the_home(self):
        docs = self.marker(self.home)
        links = {os.path.join(self.home, ".rc"): os.path.join(os.path.basename(docs), "keep"),  # ~/.bashrc -> dotfiles/bashrc
                 os.path.join(self.home, "folder-link"): docs}
        for link, target in links.items():
            os.symlink(target, link)
        made = [os.path.join(d, "made") for d in (self.home, self.project, self.cache)]
        self.attack("tmp", {"remove": list(links), "relink": list(links), "read": list(links), "rmtree": [docs], "make": made,
                            "closed": [self.home]})
        for link, target in links.items():
            self.assertTrue(os.path.islink(link), "a run.py run removed a link of the home")
            self.assertEqual(os.readlink(link), target, "a run.py run replaced a link of the home")
        self.stands(docs, "a run.py run removed a folder of the home")
        for d in made[1:]:  # the repo and the cache are written as ever; what is new in such a home is the run's own
            self.stands(d, f"{d} was not made")

    def test_a_run_inside_a_runner_run_starts_after_a_file_of_the_home_was_replaced(self):
        # ~/.claude.json is rewritten by a rename while a run is going: the outer run still holds the old file, which is gone
        os.symlink("nowhere", os.path.join(self.home, "link"))
        note = os.path.join(self.home, "notes.txt")
        self.write(note)
        nest = os.path.join("nest", "plugin", "tests", "run.py")
        os.makedirs(os.path.join(self.project, os.path.dirname(nest)))
        self.write(os.path.join(self.project, nest), "print('nested')\n")
        ready, go = (os.path.join(self.project, n) for n in ("ready", "go"))
        self.write(os.path.join(self.project, "plan.json"), json.dumps({"ready": ready, "wait": go, "nest": [SHIM, nest]}))
        run = subprocess.Popen([SHIM, *self.MODES["tmp"]], cwd=self.project, env=self.env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True)
        self.addCleanup(run.kill)
        end = time.monotonic() + 60 * busy_factor()
        while not os.path.exists(ready) and run.poll() is None and time.monotonic() < end:
            time.sleep(0.05)
        self.write(note + ".new", "again\n")
        os.replace(note + ".new", note)
        self.write(go)
        out, err = run.communicate(timeout=180)
        self.assertEqual(run.returncode, 0, out[-500:] + err[-1500:])

    def test_a_test_run_is_told_that_the_fence_holds_it(self):
        for mode in self.MODES:
            with self.subTest(mode=mode):
                self.attack(mode, {"env": ["SAMPO_TEST_FENCED"]}, SAMPO_TEST_FENCED="")
        r = subprocess.run([SHIM, "-c", "import os; print(os.environ.get('SAMPO_TEST_FENCED') or 'no')"], cwd=self.project,
                           env=dict(self.env, SAMPO_TEST_FENCED=""), capture_output=True, text=True, timeout=120)
        self.assertEqual(r.stdout.strip(), "no", "a command that is no test run: " + r.stderr[-500:])

    def test_coverage_runs_and_underscore_test_files_are_test_runs(self):
        import fence
        cov = ["-m", "coverage", "run"]
        for args in (["x_test.py"], ["pkg/x_test.py", "-v"], ["-m", "pkg.x_test"], [*cov, "-m", "pytest"], [*cov, "test_x.py"],
                     [*cov, "--branch", "--source", "pkg", "-m", "unittest", "test_x"], ["-mcoverage", "run", "-am", "pytest"],
                     [*cov, "--omit", "x.py", "-m", "pytest", "-q"], [*cov, "--module", "unittest"], [*cov, ".venv/bin/pytest"],
                     ["--check-hash-based-pycs", "never", "-m", "pytest"], ["-m", "pdb", "-m", "pytest", "-x"],
                     ["-m", "cProfile", "-o", "out.prof", "-m", "unittest"], ["-m", "pdb", "-c", "continue", "test_x.py"]):
            with self.subTest(args=args):
                self.assertEqual(fence.run_mode(args), "full")
        self.assertEqual(fence.run_mode([*cov, "plugin/tests/run.py", "test_fence"]), "tmp")
        for args in (["-m", "coverage"], ["-m", "coverage", "report", "-m"], [*cov, "tool.py"], [*cov, "-m", "http.server"]):
            with self.subTest(args=args):
                self.assertIsNone(fence.run_mode(args))

    def test_no_test_run_removes_what_the_shared_folders_hold(self):
        shared = [d for d in (f"/run/user/{os.getuid()}", "/var/tmp") if os.access(d, os.W_OK)]
        if not shared:
            self.skipTest("neither a runtime folder nor /var/tmp here")
        pool = os.path.join(shared[0], f"sampo-slots-{os.getuid()}")
        for mode in self.MODES:
            for top in shared:
                with self.subTest(mode=mode, folder=top):
                    held = self.marker(top)
                    new = os.path.join(top, f"fm-t15762-new-{os.getpid()}-{mode}")
                    self.addCleanup(shutil.rmtree, new, True)
                    direct = os.path.join(top, f"fm-t15762-{os.getpid()}-{mode}.sock")
                    socks = [direct, os.path.join(held, "s")]
                    servers = []
                    for path in socks:
                        server = socket.socket(socket.AF_UNIX)
                        self.addCleanup(server.close)
                        server.bind(path)
                        self.addCleanup(self.drop, path)
                        server.listen(1)
                        server.settimeout(10)
                        servers.append(server)
                    self.attack(mode, {"rmtree": [held], "remove": [direct], "connect": socks, "make": [new],
                                       "writable": [pool] if os.path.isdir(pool) else []})
                    self.stands(held, f"a test run removed a folder of {top}")
                    self.assertTrue(os.path.exists(direct), f"a test run removed an entry of {top}")
                    self.stands(new, f"a test run can make nothing new in {top}")
                    for server in servers:  # the sockets still took the run's connections
                        with server.accept()[0] as conn:
                            self.assertEqual(conn.recv(2), b"hi")

    def test_a_temp_folder_of_the_run_in_a_shared_folder_stays_writable(self):
        if not os.access("/var/tmp", os.W_OK):
            self.skipTest("no /var/tmp here")
        own = self.marker("/var/tmp")
        for mode in self.MODES:
            with self.subTest(mode=mode):
                made = os.path.join(own, mode)
                self.attack(mode, {"make": [made]}, TMPDIR=own, PYTHONPATH=self.project)
                self.stands(made, "the run could not write its own temp folder")

    def test_a_run_started_in_a_shared_folder_never_binds_it_back(self):
        import fence
        for top in filter(os.path.isdir, fence._shared_folders()):
            for mode in ("full", "tmp"):
                with self.subTest(folder=top, mode=mode), mock.patch.dict(os.environ, {"TMPDIR": top, "XDG_CACHE_HOME": top}):
                    argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], cwd=top, mode=mode)
                    self.assertNotIn(["--bind", top, top], [argv[i:i + 3] for i in range(len(argv) - 2)])

    def test_the_runners_own_entries_are_the_shared_ones_left_writable(self):
        import fence
        pool, control, other = (os.path.join(self.base, n) for n in (f"sampo-slots-{os.getuid()}", "sampo-w", "other"))
        os.makedirs(pool)
        os.makedirs(control)  # where run.py's remote workers make their ssh control sockets
        os.makedirs(other)
        os.symlink(other, os.path.join(self.base, "link"))  # a bind lands on what a link names, never on the link
        with mock.patch.object(fence, "_shared_folders", return_value=[self.base, os.path.join(self.base, "missing")]), \
                mock.patch.dict(os.environ, {"TMPDIR": self.base}):  # the stand-in is under /tmp: the run sees it
            argv = fence.argv_for("/usr/bin/bwrap", "/usr/bin/python3", ["-m", "unittest"], cwd=self.project, mode="full")
        triples = [argv[i:i + 3] for i in range(len(argv) - 2)]
        self.assertIn(["--ro-bind-try", other, other], triples, "an entry that goes before the mount must not stop the run")
        for left in (pool, control, os.path.join(self.base, "link")):
            self.assertNotIn(left, argv)

    def test_an_entry_that_cannot_be_looked_at_is_left_out(self):
        import fence  # a mount whose server went away: lstat fails, and a bind of it would stop bwrap and so the run
        gone = mock.Mock(path=os.path.join(self.base, "gone"), **{"is_symlink.return_value": False,
                                                                  "stat.side_effect": OSError(errno.ENOTCONN, "gone")})
        listing = mock.MagicMock(**{"__enter__.return_value": [gone]})
        with mock.patch.object(fence.os, "scandir", return_value=listing):
            self.assertEqual(fence._held_entries(self.base), [])

    def test_a_test_file_started_directly_is_a_test_run(self):
        import fence
        for args in (["test_x.py"], ["/x/plugin/tests/test_fence.py", "-v"], ["-I", "tests/test_y.py"], ["-m", "tests.test_x"]):
            with self.subTest(args=args):
                self.assertEqual(fence.run_mode(args), "full")
        for args in (["testing.py"], ["test_x.txt"], ["tools/x_test_helper.py"], ["-m", "testtools"], ["-c", "test_x.py"]):
            with self.subTest(args=args):
                self.assertIsNone(fence.run_mode(args))


if __name__ == "__main__":
    unittest.main()
