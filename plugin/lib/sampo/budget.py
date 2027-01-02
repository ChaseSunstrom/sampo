"""fm budget (T-0227): bounded use of model work, not avoidance. Everything Sampo spawns — tool-less children (fm ideas,
oracle, research ask, evolve's mutation), headless replays (fm bench) and Claude's Agent subagents — records what it
cost in one global ledger (state/spend.jsonl: USD from claude's JSON result, tokens for subagents), and caps
(state/budget.json) refuse a command whose estimate would pass the per-command or the day's limit. Past 80% of weekly
usage every cap halves, like economy mode. Raising a cap isn't blocked: it is recorded as a costly decision, which the user
reviews (fm decide --review). Subagents have no token cap (T-0320): they wait only while usage runs ahead of the week's
pace. T-3848: Claude Code's 5-hour window is not read by any rule or display."""
import bisect
import contextlib
import datetime
import glob
import hashlib
import json
import math
import os
import re
import threading
import time
import uuid

from sampo import core as c

DEFAULTS = {"day": 15.0, "run": 6.0}  # USD per day, USD per command
STOP_PERCENT = 80  # T-8478: the default weekly usage % a project stops at (stop_percent; sampo budget set --stop-percent)
PACE_FLOOR = 75  # weekly usage % below which subagents never wait for the pace (T-0364), when no horizon is set
CODE = "fm code"  # the ledger's feature name for what sampo code spends: rows on disk carry the old command name, so it stays
SAMPLE_EVERY = 600  # T-3902: one weekly-usage sample per 10 min, from the statusline's snapshots
SAMPLE_KEEP = 1008  # the samples ring: a week of them (state/usage-samples.jsonl)
RATE_SPAN = 3 * 3600  # the recent burn rate: the last 3 h of this week's samples
PACE_HOLD = 1.5  # with a horizon, optional work waits while the recent rate is over this many times the allowance
HORIZON_FLOOR = 60  # T-8478: the horizon's pace hold starts at this weekly % at the default stop, moved up by the project's offset
_SAMPLE_LOCK = threading.Lock()


class BudgetError(ValueError):  # a ValueError: callers already turn those into a clean refusal
    pass


class DaySpent(BudgetError):
    """Booked spend alone exhausted the ordinary daily cap, even for the cheapest paid request."""


def day_key():
    """Identity for a short-lived refusal only. A new day, state directory or budget edit invalidates it."""
    if c.env_get("SAMPO_TASK"):  # per-task caps have additional inputs
        return None
    path = _path("budget.json")
    try:
        st = os.stat(path)
    except FileNotFoundError:
        stamp = None
    except OSError:
        return None
    else:
        stamp = st.st_dev, st.st_ino, st.st_mtime_ns, st.st_ctime_ns
    return path, _today(), stamp


def _path(name):
    return os.path.join(c.state_dir(), name)


def _cap(data, key):
    try:
        v = float(data.get(key))
        return v if math.isfinite(v) and v >= 0 else None
    except (TypeError, ValueError, OverflowError):
        return None


def _caps(data):
    return {k: v if (v := _cap(data, k)) is not None else default for k, default in DEFAULTS.items()}


def _lift(data, now=None):
    """T-5563: a dated cap lift in budget.json, {"until": epoch, "day": USD, "run": USD}. Its ceilings apply only while
    its date is in the future; after that, or with no lift set, the stored or default caps stand."""
    lift = data.get("lift")
    if not isinstance(lift, dict):
        return {}
    try:
        until = float(lift.get("until"))
    except (TypeError, ValueError, OverflowError):
        return {}
    if not math.isfinite(until) or until <= (now or time.time()):
        return {}
    return {k: v for k in DEFAULTS if (v := _cap(lift, k)) is not None}


def _run_caps(data, *, admission=False):
    cur = _caps(data)
    for field, v in _lift(data).items():
        cur[field] = max(cur[field], v)
    if not c.env_get("SAMPO_TASK"):
        return cur
    from sampo.knobs import consume, layers
    try:
        values = consume.task_values()
    except layers.Refused:
        if admission:
            raise BudgetError("budget: task limits unreadable. Repair them before spending.") from None
        return cur
    for field in cur:
        key = "budget." + field
        if key in values:
            value = values[key]
            if _num(value) and value >= 0:
                cur[field] = min(cur[field], float(value))
            elif admission:
                raise BudgetError(f"budget: invalid task cap for {key}. Repair it before spending.")
    return cur


def caps():
    return _run_caps(_raw())


def _raw_or_refuse():
    """A missing budget can be created. An unreadable one must be preserved for repair."""
    try:
        with open(_path("budget.json"), encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError) as e:
        raise BudgetError(f"budget.json cannot be read ({type(e).__name__}). Repair it before editing.") from None
    if not isinstance(data, dict):
        raise BudgetError("budget.json must contain a JSON object. Repair it before editing.")
    return data


def _admission_budget():
    """Status may show defaults. Paid admission needs the operator's actual limits."""
    data = _raw_or_refuse()
    for key in DEFAULTS:
        if key in data and (isinstance(data[key], bool) or _cap(data, key) is None):
            raise BudgetError(f"budget.json has an invalid {key} cap. Repair it before spending.")
    groups = data.get("spend", [])
    if not isinstance(groups, list) or len(_spend_budgets(data)) != len(groups):
        raise BudgetError("budget.json has invalid group limits. Repair it before spending.")
    return data


def _raw():
    """Status reads use defaults if the budget cannot be read."""
    try:
        return _raw_or_refuse()
    except BudgetError:
        return {}


@contextlib.contextmanager
def _edit_budget():
    """One lock and one snapshot for cap, group, horizon and settings writers."""
    os.makedirs(c.state_dir(), exist_ok=True)
    held = c.lock_wait(_path("budget.json.lock"), 5.0)
    if held is None:
        raise BudgetError("budget.json is locked or inaccessible. Try again later.")
    with held:
        data = _raw_or_refuse()
        yield data
        c.write_atomic(_path("budget.json"), json.dumps(data))


def set_caps(**new):
    with _edit_budget() as data:
        cur = _caps(data)
        cur.update({k: v for k, v in new.items() if v is not None and k in DEFAULTS})
        data.update(cur)
    return cur


PERIODS = ("day", "week", "month")  # T-6504: a spend budget's window: today, this ISO week, this calendar month


def spend_budgets():
    """T-6504: the dollar budgets per (group, project, period), in the order they were set. group is the ledger's feature
    (fix, review, builder...); project is a ledger slug, '' for every project. Malformed rows are dropped, never a crash."""
    return _spend_budgets(_raw())


def _spend_budgets(data):
    rows = data.get("spend")
    out = []
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and isinstance(r.get("group"), str) and r["group"] and r.get("period") in PERIODS \
                and _num(r.get("usd")) and r["usd"] >= 0:
            out.append({"group": r["group"], "project": str(r.get("project") or ""), "period": r["period"],
                        "usd": float(r["usd"])})
    return out


def set_spend(group, usd, project="", period="day"):
    """T-6504: set (or replace) the budget of one group, project and period. Raises BudgetError on a bad value."""
    if not group or period not in PERIODS:
        raise BudgetError(f"a spend budget needs a group and a period of {', '.join(PERIODS)}")
    if not _num(usd) or usd < 0:
        raise BudgetError("a spend budget is a dollar amount ≥ 0")
    row = {"group": group, "project": project or "", "period": period, "usd": float(usd)}
    with _edit_budget() as data:
        rows = [r for r in _spend_budgets(data)
                if (r["group"], r["project"], r["period"]) != (group, row["project"], period)]
        data["spend"] = rows + [row]
    return row


def period_start(period, today=None):
    d = today or datetime.date.today()
    if period == "day":
        return d
    if period == "week":
        return d - datetime.timedelta(days=d.weekday())  # Monday
    return d.replace(day=1)


def _in_group(row, group):
    # The parent job and the originating operation can both have limits. Never copy the charge.
    feature = row.get("source_feature") or row.get("feature")
    if group in (feature, row.get("feature")):
        return True
    return group == "builder" and (feature == "run.build" or (
        feature == "run" and row.get("role") in (None, "builder")))


def _rows_in(group, project, period, *, strict=False):
    since = period_start(period)
    return [e for e in ledger((datetime.date.today() - since).days + 1, limit=None, strict=strict)
            if _in_group(e, group) and (not project or e.get("project") == project) and str(e.get("day", "")) >= since.isoformat()]


def spent_in(group, project, period, *, strict=False):
    """T-6504: USD the ledger holds for a group (and a project, when given) since the period started."""
    return round(sum(charged(e) for e in _rows_in(group, project, period, strict=strict)), 4)


def spend_refusal(group, project, est=0.0, *, pending=()):
    """T-6504: why a paid launch of `group` for `project`, estimated at `est` USD, waits now: the first budget of its
    group (its project's, or every project's) it would pass. '' when every such budget has room."""
    try:
        budgets = _spend_budgets(_admission_budget())
    except BudgetError as ex:
        return str(ex)
    if not _num(est) or est < 0:
        return f"budget: invalid {group} estimate"
    for b in budgets:
        if b["group"] != group or (b["project"] and b["project"] != project):
            continue
        try:
            rows = _rows_in(group, b["project"], b["period"], strict=True)
        except BudgetError as ex:
            return str(ex)
        used = round(sum(charged(e) for e in rows), 4)
        held = sum(cost for owner, cost in pending if not b["project"] or owner == b["project"])
        if used + held + est > b["usd"] + 1e-9:
            where = b["project"] or "all projects"
            of = b["project"] or '""'
            waiting = f" with ${held:.4f} reserved" if held else ""
            return (f"budget: {group} in {where} has spent {money(used, assumed_in(rows))} of its ${b['usd']:.2f} {b['period']} cap{waiting}; a "
                    f"launch (about ${est:.2f}) waits until the {b['period']} rolls over or the cap is raised: "
                    f"sampo budget set --group {group} --of-project {of} --period {b['period']} "
                    f"--usd N --because \"<why>\"")
    return ""


RECEIPTS = "builder-spend"  # <project dir>/builder-spend/<receipt>: a headless builder that may still run (lanes.BUILDER_SPEND)
RECEIPT_USD = 0.5  # what one counts whose marker names no cap (an older one)


def open_receipts():
    """[(project, task, USD, operation)] of each headless builder no row was booked for yet. Its launcher has exited, so no
    reservation of a process holds its place: its receipt does, at the most it may spend. One older than a day runs no more (a builder's
    wall clock is 3 h): it is money of an earlier day, booked there by its project's next sweep, so a project nobody opens
    again holds up no other."""
    out = []
    for path in glob.glob(os.path.join(glob.escape(c.projects_dir()), "*", RECEIPTS, "[0-9a-f]*")):
        try:
            with c.open_regular(path) as f:
                if time.time() - os.fstat(f.fileno()).st_mtime > 86400:
                    continue
                row = json.loads(f.read(2048))
        except FileNotFoundError:
            continue  # settled during the scan
        except (OSError, ValueError, RecursionError):
            row = {}
        row = row if isinstance(row, dict) else {}
        cap, words = row.get("cap"), [row.get(k) if isinstance(row.get(k), str) else None for k in ("task", "operation")]
        out.append((os.path.basename(os.path.dirname(os.path.dirname(path))), words[0],
                    float(cap) if _num(cap) and cap > 0 else RECEIPT_USD, words[1]))
    return out


_ADMITTED = threading.local()  # set while this thread's own admitted call runs: a call inside it is the same money
OPERATION_ENV = "SAMPO_SPEND_OPERATION"  # the reservation this process was started under (Operation)
NIGHT_ENV = "FOREMAN_SPEND_NIGHT"  # the night this process works for (night._marks_its_spend): each row it books names it
USEFUL_USD = 0.05  # a start whose cap would be cut below this can do nothing with it: it waits


class ContractHeld(BudgetError):
    """The contract has no room for this start beside what runs now."""


class Operation(str):
    """The id of one reservation. cap: the most its start may be told as --max-budget-usd (admit's cap, lowered to what the
    contract has left), None for a start with no cap of its own. parent: see admit."""
    cap, parent = None, False


def admitted():
    """The reservation this thread's paid call runs under, or None. Who holds it books the call."""
    return getattr(_ADMITTED, "call", None)


def argv_cap(argv):
    """The --max-budget-usd in argv, or None."""
    argv = [str(w) for w in argv]
    for i, word in enumerate(argv):
        flag, eq, value = word.partition("=")
        if flag == "--max-budget-usd":
            with contextlib.suppress(ValueError):
                usd = float(value if eq else argv[i + 1] if i + 1 < len(argv) else "")
                return usd if math.isfinite(usd) else None
    return None


def limited(argv, usd):
    """argv with its --max-budget-usd lowered to usd (added when it has none); unchanged when usd is None or no lower."""
    now, argv = argv_cap(argv), list(argv)
    if usd is None or now is not None and now <= usd + 1e-9:
        return argv
    value = f"{max(0.01, math.floor(usd * 10000) / 10000):g}"
    if now is None:
        return [*argv, "--max-budget-usd", value]
    at = next(i for i, w in enumerate(argv) if str(w).partition("=")[0] == "--max-budget-usd")
    argv[at:at + (1 if "=" in str(argv[at]) else 2)] = ["--max-budget-usd", value]
    return argv


def session_cap(project, est):
    """The cap of a session that has none of its own, under a contract with a USD bound (None without one): this command's cap,
    or three times what such a session costs. It is what keeps two of them inside the contract."""
    from sampo import contract
    owner, _ = _owner(project)
    return max(effective()[0]["run"], 3 * est) if owner is not None and contract.tracks_usd(owner) else None


@contextlib.contextmanager
def admit(group, project, est, *, task=None, command=True, smaller="", day_share=None, cap=None, parent=False):
    """The one gate of every paid start: this command's cap, the day's, the group budgets, the contract and, with a task, its
    task cap. All are asked under one lock, and what runs now counts with what is booked: the reservations of live calls
    and the open receipts. The start's own reservation then holds until the block ends, when its cost is booked. BudgetError says
    which cap refused. project: a Project, or a slug. command=False: a start that is no part of this command's spend (a
    builder of a run). A start inside an admitted call of the same thread is part of it, and is not asked again, unless it
    is estimated at more than that call reserved.
    cap: the --max-budget-usd the start would be told. Under the same lock it is lowered to what the contract has left beside
    everything that runs in the project (the reservations and receipts, each at its own cap): the start is told operation.cap,
    so all of them together stay inside the contract. A start with no cap must fit with its estimate.
    parent: this reservation spends nothing itself, it only keeps a place for the starts below it (a genesis job, a --runner
    session, an exam arm). Each of them reserves for itself, and the contract does not hold their parent against them. A claude
    session is never one: its --max-budget-usd does not contain the paid processes it starts, so both count.
    `with admit(...) as operation:` gives the reservation's id. A caller with a durable receipt writes that id into it before
    the start: one reservation, and the receipt names it after this process is gone (the reservation itself ends with it)."""
    outer, covered, most = admitted() or (None, 0, 0)
    if outer and _num(est) and est <= covered + 1e-9:
        if not outer.parent and (cap is None or cap <= most + 1e-9):  # the same start, asked for once
            operation = Operation(outer)
            operation.cap = cap
            yield operation
            return
        est = 0  # the day has it already: only the contract has yet to hold what the child may spend
    with _reserved(group, project, est, task=task, command=command, smaller=smaller, day_share=day_share, cap=cap,
                   inside=outer, parent=parent) as operation:
        yield operation


@contextlib.contextmanager
def _reserved(group, project, est, **kw):
    with _lease(group, project, est, **kw) as operation:
        outer = admitted()
        _ADMITTED.call = operation, est, est if operation.cap is None else operation.cap
        try:
            yield operation
        finally:
            _ADMITTED.call = outer


def hold(group, project, est, **kw):
    """admit for a start that outlives the caller's block (a run's builder session): the reservation, open until its
    close(), which its owner calls once the cost is booked. It ends with this process too. `.operation` is its id, as admit's."""
    with contextlib.ExitStack() as stack:
        operation = stack.enter_context(_lease(group, project, est, **kw))
        held = stack.pop_all()
    held.operation = operation
    return held


def refusal(group, project, est, **kw):
    """admit's answer without a start: why it would refuse now, or ''."""
    preview = getattr(_ADMITTED, "preview", None)
    _ADMITTED.preview = []  # charges the real admission would append, visible only to this preview
    try:
        with admit(group, project, est, **kw):
            return ""
    except BudgetError as ex:
        return str(ex)
    finally:
        _ADMITTED.preview = preview


def reserve_group(group, project, est, *, smaller="", day_share=None, cap=None, parent=False):
    """admit for work beside what this thread already reserved: always a reservation of its own."""
    return _reserved(group, project, est, smaller=smaller, day_share=day_share, cap=cap, parent=parent)


def _owner(project):
    """(the Project whose contract holds, its slug): a slug is looked up, and a caller that names nothing is judged by the
    project it stands in."""
    if hasattr(project, "dir"):
        return project, getattr(project, "slug", None) or ""
    slug = str(getattr(project, "slug", project) or "")
    try:
        here = c.find_project(os.getcwd())
        if slug and getattr(here, "slug", None) != slug:
            here = c.project_by_slug(slug)
        return (here if hasattr(here, "dir") else None), slug
    except (OSError, ValueError, c.CorruptState):
        return None, slug


@contextlib.contextmanager
def _lease(group, project, est, *, task=None, command=True, smaller="", day_share=None, force=False, cap=None, inside=None,
           again=None, parent=False):
    """again: the id to use again (a session taken over by another process image keeps the one its environment names)."""
    import fcntl
    import tempfile

    if not _num(est) or est < 0:
        raise BudgetError(f"budget: invalid {group} estimate")
    est = max(0.0001, est)  # a rounded zero must not admit a paid call against a zero cap
    owner, project = _owner(project)
    folder = _path(os.path.join("spend-reservations", "paid"))
    with contextlib.ExitStack() as resources:
        # Serialize only admission. Each process retains a separate lease until its child has booked the result.
        try:
            with _LOCK, c.lock(folder):
                allowed = cap
                if not force:  # a session that runs already is only counted
                    left = _admission(folder, group, owner, project, est, task, command, smaller, day_share, cap,
                                      {inside, c.env_get(OPERATION_ENV)} - {None, ""})
                    allowed = left if cap is not None and left is not None and left < cap else cap
                if getattr(_ADMITTED, "preview", None) is not None:
                    yield Operation("")  # refusal only asks the caps. It never needs a lease.
                    return
                if again and re.fullmatch(r"pending-\w+", again):
                    lease = open(os.path.join(c.state_dir(), "spend-reservations", "paid", f"pending-{again[8:]}"), "a",
                                 encoding="utf-8")
                    resources.callback(_drop_lease, lease)
                else:
                    lease = resources.enter_context(tempfile.NamedTemporaryFile(dir=folder, prefix="pending-", mode="w"))
                fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
                lease.truncate(0)
                json.dump([os.getpid(), group, project or getattr(owner, "slug", None) or "", est, command, task, est if cap is None else allowed,
                           parent is True], lease)
                lease.flush()
        except (OSError, c.LockTimeout) as ex:  # no cap could be asked, or the start not be counted: it waits, as any refusal
            raise BudgetError(f"budget: {group} waits: its reservation could not be made ({ex})") from None
        operation = Operation(os.path.basename(lease.name))
        operation.cap, operation.parent = allowed, parent is True
        yield operation


def _drop_lease(lease):
    with contextlib.suppress(OSError):
        os.unlink(lease.name)
    lease.close()


# A worker reservation disappears with the controller. Its remote call can outlive it.
# All marker transitions use the admission lock. Never hold it across the remote call.
_AGENT_CHARGE = "agent-charge-"


def _sync_folder(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _save_agent(path, row):
    c.write_atomic(path, json.dumps(row, allow_nan=False), mode=0o600)
    _sync_folder(os.path.dirname(path))


def begin_agent(operation, project, task, role, model):
    """Last step before dispatch. Persist only attribution and the effective reservation."""
    if c.worker_log("spend.jsonl") or not re.fullmatch(r"pending-\w+", operation):
        raise BudgetError("a remote agent needs its own shared spend reservation")
    folder = _path("spend-reservations/paid")
    receipt = "node-" + uuid.uuid4().hex
    with _LOCK, c.lock(folder):
        info = os.stat(os.path.join(folder, operation), follow_symlinks=False)
        row = dict(receipt=receipt, operation=str(operation), lease=[info.st_dev, info.st_ino],
                   project=project, task=task, role=role, model=model, cap=operation.cap,
                   day=_today(), started=c.now(), night=os.environ.get(NIGHT_ENV), status="sent")
        path = os.path.join(folder, _AGENT_CHARGE + receipt)
        try:
            _save_agent(path, row)
        except OSError:
            # Even when rename succeeded but the directory sync failed, dispatch has not happened.
            with contextlib.suppress(FileNotFoundError):
                os.unlink(path)
            raise
    return receipt


def _read_agent(path):
    try:
        with c.open_regular(path) as stream:
            data = stream.read(16385)
        if len(data) > 16384:
            raise ValueError
        r = json.loads(data)
        if (not isinstance(r, dict) or not isinstance(r.get("receipt"), str)
                or not re.fullmatch(r"node-[0-9a-f]{32}", r["receipt"])
                or os.path.basename(path) != _AGENT_CHARGE + r["receipt"]
                or r.get("status") not in ("sent", "answered", "cancelled")
                or r.get("role") not in ("builder", "reviewer")
                or not isinstance(r.get("project"), str) or not r["project"]
                or any(r[k] is not None and not isinstance(r[k], str) for k in ("task", "model", "night"))
                or not isinstance(r["started"], str) or not isinstance(r["lease"], list)
                or not re.fullmatch(r"pending-\w+", r["operation"])
                or len(r["lease"]) != 2 or not all(type(n) is int for n in r["lease"])
                or not _num(r.get("cap")) or r["cap"] <= 0
                or datetime.date.fromisoformat(r["day"]).isoformat() != r["day"]):
            raise ValueError
        if r["status"] == "sent" and ("usd" in r or "fields" in r):
            raise ValueError
        if r["status"] == "answered" and (not isinstance(r["fields"], dict)
                or r["usd"] is not None and (not _num(r["usd"]) or r["usd"] < 0)):
            raise ValueError
        return r
    except (OSError, KeyError, TypeError, ValueError, RecursionError):
        raise BudgetError(f"Remote agent receipt {path!r} is unreadable. Repair it, then run sampo recover.") from None


def _agent_price(row):
    """Match the dollars record() would write, including an explicit zero from the node."""
    usd = row.get("usd")
    return (round(usd, 4), None) if usd is not None else (None, round(row["cap"], 4))


def _agent_booked(path, row, field):
    """An interrupted append can leave a complete charge. Never issue it twice."""
    try:
        f = c.open_regular(_path("spend.jsonl"))
    except FileNotFoundError:
        return False
    needle = row["receipt"].encode()
    with f:
        if not c._flock_wait(f, c.LINE_LOCK_S):
            raise BudgetError("The spend ledger is busy. Remote agent settlement waits.")
        for line in f:
            if needle not in line:
                continue
            try:
                old = json.loads(line)
            except (ValueError, RecursionError):
                old = None
            if not isinstance(old, dict) or not line.endswith(b"\n"):
                raise BudgetError(f"Repair the incomplete row for {path!r} in {_path('spend.jsonl')!r}, "
                                  "then run sampo recover.")
            if old.get(field) == row["receipt"]:
                feature = "builder" if row["role"] == "builder" else "review"
                if (any(old.get(k) != row.get(k) for k in ("task", "role", "day", "project"))
                        or (old.get("source_feature") or old.get("feature")) != feature
                        or (old.get("usd"), old.get("assumed_usd")) != _agent_price(row)):
                    raise BudgetError(f"Remote agent receipt {path!r} conflicts with {_path('spend.jsonl')!r}. "
                                      "Reconcile the two records, then run sampo recover.")
                return True
    return False


def _sync_agent_ledger():
    with c.open_regular(_path("spend.jsonl")) as f:
        os.fsync(f.fileno())
    _sync_folder(c.state_dir())


def _settle_agent(path, row, *, recovered, preview=None):
    role, task, usd = row["role"], row.get("task"), row.get("usd")
    feature = "builder" if role == "builder" else "review"
    field = feature + "_receipt"
    ran = row["status"] != "cancelled"
    if ran and c.worker_log("spend.jsonl"):
        raise BudgetError("Remote agent settlement needs the shared spend ledger.")
    due = ran and (not recovered or not _agent_booked(path, row, field))
    if preview is not None:
        if due:
            price, assumed = _agent_price(row)
            preview.append({"ts": c.now(), "day": row["day"], "feature": feature, "project": row["project"],
                            "role": role, "task": task, field: row["receipt"], "usd": price, "assumed_usd": assumed})
        return
    if ran:
        if due:
            child = child_fields("", task, role, row.get("model"))
            child.update({k: v for k, v in row.get("fields", {}).items()
                          if k in ("model", "use", "cache_billed", "cache_write_1h")})
            child.update({field: row["receipt"], "night": row.get("night")})
            record(feature, usd, project=row["project"],
                   detail=f"{task or 'no task'} on a node", child=child, day=row["day"],
                   recovered=recovered, assumed=row["cap"] if usd is None else None)
        _sync_agent_ledger()
    os.unlink(path)
    _sync_folder(os.path.dirname(path))


def finish_agent(receipt, ran, usd, fields):
    folder = _path("spend-reservations/paid")
    with _LOCK, c.lock(folder):
        path = os.path.join(folder, _AGENT_CHARGE + receipt)
        row = _read_agent(path)
        row.update(status="answered" if ran else "cancelled", usd=usd, fields=fields)
        _save_agent(path, row)
        _settle_agent(path, row, recovered=False)


def _collect_agent(path, live=None, project=None):
    """Use admission's own live set. A separate probe could miss a death between the two scans."""
    import fcntl
    row = _read_agent(path)
    if project is not None and row["project"] != project:
        return 0
    lease = (row["operation"], *row["lease"])
    if live is not None:
        if lease in live:
            return 0
    else:
        try:
            with c.open_regular(os.path.join(os.path.dirname(path), row["operation"])) as f:
                info = os.fstat(f.fileno())
                if [info.st_dev, info.st_ino] == row["lease"]:
                    fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except FileNotFoundError:
            pass
        except BlockingIOError:
            return 0
    preview = getattr(_ADMITTED, "preview", None)
    _settle_agent(path, row, recovered=True, preview=preview)
    return int(preview is None)


def recover_agents(project=None):
    """Reconcile abandoned remote calls once. An ordinary abandoned lease never becomes a charge."""
    folder = _path("spend-reservations/paid")
    if not os.path.isdir(folder):
        return 0
    with _LOCK, c.lock(folder):
        return sum(_collect_agent(os.path.join(folder, name), project=project) for name in os.listdir(folder)
                   if name.startswith(_AGENT_CHARGE))


def _admission(folder, group, owner, project, est, task, command, smaller, day_share, cap, enclosing):
    """Ask every cap, in the order the user would raise them. The caller holds the reservations' lock. The USD the contract
    has left for this start (None: it has no such bound). enclosing: the reservations this start runs under. The contract
    leaves out one that says of itself that it is a parent (admit); a session's stays, and the refusal names it."""
    import fcntl
    pending, tasks = [], []
    elsewhere = run_held = owned = session = 0.0
    mine = (project or getattr(owner, "slug", None)) if owner is not None else None
    receipts = open_receipts()
    launched = {operation for *_, operation in receipts}  # a launch whose receipt is written still has its reservation
    for slug, tid, amount, operation in receipts:
        elsewhere += amount
        owned += amount if slug == mine else 0.0
        session += amount if slug == mine and operation in enclosing else 0.0
        tasks += [amount] if slug == project and tid == task else []
        pending += [(slug, amount)] if group == "builder" else []
    names = os.listdir(folder)
    agents = [os.path.join(folder, name) for name in names if name.startswith(_AGENT_CHARGE)]
    live = set()
    for name in names:
        if not name.startswith("pending-") or name in launched:
            continue
        try:
            with c.open_regular(os.path.join(folder, name)) as lease:
                try:
                    fcntl.flock(lease, fcntl.LOCK_SH | fcntl.LOCK_NB)
                except BlockingIOError:
                    if agents:
                        info = os.fstat(lease.fileno())
                        live.add((name, info.st_dev, info.st_ino))
                    try:
                        pid, feature, slug, amount, *more = json.load(lease)
                        ours, tid, most, parent = [*more, *(True, None, amount, False)[len(more):]][:4]  # an older one names fewer
                        if (type(pid) is not int or not isinstance(feature, str) or not isinstance(slug, str)
                                or not _num(amount) or amount < 0 or not _num(most) or most < 0):
                            raise ValueError
                    except (TypeError, ValueError, RecursionError):
                        raise BudgetError("A live paid reservation is unreadable. Wait for it to finish.") from None
                    if pid == os.getpid() and ours:
                        run_held += amount
                    else:
                        elsewhere += amount
                    if slug == mine and not (parent is True and name in enclosing):
                        owned += most
                        session += most if name in enclosing else 0.0
                    tasks += [amount] if task and slug == project and tid == task else []
                    if feature == group:
                        pending.append((slug, amount))
                # An unlocked file belonged to a worker that has already exited.
        except FileNotFoundError:
            continue  # the call ended during the scan
    for path in agents:
        _collect_agent(path, live)
    # Same-command calls share both caps. Other commands only occupy daily capacity.
    if not command:
        check(group, est, smaller, day_held=elsewhere + run_held, command=False)
    elif elsewhere:
        check(group, est + run_held, smaller, day_held=elsewhere)
    else:
        check(group, est + run_held, smaller)
    left = None
    if owner is not None:
        from sampo import contract
        why, left = contract.admission(owner, est if cap is None else max(0.01, min(cap, USEFUL_USD)), owned, session)
        if why:
            raise ContractHeld(f"budget: {group} waits: {why}")
        if task:
            check_task(task, owner, held=tasks)
    if why := spend_refusal(group, project, est, pending=pending):
        raise BudgetError(why)
    if day_share is not None:
        if not _num(day_share) or day_share < 0:
            raise BudgetError(f"budget: invalid {group} daily allowance")
        used = spent_in(group, "", "day", strict=True)
        if used + sum(cost for _, cost in pending) + est > day_share + 1e-9:
            raise BudgetError(f"budget: {group} would exceed its daily share including active reservations")
    return left


def _num(v):
    try:
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    except OverflowError:  # an integer outside the range of a finite dollar amount
        return False


def parse_until(text, now=None):
    """T-3902: `budget set --until`: an epoch or an ISO time (UTC when it says so, else local), 'reset' (the week's reset
    as the newest snapshot has it), or 'off' (None). A time already past is refused."""
    now = now or time.time()
    t = str(text or "").strip()
    if t.lower() in ("off", "none"):
        return None
    if t.lower() == "reset":
        return "reset"
    try:
        if re.fullmatch(r"\d+(\.\d+)?", t):
            at = float(t)
        else:
            at = datetime.datetime.fromisoformat(re.sub(r"\s*(UTC|GMT|Z)$", "+00:00", t, flags=re.I)).timestamp()
        _when(at)  # a number past the calendar can't be shown later
    except (ValueError, OverflowError, OSError):
        raise BudgetError(f"budget: --until is a time like 2026-11-11 07:00 UTC, an epoch, 'reset' or 'off', not {t!r}")
    if not math.isfinite(at) or at <= now:
        raise BudgetError(f"budget: the horizon {t!r} is not in the future")
    return at


def set_horizon(until):
    """T-3902: the usage horizon in budget.json: an epoch, 'reset', or None to clear it. Not a cap: it changes no limit."""
    with _edit_budget() as data:
        if until is None:
            data.pop("until", None)
        else:
            data["until"] = until


def set_lift(until, day=None, run=None, *, now=None):
    """T-5563: a dated cap lift (see _lift). `until` is a time in the future, or 'off' / None to clear it; a past time is
    refused and no cap changes. day and run are the raised USD ceilings for that span."""
    try:
        at = parse_until("off" if until is None else until, now)  # None for 'off'; a past time is refused here
    except BudgetError as e:
        raise BudgetError(str(e).replace("the horizon", "the cap lift", 1)) from None
    if at == "reset":
        raise BudgetError("budget: a cap lift needs a date, not 'reset'")
    lift = None
    if at is not None:
        lift = {"until": at}
        for k, v in (("day", day), ("run", run)):
            if v is not None:
                if not _num(v) or v < 0:
                    raise BudgetError(f"budget: the cap lift {k} must be a USD amount of 0 or more")
                lift[k] = float(v)
        if len(lift) == 1:
            raise BudgetError("budget: a cap lift names a ceiling: --day USD, --run USD or both")
    with _edit_budget() as data:
        if lift is None:
            data.pop("lift", None)
        else:
            data["lift"] = lift
    return lift


def horizon(now=None):
    """T-3902: the usage horizon's epoch, or None: no horizon set, a horizon already past (the 75% floor again), or
    'reset' with no weekly reading to take the reset from."""
    now = now or time.time()
    at = _raw().get("until")
    if at == "reset":
        w = forecast(now).get("seven_day")
        at = w["resets_at"] if w else None
    return float(at) if _num(at) and at > now else None


def _today():
    return datetime.date.today().isoformat()  # the user's local day


def ledger(days=1, limit=20000, *, strict=False):
    """The spend rows of the last `days` local days (of the newest `limit` lines; None: every line). T-3580: read from a
    day before since by the rows' UTC stamps (a local day starts up to 14 h either side), not parsed whole: fm ui asked
    on every pane poll."""
    first = datetime.date.today() - datetime.timedelta(days=days - 1)
    since = first.isoformat()
    try:
        with open(_path("spend.jsonl"), "rb") as f:
            c._seek_since(f, (first - datetime.timedelta(days=1)).isoformat().encode())
            start = f.tell()
            lines = f.read().splitlines()
            skipped = max(0, len(lines) - limit) if limit else 0  # a period's total counts every row in it: the cap is only for the pane's polls
            lines = lines[skipped:]
    except FileNotFoundError:
        lines, skipped = [], 0
    except OSError as ex:
        if strict:
            raise BudgetError(f"spend.jsonl is unreadable ({type(ex).__name__}). Paid work waits.") from None
        return []

    def bad(what, n):
        """Paid work waits on one bad row: its line is named, so it can be looked at and mended."""
        with contextlib.suppress(OSError), open(_path("spend.jsonl"), "rb") as f:
            n += f.read(start).count(b"\n")
        return BudgetError(f"{what} (line {n + 1} of {_path('spend.jsonl')}). Paid work waits: mend or remove that line.")
    out, torn = [], None
    for at, line in enumerate(lines, skipped):
        try:
            e = json.loads(line)
            day = e.get("day") if isinstance(e, dict) else None
            if not isinstance(day, str) or datetime.date.fromisoformat(day).isoformat() != day:
                raise ValueError
        except (ValueError, RecursionError):
            torn = at if torn is None else torn
            continue
        if day < since:
            # Appended in date order. A subsequent old row places a torn line outside this window. One written in the window
            # for an earlier day (a receipt settled late) does not.
            if str(e.get("ts") or "")[:10] <= since:
                torn = None
            continue
        if strict and torn is not None:
            raise bad("spend.jsonl contains an unreadable entry in the budget window", torn)
        for key in ("usd", "assumed_usd"):
            usd = e.get(key)
            if usd is not None and (not _num(usd) or usd < 0):
                if strict:
                    raise bad(f"spend.jsonl contains an invalid charge in the budget window: {key} {str(usd)[:40]}", at)
                e[key] = None
        out.append(e)
    if strict and torn is not None:
        raise bad("spend.jsonl ends in an unreadable entry", torn)
    if preview := getattr(_ADMITTED, "preview", None):
        out.extend(row for row in preview if row["day"] >= since)
    return out


_LOCK = threading.RLock()


def reserve(feature, est, smaller="", *, project="", parent=False):
    """Reserve each session's own estimate until the result has been booked."""
    return reserve_group(feature, project, est, smaller=smaller, parent=parent)


def record(feature, usd=None, runs=1, tokens=None, project=None, detail="", minutes=None, child=None, *, recovered=False,
           assumed=None, day=None):
    """One row of the ledger. assumed: the USD to count for the part of this run whose cost nobody knows (see assume). day:
    the local day it was spent on, when that is not today (a receipt settled later)."""
    with _LOCK:
        return _record(feature, usd, runs, tokens, project, detail, minutes, child, recovered=recovered, assumed=assumed, day=day)


def assume(usd, feature, fallback, argv=()):
    """The USD every cap counts for a paid child whose cost is unknown (usd None: it timed out, was killed or printed no
    result line): the feature's estimate (the fallback with no recent run, or with no feature named), or the child's own
    --max-budget-usd in argv when that is higher. None when its cost is known. The row keeps usd null and holds this beside
    it (record's assumed=): a cap may count too much, never too little."""
    if _num(usd) and usd >= 0:
        return None
    est = fallback
    if feature:
        with contextlib.suppress(BudgetError, OSError):  # a ledger that can't be read now never hides that a child ran
            est = estimate(feature, 1, fallback)
    return max((a for a in (est, argv_cap(argv)) if _num(a) and a > 0), default=None)


def charged(row):
    """What one ledger row counts against a cap: its known USD, and what was assumed for its unknown part (see assume)."""
    return (row.get("usd") or 0) + (row.get("assumed_usd") or 0)


def record_cache_miss(session, role, why, tokens, usd):
    """T-10936: one prompt-cache miss as a row of the ledger. Its usd is NOT a spend: spent() and spent_in() sum every row's
    usd against the caps, and a miss is a share of spend already paid for, so the dollars go in the detail (miss_usd=,
    what the miss cost over a hit at cost.miss_cost's WEIGHTS rates). tokens are the cache tokens it re-wrote; the detail
    names the session, the role (main or sub) and why (expiry or prefix)."""
    return record("cache_miss", tokens=tokens, detail=f"{session} {role} {why} miss_usd={usd:.4f}")


CHILD_USE = (("input_tokens", "input"), ("output_tokens", "output"), ("cache_read_input_tokens", "cache_read"),
             ("cache_creation_input_tokens", "cache_write"))  # T-8635: the envelope's usage keys, and the row's
CHILD_MODEL_USE = {"input_tokens": "inputTokens", "output_tokens": "outputTokens",  # modelUsage's (camelCase) names
                   "cache_read_input_tokens": "cacheReadInputTokens", "cache_creation_input_tokens": "cacheCreationInputTokens"}


def _envelope(so, *, prefer_result=False):
    """The last receipt, optionally preferring the answer priced by result()."""
    fallback = None
    for line in reversed((so or "").strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict) and any(k in data for k in ("total_cost_usd", "usage", "modelUsage", "result")):
            if not prefer_result or "result" in data:
                return data
            if fallback is None:
                fallback = data
    return fallback or {}


def login_warning(stdout, *, now=None):
    """T-10930: advisory for this Claude result alone. Never infer units, parse answer prose or store a login date."""
    if not isinstance(stdout, str) or "credential_expires_at" not in stdout:
        return ""
    try:
        data = json.loads(stdout.rstrip().rsplit("\n", 1)[-1])
    except (ValueError, RecursionError):
        return ""
    if not isinstance(data, dict) or data.get("type") != "result":
        return ""
    return _expiry_warning(data.get("credential_expires_at"), now)


def status_warning(stdout, *, now=None):
    """T-10930: the sign-in warning from `claude auth status` (its whole multi-line JSON, loginExpiresAt), with the same
    rule as login_warning; '' when the status says nothing near, or does not parse."""
    if not isinstance(stdout, str) or "loginExpiresAt" not in stdout:
        return ""
    try:
        data = json.loads(stdout)
    except (ValueError, RecursionError):
        return ""
    return _expiry_warning(data.get("loginExpiresAt") if isinstance(data, dict) else None, now)


def _expiry_warning(value, now=None):
    """T-10930: the warning for one sign-in expiry string (ISO 8601 with a zone), within 10 days or past; '' otherwise."""
    if not isinstance(value, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,9})?"
            r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value) or value.endswith("-00:00"):
        return ""
    try:
        expiry = datetime.datetime.fromisoformat(value)
        left = expiry - (now or datetime.datetime.now(datetime.timezone.utc))
    except (ValueError, OverflowError, RecursionError):
        return ""
    if left > datetime.timedelta(days=10):
        return ""
    if left <= datetime.timedelta():
        return "Claude reported a past sign-in expiry. Check the login before another unattended run."
    days = math.ceil(left.total_seconds() / 86400)
    return (f"Claude sign-in expires within {days} day{'s' if days != 1 else ''} and may end up to 3 days earlier. "
            "Renew the login before unattended work.")


def session_hash(sid):
    """The same non-raw join key for a launched worker, spend and its final envelope."""
    if isinstance(sid, str) and re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", sid):
        return hashlib.sha256(sid.lower().encode()).hexdigest()[:24]


def transcript_usage(cwd, key):
    """Estimate interrupted worker usage from that exact transcript only. No price inference."""
    from sampo import cost
    if not cwd or not key:
        return None
    folder = cost.transcripts_dir(cwd)
    try:
        with os.scandir(folder) as entries:
            paths = [e.path for e in entries if e.name.endswith(".jsonl") and session_hash(e.name[:-6]) == key]
        if len(paths) != 1:
            return None
        messages = {}
        with c.open_regular(paths[0]) as f:
            left = 32 * 1024 * 1024
            if os.fstat(f.fileno()).st_size > left:
                return None
            while line := f.readline(left + 1):
                left -= len(line)
                if left < 0:
                    return None
                try:
                    e = json.loads(line)
                except (ValueError, RecursionError):
                    continue
                if (not isinstance(e, dict) or e.get("type") != "assistant" or e.get("isSidechain")
                        or session_hash(e.get("sessionId")) != key):
                    continue
                m = e.get("message")
                if (isinstance(m, dict) and isinstance(m.get("id"), str) and m["id"]
                        and isinstance(m.get("usage"), dict)):
                    # One reply can span several blocks. Keep the last usage, as cost.scan does.
                    messages[m["id"]] = m["usage"]
        usage = {name: sum(_int(u.get(src)) for u in messages.values()) for src, name in CHILD_USE}
        return usage if any(usage.values()) else None
    except (OSError, OverflowError, ValueError):
        return None


def child_use(env):
    """One counter set for a spend receipt and its review. Never add per-model counts to an explicit total."""
    if not isinstance(env, dict):
        env = {}
    usage, mu = env.get("usage"), env.get("modelUsage")
    if not isinstance(usage, dict):
        usage = {}
        if isinstance(mu, dict):
            usage = {k: sum(_int(u.get(v)) for u in mu.values() if isinstance(u, dict)) for k, v in CHILD_MODEL_USE.items()}
    return {name: _int(usage.get(src)) for src, name in CHILD_USE}


# Aliases, Claude version IDs (both family positions), provider prefixes and context variants.
# A pricing estimate or a substring of an arbitrary deployment name cannot identify a reply.
_CLAUDE_FAMILY = re.compile(
    r"(?:(?:[a-z]{2,8}\.)?anthropic[./])?(?:claude-(?:[0-9]+(?:[.-][0-9]+)?-)?)?"
    r"(haiku|sonnet|opus|fable)(?:[.-](?:[0-9]+|latest)){0,4}(?:-v[0-9]+:[0-9]+|@[0-9]{8})?(?:\[1m\])?",
    re.I | re.ASCII)


def _reply_family(name):
    if isinstance(name, str) and len(name) <= 128 and (m := _CLAUDE_FAMILY.fullmatch(name)):
        return m[1].lower()
    return None


def _model_mismatch(requested, usage):
    """Refuse only when all possible answering families exclude the requested one.
    Helpers with explicit zero output do not answer. A mixed or unknown receipt is inconclusive."""
    wanted = _reply_family(requested)
    if not wanted or not isinstance(usage, dict):
        return None
    reported = set()
    for name, row in usage.items():
        if not isinstance(row, dict):
            return None
        if "outputTokens" in row:
            tokens = row["outputTokens"]
            if type(tokens) is not int or tokens < 0:
                return None
            if not tokens:
                continue
        family = _reply_family(name)
        if family is None or family == wanted:
            return None
        reported.add(family)
    if reported:
        return f"model mismatch: requested {wanted}, reported {', '.join(sorted(reported))}"
    return None


def child_fields(so, task=None, role=None, model=None, *, check_model=False):
    """T-8635: what a paid child's claude -p output adds to its spend row, as record(child=...): task and role (the
    caller's), model (the envelope's modelUsage names, else the model asked for), use {input, output, cache_read,
    cache_write} (the envelope's usage, else the sum of its modelUsage; zeros where it says nothing) and cache_billed:
    True when the envelope gives total_cost_usd, since the CLI prices the cache reads and writes inside that total, so
    no caller re-prices them; False for a plain-text or cut-off child. Never raises."""
    # Match result()'s priced answer even when the caller did not request a model check.
    env = _envelope(so, prefer_result=True)
    mu = env.get("modelUsage") if isinstance(env.get("modelUsage"), dict) else {}
    use = child_use(env)
    names = ", ".join(sorted(str(m) for m in mu)) or model or None
    fields = {"task": task or None, "role": role or None, "model": names, "use": use,
              "cache_billed": _num(env.get("total_cost_usd"))}
    if check_model and "result" in env and (why := _model_mismatch(model, mu)):
        fields["model_mismatch"] = why  # fixed family names only, no answer, command or stderr
    usage = env.get("usage")
    cache = usage.get("cache_creation") if isinstance(usage, dict) else None
    if isinstance(cache, dict) and (hour := _int(cache.get("ephemeral_1h_input_tokens"))):
        fields["cache_write_1h"] = min(hour, use["cache_write"])
    key = session_hash(env.get("session_id"))
    if key:
        fields["session_hash"] = key
    return fields


def _int(v):
    return int(v) if _num(v) and v > 0 else 0


RUN = {"usd": 0.0, "assumed": 0.0}  # T-2871: what this command has spent so far (assumed: the unknown part of it); one process is one command (no caller is a server)


def session_effort():
    """T-7558: the effort each session runs at, logged with its spend, closes and steers: the lead's (CLAUDE_EFFORT, the level
    Claude Code exports to the session; the older CLAUDE_CODE_EFFORT_LEVEL is the fallback, "unset" where neither is set) and
    the orchestrator's (FOREMAN_EFFORT; "mapped" where it is unset: the per-lane effort mapping runs), lowercased. Each value
    is capped at 32 characters (T-8420 review): an env value is data, and every ledger line that carries it stays one short line."""
    def one(*names):
        for name in names:
            v = (os.environ.get(name) or "").strip().lower()[:32]
            if v:
                return v
        return ""
    return {"lead": one("CLAUDE_EFFORT", "CLAUDE_CODE_EFFORT_LEVEL") or "unset", "orchestrator": one("FOREMAN_EFFORT") or "mapped"}


def _record(feature, usd, runs, tokens, project, detail, minutes=None, child=None, *, recovered=False, assumed=None, day=None):
    source = feature
    if assumed and not (_num(usd) and usd >= 0):
        usd = None  # a NaN or a negative cost is no cost: unknown, and counted as assumed
    if not recovered:  # a detached worker's charge belongs to its launch, never to the collecting command
        feature = os.environ.get("FOREMAN_SPEND_AS") or feature
        if tower := os.environ.get("FOREMAN_SPEND_TOWER"):
            detail = f"tower:{tower} {detail}"
        RUN["usd"] += (usd or 0) + (assumed or 0)
        RUN["assumed"] += assumed or 0
    e = {"ts": c.now(), "day": day or _today(), "feature": feature, "usd": round(usd, 4) if usd is not None else None,
         "runs": runs, "tokens": tokens, "project": project, "detail": c.fit(str(detail), 120),
         "effort": None if recovered else session_effort()}  # T-7558: the session effort this spend ran under
    if assumed:  # beside usd, never in it: usd stays what the child said it cost (null: unknown)
        e["assumed_usd"] = round(assumed, 4)
    if source != feature:
        e["source_feature"] = source
    if minutes:  # T-8996: the wall minutes the run took, for the payback meter (a row without it counts none)
        e["minutes"] = round(minutes, 2)
    if not recovered and os.environ.get(NIGHT_ENV):  # the night's own limit counts the rows that name it, and no others
        e["night"] = os.environ[NIGHT_ENV]
    e.update({k: v for k, v in (child or {}).items() if v is not None})  # T-8635: a paid child's task, role, model, use
    os.makedirs(c.state_dir(), exist_ok=True)
    c.append_line(c.worker_log("spend.jsonl") or _path("spend.jsonl"), json.dumps(e) + "\n", nofollow=True)  # T-13998: a planted link is OSError, not a write (T-7979: a worker's own folder)
    return e


def spent(day_rows=None):
    rows = ledger(limit=None) if day_rows is None else day_rows
    return (round(sum(charged(e) for e in rows), 4),
            sum(e.get("tokens") or 0 for e in rows
                if str(e.get("source_feature") or e.get("feature") or "").startswith("subagent")))


RECENT_RUNS, LEDGER_SCAN = 20, 200_000  # T-3984: a feature's runs averaged, and the ledger lines read back to find them


def _spend_tail(f):
    """Physical ledger lines, newest first. Keep the split record across blocks and omit only the terminal newline."""
    end, carry = f.seek(0, os.SEEK_END), None
    while end:
        n = min(end, 64 << 10)
        end -= n
        f.seek(end)
        raw = f.read(n)
        if len(raw) != n:
            raise BudgetError("spend.jsonl changed during estimation. Retry after the ledger settles.")
        lines = raw.split(b"\n")
        if carry is None:
            if not lines[-1]:
                lines.pop()
        else:
            lines[-1] += carry
        if end:
            carry = lines.pop(0)
        yield from reversed(lines)


def _recent_runs(feature):
    """T-3984, T-8330: read at most LEDGER_SCAN lines once, keeping only the newest priced runs.
    A builder includes old run rows and run.build. Escaped JSON always reaches the exact group test."""
    needle = b'"' + feature.encode("utf-8", "surrogatepass") + b'"' if isinstance(feature, str) else b""
    found = []
    try:
        with open(_path("spend.jsonl"), "rb") as f:
            for _, line in zip(range(LEDGER_SCAN), _spend_tail(f)):
                if needle not in line and b"\\" not in line and not (
                        feature == "builder" and (b'"run"' in line or b'"run.build"' in line)):
                    continue
                try:
                    e = json.loads(line)
                except (ValueError, RecursionError):
                    continue
                if (isinstance(e, dict) and _in_group(e, feature) and _num(e.get("usd")) and e["usd"] > 0
                        and not e.get("assumed_usd") and not e.get("estimated")  # only a cost somebody told says what one costs
                        and _num(e.get("runs")) and e["runs"] > 0):
                    found.append(e)
                    if len(found) >= RECENT_RUNS:
                        break
    except FileNotFoundError:
        return []
    return found[::-1]


def run_reserve(model, budget, fallback=0.5):
    """T-3975: the USD one run of `model` reserves: the fallback scaled by the model's price against the dearest family's
    (a Haiku run reserves a fifth of an Opus run's, not the flat 0.50 of a 5x dearer one), never past its --budget. A
    model with no price (a local one, none named) keeps the fallback as its cap; no budget is no cap, never a zero."""
    from sampo import cost  # the price table; cost reads no budget, so this is not a cycle, and a lazy read keeps this light
    rows = cost.prices().get("families") or {}
    row = rows.get(cost.model_family(model)[0])
    dearest = max(rows.values(), key=lambda r: r["input"] + r["output"], default=None)
    per = fallback if row is None or dearest is None else fallback * (row["input"] + row["output"]) / (dearest["input"] + dearest["output"])
    return min(per, budget) if budget and budget > 0 else per


def estimate(feature, runs, fallback, model=None, budget=None):
    """USD for `runs` more runs of a feature: its recent mean cost per run, else the run's reservation (run_reserve: the
    fallback priced by the model and capped at --budget). A recent mean is capped at --budget too: a run can't spend past it."""
    recent = _recent_runs(feature)
    if recent:
        per = sum(e["usd"] for e in recent) / sum(e["runs"] for e in recent)
        per = min(per, budget) if budget and budget > 0 else per
    else:
        per = run_reserve(model, budget, fallback)
    return round(per * runs, 4)


SNAP_SPAN = 6 * 3600  # T-2752: a snapshot this much older than the newest is another session's past, not the usage now


def session_snapshots():
    """T-7313: the statusline snapshots only, sessions/<sid>.json. A dotted stem is a side file, not a snapshot:
    <sid>.readseen-<who>.json (T-6064) and <sid>.outlined-<agent>.json are written beside them and must never be read as
    one, or the newest three files hold no rate_limits and usage reads as unknown."""
    return [p for p in glob.glob(os.path.join(c.state_dir(), "sessions", "*.json"))
            if "." not in os.path.basename(p)[:-len(".json")]]


def _recent_snaps():
    """The newest statusline snapshots, newest first, none more than SNAP_SPAN older than the newest: another session's
    stale reading (a previous subscription's) must never stand in for this session's."""
    snaps = []
    for path in session_snapshots():
        try:
            snaps.append((os.path.getmtime(path), path))
        except OSError:  # removed since the listing (another session's cleanup): it is no snapshot any more
            continue
    if not snaps:
        return []
    snaps.sort()
    newest = snaps[-1][0]
    return [s for m, s in reversed(snaps[-3:]) if newest - m <= SNAP_SPAN]


READ_STALE_S = 6 * 3600  # T-4669: a statusline reading this old is not the usage now (unknown, never over)


def _ago(s):
    """T-4669: how long before now a reading was taken, as a lean's line words it ('just now', '42 min ago', '3 h ago')."""
    if s < 60:
        return "just now"
    return f"{int(s // 60)} min ago" if s < 3600 else f"{s / 3600:.0f} h ago"


def reading(w, read, now=None):
    """T-4671: THE age rule, the one place it lives: every reader of a statusline figure asks here. One window of a
    snapshot ({used_percentage, resets_at}) that was read at epoch `read` gives (used %, its reset as epoch seconds or
    None), or None when it holds no figure. A window whose reset has passed reads 0 (it emptied since the snapshot); one
    read more than READ_STALE_S ago, whose reset (or whose lack of one) cannot say it still stands, gives used None:
    unknown, never over and never the old figure. A reset in milliseconds is read as the same instant in seconds."""
    now = now or time.time()
    w = w if isinstance(w, dict) else {}
    raw = w.get("resets_at")
    used, resets = w.get("used_percentage"), c.epoch_seconds(raw)
    # T-3343 review: a NaN or infinite reading is no figure, not one to narrow the cap on. T-12527 review: nor is one whose
    # reset is present but not a finite number ("soon", NaN, inf): only an absent reset (None) is a window with no reset
    if not _num(used) or (raw is not None and (resets is None or not _num(resets))):
        return None
    if resets is not None and resets <= now:
        return 0, resets
    return (None if now - read > READ_STALE_S else used), resets


def _windows(now=None):
    """T-4671: what the newest usable statusline snapshot says, through `reading`: {used: {window: %, week_gone: share
    of the week gone by}, resets: {window: epoch seconds}, read: when that snapshot was read, stale: {window: when the
    newest snapshot whose figure for it was too old to stand was read}}. `read` is None with no usable figure."""
    now, stale = now or time.time(), {}
    for path in _recent_snaps():
        try:
            with open(path, encoding="utf-8") as f:
                rl = json.load(f).get("rate_limits") or {}
            read = os.path.getmtime(path)
            out, resets = {}, {}
            for k in WINDOWS:
                got = reading(rl.get(k), read, now)
                if got is None:
                    continue
                if got[0] is None:
                    stale.setdefault(k, read)
                    continue
                out[k] = got[0]
                if got[1] is not None:
                    resets[k] = got[1]
                if k == "seven_day" and got[1] is not None and got[1] > now:  # a reset past: no pace
                    out["week_gone"] = 1 - min(got[1] - now, 7 * 86400) / (7 * 86400)  # clamped: a clock behind the reset
        except (OSError, ValueError, AttributeError):
            continue
        if out:
            return {"used": out, "resets": resets, "read": read, "stale": stale}
    return {"used": {}, "resets": {}, "read": None, "stale": stale}


def _limits():
    """T-4669: (rate_limits(), when the snapshot it comes from was read, as epoch seconds or None): see `reading`."""
    w = _windows()
    return w["used"], w["read"]


def unknown_why(window=None, now=None):
    """T-4671: why a usage figure is unknown although a statusline snapshot holds one, 'last read 9 h ago, over the 6 h a
    reading stands'; None when none does or the figure stands. `window` (seven_day): that window's figure;
    none: every figure (none stands). What a reader shows beside 'unknown'."""
    now = now or time.time()
    w = _windows(now)
    if window:
        at = None if w["used"].get(window) is not None else w["stale"].get(window)
    else:
        at = None if w["used"] else max(w["stale"].values(), default=None)
    if at is None:
        return None
    return f"last read {_ago(now - at)}, over the {READ_STALE_S // 3600} h a reading stands"


def rate_limits():
    """{"seven_day": %, "week_gone": share of the week gone by} from the newest statusline snapshot
    that has any; a window whose reset time has passed reads as 0 (it emptied since the snapshot). T-4669: see _limits."""
    return _limits()[0]


WINDOWS = {"seven_day": 7 * 86400}  # T-3848: Claude Code's 5-hour window is not read; a window that reports one is ignored
PROJ_CEIL = 1e300  # T-12527: the largest projection forecast reports; past it (an overflow) the window still narrows the cap


def forecast(now=None):
    """T-0973: per usage window in the newest statusline snapshot, {used, resets_at, projected (percent at reset at
    the pace so far), full_at (when it fills, if before the reset; else None)}. A straight line from the window's
    start: early in a window the projection swings, which the caller says. T-4671: the readings come through `reading`
    (_windows): one too old to stand, or whose reset has passed, gives no window (see unknown_why)."""
    now = now or time.time()
    w = _windows(now)
    out = {}
    for k, span in WINDOWS.items():
        used, resets = w["used"].get(k), w["resets"].get(k)
        if not _num(used) or (resets is not None and resets <= now):
            continue  # no reading that stands (NaN or infinite included), or a reset already past: no pace to tell
        if resets is None:  # T-12527 review: a fresh reading with no reset stands as its used figure; no pace to project
            out[k] = {"used": used, "resets_at": None, "projected": None, "full_at": None, "gone": None}
            continue
        left = min(resets - now, span)  # T-3343 review: a local clock behind the reset reads more than a span left: none gone
        gone = span - left
        rate = used / gone if gone > 0 else 0  # percent per second so far
        full_at = now + (100 - used) / rate if rate and used < 100 else (now if used >= 100 else None)
        # T-12527: an absurd finite reading overflows rate * left to inf, and figure drops a non-finite projection: clamp it
        projected = round(max(-PROJ_CEIL, min(used + rate * left, PROJ_CEIL)), 1)
        out[k] = {"used": used, "resets_at": resets, "projected": projected,
                  "full_at": full_at if full_at is not None and full_at < resets else None,
                  "gone": round(gone / span, 4)}  # T-3343: the share of the window gone, so a young pace can be told
    return out


QUOTA_FREE = 60  # T-3343: a window projected to end its reset at or under this percent leaves the builder cap at its base
QUOTA_FULL = 100  # T-3343: at this projection (or more) the cap is 1; between the two it falls in a straight line
QUOTA_MIN_SHARE = 0.1  # T-3343 review: a window less than this share of its span gone projects from too few seconds to narrow the cap


def figure(w):
    """T-3343 review: the percent a window is taken to reach. Once QUOTA_MIN_SHARE of its span is gone, its projection.
    Before that, a blend from its used figure (at 0 gone) up to its projection, linear in the share gone: a projection
    from seconds into a window is noise, but the used figure alone misses a fast pace (62% after 10 min). None when
    the window carries no finite figure to start from."""
    proj, used, g = w.get("projected"), w.get("used"), w.get("gone")
    if not (_num(g) and g < QUOTA_MIN_SHARE):
        return proj if _num(proj) else (float(used) if _num(used) else None)  # no projection (no reset): the used figure
    if not _num(used):
        return None
    if not _num(proj):
        return float(used)
    return used + (proj - used) * (max(0.0, g) / QUOTA_MIN_SHARE)


def _worst(windows):
    """T-3343: the highest figure (figure) among the windows that carry a finite one (forecast's shape), or None."""
    vals = [v for v in (figure(w) for w in (windows or {}).values() if isinstance(w, dict)) if v is not None]
    return max(vals) if vals else None


def quota_ceiling(base, windows):
    """T-3343: the builder cap under `sampo lane max auto`. `windows` is forecast()'s shape. The base while no window
    projects past QUOTA_FREE at its reset (or no reading stands), then a straight line down to 1 as the worse window
    projects to QUOTA_FULL, floored, never below 1 and never above base."""
    worst = _worst(windows)
    if worst is None or worst <= QUOTA_FREE:
        return base
    frac = min(1.0, (worst - QUOTA_FREE) / (QUOTA_FULL - QUOTA_FREE))
    return max(1, min(base, math.floor(base - (base - 1) * frac)))


def narrowing_window(windows):
    """T-3343: the window whose projection narrows the cap (the worst one, past QUOTA_FREE), or None when none does."""
    n = narrowing(windows)
    return n[0] if n else None


def narrowing(windows):
    """T-3343 review: (window, its figure (what the cap read), whether that figure is still a young blend), for the
    window that narrows the cap; None when none does."""
    worst = _worst(windows)
    if worst is None or worst <= QUOTA_FREE:
        return None
    win = next(k for k, w in windows.items() if isinstance(w, dict) and figure(w) == worst)
    w = windows[win]
    return win, figure(w), _num(w.get("gone")) and w["gone"] < QUOTA_MIN_SHARE


def narrowing_note(windows):
    """T-3343 review: the words `sampo lane max auto` prints for the narrowing window: its name, and the figure the cap
    read (its projection, or the young blend); '' when no window narrows the cap."""
    n = narrowing(windows)
    if n is None:
        return ""
    win, fig, young = n
    names = {"seven_day": "weekly"}
    how ="young, blended toward its pace" if young else "projected"
    return f"narrowed by the {names.get(win, win)} window at {round(fig, 1):g}% ({how})"


def samples():
    """T-3902: the weekly usage samples, oldest first: {ts, used, resets} (the newest SAMPLE_KEEP; bad rows skipped).
    T-14080: only this session's account's rows (see _mine)."""
    from sampo import accounts
    cur = accounts.here_name()
    rows = []
    for e in c.tail_jsonl(_path("usage-samples.jsonl"), SAMPLE_KEEP):
        if isinstance(e, dict) and all(_num(e.get(k)) for k in ("ts", "used", "resets")) and _mine(e, cur):
            rows.append(e)
    return rows


def _mine(e, acct):
    """T-14080: whether a sample row is account `acct`'s (None: no pool). A row written before accounts were kept names
    none: it is the one account's history while there is no pool (so a single-account week keeps its samples), and
    unknown once a pool names accounts."""
    if not isinstance(e, dict):
        return False
    return e["account"] == acct if "account" in e else acct is None


def note_snapshot(rate_limits_obj, now=None):
    """T-3902: the statusline's snapshot adds this week's reading to the samples ring under the project's state: one row
    per SAMPLE_EVERY (a reading within that of the last row is not kept), the newest SAMPLE_KEEP kept. A reading of a
    week already reset, or with no reset time, is not a sample."""
    now = now or time.time()
    w = rate_limits_obj.get("seven_day") if isinstance(rate_limits_obj, dict) else None
    if not isinstance(w, dict):
        return
    used, resets = w.get("used_percentage"), c.epoch_seconds(w.get("resets_at"))  # T-4671: seconds or milliseconds
    if not _num(used) or not _num(resets) or not 0 < resets - now <= WINDOWS["seven_day"]:
        return
    path = _path("usage-samples.jsonl")
    os.makedirs(c.state_dir(), exist_ok=True)
    from sampo import accounts  # T-14080: a row belongs to the account whose statusline wrote it (None: no pool)
    acct = accounts.here_name()
    with _SAMPLE_LOCK:  # T-3918: the threads of one process, then the flock every process's ring write takes
        lk = c.lock_wait(path + ".lock", 2.0)  # T-3918: a statusline reading waits at most 2 s for another process's trim
        # T-12392: a file system with no flock gets the ring unlocked from lock_wait, so its reading is kept all the same. A
        # busy ring (another process mid-trim, lk None) still keeps the row, appended untrimmed: the next locked writer trims
        try:
            # T-14080: the gap is kept per account, so one account's rows never hold back another's reading
            last = [e for e in c.tail_jsonl(path, 64) if _mine(e, acct)]
            prev = last[-1].get("ts") if last else None
            if _num(prev) and 0 <= now - prev < SAMPLE_EVERY:
                return
            c.append_line(path, json.dumps({"ts": round(now, 1), "used": used, "resets": int(resets),
                                            "account": acct}) + "\n")
            if lk is None:
                return
            with open(path, "rb") as f:
                lines = f.read().splitlines()
            if len(lines) > SAMPLE_KEEP:  # the ring: the newest rows only
                c.write_atomic(path, b"\n".join(lines[-SAMPLE_KEEP:]).decode("utf-8") + "\n")
        finally:
            if lk is not None:
                lk.close()  # the flock goes with the file


def weekly_rate(now=None):
    """T-3902: this week's burn rate over the last RATE_SPAN, in % per hour: the change between its oldest and newest
    samples in that span. None when there are fewer than two of them, or they are under 15 min apart (a 1% step over a
    shorter span can't tell a rate)."""
    now = now or time.time()
    rows = [e for e in samples() if e["ts"] >= now - RATE_SPAN]  # no upper bound: a row stamped a tick ahead (rounding) still counts
    if not rows:
        return None
    same = [e for e in rows if e["resets"] == rows[-1]["resets"]]
    span = same[-1]["ts"] - same[0]["ts"]
    if len(same) < 2 or span < 900:
        return None
    return max(0.0, (same[-1]["used"] - same[0]["used"]) * 3600 / span)


def hours_to_cap(week, rate):
    """T-6221: the hours until the week reaches 100% at the recent burn rate (% per hour), or None: no weekly reading, an
    unknown rate, or a flat or falling week. An unknown rate never holds, as in pace()."""
    if not _num(week) or not _num(rate) or rate <= 0:
        return None
    return max(0.0, (100 - week) / rate)


CLEAN_STOP_PCT = 97  # T-14641: weekly usage from here on is the last stretch: finish, hand over, start nothing new
CLEAN_STOP_HOURS = 1.0  # ... and so is an hour or less at the recent rate, from CLEAN_STOP_FLOOR on
CLEAN_STOP_FLOOR = 90
CLEAN_STOP_NOW = 99  # past this a running session is wrapped up too: its work saved, to be resumed after the reset


def clean_stop(now=None):
    """T-14641: {"used", "minutes", "resets", "line", "now" (wrap up what runs too)} while the week's usage is about to run
    out, else None: the moment to stop at a clean point, before the limit cuts a session off in the middle. No matter of
    pace: `drive --pace off` keeps working to the end, and this is the end. The figure is carried forward from the last
    reading at the recent rate, since nothing refreshes it while only headless sessions work (a reading over READ_STALE_S
    old is none). None with no reading, or with room on another account."""
    now = now or time.time()
    w = _windows(now)
    used, read = w["used"].get("seven_day"), w["read"]
    if not _num(used) or _pool_has_room(now, 100 - CLEAN_STOP_PCT):  # accounts that are all on their last stretch are no room
        return None
    rate = weekly_rate(now)
    if _num(rate) and _num(read):
        used = min(100.0, used + rate * max(0.0, now - read) / 3600)
    hours = hours_to_cap(used, rate)
    if used < CLEAN_STOP_PCT and not (used >= CLEAN_STOP_FLOOR and hours is not None and hours <= CLEAN_STOP_HOURS):
        return None
    minutes, resets = None if hours is None else round(hours * 60), w["resets"].get("seven_day")
    line = (f"weekly usage {used:.0f}%" + (f", about {minutes} min left at the recent rate" if minutes is not None else "")
            + (f", resets {time.strftime('%a %H:%M', time.localtime(resets))}" if resets else ""))
    return {"used": used, "minutes": minutes, "resets": resets, "line": line, "now": used >= CLEAN_STOP_NOW}


def pace(week, now=None):
    """T-3902: the weekly pace against the horizon, or None (no horizon, or no weekly reading). allowance: the % per hour
    left for the hours to the horizon; rate: the recent burn (weekly_rate); projected: the % at the horizon at that rate;
    hold: the rate is over PACE_HOLD times the allowance (an unknown rate never holds), or the week is full."""
    now = now or time.time()
    until = horizon(now)
    if until is None or not _num(week):
        return None
    hours = (until - now) / 3600
    allowance = max(0.0, 100 - week) / hours
    rate = weekly_rate(now)
    hold = week >= 100 or (rate is not None and rate > PACE_HOLD * allowance)
    return {"used": week, "rate": None if rate is None else round(rate, 3), "allowance": round(allowance, 3),
            "projected": None if rate is None else round(week + rate * hours, 1), "until": until,
            "hold": hold and not _pool_has_room(now)}


def _pool_has_room(now, above=0):
    """T-6403: with two or more usable accounts, the next start goes to the one with the most headroom, so a pool with
    room holds no work. above: the headroom in percent that is no room yet (T-14641). ponytail: the pick is the pool's,
    not the account this weekly reading came from; add that when the statusline names its account."""
    from sampo import accounts
    if len(accounts._usable()) < 2:
        return False
    pick = accounts.pick(now)
    return bool(pick) and accounts.headroom(pick["name"], now) > above


def weekly_lean(p=None):
    """T-3049: whether weekly usage leans the project (p, else the one holding the cwd): False once the user turned its
    pace off (sampo drive on --pace off: "remove the weekly usage 80% lean on this project specifically"); the
    spend caps still hold. No project, or an unreadable one, leans as before."""
    try:
        p = p or c.find_project(os.getcwd())
        return not (p and c.read_meta(p).get("pace_drops") is False)
    except Exception:
        return True


def stop_percent(p=None):
    """T-8478: the weekly usage percent past which the project leans (usage_high, subagent_pause) and no headless run
    starts (pilotsig.budget_high): the project's own setting (sampo budget set --stop-percent N), STOP_PERCENT when it
    has none. No project, or an unreadable one, gets the default."""
    try:
        p = p or c.find_project(os.getcwd())
        v = c.read_meta(p).get("usage_stop") if p else None
        if isinstance(v, (int, float)) and not isinstance(v, bool) and 1 <= v <= 100:
            return v
    except Exception:
        pass
    return STOP_PERCENT


def set_stop_percent(pct, p):
    """T-8478: the project's usage stop percent, 1 to 100 (sampo budget set --stop-percent N)."""
    _check_stop_percent(pct)
    c.update_meta(p, usage_stop=pct)


def _check_stop_percent(pct):
    if not (isinstance(pct, (int, float)) and not isinstance(pct, bool) and math.isfinite(pct) and 1 <= pct <= 100):
        raise BudgetError(f"budget: --stop-percent is a percent from 1 to 100, not {pct!r}")


def set_pace_bar(pct, p, because=None, project=None):
    """T-8474: this project's weekly lean bar (sampo drive on --pace-bar N, the same setting as budget set
    --stop-percent): 1 to 100, or 0 to clear it back to the default. Raising the bar lets headless runs spend further,
    so it needs --because and is recorded as a costly decision. Returns the bar in force."""
    new = STOP_PERCENT if pct == 0 else pct
    _check_stop_percent(new)
    with c.lock(p.dir):
        meta = c.read_meta(p)
        prev = stop_percent(p)
        if new > prev and not (because or "").strip():
            from sampo import cli
            raise cli.UsageError('raising the weekly usage stop needs --because "<why>" (recorded as a costly decision)')
        meta["usage_stop"] = None if pct == 0 else pct
        c.write_meta(p, meta)
    if new > prev:
        import argparse
        from sampo import cli
        cli.cmd_decide(argparse.Namespace(
            project=project, json=False, list=False, review=False, n=30, task=None,
            decision=f"budget raised: usage stop {prev:g}% → {new:g}%", why=because,
            rejected="", kind="costly", reverses=None))
    return stop_percent(p)


def usage_high(p=None):
    """'weekly usage 85% (read 3 h ago)' when the newest statusline snapshot is past the project's stop percent (80 by
    default) weekly, else None: the same thresholds as foreman-ui's economy mode (T-0198). T-3848: no 5-hour rule.
    The weekly rule skips a project that turned it off. T-4669: a reading past its reset or older than READ_STALE_S is
    unknown (None), and the line says when the figure was read."""
    u, read = _limits()
    note = f" (read {_ago(time.time() - read)})" if read is not None else ""
    if u.get("seven_day", 0) >= stop_percent(p) and weekly_lean(p):
        return f"weekly usage {u['seven_day']:g}%{note}"
    return None


def subagent_pause(p=None):
    """Why subagents should wait, or None (T-0320): weekly usage ahead of the week's
    pace — more than 10 points past the share of the week gone by, never before 75% (the user, T-0364: "the budget
    stuff shouldn't matter until 75% usage") and never past 90%. T-8478: both bounds move with the project's stop
    percent (80 by default: 75 and 90 stay), so a project that stops at 95 waits no earlier than 90.
    Unknown usage never pauses. T-3902: with a horizon
    (budget set --until) the weekly part is the recent rate against the allowance to it instead: it holds while the
    rate is over PACE_HOLD times the allowance, and releases when it falls under, with no 75% floor."""
    u, read = _limits()
    note = f" (read {_ago(time.time() - read)})" if read is not None else ""  # T-4669: when the figure was read
    week, gone = u.get("seven_day"), u.get("week_gone")
    if horizon() is not None:
        pc = pace(week)
        if pc and pc["hold"] and weekly_lean(p) and (week or 0) >= HORIZON_FLOOR + stop_percent(p) - STOP_PERCENT:  # T-8478: the project's stop moves the floor
            return (f"weekly usage {week:g}%{note}, {pc['rate'] or 0:g}%/h recent rate over the "
                    f"{pc['allowance']:g}%/h allowance")
        return None
    stop = stop_percent(p)  # T-8478: the default 80 keeps the bounds 75 and 90 (both shift by the project's offset)
    shift = stop - STOP_PERCENT
    if week is not None and week >= max(PACE_FLOOR + shift,
                                         min(90 + shift, 100 * gone + 10 if gone is not None else stop)) \
            and weekly_lean(p):  # the project lookup only once past the bar
        return f"weekly usage {week:g}%{note}" + (f" with {100 * gone:.0f}% of the week gone"
                                                  if gone is not None else "")
    return None


def degrade(p=None, feature=None):
    """T-0449: why optional work (the drive's side tasks, the friction pass, brainstorm deepening) is dropped, or None:
    the pace subagents wait on, or (T-1080, given a project) its spent risk budget. Never a cap: check() still refuses
    what's over one, and required gates still run. T-8996: given `feature` (a FEATURES name), a feature the payback meter
    turned down names that too, after the pace and the risk budget."""
    why = _degrade(p)
    return why or (turned_down(feature, p) if feature else None)


def _degrade(p=None):
    pace = None if p is not None and c.read_meta(p).get("pace_drops") is False else subagent_pause(p)  # T-2327
    if pace or p is None:
        return pace
    from sampo import risk
    return risk.slowed(p)


# T-8996: the payback meter. Each optional feature that spends model money: where its spend lands in spend.jsonl (the
# feature names `record` writes), the ledger events that measure it (kind, the outcome one credits, the data fields that
# credit it) and the cheapest setting it is turned down to. A feature whose events are never logged is "unmetered" and is
# never turned down: nothing then says it loses.
PAYBACK_DAYS = 14  # the window the meter reads
PAYBACK_MIN_RUNS = 5  # fewer recorded runs than this is under-sampled: too little to call a loss
PAYBACK_TTL = 3600  # seconds a reading stands before turned_down re-reads the ledger (given a project)
MINUTE_USD = 0.10  # one minute of a lane's wait, in USD
FIX_ROUND_USD, REVIEW_USD = 0.60, 0.15  # what one fix round / one review costs when the ledger holds no run of it
# what one outcome is worth: (the spend feature of the stage it saved: its mean run is the USD, the default when none
# ran, the minutes it saved)
OUTCOMES = {"fix_rounds_avoided": ("fix", FIX_ROUND_USD, 15.0), "reviews_skipped": ("audit", REVIEW_USD, 3.0),
            "first_passes_gained": ("fix", FIX_ROUND_USD, 15.0)}
FEATURES = {
    "review_lenses": {
        "spend": ("audit",), "cheapest": "the light lenses (intent, adversary) on haiku",
        "credits": (("pilot_lens", "fix_rounds_avoided", {"verdict": "changes needed", "cached": False}),
                    ("pilot_lens", "reviews_skipped", {"cached": True}))},
    "shadow_lanes": {
        "spend": ("shadow",), "cheapest": "no shadow builds",
        "credits": (("local_build_parity", "first_passes_gained", {"tests_pass": True, "claude_pass": True}),)},
    "cards": {
        "spend": ("cards_grow", "cards_author", "cards"), "cheapest": "the shipped cards only (no authoring)",
        "credits": (("card_injected", "first_passes_gained", {}),)},
    "pre_review": {
        "spend": ("pre-review",), "cheapest": "the checklist without its model read",
        "credits": (("pre_review_hit", "fix_rounds_avoided", {}),)},
    "distinguish": {
        "spend": ("distinguish",), "cheapest": "the first candidate, no distinguishing step",
        "credits": (("distinguish_pick", "first_passes_gained", {}),)},
}


def _worth(rows, outcome):
    """(USD, minutes) one `outcome` is worth: the mean cost of a recorded run of the stage it saved, else its default."""
    stage, default, minutes = OUTCOMES[outcome]
    runs = [e for e in rows if e.get("feature") == stage and e.get("usd") and e.get("runs")]
    n = sum(e["runs"] for e in runs)
    return (sum(e["usd"] for e in runs) / n if n else default), minutes


def _fnum(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else 0.0


def payback(rows, events, features=None):
    """T-8996: {feature: reading} from the spend rows and ledger events already cut to the window. A reading: runs,
    spent_usd, spent_minutes (the rows' optional minutes), outcomes {name: count}, saved_usd (outcomes priced in USD, their
    minutes at MINUTE_USD), payback_usd (saved less spent, minutes priced the same) and a state: "under-sampled" (fewer
    than PAYBACK_MIN_RUNS runs), "unmetered" (none of its events logged), "negative" or "positive". Pure: no clock, no file."""
    out = {}
    for name, spec in (FEATURES if features is None else features).items():
        mine = [e for e in rows if e.get("feature") in spec["spend"]]
        runs = int(sum(_fnum(e.get("runs")) for e in mine))
        spent, minutes = sum(_fnum(e.get("usd")) for e in mine), sum(_fnum(e.get("minutes")) for e in mine)
        kinds = {k for k, _, _ in spec["credits"]}
        seen = [e for e in events if e.get("event") in kinds]
        outcomes = {}
        for kind, outcome, want in spec["credits"]:
            for e in seen:
                data = e.get("data") if isinstance(e.get("data"), dict) else {}
                if e.get("event") == kind and all(data.get(k) == v for k, v in want.items()):
                    outcomes[outcome] = outcomes.get(outcome, 0) + 1
        saved = 0.0
        for outcome, n in outcomes.items():
            usd, mins = _worth(rows, outcome)
            saved += n * (usd + mins * MINUTE_USD)
        pay = round(saved - spent - minutes * MINUTE_USD, 4)
        state = ("under-sampled" if runs < PAYBACK_MIN_RUNS else "unmetered" if not seen
                 else "negative" if pay < 0 else "positive")
        out[name] = {"runs": runs, "spent_usd": round(spent, 4), "spent_minutes": minutes, "outcomes": outcomes,
                     "saved_usd": round(saved, 4), "payback_usd": pay, "state": state}
    return out


def _payback_file(p):
    return os.path.join(p.dir, "payback.json")


def _turn_down_reason(name, r):
    return (f"{name} turned down to its cheapest setting ({FEATURES[name]['cheapest']}): payback ${r['payback_usd']:.2f} over "
            f"{PAYBACK_DAYS} days (${r['spent_usd']:.2f} and {r['spent_minutes']:g} min spent for ${r['saved_usd']:.2f} saved)")


def refresh(p):
    """T-8996: read the last PAYBACK_DAYS of this project's spend and ledger, rate each feature, keep the turned-down ones
    in the project's payback.json, and log a feature_turned_down event for each one newly turned down (not again while it
    stays so). A feature that pays again, or has too little data, is lifted. Returns the readings (payback())."""
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=PAYBACK_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = [e for e in ledger(PAYBACK_DAYS) if e.get("project") in (None, "", p.slug)]
    kinds = sorted({k for s in FEATURES.values() for k, _, _ in s["credits"]})
    events = c.ledger_events(p, kinds, since=since)
    got = payback(rows, events)
    try:
        with open(_payback_file(p)) as f:
            before = json.load(f).get("off", {})
    except (OSError, ValueError, AttributeError):
        before = {}
    off = {n: {"reason": _turn_down_reason(n, r), "payback_usd": r["payback_usd"], "since": (before.get(n) or {}).get("since") or c.now()}
           for n, r in got.items() if r["state"] == "negative"}
    try:
        c.write_atomic(_payback_file(p), json.dumps({"at": time.time(), "off": off}), durable=False)
    except OSError:
        return got  # a reading that cannot be kept turns nothing down, and is read again
    for n in off:
        if n not in before:
            c.log_event(p, "feature_turned_down", data={"feature": n, "payback_usd": got[n]["payback_usd"],
                                                        "spent_usd": got[n]["spent_usd"], "saved_usd": got[n]["saved_usd"],
                                                        "cheapest": FEATURES[n]["cheapest"], "days": PAYBACK_DAYS})
    return got


def turned_down(feature, p=None):
    """T-8996: why this feature runs at its cheapest setting (its payback is negative), or None. Reads the project's kept
    reading, and re-reads the ledger when it is older than PAYBACK_TTL. A feature not in FEATURES, no project, or a reading
    that can't be had is None: nothing is turned down on a guess."""
    if feature not in FEATURES or p is None:
        return None
    try:
        with open(_payback_file(p)) as f:
            kept = json.load(f)
        stale = time.time() - float(kept.get("at") or 0) > PAYBACK_TTL
    except (OSError, ValueError, TypeError, AttributeError):
        kept, stale = {}, True
    if stale:
        try:
            refresh(p)
            with open(_payback_file(p)) as f:
                kept = json.load(f)
        except Exception:  # a ledger that cannot be read or a lock held: nothing is turned down on a guess
            return None
    why = ((kept.get("off") or {}).get(feature) or {}).get("reason") if isinstance(kept, dict) else None
    return why if isinstance(why, str) and why else None


def effective(p=None, *, admission=False):
    """(caps after economy, why they were halved or None)."""
    cur = _run_caps(_admission_budget(), admission=True) if admission else caps()
    high = usage_high(p)
    if high:
        cur = {k: v / 2 for k, v in cur.items()}
    return cur, high


def money(usd, assumed=0.0):
    """Dollars as a refusal or a report says them: '$X', or '$X, of it $Y assumed (cost unknown)'."""
    return f"${usd:.2f}" + (f", of it ${assumed:.2f} assumed (cost unknown)" if assumed and assumed >= 0.005 else "")


def assumed_in(rows):
    """The part of these ledger rows' charge that nobody knows for certain (see assume)."""
    return round(sum(e.get("assumed_usd") or 0 for e in rows), 4)


# what one child may spend at most: one that runs out of time is booked at its whole cap. A $1,000 command cap booked $499.56 for one
# reviewer on 2026-12-28 and closed the day at $7.46 spent; five of 9,319 reviews cost more than this, all on 2026-12-12
CHILD_USD = 15.0
SESSION_USD = 40.0  # the same for one builder or fixer session (lanepilot.fix_cap): of the last 40,000 rows none cost over $4


def share(among=1, est=None):
    """The --max-budget-usd of one of `among` children that start together: its part of what this command's cap has left. A
    cap each would let them spend it several times over, and count it several times when they are killed at once. est: what a
    small child is expected to cost; it gets ten times that and never less than $1, so one that is killed is not counted as
    the whole command. No child gets more than CHILD_USD, however high the command's cap is."""
    part = max(0.01, round(min(CHILD_USD, (effective()[0]["run"] - RUN["usd"]) / max(1, among)), 4))
    return part if est is None else min(part, max(1.0, round(10 * est, 4)))


def check(feature, est, smaller="", run_cap=None, *, day_held=0.0, command=True):
    """Raise BudgetError when a command estimated at `est` USD would pass the per-command cap or today's. run_cap (T-3903):
    a job may impose a lower ceiling. An inherited job tag can never grant additional spending authority. command=False: only
    today's (admit)."""
    if (not _num(est) or est < 0 or not _num(day_held) or day_held < 0
            or (run_cap is not None and (not _num(run_cap) or run_cap < 0))):
        raise BudgetError(f"budget: invalid {feature} estimate or run cap")
    cur, high = effective(admission=True)
    if run_cap is not None:
        cur = dict(cur, run=min(cur["run"], run_cap / 2 if high else run_cap))  # halved with the rest when usage runs high
    rows = ledger(limit=None, strict=True)
    usd, _ = spent(rows)
    why = f" (halved: {high})" if high else ""
    hint = f"; {smaller}" if smaller else ""
    if command and est > cur["run"] + 1e-9:
        raise BudgetError(f"budget: {feature} would spend about ${est:.2f}, over the ${cur['run']:.2f} per command "
                          f"cap{why}{hint}; or raise it: fm budget set --run N --because \"<why>\"")
    if command and RUN["usd"] + est > cur["run"] + 1e-9:  # T-2871: small calls add up
        raise BudgetError(f"budget: {feature} would spend about ${est:.2f} more, after {money(RUN['usd'], RUN['assumed'])} already this "
                          f"command, over the ${cur['run']:.2f} per command cap{why}{hint}; or raise it: fm budget set "
                          f"--run N --because \"<why>\"")
    if usd + day_held + est > cur["day"] + 1e-9:
        why += f" with ${day_held:.4f} reserved" if day_held else ""
        error = DaySpent if usd >= cur["day"] and not high and not c.env_get("SAMPO_TASK") else BudgetError
        extra = assumed_in(rows)
        said = f" (${extra:.2f} of it assumed: cost unknown)" if extra >= 0.005 else ""
        raise error(f"budget: {feature} would spend about ${est:.2f}; today ${usd:.2f} of ${cur['day']:.2f} is "
                          f"spent{said}{why}{hint}; or raise it: fm budget set --day N --because \"<why>\"")


# T-5562: while subagent_pause holds, a launch runs on haiku instead of waiting (throughput continues while the burn falls
# toward the horizon's allowance), at most HELD_AGENTS at once per session
HELD_AGENTS = 3
HELD_MODEL = "haiku"
HELD_SCAN = 2 * 1024 * 1024  # bytes of the newest events.jsonl read for a session's running subagents
HELD_SPAN = 3600  # a start older than this with no stop is a crashed agent (a lost stop event), not a running one
HELD_PENDING_S = 120  # a launch's reserved slot frees after this long with no subagent_start of its own


def _session_subagents(session_id, now=None):
    """(running agent ids, their start times) of this session from the newest HELD_SCAN bytes of events.jsonl, within
    HELD_SPAN s: an id with a subagent_start and no later subagent_stop. A session id that is not text, or an unreadable
    file, has none (the cap is a spend control: it never blocks on what it cannot read)."""
    if not isinstance(session_id, str) or not session_id:
        return set(), []
    now = now or time.time()
    try:
        with open(os.path.join(c.state_dir(), "events.jsonl"), "rb") as f:
            size = f.seek(0, os.SEEK_END)
            f.seek(max(0, size - HELD_SCAN))
            data = f.read(HELD_SCAN)
    except OSError:
        return set(), []
    if size > HELD_SCAN:
        data = data[data.find(b"\n") + 1:]  # the first line of a partial read is cut
    key = json.dumps(session_id, ensure_ascii=False).encode()
    running, starts = set(), []
    for line in data.split(b"\n"):
        if key not in line or not (b"subagent_start" in line or b"subagent_stop" in line):
            continue
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict) or e.get("session_id") != session_id:
            continue
        at = c.parse_ts(e.get("ts"))
        if at is not None and now - at.timestamp() > HELD_SPAN:
            continue
        who = str(e.get("agent_id") or "")
        if e.get("kind") == "subagent_start":
            running.add(who)
            if at is not None:
                starts.append(at.timestamp())
        elif e.get("kind") == "subagent_stop":
            running.discard(who)
    return running, sorted(starts)


def reserve_subagent(session_id, call_id, now=None):
    """T-5562 review: take a slot for one launch before its SubagentStart event exists (that hook is async and writes the
    event after the PreToolUse decision, so parallel launches in one turn all saw none running). Under a lock, count the
    session's running subagents plus the launches reserved and not yet started, and when under HELD_AGENTS write an O_EXCL
    marker named for the call (`call_id` = the tool_use_id, else a fresh token). A marker is spent by the first
    subagent_start of the session at or after it, or after HELD_PENDING_S; the same call asked twice holds one slot.
    (granted, running + pending); an unreadable state (nothing to count or write) grants."""
    now = now or time.time()
    sid = re.sub(r"[^\w.-]", "_", str(session_id))[:80] or "_"
    name = re.sub(r"[^\w.-]", "_", str(call_id or ""))[:100].lstrip(".") or "t" + uuid.uuid4().hex
    folder = os.path.join(c.state_dir(), "subagent-pending", sid)
    held = None
    try:
        os.makedirs(folder, exist_ok=True)
        for _ in range(60):  # c.lock writes its holder into the file, which a run's state tree would show: this one is empty
            held = c.lock_hold(os.path.join(folder, ".lock"), blocking=False)
            if held is not None:
                break
            time.sleep(0.05)
        if held is None:
            return True, 0
        with held:
            running, starts = _session_subagents(session_id, now)
            marks = []
            for n in os.listdir(folder):
                if n.startswith("."):
                    continue
                try:
                    at = os.stat(os.path.join(folder, n)).st_mtime
                except OSError:
                    continue
                if now - at > HELD_PENDING_S:
                    with contextlib.suppress(OSError):
                        os.unlink(os.path.join(folder, n))
                else:
                    marks.append((at, n))
            marks.sort()
            free = list(starts)  # each start spends the oldest marker it is not earlier than
            pending = []
            for at, n in marks:
                hit = next((s for s in free if s >= int(at)), None)
                if hit is None:
                    pending.append(n)
                else:
                    free.remove(hit)
            used = len(running) + len([n for n in pending if n != name])
            if used >= HELD_AGENTS:
                return False, used
            if name not in pending:
                with contextlib.suppress(FileExistsError):
                    os.close(os.open(os.path.join(folder, name), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            return True, used + 1
    except Exception:
        return True, 0


# T-5680: a Workflow script's agent() stage names a sampo:* agentType (each has a maxTurns in its frontmatter: the
# Workflow agent() takes none) or a haiku or sonnet model. A stage with neither inherits the session's Opus, uncapped.
WORKFLOW_MAX = 512 * 1024  # bytes read of one script file: a larger one is refused, not read whole
WORKFLOWS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflows"))
FM_AGENT_TYPE = re.compile(r"(?:sampo|foreman):((?:fm-)?[\w-]+)")  # foreman: the plugin's name before T-2879 (review.js falls back to it)
# T-5497: the short spelling (sampo:builder, for the rename) counts only when plugin/agents has that agent, as builder.md
# or builder.md, so a typo like sampo:x is not a type; an fm- name is as before
AGENTS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "agents"))
WORKFLOW_FIX = ("name agentType sampo:scout (a lookup), sampo:recon (research), sampo:reviewer (a review) or "
                "sampo:builder (a build), or model 'haiku' or 'sonnet', in the options of the agent() stage")
_WF_CALL = re.compile(r"\bagent\s*\(")
_WF_NAME = re.compile(r"[\w-]{1,64}")
_WF_MODEL = re.compile(r"(?i)haiku|sonnet")  # a model name holding either: claude-sonnet-4-5, Haiku
_WF_FM_LITERAL = re.compile(r"""(['"`])((?:sampo|foreman):(?:fm-)?[\w-]+)\1""")  # a quoted fm type in a dynamic agentType
WORKFLOW_OPUS_FIX = ("Opus is for art and UI only: drop the model so the stage runs on the model its type is set to "
                     "(Haiku, the default for every Sampo agent)")  # T-5497: a note, never a refusal
_WF_OPERATORS = frozenset("(,=:[!&|?{};+-*%<>~^")  # a / after one of these opens a regex literal, after a value it divides
_WF_KEYWORDS = frozenset(("return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw",
                          "yield", "await", "instanceof"))
WORKFLOW_LEX_FIX = ("close the string, template, comment or regex literal that the script leaves open, so that its "
                    "agent() stages can be read")
WORKFLOW_ESCAPE_FIX = "write the identifiers in the script without \\u escapes, so that each agent() call can be read by name"
WORKFLOW_BIG_FIX = f"the script is over {WORKFLOW_MAX // 1024} KB, too large to check: split it"
WORKFLOW_UNREADABLE_FIX = "give a script file that exists and can be read, or pass the script text inline"


def _wf_blank(s):
    return "".join("\n" if c == "\n" else " " for c in s)


def _wf_code(src):
    """(code, ok): src with comments blanked, and the text of strings, templates and regex literals blanked to spaces,
    quote marks and each ${ } expression kept as code. The same length, so an index is the same place in both: a call
    in a comment is no call. ok is False when a string, template, comment or regex is still open at its line's end or
    at the script's end: the script cannot be read reliably, so the caller refuses it. A / opens a regex literal after
    an operator, an opening bracket or a keyword such as return, and divides after a value."""
    out, i, n, ok = [], 0, len(src), True
    stack = []  # "T" in a template's text, else an int: the open braces of a ${ } expression
    last = ""  # the last code token: "" at the start, a punctuation character, a word, or "V" for the end of a value
    while i < n:
        top = stack[-1] if stack else None
        ch = src[i]
        if top == "T":
            if ch == "\\":
                out.append(_wf_blank(src[i:i + 2]))
                i += 2
                continue
            if ch == "`":
                stack.pop()
                out.append("`")
                last = "V"
            elif src.startswith("${", i):
                stack.append(0)
                out.append("${")
                last = "{"
                i += 2
                continue
            else:
                out.append(_wf_blank(ch))
            i += 1
            continue
        if ch.isspace():
            out.append(ch)
            i += 1
        elif src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(_wf_blank(src[i:j]))
            i = j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j < 0:
                ok = False
                j = n
            else:
                j += 2
            out.append(_wf_blank(src[i:j]))
            i = j
        elif ch == "/" and (last == "" or last in _WF_OPERATORS or last in _WF_KEYWORDS):
            j, in_class = i + 1, False  # a regex body ends at a / outside a [ ] class, and never at a line's end
            while j < n and src[j] != "\n" and not (src[j] == "/" and not in_class):
                if src[j] == "\\":
                    j += 1
                elif src[j] == "[":
                    in_class = True
                elif src[j] == "]":
                    in_class = False
                j += 1
            if j >= n or src[j] != "/":
                ok = False
                j = min(j, n)
                out.append("/" + _wf_blank(src[i + 1:j]))
                i = j
            else:
                k = j + 1
                while k < n and (src[k].isalnum() or src[k] == "_"):  # the flags
                    k += 1
                out.append("/" + _wf_blank(src[i + 1:j]) + "/" + src[j + 1:k])
                last = "V"
                i = k
        elif ch in "'\"":
            j = i + 1
            while j < n and src[j] != ch and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            end = min(j, n)
            closed = end < n and src[end] == ch  # a string ends at its line: one left open is refused
            if not closed:
                ok = False
            out.append(ch + _wf_blank(src[i + 1:end]) + (ch if closed else ""))
            i = end + 1 if closed else end
            last = "V"
        elif ch == "`":
            stack.append("T")
            out.append(ch)
            i += 1
        elif ch.isalnum() or ch in "_$":
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] in "_$"):
                j += 1
            out.append(src[i:j])
            last = src[i:j]
            i = j
        else:
            if top is not None and ch == "{":
                stack[-1] += 1
            elif top is not None and ch == "}":
                if top == 0:
                    stack.pop()
                else:
                    stack[-1] -= 1
            out.append(ch)
            last = ch
            i += 1
    return "".join(out), ok and not stack


def _wf_pairs(code):
    """{open index: close index} for the brackets of code (one pass)."""
    pairs, stack = {}, []
    for i, ch in enumerate(code):
        if ch in "([{":
            stack.append(i)
        elif ch in ")]}" and stack:
            pairs[stack.pop()] = i
    return pairs


def _wf_parts(code, lo, hi):
    """(start, end) of each comma-separated part of code[lo:hi] at bracket depth 0, empty parts left out."""
    spans, depth, start = [], 0, lo
    for i in range(lo, hi):
        ch = code[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "," and depth == 0:
            spans.append((start, i))
            start = i + 1
    spans.append((start, hi))
    return [(a, b) for a, b in spans if code[a:b].strip()]


def _wf_props(src, code, pairs, lo, hi):
    """{key: (is_literal, value)} of the object literal code[lo:hi] (lo is its '{'), last key winning as in JS. A
    literal's value is its text; any other value (an expression, a shorthand name) is is_literal False. A spread of an
    object literal is read through. Any other spread, and a key that is not a plain name or a string, is stored under
    None: its keys are not known here, so the stage is not typed (see _wf_typed)."""
    props = {}
    for a, b in _wf_parts(code, lo + 1, hi):
        s = a + len(code[a:b]) - len(code[a:b].lstrip())
        if code[s:s + 3] == "...":
            r = s + 3 + len(code[s + 3:b]) - len(code[s + 3:b].lstrip())
            close = pairs.get(r) if code[r:r + 1] == "{" else None
            if close is not None and close < b and not code[close + 1:b].strip():
                props.update(_wf_props(src, code, pairs, r, close))
            else:
                props[None] = (False, src[s:b])
            continue
        if code[s] in "'\"":
            e = code.find(code[s], s + 1, b)
            if e < 0:
                props[None] = (False, src[s:b])
                continue
            key, k = src[s + 1:e], e + 1
        else:
            m = re.match(r"[\w$]+", code[s:b])
            if not m:  # a computed key or a method: the name it sets is not known
                props[None] = (False, src[s:b])
                continue
            key, k = m.group(), s + len(m.group())
        colon = code.find(":", k, b)
        if colon < 0 or code[k:colon].strip():  # shorthand `agentType`: a variable's value, not known
            props[key] = (False, key)
            continue
        v = colon + 1 + len(code[colon + 1:b]) - len(code[colon + 1:b].lstrip())
        vend = v + len(code[v:b].rstrip())
        if vend - v >= 2 and code[v] in "'\"`" and code.find(code[v], v + 1, vend) == vend - 1 \
                and (code[v] != "`" or "$" not in code[v:vend]):
            props[key] = (True, src[v + 1:vend - 1])
        else:
            props[key] = (False, src[v:vend])
    return props


def _wf_sampo_type(text):
    """True for a Sampo agent type: an fm- name, or a short name that plugin/agents has as NAME.md or fm-NAME.md."""
    m = FM_AGENT_TYPE.fullmatch(text)
    if m is None:
        return False
    name = m.group(1)
    return name.startswith("fm-") or any(os.path.isfile(os.path.join(AGENTS, p + ".md")) for p in (name, "fm-" + name))


def _wf_typed(props):
    """True when the stage names a model with haiku or sonnet in it, or an agentType that is an fm type: a literal one,
    or a dynamic expression with a quoted fm type in it (a variable's value is not known, so it is refused without one).
    A stage with a spread of unknown options, or a key not known here, is not typed."""
    if None in props:
        return False
    agent, model = props.get("agentType"), props.get("model")
    if model is not None and model[0] and _WF_MODEL.search(model[1]):
        return True
    if agent is None:
        return False
    if agent[0]:
        return _wf_sampo_type(agent[1])
    return any(_wf_sampo_type(m.group(2)) for m in _WF_FM_LITERAL.finditer(agent[1]))


def _wf_opus(props):
    """T-5497: True when the stage names a Sampo type and a literal model that holds opus (a note, not a refusal)."""
    agent, model = props.get("agentType"), props.get("model")
    return bool(None not in props and agent and model and model[0] and "opus" in model[1].lower()
                and (_wf_sampo_type(agent[1]) if agent[0]
                     else any(_wf_sampo_type(m.group(2)) for m in _WF_FM_LITERAL.finditer(agent[1]))))


def _wf_label(text):
    """A label as a denial echoes it: printable ASCII, blanks collapsed, at most 60 characters."""
    text = "".join(c if " " <= c <= "~" else " " for c in text)
    return " ".join(text.split())[:60]


def _wf_stages(src):
    """[(label or 'line N', fix)] for the agent() stages of one script that name neither (see _wf_typed). A script whose
    strings, templates, comments or regex literals do not close is one problem: its stages cannot be read."""
    code, ok = _wf_code(src)
    if not ok:
        return [("script", WORKFLOW_LEX_FIX)]
    if "\\" in code:  # strings, comments and regex literals are blanked, so this is an identifier escape: agent
        return [("script", WORKFLOW_ESCAPE_FIX)]
    pairs = _wf_pairs(code)
    newlines = [k for k, c in enumerate(src) if c == "\n"]  # a stage's line: bisect, not a rescan per stage
    found = []
    for m in _WF_CALL.finditer(code):
        open_at = m.end() - 1
        parts = _wf_parts(code, open_at + 1, pairs.get(open_at, len(code)))
        props = None
        if len(parts) >= 2:
            a, b = parts[1]
            s = a + len(code[a:b]) - len(code[a:b].lstrip())
            if code[s:s + 1] == "{":
                props = _wf_props(src, code, pairs, s, pairs.get(s, b))
        typed = props is not None and _wf_typed(props)
        if typed and not _wf_opus(props):
            continue
        label = props.get("label") if props else None
        name = _wf_label(label[1]) if label and label[0] else ""
        if not name:
            name = f"line {bisect.bisect_left(newlines, m.start()) + 1}"
        found.append((name, WORKFLOW_OPUS_FIX if typed else WORKFLOW_FIX))  # T-5497: the opus note is not a refusal
    return found


def _wf_file(path):
    """The problems of the script file at path, an absolute path. A path that is not a readable regular file, or a file
    over WORKFLOW_MAX, is a problem, not a pass: its stages cannot be checked."""
    if not os.path.isfile(path):  # a FIFO, a device or a directory is not a script
        return [("script", WORKFLOW_UNREADABLE_FIX)]
    try:
        with open(path, "rb") as f:
            data = f.read(WORKFLOW_MAX + 1)
    except OSError:
        return [("script", WORKFLOW_UNREADABLE_FIX)]
    if len(data) > WORKFLOW_MAX:
        return [("script", WORKFLOW_BIG_FIX)]
    return _wf_stages(data.decode("utf-8", "replace"))


def _wf_read(path, cwd):
    """The problems of the script file named by scriptPath: ~ is the home directory, and a relative path is taken from the
    payload's cwd (a relative path with no cwd is a problem)."""
    p = os.path.expanduser(path)
    if not os.path.isabs(p):
        if not cwd:
            return [("script", WORKFLOW_UNREADABLE_FIX)]
        p = os.path.join(cwd, p)
    return _wf_file(p)


def _wf_named(name, cwd):
    """The problems of every workflow called name: the shipped ones, then the project's and the home's saved ones
    (.claude/workflows). A name with no such file is a problem: nothing is read outside those folders."""
    if not _WF_NAME.fullmatch(name):
        return [("script", f"the workflow name {name[:60]!r} is not a plain name: pass the script inline")]
    dirs = [WORKFLOWS, os.path.join(os.path.expanduser("~"), ".claude", "workflows")]
    if cwd:
        dirs.insert(1, os.path.join(cwd, ".claude", "workflows"))
    present = [p for p in (os.path.join(d, name + ".js") for d in dirs) if os.path.isfile(p)]
    if not present:
        return [("script", f"no workflow named {name} is saved in plugin/workflows, the project's .claude/workflows or "
                           "~/.claude/workflows: pass the script inline")]
    found = []
    for p in present:
        found += _wf_file(p)
    return found


def workflow_problems(ti, cwd=None):
    """[(label, fix)] for each agent() stage of a Workflow call's script that names no sampo:* agentType and no haiku
    or sonnet model (T-5680). The script is tool_input's script text, its scriptPath file, or its name (a shipped or
    saved workflow). cwd is the payload's working directory, for a relative scriptPath and the project's workflows.
    Best effort, with known holes: an alias (const a = agent; a(...)), a dynamic property (this[name]), a regex after a
    ")" read as division, and a ternary whose other branch is a builtin type."""
    if not isinstance(ti, dict):
        return []
    cwd = cwd if isinstance(cwd, str) and os.path.isabs(cwd) else None
    found = []
    script = ti.get("script")
    if isinstance(script, str) and script.strip():
        if len(script.encode("utf-8", "replace")) > WORKFLOW_MAX:
            found.append(("script", WORKFLOW_BIG_FIX))
        else:
            found += _wf_stages(script)
    path = ti.get("scriptPath")
    if isinstance(path, str) and path.strip():
        found += _wf_read(path, cwd)
    name = ti.get("name")
    if isinstance(name, str) and name.strip():
        found += _wf_named(name, cwd)
    return found


NO_STRUCTURED = "(no structured_output: the child was held to a schema and did not answer under it)"


def result(stdout, schema=False):
    """(text, usd) from `claude -p --output-format json`; plain text (an older claude, a stub) gives (text, None).
    schema (T-6084): the child was given --json-schema, so only its structured_output is its answer: an envelope with
    none gives NO_STRUCTURED, never the result prose (which can quote an object a file under review planted)."""
    for line in reversed((stdout or "").strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict) and "result" in data:
            if isinstance(data.get("structured_output"), dict):  # T-6043: --json-schema's answer, never the prose beside it
                text = json.dumps(data["structured_output"])  # (a result string can quote a verdict of its own)
            elif schema:
                text = NO_STRUCTURED
            else:
                text = str(data.get("result") or "")
            return text, _claude_usd(data)
    return stdout or "", None


def _free_receipt_models(usage):
    """Resolve exact model IDs offline. Any conflicting paid or remote route prevents a discount."""
    names = {name for name in usage if isinstance(name, str) and name.strip()
             and "claude" not in name.lower() and "anthropic" not in name.lower()}
    if not names:
        return set()
    from sampo import models
    try:
        _, profiles = models._config()
    except models.ModelError:
        return set()
    # The T-13207 router's recorded local ID predates the current profiles.
    free, priced = names & {"qwen4-35b"}, set()
    for profile in profiles.values():
        if (name := profile.get("model")) in names:
            own = profile.get("kind") in ("openai", "ollama") and (models.profile_local(profile) or profile.get("own"))
            (free if own and not profile.get("price") else priced).add(name)
    return free - priced


def _claude_usd(data):
    """T-13207: the CLI puts a nominal price on local replies. Only discount a known local share
    when every remaining charge is usable. A missing amount stays unknown."""
    total = data.get("total_cost_usd")
    if not _num(total) or total < 0:
        total = None
    usage = data.get("modelUsage")
    if not isinstance(usage, dict) or not usage or not all(isinstance(row, dict) for row in usage.values()):
        return total
    free = _free_receipt_models(usage)
    if not free and total is not None:
        return total
    amounts = [row.get("costUSD") for name, row in usage.items() if name not in free]
    if any(not _num(v) or v < 0 for v in amounts):
        return total
    paid = sum(amounts, 0.0)
    return round(paid, 6) if math.isfinite(paid) else total


def transcript_tokens(path):
    """Input-equivalent tokens in a subagent transcript, each message counted once."""
    seen = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                m = e.get("message") if isinstance(e, dict) else None
                if isinstance(m, dict) and isinstance(m.get("usage"), dict):
                    seen[m.get("id") or len(seen)] = m["usage"]
    except OSError:
        return 0
    from sampo import cost
    return int(sum(cost.weighted(u) for u in seen.values()))


LANE_MIN_SAMPLES = 5
LANE_MAX_AGE = 28 * 86400


def _lane_class(b):
    return f"{b.type}:{b.tier}" if b.type in c.TYPES and b.tier in c.TIERS else None


def builder_budgets(p, result):
    """T-6151: calibrate at explicit baseline save, never by rescanning history on a tool call."""
    import statistics
    from sampo import cost
    roles = result.get("lanes") or {}
    landed = result.get("landed_at") or {}
    ids = [tid for tid in roles if tid in landed and isinstance(tid, str) and re.fullmatch(r"T-[0-9]{1,12}", tid)]
    active = c._task_paths(p, fresh=True)
    archived = c.archived_paths(p) if any(t not in active for t in ids) else {}
    groups = {}
    for tid in ids:
        row = roles[tid].get("builder")
        if not isinstance(row, dict) or any(type(n) not in (int, float) or not 0 <= n < 2**53
                                           for n in (row.get(k) for k in cost.PER_LANE_KINDS)):
            continue
        path = active.get(tid) or archived.get(tid)
        if not path:
            continue
        try:
            b = c._read_brief(path)
        except (OSError, ValueError):
            continue
        if b.id != tid or b.status != "done" or b.meta.get("verified") != "strong":
            continue
        group, total = _lane_class(b), cost.equiv(row)
        if group and total > 0:
            groups.setdefault(group, []).append(total)
    out = {}
    for key, totals in sorted(groups.items()):
        if len(totals) < LANE_MIN_SAMPLES:
            continue
        median = statistics.median(totals)
        mad = statistics.median(abs(n - median) for n in totals)
        out[key] = dict(samples=len(totals), median=median, mad=mad, limit=math.ceil(median + mad))
    return out


def lane_budget(p, b):
    """Read a recent same-project baseline. Missing measurements never invent a quota."""
    from sampo import cost
    key = _lane_class(b)
    if not key:
        return None
    try:
        with c.open_regular(cost._baseline_path(p)) as f:
            raw = f.read(262145)
        if len(raw) > 262144:
            return None
        snapshot = json.loads(raw)
        if not isinstance(snapshot, dict) or snapshot.get("project") != p.slug:
            return None
        stamp = c.parse_ts(snapshot.get("saved"))
        if not stamp or not 0 <= time.time() - stamp.timestamp() <= LANE_MAX_AGE:
            return None
        groups = snapshot.get("builder_budgets")
        row = groups.get(key) if isinstance(groups, dict) else None
        if not isinstance(row, dict):
            return None
        n, limit = row.get("samples"), row.get("limit")
        median, mad = row.get("median"), row.get("mad")
        if (type(n) is int and n >= LANE_MIN_SAMPLES and type(limit) is int and 0 < limit < 2**63
                and type(median) in (int, float) and type(mad) in (int, float) and median > 0 and mad >= 0
                and math.ceil(median + mad) == limit):
            return limit
    except (OSError, ValueError, OverflowError, TypeError, RecursionError):
        pass
    return None


def _meter_row(raw, sid, aid, usage):
    """Match the last usage per reply. Cache only digests and weighted totals."""
    from sampo import cost
    try:
        event = json.loads(raw)
    except (ValueError, RecursionError):
        return
    if (not isinstance(event, dict) or event.get("type") != "assistant" or event.get("sessionId") != sid
            or event.get("agentId") not in (None, aid) or (not aid and event.get("isSidechain"))):
        return
    message = event.get("message")
    if not isinstance(message, dict) or not isinstance(message.get("id"), str) or not message["id"]:
        return
    row = message.get("usage")
    if not isinstance(row, dict):
        return
    # Use the same four weights as the class calibration, including the cache-write weight.
    counts = {k: row.get(name, 0) for k, name in cost.PER_LANE_KINDS.items()}
    if not all(type(n) is int and 0 <= n < 2**48 for n in counts.values()):
        return
    key = hashlib.sha256(message["id"].encode()).hexdigest()[:24]
    usage[key] = cost.equiv(counts)


def _meter_tail(f, pos):
    f.seek(max(0, pos - 1024))
    return hashlib.sha256(f.read(min(pos, 1024))).hexdigest()


def _meter_read(f, old, sid, aid):
    """Reuse an unchanged file or a verified append boundary. Never read partial messages."""
    st = os.fstat(f.fileno())
    ident = [st.st_dev, st.st_ino]
    stamp = [st.st_size, st.st_mtime_ns, st.st_ctime_ns]
    pos, usage = 0, {}
    if old.get("identity") == ident and isinstance(old.get("stamp"), list) and len(old["stamp"]) == 3:
        offset = old.get("offset")
        if (type(offset) is int and type(old["stamp"][0]) is int and 0 <= offset <= old["stamp"][0] <= st.st_size and
                (old["stamp"] == stamp or st.st_size > old["stamp"][0]) and
                old.get("tail") == _meter_tail(f, offset)):
            saved = old.get("usage")
            if (isinstance(saved, dict) and len(saved) <= 4096 and
                    all(type(n) in (int, float) and 0 <= n < 2**53 for n in saved.values())):
                pos, usage = offset, saved
    if st.st_size - pos > 32 * 1024 * 1024:
        return None
    f.seek(pos)
    while pos < st.st_size:
        raw = f.readline(min(st.st_size - pos, 2 * 1024 * 1024))
        if not raw.endswith(b"\n"):
            if f.tell() < st.st_size:
                return None
            break
        pos += len(raw)
        _meter_row(raw, sid, aid, usage)
        if len(usage) > 4096:
            return None
    end = os.fstat(f.fileno())
    if (end.st_size, end.st_mtime_ns, end.st_ctime_ns) != tuple(stamp):
        return None
    return dict(identity=ident, stamp=stamp, offset=pos, usage=usage, tail=_meter_tail(f, pos))


def _meter_source(p, pl, sid, aid):
    """Build the expected path from the lane and session. Never open a payload-selected path."""
    from sampo import cost
    if not (isinstance(sid, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", sid)):
        return None
    if aid:
        if (not isinstance(aid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", aid)
                or pl.get("agent_type") not in c.ns_names("builder")):
            return None
        suffix = os.path.join(sid, "subagents", f"agent-{aid}.jsonl")
        claimed = pl.get("agent_transcript_path")
    elif c.headless_lane() == p.lane:
        suffix, claimed = sid + ".jsonl", pl.get("transcript_path")
    else:
        return None
    roots = (p.lane, c._gitfile_main(p.lane)) if aid else (p.lane,)
    for root in roots:
        if not root:
            continue
        folder = cost.transcripts_dir(root)
        path = os.path.join(folder, suffix)
        if (claimed and claimed != path) or os.path.islink(folder):
            continue
        if os.path.isfile(path) and os.path.realpath(path) == os.path.join(os.path.realpath(folder), suffix):
            return path


def held_builder(e):
    """A measured hold for one task. The cost report and the recovery route share this definition."""
    if not isinstance(e, dict) or e.get("event") != "lane_token_limit":
        return None
    tid, row = e.get("task"), e.get("data")
    if not isinstance(row, dict) or not isinstance(tid, str) or not re.fullmatch(r"T-[0-9]{1,12}", tid):
        return None
    used, limit = row.get("used"), row.get("limit")
    return tid if type(used) is int and type(limit) is int and used >= limit > 0 else None


PARTIAL_DIFF_MAX = 1 << 20  # characters of a held lane's work kept beside its meter
PARTIAL_DIFF_S = 8  # seconds its git reads may take in all: they run in a PreToolUse hook


def _partial_diff(p, b, name):
    """T-6151: the lane's work against its base, new files included, kept in a private file the hold's escalation row
    names (the ledger cuts a long string, and a cut patch no longer applies). A file's change that doesn't fit is left out
    whole and diff_cut says so. {} when the lane, its base or its diff can't be read: the row is still written."""
    from sampo import localruns
    lane, base = str(b.meta.get("lane") or ""), str(b.meta.get("base") or "")
    if not lane or not base or not os.path.isdir(lane):
        return {}
    end = time.monotonic() + PARTIAL_DIFF_S

    def git(*args, ok=(0,)):
        r = c._git(lane, *localruns.GIT_SAFE, *args, timeout=max(0.1, end - time.monotonic()), proc=True)
        if r.returncode not in ok:
            raise OSError(f"git {args[0]} failed ({r.returncode})")
        return r.stdout
    show = ("diff", "--no-color", "--no-ext-diff", "--no-textconv")
    try:
        parts, cut = re.split(r"(?m)^(?=diff --git )", git(*show, base, "--")), False
        new = c.git_paths(git("ls-files", "-z", "--others", "--exclude-standard"))
        if new is None:  # T-8253: a name git cannot give whole: the kept diff lacks a file, and says so
            new, cut = [], True
        for path in new:
            if time.monotonic() >= end or os.lstat(os.path.join(lane, path)).st_size > PARTIAL_DIFF_MAX:
                cut = True
                continue
            parts.append(git(*show, "--no-index", "--", "/dev/null", path, ok=(0, 1)))  # 1: the two differ
        kept, size = [], 0
        for part in parts:
            # git names a binary file without its bytes, and one such entry makes git apply refuse the whole patch
            if size + len(part) > PARTIAL_DIFF_MAX or re.search(r"(?m)^Binary files .* differ$", part):
                cut = True
                continue
            kept.append(c.redact(part))
            size += len(kept[-1])
        rel = os.path.join("builder-meters", name)
        c.write_atomic(os.path.join(p.dir, rel), "".join(kept), durable=False, mode=0o600)
        return {"diff_file": rel, "diff_cut": cut}
    except Exception:  # an unreadable diff never blocks the escalation
        return {}


def drop_partial_diffs(p, tid):
    """T-6151: the diffs kept for a task's held lanes go once its lane has landed or been dropped."""
    for path in glob.glob(os.path.join(glob.escape(os.path.join(p.dir, "builder-meters")), f"{glob.escape(tid)}-*.diff")):
        with contextlib.suppress(OSError):
            os.remove(path)


LANE_REPORT_S = 20  # how long one call's claim on writing the hold's row lasts: past the hook's own deadline it was killed


def _meter_cache(cache):
    try:
        with c.open_regular(cache) as f:
            old = json.loads(f.read(262145))
        return old if isinstance(old, dict) else {}
    except (OSError, ValueError, RecursionError):
        return {}


def lane_meter(p, b, pl):
    """One enabled builder session. Unknown usage never holds a tool. The budget cannot grant permission."""
    if not p.lane or b.meta.get("lane") != p.lane or b.status not in ("active", "verifying"):
        return None
    limit = lane_budget(p, b)
    if not limit:
        return None
    sid, aid = pl.get("session_id"), pl.get("agent_id")
    source = _meter_source(p, pl, sid, aid)
    if not source:
        return None
    key = hashlib.sha256(json.dumps([b.id, p.lane, sid, aid]).encode()).hexdigest()
    folder = os.path.join(p.dir, "builder-meters")
    os.makedirs(folder, mode=0o700, exist_ok=True)
    if os.path.islink(folder):
        return None
    cache = os.path.join(folder, key + ".json")
    lock = c.lock_hold(cache + ".lock", blocking=False)
    if not lock:
        return None
    with lock:
        old = _meter_cache(cache)
        with c.open_regular(source) as f:
            state = _meter_read(f, old, sid, aid)
        if state is None:
            return None
        used = int(sum(state["usage"].values()))
        high, held = used * 5 >= limit * 4, used >= limit
        warn = high and not held and old.get("warned") is not True
        state["warned"] = high or old.get("warned") is True
        state["reported"] = old.get("reported") is True
        tries = old.get("attempts")
        state["attempts"] = tries if type(tries) is int and 0 <= tries <= 3 else 0
        since, now = old.get("reporting"), time.time()
        claimed = type(since) in (int, float) and 0 <= now - since < LANE_REPORT_S  # another call is writing the row
        report = held and not state["reported"] and state["attempts"] < 3 and not claimed
        state["reporting"] = now if report else since if claimed else 0
        if report:
            state["attempts"] += 1  # saved before git runs: a hook killed there must not retry forever
        if state != old:
            c.write_atomic(cache, json.dumps(state), durable=False, mode=0o600)
    if report:  # the lock is free: a parallel call that missed it would pass unheld for as long as git takes
        done = False
        try:
            done = c.log_event(p, "lane_token_limit", task=b.id, wait=False,
                               data={"used": used, "limit": limit,
                                     **_partial_diff(p, b, f"{b.id}-{key[:12]}.diff")}) is not None
        except OSError:
            pass  # a telemetry failure cannot lift an already measured hold
        if again := c.lock_hold(cache + ".lock"):
            with again:
                c.write_atomic(cache, json.dumps(dict(_meter_cache(cache) or state, reported=done, reporting=0)),
                               durable=False, mode=0o600)
    return dict(used=used, limit=limit, warn=warn, held=held)


def _task_limits(data, project):
    """T-10427: opt-in limits on each task's runner sessions in this project. Neither is a day or command cap."""
    groups = data.get("task_limits", {})
    limits = groups.get(project, {}) if isinstance(groups, dict) else None
    if (not isinstance(limits, dict) or set(limits) - {"usd", "launches"}
            or any(not _num(v) or v < 0 for v in limits.values())
            or ("launches" in limits and type(limits["launches"]) is not int)):
        raise BudgetError("budget.json has invalid project task limits. Repair them before launching a builder.")
    return limits


def _set_task_limits(p, args):
    import argparse
    import io
    from sampo import cli
    refusal = "set task caps from the operator's shell, outside a worker or lane"
    if (c.headless() or p.lane or any(k in os.environ for k in (
            "FOREMAN_DRIVE_TASK", "SAMPO_DRIVE_TASK", "FOREMAN_LANE_CHILD", "SAMPO_LANE_CHILD"))):
        raise cli.UsageError(refusal)
    if why := c.runner_above():  # T-14024: unsetting the marks above does not make a runner's child the operator
        raise cli.UsageError(f"{refusal}: {why}")
    update = {k: v for k, v in (("usd", args.task_usd), ("launches", args.task_launches)) if v is not None}
    if (args.action != "set" or (args.task_off and update)
            or any(getattr(args, k, None) is not None for k in
                   ("day", "run", "group", "usd", "period", "of_project", "until", "stop_percent"))):
        raise cli.UsageError("use budget set with --task and/or --task-launches, or --task-off, separately")
    if any(not _num(v) or v < 0 for v in update.values()):
        raise cli.UsageError("task caps must be finite and nonnegative")
    with _edit_budget() as data:
        before = _task_limits(data, p.slug)
        limits = {} if args.task_off else {**before, **update}
        if any(k not in limits or limits[k] > v for k, v in before.items()):
            if not (args.because or "").strip():
                raise cli.UsageError("raising or removing a task cap requires --because")
            # Keep the operator decision and cap comparison serialized with all budget writers.
            with contextlib.redirect_stdout(io.StringIO()):
                cli.cmd_decide(argparse.Namespace(
                    project=getattr(args, "project", None), json=False, list=False, review=False, n=30, task=None,
                    decision=f"task caps raised for {p.slug}: {before} → {limits or 'off'}", why=args.because.strip(),
                    rejected="", kind="costly", reverses=None))
        groups = data.setdefault("task_limits", {})
        if limits:
            groups[p.slug] = limits
        else:
            groups.pop(p.slug, None)
    return cli.out(args, {"project": p.slug, "task_limits": limits}, f"{p.slug} task caps: {limits or 'off'}")


_TASK_SPEND = {"key": None, "off": 0, "sums": {}}  # T-14048: the ledger's per-task totals, as far as it has been read
_TASK_SPEND_LOCK = threading.Lock()


def _is_builder(row):
    """T-10427. The previous runner used run with the task ID in detail. As in _in_group, a run row explicitly
    attributed to another role is not a builder session. A headless builder is one: its row carries its receipt."""
    feature = row.get("source_feature") or row.get("feature")
    return feature == "run.build" or (feature == "builder" and bool(row.get("builder_receipt"))) or (feature == "run" and row.get("role") in (None, "builder"))


def _tally(acc, row):
    """T-14048: add one builder session to its task's totals, acc = [usd, launches, unknown, bad, assumed]. A session that
    told no cost counts at what was assumed for it, or at what its own calls booked (task_usd: a --runner session). With none
    of them it is unknown: it counts as a launch and stays distinct from zero. A bad price marks the task bad (its caller
    raises)."""
    told = [row.get(k) for k in ("usd", "assumed_usd")]
    if told[0] is None:
        told[0] = row.get("task_usd")
    if told == [None, None]:
        acc[2] += 1
    elif any(v is not None and (not _num(v) or v < 0) for v in told):
        acc[3] = True
    elif not acc[3]:
        acc[0] += (told[0] or 0) + (told[1] or 0)
        acc[4] += told[1] or 0
        if not math.isfinite(acc[0]):
            acc[3] = True
    acc[1] += 1


def _task_sums():
    """T-14048: ({json [project, task]: [usd, launches, unknown, bad, assumed]}, the same for a last line still being written)
    over spend.jsonl, cached. A call reads only the bytes appended since the last one, keyed on the path, the file's
    inode and the offset read so far; a replaced or shrunk file is read again from the start. A row that does not parse
    raises and commits nothing, so the next call raises again. The last line counts for this call only: it is read whole
    by a later call, once its newline is written."""
    path = _path("spend.jsonl")
    with _TASK_SPEND_LOCK:
        st = os.stat(path)  # FileNotFoundError is the caller's
        key = (path, st.st_dev, st.st_ino)
        if _TASK_SPEND["key"] != key or st.st_size < _TASK_SPEND["off"]:
            _TASK_SPEND.update(key=key, off=0, sums={})
        sums, partial, end = {}, {}, _TASK_SPEND["off"]
        with open(path, "rb") as f:
            f.seek(end)
            for line in iter(f.readline, b""):
                whole = line.endswith(b"\n")
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError
                if _is_builder(row):
                    k = json.dumps([row.get("project"), row.get("task", row.get("detail"))])
                    _tally((sums if whole else partial).setdefault(k, [0.0, 0, 0, False, 0.0]), row)
                if not whole:
                    break
                end += len(line)
        cached = _TASK_SPEND["sums"]  # the new whole rows join the cached totals only now that they all parsed
        for k, acc in sums.items():
            tot = cached.setdefault(k, [0.0, 0, 0, False, 0.0])
            tot[0] += acc[0]
            tot[1] += acc[1]
            tot[2] += acc[2]
            tot[3] = tot[3] or acc[3] or not math.isfinite(tot[0])
            tot[4] += acc[4]
        _TASK_SPEND["off"] = end
        return cached, partial


def task_spend(tid, project):
    """(USD, launches, unknown) of a task's builder sessions: _task_totals without the assumed part."""
    return _task_totals(tid, project)[:3]


def _bad_line(key=None):
    """Which line of the spend ledger a task cap cannot use, for its refusal: the first one that does not parse, or, for one
    task's key, its first row with no usable amount."""
    with contextlib.suppress(OSError), open(_path("spend.jsonl"), "rb") as f:
        for n, line in enumerate(f, 1):
            acc = [0.0, 0, 0, False, 0.0]
            try:
                row = json.loads(line)
                if key and isinstance(row, dict) and _is_builder(row) and json.dumps([row.get("project"), row.get("task", row.get("detail"))]) == key:
                    _tally(acc, row)
            except (ValueError, RecursionError):
                row = None
            if not isinstance(row, dict) or acc[3]:
                return f" (line {n} of {_path('spend.jsonl')})"
    return ""


def _task_totals(tid, project):
    """Sum only actual builder sessions. Planning, review, land and spawn telemetry never count as launches.
    Unknown prices still count as launches and remain distinct from zero. Stream the full retained ledger.
    (USD, launches, unknown, the assumed part of the USD)."""
    try:
        cached, partial = _task_sums()
    except FileNotFoundError:
        cached, partial = {}, {}
    except (OSError, ValueError, RecursionError, OverflowError):
        raise BudgetError(f"{tid}: cannot verify the runner spend ledger{_bad_line()}. Check spend.jsonl before retrying.") from None
    k = json.dumps([project, tid])
    # The task index reads the file directly. Keep projected launches in its uncached, single-call totals.
    for row in getattr(_ADMITTED, "preview", None) or ():
        if _is_builder(row) and row["project"] == project and row["task"] == tid:
            _tally(partial.setdefault(k, [0.0, 0, 0, False, 0.0]), row)
    usd, launches, unknown, bad, assumed = 0.0, 0, 0, False, 0.0
    for acc in (cached.get(k), partial.get(k)):
        if acc:
            usd, launches, unknown, bad = usd + acc[0], launches + acc[1], unknown + acc[2], bad or acc[3]
            assumed += acc[4]
    if bad or not math.isfinite(usd):
        raise BudgetError(f"{tid}: cannot verify the runner spend ledger{_bad_line(k)}. Check spend.jsonl before retrying.")
    return round(usd, 4), launches, unknown, round(assumed, 4)


def check_task(tid, p, held=()):
    """Return the running total if capped. Reaching either limit prevents the next start. held: the USD of each session of
    this task that runs now (admit)."""
    limits = _task_limits(_raw_or_refuse(), p.slug)
    if not limits:
        return None
    usd, launches, unknown, assumed = _task_totals(tid, p.slug)
    total = f"{tid}: {money(usd, assumed)} over {launches} builder launch(es)"
    if held:
        usd, launches = usd + sum(held), launches + len(held)
        total += f" and {len(held)} running (${sum(held):.2f} reserved)"
    if unknown:
        total += f" ({unknown} unpriced)"
    cause = ""
    if "launches" in limits and launches >= limits["launches"]:
        cause = f"{limits['launches']} launch cap reached"
    elif "usd" in limits:
        high = usage_high(p)
        ceiling = limits["usd"] / 2 if high else limits["usd"]
        if unknown:
            cause = "task spend cannot be verified"
        elif usd >= ceiling:
            cause = f"${ceiling:.2f} task cap reached" + (" (economy mode)" if high else "")
    if cause:
        raise BudgetError(f"{total}, {cause}. Diagnose before retrying. Review this project's limits with sampo budget; a higher "
                          f"cap lets it start again: sampo budget set --task USD --task-launches N --because \"<why>\"")
    return total
FLOW_STOP = 1.2  # T-10463: a stage that spends past this multiple of its estimate stops its flow, checkpointed


class FlowStopped(BudgetError):  # a BudgetError: a clean refusal to the caller, with the checkpoint already written
    pass


def _flow_path(feature):
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(feature))[:80] or "flow"
    return os.path.join(c.state_dir(), "flows", safe + ".json")


def _flow_load(feature):
    try:
        with open(_flow_path(feature), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict) or not isinstance(data.get("stages"), dict):
        data = {"stages": {}}
    return data


def _flow_save(feature, data):
    os.makedirs(os.path.dirname(_flow_path(feature)), exist_ok=True)
    c.write_atomic(_flow_path(feature), json.dumps(data, sort_keys=True))


def _boot_id():
    try:
        with open("/proc/sys/kernel/random/boot_id", encoding="utf-8") as f:
            return f.read().strip() or "unknown"
    except OSError:
        return "unknown"


def _stage_key(stage, inputs):
    """A stage's checkpoint key: its name and its inputs under this boot, so a reboot never reuses a checkpoint."""
    raw = json.dumps({"boot": _boot_id(), "stage": stage, "inputs": inputs}, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _usd(v, what):
    try:
        x = float(v)
    except (TypeError, ValueError):
        x = math.nan
    if not math.isfinite(x) or x < 0:
        raise BudgetError(f"envelope: {what} needs a finite USD of 0 or more")
    return round(x, 4)


def envelope(feature, estimates):
    """T-10463: start a fan-out flow under a spend envelope, its stages' USD estimates summed. Refuses to start
    (BudgetError) when the total would pass the per-command or today's cap. Stages checkpointed by an earlier run stay,
    so a rerun can skip the ones whose inputs are unchanged."""
    if not isinstance(estimates, dict) or not estimates:
        raise BudgetError('envelope: name each stage with its USD estimate, e.g. {"review:intent": 0.5}')
    clean = {str(k): _usd(v, f"stage {k!r}") for k, v in estimates.items()}
    total = round(sum(clean.values()), 4)
    check(feature, total, smaller="cut the stages' estimates or the flow's scope")
    data = _flow_load(feature)
    data.update(estimates=clean, total=total, spent=0.0, started=c.now())
    _flow_save(feature, data)
    return {"feature": feature, "total": total, "stages": clean}


def begin_stage(feature, stage, inputs=None):
    """Before a stage: "skip" when its checkpoint is done under the same inputs and boot, else "run". Refuses
    (BudgetError) a stage outside the envelope, and any stage once this run's spend has passed the envelope."""
    data = _flow_load(feature)
    est = data.get("estimates")
    if not isinstance(est, dict) or stage not in est:
        raise BudgetError(f"envelope: {stage!r} is not a stage of {feature}'s envelope; start it first: "
                          f"fm budget flow {feature} --start --estimates '{{...}}'")
    rec = data["stages"].get(stage) or {}
    if rec.get("state") == "done" and rec.get("key") == _stage_key(stage, inputs or {}):
        return "skip"
    spent = float(data.get("spent") or 0.0)
    if spent + est[stage] > data["total"] + 1e-9:
        raise BudgetError(f"envelope: {feature} has spent ${spent:.2f} of its ${data['total']:.2f} envelope; {stage} "
                          f"(about ${est[stage]:.2f}) would pass it")
    return "run"


def end_stage(feature, stage, inputs=None, usd=None):
    """After a stage. usd is its measured cost; None when the runtime reports none, and then its estimate stands in
    (checkpointed as unmeasured, not on the ledger). Past FLOW_STOP x its estimate the flow stops: the stage is
    checkpointed as stopped and FlowStopped raised. Otherwise the stage is checkpointed done under its inputs."""
    data = _flow_load(feature)
    est = data.get("estimates")
    if not isinstance(est, dict) or stage not in est:
        raise BudgetError(f"envelope: {stage!r} is not a stage of {feature}'s envelope")
    measured = usd is not None
    cost = _usd(usd, f"stage {stage!r}") if measured else est[stage]
    key = _stage_key(stage, inputs or {})
    data["spent"] = round(float(data.get("spent") or 0.0) + cost, 4)
    stopped = measured and cost > FLOW_STOP * est[stage] + 1e-9
    data["stages"][stage] = {"key": key, "state": "stopped" if stopped else "done", "usd": cost,
                             "measured": measured, "estimate": est[stage]}
    _flow_save(feature, data)
    if measured:
        record(feature, usd=cost, runs=0, detail=f"stage {stage}")
    if stopped:
        raise FlowStopped(f"budget: {stage} of {feature} spent ${cost:.2f}, past {FLOW_STOP:g}x its ${est[stage]:.2f} "
                          f"estimate; the flow stopped and checkpointed the stages done so far (a rerun resumes there)")
    return data["stages"][stage]


def cmd_flow(args):
    """fm budget flow FEATURE --start --estimates JSON | --begin STAGE | --end STAGE [--inputs JSON] [--usd N]: the gate a
    Workflow flow runs before and after each stage (T-10463); --json for the flow's own reading."""
    from sampo import cli
    feature = args.value
    if not feature:
        raise cli.UsageError("budget flow needs a feature name")
    try:
        inputs = json.loads(args.flow_inputs or "{}")
        estimates = json.loads(args.flow_estimates) if args.flow_estimates is not None else None
    except ValueError as e:
        raise cli.UsageError(f"--inputs and --estimates are JSON: {e}")
    if args.flow_start:
        if estimates is None:
            raise cli.UsageError("--start needs --estimates JSON")
        res = envelope(feature, estimates)
        return cli.out(args, res, f"envelope {feature}: ${res['total']:.2f} over {len(res['stages'])} stage(s)")
    if args.flow_begin:
        act = begin_stage(feature, args.flow_begin, inputs)
        return cli.out(args, {"stage": args.flow_begin, "action": act}, f"{args.flow_begin}: {act}")
    if args.flow_end:
        try:
            rec = end_stage(feature, args.flow_end, inputs, usd=args.usd)  # --usd is the flag set also uses
        except FlowStopped as e:
            raise cli.UsageError(str(e))
        return cli.out(args, rec, f"{args.flow_end}: {rec['state']}")
    raise cli.UsageError("budget flow needs --start, --begin STAGE or --end STAGE")


def _lift_text():
    """The cap lift in force, as `sampo budget` shows it, or ""."""
    lift = _lift(_raw())
    return ", ".join(f"{k} ${v:.2f}" for k, v in lift.items()) + f" until {_when(float(_raw()['lift']['until']))}" if lift else ""


def cmd_lift(args):
    """T-5563: `sampo budget lift DATE --day USD --run USD`, or `lift off`. A lift over a stored cap says why, as set does."""
    from sampo import cli
    if not args.value:
        raise cli.UsageError("budget lift needs a date (or off): sampo budget lift 2026-12-31 --day 50 --because \"<why>\"")
    cur = _caps(_raw())
    up = [(k, v) for k, v in (("day", args.day), ("run", args.run)) if v is not None and v > cur[k]]
    if up and not args.because and args.value.strip().lower() not in ("off", "none"):
        raise cli.UsageError("raising a cap needs --because \"<why>\" (it is recorded as a costly decision)")
    try:
        lift = set_lift(args.value, args.day, args.run)
    except BudgetError as e:
        raise cli.UsageError(str(e))
    if lift and up:
        import argparse
        cli.cmd_decide(argparse.Namespace(
            project=getattr(args, "project", None), json=False, list=False, review=False, n=30, task=None,
            decision=f"budget lifted: {', '.join(f'{k} {cur[k]:g} → {v:g}' for k, v in up)} until {_when(lift['until'])}",
            why=args.because, rejected="", kind="costly", reverses=None))
    return cli.out(args, {"lift": lift}, "cap lift: " + (_lift_text() or "none"))


def cmd_budget(args):
    from sampo import cli
    if args.action == "flow":
        return cmd_flow(args)
    p = cli.resolve(args)  # before a lift too: outside a project its decision could not be recorded
    if args.action == "lift":
        return cmd_lift(args)
    if any(getattr(args, k, None) is not None for k in ("task_usd", "task_launches")) or getattr(args, "task_off", False):
        return _set_task_limits(p, args)
    if args.action == "set" and getattr(args, "group", None):  # T-6504: a spend budget per group, project and period
        proj, period = getattr(args, "of_project", None) or "", args.period or "day"
        prior = [r["usd"] for r in spend_budgets() if (r["group"], r["project"], r["period"]) == (args.group, proj, period)]
        if prior and args.usd is not None and args.usd > prior[0] and not args.because:
            raise cli.UsageError("raising a spend budget needs --because \"<why>\" (it is recorded as a costly decision)")
        try:
            row = set_spend(args.group, args.usd, project=proj, period=period)
        except BudgetError as e:
            raise cli.UsageError(str(e))
        if prior and row["usd"] > prior[0]:
            import argparse
            cli.cmd_decide(argparse.Namespace(
                project=getattr(args, "project", None), json=False, list=False, review=False, n=30, task=None,
                decision=f"spend budget raised: {args.group} in {row['project'] or 'all projects'} {period} "
                         f"${prior[0]:.2f} → ${row['usd']:.2f}", why=args.because,
                rejected="", kind="costly", reverses=None))
        label = f"{row['group']} in {row['project'] or 'all projects'}: ${row['usd']:.2f} {row['period']}"
        return cli.out(args, row, "spend budget: " + label)
    if args.action == "set":
        if getattr(args, "stop_percent", None) is not None:  # T-8478: this project's weekly stop
            _check_stop_percent(args.stop_percent)  # only drive accepts zero to clear
            set_pace_bar(args.stop_percent, p, because=args.because, project=getattr(args, "project", None))
            if args.day is None and args.run is None and getattr(args, "until", None) is None:
                return cli.out(args, {"stop_percent": stop_percent(p)}, f"usage stop: {stop_percent(p):g}% weekly")
        if getattr(args, "until", None) is not None:  # T-3902: the horizon (not a cap: no decision to record)
            set_horizon(parse_until(args.until))
            if args.day is None and args.run is None:
                return cli.out(args, {"until": horizon()}, "horizon: " + _horizon_text())
        cur = _caps(_raw())  # machine changes compare with the machine, never a temporary task ceiling
        new = {"day": args.day, "run": args.run}
        bad = [k for k, v in new.items() if v is not None and not (math.isfinite(v) and v >= 0)]
        if bad:
            raise cli.UsageError(f"caps are finite numbers ≥ 0: {', '.join(bad)}")
        up = [k for k, v in new.items() if v is not None and v > cur[k]]
        if up and not args.because:
            raise cli.UsageError("raising a cap needs --because \"<why>\" (it is recorded as a costly decision)")
        res = set_caps(**new)
        if up:  # not blocked: recorded for the user's review of costly decisions
            import argparse
            cli.cmd_decide(argparse.Namespace(
                project=getattr(args, "project", None), json=False, list=False, review=False, n=30, task=None,
                decision=f"budget raised: {', '.join(f'{k} {cur[k]:g} → {res[k]:g}' for k in up)}", why=args.because,
                rejected="", kind="costly", reverses=None))
        return cli.out(args, res, "caps: " + ", ".join(f"{k} {v:g}" for k, v in res.items()))
    rows = ledger(args.days, limit=None)
    today = [e for e in rows if e.get("day") == _today()]
    usd, tokens = spent(today)
    unsure = assumed_in(today)
    cur, high = effective(p)
    by = {}
    for e in rows:
        f = by.setdefault(e.get("feature"), {"usd": 0.0, "runs": 0, "tokens": 0})
        f["usd"] += charged(e)
        if e.get("assumed_usd"):
            f["assumed_usd"] = f.get("assumed_usd", 0.0) + e["assumed_usd"]
        f["runs"] += e.get("runs") or 0
        f["tokens"] += e.get("tokens") or 0
    pause = subagent_pause(p)
    week = rate_limits().get("seven_day")
    pc = pace(week)  # T-3902: the weekly pace against the horizon, when one is set
    lines = [f"today: ${usd:.2f} of ${cur['day']:.2f}" + (f" (${unsure:.2f} of it assumed: cost unknown)" if unsure else "") + f" · per command ≤ ${cur['run']:.2f}" + (f" (halved: {high})" if high else ""),
             "  headless runs only; the lead and its subagents are in sampo cost --all-in",  # T-13207
             f"subagents: {tokens:,} tokens today · " + (f"waiting: {pause}" if pause else "running (usage on pace)"),
             f"weekly: {_pace_text(week, pc)}",
             f"horizon: {_horizon_text()}",
             f"usage stop: {stop_percent(p):g}% weekly"]
    if lifted := _lift_text():
        lines.insert(1, f"cap lift: {lifted}")
    task_limits = _task_limits(_raw(), p.slug)
    if task_limits:
        lines.append(f"per-task runner caps in {p.slug}: {task_limits} (USD halves in economy mode)")
    lines += [f"  {k}: ${v['usd']:.2f} over {v['runs']} run(s)" + (f", {v['tokens']:,} tokens" if v["tokens"] else "")
              + (f", ${v['assumed_usd']:.2f} of it assumed (cost unknown)" if v.get("assumed_usd") else "")
              for k, v in sorted(by.items(), key=lambda kv: -kv[1]["usd"] - kv[1]["tokens"] / 1e6)]
    spend = [dict(b, spent=spent_in(b["group"], b["project"], b["period"]),
                  assumed=assumed_in(_rows_in(b["group"], b["project"], b["period"]))) for b in spend_budgets()]  # T-6504
    lines += [f"  spend {b['group']} in {b['project'] or 'all projects'}: {money(b['spent'], b['assumed'])} of ${b['usd']:.2f} "
              f"{b['period']}" for b in spend]
    try:  # T-8996: the payback meter: what each optional feature cost against what it saved, and what it was turned down for
        pay = refresh(p)
        off = {n: turned_down(n, p) for n in pay if pay[n]["state"] == "negative"}
    except Exception:  # a meter that cannot read never breaks the budget report
        pay, off = {}, {}
    lines += [f"payback ({PAYBACK_DAYS} days): " + (", ".join(
        f"{n} {r['payback_usd']:+.2f} USD ({r['state']})" for n, r in pay.items() if r["runs"]) or "no optional feature has run")]
    lines += [f"  turned down: {why}" for why in off.values() if why]
    lead = lead_stats(p)  # T-10426: the lead's turns per landed lane and its poll share
    if (ll := lead_line(lead)):
        lines.append(ll)
    cli.out(args, {"today_usd": usd, "today_subagent_tokens": tokens, "caps": cur, "task_limits": task_limits, "halved": high, "lead": lead,
                     "subagents_paused": pause, "by_feature": by, "week": week, "pace": pc,
                     "horizon": horizon(), "samples": len(samples()), "payback": pay,
                     "turned_down": {n: w for n, w in off.items() if w}, "spend": spend},
              "\n".join(lines))


LEAD_TAIL = 5000  # T-10426: the newest ledger lines the lead's poll share reads (fm next's own look size)


LEAD_READ = re.compile(r"(?:cd\s+\S+\s*$|echo\b[^>]*$|(?:cd\s+\S+\s*|timeout\s+\S+\s+)*(?:(?:sampo|fm)\s+(?:-p\s+\S+\s+)?"
                       r"(?:task\s+(?:show|ls)|pulse|next|state|jobs|budget|queue|which|find|outline|logs|status|blocked|"
                       r"board|lane\s+(?:stats|status)|train)\b|sed\s+-n|cat\b|grep\b|rg\b|head\b|tail\b|wc\b|ls\b|"
                       r"git\s+(?:status|log|diff|show)\b|true\b))")


def _reads_only(cmd):
    """T-10426: a Bash command that only reads: each part of it (split at ; && || |) is a sampo read verb or a read tool."""
    if not isinstance(cmd, str) or not cmd.strip():
        return False
    if ">" in re.sub(r"\d*>&\d+", "", cmd):  # a redirect (> file, >> file) writes: 2>&1 alone does not
        return False
    return all(not x.strip() or LEAD_READ.match(x.strip()) for x in re.split(r";|&&|\|\||\|", cmd))


def lead_polls(p, events=None):
    """T-10426: the lead's turns in the ledger's recent lines (a subagent stop that is not a pilot's: the turns the landing
    metric counts) and how many of them only polled: since its previous turn the lead's session ran nothing but read-only
    Bash (sampo pulse, task show, next; sed, grep, ls) and wrote no ledger event (an edit, a capture, a run, a stage).
    Returns (turns, polls)."""
    from sampo import pilotsig
    turns = polls = 0
    wrote = {}  # session -> whether it wrote something since its last turn
    for e in (c.ledger_tail(p, LEAD_TAIL) if events is None else events):
        sid = e.get("session_id")
        if pilotsig.is_pilot(sid):
            continue
        kind = e.get("event")
        if kind == "subagent":
            turns += 1
            polls += 0 if wrote.get(sid) else 1
            wrote[sid] = False
        elif not (kind == "auto" and _reads_only((e.get("data") or {}).get("cmd"))):
            wrote[sid] = True
    return turns, polls


def lead_stats(p):
    """T-10426: the lead's cost as numbers: turns per landed lane (lanes.landing), the turns read and how many only polled.
    None when there is nothing to measure (no lane landed since a return and no lead turn on record)."""
    from sampo import lanes
    try:
        land = lanes.landing(p)
    except Exception:  # a metric that cannot read says nothing: it never breaks the budget or the Next hint
        land = None
    turns, polls = lead_polls(p)
    if not land and not turns:
        return None
    return {"turns_per_lane": land["turns_per_lane"] if land else None, "landed": land["landed"] if land else 0,
            "turns": turns, "poll_only": polls, "poll_share_pct": round(100 * polls / turns) if turns else None}


def lead_line(s):
    """The budget's lead line (T-10426) from lead_stats: what the lead's turns cost per landed lane, and the share of them
    that only polled. None when there is nothing to say."""
    if not s:
        return None
    per = (f"{s['turns_per_lane']:g} lead turns per landed lane ({s['landed']} landed)" if s["turns_per_lane"] is not None
           else "no lane landed since a return")
    share = (f"{s['poll_share_pct']}% of its last {s['turns']} turns only polled" if s["turns"]
             else "no lead turn on record")
    return f"lead: {per} · {share}"


def lead_hint(p):
    """The Next hint's short form of lead_line (T-10426), with its leading separator; '' when there is nothing to say."""
    try:
        s = lead_stats(p)
    except Exception:  # noqa: BLE001 — the Next hint never breaks on a meter it cannot read
        return ""
    if not s or s["poll_share_pct"] is None:
        return ""
    per = f"{s['turns_per_lane']:g} turns/lane · " if s["turns_per_lane"] is not None else ""
    return f" · lead {per}{s['poll_share_pct']}% of turns only polled"


def _when(at):
    return datetime.datetime.fromtimestamp(at, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _horizon_text():
    """The horizon as the user set it (T-3902): the time, 'the weekly reset' (its time as the snapshot has it), or none."""
    if _raw().get("until") == "reset":
        at = horizon()
        return f"the weekly reset ({_when(at)})" if at else "the weekly reset (no reading yet)"
    at = horizon()
    return _when(at) if at else ("none" if _raw().get("until") is None else "past, the 75% floor applies")


def _pace_text(week, pc):
    """T-3902: used %, the last 3 h's rate, the allowance to the horizon and the projection there, and the state."""
    if week is None:
        why = unknown_why("seven_day")  # T-4671: a reading too old to stand is unknown, said with its age
        return f"unknown ({why})" if why else "no reading yet (a statusline snapshot supplies it)"
    if pc is None:
        return f"{week:g}% used · no horizon, so the 75% floor applies (sampo budget set --until TIME)"
    rate = "unknown (under two samples 15 min apart)" if pc["rate"] is None else f"{pc['rate']:g}%/h"
    proj = "" if pc["projected"] is None else f" · projected {pc['projected']:g}% at {_when(pc['until'])}"
    return (f"{week:g}% used · last 3 h {rate} · allowance {pc['allowance']:g}%/h to {_when(pc['until'])}{proj} · "
            + ("hold: optional work waits" if pc["hold"] else "release: optional work runs"))
