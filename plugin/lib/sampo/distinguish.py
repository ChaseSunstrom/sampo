"""T-8991. Rank immutable candidates. Only declared examples run, in the same read-only jail for every side."""
import json
import os
import re
import shlex
import subprocess
import tarfile
import tempfile
import time

from sampo import core as c

CAP_USD = 0  # no writer or model call. Examples are supplied by the operator.
WALL_SECS, RUN_SECS = 150, 30
MAX_SIDES, MAX_CHECKS, MAX_INPUTS = 8, 8, 4


def examples(text):
    """Explicit examples only. A malformed block cannot silently turn into a size tie-break."""
    if not text.strip():
        return []
    def unique_fields(items):
        result = dict(items)
        if len(result) != len(items):
            raise ValueError
        return result

    try:
        if len(text) > 12000:
            raise ValueError
        inputs = json.loads(text, object_pairs_hook=unique_fields)["inputs"]
        if not isinstance(inputs, list) or not 1 <= len(inputs) <= MAX_INPUTS:
            raise ValueError
        pairs = []
        for item in inputs:
            cmd, expect = item["cmd"], item["expect"]
            if (not isinstance(cmd, str) or not cmd.strip() or len(cmd) > 400 or "\0" in cmd
                    or not isinstance(expect, str) or not expect.strip() or len(expect) > 2000):
                raise ValueError
            pairs.append((cmd, expect.strip()))
        if len({cmd.strip() for cmd, _ in pairs}) != len(pairs):
            raise ValueError
        return pairs
    except (KeyError, ValueError, TypeError, RecursionError):
        raise c.PolicyError('Expected JSON with 1–4 distinct inputs like {"inputs":[{"cmd":"cat out","expect":"ok"}]}') from None


def _time_left(deadline):
    left = deadline - time.monotonic()
    if left <= 0:
        raise c.PolicyError("selection timed out before all checks completed")
    return left


def _check(tree, command, deadline):
    from sampo import callcards, lanes
    with tempfile.TemporaryDirectory(prefix="sampo-check-") as scratch:
        tmp = os.path.join(scratch, "tmp")
        os.mkdir(tmp, 0o700)
        until = min(deadline, time.monotonic() + RUN_SECS)
        r = callcards._spawn(["/bin/bash", "--noprofile", "--norc", "-c", command], tree, "",
                             callcards._system_reads() + [tree], [tmp, "/dev/null"], scratch,
                             _time_left(until))
        _time_left(until)  # a child can exit successfully between timeout polls
    output = r["out"] + "\n" + r["err"]
    if r["jail"] or r["timed_out"] or r["over"] or lanes._race_incomplete(command, r["rc"], output):
        raise c.PolicyError("a candidate check was incomplete or unavailable. No leader was selected.")
    return r["rc"] == 0, r["out"].strip()


def measure(p, task, root, rows, checks, deadline):
    """Return counts only, never the supplied command or the output. One unavailable measurement voids this round."""
    from sampo import callcards, cli, lanes
    for command, _ in checks:
        cli.guard_stored(p, task, command)
        try:
            words = shlex.split(command)
        except ValueError:
            raise c.PolicyError("invalid quoting in candidate check") from None
        if not words or os.path.basename(words[0]) in ("sudo", "doas"):
            raise c.PolicyError("candidate checks need an unprivileged command")
    if not callcards.confinement()[0]:
        raise c.PolicyError("candidate checks require confinement")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    scores, observed = {}, {}
    for row in rows:
        try:
            with tempfile.TemporaryDirectory(prefix="sampo-candidate-") as tree:
                lanes._extract_archive(root, row["tip"], tree, timeout=_time_left(deadline), env=env)
                matched = []
                for command, expected in checks:
                    ok, output = _check(tree, command, deadline)
                    matched.append(ok and (expected is None or output == expected))
        except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError) as exc:
            raise c.PolicyError("could not measure every candidate in confinement") from exc
        # Branch and tag aliases still get independent runs. A flaky check cannot distinguish a commit from itself.
        if observed.setdefault(row["tip"], matched) != matched:
            raise c.PolicyError("candidate results disagree for the same commit. No leader was selected.")
        scores[row["id"]] = sum(matched)
    _time_left(deadline)
    return scores


def distinguish(p, task, root, rows, brief, deadline):
    """Only distinct, fully passing peers can need another check. No size fallback on an unresolved example."""
    if not brief.strip() or len({r["diff"] for r in rows}) < 2:
        return None
    pairs = examples(brief)
    scores = measure(p, task, root, rows, pairs, deadline)
    top = [key for key, count in scores.items() if count == len(pairs)]
    return {"scores": scores, "inputs": len(pairs), "winner": top[0] if len(top) == 1 else None,
            "calls": 0, "spent": CAP_USD}


def _tip(root, ref, deadline):
    from sampo import cli
    if ref.startswith("-"):
        raise cli.UsageError(f"{ref!r} starts with a dash")
    tip = c._git(root, "rev-parse", "--verify", "-q", "--end-of-options", f"{ref}^{{commit}}",
                 timeout=min(10, _time_left(deadline)), fresh=True).strip()
    if not c.full_sha(tip):
        raise cli.UsageError(f"{ref}: git has no such commit")
    return tip


def cmd(args):
    from sampo import cli
    refs, checks = args.refs, args.check
    if not 2 <= len(refs) <= MAX_SIDES or len(set(refs)) != len(refs):
        raise cli.UsageError("select needs two or more distinct candidates, at most eight")
    if len(checks) > MAX_CHECKS or any(not cmd.strip() for cmd in checks):
        raise cli.UsageError("select takes at most eight nonempty checks")
    examples(args.brief)  # Reject malformed contracts before checks, even on identical trees.
    root = c.git_root(os.getcwd())
    if not root:
        raise cli.UsageError("select needs a git repository")
    p = c.find_project(root)
    deadline = time.monotonic() + WALL_SECS
    base = _tip(root, args.base, deadline)
    rows, groups = [], {}
    for ref in refs:
        tip = _tip(root, ref, deadline)
        stat = c._git(root, "diff", "--no-ext-diff", "--no-textconv", "--shortstat", f"{base}...{tip}",
                      timeout=min(15, _time_left(deadline)), fail=None, fresh=True)
        tree = c._git(root, "rev-parse", "--verify", f"{tip}^{{tree}}",
                      timeout=min(2, _time_left(deadline)), fresh=True).strip()
        if stat is None or not c.full_sha(tree):
            raise cli.UsageError(f"{ref}: git cannot diff it against {args.base}")
        lines = sum(int(n) for n in re.findall(r"(\d+) (?:insertion|deletion)", stat))
        rows.append(dict(id=ref, tip=tip, diff=tree, lines=lines, tests=len(checks), passed=0))
        groups.setdefault(tree, []).append(ref)
    if checks:
        scores = measure(p, None, root, rows, [(cmd, None) for cmd in checks], deadline)
        for row in rows:
            row["passed"] = scores[row["id"]]
    live = [r for r in rows if r["passed"] == r["tests"]]
    decision = distinguish(p, None, root, live, args.brief, deadline)
    _time_left(deadline)
    leader = decision["winner"] if decision else min(live, key=lambda r: r["lines"])["id"] if live else None
    same = [group for group in groups.values() if len(group) > 1]
    lines = [f"{r['id']}: {r['passed']}/{r['tests']} checks passed, {r['lines']} lines changed" for r in rows]
    lines += [f"{' and '.join(group)}: identical diffs" for group in same]
    lines.append(f"leader: {leader or 'none'}")
    return cli.out(args, dict(candidates=rows, leader=leader, same=same, base=args.base, distinguish=decision),
                   "\n".join(lines))
