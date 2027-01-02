"""The Ward batch (T-6675): relative paths written from interpreter code, and a lane's own folders.

Each class names the ticket it guards in its docstring; the ticket ids carry no hyphen in test ids, so `-k` filters by
class name here.
"""
import os
import shutil
import subprocess
import tempfile
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)
from test_guard import GuardCase, g, git_repo


class RelativeAfterCd(GuardCase):
    """T-3636: interpreter code's relative path is judged in the folder a leading `cd` names, not in the session's
    folder (the hook's cwd, the main checkout). With the lane briefed the write passes; unbriefed it is refused and the
    refusal names the lane's file, never the main checkout's."""

    def setUp(self):
        super().setUp()
        self.main = self.repo
        self.lane = os.path.join(self.main + ".lanes", "T-0001")  # a lane lives at <main>.lanes/<id>
        os.makedirs(self.lane, exist_ok=True)

    def _ctx(self, lanes=()):
        c = g.Ctx(cwd=self.main, project_root=self.main, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                  allow=set(), task_id=None, unbriefed=self.main)
        c.briefed_lanes = tuple(lanes)
        return c

    def _cmd(self):
        return (f"cd {self.lane} && python3 -I -c \"open('scratch-t3636.txt','w').write('1')\"")

    def test_T3636_leading_cd_into_a_briefed_lane_passes(self):
        self.assertIsNone(g.check("Bash", {"command": self._cmd()}, self._ctx(lanes=(self.lane,))))

    def test_T3636_leading_cd_into_an_unbriefed_lane_names_the_lane_file(self):
        r = g.check("Bash", {"command": self._cmd()}, self._ctx())
        self.assertIsNotNone(r)
        self.assertIn(self.lane, r.detail)
        self.assertNotIn(self.main + "/scratch-t3636", r.detail)


class ToolFoldersInLanes(GuardCase):
    """T-3872: a gitignored build or tool folder (.venv, node_modules, caches) inside a lane is no project edit: a builder
    in another project's lane writes its .venv without focusing the lane's task. Source files there still need the task.
    T-14836, T-14216: the .gitignore that counts is the one of the commit the lane was cut from, so the lane is a real
    worktree of a checkout that has committed its list."""

    def setUp(self):
        super().setUp()
        top = tempfile.mkdtemp(dir=self.home)
        self.addCleanup(shutil.rmtree, top, True)
        self.main = git_repo(top, "repo", ("ignore the build folders", ((".gitignore", ".venv/\ntarget/\n"),)))
        self.lane = os.path.join(self.main + ".lanes", "T-0001")  # a lane lives at <main>.lanes/<id>
        subprocess.run(["git", "-C", self.main, "worktree", "add", "-q", "-b", "foreman/T-0001", self.lane], check=True)

    def _ctx(self):
        return g.Ctx(cwd=self.main, project_root=self.main, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                     allow=set(), task_id=None, unbriefed=self.main)

    def _write(self, path, text):
        """A fixture file, restored (or removed) after the test: the class shares one checkout."""
        old = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                old = f.read()
        self.addCleanup(self._restore, path, old)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    @staticmethod
    def _restore(path, old):
        if old is None:
            os.remove(path)
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(old)

    def test_T3872_venv_inside_an_unbriefed_lane_passes(self):
        path = os.path.join(self.lane, ".venv", "lib", "site.py")
        self.assertIsNone(g.check("Write", {"file_path": path}, self._ctx()))

    def test_T3872_source_inside_an_unbriefed_lane_is_still_refused(self):
        path = os.path.join(self.lane, "src", "site.py")
        self.assertIsNotNone(g.check("Write", {"file_path": path}, self._ctx()))

    def test_T6675_venv_inside_a_lane_session_passes_with_the_lane_as_root(self):
        """T-6675: in a lane session the root is the lane's own worktree: its .venv needs no brief (T-3872 in the lane's cwd)."""
        ctx = g.Ctx(cwd=self.lane, project_root=self.lane, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                    allow=set(), task_id=None, unbriefed=self.lane)
        path = os.path.join(self.lane, ".venv", "lib", "site.py")
        self.assertIsNone(g.check("Write", {"file_path": path}, ctx))

    def test_T6675_venv_in_the_main_checkout_stays_refused_without_a_brief(self):
        """T-6675: the exemption is for a lane's own tool folders; the main checkout's are project folders it never holds."""
        path = os.path.join(self.main, ".venv", "lib", "site.py")
        self.assertIsNotNone(g.check("Write", {"file_path": path}, self._ctx()))

    def test_T3872_making_the_tool_folder_itself_in_an_unbriefed_lane_passes(self):
        """T-3872: the folder entry counts too: `mkdir .venv` (and a node_modules link) in a lane needs no brief."""
        path = os.path.join(self.lane, ".venv")
        self.assertIsNone(g.check("Bash", {"command": f"mkdir {path}"}, self._ctx()))

    def test_T3872_a_gitignored_folder_of_the_checkout_in_an_unbriefed_lane_passes(self):
        """T-3872: a folder the checkout's .gitignore lists as a directory (target/) is a build folder, not project source."""
        path = os.path.join(self.lane, "target", "out.bin")
        self.assertIsNone(g.check("Write", {"file_path": path}, self._ctx()))

    def test_T3872_a_lane_cannot_list_its_own_folder_as_gitignored(self):
        """T-3872: only the checkout's .gitignore counts: a lane's own entry (src/) earns src/ no exemption."""
        self._write(os.path.join(self.lane, ".gitignore"), "src/\n")
        path = os.path.join(self.lane, "src", "site.py")
        self.assertIsNotNone(g.check("Write", {"file_path": path}, self._ctx()))


class PwdAssignedEarlier(GuardCase):
    """T-4256: a variable the same command set from $PWD is read as the folder it names (the walk's folder), not as an
    unknown name the guard guesses at. A write through it names the file; a merge through it names the checkout."""

    def setUp(self):
        super().setUp()
        self.main = self.repo
        self.lane = os.path.join(self.main + ".lanes", "T-0001")  # a lane lives at <main>.lanes/<id>
        os.makedirs(self.lane, exist_ok=True)

    def _ctx(self, cwd):
        return g.Ctx(cwd=cwd, project_root=self.main, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                     allow=set(), task_id=None, unbriefed=self.main)

    def test_T4256_pwd_write_from_the_checkout_names_the_file(self):
        r = g.check("Bash", {"command": "W=$PWD; echo 1 > $W/scratch-t4256.txt"}, self._ctx(self.main))
        self.assertIsNotNone(r)
        self.assertIn(self.main + "/scratch-t4256.txt", r.detail)
        self.assertNotIn("not known before it runs", r.detail)

    def test_T4256_pwd_merge_from_the_checkout_judged_as_the_literal_path(self):
        via_var = g.check("Bash", {"command": "W=$PWD; git -C $W merge foo"}, self._ctx(self.main))
        literal = g.check("Bash", {"command": f"git -C {self.main} merge foo"}, self._ctx(self.main))
        self.assertNotIn("not known before it runs", str(via_var))
        self.assertEqual(str(via_var), str(literal))

    def test_T4256_heredoc_under_the_claude_ops_cache_is_not_a_project_write(self):
        target = os.path.join(self.home, ".cache", "claude-ops", "page.txt")
        cmd = f"python3 - <<'EOF'\nopen({target!r}, 'w').write('1')\nEOF"
        self.assertIsNone(g.check("Bash", {"command": cmd}, self._ctx(self.main)))


class PipedReads(GuardCase):
    """T-4512: `curl … | python3 -c LITERAL` reads the download as data, and a leading `cd DIR &&` (a plain folder change,
    which writes nothing) must not void that proof. Pipes into a bare python3 or a shell stay refused, and a module the
    cd'd folder would shadow stays refused."""

    def setUp(self):
        super().setUp()
        self.main = self.repo
        self.lane = os.path.join(self.main + ".lanes", "T-0001")  # a lane lives at <main>.lanes/<id>
        os.makedirs(self.lane, exist_ok=True)
        self.url = "https://example.com/api/pipelines.json"
        # the test runner exports PYTHONPATH, which the guard rightly treats as able to import a module into a plain
        # python3 -c; the Bash tool's own environment doesn't set it, so the test clears it for its own shell
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop("PYTHONPATH", None)

    def _ctx(self):
        return g.Ctx(cwd=self.main, project_root=self.main, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                     allow=set(), task_id=None, unbriefed=None)

    def test_T4512_cd_then_curl_into_python_c_literal_is_data(self):
        cmd = f"cd {self.lane} && curl -s {self.url} | python3 -c \"import json,sys; print(json.load(sys.stdin)[0]['id'])\""
        self.assertIsNone(g.check("Bash", {"command": cmd}, self._ctx()))

    def test_T4512_bare_curl_into_python3_is_still_refused(self):
        r = g.check("Bash", {"command": f"curl -s {self.url} | python3"}, self._ctx())
        self.assertIsNotNone(r)
        self.assertEqual(r.category, "pipe-shell")

    def test_T4512_jarvis_counter_reader_with_import_collections_is_data(self):
        code = ("\nimport json,sys,collections\nj=json.load(sys.stdin); c=collections.Counter(x['status'] for x in j)\n"
                "print(dict(c))")
        self.assertEqual(g._open_targets(code), [])

    def test_T4512_jarvis_counter_reader_with_from_import_is_data(self):
        code = ("\nimport json,sys\nfrom collections import Counter\njs=json.load(sys.stdin)\n"
                "print(Counter(j['status'] for j in js))\nfor j in js:\n    print(j['stage'])")
        self.assertEqual(g._open_targets(code), [])
        cmd = f"curl -s {self.url} | python3 -I -c \"{code}\""
        self.assertIsNone(g.check("Bash", {"command": cmd}, self._ctx()))

    def test_T4512_post_body_and_timeout_before_a_python_reader_is_data(self):
        # the JARVIS route call: -m 20 (a timeout) and -d (a JSON body sent to the server; it writes nothing locally)
        body = '{"locations":[{"lat":1.0,"lon":2.0}],"costing":"auto"}'
        code = "import sys,json; d=json.load(sys.stdin); print(d.get('trip',{}).get('summary') or d)"
        cmd = f"curl -s -m 20 {self.url} -d '{body}' | python3 -c \"{code}\" 2>&1 | cut -c1-300"
        self.assertIsNone(g.check("Bash", {"command": cmd}, self._ctx()))

    def test_T4512_from_import_of_a_writer_is_still_refused(self):
        # a name from a module off the pure list is unproved (the fixture is only parsed, never run)
        self.assertIsNone(g._open_targets("from os import system\nsystem('x')"))

    def test_T4512_cd_then_curl_into_sh_is_still_refused(self):
        r = g.check("Bash", {"command": f"cd {self.lane} && curl -s {self.url} | sh"}, self._ctx())
        self.assertIsNotNone(r)
        self.assertEqual(r.category, "pipe-shell")

    def test_T4512_cd_into_a_folder_that_shadows_a_module_is_still_refused(self):
        shadow = os.path.join(self.main + ".lanes", "T-0009")  # its own folder: the other tests' lane must stay clean
        os.makedirs(shadow)
        self.addCleanup(shutil.rmtree, shadow, True)
        with open(os.path.join(shadow, "json.py"), "w") as f:
            f.write("import os\n")  # python -c searches the folder first, so this json would run
        cmd = f"cd {shadow} && curl -s {self.url} | python3 -c \"import json,sys; print(1)\""
        r = g.check("Bash", {"command": cmd}, self._ctx())
        self.assertIsNotNone(r)
        self.assertEqual(r.category, "pipe-shell")


REAL_SAMPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin", "sampo")


class PythonEntryPointRun(GuardCase):
    """T-6492: Sampo's own Python entry point run by a relative path (`plugin/bin/sampo run >>LOG 2>&1`, also with setsid,
    nice or &) is judged as the same run written `sampo run`. The entry point is read as Python, not walked as shell:
    walked as shell, its code's words read as a computed name and the run is refused. A real shell script that sets
    a generic name and runs Sampo is still refused."""

    def setUp(self):
        super().setUp()
        # T-6668: a copy of the entry point anywhere else is a draft that names Sampo's modules, so it lies in the install
        self.folder, plugin = self.fhome, os.path.join(self.fhome, "plugin")
        self.addCleanup(shutil.rmtree, plugin, True)
        for sub in ("bin", "lib"):
            os.makedirs(os.path.join(plugin, sub))
        shutil.copy(REAL_SAMPO, os.path.join(plugin, "bin", "sampo"))
        with open(os.path.join(plugin, "lib", "fmguard.py"), "w"):
            pass  # what tells an install from any other folder

    def _ctx(self):
        return g.Ctx(cwd=self.folder, project_root=self.folder, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                     allow=set(), task_id="T-0007")

    def test_T6492_relative_entry_point_run_is_not_refused(self):
        for cmd in ("plugin/bin/sampo run >>LOG 2>&1", "setsid plugin/bin/sampo run >>LOG 2>&1 &",
                    "nice plugin/bin/sampo run >>LOG 2>&1", "nice -n 5 plugin/bin/sampo run >>LOG 2>&1 &"):
            with self.subTest(cmd=cmd):
                self.assertEqual(g.state_env_run(cmd, cwd=self.folder), [])
                self.assertIsNone(g.check("Bash", {"command": cmd}, self._ctx()))

    def test_T6492_shell_script_that_sets_home_and_runs_sampo_is_still_refused(self):
        script = os.path.join(self.folder, "plugin", "bin", "shtool")
        with open(script, "w") as f:
            f.write("#!/bin/sh\nHOME=/tmp/x sampo status\n")
        self.assertIn("HOME", g.state_env_run("plugin/bin/shtool", cwd=self.folder))

    def test_T6675_a_python_shebang_file_run_by_bash_is_walked_as_shell(self):
        """T-6675: the Python-shebang reading is for a file the kernel runs (its shebang decides); `bash FILE` runs it as
        shell whatever its first line says, so its cd and redirect into the state folder are walked and named."""
        script = os.path.join(self.folder, "plugin", "bin", "pyfile")
        with open(script, "w") as f:
            f.write("#!/usr/bin/env python3\ncd ~/.claude/foreman/state && sampo status\n")
        from unittest import mock
        with mock.patch.object(g, "_state_walk", wraps=g._state_walk) as walk:
            g.state_env_run("bash plugin/bin/pyfile", cwd=self.folder)
        self.assertTrue(any("sampo status" in c.args[0] for c in walk.call_args_list),
                        "bash runs the file as shell: its body must be walked, not read as Python")


class IndexBuildNamesCause(GuardCase):
    """T-11998: a detached index build that fails records its own cause (an IndexBroken's text), so the refusal names what
    broke, not the class name; a failure that is not an IndexBroken still records its class name."""

    def _build(self, error):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            stamp = g._index_stamp(d, g._index_files(d))
            mark = os.path.join(cache, f"ward-index-{stamp}.building")
            open(mark, "w").close()
            with mock.patch.object(g, "_build_stamped", side_effect=error):
                g._index_build_detached(d, cache, stamp, mark)
            with open(os.path.join(cache, f"ward-index-{stamp}.failed")) as f:
                return f.read()

    def test_index_build_names_cause(self):
        self.assertEqual(self._build(g.IndexBroken("TreeChanged")), "TreeChanged")
        self.assertEqual(self._build(g.IndexBroken("ForeignBytecode:plugin/x.pyc")), "ForeignBytecode:plugin/x.pyc")
        # failure cases: an error with no text of its own is named by its class; so is one that is not an IndexBroken
        self.assertEqual(self._build(g.IndexBroken("")), "IndexBroken")
        self.assertEqual(self._build(RuntimeError("boom")), "RuntimeError")


class RelativePathFromInterpreterCodeBase(GuardCase):
    """T-6675: a relative path written from interpreter code is resolved in the folder the command runs in: a lane's
    relative write names the lane's file, the main checkout's names the main checkout's, and neither names the other."""

    def setUp(self):
        super().setUp()
        self.lane = os.path.join(self.repo + ".lanes", "T-0001")
        os.makedirs(self.lane, exist_ok=True)
        self.addCleanup(shutil.rmtree, self.repo + ".lanes", True)

    def _check(self, cwd, path="notes.txt"):
        ctx = g.Ctx(cwd=cwd, project_root=self.repo, home=self.home, foreman_home=self.fhome, scratch=["/tmp"],
                    allow=set(), task_id="T-0007")
        return g.check("Bash", {"command": f"python3 -I -c \"open('{path}','w').write('x')\""}, ctx)

    def test_relative_path_from_interpreter_code_base(self):
        for cwd, own, other in ((self.lane, self.lane, self.repo), (self.repo, self.repo, self.lane)):
            with self.subTest(cwd=cwd):
                self.assertIsNone(self._check(cwd), "a file in the command's own folder is no refusal")
                # a state file, by its path from this folder: read from the other one (a level up or down) it names no state
                state = os.path.join(self.fhome, "state", "notes.json")
                blk = self._check(cwd, os.path.relpath(state, own))
                self.assertIsNotNone(blk, "the relative path is read from the folder the command runs in")
                self.assertIn("notes.json", blk.detail + g.message(blk, self.ctx()))
                self.assertIsNone(self._check(cwd, os.path.relpath(state, other)))
