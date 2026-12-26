"""T-6403: Claude accounts as a pool. Each account has its own config folder (CLAUDE_CONFIG_DIR) and its own usage
windows; a headless child, a lane launch or a `sampo run` gets the account with the most headroom, and a usage limit
moves the work to the next account until the limited one's window resets. Usage weeks reset Saturday 09:00 local.

The registry is `accounts.json` in the state folder: {"accounts": [{"name", "config_dir"}]}. No registry (or one account)
means no pool: nothing changes for a single-account user. The usage ledger is `accounts-usage.json`: per account, the
newest statusline reading per window ({"used": %, "resets": epoch seconds}) and `limited_until` after a usage limit.
Logging each account in is the one hand step (`CLAUDE_CONFIG_DIR=<dir> claude login`); everything else is Sampo's."""
import contextlib
import datetime
import fcntl
import json
import os
import re
import time

from sampo import core as c

WINDOWS = ("seven_day",)  # T-3848: Claude Code's 5-hour window is not a pool rule; a limit with no reading waits FIVE_HOURS (a retry, not a rule)
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,31}")
REGISTRY = "accounts.json"
LEDGER = "accounts-usage.json"
FIVE_HOURS = 5 * 3600  # a limit with no statusline reading locks the account this long
# T-6823 review: a bare "out of usage" matched any child output ("worker out of usage budget"), so it counts only as the
# start of the line; the limit message's own wordings stay free
USAGE_LIMIT = re.compile(r"You've hit your|You've reached your|You're out of usage|^\W*out of usage\b|usage limit reached", re.I)


def next_reset(now=None):
    """Epoch seconds of the next Saturday 09:00 local time after `now` (the weekly reset of a Claude usage week)."""
    now = now or time.time()
    t = datetime.datetime.fromtimestamp(now)  # naive local time
    r = t.replace(hour=9, minute=0, second=0, microsecond=0) + datetime.timedelta(days=(5 - t.weekday()) % 7)
    if r <= t:
        r += datetime.timedelta(days=7)
    return r.timestamp()


NEUTRAL = 50.0  # headroom of an account with no reading yet: a guess, so a busy one (under 50 free) loses and a fresh one is tried


def _load(name, strict=False):
    """The JSON object in the state folder, or {} when it is missing. A file that will not read is {} too, unless strict:
    then ValueError, so a writer never replaces an unreadable usage ledger or registry."""
    try:
        with open(os.path.join(c.state_dir(), name), encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError) as e:
        if strict:
            raise ValueError(f"{name} in the state folder is unreadable ({e}): repair it before updating") from e
        return {}
    return data


def _until(row):
    """A row's limited_until as a number (a bad value in the file is no lockout, never a crash)."""
    v = row.get("limited_until") if isinstance(row, dict) else None
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


def _row(led, name):
    """The ledger row of an account, made a dict when the file holds something else there."""
    if not isinstance(led.get(name), dict):
        led[name] = {}
    return led[name]


def _save(name, data):
    os.makedirs(c.state_dir(), exist_ok=True)
    c.write_atomic(os.path.join(c.state_dir(), name), json.dumps(data, indent=1, sort_keys=True) + "\n", mode=0o600)


def accounts():
    """[{name, config_dir}] in registry order; [] when no pool is set up (one account or none means no pool)."""
    rows = []
    listed = _load(REGISTRY).get("accounts")
    for a in listed if isinstance(listed, list) else []:
        if isinstance(a, dict) and NAME.fullmatch(str(a.get("name") or "")) and a.get("config_dir"):
            if not any(r["name"] == a["name"] for r in rows):
                rows.append({"name": a["name"], "config_dir": os.path.expanduser(str(a["config_dir"]))})
    return rows if len(rows) > 1 else []


def add(name, config_dir):
    """Register an account (its own config folder, logged in by hand once). Raises ValueError on a bad name or folder."""
    if not NAME.fullmatch(str(name or "")):
        raise ValueError(f"account name {name!r}: letters, digits, dots, dashes or underscores, at most 32")
    raw = os.path.expanduser(str(config_dir or ""))
    d = os.path.abspath(raw)
    if not os.path.isabs(raw) or d == os.path.abspath(os.path.expanduser("~")):
        raise ValueError(f"account folder {ascii(config_dir)}: give its own config folder, not the home folder")
    if os.path.islink(d):  # T-6823 review: a symlinked folder points the login and the shared links anywhere else
        raise ValueError(f"account folder {ascii(config_dir)}: a symlink, give the real folder")
    if _in_a_repo(d):  # a builder's lane is a worktree of a repo: its folder is no account (its files are the builder's)
        raise ValueError(f"account folder {ascii(config_dir)}: inside a git repo or worktree, so not an account folder")
    try:
        os.makedirs(d, mode=0o700, exist_ok=True)  # made before the link: _seed links into it, and login writes into it
    except OSError as e:
        raise ValueError(f"account folder {ascii(config_dir)}: cannot be made ({e.strerror})") from e
    with _locked():  # two registrations at once must not lose one
        reg = _load(REGISTRY, strict=True)  # strict: a registry that will not read is never rewritten with one account
        listed = reg.get("accounts")
        if isinstance(listed, list) and any(isinstance(a, dict) and a.get("config_dir") == d and a.get("name") != name
                                            for a in listed):  # one folder, one account: fail_over marks one name only
            raise ValueError(f"account folder {ascii(config_dir)}: already the folder of another account")
        rows = [a for a in listed if isinstance(a, dict) and a.get("name") != name] if isinstance(listed, list) else []
        rows.append({"name": name, "config_dir": d})
        _save(REGISTRY, {"accounts": rows})
    _seed(d)
    return d


def _in_a_repo(d):
    """True when d or a folder above it, up to HOME, holds a .git entry (a repo or one of its worktrees). The walk stops
    at HOME: a .git above the user's home folder is not this account's repo (T-14208: it used to walk to /)."""
    home = os.path.realpath(os.path.expanduser("~"))
    while True:
        if os.path.lexists(os.path.join(d, ".git")):
            return True
        parent = os.path.dirname(d)
        if parent == d or os.path.realpath(d) == home:
            return False
        d = parent


# The folders an account shares with the user's own Claude config: only the login (.credentials.json) is per account.
SHARED = ("settings.json", "CLAUDE.md", "plugins")


def _seed(d):
    """Link the shared settings, CLAUDE.md and plugins of the user's own config folder into the account's folder, so its
    headless children read the same hooks and plugins; a name already there is kept. Nothing to link when the account is
    the user's own folder."""
    src = os.path.realpath(os.path.expanduser("~/.claude"))
    if os.path.realpath(d) == src:
        return
    for name in SHARED:
        link, target = os.path.join(d, name), os.path.join(src, name)
        if not os.path.lexists(link) and os.path.exists(target):
            try:
                os.symlink(target, link)
            except OSError:
                pass  # a folder that refuses a link is still registered: its children read its own settings


def _ledger(*, updating=False):
    """Readers see no readings on error. A writer under _locked may initialize a missing file only."""
    try:
        return _load(LEDGER, strict=updating)
    except ValueError:
        return None  # preserve an unreadable file until repaired (T-9322)


@contextlib.contextmanager
def _locked(wait=5.0):
    """One writer at a time for the registry and the ledger: every session's statusline and the serve loop read and write
    it. Bounded (T-9288 review): a holder that never lets go raises TimeoutError after `wait` seconds, so a statusline
    never hangs on it."""
    os.makedirs(c.state_dir(), exist_ok=True)
    with open(os.path.join(c.state_dir(), "accounts.lock"), "a", opener=c.lock_opener) as f:
        deadline = time.monotonic() + wait
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise TimeoutError("accounts.lock is held by another writer: no change written")
                time.sleep(0.05)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def record(name, rate_limits, now=None):
    """Keep an account's newest statusline reading: rate_limits is {window: {"used_percentage", "resets_at"}} (seconds
    or milliseconds). A window whose reset has passed is not kept (it emptied). Written only when the reading changed."""
    now = now or time.time()
    try:
        with _locked():
            led = _ledger(updating=True)
            if led is None:
                return
            row = _row(led, name)
            before = json.dumps(row, sort_keys=True)
            for w in WINDOWS:
                r = (rate_limits or {}).get(w)
                if not isinstance(r, dict):
                    continue
                used, resets = r.get("used_percentage"), c.epoch_seconds(r.get("resets_at"))
                if isinstance(used, (int, float)) and resets and resets > now:
                    row[w] = {"used": float(used), "resets": float(resets)}
            if json.dumps(row, sort_keys=True) != before:
                _save(LEDGER, led)
    except TimeoutError:
        pass  # the next statusline refresh reads the same window again


def here_name(rows=None):
    """T-14080: the name of the account this session runs on (matched by its config folder, realpath as fail_over_dir
    matches it), or None: no pool, or a folder no pool account has."""
    rows = accounts() if rows is None else rows
    here = os.path.realpath(os.path.expanduser(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude"))
    for r in rows:
        if os.path.realpath(r["config_dir"]) == here:
            return r["name"]
    return None


def record_here(rate_limits, now=None):
    """The statusline's reading goes to the account this session runs on (matched by its config folder, realpath as
    fail_over_dir matches it); a no-op with no pool, so a single-account user's statusline does no extra work."""
    rows = accounts()
    if not rows or not rate_limits:
        return
    name = here_name(rows)
    if name:
        record(name, rate_limits, now)


def _standing(row, w, now):
    r = row.get(w) if isinstance(row, dict) else None
    if (isinstance(r, dict) and isinstance(r.get("resets"), (int, float)) and r["resets"] > now
            and isinstance(r.get("used", 0), (int, float))):  # a hand-edited non-number is no reading
        return r
    return None


def headroom(name, now=None):
    """Percent of the most-used window still free, counting a window whose reset has passed as empty; 0 while the
    account is limited (a usage limit's `limited_until` is in the future); NEUTRAL when no window has a reading yet, so an
    account the statusline never saw is neither the first choice nor the last (headless children never record a reading)."""
    now = now or time.time()
    row = _ledger().get(name) or {}
    if _until(row) > now:
        return 0.0
    if not isinstance(row, dict) or not any(isinstance(row.get(w), dict) for w in WINDOWS):
        return NEUTRAL  # never a reading (a passed reset is a reading: that window is empty now)
    used = max([(_standing(row, w, now) or {}).get("used", 0) for w in WINDOWS])
    return round(max(0.0, 100.0 - used), 1)


def _usable():
    """The registered accounts a child may start on: the folder exists (logged in) and child_env would accept it."""
    from sampo import ideas  # T-5706: a folder child_env refuses (not ours, or writable by others) is no choice either
    return [r for r in accounts() if os.path.isfile(os.path.join(r["config_dir"], ".credentials.json"))  # T-6823 review: a folder with no login yet is not a choice
            and not ideas.config_dir_problem({"CLAUDE_CONFIG_DIR": r["config_dir"]})]


def all_limited(now=None):
    """T-6403: True when every usable account is inside a usage limit: no account can take a start now. serve's pool run
    (_run_pool) stops taking new lanes only then; one limited account leaves the others running. No usable account is no
    pool to stop: False."""
    now = now or time.time()
    rows = _usable()
    led = _ledger()
    return bool(rows) and all(_until(led.get(r["name"])) > now for r in rows)


def pick(now=None):
    """The account to start the next child on: the most headroom, registry order on a tie. When every account is
    limited, the one whose limit ends soonest (its caller waits or fails over again). None without a pool."""
    now = now or time.time()
    rows = _usable()
    if not rows:
        return None
    led = _ledger()
    free = [r for r in rows if _until(led.get(r["name"])) <= now]
    if not free:
        return min(rows, key=lambda r: _until(led.get(r["name"])))
    return max(free, key=lambda r: (headroom(r["name"], now), -rows.index(r)))


def _lockout_end(row, now):
    """When an account that hit its limit can be used again: the soonest reset of a window that is full; else of any
    window that stands (the limit ended before the statusline showed 100); else five hours from now (T-6823 review: with
    no reading the limit is taken as the short window, so a wrong guess costs one retry, not a week off the pool)."""
    standing = [(r.get("used", 0), r["resets"]) for w in WINDOWS for r in [_standing(row, w, now)] if r]
    full = [t for used, t in standing if used >= 100]
    if full:
        return min(full)
    return min(t for _, t in standing) if standing else now + FIVE_HOURS  # ponytail: no reading, so five hours; add a probe when it matters


def fail_over(name, now=None, until=None):
    """A usage limit on `name`: it is out until `until` (default: _lockout_end). Returns the account to move the work to
    (None without a pool)."""
    now = now or time.time()
    with _locked():
        led = _ledger(updating=True)
        if led is None:
            return None  # no new choice without first recording the limit
        row = _row(led, name)
        row["limited_until"] = float(until if until is not None else _lockout_end(row, now))
        _save(LEDGER, led)
    rest = [r for r in accounts() if r["name"] != name]
    return pick(now) if rest else None


def fail_over_dir(config_dir, now=None, until=None):
    """A headless child on this config folder hit a usage limit: its account is out, and the next start picks another.
    `until` (T-12984) sets the lockout's end for an error with no reset time (a credit balance). Returns the account to
    move the work to, or None when the folder is no registered account or there is no pool."""
    here = os.path.realpath(os.path.expanduser(str(config_dir or "")))
    for r in accounts():
        if os.path.realpath(r["config_dir"]) == here:
            return fail_over(r["name"], now, until)
    return None


def usage_limited(out, err, code):
    """True when a child that exited non-zero ended on the usage-limit message. Trusted: the last line of its error (a
    short line only, so a long log that mentions the limit is no limit) and the CLI's own result row, the JSON line a
    headless `claude -p --output-format json` child ends on, when it says is_error true (its "result" text is read the
    same way). Plain model text on stdout is never a limit (T-14059): a reply that quotes the message leaves the account
    available. A result row that says is_error false is no limit."""
    if not code:
        return False
    for text, trusted in ((err, True), (out, False)):
        lines = (text or "").strip().splitlines()
        last = lines[-1] if lines else ""
        row = None
        if last.startswith("{"):
            try:
                row = json.loads(last)
            except ValueError:
                row = None
        if isinstance(row, dict):
            if row.get("is_error") is False:
                continue
            if not trusted and row.get("is_error") is not True:
                continue
            inner = str(row.get("result") or "").strip().splitlines()
            last = inner[-1] if inner else ""
        elif not trusted:
            continue
        if last and len(last) <= 300 and USAGE_LIMIT.search(last):
            return True
    return False


def reset_passed(config_dir, now=None):
    """T-14059: True when the usage limit recorded on this config folder has reset (its lockout's end has passed). False
    when no registered account has a recorded limit, so a limit with no reset time still holds."""
    now = now or time.time()
    here = os.path.realpath(os.path.expanduser(str(config_dir or "")))
    for r in accounts():
        if os.path.realpath(r["config_dir"]) == here:
            return 0 < _until((_ledger() or {}).get(r["name"])) <= now
    return False


def pick_seeded(now=None):
    """pick(), with the shared links made in the picked account's folder: an account registered before ~/.claude had
    these files gets its links on its next child, too. Every launch path takes its account here (env_for, serve's lane
    start), so none starts a child on an unseeded folder."""
    row = pick(now)
    if row:
        d = row["config_dir"]
        state = _seed_state(d)
        if _SEEDED.get(d) != state:  # T-13942: linked again only when a shared source or a link changed since
            _seed(d)
            _SEEDED[d] = _seed_state(d)
    return row


_SEEDED = {}  # config folder -> its _seed_state at the last seed in this process


def _seed_state(d):
    """What _seed looks at: each shared name's source present in ~/.claude and its link present in the folder."""
    src = os.path.realpath(os.path.expanduser("~/.claude"))
    return tuple((name, os.path.exists(os.path.join(src, name)), os.path.lexists(os.path.join(d, name))) for name in SHARED)


def env_for(now=None):
    """The environment change for the next child: {"CLAUDE_CONFIG_DIR": dir} of the picked account; {} with no pool."""
    row = pick_seeded(now)
    return {"CLAUDE_CONFIG_DIR": row["config_dir"]} if row else {}


def describe(rows):
    """One line for `sampo next` and `sampo accounts`: each account's week percentage (- when unknown), the one picked,
    the ones out until a limit ends, and its own weekly reset (each account's usage week is its own)."""
    def pct(v):
        return "-" if v is None else f"{v:g}%"
    parts = []
    for r in rows:
        mark = " (next)" if r["picked"] else ""
        try:
            stamp = datetime.datetime.fromtimestamp(r["resets"]).strftime("%a %H:%M")
        except (OverflowError, OSError, ValueError, TypeError):  # a hand-edited ledger can hold any number: no stamp, no crash
            stamp = "-"
        out = f"{r['name']}{mark} wk {pct(r['seven_day'])} resets {stamp}"
        parts.append(out + (f" limited {r['limited_for'] // 60} min" if r["limited_for"] else ""))
    return "accounts: " + "; ".join(parts)


def status(now=None):
    """Rows for `sampo next` and `sampo accounts`: name, seven_day %, next reset, limited (seconds left or 0), picked."""
    now = now or time.time()
    led, chosen = _ledger(), (pick(now) or {}).get("name")
    out = []
    for r in accounts():
        row = led.get(r["name"]) or {}
        pct = {w: (_standing(row, w, now) or {}).get("used") for w in WINDOWS}
        left = max(0, round(_until(row) - now))
        seven = _standing(row, "seven_day", now)  # this account's own week, from its statusline; else the next Saturday 09:00
        out.append({"name": r["name"], "seven_day": pct["seven_day"],
                    "resets": seven["resets"] if seven else next_reset(now), "limited_for": left,
                    "picked": r["name"] == chosen})
    return out
