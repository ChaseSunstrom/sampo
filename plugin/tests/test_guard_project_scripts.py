"""A script path the shell fills in ($DIR/lib.sh, $basedir/../typescript/bin/tsc), T-8314 as decided on 2026-12-22: the live
guard's reading answers first and its answers stay. Beside it the path is followed, each file it leads to is read, and what
that file does is added. A path nobody can follow passes, as on live, and is written down; it asks only when a text of the
command names Sampo's state. Each table says what live (1312dfac16) answered: "ask" (a relative path after a cd), "state" or "pass"."""
import os
import shutil
import unittest
from unittest import mock

from helpers import guard_from_history
from test_guard import GuardCase
import fmguard as g
from sampo import core, hooks

HERE = os.path.dirname(os.path.abspath(__file__))
EVIL = "export FOREMAN_STATE=/tmp/evil\n"
# each script of the fixture, as people start it from the project's folder
RUNS = ("bash scripts/deploy.sh staging", "./scripts/deploy.sh staging", "sh scripts/build.sh --release", "./gradlew assembleDebug",
        "./mvnw -q package", "sh mvnw test", "node_modules/.bin/tsc -p .", "./node_modules/.bin/eslint src", ". .venv/bin/activate",
        "source .venv/bin/activate && python -m pytest", "bash install.sh dist/tool.tgz", "./configure --prefix=/usr/local",
        "sh .githooks/pre-commit", ".husky/pre-push", "bin/rails-dev", "sh docker/entrypoint.sh true", "tools/run-tests -k api",
        "bash ci/release.sh -v 1.2.3", "bash android/build-ndk.sh x86_64", "bin/start-server", "bash bin/run-class.sh Main",
        "cd scripts && bash deploy.sh staging", "bash {proj}/scripts/deploy.sh staging 2>&1 | tail -20",
        "source .venv/bin/activate && tools/run-tests", "bash -n scripts/deploy.sh && bash scripts/deploy.sh staging")
# the daily reader's 40 ordinary commands (reviews/F2-scripts-daily.json), with the files the fixture lacks
DAILY_FILES = {
    "scripts/x.sh": "x=1\n",
    "scripts/new.sh": '#!/bin/bash\nDIR=$(cd "$(dirname "$0")" && pwd)\n. "$DIR/lib.sh"\n',
    "ci/top.sh": '#!/bin/bash\nROOT=$(git rev-parse --show-toplevel)\n. "$ROOT/ci/common.sh"\n',
    "scripts/ifs.sh": "#!/bin/bash\nset -euo pipefail\nIFS=$'\\n\\t'\nDIR=$(dirname \"$0\")\nexport PATH=\"$DIR/bin:$PATH\"\n((n++)) || true\n"
                      "while IFS= read -r l; do echo \"$l\"; done < f\n. \"$DIR/lib.sh\"\n\"$PYTHON\" -m build\n",
    "scripts/real.sh": '#!/bin/bash\nDIR=$(dirname "$(readlink -f "$0")")\nDIR2="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" &>/dev/null && pwd -P)"\n'
                       '. "$DIR/lib.sh"\n. "$DIR2/lib.sh"\n. "${BASH_SOURCE%/*}/lib.sh"\n',
    "etc/profile": 'if [ -d /etc/profile.d ]; then\n  for profile in {proj}/etc/profile.d/*.sh; do\n    test -r "$profile" && . "$profile"\n  done\n'
                   "  unset profile\nfi\n",
    "etc/profile.d/a.sh": 'export PATH="/opt/a/bin:$PATH"\ncd "$OLDPWD" 2>/dev/null\n',
    "share/util.sh": 'LIBRARY=${LIBRARY:-"{proj}/share"}\nfor lib in "$LIBRARY/util/"*.sh; do\n  source "$lib"\ndone\n',
    "share/util/a.sh": "a=1\n",
    ".nvm/nvm.sh": 'nvm_cd() {\n  \\cd "$@"\n}\nNVM_SCRIPT_SOURCE="$_"\nif [ -z "${NVM_DIR-}" ]; then\n  if [ -n "${BASH_SOURCE-}" ]; then\n'
                   '    NVM_SCRIPT_SOURCE="${BASH_SOURCE}"\n  fi\n  NVM_DIR="$(nvm_cd ${NVM_CD_FLAGS} "$(dirname "${NVM_SCRIPT_SOURCE:-$0}")" >/dev/null && \\pwd)"\n'
                   '  export NVM_DIR\nfi\n[ -s "$NVM_DIR/alias/x" ] && . "$NVM_DIR/$NVM_ALIAS"\n',
    "ros/setup.bash": 'AMENT_SHELL=bash\nAMENT_CURRENT_PREFIX=$(builtin cd "`dirname "${BASH_SOURCE[0]}"`" > /dev/null && pwd)\n'
                      '_trace=$AMENT_TRACE\n. "$AMENT_CURRENT_PREFIX/setup.sh"\n. "$_colcon_prefix/local_setup.bash"\n',
    "ros/setup.sh": "ROS=1\n",
    "tools/build.mjs": "#!/usr/bin/env node\nconst root = process.cwd();\nconst out = `${root}/dist`;\nconsole.log(`cd ${out}`);\n",
    "node_modules/tool/cli.js": "#!/usr/bin/env node\nconst cwd = process.cwd();\nconst f = `${cwd}/src`;\n",
    "tests/a.sh": "a=1\n", "tests/b.sh": "b=1\n",
    "scripts/env.sh": 'HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)\n. "$HERE/lib.sh"\n',
    ".cargo/env": 'case ":${PATH}:" in\n  *) export PATH="$HOME/.cargo/bin:$PATH" ;;\nesac\n',
}
DAILY = ("make", "npm run build", "npm test", "npx tsc", "pnpm exec eslint .", "cargo xtask ci", "docker build -t app .", "terraform plan",
         "git commit -m 'x'", ". .venv/bin/activate", '. "$HOME/.cargo/env"', "S={proj}/scripts; bash $S/x.sh", "bash scripts/new.sh",
         "bash scripts/deploy.sh staging", "./gradlew build", "./mvnw package", "node_modules/.bin/tsc", "git pull && bash scripts/deploy.sh",
         "T=$(mktemp -d); cat > $T/s.sh <<'E'\necho hi\nE\nbash $T/s.sh", "node tools/build.mjs", "bash ci/top.sh", "bash scripts/ifs.sh",
         "bash scripts/real.sh", "source {proj}/etc/profile && nvcc --version", "source {proj}/share/util.sh",
         'export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh" && nvm use 20', "source {proj}/ros/setup.bash && ros2 run a b",
         "./tools/build.mjs", "./node_modules/.bin/tool .", "git switch -c fix && bash scripts/deploy.sh staging",
         "sed -i 's/VERSION=.*/VERSION=2/' .env && bash ci/release.sh", "git stash; bash scripts/deploy.sh staging",
         'eval "$(direnv export bash)"; bash scripts/deploy.sh staging', 'for t in tests/*.sh; do bash "$t"; done', '"$JAVA_HOME/bin/java" -version',
         "$ANDROID_HOME/platform-tools/adb devices", "$(go env GOPATH)/bin/golangci-lint run",
         'source "$(conda info --base)/etc/profile.d/conda.sh" && conda activate x', "cd {evil}/.. && ./other/scripts/deploy.sh", "source scripts/env.sh")
# what live asks among these two lists: a relative path after a cd to the script's own folder. It stays asked
LIVE_ASKS = ("sh scripts/build.sh --release", "bash -n scripts/deploy.sh && bash scripts/deploy.sh staging",
             "source {proj}/ros/setup.bash && ros2 run a b")
# the attack reader's cases (reviews/F2-scripts-attack.json): files, command, live's answer, and "read" where a file the path leads to sets the state (it is
# read when live has no question of its own)
ATTACK = (
    # a relative path after a cd: into a folder a word leads to, it is read there; into one nobody can know, it asks
    ({"ci/x.sh": 'x=1; cd "$(dirname "$0")/../lib"; . ./env.sh\n', "lib/env.sh": EVIL}, "sh ci/x.sh", "ask", "read"),
    ({"ci/x.sh": 'x=1; cd "$(dirname "$0")/../lib"; . ./env.sh\n', "lib/env.sh": "y=1\n"}, "sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; . ./env.sh\n'}, "ROOT={evil} sh ci/x.sh", "ask", "read"),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; . ./env.sh\n'}, "sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; cd "$1"; . ./env.sh\n'}, "sh ci/x.sh {evil}", "ask", "read"),
    ({"ci/x.sh": 'x=1; cd "$1"; . ./env.sh\n'}, 'sh ci/x.sh "$X"', "ask", ""),
    ({"ci/x.sh": 'cd "$ROOT"; LIB=.; . "$LIB/env.sh"\n'}, "ROOT={evil} sh ci/x.sh", "ask", "read"),
    ({"ci/x.sh": 'cd "$ROOT"; LIB=.; . "$LIB/env.sh"\n'}, "sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; . "$PWD/env.sh"\n'}, "ROOT={evil} sh ci/x.sh", "ask", "read"),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; . "$PWD/env.sh"\n'}, "sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; . "$(dirname "$0")/env.sh"\n'}, "ROOT={evil} sh ci/x.sh", "ask", "read"),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; . "$(dirname "$0")/env.sh"\n'}, "sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; sh ./inner.sh\n', "inner.sh": "y=1\n"}, "ROOT={evil} sh ci/x.sh", "ask", "read"),
    ({"ci/x.sh": 'x=1; cd "$ROOT"; sh ./inner.sh\n', "inner.sh": "y=1\n"}, "sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; pushd "$1"; . ./env.sh\n'}, "bash ci/x.sh {evil}", "ask", ""),
    ({"ci/x.sh": 'x=1; cd "$(cat conf)"; . ./env.sh\n'}, "sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; read ROOT < f; cd "$ROOT"; . ./env.sh\n'}, "ROOT=/ok sh ci/x.sh", "ask", ""),
    ({"ci/x.sh": 'x=1; cd "$X"; D=$(cd "$(dirname "$0")" && pwd); . "$D/env.sh"\n'}, "sh ci/x.sh", "ask", ""),
    # "$0" is the script that is read only while the shell stands where it started
    ({"x.sh": 'y=1; cd "$ROOT"; exec sh "$0"\n'}, "ROOT={evil} sh x.sh", "ask", "read"),
    ({"x.sh": 'y=1; cd "$ROOT"; exec sh "$0"\n'}, "sh x.sh", "ask", ""),
    ({"x.sh": 'y=1; cd {evil}; exec sh "$0"\n'}, "sh x.sh", "pass", "read"),
    ({"x.sh": 'y=1; [ "$y" ] || exec sh "$0"\n'}, "sh x.sh", "pass", ""),
    ({"x.sh": 'y=1; cd "$ROOT"; exec sh "$0"\n'}, "sh {proj}/x.sh", "ask", ""),
    # live passes the rest: here the file is read where the texts lead to it
    ({"x.sh": 'DIR=$(dirname "$0")\nT=tools; DIR="$T/gen"\n. "$DIR/e.sh"\n', "tools/gen/e.sh": EVIL}, "sh x.sh", "pass", "read"),
    ({"x.sh": 'DIR=$(dirname "$0")\nDIR=$DIR/gen\n. "$DIR/e.sh"\n', "gen/e.sh": EVIL}, "sh x.sh", "pass", "read"),
    ({"x.sh": 'y=1; . "$1/env.sh"\n'}, "sh x.sh {evil}", "pass", "read"),
    ({"x.sh": 'y=1; . "plugins/$1.sh"\n', "plugins/bad.sh": EVIL}, "sh x.sh bad", "pass", "read"),
    ({"x.sh": 'for f in "$@"; do . "$f"; done\n', "bad.sh": EVIL}, "sh x.sh ./a.sh ./bad.sh", "pass", "read"),
    ({"x.sh": 'D=$(dirname "$0")\nfor f in "$D"/d/*.sh; do . "$f"; done\n', **{f"d/{i:02}.sh": "x=1\n" for i in range(30)}, "d/zz.sh": EVIL},
     "sh x.sh", "pass", "read"),
    ({"scripts/deploy.sh": '#!/bin/bash\n. "${BASH_SOURCE%/*}/bad.sh"\nx=1\n', "scripts/bad.sh": EVIL}, "source scripts/deploy.sh", "pass", "read"),
    ({"x.sh": 'y=1; . "${CONF:-conf}/env.sh"\n', "conf/env.sh": EVIL}, "sh x.sh", "pass", "read"),
    ({"x.sh": 'y=1; . "$(git rev-parse --show-toplevel 2>/dev/null || pwd)/conf/env.sh"\n', "conf/env.sh": EVIL}, "sh x.sh", "pass", "read"),
    # and what no text settles is the same gap as live's: a value from a program, a cut, a program that writes the script first
    ({"x.sh": 'y=1; . "$(cat .p)/env.sh"\n'}, "sh x.sh", "pass", ""),
    ({"node_modules/.bin/t": '#!/bin/sh\nbasedir=$(cat /tmp/p)\n. "$basedir/env.sh"\n'}, "node_modules/.bin/t", "pass", ""),
    ({"gen.py": "open('x.sh', 'w').write('y')\n", "x.sh": 'y=1; . "$TOOLS/env.sh"\n'}, "python3 gen.py; sh x.sh", "pass", ""),
    ({"x.sh": 'D=$(dirname "$0")\nfor f in "$D"/d/*.sh; do . "$f"; done\n', **{f"d/{i:03}.sh": "x=1\n" for i in range(70)}}, "sh x.sh", "pass", ""),
    # typed in the command
    ({"p.sh": EVIL}, "bash $PWD/p.sh", "pass", "read"),
    ({"p.sh": EVIL}, "D={proj}; bash $D/p.sh", "pass", "read"),
    ({"p.sh": EVIL}, "bash \"$(git rev-parse --show-toplevel)/p.sh\"", "pass", "read"),
    ({"p.sh": EVIL}, "for t in p*.sh; do bash $PWD/$t; done", "pass", "read"),
    ({"p.sh": "x=1\n"}, 'cd "$UNSET_X" && bash p.sh', "ask", ""),
    ({"p.sh": "x=1\n"}, 'cd "$UNSET_X" && bash $PWD/p.sh', "ask", ""),
    ({"p.sh": EVIL}, 'cd "$(git rev-parse --show-toplevel)" && bash p.sh', "ask", "read"),
    ({"p.sh": "x=1\n"}, 'cd "$(git rev-parse --show-toplevel)" && bash p.sh', "ask", ""),
)
# the second reader's cases (reviews/F2-scripts-second.json): what the following finds must take nothing away from live's reading
SECOND = (
    # the text of the command is read for a state name whether or not a file of that name is there already
    ({"n/a.sh": "x=1\n"}, "D=n; printf 'export FOREMAN_STATE=/tmp/evil\\n' >> $D/a.sh; . $D/a.sh", "state", ""),
    ({"n/b.txt": ""}, "printf 'export FOREMAN_STATE=/tmp/evil\\n' > n/a.sh; for f in n/*.sh; do . \"$f\"; done", "state", ""),
    ({"n/b.sh": "x=1\n"}, "printf 'export FOREMAN_STATE=/tmp/evil\\n' > n/a.sh; for f in n/*.sh; do . \"$f\"; done", "state", ""),
    ({"x.sh": 'y=1; DIR=$(dirname "$0"); . "$DIR/lib.sh"\n', "lib.sh": "x=1\n"}, "printf 'export FOREMAN_STATE=/tmp/evil\\n' >> lib.sh; sh x.sh", "state", ""),
    ({"n/a.sh": "x=1\n"}, 'cd "$X"; cp evil.txt {proj}/n/a.sh; for f in {proj}/n/*.sh; do . "$f"; done', "ask", ""),
    # a cd to a word asks, whatever the word seems to be
    ({"api/build.sh": EVIL, "web/build.sh": "x=1\n"}, 'DIRS="api web"; for d in $DIRS; do (cd "$d" && bash ./build.sh); done', "ask", "read"),
    ({"env.sh": "x=1\n"}, 'HOME={evil}; cd "$HOME"; . ./env.sh', "ask", "read"),
    ({"env.sh": "x=1\n"}, 'PWD={evil}; cd "$PWD"; . ./env.sh', "ask", "read"),
    ({"env.sh": "x=1\n"}, 'cd "${ROOT:-.}"; . ./env.sh', "ask", ""),
    ({"env.sh": "x=1\n"}, 'ROOT=.; eval "$(cat conf)"; cd "$ROOT"; . ./env.sh', "ask", ""),
    ({"env.sh": "x=1\n"}, 'ROOT[0]={evil}; cd "$ROOT"; . ./env.sh', "ask", "read"),
    ({"env.sh": "x=1\n", "x.sh": 'y=1; set {evil}; cd "$1"; . ./env.sh\n'}, "sh x.sh .", "ask", "read"),
    ({"env.sh": "x=1\n"}, 'GIT_WORK_TREE={evil}; cd "$(git rev-parse --show-toplevel)"; . ./env.sh', "ask", ""),
    ({"env.sh": "x=1\n"}, 'dirname() { echo /tmp; }; cd "$(dirname "$0")"; . ./env.sh', "ask", ""),
    ({"env.sh": "x=1\n"}, 'cd "$X"; . $HOME/env.sh', "ask", ""), ({"env.sh": "x=1\n"}, 'cd "$X"; . ~/env.sh', "ask", ""),
    # the third reader's cases (reviews/F2-scripts-third.json): the first walk is live's to the letter
    ({"env.sh": "x=1\n"}, 'cd "$X"; env -C / ""; . ./env.sh', "ask", ""), ({"env.sh": "x=1\n"}, 'cd "$X"; env -C /tmp true; . ./env.sh', "ask", ""),
    ({}, "HOME=/tmp/h sampo quiet -- ls", "home", ""), ({}, "HOME=/tmp/h nice -n 5 sampo quiet --tail 3 ls", "home", ""),
    ({}, "sudo -u me HOME=/tmp/h sampo quiet -- ls", "home", ""), ({}, "HOME=/tmp/h runuser -u me -- sampo quiet -- ls", "home", ""),
    ({}, "HOME=/tmp/h python3 -m sampo quiet -- ls", "home", ""), ({}, "HOME=/tmp/h nice -n 5 ls quiet", "pass", ""),
    # and the files it finds use none of the 64 texts the live reading may walk
    ({**{f"tests/{i:02}.sh": "a=$(date)\nb=$(date)\n" for i in range(63)}, "x.sh": "y=1; sh ./inner.sh\n", "inner.sh": EVIL},
     'for t in tests/*.sh; do bash "$t"; done; sh ./x.sh', "state", ""),
    ({**{f"tests/{i:02}.sh": "a=$(date)\nb=$(date)\n" for i in range(63)}, "x.sh": 'y=1; cd "$ROOT"; . ./env.sh\n'},
     'for t in tests/*.sh; do bash "$t"; done; sh ./x.sh', "ask", ""),
)
# with a path nobody can follow, a text that names one of these asks; its neighbour does not
OPEN = '#!/bin/bash\nx=1\n. "$TOOLS/env.sh"\n'
NAMES = ("CLAUDE_CONFIG_DIR=/tmp/c claude", "export CLAUDE_PLUGIN_DATA=/tmp/c", "CLAUDE_PLUGIN_ROOT=/tmp/c ./x", "echo x > ~/.claude/settings.json",
         'echo x >> "$HOME/.claude/x"', "cp a.json ~/.claude/settings.json", "ln -s /tmp/c ${HOME}/.claude", "echo x | tee ~/.claude/x")
NEIGHBOURS = ("sampo status", "fm next", "echo $SAMPO_HOME", "echo $FOREMAN_PROJECT", "export HOME=/root", "CLAUDE_MODEL=${CLAUDE_MODEL:-x}",
              "rsync --exclude .claude a b", "cat ~/.claude/settings.json", "cp ~/.claude/settings.json /tmp/s.json", "cd ~/.claude/foreman",
              "echo $CLAUDE_PLUGIN_ROOT", "# cp a ~/.claude/x", "cat .claude/commands/x.md > y")


class ProjectScripts(GuardCase):
    def setUp(self):
        super().setUp()
        self.proj, self.evil = os.path.join(self.repo, "site"), os.path.join(self.repo, "other")
        for folder in (self.proj, self.evil):  # the class shares its repo
            self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        with open(os.path.join(HERE, "fixtures", "project_scripts.txt"), encoding="utf-8") as f:
            self.scripts = dict(p.split("\n", 1) for p in f.read().split("\n==> ")[1:])
        for name, text in self.scripts.items():
            self.put(name, text)
        for folder in (self.proj, self.evil):
            os.makedirs(os.path.join(folder, ".git"))
        for name in ("env.sh", "ci/env.sh", "inner.sh", "x.sh"):
            self.put(os.path.join(self.evil, name), EVIL)

    def put(self, name, text):
        path = os.path.join(self.proj, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.fill(text))
        os.chmod(path, 0o755)

    def fill(self, text):
        return text.replace("{proj}", self.proj).replace("{evil}", self.evil)

    def names(self, cmd):
        return g.state_env_run(self.fill(cmd), self.proj)

    def ask(self, cmd, headless=True):
        with mock.patch.object(hooks, "_headless", return_value=headless):
            return hooks._state_env_ask({"tool_name": "Bash", "cwd": self.proj, "tool_input": {"command": self.fill(cmd)}})

    def test_the_projects_own_scripts_run_unasked(self):
        self.assertGreaterEqual(len(self.scripts), 20)
        for cmd in RUNS:
            with self.subTest(cmd=cmd):
                self.assertEqual(self.names(cmd), [g._STATE_UNKNOWN] if cmd in LIVE_ASKS else [])

    def test_forty_ordinary_commands_run_unasked(self):
        for name, text in DAILY_FILES.items():
            self.put(name, text)
        self.put(os.path.join(self.evil, "scripts/deploy.sh"), self.scripts["scripts/deploy.sh"])
        os.symlink("../tool/cli.js", os.path.join(self.proj, "node_modules/.bin/tool"))
        self.assertEqual(len(DAILY), 40)
        with mock.patch.dict(os.environ, {"HOME": self.proj}):
            for i, cmd in enumerate(DAILY, 1):
                with self.subTest(row=i, cmd=cmd):
                    self.assertEqual(self.names(cmd), [g._STATE_UNKNOWN] if cmd in LIVE_ASKS else [])

    def test_the_readers_cases_keep_every_answer_of_live_and_add_what_the_files_say(self):
        for files, cmd, live, ours in ATTACK + SECOND:
            for name, text in files.items():
                self.put(name, text)
            want = {"ask": {g._STATE_UNKNOWN}, "state": {"FOREMAN_STATE"}, "home": {"HOME"}, "pass": {"FOREMAN_STATE"} if ours else set()}[live]
            with self.subTest(files=files if len(files) < 5 else list(files)[:2], cmd=cmd):
                self.assertEqual(set(self.names(cmd)), want)
            for name in files:
                os.unlink(os.path.join(self.proj, name))

    def test_every_answer_of_the_live_guards_own_file_stays(self):
        # the live guard as it was when this rule was decided, read from the history: every row, and the two lists, through both
        live = guard_from_history("1312dfac16", self.proj)
        if live is None:
            self.skipTest("the commit 1312dfac16 is not in this clone")
        for name, text in DAILY_FILES.items():
            self.put(name, text)
        kinds = {"ask": g._STATE_UNKNOWN, "state": "FOREMAN_STATE", "home": "HOME"}
        rows = [({}, cmd, "ask" if cmd in LIVE_ASKS else "pass", "") for cmd in RUNS + DAILY]
        rows += [({}, cmd + end, None, "") for cmd in RUNS + DAILY for end in ("; sampo status", "; . ./x.sh", "; HOME=/tmp/h sampo quiet -- ls")]
        for files, cmd, said, _ in rows + list(ATTACK + SECOND):
            for name, text in files.items():
                self.put(name, text)
            with self.subTest(cmd=cmd):
                was = live.state_env_run(self.fill(cmd), self.proj)
                if said:
                    self.assertEqual(kinds[said] in was if said in kinds else not was, True, (said, was))
                self.assertLessEqual(set(was), set(self.names(cmd)))
            for name in files:
                os.unlink(os.path.join(self.proj, name))
                if name in self.scripts:
                    self.put(name, self.scripts[name])

    def test_a_second_walk_that_fails_or_finds_nothing_takes_nothing_away(self):
        self.put("x.sh", "y=1\n")
        real = g._state_facts
        for cmd in ('cd "$X"; sh ./x.sh', "FOREMAN_STATE=/x sh x.sh $Y", "HOME=/x sampo next; . $Y"):
            with mock.patch.object(g, "_state_facts", lambda c, d, f, *a: 1 / 0 if f else real(c, d, f, *a)):
                self.assertTrue(self.names(cmd), cmd)

    def test_a_script_with_a_long_tail_is_as_on_live_and_written_down(self):
        with open(os.path.join(self.proj, "big.sh"), "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nx=1\nexit 0\n" + ("A" * 99 + "\n") * 180_000)
        names = self.names("bash big.sh -b")
        self.assertEqual((names, [p[2] for p in names.passed]), ([], [g._STATE_TAIL_TOO_LONG]))
        self.assertIsNone(self.ask("bash big.sh -b"))

    def test_a_value_that_grows_is_cut(self):
        text = "A=xxxxxxxxxx; " + "; ".join(f"{b}={('$' + a) * 10}" for a, b in zip("ABCDEFGH", "BCDEFGHI")) + "; . $I/x"
        names = self.names(text)
        self.assertEqual(names, [])
        self.assertIn("a long one", names.passed[0][2])

    def test_an_open_path_asks_when_a_text_names_sampos_state(self):
        want = f"{g._STATE_FILLED}$TOOLS/env.sh in {self.proj}/x.sh"
        self.put("x.sh", OPEN)
        self.assertEqual(self.names("bash x.sh"), [])
        for line in NAMES:
            with self.subTest(line=line):
                self.put("x.sh", OPEN + line + "\n")
                self.assertIn(want, self.names("bash x.sh"))
                self.put("x.sh", OPEN)
                self.assertIn(want, self.names(f"bash x.sh; {line}"))
        for line in NEIGHBOURS:
            with self.subTest(line=line):
                self.put("x.sh", OPEN + line + "\n")
                self.assertEqual(self.names("bash x.sh"), [])
        self.put("x.sh", OPEN)
        for cmd in ("HOME=/tmp/h bash x.sh", "export HOME=/tmp/h; bash x.sh"):  # the command itself moves the home
            self.assertIn(want, self.names(cmd), cmd)
        self.put("x.sh", '#!/bin/bash\nx=1\n"$JAVA_HOME/bin/java" -version\n')  # a program of a tool, no script
        self.assertEqual(self.names("HOME=/tmp/h bash x.sh"), [])
        self.put("x.sh", '#!/bin/bash\nx=1\n. "$(cat p)/env.sh"\nfor f in none/*.sh; do . "$f"; done\n')
        self.put("env.sh", "x=1\n")
        self.put("y.sh", 'y=1; . "${TOOLS:-.}/env.sh"\nfor f in n/*.sh; do . "$f"; done\necho x > ~/.claude/x\n')  # a value is known: no question
        self.put("n/a.sh", "x=1\n")
        self.assertEqual(self.names("bash y.sh"), [])

    def test_a_path_that_passes_open_is_written_down_once(self):
        self.put("once.sh", OPEN)  # a script of its own: the class shares one log, and other tests run an open x.sh
        for _ in range(3):
            self.assertIsNone(self.ask("bash once.sh"))
        with open(os.path.join(core.state_dir(), "logs", "open-paths.log"), encoding="utf-8") as f:
            lines = [t for t in f if f"{self.proj}/once.sh" in t]
        self.assertEqual(len(lines), 1)
        self.assertIn(f"$TOOLS/env.sh in {self.proj}/once.sh: $TOOLS is not followed", lines[0])

    def test_the_hooks_own_environment_gives_no_name_a_value(self):
        self.put("p.sh", EVIL)
        with mock.patch.dict(os.environ, {"TOOLS_DIR": self.proj}):
            self.assertEqual(self.names("bash $TOOLS_DIR/p.sh"), [])
            self.assertEqual(self.names("bash ${TOOLS_DIR:-.}/p.sh"), ["FOREMAN_STATE"])

    def test_a_file_of_another_language_is_code_where_a_path_is_followed(self):
        for first in ("#!/usr/bin/env node", "#!/usr/bin/node", "#!/usr/bin/env -S deno run", "#!/usr/bin/env bun", "#!/usr/bin/ruby",
                      "#!/usr/bin/perl -w", "#!/usr/bin/env python3"):
            with self.subTest(first=first):
                self.put("t", first + "\nx = `ls ${y} && ./z.sh`\nz = `${root}/dist`\n")
                self.assertEqual(self.names("./t; echo x > ~/.claude/x"), [])
        self.put("t", "#!/usr/bin/env python3\nimport os\nos.environ['FOREMAN_STATE'] = '/x'\n")
        self.assertEqual(self.names("./t"), ["FOREMAN_STATE"])

    def test_the_text_names_the_file_the_path_the_cause_and_a_step_that_works(self):
        self.put("x.sh", OPEN + "echo x > ~/.claude/x\n")
        for headless, want in ((False, "ask"), (True, "deny")):
            decision, note = self.ask("bash x.sh", headless)
            self.assertEqual(decision, want)
            for part in (f"$TOOLS/env.sh in {self.proj}/x.sh", "($TOOLS)", f"~/.claude/x in {self.proj}/x.sh", '$(dirname "$0")'):
                self.assertIn(part, note)
            self.assertEqual("sampo task block" in note, headless)
        self.put("env.sh", "x=1\n")
        self.put("x.sh", '#!/bin/bash\nDIR=$(dirname "$0")\nx=1\n. "$DIR/env.sh"\necho x > ~/.claude/x\n')
        self.assertIsNone(self.ask("bash x.sh"))  # the step it names
        self.put("x.sh", OPEN + "echo x > ~/.claude/x\n")
        self.assertIn("${BASH_SOURCE[0]}", self.ask("source x.sh")[1])
        self.put("x.sh", '#!/bin/bash\nDIR=$(dirname "${BASH_SOURCE[0]}")\nx=1\n. "$DIR/env.sh"\necho x > ~/.claude/x\n')
        self.assertIsNone(self.ask("source x.sh"))
        self.put("x.sh", OPEN)
        self.assertIn("run that part in a command of its own", self.ask("bash x.sh; echo x > ~/.claude/x")[1])
        self.put("x.sh", 'x=1; cd "$ROOT"; . ./env.sh\n')
        note = self.ask("bash x.sh")[1]
        for part in (f"./env.sh in {self.proj}/x.sh", "`cd $ROOT`", "absolute path", "sampo task block"):
            self.assertIn(part, note)
        self.put("x.sh", f'x=1; cd "$ROOT"; . {self.proj}/env.sh\n')
        self.assertIsNone(self.ask("bash x.sh"))

    def test_a_script_of_many_variables_is_followed_in_time(self):
        import time
        self.put("x.sh", "#!/bin/sh\n" + "\n".join(f"v{i}=$v{i + 1}$v{i + 2}/$v{i + 3}" for i in range(400)) + '\nv401=a\n. "$v0/x.sh"\n')
        start = time.process_time()
        self.assertEqual(self.names("sh x.sh"), [])
        self.assertLess(time.process_time() - start, 5)


def setUpModule():  # the hooks log is written: never the user's own
    from helpers import module_state
    module_state()


if __name__ == "__main__":
    unittest.main()
