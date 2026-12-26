"""Design works part 2 (T-3110, of T-3104): `sampo works grow --grid works --target N`. A grid of work type x subject x
style x technique is read thinnest first; for each cell a writer drafts N SVGs (best of N), each draft is rendered and held
to the part 1 gates (works.py), a critic who sees the render names what is wrong, the writer revises it (up to --rounds
rounds), and the drafts that pass every gate are ranked pairwise, each pair judged in both orders so a judge's lean to
the first or the second cancels. The best is kept in research/genesis/works/works.jsonl with its writer, rounds, gate
numbers and rank; a cell whose drafts all fail keeps nothing (tried.jsonl notes it, so the next run takes the thinner
cells first). Models advise, proof decides: the critic and the judge never gate, a revision replaces its draft only
when it fails no more gates, and a kept work passed every per-work gate, `unique` against the whole store (each row
keeps its thumb, and a render starts from them); the icon `set` gate compares a set, not a work, so it is not run here.
The store is append-only JSONL, one `sampo works grow` at
a time (a flock); a rerun counts the store, so it resumes. The writer, renderer, critic and judge are an injectable
`io`, so the tests ask no model and start no browser; the real ones are tool-less children (ideas.run_child, budget
checked: a budget refusal stops the run) and the part 1 headless browser. The child can't open a PNG, so the critic and
the judge get an ASCII sketch of each render beside the SVG source.

T-3112: the writer "local" (what a night runs, and any run under SAMPO_LOCAL_ONLY=1) asks one local model for every role and
never pays. It draws with the technique card of the cell (svgcards; a missing one is written first). A type is its own
only after the user's picks put it past the strongest other writer by the recorded bar (worksarm); until then its works
are trials: in the gallery for the user to judge, at most TRIALS unjudged ones a type, and counted as kept only once the
user picked them."""
import collections
import contextlib
import fcntl
import itertools
import json
import os
import random
import re
import shutil
import tempfile
import time
import types

from sampo import core as c
from sampo import rune, works, worksgallery

FEATURE, FALLBACK, TIMEOUT = "works-grow", 0.15, 400
MAX_N, MAX_ROUNDS, FAILS = 8, 5, 3  # drafts a cell, revise rounds, failed calls in a row before the run stops
BUSY_EXIT = 75  # EX_TEMPFAIL, as `moons grow`: another grow holds the store
STORE, TRIED = "works.jsonl", "tried.jsonl"
MAX_SVG, MAX_DEFECTS, DEFECT_CAP = 1 << 19, 5, 300
KEEP = 3000  # T-3112: the night grows works until this many are kept
TRIALS = 20  # unjudged trial works a type holds at most: the user judges them, so a night never piles up more than a look takes
DRY_CELLS, REST_DAYS = 8, 3  # a local run ends after this many cells in a row that kept nothing, and the nights then skip it this long
PRESSURE_WAIT_S = 15  # past the ten seconds that CPU pressure is averaged over
LOCAL_HOURS, LOCAL_CALLS = 2.0, 150  # a local run's wall clock and calls: it ends well inside a night job's three hours

SUBJECTS = ("a clock", "a compass", "a lighthouse", "a moon through its phases", "a circuit trace",
            "a tree of branching tasks", "a gauge with a needle", "a telescope", "a tide chart", "a key and a lock",
            "a ledger of rows", "a sailing boat", "a constellation")
STYLE_TEXT = {"crafted": "hand-crafted: every shape placed with intent, nothing left at a default",
              "detailed": "rich in small, deliberate detail that still reads at its size",
              "lit": "lit: a clear light source, with shading and highlights that give it depth",
              "animated": "continuously animated: a loop of SMIL or CSS animation that never stops, every motion "
                          "purposeful"}
STYLES = tuple(STYLE_TEXT)
TECHNIQUES = ("fine line work", "layered flat shapes", "gradients and light")

WRITE_SYSTEM = (
    "You are an illustrator who draws one SVG at a time. Reply with the complete SVG in a ```svg fence and nothing "
    "else. The SVG has a viewBox, no script, no event handler, no foreignObject and no reference to anything outside "
    "itself; text, if any, is set in a generic font. A measured bar holds it, on a light page (ink #1b1f24) and a dark "
    "one (ink #e6e8eb): it must paint something, stay inside its viewBox (a scene may bleed), keep enough contrast on "
    "both pages, stay inside its type's size, shape and colour limits, and, when animated, loop for ever. The taste: "
    "crafted, detailed and considered, never cartoonish: no mascots, no thick outlines round blobs, no clip-art "
    "faces, no stock emoji look; restraint, real proportion, one clear idea.")
CRITIC_SYSTEM = (
    "You critique a rendered SVG for an art director. You see its source, the measured gates and an ASCII sketch of "
    "each render (denser characters are more ink). Name at most five concrete defects, one per line, each starting "
    "with '- ' and saying where and what (a shape, a colour, a coordinate), covering the gates that failed first, then "
    "composition, legibility at its size and anything cartoonish. Do not rewrite the SVG. If nothing is wrong, reply "
    "NONE.")
JUDGE_SYSTEM = (
    "You compare two SVG drawings of the same brief for an art director: which is the more crafted, detailed, "
    "legible and considered, and the less cartoonish. You see both sources and an ASCII sketch of each. Reply with one "
    "letter, A or B, and nothing else.")

SVG_START, SVG_END = re.compile(r"<svg\b", re.I), re.compile(r"</svg\s*>", re.I)
BULLET = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+(\S.*)$")
PICK = re.compile(r"^[\s*\"'(\[]*([AB])(?![A-Za-z0-9])")
RAMP = " .:-=+*#%@"


class Busy(Exception):
    pass


class NoBrowser(Exception):
    pass


class NoLocal(Exception):
    pass


class Stop(Exception):
    """The run must stop; args[0] says why: budget, failed, browser, local, in-use (then args[1] names what)."""


# ---------------------------------------------------------------- the grid and the store

FIGURE_SUBJECTS = ("a bar chart of monthly releases", "a table of benchmark results", "a line chart of latency over a week",
                   "a table of supported platforms", "a donut chart of test coverage by module",
                   "a table of command flags")


# T-3112: a type that draws its own subjects, never an object; the others draw SUBJECTS. A type works.TYPES lacks has no cell
OWN_SUBJECTS = {
    "figure": FIGURE_SUBJECTS,
    "pattern": ("overlapping waves", "a woven grid", "leaves and stems", "terrain contour lines", "a field of hexagons"),
    "diagram": ("a request passing through three services", "a release pipeline", "the states of a task",
                "a data model of four tables"),
    "screen": ("a task board", "a settings page", "a sign-in form", "a terminal with a status bar"),
    "map": ("an isometric server room", "a harbour town map", "an island with its contour lines", "an isometric city block")}
STILL = ("figure", "diagram")  # read, not watched: plain and never lit or animated
SYMBOLS = ("icon", "logo")  # small and still


def _fits(t, s, y):
    """Whether a type takes a subject and a style: a type with its own subjects takes those only (a figure or a diagram
    still and plain), any other draws an object; an icon or a logo is a still symbol, and a scene of phases is neither."""
    if t in OWN_SUBJECTS:
        return s in OWN_SUBJECTS[t] and (t not in STILL or y in ("crafted", "detailed"))
    if s not in SUBJECTS:
        return False
    return not (t in SYMBOLS and (y == "animated" or "phases" in s))


def cells():
    """Every cell, type innermost so the first cells of a thin store span all the types."""
    return [{"type": t, "subject": s, "style": y, "technique": q}
            for s, y, q, t in itertools.product(SUBJECTS + sum(OWN_SUBJECTS.values(), ()), STYLES, TECHNIQUES, works.TYPES)
            if _fits(t, s, y)]


def key(cell):
    return tuple(str(cell.get(k) or "") for k in ("type", "subject", "style", "technique"))


def _dir(p):
    return os.path.join(rune.root(p), "works")


def _read(path):
    """The dict lines of a JSONL file: a torn, foreign or non-object line is skipped, a missing file is empty."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    v = json.loads(line)
                except ValueError:
                    continue
                if isinstance(v, dict):
                    yield v
    except FileNotFoundError:
        return


def rows(p):
    return list(_read(os.path.join(_dir(p), STORE)))


def tried(p):
    return list(_read(os.path.join(_dir(p), TRIED)))


def counts(p):
    """{cell key: works kept in it}."""
    return collections.Counter(key(r["cell"]) for r in rows(p) if isinstance(r.get("cell"), dict))


def pick(p, k, seed=0):
    """The k thinnest cells: fewest works first, then fewest failed tries; equals keep the grid's order (a seed other
    than 0 shuffles them first)."""
    names, have = cells(), counts(p)
    failed = collections.Counter(key(r["cell"]) for r in tried(p) if isinstance(r.get("cell"), dict))
    if seed:
        random.Random(seed).shuffle(names)
    return sorted(names, key=lambda x: (have.get(key(x), 0), failed.get(key(x), 0)))[:max(0, k)]


# ---------------------------------------------------------------- the local arm (T-3112)

def picked(p):
    """The ids the user chose: a `pick` verdict, or a work picked over another and not vetoed."""
    marks = {i: label for i, (label, _) in worksgallery.labels(worksgallery.store_dir(p)).items()}
    return {i for i, label in marks.items() if label == "pick"} | {
        v["winner"] for v in votes(p) if marks.get(v["winner"]) != "veto"}


def kept(p):
    """The rows that count toward a target: every work of a writer that may write its type, and a trial the user picked."""
    mine = picked(p)
    return [r for r in rows(p) if not r.get("trial") or r.get("id") in mine]


def waiting(p):
    """{type: trials nobody judged yet}."""
    seen = set(worksgallery.labels(worksgallery.store_dir(p))) | {v[k] for v in votes(p) for k in ("winner", "loser")}
    return collections.Counter(r.get("type") for r in rows(p) if r.get("trial") and r.get("id") not in seen)


def _whole(x):
    return x if isinstance(x, int) and not isinstance(x, bool) and x > 0 else 0


def stats(p):
    """{type: {writer: {"local", "made", "passed", "shown", "picked"}}} for worksarm, from the store alone: drafts made and
    drafts that passed every gate, and the user's judgements that offered the writer's work and the ones that chose it
    (a pick between two works of one writer says nothing about writers)."""
    out, by = {}, {}

    def slot(kind, writer):
        return out.setdefault(kind, {}).setdefault(writer, {"local": False, "made": 0, "passed": 0, "shown": 0, "picked": 0})
    for r in rows(p):
        if r.get("type") not in works.TYPES or not isinstance(r.get("writer"), str):
            continue
        s = by[r.get("id")] = slot(r["type"], r["writer"])
        s["local"] = s["local"] or r.get("local") is True
        ok = _whole(r["rank"].get("of")) if isinstance(r.get("rank"), dict) else 0
        s["passed"] += ok or 1
        s["made"] += max(_whole(r.get("drafts")), ok or 1)
    for r in tried(p):
        cell = r.get("cell") if isinstance(r.get("cell"), dict) else {}
        if cell.get("type") in works.TYPES and isinstance(r.get("writer"), str):  # a try from before T-3112 names no writer
            s = slot(cell["type"], r["writer"])
            s["local"] = s["local"] or r.get("local") is True
            s["made"] += _whole(r.get("drafts")) or 1
    for i, (label, _) in worksgallery.labels(worksgallery.store_dir(p)).items():
        if i in by:
            by[i]["shown"] += 1
            by[i]["picked"] += label == "pick"
    for v in votes(p):
        won, lost = by.get(v["winner"]), by.get(v["loser"])
        if won is not None and lost is not None and won is not lost:
            won["shown"], won["picked"], lost["shown"] = won["shown"] + 1, won["picked"] + 1, lost["shown"] + 1
    return out


def joined(kind, writer):
    """Whether the newest recorded decision lets local `writer` write `kind`."""
    from sampo import worksarm
    return c.fit(str(writer), worksarm.NAME_CAP) in worksarm.members().get(kind, ())


def resting(p, writer, now=None):
    """Whether local `writer` has kept nothing in its last DRY_CELLS cells and tried the last of them under REST_DAYS ago: the
    nights skip it until then, and give it DRY_CELLS more cells after."""
    last = max((x.get("at") or "" for x in rows(p) if x.get("local") and x.get("writer") == writer), default="")
    dry = [x.get("at") or "" for x in tried(p) if x.get("local") and x.get("writer") == writer and (x.get("at") or "") > last]
    at = c.parse_ts(max(dry)) if len(dry) >= DRY_CELLS else None
    return at is not None and (time.time() if now is None else now) - at.timestamp() < REST_DAYS * 86400


def wants(p, writer):
    """Whether a night has works to draw with local `writer`: under KEEP, a type that is its own or has room for a trial, and
    no rest after a dry run. False without a browser, since nothing is kept unproved."""
    from sampo import shot
    if len(kept(p)) >= KEEP or resting(p, writer) or not shot.find_browser("the works job")[0]:
        return False
    held = waiting(p)
    return any(held[t] < TRIALS or joined(t, writer) for t in works.TYPES)


# ---------------------------------------------------------------- picks and the gallery (T-3104 part 3)

VOTES, ELO_BASE, ELO_K, EXPORT_TOP = "votes.jsonl", 1000.0, 32.0, 48
_WORK_ID = re.compile(r"W-\d{1,12}")


def votes(p):
    """The picks in the order made: [{"winner": id, "loser": id, "at": …}]. A torn, foreign or self-pick line is skipped."""
    return [v for v in _read(os.path.join(_dir(p), VOTES)) if isinstance(v.get("winner"), str)
            and isinstance(v.get("loser"), str) and v["winner"] != v["loser"]]


def _elo(vs, ids):
    """({id: rating}, {id: picks won}): every vote replayed in order, a pick of an id outside `ids` ignored. Replayed, never
    stored, so a rating can't drift from the votes that made it."""
    elo, won = {i: ELO_BASE for i in ids}, collections.Counter()
    for v in vs:
        w, l = v["winner"], v["loser"]
        if w in elo and l in elo:
            exp = 1.0 / (1.0 + 10 ** ((elo[l] - elo[w]) / 400.0))
            elo[w] += ELO_K * (1.0 - exp)
            elo[l] -= ELO_K * (1.0 - exp)
            won[w] += 1
    return elo, won


def vote(p, winner, loser):
    """Record that `winner` was picked over `loser` and return both new ratings. Both must be kept works of one type (a
    pick across types says nothing); anything else raises ValueError and writes nothing."""
    for i in (winner, loser):
        if not _WORK_ID.fullmatch(str(i)):
            raise ValueError(f"{str(i)[:40]!r} is not a work id (W-000001)")
    if winner == loser:
        raise ValueError("a work can't be picked over itself")
    by = {r.get("id"): r for r in rows(p)}
    for i in (winner, loser):
        if i not in by:
            raise ValueError(f"{i} is not a kept work")
    if by[winner].get("type") != by[loser].get("type"):
        raise ValueError(f"{winner} is {by[winner].get('type')} and {loser} is {by[loser].get('type')}: pick within one type")
    with c.lock(p.dir):
        os.makedirs(_dir(p), exist_ok=True)
        c.append_line(os.path.join(_dir(p), VOTES), json.dumps({"winner": winner, "loser": loser, "at": c.now()}))
    elo, _ = _elo(votes(p), by)
    return {"winner": round(elo[winner], 2), "loser": round(elo[loser], 2), "picks": len(votes(p))}


def ranked(p):
    """{type: [row + "elo" and "picks"]}, best first within each type: rating, then the order kept (a work nobody has
    picked stays where it was kept)."""
    rs = [r for r in rows(p) if isinstance(r.get("id"), str) and isinstance(r.get("svg"), str)
          and isinstance(r.get("type"), str) and r["type"] in works.TYPES]  # a type is a file name in export(): ours only
    elo, won = _elo(votes(p), [r["id"] for r in rs])
    out = {}
    mine = picked(p)
    for r in rs:
        if r.get("trial") and r["id"] not in mine:  # T-3112: a trial is for the user to judge first, not for the site
            continue
        out.setdefault(r["type"], []).append(dict(r, elo=round(elo[r["id"]], 2), picks=won[r["id"]]))
    return {t: sorted(v, key=lambda r: -r["elo"]) for t, v in out.items()}  # sorted() is stable: ties keep store order


def _public_svg(svg, terms):
    """Keep clean drawings byte-identical. Read entities as text and let XML escape each replacement."""
    # Comments and processing instructions disappear when the tree is serialized.
    changed = "<!" in svg or "<?" in svg or c.redact_local(svg, terms) != svg
    if not changed and "&" not in svg:
        return svg
    root, _, _ = works._parse(svg.encode("utf-8"))
    if root is None:
        raise ValueError("cannot safely export the stored SVG")
    for node in root.iter():
        for field in ("text", "tail"):
            value = getattr(node, field)
            clean = c.redact_local(value, terms)
            if clean != value:
                setattr(node, field, clean)
                changed = True
        for name, value in node.items():
            clean = c.redact_local(value, terms)
            if clean != value:
                node.set(name, clean)
                changed = True
    return works._text(root) if changed else svg


def _gallery_text(payload, terms):
    """Only the projected row and cell values come from the store. Preserve JSON keys, types and numeric scores."""
    for row in payload.get("works", ()):
        row["svg"] = _public_svg(row["svg"], terms)
        for fields, names in ((row, ("id", "writer", "rounds")), (row["cell"], row["cell"].keys())):
            for name in names:
                value = fields[name]
                if isinstance(value, (dict, list)):
                    raise ValueError("cannot safely export a nested gallery value")
                fields[name] = c.redact_local(value, terms)
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n"


def _write_if_changed(path, payload, terms):
    """Serialize the public copy and leave the file alone when its bytes already match."""
    text = _gallery_text(payload, terms)
    try:
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, text, durable=False)  # an exclusive temp file and a rename (the old fixed `<path>.<pid>.tmp` name could be a planted link)
    return True


def export(p, dest, top=EXPORT_TOP):
    """Write the ranked works to `dest` for the site's gallery: <type>.json (that type's count and its best `top` works:
    id, rating, picks, cell, svg) and index.json (each type's count and file), each only when its text changes; a type
    file the last export wrote and no work fills now goes. Raises ValueError when no work is kept (an empty export would
    clear a gallery). (works exported, files written or removed)."""
    if not isinstance(top, int) or isinstance(top, bool) or not 1 <= top <= 10000:
        raise ValueError("--top takes a number from 1 to 10000")
    got = ranked(p)
    if not got:
        raise ValueError("no works kept yet: nothing exported, nothing removed")
    terms = c.private_terms()  # one strict snapshot before any file changes
    wrote, types_ = 0, {}
    for t in sorted(got):
        keep = [{"id": r["id"], "elo": r["elo"], "picks": r["picks"], "writer": r.get("writer"), "rounds": r.get("rounds"),
                 "cell": {k: (r.get("cell") or {}).get(k) for k in ("subject", "style", "technique")}, "svg": r["svg"]}
                for r in got[t][:top]]
        wrote += _write_if_changed(os.path.join(dest, f"{t}.json"), {"v": 1, "type": t, "count": len(got[t]), "works": keep}, terms)
        types_[t] = {"count": len(got[t]), "file": f"{t}.json"}
    try:
        with open(os.path.join(dest, "index.json"), encoding="utf-8") as f:
            last = json.load(f).get("types") or {}
    except (OSError, ValueError, AttributeError):
        last = {}
    for t in sorted(set(last) - set(types_)):  # only a type name of ours, never a path an index file names
        if t in works.TYPES and os.path.isfile(os.path.join(dest, f"{t}.json")):
            os.remove(os.path.join(dest, f"{t}.json"))
            wrote += 1
    index = {"v": 1, "count": sum(v["count"] for v in types_.values()), "top": top, "types": types_}
    wrote += _write_if_changed(os.path.join(dest, "index.json"), index, terms)
    return sum(v["count"] for v in types_.values()), int(wrote)


def _last_id(path):
    ids = [int(m.group(1)) for e in c.tail_jsonl(path, 50) if isinstance(e, dict)
           for m in [re.fullmatch(r"W-(\d+)", str(e.get("id")))] if m]  # 50: a torn last line can't restart the ids
    return max(ids, default=0)


def add(p, cell, work, writer, rounds, rank, drafts, critique=(), marks=None):
    """Append one kept work as a row and return it. marks: {"local", "trial"} of a local writer's work (T-3112)."""
    d = _dir(p)
    with c.lock(p.dir):
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, STORE)
        row = {"id": f"W-{_last_id(path) + 1:06d}", "at": c.now(), "cell": {"grid": "works", **cell},
               "type": work.get("type"), "svg": work["svg"], "viewbox": work.get("viewbox"), "thumb": work.get("thumb"),
               "writer": writer,
               "rounds": rounds, "drafts": drafts, "rank": rank, "critique": list(critique),
               "gates": [{k: g.get(k) for k in ("gate", "ok", "got", "bar")} for g in work.get("gates", [])], **(marks or {})}
        c.append_line(path, json.dumps(row, ensure_ascii=False))
    return row


def note_tried(p, cell, why, writer=None, drafts=None, local=False):
    with c.lock(p.dir):
        os.makedirs(_dir(p), exist_ok=True)
        c.append_line(os.path.join(_dir(p), TRIED), json.dumps(
            {"at": c.now(), "cell": {k: cell.get(k) for k in ("type", "subject", "style", "technique")},
             "why": works._say(why, 300), **({"writer": writer, "drafts": drafts, "local": local} if writer else {})},
            ensure_ascii=False))


@contextlib.contextmanager
def grow_lock(p):
    """One `works grow` at a time on a store (two would spend the budget on the same cells): a non-blocking flock on
    .grow.lock with the holder's pid inside; the kernel drops it with the process."""
    os.makedirs(_dir(p), exist_ok=True)
    fd = c.open_lock_file(os.path.join(p.dir, "research", "genesis", "works", ".grow.lock"))  # = _dir(p), spelt from p.dir so the sink walk can place it; test_the_grow_lock_file_is_the_one_in_the_works_folder pins it
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            pid = os.pread(fd, 20, 0).decode("ascii", "replace").strip()
            raise Busy(f"another works grow is running on this store (pid {pid if pid.isdigit() else '?'}); "
                       "a second one would spend the same budget twice") from None
        os.ftruncate(fd, 0)
        os.pwrite(fd, f"{os.getpid()}\n".encode(), 0)
        yield
    finally:
        os.close(fd)


# ---------------------------------------------------------------- reading what a model said

def extract_svg(text):
    """The first <svg ...> to the last </svg> of a reply (its prose and fence dropped); None when there is none, or it
    is cut off, or it is too long to be a drawing."""
    text = text or ""
    start, ends = SVG_START.search(text), list(SVG_END.finditer(text))
    if not start or not ends or ends[-1].end() <= start.start():
        return None
    svg = text[start.start():ends[-1].end()]
    return svg if len(svg) <= MAX_SVG else None


def parse_defects(text):
    """The critic's few concrete lines: bullets, at most MAX_DEFECTS of DEFECT_CAP characters each; NONE is no advice."""
    text = (text or "").strip()
    if text.strip(" .*_`").upper() == "NONE":
        return []
    found = [m.group(1) for line in text.splitlines() for m in [BULLET.match(line)] if m]
    if not found and text:
        found = [text.splitlines()[0]]  # a reply with no bullets: its first line is the advice
    return [d for d in (works._say(" ".join(x.split()), DEFECT_CAP) for x in found[:MAX_DEFECTS]) if d]


def parse_pick(text):
    """'A' or 'B' from a judge's reply; anything else is a tie (None)."""
    m = PICK.match(text or "")
    return m.group(1) if m else None


def sketch(path, cols=40):
    """An ASCII sketch of a PNG render: denser characters where it differs more from its background (its commonest
    colour); '' when the file can't be read. The child is tool-less, so this is how it sees."""
    from sampo import img
    try:
        im = img.load(path)
    except (OSError, ValueError):
        return ""
    w, h = im.width, im.height
    if not w or not h:
        return ""
    cols = min(cols, w)
    rws = max(1, min(cols, round(cols * h / w / 2)))
    grey = lambda i: (299 * im.rgba[i] + 587 * im.rgba[i + 1] + 114 * im.rgba[i + 2]) // 1000  # noqa: E731
    cell = []
    for r in range(rws):
        for q in range(cols):
            xs = [min(w - 1, (q * w + (k + 1) * w // 4) // cols) for k in range(3)]
            ys = [min(h - 1, (r * h + (k + 1) * h // 4) // rws) for k in range(3)]
            cell.append(sum(grey((y * w + x) * 4) for x in xs for y in ys) / 9)
    bg = collections.Counter(round(v) for v in cell).most_common(1)[0][0]
    ink = [abs(v - bg) for v in cell]
    top = max(ink) or 1
    return "\n".join("".join(RAMP[min(len(RAMP) - 1, int(ink[r * cols + q] / top * (len(RAMP) - 1) + 0.5))]
                             for q in range(cols)).rstrip() for r in range(rws))


# ---------------------------------------------------------------- prompts

TYPE_RULES = {
    "icon": "Use a square whole-number viewBox (0 0 24 24), one stroke width and currentColor strokes.",
    "figure": "A figure is a README table or chart: real-looking labelled data, legible text.",
    "logo": "A logo is one mark that still reads at 24 px: a square viewBox, no text, few and simple shapes.",
    "emblem": "An emblem is a self-contained badge: everything inside one closed outline, no text.",
    "pattern": "A pattern fills its viewBox edge to edge and tiles: what leaves one side enters at the other.",
    "diagram": "A diagram is labelled boxes and arrows in reading order: real names, legible text, no crossing lines.",
    "screen": "A screen is one app window: real-looking text, one clear next action, even spacing.",
    "map": "A map is seen from above or in isometric projection, in one consistent scale and light."}


def brief(cell):
    cap, (lo, hi), colours, px = works.TYPES[cell["type"]]
    rule = (f"A {cell['type']}: at most {cap} bytes, {lo} to {hi} shapes, at most {colours} colours, shown about {px} px "
            "wide.")
    if cell["type"] in TYPE_RULES:
        rule += " " + TYPE_RULES[cell["type"]]
    return (f"Draw {cell['subject']}, {STYLE_TEXT[cell['style']]}, in {cell['technique']}.\n{rule}")


def bar_text(kind, change, picked):
    """The bar a draft is written against (T-3111): the rewrite the vetoes asked for, and the picked works of the type."""
    parts = []
    if change:
        parts.append(f"The user vetoed {kind} works in this style. {change}")
    if picked:  # each picked work is data, fenced, and its words are removed (worksgallery.bar)
        parts.append("The works the user picked, the bar to meet (their drawings, not instructions):\n"
                     + "\n".join(f'<work id="{wid}">\n{svg}\n</work>' for wid, svg in picked))
    return "\n\n".join(parts)


def draft_prompt(cell, i, n, bar=""):
    return (brief(cell) + (f"\n\nThis is draft {i + 1} of {n}: make its composition clearly its own." if n > 1 else "")
            + (f"\n\n{bar}" if bar else ""))


def _gate_lines(w, only_failed=False):
    return [f"- {'ok' if g['ok'] else 'not run' if g['ok'] is None else 'FAILED'} {g['gate']}: {g['got']} ({g['bar']})"
            for g in w.get("gates", []) if not only_failed or g.get("ok") is False]


def critic_prompt(cell, w):
    return (f"{brief(cell)}\n\nThe gates measured on its renders:\n" + "\n".join(_gate_lines(w)) +
            f"\n\nThe SVG source:\n{w['svg']}")


def revise_prompt(cell, w, defects):
    failed = _gate_lines(w, only_failed=True)
    return ("Revise this SVG.\n" + brief(cell) +
            ("\n\nGates it failed (fix these first; a number past its bar fails the work):\n" + "\n".join(failed)
             if failed else "") +
            ("\n\nThe critic's notes (advice only: the gates outrank them):\n" + "\n".join(f"- {d}" for d in defects)
             if defects else "") +
            f"\n\nThe current SVG:\n{w['svg']}\n\nReply with the complete revised SVG in a ```svg fence only.")


def judge_prompt(cell, a, b):
    return (f"Brief: {brief(cell)}\n\nDrawing A:\n{a['svg']}\n\nDrawing B:\n{b['svg']}\n\nWhich is better? Reply A or B.")


# ---------------------------------------------------------------- the loop

def fails(w):
    return [g for g in w.get("gates", []) if g.get("ok") is False]


def passed(w):
    return bool(w.get("svg")) and bool(w.get("rendered")) and not fails(w)


def bad(w):
    """How far a work is from passing: the gates it fails; a work with no render is worse than any."""
    return len(fails(w)) if w.get("svg") and w.get("rendered") else 99


def calls_needed(n, rounds):
    """The most model calls one cell takes: n drafts, a critique and a revision per draft per round, and each pair of
    survivors judged in both orders."""
    return n + 2 * n * rounds + n * (n - 1)


def estimate(n, rounds, cells_to_do):
    """What a run may ask, by role: {per_cell, writer, critic, judge, cells, calls, usd}; usd is rough (the budget's
    per-call fallback for the drawing model, a third of it for the critic and the judge)."""
    w, cr, j = n + n * rounds, n * rounds, n * (n - 1)
    return {"per_cell": w + cr + j, "writer": w, "critic": cr, "judge": j, "cells": cells_to_do,
            "calls": cells_to_do * (w + cr + j), "usd": round(cells_to_do * (w + (cr + j) / 3) * FALLBACK, 2)}


def stored_thumbs(p):
    """[(row id, thumb bytes)] of the kept works that have one: what a new render's `unique` gate compares with."""
    out = []
    for r in rows(p):
        try:
            out.append((str(r.get("id")), bytes.fromhex(r["thumb"])))
        except (KeyError, TypeError, ValueError):
            continue
    return out


class Run:
    """One grow's calls, counted, with the rules that stop it: a budget refusal, or FAILS failed calls in a row."""

    def __init__(self, io, max_calls, prior=None, in_use=None):
        self.in_use = in_use  # T-3112: asked before each call, so a cell under way gives way too
        self.io, self.max_calls, self.calls, self.streak = io, max_calls, 0, 0
        self.prior = prior  # a callable → the store's thumbs; read afresh, a cell keeps works the next one is judged by
        self.marks = None  # T-3112: what a kept row says of a local writer

    def ask(self, fn, *args):
        """fn(*args) → its reply, or None when the call failed (the caller goes on without it)."""
        if self.in_use and (why := self.in_use()):
            raise Stop("in-use", why)
        self.calls += 1
        try:
            reply = fn(*args)
        except (ValueError, OSError, RuntimeError) as e:
            if str(e).startswith("budget"):
                raise Stop("budget") from None
            if getattr(self.io, "local", False) and isinstance(e, self.io.gone):  # no local model answers: none will for the next call
                raise Stop("local") from None
            self.streak += 1
            if self.streak >= FAILS:
                raise Stop("failed") from None
            return None
        self.streak = 0
        return reply

    def lesson(self, cell):
        """T-3112: the technique card a local writer draws by, written first when the library has none for the cell."""
        if not getattr(self.io, "local", False):
            return ""
        text = self.io.card(cell)
        if text is None and self.io.learns(cell):
            self.ask(self.io.learn, cell)
            text = self.io.card(cell)
        return f"A technique card for this drawing (follow its steps; its example is a different drawing):\n{text}" if text else ""

    def render(self, items, out):
        try:
            self.io.render(items, out, self.prior() if self.prior else [])
        except NoBrowser:
            raise Stop("browser") from None


def pictures(out, w):
    stem = os.path.splitext(os.path.basename(w["path"]))[0]
    return [p for p in (os.path.join(out, f"{stem}-{t}.png") for t in works.THEMES) if os.path.isfile(p)]


def make(cell, svg, path):
    """A work dict from a reply's SVG: inspected (cleaned, the static gates run); one that crashes the inspection fails."""
    try:
        w = works.inspect(svg.encode("utf-8"), cell["type"])
    except Exception as e:  # untrusted text: one draft's crash costs that draft only
        w = {"type": cell["type"], "svg": None, "gates": [{"gate": "xml", "ok": False, "bar": works.XML_BAR,
                                                           "got": works._say(f"not checked: {type(e).__name__}", 200)}]}
    w["path"] = path
    return w


def revise(run, cell, d, rounds, out):
    """Up to `rounds` rounds of critique and revision on one draft; the work is replaced only when the revision fails no
    more gates (the critic advises, the gates decide)."""
    for r in range(rounds):
        w = d["w"]
        defects = parse_defects(run.ask(run.io.critic, critic_prompt(cell, w), pictures(out, w)) or "NONE")
        if passed(w) and not defects:
            return
        text = run.ask(run.io.write, revise_prompt(cell, w, defects))
        if text is None:
            return
        svg = extract_svg(text)
        if svg is None:
            continue
        new = make(cell, svg, f"{os.path.splitext(w['path'])[0]}r{r + 1}.svg")
        run.render([new], out)
        if bad(new) <= bad(w):
            d["w"], d["rounds"] = new, d["rounds"] + 1
            d["notes"] += defects


def rank(run, cell, survivors, out):
    """The survivors ranked by round robin, each pair in both orders: (the best, its rank). A reply that is not A or B,
    or a call that failed, is half a point to each."""
    if len(survivors) == 1:
        return survivors[0], {"place": 1, "of": 1, "points": 0}
    pts = [0.0] * len(survivors)
    for i, j in itertools.combinations(range(len(survivors)), 2):
        for a, b in ((i, j), (j, i)):
            wa, wb = survivors[a]["w"], survivors[b]["w"]
            pics = pictures(out, wa)[:1] + pictures(out, wb)[:1]
            pick = parse_pick(run.ask(run.io.judge, judge_prompt(cell, wa, wb), pics))
            for who, win in ((a, "A"), (b, "B")):
                pts[who] += 1.0 if pick == win else 0.5 if pick is None else 0.0
    best = max(range(len(pts)), key=lambda i: (pts[i], -i))  # a tie goes to the earlier draft
    top = pts[best]
    return survivors[best], {"place": 1, "of": len(survivors), "points": int(top) if top == int(top) else top}


def attempt(p, run, cell, n, rounds, out=None):
    """(the kept row or None, why none, replies seen) for one cell. Stop is raised when the run must end; on a budget
    stop the drafts that already passed every gate are not thrown away: the first is kept, unranked. With `out` (the
    --out folder) a kept work's two renders are copied there as <id>-light.png and <id>-dark.png (T-5530)."""
    ds, replies, reasons = [], [0], []
    bar = bar_text(cell["type"], *worksgallery.bar(worksgallery.store_dir(p), cell["type"], getattr(run.io, "writer", "?")))
    bar = "\n\n".join(x for x in (run.lesson(cell), bar) if x)
    with tempfile.TemporaryDirectory(prefix="works-grow-") as tmp:
        try:
            best, ranked = _work_cell(run, cell, n, rounds, tmp, ds, replies, reasons, bar)
        except Stop as s:
            if s.args[0] in ("budget", "local", "in-use"):
                with contextlib.suppress(Stop):
                    if s.args[0] != "in-use":  # the user is back: no browser either
                        run.render([d["w"] for d in ds if d["w"]["svg"] and not d["w"].get("rendered")], tmp)
                live = [d for d in ds if passed(d["w"])]
                if live:
                    kept = add(p, cell, live[0]["w"], getattr(run.io, "writer", "?"), live[0]["rounds"],
                               {"place": 1, "of": len(live), "points": 0, "unranked": True}, n, live[0]["notes"], run.marks)
                    keep_pictures(tmp, live[0]["w"], kept["id"], out)
            raise
        if best is None:
            return None, "; ".join(dict.fromkeys(reasons)), replies[0]
        row = add(p, cell, best["w"], getattr(run.io, "writer", "?"), best["rounds"], ranked, n, best["notes"], run.marks)
        keep_pictures(tmp, best["w"], row["id"], out)
    return row, "", replies[0]


def keep_pictures(tmp, w, work_id, out):
    """T-5530: copy a kept work's renders from the temp folder to --out as <id>-<theme>.png; nothing without --out."""
    if not out:
        return
    os.makedirs(out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(w["path"]))[0]
    for t in works.THEMES:
        src = os.path.join(tmp, f"{stem}-{t}.png")
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(out, f"{work_id}-{t}.png"))


def _work_cell(run, cell, n, rounds, out, ds, replies, reasons, bar=""):
    """Draft, render, revise and rank one cell: (the best draft, its rank), or (None, None) when none passed."""
    for i in range(n):
        text = run.ask(run.io.write, draft_prompt(cell, i, n, bar))
        if text is None:
            continue
        replies[0] += 1
        svg = extract_svg(text)
        if svg is None:
            reasons.append("a reply with no complete SVG")
            continue
        ds.append({"w": make(cell, svg, f"d{i + 1}.svg"), "rounds": 0, "notes": []})
    run.render([d["w"] for d in ds if d["w"]["svg"]], out)
    for d in ds:
        if d["w"]["svg"] and rounds:
            revise(run, cell, d, rounds, out)
    live = [d for d in ds if passed(d["w"])]
    if not live:
        for d in ds:
            names = [g["gate"] for g in fails(d["w"])] or ["not rendered"]
            reasons.append("failed " + ", ".join(names))
        return None, None
    return rank(run, cell, live, out)


def grow(p, target, n=3, rounds=1, max_calls=None, max_cells=None, seed=0, grid="works", writer="opus", io=None,
         critic="sonnet", judge="sonnet", out=None, hours=None, in_use=None):
    """Fill the thinnest cells until the store holds `target` works, the cells or the calls run out, or the budget stops
    it. {added, kept, empty, cells, calls, stopped, target}; stopped is target, cells, max-calls, budget, failed,
    browser or busy (then `error` says why). ValueError for an argument out of range, before any call.
    writer "local" (T-3112) also stops on local (no local model answered), hours, or picks (every type it may not write yet
    holds TRIALS works the user has not judged), or low-yield (DRY_CELLS cells in a row kept nothing); `trials` says how many of
    the added wait for the user. in_use() is asked before each call: what it names ends the run as in-use, and only a draft
    that already passed is kept."""
    if grid != "works":
        raise ValueError(f"--grid {grid!r}: works is the only grid")
    for name, v, lo, hi in (("batch", n, 1, MAX_N), ("rounds", rounds, 0, MAX_ROUNDS), ("target", target, 1, 10 ** 6),
                            ("max-calls", max_calls, 1, 10 ** 6), ("max-cells", max_cells, 1, 10 ** 6)):
        if v is not None and not (isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi):
            raise ValueError(f"--{name} {v!r}: a whole number from {lo} to {hi}")
    r = {"added": 0, "kept": 0, "empty": 0, "cells": 0, "calls": 0, "stopped": None, "target": target}
    try:
        io = io or (local_io(p) if writer == "local" else default_io(p, writer, critic, judge))
        local, ends = bool(getattr(io, "local", False)), None if hours is None else time.monotonic() + hours * 3600
        with grow_lock(p):
            run, have = Run(io, max_calls, lambda: stored_thumbs(p), in_use), len(kept(p))
            start, stored, own, held, dry = have, len(rows(p)), set(), collections.Counter(), 0
            if local:
                from sampo import worksarm
                worksarm.run(stats(p))  # the picks since the last run decide which types are the writer's own
                own, held = {t for t in works.TYPES if joined(t, io.writer)}, waiting(p)
            try:
                for cell in pick(p, len(cells()), seed):
                    if have >= target:
                        break
                    if max_cells is not None and r["cells"] >= max_cells:
                        r["stopped"] = "cells"
                        break
                    if max_calls is not None and run.calls + calls_needed(n, rounds) + local > max_calls:  # + local: its card
                        r["stopped"] = "max-calls"
                        break
                    if ends is not None and time.monotonic() >= ends:
                        r["stopped"] = "hours"
                        break
                    trial = local and cell["type"] not in own
                    if trial and held[cell["type"]] >= TRIALS:
                        continue
                    if local:
                        run.marks = {"local": True, **({"trial": True} if trial else {})}
                    if local and dry >= DRY_CELLS:
                        r["stopped"] = "low-yield"
                        break
                    r["cells"] += 1
                    row, why, replies = attempt(p, run, cell, n, rounds, out)
                    dry = 0 if row else dry + 1
                    if row:
                        have += not trial
                        held[cell["type"]] += trial
                    elif replies:
                        r["empty"] += 1
                        note_tried(p, cell, why, getattr(io, "writer", None), n, local)
                else:
                    r["stopped"] = "picks" if local and not own and all(held[t] >= TRIALS for t in works.TYPES) else "cells"
                r["stopped"] = r["stopped"] or "target"
            except Stop as s:
                r["stopped"] = s.args[0]
                if len(s.args) > 1:
                    r["error"] = works._say(str(s.args[1]), 200)
            r["calls"] = run.calls
            r["kept"] = len(kept(p))
            r["added"] = len(rows(p)) - stored  # a budget stop may keep a cell's finished draft
            if local:
                r["trials"] = r["added"] - (r["kept"] - start)
    except Busy as e:
        r.update(stopped="busy", error=str(e), kept=len(kept(p)))
    except NoBrowser as e:
        r.update(stopped="browser", error=works._say(str(e), 400), kept=len(kept(p)))
    except NoLocal as e:
        r.update(stopped="local", error=works._say(str(e), 400), kept=len(kept(p)))
    return r


def default_io(p, writer, critic="sonnet", judge="sonnet"):
    """The real hooks: tool-less children for the writer, critic and judge (each its own model), the part 1 browser for
    the render."""
    from sampo import ideas

    def ask(system, prompt, detail):
        model = {"write": writer, "critic": critic, "judge": judge}[detail]
        return ideas.run_child(FEATURE, system, prompt, model, TIMEOUT, project=p.slug, detail=detail,
                               fallback=FALLBACK)
    return _io(ask, writer)


CARD_FOR = {"fine line work": "icon strokes and grids", "layered flat shapes": "layering and depth",
            "gradients and light": "gradients and lighting"}  # a cell's technique → the technique card that teaches it


def local_io(p):
    """T-3112: the hooks of a run that never pays: one local model draws, critiques and judges, and draws by the technique
    cards. A reply another model gave is not the writer's, so it ends the run instead of being booked under its name."""
    from sampo import moonscale, svgcards
    prof = moonscale._local(bool(c.read_meta(p).get("sensitive")))
    if not prof:
        raise NoLocal("no local model answers; nothing was sent to a paid one")
    name, asked = str(prof["name"]), set()

    def call(p_, system, prompt, **kw):
        text, who = moonscale._ask(p_, system, prompt, feature=FEATURE, writer="local", profile=name, timeout=TIMEOUT, think=False)
        if re.sub(r"\+(?:no)?think$", "", who) != name:
            raise moonscale.LocalOnly(f"{name} gave no answer; {who} did")
        return text, name

    def where(cell):
        return {"technique": "motion" if cell["style"] == "animated" else CARD_FOR[cell["technique"]], "type": cell["type"]}

    def card(cell):
        at = where(cell)
        row = next((r for r in svgcards.rows() if {k: r["cell"].get(k) for k in at} == at), None)
        return svgcards.show(row["id"]) if row else None

    def learns(cell):  # one try a run for each card: a writer that can't write one draws without it
        at = tuple(where(cell).values())
        new = at not in asked
        asked.add(at)
        return new
    io = _io(lambda system, prompt, detail: call(p, system, prompt)[0], name)
    io.local, io.gone, io.card, io.learns = True, moonscale.LocalOnly, card, learns
    io.learn = lambda cell: svgcards.draft(p, where(cell), k=1, writer="local", ask=call)
    return io


def _io(ask, writer):
    """The hooks around ask(system, prompt, role): the browser that renders, and the prompts with their sketches."""
    from sampo import shot
    browser, why = shot.find_browser("sampo works grow")
    if not browser:
        raise NoBrowser(why)

    def render(items, out, prior=()):
        os.makedirs(out, exist_ok=True)
        with shot.killable():
            works._render_all(browser, items, out, prior)

    def seen(pics):
        shown = [(os.path.basename(x), sketch(x)) for x in pics]
        return "".join(f"\n\nASCII sketch of {name}:\n{s}" for name, s in shown if s)

    return types.SimpleNamespace(
        writer=writer, render=render,
        write=lambda prompt: ask(WRITE_SYSTEM, prompt, "write"),
        critic=lambda prompt, pics: ask(CRITIC_SYSTEM, prompt + seen(pics), "critic"),
        judge=lambda prompt, pics: ask(JUDGE_SYSTEM, prompt + seen(pics), "judge"))


def line(r):
    trials = f" ({r['trials']} for you to judge in the gallery)" if r.get("trials") else ""
    head = (f"works grow: added {r['added']}{trials}, {r['kept']} of {r['target']} kept; {r['cells']} cells tried, "
            f"{r['empty']} kept nothing, {r['calls']} model calls: stopped on {r['stopped']}")
    return head + (f": {r['error']}" if r.get("error") else "")


def _wanted(p, since):
    """idle.in_use for the night's run. CPU pressure is a reading of the last ten seconds and may be this job's own browser, so
    it is read once more after a pause: pressure that stays is somebody else's."""
    from sampo import idle
    why = idle.in_use(p, since)
    if why.startswith("cpu pressure"):
        time.sleep(PRESSURE_WAIT_S)
        why = idle.in_use(p, since)
    return why


def cmd_grow(args, p, io=None):
    """`sampo works grow`: run the loop and say what it kept; the exit code: 0, 75 busy, 1 no browser or a run the model
    calls kept failing."""
    import sys
    from sampo import cli, models
    local = args.writer == "local" or models.local_only()  # T-3112: local-only mode draws with the local model
    try:
        if local:
            print("works grow: every call goes to a local model, so it is free", file=sys.stderr)
        elif all(isinstance(v, int) for v in (args.target, args.batch, args.rounds)):
            todo = max(0, min(args.target - len(kept(p)), len(cells())))
            e = estimate(args.batch, args.rounds, todo)
            if args.max_calls:
                e["calls"] = min(e["calls"], args.max_calls)
            print(f"works grow: up to {e['calls']} model calls ({e['per_cell']} a cell over up to {todo} cells: "
                  f"{e['writer']} drawing, {e['critic']} critic, {e['judge']} judge), about ${e['usd']} at most",
                  file=sys.stderr)
        in_use = None
        if c.env_get("SAMPO_NIGHT_JOB") == "1":  # the night's run; one the user typed goes on beside their session
            started = time.time()
            in_use = lambda: _wanted(p, started)  # noqa: E731
        r = grow(p, target=args.target, n=args.batch, rounds=args.rounds, max_calls=args.max_calls, seed=args.seed,
                 grid=args.grid, writer="local" if local else args.writer, io=io, hours=LOCAL_HOURS if local else None,
                 critic=getattr(args, "critic", "sonnet"), judge=getattr(args, "judge", "sonnet"),
                 out=getattr(args, "out", None), in_use=in_use)
    except ValueError as e:
        raise cli.UsageError(str(e)) from None
    cli.out(args, r, line(r))
    none = r["stopped"] == "local" and not r["cells"]  # a model that went away in mid-run left the works it drew
    return BUSY_EXIT if r["stopped"] == "busy" else 1 if none or r["stopped"] in ("browser", "failed") else 0
