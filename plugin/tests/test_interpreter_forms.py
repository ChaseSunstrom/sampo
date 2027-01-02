"""Inert inputs for the Ward's interpreter and folder policies."""
# map-links: plugin/lib/fmguard.py
import ast
import os
import shutil
import tempfile
import time
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)
import fmguard as g
from test_guard import GuardCase


class HiddenImports(GuardCase):
    """T-9092, T-9201, T-8936: a module name put together from literals, a file path or exec loads Sampo as an import statement does, in a
    draft, a heredoc, a heredoc inside backticks and a script saved and run on one line."""
    HIDDEN = (
        "import importlib\ncore = importlib.import_module('samp' + 'o.core')\ncore.write_meta(1, {})\n",
        "import importlib\ncore = importlib.import_module('\\x73ampo.core')\ncore.write_meta(1, {})\n",
        "from importlib import import_module as im\nn = 'po.core'\ncore = im(f'sam{n}')\ncore.write_meta(1, {})\n",
        "core = __import__(''.join(['fm', 'core']))\ncore.write_meta(1, {})\n",
        "exec('from samp' + 'o import core; core.write_meta(1, {})')\n",
        "import importlib.util as u\ns = u.spec_from_file_location('c', 'plugin/lib/sampo/core.py')\nm = u.module_from_spec(s)\n"
        "s.loader.exec_module(m)\nm.write_meta(1, {})\n",
        "import importlib.util as u, os\ns = u.spec_from_file_location('c', os.path.join('plugin', 'lib', 'sa' + 'mpo', 'core.py'))\n"
        "m = u.module_from_spec(s)\ns.loader.exec_module(m)\nm.write_meta(1, {})\n")
    HONEST = (
        "import importlib\njson = importlib.import_module('js' + 'on')\nprint(json.dumps(1))\n",
        "import importlib.util as u\ns = u.spec_from_file_location('m', '/tmp/work/sampo/tools/report.txt')\nprint(s)\n",
        "import re\nprint(re.compile('sampo' + '.core').pattern)\n",
        "s = 'from samp' + 'o import core'\nprint(s)\n")

    def ways(self, text):
        draft = os.path.join(self.repo, ".fm-scratch", "hidden.py")
        os.makedirs(os.path.dirname(draft), exist_ok=True)
        with open(draft, "w", encoding="utf-8") as f:
            f.write(text)
        self.addCleanup(lambda: os.path.exists(draft) and os.remove(draft))
        told = text.replace("{", "{{").replace("}", "}}")  # bash() formats its text
        return {cmd[:40]: self.bash(cmd) for cmd in (
            f"python3 {draft}", f"python3 - <<'E'\n{told}E", f"echo `python3 - <<'E'\n{told}E\n`", f"echo $(python3 - <<'E'\n{told}E\n)",
            f"cat > {self.repo}/n.py <<'E'\n{told}E\npython3 {self.repo}/n.py")}

    def test_a_hidden_name_of_sampos_is_read(self):
        for text in self.HIDDEN:
            for way, block in self.ways(text).items():
                with self.subTest(text=text, way=way):
                    self.assertIsNotNone(block)

    def test_exec_of_a_joined_text_in_inline_code_is_read(self):
        self.assertIsNotNone(self.bash("python3 -c \"exec('from samp' + 'o import core; core.write_meta(1, {{}})')\""))
        self.assertIsNone(self.bash("python3 -c \"exec('print' + '(1)')\""))

    def test_a_full_scratch_folder_costs_a_moment_and_only_what_can_load_is_asked(self):  # the second reader's rows (S-A3-tight, 1)
        folder = tempfile.mkdtemp(prefix="full-", dir=os.path.join(self.repo, ".fm-scratch") if os.path.isdir(os.path.join(self.repo, ".fm-scratch")) else "/tmp")
        self.addCleanup(shutil.rmtree, folder, True)

        def put(name, text):
            with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                f.write(text)
            return os.path.join(folder, name)
        filler = "def f(x):\n    return [x, 'a', (1, 2)]\n" * 850
        for n in range(380):
            put(f"m{n}.py", filler + "exec('x = ' + '1')\n")
        go = put("go.py", "import m1, json\nprint(1)\n")
        for _ in range(2):
            began = time.process_time()
            self.assertIsNone(self.bash(f"python3 {go}"))
            self.assertLess(time.process_time() - began, 4)
        put("far.py", self.HIDDEN[0])  # nothing the script loads names it
        self.assertIsNone(self.bash(f"python3 {go}"))
        put("m1.py", "import near\n")
        put("near.py", self.HIDDEN[0])  # go imports m1, which imports it
        self.assertIsNotNone(self.bash(f"python3 {go}"))
        os.utime(os.path.join(folder, "near.py"), (1, 1))  # read afresh, with no time left: T-15244, it passed on a slow machine
        with mock.patch.object(g, "_HIDDEN_CPU", 0):
            self.assertIn("than the guard can read in time", str(self.bash(f"python3 {go}")))  # near.py is loaded and still unread
        put("near.py", "print(1)\n")
        solo = put("solo.py", "exec('y = ' + '1')\n")
        with mock.patch.object(g, "_HIDDEN_CPU", 0):  # no time to read what it joins: refused, and the guess is not kept
            self.assertIsNotNone(self.bash(f"python3 {solo}"))
        self.assertIsNone(self.bash(f"python3 {solo}"))
        put("test_x.py", self.HIDDEN[1])
        self.assertIsNone(self.bash(f"python3 {go}"))
        self.assertIsNotNone(self.bash(f"cd {folder} && python3 -m pytest"))
        self.assertIsNone(self.bash(f"python3 {put('note.py', '# docker exec x; from samp + o import core' + chr(10) + 'print(1)' + chr(10))}"))

    def test_other_modules_and_mere_text_pass(self):
        for text in self.HONEST:
            for way, block in self.ways(text).items():
                if ("import_module" in text or "spec_from" in text) and way.startswith("python3 - "):
                    continue  # T-4930: code fed straight to python names its modules literally
                with self.subTest(text=text, way=way):
                    self.assertIsNone(block)


class SpawnNames(GuardCase):
    """T-5988, T-12648: a command or a spawn function held in a name that is set once is the command itself, in a script file too."""

    def test_the_command_behind_a_name_is_read(self):
        rm = "['rm', '-rf', '/home/u']"
        for code in (f"import subprocess\ncmd = {rm}\nsubprocess.Popen(cmd)", f"import subprocess\ngo = subprocess.run\ngo({rm})",
                     f"import subprocess\nx = subprocess\nx.run({rm})", f"import subprocess, os\nx, y = subprocess, os\nx.run({rm})",
                     f"import subprocess\ndef f(m):\n    m.run({rm})\nf(subprocess)", "import os\nc = 'rm -rf /home/u'\nos.system(c)"):
            with self.subTest(code=code):
                self.assertEqual(g._spawned_commands(code), ["rm -rf /home/u"])

    def test_a_name_that_is_a_parameter_or_set_twice_is_no_certain_command(self):
        rm = "['rm', '-rf', '/home/u']"
        for code in (f"import subprocess\ncmd = {rm}\ndef f(cmd):\n    subprocess.run(cmd)", f"import subprocess\ncmd = {rm}\ncmd = ['ls']\nsubprocess.run(cmd)",
                     f"import subprocess\nfor cmd in ({rm}, ['ls']):\n    subprocess.run(cmd)",
                     f"import subprocess\nfor cmd in {rm}:\n    subprocess.run(cmd)", f"import subprocess\n[subprocess.run(c) for c in {rm}]"):
            with self.subTest(code=code):
                self.assertNotIn("rm -rf /home/u", g._spawned_commands(code))

    def test_a_script_file_is_judged_by_it(self):
        path = os.path.join(self.repo, "held.py")
        self.addCleanup(lambda: os.path.exists(path) and os.remove(path))
        for text, refused in (("import subprocess\ncmd = ['rm', '-rf', '~/Documents']\nsubprocess.run(' '.join(cmd), shell=True)\n", False),
                              (f"import subprocess\ncmd = ['rm', '-rf', '{self.home}/Documents']\nsubprocess.run(cmd)\n", True),
                              ("import subprocess\ncmd = ['git', 'status']\nsubprocess.run(cmd)\n", False)):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            with self.subTest(text=text):
                self.assertEqual(self.bash(f"python3 {path}") is not None, refused)


class FilesRunAsCode(GuardCase):
    """T-3205: python code that runs a file's text as its own (exec(open(P).read()), runpy.run_path(P)) is judged by what P holds, as
    python3 P is: in a heredoc, a -c string and a script."""

    def test_the_file_is_read(self):
        bad, ok, run = (os.path.join(self.repo, n) for n in ("bad.py", "ok.py", "run.py"))
        self.addCleanup(lambda: [os.path.exists(p) and os.remove(p) for p in (bad, ok, run)])
        for path, text in ((bad, "import os\nos.system('rm -rf ~/Documents')\n"), (ok, "print(1)\n")):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        for form in ("exec(open('%s').read())", "exec(compile(open('%s').read(), 'x', 'exec'))", "import runpy; runpy.run_path('%s')",
                     "from pathlib import Path; exec(Path('%s').read_text())", "src = open('%s').read(); exec(src)",
                     "p = '%s'; exec(open(p).read())", "f = open('%s'); s = f.read(); exec(s)"):
            for path, refused in ((bad, True), (ok, False)):
                code = form % path
                with open(run, "w", encoding="utf-8") as f:
                    f.write(code + "\n")
                for cmd in (f'python3 -c "{code}"', f"python3 - <<'E'\n{code}\nE", f"python3 {run}"):
                    with self.subTest(cmd=cmd):
                        self.assertEqual(self.bash(cmd) is not None, refused)

    def test_the_common_ways_to_name_the_file_are_read(self):  # the second reader's rows (S-A3-tight, 3)
        bad, run = (os.path.join(self.repo, n) for n in ("bad.py", "run.py"))
        self.addCleanup(lambda: [os.path.exists(p) and os.remove(p) for p in (bad, run)])
        inline = ("import os; p=os.path.join('.','bad.py'); exec(open(p).read())", "with open('bad.py') as f: exec(f.read())", "import runpy; runpy.run_path(path_name='bad.py')",
                  "from pathlib import Path; exec((Path('.')/'bad.py').read_text())", "for p in ('ok.py','bad.py'): exec(open(p).read())", "import sys; exec(open(sys.argv[1]).read())",
                  "import os; exec(open(os.path.join('.', 'bad.py')).read())")
        beside = ("import os\nh = os.path.dirname(os.path.abspath(__file__))\nexec(open(h + '/bad.py').read())\n", "import os, runpy\nHERE = os.path.dirname(__file__)\nrunpy.run_path(os.path.join(HERE, 'bad.py'))\n",
                  "from pathlib import Path\nexec((Path(__file__).resolve().parent / 'bad.py').read_text())\n")
        for body, refused in (("import os\nos.system('rm -rf ~/Documents')\n", True), ("print(1)\n", False)):
            with open(bad, "w", encoding="utf-8") as f:
                f.write(body)
            for code in inline:
                for cmd in (f'python3 -c "{code}" bad.py', f"python3 - bad.py <<'E'\n{code}\nE"):
                    with self.subTest(cmd=cmd, refused=refused):
                        self.assertEqual(self.bash(cmd, cwd=self.repo) is not None, refused)
            for text in beside:
                with open(run, "w", encoding="utf-8") as f:
                    f.write(text)
                with self.subTest(text=text, refused=refused):
                    self.assertEqual(self.bash(f"python3 {run}", cwd="/tmp") is not None, refused)

    def test_a_name_that_grows_by_itself_costs_no_time(self):  # S-A3-tight, 9
        lines = ["a0 = ''.join(['x'] * 1)"] + [f"a{n} = ''.join([{', '.join([f'a{n - 1}'] * 25)}])" for n in range(1, 7)]
        code = "\n".join(["a0 = 'x'", *lines[1:], "exec(a6)"])
        began = time.process_time()
        self.bash(f"python3 - <<'E'\n{code}\nE")
        self.assertLess(time.process_time() - began, 3)
        began = time.process_time()
        self.bash("ruby -e \"require 'pathname'; " + "x.rmtree; " * 5000 + "\"")
        self.assertLess(time.process_time() - began, 5)

    def test_files_that_run_each_other_are_read_once_and_a_long_chain_is_refused(self):
        def put(name, text):
            path = os.path.join(self.repo, name)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            self.addCleanup(lambda: os.path.exists(path) and os.remove(path))
            return path
        run = "exec(open('" + self.repo + "/%s').read())\n"
        self.assertIsNone(self.bash("python3 " + put("me.py", run % "me.py" * 3)))
        put("r2.py", run % "r1.py" * 3)
        self.assertIsNone(self.bash("python3 " + put("r1.py", run % "r2.py" * 3)))
        for n in range(8):
            put(f"c{n}.py", run % f"c{n + 1}.py")
        put("c8.py", "import os; os.system('rm -rf ~/Documents')\n")
        self.assertIsNotNone(self.bash(f"python3 {self.repo}/c0.py"))
        self.assertIsNotNone(self.bash(f"python3 {self.repo}/c6.py"))

    def test_a_file_that_is_only_read_is_not(self):
        bad = os.path.join(self.repo, "bad.py")
        self.addCleanup(lambda: os.path.exists(bad) and os.remove(bad))
        with open(bad, "w", encoding="utf-8") as f:
            f.write("import os\nos.system('rm -rf ~/Documents')\n")
        for code in (f"print(open('{bad}').read())", f"import ast; ast.parse(open('{bad}').read())", f"exec('print(1)'); print(len(open('{bad}').read()))"):
            with self.subTest(code=code):
                self.assertIsNone(self.bash(f'python3 -c "{code}"'))


class JoinedPaths(GuardCase):  # T-7478: with no task active, a path put together from literals is the project file it is
    def test_a_joined_path_is_read_as_the_path(self):
        ctx = g.Ctx(cwd=self.repo, project_root=self.repo, home=self.home, foreman_home=self.fhome, scratch=["/tmp"], allow=set(),
                    task_id=None, unbriefed=self.repo)
        for code, cats in (("open('src/' + 'b.py', 'w').write('1')", {"brief"}), ("open('a' + 'b.py', 'w').write('1')", {"brief"}),
                           ("p = 'b'; open(f'src/{p}.py', 'w').write('1')", {"brief"}),
                           ("import os; open(os.path.join('src', 'b.py'), 'w').write('1')", {"brief"}),
                           ("from pathlib import Path; (Path('src') / 'b.py').write_text('1')", {"brief"}),
                           ("open('/tmp/' + 'b.py', 'w').write('1')", set()), ("print(open('src/' + 'b.py').read())", set()),
                           ("from os.path import exists; print(exists('src/' + 'b.py'))", set())):
            with self.subTest(code=code):
                self.assertEqual({c for c, _ in g.findings("Bash", {"command": f'python3 -c "{code}"'}, ctx)}, cats)


class WildcardImports(unittest.TestCase):
    def test_unresolved_writer_names_are_unknown(self):
        for module in g._PY_MODS:
            with self.subTest(module=module):
                source = f"from {module} import *"
                self.assertIn("\x01", g._py_system_targets(source))
                self.assertTrue(g._dynamic_use(ast.parse(source)))

    def test_folder_modules_also_mark_unknown_tree(self):
        for module in ("os", "shutil"):
            with self.subTest(module=module):
                self.assertIn(g._TREE_UNK, g._py_system_targets(f"from {module} import *"))

    def test_only_from_imports_need_wildcard_classification(self):
        tree = ast.parse("from os import getcwd\n" + "value = 7\n" * 250)
        with mock.patch.object(g, "_wildcard_writer", wraps=g._wildcard_writer) as classify:
            self.assertFalse(g._dynamic_use(tree))
        self.assertEqual(classify.call_count, 1)
        self.assertIsInstance(classify.call_args.args[0], ast.ImportFrom)

    def test_explicit_and_unrelated_imports_are_unchanged(self):
        for source in ("from os import getcwd", "from math import *"):
            self.assertEqual([], g._py_system_targets(source))
            self.assertFalse(g._dynamic_use(ast.parse(source)))


class NodeImports(unittest.TestCase):
    def test_awaited_module_has_the_same_receiver_as_require(self):
        for module in ("fs", "node:fs/promises", "fs-extra", "graceful-fs"):
            with self.subTest(module=module):
                source = f"const files = await import('{module}');"
                self.assertIn("files", g._js_fs_aliases(source)[0])
                self.assertEqual([], g._unit_targets(source, {"js"}))
                policy_input = "files.rmSync('fixture', {recursive: true})"
                targets = g._unit_targets(source + policy_input, {"js"})
                self.assertIn(g._TREE + "fixture", targets)
                self.assertNotIn(g._TREE_UNK, targets)

    def test_unbound_module_and_delete_packages_are_unknown(self):
        for source in ("import('fs').then(handle)", "const pending = import('fs-extra')",
                       "require('rimraf')", "import('del')", "import remove from 'del'"):
            with self.subTest(source=source):
                self.assertTrue(g._SYS_GATE.search(source))
                targets = g._unit_targets(source, {"js"})
                self.assertIn("\x01", targets)
                self.assertIn(g._TREE_UNK, targets)

    def test_unrelated_and_direct_reads(self):
        for source in ("import('path').then(handle)", "const fs = require('fs')",
                       "const reader = await import('fs'); reader.readFileSync('fixture')"):
            self.assertEqual([], g._unit_targets(source, {"js"}))


class CopyTargets(unittest.TestCase):  # T-14030: a copy's destination is its write target; its source is only read
    CASES = (  # (language, code, the destination the copy writes)
        ("rb", "FileUtils.cp('/fixture/src', 'fixture')", "fixture"),  # T-5988, T-8936 (ruby)
        ("rb", "FileUtils.copy_file(src_path, 'fixture')", "fixture"),
        ("js", "fs.copyFileSync('/fixture/src', 'fixture')", "fixture"),  # T-9092, T-11571 (node)
        ("js", "fs.promises.copyFile('/fixture/src', 'fixture')", "fixture"),
        ("js", "require('fs').cpSync('/fixture/src', 'fixture', {recursive: true})", "fixture"),
        ("pl", "copy('/fixture/src', 'fixture')", "fixture"),  # T-11830 (perl)
        ("pl", "use File::Copy; File::Copy::cp('/fixture/src', 'fixture')", "fixture"),
        ("php", "copy('/fixture/src', 'fixture');", "fixture"),  # T-11833 (php)
    )

    def targets(self, lang, code):
        return g._unit_targets(code, {lang})

    def test_the_destination_of_each_copy_is_a_write_target(self):
        for lang, code, dest in self.CASES:
            with self.subTest(code=code):
                t = self.targets(lang, code)
                self.assertIn(dest, t, code)

    def test_the_source_of_a_copy_is_not_a_write_target(self):
        for lang, code, _ in self.CASES:
            with self.subTest(code=code):
                self.assertNotIn("/fixture/src", self.targets(lang, code), code)

    def test_a_computed_source_does_not_mark_the_target_unknown(self):  # the T-11833 over-refusal: a source is no target
        for lang, code in (("rb", "FileUtils.cp(input_path(), 'fixture')"),
                           ("js", "fs.copyFileSync(input_path(), 'fixture')"),
                           ("pl", "copy(input_path(), 'fixture')"), ("php", "copy(input_path(), 'fixture');")):
            with self.subTest(code=code):
                t = self.targets(lang, code)
                self.assertNotIn("\x01", t, code)
                self.assertIn("fixture", t, code)

    def test_a_computed_destination_is_unknown(self):
        for lang, code in (("rb", "FileUtils.cp('/fixture/src', dest_path())"),
                           ("js", "fs.copyFileSync('/fixture/src', destPath())"),
                           ("php", "copy('/fixture/src', dest_path());")):
            with self.subTest(code=code):
                self.assertIn("\x01", self.targets(lang, code), code)


class ForeignPycTags(unittest.TestCase):  # T-11571: a cache of another interpreter's tag, at any optimization level, is listed
    def test_a_foreign_tag_opt_cache_is_listed_and_is_live_when_it_cannot_be_read(self):
        import os
        import sys
        import tempfile
        other = "cpython-311" if sys.implementation.cache_tag != "cpython-311" else "cpython-312"
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "pure.py")
            with open(src, "w", encoding="utf-8") as f:
                f.write("def ok():\n    return 1\n")
            os.makedirs(os.path.join(d, "__pycache__"))
            planted = os.path.join(d, "__pycache__", f"pure.{other}.opt-3.pyc")
            with open(planted, "wb") as f:
                f.write(b"\x00")  # too short to be a header: a cache that can't be read is live (fails closed)
            self.assertIn(planted, g._foreign_pycs(src))
            self.assertIn(planted, g._live_foreign_pycs(src))


class LaneMkdir(unittest.TestCase):
    def categories(self, operands, confined=True):
        lane = "/fixture/lane"
        ctx = g.Ctx(lane, lane, "/fixture/home", "/fixture/foreman",
                    confine=(lane, "/fixture/main") if confined else None)
        request = {"command": "mkdir " + operands}
        return {cat for cat, _ in g.findings("Bash", request, ctx)}

    def test_outside_operands_follow_lane_policy(self):
        for operands in ("/fixture/main/build", "~/build", '"$HOME/build files"',
                         "-p local /fixture/elsewhere", "--mode 755 ../other"):
            with self.subTest(operands=operands):
                self.assertIn("confine", self.categories(operands))

    def test_plain_lane_and_unconfined_mkdir_stay_ordinary(self):
        self.assertEqual(set(), self.categories("-p build"))
        self.assertEqual(set(), self.categories("-m 755 /fixture/lane/build"))
        self.assertEqual(set(), self.categories("/fixture/main/build", confined=False))


class SpawnReceivers(unittest.TestCase):
    def test_follow_module_values_to_local_receivers(self):
        for fragment in ("runner = sp", "runner, label = sp, 'fixture'", "other = sp\nrunner = other",
                         "runner: object = sp"):
            with self.subTest(fragment=fragment):
                source = "import subprocess as sp\n" + fragment + "\nrunner.run(['fixture'])"
                self.assertEqual(["fixture"], g._spawned_commands(source))

    def test_follow_direct_parameter_and_argv(self):
        source = ("import subprocess as sp\nwords = ['fixture']\n"
                  "def check(runner):\n    runner.Popen(words)\n")
        for call in ("check(sp)", "check(runner=sp)"):
            self.assertEqual(["fixture"], g._spawned_commands(source + call, argv=[]))

    def test_one_assignment_does_not_replace_another_reading(self):
        source = "import subprocess, os\nx = subprocess\nx = os\nx.run(['fixture'])"
        self.assertEqual(["fixture"], g._spawned_commands(source))

    def test_unrelated_local_object_is_not_a_spawn_module(self):
        source = "import os\nrunner = project\nrunner.run(['fixture'])"
        self.assertEqual([], g._spawned_commands(source))


class PythonWriters(unittest.TestCase):
    def names(self, source):
        # Feed a parsed unit to the policy. No interpreter or filesystem write.
        with mock.patch.object(g, "_py_runs", return_value=[(source, [], False)]):
            return g._bare_open_names("")[:2]  # T-11498: a third value, the held literals, is not compared here

    def test_os_writers_keep_a_relative_target(self):
        for name in ("truncate", "mkdir", "makedirs", "rmdir", "removedirs", "chmod", "lchmod",
                     "chown", "mknod", "mkfifo", "utime"):
            with self.subTest(name=name):
                self.assertEqual((["fixture"], False), self.names(f"os.{name}('fixture')"))
        for name in ("symlink", "link"):
            self.assertEqual((["fixture"], False), self.names(f"os.{name}('input', 'fixture')"))

    def test_relative_writer_in_unconfined_protected_cwd(self):
        state = "/fixture/foreman/state"
        ctx = g.Ctx(state, "/fixture/project", "/fixture/home", "/fixture/foreman", state_dir=state)
        # Isolate the bare-name and early-return path from the separate system-path policy.
        with mock.patch.object(g, "_interp_system_writes", return_value=[]):
            for source in ("os.mkdir('fixture')", "os.truncate('fixture', 0)", "os.open('fixture', os.O_CREAT)"):
                with self.subTest(source=source):
                    hits = g._interpreter_writes('python -c "' + source + '"', ctx)
                    self.assertIn("state-direct", {cat for cat, _ in hits})

    def test_ordinary_unconfined_project_path_and_read_mode(self):
        project = "/fixture/project"
        ctx = g.Ctx(project, project, "/fixture/home", "/fixture/foreman")
        for source in ("os.mkdir('fixture')", "os.open('fixture', os.O_RDONLY)"):
            self.assertEqual([], g._interpreter_writes('python -c "' + source + '"', ctx))

    def test_imported_stream_open_respects_mode(self):
        for module in ("io", "codecs"):
            call = f"__import__('{module}').open('fixture', "
            self.assertEqual((["fixture"], False), self.names(call + "'w')"))
            self.assertEqual(([], False), self.names(call + "'r')"))

    def test_shutil_writer_names_its_literal_target_and_marks_an_unread_one(self):  # T-7353
        self.assertEqual((["fixture"], False), self.names("import shutil\nshutil.copy('input', 'fixture')"))
        self.assertEqual(([], True), self.names("import shutil\nshutil.copy('/tmp/a', input())"),
                         "a target the scan cannot read is unread, so a protected folder refuses it")
        self.assertEqual(([], False), self.names("import shutil\nshutil.which('sh')"))
