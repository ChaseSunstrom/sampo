"""T-5184 (child k8 of T-4338, Moons at scale): a Kalevala generation draws kept moons as its candidate work. draw(p, gen, n)
picks up to n kept moons that moonground grades new or partial (a built moon, or one with no grounding row, is never
drawn) and that no earlier draw or promote took (moonscale._drawn). Family leads come before variants; within each group
the best tier then the wildest first; the user and sampo grids are taken in turn, and when one runs out the other goes on.
A pick is logged as one moons_drawn event {gen, draws: [{id, block: gen-N}]} under draw_lock, a flock on moons/.draw.lock
that takes no store_lock: a running fill never makes a draw wait, and a draw never makes a fill busy. A dry run records
nothing."""
import contextlib
import fcntl
import itertools
import os
import stat

from sampo import core as c
from sampo import moonground, moonscale

DRAW_LOCK = ".draw.lock"
PROMOTE_LOCK = ".promote.lock"
GRADES = ("new", "partial")


@contextlib.contextmanager
def draw_lock(p):
    """Hold moons/.draw.lock (a flock) for the with-block. Blocking: a draw is one read and one appended line. Not
    re-entrant: nothing inside the block may take it again."""
    folder = os.path.join(p.dir, moonscale.MOONS_DIR)
    os.makedirs(folder, exist_ok=True)
    fd = c.open_lock_file(os.path.join(folder, DRAW_LOCK))
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)  # the kernel drops the flock with the descriptor


@contextlib.contextmanager
def promotion(p):
    """One catalogue writer. Publish its selected IDs under draw_lock, then let other draws proceed during inference."""
    folder = os.path.join(p.dir, moonscale.MOONS_DIR)
    os.makedirs(folder, exist_ok=True)
    fd = os.open(os.path.join(folder, PROMOTE_LOCK), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+", encoding="utf-8") as claims:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise moonscale.Busy("another promotion is in progress") from None
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise OSError("promotion requires a regular lock file with a single link")
        claims.truncate(0)
        yield claims  # close releases every reservation, including on failure


def _reserved(p):
    """Only a live promoter owns these IDs. Ignore stale reservations after a crash or completed write."""
    try:
        claims = open(os.path.join(moonscale._dir(p), PROMOTE_LOCK), encoding="utf-8")
    except FileNotFoundError:
        return set()
    with claims:
        try:
            fcntl.flock(claims, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return set(claims.read().splitlines())
        return set()


def _grid(x):
    cell = x.get("cell")
    return "sampo" if isinstance(cell, dict) and cell.get("grid") == "sampo" else "user"


def _alternate(xs):
    """xs keeps its order within each grid; the user and sampo moons are taken in turn, and once one grid is out the
    other's remaining moons follow in order."""
    user = [x for x in xs if _grid(x) == "user"]
    sampo = [x for x in xs if _grid(x) == "sampo"]
    return [x for pair in itertools.zip_longest(user, sampo) for x in pair if x is not None]


def _pool(p):
    """The draw order: [(moon row, tier, wild, family id or '')] for every kept moon graded new or partial and not drawn
    yet; family leads first (a moon in no family leads its own), then the variants; each group in _alternate's order
    within it, best tier first, then wildest, then the earliest."""
    rs, f = moonscale.rows(p), moonscale.fate(p)
    # Read reservations first. A promoter can release them only after it logs its final draws.
    reserved = _reserved(p)
    grades, drawn = moonground.state(p), moonscale._drawn(p)
    family, variants = {}, set()
    for fam in moonscale._families(p) or []:
        for v in fam["variants"]:
            family[v] = fam["id"]
            variants.add(v)
        family.setdefault(fam["lead"], fam["id"])
    pool = [x for x in moonscale._kept(p, rs, f) if x.get("id") not in drawn and x.get("id") not in reserved
            and (grades.get(x.get("id")) or {}).get("state") in GRADES]

    def order(x):
        e = f.get(x["id"]) or {}
        return (-moonscale._rank(e.get("tier")), -moonscale._wild(e.get("wild")), moonscale._num(x["id"]))
    leads = sorted((x for x in pool if x["id"] not in variants), key=order)
    rest = sorted((x for x in pool if x["id"] in variants), key=order)
    out = []
    for x in _alternate(leads) + _alternate(rest):
        e = f.get(x["id"]) or {}
        out.append({"id": x["id"], "title": c.fit(moonscale._norm(x.get("title")), 160), "grid": _grid(x),
                    "state": grades[x["id"]]["state"], "tier": e.get("tier"), "wild": e.get("wild"),
                    "family": family.get(x["id"], "")})
    return out


def draw(p, gen, n, dry_run=False):
    """Up to n moons for generation gen, as {gen, dry_run, draws: [{id, title, grid, state, tier, wild, family, block}]}.
    The picks are logged unless dry_run, and only when there is at least one: one moons_drawn event per LEDGER_LIST_CAP
    picks, since the ledger cuts a list past that, and a cut pick would be drawn again. A dry run takes no lock and
    creates no file."""
    if type(n) is not int or n < 0:
        raise ValueError("--max can't be negative")
    if type(gen) is not int or gen < 0:
        raise ValueError("gen must be a whole number, 0 or more")
    block = f"gen-{gen}"
    if dry_run:
        picks = _pool(p)[:n]
    else:
        with draw_lock(p):
            picks = _pool(p)[:n]
            step = c.LEDGER_LIST_CAP
            for k in range(0, len(picks), step):
                c.log_event(p, "moons_drawn", data={"gen": gen, "draws": [
                    {"id": x["id"], "block": block} for x in picks[k:k + step]]})
    return {"gen": gen, "dry_run": bool(dry_run), "draws": [dict(x, block=block) for x in picks]}
