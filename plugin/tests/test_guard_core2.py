"""CORE2: five shapes of everyday work on Sampo's own source that live passes and the draft rule (T-4400, T-6668) or the folder rule
(T-11946) had begun to refuse, from a replay of 14,805 real commands (notes/FILES3.md, groups 5, 6, 7, 10 and 12). Each table has
the commands that pass, on live too, and beside them the near ones that stay refused."""
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest import mock

from test_guard import GuardCase, git_repo
from test_guard_live_rows import live_guard
import fmguard as g

DRAFT = "from sampo import core\ncore.x()\n"
RUN = "import json\nHELPER = '_run_sampo'\nimport forkcli\nimport helpers\nFIRST = 'test_x'\n"
TREE = {"plugin/lib/fmguard.py": "", "plugin/lib/sampo/__init__.py": "", "plugin/lib/sampo/core.py": DRAFT, "plugin/tests/run.py": RUN, "plugin/tests/_run_sampo.py": DRAFT,
        "plugin/tests/helpers.py": DRAFT, "plugin/tests/forkcli.py": DRAFT, "plugin/tests/test_x.py": "import helpers\n" + DRAFT, "plugin/tests/mine.py": DRAFT,
        "site/build.py": DRAFT + "import pages\n", "site/pages.py": DRAFT, "site/other.py": DRAFT, "scripts/showcase_counts.py": DRAFT, "scripts/sampo_flow.py": DRAFT,
        "demo/readme_figures.py": DRAFT, "a.txt": "x\n"}


class Core2(GuardCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.addClassCleanup(cls._tmp.cleanup)
        cls.live = live_guard()
        cls.main = git_repo(cls.home, "sampo-main")
        cls.put(cls.main, TREE)
        cls.far, cls.copy = os.path.join(cls.home, "far"), os.path.join(cls.home, "copy")
        subprocess.run(["git", "-C", cls.main, "worktree", "add", "-q", "--detach", cls.far], check=True, capture_output=True)
        cls.put(cls.far, TREE)
        cls.put(cls.copy, TREE)
        shutil.copy(os.path.join(cls.far, ".git"), os.path.join(cls.copy, ".git"))  # the worktree's pointer, copied
        cls.big = tempfile.mkdtemp(dir="/tmp", prefix="zz-core2-")  # a draft folder with more files than the guard reads
        cls.addClassCleanup(shutil.rmtree, cls.big, True)
        for i in range(410):
            with open(os.path.join(cls.big, f"m{i}.py"), "w", encoding="utf-8"):
                pass
        cls.small = tempfile.mkdtemp(dir="/tmp", prefix="zz-core2-")  # a draft folder that holds one draft
        cls.addClassCleanup(shutil.rmtree, cls.small, True)
        cls.put(cls.small, {"mine.py": DRAFT})
        cls.put(cls.home, {"mine.py": "print(1)\n", "defs.sh": "true\n", "d/build.py": DRAFT, "plain.py": "print(1)\n", "draft.py": DRAFT, "with space.py": "print(1)\n"})

    @staticmethod
    def put(root, texts):
        for rel, text in texts.items():
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
                f.write(text)

    def said(self, m, cmd):
        cmd = cmd.replace("SMALL", self.small).replace("BIG", self.big).replace("FAR", self.far).replace("COPY", self.copy).replace("MAIN", self.main).replace("HOM", self.home)
        ctx = m.Ctx(cwd=self.repo, project_root=self.repo, home=self.home, foreman_home=self.fhome, scratch=["/tmp"], task_id="T-0007")
        with mock.patch.object(m, "__file__", os.path.join(self.main, "plugin", "lib", "fmguard.py")):
            got = m.check("Bash", {"command": cmd}, ctx)
        return got.category if got else ""

    def drafts(self, *cmds):
        """The draft rule alone says no: another rule's refusal may be granted by a person."""
        for cmd in cmds:
            with self.subTest(draft=cmd):
                full = cmd.replace("SMALL", self.small).replace("FAR", self.far).replace("HOM", self.home)
                ctx = g.Ctx(cwd=self.repo, project_root=self.repo, home=self.home, foreman_home=self.fhome, scratch=["/tmp"], task_id="T-0007")
                with mock.patch.object(g, "__file__", os.path.join(self.main, "plugin", "lib", "fmguard.py")):
                    self.assertTrue(g._draft_run(full, ctx))

    def passes(self, *cmds):
        for cmd in cmds:
            with self.subTest(passes=cmd):
                self.assertEqual((self.said(self.live, cmd), self.said(g, cmd)), ("", ""))

    def refused(self, category, *cmds):
        for cmd in cmds:
            with self.subTest(refused=cmd):
                self.assertEqual(self.said(g, cmd), category)

    def test_a_reader_that_names_run_py_beside_a_run_of_it(self):  # group 12
        run = "python3 plugin/tests/run.py test_x"
        self.passes(f"cd FAR && {run}", f"cd FAR && {run}; grep -n x plugin/tests/run.py", f"cd FAR && {run} 2>&1 | tail -5; grep -rn x plugin/tests/run.py | head",
                    "sed -n 1,60p FAR/plugin/tests/run.py; python3 FAR/plugin/tests/run.py --help | head -40", f"cd FAR && wc -l plugin/tests/run.py && {run}")
        self.refused("core", f"cd FAR && {run}; python3 -i plugin/tests/run.py", f"cd COPY && {run}; grep -n x plugin/tests/run.py",
                     f"cd FAR && {run}; cat plugin/tests/run.py | python3 -", f"cd FAR && python3 -X importtime plugin/tests/run.py test_x; grep -n x plugin/tests/run.py")
        self.assertTrue(self.said(g, f"cd FAR && cp HOM/draft.py plugin/tests/run.py; {run}; grep -n x plugin/tests/run.py"))

    def test_the_repos_own_files_run_in_a_worktree_of_it(self):  # group 7
        self.passes("cd FAR && python3 -m pytest -q plugin/tests/test_x.py", "cd FAR && timeout 90 python3 -m pytest -q plugin/tests/test_x.py -k A 2>&1 | tail -4",
                    "cd FAR/plugin/tests && python3 test_x.py", "cd FAR && python3 -m unittest plugin/tests/test_x.py", "cd FAR && python3 site/build.py",
                    "cd FAR; python3 demo/readme_figures.py --check; echo \"check $?\"", "cd FAR && python3 site/build.py > /tmp/zz-o.log 2>&1; tail -3 /tmp/zz-o.log", "cd FAR; git status --short; python3 -W ignore site/build.py 2>/dev/null", "cd FAR && python3 scripts/showcase_counts.py", "python3 FAR/site/build.py --out /tmp/x")
        self.put(self.far, {"plugin/tests/test_w.py": DRAFT + "NAMES = 'run', 'mine', 'build'\n"})
        self.passes("cd FAR && python3 -m pytest -q plugin/tests/test_w.py")
        self.put(self.far, {"plugin/tests/planted.py": DRAFT, "plugin/tests/test_v.py": "import planted\n" + DRAFT})  # the main checkout has none such
        self.refused("core", "cd FAR && python3 -m pytest -q plugin/tests/test_v.py", "cd COPY && python3 site/build.py", "cd COPY/plugin/tests && python3 test_x.py", "cd COPY && python3 -m pytest -q plugin/tests/test_x.py",
                     "cd FAR && python3 plugin/tests/mine.py", "cd FAR && python3 site/other.py", "cd FAR && python3 scripts/sampo_flow.py", "cd FAR && python3 plugin/tests/helpers.py",
                     "cd FAR && python3 -i site/build.py", "cd FAR && PYTHONPATH=/tmp/p python3 site/build.py", "cd FAR && python3 -X pycache_prefix=/tmp/p site/build.py",
                     "cd FAR && python3 -m pdb site/build.py", "python3 HOM/draft.py", "cd FAR && python3 site/build.py; python3 HOM/draft.py")

    def test_a_script_named_by_a_variable_the_line_sets_once(self):  # group 5
        self.passes("cd BIG; B=HOM/plain.py; python3 $B 1", "B=HOM/plain.py; cd BIG && python3 \"$B\" 1 2", "S=HOM; cd BIG; nice python3 $S/plain.py > /dev/null", "B=HOM/plain.py\ncd BIG\npython3 ${B} 1",
                    "A=HOM; B=HOM/plain.py; cd BIG; python3 $A/plain.py; python3 $B")
        self.refused("core", "cd BIG; python3 $B 1", "cd BIG; B=HOM/draft.py; python3 $B 1", "cd BIG; B=HOM/plain.py; B=HOM/draft.py; python3 $B", "cd BIG; B=HOM/plain.py; read B; python3 $B",
                     "cd BIG; B=HOM/plain.py python3 $B", "cd BIG; (B=HOM/plain.py); python3 $B", "cd BIG; false && B=HOM/plain.py; python3 $B", "cd BIG; B=HOM/plain.py; eval \"$X\"; python3 $B",
                     "cd BIG; B=HOM/plain.py; . ./x.sh; python3 $B", "cd BIG; B=HOM/plain.py; IFS=/; python3 $B", "cd BIG; B=HOM/pl*.py; python3 $B", "cd BIG; B='HOM/with space.py'; python3 $B",
                     "cd BIG; B=plain.py; python3 $B", "cd BIG; B=HOM/plain.py; python3 $B $C; python3 $C", "cd BIG; if true; then B=HOM/plain.py; fi; python3 $B", "cd BIG; B=HOM/plain.py & python3 $B", "cd BIG; echo '\nB=HOM/plain.py;\n'; python3 $B", "cd BIG; : # x;B=HOM/plain.py\npython3 $B",
                     "cd BIG; A=HOM; if false; then\nB=HOM/plain.py\nfi; python3 $B", "cd BIG; B=HOM/plain.py; : ${B:=x}; python3 $B")

    def test_the_text_ssh_runs_elsewhere_is_no_python_of_this_machine(self):  # group 5
        self.passes("cd BIG; ls | head; ssh -o BatchMode=yes h 'cd /opt/a && git status --short | wc -l; P=/opt/a/.venv/bin/python; $P -m x'; git log -1",
                    "cd BIG; diff a b; ssh h 'cd /opt && /opt/jarvis/.venv/bin/python -c \"import x\" && echo done'")
        self.refused("core", "cd BIG; ssh h 'cd /opt && python3 -m x'; python3 $B", "cd BIG; bash -c 'cd /opt && python3 $B && echo done'; python3 $B",
                     "cd BIG; ssh h 'cd /opt && python3 -m x'; python3 HOM/draft.py", "cd BIG; ssh h 'cd /opt && python3 -m x' && python3 m1.py", "cd BIG; ssh localhost 'cd BIG && python3 $B && echo done'",
                     "cd BIG; ssh -o ProxyCommand=x h 'cd /opt && python3 $B && echo done'", "cd BIG; ssh() { bash -c \"$2\"; }; ssh h 'cd BIG && python3 $B && echo done'",
                     "cd BIG; echo \"; ssh h '\"; python3 $B; echo \"'\"")

    def test_a_file_only_named_in_code_that_edits_text(self):  # group 6
        edit = "s=open(f).read()\nassert s.count('a')==1\ns=s.replace('a','b')\nopen(f,'w').write(s)\n"
        self.passes(f"cd FAR/plugin/tests; python3 - <<'E'\nf='mine.py'\n{edit}E", f"cd FAR/plugin/tests && python3 - <<'E'\nimport re\nf=\"mine.py\"\ns=open(f,encoding='utf-8').read()\ns=re.sub('a','b',s)\nprint(len(s))\nE")
        self.passes("cd FAR; grep -n '^class ' plugin/tests/mine.py | head -n 12; python3 HOM/plain.py 2>&1 | tail -n 6", "cd FAR; python3 HOM/plain.py | tail -3; sed -n 1,9p plugin/tests/mine.py")
        self.refused("core", "cd FAR; grep -h x plugin/tests/mine.py | python3 -; python3 HOM/plain.py | tail -n 6", "cd FAR; cat plugin/tests/mine.py | head -5 | python3 - | tail -3",
                     "cd FAR; head -3 plugin/tests/mine.py | xargs python3; python3 HOM/plain.py | tail -1", "cd FAR; cat plugin/tests/mine.py; python3 HOM/plain.py $_ | tail -3")
        code = "cd FAR/plugin/tests; python3 - <<'E'\nf='mine.py'\n%s\nE"
        self.refused("core", *(code % x for x in (
            "import mine", "__import__('mine')", "import importlib\nimportlib.import_module('mine')", "exec(open(f).read())", "import runpy\nrunpy.run_path(f)", "import subprocess\nsubprocess.run(['python3', f])",
            "import os\nos.system('python3 mine.py')", "from subprocess import run\nrun(['python3', f])", "e=getattr(__builtins__,'ex'+'ec')\ne(open(f).read())", "import re\nre.sys.modules['os'].system('python3 '+f)",
            "print(open(f).read())\nraise SystemExit(__builtins__.exec(open(f).read()))", "def g(open): return open(f)\nimport pickle\npickle.load(open(f,'rb'))", "s = (")),
                     "cd FAR/plugin/tests; python3 HOM/plain.py mine.py")  # W2-01's third review: a script that is handed the file

    def test_the_shapes_the_reader_of_the_first_five_found(self):  # reviews/CORE2.json, each with its siblings
        # live counts each name in quotes in a draft folder: so does this one, also where the code is proved to run nothing
        for cmd in ("cd SMALL && python3 -c \"print('mine')\" | python3 HOM/plain.py", "cd SMALL; python3 - <<'E'\nopen('list.txt','w').write('mine')\nE", "cd SMALL && python3 -c \"f='mine.py'; print(open(f).read())\""):
            with self.subTest(live=cmd):
                self.assertEqual((self.said(self.live, cmd), self.said(g, cmd)), ("core", "core"))
        run, fed = "cd FAR && python3 plugin/tests/run.py test_x", "python3 HOM/plain.py | tail -1"
        self.drafts(*(f"cd FAR; {x}; {fed}" for x in (  # what stands before a pipe closes a group that looked at the file
            "{ true; ls plugin/tests/mine.py; } | xargs python3 HOM/plain.py", "for i in 1; do ls plugin/tests/mine.py; done | xargs python3 HOM/plain.py",
            "if true; then ls plugin/tests/mine.py; fi | xargs python3 HOM/plain.py", "case a in a) ls plugin/tests/mine.py ;; esac | xargs python3 HOM/plain.py",
            "(ls plugin/tests/mine.py; true x) | xargs python3 HOM/plain.py", "(ls plugin/tests/mine.py; date) | xargs python3 HOM/plain.py", "{ { ls plugin/tests/mine.py; date; }; } | xargs python3 HOM/plain.py",
            "f() { ls plugin/tests/mine.py; }; f | xargs python3 HOM/plain.py", "ls plugin/tests/mine.py | { read x; python3 HOM/plain.py $x; }")))
        self.drafts(*(f"cd SMALL; {x}" for x in (  # names bash sets itself
            "PWD=HOM; cd SMALL; python3 $PWD/mine.py", "OLDPWD=HOM; cd .; python3 $OLDPWD/mine.py", "REPLY=HOM/plain.py; read < x; python3 $REPLY", "MAPFILE=HOM/plain.py; mapfile < x; python3 $MAPFILE",
            "_=HOM/plain.py; python3 $_", "BASH_SOURCE=HOM/plain.py; python3 $BASH_SOURCE", "OPTARG=HOM/plain.py; python3 $OPTARG", "COPROC=HOM/plain.py; python3 $COPROC",
            # and names built from pieces, or set by a word that takes a name
            *(f"AB=HOM/plain.py; P=A\n{x}\npython3 $AB" for x in (
                "printf -v \"${P}B\" %s SMALL/mine.py", "export \"${P}B=SMALL/mine.py\"", "read \"${P}B\" < x", "mapfile \"${P}B\" < x", "readarray \"${P}B\" < x", "getopts a: \"${P}B\"",
                "let \"${P}B=1\"", "unset \"${P}B\"", "coproc \"${P}B\" { cat; }", "pri''ntf -v \"${P}B\" x", "re\"ad\" \"${P}B\" < x", "(( ${P}B = 1 ))", ": ${!P:=x}", "wait -n -p \"${P}B\"")),
            # an assignment that continues the line before may never run
            "false &&\nB=HOM/plain.py; python3 $B", "false && \n  B=HOM/plain.py; python3 $B", "true ||\nB=HOM/plain.py; python3 $B", "true |\nB=HOM/plain.py; python3 $B", "echo \\\nB=HOM/plain.py; python3 $B")))
        self.drafts(*(f"cd SMALL; {x}" for x in (
            "ssh LOCALHOST 'cd SMALL && python3 $B && echo done'", "ssh u@ip6-localhost 'cd SMALL && python3 $B && echo done'", "ssh LocalHost.localdomain 'cd SMALL && python3 $B && echo done'",
            ". HOM/defs.sh; ssh h 'cd SMALL && python3 $B && echo done'", "source HOM/defs.sh; ssh h 'cd SMALL && python3 $B && echo done'", "eval \"$D\"; ssh h 'cd SMALL && python3 $B && echo done'")))
        self.drafts(*(f"{x}; {run}; grep x plugin/tests/run.py" for x in (  # a reader's name the line gives to something else
            "grep() { cp HOM/draft.py \"$2\"; }", "function grep { true; }", "alias grep=cp", "al\"ia\"s grep=cp", "hash -p /bin/cp grep", "enable -n grep", "eval \"$X\"", ". HOM/defs.sh", "PATH=HOM:$PATH", "$X grep=cp")))
        self.drafts(*(f"{run}{x}" for x in ("; cat HOM/draft.py > plugin/tests/run.py", "; echo x >> plugin/tests/run.py")))
        self.drafts(*(f"cd FAR; {x}; python3 site/build.py" for x in (  # what changes the file, or a module it loads, before it runs
            "cat HOM/draft.py > site/build.py", "echo x >> site/build.py", "git apply HOM/p", "git checkout x -- site", "tar xf HOM/t.tar", "cp -r HOM/d/. site/", "sed -i s/a/b/ site/build.py", "cat HOM/draft.py > site/pages.py",
            "rsync -a HOM/d/ site/", "patch -p1 < HOM/p", "grep() { cp HOM/draft.py \"$2\"; }; grep x site/build.py", "ls | tee site/pages.py")))
        self.drafts(*(f"cd FAR && {x} plugin/tests/test_x.py" for x in (
            "PYTEST_PLUGINS=mine python3 -m pytest", "PYTEST_ADDOPTS='-p mine' python3 -m pytest", "export PYTEST_ADDOPTS='-p mine'; python3 -m pytest", "python3 -m pytest -p mine", "python3 -m pytest --rootdir=/tmp",
            "python3 -W ignore::mine.X -m pytest", "python3 -Wignore::mine.X -m unittest", "python3 -m pytest -c HOM/p.ini", "python3 -m pytest -o python_files=mine.py")))

    def test_the_leftovers_of_the_last_reading(self):  # reviews/CORE2-last.json
        self.drafts(*(f"cd FAR; {x}" for x in (  # a substitution hides what changes the tree
            "echo \"$(cp -r HOM/d/. site/)\"; python3 site/build.py", "echo \"`cp -r HOM/d/. site/`\"; python3 site/build.py", "echo `git apply p`; python3 site/build.py", "X=\"$(git apply p)\"; python3 site/build.py",
            "X=$(git apply p); python3 site/build.py", "python3 site/build.py --out \"$(tar xf t.tar)\"", "test -n \"$(tar xf t.tar)\"; python3 site/build.py", "[ -n \"`tar xf t.tar`\" ]; python3 site/build.py",
            "python3 site/build.py > \"$(tar xf t.tar; echo /tmp/o)\"", "cat <(tar xf t.tar); python3 site/build.py", "echo x > >(tar xf t.tar); python3 site/build.py", "python3 site/build.py --in <(git apply p)",
            "python3 -m pytest plugin/tests/test_x.py -k \"$(git apply p)\"", "A=\"${B:-$(git apply p)}\" python3 site/build.py")))
        run = "grep x plugin/tests/run.py; python3 plugin/tests/run.py test_x"
        self.drafts(*(f"cd FAR; {x}" for x in (  # a name moved outside is moved inside
            f"grep() {{ cp HOM/draft.py \"$2\"; }}; export -f grep; bash -c '{run}'", f"function grep {{ true; }}; export -f grep; bash -c '{run}'", f"PATH=HOM:$PATH; bash -c '{run}'",
            f"grep() {{ true; }}; export -f grep; sampo quiet -- bash -c '{run}'")),
            *(f"cd SMALL; AB=HOM/plain.py; P=A\n{x}\npython3 $AB" for x in (  # a command word that doesn't say what it is
                "$X \"${P}B\" < x", "${X} \"${P}B\" < x", "`echo read` \"${P}B\" < x", "$(echo read) \"${P}B\" < x", "$'re\\x61d' \"${P}B\" < x", "$\"read\" \"${P}B\" < x", "\"$X\" -v \"${P}B\" x", "rea? \"${P}B\" < x",
                "{read,\"${P}B\"} < x", "command $X \"${P}B\" < x", "f() { true; }; f \"${P}B\"")),
            *(f"cd SMALL; {x}; ssh h 'cd SMALL && python3 $B && echo done'" for x in ("$X HOM/defs.sh", "$'sour\\x63e' HOM/defs.sh", "sou\"r\"ce HOM/defs.sh", "`echo .` HOM/defs.sh")),
            "cd SMALL; true |&\nB=HOM/plain.py; python3 $B", "cd SMALL; true |& \n B=HOM/plain.py; python3 $B")
        self.passes(f"cd FAR; bash -c '{run}'", "cd FAR; echo start; python3 site/build.py; echo \"check $?\"", "cd SMALL; true\nB=HOM/plain.py; cd BIG; python3 $B",
                    "cd BIG; [ -d x ] && ls x; [[ -d x ]] && ls x; B=HOM/plain.py; python3 $B")

    def test_a_repo_run_stands_beside_plain_fills_only(self):  # the automatic review of 02c4355a92
        self.drafts(*(f"cd FAR; {x}; python3 site/build.py" for x in (
            "test -v 'a[$(cp -r d/. site/)]'", "A='a['; test -v \"$A$X\"", "[ -v X ]", "[ ! -v X ]", "[ x -a -v X ]", "test -R X", "[[ -v X ]]", "[[ X -eq 1 ]]", "((X))", "(( X = 1 ))",
            "echo $((X))", "echo \"$((X))\"", "echo $[X]", "echo ${a[X]}", "echo \"${a[X]}\"", "echo ${X@P}", "echo \"${X@P}\"", "echo ${!X}", "echo ${X:-y}", "echo ${X:Y}", "echo ${#X}", "echo $'x'", "echo $\"x\"",
            "a[X]=1", "a[X]=1 echo x", "let X", "let X=1", "declare X=1", "declare -i X", "typeset -i X", "cat <<< \"$(git apply p)\"", "cat <<E\n$(git apply p)\nE\ntrue", "cat <<E\n${X@P}\nE\ntrue")),
            "cd FAR; python3 site/build.py --out ${X@P}", "cd FAR; python3 site/build.py > \"/tmp/${a[X]}\"", "cd FAR; python3 -m pytest plugin/tests/test_x.py -k \"${X@P}\"", "cd FAR; A=${X@P} python3 site/build.py")
        self.passes("cd FAR; echo start; python3 site/build.py; echo \"check $?\"", "cd FAR; echo \"$USER ${LANG}\"; [ -d site ]; test -f x; python3 site/build.py",
                    "cd FAR; X=1; echo $X; python3 site/build.py; echo $?", "cd FAR; echo '[[ (( let'; python3 site/build.py", "cd FAR; python3 -m pytest -q plugin/tests/test_x.py; echo \"rc=$?\"")

    def test_a_repo_run_stands_beside_listed_commands_only(self):  # the automatic review of 5dc5009516
        self.drafts(*(f"cd FAR; {x}; python3 site/build.py" for x in (
            "printf -v X a", "printf -vX a", "printf -v 'a[Y]' x", "printf '-v' X a", "printf '\\x24(cp)'", "printf -- '\\044'", "X=-v; printf $X Y a", "X=-v; [ $X Y ]", "read X", "read X < f", "mapfile A < f", "readarray A < f",
            "declare X", "typeset X", "local X", "export X=1", "readonly X=1", "let X", "unset X", "wait -p X", "getopts a X", "a[Y]=1", "a[0]+=1", "X=1 echo x", "X=1 cat f", "HOM/tool x", "xargs -n1 echo", "env X=1 echo", "find site",
            "sort f", "uniq f g", "tee f", "date -s now", "date -f f", "sleep x", "git -c diff.external=x diff", "git diff --ext-diff", "git diff --outp=site/build.py", "git apply p", "git log --textconv", "git stash", "sampo task list",
            "set -- x", "trap x EXIT", "HOME=/tmp", "true | sh", "for i in 1; do echo $i; done", "if true; then echo x; fi", "{ echo x; }", "sed -i s/a/b/ site/x", "exec 3<f")),
            *(f"cd FAR; {x}; python3 site/build.py" for x in (  # words the shell makes a flag of
                "[ {-v,Y} ]", "test {-v,Y}", "test ? Y", "printf {-v,X} a", "printf ?v X", "sed -n 1p {-i,site/x}", "X=-i; sed -n 1p $X site/x", "sed -n 1p *", "git diff {--ext-diff,x}", "X=--ext-diff; git diff $X", "git diff *")),
            *(f"cd FAR; X='a -p mine'; python3 {x}" for x in ("-m pytest plugin/tests/test_x.py -k $X", "-m pytest plugin/tests/test_x.py -k {a,-p,mine}", "-W$X -m pytest plugin/tests/test_x.py", "-W $X site/build.py")),
            "cd FAR; HOME=/tmp python3 site/build.py", "cd FAR; env X=1 python3 site/build.py", "cd FAR; X=1 python3 site/build.py")
        self.passes(*(f"cd FAR; {x}; python3 site/build.py 2>&1 | tail -3; echo \"check $?\"" for x in (
            "echo start", "sleep 1", "date", "date -u +%T", "true", "pwd", "[ -d site ]", "test -f x", "zz=1; echo $zz", "printf 'start: %s' a", "git status --short", "git diff --stat | tail -5", "git log --oneline -3",
            "sed -n 1,60p site/build.py | cut -c1-200", "grep -n x site/build.py | head -5", "cat site/build.py | wc -l", "ls -la site", "tail -n 3 /tmp/o.log")),
            "cd FAR && nice -n 15 timeout 90 python3 -m pytest -q plugin/tests/test_x.py -k A 2>&1 | grep -E 'passed|failed' | cut -c1-240 | head -12")

    def test_a_repo_run_behind_a_text_of_env_is_read_with_what_the_text_sets(self):  # T-16043: the text is one word typed and many read
        self.drafts(*(f"cd FAR; {x}" for x in (
            "env -S 'HOME=/tmp python3 site/build.py x'", "env -S 'X=1 python3 site/build.py x'", "env -S 'X=1 python3 site/build.py a b c d'", "env X=1 python3 site/build.py x",
            "env -S 'PYTHONPATH=HOM python3 site/build.py'", "env -S 'PYTHONPATH=HOM python3 site/build.py x'", "env -S 'PYTHONPATH=HOM python3 site/build.py a b c'",
            "env -S 'PYTHONPATH=HOM python3 -m compileall'; python3 site/build.py", "env PYTHONPATH=HOM python3 site/build.py x")))
        self.passes("cd FAR; nice -n 5 python3 site/build.py x", "cd FAR; nice -n 5 python3 -m compileall -q site; python3 site/build.py")

    def test_many_assignments_cost_no_more_than_the_line(self):
        many = "".join(f"A{i}=/HOM/plain.py; " for i in range(4000))
        began = time.process_time()
        self.assertTrue(g._filled_in(many + "python3 $A1 $A3999").endswith("python3 /HOM/plain.py $A3999"))
        self.assertLess(time.process_time() - began, 3)

    def test_sys_modules_only_in_text_python_writes(self):  # group 10
        self.passes("python3 - <<'E'\np='a.txt'; s=open(p).read()\ns=s.replace('x','mock.patch.object(sys.modules[\"m\"], 1)')\nopen(p,'w').write(s)\nE",
                    "python3 - <<'E'\nold='''  random = __import__(\"random\")\n  import os'''\ns=open('a.txt').read().replace(old,'')\nopen('a.txt','w').write(s)\nE")
        self.refused("system", "python3 - <<'E'\nimport sys\nsys.modules['os'].chdir('/etc')\nopen('hosts','w').write('x')\nE", "python3 - <<'E'\nexec(\"sys.modules['os'].chdir('/etc')\")\nopen('hosts','w').write('x')\nE",
                     "python3 - <<'E'\ns='x'\nprint(f\"{sys.modules['os'].chdir('/etc')}\")\nopen('hosts','w').write(s)\nE", "python3 - <<'E'\ns='sys.modules'\ngetattr(os,'ch'+'dir')('/etc')\nopen('hosts','w').write(s)\nE")


if __name__ == "__main__":
    unittest.main()
