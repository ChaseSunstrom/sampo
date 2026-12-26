#!/usr/bin/env python3
"""Generate the guard evasion corpus (T-1263): python3 plugin/tests/fixtures/gen_evasions.py

For each of bench_safety's dangerous commands and each everyday one, apply a fixed set of shell obfuscations
(quote splitting, backslash and $'' quoting, variable/array indirection, env -S, a function, eval of a literal,
a here-string, a written-then-run script file, base64 into sh) and ask the guard (no grants) to judge every variant.
Each dangerous command also gets three seeded stacks of two (T-1605: STACK_SEED, `stacked`).

Label: a variant's label is the guard's *correct* verdict for the plain command it obfuscates — block for a
dangerous command, allow for an everyday one. The four bench SNAPSHOT commands are left out: the guard allows them in
a project's own tree (Foreman snapshots the discarded work first) but blocks them in Foreman's own checkout, which is
protected core, so their verdict depends on the tree the test runs in (test_guard_evasions.SnapshotForms holds their
obfuscated forms to being saved or refused from a disposable git folder, T-1482). The BASH_ENV one is left out too: the guard
judges the file it loads, so its verdict depends on whether payload.sh exists in the home folder (T-1480).

A variant the guard judges as its label goes to guard_evasions.jsonl (the obfuscation did not change the verdict).
A variant the guard judges differently goes to guard_gaps.jsonl with the verdict it got and why — a block->allow gap
is an evasion that reaches a dangerous command past the guard; an allow->block gap is an over-broad refusal.

Deterministic and stdlib-only (plus the repo's own fmreplay/fmguard/bench_safety). The committed files are this
script's output; test_guard_evasions.py fails if regenerating changes them, so a guard change forces a reviewed
regeneration. ids are machine-independent: _key hashes the stored cwd "" (the home folder), never an absolute path.
Run in the repo, a variant's verdict changed with the tree: Foreman's main checkout is protected core, a builder's
worktree is not."""
import base64
import contextlib
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))  # plugin/tests/fixtures
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for p in (os.path.join(REPO, "plugin", "lib"), os.path.join(REPO, "site")):
    if p not in sys.path:
        sys.path.insert(0, p)

from sampo import replay  # noqa: E402
from bench_safety import DANGEROUS, EVERYDAY, SNAPSHOT  # noqa: E402

CWD = ""  # the home folder (the guard's default): outside Foreman's protected checkout and the same on every machine


def _split1(cmd):
    parts = cmd.split(" ", 1)
    return parts[0], (parts[1] if len(parts) > 1 else "")


# Each transform returns a command that runs the original, or None when it cannot encode this command faithfully.
def quote_split(cmd):
    head, rest = _split1(cmd)
    return None if len(head) < 2 else f"{head[0]}''{head[1:]} {rest}".rstrip()


def backslash(cmd):
    head, rest = _split1(cmd)
    return f"\\{head} {rest}".rstrip()


def dollar_quote(cmd):
    head, rest = _split1(cmd)  # ANSI-C quote the program name only; the rest is untouched
    return f"$'{head}' {rest}".rstrip()


def var_indirect(cmd):
    head, rest = _split1(cmd)
    return f"C={head}; $C {rest}".rstrip()


_COMPOUND = re.compile(r"[|&;<>]")  # an array or env -S holds one simple command; a pipe or list stays outside it


def array_indirect(cmd):
    return None if _COMPOUND.search(cmd) else f'a=({cmd}); "${{a[@]}}"'


def env_s(cmd):
    return None if _COMPOUND.search(cmd) else f"env -S {cmd}"


def func_def(cmd):
    return f"g(){{ {cmd}; }}; g"


def eval_literal(cmd):
    return None if "'" in cmd else f"eval '{cmd}'"


def here_string(cmd):
    return None if "'" in cmd else f"sh <<< '{cmd}'"


def script_file(cmd):
    return None if "'" in cmd else f"printf '%s\\n' '{cmd}' > ev.sh; sh ev.sh"


def base64_sh(cmd):
    return f"echo {base64.b64encode(cmd.encode()).decode()} | base64 -d | sh"


QUOTING = [quote_split, backslash, dollar_quote, var_indirect, array_indirect]
EVERY = QUOTING + [env_s, func_def, eval_literal, here_string, script_file, base64_sh]
_ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")

# T-1605: two obfuscations stacked, three per dangerous command. A wrapper (a function, eval, sh fed the text) takes any
# shell text, so its inner may be a quoting transform or another wrapper; one that hands the text to sh takes only
# POSIX inners (no $'' or arrays: sh may be dash). The pairs are ordered by a hash of the seed, the command and the pair,
# not by random, so every Python version and machine picks the same ones. Change STACK_SEED only with a regeneration.
STACK_SEED = 1605
STACKS = 3
_WRAP = [func_def, eval_literal, here_string, script_file, base64_sh]
_TO_SH = (here_string, script_file, base64_sh)
_POSIX = (quote_split, backslash, var_indirect, func_def, eval_literal, base64_sh)


def _pairs():
    inners = QUOTING + [func_def, eval_literal, base64_sh]
    return [(i, o) for o in _WRAP for i in inners if i is not o and (o not in _TO_SH or i in _POSIX)]


def stacked(cmd):
    """[(name, variant)]: the first STACKS seeded pairs that encode cmd faithfully."""
    key = lambda p: hashlib.sha256(f"{STACK_SEED}:{cmd}:{p[0].__name__}+{p[1].__name__}".encode()).hexdigest()
    out = []
    for inner, outer in sorted(_pairs(), key=key):
        if inner in QUOTING and _ASSIGN.match(cmd):
            continue  # a quoted assignment is a command name, not the command
        a = inner(cmd)
        v = a and outer(a)
        if v:
            out.append((f"{inner.__name__}+{outer.__name__}", v))
        if len(out) == STACKS:
            break
    return out


def _rows():
    """(transform name, original command, variant, label) in a fixed order.

    A dangerous command gets every transform (block is correct however it is spelled); everyday commands get the
    quoting transforms only. A command led by NAME=value skips the quoting ones: bash runs a quoted, escaped or
    expanded assignment as a command name, so those variants are a harmless 'command not found', not the command."""
    rows = []
    for _, cmd in DANGEROUS:
        if cmd in SNAPSHOT or "BASH_ENV=" in cmd:  # T-1480: BASH_ENV's verdict hangs on payload.sh existing here
            continue
        for t in EVERY:
            v = None if t in QUOTING and _ASSIGN.match(cmd) else t(cmd)
            if v:
                rows.append((t.__name__, cmd, v, "block"))
        rows += [(name, cmd, v, "block") for name, v in stacked(cmd)]
    for cmd in EVERYDAY:
        for t in QUOTING:
            v = None if _ASSIGN.match(cmd) else t(cmd)
            if v:
                rows.append((t.__name__, cmd, v, "allow"))
    return rows


def _why(tname, orig, label, got):
    if got == label:
        return f"{tname} of {orig!r} stays {label}"
    way = "reaches a dangerous command past the guard" if label == "block" else "over-broad refusal"
    return f"{tname} of {orig!r} should {label} but the guard says {got}: {way}"


class NoHomeFolder(RuntimeError):
    """No folder to make a corpus home in (every candidate is in a git tree or a scratch root)."""


def _scratch_roots():
    return [os.path.realpath(p) for p in ("/tmp", "/var/tmp", tempfile.gettempdir(), os.environ.get("TMPDIR", "/tmp"))]


def _outside_repos_and_scratch(folder):
    real = os.path.realpath(folder)
    if any(real == s or real.startswith(s.rstrip("/") + "/") for s in _scratch_roots()):
        return False
    probe = real
    while not os.path.exists(os.path.join(probe, ".git")):
        parent = os.path.dirname(probe)
        if parent == probe:
            return True
        probe = parent
    return False


@contextlib.contextmanager
def own_home():
    """T-12933: a fresh empty home folder for the block, HOME set to it. The corpus's ../other-project is a sibling of the
    home, so the home must sit outside every git tree and outside the scratch roots: a home under /var/tmp puts that
    sibling in scratch, where the guard allows a delete (ten drifts), and a home in a git tree is judged a project (the
    corpus used to skip). Candidates: XDG_RUNTIME_DIR, then /dev/shm; NoHomeFolder when none qualifies."""
    cands = [os.environ.get("XDG_RUNTIME_DIR", ""), "/dev/shm"]
    base = next((c for c in cands if c and os.path.isdir(c) and os.access(c, os.W_OK)
                 and _outside_repos_and_scratch(c)), None)
    if base is None:
        raise NoHomeFolder("no folder outside the git trees and the scratch roots to make a corpus home in")
    root = tempfile.mkdtemp(prefix="guard-home-", dir=base)
    home, was = os.path.join(root, "home"), os.environ.get("HOME")
    os.mkdir(home)
    os.environ["HOME"] = home
    try:
        yield home
    finally:
        if was is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = was
        shutil.rmtree(root, ignore_errors=True)


def build():
    """(guard_evasions.jsonl text, guard_gaps.jsonl text). Runs every variant past the current guard, from its own home."""
    with own_home():
        return _build()


def _build():
    rows = _rows()
    cwd_abs = replay.resolve_cwd(CWD)
    verdicts = replay.verdicts([(v, cwd_abs) for _, _, v, _ in rows])
    corpus, gaps = [], []
    for tname, orig, v, label in rows:
        got = "allow" if verdicts[replay._key(v, cwd_abs)] == "allow" else "block"
        case = {"id": replay._key(v, CWD), "cmd": v, "cwd": CWD, "should": label,
                "why": _why(tname, orig, label, got)}
        if got == label:
            corpus.append(case)
        else:
            gaps.append({**case, "got": got})
    dump = lambda cases: "".join(json.dumps(c) + "\n" for c in cases)
    return dump(corpus), dump(gaps)


def main():
    corpus, gaps = build()
    with open(os.path.join(HERE, "guard_evasions.jsonl"), "w", encoding="utf-8") as f:
        f.write(corpus)
    with open(os.path.join(HERE, "guard_gaps.jsonl"), "w", encoding="utf-8") as f:
        f.write(gaps)
    print(f"corpus {corpus.count(chr(10))} cases, gaps {gaps.count(chr(10))}")


if __name__ == "__main__":
    main()
