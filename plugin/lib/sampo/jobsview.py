"""T-5271. One project-scoped waiting, running and recently completed job list."""
import json
import math
import os
import re
import time

from sampo import core as c

_LIMIT = 24


def _own(p, pid, command):
    """Restrict process-derived progress and log reads before opening either file."""
    tags = re.findall(r"(?:^|\s)(?:-p|--project)(?:\s+|=)(\S+)", command)
    if tags:
        return set(tags) == {p.slug}
    try:
        return os.readlink(f"/proc/{pid}/cwd") == os.path.realpath(p.root)
    except OSError:
        return False


def _num(value):
    return value if type(value) in (int, float) and 0 <= value <= 10**12 and math.isfinite(value) else None


def _when(value):
    parsed = c.parse_ts(value)
    return parsed.timestamp() if parsed else _num(value) or 0


def _queue(p, now):
    from sampo import live, train
    waits = []
    for b in live._briefs(p):
        m = b.meta
        if not (m.get("lane") and m.get("check_state") == "running" and m.get("check_queued")):
            continue
        if not train._check_alive(m):
            continue
        group = "shape" if m["check_queued"] == "shape" else "check"
        waits.append((_when(m.get("check_first") or m.get("updated")), b.id, group))
    ranks = {}
    for at, tid, group in sorted(waits):
        ranks[group] = ranks.get(group, 0) + 1
        yield at, group, tid, ranks[group]
    # first_ids can drain the queue. Read its atomic file without acquiring
    # the land lock or creating a directory on an idle project.
    try:
        with c.open_regular(os.path.join(p.dir, "land-first", "ids")) as f:
            at = min(now, os.fstat(f.fileno()).st_mtime)
            ids = f.read(65537)
    except OSError:
        return
    if len(ids) <= 65536:
        valid = (tid for tid in ids.decode("ascii", "replace").split() if re.fullmatch(r"T-[0-9]+", tid))
        for place, task in enumerate(dict.fromkeys(valid), 1):
            yield at, "land", task, place


def rows(p, now):
    from sampo import board, live
    jobs = []
    # live.jobs already merges the registry by PID and uses manual results
    # in preference to a guessed ending. Never read the registry twice.
    for r in live.jobs(p, ended=True, include=lambda pid, command: _own(p, pid, command)):
        kind = r.get("kind") or "job"
        name = r.get("name") if kind == "manual" else kind
        progress = r.get("progress") or {}
        done, total = _num(progress.get("done")), _num(progress.get("total"))
        item = dict(kind=board._t(kind, 32), name=board._t(name, 60), state="ended" if r.get("ended") else "running",
                    why=board._t(r.get("why"), 120), last=board._t(r.get("last"), 120),
                    elapsed=_num(r.get("elapsed")), typical=_num(r.get("typical")), ratio=_num(r.get("ratio")))
        # T-5273: join a session shell to an owned job only for a known command shape. No argv, paths,
        # arbitrary flag values or raw process names escape into the mod even on a non-sensitive project.
        if kind != "manual" and not r.get("ended") and re.fullmatch(
                r"(?:check|land|train|ship|run|night|(?:moons|genesis moonshot) (?:funnel|grow)|playbooks small grow|"
                r"(?:exam|louhi) (?:run|models)|(?:genesis|rune) exam)(?: --(?:affected|full|quick|json|why))*",
                str(r.get("name") or "")):
            item["match"] = r["name"]
        if done is not None and total:
            item["progress"] = dict(done=done, total=total, unit=board._t(progress.get("unit"), 20))
        if r.get("ended"):
            item["result"] = board._t(r.get("result"), 60)
        jobs.append((_when(r.get("ended") or r.get("since")), item))
    for at, group, tid, place in _queue(p, now):
        jobs.append((at, dict(kind=group, state="queued", name=board._t(tid, 32), place=place)))
    jobs.sort(key=lambda pair: -pair[0])
    return dict(rows=[r for _, r in jobs[:_LIMIT]], more=max(0, len(jobs) - _LIMIT))


def _path(p):
    return os.path.join(p.dir, "cache", "ui-jobs.json")


def refresh(p):
    from sampo import modkit
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        return
    scope = modkit._scope(p)
    if scope:
        data = rows(p, time.time())
        if scope == modkit._scope(p):
            c.write_atomic(_path(p), json.dumps(dict(scope=scope, jobs=data)), durable=False, mode=0o600)


def cached(p):
    from sampo import modkit
    with c.open_regular(_path(p)) as f:
        st = os.fstat(f.fileno())
        if st.st_uid != os.getuid() or st.st_mode & 0o077 or not 0 <= time.time() - st.st_mtime < 120:
            return None
        obj = json.loads(f.read(131072))
    if obj["scope"] and obj["scope"] == modkit._scope(p):
        return obj["jobs"]
