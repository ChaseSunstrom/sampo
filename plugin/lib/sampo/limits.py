"""T-10502: `sampo limits`, read-only: every limit in force for this project, with its value, when it was set, why and who
set it. A limit a steer set (`sampo drive --pace off`, a user steer per T-2327) is flagged to re-check once it has held
a day (T-4131 part 3). Each limit keeps its own record (meta, the drive events, the trigger table, budget.json); nothing
here writes, and a record that doesn't say is shown as unknown."""
import time

from sampo import core as c

DAY = 86400
UNKNOWN = "unknown"


def _ts(s):
    """The epoch seconds of a ledger or table stamp, or None."""
    t = c.parse_ts(s) if isinstance(s, str) else None
    return t.timestamp() if t else None


def _last(p, kind, key):
    """The newest ledger event of this kind whose data carries key: its (ts, data), or None."""
    best = None
    for e in c.ledger_events(p, (kind,)):  # the whole ledger: a busy pool writes 5,000 newer lines within a day
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        t = _ts(e.get("ts"))
        if key in d and t is not None and (best is None or t > best[0]):
            best = (t, d)
    return best


def rows(p, now=None):
    """Every limit in force, as dicts: limit, value, set_at (ISO or unknown), why, set_by (user, steer, default or
    unknown), recheck (a steer's limit held a day or more), source (the record it was read from)."""
    now = now or time.time()
    out = []

    def add(name, value, set_at=None, why=None, set_by=UNKNOWN, source=""):
        held = None if set_at is None else now - set_at
        out.append({"limit": name, "value": value,
                    "set_at": UNKNOWN if set_at is None else time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(set_at)),
                    "why": why or UNKNOWN, "set_by": set_by,
                    "recheck": bool(set_by == "steer" and held is not None and held >= DAY), "source": source})

    from sampo import budget, lanes, plugins, triggers
    meta = c.read_meta(p)

    # economy mode: computed from the usage reading, nobody sets it
    add("economy mode", "on" if budget.usage_high(p) else "off", why="computed from usage, not set",
        set_by="default", source="budget.usage_high")

    # pace drops: meta, set only by drive --pace, which stores when; before it did, the newest drive event that carries it says
    pace = meta.get("pace_drops", None)
    if pace is None:
        add("pace drops", "on", set_by="default", why="the default", source="meta")
    else:
        at = _ts(meta.get("pace_drops_at"))
        if at is None and (ev := _last(p, "drive", "pace_drops")):
            at = ev[0]
        steer = pace is False  # drive --pace off is the user's steer (T-2327), whether or not its event is still there
        add("pace drops", "on" if pace else "off", set_at=at, set_by="steer" if steer else UNKNOWN,
            why="drive --pace off: a user steer" if steer else None, source="meta, drive event")

    # lane max: the builders cap in meta, or the default
    raw = meta.get("builders")
    add("lane max", lanes.AUTO if raw == lanes.AUTO else lanes.builders_cap(p),
        set_by="default" if raw is None else UNKNOWN, why="the default" if raw is None else None,
        source="meta builders")

    # budget caps: budget.json keeps no record of a set
    try:
        for k, v in sorted(budget.caps().items()):
            add(f"budget {k}", v, source="budget.json")
    except budget.BudgetError as e:
        add("budget caps", f"unreadable ({type(e).__name__})", source="budget.json")

    # trigger allowances: each row the user set keeps its set_at in the trigger table
    table = triggers._load(p, "trigger-table.json")
    for name, r in sorted(table.items()):
        if isinstance(r, dict) and r.get("budget") is not None:
            add(f"trigger {name} budget", r["budget"], set_at=_ts(r.get("set_at")), set_by="user",
                source="trigger-table.json")

    # installed plugins: no record of when or by whom
    for pid, info in sorted(plugins.installed(project=True).items()):
        add(f"plugin {pid}", "enabled" if info.get("enabled") else "disabled", source="installed plugins")
    return out


def cmd_limits(args):
    from sampo import cli
    p = cli.resolve(args)
    rs = rows(p)
    flagged = [r["limit"] for r in rs if r["recheck"]]
    text = "\n".join(f"{r['limit']}: {r['value']}  set {r['set_at']} by {r['set_by']}; why: {r['why']}"
                     + ("  ⚑ held a day or more: re-check" if r["recheck"] else "") for r in rs) or "no limits in force"
    cli.out(args, {"limits": rs, "recheck": flagged}, text + (f"\n{len(flagged)} to re-check: {', '.join(flagged)}"
                                                              if flagged else ""))
