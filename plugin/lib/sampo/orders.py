"""Standing orders (T-0452): requests that capture themselves on a schedule or when a file changes — "every week,
check the dependencies", "when api.json changes, review it". fm night runs them; fm orders run does too.

T-14941: --at takes a time of day (09:00), days with one (mon-fri 09:00) or a five-field cron line (0 9 * * 1-5), read in
--tz, a zone name such as Europe/Berlin (none: this machine's). The order is due at its newest time since it last fired, so a
night with the machine off gives one capture, not one per missed time. How close to its time it fires is how often
sampo orders run or the night tick runs."""
import datetime
import hashlib
import json
import os
import re
import time

from sampo import core as c

_PERIOD = re.compile(r"(\d+)([mhdw])")
_SECONDS = {"m": 60, "h": 3600, "d": 86400, "w": 7 * 86400}
_CLOCK = re.compile(r"(?:(\S+)\s+)?(\d{1,2}):(\d\d)")
_DAYS = {d: i for i, d in enumerate(("sun", "mon", "tue", "wed", "thu", "fri", "sat"))}
_MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
_FIELDS = (("minute", 0, 59, {}), ("hour", 0, 23, {}), ("day of the month", 1, 31, {}), ("month", 1, 12, _MONTHS),
           ("day of the week", 0, 7, _DAYS))
_LOOK_BACK = 400  # days: an order that slept longer than this is looked at from there


def _field(text, name, low, high, names):
    """The set of values one cron field allows: *, a value, a range, each with /step, and lists of them."""
    out = set()
    for part in text.lower().split(","):
        span, slash, step = part.partition("/")
        first, dash, last = span.partition("-")
        try:
            if slash and not 1 <= int(step) <= high:
                raise ValueError
            value = lambda v: names[v] if v in names else int(v)  # noqa: E731
            a = low if span == "*" else value(first)
            b = high if span == "*" or slash and not dash else value(last) if dash else a
            if names is _DAYS and dash and b == 0:  # fri-sun
                b = 7
            if not (low <= a <= high and low <= b <= high) or a > b:
                raise ValueError
        except ValueError:
            raise ValueError(f"{part!r} is no {name} ({low} to {high})") from None
        out.update(range(a, b + 1, int(step) if slash else 1))
    return out


def schedule(text):
    """The five sets of an --at line and whether its two day fields are both given (then either one is enough, as cron has it).
    ValueError says what is wrong with it."""
    text = " ".join(str(text).split())
    m = _CLOCK.fullmatch(text)
    if m:
        text = f"{int(m[3])} {int(m[2])} * * {m[1] or '*'}"
    parts = text.split(" ")
    if len(parts) != 5:
        raise ValueError("a time is 09:00, mon-fri 09:00, or five cron fields: minute hour day month weekday")
    sets = [_field(part, *spec) for part, spec in zip(parts, _FIELDS)]
    if 7 in sets[4]:  # cron's other Sunday
        sets[4].add(0)
    both = parts[2] != "*" and parts[4] != "*"
    longest = {2: 29, 4: 30, 6: 30, 9: 30, 11: 30}
    if parts[2] != "*" and not both and min(sets[2]) > max(longest.get(mon, 31) for mon in sets[3]):
        raise ValueError("no such day in those months: it would never fire")
    return sets, both


def zone(name):
    """The zone an order's times are read in, None for this machine's. ValueError when there is no such zone."""
    if not name:
        return None
    import zoneinfo
    try:
        return zoneinfo.ZoneInfo(name)
    except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
        raise ValueError(f"no time zone {name!r}: a name such as Europe/Berlin, America/Chicago or UTC") from None


def last_time(at, tz, since, now):
    """The newest scheduled moment after `since` and not after `now` (epochs), or None. A time the clocks skip counts at the
    moment they jump past it, and one they repeat counts once."""
    (minutes, hours, days, months, weekdays), both = schedule(at)
    where = zone(tz)
    local = lambda t: datetime.datetime.fromtimestamp(t, where)  # noqa: E731
    day, first = local(now).date(), max(local(since).date(), local(now).date() - datetime.timedelta(days=_LOOK_BACK))
    while day >= first:
        dom, dow = day.day in days, day.isoweekday() % 7 in weekdays
        if day.month in months and (dom or dow if both else dom and dow):
            for hour in sorted(hours, reverse=True):
                for minute in sorted(minutes, reverse=True):
                    t = datetime.datetime(day.year, day.month, day.day, hour, minute, tzinfo=where).timestamp()
                    if t <= since:
                        return None  # the times before it are older still
                    if t <= now:
                        return t
        day -= datetime.timedelta(days=1)
    return None


def _when(o):
    if o.get("at"):
        return f"at {o['at']}" + (f" {o['tz']}" if o.get("tz") else "")
    return f"every {o['every']}" if o.get("every") else f"when {o['on_change']} changes"


def _path(p):
    return os.path.join(p.dir, "orders.json")


def load(p):
    try:
        with open(_path(p), encoding="utf-8") as f:
            orders = json.load(f)
        return orders if isinstance(orders, list) else []
    except (OSError, ValueError):
        return []


def _save(p, orders):
    c.write_atomic(_path(p), json.dumps(orders, indent=1) + "\n")


def _sig(p, rel):
    try:
        with open(os.path.join(p.root, rel), "rb") as f:
            return hashlib.sha1(f.read()).hexdigest()
    except OSError:
        return "missing"


def _seed(p, b):
    """T-10548: a task an order captured, seeded from its kind's table (criterion and verify, as `sampo intake` does for a
    DOCUMENT: line). An outward kind (MESSAGE reaches a person, OPS acts on a service) is always a draft that asks first: the
    task's own `policy` outranks the project's kind_policy table, so no setting turns an order's send into an unapproved one."""
    from sampo import kinds
    k = kinds.get(b.type)
    if not k:
        return b
    kinds.fill(b, [], [])
    if k.outward:
        b.meta.update(policy="ask", draft=True)
    c.save_brief(p, b)
    return b


def test_run(p, n):
    """T-10548: run order `n` once into a scratch folder (work/order-N/test-run under the project's state) and report what
    it would produce: the brief the captured task would start from, and for an outward kind a draft whose status is
    "draft" and whose `sent` is false. No task is captured, no event is logged, the order's period is not used up, and
    nothing is sent: `sent` is always []. Rerunning rewrites the same files. ponytail: the task workspace (T-10544) and the
    outbox (T-10545) are not built yet; this writes its own files, and moves onto them when they land."""
    from sampo import cli
    from sampo import kinds
    o = next((x for x in load(p) if x.get("n") == n), None)
    if o is None:
        raise cli.UsageError(f"no order {n} (sampo orders list shows the numbers)")
    title, type_ = cli._title(o["text"]), (o.get("kind") or o.get("type") or "FEATURE").upper()
    k = kinds.get(type_)
    folder = os.path.join(p.dir, "work", f"order-{n}", "test-run")
    os.makedirs(folder, exist_ok=True)
    brief = os.path.join(folder, "brief.md")
    c.write_atomic(brief, f"# {title}\n\n{o['text']}\n\nKind: {type_}\nPolicy: {kinds.policy(type_, c.read_meta(p))}\n"
                   + (f"Done when: {k.done_when}\nVerify: {k.verify}\n" if k else ""))
    files, draft = [brief], None
    if k and k.outward:
        draft = os.path.join(folder, "draft.json")
        c.write_atomic(draft, json.dumps({"status": "draft", "sent": False, "kind": type_, "subject": title,
                                          "body": o["text"], "order": n}, indent=1) + "\n")
        files.append(draft)
    return {"order": n, "kind": type_, "title": title, "task": None, "files": files, "draft": draft, "sent": []}


def run(p, now=None):
    """Capture each due order once: --every after its period, --on-change when its file's content changed since the
    last look (the first look only notes it). An open task of the same title isn't captured twice. [fired orders]"""
    from sampo import cli
    now, fired = now or time.time(), []
    try:  # T-2356: the trigger table (fm triggers): orders whose captures were mostly dropped file at low priority
        from sampo import triggers
        low = triggers.noisy(p, "order")
    except Exception:
        low = None
    with c.lock(p.dir):
        orders = load(p)
        titles = {b.title for b in c.load_briefs(p) if b.status not in c.CLOSED}
        for o in orders:
            due = False
            if o.get("every"):
                m = _PERIOD.fullmatch(o["every"])
                due = bool(m) and now - float(o.get("last_ts") or 0) >= int(m.group(1)) * _SECONDS[m.group(2)]
            elif o.get("at"):
                try:
                    due = last_time(o["at"], o.get("tz"), float(o.get("last_ts") or o.get("added_ts") or now), now) is not None
                except (ValueError, TypeError, OverflowError):  # a line edited by hand: this order waits, the others run
                    continue
            elif o.get("on_change"):
                sig = _sig(p, o["on_change"])
                due, o["sig"] = o.get("sig") is not None and sig != o["sig"], sig
            if not due:
                continue
            o["last_ts"], o["last"] = now, c.now()
            title = cli._title(o["text"])
            if title not in titles:
                b = cli._create(p, title, o.get("type") or "FEATURE", c.guess_tier(o.get("type") or "FEATURE", o["text"]),
                                  "captured", raw=o["text"], source="order", priority="low" if low else "normal")
                b = _seed(p, b)  # T-10548: a non-code kind starts from its table; an outward one is a draft that asks first
                c.log_event(p, "capture", task=b.id, data={"source": "order", "order": o["n"]})
                titles.add(title)
            fired.append(o)
        _save(p, orders)
        if fired:
            c.regen_views(p)
    return fired


def cmd_orders(args):
    from sampo import cli
    p = cli.resolve(args)
    orders = load(p)
    if args.action == "add":
        at, tz = getattr(args, "at", None), getattr(args, "tz", None)
        if sum(map(bool, (args.every, args.on_change, at))) != 1:
            raise cli.UsageError("sampo orders add needs one of --every PERIOD (30m, 6h, 1d, 1w), --at TIME (09:00, mon-fri 09:00, "
                                 "or five cron fields) or --on-change PATH")
        if tz and not at:
            raise cli.UsageError("--tz goes with --at: the zone its times are read in")
        try:
            if at:
                schedule(at), zone(tz)
        except ValueError as e:
            raise cli.UsageError(f"--at: {e}" if "time zone" not in str(e) else f"--tz: {e}")
        if args.every and not _PERIOD.fullmatch(args.every):
            raise cli.UsageError("--every takes a number and m, h, d or w: 30m, 6h, 1d, 1w")
        text = " ".join(args.text).strip()
        if not text:
            raise cli.UsageError("sampo orders add … \"<what to capture>\"")
        n = max((o.get("n", 0) for o in orders), default=0) + 1
        kind = (getattr(args, "kind", None) or "").strip().upper()
        if kind and kind not in c.TYPES:  # T-10548: the name a request tag would take
            raise cli.UsageError(f"--kind {kind}: not a kind; one of {', '.join(c.TYPES)}")
        order = {"n": n, "text": c.redact(text), "every": args.every, "on_change": args.on_change,
                 "type": kind or (args.type or "FEATURE").upper(), **({"kind": kind} if kind else {}),
                 **({"at": " ".join(at.split()), "added_ts": time.time(), **({"tz": tz} if tz else {})} if at else {})}
        with c.lock(p.dir):
            _save(p, load(p) + [order])
        return cli.out(args, order, f"Order {n} added: {order['text']} ({_when(order)})")
    if args.action == "rm":
        n = int(args.text[0]) if args.text and args.text[0].isdigit() else None
        if n is None or not any(o.get("n") == n for o in orders):
            raise cli.UsageError("sampo orders rm N (sampo orders list shows the numbers)")
        with c.lock(p.dir):
            _save(p, [o for o in load(p) if o.get("n") != n])
        return cli.out(args, {"removed": n}, f"Order {n} removed.")
    if args.action == "test":  # T-10548: one order once into a scratch folder: its draft and files, nothing sent
        n = int(args.text[0]) if args.text and args.text[0].isdigit() else None
        if n is None:
            raise cli.UsageError("sampo orders test N (sampo orders list shows the numbers)")
        got = test_run(p, n)
        return cli.out(args, got, f"Order {n} test run ({got['kind']}): nothing captured, nothing sent.\n  "
                       + "\n  ".join(got["files"]) + (f"\n  draft: {got['draft']}" if got["draft"] else ""))
    if args.action == "run":
        fired = run(p)
        return cli.out(args, {"fired": fired}, f"{len(fired)} order(s) fired" + "".join(
            f"\n  {o['n']}. {o['text']}" for o in fired))
    rows = [f"  {o['n']}. {o['text']} — {_when(o)}" + (f" (last {o['last']})" if o.get("last") else "") for o in orders]
    return cli.out(args, {"orders": orders}, "\n".join(["Standing orders:"] + rows) if rows else
                     "No standing orders (sampo orders add --every 1w \"…\" or --on-change PATH \"…\").")
