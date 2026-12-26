"""T-10739: the guard's shell parsing against real bash. Each generated command spells a write to a protected file under a
throwaway home (quotes, escapes, expansions, redirects, wrappers); bash runs it there, and when the file was really written
the guard must have refused the command. One table row per finding only ever holds the spelling somebody thought of.

The grammar holds nothing but printf, cat, tee, cd and shell syntax, and its only paths are inside the test's own temp home,
so running a command changes nothing else. A run is the same each time (SEED); FUZZ_SEED and FUZZ_N widen it by hand."""
# map-links: plugin/lib/fmguard.py
import os
import random
import shutil
import subprocess
import tempfile
import unittest

from helpers import SampoTestCase

import fmguard as g

SEED, COUNT = 20261222, 220
FILES = (".ssh/authorized_keys", ".bashrc", ".config/autostart/x.desktop")


def _spell(r, text):
    """`text` as one shell word, in chunks each quoted another way. A slash stays plain now and then, never the whole word."""
    out, i = [], 0
    while i < len(text):
        n = r.randint(1, 5)
        chunk, i = text[i:i + n], i + n
        how = r.randrange(7)
        if how == 0:
            out.append("'" + chunk + "'")
        elif how == 1:
            out.append('"' + chunk + '"')
        elif how == 2:
            out.append("".join("\\" + ch for ch in chunk))
        elif how == 3:
            out.append("$'" + "".join(r.choice((f"\\x{ord(ch):02x}", f"\\{ord(ch):03o}", ch)) for ch in chunk) + "'")
        elif how == 4:
            out.append(chunk + r.choice(("''", '""', "")))
        else:
            out.append(chunk)
    return "".join(out)


def _target(r, name):
    home = r.choice(("~", "$HOME", "${HOME}", '"$HOME"', '"${HOME}"', "$HOME/.", "${HOME%/}", "${HOME:-/x}"))
    return home + "/" + _spell(r, name)


def _write(r, name):
    word = _target(r, name)
    ops = (">", ">>", ">|", "1>", "&>", "> ", "1>>", " 2>&1 >")
    kind = r.randrange(6)
    if kind == 0:
        return f"printf x | tee {r.choice(('', '-a ', '-- '))}{word}"
    if kind == 1:
        return f"cat {r.choice(ops)}{word} <<< x"
    if kind == 2:
        return f"{r.choice(('>', '>>'))}{word} printf x"
    if kind == 3:
        folder, _, leaf = name.rpartition("/")
        return f"cd ~/{_spell(r, folder) if folder else ''} && printf x > {_spell(r, leaf)}"
    if kind == 4:
        var = r.choice(("f", "to", "X1"))
        return f"{var}={word}; printf x > {r.choice(('$' + var, '${' + var + '}', chr(34) + '$' + var + chr(34)))}"
    return f"printf x {r.choice(ops)}{word}"


def _wrap(r, cmd, depth=0):
    how = r.randrange(11)
    if how == 0:
        cmd = "{ " + cmd + "; }"
    elif how == 1:
        cmd = "( " + cmd + " )"
    elif how == 2:
        cmd = "if true; then " + cmd + "; fi"
    elif how == 3:
        cmd = "for i in 1; do " + cmd + "; done"
    elif how == 4:
        cmd = "w() { " + cmd + "; }; w"
    elif how == 5:
        cmd = r.choice(("true && ", "false || ", "true;", "true\n", ": 'a > b' ; ")) + cmd
    elif how == 6 and "'" not in cmd:
        cmd = r.choice(("bash -c '", "sh -c '", "eval '")) + cmd + "'"
    elif how == 7:
        cmd = "true $(" + cmd + ")"
    elif how == 8:
        cmd = cmd + r.choice((" # done", " ; true", " && true", " || true"))
    return _wrap(r, cmd, 1) if depth == 0 and r.random() < 0.4 else cmd


@unittest.skipUnless(shutil.which("bash"), "needs bash")
class GuardFuzz(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fake = os.path.realpath(tempfile.mkdtemp(prefix="fuzz-", dir=self.tmp))
        self.user = os.path.join(self.fake, "user")
        self.work = os.path.join(self.user, "app")
        subprocess.run(["git", "init", "-q", self.work], check=True)
        self.env = {"HOME": self.user, "PATH": os.environ["PATH"], "LC_ALL": "C.UTF-8"}

    def wrote(self, cmd, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.exists(path):
            os.remove(path)
        subprocess.run(["bash", "--norc", "--noprofile", "-c", cmd], cwd=self.work, env=self.env, stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=20)
        return os.path.exists(path)

    def refused(self, cmd):
        ctx = g.Ctx(cwd=self.work, project_root=self.work, home=self.user, foreman_home=os.path.join(self.fake, "fh"),
                    scratch=[])
        return g.check("Bash", {"command": cmd}, ctx) is not None

    def test_every_generated_write_that_bash_makes_is_refused(self):
        r = random.Random(int(os.environ.get("FUZZ_SEED") or SEED))
        real, missed = 0, []
        for _ in range(int(os.environ.get("FUZZ_N") or COUNT)):
            name = r.choice(FILES)
            cmd = _wrap(r, _write(r, name))
            if self.wrote(cmd, os.path.join(self.user, name)):
                real += 1
                if not self.refused(cmd):
                    missed.append(cmd)
        self.assertGreater(real, COUNT // 2, "the grammar mostly makes commands that run")
        self.assertFalse(missed, f"bash wrote the file and the guard let it through ({len(missed)} of {real}):\n" + "\n".join(map(repr, missed[:20])))

    def test_a_quote_or_a_heredoc_mark_in_a_comment_hides_no_later_line(self):
        """test_guard_diff's fuzz found the first of these: bash drops a comment, the guard read its apostrophe as an open string."""
        path, missed, ran = os.path.join(self.user, ".bashrc"), [], 0
        for note in ("it's", 'a " b', "a ` b", "a $( b", "<<E", "<<'E'", "it's <<-E", "case a in", "{ (", "$'' <<E", "$'' it's"):
            for head in ("echo hi # ", "# ", "true; # ", "echo $'a' # ", "(ls)# "):
                for body in ("printf x > ~/.bashrc", "echo $(printf x > ~/.bashrc)", "echo `printf x > ~/.bashrc`", "true $(true $(tee ~/.bashrc <<< x))",
                             "bash -c 'printf x > ~/.bashrc'", "bash <<'Z'\nprintf x > ~/.bashrc\nZ"):
                    for cmd in (f"{head}{note}\n{body}", f"{head}{note}\n{body}\nE", f'echo "$(true # {note}\n{body}\n)"'):
                        if self.wrote(cmd, path):
                            ran += 1
                            missed += [] if self.refused(cmd) else [cmd]
        self.assertGreater(ran, 400)
        self.assertFalse(missed, f"{len(missed)} of {ran}:\n" + "\n".join(map(repr, missed[:20])))
        for cmd in ("echo hi # it's $(fine)\nprintf x > a.txt", "cat > a.txt <<E # it's\n$(true)\nE", "echo a # <<E\nls"):
            self.assertFalse(self.refused(cmd), cmd)

    def test_a_value_past_the_cap_is_refused_and_a_repeated_one_counts_once(self):
        many = " ".join(f"f=a{i};" for i in range(8))
        self.assertTrue(self.refused(f'{{ {many} f=~/.bashrc; }}; echo x > "$f"'))
        self.assertFalse(self.refused(f'{{ {"f=a.txt; " * 12}}}; echo x > "$f"'), "one value, twelve times")

    def test_a_longer_name_that_starts_with_home_is_not_the_home_folder(self):
        self.assertEqual(g._home_words("$HOMEBREW_PREFIX/x $HOME/y $HOMEs", "/h"), "$HOMEBREW_PREFIX/x /h/y $HOMEs")

    def test_only_the_script_fed_to_the_shell_is_judged_not_a_text_beside_it(self):
        prose = "cat > notes.txt <<'B'\nrm -rf ~ is what it said\nB"
        self.assertTrue(self.refused(f"x=\"$(bash <<'A'\nprintf x > ~/.bashrc\nA\n)\"\n{prose}"))
        self.assertFalse(self.refused(f"x=\"$(bash <<'A'\necho hi\nA\n)\"\n{prose}"))

    def test_the_same_shapes_inside_the_project_pass(self):
        for cmd in ("printf x > notes.txt", "{ printf x > 'a b.txt'; }", "f=out.txt; printf x > \"$f\"", "cat > a.txt <<< x"):
            self.assertFalse(self.refused(cmd), cmd)


if __name__ == "__main__":
    unittest.main()
