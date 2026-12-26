"""T-8379. Hand matched builder returns to a registered runner.
The consumer verifies both the original checkout and its commit."""
import hashlib
import json
import os
import re
import stat

from sampo import core as c

QUEUE = "builder-returns"
LIMIT = 1 << 20
CONSUMER = "builder-return-consumer.lock"


def register(p):
    """Only an unrestricted pool that polls this queue may advertise it."""
    return c.lock_hold(os.path.join(p.dir, CONSUMER), blocking=False)


def listening(p):
    """An old file left by a crashed poller is not a consumer."""
    return c.lock_held(os.path.join(p.dir, CONSUMER))


def retire(p, handle, *, finish=True):
    """Stop accepting handoffs before the last sweep. Leave cancelled work durable."""
    handle.close()
    if finish:
        drain(p, limit=None)


def _line(path):
    from sampo import hooks
    with hooks._reg_open(path) as f:
        line = f.read(4097)
    if len(line) > 4096 or "\n" in line.rstrip("\r\n"):
        raise ValueError("bad worktree record")
    return line.rstrip("\r\n")


def _admin(root):
    path = os.path.join(root, ".git")
    if os.path.isdir(path) and not os.path.islink(path):
        return path
    line = _line(path)
    if not line.startswith("gitdir: "):
        raise ValueError("no admin directory")
    return os.path.realpath(os.path.join(root, line[8:]))


def _common(admin):
    try:
        return os.path.realpath(os.path.join(admin, _line(os.path.join(admin, "commondir"))))
    except FileNotFoundError:
        return admin  # a submodule or separate gitdir can itself be a main checkout


def project(cwd):
    """Honor an independently registered submodule before following a linked worktree."""
    root = c.git_root(cwd)
    if not root:
        return c.find_project(cwd)
    own = c._project(c.slug_for(root), root)
    if os.path.isfile(os.path.join(own.dir, "meta.json")):
        return own
    admin = _admin(root)
    common = _common(admin)
    if common != admin and os.path.basename(common) == ".git":
        main = os.path.dirname(common)
        p = c._project(c.slug_for(main), main)
        if os.path.isfile(os.path.join(p.dir, "meta.json")):
            return p
    return None


def _protect(main, lane):
    """Git's worktree lock is an exclusive 'locked' file. Validate both sides before opening
    the registered admin directory. Never replace a pre-existing lock, including a human one."""
    from sampo import lanes
    admin = _admin(lane)
    common = _common(admin)
    if common == admin:
        return  # an ordinary repo or submodule has no linked worktree record to lock
    if (common != _common(_admin(main)) or os.path.dirname(admin) != os.path.join(common, "worktrees")
            or os.path.realpath(os.path.join(admin, _line(os.path.join(admin, "gitdir")))) != os.path.join(lane, ".git")):
        raise ValueError("worktree ownership changed")
    fd = os.open(admin, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        if not os.path.samestat(os.fstat(fd), os.stat(admin, follow_symlinks=False)):
            raise ValueError("worktree directory changed")
        try:
            lock = os.open("locked", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
        except FileExistsError:
            if not stat.S_ISREG(os.stat("locked", dir_fd=fd, follow_symlinks=False).st_mode):
                raise ValueError("invalid worktree lock")
        else:
            with os.fdopen(lock, "w", encoding="utf-8") as f:
                f.write(lanes.LANE_LOCK_REASON + "\n")
    finally:
        os.close(fd)


class Pending:
    """A receipt carries only the actual owner for the hook's ledger."""
    def __init__(self, p, briefs):
        self.project = p
        self.owner = briefs[0] if len(briefs) == 1 else None


def _identity(lane):
    """A checkout replaced in place or checked out on another branch can have the same SHA."""
    admin = _admin(lane)
    st = os.stat(admin, follow_symlinks=False)
    return [st.st_dev, st.st_ino, _line(os.path.join(admin, "HEAD"))]


def enqueue(p, pl, briefs):
    from sampo import hooks, pilotsig
    # Two records can name the same agent directory after a move. The task
    # named by the report is untrusted. Only a unique assigned branch wins.
    if len(briefs) > 1:
        owners = []
        for b in briefs:
            try:
                lane = os.path.realpath(b.meta["lane"])
                if b.status not in c.CLOSED:
                    _protect(p.root, lane)
                branch = b.meta.get("lane_branch")
                if b.meta.get("builder") and branch and _identity(lane)[2] == f"ref: refs/heads/{branch}":
                    owners.append(b)
            except (OSError, ValueError, KeyError, TypeError):
                owners = []
                break
        if len(owners) != 1:
            c.log_event(p, "builder_return_held", data={"reason": "ambiguous assignment", "matches": len(briefs)})
            return Pending(p, [])
        briefs = owners
    receipt = Pending(p, briefs)
    for b in briefs:
        try:
            lane = os.path.realpath(b.meta["lane"])
            if (os.path.basename(lane) != "agent-" + pl["agent_id"]
                    or os.path.realpath(c.read_meta(p)["path"]) != os.path.realpath(p.root)):
                raise ValueError("owner mismatch")
            if b.meta.get("return_receipt") and b.meta.get("builder_returned"):
                continue  # a duplicate stop after delivery. A new start clears both under the project lock.
            if b.status not in c.CLOSED:
                _protect(p.root, lane)
            checkout = _identity(lane)
            branch = b.meta.get("lane_branch")
            if branch and checkout[2] != f"ref: refs/heads/{branch}":
                raise ValueError("assigned branch changed")
            tip = hooks._lane_head(lane)
            rev = c.brief_revision(b.path)
            current = c.find_brief(p, b.id)
            if (not tip or not rev or not current or current.meta != b.meta or c.brief_revision(b.path) != rev):
                raise ValueError("unreadable return snapshot")
            message = pl.get("last_assistant_message") or ""
            withheld = not isinstance(message, str) or len(message) > LIMIT or c.redact(message) != message
            ticket = dict(task=b.id, revision=rev, lane=lane, tip=tip, checkout=checkout,
                          agent=pl["agent_id"], stamp=c.now(),
                          kind=pl["agent_type"], session=c.redact(pl.get("session_id")), withheld=withheld,
                          message="" if withheld else message, pilot=not pilotsig._off(p),
                          advice=(len(briefs) == 1 and not os.environ.get("FOREMAN_NO_BACKGROUND")
                                  and c.env_get("SAMPO_LOCAL_ONLY") != "1"))
            name = hashlib.sha256(json.dumps([b.id, rev, lane, tip]).encode()).hexdigest() + ".json"
            folder = os.path.join(p.dir, QUEUE)
            os.makedirs(folder, mode=0o700, exist_ok=True)
            fd = os.open(folder, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
            try:
                # Only the first complete report for this assignment can win. A concurrent
                # stop cannot replace a ticket while a consumer is checking it.
                tmp = "." + os.urandom(12).hex()
                c.write_atomic(tmp, json.dumps(ticket), mode=0o600, dirfd=fd)
                try:
                    os.link(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
                except FileExistsError:
                    pass
                finally:
                    os.unlink(tmp, dir_fd=fd)
            finally:
                os.close(fd)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            c.log_event(p, "builder_return_held", task=b.id, data={"reason": type(exc).__name__})
            hooks.log_error("SubagentStop", f"{b.id}: {type(exc).__name__} saving return, left for review")
    # The last poll could have raced the link above. If it was the last
    # consumer, deliver now just as a standalone plugin would.
    if not listening(p):
        drain(p, limit=None)
    return receipt


def _deliver(p, job, key):
    from sampo import bus, cli, hooks, pilotsig, tripwire
    tid, lane, aid, tip = job["task"], job["lane"], job["agent"], job["tip"]
    if not re.fullmatch(r"T-\d+", tid) or not re.fullmatch(r"[\w-]{4,64}", aid):
        return False

    def current():
        # The hook's file read pins an observation. Only git can establish that it names a commit.
        return (_identity(lane) == job["checkout"]
                and c._git(lane, "rev-parse", "--verify", "-q", "HEAD^{commit}", fresh=True, timeout=10).strip() == tip)

    b = c.find_brief(p, tid)
    if (not b or b.status == "dropped" or job["kind"] not in c.ns_names("builder")
            or not c.agent_lane(b, aid) or os.path.realpath(b.meta["lane"]) != lane
            or not c.full_sha(tip) or not current()):
        return False
    rev = tuple(job["revision"])
    if key != hashlib.sha256(json.dumps([tid, rev, lane, tip]).encode()).hexdigest():
        return False
    if b.meta.get("return_receipt") != key and c.brief_revision(b.path) != rev:
        return False
    # An existing stamp can belong to another delivery path. Only this ticket
    # may resume its own work after a crash or a temporarily busy bus.
    if b.status not in c.CLOSED and b.meta.get("builder_returned") and (
            b.meta.get("return_receipt") != key or b.meta.get("returned_tip") != tip
            or b.meta.get("builder_returned") != job["stamp"]):
        return False
    msg = job["message"]
    pl = dict(cwd=p.root, agent_type=job["kind"], agent_id=aid, session_id=job["session"], last_assistant_message=msg)
    if b.status in c.CLOSED:
        # T-7414 allows review of a done but unlanded lane. Never amend a
        # closed brief or use this message as evidence for the earlier mark.
        if b.status != "done" or not b.meta.get("builder_returned") or b.meta.get("returned_tip") != tip:
            return False
        if not job["withheld"] and job["pilot"] and not pilotsig._off(p) and not c.launch_paused(p):
            pilotsig.returned(pl, (p.dir, (tid,)))
        return True
    if not b.meta.get("builder_returned"):
        gaps, refused = hooks._return_checks(p, b, job["kind"], msg, strict=True)
        if job["withheld"]:
            refused.append("report withheld for private review, resubmit a bounded report without secrets")
        if not current():
            return False

        def mark(x):
            if hooks._lane_head(lane) != tip or _identity(lane) != job["checkout"]:
                return cli._NO_TASK_CHANGE
            hooks._stamp_builder(x, job["stamp"], tip, gaps, refused)
            x.meta["return_receipt"] = key
        b, _ = cli.mutate(p, tid, mark, "builder_mark", {"returned": True, "agent": aid}, expected={b.path: rev})
        if not b or b.meta.get("return_receipt") != key:
            return False
    if b.status not in c.CLOSED:
        if not bus.release_return(p, tid):
            raise c.LockTimeout("busy builder leases")
        if not job["withheld"]:
            hooks._close_fields(dict(pl, cwd=lane), bound=(p.dir, tid, lane, tip, key))
    if job["withheld"]:
        return True
    now = c.find_brief(p, tid)
    if (not now or now.status == "dropped" or not c.agent_lane(now, aid)
            or os.path.realpath(now.meta["lane"]) != lane or hooks._lane_head(lane) != tip
            or now.meta.get("return_receipt") != key or now.meta.get("returned_tip") != tip
            or now.meta.get("builder_returned") != job["stamp"]
            or _identity(lane) != job["checkout"]):
        return False
    if c.launch_paused(p):
        raise c.LockTimeout("builder delivery held before launch")
    if job["pilot"] and not pilotsig._off(p):
        pilotsig.returned(pl, (p.dir, (tid,)))
    if (job["advice"] and not os.environ.get("FOREMAN_NO_BACKGROUND") and c.env_get("SAMPO_LOCAL_ONLY") != "1"
            and now.status not in c.CLOSED and not c.launch_paused(p)):
        try:
            tripwire.start(p, tid, pl["agent_type"], aid, msg, len(msg.strip()) < hooks.HOLLOW_CHARS, session=job["session"])
        except Exception:
            hooks.log_error("tripwire", hooks._tb())
    return True


def drain(p, limit=4):
    """Nonblocking single consumer. An interrupted delivery can resume from the persisted mark."""
    from sampo import hooks
    folder = os.path.join(p.dir, QUEUE)
    if not os.path.isdir(folder) or os.path.islink(folder) or c.launch_paused(p):
        return
    try:
        # The plugin can deliver from another linked checkout. Use this project's registered root.
        root = c.read_meta(p)["path"]
        if c.slug_for(root) != p.slug:
            return
        p = c._project(p.slug, root)
        with c.lock(folder, timeout=0):
            for name in sorted(n for n in os.listdir(folder) if re.fullmatch(r"[0-9a-f]{64}\.json", n))[:limit]:
                if c.launch_paused(p):
                    return
                path = os.path.join(folder, name)
                try:
                    with hooks._reg_open(path) as f:
                        job = json.loads(f.read(12 * LIMIT + 4096))
                    if not _deliver(p, job, name[:-5]):
                        c.log_event(p, "builder_return_stale", task=job["task"], data={"tip": job["tip"][:12]})
                    os.unlink(path)
                except c.LockTimeout:
                    attempts = job.get("attempts", 0) + 1
                    if attempts < 3:
                        c.write_atomic(path, json.dumps(dict(job, attempts=attempts)), mode=0o600)
                    else:
                        hooks.log_error("builder return", f"{name}: busy three times, held for inspection")
                        os.replace(path, path + ".held")
                        c.log_event(p, "builder_return_held", task=job["task"], data={"reason": "busy", "attempts": attempts})
                except Exception as exc:
                    hooks.log_error("builder return", f"{name}: {type(exc).__name__}, held for inspection")
                    os.replace(path, path + ".held")
    except c.LockTimeout:
        pass
