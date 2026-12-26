"""T-5084 (child of T-4308, live at once and proved behind): what a live-mode train runs in front of a fast-forward.
The mode switch, the split of the configured checks into front and behind, a lane's own green check, and the tests
both a lane and trunk reach since their merge-base. Reading only: the train (T-5090) is what acts on the answers."""
import hashlib
import os

from sampo import cli
from sampo import core as c


def mode(p):
    """'live' or 'gated': meta train_mode=live, unless FOREMAN_FULL_GATE is non-empty and not "0" (T-7037: the rule
    train.live_mode applies) forces gated. A project that never set it is gated: this answers by T-5444's rule
    (train.live_mode), not by a copy of it."""
    from sampo import train
    return "live" if train.live_mode(p) else "gated"


def split(checks, meta):
    """(front, behind) of the configured `checks`, each in configured order: front is the suite (the check the affected
    template's runner is, which the train narrows to named tests) and the meta front_checks (one command or a list); a
    front check that isn't configured runs in front too, after them. behind is every other check. With no suite among the
    checks the front is only the front_checks (none when unset) and every other check goes behind (T-7037: a project with
    no affected template keeps its rest behind the front gate, in configured order)."""
    extra = meta.get("front_checks") or []
    extra = [extra] if isinstance(extra, str) else list(dict.fromkeys(extra))
    suite = cli.suite_gate(meta.get("path") or os.curdir, meta.get("affected") or "", checks)
    wanted = set(extra) | {suite} if suite else set(extra)
    front = [x for x in checks if x in wanted] + [x for x in extra if x not in checks]
    return front, [x for x in checks if x not in wanted]


def front_key(command):
    """Store no shell text in the supplemental receipt. This key only identifies a check."""
    return hashlib.sha256(command.encode("utf-8", "surrogateescape")).hexdigest()


def own_green(brief, tip):
    """Whether the lane's own check is green at exactly this tip."""
    m = brief.meta
    return bool(tip) and m.get("check_state") == "green" and m.get("check_tip") == tip


def interaction(p, main, base, tip):
    """The sorted tests that cli.affected picks both for the lane (merge-base to `tip`) and for trunk (merge-base to
    `base`): what neither side's own run proved together. `p`'s tree is the one read, so pass the merged tree to see
    both sides' new tests; git runs in `main`. Another runner's tests (meta affected_by) are its own check's. Raises
    cli.UsageError when git fails or no affected command is set: the caller then runs the suite, never nothing."""
    since = _git(main, "merge-base", base, tip).strip()
    lane, trunk = (_git(main, "diff", "--name-only", "--no-renames", "-z", since, end).split("\0")[:-1]
                   for end in (tip, base))
    ours, theirs = (set(cli.affected(p, since=since, only=files)[1]) for files in (lane, trunk))
    other = tuple(c.read_meta(p).get("affected_by") or ())
    return sorted(t for t in ours & theirs if not t.endswith(other))


def selected(p, main, base, lanes, reached):
    """One lane map per tip and one trunk map per distinct fork. None asks for the whole suite."""
    import collections
    overlap, trunk, wanted = collections.Counter(), {}, set()
    for b, tip in lanes:
        ours = reached[b.id]
        if ours is None:
            return None
        overlap.update(ours)
        if not own_green(b, tip):
            wanted.update(ours)
            continue
        try:
            fork = _git(main, "merge-base", base, tip).strip()
            if not c.full_sha(fork):
                return None
            if fork not in trunk:
                changed = _git(main, "diff", "--name-only", "--no-renames", "-z", fork, base).split("\0")[:-1]
                trunk[fork] = set(cli.affected(p, since=fork, only=changed)[1]) if changed else set()
            wanted.update(trunk[fork].intersection(ours))
        except (OSError, ValueError, cli.UsageError, c.PolicyError):
            return None
    return sorted(wanted | {t for t, n in overlap.items() if n > 1})


def _git(main, *args):
    r = c._git(main, *args, timeout=30, proc=True)
    if r.returncode:
        raise cli.UsageError(f"git {args[0]} failed in {main}: {r.stderr.strip()[:200] or f'exit {r.returncode}'}")
    return r.stdout
