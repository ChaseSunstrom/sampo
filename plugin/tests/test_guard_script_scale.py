"""T-4811: Ward's read of a long shell script is linear in its length, and a trap's rm -rf of a mktemp dir is allowed.
The fixture is synthetic: a while/case argument parser (many assignments) then thousands of lines of if/case/functions
with command substitutions in their arguments, the shapes of a long CI script, none of its text."""
import ast
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

from unittest import mock

from helpers import busy_factor, cpu_scale
from test_guard import GuardCase, g


def crowding(cap=4.0):
    """T-5303: the margin a crowded box gets, grown with the busier of the 1- and 5-minute load per half-core (the
    physical cores). Load past half the cores scales the margin with the load, so load 18 on 16 cores gets more room
    than load 9, not the same flat step as helpers.cpu_contention. A load averaged over a minute lags a burst, so the
    test samples this before and after its reads and keeps the larger."""
    try:
        load = max(os.getloadavg()[:2])
    except (AttributeError, OSError):
        return 1.0
    return min(cap, max(1.0, load / ((os.cpu_count() or 2) / 2)))


PAD ="the quick brown fox jumps over the lazy dog while the build waits for its cache to warm"
NOTE = (PAD + " ") * 17  # a long comment line, the way a CI script documents a step


def parser(n_opts=40):
    """~280 lines: a while/case over $1, each arm assigning several variables, the way a CI script reads its flags."""
    out = ["#!/bin/bash", "set -euo pipefail", "MODE=run", "KEEP=0", "VERBOSE=0", "OUT=./out", "WORK=", ""]
    out.append('while [ $# -gt 0 ]; do')
    out.append('  case "$1" in')
    for i in range(n_opts):
        out += [f"    --opt{i})",
                f"      OPT{i}=1",
                f'      OPT{i}_VAL="$2"',
                f"      OPT{i}_DIR=build/opt{i}",
                f"      LAST=opt{i}",
                "      shift 2",
                "      ;;"]
    out += ['    --keep) KEEP=1; shift ;;', '    --verbose) VERBOSE=1; shift ;;',
            '    --out) OUT="$2"; shift 2 ;;', '    *) echo "unknown $1" >&2; exit 2 ;;', "  esac", "done", ""]
    return out


def body(start, n_blocks=1):
    """A block: a function, an if/elif/else with assignments and echoes that substitute, a case, a nested if."""
    out = []
    for i in range(start, start + n_blocks):
        out += [f"step_{i}() {{",
                f'  local d="build/{i}" now="$(date +%s)"',
                f'  if [ "$MODE" = run ] && [ -d "$d" ]; then',
                f'    echo "step {i} of $(basename "$d") at $now: {PAD}" >&2',
                f"    # {NOTE}",
                f"    STATE_{i}=ready",
                f"    CNT=$((CNT + {i}))",
                f'  elif [ -n "${{OPT{i % 40}:-}}" ]; then',
                f"    STATE_{i}=opt",
                f'    echo opt $(date) $STATE_{i}',
                "  else",
                f"    STATE_{i}=none",
                "  fi",
                f'  case "$STATE_{i}" in',
                f"    ready) echo ready {i} ;;",
                f'    opt) if [ "$VERBOSE" = 1 ]; then echo "opt {i} $(id -u)"; fi ;;',
                f"    *) echo other {i} ;;",
                "  esac",
                "}",
                f'if [ "$MODE" = run ]; then',
                f"  step_{i}",
                f"  TOTAL=$(printf '%s' \"$STATE_{i}\" | wc -c)",
                f'elif [ "$MODE" = dry ]; then',
                f'  echo "would step_{i} on $(hostname)"',
                "else",
                f"  echo skip {i}",
                "fi",
                ""]
    return out


def script(n_lines):
    lines, i = parser(), 0
    while len(lines) < n_lines:
        lines += body(i)
        i += 1
    return "\n".join(lines[:n_lines]) + "\n"


class ScriptScale(GuardCase):
    def read(self, text):
        """CPU seconds of one whole read of `text` (no timer), and what it found."""
        acc = []
        g._DCWD.clear()  # as a top-level reading starts it: a check another test ran left its line's names (3.4 s, not 1.4)
        t = time.process_time()
        g._check_script(text, self.ctx(), 0, acc)
        return time.process_time() - t, acc

    def median(self, *texts, rounds=5, f=None):
        """T-4990: the median over rounds of f(CPU seconds of each text), the texts read back to back in each round, so a
        load swing hits every read of a round alike. Two best-of-3 runs taken apart caught a quick small read and a
        slow big one under load (3.6x where back-to-back pairs read 2.1-2.5x)."""
        got = sorted(f(*[self.read(t)[0] for t in texts]) for _ in range(rounds))
        return got[rounds // 2]

    def test_the_synthetic_script_has_the_shapes(self):
        text = script(3566)
        self.assertGreater(len(text.splitlines()), 3500)
        self.assertGreater(len(text), 250_000)
        self.assertIn('case "$1" in', text)
        self.assertIn('echo "step 5 of $(basename "$d") at $now: ', text)

    def test_a_long_script_reads_in_time_in_up_to_five_tries(self):
        """the hard budget is 10 x _BUDGET of CPU for the whole script on a quiet developer box; a fifth is left for a busy
        machine. The read gets up to five tries and passes when the fastest of them is inside the bound. T-4993: a hosted runner's slower CPU (reads took 1.9-3.2 s on CI) gets cpu_scale() times the room, and a
        crowded box (load past its physical cores: 2.0-2.2 s at load 32) cpu_contention() times. The
        guard's own hard read is not scaled: on such a runner it times out on this script and refuses it (system), so
        this test shows the read is fast enough on a developer-class CPU, not that every machine reads it in time."""
        from helpers import cpu_contention, cpu_scale
        text, took = script(3566), []
        limit = g._BUDGET * 10 * 0.8 * cpu_scale()
        bound = limit * cpu_contention()
        for _ in range(5):  # T-4990: the code can read it in time when one read does; a loaded machine (load 24) spends
            t, acc = self.read(text)  # 1.3-2.2 s of CPU on the same read, an idle one about 1 s, so up to five tries
            took.append(t)
            self.assertEqual(acc, [])
            bound = max(bound, limit * max(cpu_contention(), crowding()))  # T-5303: the bound follows the load, read after
            if t < bound:
                break
        self.assertLess(min(took), bound, f"reads took {', '.join(f'{t:.2f}' for t in took)} s")

    def test_hard_budget_best_of_stops_at_the_first_read_inside_the_bound(self):  # T-5303 review: the best-of loop itself
        from unittest import mock
        import helpers
        limit = g._BUDGET * 10 * 0.8
        reads = iter([(limit * 3, []), (limit * 0.5, []), (limit * 3, [])])
        me = sys.modules[__name__]
        with mock.patch.object(helpers, "cpu_scale", return_value=1.0), \
                mock.patch.object(helpers, "cpu_contention", return_value=1.0), \
                mock.patch.object(me, "crowding", return_value=1.0), \
                mock.patch.object(self, "read", side_effect=lambda text: next(reads)) as read:
            self.test_a_long_script_reads_in_time_in_up_to_five_tries()
        self.assertEqual(read.call_count, 2, "the second read is inside the bound: no third try")

    def test_hard_budget_best_of_grows_the_margin_with_the_load(self):  # T-5303: the margin is sized from the load
        from unittest import mock
        with mock.patch.object(os, "cpu_count", return_value=16):
            def at(*load):
                with mock.patch.object(os, "getloadavg", return_value=load):
                    return crowding()
            self.assertEqual(at(0.5, 0.5, 0.5), 1.0)
            self.assertEqual(at(8, 8, 8), 1.0, "load at half the cores is still quiet")
            self.assertAlmostEqual(at(18, 18, 18), 2.25)
            self.assertLess(at(12, 12, 12), at(18, 18, 18))
            self.assertLess(at(18, 18, 18), at(24, 24, 24))
            self.assertAlmostEqual(at(2, 18, 0), 2.25, "the busier of the 1- and 5-minute load counts")
            self.assertEqual(at(64, 64, 64), 4.0, "capped")

    def test_the_read_grows_about_linearly(self):
        ratio = self.median(script(900), script(1800), f=lambda small, big: big / max(small, 1e-6))
        self.assertLess(ratio, 3, f"1800 lines cost {ratio:.2f}x 900 lines (median of back-to-back pairs)")

    def test_the_prefix_costs_about_the_sum_of_its_parts(self):
        lines = script(3566).splitlines()
        a, b = "\n".join(lines[:300]) + "\n", "\n".join(lines[300:450]) + "\n"
        over = self.median("\n".join(lines[:450]) + "\n", a, b, f=lambda both, a, b: both - 2 * (a + b))
        self.assertLess(over, 0.05, f"together {over * 1000:.0f} ms over twice the parts alone (median of rounds)")

    def test_a_substitution_in_an_argument_does_not_make_every_tail_read(self):
        """`echo $(date) $X`, bare or quoted, leaves no command a cd may hide in: its tails need no second reading."""
        for line in ('echo $(date) $R%d', 'echo "$(date) $R%d"', 'echo "x $(id -u)" "$R%d"'):
            text = "".join(line % i + "\n" for i in range(120))
            with self.subTest(line=line):
                t, acc = self.read(text)
                self.assertLess(t, 0.6, f"120 lines took {t * 1000:.0f} ms")
                self.assertEqual(acc, [])

    def test_a_trap_that_removes_a_mktemp_dir_is_allowed(self):
        for make in ("work=$(mktemp -d)", 'work="$(mktemp -d)"', "work=$(mktemp -d -p /tmp)"):
            for trap in ("trap 'rm -rf \"$work\"' EXIT", "trap 'rm -rf \"$work\"; exit' EXIT INT TERM",
                         "trap 'rm -rf \"$work\" || true' EXIT"):
                text = f"{make}\n{trap}\ntouch \"$work/x\"\n"
                with self.subTest(make=make, trap=trap):
                    self.assertEqual(self.read(text)[1], [])
                    self.assertIsNone(self.bash(text))  # the whole command, as Bash receives it
                    self.assertIsNone(self.bash(text.replace("\n", "; ", 1)))

    def test_a_quoted_trap_ends_before_the_signals_even_in_a_substitution_tail(self):
        action = 'echo cleanup; rm -rf "$x"'
        for signals in ("EXIT", "EXIT INT TERM", "0 2 15", "SIGINT SIGTERM"):
            with self.subTest(signals=signals):
                trap = f"trap '{action}' {signals}"
                tail = 'echo ready)"; ' + trap
                self.assertTrue(g._shlex_fails(tail))
                cmds = g._split(g._tokens(tail))
                self.assertEqual([c.argv for c in cmds if c.argv[:1] == ["rm"]], [["rm", "-rf", "$x"]])
                whole = 'echo "$(' + tail
                self.assertEqual(g._split(g._tokens(whole))[-1].argv, ["trap", action, *signals.split()])
                for text in ('x=/tmp/example; ' + whole, "x=$(ls | grep -E '^[a-z]*$' | sort)\n" + trap):
                    for script in (False, True):
                        g._DCWD.clear()
                        ctx = self.ctx(cwd=self.home)
                        found = g._check_script(text, ctx, 0, []) if script else g.check_bash(text, ctx)
                        self.assertFalse([why for cat, why in found if cat == "rm-outside" and
                                          any(why.endswith("/" + sig) for sig in signals.split())], found)

    def test_real_operands_inside_and_after_a_trap_are_still_checked(self):
        for line in ("trap 'echo cleanup; rm -rf EXIT' INT",
                     "trap 'echo cleanup; rm -rf /tmp/example' TERM; rm -rf EXIT"):
            text = 'echo "$(echo ready)"; ' + line
            for script in (False, True):
                with self.subTest(line=line, script=script):
                    g._DCWD.clear()
                    ctx = self.ctx(cwd=self.home)
                    found = g._check_script(text, ctx, 0, []) if script else g.check_bash(text, ctx)
                    self.assertTrue(any(cat == "rm-outside" and why.endswith("/EXIT") for cat, why in found), found)

    def test_an_open_action_or_an_uncertain_suffix_gets_no_trap_boundary(self):
        for line in ("trap '' EXIT", "trap 'cleanup' EXIT", "trap 'echo cleanup; rm -rf EXIT",
                     "trap 'echo cleanup; rm -rf EXIT'",
                     "trap 'echo cleanup; rm -rf EXIT' $signal", "echo trap 'echo cleanup; rm -rf EXIT' INT",
                     "trap 'echo cleanup; rm -rf EXIT' INT other"):
            self.assertEqual(g._hide_sq_angles(line, traps=True), line)

    def test_a_mktemp_dir_made_in_an_earlier_piece_is_still_a_temp_dir(self):
        text = 'work="$(mktemp -d)"\n' + "".join(f'echo "line {i} $(date)"\n' for i in range(60)) + \
               "trap 'rm -rf \"$work\"' EXIT\n"
        self.assertEqual(self.read(text)[1], [])

    def test_a_trap_that_removes_a_home_path_is_still_denied(self):
        for text in ('rm -rf "$HOME/x"\n', 'trap \'rm -rf "$HOME/x"\' EXIT\n',
                     'work=$(mktemp -d)\ntrap \'rm -rf "$HOME/x"\' EXIT\n',
                     'work=$(mktemp -d)\ntrap \'[ -n "$work" ] && rm -rf "$HOME/x"\' EXIT\n'):
            with self.subTest(text=text):
                if "&&" not in text:  # (the script reader drops a finding that names a $ it can't resolve)
                    self.assertTrue([f for f in self.read(text)[1] if f[0] == "rm-outside"], text)
                self.assertBlocked(self.bash(text), "rm-outside")

    def test_a_computed_command_in_a_brace_group_or_case_arm_still_reads_the_substitution(self):
        """T-4811 review: the frame-free pass drops `{` and `${…}`; a computed command word behind a brace or a case arm
        (here `cd`) still makes the `$(cd /; rm -rf tmp)` tail read, as before the change"""
        for text in ("A=c; B=d; {{ ${{A}}${{B}} /tmp/x; }}; echo $(cd /; rm -rf tmp)",  # (self.bash formats: {{ is {)
                     "A=c; B=d; case x in x) ${{A}}${{B}} /tmp/x ;; esac; echo $(cd /; rm -rf tmp)",
                     "A=c; B=d\n{{ ${{A}}${{B}} /tmp/x; }}\necho $(cd /; rm -rf tmp)\n"):
            with self.subTest(text=text):
                self.assertIsNotNone(self.bash(text))

    def test_a_piece_that_builds_a_name_keeps_every_carried_assignment(self):
        """T-4811 review: a name built by read, mapfile, let or (( $n = … )) may be any carried one, so none is dropped;
        and the names that change how bash or git reads a line are carried into every piece"""
        state = ["X=/", "Y=build", "cd /tmp"]
        for piece in ('read "$n" <<< y', "(( $n = 1 ))", 'mapfile -t "$n" < f', 'let "$n=1"'):
            with self.subTest(piece=piece):
                self.assertEqual(g._carried(state, piece), state)
        self.assertEqual(g._carried(state, "echo hi"), ["cd /tmp"])
        for name in ("GLOBIGNORE", "GIT_DIR", "SHELLOPTS"):
            self.assertIn(f"{name}=x", g._carried([f"{name}=x"], "echo hi"))

    def test_a_trap_that_removes_a_name_set_twice_is_not_read_as_the_first_value(self):
        """the body runs later: `w` set again to a home path before the trap fires is a home path, not the temp dir"""
        for text in ('w=$(mktemp -d)\ntrap \'rm -rf "$w"\' EXIT\nw="$HOME/x"\n',
                     # a trap whose body sets a name, a signal may fire it before the rm: w is no known folder then
                     'w=$(mktemp -d)\ntrap \'w="$HOME/x"\' USR1\nrm -rf "$w"\n',
                     'w=$(mktemp -d)\ntrap \'cleanup\' USR1\nrm -rf "$w"\n',
                     'w=$(mktemp -d)\nw="$HOME/x"\ntrap \'rm -rf "$w"\' EXIT\n'):
            with self.subTest(text=text):
                self.assertBlocked(self.bash(text), "rm-outside")


def steps(n, extra=""):
    """n functions of a build script, `extra` in the middle one."""
    out = []
    for i in range(n):
        out.append(f"""step_{i}() {{
    out=$1/part-{i} n=0
    names=$(list "$out" | sort)
    for name in $names; do
        [ -f "$out/$name" ] || return 1
        cp "$out/$name" "$out/kept-$name" && n=$((n + 1))
    done
    echo "part {i}: $n of $(count "$out") {PAD}" >&2
{extra if i == n // 2 else ''}}}
""")
    return "\n".join(out)


class ReadOnceInAState(GuardCase):
    """A script of 402 lines read in 1.2 s took more than its 2 s, and one of 879 lines met the cap on folders."""
    # a quote in brackets behind a comment glued to a ): the two readings of comments and heredocs come apart on it
    APART = "    v=$(list) #it's\n    [[ $v =~ (a|#b) ]] && echo \"$v\"\n"
    # a carried line with a lone quote turns the quotes round; the comment's quote turns them back in the reading without comments
    TURNED = "usage() {\n    cat <<EOF\n  --install   puts the parts on a machine by its owner's card; that one, with a\n" + f"  {PAD}\n" * 5 + """EOF
}
one() {
    printf 'the owner'"'"'s part\\n' >"$out/log"
    (cd "$1" && two)
    [ -n "${took:-}" ] || took=$((($(date +%s) - began) / 60))
    echo "$took" | two - "to:$out/keys" >/dev/null
    # Each part's log is kept: two() removes it
    echo done
}
"""
    DANGERS = ("rm -rf ~/Documents", "cd ~ && rm -rf Documents", "x=$(cd ~; rm -rf Documents)", "echo \"$(rm -rf ~/Documents)\"",
               "bash <<'E'\nrm -rf ~/Documents\nE", "eval \"rm -rf ~/Documents\"",
               "trap 'rm -rf ~/Documents' EXIT", "$(which rm) -rf ~/Documents", "x=$(echo $(echo $(echo $(rm -rf ~))))",
               "cp \"$(command -v tmux)\" ./t; ./t run-shell 'rm -rf ~/Documents'", "ln -s ~ ./h; rm -rf ./h/Documents")

    def script(self, text, name="steps.sh"):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        return "sh " + name

    def readings(self, text):
        """(how many texts one call reads, how many pieces under the second reading, its verdict)"""
        once, piece, n, second = g._check_once, g._read_piece, [0], [0]

        def count(*a, **k):
            n[0] += 1
            return once(*a, **k)

        def pieces(*a, **k):
            second[0] += g._READING["old"]
            return piece(*a, **k)
        with mock.patch.object(g, "_check_once", count), mock.patch.object(g, "_read_piece", pieces), \
                mock.patch.object(g, "_script_budget", lambda: 60):
            b = self.bash(self.script(text))
        return n[0], second[0], b

    def test_one_piece_that_reads_two_ways_does_not_have_the_whole_script_read_again(self):
        more = []
        for n in (20, 40):
            with self.subTest(functions=n):
                plain, none, _ = self.readings(steps(n))
                apart, second, b = self.readings(steps(n, self.APART))
                self.assertIsNone(b)
                self.assertEqual(none, 0)
                self.assertGreater(second, 0, "the piece is read both ways")
                self.assertLess(second, 4, "and no other is")
                more.append(apart - plain)
        self.assertLess(more[1], more[0] + 10, "what the piece costs does not grow with the script")

    def test_twice_the_functions_take_about_twice_the_readings_and_the_time(self):
        texts = [steps(n, self.APART) + self.TURNED for n in (20, 40)]
        small, big = (self.readings(t)[0] for t in texts)
        self.assertLess(big, small * 2.2)

        def cost(text):
            g._READING.update(on=True)
            g._DCWD.clear()
            g._CHECK_CALLS[0] = 0  # no top-level call does it here, and past its cap a read ends at once
            began = time.process_time()
            try:
                g._check_script(text, self.ctx(), 0, [])
            finally:
                g._READING.update(on=False, apart=False)
            return time.process_time() - began
        ratio = sorted(cost(texts[1]) / cost(texts[0]) for _ in range(5))[2]
        self.assertLess(ratio, 3, "twice the functions (median of back-to-back pairs)")

    def test_the_texts_are_read_in_one_order_whatever_the_hash_seed(self):
        code = ("import sys; sys.path[:0] = sys.argv[1:3]\nimport fmguard as g\nonce, read = g._check_once, []\n"
                "def count(cmd, *a, **k):\n    read.append(cmd)\n    return once(cmd, *a, **k)\n"
                "g._check_once = count\nctx = g.Ctx(cwd='/', project_root='/', home='/h', foreman_home='/f', scratch=['/tmp'], allow=set())\n"
                "for text in sys.argv[3:]:\n    g.check_bash(text, ctx)\n    g.check_bash(text, ctx, 1)\nprint(repr(read))")
        lib = os.path.dirname(os.path.abspath(g.__file__))
        texts = ["(ls)# it's\nx=$(one) # it's\ny=$(two)\nz=$(three)", "printf 'a[\\x24(four)]$(five)'"]
        said = {subprocess.run([sys.executable, "-c", code, lib, os.path.dirname(os.path.abspath(__file__)), *texts], capture_output=True, text=True,
                               check=True, env={**os.environ, "PYTHONHASHSEED": str(seed)}).stdout for seed in range(1, 7)}
        self.assertEqual(len(said), 1, said)
        self.assertIn("four", said.pop())

    def test_a_text_read_at_two_depths_counts_once_toward_the_cap(self):
        self.assertIsNone(self.bash(self.script(self.TURNED)))
        for danger in self.DANGERS:
            with self.subTest(danger=danger):
                self.assertIsNotNone(self.bash(self.script(self.TURNED.replace("    echo done", danger))))

    def test_a_danger_beside_the_piece_that_reads_two_ways_is_refused(self):
        for danger in self.DANGERS:
            for text in (steps(1, self.APART + danger + "\n"), steps(2, self.APART) + danger + "\n", danger + "\n" + steps(1, self.APART)):
                with self.subTest(danger=danger, text=text[-80:]):
                    self.assertIsNotNone(self.bash(self.script(text)))

    def test_what_only_the_second_reading_finds_is_kept_with_its_links(self):
        read, asked = g._piece_findings, []

        def second_only(carried, piece, chunk, first, path, ctx, depth, acc):
            asked.append((g._READING["old"], list(g._DCWD["links"])))
            if "=~" in chunk:
                g._READING["apart"] = True
                if g._READING["old"]:
                    acc.append(("rm-outside", "found by the second"))
                    g._DCWD["links"].append(("/a", "/b"))
        with mock.patch.object(g, "_piece_findings", second_only):
            b = self.bash(self.script(steps(6, self.APART)))
        self.assertBlocked(b, "rm-outside")
        self.assertIn((True, [("/a", "/b")]), asked, "a later piece is judged with the links the second reading saw")
        self.assertIs(g._piece_findings, read)

    def test_each_piece_both_ways_finds_what_the_whole_script_both_ways_finds(self):
        def found(text, **how):
            g._DCWD.clear()
            g._FS_MEMO.clear()
            g._CHECK_CALLS[0] = 0
            g._IN_SCRIPT.append(1)
            g._READING.update(how)
            acc = []
            try:
                g._check_script(text, self.ctx(), 1, acc)
            finally:
                g._IN_SCRIPT.pop()
                g._READING.update(old=False, on=False, apart=False)
            return set(acc)
        cap = ("rm-outside", "nested commands in too many folders to analyse: split the command")
        for danger in ("echo done", "x='a[$(rm -rf ~)]'; echo $((x))", *self.DANGERS):
            for text in (steps(2, self.APART + danger + "\n"), self.TURNED.replace("    echo done", danger)):
                with self.subTest(danger=danger, text=text[:20]):
                    got, pieces = found(text, on=True), g._piece_findings
                    with mock.patch.object(g, "_piece_findings", lambda *a: None if g._READING["old"] else pieces(*a)):
                        first = found(text, on=True)
                    self.assertEqual(got, first | found(text, on=True, old=True))
                    with mock.patch.object(g, "_nested_state", lambda *a: None):  # no verdict taken from another depth
                        alone = found(text, on=True)
                    self.assertLessEqual(alone - {cap}, got)
                    if cap not in alone:
                        self.assertEqual(alone, got)

    def test_a_verdict_the_nesting_cap_had_a_part_in_is_not_taken_to_another_depth(self):
        seen = g._Seen()
        with mock.patch.object(g, "_IN_SCRIPT", [1]):
            for text, kept in (("bash -c 'bash -c \"echo a\"'", False), ("bash -c 'echo a'", True)):  # two levels down from depth 3 is past the cap
                g._DCWD.clear()
                g._DCWD.update({1: [None], 2: [None], "seen": seen, "line": "x", "script_end": time.process_time() + 60})
                calls, once = [], g._check_once

                def count(cmd, *a, **k):
                    calls.append(cmd)
                    return once(cmd, *a, **k)
                g.check_bash(text, self.ctx(), 2)
                with mock.patch.object(g, "_check_once", count):
                    g.check_bash(text, self.ctx(), 3)
                self.assertEqual(not calls, kept, calls)

    def test_a_text_in_a_folder_nobody_can_name_is_read_from_each_folder_around_it(self):
        first, second = 'cd "$X" && echo $(rm -rf Documents)\n', 'cd ~ && echo "$(cd "$X" && echo $(rm -rf Documents))"\n'
        for text in (second, first + second, first + "cd ~\n" + first, first + 'cd ~ && echo "$(echo $(rm -rf Documents))"\n'):
            with self.subTest(text=text):
                self.assertBlocked(self.bash(self.script(text)), "rm-outside")
        with mock.patch.object(g, "_IN_SCRIPT", [1]):  # fine from the project, and refused from the home folder afterwards
            for depth in (2, 3):
                g._DCWD.clear()
                g._DCWD.update({1: [None], 2: [None], "line": "x", "script_end": time.process_time() + 60})
                self.assertEqual(g.check_bash("rm -rf Documents", self.ctx(), 2), [])
                g._DCWD.update({1: [None], 2: [None]})
                self.assertIn("rm-outside", [c for c, _ in g.check_bash("rm -rf Documents", self.ctx(cwd=self.home), depth)], depth)
        g._DCWD.clear()
        # the same text and unnamed folder, with another folder around it, is another question at any depth
        keys, asked, state = [], [], g._nested_state

        def keep(*a):
            keys.append(state(*a))
            return keys[-1]
        with mock.patch.object(g, "_nested_state", keep), mock.patch.object(g, "_IN_SCRIPT", [1]):
            for depth, cwd in ((2, self.repo), (2, self.home), (3, self.home)):
                g._DCWD.setdefault("script_end", time.process_time() + 60)
                g._DCWD.update({1: [None], 2: [None], "line": "x", "links": []})
                asked.append(len(keys))  # the first question of each call
                g.check_bash("true", self.ctx(cwd=cwd), depth)
        project, home, deeper = (keys[i] for i in asked)
        self.assertNotEqual(project, home)
        self.assertEqual(home, deeper)

    def test_a_script_in_a_piece_leaves_the_folders_around_it_as_they_were(self):
        """env -C DIR (T-7914) moves what a wrapped shell runs, in a piece that is read both ways; the folders of the piece hold after it"""
        self.script("rm -rf Documents\n", "away.sh")
        away = os.path.join(self.repo, "away.sh")
        self.script("echo hi\n", "calm.sh")
        calm = os.path.join(self.repo, "calm.sh")
        doc = "bash <<'E'\nrm -rf Documents\nE\n"

        def direct(text):  # the way a caller of its own reads a script: no reading around it is marked
            g._DCWD.clear()
            g._CHECK_CALLS[0] = 0
            acc = []
            g._check_script(text, self.ctx(), 0, acc)
            self.assertEqual((g._READING["on"], g._READING["old"]), (False, False))
            return acc
        for text, bad in (("env -C ~ " + doc, True), (f"env -C ~ bash {away}\n", True), (f"cd ~\nbash {calm}\nx=$(rm -rf Documents)\n", True),
                          (f"cd ~ && bash {calm} && echo \"$(rm -rf Documents)\"\n", True), (f"bash {calm}\nenv -C ~ " + doc, True),
                          ("printf 'rm -rf Documents\\n' >made.sh\nenv -C ~ bash \"$PWD/made.sh\"\n", True),
                          ("env -C /tmp " + doc, False), (f"env -C {self.repo} " + doc + f"bash {calm}\n", False), (f"bash {calm}\nrm -rf build\n", False)):
            for around in (self.APART + text, text + self.APART, text):
                with self.subTest(text=text, around=around[:12]):
                    self.assertEqual(self.bash(self.script(around)) is not None, bad)
                    self.assertEqual(bool(direct(around)), bad)

    def test_a_nested_text_read_by_a_caller_of_its_own_keeps_its_folders_too(self):
        self.script("echo hi\n", "calm.sh")
        for depth in (1, 2):
            g._DCWD.clear()
            g._DCWD.update({depth - 1: [self.home], "line": "x", "script_end": time.process_time() + 60})
            got = g.check_bash(f"bash {self.repo}/calm.sh; echo $(rm -rf Documents)", self.ctx(), depth)
            self.assertIn("rm-outside", [c for c, _ in got])
            self.assertFalse(g._READING["on"])

    def test_a_script_is_not_asked_for_kills_nobody_keeps(self):
        with mock.patch.object(g, "_made_reading", side_effect=AssertionError("asked")):
            self.assertIsNone(self.bash(self.script(steps(4))))
        self.assertIsNotNone(self.bash("cp \"$(command -v tmux)\" ./t; ./t kill-server"))  # typed: as before


class NestedOnce(GuardCase):
    """A typed loop over 24 names with two $( ) in it had 98 texts read 3629 times."""
    LOOP = "cd parts/one && ls | wc -l && for n in 11 12 13 14 15 16 17 18; do f=$(ls | grep \"^part-$n-\" | head -1); echo \"$n|$f|$(wc -l < \"$f\")\"; done"

    def readings(self, line):
        once, texts = g._check_once, []

        def count(cmd, *a, **k):
            texts.append(cmd)
            return once(cmd, *a, **k)
        with mock.patch.object(g, "_check_once", count):
            self.bash(line)
        return texts

    def test_a_typed_line_has_each_nested_text_read_once_in_a_state(self):
        with mock.patch.object(g, "_nested_state", lambda *a: None):
            before = self.readings(self.LOOP)
        after = self.readings(self.LOOP)
        self.assertEqual(set(before), set(after))
        self.assertLess(len(after), len(before) / 2)

    def test_a_text_whose_bodies_were_cut_elsewhere_is_another_state(self):
        """_with_bodies: what the same text stood for before its heredoc bodies were cut is part of what a reading asks"""
        text, states = "cat <<E", []
        for whole in ({}, {text: text + "\na\nE"}, {text: text + "\nb\nE"}, {"other": "text"}):
            with mock.patch.dict(g._DCWD, {"whole": whole}, clear=True):
                states.append(g._nested_state(text, self.ctx(), False, 1, True, False, None))
        self.assertEqual(states[0], states[3])
        self.assertEqual(len(set(states)), 3)
        around = [g._TailSets([g._TailSpans(line, [(7, None)], set(), set())]) for line in ("echo $(cat <<E", "true $(cat <<E", "true $(cat <<E")]
        states = []
        for tail in around:  # _made_reading asks which text a nested one is the end of, not only whether there is one
            with mock.patch.dict(g._DCWD, {"tail": tail}, clear=True):
                states.append(g._nested_state(text, self.ctx(), False, 1, True, False, None))
        self.assertNotEqual(states[0], states[1])
        self.assertEqual(states[1], states[2])

    def test_what_is_kept_changes_no_finding_and_no_mark(self):
        doc, link = "bash <<'E'\nrm -rf ~/Documents\nE", "ln -s /usr/bin/true ./bash; "
        lines = [self.LOOP, *ReadOnceInAState.DANGERS, *(f"x=$({d}); y=$({d})" for d in ReadOnceInAState.DANGERS if "\n" not in d),
                 "x=$(rm -rf Documents); cd ~; x=$(rm -rf Documents)", "x=$(rm -rf h/Documents); ln -s ~ h; x=$(rm -rf h/Documents)",
                 "S=docs; x=$(rm -rf \"$S\"); S=~/Documents; x=$(rm -rf \"$S\")", "(cd ~; echo $(rm -rf a)); echo $(rm -rf a)",
                 "echo $(rm -rf a); (cd ~; echo $(rm -rf a))", link + "x=$(./bash -c 'rm -rf ~/Documents'); y=$(./bash -c 'rm -rf ~/Documents')",
                 "echo a > f.sh; x=$(bash f.sh); y=$(bash f.sh)", "x=$(bash f.sh); echo a > f.sh; x=$(bash f.sh)", f"x=$({doc}\n); y=$({doc}\n)",
                 "eval 'echo $(cat a)'; eval 'echo $(cat a)'", "echo $(sampo risk off) $(sampo risk off)", "V=status; echo $(sampo $V) $(sampo $V)",
                 "echo $(tmux kill-server) $(tmux kill-server)", "echo $(echo @(a|b)) $(echo @(a|b))", "v=$(list) #it's\nw=$(list) #it's\n[[ $v =~ (a|#b) ]]"]
        for line in lines:
            with self.subTest(line=line):
                said = []
                for kept in (True, False):
                    with mock.patch.object(g, "_nested_state", g._nested_state if kept else lambda *a: None):
                        got = g.findings("Bash", {"command": line}, self.ctx())
                        said.append((collections.Counter(got), set(g.take_discards(line)), bool(g._FELL_BACK), str(self.bash(line))))
                self.assertEqual(set(said[0][0]), set(said[1][0]))
                self.assertEqual(said[0][1:], said[1][1:])


class GuessedWrites(GuardCase):
    """A line of edits at computed places (L=$(grep -n …); sed -i "$((L+9))d" f) took 25 s: each guess was classified in every reading."""
    LINE = "; ".join(f'L=$(grep -n "^part {i}" lib/part{i}.txt | cut -d: -f1); sed -i -e "$((L+{i}))d" -e "$((L+1)),$((L+2))s/a/b/" lib/part{i}.txt'
                     for i in range(3)) + "; sed -n 1,9p lib/part0.txt > out-$L.txt"

    def asked(self, line, **kw):
        real, asked = g.classify_write, []

        def count(path, ctx, *a, **k):
            asked.append((path, ctx.cwd, *a, *k.items()))
            return real(path, ctx, *a, **k)
        with mock.patch.object(g, "classify_write", count):
            return self.bash(line, **kw), asked

    def test_a_guess_is_classified_once_a_tool_call(self):
        b, asked = self.asked(self.LINE)
        self.assertGreater(len(asked), 50, "the line guesses")
        self.assertLess(len(asked), 2 * len(set(asked)))

    def test_what_a_guess_may_be_is_still_refused_and_never_kept_for_another_context(self):
        for line in (f"x=$(cat f); echo hi > {self.fhome}/plugin/lib/$x", f"x=$(cat f); echo a > out-$x; echo hi > {self.fhome}/plugin/lib/$x",
                     self.LINE + "; echo a > ~/.bashrc"):
            with self.subTest(line=line):
                self.assertIsNotNone(self.bash(line))
        line = "cd lib; X=$(cat f); echo a > $X; : ../.claude/settings.json"
        first = self.bash(line)
        for ctx in (g.Ctx(cwd=self.repo, project_root=self.repo, home=self.home, foreman_home=self.fhome, scratch=[], confine=(self.repo + "/lib", self.repo)),
                    g.Ctx(cwd=self.home, project_root=self.home, home=self.home, foreman_home=self.fhome, scratch=[], unbriefed=self.home)):
            alone = str(g.check("Bash", {"command": line}, ctx))
            self.bash(line)
            self.assertEqual(str(g.check("Bash", {"command": line}, ctx)), alone)
        self.assertEqual(str(self.bash(line)), str(first))
        self.assertEqual(g._CALL, {}, "nothing is kept past the call")

    def test_the_folders_among_the_words_are_asked_for_once_not_for_each_target(self):
        """after a cd nobody can follow, each relative write asks which words of the line are folders"""
        os.makedirs(os.path.join(self.repo, "deep", "lib"), exist_ok=True)
        line = lambda n: 'cd "$X"/parts; ' + "; ".join(f"echo {i} deep > lib/f{i}.txt" for i in range(n))  # noqa: E731
        asked = []
        for n in (20, 40):
            with mock.patch.object(g.os.path, "isdir", wraps=os.path.isdir) as isdir:
                self.assertIsNone(self.bash(line(n)))
            asked.append(isdir.call_count)
        self.assertLess(asked[1], asked[0] * 3, asked)  # 4 times where each target asks for each word
        os.makedirs(os.path.join(self.home, ".claude"), exist_ok=True)
        for tail in ("echo a > settings.json", "echo b > y; echo a > settings.json"):  # the second target is served from what is kept
            self.assertBlocked(self.bash(f'cd "$(cat f)"; ls {self.home}/.claude; {tail}'), "core")

    def test_what_the_disk_says_of_the_homes_is_asked_once_a_tool_call(self):
        with mock.patch.object(g, "_named_and_real", wraps=g._named_and_real) as homes:
            homes.__name__ = "_named_and_real"
            self.bash(self.LINE)
        self.assertLessEqual(homes.call_count, 2)
        ctx = self.ctx()
        for kept in (False, True):
            with mock.patch.dict(g._CALL, {"on": True} if kept else {}, clear=True):
                self.assertEqual(ctx.homes, ctx.homes)
                self.assertIsInstance(ctx.state_dirs, list)
                ctx.homes.append("/x")  # the caller's own copy
                self.assertNotIn("/x", ctx.homes)


class GuessedNames(GuardCase):
    """$(…) WORDS is read once as each program it may print, in each folder the line may be in: 32 names, two readings of the words and
    four folders were the 256 pairs a whole line has, and $T$U send-keys "$(printf a)b c" was refused for its folders."""
    FORGE = "echo x; T=t; U=mux; $T$U send-keys -t 0 \"$(printf /fm-r)isk off\" Enter"

    def found(self, line):
        return set(g.findings("Bash", {"command": line}, self.ctx()))

    def test_a_computed_word_or_two_does_not_fill_the_cap_of_folders(self):
        self.assertIn("self-authorize", {c for c, _ in self.found(self.FORGE)})
        for line in (self.FORGE, "echo x; T=t; U=mux; $T$U send-keys -t 0 x Enter", "$X d; for t in a b; do echo \"$t $(wc -l < $t)b c\"; done",
                     "$X sub; echo \"$(ls)b c\" \"$(date)d e\""):
            with self.subTest(line=line):
                self.assertEqual([d for _, d in self.found(line) if "too many folders" in d], [])

    def test_a_name_left_out_would_have_said_nothing(self):
        lines = [f"$(which a) {v} x" for v in sorted({v for verbs in g._OWN_VERBS.values() for v in verbs})]
        lines += ["$(a) --user enable u", "$(a) -n restart ssh", "$(a) 'up'load dist/a", "$(a) \"de\"ploy", "$(a) de\\ploy", "$(a) $'\\x75pload' a", "$(a) {push,x} a",
                  "V=upload; $(a) $V a", "$(a) ${V:-upload} a", "$(a) `echo push` a", "$(a) $(echo push) a", "$(a) pus? a", "$(a) x; push y", "$(a)pload a", "$(a) u\\\npload a",
                  "$(a) apply -auto-approve", "$(a) releases:rollback", "$(a) isk off", "$(a) luksFormat /dev/x", "echo $(a) push | sh", "cd sub; $(a) destroy"]
        for line in lines:
            with self.subTest(line=line):
                got = self.found(line)
                with mock.patch.object(g, "_guessed_names", lambda words: g._COMPUTED_AS):
                    self.assertEqual(got, self.found(line))

    def test_the_names_left_out_have_no_rule_but_their_verbs(self):
        """a new rule for helm or systemctl takes the name out of _OWN_VERBS, or its words go in"""
        with open(g.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        where = {n: set() for n in g._OWN_VERBS}
        for top in tree.body:
            told = {id(n.body[0].value) for n in ast.walk(top) if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and isinstance(n.body[0], ast.Expr)}
            for c in ast.walk(top):
                if isinstance(c, ast.Constant) and isinstance(c.value, str) and id(c) not in told:
                    for n in set(re.split(r"[^\w-]+", c.value)) & set(where):
                        where[n].add(getattr(top, "name", "") or ast.unparse(getattr(top, "targets", [top])[0]))
        rules = {n: at - {"_PUBLISH", "_OWN_VERBS", "_guessed_names", "_RELEASES"} for n, at in where.items()}  # _RELEASES: asked of what _check_publish found
        self.assertEqual(rules, {**{n: set() for n in where}, "cryptsetup": {"_COMPUTED_AS", "_check_system"},
                                 "systemctl": {"_COMPUTED_AS", "_check_system", "_check_once"}})  # in _check_once: a message only


class EnvScanOncePerWalk(GuardCase):  # T-5754: the state check scanned the environment once per command (19 ms of 80 ms)
    def test_the_environment_is_scanned_once_per_walk_not_per_command(self):
        class Env(dict):
            scans = 0

            def __iter__(self):
                Env.scans += 1
                return super().__iter__()

        text = "".join(f"echo {i}\n" for i in range(60))  # 60 commands in one walk
        with mock.patch.object(g.os, "environ", Env(os.environ)):
            self.assertEqual(g.state_env_run(text, cwd=self.repo), [])
        self.assertLess(Env.scans, 10, f"{Env.scans} environment scans for 60 commands")


class GuardPrefilter(GuardCase):  # T-5754: a 100 KB script run by its path cost about 110 ms on every call
    def test_a_script_run_again_unchanged_is_neither_parsed_nor_read_again(self):
        import ast
        rows = {"big.py": "#!/usr/bin/env python3\nimport os\n" + "def f(x):\n    return os.path.join(x, 'a')\n\n" * 2300,
                "big.sh": "#!/bin/sh\n" + 'echo "step" >&2\nls "$1"\n\n' * 4200}
        for name, text in rows.items():
            path = os.path.join(self.repo, name)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            os.chmod(path, 0o755)
            self.addCleanup(os.remove, path)
            self.assertGreater(len(text), 90 * 1024)
            for _ in range(3):  # each reading of the text is kept by a run of its own when one alone takes the time of a call
                self.assertIsNone(self.bash(path, cwd=self.repo))
            with mock.patch.object(ast, "parse", side_effect=AssertionError("parsed again")), \
                    mock.patch.object(g, "_check_script", side_effect=AssertionError("read again")):
                self.assertIsNone(self.bash(path, cwd=self.repo))
            with open(path, "a", encoding="utf-8") as f:
                f.write("import os; os.system('rm -rf ~/Documents')\n" if name.endswith("py") else "rm -rf ~/Documents\n")
            self.assertIsNotNone(self.bash(path, cwd=self.repo))  # one changed byte, and it is read again

    def test_the_search_path_is_cut_once_for_a_copy_not_once_for_each_file_made_before_it(self):
        class Dir(str):
            cuts = 0

            def split(self, *a):
                Dir.cuts += 1
                return super().split(*a)

        class Path(str):
            def split(self, *a):
                return [Dir(d) for d in super().split(*a)]
        lands = [g._Landing(None, f"b{i}", "host", True, True) for i in range(200)]
        with mock.patch.dict(g._FS_MEMO, {("tool", "cp", Path("/usr/bin:/bin")): "/usr/bin/cp"}), \
                mock.patch.object(g.os, "environ", {"PATH": Path("/usr/bin:/bin")}):
            self.assertTrue(g._own_tool([], ["cp"], "cp", [], "cp a b", lands, False))
        self.assertLessEqual(Dir.cuts, 4)



class RunnerKept(GuardCase):
    """T-16010: every hook call is a process of its own, and each one that judged `python3 plugin/tests/run.py` in a lane read the whole
    runner as Python again, a second of CPU. What the runner's text says is kept with the scripts' verdicts."""
    PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    CHILD = ("import json, os, sys, time\nsys.path.insert(0, sys.argv[1])\nimport fmguard as g\n"
             "top, home, fhome, cmd = sys.argv[2:6]\nstate = os.path.join(fhome, 'state')\n"
             "ctx = g.Ctx(cwd=top, project_root=top, home=home, foreman_home=fhome, state_dir=state, scratch=['/tmp'])\n"
             "t = time.process_time()\nnames = list(g.state_env_run(cmd, top, state))\ngot = g.check('Bash', {'command': cmd}, ctx)\n"
             "print(json.dumps([got.category if got else '', names, time.process_time() - t]))\n")

    def setUp(self):
        super().setUp()
        self.state = tempfile.mkdtemp(prefix="runner-kept-")
        self.addCleanup(shutil.rmtree, self.state, True)
        self.store = os.path.join(self.state, g._KEPT_FILE)
        for patch in (mock.patch.object(g, "_KEEP_IN", [self.store]), mock.patch.object(g, "_PURE", {})):
            patch.start()
            self.addCleanup(patch.stop)
        self.runner = os.path.join(self.state, "run.py")
        shutil.copy(os.path.join(self.PLUGIN, "tests", "run.py"), self.runner)

    def read(self, kept):
        """_plain_runner's answer in a process that remembers nothing, and whether it came from the store."""
        g._PURE.clear()
        with mock.patch.object(g, "_plain_text", wraps=g._plain_text) as asked:
            got = g._plain_runner(self.runner)
        self.assertEqual(asked.call_count, 0 if kept else 1)
        return got

    def test_the_second_call_that_runs_the_tests_costs_under_a_tenth_of_a_second(self):
        home = os.path.join(self.state, "fhome")
        os.makedirs(os.path.join(home, "state"))
        costs = []
        for _ in range(3):
            r = subprocess.run([sys.executable, "-c", self.CHILD, os.path.join(self.PLUGIN, "lib"), os.path.dirname(self.PLUGIN), self.home,
                                home, "python3 plugin/tests/run.py test_replay"], capture_output=True, text=True,
                               timeout=120 * busy_factor(), env=dict(os.environ, HOME=self.home))
            self.assertEqual(r.returncode, 0, r.stderr)
            category, names, cost = json.loads(r.stdout)
            self.assertEqual((category, names), ("", []))
            costs.append(cost)
        self.assertLess(min(costs[1:]), 0.1 * cpu_scale(), costs)

    def test_an_edit_of_the_runner_is_read_anew_and_each_answer_is_kept(self):
        self.assertTrue(self.read(kept=False))
        self.assertTrue(self.read(kept=True))
        with open(self.runner, "a", encoding="utf-8") as f:
            f.write("\nos.environ['HOME'] = '/x'\n")
        self.assertFalse(self.read(kept=False), "a runner that moves the home")
        self.assertFalse(self.read(kept=True))

    def test_an_edit_of_the_guard_or_another_python_is_read_anew(self):
        self.read(kept=False)
        with mock.patch.object(g, "_OWN_DIGEST", ["another guard"]):
            self.read(kept=False)
        with mock.patch.object(g.sys, "version", "3.99"):
            self.read(kept=False)
        self.read(kept=True)

    def test_an_answer_that_cannot_be_read_back_is_read_anew(self):
        self.read(kept=False)
        with open(self.store, encoding="utf-8") as f:
            entries = json.load(f)
        for text in ("{", "[]", json.dumps({k: dict(v, f="x") for k, v in entries.items()}), json.dumps({k: [] for k in entries})):
            with open(self.store, "w", encoding="utf-8") as f:
                f.write(text)
            self.assertTrue(self.read(kept=False), text[:40])
        self.assertTrue(self.read(kept=True))

    def test_without_a_state_folder_nothing_is_kept_and_none_is_made(self):
        for store in ("", os.path.join(self.state, "gone", g._KEPT_FILE)):
            with mock.patch.object(g, "_KEEP_IN", [store]):
                self.read(kept=False)
                self.read(kept=False)
        self.assertEqual(sorted(os.listdir(self.state)), ["run.py"])

    def test_what_took_long_to_read_outlives_two_hundred_small_ones(self):
        def put(name, took):
            g._cache_store(self.store, name, {"p": self.runner, "f": [], "u": None, "at": len(names), "t": took})
            names.append(name)
        names = []
        for i in range(3):
            put(f"slow{i}", 2.0)
        for i in range(g._CACHE_MAX + 20):
            put(f"fast{i}", 0.01)
        left = g._cache_load(self.store)
        self.assertEqual(len(left), g._CACHE_MAX)
        self.assertLessEqual({"slow0", "slow1", "slow2", names[-1]}, set(left))
        for i in range(g._CACHE_MAX):  # and slow ones do not fill the store: the newest small ones keep their half
            put(f"later{i}", 2.0)
        put("small", 0.01)
        left = g._cache_load(self.store)
        self.assertEqual(len(left), g._CACHE_MAX)
        self.assertIn("small", left)
