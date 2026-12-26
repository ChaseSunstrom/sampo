"""T-5124 (slice of T-4315, the steward): the shared model. `sampo steward train --shared` trains each steward head (type,
tier) over every project on this machine that the training lake keeps (lake.collect's rule: a sensitive project, judged by
meta or by its real path, an opted-out one (meta lake_optout) and a fixture, bench or exam folder never enter) and writes
one model into the machine state folder, steward-shared.json, never into a repo. steward.classify blends it in: a project
with no finished tasks answers from it at once, and one with history leans on its own rows by the share n / (n + K), the
machine's model taking the rest. The weights are hashed word counts, never a title. A missing or malformed file reads as
no shared model. Models advise: nothing here gates a close or a merge."""
import json
import os
import tempfile

from sampo import core as c

NAME = "steward-shared.json"


def path():
    """The shared model's file: in the machine state folder, beside every project's state, never inside a repo."""
    return os.path.join(c.state_dir(), NAME)


def share(n):
    """The weight of a project's own rows once n finished tasks are learned: n / (n + K), 0 with none (K: steward.K)."""
    from sampo import steward
    n = max(0, int(n))
    return n / (n + steward.K)


def load():
    """The shared model, or None when there is none or it is unreadable (bad JSON, a negative count, an unknown label)."""
    from sampo import steward
    try:
        model = steward._read_model(path())
    except (OSError, ValueError, RecursionError):
        return None
    return model if steward._valid(model) else None


def kept(projects=None):
    """The (project, real path) pairs the shared model may learn from: the lake's rule, sensitive and opted-out left out."""
    from sampo import lake
    out = []
    for p, _ in (c.all_projects() if projects is None else projects):
        real = os.path.realpath(p.root)
        try:
            meta = c.read_meta(p)
        except (c.CorruptState, OSError):
            continue  # unreadable: judged sensitive, never read
        if meta.get("sensitive") or meta.get("lake_optout") or c.detect_sensitive(real) or lake.kind_of(real) != "real":
            continue
        out.append((p, real))
    return out


def _merge(into, head):
    for key in ("docs", "total"):
        for lab, v in head.get(key, {}).items():
            into[key][lab] = into[key].get(lab, 0) + v
    for lab, wl in head.get("words", {}).items():
        dest = into["words"].setdefault(lab, {})
        for b, v in wl.items():
            dest[b] = dest.get(b, 0) + v


def train_shared(projects=None):
    """Learn both heads over the kept projects and write the shared model whole and atomically. Returns the finished tasks
    learned (type, tier), the projects they came from and the path."""
    from sampo import steward
    heads = {"type": steward._empty_head(), "tier": steward._empty_head()}
    n = {"type": 0, "tier": 0}
    used = 0
    for p, _real in kept(projects):
        try:
            h, got = steward.tally(p)
        except (c.CorruptState, OSError):
            continue  # one project's unreadable state never ends the machine's training
        if not (got["type"] or got["tier"]):
            continue
        used += 1
        for name in heads:
            _merge(heads[name], h[name])
            n[name] += got[name]
    model = {"v": 1, "trained_on": n, "heads": heads, "projects": used}
    dest = path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dest), prefix=".steward-shared-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(model, f, sort_keys=True, separators=(",", ":"))
        os.chmod(tmp, 0o600)
        os.replace(tmp, dest)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return {"trained_on": n["type"], "tier_trained_on": n["tier"], "projects": used, "path": dest}


def cmd_train(args):
    """`sampo steward train --shared`: train the machine's shared model over the projects the lake keeps."""
    from sampo import cli
    res = train_shared()
    text = (f"steward train --shared: learned {res['trained_on']} finished task(s) from {res['projects']} project(s) "
            f"into {res['path']}")
    cli.out(args, res, text)
