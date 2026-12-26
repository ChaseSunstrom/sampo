"""fm contract (T-1158): how long and how much an unattended run may take. The Stop drive, the forever loop and fm run
consult over(p); past either bound they stop continuing and fm contract receipt says what ran. Spend is what fm budget's
ledger recorded since the contract began (fm run's sessions and subagents; an interactive session's own usage isn't in it)."""
import contextlib
import datetime
import os
import time

from sampo import budget
from sampo import core as c


def parse_until(hhmm, now=None):
    from sampo import cli  # lazy: the Stop hook imports this module and shouldn't pay for the CLI
    now = time.time() if now is None else now
    try:
        h, m = (int(x) for x in hhmm.split(":"))
        if not (0 <= h < 24 and 0 <= m < 60):
            raise ValueError
    except ValueError:
        raise cli.UsageError(f"--until takes HH:MM (24-hour, local time), got {hhmm!r}")
    lt = time.localtime(now)
    t = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, m, 0, 0, 0, -1))
    return t if t > now else time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday + 1, h, m, 0, 0, 0, -1))


def _iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def spent(p, since, upto=None, *, strict=False):
    return sum(budget.charged(e) for e in _rows(p, since, upto, strict=strict))


def _rows(p, since, upto=None, *, strict=False):
    lo, hi = _iso(since), _iso(upto) if upto else "9"
    # Cover the actual contract interval, even if a busy project filled the recent display window.
    days = max(1, (datetime.date.today() - datetime.date.fromtimestamp(since)).days + 1)
    return [e for e in budget.ledger(days=days, limit=None, strict=strict)
            if e.get("project") == p.slug and lo <= str(e.get("ts", "")) <= hi]


def tokens(p, refresh=False):
    """This project's session tokens in the cached cost figures (None: no cache yet). Never computed inline: the Stop hook
    has 5 s, so a stale cache is refreshed in a detached child."""
    from sampo import cost
    costs = cost.cached_costs(p, compute=False, refresh=refresh)
    return None if costs is None else sum(costs.values())


def used(p, k, refresh=False):
    now = tokens(p, refresh)
    return None if now is None else max(0, now - (k.get("tokens0") or 0))


class Paused(str):
    """Why nothing starts under a contract that has not ended: its bound is reached only with money that was assumed for a
    child whose cost nobody knows. It goes on when the contract gets a higher bound. over() and a launch never end the
    contract for it."""


def said(bound):
    """How a line names a bound that over() gave: 'ended (spend bound)', or the pause and its reason."""
    return str(bound) if isinstance(bound, Paused) else f"ended ({bound} bound)"


def stops(bound):
    """The same for a refusal: 'the contract is over (spend)', or 'the contract is paused: ...'."""
    return f"the contract is {bound}" if isinstance(bound, Paused) else f"the contract is over ({bound})"


def admission(p, need, held=0.0, session=0.0):
    """(why the contract of p lets this paid child not start now, or ''; the USD it has left beside what runs, None without a
    USD bound). need: the least the start takes. held: the USD reserved for what runs now (budget.admit), session: the part of
    it that the claude session this start belongs to may still spend. It ends nothing:
    over() does that, and it walks the transcripts for a token bound (here the last count is enough)."""
    k = c.read_meta(p).get("contract")
    if not k:
        return "", None
    rows = _rows(p, k["started"]) if k.get("usd") is not None and not k.get("ended") else []
    bound = k.get("ended") or _measure(p, k, time.time(), refresh=False, rows=rows)[0]
    if bound:
        return f"the contract is {said(bound)}", None
    if k.get("usd") is None:
        return "", None
    total = sum(budget.charged(e) for e in rows)
    left = k["usd"] - total - held
    if need > left + 1e-9:
        return (f"the contract is paused: {budget.money(total, budget.assumed_in(rows))} spent"
                + (f" and ${held:.2f} reserved for what runs now" if held else "")
                + (f" (${session:.2f} of it by the session this belongs to: what it leaves comes free when it ends)" if session else "")
                + f" of its ${k['usd']:g}, and this needs at least ${need:.2f}; it goes on when that ends or with a higher one "
                  "(sampo contract --usd N)"), None
    return "", left


def tracks_usd(p):
    """Whether fm run should record each session's cost: a contract with a USD bound is on and running."""
    k = c.read_meta(p).get("contract")
    return bool(k and k.get("usd") is not None and not k.get("ended"))


def _expired(k, now):
    return k.get("until") and now >= k["until"]


def _revision(path):
    try:
        info = os.stat(path)
    except FileNotFoundError:
        return None
    except OSError as e:
        raise c.PolicyError(f"cannot verify contract balance ({type(e).__name__})") from None
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _measure(p, k, now, *, refresh=True, revisions=None, rows=None):
    """A launch supplies a revision map to verify under lock. Other readers keep the Stop hook's lazy refresh."""
    if _expired(k, now):
        return "time", None
    if k.get("usd") is not None:
        if revisions is not None:
            path = budget._path("spend.jsonl")
            revisions[path] = _revision(path)
        rows = _rows(p, k["started"], strict=revisions is not None) if rows is None else rows
        total, assumed = sum(budget.charged(e) for e in rows), budget.assumed_in(rows)
        if total - assumed >= k["usd"]:
            return "spend", None
        if total >= k["usd"]:
            return Paused(f"paused: {budget.money(total, assumed)} of its ${k['usd']:g}; it goes on with a higher one "
                          "(sampo contract --usd N)"), None
    if k.get("tokens") is None:
        return None, None
    if revisions is None:
        tok = used(p, k, refresh=refresh)
    else:
        from sampo import cost
        path = cost._cache_path(p)
        # A cold read may itself publish a new cache. Confirm it without scanning spend again.
        for _ in range(3):
            revisions[path] = _revision(path)
            total = sum(cost.cached_costs(p, exact_size=True).values())
            if _revision(path) == revisions[path]:
                break
        else:
            raise c.PolicyError("contract token balance kept changing, retry the run")
        tok = max(0, total - (k.get("tokens0") or 0))
    return ("tokens" if tok is not None and tok >= k["tokens"] else None), tok


def _end(p, meta, why, now, tok):
    meta["contract"] = {**meta["contract"], "ended": why, "ended_at": now, "tokens_used": tok}
    c.write_meta(p, meta)


def over(p, now=None, held=False, freeze=True, *, refresh=True):
    """'time', 'spend' or 'tokens' once a bound is reached (frozen at the first time it is seen), else None; no contract: None.
    A Paused text, never frozen, when only assumed money reached the spend bound.
    held: the caller already holds the project lock (the Stop hook does); freeze=False leaves the receipt open. Dry plans also disable token cache refresh."""
    for _ in range(3):
        k = c.read_meta(p).get("contract")
        if not k or k.get("ended"):
            return k.get("ended") if k else None
        at = time.time() if now is None else now
        why, tok = _measure(p, k, at, refresh=refresh)
        if not why or not freeze or isinstance(why, Paused):
            return why
        if tok is None:
            tok = used(p, k)
        with contextlib.nullcontext() if held else c.lock(p.dir):
            meta = c.read_meta(p)
            if meta.get("contract") != k:
                continue  # do not overwrite a replacement contract with the old receipt
            _end(p, meta, why, at, tok)
            return why
    raise c.PolicyError("contract kept changing, retry the run")


class _LaunchBalance:
    """A pre-lock measurement. Check its revisions on entry and its bound again just before spawn."""

    def __init__(self, p, contract, reason, tokens_used, revisions):
        self.p, self.contract = p, contract
        self.reason, self.tokens_used, self.revisions = reason, tokens_used, revisions

    def changed(self):
        return any(_revision(path) != rev for path, rev in self.revisions.items())

    def bound(self):
        k = self.contract
        if not k or k.get("ended"):
            return k.get("ended") if k else None
        if self.changed():
            raise c.PolicyError("contract balances changed before launch, retry the run")
        now = time.time()
        bound = "time" if _expired(k, now) else self.reason
        if bound and not isinstance(bound, Paused):
            # A time or spend receipt only needs the existing cache, never a transcript walk.
            tok = self.tokens_used if self.tokens_used is not None else used(self.p, k)
            _end(self.p, c.read_meta(self.p), bound, now, tok)
        return bound


@contextlib.contextmanager
def launch_lock(p, timeout=5.0):
    """Sample outside the project lock, then check the deadline and spawn under it.
    The ledger and published token cache have cheap revision checks. Transcript writers don't
    share the project lock, so this is not a filesystem-wide atomic snapshot. Discard a token
    reading after contention, even when nobody published a new cache while we waited."""
    attempts = 3
    for attempt in range(attempts):
        k = c.read_meta(p).get("contract")
        revisions = {}
        why, tok = None, None
        if k and not k.get("ended"):
            try:
                why, tok = _measure(p, k, time.time(), revisions=revisions)
            except (OSError, ValueError, TypeError, OverflowError) as e:
                # T-14705: a blocked or interrupted read can recover. Resample every bound
                # before taking the lock, sharing the existing limit with contention retries.
                # Missing or corrupt data and all policy refusals remain final.
                if isinstance(e, (BlockingIOError, InterruptedError)) and attempt + 1 < attempts:
                    time.sleep(0.01 * (attempt + 1))
                    continue
                raise c.PolicyError(f"cannot verify contract balance ({type(e).__name__})") from None

        balance = _LaunchBalance(p, k, why, tok, revisions)
        with contextlib.ExitStack() as locks:
            try:
                locks.enter_context(c.lock(p.dir, timeout=timeout if tok is None else 0))
            except c.LockTimeout:
                if tok is None:
                    raise
                with c.lock(p.dir, timeout=timeout):
                    pass
                continue
            if c.read_meta(p).get("contract") != k or balance.changed():
                continue
            yield balance
            return  # never retry once control has passed to the launcher
    raise c.PolicyError("contract or balances kept changing, retry the run")


def receipt(p):
    over(p)  # notice a bound reached since anyone last looked
    meta = c.read_meta(p)
    return _receipt(p, meta["contract"]) if meta.get("contract") else meta.get("contract_receipt") or "no contract"


def clear_ended(p, meta):
    """A new session after the bound was reached starts a free run: the contract is finished, its receipt kept (meta is
    the caller's, under the project lock)."""
    k = meta.get("contract")
    if k and k.get("ended"):
        meta["contract_receipt"] = _receipt(p, k)
        del meta["contract"]


def yield_text(done, usd):
    """T-2655: ' · $0.50 a task (2.0 tasks a dollar)'; empty when either count is zero (no ratio, no division)."""
    if not done or not usd or usd <= 0:
        return ""
    return f" · ${usd / done:.2f} a task ({done / usd:.1f} tasks a dollar)"


def _receipt(p, k):
    from sampo import cost
    end = k.get("ended_at")
    since = _iso(k["started"])
    done = [e["task"] for e in c.ledger_tail(p, 20000, kinds=("task_done",)) if e.get("event") == "task_done" and e.get("task")
            and str(e.get("ts", "")) >= since and (not end or str(e["ts"]) <= _iso(end))]
    rows = _rows(p, k["started"], end)
    usd, assumed = sum(budget.charged(e) for e in rows), budget.assumed_in(rows)
    return (f"contract receipt: {len(done)} task(s) closed" + (": " + ", ".join(done) if done else "")
            + f" · spend ${usd:.2f}" + (f" of ${k['usd']:g}" if k.get("usd") is not None else "")
            + (f" (${assumed:.2f} of it assumed: cost unknown)" if assumed >= 0.005 else "")
            + yield_text(len(done), usd)
            + (f" · {cost._human(tok)} tokens" + (f" of {cost._human(k['tokens'])}" if k.get("tokens") is not None else "")
               if (tok := k['tokens_used'] if end else used(p, k)) is not None else "")
            + f" · bound that ended it: {k.get('ended') or 'none yet'}")


def line(p):
    """The fm next suffix: the contract's state, empty with none."""
    k = c.read_meta(p).get("contract")
    if not k:
        return ""
    if bound := over(p):  # an ended contract: the loop's next round and the drive are off
        return f" · contract {said(bound)}: the drive stops; fm contract receipt"
    return ""


def cmd_contract(args):
    from sampo import cli
    p = cli.resolve(args)
    if args.action == "off":
        with c.lock(p.dir):
            meta = c.read_meta(p)
            meta.pop("contract", None)
            c.write_meta(p, meta)
        return cli.out(args, {"contract": None}, f"{p.slug}: contract off.")
    if args.action == "receipt":
        return cli.out(args, {"receipt": receipt(p)}, receipt(p))
    if args.until or args.usd is not None or args.tokens:
        from sampo import cost
        if args.usd is not None and not args.usd >= 0:
            raise cli.UsageError("--usd must be a number >= 0")
        cap = cost.parse_tokens(args.tokens) if args.tokens else None
        if args.tokens and cap is None:
            raise cli.UsageError(f"--tokens takes a count like 500k or 2M, got {args.tokens!r}")
        now = time.time()
        try:  # the starting total is measured here, in the CLI, where computing it is fine
            base = sum(cost.cached_costs(p).values()) if cap is not None else None
        except Exception:
            base = 0
        k = {"started": now, "usd": args.usd, "tokens": cap, "tokens0": base,
             "until": parse_until(args.until, now) if args.until else None}
        c.update_meta(p, contract=k)
    k = c.read_meta(p).get("contract")
    if not k:
        return cli.out(args, {"contract": None}, f"{p.slug}: no contract (fm contract --until HH:MM --usd N).")
    why = over(p)
    bits = ([f"until {time.strftime('%a %H:%M', time.localtime(k['until']))}"] if k.get("until") else []) \
        + ([f"${k['usd']:g}"] if k.get("usd") is not None else []) \
        + ([f"{k['tokens']:g} tokens"] if k.get("tokens") is not None else [])
    cli.out(args, {"contract": k, "over": why}, f"{p.slug}: contract {' and '.join(bits)}"
              + (f" — ended by the {why} bound" if why else ", holding") + ".")
