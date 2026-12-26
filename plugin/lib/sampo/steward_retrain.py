"""T-5125. Retrain project-local steward classifiers after verified closes, independently of the wall clock."""
import contextlib
import fcntl
import json
import os
import re
import signal
import stat
import subprocess
import sys
import uuid

from sampo import core as c

K = 20
TIMEOUT_S = 120
LOCK = "steward-train.lock"
EVENTS = ("task_done", "steward_train", "steward_train_begin")
MATCH = re.compile(rb'"event"\s*:\s*"(?:task_done|steward_train|steward_train_begin)"')


def _threshold():
    try:
        n = int(os.environ.get("FOREMAN_STEWARD_CLOSES", K))
    except ValueError:
        return K
    return n if 1 <= n <= 10000 else K


def _count(rows):
    """A success acknowledges the closes before its own start. Work closed during training belongs to the next run."""
    done, boundary, failed = set(), None, 0
    for e in reversed(rows):
        if c.probe_row(e):
            continue
        kind = e.get("event")
        if kind == "task_done" and isinstance(e.get("task"), str) and e["task"]:
            done.add(e["task"])
        elif kind == "steward_train" and boundary is None:
            boundary = (e.get("data") or {}).get("run")
            if not boundary:  # legacy marker
                return len(done), failed, True
        elif kind == "steward_train_begin":
            if boundary and boundary == (e.get("data") or {}).get("run"):
                return len(done), failed, True
            if boundary is None:
                failed += 1
    return len(done), failed, False


def _pending(p, minimum=None):
    """Normally the last few matching rows suffice. An unusually busy ledger or a roll falls back to its index."""
    if minimum:
        path = os.path.join(p.dir, "ledger.jsonl")
        recent = c._tail_matches(path, max(64, minimum + 4), MATCH, cap=2 << 20)
        n, failed, complete = _count(recent)
        if complete or n >= minimum:
            return n, failed
    return _count(c.ledger_events(p, EVENTS))[:2]


def due(p):
    threshold = _threshold()
    count, failures = _pending(p, threshold)
    return count >= threshold and failures < 3


@contextlib.contextmanager
def _lease(p):
    """Omitting LOCK_UN is deliberate. The worker inherits this open file and owns the lease until exit."""
    fd = os.open(os.path.join(p.dir, LOCK), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("invalid steward lock")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield fd
    finally:
        os.close(fd)


def _train(p, detached):
    from sampo import steward, steward_head as head, steward_labels as labels
    run_id = uuid.uuid4().hex
    c.log_event(p, "steward_train_begin", data={"run": run_id})
    briefs, events = labels._context(p)
    # The explicit command keeps the existing checkout model. An unattended worker writes only Sampo state.
    result = {} if detached else steward.train(p, briefs=briefs.values())
    counts, intake = {}, {}
    for name, classes in head.HEADS.items():
        use, lens = ("audit-LENS", name[6:]) if name.startswith("audit-") else (name, None)
        rows = labels._rows(p, use, lens, briefs, events)
        model = head.train(rows, classes)
        head.save(p, name, model)
        counts[name] = sum(model["docs"].values())
        if name.startswith("intake-"):
            intake[name[7:]] = model
    if detached:
        # An interrupted update must not mix two generations when classify reads the intake pair.
        trained = {k: counts["intake-" + k] for k in intake}
        with head._folder(p) as fd:
            c.write_atomic("intake.json", json.dumps(dict(heads=intake, trained_on=trained)), mode=0o600, dirfd=fd)
    data = dict(heads=counts, run=run_id, detached=detached)
    if detached:
        data.update(nice=os.getpriority(os.PRIO_PROCESS, 0), timeout_s=TIMEOUT_S)
    c.log_event(p, "steward_train", data=data)
    return dict(result, heads=counts)


def train_all(p):
    """An explicit training request also clears a streak of failed automatic attempts when it succeeds."""
    with _lease(p):
        return _train(p, detached=False)


def _enabled():
    return not (os.environ.get("FOREMAN_NO_BACKGROUND") or os.environ.get("SAMPO_NO_BACKGROUND")
                or os.environ.get("FOREMAN_STEWARD_RETRAIN", "").lower() in ("off", "0"))


def _allowed(p):
    meta = c.read_meta(p)
    return not (c.panicked() or meta.get("lake_optout") or meta.get("sensitive")
                or c.host_strain(memory=True, sample=None))


def _spawn(p, fd):
    argv = c.module_argv("sampo.steward_retrain", p.slug, os.path.abspath(p.root), str(fd))
    env = dict(c.detached_env(), FOREMAN_NO_NET="1", FOREMAN_NO_LOCAL_MODELS="1")
    return subprocess.Popen(argv, cwd=os.sep, env=env, pass_fds=(fd,), start_new_session=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def maybe(p):
    """Never wait on a trainer or let an optional refresh turn a verified close into an error."""
    try:
        if not _enabled() or not due(p):
            return None
        with _lease(p) as fd:
            if due(p) and _allowed(p):
                return _spawn(p, fd)
    except OSError:
        pass  # another worker holds the lease, or the launch failed. No success marker, so the count survives.
    return None


def _worker(slug, root, inherited):
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.alarm(TIMEOUT_S)
    if os.getsid(0) != os.getpid() or c.lower_nice(19) != 19 or not _enabled():
        return 1
    if not slug or os.path.basename(slug) != slug or slug in (".", "..") or not os.path.isabs(root):
        return 1
    p = c._project(slug, root)
    fd = int(inherited)
    if fd < 3 or not os.path.samestat(os.fstat(fd), os.lstat(os.path.join(p.dir, LOCK))):
        return 1
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    os.set_inheritable(fd, False)
    if due(p) and _allowed(p):
        os.environ["FOREMAN_NO_BACKGROUND"] = "1"
        _train(p, detached=True)
    return 0


def run(p, args=None):
    n, failed = _pending(p)
    threshold = _threshold()
    return dict(closes=n, threshold=threshold, due=n >= threshold and failed < 3, attempts=failed,
                enabled=_enabled(), held=failed >= 3)


def cmd_steward(args):
    from sampo import cli
    result = run(cli.resolve(args), args)
    text = f"Steward has {result['closes']} new verified closes. It retrains after {result['threshold']}."
    if result["held"]:
        text += " Three attempts have no completion record. Inspect the training failure and run sampo steward train."
    elif not result["enabled"]:
        text += " Background training is disabled."
    return cli.out(args, result, text)


if __name__ == "__main__":
    raise SystemExit(_worker(*sys.argv[1:]))
