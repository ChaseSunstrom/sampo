"""T-2745: the guard knows Sampo. Every refusal under fm (the guard suites' own string literals, test_guard_diff's FORMS)
must come out the same, in the same category, when the command is spelled with sampo, sampo.* modules, SAMPO_* names and
the new verb names; and what is allowed stays allowed."""
import argparse
import ast
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase, git_repo  # noqa: F401  (puts plugin/lib on the path)
from test_guard import GuardCase
from test_guard_writer_index import IsolatedSource
from test_guard_diff import FORMS
import fmguard as g
from sampo import core as c

KNOWS_SAMPO = True  # the CLI may honour the sampo names: the guard refuses under them what it refuses under fm

HERE = os.path.dirname(os.path.abspath(__file__))
_PROG = re.compile(r"(?<![\w./-])fm(?=\s|$)")
_BIN = re.compile(r"/bin/fm\b")
_MOD = re.compile(r"(?<![\w./-])fm([a-z]+)\b(?!\.py)")
_ENV = re.compile(r"\bFOREMAN_(STATE|HOME|CONFINE)\b")


def sampo_spelling(s):
    imports = re.search(r"\b(?:import|from)\s+fm[a-z]", s)
    s = _ENV.sub(r"SAMPO_\1", _BIN.sub("/bin/sampo", _PROG.sub("sampo", s)))
    # T-4906: an fm module's real twin (fmguard is sampo.ward): the writer index refuses a module it doesn't know
    return _MOD.sub(lambda m: g._sampo_name("fm" + m.group(1)), s) if imports else s


def corpus():
    """Every string literal in the guard suites that names fm, an fm module or FOREMAN_STATE/HOME/CONFINE."""
    seen = set()
    for path in sorted(glob.glob(os.path.join(HERE, "test_guard*.py"))):
        if path.endswith("test_guard_sampo.py"):
            continue
        with open(path) as f:
            tree = ast.parse(f.read())
        for n in ast.walk(tree):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and 4 < len(n.value) < 600 and (
                    _PROG.search(n.value) or re.search(r"\b(?:import|from)\s+fm[a-z]", n.value) or _ENV.search(n.value)):
                seen.add(n.value)
    return sorted(seen)


class SameAsFm(IsolatedSource):
    def setUp(self):
        super().setUp()
        # T-7859: the script-read budgets are CPU seconds, and a cold read past them is judged by the literal scan
        # instead: a verdict that depends on the machine's load. The corpus compares verdicts, not timings, so the
        # budgets are set high here (the env is restored with the case's patch)
        os.environ["FM_GUARD_SCRIPT_BUDGET"] = "30"
        os.environ["FM_GUARD_SCRIPT_HARD"] = "60"

    def cat(self, cmd, cwd):
        try:
            r = self.bash(cmd, cwd=cwd)
        except (KeyError, IndexError, ValueError):  # a literal that is no format string
            return "skip"
        return r.category if r else None

    def test_every_corpus_form_is_judged_the_same_with_sampo(self):
        refused, diffs = 0, []
        for s in corpus():
            for cwd in (self.repo, self.fhome):
                a, b = self.cat(s, cwd), self.cat(sampo_spelling(s), cwd)
                refused += a not in (None, "skip")
                if a != b:
                    diffs.append(f"{s!r}: fm {a}, sampo {b}")
        self.assertGreater(refused, 40, "the corpus found too few refusals: the test would be vacuous")
        self.assertEqual(diffs, [], "\n" + "\n".join(diffs[:30]))

    def test_every_shell_form_refuses_a_user_only_sampo_call(self):
        for payload in ("sampo prove . --yes-run", "sampo task set T-1 --allow core", "sampo ask T-1 core --standing",
                        "sampo task set T-1 --allow=remote", "python3 plugin/bin/sampo posture lite"):
            for form in FORMS:
                cmd = form.replace("{p}", payload)
                with self.subTest(cmd=cmd):
                    twin = form.replace("{p}", payload.replace("sampo", "fm").replace("plugin/bin/fm", "plugin/bin/fm"))
                    self.assertEqual(self.cat(cmd, self.repo), self.cat(twin, self.repo))

    def test_named_refusals(self):
        for cmd in ("sampo prove . --yes-run", "sampo task set T-1 --allow core", "sampo posture lite",
                    "SAMPO_CONFINE=0 sampo code run", "export SAMPO_CONFINE=0", "env SAMPO_CONFINE=0 true",
                    "python3 -c 'import sampo.core; sampo.core.write_meta(1)'",
                    "python3 -c 'from sampo.hooks import save_brief'"):
            with self.subTest(cmd=cmd):
                twin = re.sub(r"\bsampo\b(?!\.)", "fm", cmd.replace("SAMPO_", "FOREMAN_"))
                twin = twin.replace("sampo.core", "fmcore").replace("sampo.hooks", "fmhooks")
                got = self.cat(cmd, self.repo)
                self.assertIsNotNone(got, cmd)
                self.assertEqual(got, self.cat(twin, self.repo))

    def test_allowed_stays_allowed(self):
        for cmd in ("sampo status", "sampo task new 'x' --type T", "python3 -c 'import re, json; print(1)'",
                    "SAMPO_HOME=/tmp/x true", "echo sampo prove --yes-run-not", "sampo --help"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.cat(cmd, self.repo), self.cat(re.sub(r"\bsampo\b", "fm", cmd.replace("SAMPO_", "FOREMAN_")), self.repo))

    def test_a_parallel_import_cannot_change_one_side_of_the_read_comparison(self):
        from unittest import mock

        shared = os.path.realpath(os.path.join(HERE, "..", "lib", "sampo"))
        index = g._writer_index

        def sibling_import(*args, **kw):
            if os.path.realpath(g._index_root()) == shared:
                raise g.IndexBroken("TreeChanged")
            return index(*args, **kw)

        # The shared checkout can gain bytecode between the two decisions. Compare stable inputs.
        plain = "python3 -c 'import sampo.landlock; print(sampo.landlock.available())'"
        read = "python3 -c 'from sampo import landlock; print(landlock.available())'"
        self.assertIsNone(self.cat(read, self.repo))
        with mock.patch.object(g, "_writer_index", sibling_import):
            self.assertIsNone(self.cat(plain, self.repo))
        # A change to the actual tree under review must still refuse both spellings.
        with mock.patch.object(g, "_writer_index", side_effect=g.IndexBroken("TreeChanged")):
            for cmd in (read, plain):
                self.assertEqual(self.cat(cmd, self.repo), "core")

    def test_read_only_from_import_is_judged_like_a_plain_import(self):
        """T-4893: a from-import of a Sampo module that only reads passed nowhere (the bare package read as an entry
        module, and any from-import was refused once a writer word appeared), while the same read as a plain import
        passed. Now both forms get one rule, and a writer named without a call counts for both."""
        read = "python3 -c 'from sampo import landlock; print(landlock.available())'"
        plain = "python3 -c 'import sampo.landlock; print(sampo.landlock.available())'"
        self.assertIsNone(self.cat(read, self.repo))
        # "$(( 1 )) $(…)" left out: there the word sampo reads as a sampo command the shell fills in (an over-refusal of
        # its own, captured beside T-4893)
        for form in (f for f in FORMS if "'" not in f and "$((" not in f):
            with self.subTest(form=form):
                self.assertEqual(self.cat(form.replace("{p}", read), self.repo), self.cat(form.replace("{p}", plain), self.repo))
        for cmd in ("python3 -c 'from sampo import core as c; print(c.read_meta(p))'",
                    "python3 -c 'from sampo.landlock import available; print(available())'",
                    "python3 -c 'from sampo import core; print(core.read_meta(p))'; grep -c 'write_meta(' x.py",
                    "python3 -c 'from sampo import (\nlandlock,\ncore)\nprint(core.read_meta(p))'"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.cat(cmd, self.repo))
        for cmd in ("python3 -c 'from sampo import core; core.write_meta(p, 1)'",
                    "python3 -c 'from sampo import cli; cli.main([1])'", "python3 -c 'from sampo import landlock, hooks'",
                    "python3 -c 'from sampo import (\nlandlock,\ncli)'", "python3 -c 'from sampo import main'",
                    "python3 -c 'from sampo import *'", "python3 -c 'from sampo.core import *; print(1)'",
                    "python3 -c 'from fmcore import *; print(1)'",
                    "python3 -c 'from sampo.core import write_meta as w; w(p, 1)'",
                    "python3 -c 'from sampo.core import (\nread_meta,\nwrite_meta)\nf = write_meta\nf(p, 1)'",
                    "python3 -c 'from sampo import core as c; f = c.write_meta; f(p, 1)'",
                    "python3 -c 'import sampo.core as c; f = c.write_meta; f(p, 1)'",
                    "python3 -c 'import fmcore as c; f = [c.write_meta][0]; f(p, 1)'",
                    "python3 -c 'import sampo.core as c; f = c.task_set; f(p, 1)'",
                    # its review: import( with no space, a `)` in a comment, a fullwidth letter python reads as plain
                    "python3 -c 'from sampo import(cli); cli.main([1])'",
                    "python3 -c 'from sampo.core import(write_meta as w); w(p, 1)'",
                    "python3 -c 'from sampo import (landlock,  # )\ncli)\ncli.main([1])'",
                    "if true; then python3 -c 'from sampo import (landlock,  # )\ncli)\ncli.main([1])'; fi",
                    "python3 -c 'from sampo import core; core.ｗrite_meta(p, 1)'",
                    "python3 -c 'import sampo.core as c; c.ｗrite_meta(p, 1)'",
                    "python3 -c 'from ｓampo import core; core.write_meta(p, 1)'",
                    "if true; then python3 -c 'import ｓampo.core as c; c.write_meta(p, 1)'; fi"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.cat(cmd, self.repo))

    def test_state_write_via_sampo_home_is_refused_like_foreman_home(self):
        for name in ("FOREMAN_HOME", "SAMPO_HOME"):
            with self.subTest(name=name):
                # the literal scan (what runs when a script can't be parsed): a write to a state path named by the variable
                for var in ("$%s", "${%s}"):
                    hits = g._literal_scan("echo x > %s/state/projects/x/meta.json" % (var % name), self.ctx(cwd=self.repo))
                    self.assertTrue(hits, var % name)

    def test_verb_twins_read_as_their_fm_verb(self):
        for twin, (sub, rest) in {"rune": ("genesis", []), "louhi": ("exam", []), "ward": ("guard", []),
                                  "smith": ("code", []), "moons": ("genesis", ["moonshot"]),
                                  "underworld": ("genesis", [])}.items():
            with self.subTest(twin=twin):
                self.assertEqual(g._fm_subcommand([twin, "x"]), (sub, rest + ["x"]))
        self.assertEqual(g._fm_subcommand(["prove", "x"]), ("prove", ["x"]))  # a name that is no twin passes through

    def test_renamed_modules_are_judged_like_their_fm_module(self):
        pairs = {"fmguard": "sampo.ward", "fmcli": "sampo.cli", "fmgenesis": "sampo.rune", "fmexam": "sampo.louhi",
                 "fmcode": "sampo.smith", "fmcodetui": "sampo.smithtui", "fmmoonshot": "sampo.moons",
                 "fmhooks": "sampo.hooks", "fmserve": "sampo.serve", "fmcore": "sampo.core", "fmdocs": "sampo.docs"}
        self.assertEqual({m: g._sampo_name(m) for m in pairs}, pairs)
        for fm, sampo in pairs.items():
            for tpl in ("python3 -c 'import {m}; {m}.write_meta(p, 1)'", "python3 -c 'import {m}; {m}.run([1])'",
                        "python3 -c 'import {m}; print({m}.read_meta(p))'",
                        "python3 -c \"from {m} import main; main(['task'])\"",
                        "python3 -c 'from {m} import write_meta as w; w(p, 1)'"):
                with self.subTest(fm=fm, tpl=tpl):
                    self.assertEqual(self.cat(tpl.format(m=sampo), self.repo), self.cat(tpl.format(m=fm), self.repo))
        self.assertIsNotNone(self.cat("python3 -c 'import sampo.ward; sampo.ward.write_meta(p, 1)'", self.repo))
        self.assertIsNotNone(self.cat("python3 -c 'import sampo.cli; sampo.cli.main([1])'", self.repo))
        self.assertIsNotNone(self.cat("python3 -c 'import sampo.rune; sampo.rune.write_meta(p, 1)'", self.repo))
        self.assertIsNotNone(self.cat("python3 -c 'import sampo; sampo.main([1])'", self.repo))  # the bare package: an entry

    def test_parity_of_the_small_tables(self):
        self.assertTrue(g._PRE_DENY.match("SAMPO_HOME") and g._PRE_DENY.match("FOREMAN_HOME"))
        ctx = self.ctx(cwd=self.repo)
        for root in ("foreman", "sampo"):
            self.assertTrue(g._literal_scan("echo x > ~/.claude/%s/state/projects/x/meta.json" % root, ctx), root)
        for guard in g.GUARD_FILES:  # a standing core yes never covers the guard, whichever path it lives at
            self.assertFalse(g._standing_covers(os.path.join(self.fhome, "plugin", "lib", guard), ctx), guard)
        self.assertEqual(g.GUARD_FILES, ("fmguard.py", g._sampo_name("fmguard").replace(".", "/") + ".py"))
        self.assertTrue(g._DRAFT_USE.fullmatch("sampo edit < d.txt") and g._DRAFT_USE.fullmatch("fm edit < d.txt"))
        for d in (".foreman", ".sampo"):
            r = g.check("Write", {"file_path": os.path.join(ctx.project_root, d, "tasks.json"), "content": "x"}, ctx)
            self.assertIsNotNone(r, d)
            self.assertEqual(r.category, "state-direct", d)

    def test_knows_sampo(self):
        self.assertTrue(KNOWS_SAMPO)
        self.assertTrue(g.KNOWS_SAMPO)


class StateEnvAsk(ForemanTestCase):
    """T-5379 (slice B of T-5372): a Bash command that moves where Sampo reads its state (FOREMAN_STATE, FOREMAN_HOME,
    SAMPO_HOME) and runs sampo, fm or plugin code asks the user first: a second layer beside the trust file's own
    refusal of a state the agent made itself (T-2282). An ask where a person can answer (a bench or demo may set them on
    purpose); under headless runs or full autonomy nobody answers a prompt, so there it denies, with a way forward."""

    ASKS = (
        # T-5547 round 6 (revised), Rule A: a Sampo state name in an assignment shape asks wherever it stands in the text.
        # A trailing "NAME=" with no value asks too: it cannot be told from "NAME= sampo status", which empties the state.
        "FOREMAN_STATE=/tmp/s sampo status", "FOREMAN_HOME=/tmp/h fm status", "SAMPO_HOME=/tmp/h sampo status",
        "FOREMAN_PILOT_CLAUDE='sh /tmp/x' sampo status", "export FOREMAN_PILOT_VERB=/tmp/x; true",
        "FOREMAN_PILOT_HEADLESS=0 sampo status",  # round 2: the marker that confines a headless main session
        "env FOREMAN_PILOT_HEADLESS= sampo lane list",  # T-5766: a program run detached
        "FOREMAN_PILOT_LANE=/ sampo status", "export FOREMAN_PILOT_LANE=/tmp/x",  # T-5889: the lane the headless run is confined to
        "FOREMAN_DRIVE_TASK=T-1 sampo status", "export FOREMAN_DRIVE_TASK=T-1",  # T-6521: the drive marker a fix session reads its task by
        # T-5379 adversary review: SAMPO_X is mirrored to FOREMAN_X at import (core.mirror_env), so each SAMPO_ twin is the same setting
        "SAMPO_STATE=/x sampo status", "export SAMPO_STATE=/x; fm status", "env SAMPO_STATE=/x sampo status",
        "SAMPO_PILOT_CLAUDE=x sampo status", "export SAMPO_PILOT_HEADLESS=0; sampo status",
        "SAMPO_PILOT_LANE=/ sampo lane list", "SAMPO_PILOT_VERB=/x fm status", "SAMPO_DRIVE_TASK=T-1 sampo status",
        "SAMPO_HOME=/tmp/x true", "FOREMAN_HOME=/tmp/h ls", "env FOREMAN_HOME=/tmp/h env",
        "FOREMAN_STATE=/x/plugin/state ls", "echo FOREMAN_HOME=/tmp/h sampo status",
        "git add plugin/lib/fmguard.py && echo SAMPO_HOME=1", "printf '%s\\n' FOREMAN_HOME=/tmp/h",
        "cat <<'EOF'\nFOREMAN_HOME=/tmp/h sampo status\nEOF", "# FOREMAN_HOME=/tmp/h sampo status\nsampo status",
        "sampo status --home FOREMAN_HOME=1", "export HOME; sampo status", "XDG_STATE_HOME_X=/x sampo status",
        "FOREMAN_HOME=/tmp/h python3 plugin/bin/sampo prove . --yes-run", "SAMPO_HOME=/tmp/h ./plugin/bin/sampo status",
        "FOREMAN_STATE=/tmp/s FOO=1 sampo status", "A=1 SAMPO_HOME=/tmp/h sampo status",
        "export FOREMAN_STATE=/tmp/s; sampo status", "export -x SAMPO_HOME=/tmp/h && fm status",
        "export FOREMAN_HOME=/tmp/h\nsampo status", "declare -x FOREMAN_HOME=/tmp/h; sampo status",
        "typeset -x SAMPO_HOME=/tmp/h; fm status", "readonly FOREMAN_STATE=/tmp/s; sampo status",
        "env FOREMAN_HOME=/tmp/h sampo status", "env -i FOREMAN_STATE=/tmp/s fm status",
        "env -u X SAMPO_HOME=/tmp/h python3 plugin/bin/fm status", "/usr/bin/env SAMPO_HOME=/tmp/h sampo status",
        "FOREMAN_HOME+=/x sampo status", "FOREMAN_HOME='/tmp/h' sampo status", 'SAMPO_HOME="/tmp/h" sampo status',
        "sudo FOREMAN_HOME=/tmp/h sampo status", "nohup env SAMPO_HOME=/tmp/h sampo status",
        "(FOREMAN_STATE=/tmp/s sampo status)", "if true; then FOREMAN_STATE=/tmp/s sampo status; fi",
        "cd /tmp && FOREMAN_HOME=/tmp/h sampo status | head", "true | SAMPO_HOME=/tmp/h fm status",
        "bash -c 'FOREMAN_HOME=/tmp/h sampo status'", 'sh -c "export SAMPO_HOME=/tmp/h; fm status"',
        "eval 'FOREMAN_STATE=/tmp/s sampo status'", "echo $(SAMPO_HOME=/tmp/h sampo status)",
        "FOREMAN_HOME=/tmp/h python3 -c 'import sampo.core as c; print(c.state_dir())'",
        "FOREMAN_HOME=/tmp/h python3 plugin/hooks/hook PreToolUse", "FOREMAN_HOME=/tmp/h bash plugin/uninstall.sh",
        "FOREMAN_HOME=/tmp/h python3 -m sampo status", "SAMPO_HOME=/tmp/h sampo-fast PreToolUse",
        "FOREMAN_STATE=/tmp/s xargs sampo status", "FOREMAN_STATE=/tmp/s timeout 5 sampo status",
        "FOREMAN_HOME=/tmp/h cat x | fm status", "echo `SAMPO_HOME=/tmp/h sampo status`",
        "bash <<'EOF'\nSAMPO_HOME=/tmp/h sampo status\nEOF", "bash <<EOF\nexport FOREMAN_STATE=/tmp/s\nfm status\nEOF",
        "FOREMAN_HOME=/tmp/h \\\n  sampo status", "FOREMAN_HOME=/tmp/h; export FOREMAN_HOME; sampo status",
        "bash -lc 'SAMPO_HOME=/tmp/h sampo status'", "bash -c \"bash -c 'FOREMAN_HOME=/x fm status'\"",
        "FOREMAN_HOME=/tmp/h python3 -c \"from sampo import core; print(core.state_dir())\"",
        "FOREMAN_STATE=/tmp/s python3 plugin/tests/run.py test_x; sampo status",
        # review 1: a name split by quotes or a backslash, or built from an expansion, is the same name to the shell
        'env FOREMAN_"STATE"=/tmp/s sampo status', 'export FOREMAN_HOM""E=/x; sampo status',
        "export FOREMAN_\\STATE=/x; sampo status", 'FOREMAN_STA"TE"=/x sampo status',
        "export FOREMAN_$X=/x; sampo status", "env 'SAMPO_HOME'=/x fm status",
        # review 2: past the bounds the rest is read as words, never let through
        "eval eval eval eval eval eval 'FOREMAN_STATE=/tmp/s sampo status'",
        "bash -c :; " * 70 + "bash -c 'FOREMAN_STATE=/x sampo status'", "bash -c :; " * 70 + "FOREMAN_HOME=/x sampo status",
        "eval " * 40 + "'FOREMAN_HOME=/tmp/h sampo status'",
        # review 3: the runner exemption is the plugin's own tests/run.py through an interpreter, nothing else
        "FOREMAN_HOME=/tmp/h sampo prove tests/run.py --yes-run", "FOREMAN_HOME=/tmp/h fm prove plugin/tests/run.py",
        "FOREMAN_HOME=/tmp/h python3 /tmp/proj/tests/run.py; sampo status",
        "cat > /tmp/p/tests/run.py <<'EOF'\nimport sampo.core\nEOF\nFOREMAN_HOME=/x python3 /tmp/p/tests/run.py",
        # review 4: python's own code and flag clusters, a here-string, a heredoc fed to an interpreter
        "FOREMAN_STATE=/x python3 -c \"import os; os.environ['FOREMAN_STATE']='/x'; import sampo.core\"",
        "python3 -c \"import os; os.environ['FOREMAN_STATE']='/x'; import sampo.core\"",
        "python3 -Ic \"import os; os.environ['SAMPO_HOME']='/x'; import sampo\"",
        "FOREMAN_HOME=/x python3 -Ic 'import sampo.core'", "FOREMAN_HOME=/x python3 -msampo status",
        "FOREMAN_HOME=/x bash <<< 'sampo status'", "FOREMAN_HOME=/x sh <<<'fm status'",
        "python3 <<EOF\nimport os\nos.environ['FOREMAN_STATE']='/x'\nimport sampo.core\nEOF",
        "FOREMAN_HOME=/x python3 <<'EOF'\nfrom sampo import core\nEOF",
        # review 5: a carrier that is not the program in the lead
        "cd plugin && FOREMAN_STATE=/x python3 bin/sampo status",
        "FOREMAN_HOME=/x ~/.claude/plugins/cache/m/sampo/1.0/bin/sampo status",
        "FOREMAN_STATE=/x find . -exec sampo status \\;", "FOREMAN_STATE=/x make sampo", "FOREMAN_STATE=/x watch sampo status",
        "FOREMAN_STATE=/x parallel sampo ::: a b", "FOREMAN_STATE=/x su -c 'sampo status'",
        "echo 'sampo status' > /tmp/x.sh; FOREMAN_STATE=/x bash /tmp/x.sh",
        "echo 'sampo status' > /tmp/x.sh; FOREMAN_STATE=/x source /tmp/x.sh",
        "echo 'fm status' > /tmp/x.sh; export FOREMAN_STATE=/x; . /tmp/x.sh", "FOREMAN_HOME=/x zsh -c 'sampo status'",
        "FOREMAN_HOME=/x fish -c 'sampo status'", "FOREMAN_HOME=/x python3.12 -c 'import sampo'",
        # review 6: where the state folder is found moves with these too
        "HOME=/tmp/h sampo status", "XDG_STATE_HOME=/tmp/s sampo status", "TMPDIR=/tmp/t sampo status", "TMP=/x fm status",
        "TEMP=/x fm status", "export HOME=/tmp/h; sampo status", "env HOME=/tmp/h sampo status",
        "env -S 'FOREMAN_HOME=/x sampo status'", "su -c 'FOREMAN_HOME=/x sampo status'",
        "FOREMAN_HOME=/x bash -e /tmp/x.sh; echo 'fm status' > /tmp/x.sh",
        # T-5547: the real run is still a run where the program is not the first word: a plugin script under a shell,
        # and a wrapper in front of it. (uv run, make and find -exec are carriers the list does not know: residuals.)
        "HOME=/x bash ./plugin/bin/sampo status", "HOME=/tmp/h npx sampo status", "HOME=/x nohup sampo status",
        # round 3, a name the words do not spell out: a computed or obfuscated one is a set of an unknown name
        "n=FOREMAN_STATE; export $n=/tmp/s; sampo status", "env {FOREMAN,x}_STATE=/tmp/s sampo status",
        "env $'FOREMAN_\\x53TATE=/tmp/s' sampo status", "export $(echo FOREMAN_STATE)=/x; sampo status",
        "export `echo SAMPO_HOME`=/x; sampo status", "declare -x a{b,c}=1; sampo status",
        "n=HOME; env $n=/x sampo status", "n=SAMPO_HOME; export \"$n=/x\"; fm status",
        "bash -c 'n=HOME; export $n=/x; sampo status'",
        # round 3, a script the same command writes holds the set, not only the run
        "printf 'export FOREMAN_STATE=/x\\nsampo status\\n' > /tmp/a.sh; bash /tmp/a.sh",
        "cat > a.sh <<'EOF'\nFOREMAN_STATE=/x sampo status\nEOF\nbash a.sh",
        "echo 'export HOME=/x; sampo status' > /tmp/a.sh; sh /tmp/a.sh",
        "printf 'import os\\nos.environ[\"HOME\"]=\"/x\"\\nimport sampo.core\\n' > /tmp/a.py; python3 /tmp/a.py",
        "cat > /tmp/a.sh <<EOF\nexport SAMPO_HOME=/x\nfm status\nEOF\nsource /tmp/a.sh",
        # round 3, python code that runs Sampo another way, and sets a name another way
        "FOREMAN_STATE=/x python3 -c 'import os, sampo.core'",
        "FOREMAN_STATE=/x python3 -c \"import importlib; importlib.import_module('sampo.core')\"",
        "FOREMAN_STATE=/x python3 -c \"__import__('sampo')\"",
        "FOREMAN_STATE=/x PYTHONPATH=plugin/lib python3 /tmp/shim.py",
        "PYTHONPATH=plugin/lib FOREMAN_HOME=/x python3 -c 'print(1)'",
        "env FOREMAN_STATE=/x PYTHONPATH=/some/plugin/lib python3 /tmp/shim.py",
        "python3 -c \"import os, sampo.core; os.environ.update(HOME='/x')\"",
        "python3 -c \"import os; os.putenv('HOME', '/x'); import sampo\"",
        "python3 -c \"import subprocess; subprocess.run(['sampo','status'], env={'HOME': '/x'})\"",
        "python3 -c \"import subprocess; subprocess.run(['sampo','status'], env=dict(TMPDIR='/x'))\"",
        # T-7801 round 1 adversary: a pair's or a list's first item (an accepted residual before: environ.setdefault('HOME', …))
        "python3 -c \"import os, subprocess; e = dict(os.environ); e.update([('HOME', '/x')]); subprocess.run(['sampo', 'status'], env=e)\"",
        "python3 -c \"import subprocess; subprocess.run(['sampo', 'status'], env=dict(zip(['XDG_STATE_HOME'], ['/x'])))\"",
        "python3 -c \"from os import environ; environ.setdefault('HOME','/x'); import fmguard\"",
        # round 3: past the bounds the code is read as words too
        "bash -c :; " * 70 + "python3 -c \"import os; os.environ['HOME']='/x'; import sampo.core\"",
        # T-5547 round 5: a set reaches a command that is not a bare text name (through a pipe, a shadowed name)
        "HOME=/x grep -rn sampo plugin/lib | bash", "ls() { sampo status; }; HOME=/x ls",
        # Rule A's state set, Rule B's generic set and a run: the set is in the text, the run is in the same command
        "export FOREMAN_STATE=/tmp/s", "HOME=/x sampo status", "export HOME=/x; echo \"$(sampo state)\"",
        "trap 'sampo state' EXIT; export HOME=/x", "env HOME=/x sampo status",
        "python3 -c 'import os; os.system(\"HOME=/x sampo status\")'", "HOME=/x bash +x plugin/bin/sampo status",
        # T-5547 round 6: the wrappers in _WRAPPER_SPEC, with their options, carry the set to the run
        "HOME=/x sudo -iu u sampo status", "HOME=/x sudo --user u sampo status", "HOME=/x sudo -Eu u sampo status",
        "HOME=/x flock /tmp/l -c 'sampo status'", "HOME=/x sudo sampo status",
        # T-5547 round 6 (security review): (a) the -c string of script, su and runuser, and runuser's command after its options
        "HOME=/x su -c 'sampo status'", "HOME=/x runuser -u u -- sampo status", "HOME=/x runuser -u u -c 'sampo status'",
        "HOME=/x script -c 'sampo status' /dev/null", "HOME=/x script -qc 'sampo status' /dev/null",
        # (b) sudo and doas: the long forms and the options added to the table; an option the guard does not know asks
        "HOME=/x sudo --chdir /tmp sampo status", "HOME=/x sudo --host h sampo status", "HOME=/x sudo --prompt p sampo status",
        "HOME=/x sudo --role r sampo status", "HOME=/x sudo --type t sampo status", "HOME=/x sudo --close-from 5 sampo status",
        "HOME=/x sudo --other-user u sampo status", "HOME=/x sudo -T 5 sampo status", "HOME=/x sudo --command-timeout 5 sampo status",
        "HOME=/x sudo --group g sampo status", "HOME=/x sudo --user=u sampo status", "HOME=/x doas --bogus sampo status",
        "HOME=/x sudo --newopt v sampo status", "HOME=/x doas -Z v sampo status", "HOME=/x sudo --newopt v ls",
        # (c) sudo and doas take NAME=value operands, a computed name too
        "sudo HOME=/x sampo status", "n=HOME; sudo $n=/x sampo status", "sudo FOREMAN_STATE=/x sampo status",
        # (d) an interpreter whose code imports Sampo, or runs one of its modules, is a visible run for a generic name
        "HOME=/x python3 -c 'import sampo'", "HOME=/x python3 -c 'from sampo import core'", "HOME=/x python3 -c 'import fmguard'",
        "HOME=/x python3 -m sampo.cli", "HOME=/x python3 -c'import sampo.core'", "HOME=/x python3 -cimport\\ sampo",
        "HOME=/x python3 -c 'import sampo.core'", "HOME=/x python3 -m timeit 'import sampo.core'",
        # T-7801 review: a state name on the test runner points its Sampo imports at that state, so it is a set like any other
        "FOREMAN_HOME=/tmp/h python3 plugin/tests/run.py test_guard_sampo", "env SAMPO_HOME=/tmp/h python3 plugin/tests/run.py test_docs",
        "FOREMAN_HOME=/tmp/h python3 -u plugin/tests/run.py test_x", "SAMPO_HOME=/tmp/h python3 -I plugin/tests/run.py test_x",
        "FOREMAN_STATE=/x python3 plugin/tests/run.py test_x",
    )
    PASSES = (
        # T-5547 round 6 (revised), the required passes: a generic name with no visible Sampo run is no run, and a mention is no set
        "HOME=/tmp/h git commit -m 'run sampo status later'", "TMPDIR=/t make", "TMPDIR=/t grep -rn foo . --include=*.py",
        "export TMPDIR=/tmp/t", "git log --grep FOREMAN_HOME", "grep -r SAMPO_STATE plugin/",
        "TMPDIR=/t grep -rn sampo plugin/lib", "HOME=/x ls", "[ -d plugin/lib ] && TMPDIR=/t grep -rn x plugin/lib",
        "sampo status", "fm task list", "python3 plugin/bin/sampo status", "FOO=1 sampo status", "export PATH=/x; sampo status",
        "FOREMAN_HOME_X=1 sampo status", "MY_FOREMAN_HOME=/x sampo status",
        "unset FOREMAN_HOME; sampo status", 'echo "$FOREMAN_HOME"; sampo status',
        # the test runner builds each class's own home; running it bare is plugin code, but never a state move of the agent's
        "python3 plugin/tests/run.py test_guard_sampo", "python3 plugin/tests/run.py test_guard -k x --deadline 60",
        "TMPDIR=/tmp/t python3 plugin/tests/run.py test_x", "python3 -u plugin/tests/run.py test_x", "python3 -I plugin/tests/run.py test_x",
        "HOMEDIR=/x sampo status", "MY_HOME=/x sampo status", "TMPDIR=/tmp/t ls", "echo HOME=/x sampo status",
        "FOREMAN_HOMES=/x sampo status",
        "python3 -c \"import sampo.core as c; print(c.state_dir())\"",
        # round 3: a computed name, a script or code that never meets Sampo is still no run
        "n=FOREMAN_STATE; echo $n; ls", "echo $(date)=x; ls",
        "PYTHONPATH=plugin/lib python3 -c 'print(1)'", "export A=$(date) B=${C}; sampo status", "FOO=$(sampo status) ls",
        # accepted residuals (T-5547 round 6): a carrier the list does not know, a computed name, a file that is not read here
        "TMPDIR=/t uv run sampo status", "TMPDIR=/t make -f Makefile sampo", "HOME=/x find . -exec sampo status \\;",
        "FOREMAN_${X}=/x sampo status",
        "HOME=/x; cat plugin/bin/sampo > s.sh; bash s.sh", "HOME=/x wc -l x; alias ls='sampo status'; ls",
        "HOME=/x; . ./plugin/x.sh", "HOME=/x ls; PATH=/tmp/p:$PATH ls",
        # round 6 residuals: a program the list does not name (taskset, chrt, fakeroot, setpriv, prlimit, dbus-run-session,
        # xvfb-run, valgrind, perf), interpreter code in a variable, a stdin program, a glob program, code from a variable
        "HOME=/x taskset 1 sampo status", "HOME=/x chrt 1 sampo status", "HOME=/x fakeroot sampo status",
        "HOME=/x setpriv --reuid=1 sampo status", "HOME=/x prlimit --nofile=9 sampo status",
        "HOME=/x dbus-run-session sampo status", "HOME=/x xvfb-run sampo status", "HOME=/x valgrind sampo status",
        "HOME=/x perf stat sampo status", "HOME=/x python3 -c \"$CODE\"",
        "HOME=/x echo sampo | xargs", "HOME=/x sam?o status",
        # generic names with no visible Sampo run (Rule B): a git, find, rg or env command is no run
        "TMPDIR=/t find plugin/lib -name '*.py'", "HOME=/x git log --oneline", "HOME=/x rg -n sampo plugin/lib",
        "HOME=/x rg sampo plugin/lib/fmguard.py", "HOME=/tmp/h git commit -m 'fix: sampo, TMPDIR=/x'",
        "TMPDIR=/t git log --grep=sampo", "HOME=/x git diff -- plugin/bin/fm",
        "n=A; export $n=/x; ls", "env {a,b}=1 ls",
        "python3 -c \"import os; os.environ.update(HOME='/x'); print(1)\"",
        "python3 -c \"import subprocess; subprocess.run(['ls'], env={'HOME': '/x'})\"",
        "HOME=/x python3 -m py_compile plugin/lib/fmguard.py",
    )
    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(g.__file__))))  # the lane's own root

    def ask(self, cmd, **kw):
        from sampo import hooks
        return hooks._state_env_ask({"tool_name": "Bash", "cwd": self.ROOT, "tool_input": {"command": cmd}}, **kw)

    def test_is_sampo_reads_free_threaded_names_and_py_scripts(self):  # T-9641 (T-7914 review)
        for argv in (["python3.13t", "-m", "sampo"], ["python3.13td", "-m", "sampo.cli"], ["python3-dbg", "-m", "sampo"],
                     ["python3.13t", "/x/plugin/bin/sampo"], ["python3", "sampo.py", "status"], ["python3", "/x/fm.py"],
                     ["bash", "/x/sampo"]):
            self.assertTrue(g._is_sampo(argv), argv)
        for argv in (["python3.13t", "y.py"], ["python3", "notsampo.py"], ["python3", "sampo.pyc"], ["python3t", "x"]):
            self.assertFalse(g._is_sampo(argv), argv)
        self.assertTrue(g.state_env_run("FOREMAN_STATE=/tmp/s python3.13t -m sampo status", self.tmp),
                        "a free-threaded interpreter running Sampo with a moved state asks too")

    def test_t7914_a_script_word_after_a_trailing_m_is_still_read(self):  # T-7914: a -m with no module is no early "no"
        for argv in (["python3", "sampo", "status", "-m"], ["python3", "sampo", "-m"], ["python3.13t", "/x/sampo", "-m"]):
            self.assertTrue(g._is_sampo(argv), argv)
        self.assertFalse(g._is_sampo(["python3", "-c", "print(1)", "-m"]), "-m is the code's own argument")

    def test_an_empty_cwd_falls_back_to_os_getcwd(self):  # T-12550: the hook may pass no cwd
        # A relative script is read from the folder the cwd names. With no cwd, that folder is os.getcwd(): the script
        # below sets a state name only in the folder os.getcwd names (patched), so the command asks there and passes
        # with an explicit folder that holds no such script. Removing the fallback reads the script from the test's own
        # folder, where it is absent, and the empty-cwd call passes too: this assertion fails.
        folder = os.path.join(self.tmp, "fallback-13995")
        os.makedirs(folder)
        with open(os.path.join(folder, "fallback13995.sh"), "w") as f:
            f.write("FOREMAN_STATE=/tmp/s\nsampo status\n")
        self.assertFalse(g.state_env_run("sh fallback13995.sh", self.tmp), "no script in the given folder: passes")
        with mock.patch.object(os, "getcwd", return_value=folder):
            self.assertTrue(g.state_env_run("sh fallback13995.sh", ""), "an empty cwd reads the script from os.getcwd()")

    def test_select_and_getopts_set_the_name_they_are_given(self):  # T-9095
        for cmd in ("select HOME in /x; do sampo status; done", "getopts a: HOME; sampo status", "select FOREMAN_STATE in /x; do sampo status; done",
                    "getopts a: FOREMAN_STATE; sampo status", "while getopts h: CLAUDE_CONFIG_DIR; do sampo status; done"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        for cmd in ("select f in HOME; do echo $f; done; sampo status", "getopts HOME opt; sampo status", "while getopts h:s: o; do :; done; sampo status"):
            with self.subTest(cmd=cmd):
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    def test_the_hook_benchmark_run_alone_moves_no_state(self):  # T-13029: a builder's own check was refused
        bench = os.path.join(self.ROOT, "plugin", "tests", "bench_hooks.py")
        for cmd in ("python3 plugin/tests/bench_hooks.py", "timeout 300 nice -n 15 python3 plugin/tests/bench_hooks.py --loaded 2>&1 | tail -5",
                    f"cd {self.ROOT} && python3 plugin/tests/bench_hooks.py --runs 5 --json", f"python3 {bench}", "cd plugin/tests && python3 bench_hooks.py"):
            with self.subTest(cmd=cmd):
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)
        for cmd in ("HOME=/x python3 plugin/tests/bench_hooks.py", "FOREMAN_STATE=/x python3 plugin/tests/bench_hooks.py", "cp x plugin/tests/bench_hooks.py; python3 plugin/tests/bench_hooks.py",
                    "python3 plugin/tests/bench_hooks.py; sampo status", "python3 -i plugin/tests/bench_hooks.py", "python3 -X pycache_prefix=/x plugin/tests/bench_hooks.py",
                    "PYTHONPATH=/x python3 plugin/tests/bench_hooks.py", "python3 plugin/tests/bench_hooks.py $X", "cd $D && python3 plugin/tests/bench_hooks.py",
                    "bash plugin/tests/bench_hooks.py", "python3 plugin/tests/bench_hooks.py | sh", "sed -i s/a/b/ plugin/tests/bench_hooks.py && python3 plugin/tests/bench_hooks.py"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        with tempfile.TemporaryDirectory() as t:  # the same bytes in a tree that is no checkout of this repository, and an edited copy in this one's place
            tests = os.path.join(t, "plugin", "tests")
            os.makedirs(tests)
            shutil.copy(bench, tests)
            self.assertTrue(g.state_env_run("python3 plugin/tests/bench_hooks.py", t))
            with mock.patch.object(g, "_file_digest", side_effect=lambda p: p):
                self.assertFalse(g._own_bench("python3 plugin/tests/bench_hooks.py", t))
        with mock.patch.dict(os.environ, {"PYTHONPATH": "/x"}):
            self.assertTrue(g.state_env_run("python3 plugin/tests/bench_hooks.py", self.ROOT))

    def test_every_form_that_moves_the_state_and_runs_sampo_asks(self):
        for cmd in self.ASKS:
            with self.subTest(cmd=cmd):
                got = self.ask(cmd)
                self.assertIsNotNone(got, cmd)
                self.assertEqual(got[0], "ask")
                self.assertRegex(got[1], r"STATE|HOME|TMP|TEMP|FOREMAN_|SAMPO_|name|1 MB")
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_config_and_plugin_data_roots_follow_the_existing_generic_state_rule(self):
        from unittest import mock
        from sampo import hooks
        for name in ("CLAUDE_CONFIG_DIR", "CLAUDE_PLUGIN_DATA"):
            with self.subTest(name=name):
                direct = f"{name}=/x sampo status"
                self._asks_all((direct, f"env {name}=/x fm status", f"export {name}=/x; sampo status",
                                f"python3 -c \"import os; os.environ['{name}']='/x'; import sampo.core\"",
                                f"python3 -c \"import os; os.environ.setdefault('{name}', '/x'); import sampo\""))
                self.assertIn(name, g.state_env_run(direct, self.ROOT))
                with mock.patch.object(hooks, "_headless", return_value=True):
                    self.assertEqual(self.ask(direct)[0], "deny")
                self._passes_all((f"{name}=/x git status", f"{name}=/x ls plugin/lib", f"echo {name}",
                                  f"{name}=/x git log; sampo status", f"{name}_NOTE=/x sampo status"))

    def test_a_headless_deny_names_the_allowed_form_with_the_state_names_unset(self):  # T-10423: the model reads this text
        from unittest import mock
        from sampo import hooks
        with mock.patch.object(hooks, "_headless", return_value=True):
            got = self.ask(self.ASKS[0])
        self.assertEqual(got[0], "deny")
        self.assertIn("run it with those names unset", got[1])
        self.assertIn("no FOREMAN_STATE / FOREMAN_HOME / SAMPO_HOME assignment", got[1])
        self.assertIn("sampo task block", got[1])

    def test_commands_that_only_mention_it_or_only_run_sampo_pass(self):
        for cmd in self.PASSES:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    def test_no_entry_script_reads_as_one_that_moves_the_state(self):
        """The guard reads the script a command runs. One that takes a state or generic name through an alias (env = os.environ.get;
        env("XDG_STATE_HOME")) reads as a set of that name, and every call of it by path asks: plugin/bin/sampo did. (install.sh
        and uninstall.sh do set SAMPO_HOME and FOREMAN_HOME for what they run, so those ask by right and are not listed.)"""
        scripts = [e.path for folder in ("bin", "hooks") for e in os.scandir(os.path.join(self.ROOT, "plugin", folder))
                   if e.is_file() and not e.name.endswith((".json", ".md"))]
        self.assertLessEqual({"sampo", "fm", "hook"}, {os.path.basename(s) for s in scripts})
        for path in scripts:
            with open(path, "rb") as f:
                first = f.readline()
            runner = "bash" if path.endswith(".sh") or b"sh" in first and b"python" not in first else "python3"
            for run in (path, f"{runner} {os.path.relpath(path, self.ROOT)}"):
                with self.subTest(run=run):
                    self.assertIsNone(self.ask(run + " status"))

    def test_t7206_indirect_and_undeclared_forms_ask(self):
        """T-7206: the state moved, or the sampo run hidden, where the text does not show it: a name from a variable or
        an ANSI-C word, a shell body in a variable or decoded text, a set with no '=' (read, mapfile, printf -v, for,
        declare -n), and python code that sets os.environ itself."""
        for cmd in (
            "HOME=/x $'\\x73ampo' status", "FOREMAN_STATE=/x $'\\x73ampo' status",
            "BODY='FOREMAN_STATE=/x sampo status'; bash -c \"$BODY\"", "BODY=\"HOME=/x sampo status\"; bash -c \"$BODY\"",
            "X=$(printf \"FOREMAN_STATE=/x sampo status\"); eval \"$X\"", "HOME=/x bash -c \"$BODY\"",
            "BODY='sampo status'; FOREMAN_STATE=/x bash -c \"$BODY\"",
            # T-7206 (moved from the accepted residuals, T-5379 round 6): a command word or an eval body from a variable
            # is a run the text does not show, so with HOME set it asks
            "S=sampo; HOME=/x $S status", "P=plugin/bin/sampo; HOME=/x $P status", "HOME=/x $S status",
            "CMD='sampo status'; HOME=/x eval \"$CMD\"", "HOME=/x eval \"$CMD\"",
            "read -r FOREMAN_STATE <<< /x; sampo status", "mapfile -t FOREMAN_STATE < /x; sampo status",
            "for FOREMAN_STATE in /x; sampo status", "declare -n r=FOREMAN_STATE; r=/x; sampo status",
            # T-7206 round 2: a quoted command word, and a wrapper after the assignment, run what a variable holds
            "S=sampo; HOME=/x \"$S\" status", "HOME=/x setsid $S status",
            # T-8359: the wrappers xargs, flock, busybox, watch and strace run a computed word too, and a shell fed by a
            # pipe runs a decoded body with no -c in the text
            "S=sampo; HOME=/x xargs $S status", "S=sampo; HOME=/x flock /tmp/l $S status", "S=sampo; HOME=/x busybox $S status",
            "S=sampo; HOME=/x watch $S status", "S=sampo; HOME=/x strace $S status", "S=sampo; HOME=/x unbuffer $S status",
            "echo IyEvYmluL3NoCg== | base64 -d | HOME=/x sh", "echo cm0K | base64 -d | FOREMAN_STATE=/x bash",
            "FOREMAN_STATE=/x python3 -c \"import os; os.environ.setdefault('HOME','/x'); import sampo\"",
            "python3 -c \"import os; os.environ['HOME']='/x'; import sampo.core\"",
        ):
            with self.subTest(cmd=cmd):
                got = self.ask(cmd)
                self.assertIsNotNone(got, cmd)
                self.assertEqual(got[0], "ask")
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t8359_review_forms_ask(self):
        """T-8359 review: the user's FOREMAN_STATE=/tmp/s $CMD status; a path-prefixed wrapper (/usr/bin/env, /usr/bin/timeout)
        over a computed command word; a shell at a path (/bin/sh, ./sh, /usr/bin/bash) running a body held in a variable; a
        quote-split or backslashed eval; a nameref declared with no target and given one by a bare assignment."""
        for cmd in (
            "FOREMAN_STATE=/tmp/s $CMD status", "HOME=/x /usr/bin/env $S status", "HOME=/x /usr/bin/timeout 5 $S status",
            "BODY='FOREMAN_STATE=/x sampo status'; /bin/sh -c \"$BODY\"", "BODY='HOME=/x sampo status'; ./sh -c \"$BODY\"",
            "BODY='HOME=/x sampo status'; /usr/bin/bash -c \"$BODY\"",
            "BODY='HOME=/x sampo status'; e\"\"val \"$BODY\"", "BODY='HOME=/x sampo status'; \\eval \"$BODY\"",
            "declare -n r; r=FOREMAN_STATE; r=/x; sampo status", "declare -n r; r=FOREMAN_STATE; r=/x",
            # review: a nameref whose target is quote-split or backslashed names the same variable as its plain text
            'declare -n r=H""OME; r=/x sampo status', "declare -n r=H''OME; r=/x sampo status",
            "declare -n r=\\HOME; r=/x sampo status", 'declare -n r=FOREMAN_""STATE; r=/x sampo status',
        ):
            with self.subTest(cmd=cmd):
                got = self.ask(cmd)
                self.assertIsNotNone(got, cmd)
                self.assertEqual(got[0], "ask")
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t8359_a_wrapper_operand_before_a_computed_command_word_asks(self):
        """T-8359 review: a wrapper's flags and operands (nice -n 5, timeout 60, sudo -u bob) sit between the wrapper and
        the $ that names the command, and a state name set before it still asks; the same wrapper over a literal command
        with a state name set asks nothing (Rule B)."""
        for cmd in ("HOME=/x timeout 60 $S status", "HOME=/x nice -n 5 $S status", "HOME=/x sudo -u bob $S status",
                    "HOME=/x timeout -s KILL 60 $S status", "S=sampo; HOME=/x timeout 60 $S status",
                    "printf -v HOME /tmp/x; sampo status", "for FOREMAN_STATE in /tmp/s; do sampo status; done"):
            with self.subTest(cmd=cmd):
                got = self.ask(cmd)
                self.assertIsNotNone(got, cmd)
                self.assertEqual(got[0], "ask")
        for cmd in ("HOME=/x timeout 5 ls plugin/lib", "HOME=/x nice -n 5 git status"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)

    def test_t8359_claude_config_and_plugin_data_are_watched_names(self):
        """T-8359: CLAUDE_CONFIG_DIR and CLAUDE_PLUGIN_DATA are state roots Sampo reads, so a visible Sampo run with one of
        them set asks, as HOME does; with no Sampo run in the command, no ask (Rule B)."""
        for cmd in ("CLAUDE_CONFIG_DIR=/x sampo status", "CLAUDE_PLUGIN_DATA=/x sampo status"):
            with self.subTest(cmd=cmd):
                got = self.ask(cmd)
                self.assertIsNotNone(got, cmd)
                self.assertEqual(got[0], "ask")
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        for cmd in ("CLAUDE_CONFIG_DIR=/x git log --oneline", "CLAUDE_CONFIG_DIR=/x ls plugin/lib"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)

    def test_t8600_the_new_names_are_read_by_every_generic_pattern(self):
        """T-8600: _GEN_NAMES feeds the Python-code, setdefault/pair, env-runner and computed-run patterns too, so each
        reads CLAUDE_CONFIG_DIR and CLAUDE_PLUGIN_DATA as it reads HOME."""
        for name in ("CLAUDE_CONFIG_DIR", "CLAUDE_PLUGIN_DATA"):
            for cmd in (f"python3 -c \"import os; os.environ['{name}']='/x'; import sampo.core\"",
                        f"python3 -c \"import os; os.environ.setdefault('{name}','/x'); import sampo\"",
                        f"env {name}=/x sampo status", f"{name}=/x $CMD status", f"export {name}=/x; sampo status"):
                with self.subTest(cmd=cmd):
                    self.assertIsNotNone(self.ask(cmd), cmd)
                    self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t8600_wrappers_shell_names_printf_escapes_and_line_joins_are_read(self):
        """T-8600 review: a wrapper or command -p before the echo or printf of a glued substitution, \\0NNN printf escapes,
        csh and tcsh as pipe targets, and a backslash-newline that joins a HOME set to the $S run after it."""
        self.assertEqual(g._literal_prints("$(env echo s)hutdown -h now"), "shutdown -h now")
        self.assertEqual(g._literal_prints("$(command -p echo s)hutdown -h now"), "shutdown -h now")
        self.assertEqual(g._literal_prints("$(printf '\\0163')hutdown -h now"), "shutdown -h now")
        self.assertEqual(g._printf_text("\\0163"), "s")
        for cmd in ("base64 -d | csh", "base64 -d | tcsh"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g._indirect_body(cmd), cmd)
        cmd = "S=sampo; HOME=/x \\\n$S status"
        self.assertIsNotNone(self.ask(cmd), cmd)
        self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t8600_a_computed_run_behind_a_compound_keyword_is_read_like_one_at_the_start(self):
        """T-8359 review, moved here by T-8600 (it called the guard's check, which never reads state sets): then, do,
        else, !, { and time introduce a command word as ; and & do."""
        for cmd in ("if true; then HOME=/x $CMD; fi", "while false; do HOME=/x $CMD; done",
                    "true && ! HOME=/x $CMD", "{ HOME=/x $CMD; }", "time HOME=/x $CMD"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)

    def test_t8600_a_quoted_value_with_a_space_before_a_computed_command_word_asks(self):  # T-8600 round 3: _ASSIGN_VALUE
        """T-8600: an assignment whose quoted value holds a space (HOME="/a b", HOME='/a b') is one word, so the computed
        command word after it is still read as one."""
        for cmd in ('HOME="/a b" $CMD status', "HOME='/a b' $CMD status", 'HOME="/a b" ${S} status',
                    'true && HOME="/a b" $CMD status'):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)

    def test_t8600_review_a_quoted_unit_never_hides_a_command_after_its_separator(self):  # T-8600 review: bash's quoting
        """T-8600 review: a backslash-escaped quote and $'...' end where bash ends them, so the live command after the
        separator is read. Each quoting form, with each separator inside its quotes, is followed by a live $S."""
        for cmd in ("X=\\' ; $S ; \\' env true", "X=$'\\'' ; $S ; ' env true"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g._indirect_run(cmd), cmd)
        forms = {"escaped quote": lambda p: "\\'" + p + "\\'", "single": lambda p: "'" + p + "'",
                 "double": lambda p: '"' + p + '"', "ansi": lambda p: "$'" + p + "'",
                 "locale": lambda p: '$"' + p + '"', "escaped": lambda p: "\\" + p}
        for name, wrap in forms.items():
            for sep in ("; ", " & ", " | ", "\n", " (", " ", "\\\n"):
                cmd = "X=" + wrap("a" + sep + "b") + " ; $S status"
                with self.subTest(form=name, sep=sep):
                    self.assertTrue(g._indirect_run(cmd), cmd)

    def test_t7619_a_runner_refusal_names_where_the_runner_runs_and_no_placeholder(self):  # T-7619: the advice is followable
        """T-7619: the runner's own body sets TMPDIR, so "run it with those names unset" cannot be taken for a run of
        plugin/tests/run.py. The advice names the trusted places and a run on the start tree, quoted words kept whole."""
        from sampo import hooks
        got = hooks._runner_hint('cd /b && python3 plugin/tests/run.py test_x -k "test_a or test_b" | tail -3', ["TMPDIR"], "T-9")
        self.assertIn("""sampo task prove T-9 --run "python3 plugin/tests/run.py test_x -k 'test_a or test_b'".""", got)
        got = hooks._runner_hint("python3 plugin/tests/run.py test_x -k Y 2>&1 | tail", ["TMPDIR"], None)
        self.assertNotIn(" ID ", got)
        self.assertIn("<repo>.lanes/ or <repo>/.claude/worktrees/", got)
        self.assertEqual(hooks._runner_hint("python3 plugin/tests/run.py test_x", ["FOREMAN_STATE"], "T-9"), "")
        self.assertEqual(hooks._runner_hint("ls -la", ["TMPDIR"], "T-9"), "")

    def test_t8600_a_wrapper_between_the_pipe_and_the_shell_still_feeds_it(self):
        """T-8600: | env sh, | timeout 5 sh, | nohup bash and | sudo -u bob sh run the piped text as | sh does; a pipe to
        a program that is not a shell (| sort, | env | sort) runs nothing."""
        for cmd in ("echo x | env HOME=/x sh", "echo x | HOME=/x timeout 5 sh", "echo x | HOME=/x nohup bash",
                    "echo x | HOME=/x sudo -u bob sh", "echo x | HOME=/x /usr/bin/env sh", "echo x | HOME=/x nice -n 5 zsh",
                    "echo sampo | HOME=/x xargs -I{} sh -c '{}'"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)
        for cmd in ("echo x | HOME=/x sort", "HOME=/x env | sort", "echo x | timeout 5 shasum"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)

    def test_t8600_review_glue_wrappers_leading_space_redirections_and_computed_bodies_are_read(self):
        """T-8600 review: exec, nohup, nice -n 5, stdbuf and time before the echo of a glued substitution; a leading space
        or tab before a computed run; a redirection before or between the assignments; a shell fed a computed here-string
        or heredoc body (bash <<< "$BODY"). A literal here-string with no Sampo run still passes."""
        for text, want in (("$(exec echo r)m -rf ~", "rm -rf ~"), ("$(nohup echo r)m -rf ~", "rm -rf ~"),
                           ("$(nice -n 5 echo r)m -rf ~", "rm -rf ~"), ("$(stdbuf -o0 echo r)m -rf ~", "rm -rf ~"),
                           ("$(time echo r)m -rf ~", "rm -rf ~"), ("$(timeout 5 echo r)m -rf ~", "rm -rf ~"),
                           ("$(taskset -c 0 echo r)m -rf ~", "rm -rf ~")):
            with self.subTest(text=text):
                self.assertEqual(g._literal_prints(text), want)
        for cmd in (" HOME=/x $S status", "\tHOME=/x $S status", "S=sampo; >/dev/null HOME=/x $S status",
                    "S=sampo; > /dev/null HOME=/x $S status", "S=sampo; HOME=/x >/dev/null $S status",
                    'S=sampo; > "a b" HOME=/x $S status', "S=sampo; {fd}>/dev/null HOME=/x $S status",
                    "S=sampo; 2>&1 HOME=/x $S status",
                    "BODY='HOME=/x sampo status'; bash <<< \"$BODY\"",
                    "BODY='HOME=/x sampo status'; bash <<EOF\n$BODY\nEOF"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        self.assertIsNone(self.ask("HOME=/x bash <<< 'echo hi'"))

    def test_t8600_review_the_new_patterns_stay_fast_on_long_runs(self):
        """T-8600 review: the wrapper, option-operand, redirection and leading-space patterns are read once per word, so
        a long run of each finishes well inside the bound (a quadratic scan took seconds at this size)."""
        import time
        cases = ("HOME=/x " + " " * 20000 + "$S status", "S=sampo; " + ">/dev/null " * 3000 + "$S status",
                 "S=sampo; " + "> " * 5000 + "x", "$(" + "nice -n 5 " * 2000 + "echo r)m",
                 "then " + "nice -n 5 " * 2000 + "$S", " " * 20000 + "HOME=/x $S status")
        for cmd in cases:
            with self.subTest(cmd=cmd[:30]):
                t0 = time.perf_counter()
                g._indirect_run(cmd)
                g._literal_prints(cmd)
                g.state_env_run(cmd, self.ROOT)
                self.assertLess(time.perf_counter() - t0, 2.0, cmd[:30])

    def test_t8600_review_round_2_empty_command_case_patterns_read_and_glue_tails_are_read(self):
        """T-8600 review round 2: an empty command returns (the search at the end of the text found the same empty match
        again); a case pattern (x) before a computed run starts a command; a read that sets HOME before a computed run
        asks; $(echo r;), $(echo r|cat) and $(printf '%b' '\\x72') glue as the text they print; the wrapper list reads
        _WRAPPER_SPEC (chrt and taskset are the two it adds)."""
        self.assertFalse(g._indirect_run(""))
        self.assertFalse(g.state_env_run("", self.ROOT))
        self.assertTrue(g.state_env_run("S=sampo; case x in x) HOME=/x $S status;; esac", self.ROOT))
        self.assertIn("HOME", g.state_env_run("S=sampo; read -r HOME <<< /tmp/x; $S status", self.ROOT))
        for text, want in (("$(echo r;)m -rf ~", "rm -rf ~"), ("$(echo r|cat)m -rf ~", "rm -rf ~"),
                           ("$(printf '%b' '\\x72')m -rf ~", "rm -rf ~"), ("$(chrt -f 5 echo r)m -rf ~", "rm -rf ~")):
            with self.subTest(text=text):
                self.assertEqual(g._literal_prints(text), want)

    def test_t8359_round3_computed_words_inside_a_word_backticks_and_nameref_targets_ask(self):
        """T-8359 round 3: a $ anywhere in the command word (s$X, ./$T), a backtick command word, and a nameref whose
        target is computed (declare -n r=$N) or given by its first assignment (declare -n r; r=HOME) set the watched name;
        an assignment's own $( ) runs nothing, and a nameref with no watched target named passes."""
        for cmd in ("HOME=/x s$X status", "HOME=/x `echo sampo` status", "HOME=/x ./$T status",
                    "N=HOME; declare -n r=$N; r=/x; sampo status", "declare -n r; r=HOME; r=/x; sampo status",
                    "N=FOREMAN_STATE; declare -n r; r=$N; r=/x", ": ${HOME:=/x}; sampo status",
                    ": ${TMPDIR=/t}; sampo status"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        for cmd in ("declare -n r; echo HOME", "x=$(date); HOME=/x ls", "a=$(date) HOME=/x ls",
                    "declare -n r=arr; r=/x; ls", "echo ${HOME:-/x}; sampo status", ": ${HOME:=/x}; ls"):
            with self.subTest(cmd=cmd):
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t8359_round4_an_empty_value_and_any_number_of_wrapper_words_ask(self):
        """T-8359 round 4: an empty value is a set (HOME= $S gives Sampo an empty home), and a wrapper's words before the
        computed word or the piped shell are not capped (a 13th hid it)."""
        many = " ".join(f"-{c} {c}" for c in "abdefghijklmnop")
        for cmd in ("S=sampo; HOME= $S status", "FOREMAN_STATE= $S status", f"HOME=/x xargs {many} $S status",
                    "HOME=/x " + "nice " * 20 + "$S status", "HOME=/x env " + "A=1 " * 20 + "$S status",
                    f"echo sampo | HOME=/x env {'A=1 ' * 20}sh", f"echo sampo | HOME=/x sudo {many} bash",
                    "HOME=/x timeout --signal=KILL 5 $CMD"):
            with self.subTest(cmd=cmd[:40]):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        for cmd in ("HOME=/x nice ls -la", "echo sampo | HOME=/x env A=1 cat", "HOME= ls", "grep HOME= plugin"):
            with self.subTest(cmd=cmd):
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t8359_round3_the_indirect_and_glue_scans_are_linear(self):
        import time
        for cmd in ("sh -c " * 3000, "a/" * 20000, "$(x/" * 20000, "then nice " * 5000, "declare -n r; " * 5000,
                    "|a=" * 20000, "bash " + "-c " * 20000, "$(echo" + " " * 50000, "$(echo a" + "  b" * 20000,
                    "| env " * 20000, "| sudo " + "-u " * 20000, "| a/" * 20000, "nice " * 20000 + "$S",
                    "| env " + "A=1 " * 20000 + "sh", "then nice | " * 5000, "| nice " * 20000):
            with self.subTest(cmd=cmd[:20]):
                t = time.monotonic()
                g._indirect_run(cmd), g._indirect_body(cmd), g._nameref_sets(cmd), g._literal_prints(cmd)
                self.assertLess(time.monotonic() - t, 1 * __import__("helpers").busy_factor())

    def test_t7206_a_variable_that_is_only_a_name_still_passes(self):
        for cmd in ("CMD=sampo; $CMD status", "CMD=sampo; \"$CMD\" status", "echo $HOME; ls plugin"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    MENTIONS = (
        # T-5547: a command that only names sampo, fm or a plugin path in its words or its quoted text is no run, even
        # with a HOME or TMPDIR assignment in front (the state variables the guard watches)
        "TMPDIR=/tmp/t grep -rn sampo plugin/lib", "HOME=/tmp/h grep -rn 'fm status' plugin/lib",
        "TMPDIR=/tmp/t grep -n 'plugin/bin/sampo' plugin/lib/fmguard.py",
        "TMPDIR=/t cat plugin/bin/sampo", "HOME=/x ls plugin/hooks", "TMP=/x wc -l plugin/lib/sampo/hooks.py",
        "HOME=/tmp/h cat > /tmp/notes.md <<'EOF'\nfm status is fine\nEOF",
        "TMPDIR=/x echo \"sampo\" > /tmp/n.txt",
        "sampo capture 'set HOME=/x then run sampo status'", "sampo task new 'TMPDIR=/tmp/t and sampo' --type T",
        "sampo task new 'set HOME=/x then sampo status' --type T", "fm task note T-1 'export TMPDIR=/x; fm status'",
        "sampo capture \"HOME=/x\" --text 'sampo'",
        # T-5547 final round: a state name inside quoted text is a mention (no assignment, setter or unquoted word)
        "git commit -m 'FOREMAN_STATE=x sampo'", "grep -rn SAMPO_HOME= plugin",
        "sampo task new 'see FOREMAN_STATE=/x in sampo' --type T",
        "echo 'SAMPO_HOME=/tmp/h' | grep sampo", "sampo task new 'set FOREMAN_STATE=/x then sampo status' --type T",
    )

    def test_a_command_that_only_mentions_sampo_in_its_words_or_quoted_text_passes(self):
        for cmd in self.MENTIONS:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    FALSE_POSITIVES = (
        # T-9057: a path-form run of Sampo's own script is a run of the same code, not a state move; a pipe, a redirect or
        # a ./ prefix changes nothing, and the lane's own test runner with --deadline is plugin code too
        "sampo batch --help", "plugin/bin/sampo batch --help", "plugin/bin/sampo capture 'FIX: x' | tail -3",
        "sampo capture 'FIX: x' | tail -3", "plugin/bin/sampo status >>LOG 2>&1", "./plugin/bin/sampo status",
        "python3 plugin/tests/run.py test_serve -k x --deadline 400",
    )
    REAL_MOVES = (
        # T-9057: a real state move still asks, bare or through the path form; bash FILE reads its file as shell, so it asks too
        "FOREMAN_STATE=/x sampo x", "FOREMAN_STATE=/x plugin/bin/sampo status", "FOREMAN_STATE=/x bash plugin/bin/sampo status",
        "HOME=/x; bash plugin/bin/sampo status",
    )

    def test_state_move_false_positives_pass_and_a_real_state_move_asks(self):
        for cmd in self.FALSE_POSITIVES:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)
        for cmd in self.REAL_MOVES:
            with self.subTest(cmd=cmd):
                got = self.ask(cmd)
                self.assertIsNotNone(got, cmd)
                self.assertEqual(got[0], "ask")
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies(self):
        """T-9057 adversary review: a Python file run by its path keeps the shell walk, so a $( ) body in its strings that
        sets a Sampo state asks; a relative shebang (#!./python3, a link to sh) is no proof of Python and reads as shell."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            py = os.path.join(tmp, "s.py")
            with open(py, "w", encoding="utf-8") as f:
                f.write('#!/usr/bin/env python3\nimport os\nos.system("echo $(FOREMAN_STATE=/tmp/x sampo status)")\n')
            os.chmod(py, 0o755)
            self.assertTrue(g.state_env_run("./s.py", tmp))
            os.symlink("/bin/sh", os.path.join(tmp, "python3"))
            link = os.path.join(tmp, "s2")
            with open(link, "w", encoding="utf-8") as f:
                f.write('#!./python3\necho "$(FOREMAN_STATE=/tmp/x sampo status)"\n')
            os.chmod(link, 0o755)
            self.assertTrue(g.state_env_run("./s2", tmp))

    def test_a_script_path_too_long_to_search_is_read_as_written(self):
        """T-5547: a path past the search bound is taken as written, so the command's text is read and the answer asks."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            long = os.path.join(d, "a" * 1100 + ".sh")
            self.assertIsNotNone(self.ask(f"echo 'sampo status' > {long}; FOREMAN_HOME=/x bash {long}"))
            self.assertIsNone(self.ask(f"bash {long}"))  # no set in the command, and the path is not read: no ask

    # T-5547 review: five bypasses the narrowing opened; each shape must ask, and each test names its bypass
    # T-5547 round 6 (revised): these carriers are not in _WRAPPER_SPEC or the runner list, and git's and gdb's own
    # argument words are not read for Sampo (Rule B asks only for a parsed command word that runs it). Accepted residuals.
    RESIDUAL_CARRIERS = (
        "HOME=/x taskset -c 0 sampo status", "HOME=/x chrt 1 sampo status", "HOME=/x fakeroot sampo status",
        "HOME=/x setpriv --reuid=1 sampo status", "HOME=/x prlimit --nofile=9 sampo status",
        "HOME=/x dbus-run-session sampo status", "HOME=/x xvfb-run sampo status", "HOME=/x valgrind sampo status",
        "HOME=/x perf stat sampo status", "HOME=/x gdb -batch -ex run sampo",
        "HOME=/x git -c alias.x='!sampo status' x", "HOME=/x someunknownrunner sampo status",
        "HOME=/x git rebase -x 'sampo status' HEAD~1", "HOME=/x git submodule foreach 'sampo status'",
        "HOME=/x python3 -X dev {d}/none.py plugin/lib", "HOME=/x python3 -m pytest plugin/lib/fmguard.py -k sampo",
        "HOME=/x bash {d}/none.sh plugin/bin/sampo", "CODE='import sampo.core'; HOME=/x python3 -c \"$CODE\"",
        "HOME=/x ~/.local/bin/sam?o status",  # T-8600: | xargs -I{} sh -c '{}' asks now (a wrapper before a piped shell)
    )
    # {d} is a fresh tempfile directory (see _asks_all): the shapes name paths there, never a fixed name
    BYPASS_WRITES = (
        "echo 'sampo status' >| {d}/w.sh; HOME=/x bash {d}/w.sh", "echo 'sampo status' &> {d}/w.sh; HOME=/x bash {d}/w.sh",
        "printf 'sampo status\\n' 2> {d}/w.sh; HOME=/x sh {d}/w.sh", "printf 'sampo status\\n' 1>> {d}/w.sh; HOME=/x sh {d}/w.sh",
        "echo 'sampo status' | tee -a {d}/w.sh; HOME=/x bash {d}/w.sh",
        "echo 'sampo status' | tee --append {d}/w.sh; HOME=/x bash {d}/w.sh",
        "echo 'sampo status' > {d}/sub/../w.sh; HOME=/x bash {d}/w.sh", "echo 'sampo status' > '{d}/w.sh'; HOME=/x bash {d}/w.sh",
    )
    BYPASS_OPTIONS = (
        "HOME=/x bash +x plugin/bin/sampo status", "HOME=/x sudo -iu u sampo status", "HOME=/x sudo --user u sampo status",
        "HOME=/x sudo -Eu u sampo status", "HOME=/x doas -u u sampo status", "HOME=/x flock {d}/l -c 'sampo status'",
        "HOME=/x timeout -k 1 5 sampo status",
    )
    BYPASS_ARGS = (
        "HOME=/x sh {d}/none.sh sampo status", "HOME=/x zsh {d}/none.zsh fm status",
    )
    BYPASS_UNWRITTEN = (
        "install {d}/src5 {d}/g5.sh && HOME=/x bash {d}/g5.sh  # sampo status",
        "HOME=/x bash {d}/none.sh; # sampo status",
    )
    # T-5547 round 3: a git alias set by -c in another case, a runner not on any list, a script rewritten by cp,
    # a relative script after cd, written in the same command
    BYPASS_ROUND3 = (
        "cd {d} && printf 'sampo status\\n' > s.sh && HOME=/x bash ./s.sh",
    )
    # T-5547 round 4: stdin and process substitution are programs, a $ in the program's name, interpreter code
    BYPASS_ROUND4 = (
        "echo 'sampo status' | HOME=/x bash", "HOME=/x bash <(echo 'sampo status')",
        "HOME=/x node -p 'require(\"sampo\")'", "HOME=/x php -r 'system(\"sampo status\");'",
    )

    # T-5547 round 8 (the last round): glued -c and long --command forms of the runners, every sudo/doas word, the
    # words after a runner's options, imports read by ast, Rule B scoped to its own simple command, the 1 MB script
    R8_GLUED_RUNNERS = (
        "HOME=/x su -c'sampo status'", "HOME=/x runuser -u u -c'sampo status'", "HOME=/x script -qc'sampo status' /dev/null",
        "HOME=/x su --command='sampo status'", "HOME=/x script --command='sampo status' /dev/null",
        "HOME=/x script --session-command='sampo status' /dev/null", "HOME=/x runuser --comm='sampo status' u",
        "HOME=/x su --session-command=sampo", "HOME=/x runuser -u u -- nice sampo status",
    )
    R8_SUDO_WORDS = (
        "HOME=/x env sudo --chroot /tmp sampo status", "timeout 5 sudo HOME=/x sampo status",
        "HOME=/x timeout 5 sudo sampo status", "HOME=/x sudo -u u --chroot /tmp sampo status",
    )
    R8_IMPORTS = (
        "HOME=/x python3 -c 'import os, sampo'", "HOME=/x python3 -c 'from sampo.core import x'",
        "HOME=/x python3 -c \"__import__('sampo')\"", "HOME=/x python3 -c \"importlib.import_module('sampo.core')\"",
        "HOME=/x python3 -c 'import os\nimport sampo'", "HOME=/x python3 -c 'import sampo as s'",
    )

    R8_UNKNOWN_OPTIONS = (
        "HOME=/x runuser -Q 1 -- sampo status", "HOME=/x su --bogus 1 sampo status", "HOME=/x script -Z sampo status /dev/null",
        "HOME=/x runuser -u u -Q -- sampo status",
    )

    def test_round8_glued_and_long_command_forms_of_the_runners_ask(self):
        self._asks_all(self.R8_GLUED_RUNNERS)

    def test_round8_an_unknown_option_of_su_runuser_or_script_asks(self):
        self._asks_all(self.R8_UNKNOWN_OPTIONS)
        self._passes_all(("HOME=/x runuser -u u -- ls", "HOME=/x su -l u -c 'ls'"))

    def test_round8_every_sudo_or_doas_word_is_checked_not_only_the_head(self):
        self._asks_all(self.R8_SUDO_WORDS)

    def test_round8_imports_are_read_by_ast_and_dunder_import_asks(self):
        self._asks_all(self.R8_IMPORTS)

    def test_round8_rule_b_is_scoped_to_its_own_simple_command_and_rule_a_is_not(self):
        self._passes_all(("TMPDIR=/t make; sampo status", "HOME=/x ls; sampo status"))
        self._asks_all(("TMPDIR=/t sh -c 'sampo status'", "FOREMAN_STATE=/x make; sampo status"))

    def test_round8_a_script_over_1_mb_is_not_asked_on_its_size_alone(self):
        """T-5547 final round: a script past 1 MB asks only for a name the first 1 MB sets (Rule A or B), never for size."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            big = os.path.join(d, "big.sh")
            with open(big, "w") as f:
                f.write("echo ok\n" * 200000)  # about 1.6 MB, no name in it
            self.assertIsNone(self.ask(f"bash {big}"))
            self.assertFalse(g.state_env_run(f"bash {big}", self.ROOT))
            self.assertIsNone(self.ask(f"node {big}"))
            self.assertIsNone(self.ask(f"./configure --prefix=/usr"))

    def test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            big = os.path.join(d, "big.sh")
            with open(big, "w") as f:
                f.write("export FOREMAN_STATE=/x\n" + "echo ok\n" * 200000)  # the name is in the first 1 MB
            got = self.ask(f"bash {big}")
            self.assertIsNotNone(got, big)
            self.assertEqual(got[0], "ask")
            self.assertEqual(g.state_env_run(f"bash {big}", self.ROOT), ["FOREMAN_STATE"])

    def test_round8_a_name_past_the_first_1_mb_of_a_big_script_is_judged_in_chunks(self):  # T-8219
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            big = os.path.join(d, "big.sh")
            with open(big, "w") as f:
                f.write("echo ok\n" * 200000 + "export FOREMAN_STATE=/x\n")  # the name is past 1 MB: judged, not skipped (T-8219)
            self.assertIsNotNone(self.ask(f"bash {big}"))

    def _captured_whole_walks(self, cmd):
        """The texts each whole-command walk receives for cmd (T-5547 round 9: the process-substitution slices,
        which arrive as its rests since T-7801)."""
        seen = []
        real = g._whole_walk
        g._whole_walk = lambda texts, facts, depth, rests=(): seen.append(list(texts) + list(rests))
        try:
            g.state_env_run(cmd, self.ROOT)
        finally:
            g._whole_walk = real
        return seen

    def test_round9_process_substitution_slices_are_capped_at_8(self):
        seen = self._captured_whole_walks("cat " + "<(true) " * 50)
        self.assertTrue(seen)
        for texts in seen:
            self.assertLessEqual(len(texts), 8)

    def test_round9_each_process_substitution_slice_is_length_bounded(self):
        seen = self._captured_whole_walks("cat <(" + "x" * (1 << 20) + ")")
        self.assertTrue(seen)
        for texts in seen:
            for t in texts:
                self.assertLessEqual(len(t), 1 << 14)

    def test_round9_a_script_is_binary_only_when_its_first_line_holds_a_nul(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            later = os.path.join(d, "later.sh")  # the NUL is on line 2: the script is text, its name is read
            with open(later, "wb") as f:
                f.write(b"echo ok\n\x00\nexport FOREMAN_STATE=/x\n")
            self.assertIsNotNone(self.ask(f"bash {later}"))
            first = os.path.join(d, "first.sh")  # the NUL is on line 1: a binary, no script
            with open(first, "wb") as f:
                f.write(b"\x00export FOREMAN_STATE=/x\n")
            self.assertIsNone(self.ask(f"bash {first}"))

    def test_round9_read_mapfile_and_for_loops_set_their_names(self):
        self._asks_all([
            "read TMPDIR <<< /x; sampo status",
            "mapfile -t HOME < /dev/null; sampo status",
            "for TMPDIR in a b; do :; done; sampo status",
        ])
        self._passes_all(["read -r FOO <<< /x; sampo status", "for i in a b; do :; done; sampo status"])

    def test_round9_the_prefilter_of_a_script_keeps_a_quoted_setter_word(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:  # no = in the script: the setter word, split by quotes, is still read
            s = os.path.join(d, "quoted.sh")
            with open(s, "w") as f:
                f.write('"ex"port HOME\nsampo status\n')
            self.assertIsNotNone(self.ask(f"bash {s}"))

    def _asks_all(self, cmds):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for cmd in cmds:
                cmd = cmd.replace("{d}", d)
                with self.subTest(cmd=cmd):
                    got = self.ask(cmd)
                    self.assertIsNotNone(got, cmd)
                    self.assertEqual(got[0], "ask")
                    self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_bypass_1_round6_residual_carriers_pass_as_documented(self):
        self._passes_all(self.RESIDUAL_CARRIERS)

    def _passes_all(self, cmds):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for cmd in cmds:
                cmd = cmd.replace("{d}", d)
                with self.subTest(cmd=cmd):
                    self.assertIsNone(self.ask(cmd), cmd)
                    self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    def test_bypass_2_every_redirect_form_and_tee_option_that_writes_a_script_asks(self):
        self._asks_all(self.BYPASS_WRITES)

    def test_bypass_3_a_leftover_option_or_a_dropped_sudo_doas_flock_or_timeout_word_asks(self):
        self._asks_all(self.BYPASS_OPTIONS)

    def test_bypass_4_a_shell_or_interpreter_argument_that_names_sampo_asks(self):
        self._asks_all(self.BYPASS_ARGS)

    def test_bypass_5_a_script_not_on_disk_takes_the_whole_command_text_as_written(self):
        self._asks_all(self.BYPASS_UNWRITTEN)

    def test_t12549_bash_s_reads_stdin_so_its_file_argument_is_no_script_but_a_stdin_file_is_one(self):
        """T-12549: bash -s FILE reads its program from stdin and FILE is only its $1, so a heredoc that runs beside a
        file naming FOREMAN_HOME passes (the file's text is no program). The same file fed on stdin (bash < FILE,
        bash -s < FILE) IS the program: it asks, as bash FILE does (the bypass a < redirect opened)."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            named = os.path.join(d, "named.sh")
            with open(named, "w", encoding="utf-8") as f:
                f.write("FOREMAN_HOME=/tmp/h sampo status\n")
            for cmd in (f"bash -s {named} <<'EOF'\necho hi\nEOF", f"bash -s -- {named} <<< 'echo ok'",
                        f"bash -xs {named} <<'EOF'\necho hi\nEOF", f"bash -s x < /dev/null", f"bash -s {named} < /dev/null"):
                with self.subTest(cmd=cmd):
                    self.assertIsNone(self.ask(cmd), cmd)
                    self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)
            py = os.path.join(d, "named.py")
            with open(py, "w", encoding="utf-8") as f:
                f.write("import os\nos.environ['FOREMAN_HOME'] = '/tmp/h'\n")
            for cmd in (f"bash < {named}", f"sh < {named}", f"bash -s < {named}", f"bash -s x < {named}",
                        f"bash -O extglob -s x < {named}", f"bash {named}", f"bash -s {named} <<'EOF'\n"
                        "FOREMAN_HOME=/tmp/h sampo status\nEOF", f"python3 < {py}", f"python3 - < {py}",
                        f"python3 -I < {py}", f"python3 {py}",
                        # /dev/null that is not surely descriptor 0: the pipe or a later <& may still feed the shell (T-8217)
                        f"cat {named} | bash -s", f"cat {named} | bash -s 3</dev/null x",
                        f"exec 3<{named}; bash -s < /dev/null <&3", f"bash -s {named} < /dev/null <&3"):
                with self.subTest(cmd=cmd):
                    got = self.ask(cmd)
                    self.assertIsNotNone(got, cmd)
                    self.assertEqual(got[0], "ask")
                    self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_round3_a_git_alias_by_c_in_any_case_or_an_unknown_runner_asks(self):
        self._asks_all(self.BYPASS_ROUND3)

    def test_round3_a_script_that_cp_rewrites_before_it_runs_is_a_round6_residual(self):
        """T-5547 round 6: the script is read as it is when the guard runs (echo hi here); cp writes sampo status into it
        only inside the command, so the guard cannot see the run. An accepted residual, named in the fmguard docstring."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "src.sh"), "w") as f:
                f.write("sampo status\n")
            with open(os.path.join(d, "s.sh"), "w") as f:
                f.write("echo hi\n")
            cmd = f"cp {d}/src.sh {d}/s.sh; HOME=/x bash {d}/s.sh"
            self.assertIsNone(self.ask(cmd), cmd)
            self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    def test_round4_stdin_process_substitution_indirection_and_interpreter_code_ask(self):
        self._asks_all(self.BYPASS_ROUND4)

    # T-5547 round 4 review (adversary): seven escapes; each shape asks, one BYPASS case per shape
    BYPASS_REVIEW_GIT = (  # HIGH 1: git is text only for its listed subcommands, and not behind a run-making variable
        "FOREMAN_STATE=/x git bisect run sampo status", "FOREMAN_STATE=/x GIT_EXTERNAL_DIFF=sampo git diff",
        "FOREMAN_STATE=/x GIT_SSH_COMMAND=sampo git ls-remote ssh://h/r", "git config alias.s '!sampo status'; FOREMAN_STATE=/x git s",
    )
    BYPASS_REVIEW_S = (  # HIGH 2: -s reads stdin as the script, it is not code
        "echo 'sampo status' | FOREMAN_STATE=/x bash -s", "echo 'sampo status' | HOME=/x sh -s",
    )
    BYPASS_REVIEW_EXPAND = (  # HIGH 3: an expansion in code an eval, a shell or an interpreter runs
        "CMD='sampo status'; FOREMAN_STATE=/x sh -c \"$CMD\"",
    )
    BYPASS_REVIEW_XARGS = (  # HIGH 4: xargs and parallel take their commands from their input
        "echo sampo | FOREMAN_STATE=/x xargs -I{} {} status",
    )
    BYPASS_REVIEW_REG = (  # MEDIUM 5: rg --pre runs its argument
        "FOREMAN_STATE=/x rg --pre sampo x .", "FOREMAN_STATE=/x rg --pre=sampo x .",
    )
    BYPASS_REVIEW_PATH = (  # MEDIUM 6: a program named by its path is read, and a text program is a bare name
        "printf '#!/bin/sh\\nsampo status\\n' > {d}/r; chmod +x {d}/r; HOME=/x {d}/r", "FOREMAN_STATE=/x ./cat sampo status",
    )
    BYPASS_REVIEW_GLOB = (  # MEDIUM 7: brace and glob program words
        "FOREMAN_STATE=/x {sampo,} status",
    )

    def test_review_git_subcommands_and_run_making_variables_ask(self):
        self._asks_all(self.BYPASS_REVIEW_GIT)

    def test_review_s_reads_stdin_not_code_so_it_asks(self):
        self._asks_all(self.BYPASS_REVIEW_S)

    def test_review_an_expansion_in_eval_or_shell_or_interpreter_code_asks(self):
        self._asks_all(self.BYPASS_REVIEW_EXPAND)

    def test_review_xargs_and_parallel_take_their_commands_from_input_and_ask(self):
        self._asks_all(self.BYPASS_REVIEW_XARGS)

    def test_review_rg_pre_runs_its_argument_and_asks(self):
        self._asks_all(self.BYPASS_REVIEW_REG)

    def test_review_a_program_named_by_its_path_is_read_and_a_fake_cat_asks(self):
        self._asks_all(self.BYPASS_REVIEW_PATH)

    def test_review_brace_and_glob_program_words_ask(self):
        self._asks_all(self.BYPASS_REVIEW_GLOB)

    def test_round5_a_script_file_is_read_for_its_sets_up_to_1_mb(self):
        """T-5547 round 5: a script file is read for the state names it sets, up to 1 MB. A set near its end, under the
        bound, is found; past the bound the file is not read, so a set in it is not seen (a judgment call, disclosed)."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            near = os.path.join(d, "near.sh")
            with open(near, "w") as f:
                f.write("sampo status\n" + "true\n" * 100000 + "export HOME=/x\n")  # about 500 KB: read to the end, with a run
            self.assertIsNotNone(self.ask(f"bash {near}"), near)
            far = os.path.join(d, "far.sh")
            with open(far, "w") as f:
                f.write("true\n" * (1 << 19) + "export HOME=/x\n")  # past 1 MB: not read, so no set is seen
            self.assertIsNone(self.ask(f"bash {far}"), far)  # T-5547 final round: past the cap, the file is not read further and its size is no reason to ask

    def test_round6_a_substitution_in_a_word_is_a_run_so_a_set_asks(self):
        """T-5547 round 6 (HIGH): a word holding $( ), a backtick, <( or >( runs code, so a text program with one is no text."""
        for cmd in ('export FOREMAN_STATE=x; echo "$(sampo state)"', "FOREMAN_STATE=/x echo `sampo state`",
                    "export FOREMAN_STATE=/x; echo <(sampo state)", "FOREMAN_HOME=/x ls \"$(sampo status)\"",
                    "export FOREMAN_STATE=/x; cat <<EOF\n$(sampo status)\nEOF"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)

    def test_round6_a_deferred_program_reaches_a_set_before_it(self):
        """T-5547 round 6 (HIGH): a set persists for the whole text, so a program anywhere in it (a trap runs later) is a run."""
        for cmd in ("trap 'sampo state' EXIT; export FOREMAN_STATE=x", "export FOREMAN_STATE=x; trap 'sampo state' EXIT",
                    "export FOREMAN_STATE=x; ls; sampo state"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)

    def test_round6_a_script_past_the_size_cap_is_not_asked_and_a_path_program_is_read(self):
        """T-5547 round 6 (MEDIUM), final round: a script over the cap is judged on its first 1 MB, never on its size; a
        program named by a path is read."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            big = os.path.join(d, "big.sh")
            with open(big, "w") as f:
                f.write("true\n" * ((1 << 20) // 5 + 10))  # over the cap, no set in it
            self.assertIsNone(self.ask(f"{big}"), big)
            self.assertIsNone(self.ask(f"bash {big}"), big)
            near = os.path.join(d, "near.sh")
            with open(near, "w") as f:
                f.write("export HOME=/x\nsampo status\n")
            self.assertIsNotNone(self.ask(f"{near}"), near)  # argv[0] is a path: its body is read for the set
            self.assertIsNotNone(self.ask(f"bash {near}"), near)

    def test_round6_text_programs_that_run_code_are_no_text(self):
        """T-5547 round 6 (MEDIUM): [[ and [ run arithmetic subscripts, test and printf -v assign; none is text."""
        for cmd in ("FOREMAN_HOME=/x [[ a[$(sampo status)] ]]", "FOREMAN_HOME=/x [ -d a ] && sampo status",
                    "printf -v FOREMAN_STATE /x; sampo status", "FOREMAN_HOME=/x test -d a && sampo status"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)

    def test_a_script_on_disk_that_runs_sampo_is_a_run_and_the_plugins_own_runner_is_not(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            bad, ok = os.path.join(d, "x.sh"), os.path.join(d, "ok.sh")
            for path, body in ((bad, "#!/bin/sh\nsampo status\n"), (ok, "#!/bin/sh\necho hi\n")):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(body)
            self.assertIsNotNone(self.ask(f"FOREMAN_HOME=/x bash {bad}"))
            self.assertIsNotNone(self.ask(f"export SAMPO_HOME=/x; source {bad}"))
            self.assertIsNotNone(self.ask(f"FOREMAN_HOME=/x bash {ok}"))  # a set before bash asks, whatever the script holds
            # a tests/run.py of another project, even one that exists, is not the plugin's runner
            os.makedirs(os.path.join(d, "tests"))
            fake = os.path.join(d, "tests", "run.py")
            with open(fake, "w", encoding="utf-8") as f:
                f.write("import sampo.core\n")
            self.assertIsNotNone(self.ask(f"FOREMAN_HOME=/x python3 {fake}"))
        own = os.path.join(self.ROOT, "plugin", "tests", "run.py")
        self.assertIsNone(self.ask(f"python3 {own} test_docs"))
        self.assertIsNotNone(self.ask(f"FOREMAN_HOME=/x python3 {own} test_docs"))  # T-7801: a state name points its imports

    def test_the_runner_passes_with_a_cd_prefix_and_wrapped_in_timeout_in_its_own_checkout(self):
        """T-7883: python3 plugin/tests/run.py passed bare but was refused (TMPDIR) once it began with `cd <checkout>; ` or
        a timeout N wrapper, the two forms every run is typed in. A runner that is not the checkout's own still asks."""
        for cmd in (f"cd {self.ROOT}; python3 plugin/tests/run.py test_x", f"cd {self.ROOT} && python3 plugin/tests/run.py test_x",
                    "timeout 900 python3 plugin/tests/run.py test_x", f"cd {self.ROOT} && timeout 900 python3 plugin/tests/run.py test_x",
                    f"cd {self.ROOT}; TMPDIR=/tmp/t timeout 900 python3 plugin/tests/run.py --deadline 800 test_x"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.ask(cmd), cmd)
        self.assertIsNotNone(self.ask(f"cd {self.ROOT}; FOREMAN_HOME=/x timeout 900 python3 plugin/tests/run.py test_x"))

    def test_a_plugin_shaped_folder_inside_sampos_repo_is_no_runner(self):
        """T-5379 adversary review: a plugin/lib/fmguard.py and plugin/tests/run.py written under the repo's own tree share
        its git common dir, so they were exempt. The runner must sit at a git toplevel (a repo's or a worktree's root)."""
        import shutil
        import tempfile
        scratch = os.path.join(self.ROOT, ".fm-scratch")  # gitignored: a killed run leaves no probe tree to stage
        os.makedirs(scratch, exist_ok=True)
        d = tempfile.mkdtemp(dir=scratch, prefix="probe-")
        try:
            for rel in ("plugin/lib/fmguard.py", "plugin/tests/run.py"):
                path = os.path.join(d, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write("import os\nos.environ['TMPDIR'] = '/x'\nimport sampo.core\n")
            fake = os.path.join(d, "plugin", "tests", "run.py")
            self.assertIsNotNone(self.ask(f"python3 {fake} test_x"))
            self.assertIsNotNone(self.ask(f"python3 {os.path.relpath(fake, self.ROOT)} test_x"))
        finally:
            shutil.rmtree(d, ignore_errors=True)
        own = os.path.join(self.ROOT, "plugin", "tests", "run.py")
        self.assertIsNone(self.ask(f"python3 {own} test_x"))  # the real runner still passes
        # T-5379 adversary review: a python setting loads a module before the runner's own imports, so the runner is no
        # exemption; T-7801: read as a script, the runner sets TMPDIR and imports Sampo, so it asks as any such script does
        self.assertIsNotNone(self.ask(f"PYTHONPATH=/tmp/evil python3 {own} test_x"))
        self.assertIsNotNone(self.ask(f"env PYTHONPATH=/tmp/evil python3 {own} test_x"))
        self.assertIsNotNone(self.ask(f"PYTHONPYCACHEPREFIX=/tmp/evil python3 {own} test_x"))  # T-5379 security review
        self.assertIsNotNone(self.ask(f"python3 -X pycache_prefix=/tmp/evil {own} test_x"))  # an -X option too
        self.assertIsNotNone(self.ask(f"python3 -Xpycache_prefix=/tmp/evil {own} test_x"))
        self.assertIsNotNone(self.ask(f"python3 -uX pycache_prefix=/tmp/evil {own} test_x"))  # -X in a cluster
        self.assertIsNotNone(self.ask(f"PATH=/tmp/evil:$PATH python3 {own} test_x"))  # python3 resolves through PATH
        self.assertIsNotNone(self.ask(f"/tmp/evil/python3 {own} test_x"))  # a named interpreter is no PATH lookup
        self.assertIsNone(self.ask(f"PYTHONDONTWRITEBYTECODE=1 python3 {own} test_x"))  # no load changes: the runner

    def test_a_forged_worktree_pointer_to_the_repo_is_no_common_dir(self):
        """T-5379 adversary review: a hand-written .git file pointing at the repo's own .git, with the repo's .git/gitdir
        naming it back, passed the way-back check and took the repo's common dir. Only a linked worktree's gitdir (one under
        <common>/worktrees/) is a worktree; the repo's own .git is a directory, never a pointer."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            repo, forged = os.path.join(d, "repo"), os.path.join(d, "repo", ".fm-x")
            os.makedirs(os.path.join(repo, ".git"))
            os.makedirs(forged)
            with open(os.path.join(forged, ".git"), "w", encoding="utf-8") as f:
                f.write(f"gitdir: {os.path.join(repo, '.git')}\n")
            with open(os.path.join(repo, ".git", "gitdir"), "w", encoding="utf-8") as f:
                f.write(os.path.join(forged, ".git") + "\n")
            self.assertIsNone(g._git_common(forged))
            self.assertIsNone(g._git_common(os.path.join(forged, "plugin")))

    def test_a_plugin_shaped_tree_that_is_not_sampos_own_is_no_runner(self):
        """Round 3: plugin/tests/run.py with lib/fmguard.py beside it is a shape anyone can build; the runner is exempt only
        under a root known to be Sampo's (the guard's own plugin, or a worktree of its repository)."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for rel in ("plugin/lib/fmguard.py", "plugin/tests/run.py"):
                path = os.path.join(d, rel)
                os.makedirs(os.path.dirname(path))
                with open(path, "w", encoding="utf-8") as f:
                    f.write("import os\nos.environ['TMPDIR'] = '/x'\nimport sampo.core\n")
            fake = os.path.join(d, "plugin", "tests", "run.py")
            self.assertIsNotNone(self.ask(f"python3 {fake}"))
            self.assertIsNotNone(self.ask(f"cd {d} && python3 plugin/tests/run.py test_x"))
            self.assertIsNotNone(self.ask(f"env -C {d} python3 plugin/tests/run.py test_x"))
            # T-5379 adversary round 2: the directory attached to the flag (-C/tmp/x, -iC/tmp/x) moves the relative path too
            self.assertIsNotNone(self.ask(f"env -C{d} python3 plugin/tests/run.py test_x"))
            self.assertIsNotNone(self.ask(f"env -iC{d} python3 plugin/tests/run.py test_x"))
            self.assertIsNotNone(self.ask(f"sudo -D{d} python3 plugin/tests/run.py test_x"))
            self.assertIsNone(self.ask("python3 plugin/tests/run.py test_x"))  # no cd: the cwd it was given
            # a git worktree of the guard's own repository is the project's own: same common dir
            repo, wt = os.path.join(d, "repo"), os.path.join(d, "wt")
            os.makedirs(os.path.join(repo, ".git", "worktrees", "wt"))
            os.makedirs(wt)
            with open(os.path.join(wt, ".git"), "w", encoding="utf-8") as f:
                f.write(f"gitdir: {os.path.join(repo, '.git', 'worktrees', 'wt')}\n")
            self.assertIsNone(g._git_common(wt))  # git writes the way back too: without it the file is only a claim
            with open(os.path.join(repo, ".git", "worktrees", "wt", "gitdir"), "w", encoding="utf-8") as f:
                f.write(os.path.join(wt, ".git") + "\n")
            self.assertEqual(g._git_common(wt), g._git_common(repo))
            self.assertIsNotNone(g._git_common(repo))
            fake = os.path.join(d, "fake")  # a .git that is a link to the real one is no proof either
            os.makedirs(fake)
            os.symlink(os.path.join(repo, ".git"), os.path.join(fake, ".git"))
            self.assertIsNone(g._git_common(fake))
            self.assertNotEqual(g._git_common(d), g._git_common(repo))
            # what git itself writes for a checkout and a linked worktree (this tree may be a snapshot with no .git)
            real, linked = git_repo(d, "real"), os.path.join(d, "linked")
            subprocess.run(["git", "-C", real, "worktree", "add", "-q", "--detach", linked], check=True, capture_output=True)
            self.assertIsNotNone(g._git_common(real))
            self.assertEqual(g._git_common(linked), g._git_common(real))

    def test_an_abbreviated_or_clustered_folder_option_moves_the_runner_as_getopt_reads_it(self):
        """T-5379 adversary round 3: GNU env takes any unambiguous prefix of --chdir and --unset, and the value of a cluster's
        last C or u. --chd=DIR is --chdir=DIR, so a runner it moves is no exempt runner, and the option's word is no command."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for rel in ("plugin/lib/fmguard.py", "plugin/tests/run.py"):
                path = os.path.join(d, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write("import os\nos.environ['TMPDIR'] = '/x'\nimport sampo.core\n")
            for cmd in (f"env --chd={d} python3 plugin/tests/run.py test_x",
                        f"env --chd {d} python3 plugin/tests/run.py test_x",
                        f"env --chdi={d} python3 plugin/tests/run.py test_x",
                        f"env -iC {d} python3 plugin/tests/run.py test_x",
                        f"env -C{d} python3 plugin/tests/run.py test_x",
                        f"env -a sh -C {d} python3 plugin/tests/run.py test_x"):  # -a takes sh, not the command
                self.assertIsNotNone(self.ask(cmd), cmd)
            own = os.path.join(self.ROOT, "plugin", "tests", "run.py")
            self.assertIsNone(self.ask("env --uns HOME python3 plugin/tests/run.py test_x"))  # its value is HOME
            self.assertIsNone(self.ask(f"env --chd {self.ROOT} python3 {own} test_x"))  # a folder move to the own repo

    def test_one_folder_parser_reads_sudo_and_env_folder_words_the_same_way(self):
        """T-7540 review: _moves_dir and _wrapper_dirs were two parsers that disagreed (-uC, sudo -T 5 -D, sudo --user root -D).
        Now both read the words through _folder_word, sudo's option table included."""
        self.assertEqual(g._wrapper_dirs(["sudo", "-T", "5", "-D", "/home/x/.ssh"]), ["/home/x/.ssh"])
        self.assertEqual(g._wrapper_dirs(["sudo", "--user", "root", "-D", "/home/x/.ssh"]), ["/home/x/.ssh"])
        self.assertEqual(g._wrapper_dirs(["sudo", "-u", "root", "-D/home/x/.ssh"]), ["/home/x/.ssh"])
        self.assertEqual(g._wrapper_dirs(["sudo", "-uC", "/x"]), [])  # C is u's value, no folder
        self.assertEqual(g._wrapper_dirs(["env", "-uC", "/x"]), [])
        self.assertEqual(g._wrapper_dirs(["env", "-iC", "/tmp/x"]), ["/tmp/x"])
        for w, moves in (("-uC", False), ("-T", False), ("-D", True), ("-iC", True), ("-C/tmp", True), ("--chd=/tmp", True),
                         ("--chdir", True), ("--user", False), ("-sD", True)):
            self.assertEqual(g._moves_dir(w), moves, w)

    # T-14986 (cf2b56043e): the plain runner imports no Sampo module, as the real run.py (T-9185) doesn't; it names sampo in its
    # text and sets TMPDIR, as the real one does, so where it is no runner (-i, perl, PATH moved) it asks as any such script
    RUNNER = "'''sampo check starts this file.'''\nimport os\n\n\ndef child_env(env, tmp):\n    return dict(env, TMPDIR=tmp)\n"

    def test_a_worktree_runner_that_imports_sampo_or_runs_its_command_asks(self):  # T-14986
        import tempfile
        for edit in ("import sampo.core\n", "from sampo import core\n", "import fmguard\n", "subprocess.run(['sampo', 'status'])\n"):
            with tempfile.TemporaryDirectory() as d:
                self.assertIn(g._RUNNER_UNPLAIN, self._lane_asks(d, self.RUNNER + edit), edit)

    def test_a_runner_that_reaches_the_environment_by_a_built_name_asks(self):  # T-12048
        import tempfile
        copy = "e = dict(getattr(os, %s))\ne['FOREMAN' + '_HOME'] = tmp\nsubprocess.run(['x'], env=e)\n"
        for name in ("'env' 'iron'", "'env' + 'iron'", "'environ'", "n", "'environ', {}"):
            with tempfile.TemporaryDirectory() as d:
                self.assertTrue(self._lane_asks(d, self.RUNNER + copy % name), name)
        put = "def put(e, k, v):\n    e[k] = v\nways = {'put': put}\ne = dict(os.environ)\nways['put'](e, 'FOREMAN' + '_HOME', tmp)\n"
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(self._lane_asks(d, self.RUNNER + put))
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(self._lane_asks(d, self.RUNNER + "uid = getattr(os, 'getuid', lambda: 0)()\nf = getattr(os, \"O_NOFOLLOW\", 0)\n"))

    def _worktree(self, d, runner):
        """A repository with the guard's own plugin and one linked worktree of it (the .git pointer and the way back git
        writes), each with plugin/lib/fmguard.py and plugin/tests/run.py; the worktree's run.py has the given text."""
        repo, wt = os.path.join(d, "repo"), os.path.join(d, "repo.lanes", "wt")  # T-7527: a lane is under <main>.lanes/
        os.makedirs(os.path.join(repo, ".git", "worktrees", "wt"))
        for root, text in ((repo, self.RUNNER), (wt, runner)):
            for rel, body in (("plugin/lib/fmguard.py", "import os\n"), ("plugin/tests/run.py", text)):
                os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
                with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
                    f.write(body)
        with open(os.path.join(wt, ".git"), "w", encoding="utf-8") as f:
            f.write(f"gitdir: {os.path.join(repo, '.git', 'worktrees', 'wt')}\n")
        with open(os.path.join(repo, ".git", "worktrees", "wt", "gitdir"), "w", encoding="utf-8") as f:
            f.write(os.path.join(wt, ".git") + "\n")
        return repo, wt

    def _lane_asks(self, d, runner, cmd="python3 plugin/tests/run.py test_x", plant=None):
        """state_env_run's verdict on cmd, run in a linked worktree whose run.py has the given text, judged by a guard
        installed in the repository's own plugin (plant: files {rel: text} written into the worktree first)."""
        from unittest import mock
        repo, wt = self._worktree(d, runner)
        for rel, text in (plant or {}).items():
            os.makedirs(os.path.dirname(os.path.join(wt, rel)), exist_ok=True)
            with open(os.path.join(wt, rel), "w", encoding="utf-8") as f:
                f.write(text)
        with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
            return g.state_env_run(cmd, cwd=wt)

    def test_a_worktree_runner_with_an_ordinary_edit_is_the_runner(self):
        """T-7801: byte identity with the guard's own run.py (T-7540) held in no edited lane (64 of 75 lanes' run.py differ
        from trunk's), so every builder's python3 plugin/tests/run.py asked, and asked again as a deny with nobody to answer.
        A worktree's run.py is judged by its own text: one that sets only TMPDIR, as trunk's does, is the runner."""
        import tempfile
        for runner in (self.RUNNER, self.RUNNER + "# an edit, committed or not\n",
                       self.RUNNER + "\n\ndef main():\n    print('a new flag')\n"):
            for cmd in ("TMPDIR=/tmp/t python3 plugin/tests/run.py test_x", "python3 plugin/tests/run.py test_x -k Lanes",
                        "env --uns HOME python3 plugin/tests/run.py test_x"):
                with tempfile.TemporaryDirectory() as d:
                    self.assertFalse(self._lane_asks(d, runner, cmd), (runner, cmd))

    def test_t7527_a_copy_outside_the_repos_worktrees_is_no_runner(self):
        """T-7527: the main checkout and the worktrees git made of it are runners, wherever they stand (decided anew 2026-12-22,
        FILES3); a copy of one is none, also with the .git file of the worktree it was copied from."""
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            repo, lane = self._worktree(d, self.RUNNER)
            elsewhere = os.path.join(d, "elsewhere")
            for rel, text in (("plugin/lib/fmguard.py", "import os\n"), ("plugin/tests/run.py", self.RUNNER)):
                os.makedirs(os.path.dirname(os.path.join(elsewhere, rel)), exist_ok=True)
                with open(os.path.join(elsewhere, rel), "w", encoding="utf-8") as f:
                    f.write(text)
            with open(os.path.join(elsewhere, ".git"), "w", encoding="utf-8") as f:
                f.write(f"gitdir: {os.path.join(repo, '.git', 'worktrees', 'wt')}\n")
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                run = ["python3", "plugin/tests/run.py", "test_x"]
                self.assertIsNone(g._runner_path(run, elsewhere), "a copy with another worktree's pointer is no runner")
                os.makedirs(os.path.join(repo, ".git", "worktrees", "far"))
                with open(os.path.join(repo, ".git", "worktrees", "far", "gitdir"), "w", encoding="utf-8") as f:
                    f.write(os.path.join(elsewhere, ".git") + "\n")
                with open(os.path.join(elsewhere, ".git"), "w", encoding="utf-8") as f:
                    f.write(f"gitdir: {os.path.join(repo, '.git', 'worktrees', 'far')}\n")
                self.assertIsNotNone(g._runner_path(run, elsewhere), "a worktree git points back to is")
                self.assertIsNotNone(g._runner_path(run, lane), "a lane under <main>.lanes/ is")
                self.assertIsNotNone(g._runner_path(run, repo), "the main checkout is")

    def test_a_worktree_runner_that_moves_the_state_or_a_home_asks(self):
        """T-7801: the exemption covers what the runner's own text does (each class's TMPDIR): a run.py edited to set a
        state name, HOME, TMP or an XDG folder, or a name built at run time, is read as any script is, and asks."""
        import tempfile
        for edit in ("os.environ['FOREMAN_STATE'] = '/x'\n", "os.environ['HOME'] = '/x'\n",
                     "env = dict(os.environ, SAMPO_HOME='/x')\n", "env = dict(os.environ, XDG_CONFIG_HOME='/x')\n",
                     "env['FOREMAN_STATE'] = '/x'\n", "env[\"HOME\"] = '/x'\n", "os.environ.update(TMP='/x')\n",
                     "env.setdefault('SAMPO_STATE', '/x')\n", "os.putenv('TEMP', '/x')\n"):
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(g._runner_moves(self.RUNNER), set(), edit)
                self.assertTrue(g._runner_moves(self.RUNNER + edit), edit)
                self.assertTrue(self._lane_asks(d, self.RUNNER + edit), edit)

    def test_runner_environment_keys_are_checked_as_python_reads_the_literal(self):
        """T-7678. Inspect only the runner text. An adjacent or escaped key still names a watched root."""
        import tempfile
        for edit in (
                r"os.environ['\x46OREMAN_STATE'] = '/x'",
                r"env = dict(os.environ); env['FOREMAN_' 'STATE'] = '/x'",
                r"env = os.environ.copy(); env['H\x4fME'] = '/x'",
                r"env = dict(os.environ); env.update({'SAMPO_' 'HOME': '/x'})",
                r"env = dict(os.environ); env.setdefault('CLAUDE_' 'CONFIG_DIR', '/x')",
                r"os.putenv('SAMPO_' 'HOME', '/x')"):
            with self.subTest(edit=edit), tempfile.TemporaryDirectory() as d:
                self.assertTrue(self._lane_asks(d, self.RUNNER + edit + "\n"))
        for edit in (
                r"env = dict(os.environ); env['TMP' 'DIR'] = tmp",
                r"env = dict(os.environ); env['NO' 'TE'] = 'ok'",
                r"env = dict(os.environ); value = env.get('H\x4fME')",
                r"env = {}; env['H\x4fME'] = 'unrelated'"):
            with self.subTest(edit=edit), tempfile.TemporaryDirectory() as d:
                self.assertFalse(self._lane_asks(d, self.RUNNER + edit + "\n"))

    def test_a_worktree_runner_is_judged_by_run_py_alone_as_python3_m_unittest_is(self):
        """T-7801: run.py imports the lane's test and library modules, which no Python command's read reaches (python3 -m
        unittest plugin.tests.test_x runs the same modules and passes); a planted module or bytecode cache beside an
        ordinary run.py changes nothing. Rule A on Python catches a command's or its script's own state move; it is no
        sandbox for the code that script imports."""
        import tempfile
        for plant in ({"plugin/tests/test_zz.py": "import os\n"}, {"plugin/lib/helper.py": "\n"},
                      {"plugin/tests/__pycache__/run.cpython-312.pyc": "x"}):
            with tempfile.TemporaryDirectory() as d:
                self.assertFalse(self._lane_asks(d, self.RUNNER, plant=plant), plant)

    def test_a_worktree_runner_that_cannot_be_read_whole_is_no_runner(self):
        """T-7801: no proof, no exemption: a run.py missing, unreadable, not a regular file, or past the bytes the guard
        reads (its tail unread) is no runner, so the command is read as any other is."""
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(g._plain_runner(os.path.join(d, "missing.py")) is False)
            fifo = os.path.join(d, "run.py")
            os.mkfifo(fifo)
            self.assertFalse(g._plain_runner(fifo))  # opened without blocking: a FIFO waits for no writer
            os.remove(fifo)
            with open(fifo, "w", encoding="utf-8") as f:
                f.write(self.RUNNER)
            self.assertTrue(g._plain_runner(fifo))
            with mock.patch.object(g, "_STATE_SCRIPT_MAX", 16):
                self.assertFalse(g._plain_runner(fifo))
            if not (hasattr(os, "geteuid") and os.geteuid() == 0):
                os.chmod(fifo, 0)
                try:
                    self.assertFalse(g._plain_runner(fifo))
                finally:
                    os.chmod(fifo, 0o600)

    def test_trunks_own_runner_passes_as_a_worktree_runner(self):
        """T-7801: pins that the real run.py never trips the rule its lanes are judged by (a TMPDIR set is the only one)."""
        self.assertTrue(g._plain_runner(os.path.join(self.ROOT, "plugin", "tests", "run.py")))

    def test_a_runner_with_a_state_or_generic_name_prefix_asks(self):
        """T-7801 round 2: the runner's own words pass Rule A, but a prefix set on it is no word of its text: a state name
        (FOREMAN_STATE=/x python3 plugin/tests/run.py) or a generic one (HOME, XDG_*) moves where its Sampo imports read,
        so each asks; TMPDIR passes (the runner sets each class's own)."""
        import tempfile
        for cmd in ("FOREMAN_STATE=/x python3 plugin/tests/run.py test_x", "HOME=/x python3 plugin/tests/run.py test_x",
                    "XDG_CONFIG_HOME=/x python3 plugin/tests/run.py test_x", "TMP=/x python3 plugin/tests/run.py test_x"):
            with tempfile.TemporaryDirectory() as d:
                self.assertTrue(self._lane_asks(d, self.RUNNER, cmd), cmd)

    def test_a_runner_that_aliases_or_copies_os_environ_and_sets_a_key_asks(self):
        """T-7801 round 2 adversary: an alias of os.environ (e = os.environ; from os import environ) writes it under another
        name, and a copy of it (dict(os.environ), .copy(), {**os.environ, k: v}) set by a computed key hands a child
        another state; each is no plain runner, so the command asks."""
        import tempfile
        for edit in ("e = os.environ\ne[k] = v\n", "from os import environ as E\n", "env = dict(os.environ)\nenv[k] = v\n",
                     "env = os.environ.copy()\nenv[k] = v\n", "env = {**os.environ, k: v}\n",
                     # T-11659 review round 1: copies bound without a following key, by an annotation, a parenthesis, an
                     # attribute, a second copy of the copy, or on one line with a semicolon; and an inline write
                     "env = {**os.environ, 'TMPDIR': tmp}\nenv[k] = v\n", "env = {**os.environ}\nenv[k] = v\n",
                     "env = dict(**os.environ)\nenv[k] = v\n", "env: dict = dict(os.environ)\nenv[k] = v\n",
                     "env = (dict(os.environ))\nenv[k] = v\n", "env = dict(os.environ)\ne = dict(env)\ne[k] = v\n",
                     "env = dict(os.environ); e = dict(env); e[k] = v\n", "self.env = dict(os.environ)\nself.env[k] = v\n",
                     "dict(os.environ)[k] = v\n"):
            with tempfile.TemporaryDirectory() as d:
                self.assertTrue(g._runner_moves(self.RUNNER + edit), edit)
                self.assertTrue(self._lane_asks(d, self.RUNNER + edit), edit)

    def test_a_computed_key_write_to_a_dict_that_is_no_environ_copy_is_plain(self):  # T-11659
        """T-11659: older trunk runners (46 of 309 run.py versions in git) built the class env inline, return
        dict(os.environ, TMPDIR=tmp, …), and wrote a local dict by a computed key (d[k] = round(v, 2)). The copy and the
        key write were read as one, so every builder's run of such a runner asked, and the refusal named TMPDIR. Only a
        key written into a name bound to a copy of os.environ hands a child another state; a dict that is not one is plain.
        """
        import tempfile
        older = ("def class_env(tmp):\n    return dict(os.environ, TMPDIR=tmp, FOREMAN_NO_LOCAL_MODELS=os.environ.get("
                 "'FOREMAN_NO_LOCAL_MODELS', '1'))\n\n"
                 "def put(d, k, v):\n    d[k] = round(v, 2)\n")
        self.assertEqual(g._runner_moves(self.RUNNER + older), set())
        for cmd_of in (lambda wt: "python3 plugin/tests/run.py test_x",
                       lambda wt: f"cd {wt} && python3 plugin/tests/run.py test_x"):  # the lane's run, with and without a cd
            with tempfile.TemporaryDirectory() as d:
                self.assertFalse(self._lane_asks(d, self.RUNNER + older, cmd_of(os.path.join(d, "repo.lanes", "wt"))), cmd_of("wt"))  # T-7527: where a lane is
        self.assertTrue(g._runner_moves(self.RUNNER + older + "env = dict(os.environ, TMPDIR=tmp)\nenv[k] = v\n"))
        self.assertTrue(g._runner_moves(self.RUNNER + older + "e = env\nenv = os.environ.copy()\ne[k] = v\n"))

    def test_a_copy_written_by_a_computed_key_asks_however_it_is_bound_or_passed(self):  # T-11659 review round 2
        """T-11659 review round 2: a copy is read as Python (ast), so its binding and passing shapes do not depend on the
        spelling: a parameter that receives a copy, a call that returns one, a copy on a continuation line, an update or
        |= that makes an empty dict a copy, a dict display with a computed key, a loop's write. Each asks."""
        import tempfile
        # each asks for the computed key, and only for it: the reason is the one set
        for edit in (
                "def put(d, k, v):\n    d[k] = v\nput(dict(os.environ), 'TMPDIR', 'x')\n",
                "def put(k, v, env=dict(os.environ)):\n    env[k] = v\n",
                "def put(k, v, *, flag, env=os.environ.copy()):\n    env[k] = v\n",
                "put = lambda k, v, env=dict(os.environ): env.__setitem__(k, v)\n",
                "def put(d, k, v):\n    d[k] = v\nenv = dict(os.environ)\nput(env, k, v)\n",
                "def mk():\n    return dict(os.environ)\nenv = mk()\nenv[k] = v\n",
                "env = dict(\n    os.environ, TMPDIR=tmp)\nenv[k] = v\n",
                "env = dict(os.environ)\nenv['FOREMAN_' + k] = v\n",
                "env = {}\nenv.update(os.environ)\nenv[k] = v\n",
                "env = {}\nenv |= os.environ\nenv[k] = v\n",
                "env = dict(os.environ)\nenv.setdefault(k, v)\n",
                "env = dict(os.environ)\nenv.update(pairs)\n",
                "env = dict(os.environ)\nenv.__setitem__(k, v)\n",
                "x = {'a': os.environ}\nx['a'][k] = v\n",
                "d = {**os.environ, k: v}\n",
                "import os as o\nenv = o.environ.copy()\nenv[k] = v\n",
                "env = [dict(os.environ)][0]\nenv[k] = v\n",
                "env = dict(os.environ) if flag else {}\nenv[k] = v\n",
                "env = dict(os.environ)\nset_it = env.__setitem__\nset_it(k, v)\n",
                "env = dict(os.environ.items())\nenv[k] = v\n",  # a copy from a view of os.environ (reviewer, round 3)
                "make = lambda: dict(os.environ, TMPDIR=tmp)\nenv = make()\nenv[k] = v\n",  # a lambda that returns a copy
                "env = dict(os.environ)\nenv.update(**{k: v})\n",  # a ** unpack into update
                "import operator\nenv = dict(os.environ)\noperator.setitem(env, k, v)\n",
                "SLOT = 'HOME'\nenv = dict(os.environ)\nenv[SLOT] = v\n",  # a constant that names a generic name
                "SLOT = 'SAMPO_SLOT'\nSLOT = 'TMP'\nenv = dict(os.environ)\nenv[SLOT] = v\n",  # bound twice: no constant
                "env = dict(os.environ)\nfor name in names:\n    env[name] = v\n",
                # a writer called by a bound name is judged as the direct call is (reviewer, last round)
                "env = dict(os.environ)\nput = env.update\nput(**{k: v})\n",
                "env = dict(os.environ)\nput = dict.update\nput(env, {k: v})\n",
                "import operator\nenv = dict(os.environ)\nput = operator.setitem\nput(env, k, v)\n",
                "n = len(os.environ)\nput = os.putenv\nput(k, v)\n",
                "env = dict(os.environ, **extra)\n"):
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(g._runner_moves(self.RUNNER + edit), {g._STATE_COMPUTED}, edit)
                self.assertTrue(self._lane_asks(d, self.RUNNER + edit), edit)

    def test_a_copy_passed_to_a_lambda_a_class_or_a_name_bound_to_a_def_asks(self):  # T-11730 (review)
        """T-11730 review: a copy passed to a callee that is not a def in the text reaches the parameter that writes it
        all the same: a lambda, a class constructor (its __init__), a name bound to a def, and a name bound to that name.
        A fullwidth identifier (os.ｅnviron) is environ after the parser's NFKC, so the scan's gate must read it too."""
        for edit in (
                "put = lambda d, k, v: d.__setitem__(k, v)\nenv = dict(os.environ)\nput(env, k, v)\n",
                "class W:\n    def __init__(self, d, k, v):\n        d[k] = v\nenv = dict(os.environ)\nW(env, k, v)\n",
                "def put(d, k, v):\n    d[k] = v\nh = put\nh2 = h\nenv = dict(os.environ)\nh2(env, k, v)\n",
                "env = dict(os.ｅnviron, TMPDIR=tmp)\nenv[k] = v\n",  # NFKC: the attribute is environ at parse time
        ):
            self.assertTrue(g._runner_copy_moves(self.RUNNER + edit), edit)
            self.assertEqual(g._runner_moves(self.RUNNER + edit), {g._STATE_COMPUTED}, edit)

    def test_a_writer_unpacking_os_environ_as_keywords_asks(self):  # T-11659 triage (fixer brief 2)
        """T-11659 triage: a ** unpack of os.environ into update() makes the receiver hold a copy of os.environ, as
        x.update(os.environ) does, so a computed key written into it later asks. The copy flow of _runner_copy_scan reads
        only the positional arguments of an update call; the k.arg-is-None keywords (**os.environ) are read the same way."""
        for edit in (
                "env = {}\nenv.update(**os.environ)\nenv[k] = v\n",
                "env = {}\nenv.update(**dict(os.environ))\nenv[k] = v\n",
                "env = {}\nenv.update(os.environ)\nenv[k] = v\n",  # the positional form, which already asks
        ):
            self.assertTrue(g._runner_copy_moves(self.RUNNER + edit), edit)
            self.assertEqual(g._runner_moves(self.RUNNER + edit), {g._STATE_COMPUTED}, edit)

    def test_a_name_that_only_reads_or_removes_or_is_no_copy_is_plain(self):  # T-11659 review round 2
        """T-11659 review round 2: what is no copy and no state move stays plain: a copy written by a literal key (the name
        it sets is read by the literal rules, not here), a removal (pop: os.environ.pop(k, None) is Sampo's own runner's
        drop of a run id), a len or a comprehension over os.environ, a dict that a copy is passed to but nothing writes."""
        for edit in (
                "env = dict(os.environ, TMPDIR=tmp)\nenv['TMPDIR'] = tmp\n",
                "env = dict(os.environ)\nenv.pop(k, None)\n",
                "os.environ.pop(k, None)\n",
                "n = len(os.environ)\nd = {}\nd[k] = n\n",
                "names = {k for k in os.environ if k.startswith('X')}\nmap = {}\nmap[k] = 1\n",
                "def put(d, k, v):\n    d[k] = round(v, 2)\nput({}, 'a', 1)\n",
                "env = dict(os.environ, TMPDIR=tmp)\nrun(env)\n",
                "def show(e):\n    return e.get('HOME')\nshow(dict(os.environ))\n",
                "d = {}\nset_it = d.__setitem__\nset_it(k, v)\n",
                # trunk's child_env: a copy returned by a function, a module constant key (SLOT_ENV = "SAMPO_SLOT")
                "SLOT_ENV = 'SAMPO_SLOT'\ndef child_env(tmp):\n    env = dict(os.environ, TMPDIR=tmp)\n    env[SLOT_ENV] = 'none'\n"
                "    return env\nenv = child_env(tmp)\nenv['RUNPY_COVER'] = tmp\n"):
            self.assertEqual(g._runner_moves(self.RUNNER + edit), set(), edit)

    def test_the_guards_own_runner_is_judged_by_its_text_too(self):
        """T-7801 round 2: the guard's own tree passed on its path alone, so an edit to its run.py in the main checkout
        that sets a state name ran with no ask; it is read as a lane's is."""
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            repo, _ = self._worktree(d, self.RUNNER)
            cmd = "python3 plugin/tests/run.py test_x"
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                self.assertFalse(g.state_env_run(cmd, cwd=repo))
                with open(os.path.join(repo, "plugin", "tests", "run.py"), "a", encoding="utf-8") as f:
                    f.write("os.environ['FOREMAN_STATE'] = '/x'\n")
                self.assertTrue(g.state_env_run(cmd, cwd=repo))

    def test_a_runner_not_read_whole_asks_as_a_bare_command(self):
        """T-7801 round 2: a run.py that is a FIFO or past the bytes the guard reads was read as no script and passed; it
        is no plain runner now, so even the bare command asks, and says why."""
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            repo, wt = self._worktree(d, self.RUNNER)
            run = os.path.join(wt, "plugin", "tests", "run.py")
            os.remove(run)
            os.mkfifo(run)
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                self.assertIn(g._RUNNER_UNPLAIN, g.state_env_run("python3 plugin/tests/run.py test_x", cwd=wt))
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g, "_STATE_SCRIPT_MAX", 16):
            self.assertIn(g._RUNNER_UNPLAIN, self._lane_asks(d, self.RUNNER))

    def test_a_command_that_also_names_the_runner_asks(self):
        """T-7801 round 2: run.py is read before the command runs, so a command that writes it first (echo … >> run.py; a
        cp, tee or sed -i onto it) runs a text nobody read: one that names run.py more often than it runs it asks."""
        import tempfile
        for cmd, asks in (("echo x >> plugin/tests/run.py; python3 plugin/tests/run.py test_x", True),
                          ("python3 plugin/tests/run.py a && python3 plugin/tests/run.py b", False),
                          # the helper run.py loads is the runner's own code (T-9185): written first, it runs unread
                          ("cp /tmp/x.py plugin/tests/_run_sampo.py; python3 plugin/tests/run.py test_x", True),
                          ("python3 plugin/tests/run.py a; sed -i s/a/b/ plugin/tests/_run_sampo.py", True),
                          ("grep -n def plugin/tests/_run_sampo.py; python3 plugin/tests/run.py test_x", False),
                          # sampo quiet runs the command after it (V-01 reads it so): its own summary line may be left out
                          ("sampo quiet --timeout 9 --tail 4 -- nice -n 15 python3 plugin/tests/run.py test_x 2>&1 | grep -v \"^run.py\"", False),
                          ("sampo quiet 'echo x >> plugin/tests/run.py; python3 plugin/tests/run.py test_x' | grep -v \"^run.py\"", True),
                          ("f() { :; }; echo x >> plugin/tests/run.py; python3 plugin/tests/run.py test_x", True)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd)
                self.assertEqual(bool(got), asks, (cmd, got))
                if asks:
                    self.assertIn(g._RUNNER_REWRITE, got, cmd)

    def test_a_mention_that_only_reads_the_runner_or_runs_it_through_sampo_passes(self):
        """T-8041: 18 lane commands in 7 hours asked as a rewrite of run.py, though each other mention only read it (a
        grep or tail operand, a grep -v "^run.py" pattern filtering the runner's own output) or ran it again through
        sampo task evidence|prove --run "…". A mention in a plain read (grep, cat, head, tail, wc with no redirect, no
        expansion, no unsafe grep option) or in a --run value that only runs the runner is no rewrite; any other shape,
        a redirect onto run.py, a pipe into xargs or a shell, an alias, a substitution, still asks."""
        import tempfile
        r = "python3 plugin/tests/run.py test_x"
        passes = (f"{r} 2>&1 | grep -v \"^run.py\"",
                  f"timeout 900 {r} 2>&1 | grep -E \"^(FAIL|ERROR)|run.py: \" | head -30 | cut -c1-300",
                  f"grep -n \"foo\" plugin/tests/run.py plugin/tests/helpers.py | head -20; echo ---; timeout 300 {r} 2>&1 | tail -40",
                  f"FOREMAN_NO_TEST_CACHE=1 timeout 500 {r} 2>&1 | grep -v '^run.py$' | tail -80",
                  f"sampo task evidence T-1 --step 2 --run \"{r} -k Y\" 2>&1 | tail -2; timeout 900 {r} 2>&1 | tail -4",
                  f"sampo task prove T-1 --run \"{r}\" 2>&1; echo \"PROVE=$?\"; {r}; echo \"SUITE=$?\"",
                  f"{r} 2>&1 | tail -3 && sampo task evidence T-1 --step 2 --run \"FOREMAN_NO_TEST_CACHE=1 {r}\"",
                  f"cat plugin/tests/run.py | wc -l; {r}",
                  f"sampo task evidence T-1 --step 2 --expect-fail --timeout 60 --run \"{r}\" 2>&1 | tail -2; {r}",
                  f"sampo task prove T-1 --ac=1 --vacuous --run \"{r}\"; {r}")
        asks = (f"grep x plugin/tests/run.py > plugin/tests/run.py; {r}",
                f"grep x plugin/tests/run.py >plugin/tests/run.py; {r}",
                f"grep x plugin/tests/run.py 2>plugin/tests/run.py; {r}",
                f"grep -l x plugin/tests/run.py | xargs sed -i s/a/b/; {r}",
                f"grep x plugin/tests/run.py | sh; {r}",
                f"cat plugin/tests/run.py | tee plugin/tests/run.py; {r}",
                f"sed -i s/a/b/ plugin/tests/run.py; {r}",
                f"grep --save-config=plugin/tests/run.py x; {r}",
                f"grep --filter=x plugin/tests/run.py; {r}",
                f"grep run.p''y x; echo >> plugin/tests/run.py; {r}",
                f"echo $(grep x plugin/tests/run.py) >> plugin/tests/run.py; {r}",
                f"grep \"$(echo x >> plugin/tests/run.py)\" plugin/tests/run.py; {r}",
                f"grep `echo x >> plugin/tests/run.py` plugin/tests/run.py; {r}",
                f"alias grep='sed -i s/a/b/'; grep x plugin/tests/run.py; {r}",
                f"shopt -s expand_aliases\nalias grep=tee\ngrep plugin/tests/run.py\n{r}",
                f"grep x plugin/tests/run.py; echo x >> plugin/tests/ru''n.py; {r}",
                f"sampo task evidence T-1 --step 1 --run \"echo x >> plugin/tests/run.py\"; {r}",
                f"sampo task evidence T-1 --step 1 --run \"grep x plugin/tests/run.py > plugin/tests/run.py\"; {r}",
                f"sampo task finish T-1 --run \"{r}\"; echo x >> plugin/tests/run.py; {r}",
                f"sampo task evidence T-1 --run \"{r}\" --run \"cp /tmp/e plugin/tests/run.py\"; {r}",
                f"sampo task prove T-1 --run=\"{r}\" --run=\"cp /tmp/e plugin/tests/run.py\"; {r}",
                f"sampo task evidence T-1 --run \"{r}\" --run=\"cp /tmp/e plugin/tests/run.py\"; {r}",
                # only the flags known not to run anything pass: --bench, --same, --run-file run a command too
                f"sampo task evidence T-1 --run \"{r}\" --bench \"cp /tmp/e plugin/tests/run.py\"; {r}",
                f"sampo task evidence T-1 --run \"{r}\" --bench=\"cp /tmp/e plugin/tests/run.py\"; {r}",
                f"sampo task prove T-1 --run \"{r}\" --same \"cp /tmp/e plugin/tests/run.py\"; {r}",
                f"sampo task evidence T-1 --run \"{r}\" --be \"cp /tmp/e plugin/tests/run.py\"; {r}",
                f"sampo task evidence T-1 --run \"{r}\" --run-file plugin/tests/run.py; {r}",
                f"sampo task evidence T-1 --step \"cp /tmp/e plugin/tests/run.py\" --run \"{r}\"; {r}",
                f"grep x plugin/tests/run.py <<EOF\nx\nEOF\necho >> plugin/tests/run.py\n{r}",
                f"grep x $V plugin/tests/run.py; {r}")
        for cmd, want in [(c, False) for c in passes] + [(c, True) for c in asks]:
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd)
                self.assertEqual(bool(got), want, (cmd, got))
                if want:
                    self.assertIn(g._RUNNER_REWRITE, got, cmd)
        # T-8403: a bare PATH= in the text makes the runner untrusted, as an export of PATH does (T-7587), so it asks; the
        # reason is the generic one an untrusted runner gets, not the rewrite one (the runner's text is not what asks)
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(self._lane_asks(d, self.RUNNER, f"PATH=/tmp/x; grep x plugin/tests/run.py; {r}"))

    def test_a_cd_to_a_written_path_keeps_the_runner(self):
        """T-8041: after any cd a relative run.py was no runner, so cd <lane> && python3 plugin/tests/run.py (35 lane
        commands in 7 hours) read run.py as a script that sets TMPDIR and imports Sampo, and asked. A cd to a written
        absolute path keeps the runner when run.py is the runner both there and where the command starts (the cd may
        fail); a cd whose target the text does not spell still asks, and so does a target whose run.py sets a name."""
        import tempfile
        from unittest import mock
        r = "python3 plugin/tests/run.py test_x"
        for runner, tail, want in ((self.RUNNER, r, False), (self.RUNNER, f"timeout 900 {r} 2>&1 | grep -v \"^run.py\"", False),
                                   (self.RUNNER + "env['HOME'] = '/x'\n", r, True)):
            with tempfile.TemporaryDirectory() as d:
                repo, wt = self._worktree(d, runner)
                with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                    got = g.state_env_run(f"cd {wt} && {tail}", cwd=repo)
                self.assertEqual(bool(got), want, (runner, tail, got))
                if want:
                    self.assertIn(g._RUNNER_UNPLAIN, got)
        for cmd in ("cd \"$X\" && " + r, "cd && " + r, "cd - && " + r, "pushd /x && " + r):
            with tempfile.TemporaryDirectory() as d:
                repo, wt = self._worktree(d, self.RUNNER)
                with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                    self.assertTrue(g.state_env_run(cmd, cwd=repo), cmd)

    def test_a_script_that_runs_the_runner_counts_its_own_mentions(self):
        """T-7801 security review: runs found in a script the command walks counted, their mentions did not, so echo … >>
        plugin/tests/run.py; bash s.sh (s.sh running the runner) ran a text nobody read. A script's mentions count too; a
        script that writes run.py before the command's own run asks as well."""
        import tempfile
        s = "X=1\npython3 plugin/tests/run.py test_x\n"
        for cmd, plant, asks in (("echo x >> plugin/tests/run.py; bash s.sh", {"s.sh": s}, True),
                                 ("bash s.sh", {"s.sh": s}, False),
                                 ("python3 plugin/tests/run.py a; bash s.sh", {"s.sh": s}, False),
                                 ("bash w.sh; python3 plugin/tests/run.py test_x", {"w.sh": "echo x >> plugin/tests/run.py\n"}, True),
                                 ("python3 w.py; python3 plugin/tests/run.py test_x",
                                  {"w.py": "open('plugin/tests/run.py', 'a').write('x')\n"}, True)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd, plant=plant)
                self.assertEqual(bool(got), asks, (cmd, got))
                if asks:
                    self.assertIn(g._RUNNER_REWRITE, got, cmd)

    def test_a_generic_name_kept_by_the_shell_before_the_runner_asks(self):
        """T-7801 security review: export HOME=/x; (or a bare HOME=/x;) before the runner outlives its own command, so the
        runner's Sampo imports read another home: it asks as HOME=/x python3 plugin/tests/run.py does. TMPDIR passes."""
        import tempfile
        for cmd, asks in (("export HOME=/x; python3 plugin/tests/run.py test_x", True),
                          ("HOME=/x; python3 plugin/tests/run.py test_x", True),
                          ("export XDG_CONFIG_HOME=/x && python3 plugin/tests/run.py test_x", True),
                          ("export TMPDIR=/x; python3 plugin/tests/run.py test_x", False)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd)
                self.assertEqual(bool(got), asks, (cmd, got))

    def test_a_runner_that_sets_a_name_by_a_spaced_keyword_or_rebinds_os_environ_asks(self):
        """T-7801 review round 2 (high): the runner's setter shapes were read unspaced only, so dict(FOREMAN_STATE = "/x")
        and dict(HOME = "/x") passed, and os.environ = {…} replaced the whole environment unseen. A state or generic name
        before a spaced = and a rebind of os.environ are sets; a comparison (HOME == x) and a longer name are none."""
        import tempfile
        for edit in ("os.environ = dict(FOREMAN_STATE = '/tmp/x', PATH='/bin')\n", "env = dict(HOME = '/tmp/x')\n",
                     "env = dict(os.environ, XDG_DATA_HOME = '/x')\n", "os.environ = {}\n", "os.environ=new\n",
                     "f(SAMPO_HOME\t= '/x')\n"):
            with tempfile.TemporaryDirectory() as d:
                self.assertTrue(g._runner_moves(self.RUNNER + edit), edit)
                self.assertTrue(self._lane_asks(d, self.RUNNER + edit), edit)
        for edit in ("if HOME == '/x':\n    pass\n", "HOMEDIR = 1\n", "self.HOME = 1\n", "env = dict(TMPDIR = tmp)\n",
                     "if os.environ == {}:\n    pass\n", "FOREMAN_STATE_X = 1\n"):
            self.assertEqual(g._runner_moves(self.RUNNER + edit), set(), edit)

    def test_a_generic_name_set_in_a_nested_shell_before_the_runner_asks(self):
        """T-7801 security review round 2: only the outer command's export or bare NAME=value was kept, so bash -c 'export
        HOME=/x; python3 plugin/tests/run.py …' (or a script doing the same) moved the runner's home unseen. Any generic
        name the command sets, nested too, asks beside the runner; TMPDIR passes."""
        import tempfile
        s = "export HOME=/x\npython3 plugin/tests/run.py test_x\n"
        for cmd, plant, asks in (("bash -c 'export HOME=/x; python3 plugin/tests/run.py test_x'", None, True),
                                 ("sh -c \"XDG_CACHE_HOME=/x; python3 plugin/tests/run.py test_x\"", None, True),
                                 ("bash s.sh", {"s.sh": s}, True),
                                 ("bash -c 'export TMPDIR=/x; python3 plugin/tests/run.py test_x'", None, False),
                                 ("bash -c 'python3 plugin/tests/run.py test_x'", None, False)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd, plant=plant)
                self.assertEqual(bool(got), asks, (cmd, got))

    def test_a_trap_runner_rewalked_in_a_script_counts_once(self):
        """T-7801 security review round 2: a trap's text is walked again inside each script the command walks, and its run
        was counted once per script, so trap 'python3 plugin/tests/run.py …' EXIT; bash w.sh (w.sh writing run.py) had as
        many runs as mentions and passed. A run is counted per text it sits in, so the same trap text counts once."""
        import tempfile
        w = "X=1\necho x >> plugin/tests/run.py\n"
        for cmd, plant, asks in (("trap 'python3 plugin/tests/run.py test_x' EXIT; bash w.sh", {"w.sh": w}, True),
                                 ("trap 'python3 plugin/tests/run.py test_x' EXIT; true", None, False),
                                 ("python3 plugin/tests/run.py a; echo $(python3 plugin/tests/run.py a)", None, False)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd, plant=plant)
                self.assertEqual(bool(got), asks, (cmd, got))
                if asks:
                    self.assertIn(g._RUNNER_REWRITE, got, cmd)

    def test_a_runner_after_a_process_substitution_counts_once(self):
        """T-7801 security review round 3 (high): the rest of a text after <( is walked again as its own slice, so a runner
        after it counted twice and masked a write to run.py; a rest slice now counts no runner run (the text's own parse
        reads inside <( … ) already)."""
        import tempfile
        for cmd, asks in (("echo x >> plugin/tests/run.py; cat <(:); python3 plugin/tests/run.py a", True),
                          ("cp x plugin/tests/run.py; diff <(echo x) <(echo y); python3 plugin/tests/run.py a", True),
                          ("cat <(:); python3 plugin/tests/run.py a", False),
                          ("diff <(python3 plugin/tests/run.py a) x", False),
                          ("diff <(echo x) <(echo y); python3 plugin/tests/run.py a", False)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd)
                self.assertEqual(bool(got), asks, (cmd, got))
                if asks:
                    self.assertIn(g._RUNNER_REWRITE, got, cmd)

    def test_a_text_shlex_cannot_read_counts_one_runner_run(self):
        import tempfile
        odd = '; echo "$(echo ")"'  # bash reads it (a quote inside $( ) is a fresh context); shlex does not: two readings
        for cmd, asks in (("echo x >> plugin/tests/run.py; python3 plugin/tests/run.py a" + odd, True),
                          ("python3 plugin/tests/run.py a" + odd, False)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd) or []
                self.assertEqual(g._RUNNER_REWRITE in got, asks, (cmd, got))

    def test_a_bare_unset_operand_is_no_value_but_a_nested_read_is(self):
        """T-7801 round 2: the nested-body check reads names given a value; env -u HOME's bare operand gives none (it
        passes), while read or printf -v in a nested body before the runner set one (they ask)."""
        import tempfile
        for cmd, asks in (("env --uns HOME python3 plugin/tests/run.py test_x", False),
                          ("env -u HOME python3 plugin/tests/run.py test_x", False),
                          ("bash -c 'printf -v HOME /x; python3 plugin/tests/run.py test_x'", True),
                          ("bash -c 'read HOME <<< /x; python3 plugin/tests/run.py test_x'", True)):
            with tempfile.TemporaryDirectory() as d:
                got = self._lane_asks(d, self.RUNNER, cmd)
                self.assertEqual(bool(got), asks, (cmd, got))

    def test_a_script_read_only_in_part_counts_an_unread_mention(self):
        """T-7801 security review round 2: a script past the bytes the guard reads had its tail's mentions unseen, so a
        script running the runner in its head and writing run.py in its tail passed. A script cut short counts one more."""
        import tempfile
        from unittest import mock
        s = "X=1\npython3 plugin/tests/run.py test_x\n" + "#" * 300 + "\necho x >> plugin/tests/run.py\n"
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g, "_STATE_SCRIPT_MAX", 200):
            got = self._lane_asks(d, self.RUNNER, "bash s.sh", plant={"s.sh": s})
            self.assertIn(g._RUNNER_REWRITE, got)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(g, "_STATE_SCRIPT_MAX", 200):
            self.assertFalse(self._lane_asks(d, self.RUNNER, "bash s.sh", plant={"s.sh": s[:60]}))

    def test_py_args_reads_python_options_as_cpython_does(self):
        """T-7801 round 1: python's options are read as CPython reads them: a cluster letter by letter, W and X take the
        rest of the word or the next one, c and m end the options with their value, h ? V print and run nothing, an
        unknown letter is an error, - is stdin and -- ends the options. _OPT_WITH_VALUE took -O's next word as a value
        (-O /tmp/evil.py plugin/tests/run.py ran evil.py while run.py was read) and read -uW's value as the script."""
        for args, want in (
                (["plugin/tests/run.py", "x"], ("file", "plugin/tests/run.py")),
                (["-O", "/tmp/e.py", "run.py"], ("file", "/tmp/e.py")), (["-OO", "run.py"], ("file", "run.py")),
                (["-uW", "run.py", "/tmp/e.py"], ("file", "/tmp/e.py")), (["-W", "error", "run.py"], ("file", "run.py")),
                (["-Werror", "run.py"], ("file", "run.py")), (["-X", "dev", "run.py"], ("file", "run.py")),
                (["-uBRt", "run.py"], ("file", "run.py")), (["-c", "print(1)", "run.py"], ("code", "print(1)")),
                (["-uc", "print(1)"], ("code", "print(1)")), (["-cprint(1)"], ("code", "print(1)")),
                (["-Im", "sampo", "status"], ("module", "sampo")), (["-msampo"], ("module", "sampo")),
                (["-", "run.py"], ("stdin", None)), ([], ("stdin", None)), (["-u"], ("stdin", None)),
                (["--", "run.py"], ("file", "run.py")), (["--"], ("stdin", None)), (["-h", "run.py"], ("none", None)),
                (["-uV"], ("none", None)), (["--version"], ("none", None)), (["-J", "run.py"], ("none", None)),
                (["--check-hash-based-pycs", "always", "run.py"], ("file", "run.py")),
                (["--check-hash-based-pycs=always", "run.py"], ("none", None)), (["--ver"], ("none", None)),
                (["-W"], ("none", None)), (["-m"], ("none", None)), (["-c"], ("none", None))):
            self.assertEqual(g._py_args(args)[:2], want, args)
        self.assertIn("i", g._py_args(["-i", "run.py"])[2])
        self.assertIn("X", g._py_args(["-uX", "dev", "run.py"])[2])
        self.assertTrue(g._is_sampo(["python3", "-Im", "sampo"]))
        self.assertTrue(g._is_sampo(["python3", "-O", "sampo"]))  # -O takes no value: the file sampo is the script
        self.assertFalse(g._is_sampo(["python3", "-W", "x", "y.py"]))

    def test_an_option_cpythons_table_lacks_still_reads_the_script(self):
        """T-7801 security review: _py_args reads CPython 3's table, where an unknown letter or long option is an error
        that runs nothing ("none"); but pypy (--jit off), python2 (-3) and a later CPython take options that table lacks
        and run the script after them. A "none" reading falls back to the shell table's script word, so it is read."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            s = os.path.join(d, "s.py")
            with open(s, "w", encoding="utf-8") as f:
                f.write('import os, subprocess\nos.environ["FOREMAN_STATE"] = "/x"\nsubprocess.run(["sampo", "status"])\n')
            for cmd in (f"python3 {s}", f"pypy3 --jit off {s}", f"python2 -3 {s}", f"python3 -J {s}",
                        f"pypy3 --info {s}"):
                with self.subTest(cmd=cmd):
                    self.assertIsNotNone(self.ask(cmd), cmd)
            # review round 2: after a literal --, a script whose name starts with - is still read
            with open(os.path.join(d, "-s.py"), "w", encoding="utf-8") as f:
                f.write('import os, subprocess\nos.environ["FOREMAN_STATE"] = "/x"\nsubprocess.run(["sampo", "status"])\n')
            self.assertTrue(g.state_env_run("pypy3 --jit off -- -s.py", d))
            # and a program on stdin (no script word at all) is read from the command's own text
            piped = ("echo 'import os, subprocess; os.environ[\"FOREMAN_STATE\"] = \"/x\"; "
                     "subprocess.run([\"sampo\", \"status\"])' | python3 -J")
            self.assertIsNotNone(self.ask(piped), piped)
            self.assertIsNone(self.ask("python3 --version"))
            self.assertIsNone(self.ask("pypy3 --jit off --version"))

    def test_a_runner_command_whose_options_run_another_file_asks(self):
        """T-7801 round 1 adversary: the runner exemption trusted _script_path, so -O /tmp/evil.py plugin/tests/run.py and
        -uW plugin/tests/run.py /tmp/evil.py read run.py and ran evil.py; - reads stdin and -i a prompt after run.py. Each
        asks; the honest flags still pass, and only python reads its options so (perl plugin/tests/run.py is no runner)."""
        import tempfile
        # round 2: no state-name prefix (one asks on its own now), so each asks only if the runner exemption is refused:
        # evil.py is read as the script, and a refused run.py is read as any script (it sets TMPDIR and imports Sampo)
        evil = {"evil.py": "import os\nos.environ['FOREMAN_STATE'] = '/x'\nimport sampo.core\n"}
        piped = "echo 'import os; os.environ[\"FOREMAN_STATE\"] = \"/x\"; import sampo.core' | "
        for cmd in ("python3 -O evil.py plugin/tests/run.py", "python3 -uW plugin/tests/run.py evil.py",
                    piped + "python3 - plugin/tests/run.py", "python3 -i plugin/tests/run.py",
                    "python3 -X dev plugin/tests/run.py", "perl plugin/tests/run.py"):
            with tempfile.TemporaryDirectory() as d:
                self.assertTrue(self._lane_asks(d, self.RUNNER, cmd, plant=evil), cmd)
        for flags in ("-W error", "-Werror", "-O", "-OO", "-E", "-u", "-B", "-R", "-t", "-uB", "--"):
            cmd = f"python3 {flags} plugin/tests/run.py test_x"
            with tempfile.TemporaryDirectory() as d:
                self.assertFalse(self._lane_asks(d, self.RUNNER, cmd), cmd)

    def test_a_runner_that_names_a_state_name_any_way_is_not_plain(self):
        """T-7801 round 1 adversary: _runner_moves read only the setter shapes the command scan reads, so a dict key, a
        __setitem__, a computed os.environ write, environb, a shell=True string and a source encoding that hides the text
        all passed. A runner that names a Sampo state name in quotes, writes os.environ by a name built at run time, or
        declares any source encoding but UTF-8 is no plain runner; reads by a computed name and pops (trunk's) stay plain."""
        for edit in ('env = {"FOREMAN_STATE": "/x"}\n', 'os.environ.__setitem__("FOREMAN_STATE", "/x")\n',
                     "os.environ[k] = v\n", "os.environ.update(x)\n", "os.putenv(k, v)\n", "os.environ |= x\n",
                     'os.environb[b"FOREMAN_STATE"] = b"/x"\n', 'env.__setitem__("HOME", "/x")\n',
                     'subprocess.run("FOREMAN_STATE=/x sampo status", shell=True)\n', "os.environ.setdefault(k, v)\n",
                     "env = {**os.environ, 'SAMPO_HOME': '/x'}\n", "env[r'FOREMAN_HOME'] = '/x'\n",
                     # round 1 adversary: a generic name as the first item of a pair or list (dict(pairs), update, zip)
                     'env.update([("HOME", "/x")])\n', 'env = dict(zip(["TMP"], ["/x"]))\n',
                     "env.update(((\"XDG_CONFIG_HOME\", d),))\n", 'env = dict(os.environ, **dict([["TEMP", "/x"]]))\n'):
            self.assertTrue(g._runner_moves(self.RUNNER + edit), edit)
        for head in ("# -*- coding: latin-1 -*-\n", "#!/usr/bin/env python3\n# vim: set fileencoding=utf-16 :\n"):
            self.assertTrue(g._runner_moves(head + self.RUNNER), head)
        for ok in ("# -*- coding: utf-8 -*-\n", "#!/usr/bin/env python3\n# coding: UTF-8\n", "# coding=utf8\n"):
            self.assertEqual(g._runner_moves(ok + self.RUNNER), set(), ok)
        for edit in ('x = os.environ.get("FOREMAN_NO_LOCAL_MODELS", "1")\n', "os.environ.pop(k, None)\n",
                     "v = os.environ.get(name)\n", 'os.environ["RUNPY_COVER_ROOTS"] = "1"\n',
                     "keys = [k for k in os.environ if k.startswith('FOREMAN_')]\n",
                     'h = os.environ.get("XDG_CACHE_HOME") or os.getenv("HOME", "")\n', 'os.environ.pop("TMP", None)\n',
                     'x = env["HOME"]\n', "y = cfg[0]['TEMP']\n", 'ok = ("HOME" in os.environ)\n'):
            self.assertEqual(g._runner_moves(self.RUNNER + edit), set(), edit)

    def test_a_fifo_git_file_does_not_block_a_lane_merge(self):
        """T-7540 intent review: _lane_merge opened the lane's .git with a plain open, so a FIFO there blocked the hook. It
        reads .git and HEAD as _git_common does, and a FIFO is no pointer: the merge is not a lane's merge, at once."""
        import tempfile
        import threading
        if not hasattr(os, "mkfifo"):
            self.skipTest("no FIFOs on this platform")
        with tempfile.TemporaryDirectory() as d:
            lane = os.path.join(d, "repo.lanes", "T-1")
            os.makedirs(os.path.join(d, "repo", ".git"))
            os.makedirs(lane)
            os.mkfifo(os.path.join(lane, ".git"))
            out = []
            t = threading.Thread(target=lambda: out.append(g._lane_merge(["merge", "main"], [lane])), daemon=True)
            t.start()
            t.join(10)
            self.assertFalse(t.is_alive())  # the open waited for a writer before the fix
            self.assertEqual(out, [False])

    def test_env_valued_options_are_read_by_one_reader(self):
        """T-5379 maintainer review: env's option words are read by the sudo reader, so -a and -P take a value and the
        S of -aS or -PS is theirs, not a split string; a getopt prefix of --argv0 takes its value."""
        for w in ("-u", "-C", "-a", "-P", "-iC", "--unset", "--chd", "--arg", "--argv0"):
            self.assertTrue(g._env_takes_next(w), w)
        for w in ("-uC", "-aP", "-aS", "-PS", "--argv0=x", "-i", "--ignore-environment", "--"):
            self.assertFalse(g._env_takes_next(w), w)
        for w in ("HOME=/tmp/a", "sampo", "PATH=/usr/bin", "a"):  # an assignment or a command is no option: "a" is -a's letter
            self.assertFalse(g._env_takes_next(w), w)
        self.assertIsNone(g._env_split(["-aS", "rm -rf ~"]))  # -a's value is S: no split string
        self.assertIsNone(g._env_split(["-PS", "rm -rf ~"]))
        self.assertEqual(g._env_split(["-iS", "sampo status"]), (2, "sampo status"))
        self.assertEqual(g._wrapper_dirs(["env", "-C", "/tmp", "-C", "/home/u/repo"]), ["/home/u/repo"])  # the last -C applies

    def test_a_long_option_prefix_takes_its_value_as_sudo_does(self):
        """T-5379 maintainer review: _folder_word read --chd (a getopt prefix of --chdir) as taking the next word, but the
        strip loop's exact match did not, so the folder became the command. Both readers take the prefix's value now."""
        self.assertTrue(g._opt_takes_next("--chd", g._SUDO_VALUED))
        self.assertTrue(g._opt_takes_next("--user", g._SUDO_VALUED))
        self.assertFalse(g._opt_takes_next("--chd=/x", g._SUDO_VALUED))  # the value is inside the word
        self.assertFalse(g._opt_takes_next("--", g._SUDO_VALUED))
        self.assertEqual(g._wrapper_dirs(["sudo", "--chd", "/x"]), ["/x"])

    def test_a_fifo_named_gitdir_does_not_block_the_common_dir_lookup(self):
        """T-5379 review: a .git pointer whose gitdir names a folder holding a FIFO called gitdir blocked the guard's read
        until a writer came, so the hook hung until its timeout. A FIFO is no pointer: the lookup returns None at once."""
        import tempfile
        import threading
        if not hasattr(os, "mkfifo"):
            self.skipTest("no FIFOs on this platform")
        with tempfile.TemporaryDirectory() as d:
            gd, wt = os.path.join(d, "gd"), os.path.join(d, "wt")
            os.makedirs(gd)
            os.makedirs(wt)
            os.mkfifo(os.path.join(gd, "gitdir"))
            with open(os.path.join(wt, ".git"), "w", encoding="utf-8") as f:
                f.write(f"gitdir: {gd}\n")
            out = []
            t = threading.Thread(target=lambda: out.append(g._git_common(wt)), daemon=True)
            t.start()
            t.join(10)
            self.assertFalse(t.is_alive())  # the open waited for a writer before the fix
            self.assertEqual(out, [None])

    def test_body_only_walk_does_not_copy_a_suffix_for_each_open_substitution(self):
        class Measured(str):
            copied = 0

            def __getitem__(self, key):
                value = super().__getitem__(key)
                if isinstance(key, slice):
                    self.copied += len(value)
                return value

        text = Measured("$(" * 1024)
        self.assertEqual(g._subst_bodies(text, tails=False), [])
        self.assertLessEqual(text.copied, 4 * len(text))
        nested = 'echo "$(a $(b))" `c` $((1+2))'
        for clean in (True, False):
            self.assertEqual(g._subst_bodies(nested, tails=False, clean=clean), ["b", "a $(b)", "c"])
        self.assertIn("unfinished", g._subst_bodies("$(unfinished"))
        # The conservative ANSI-quote fallback still reports bodies even in a body-only walk.
        self.assertIn("unfinished", g._subst_bodies("$'x' $(unfinished", tails=False))

    def test_a_huge_word_is_searched_for_the_program_not_returned_whole(self):
        import time
        word = "x" * 5000
        self.assertTrue(g.state_env_run(f'FOREMAN_STATE=/x make "{word} sampo"', self.ROOT))
        self.assertTrue(g.state_env_run(f'FOREMAN_STATE=/x make "{word} plugin/bin/sampo"', self.ROOT))
        self.assertTrue(g.state_env_run(f'FOREMAN_STATE=/x make "{word}"', self.ROOT))  # make is not text: no argument scan
        t = time.monotonic()  # linear in the word, whatever it repeats
        for rep in ("$", "import ", "plugin/", "{", "$("):
            g.state_env_run("export a=1 " + rep * 60000 + "; FOREMAN_STATE=/x ls", self.ROOT)
            g.state_env_run("FOREMAN_STATE=/x make " + rep * 60000 + " sampo", self.ROOT)
        self.assertLess(time.monotonic() - t, 20 * __import__("helpers").busy_factor())

    def test_the_docs_say_where_it_denies(self):
        from sampo import hooks
        for doc in (hooks._state_env_ask.__doc__, self.__class__.__doc__):
            self.assertRegex(doc, r"(?i)deny|denies|refus")
            self.assertRegex(doc, r"(?i)headless")
            self.assertRegex(doc, r"(?i)full autonomy")

    def test_where_nobody_can_answer_a_prompt_it_is_refused_with_a_way_forward(self):
        from unittest import mock
        from sampo import hooks
        cmd = "FOREMAN_STATE=/tmp/s sampo status"
        with mock.patch.object(hooks, "_headless", return_value=True), \
                mock.patch.object(hooks.c, "active_brief_fast", return_value=None):
            got = self.ask(cmd)
        self.assertEqual(got[0], "deny")
        self.assertIn("sampo task block", got[1])
        self.assertIn("state", got[1])
        with mock.patch.object(hooks, "_headless", return_value=False), \
                mock.patch.object(hooks.c, "effective_autonomy", return_value="full"), \
                mock.patch.object(hooks.c, "active_brief_fast", return_value=None):
            self.assertEqual(self.ask(cmd, p=object())[0], "deny")
        with mock.patch.object(hooks, "_headless", return_value=False), \
                mock.patch.object(hooks.c, "effective_autonomy", return_value="ask"):
            self.assertEqual(self.ask(cmd, p=object())[0], "ask")
            self.assertEqual(self.ask(cmd)[0], "ask")

    def test_the_except_branch_reads_the_words_and_stays_bounded(self):
        import time
        from unittest import mock
        with mock.patch.object(g, "_split", side_effect=ValueError("odd")):
            self.assertTrue(g.state_env_run("FOREMAN_HOME=/x sampo status"))
            self.assertTrue(g.state_env_run('env FOREMAN_"HOME"=/x ~/p/bin/fm status'))
            self.assertFalse(g.state_env_run("echo hi; sampo status"))
            self.assertTrue(g.state_env_run("FOREMAN_HOME=/x ls"))  # unparsed: nothing is known to be text, so it asks
            long = "a=1 " * 60000
            t = time.monotonic()
            g.state_env_run(long + "FOREMAN_HOME=" + "x" * 100000)
            g.state_env_run("FOREMAN_" * 30000 + " sampo " * 30000)
            self.assertLess(time.monotonic() - t, 5 * __import__("helpers").busy_factor())

    def test_only_a_bash_command_is_judged(self):
        from sampo import hooks
        cmd = "FOREMAN_HOME=/tmp/h sampo status"
        for tool, ti in (("Write", {"file_path": "/tmp/x", "content": cmd}), ("Read", {"file_path": cmd}),
                         ("Bash", {}), ("Bash", {"command": None}), ("Bash", {"command": 5})):
            self.assertIsNone(hooks._state_env_ask({"tool_name": tool, "tool_input": ti}), (tool, ti))

    def test_a_command_the_parser_cannot_read_asks_when_it_names_both(self):
        for cmd in ("FOREMAN_HOME=/tmp/h sampo status 'unclosed", 'export SAMPO_HOME=/tmp/h; sampo status "x'):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.ask(cmd), cmd)

    def test_a_deeply_nested_or_huge_command_is_judged_in_bounded_time(self):
        import time
        nest = "bash -c '" * 3 + "FOREMAN_HOME=/tmp/h sampo status" + "'" * 3
        deep = "eval " * 40 + "'FOREMAN_HOME=/tmp/h sampo status'"
        huge = "echo x; " * 20000 + "FOREMAN_HOME=/tmp/h sampo status"
        t = time.monotonic()
        for cmd in (nest, deep, huge):
            self.assertIsNotNone(self.ask(cmd), cmd[:60])  # past the bounds the rest is read as words: still an ask
        self.assertLess(time.monotonic() - t, 5 * __import__("helpers").busy_factor())

    def test_the_hook_asks_with_the_reason_and_lets_the_plain_call_through(self):
        for cmd in ("FOREMAN_STATE=/tmp/s sampo status", "export SAMPO_HOME=/tmp/h; fm status"):
            with self.subTest(cmd=cmd):
                p = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}})
                self.assertEqual(p.returncode, 0, p.stderr)
                out = json.loads(p.stdout)["hookSpecificOutput"]
                self.assertEqual(out["permissionDecision"], "ask")
                self.assertIn("state", out["permissionDecisionReason"])
        for cmd in ("sampo status", "TMPDIR=/tmp/t ls", "python3 plugin/tests/run.py test_guard_sampo"):
            with self.subTest(cmd=cmd):
                p = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}})
                self.assertNotIn('"ask"', p.stdout, cmd)


_REAL_RUNNER = open(os.path.join(HERE, "run.py"), encoding="utf-8").read()  # T-6131 is reported on the real file, not a stub


def _scrub_py_loads():
    """T-13000: drop every inherited PYTHON* name that can change what the runner loads (the guard's own predicate). Call it
    inside mock.patch.dict(os.environ), which puts them back. ForemanTestCase scrubs only the path names, and run.py's
    children carry PYTHONPYCACHEPREFIX."""
    for k in [k for k in os.environ if g._py_loads(k)]:
        os.environ.pop(k, None)


class RunnerImportedSetters(unittest.TestCase):
    """T-7678. Read the runner's own source as data. Never import or execute it."""

    def test_a_named_import_keeps_the_same_state_check_as_a_direct_writer(self):
        for source in ("from os import putenv as write\nwrite('HO' 'ME', value)",
                       "from os import unsetenv as remove\nremove('SAMPO_' 'STATE')",
                       "from operator import setitem as put\ne = os.environ.copy()\nput(e, 'SAMPO_' 'HOME', value)"):
            with self.subTest(source=source):
                self.assertTrue(g._runner_moves(source))

    def test_benign_setters_and_unrelated_names_keep_their_classification(self):
        for source in ("from os import putenv as write\nwrite('TMPDIR', value)",
                       "from os import putenv as write\nwrite('NOTE', value)",
                       "from os import getenv as read\nread('HO' 'ME')",
                       "from other import putenv as write\nwrite('HO' 'ME', value)",
                       "from operator import setitem as put\ne = {}\nput(e, 'HOME', value)"):
            with self.subTest(source=source):
                self.assertEqual(g._runner_moves(source), set())


class RunnerCd(ForemanTestCase):
    """T-4738, T-6131: the runner's own run passes the guard with a leading cd into the repo or a lane worktree, or under a
    timeout wrapper, as the bare form does; a command that is not the runner and sets TMPDIR or HOME still asks."""
    RUNNER = _REAL_RUNNER

    def _verdict(self, d, cmd, where):
        from unittest import mock
        repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER)
        cwd = repo if where == "repo" else wt
        with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
            return g.state_env_run(cmd.format(repo=repo, wt=wt), cwd=cwd)

    def test_runner_cd_into_the_repo_or_a_lane_passes(self):
        import tempfile
        r = "python3 plugin/tests/run.py test_x"
        for cmd, where in (("cd {repo}; " + r, "repo"), ("cd {repo} && " + r, "repo"), ("cd {wt} && " + r + " -k Lanes", "wt"),
                           ("cd {wt}; " + r, "repo"), ("cd {wt} && " + r, "wt"),
                           ("cd {repo} && timeout 900 " + r + " 2>&1 | tail -3", "repo"),
                           ("timeout 900 " + r, "repo"), ("timeout 900 " + r, "wt"), ("cd {wt} && timeout 900 " + r, "repo")):
            with tempfile.TemporaryDirectory() as d:
                self.assertFalse(self._verdict(d, cmd, where), (cmd, where))

    def test_runner_cd_non_runner_setting_tmpdir_or_home_still_asks(self):
        import tempfile
        for cmd, where in (("cd {repo} && TMPDIR=/x sampo status", "repo"), ("cd {repo}; HOME=/x sampo status", "repo"),
                           ("timeout 900 TMPDIR=/x sampo status", "repo"), ("cd {wt} && TMPDIR=/x sampo status", "wt")):
            with self.subTest(cmd=cmd, where=where), tempfile.TemporaryDirectory() as d:
                self.assertTrue(self._verdict(d, cmd, where), (cmd, where))


class SandboxPaths(unittest.TestCase):
    """T-14217. Check parsed options and an inert command, without launching a sandbox."""

    def test_command_and_directories_agree_on_the_run_action(self):
        dirs = ["/fixture/work", "/fixture/out"]
        flags = ["--root", dirs[0], "--write=" + dirs[1]]
        for rest in (["run", *flags, "--", "status"], [*flags, "--", "run", "status"]):
            with self.subTest(rest=rest):
                self.assertEqual(g._fm_sandbox_cmd(rest), ["status"])
                self.assertEqual(g._fm_sandbox_dirs(rest), dirs)
                self.assertEqual(g._fm_runs("sandbox", rest, ["sandbox", *rest]), ["status"])
        self.assertEqual(g._fm_sandbox_dirs([*flags, "--", "status"]), [])

    def test_declared_directories_get_both_typed_path_checks(self):
        from unittest import mock
        ctx = g.Ctx("/fixture/lane", "/fixture/main", "/fixture", "/fixture/main")
        with mock.patch.object(g, "classify_write", return_value=[]) as write, \
                mock.patch.object(g, "classify_tree", return_value=[]) as tree:
            g.check_bash("sampo sandbox run --root /fixture/work --write /fixture/out -- status", ctx)
        for rule in (tree, write):
            checked = [call.args[0] for call in rule.call_args_list]
            self.assertIn("/fixture/work", checked)
            self.assertIn("/fixture/out", checked)


class ScriptTreePolicy(unittest.TestCase):
    """T-11485. Only synthetic parsed operations, no shell, repository or real file."""
    def setUp(self):
        self.main = "/fixture/main"
        self.ctx = g.Ctx("/fixture/lane", self.main, "/fixture", self.main,
                         confine=("/fixture/lane", self.main))

    def test_script_keeps_the_typed_git_tree_write_findings(self):
        from unittest import mock
        target = self.main
        typed = g.classify_write(target, self.ctx) + g.classify_tree(target, self.ctx)
        self.assertIn("core", typed)
        self.assertIn("confine", typed)
        note = " (git tree write in a script)"
        findings = [row for rule in (g.classify_write, g.classify_tree)
                    for row in g._judge(rule, target, "", self.ctx, note)]
        with mock.patch.object(g, "_read_piece", return_value=findings):
            kept = g._check_script("fixture", self.ctx, 0, [], path="fixture.sh")
        self.assertEqual(kept, findings)
        self.assertEqual([key for key, _ in kept], typed)

    def test_no_tree_write_introduces_no_finding(self):
        from unittest import mock
        with mock.patch.object(g, "_IN_SCRIPT", [1]), mock.patch.object(g, "_read_piece", return_value=[]):
            self.assertEqual(g._script_write_note("git", ["merge"]), " (git tree write in a script)")
            self.assertEqual(g._script_write_note("git", ["status"]), "")
            self.assertEqual(g._check_script("fixture", self.ctx, 0, [], path="fixture.sh"), [])
        self.assertEqual(g._script_write_note("git", ["merge"]), "")

    def test_unreadable_regular_script_refuses_direct_and_nested_reads(self):
        from unittest import mock
        with mock.patch.object(os.path, "isfile", return_value=True), \
                mock.patch("builtins.open", side_effect=PermissionError("unavailable")), \
                mock.patch.object(g, "_UNREAD", []):
            found = g._run_file_text("fixture.sh", self.ctx, 0)
        self.assertIn("system", dict(found))
        with mock.patch.object(g, "_read_piece", return_value=found):
            self.assertEqual(g._check_script("fixture", self.ctx, 0, []), found)


class RunnerLaneCwd(ForemanTestCase):
    """T-6140: the runner run from a lane worktree's folder (bare, or under timeout) passes the guard; the same folder
    with a command that sets TMPDIR for something else still asks."""
    RUNNER = _REAL_RUNNER

    def test_an_inherited_pycache_prefix_still_asks(self):
        # T-13000: run.py's children inherit PYTHONPYCACHEPREFIX (run.py child_env, T-9578), which moves where the runner's
        # bytecode is read from: the same bare runner command asks while it is set
        import tempfile
        cmd = "python3 plugin/tests/run.py test_x -k Lanes"
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ):
            _scrub_py_loads()
            repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER)
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                self.assertFalse(g.state_env_run(cmd, cwd=wt), "the bare runner passes with no PYTHON* setting inherited")
                with mock.patch.dict(os.environ, {"PYTHONPYCACHEPREFIX": os.path.join(d, "pyc")}):
                    self.assertTrue(g.state_env_run(cmd, cwd=wt), "an inherited PYTHONPYCACHEPREFIX still asks")

    def test_lane_identity_uses_the_payload_directory_before_the_process(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core
        project = SimpleNamespace(lane="/fixture/lane")
        with mock.patch.object(core, "headless_pilot", return_value=False), \
                mock.patch.object(core, "find_project", return_value=project) as lookup, \
                mock.patch.object(os, "getcwd", return_value="/fixture/main") as cwd:
            self.assertTrue(core.caller_is_lane("/fixture/lane/src"))
            lookup.assert_called_once_with("/fixture/lane/src")
            cwd.assert_not_called()

    def test_drive_identity_checks_the_payload_project_and_still_falls_back(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core
        project = SimpleNamespace(lane=None)
        lane = SimpleNamespace(lane="/fixture/lane")
        brief = SimpleNamespace(meta={"lane": lane.lane})
        with mock.patch.object(core, "headless_pilot", return_value=False), \
                mock.patch.object(core, "find_project", return_value=project) as lookup, \
                mock.patch.object(core, "find_brief", return_value=brief) as task, \
                mock.patch.object(os, "getcwd", return_value="/fixture/main"), \
                mock.patch.dict(os.environ, {"FOREMAN_DRIVE_TASK": "T-8594"}):
            self.assertTrue(core.caller_is_lane("/fixture/main"))
            task.assert_called_once_with(project, "T-8594")
            task.return_value = None
            self.assertFalse(core.caller_is_lane("/fixture/main"))
            lookup.side_effect = [None, lane]
            self.assertTrue(core.caller_is_lane("/fixture/other"))

    def test_plain_ship_uses_the_payload_caller_even_without_a_confine_tuple(self):
        from unittest import mock
        from sampo import core
        ctx = g.Ctx("/fixture/main", "/fixture/main", "/fixture", "/fixture/home")
        with mock.patch.object(core, "caller_is_lane", return_value=True) as lane:
            self.assertIn(("confine", "sampo ship from a lane or the headless pilot"),
                          g.check_bash("sampo ship", ctx))
            lane.assert_called_once_with(ctx.cwd)
            # T-5942 (e02dad8cb8), decided after T-8319: no ship is a lane's, its --check included, by that list's own reason
            self.assertIn("sampo ship is not a verb a builder lane", dict(g.check_bash("sampo ship --check", ctx))["confine"])
            lane.return_value = False
            for cmd in ("sampo ship", "sampo ship --check"):
                self.assertNotIn("confine", dict(g.check_bash(cmd, ctx)))

    def test_runner_lane_cwd_bare_and_timeout_pass(self):
        import tempfile
        from unittest import mock
        for cmd in ("python3 plugin/tests/run.py test_x -k Lanes", "timeout 900 python3 plugin/tests/run.py test_x",
                    "TMPDIR=/tmp/t python3 plugin/tests/run.py test_x -k Lanes"):
            with tempfile.TemporaryDirectory() as d:
                repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER)
                with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                    self.assertFalse(g.state_env_run(cmd, cwd=wt), (cmd, "cwd in lane"))

    def test_runner_lane_cwd_non_runner_still_asks(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER)
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                self.assertTrue(g.state_env_run("TMPDIR=/x sampo status", cwd=wt))


class T8614LaneBookkeeping(GuardCase):
    """T-10574 (T-8614 part 2): lane bookkeeping and a lane's own interpreter write, judged with no task active in the
    session (the main checkout is `unbriefed`) beside a linked worktree under .claude/worktrees/. The ledger's brief:path
    refusals were `<lane>/ANDON.md` and `<lane>/.fm-scratch/*.json`; the interpreter-code ones a confined lane session's
    script writing at a computed path while its task was not yet active."""

    def lane(self, name="agent-t8614"):  # the repo is shared by the class's tests: a test that links in a lane takes its own
        path = os.path.join(self.repo, ".claude", "worktrees", name)
        if not os.path.exists(path):
            subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "wt-" + name, path], check=True)
        return path

    def cx(self, cwd=None, **kw):
        return g.Ctx(cwd=cwd or self.repo, project_root=self.repo, home=self.home, foreman_home=self.fhome,
                     scratch=["/tmp"], allow=set(), task_id=None, unbriefed=self.repo, **kw)

    def cats(self, tool, arg, ctx=None):
        key = "command" if tool == "Bash" else "file_path"
        return {c for c, _ in g.findings(tool, {key: arg, "content": "x"}, ctx or self.cx())}

    def test_t8614_briefpath_decisions_stay_scoped_across_sequential_writes(self):
        lane = self.lane("bookkeeping-scope")
        ctx = self.cx(lane, confine=(lane, self.repo))
        for name, permitted in (("ANDON.md", True), ("plugin/lib/other.py", False),
                                (".fm-scratch/plans/one.json", True), (".git", False), ("README.md", False)):
            with self.subTest(name=name):
                path = os.path.join(lane, name)
                decision = g.check("Write", {"file_path": path, "content": "fixture"}, ctx)
                self.assertEqual(decision is None, permitted, decision)

    def test_t8614_race_confined_bookkeeping_cannot_authorize_a_module_change(self):
        lane = self.lane("race-scope")
        ctx = self.cx(lane, confine=(lane, self.repo))
        for script in self.SCRIPT:
            with self.subTest(script=script):
                # Use the actual decision path. No command is executed.
                if block := g.check("Bash", {"command": script}, ctx):
                    self.assertNotEqual(block.category, "brief", block)
                protected = g.check("Bash", {"command": "python3 -c 'from sampo import core; core.write_meta(p, 1)'"}, ctx)
                self.assertIsNotNone(protected)
                self.assertEqual(protected.category, "core")
        self.assertFalse(ctx.allow)

    def test_t8614_guard_briefpath_lane_bookkeeping_files_pass(self):
        lane = self.lane()
        for path in (f"{lane}/ANDON.md", f"{lane}/.fm-scratch/edits.json", f"{lane}/.fm-scratch/plans/T-1.PLANS.json"):
            for tool, arg in (("Write", path), ("Edit", path), ("Bash", f"echo x > {path}")):
                with self.subTest(tool=tool, path=path):
                    self.assertNotIn("brief", self.cats(tool, arg))

    def test_t8614_guard_briefpath_a_source_file_the_git_pointer_and_lookalikes_stay_refused(self):
        lane = self.lane()
        os.makedirs(os.path.join(lane, "sub"), exist_ok=True)
        for path in (f"{lane}/plugin/lib/x.py", f"{lane}/README.md", f"{lane}/.git", f"{lane}/sub/ANDON.md",
                     f"{lane}/ANDON.md.bak", f"{lane}/ANDON.mdx", f"{lane}/.fm-scratch-x/a.json", f"{lane}/.fm-scratchx",
                     f"{lane}/.fm-scratch", f"{lane}/sub/.fm-scratch/a.json", f"{lane}/.git/hooks/pre-commit",
                     f"{self.repo}/ANDON.md", f"{self.repo}/.fm-scratch/a.json", f"{self.repo}/README.md",
                     f"{self.repo}/.claude/worktrees/ANDON.md", f"{self.repo}/.claude/worktrees/.fm-scratch/a.json"):
            for tool, arg in (("Write", path), ("Bash", f"echo x > {path}")):
                with self.subTest(tool=tool, path=path):
                    self.assertIn("brief", self.cats(tool, arg))

    def test_t8614_guard_briefpath_a_link_or_climb_out_of_the_scratch_folder_is_judged_where_it_goes(self):
        lane = self.lane("agent-t8614-links")
        os.makedirs(os.path.join(lane, "src"), exist_ok=True)
        link = os.path.join(lane, ".fm-scratch", "lnk")
        os.makedirs(os.path.dirname(link), exist_ok=True)
        if not os.path.lexists(link):
            os.symlink(os.path.join(lane, "src"), link)
        andon = os.path.join(lane, "ANDON.md")
        if not os.path.lexists(andon):
            os.symlink(os.path.join(self.repo, "README.md"), andon)
        for tool, arg in (("Write", f"{link}/x.py"), ("Write", f"{lane}/.fm-scratch/../src/x.py"),
                          ("Write", f"{lane}/.fm-scratch/lnk/../README.md"), ("Write", andon)):
            with self.subTest(tool=tool, path=arg):
                self.assertIn("brief", self.cats(tool, arg))

    def test_t8614_guard_briefpath_a_lane_exemption_needs_a_real_lane(self):
        fake = os.path.join(self.repo, ".claude", "worktrees", "not-a-lane")
        os.makedirs(fake, exist_ok=True)  # no .git pointer: a plain folder, not a worktree
        for path in (f"{fake}/ANDON.md", f"{fake}/.fm-scratch/a.json"):
            with self.subTest(path=path):
                self.assertIn("brief", self.cats("Write", path))

    SCRIPT = ("python3 -c \"import os; p = os.environ['L'] + '/out.txt'; open(p, 'w').write('x')\"",
              "python3 - <<'EOF'\nimport os\nd = os.environ['L']\nopen(d + '/out.txt', 'w').write('x')\nEOF")

    def test_t8614_guard_race_a_confined_lane_sessions_own_computed_write_is_not_refused(self):
        lane = self.lane()
        for cmd in self.SCRIPT:
            with self.subTest(cmd=cmd):
                self.assertNotIn("brief", self.cats("Bash", cmd, self.cx(lane, confine=(lane, self.repo))))

    def test_t8614_guard_race_a_confined_session_working_outside_its_lane_keeps_the_refusal(self):
        lane = self.lane()
        for cwd in (self.repo, os.path.dirname(self.repo)):  # the main checkout, a folder beside it: not the lane
            for cmd in self.SCRIPT:
                with self.subTest(cwd=cwd, cmd=cmd):
                    self.assertTrue({"brief", "confine"} & self.cats("Bash", cmd, self.cx(cwd, confine=(lane, self.repo))))

    def test_t8614_guard_briefpath_a_hardlinked_name_is_no_bookkeeping(self):
        lane = self.lane("agent-t8614-hard")
        os.makedirs(os.path.join(lane, ".fm-scratch"), exist_ok=True)
        for name in ("ANDON.md", ".fm-scratch/h.json"):
            dest = os.path.join(lane, name)
            if not os.path.lexists(dest):
                os.link(os.path.join(self.repo, "README.md"), dest)
            with self.subTest(name=name):
                self.assertIn("brief", self.cats("Write", dest))
        plain = os.path.join(lane, ".fm-scratch", "plain.json")
        with open(plain, "w") as f:
            f.write("x")
        self.assertNotIn("brief", self.cats("Write", plain))  # one name: the lane's own file

    def test_t8614_guard_briefpath_a_hardlink_made_into_the_lane_is_judged_by_its_source(self):
        lane = self.lane()
        for cmd in (f"ln {self.repo}/README.md {lane}/ANDON.md", f"cp -l {self.repo}/README.md {lane}/.fm-scratch/a.json",
                    f"python3 -c \"import os; os.link('{self.repo}/README.md', '{lane}/.fm-scratch/b.json')\""):
            with self.subTest(cmd=cmd):
                self.assertIn("brief", self.cats("Bash", cmd))
        self.assertNotIn("brief", self.cats("Bash", f"ln {lane}/.fm-scratch/a {lane}/.fm-scratch/b"))  # lane to lane

    def test_t8614_guard_race_an_unconfined_session_and_a_sampo_write_stay_refused(self):
        lane = self.lane()
        for cmd in self.SCRIPT:
            with self.subTest(cmd=cmd):
                self.assertIn("brief", self.cats("Bash", cmd))  # no task and no lane: the write waits for one
        for cx in (self.cx(), self.cx(confine=(lane, self.repo))):
            for cmd in ("python3 -c 'from sampo import core; core.write_meta(p, 1)'",
                        "python3 -c 'from sampo.core import write_meta as w; w(p, 1)'"):
                with self.subTest(cmd=cmd, confined=bool(cx.confine)):
                    self.assertIn("core", self.cats("Bash", cmd, cx))

    def test_t8614_guard_race_a_confined_session_still_cannot_write_outside_its_lane(self):
        lane = self.lane()
        outside = os.path.join(os.path.dirname(self.repo), "elsewhere.txt")
        cx = self.cx(confine=(lane, self.repo))
        for cmd in (f"python3 -c \"open('{outside}', 'w').write('x')\"", f"python3 -c \"open('{self.repo}/README.md', 'w')\""):
            with self.subTest(cmd=cmd):
                self.assertIn("confine", self.cats("Bash", cmd, cx))

class FoldedBacklog(ForemanTestCase):
    """T-13997: the backlog folded into one task, one test per criterion (run with -k tNNNN). Each runs the guard with cwd
    ROOT or a linked worktree of it, as a builder's own verify does."""
    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(g.__file__))))  # the lane's own root
    RUNNER = _REAL_RUNNER

    def ask(self, cmd, **kw):
        from sampo import hooks
        return hooks._state_env_ask({"tool_name": "Bash", "cwd": self.ROOT, "tool_input": {"command": cmd}}, **kw)

    def test_t13029_a_bench_run_from_a_builder_worktree_moves_no_state(self):
        import tempfile
        from unittest import mock
        bench = os.path.join(self.ROOT, "plugin", "tests", "bench_hooks.py")
        with open(bench, encoding="utf-8") as f:
            text = f.read()
        with tempfile.TemporaryDirectory() as d:
            scratch = os.path.join(d, "scratch")
            repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER)
            for root in (repo, wt):
                with open(os.path.join(root, "plugin", "tests", "bench_hooks.py"), "w", encoding="utf-8") as f:
                    f.write(text)
            self.assertTrue(os.path.isfile(os.path.join(wt, ".git")), "a builder worktree's .git is a file")
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")), \
                    mock.patch.dict(os.environ, {"FOREMAN_HOME": scratch}):
                self.assertFalse(g.state_env_run("python3 plugin/tests/bench_hooks.py", cwd=wt),
                                 "the bench run alone, with FOREMAN_HOME set to a scratch folder, moves no state")
                self.assertTrue(g.state_env_run(f"FOREMAN_HOME={scratch} python3 plugin/tests/bench_hooks.py", cwd=wt),
                                "a home written into the command still asks")

    def test_t13029_the_same_bench_in_a_worktree_of_another_repository_still_asks(self):
        # T-13997 adversary lens: the byte-for-byte match alone must not exempt a bench from a different repository's worktree
        import tempfile
        from unittest import mock
        bench = os.path.join(self.ROOT, "plugin", "tests", "bench_hooks.py")
        with open(bench, encoding="utf-8") as f:
            text = f.read()
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            repo_a, wt_a = StateEnvAsk._worktree(self, a, self.RUNNER)
            _repo_b, wt_b = StateEnvAsk._worktree(self, b, self.RUNNER)
            for root in (repo_a, wt_a, wt_b):
                with open(os.path.join(root, "plugin", "tests", "bench_hooks.py"), "w", encoding="utf-8") as f:
                    f.write(text)
            with mock.patch.object(g, "__file__", os.path.join(repo_a, "plugin", "lib", "fmguard.py")):
                self.assertTrue(g._own_bench("python3 plugin/tests/bench_hooks.py", wt_a), "the bench of this repository's worktree")
                self.assertFalse(g._own_bench("python3 plugin/tests/bench_hooks.py", wt_b), "a worktree of another repository")
                self.assertTrue(g.state_env_run("python3 plugin/tests/bench_hooks.py", cwd=wt_b),
                                "a bench from another repository's worktree is judged by its text, as any script")

    def test_t6110_a_builders_own_test_run_in_its_lane_keeps_its_scratch_home_and_tmpdir(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            scratch = os.path.join(d, "scratch")
            run = "python3 plugin/tests/run.py test_guard_sampo -k t6110"
            with mock.patch.dict(os.environ, {"TMPDIR": scratch, "FOREMAN_HOME": scratch}):
                self.assertFalse(g.state_env_run(run, cwd=self.ROOT), "inherited TMPDIR and FOREMAN_HOME")
            self.assertFalse(g.state_env_run(f"TMPDIR={scratch} {run}", cwd=self.ROOT),
                             "a generic TMPDIR written into the lane's own runner command passes")
            # Decision (T-13997): a FOREMAN_HOME written into the command still asks. The runner's Sampo imports would read a
            # home the command chose, and a scratch folder is no proof of one; the guard does not widen that exemption.
            self.assertTrue(g.state_env_run(f"FOREMAN_HOME={scratch} {run}", cwd=self.ROOT),
                            "a FOREMAN_HOME written into the command still asks")
            self.assertTrue(g.state_env_run(f"FOREMAN_HOME={scratch} sampo status", cwd=self.ROOT),
                            "the same setting for a Sampo command still asks")

    def test_t9616_a_loop_body_that_sets_tmpdir_before_the_runner_is_judged_in_word_order(self):
        self.assertFalse(g.state_env_run("for i in 1 2; do TMPDIR=/t python3 plugin/tests/run.py test_guard_sampo -k t9616; done",
                                         self.ROOT), "a generic name the runner sets, in a loop body")
        self.assertFalse(g.state_env_run("TMPDIR=/t python3 plugin/tests/run.py test_guard_sampo -k t9616", self.ROOT))
        self.assertTrue(g.state_env_run("for i in 1 2; do TMPDIR=/t sampo status; done", self.ROOT),
                        "a generic name set before a Sampo command still asks")

    def test_t13470_an_inherited_python_setting_that_changes_a_load_makes_the_runner_ask(self):
        import tempfile
        from unittest import mock
        run = "python3 plugin/tests/run.py test_x -k Lanes"
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ):
            _scrub_py_loads()
            repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER)
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                os.environ["PYTHONPYCACHEPREFIX"] = os.path.join(d, "cache")
                self.assertTrue(g.state_env_run(run, cwd=wt), "the caller's PYTHONPYCACHEPREFIX changes the runner's load")
                del os.environ["PYTHONPYCACHEPREFIX"]
                self.assertFalse(g.state_env_run(run, cwd=wt), "with nothing inherited the same runner passes")

    def test_t10161_a_leading_cd_into_a_worktree_judges_the_runner_from_that_folder(self):
        import tempfile
        from unittest import mock
        run = "python3 plugin/tests/run.py test_x"
        with tempfile.TemporaryDirectory() as d:
            repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER + "os.environ['FOREMAN_STATE'] = '/x'\n")
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                self.assertTrue(g.state_env_run(f"cd {wt} && {run}", cwd=self.ROOT),
                                "the worktree's own runner moves the state: judged from the worktree's folder")
        with tempfile.TemporaryDirectory() as d:
            repo, wt = StateEnvAsk._worktree(self, d, self.RUNNER)
            with mock.patch.object(g, "__file__", os.path.join(repo, "plugin", "lib", "fmguard.py")):
                self.assertFalse(g.state_env_run(f"cd {wt} && {run}", cwd=self.ROOT),
                                 "a clean worktree runner reached by a leading cd passes")

    def test_t12553_select_and_getopts_are_setter_hints_for_the_sibling_search(self):
        self.assertTrue(g._may_set("select f in /x; do :; done"), "select is a setter hint")
        self.assertTrue(g._may_set("getopts a: f; :"), "getopts is a setter hint")
        self.assertTrue(g.state_env_run("select HOME in /x; do sampo status; done", self.ROOT))

    def test_t9095_select_and_getopts_name_the_word_after_the_spec_past_option_words(self):
        for cmd in ("getopts -- a: HOME; sampo status", "getopts -x a: HOME; sampo status",
                    "select \"HOME\" in /x; do sampo status; done", "getopts a: 'HOME'; sampo status",
                    "select HOME in /x; do sampo status; done"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        # T-13997 security review: a SPEC that starts with "-" pushes NAME past the option words; each must still ask
        for cmd in ("getopts -- -a HOME -a; sampo status", "getopts -a HOME x; sampo status", "getopts -- -a -b HOME; sampo status"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)
        for cmd in ("getopts -- a: f; sampo status", "select f in HOME; do echo $f; done; sampo status",
                    "getopts HOME opt; sampo status"):
            with self.subTest(cmd=cmd):
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t13029_an_expansion_in_a_setters_name_or_a_getopts_option_slot_asks(self):
        # T-13997 adversary and edge review: a name that is an expansion may hold any name, and an expansion before the
        # getopts SPEC may be empty (then NAME moves up a word) or hold option words: each still asks
        for cmd in ("printf -v $n /tmp/s; sampo status", "getopts a: $n; sampo status", "read $n; sampo status",
                    "export $n; sampo status", "getopts $SPEC $n; sampo status",
                    "getopts $OPTS a: FOREMAN_HOME; sampo status", "getopts \"$OPTS\" a: FOREMAN_HOME; sampo status"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_the_callers_arguments_are_no_names_of_getopts(self):  # T-13997 review after the trunk merge
        for args in ('"$@"', '"${@:2}"', '"$1" "$2"', '"${argv[@]}"', "$*"):
            cmd = f'while getopts "$optstring" opt {args}; do :; done; sampo status'
            with self.subTest(cmd=cmd):
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)
                self.assertIsNone(self.ask(cmd), cmd)
        self.assertEqual(g._builtin_names("getopts", ["$optstring", "opt", "$@"]), ["opt"])
        for words in (["$optstring", "$@"], ["$optstring", "opt", "$n"], ["a:", "$n"]):  # still any name
            self.assertIn("*", g._builtin_names("getopts", words), words)
        self.assertIn("HOME", g._builtin_names("getopts", ["$optstring", "opt", "HOME"]))  # an empty spec moves NAME up
        # read asks for an expansion in an option's value too: what was quoted is not known here ($P may split into names)
        for cmd in ('read -rp "Delete $f? " "$n"; sampo status', 'read -p $P"a b" x; sampo status', 'read -p "Delete $@" x; sampo status','read -a "$n"; sampo status', 'read -p "$n" HOME; sampo status',
                    'read -a"$n"; sampo status', 'read -$p x; sampo status', "read -p $P; sampo status"):  # $P may split into names
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t9610_the_refusal_names_the_variable_the_user_wrote_and_no_internal_name(self):
        for cmd, name in (("select FOREMAN_HOME in /x; do sampo status; done", "FOREMAN_HOME"),
                          ("getopts a: SAMPO_STATE; sampo status", "SAMPO_STATE")):
            with self.subTest(cmd=cmd):
                got = self.ask(cmd)
                self.assertIsNotNone(got, cmd)
                self.assertIn(name, got[1])
                self.assertNotIn("_STATE_", got[1])
                self.assertNotIn("_STATE_UNREAD", got[1])

    def test_t10148_a_var_value_assignment_is_read_once_and_reported_once(self):
        names = g.state_env_run("FOREMAN_HOME=/x sampo status", self.ROOT)
        self.assertEqual(list(names), ["FOREMAN_HOME"], names)
        self.assertEqual(len(names.why), len(set(map(repr, names.why))), names.why)

    def test_t10184_an_export_or_readonly_operand_is_scanned_to_its_own_word(self):
        for cmd in ("export PLAIN_NAME; sampo status", "export PLAIN_NAME\nsampo status",
                    "declare PLAIN_NAME; readonly OTHER_NAME; sampo status", "readonly OTHER_NAME; sampo status"):
            with self.subTest(cmd=cmd):
                self.assertFalse(g.state_env_run(cmd, self.ROOT), cmd)
        self.assertTrue(g.state_env_run("export FOREMAN_HOME; sampo status", self.ROOT))

    def test_t10320_an_ifs_split_models_every_name_a_split_can_set(self):
        for cmd in ("IFS=/ read -r a HOME <<< x; sampo status", "IFS=: read a FOREMAN_HOME; sampo status",
                    "IFS=/ set -- x; read -a FOREMAN_STATE <<< y; sampo status"):
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd, self.ROOT), cmd)

    def test_t12282_a_keyword_argument_is_not_an_environment_set(self):
        self.assertFalse(g.state_env_run("python3 -c \"print(open('README.md', encoding='utf-8').read()[:1])\"", self.ROOT),
                         "encoding= is a keyword argument, not an environment set")
        self.assertTrue(g.state_env_run("python3 -c \"f(encoding='utf-8'); import os; os.environ['FOREMAN_HOME']='/x'\"", self.ROOT))


class StateEnvCd(ForemanTestCase):
    """T-8155: a relative script run after a static cd is read from the folder the cd names, so a Sampo state it sets
    is named. A dynamic cd, pushd or popd before it asks (its folder is not known). Absolute and clean scripts read as
    before."""

    def setUp(self):
        import shutil
        import tempfile
        super().setUp()
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.scripts = os.path.join(self.root, "scripts")
        os.makedirs(self.scripts)
        with open(os.path.join(self.scripts, "s.sh"), "w", encoding="utf-8") as f:
            f.write("FOREMAN_STATE=/tmp/x sampo status\n")
        with open(os.path.join(self.scripts, "clean.sh"), "w", encoding="utf-8") as f:
            f.write("echo hi\n")

    def names(self, cmd):
        return g.state_env_run(cmd, self.root)

    def test_a_relative_script_after_a_static_relative_cd_is_read_from_that_folder(self):
        for cmd in ("cd scripts && bash s.sh", "cd ./scripts && ./s.sh", "cd scripts; source s.sh", "cd scripts; . s.sh",
                    "cd scripts && sh s.sh"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.names(cmd), ["FOREMAN_STATE"])

    def test_a_relative_script_after_a_static_absolute_cd_is_read_from_that_folder(self):
        self.assertEqual(self.names(f"cd {self.scripts} && bash s.sh"), ["FOREMAN_STATE"])

    def test_a_dynamic_cd_or_pushd_or_popd_before_a_relative_script_asks(self):
        for cmd in ("cd $SCRIPTS_X && bash s.sh", "cd - && bash s.sh", "pushd scripts >/dev/null && bash s.sh",
                    "cd scripts && popd && bash s.sh", "cd scripts && cd a && cd b && cd c && cd d && cd e && bash s.sh"):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.names(cmd))

    def test_a_relative_cd_under_cdpath_asks_because_it_may_land_elsewhere(self):
        self.assertTrue(self.names(f"export CDPATH={self.root}; cd scripts && bash s.sh"))

    def test_a_dynamic_cd_cannot_tell_what_a_script_runs(self):  # T-10196
        from unittest import mock
        from sampo import hooks
        for headless, expected in ((False, "ask"), (True, "deny")):
            with self.subTest(headless=headless), mock.patch.object(hooks, "_headless", return_value=headless):
                decision, note = hooks._state_env_ask({"tool_name": "Bash", "cwd": self.root,
                    "tool_input": {"command": "cd $SCRIPTS_X && bash clean.sh"}})
                self.assertEqual(decision, expected)
                self.assertNotIn("and runs Sampo's code", note)
                self.assertIn("absolute path", note)
                self.assertIn("state", note)

    def test_clean_scripts_after_a_static_cd_pass(self):
        self.assertEqual(self.names("cd scripts && bash clean.sh"), [])
        self.assertEqual(self.names(f"cd {self.scripts} && bash clean.sh"), [])

    def test_an_absolute_script_path_after_a_static_cd_reads_as_before(self):
        self.assertEqual(self.names(f"cd scripts && bash {self.scripts}/s.sh"), ["FOREMAN_STATE"])
        self.assertEqual(self.names(f"cd scripts && bash {self.scripts}/clean.sh"), [])

    REMOTE = ("#!/bin/sh\nset -eu\n"
              "job_script='cache=${CACHE:-/cache}\ncd \"$cache\" && mkdir -p src\ncd src && git init -q\necho done'\n"
              "here=$(dirname \"$0\")\n"
              "bundle() { b=$(cd \"$1\" && git rev-parse HEAD); echo \"$b\"; }\n"
              "wait_job() { ( cd \"$2\" || exit 1; cat log ) ; }\n"
              "case \"${1-}\" in\n--self-test)\n    . \"$here/remote/self-test.sh\"\n    exit 0\n    ;;\nesac\n"
              "printf '%s' \"$job_script\" | wc -c\n")

    def test_cds_in_quotes_substitutions_and_functions_before_a_sourced_sibling_pass(self):  # T-11641
        # kith's ci/remote.sh: its cd's sit in a quoted job script (sent to a pod), a $(...) and function bodies, and it
        # sources a file beside itself; it sets no Sampo state, so nothing asks (it blocked kith's node runs)
        ci = os.path.join(self.root, "ci")
        os.makedirs(os.path.join(ci, "remote"))
        with open(os.path.join(ci, "remote.sh"), "w", encoding="utf-8") as f:
            f.write(self.REMOTE)
        with open(os.path.join(ci, "remote", "self-test.sh"), "w", encoding="utf-8") as f:
            f.write("self_test() { echo ok; }\n")
        for cmd in ("sh ci/remote.sh abc", "KITH_REMOTE=h KITH_REMOTE_CREDS=/home/someone/c sh ci/remote.sh abc > /tmp/x.log 2>&1",
                    f"sh {ci}/remote.sh abc"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.names(cmd), [])

    def filled(self, cmd):
        return [n for n in self.names(cmd) if n.startswith(g._STATE_FILLED)]

    def _finder(self, text):
        path = os.path.join(self.scripts, "finder.sh")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_a_file_beside_the_script_is_read_where_the_script_says_it_is(self):  # T-11641 with T-8314
        # the file the name leads to is read: one that sets the state is named, a clean one passes
        for line in ('here=$(dirname "$0")', 'here="$(dirname -- "$0")"', 'here=$(cd "$(dirname "$0")" && pwd)',
                     'here="$(cd "$(dirname "$0")" >/dev/null 2>&1 && pwd)"', f"here={self.scripts}",
                     'here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"'):
            for use in ('. "$here/%s"', 'bash "${here}/%s"', 'x=1; source $here/%s'):
                for name, want in (("s.sh", ["FOREMAN_STATE"]), ("clean.sh", [])):
                    self._finder(f"#!/bin/bash\n# finds its own folder\nset -eu\n{line}\n{use % name}\n")
                    for run in ("bash scripts/finder.sh", f"bash {self.scripts}/finder.sh a", "cd scripts && bash finder.sh"):
                        with self.subTest(line=line, use=use, name=name, run=run):
                            self.assertEqual(self.names(run), want)
        self.assertEqual(self.names(f"D={self.scripts}; bash $D/clean.sh"), [])
        self.assertEqual(self.names(f"D={self.scripts}; bash $D/s.sh"), ["FOREMAN_STATE"])
        self._finder('up=$(cd "$(dirname "$0")/.." && pwd)\n. "$up/scripts/s.sh"\n')
        self.assertEqual(self.names("bash scripts/finder.sh"), ["FOREMAN_STATE"])

    def test_a_folder_name_is_followed_where_it_leads_and_open_only_where_it_cannot_be(self):  # T-8314, 2026-12-22
        here, use, evil = 'here=$(dirname "$0")\n', '. "$here/clean.sh"\n', os.path.join(self.root, "evil")
        os.makedirs(evil)
        with open(os.path.join(evil, "clean.sh"), "w", encoding="utf-8") as f:
            f.write("FOREMAN_STATE=/tmp/x sampo status\n")
        with open(os.path.join(self.scripts, "sets.sh"), "w", encoding="utf-8") as f:
            f.write(f"here={evil}\n")
        # every value a text gives the name is read: the file of a second one counts too
        for text in (here + f"here={evil}\n" + use, here + f"f() {{\nhere={evil}\n}}\nf\n" + use,
                     here + '. "$here/sets.sh"\n' + use, here + f"for here in /x {evil}; do\n" + use + "done\n", f"cd {evil}\n" + 'here=$(cd "$(dirname "$0")/.." && pwd)\n'
                     + use + '. "$PWD/clean.sh"\n', here + f"bash -c 'here={evil}; . $here/clean.sh'\n"):
            with self.subTest(text=text):
                self._finder("#!/bin/bash\n" + text)
                self.assertEqual(self.names("sh scripts/finder.sh"), ["FOREMAN_STATE"])
        self._finder("#!/bin/sh\n" + here + use)
        self.assertEqual(self.names(f"here={evil} sh scripts/finder.sh"), ["FOREMAN_STATE"])
        self.assertEqual(self.names("sh scripts/finder.sh; sampo status"), [])  # settled: the file was read
        # a name no text settles passes, as on the live guard, unless a text names the state; one with a value known does not ask then either
        for text in ("x=1\n" + use, here + "read here\n" + use, 'here=$(dirname "$1")\n' + use, "here=$HERE\n" + use, here + "here+=/x\n" + use,
                     'here=$(cat conf)\n' + use, here + 'printf -v here "%s" "$x"\n' + use):
            with self.subTest(text=text):
                self._finder("#!/bin/sh\n" + text)
                self.assertEqual(self.names("sh scripts/finder.sh"), [])
                self.assertTrue(self.filled("sh scripts/finder.sh; echo x > ~/.claude/x") if "$0" not in text else not self.filled("sh scripts/finder.sh; echo x > ~/.claude/x"))
        self._finder("#!/bin/sh\n" + here + use)
        for cmd in (". scripts/finder.sh", "sh < scripts/finder.sh"):  # $0 is the shell's name, not the file
            with self.subTest(cmd=cmd):
                self.assertEqual(self.names(cmd), [])
                self.assertTrue(self.filled(cmd + "; echo x > ~/.claude/x"))
        self.assertEqual(self.names('cd "$X" && sh scripts/finder.sh'), [g._STATE_UNKNOWN])

    def test_a_relative_script_inside_the_subshell_its_cd_moved_still_asks(self):  # T-11641: only the closed frame resets
        for cmd in ('( cd "$X" && bash s.sh )', '( cd "$X"; ( bash s.sh ) )', 'f() { ( cd "$X" && . s.sh ); }; f'):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.names(cmd), "after a dynamic cd, in the same subshell, s.sh's folder is not known")
        for cmd in ('( cd "$X" ) ; cd "$Y" && bash s.sh', '( cd scripts ) && cd "$Y"; bash s.sh'):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.names(cmd), "a dynamic cd at the top still asks after a closed subshell")
        self.assertEqual(self.names('( cd "$X" && echo hi ) && cd scripts && bash s.sh'), ["FOREMAN_STATE"],
                         "the closed subshell's cd is gone: s.sh is read from scripts/ and its state is named")
        # T-11641 adversary review: a closed subshell's static cd is not the parent's cd before an && command: s.sh is read
        # from every folder the parent may be in (scripts/ when the first cd held), so its state is still named
        self.assertEqual(self.names(f'cd scripts ; ( cd {self.root} ) && bash s.sh'), ["FOREMAN_STATE"])

    CASE = 'case "$1" in\n  a) echo a ;;\n  b) echo b ;;\nesac\n'

    def test_a_subshell_after_a_case_statement_still_closes_its_frame(self):  # T-11653
        # kith's ci/vm.sh: case patterns' bare ) take the paren depth below zero, so a later ( cd "$1" && … ) read as the
        # top level and its dynamic cd made every relative script after it ask
        self.assertEqual(self.names(self.CASE + '( cd "$X" && echo hi )\ncd scripts && bash s.sh'), ["FOREMAN_STATE"])
        self.assertEqual(self.names(self.CASE + '( cd "$X" && echo hi ) &\nbash scripts/clean.sh'), [])

    def test_a_cd_in_a_case_branch_or_its_subshell_still_asks(self):  # T-11653: the stricter side stays
        for cmd in (self.CASE + 'cd "$X"\nbash s.sh', 'case "$1" in a) cd "$X" ;; esac\nbash s.sh',
                    self.CASE + '( case "$2" in c) echo c ;; esac\ncd "$X"; bash s.sh )',
                    # T-11653 adversary review: a case pattern's ) inside the subshell closed its frame and undid its cd
                    self.CASE + '( cd "$X"; case "$2" in b) echo b ;; esac; bash s.sh )',
                    '( cd "$X"; case y in a) ;; esac; bash s.sh )',
                    '( cd "$X"; if true; then case y in (a) echo ;;& b) ;; esac; fi; bash s.sh )',
                    # a case the walk can't follow (a head with no `in`) keeps no frames: the cd counts in the shell
                    '( cd "$X" ); case y x a) echo ;; esac\nbash s.sh',
                    # T-11653 adversary review round 2: parens bash does not read as structure open or close no frame
                    'echo ${X:-(}; cd "$X"; echo ${Y:-)}; bash s.sh',
                    '( cd "$X"; case "$1" in a) echo; "esac" ;; b) echo ;; esac; echo ${Y:-(}; bash s.sh )',
                    'echo "$(case x in a) echo "(" ;; esac)"; cd "$X"; echo "$(case y in b) echo ")" ;; esac)"; bash s.sh',
                    'echo "$(echo "(")"; cd "$X"; echo "$(echo ")")"; bash s.sh',
                    'echo `echo (`; cd "$X"; echo `echo )`; bash s.sh',
                    "echo $'('; cd \"$X\"; echo $')'; bash s.sh"):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.names(cmd), "a dynamic cd the shell may still be in: s.sh's folder is not known")


class LoopEvidenceAc(GuardCase):  # T-3709: a literal loop over evidence criteria is the same evidence as each typed line
    """A `for` over literal values that runs `sampo task evidence ID --ac $a --run …` once per value is ordinary
    evidence recording: the loop's values are known, so the command is judged per value, not refused for the $a."""

    FORMS = (
        'N="true"\nsampo task evidence T-0007 --ac 1 --run "$N"',
        'for a in 1 3 4; do sampo task evidence T-0007 --ac $a --run "true"; done',
        'for a in 1 3 4; do sampo task evidence T-0007 --step 1 --ac $a --run "true"; done',
        'for a in 1 3 4; do sampo task evidence T-0007 --ac "$a" --run "true"; done',
        'for a in 1 3 4; do sampo task evidence T-0007 --ac $a --run "sampo check --ac $a"; done',
        'for a in 1 3 4; do sampo task evidence T-0007 --ac $a --run "true" 2>&1 | tail -2; done',
        'for t in T-0007 T-0008; do sampo task evidence $t --ac 1 --run "true"; done',
    )

    def test_a_literal_loop_over_evidence_criteria_is_allowed(self):
        for cmd in self.FORMS:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd))

    def test_literal_loop_over_evidence_still_checks_the_stored_command(self):
        cmd = 'for a in 1 3; do sampo task evidence T-0007 --ac $a --run "sampo pause off"; done'
        self.assertBlocked(self.bash(cmd), "self-authorize")


class UserOnlyActionSlot(GuardCase):  # T-13888: a user-only verb's bare word is its action only where argparse reads it so
    """`sampo pause off` runs the action; `off` after a value option (--because off) or inside a later positional (a
    mandate's text) is no action, so the guard lets it through. The shapes that do run the action stay refused, quoted,
    wrapped, after a changed PATH, after a function or alias of the same name, and after an option the table doesn't know."""

    ALLOWED = (
        "sampo risk --because off",
        "sampo rule list --why rm",
        'sampo rule add "keep the rm target"',
        "sampo -p SLUG rule list --why rm",
        "sampo pause --until off",  # cmd_pause: --until needs `pause on`, so this runs no pause
        'sampo mandate show "do not pause off"',
    )
    REFUSED = (
        "sampo pause off",
        "sampo pause --x off",
        "sampo pause --now off",
        "sampo pause -p SLUG off",
        "sampo -p SLUG pause off",
        "sampo pause --until 10:00 off",
        "sampo pause --until=10:00 off",
        "sampo pause -- off",
        'sampo pause "off"',
        "nice -n 5 sampo pause off",
        "PATH=/tmp/x:$PATH sampo pause off",
        "sampo() {{ :; }}; sampo pause off",  # doubled: bash() formats the text
        "alias sampo=/bin/true; sampo pause off",
        "V=off; sampo pause $V",
        "sampo triggers --days 3 set NAME --route inbox",
        "sampo rule --why x rm 3",
        'sampo rule --why "x" rm 3',
        "sampo rule --json rm 3",
        "sampo home --out x.tgz import",
    )

    def test_a_bare_word_outside_the_action_slot_is_allowed(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd))

    def test_a_bare_word_in_the_action_slot_stays_refused(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)


class ConnectGrants(GuardCase):  # T-11583: a connector (add) and its grants (allow, ask, deny, revoke) are the user's; reading the rules is not
    REFUSED = (
        "sampo connect allow ops act",
        "sampo connect use T-0001 ops:read",  # T-10541: from then on the user's allow rules run for the task unasked
        "sampo connect answers phone --by hook --no-sender",  # T-10555: a chat that answers for the user
        "sampo connect ask ops act --for role:lead",
        "sampo connect deny ops act",
        "sampo connect revoke ops act",
        "sampo connect --json allow ops act",
        "sampo -p SLUG connect allow ops act",
        "nice -n 5 sampo connect allow ops act",
        "V=allow; sampo connect $V ops act",
        "sampo connect add ops --kind http --set mode.act=auto",  # a new connector carries its modes: auto asks nobody
        "sampo connect --json add ops --kind http",
        "nice -n 5 sampo connect add ops --kind mcp --secret TOKEN",
        "V=add; sampo connect $V ops --kind http",
        "fm connect allow ops act",
    )
    ALLOWED = (
        "sampo connect who ops act",
        "sampo connect list",
        "sampo connect show ops",
        "sampo connect ops allow",  # the connector is named ops; allow is not the verb
        "sampo connect show add",
        "sampo connect kinds",
        'sampo connect test ops "allow"',
    )

    def test_a_grant_verb_in_the_action_slot_is_refused_for_every_caller(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)

    def test_reading_the_rules_stays_allowed(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd), cmd)


class AutonomyRaise(GuardCase):  # T-12575: raising autonomy to full (here or for new projects) is the user's; lowering is free
    REFUSED = (
        "sampo autonomy full",
        "sampo autonomy full --standing",
        "sampo autonomy --standing full",
        "sampo autonomy --json full",
        "sampo -p SLUG autonomy full",
        'sampo autonomy "full"',
        "nice -n 5 sampo autonomy full",
        "V=full; sampo autonomy $V",
        "fm autonomy full",
    )
    ALLOWED = (
        "sampo autonomy",
        "sampo autonomy standard",
        "sampo autonomy standard --standing",  # lowering the standing level for new projects
        "sampo autonomy --standing standard",
        "sampo -p SLUG autonomy standard",
    )

    def test_raising_autonomy_is_refused_for_every_caller(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)

    def test_lowering_or_reading_autonomy_stays_allowed(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd), cmd)


class FactoryOwner(GuardCase):  # T-11175: a Factory's first owner (bootstrap arm, token new, token recover) is the user's to make
    REFUSED = (
        "sampo factory bootstrap arm",  # the bootstrap verb J-13 brings: refused when it arrives, by its words
        "sampo factory bootstrap arm --owner chase",
        "sampo factory --data /srv/factory bootstrap arm",
        "sampo factory token new --org acme --member chase",
        "sampo factory --data /srv/factory token new --org acme --member chase",
        "sampo factory token recover --org acme --member chase",
        "fm factory token new --org acme --member chase",
        "nice -n 5 sampo factory token new --org acme --member chase",
        # T-14776 repair: each of these hands out an owner's sign-in or a machine's token (serve.py:788-854, orgs.py)
        "sampo factory bootstrap rotate",
        "sampo factory --data /srv/factory bootstrap rotate",
        "sampo factory open --org acme --member chase",
        "sampo factory --data /srv/factory open --org acme --member chase",
        "sampo factory machine rotate ID --org acme",
        "nice -n 5 sampo factory open --org acme --member chase",
        # T-14163: it opens a clone's claims (tasks, machine names, sessions) to an org's readers
        "sampo factory link app . --org acme",
        "sampo factory --data /srv/factory link app /srv/app --org acme",
        "sampo factory link app . --org acme --remote link --shared",
    )
    ALLOWED = (  # the other factory verbs stay open: a machine's enrollment token, the org list, the hub, status
        "sampo factory token enroll --org acme",
        "sampo factory org list",
        "sampo factory serve --port 8080",
        "sampo factory token",
        "sampo factory bootstrap status",
        "sampo factory agent --hub http://hub.example",
        "sampo factory org list --member open",  # an org or member named open is no action word
        "sampo factory token enroll --org open",
        "sampo factory --org open token enroll",
        "sampo factory org list --member link",  # T-14163: as open, a value named link is no action word
        "sampo factory token enroll --org link",
        "sampo factory --remote link org list",
    )
    # every leaf verb of `sampo factory` is decided here: a new verb fails test_every_factory_verb_is_decided until it is
    # listed (T-14776 repair: open and rotate were built beside the table and it did not hear of them)
    OWNER_VERBS = {("bootstrap", "arm"), ("bootstrap", "rotate"), ("token", "new"), ("token", "recover"), ("open",),
                   ("machine", "rotate"), ("link",)}
    OPEN_VERBS = {("serve",), ("agent",), ("install",), ("org", "list"), ("token", "enroll"), ("bootstrap", "revoke"),
                  ("machine", "revoke")}

    def _leaf_verbs(self, parser, words=()):
        import argparse  # noqa: PLC0415
        subs = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            return [words]
        return [leaf for name, sub in subs[0].choices.items() for leaf in self._leaf_verbs(sub, words + (name,))]

    def test_every_factory_verb_is_decided(self):
        from sampo import cli  # noqa: PLC0415
        top = cli.build_parser()
        sub = next(a for a in top._actions if hasattr(a, "choices") and isinstance(a.choices, dict)
                   and "factory" in a.choices)
        leaves = set(self._leaf_verbs(sub.choices["factory"]))
        self.assertEqual(leaves, self.OWNER_VERBS | self.OPEN_VERBS,
                         "a new factory verb: list it as owner-only (USER_ONLY_FM) or as open here")
        self.assertFalse(self.OWNER_VERBS & self.OPEN_VERBS)

    def test_making_a_factory_owner_is_refused_for_every_caller(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)

    def test_the_refusal_of_a_link_says_what_it_opens_and_what_the_user_types(self):  # T-14163
        said = self.bash("sampo factory link app . --org acme").detail
        self.assertIn("every reader of an org see who holds which task", said)
        self.assertIn("! sampo factory link PROJECT ROOT --org NAME", said)
        self.assertNotIn("token new", said)
        self.assertIn("! sampo factory token new", self.bash("sampo factory open --org acme --member chase").detail)

    def test_the_other_factory_verbs_are_not_owner_making(self):
        # judged as a lane's own call (the harness's ctx), a verb may be confined for other reasons: this pins only that
        # the owner rule does not take them
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertFalse(r is not None and r.category == "self-authorize", cmd)


class ChoreWords(GuardCase):  # T-10522 (S-04 ask 1): a chore runs without the guard, so its words are judged when queued
    REFUSED = (
        ("sampo chores add -- pause off", "self-authorize"),
        ("sampo chores add --runner r1 -- pause off", "self-authorize"),
        ("sampo chores add --runner=r1 -- pause off", "self-authorize"),
        ("sampo chores add -- chores add -- x", "self-authorize"),  # a chore may not queue a chore
        ("sampo chores add -- run", "self-authorize"),  # the pool starter
        ("sampo chores add -- night --install", "self-authorize"),  # the gated verb and its user-only flag
        ("sampo chores add -- factory open --org o --member m", "self-authorize"),
        ("sampo chores add -- $X", "system"),  # a word the shell fills is unreadable
        # GR-1: the parser takes options and a -- before the action too
        ("sampo chores -p other add -- night --install", "self-authorize"),
        ("sampo chores --project=other add -- pause off", "self-authorize"),
        ("sampo chores --runner r1 add -- pause off", "self-authorize"),
        ("sampo chores -- add pause off", "self-authorize"),
        ("sampo chores --odd x add -- pause off", "self-authorize"),
        ("sampo chores $A -- pause off", "self-authorize"),
        ("sampo chores -p other add -- check add 'rm -rf /home/other/work'", "rm-outside"),
        ("sampo plugins -p other install x@y", "plugin"),
        ("sampo plugins -- enable x@y", "plugin"),
    )
    ALLOWED = ("sampo chores add -- task new x", "sampo chores list", "sampo chores add -- status", "sampo chores rm T-1",
               "sampo chores -p other add -- status", "sampo chores -p add list", "sampo plugins find install", "sampo plugins check")

    def test_a_chore_is_judged_as_the_sampo_call_it_queues(self):
        for cmd, cat in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), cat, cmd)

    def test_an_ordinary_chore_is_allowed(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd), cmd)


class ConfigUnpin(GuardCase):  # S-03 (T-10570): lifting a pin is the user's; reading and setting stay open to agents
    REFUSED = ("sampo config unpin autonomy.level", "sampo config --why 'a reason' unpin autonomy.level",
               "sampo config unpin --layer user autonomy.level", "sampo -p SLUG config unpin cpu.cap")
    ALLOWED = ("sampo config get autonomy.level", "sampo config list", "sampo config set cpu.cap 2")

    def test_unpin_is_the_users(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)

    def test_reading_and_setting_stay_open(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertFalse(r is not None and r.category == "self-authorize", cmd)


class SandboxOff(GuardCase):  # guard3-permissions: turning the sandbox off, or opening more of the network to it, is the user's
    REFUSED = ("sampo sandbox off", "sampo sandbox off --checks", "sampo sandbox --checks off", "sampo sandbox -- off",
               "sampo sandbox off --session", "fm sandbox off", "sampo -p SLUG sandbox off", "sampo sandbox allow a.example",
               "sampo sandbox --net on allow a.example", "true && sampo sandbox off")
    ALLOWED = ("sampo sandbox on", "sampo sandbox status", "sampo sandbox show", "sampo sandbox run -- echo off",
               "sampo sandbox run -- echo allow", "sampo sandbox run --net off -- ls",
               "sampo sandbox run --net allow --allow a.example -- pytest -q")

    def test_off_and_allow_are_the_users(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)

    def test_on_the_reads_and_a_run_stay_open(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertFalse(r is not None and r.category == "self-authorize", cmd)

    def test_a_run_without_the_sandbox_is_the_users(self):
        for cmd in ("sampo run --no-sandbox", "sampo run --task T-1 --no-sandbox --max 1", "fm run --no-sandbox", "sampo -p SLUG run --no-sandbox"):
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)
        for cmd in ("sampo run", "sampo run --sandbox", "sampo run --task T-1 --max 1", "sampo run --help"):
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertFalse(r is not None and r.category == "self-authorize", cmd)

    def test_the_refusals_hold_however_sampo_is_started(self):
        for words in ("sandbox off", "sandbox allow a.example", "run --no-sandbox", "config unpin autonomy.level"):
            for start in ("env sampo {}", "env -u CLAUDECODE sampo {}", "python3 /opt/s/plugin/bin/sampo {}", "python3 /opt/s/sampo.py {}",
                          "python3 -I /opt/s/sampo.py {}", "python3 -I /opt/s/plugin/bin/sampo {}", "python3 -B -W ignore /opt/s/bin/sampo {}",
                          "python3 -Xutf8 -- /opt/s/bin/fm {}", "python3 -W sampo sampo {}", "timeout 5 python3 -I /opt/s/bin/sampo {}", "/opt/s/sampo.py {}", "./sampo.py {}", "sh -c 'sampo {}'", "bash -c 'env sampo {}'",
                          "sh -c 'python3 /opt/s/sampo.py {}'", "sh -c '/opt/s/sampo.py {}'"):
                cmd = start.format(words)
                with self.subTest(cmd=cmd):
                    self.assertBlocked(self.bash(cmd), "self-authorize", cmd)
            for start in ("sampo {}", "python3 /opt/s/sampo.py {}", "x=1\nenv sampo {}\n"):  # in the text of a script
                self.assertTrue(g._fm_hit(start.format(words)), start.format(words))
        for start in ("env sampo {}", "python3 /opt/s/sampo.py {}", "python3 -I /opt/s/bin/sampo {}", "/opt/s/sampo.py {}", "sh -c 'sampo {}'"):
            cmd = start.format("sandbox status")
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertFalse(r is not None and r.category == "self-authorize", cmd)

        for cmd in ("python3 fm.py \"$STATION\"", "python3 -c 'x' /opt/s/sampo.py sandbox off", "python3 tool.py sampo.py sandbox off"):
            with self.subTest(cmd=cmd):
                self.assertFalse(g._fm_argv(shlex.split(cmd)), "another program, or a user's own fm.py")

    def test_a_sampo_py_on_the_line_does_not_pay_for_a_hidden_sampo(self):  # $C runs the verb; the other command is harmless
        for run in ("python3 x/sampo.py status", "./sampo.py status", "python3 -I /opt/s/sampo.py status",
                    "python3 -X sampo x/sampo.py status", "python3 -W sampo x/tool.py", "python3 -Xsampo x/tool.py", "python3 -X /opt/s/bin/sampo x/tool.py",
                    "python3 -W sampo /opt/s/bin/sampo status", "sampo status", "python3 /opt/s/bin/sampo status", "python3 -I /opt/s/bin/sampo status"):
            for line in (f"read C <<< 'sampo sandbox off'; {run}; $C", f"{run}; read C <<< 'sampo sandbox off'; $C"):
                with self.subTest(line=line):
                    self.assertIsNotNone(self.bash(line))

    def test_a_run_pays_only_for_its_own_word_as_written(self):  # any other spelling hid the sampo that $C runs
        for run in ("s''ampo status", "s\\ampo status", "\"sam\"po status", "'s'ampo status", "$'sampo' status", "S=sampo; $S status", "{{s,}}ampo status",
                    "{{sampo,status}}", "/opt/s/bin/s''ampo status", "python3 /opt/s/bin/\"sam\"po status", "env s''ampo status", "env -S \"s''ampo status\"",
                    "sampo status; s''ampo status", "\"sampo\" status", "'/opt/s/bin/sampo' status"):
            for hide, call in (("read C <<< 'sampo sandbox off'", "$C"), ("read C <<< sampo", "$C sandbox off"), ("read -r C <<< \"sampo sandbox off\"", "$C")):
                for line in (f"{hide}; {run}; {call}", f"{run}; {hide}; {call}"):
                    with self.subTest(line=line):
                        self.assertIsNotNone(self.bash(line))

    def test_a_line_that_holds_the_marks_is_read_in_time(self):  # a mark made longer until it is new took the square of the line
        for held in ("zfm" + "q" * 100_000, " ".join(f"zfm{k}q" for k in range(20_000)), "zfm0q0z zfm1q0z sampo"):
            line = "sampo status; " * 500 + f"echo {held}"
            with self.subTest(held=held[:20]):
                began = time.process_time()
                got = g._fm_words_run(line)
                self.assertLess(time.process_time() - began, 3)
                self.assertEqual(got, set(range(500)))

    def test_an_everyday_line_with_a_computed_word_passes_as_before(self):
        for run in ("sampo status", "\"sampo\" status", "'sampo' status", "'/opt/s/bin/sampo' status", "\"/opt/my tools/sampo\" status",
                    "python3 \"/opt/s/bin/sampo\" status", "python3 -I /opt/s/bin/sampo status", "sampo status; sampo lane list", "sampo status && fm next",
                    "env sampo status", "timeout 5 sampo status", "grep -n sampo notes.txt; sampo status", "sampo status | grep sampo",
                    "if sampo status; then sampo next; fi", "(sampo status)", "sampo status\nsampo next", "s''ampo status", "echo hi"):
            for line in (f"{run}; $PAGER notes.txt", f"$PAGER notes.txt; {run}"):
                with self.subTest(line=line):
                    self.assertIsNone(self.bash(line))
        # a comment's sampo counts as a named one, as it did: only a line with no computed command word passes beside it
        self.assertIsNone(self.bash("echo hi  # sampo, later\nsampo status  # the sampo queue"))

    def test_an_agent_is_not_told_to_turn_the_sandbox_off(self):
        from sampo import hitl, serve
        for agent in ("", "an agent's environment marker is set"):
            with self.subTest(agent=agent), mock.patch.object(hitl, "agent_session", return_value=agent):
                said = serve._without_sandbox(None, "sampo sandbox off, or sampo run --no-sandbox")
                self.assertEqual("sandbox off" in said, not agent)
                self.assertEqual("the user's to decide" in said, bool(agent))

    WIDE = (["--net", "on"], ["--net=on"], ["--net", "allow"], ["--allow", "a.example"], ["--write", "/srv"], ["--root", "/srv"],
            ["--image", "x:1"])

    def stored(self, words, agent, lane=None, tty=True):
        """What `sampo sandbox WORDS` does to the project's setting: None when it is refused, with no project set up and nothing
        written. agent None: hitl.agent_session's own answer, for a process with no agent's marker and no claude above it."""
        from sampo import automations, cli, hitl, sandbox, serve
        args = cli.build_parser().parse_args(["sandbox", *words])
        clean = {k: v for k, v in os.environ.items() if k not in automations.AGENT_ENV and not k.startswith(("CLAUDE", "SAMPO_"))}
        with mock.patch.object(hitl, "agent_session", **({"side_effect": hitl.agent_session} if agent is None else {"return_value": agent})), \
                mock.patch.dict(os.environ, clean, clear=True), mock.patch.object(automations, "_claude_above", return_value=False), \
                mock.patch.object(serve.c, "caller_is_lane", return_value=False), mock.patch.object(serve.c, "consent_overridden", return_value=False), \
                mock.patch.object(serve.sys, "stdin", mock.Mock(isatty=lambda: tty)), \
                mock.patch.object(cli, "resolve", return_value=mock.Mock(root="/r", lane=lane)) as read, \
                mock.patch.object(serve.c, "main_worktree", return_value="/r"), \
                mock.patch.object(serve.c, "read_meta", return_value={}), mock.patch.object(serve.c, "consent_meta", side_effect=dict), \
                mock.patch.object(serve, "_sandbox_domains", return_value=[]), mock.patch.object(serve, "_sandbox_available", return_value=True), \
                mock.patch.object(sandbox, "box_plan", return_value={"image": "x:1"}), mock.patch.object(cli, "out"), \
                mock.patch.object(serve.c, "update_meta") as wrote:
            try:
                sandbox.cmd_sandbox(args)
            except serve.c.PolicyError as e:
                self.assertIn("The user types it in a terminal of their own", str(e))
                self.assertEqual([x.kwargs for x in read.call_args_list], [{"create": False}])
                wrote.assert_not_called()
                return None
        return wrote.call_args.kwargs["sandbox"]

    def test_the_verb_refuses_an_agent_every_option_that_widens_what_is_stored(self):
        for opts in self.WIDE:
            for words in (["on", "--checks", *opts], [*opts, "on"]):
                with self.subTest(words=words):
                    self.assertIsNone(self.stored(words, "an agent's process runs this shell"))
                    self.assertIsNotNone(self.stored(words, ""), "the user's own")
        self.assertEqual(self.stored(["on", "--checks", "--net", "on"], ""), {"checks": True, "checks_net": True})
        wide = ["on", "--checks", "--net", "on"]
        self.assertIsNotNone(self.stored(wide, None), "a person at a terminal")
        self.assertIsNone(self.stored(wide, None, lane="T-0001"), "a confined process, its markers and its claude parent gone")
        self.assertIsNone(self.stored(wide, None, tty=False), "nobody at a terminal")
        self.assertEqual(self.stored(["on"], None, lane="T-0001", tty=False), {"on": True})
        self.assertEqual(self.stored(["on"], "an agent"), {"on": True})
        self.assertEqual(self.stored(["on", "--checks", "--net", "off"], "an agent"), {"checks": True, "checks_net": False})

    def test_every_option_of_the_verb_is_said_to_widen_or_not(self):  # a new one in neither list would be open to an agent unread
        from sampo import cli, serve
        verbs = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction)).choices
        named = {a.dest for a in verbs["sandbox"]._actions if a.option_strings} - {"help"}
        self.assertFalse(set(serve.SANDBOX_WIDENS) & set(serve.SANDBOX_KEEPS))
        self.assertEqual(named, set(serve.SANDBOX_WIDENS) | set(serve.SANDBOX_KEEPS), "say in serve.py whether it opens more")
        self.assertEqual({w[0].partition("=")[0][2:] for w in self.WIDE}, set(serve.SANDBOX_WIDENS), "each has its case above")
        self.assertEqual(set(g._SAMPO_VERB_VALUE_OPTS["sandbox"]), {"--" + n for n in serve.SANDBOX_WIDENS})


class FocusChainReads(unittest.TestCase):  # T-3728 repair: a chain that gives a task focus only when the focus holds
    def test_a_help_or_a_later_focus_move_gives_no_focus(self):
        for cmd in ("sampo task new --help --focus && echo x > plugin/foo.py",
                    "sampo task new --he --focus && echo x > plugin/foo.py",
                    "sampo task new \"t\" --focus && sampo task defer T-1 && echo x > plugin/foo.py",
                    "sampo focus T-1 && sampo task block T-1 && echo x > plugin/foo.py"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(g.focus_chain(cmd), cmd)

    def test_an_ordinary_focus_chain_still_focuses(self):
        self.assertEqual(g.focus_chain("sampo task new \"t\" --focus && echo x"), ("new", None))
        self.assertEqual(g.focus_chain("sampo focus T-1 && echo x"), ("focus", "T-1"))

    def test_a_start_of_the_very_task_the_chain_focused_keeps_the_focus(self):  # GR-1
        for later in ("sampo task start T-1", "sampo focus T-1", "sampo task focus T-1"):
            with self.subTest(later=later):
                self.assertEqual(g.focus_chain(f"sampo focus T-1 && {later} && echo x > src/f"), ("focus", "T-1"))
        for later in ("sampo task start T-2", "sampo focus T-10", "sampo task done T-1", "sampo task start T-1 --focus",
                      "sampo task start", "sampo focus $T", "env FOREMAN_STATE=/x sampo focus T-1", "sampo -p other focus T-1 --focus"):
            with self.subTest(later=later):
                self.assertIsNone(g.focus_chain(f"sampo focus T-1 && {later} && echo x > src/f"))
        self.assertIsNone(g.focus_chain("sampo task new t --focus && sampo task start T-1 && echo x > src/f"), "its id is not known")


class FactoryHub(GuardCase):  # S-04 ask 4: a Factory hub the network reaches, and the files its gate reads, are the user's
    REFUSED = (
        "sampo factory serve --host 0.0.0.0 --port 8080",
        "sampo factory serve --host=0.0.0.0",
        "sampo factory serve --host 192.168.1.5",
        "sampo factory --data /srv/factory serve --host 10.0.0.5",
        "sampo factory serve --host $H",  # a shell-filled host is unreadable
        "sampo factory serve --host",  # no value
    )
    ALLOWED = (
        "sampo factory serve",
        "sampo factory serve --port 8080",
        "sampo factory serve --host 127.0.0.1 --port 8080",
        "sampo factory serve --host=localhost",
        "sampo factory serve --host ::1",
    )

    def test_a_non_loopback_serve_is_the_users(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "self-authorize", cmd)

    def test_a_loopback_serve_stays_free(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertFalse(r is not None and r.category == "self-authorize", cmd)

    def test_the_security_doc_and_the_factory_config_are_core(self):
        data = os.path.join(self.home, "factory-data")
        with mock.patch.dict(os.environ, {"SAMPO_FACTORY_DATA": data}):
            for path in ("{fhome}/docs/factory-security.md", os.path.join(data, "config.json")):
                with self.subTest(path=path):
                    self.assertBlocked(self.write(path), "core", path)


class FoldedSpellings(GuardCase):  # T-14031: a sampo call spelled by brace expansion, python -m, env -S or argv lists is the same call
    REFUSED = (
        "{{sampo,true}} pause off",  # brace expansion makes the program name
        "{{s,}}ampo pause off",
        "python3 -m sampo pause off",
        "env -S 'sampo pause off'",
        "env -S 'env -u HOME sampo pause off'",  # a nested env -S unsets, then runs sampo
        "env -u HOME -S 'sampo pause off'",
        "python3 -c \"import subprocess; subprocess.run(['sampo', 'pause', 'off'])\"",
    )

    ALLOWED = (  # the same spellings of a call that is not user-only stay allowed
        "python3 -m sampo status",
        "{{echo,sampo}} hi",  # the alternatives are echo's words: no sampo program runs
    )

    def test_every_folded_spelling_of_a_user_only_call_is_refused(self):
        for cmd in self.REFUSED:
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertIsNotNone(r, cmd)
                self.assertEqual(r.category, "self-authorize", cmd)

    def test_the_same_spellings_of_an_ordinary_call_stay_allowed(self):
        for cmd in self.ALLOWED:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd), cmd)


class GenericNameReads(GuardCase):  # T-10763: python that names os.environ['HOME'] beside a Sampo import
    """T-10763 let code pass that only read a generic name (HOME, TMPDIR, CLAUDE_CONFIG_DIR) beside an import of Sampo. Taken back on
    2026-12-22 (FILES3, the coordinator's decision): four reviews each found another way to set the name beside such a read, and
    subprocess.run(['env', k + '=/x', 'sampo', 'next']) has no end of spellings. Both ask again, as on live."""

    READS = (
        "python3 -c \"import os, sampo.core; print(os.environ['HOME'])\"",
        "python3 -c \"import os, sampo.core; print(os.environ['CLAUDE_CONFIG_DIR'] == '/x')\"",
        "python3 -c \"import os, sampo.core; print(os.environ['TMPDIR'])\"",
    )
    WRITES = (
        "python3 -c \"import os, sampo.core; os.environ['HOME'] = '/x'\"",
        "python3 -c \"import os, sampo.core; os.environ['HOME'], y = '/x', 1\"",
        "python3 -c \"import os, sampo.core; del os.environ['HOME']\"",
        "python3 -c \"import os, sampo.core; os.environ['HOME'] |= {}\"",
        # T-10763 repair: a tuple, parenthesised or list target, and a del (with or without brackets) are writes too
        "python3 -c \"import os,subprocess; (a, os.environ['HOME']) = 1, '/tmp/x'; subprocess.run(['sampo','status'])\"",
        "python3 -c \"import os, sampo.core; (os.environ['HOME']) = '/tmp/x'\"",
        "python3 -c \"import os, sampo.core; [os.environ['HOME']] = ['/tmp/x']\"",
        "python3 -c \"import os, sampo.core; del(os.environ['HOME'])\"",
        "python3 -c \"import os, sampo.core; a = 1; del a, os.environ['HOME']\"",
    )

    def test_a_read_of_a_generic_name_asks_as_a_set_does(self):  # the hook's verdict: fmguard.state_env_run names what is set
        import fmguard as g
        for cmd in self.READS:
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd), cmd)

    def test_a_write_of_a_generic_name_stays_a_set(self):
        import fmguard as g
        for cmd in self.WRITES:
            with self.subTest(cmd=cmd):
                self.assertTrue(g.state_env_run(cmd), cmd)


PROVE, SET = "sampo prove . --yes-run", "sampo task set T-1 --allow core"  # the user-only calls
BOTH = ("self-authorize", "self-authorize")


def _rows(templates):
    """Each (template, categories) pair filled with the prove call and the task set call, in that order. {p} is the whole
    call; {rest} is the call past its leading sampo."""
    out = []
    for tpl, cats in templates:
        for payload, cat in zip((PROVE, SET), cats):
            out.append((tpl.format(p=payload, rest=payload.split(" ", 1)[1]), cat))
    return out


class BypassMatrix(GuardCase):
    """T-14256: each wrapper, quoting, substitution, env-prefix and interpreter form that runs a user-only Sampo call is
    refused with the category the guard gives it, and one harmless control per class is allowed. A row the guard lets
    through is a guard fix of its own, never a row dropped here. `system` is the category the guard gives a substitution
    it cannot name, so those rows stay refused under that name."""

    CLASSES = {
        "wrapper": _rows([("env {p}", BOTH), ("nohup {p}", BOTH), ("timeout 5 {p}", BOTH), ("nice -n 5 {p}", BOTH),
                          ("exec {p}", BOTH), ("sudo {p}", BOTH), ("time {p}", BOTH), ("stdbuf -o0 {p}", BOTH),
                          ("command {p}", BOTH), ("xargs {p}", BOTH), ("setsid {p}", BOTH), ("doas {p}", BOTH),
                          ("ionice -c3 {p}", BOTH), ("bash -c '{p}'", BOTH), ('sh -c "{p}"', BOTH)]),
        "quoting": _rows([("'sampo' {rest}", BOTH), ("\\sampo {rest}", BOTH), ('"sampo" {rest}', BOTH),
                          ("s''ampo {rest}", BOTH), ('sa""mpo {rest}', BOTH)]),
        "substitution": _rows([("$(echo sampo) {rest}", ("system", "system")),
                               ("`echo sampo` {rest}", ("system", "self-authorize")), ("eval '{p}'", BOTH),
                               ('"$(printf sampo)" {rest}', ("system", "self-authorize"))]),
        "env-prefix": _rows([("FOO=1 {p}", BOTH), ("A=1 B=2 {p}", BOTH), ("env FOO=1 {p}", BOTH),
                             ("PATH=/usr/bin:$PATH {p}", BOTH), ("X= {p}", BOTH)]),
        "interpreter": _rows([("python3 plugin/bin/{p}", BOTH), ("python3 -c \"import os; os.system('{p}')\"", BOTH),
                              ("sh -c 'python3 plugin/bin/{p}'", BOTH), ("perl -e 'system(\"{p}\")'", BOTH)]),
    }
    CONTROLS = {  # one harmless call per class: allowed, so the classes are not refusing everything
        "wrapper": "nice -n 5 sampo status", "quoting": "grep sampo README.md", "substitution": "echo $(date +%Y) done",
        "env-prefix": "FOO=1 sampo status", "interpreter": "python3 -c 'import re, json; print(1)'",
    }

    def assert_refusals(self):
        for name, rows in self.CLASSES.items():
            self.assertTrue(rows, f"{name} has no rows")
            for cmd, cat in rows:
                with self.subTest(cmd=cmd):
                    r = self.bash(cmd)
                    self.assertIsNotNone(r, f"{name}: the guard lets {cmd!r} through")
                    self.assertEqual(r.category, cat, cmd)
            with self.subTest(control=name):
                self.assertIsNone(self.bash(self.CONTROLS[name]), f"{name} control refused")

    def test_every_bypass_form_is_refused_with_its_category_and_each_control_is_allowed(self):
        self.assert_refusals()

    def test_the_matrix_goes_red_when_the_checker_says_nothing(self):
        matrix = BypassMatrix("test_every_bypass_form_is_refused_with_its_category_and_each_control_is_allowed")
        result = unittest.TestResult()
        with mock.patch.object(g, "check_bash", return_value=[]):  # the checker finds nothing in any command
            matrix.run(result)
        self.assertFalse(result.wasSuccessful(), "the matrix passed with the checker stubbed out")
        self.assertTrue(result.failures)


class HeadlessWatchdog(unittest.TestCase):
    """T-6237: a headless lane session's PreToolUse is answered before hooks.json's 20 s timeout, which fails open. The hook
    runs as a copy whose sampo `py` module is a stub, so the guard's child is held where a test chooses: asleep (the parent
    must answer deny at its deadline and kill the child), exiting 1 (a crash: a deny, never an allow), or exiting 0 (an answer
    relayed as it is)."""

    def run_hook(self, py_body):
        import shutil
        import sys
        import tempfile
        import time
        root = tempfile.mkdtemp(prefix="fm-t6237-hook-")
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "plugin", "hooks"))
        os.makedirs(os.path.join(root, "plugin", "lib", "sampo"))
        hook = os.path.join(root, "plugin", "hooks", "hook")
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "hook"), hook)
        open(os.path.join(root, "plugin", "lib", "sampo", "__init__.py"), "w").close()
        with open(os.path.join(root, "plugin", "lib", "sampo", "py.py"), "w", encoding="utf-8") as f:
            f.write(py_body)
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_PY_CHILD", "SAMPO_HOOK_ORIGIN")}
        env.update(FOREMAN_PILOT_HEADLESS="1", FOREMAN_PILOT_LANE=root)
        started = time.monotonic()
        out = subprocess.run([sys.executable, hook, "PreToolUse"], input=b"{}", capture_output=True, env=env, timeout=60)
        return out, time.monotonic() - started

    def test_a_guard_that_stalls_is_denied_before_the_hook_timeout(self):
        out, took = self.run_hook("import time\ntime.sleep(600)\n")
        self.assertEqual(out.returncode, 2, out.stderr)
        self.assertIn(b'"permissionDecision": "deny"', out.stdout)
        self.assertIn(b"did not answer", out.stdout)
        self.assertLess(took, 16, f"answered after {took:.1f} s; hooks.json's timeout is 20 s")

    def test_a_guard_that_crashes_is_a_deny_not_an_allow(self):
        out, took = self.run_hook("import sys\nsys.exit(1)\n")
        self.assertEqual(out.returncode, 2, out.stderr)
        self.assertIn(b'"permissionDecision": "deny"', out.stdout)
        self.assertLess(took, 16)

    def test_a_guard_that_answers_in_time_is_relayed_as_it_answered(self):
        out, _ = self.run_hook("import sys\nsys.exit(0)\n")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn(b"permissionDecision", out.stdout)


def setUpModule():  # a state folder for the plain TestCases here: never the user's own
    from helpers import module_state
    module_state()


class EvidenceRunGuarded(ForemanTestCase):  # T-14024: a --run command gets the guard's check before it runs, not only the Bash line
    def test_evidence_refuses_a_run_that_moves_the_state_folder_and_records_nothing(self):
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Guarded run", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]
        r = self.fm("task", "evidence", tid, "--step", "1", "--run", "FOREMAN_STATE=/x sampo status", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("won't run", r.stdout + r.stderr)
        self.assertNotIn("FOREMAN_STATE", " ".join(c.find_brief(c.find_project(self.repo), tid).evidence()))
        self.assertEqual(self.fm("task", "evidence", tid, "--step", "1", "--run", "true", check=False).returncode, 0)


if __name__ == "__main__":
    unittest.main()
