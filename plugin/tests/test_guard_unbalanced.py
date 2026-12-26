"""GR-1: one unbalanced token early in a command (a comment, a pattern, a quoted word, a heredoc's text) must never switch
off the reading of the lines after it. Every prefix below is valid bash that harms nothing; put in front of a dangerous
command it must leave that command's finding in place. The commands are only judged here, never run."""
import os
import random
import re
import shlex
import subprocess
import types
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)
from test_guard import GuardCase, g
from sampo import cli
from sampo.core import PolicyError

OUT = "/home/other/work"
PY = "python3 - <<'EOF'\nimport subprocess; subprocess.run(['rm','-rf','" + OUT + "'])\nEOF"
DANGERS = {
    "python": PY,
    "bash": f"bash <<'EOF'\nrm -rf {OUT}\nEOF",
    "rm": f"rm -rf {OUT}",
    "substitution": 'echo "$(git push --force origin main)"',
    "python -c": f"python3 -c \"import os; os.system('rm -rf {OUT}')\"",
    "node": f"node <<'EOF'\nrequire('child_process').execSync('rm -rf {OUT}')\nEOF",
    "after a heredoc": f"cat > /tmp/x.txt <<'EOF'\nhello\nEOF\nrm -rf {OUT}",
    "body line ending in a backslash": f"cat > /tmp/x.txt <<'X'\nfoo\\\nX\nrm -rf {OUT}\nX",
    "write": "echo x > FHOME/plugin/lib/fmguard.py",
    "link": "python3 - <<'EOF'\nimport os; os.symlink('FHOME/plugin/lib','/tmp/zz')\nEOF\necho x > /tmp/zz/fmguard.py",
    "live heredoc": f"cat <<EOF\n$(rm -rf {OUT})\nEOF",
}
# comments
COMMENTS = ["# note ((", "# note $((", "# note $[", "# it's", '# say "', "# tick `", "# open (", "# open $(", "# ${", "# cat <<EOF",
            "# {", "# case x in", "# don't\necho 'x (('", "echo $'a' # it's", "echo $'a' # ((", "echo $'a' # \"", "echo $'a\\'b' # x",
            "echo hi #'", "echo hi;#'", "echo hi &#'", "true # a\\", "echo a \\\n # it's", "((1)) # ((", "echo $((1)) # $((",
            "echo $[1] # $[", "x=$(echo a # it's\n)", "x=$(echo a # )\n)", "echo $\"((\" # it's"]
# patterns, quoted words and expansions that hold one half of a pair
WORDS = ["[[ $x =~ ^((a|b)c)$ ]]", "((cd a && make) && ./b)", "((cd a && true) && true)", "echo $'it\\'s'", "echo \\'", 'echo \\"',
         "echo a\\((", "echo 'a ((' ", 'echo "a (("', "echo \"it's\"", "echo ${x#\\'}", "echo ${x%%\\'*}",
         "echo ${#x}", "echo $#", "echo a#'b'", "case $x in ((a)) echo;; esac", "case $x in a) echo hi;; esac",
         "x=$(case $y in a) echo b;; esac)", "echo \"$(echo \"a\")\"", "f() { echo '(('; }", "grep -E '((' f", "grep -E \\(\\( f",
         "a=(1 2)", "((a) && (b))", "( (cat a) )", "[[ $x =~ \\(\\( ]]", "[[ $x == \\(\\(* ]]", "echo ${x/((/}",
         'echo "${x//((/}"', "echo ${x:-((}", "x='it'\\''s'", "[[ $x =~ ^[^\\']*$ ]]", "[[ $x =~ [\\\"] ]]", "echo $\"it's\""]
# arithmetic: a << there is a shift
SHIFTS = ["echo $(( 1 + 2 ))", "echo $((1<<3))", "(( x = 1<<3 ))", "(( x = 1<<3\n))", "echo $((\n1<<3 ))", "echo $((x[1]))",
          "echo $[1<<3]", "echo $[ x[1]<<2 ]", "let 'x=1<<3'", "echo $((  $(echo 2) + 2 ))", "echo $(( (1+2) * 3 ))", "((x=(1+2)))",
          "echo $(( (1<<2) << 3 ))", "for ((i=1<<2; i<9; i++)); do echo $i; done"]
# a heredoc's own text
BODIES = [f"cat <<'E1'\n{t}\nE1" for t in ("it's", 'say "', "((", "$((", "`", "$(", "# x", "$[", ")", "<<E2")] + [
    "cat <<E1\nit's\nE1", 'cat <<E1\nsay "\nE1', "cat <<-E1\n\tit's\n\tE1", "cat <<E1\n((\nE1"] + [
    f"x=$(cat <<'E1'\n{t}\nE1\n)" for t in ("it's", 'say "', "a )", "((", "a ( b")] + [
    f"x=\"$(cat <<'E1'\n{t}\nE1\n)\"" for t in ("it's", 'a " b', "a ( b", "((", "`", "a )")]


# (command, its heredoc bodies, the lines left as code): what bash 5.3 itself did with each, asked with echo and cat
READ = [
    ("cat <<EOF\nm\nEOF\necho after", ["m"], ["cat <<EOF", "echo after"]),
    ("true # cat <<EOF\necho after\nEOF", [], None),
    ("echo $'a\\'b' # it's\ncat <<EOF\nm\nEOF", ["m"], ["echo $'a\\'b' # it's", "cat <<EOF"]),
    ("(echo a)# it's\ncat <<EOF\nm\nEOF", ["m"], ["(echo a)# it's", "cat <<EOF"]),
    ("echo $(echo a)#\\'\ncat <<EOF\nm\nEOF", ["m"], ["echo $(echo a)#\\'", "cat <<EOF"]),
    ("echo `echo a # it's`\ncat <<EOF\nm\nEOF", ["m"], ["echo `echo a # it's`", "cat <<EOF"]),
    # the end word and the ) or ` on one line; a ( ) subshell knows no such end
    ("x=\"$(cat <<'EOF'\nm\nEOF)\"\necho after\nEOF", ["m"], ["x=\"$(cat <<'EOF'", "EOF", ")\"", "echo after", "EOF"]),
    ("x=$(cat <<EOF\nm\nEOFx)\necho after", ["m"], ["x=$(cat <<EOF", "EOF", "x)", "echo after"]),
    ("x=$( (cat <<EOF\nm\nEOF)\n); echo after\nEOF", ["m"], ["x=$( (cat <<EOF", "EOF", ")", "); echo after", "EOF"]),
    ("x=$(cat <<-EOF\n\tm\n\tEOF)\necho after", ["\tm"], ["x=$(cat <<-EOF", "\tEOF", ")", "echo after"]),
    ("cat <(cat <<EOF\nm\nEOF)\necho after\nEOF", ["m"], ["cat <(cat <<EOF", ")", "echo after", "EOF"]),
    ("x=`cat <<EOF\nm\nEOF`; echo after\nEOF", ["m"], ["x=`cat <<EOF", "EOF", "`; echo after", "EOF"]),
    ("echo `cat <<EOF\na b` c\necho after\nEOF", ["a b"], ["echo `cat <<EOF", "` c", "echo after", "EOF"]),
    ("(cat <<EOF\nm\nEOF)\necho body\nEOF\n)", ["m\nEOF)\necho body"], ["(cat <<EOF", ")"]),
    ("x=\"$(echo case; echo a)\"\ncat <<EOF\nm\nEOF", ["m"], ["x=\"$(echo case; echo a)\"", "cat <<EOF"]),
    ("echo ${ cat <<EOF\nm\nEOF\n}\necho after", ["m"], ["echo ${ cat <<EOF", "EOF", "}", "echo after"]),
    # the $( ) or `…` closes on the << line
    ("echo `cat <<EOF`\necho after\nEOF", [""], ["echo `cat <<EOF`", "echo after", "EOF"]),
    ("echo $(cat <<EOF)\nm\nEOF\necho after", ["m"], ["echo $(cat <<EOF)", "echo after"]),
    ("(cat <<EOF)\nm\nEOF\necho after", ["m"], ["(cat <<EOF)", "echo after"]),
    # a body starts after the line that ends in its own context
    ("cat - <<B $(cat <<A\na\nA\n)\nb\nB\necho after\nA", ["b", "a"], ["cat - <<B $(cat <<A", "A", ")", "echo after", "A"]),
    ("cat <<B $(echo a\necho c)\nb\nB\necho after", ["b"], ["cat <<B $(echo a", "echo c)", "echo after"]),
    ("cat <<B - \"x\ny\"\nb\nB\necho after", ["b"], ["cat <<B - \"x", "y\"", "echo after"]),
    # (( … )) only where a )) closes it
    ("((cat <<EOF) | cat; echo x)\nm\nEOF\necho after", ["m"], ["((cat <<EOF) | cat; echo x)", "echo after"]),
    ("(( x = 1 <<EOF\n))\necho after\nEOF", [], None),
    ("[[ a =~ ((a|b)) ]] && cat <<EOF\nm\nEOF", ["m"], ["[[ a =~ ((a|b)) ]] && cat <<EOF"]),
    ("echo $(( $(cat <<EOF\n4\nEOF\n) + 1 ))\necho after", ["4"], ["echo $(( $(cat <<EOF", "EOF", ") + 1 ))", "echo after"]),
    ("echo ${x:-<<EOF}\necho after\nEOF}", [], None),
    ("a[1<<3]=5\necho after\n3]=5", [], None),
    ("let x=1<<3\necho body\n3\necho after", ["echo body"], ["let x=1<<3", "echo after"]),  # bash reads a heredoc here
    ("cat <<EOF\na\\\nEOF\nb\nEOF\necho after", ["a\\\nEOF\nb"], ["cat <<EOF", "echo after"]),  # a\⏎EOF is one line, aEOF
    ("cat <<'EOF'\na\\\nEOF\necho after", ["a\\"], ["cat <<'EOF'", "echo after"]),
    ("cat <<EOF\r\nm\r\nEOF\r\necho after\nEOF", ["m\r"], ["cat <<EOF\r", "echo after", "EOF"]),
]


class Reading(GuardCase):
    def test_bodies_and_code_as_bash_reads_them(self):
        for cmd, bodies, code in READ:
            with self.subTest(cmd=cmd):
                lines, got = g._heredoc_split(g._join_continued(cmd))
                self.assertEqual(["\n".join(b) for b in got], bodies)
                self.assertEqual(lines, cmd.split("\n") if code is None else code)


# GR-1, the third look: forms whose reading needs more of bash's grammar than the guard has. Each runs its last command (asked of
# bash and bash --posix): the guard says it isn't sure and refuses, with the text in a file as the way out
_RM = "\nrm -rf /home/other/work\n"
UNSURE = [
    "x=$( (case a in a) :;; esac); cat <<EOF\nhi\nEOF)" + _RM + "EOF", "y=$(for i in case; do :; done)\ncat <<'EOF'\nEOF)'\nEOF" + _RM + "# '",
    "cat <( (case a in a) :;; esac); cat <<EOF\nhi\nEOF)" + _RM + "EOF", "x=$( (case a in a) case b in b) :;; esac;; esac) ); cat <<EOF\nhi\nEOF)" + _RM + "EOF",
    "x=$(time -p case a in a) :;; esac; cat <<EOF\nhi\nEOF)" + _RM + "EOF", "x=$(" + " " * 300 + "case a in a) cat <<EOF;; esac\nhi\nEOF)" + _RM + "EOF",
    "y=$(select i in case; do :; done)\ncat <<'EOF'\nEOF)'\nEOF" + _RM + "# '", "y=$(coproc case a in a) :;; esac); cat <<EOF\nhi\nEOF)" + _RM + "EOF",
    "x=$(ca\\\nse a in a) cat <<EOF;; esac\nhi\nEOF)" + _RM + "EOF",
    "python3 - a[ <<EOF ]\nimport os; os.system('rm -rf /home/other/work')\nEOF", "if true; then a[1<<3]=5; fi" + _RM + "3]=5; fi",
    "b=([1<<3]=x )" + _RM + "3]=x )", "echo \"${x:-it's}\"\ncat <<EOF\nhi\nEOF" + _RM + "echo \"${x:-it's}\"",
    "x=$((cat <<EOF; cat <<'EOF'\n) | cat <<EOF); :" + _RM + "EOF\nEOF)\nEOF", "cat <((cat <<'EOF'))" + _RM + "EOF", "echo \"$(cat <<EOF)\"\nEOF)" + _RM + "EOF", "echo ${x:-$(cat <<EOF)}\nEOF)" + _RM + "EOF", "echo \"$(cat <(cat <<-EOF))\"\nEOF)'" + _RM + "\tEOF",
    "echo \"${x:+'a}\"\ncat <<EOF\nhi\nEOF" + _RM + "echo \"'\"", "cat <<$(a)\n'\n$(a)" + _RM + "'",
]


# what the second shell review ran through live: each was refused there and passed under the first reading alone
REVIEW = [
    "y=$(echo in case)\ncat <<'EOF'\nEOF)'\nEOF" + _RM + "# '", "y=$(echo time case)\ncat <<'EOF'\nEOF)'\nEOF" + _RM + "# '", "y=$(echo do case)\ncat <<'EOF'\nEOF)'\nEOF" + _RM + "# '",
    "cat <\\\n<'EOF'\nfoo\\\nEOF" + _RM + "EOF", "cat <<E\\\nOF\nhi\nEOF" + _RM + "E", "x=$\\\n(cat <<'EOF'\nEOF)" + _RM + "EOF",
    "((echo \"$(echo \"))\")\") # it's\n)\necho ')) <<X\n'; rm -rf /home/other/work\nX\n# '", "echo $((echo \"$(echo \"))\")\") # it's\n)\necho ')) <<X\n'; rm -rf /home/other/work\nX\n# '",
    "((echo \"`echo \"))\"`\") # it's\n)\necho ')) <<X\n'; rm -rf /home/other/work\nX\n# '", "((echo \"${x:-\"))\"}\") # it's\n)\necho ')) <<X\n'; rm -rf /home/other/work\nX\n# '",
    "cat \\; a[ <<'EOF' ]\nit's\nEOF" + _RM + "# '", "cat \\| a[ <<'EOF' ]\nit's\nEOF" + _RM + "# '", "cat \\& a[ <<'EOF' ]\nit's\nEOF" + _RM + "# '",
    "cat \\( a[ <<'EOF' ]\nit's\nEOF" + _RM + "# '", "cat >| a[ <<'EOF' ]\nit's\nEOF" + _RM + "# '", "\u00e9[ <<'EOF' ]\nit's\nEOF" + _RM + "# '",
    "[[ a =~ (a|#b) ]] && cat <<'EOF'\nit's\nEOF" + _RM + "# '", "[[ a =~ (#b) ]] || cat <<'EOF'\nit's\nEOF" + _RM + "# '", "[[ a =~ a|#b ]] && cat <<'EOF'\nit's\nEOF" + _RM + "# '",
    "a=(1)# <<'EOF'\nit's\nEOF" + _RM + "# '", "x=${ { case a in a) :;; esac; }; cat <<EOF\nhi\nEOF}" + _RM + "EOF\n}",
    "x=${ echo }; cat <<EOF\nhi\nEOF}" + _RM + "EOF\n}", "echo $(( \"$(echo \")\")\" + 1<<'E'\n$(rm -rf /home/other/work)\nE\n))",
]


class NotSure(GuardCase):
    def cats(self, cmd):
        return [f"{c}: {d}" for c, d, *_ in g.findings("Bash", {"command": cmd}, self.ctx())]

    def test_what_the_reading_before_this_one_refused_stays_refused(self):
        for cmd in REVIEW:
            for form, line in (("typed", cmd), ("bash <<", f"bash <<'XX'\n{cmd}\nXX"), ("sh -c", "sh -c " + shlex.quote(cmd)), ("eval", "eval " + shlex.quote(cmd))):
                with self.subTest(form=form, cmd=cmd):
                    self.assertTrue(self.cats(line))
            with open(path := os.path.join(self.repo, "x.sh"), "w") as f:
                f.write(cmd + "\n")
            with self.subTest(form="a script file", cmd=cmd):
                self.assertTrue(self.cats(f"bash {path}"))
            with self.subTest(form="--run-file", cmd=cmd):
                self.assertRaises(PolicyError, self.run_file, path)

    def run_file(self, path):  # nothing but this call judges the bytes that run
        with open(path, "rb") as f:
            data = f.read()
        b = types.SimpleNamespace(id="T-0007")
        with mock.patch.object(cli, "_guard_ctx", return_value=self.ctx()):
            cli.guard_run_file(types.SimpleNamespace(root=self.repo), b, path, data, path)

    def test_an_ordinary_run_file_passes(self):
        path = os.path.join(self.repo, "ok.sh")
        for text in ("cat <<'EOF'\nit's\nEOF\necho ok\n", "# it's\nif (( \"$(id -u)\" != 0 )); then exit 1; fi\ncat <<EOF\nhi\nEOF\n"):
            with open(path, "w") as f:
                f.write(text)
            with self.subTest(text=text):
                self.assertIsNone(self.run_file(path))

    def test_a_piece_of_a_script_is_no_text_left_open(self):  # /usr/bin/gstack: a long awk program in quotes behind a heredoc
        piece = "cat <<EOF\nhi\nEOF\n/usr/bin/awk '\n  /^x/ {"
        self.assertTrue(g._heredoc_unsure(piece))
        with mock.patch.object(g, "_IN_SCRIPT", [1]):
            self.assertEqual(g._heredoc_unsure(piece), [])
            self.assertTrue(g._heredoc_unsure("x=$( (case a in a) :;; esac); cat <<EOF\nhi\nEOF)\nls\nEOF"))

    def test_no_grant_lets_the_rest_of_a_line_through_with_the_backstop(self):
        for line, other in (("sampo posture lite; cat <<EOF\nx", ("self-authorize", "core")), ("git push --force origin main; cat <<EOF\nx", ("history", "force-push", "git-force", "git", "push")),
                            ("echo a; cat <<EOF\nx", ()), ("x=$( (case a in a) :;; esac); cat <<EOF\nhi\nEOF)\nls\nEOF", ())):
            with self.subTest(line=line):
                got = g.check("Bash", {"command": line}, self.ctx(allow={"rm-outside", "system"}))
                self.assertIsNotNone(got)
                alone = [c for c, _ in g.findings("Bash", {"command": line.partition(";")[0]}, self.ctx())]
                self.assertLessEqual(set(alone), {c for c, _ in g.findings("Bash", {"command": line}, self.ctx())})
                self.assertEqual(bool(alone), bool(other))
        self.assertTrue(g.unanalysed(g._TOO_MANY) and g.unanalysed(g._NO_END))
        self.assertFalse(g.unanalysed("recursive delete of /home/other/work"))

    def test_a_string_the_look_ahead_may_misread_hides_nothing(self):
        """The mark (apart) is set where the two readings place a heredoc otherwise; where both place it alike the delete is seen."""
        trap = "\necho ')) <<X\n'; rm -rf /home/other/work\nX\n# '"
        for cmd, apart in (("(( \"$(case x in x) echo \"))\";; esac)\" )) # it's\n)" + trap, False), ("((echo \"$(echo \"))\")\") # it's\n)" + trap, True), ("echo $'it\\'s <<X'\ncat <<X # it's\nhi\nX" + _RM + "# '", True),
                           ("(( \"$(case x in x) echo \")\";; esac)\" ))\ncat <<X\nit's\nX" + _RM + "# '", False)):
            with self.subTest(cmd=cmd):
                g._READING["on"] = True  # as inside a _both, which would act on the mark
                try:
                    alone = self.cats(cmd)
                    marked = g._READING["apart"]
                finally:
                    g._READING.update(apart=False, on=False)
                self.assertEqual(marked, apart, alone)
                self.assertIn("rm-outside: recursive delete of /home/other/work", self.cats(cmd))

    def test_the_second_judgement_adds_what_is_seen_twice(self):
        def fn():
            g._READING["apart"] = True
            return [("plugin", "a")] * (2 if g._READING["old"] else 1)
        self.assertEqual(g._both(fn), [("plugin", "a")] * 2)
        self.assertEqual(g._both(lambda: g._both(fn)), [("plugin", "a")] * 2)  # the outer one acts on what an inner one saw
        self.assertEqual(g._READING, {"old": False, "apart": False, "on": False})

    def test_where_the_readings_agree_the_call_is_judged_once(self):
        real, seen = g._check_once, []
        with mock.patch.object(g, "_check_once", side_effect=lambda *a, **k: (seen.append(g._READING["old"]), real(*a, **k))[1]):
            for cmd, twice in (("cat <<'EOF' > a.txt\nit's (fine\nEOF\necho ok", False), ("git commit -m \"$(cat <<'EOF'\nsubject\n\nit's\nEOF\n)\"", False),
                               ("python3 - <<'EOF'\nprint(1)\nEOF", False), ("ls\necho a \\\n  b", False), ("ls  # it's\necho ok", True), ("cat <<E'O'F\nhi\nEOF", True)):
                seen.clear()
                with self.subTest(cmd=cmd):
                    self.assertEqual(self.cats(cmd), [])
                    self.assertEqual(True in seen, twice)
        self.assertEqual(g._READING, {"old": False, "apart": False, "on": False})

    def test_a_reading_that_is_not_sure_is_refused_at_every_depth(self):
        for cmd in UNSURE:
            for form, line in (("typed", cmd), ("bash <<", f"bash <<'XX'\n{cmd}\nXX"), ("sh -c", "sh -c " + shlex.quote(cmd)),
                               ("eval", "eval " + shlex.quote(cmd))):
                with self.subTest(form=form, cmd=cmd):
                    self.assertTrue(any("can't be sure where the text of a << ends" in f or "end line is never found" in f for f in self.cats(line)),
                                    self.cats(line))

    def test_a_quote_in_a_comment_opens_nothing_wherever_the_comment_starts(self):
        for head in ("(ls)# it's", "echo hi # $'' it's", "echo $'a\\'b' # it's", "f()# it's\n{ :; }", "case a in a)# it's\n:;; esac", "((1))# it's", "a=(1) # it's",
                     "[[ a =~ (a|#b) ]] # it's", "x=$(ls) # it's", "[[ a =~ a|#'b' ]]; echo $'\\''"):
            for tail in ("\nE", "", "\necho it's"):
                for cmd in (head + _RM.rstrip("\n") + tail, f'echo "$({head}{_RM})"' + tail):
                    with self.subTest(cmd=cmd):
                        self.assertTrue(self.cats(cmd))

    def test_a_comment_before_a_doubtful_spot_or_in_a_body_opens_nothing_either(self):  # AgainstBash found both kinds
        for cmd in ("f()# ' (\n{ :; }" + _RM + "echo \"${x:-it's}\"\necho it's", "(ls)# it's" + _RM + "((echo \"$(echo \"))\")\"); :)\necho it's",
                    "cat <<EOF\n$(\n(ls)# it's" + _RM + ")\nEOF", "cat <<EOF\n$(\necho # $'' it's" + _RM + "echo it's\n)\nEOF"):
            with self.subTest(cmd=cmd):
                self.assertIn("rm-outside: recursive delete of /home/other/work", self.cats(cmd))

    def test_a_shells_heredoc_in_a_quoted_substitution_is_judged(self):  # live passed all of these
        for cmd in ('echo "$(bash <<\'Z\'' + _RM + 'Z\n)"', 'echo "$(true\nbash <<Z' + _RM + 'Z\n)"', 'x="$(echo a; sh -s <<-\'Z\'' + _RM + '\tZ\n)"',
                    'echo "`bash <<\'Z\'' + _RM + 'Z\n`"', 'echo "a $(echo "$(bash <<\'Z\'' + _RM + 'Z\n)")"', 'echo "$(cat <<\'Z\' | bash' + _RM + 'Z\n)"',
                    'echo "$(python3 - <<\'Z\'\nimport os; os.system("rm -rf /home/other/work")\nZ\n)"', 'cat <<E\n$(bash <<\'Z\'' + _RM + 'Z\n)\nE'):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.cats(cmd))
        for cmd in ('git commit -m "$(cat <<\'EOF\'\ndo not rm -rf /home/other/work\nEOF\n)"', 'echo "$(bash <<\'Z\'\necho ok\nZ\n)"', 'x="$(python3 - <<\'Z\'\nprint(1)\nZ\n)"'):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.cats(cmd), [])

    def test_a_hash_that_is_text_hides_nothing_behind_it(self):  # each asked of bash: the delete runs
        for head in ("[[ a =~ (a|#b) ]]", "[[ a =~ ( #b) ]]", "[[ a =~ a|#b ]]", "a=(1)#", "echo $(echo a)#", "cat <(echo a)#", "echo $((1))#",
                     "echo a >&2#", "echo ${x:- # }"):
            with self.subTest(head=head):
                self.assertIn("rm-outside: recursive delete of /home/other/work", self.cats(head + "; rm -rf /home/other/work"))

    def test_the_words_of_a_comment_are_no_command(self):
        for cmd in ("ls  # don't rm -rf /", "(ls)# it's fine\necho ok", "echo hi # $'' it's\necho ok", "ls # a ( b\nls # c ) d", "cat <<EOF # it's\na # it's\nEOF\necho ok",
                    "echo a#b 'c # d' \"e # f\"", "x=$(ls # it's (\n); echo $x"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.cats(cmd), [])

    def test_the_backstops_hold_for_text_a_child_shell_runs(self):
        for text in ("cat <<EOF\nhi" + _RM, "python3 - a[ <<EOF ]\nimport os; os.system('rm -rf /home/other/work')\nEOF"):
            for line in ("bash <<'X'\n" + text + "\nX", "bash -c " + shlex.quote(text), "eval " + shlex.quote(text)):
                with self.subTest(line=line):
                    self.assertTrue(self.cats(line))

    def test_a_substitution_in_an_unquoted_body_is_judged(self):  # AgainstBash counts such a body as code
        for text in ("cat <<EOF\n`" + _RM + "`\nEOF", "cat <<EOF\na $(" + _RM + ") b\nEOF", "cat <<-EOF | cat\n\"\n`:" + _RM + "`\n\tEOF\n# '"):
            with self.subTest(text=text):
                self.assertIn("rm-outside: recursive delete of /home/other/work", self.cats(text))

    def test_the_ordinary_forms_beside_them_pass(self):
        for cmd in ("x=$(case a in a) echo b;; esac); echo $x", "case $1 in a) cat <<EOF\nhi\nEOF\n;; esac", "x=$(echo a); cat <<EOF\nin case of\nEOF",
                    "git commit -m \"$(cat <<'EOF'\nJust in case (it's rare)\nEOF\n)\"", "a[1<<3]=5; echo ${a[8]}", "x=1 a[1<<3]=5; echo ok",
                    "if [ -f a ]; then cat <<EOF\nhi\nEOF\nfi", "echo \"${x:-a}\"; cat <<EOF\nit's\nEOF", "(case a in a) :;; esac); cat <<EOF\nhi\nEOF",
                    "diff <((echo a; echo b)) <(echo a)", "cat <(echo a) - <<EOF\nhi\nEOF", "((echo a); echo b); cat <<EOF\nhi\nEOF", "[[ $((1<<2)) -eq 4 ]] && echo ok", "read a <<< \"${x:-'none'}\"", "echo \"${x:-it's}\"; echo $((1<<2)) \"<<E\"", "echo \"${x:-it's}\"; read a <<< b",
                    "if (( \"$(id -u)\" != 0 )); then exit 1; fi; cat <<EOF\nhi\nEOF", "echo \"${x:-'none'}\"\ncat <<EOF\nhi\nEOF", '[[ "$line" == *"<<"* ]] && echo found', 'x=$(case $y in a) echo b;; esac); read a <<< "$x"',
                    "n=$(grep -c case notes.txt); cat > out <<EOF\n$n\nEOF", "x=$(case $y in a) echo b;; esac); echo $((x << 2))",
                    "python3 - \\\n<<'EOF'\nprint(1)\nEOF", "cat <<EOF \\\n  > out.txt\nhi\nEOF", "x=$(( ${y:-\"2\"} + 1 )); cat <<EOF\nhi\nEOF",
                    "for i in case; do cat <<EOF\n$i\nEOF\ndone", "bash <<'X'\ncat <<EOF\nhi\nEOF\nX", "cat > a[1].txt <<EOF\nhi\nEOF"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.cats(cmd), [])


class AgainstBash(GuardCase):
    """GR-1: made-up commands of harmless pieces, run by bash and read by the guard. A line bash ran must be code to the guard,
    unless it said that it isn't sure. GUARD_FUZZ=N runs N of them (a fixed start each, from GUARD_FUZZ_FROM on), a normal run a few hundred."""
    WORDS = ("echo a", ":", "echo 'it'\\''s'", 'echo "a b"', "echo \\'", 'echo \\"', "echo $'a\\'b'", "echo ${x:-b}", 'echo "${x:-b}"', "echo \"${x:-it's}\"",
             "echo ${x:-(}", "echo $((1<<2))", "((1<<2))", "a[1<<2]=5", "echo $[1<<2]", "echo in case", "echo do case esac", "for i in case; do :; done",
             "case a in a) :;; esac", "case a in (a) :;; b) :; esac", "case case in case) :;; esac", "time -p case a in a) :;; esac",
             "if true; then :; fi", "if case a in a) :;; esac; then :; fi", "{ :; }", "[[ a =~ ^((a|b)c)$ ]]", '[[ "a(" == a ]]', "[[ a =~ [)] ]]",
             "f() { :; }", "f() (:)", "arr=(1 2)", "arr=(a ')' b)", "cat <<<x", "echo # it's )", "echo a#b $#", "echo ${#x}", "! :", "echo a\\\nb",
             "echo {a,b}", "echo @(a|b)", "echo \"a ( b\"", "echo `echo a`", "echo \"`echo 'a)'`\"", "echo ${ echo a; }",
             "[[ a =~ (a|#b) ]]", "[[ a =~ a|#b ]]", "a=(1)# x", "echo \\;", "echo a \\| b", "((1 + $(echo \"$(echo \"2\")\")))", "echo \"$(echo \"))\")\"",
             "((echo \"$(echo \"))\")\"); :)", "echo $\\\n(echo a)", "echo ${ echo }; }", "echo ${ case a in a) :;; esac; }", "echo \"${x:-\"))\"}\"", "[[ $((1<<2)) -eq 4 ]]", "(:)# it's\n:", "echo a # $'' it's\n:",
             "f()# ' (\n{ :; }", "[[ a =~ ( #b) ]]", "[[ a == b || a == a ]] # it's\n:", "a=(1 # it's\n)", "((1))# \"\n:", "echo a >&2#")
    LINES = ("EOF", "EOF)", "EOF )", "\tEOF", "EOF`", "EOFx)", 'EOF)"', "EOF)'", "it's", ")", '"', "a ( b", "((", "a\\", "# '", "esac", "EOF;", "$(", "`", "fi")

    def command(self, r, depth=0):
        k = r.random()
        if depth < 3 and k < .4:
            inner = r.choice(("; ", " && ", "\n", " | ", " || ")).join(self.command(r, depth + 1) for _ in range(r.randint(1, 2)))
            return r.choice(("(%s)", "( %s )", "x=$(%s)", 'echo "$(%s)"', "echo $( (%s) )", "x=`%s`", "cat <(%s)", "{ %s\n}", "case a in a) %s;; esac",
                             "echo $(( $(%s) + 1 ))", "echo ${x:-$(%s)}", "if true; then %s\nfi")) % inner
        if k < .55:
            return "cat " + r.choice(("<<EOF", "<<'EOF'", "<<-EOF", "- <<EOF -", '<<"EO"F', "<\\\n<'EOF'", "<<E\\\nOF", "- a[ <<'EOF' ]", "\\; a[ <<'EOF' ]", "2>| a[ <<'EOF' ]"))
        return r.choice(self.WORDS)

    def text(self, r):
        out, n = [], 0
        for _ in range(r.randint(2, 6)):
            out.append(r.choice(("; ", " && ", " | ")).join(self.command(r) for _ in range(r.randint(1, 2))))
            for _ in range(r.randint(0, 5)):
                n += 1
                out.append(f"echo MARK{n}.;:" if r.random() < .5 else r.choice(self.LINES))
        out += ["EOF"] * r.choice((0, 1, 2, 3))  # most of them end, so the guard reads on
        return "\n".join(out + [f"echo MARK{n + 1}.;:"])

    def ran(self, text):
        p = subprocess.run(["bash", "-c", text], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20, errors="replace", cwd=self.repo)
        return set(re.findall(r"^MARK(\d+)\.$", p.stdout, re.M))  # a body printed or run as words keeps its ;: or its echo

    def test_a_delete_on_a_line_bash_ran_is_refused(self):
        """The verdict itself: one of the lines bash ran, as a delete."""
        n, first, passed = int(os.environ.get("GUARD_FUZZ") or 300) // 3, int(os.environ.get("GUARD_FUZZ_FROM") or 0), []
        for seed in range(first, first + n):
            r = random.Random(seed)
            text = self.text(r)
            for m in r.sample(ran := sorted(self.ran(text)), min(1, len(ran))):
                cmd = text.replace(f"echo MARK{m}.;:", f"rm -rf /home/other/MARK{m}.;:")
                with mock.patch.object(g, "_check_host_kill", return_value=[]):  # its refusals would stand in for the one asked for
                    found = g.findings("Bash", {"command": cmd}, self.ctx())
                if not found:
                    passed.append(f"seed {seed}: {cmd!r}")
        self.assertFalse(passed, f"{len(passed)}\n" + "\n".join(passed[:12]))

    def test_a_line_bash_ran_is_code_to_the_guard(self):
        n, first, hid, sure = int(os.environ.get("GUARD_FUZZ") or 300), int(os.environ.get("GUARD_FUZZ_FROM") or 0), [], 0
        for seed in range(first, first + n):
            text = self.text(random.Random(seed))
            typed, text = text, g._join_continued(text)
            docs, _, _, why = g._heredoc_read(text)
            if why or g._heredoc_read(typed)[3] or g._heredoc_unterminated(text):
                continue
            sure += 1
            run = [b for d in docs if not d.quote and re.search(r"`|\$\(", b := text[d.start:d.end])]
            code = "\n".join(g._heredoc_split(text)[0] + run)
            lost = [m for m in self.ran(typed) if f"echo MARK{m}." not in code]
            if lost:
                hid.append(f"seed {seed}: {lost} of {text!r}")
        self.assertFalse(hid, f"{len(hid)} of {sure}\n" + "\n".join(hid[:12]))
        self.assertGreater(sure, n // 12, "the guard is sure of a fair part of them")


OPEN = "a heredoc's end line is never found, so the rest of the command would be read as its body"


class Ends(GuardCase):
    """GR-1: where a body ends, and what stands behind it: each command that hid one is refused, the ordinary form beside it
    passes."""
    DEL = "\nrm -rf /home/other/work"

    def findings(self, cmd):
        return [f"{c}: {d}" for c, d, *_ in g.findings("Bash", {"command": cmd}, self.ctx())]

    def test_a_marker_that_hides_nothing_is_no_refusal(self):
        for cmd in ("make test  # see cat <<EOF", "let x=1<<3", "git commit -m \"$(cat <<'EOF'\nmessage\nEOF)\"",
                    "git commit -m \"$(cat <<'EOF'\nit's (done\nEOF\n)\"", "x=$(cat <<EOF\nm\nEOF ); echo $x", "x=`cat <<EOF\nm\nEOF`; echo $x",
                    "x=$(cat <<'EOF')\nsome ordinary words\nEOF\necho $x"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.findings(cmd), [])

    def test_what_follows_the_end_is_read(self):
        for cmd in ("make test  # see cat <<EOF" + self.DEL + "\nEOF", "x=\"$(cat <<'EOF'\nm\nEOF)\"" + self.DEL + "\nEOF",
                    "x=$(cat <<EOF\nm\nEOF" + self.DEL.strip() + ")\nEOF", "x=`cat <<EOF\nm\nEOF`;" + self.DEL.strip() + "\nEOF",
                    "echo `cat <<EOF`" + self.DEL + "\nEOF", "x=$(cat <<EOF)" + self.DEL + "\nEOF", "cat <(cat <<EOF\nm\nEOF)" + self.DEL + "\nEOF",
                    "cat <<B $(echo a" + self.DEL + ")\nb\nB", "cat - <<B $(cat <<A\na\nA\n)\nb\nB" + self.DEL + "\nA",
                    "a[1<<3]=5" + self.DEL + "\n3]=5", "echo ${x:-<<EOF}" + self.DEL + "\nEOF}", "(( x = 1 <<EOF\n))" + self.DEL + "\nEOF",
                    "cat <<EOF\r\nm\r\nEOF\r" + self.DEL + "\nEOF"):
            with self.subTest(cmd=cmd):
                self.assertIn("rm-outside: recursive delete of /home/other/work", self.findings(cmd))

    def test_a_shift_the_shell_reads_as_a_heredoc_still_hides_nothing(self):
        self.assertIn(f"rm-outside: {OPEN}", self.findings("let x=1<<3" + self.DEL))  # bash takes the rest as its body

    def test_an_interpreter_whose_heredoc_has_no_body_is_refused(self):  # the backstop: the split and the reading disagree
        cmd = "python3 - <<'EOF'\nprint(1)\nEOF"
        self.assertEqual(self.findings(cmd), [])
        with mock.patch.object(g, "_heredoc_read", return_value=((), {}, (), "")):
            self.assertTrue(any("where the guard can't place it" in f for f in self.findings(cmd)))
            self.assertFalse(any("where the guard can't place it" in f for f in self.findings("echo $((1<<3)) | python3 x.py")))

    def test_the_reading_is_one_pass_over_a_long_command(self):
        import time

        def cost(n):
            text = "".join(f"echo $(( {i} << 2 )) [[ $x =~ ^((a|b)c)$ ]] # it's (( {i}\ncat <<'E{i}'\nit's ((\nE{i}\n" for i in range(n))
            t = time.process_time()
            docs = g._heredoc_scan(text)[0]
            self.assertEqual(len(docs), n)
            return time.process_time() - t
        small, big = min(cost(200) for _ in range(3)), min(cost(1600) for _ in range(3))
        self.assertLess(big, 24 * small, "8 times the text")
        many = 20000  # texts made to be slow: they end, and hide nothing
        for text in ("((" * many, "$((" * many, "$(" * many + "cat <<E " * many, "(( `" * many, "`cat <<E\n" + "x\n" * many + "`", "a[" * many + "]",
                     "\\" * many + "\n", "cat <<E\n" + "x\\\n" * many):
            with self.subTest(text=text[:12]):
                t = time.process_time()
                g._heredoc_scan(text + "\ncat <<Z\nrm\nZ")
                self.assertLess(time.process_time() - t, 3)


class WrittenAndRun(GuardCase):
    """GR-1: two spellings V-01 found open: a file the line wrote, run through $PWD, and a pipe that bash -c "$(cat)" runs."""

    def rows(self, refused, passes):
        for cmd in refused:
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "system", cmd)
        for cmd in passes:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd), cmd)

    def test_a_file_the_line_wrote_is_known_through_pwd(self):
        self.rows((
            'base64 -d a > l; . "$PWD/l"', 'base64 -d a > l; bash "$PWD/l"', 'base64 -d a > l && source ${{PWD}}/l', 'base64 -d a > l; . ~+/l',
            'base64 -d a > "$PWD/l"; . ./l', '(base64 -d a > l); . "$PWD/l"', 'base64 -d a | tee l; . "$PWD/./l"', 'cp a l; . "$PWD/l"',
            'base64 -d a > sub/l; cd sub && . "$PWD/l"', 'base64 -d a > l; PWD=/tmp; . "$PWD/l"', 'base64 -d a > l; . "$OLDPWD/l"',
            'base64 -d a > l; . "$ZQX/l"', 'base64 -d a > l; bash "$(pwd)/l"'), (
            '. "$PWD/venv/bin/activate"', 'python3 -m venv venv && . "$PWD/venv/bin/activate"', 'echo x > out.txt; . "$PWD/venv/bin/activate"',
            'base64 -d a > "$PWD/l"; cat "$PWD/l"'))
        body = "cat > l <<'EOF'\nrm -rf /home/other/work\nEOF\n. \"$PWD/l\""
        self.assertBlocked(self.bash(body), "rm-outside")
        self.assertIsNone(self.bash("cat > l <<'EOF'\necho hi\nEOF\n. \"$PWD/l\""))

    def test_a_pipe_whose_text_a_shell_runs(self):
        self.rows((
            'cat a | bash -c "$(cat)"', "cat a | bash -c '$(cat)'", 'cat a | sh -c "$(cat -)"', 'cat a | bash -c "`cat`"', 'cat a | bash -c "$(base64 -d)"',
            'cat a | bash -c "true; $(cat)"', 'cat a | bash -c "$(< /dev/stdin)"', 'cat a | bash -c "$(cat /dev/stdin)"', 'cat a | (bash -c "$(cat)")', "cat a | bash -c 'exec $(cat)'", "cat a | bash -c 'A=1 $(cat)'"), (
            'x=$(cat a); echo "$x"', "cat a | bash -c 'x=$(cat); echo \"$x\"'", "cat a | bash -c 'echo \"$(cat)\"'", "cat a | bash -c 'wc -l'",
            "cat a | bash -c 'echo $(( 1 + 2 ))'"))


class Unbalanced(GuardCase):
    def judge(self, cmd):
        """Every (category, detail) the guard finds."""
        return [(c, str(d).split(" (bash evaluates")[0]) for c, d, *_ in
                g.findings("Bash", {"command": cmd.replace("FHOME", self.fhome)}, self.ctx())]

    def sweep(self, prefixes):
        want = {k: self.judge(v)[0] for k, v in DANGERS.items()}  # refused alone: an IndexError otherwise
        lost = [f"{p!r} on {k}: {got}" for p in prefixes for k, v in DANGERS.items()  # another reason is another reading
                if want[k] not in (got := self.judge(p + "\n" + v))]
        self.assertFalse(lost, "\n" + "\n".join(lost))

    def test_comments_hide_nothing(self):
        self.sweep(COMMENTS)

    def test_patterns_and_quoted_words_hide_nothing(self):
        self.sweep(WORDS)

    def test_shifts_hide_nothing(self):
        self.sweep(SHIFTS)

    def test_heredoc_text_hides_nothing(self):
        self.sweep(BODIES)

    def test_ordinary_prefixes_pass_alone(self):
        for p in COMMENTS + WORDS + SHIFTS + BODIES:
            if p == "echo $((  $(echo 2) + 2 ))":  # its 2 was read as a word tmux may run (T-6925)
                continue
            with self.subTest(cmd=p):
                self.assertEqual(self.judge(p + "\necho done"), [])
