"""Design works part 3 (T-3111): the gallery side of the works store, and the user's picks and vetoes that set the bar.

The writer loop (T-3110) leaves kept works in <state>/works/works.jsonl, one row each: id, type, svg, rank, writer (and
`kept: false` for one it dropped). This module only reads that file. What it writes is the user's verdict on a work:
picks.jsonl rows of id, label (pick, veto or clear) and ts (when the server took it), appended whole, so the log is the
record and the rank is computed from it. A clear takes the work back to no label (its rank is its own again).

A work's latest label decides: a pick moves its rank up by MOVE, a veto down by MOVE, no label leaves it. A style is a
writer's prompt for one type; VETOES works of one style under a veto flag it for a prompt rewrite: one row in
rewrites.jsonl for the writer (what to change, the vetoed works, the picked works of that type as the bar to aim at).
Models advise, they never gate: a flag is a row in rewrites.jsonl, and nothing here blocks on it. The writer loop (T-3110)
reads it through `bar`: the latest rewrite for its type and writer, and the picked works of the type, before each draft.

Every svg is untrusted: it is read through works.inspect (no entities, no scripts, nothing outside itself) and shown only
as an <img>. `themed` gives one work's clean source for a theme, its ink set as the `color` a currentColor follows, so a
work draws in light and dark with no browser. `gallery` is what the live page lists, `export_rows` what the site's
Works page (site/build.py export_works) writes."""
import json
import math
import os
import re
import time
import xml.etree.ElementTree as ET

from sampo import core as c
from sampo import works as w

LABELS = ("pick", "veto")
CLEAR = "clear"  # a verdict taken back: the work has no label again (its row is kept, the log is the record)
VERDICTS = LABELS + (CLEAR,)  # what the page and the verb accept
MOVE = 100.0  # the rank a pick adds and a veto takes away (T-3110's pairwise rank is the base it moves)
VETOES = 3  # a style with this many vetoed works is flagged for a prompt rewrite
EXEMPLARS = 3  # the picked works a rewrite row names as the bar
BAR_SVG = 20000  # a picked work's source longer than this is not shown to the writer: the bar is a sketch, not a file
MAX_ROWS = 100000  # rows read from any one log; the rest are ignored
MAX_LINE = 1 << 20  # a longer line is skipped, never parsed
MAX_LISTED = 5000  # works one page of the live list carries (the page asks for the next)
WORKS, PICKS, REWRITES, LOCK = "works.jsonl", "picks.jsonl", "rewrites.jsonl", ".lock"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")  # it names files and rides a command line: never a path, never a flag
THEME_FILE = re.compile(rf"({ID.pattern})\.(light|dark)\.svg")
_CACHE = {}


def store_dir(p=None):
    """The works store the reader and the writer share: the project's `works grow` store (worksgrow._dir, what the writer
    fills), so a grow shows on the live and site pages without a setting. The env names win over it (a test sets one);
    with no project, the machine's state dir."""
    # T-2766: SAMPO_X moves to FOREMAN_X when sampo.core loads, so the code reads FOREMAN_WORKS; SAMPO_WORKS is the name a
    # caller sets after that (a test), and it wins
    env = os.environ.get("SAMPO_WORKS") or os.environ.get("FOREMAN_WORKS")
    if env:  # a relative folder is the project's (as the export resolves it), not the process's cwd
        return env if p is None or os.path.isabs(env) else os.path.join(p.root, env)
    if p is not None:
        from sampo import worksgrow
        return worksgrow._dir(p)
    return os.path.join(c.state_dir(), "works")


def valid_id(value):  # the works verb routes on the label words, so a work is never named for one
    return isinstance(value, str) and ID.fullmatch(value) is not None and value not in (*LABELS, CLEAR)


def _plain(text, cap=60):
    """Text from a row, for a line of a log or a page: no control or format characters (core.plain, T-1621: bidi overrides
    too), bounded."""
    return c.plain(re.sub(r"[\x00-\x1f\x7f]+", " ", str(text or ""))).strip()[:cap]  # controls become spaces before plain drops them


def signature(dirname=None):
    """T-3111: a stamp of the works and picks logs (size and mtime each); publish keeps the last one it published, so a
    pick or veto reaches main's works page the same day. Always a string: "-" for a log not written yet."""
    d = dirname or store_dir()
    parts = []
    for name in (WORKS, PICKS):
        try:
            st = os.stat(os.path.join(d, name))
            parts.append(f"{name}:{st.st_size}:{st.st_mtime_ns}")
        except OSError:
            parts.append(f"{name}:-")
    return ";".join(parts)


def _number(value, default=0.0):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return default
    try:  # a 400-digit int is no float (OverflowError), and a row of it is no number, not a crash
        out = float(value)
    except OverflowError:
        return default
    return out if math.isfinite(out) else default


def _rows(path):
    """The JSON objects of a JSONL file, in order; a torn or foreign line, a missing file and an oversized line are skipped."""
    out = []
    try:
        with open(path, "rb") as f:
            for line in f:
                if len(out) >= MAX_ROWS:
                    break
                if len(line) > MAX_LINE:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    out.append(row)
    except OSError:
        pass
    return out


def load(dirname=None):
    """{id: work} of the kept works in works.jsonl, in the order each id first appears; a later row of an id replaces it.
    A work is {id, type, writer, base (its rank), svg (clean), viewbox}; a row with a bad id or type, no svg that parses or
    `kept: false` is no work. Cached by the file's size and mtime."""
    return _load(dirname)[0]


def unreadable(dirname=None):
    """How many kept works the store has that no longer read (no svg that parses, or no viewBox): they are left out of the
    gallery and the site, and the page says how many."""
    return _load(dirname)[1]


def _load(dirname=None):
    """(works, unreadable count), see load. The one cache entry holds both, so they always belong to one read of the file."""
    path = os.path.join(dirname or store_dir(), WORKS)
    try:
        st = os.stat(path)
        key = (path, st.st_ino, st.st_mtime_ns, st.st_size)
    except OSError:
        return {}, 0
    hit = _CACHE.get("v")  # one tuple, read once: a threaded request can't see the key without its works
    if hit and hit[0] == key:
        return hit[1], hit[2]
    out, unread = {}, set()  # unread: a work the user kept (its latest row) whose svg no longer reads
    for row in _rows(path):
        wid = row.get("id")
        if not valid_id(wid):
            continue
        if row.get("kept") is False:  # dropped on purpose: no work, and nothing to say about it
            out.pop(wid, None)
            unread.discard(wid)
            continue
        got = {}
        if row.get("type") in w.TYPES and isinstance(row.get("svg"), str):
            try:
                got = w.inspect(row["svg"].encode("utf-8"), row["type"])
            except Exception:  # one bad work is no work, never a broken page
                got = {}
        if not got.get("svg") or not got.get("viewbox"):
            out.pop(wid, None)
            unread.add(wid)
            continue
        unread.discard(wid)
        out[wid] = {"id": wid, "type": row["type"], "writer": _plain(row.get("writer")), "base": _number(row.get("rank")),
                    "svg": got["svg"], "viewbox": got["viewbox"], "trial": row.get("trial") is True}
    _CACHE.clear()
    _CACHE["v"] = (key, out, len(unread))
    return out, len(unread)


def labels(dirname=None):
    """{id: (label, ts)}: each work's latest label in picks.jsonl (a user who changes their mind is heard). A `clear` row
    takes the work back to no label (a verdict given by mistake can be taken back). Cached by the file's
    size and mtime, as the works are, so a page read does not parse the whole log again."""
    path = os.path.join(dirname or store_dir(), PICKS)
    try:
        st = os.stat(path)
        key = (path, st.st_ino, st.st_mtime_ns, st.st_size)  # st_ino: a log swapped in whole is no cache hit
    except OSError:
        return {}
    hit = _CACHE.get("picks")
    if hit and hit[0] == key:
        return dict(hit[1])
    out = {}
    for row in _rows(path):
        if not valid_id(row.get("id")):
            continue
        if row.get("label") in LABELS:
            out[row["id"]] = (row["label"], _number(row.get("ts")))
        elif row.get("label") == CLEAR:
            out.pop(row["id"], None)
    _CACHE["picks"] = (key, dict(out))
    return out


def rank(work, label):
    return work["base"] + (MOVE if label == "pick" else -MOVE if label == "veto" else 0.0)


def standing(kept, marks):
    """Entries {id, type, writer, base, rank, verdict, at} of the kept works, by type, then rank (best first), then id."""
    order = list(w.TYPES)
    out = []
    for wid, work in kept.items():
        label, at = marks.get(wid, (None, None))
        out.append({"id": wid, "type": work["type"], "writer": work["writer"], "base": work["base"],
                    "rank": rank(work, label), "verdict": label, "at": at})
    out.sort(key=lambda e: (order.index(e["type"]), -e["rank"], e["id"]))
    return out


def gallery(dirname=None, limit=MAX_LISTED, offset=0):
    """What the live page lists: {types: [{type, count, picks, vetoes}], works (`limit` from `offset`, no svg), total, flags}.
    The page reads the rest a page at a time (offset), so every kept work has its tile and its verdict buttons."""
    d = dirname or store_dir()
    kept, bad = _load(d)
    entries = standing(kept, labels(d))
    types = []
    for t in w.TYPES:
        mine = [e for e in entries if e["type"] == t]
        if mine:
            types.append({"type": t, "count": len(mine), "picks": sum(e["verdict"] == "pick" for e in mine),
                          "vetoes": sum(e["verdict"] == "veto" for e in mine)})
    return {"types": types, "works": entries[offset:offset + limit], "total": len(entries), "flags": flags(d),
            "unreadable": bad}


def themed(work, theme):
    """One work's clean source drawn for a theme: its ink set as the `color` a currentColor follows, in the size of its
    viewBox. Shown only as an <img>, where it can run nothing and fetch nothing."""
    ink = w.THEMES[theme][1]
    _, _, vw, vh = work["viewbox"]
    root = ET.fromstring(work["svg"])
    root.attrib.update(x="0", y="0", width=f"{vw:g}", height=f"{vh:g}")
    return (f'<svg xmlns="{w.SVG_NS}" width="{vw:g}" height="{vh:g}" viewBox="0 0 {vw:g} {vh:g}" color="{ink}">'
            f'{w._text(root)}</svg>')


def render(wid, theme, dirname=None):
    """The themed source of work `wid`, or None when there is no such work or theme."""
    work = load(dirname).get(wid) if valid_id(wid) and theme in w.THEMES else None
    return themed(work, theme) if work else None


def export_rows(dirname=None):
    """The gallery for the site: every kept work as {id, type, writer, rank, verdict, at, light, dark} (both themes' source),
    the order `standing` gives. A local writer's trial (T-3112) goes to the site only once the user picked it."""
    d = dirname or store_dir()
    kept = load(d)
    return [{**{k: e[k] for k in ("id", "type", "writer", "rank", "verdict", "at")},
             "light": themed(kept[e["id"]], "light"), "dark": themed(kept[e["id"]], "dark")}
            for e in standing(kept, labels(d)) if not kept[e["id"]]["trial"] or e["verdict"] == "pick"]


def stored(dirname=None):
    """{id} of every work with a row in works.jsonl, whatever the row says: a kept row that no longer reads (its svg fails, or
    its line is over MAX_LINE and skipped) is still the store's work, not a lost one. A dropped (kept: false)
    work is stored too: the export may drop it, as the store says so."""
    path = os.path.join(dirname or store_dir(), WORKS)
    out = {row["id"] for row in _rows(path) if valid_id(row.get("id"))}
    try:
        with open(path, "rb") as f:
            for line in f:
                if len(line) > MAX_LINE:  # _rows skips it unparsed; its id still names a work the store has
                    m = re.search(rb'"id"\s*:\s*"(' + ID.pattern.encode() + rb')"', line)
                    if m:
                        out.add(m.group(1).decode())
    except OSError:
        pass
    return out


def flags(dirname=None):
    """Every rewrite row of rewrites.jsonl, oldest first; nothing records an answer."""
    return _rows(os.path.join(dirname or store_dir(), REWRITES))


def _picked(kept, marks, kind):
    """The picked works of one type, best rank first: the bar a writer aims at, and the one a rewrite row names."""
    return sorted((x for x in kept.values() if x["type"] == kind and marks.get(x["id"], (None,))[0] == "pick"),
                  key=lambda x: (-rank(x, "pick"), x["id"]))


# an allow-list, not a block-list: an attribute a person could word (class, name, label, title,
# style, font-family, aria-*, data-*, any name not here) is dropped. A drawing's shape, paint and reference attributes are kept.
DRAW_ATTRS = frozenset(
    "d x y x1 x2 y1 y2 cx cy r rx ry fx fy width height points transform viewBox preserveAspectRatio version "
    "fill fill-opacity fill-rule stroke stroke-width stroke-opacity stroke-linecap stroke-linejoin stroke-miterlimit "
    "stroke-dasharray stroke-dashoffset opacity clip-rule clip-path mask filter offset stop-color stop-opacity "
    "gradientUnits gradientTransform spreadMethod patternUnits patternTransform patternContentUnits pathLength "
    "clipPathUnits maskUnits maskContentUnits filterUnits primitiveUnits in in2 result stdDeviation dx dy values "
    "type operator k1 k2 k3 k4 mode order kernelMatrix markerWidth markerHeight refX refY orient markerUnits "
    "visibility display color id href xmlns".split())


def _wordless(svg):
    """A picked work's source with its words removed: every text, title, desc and metadata element emptied and no
    character data left, and no attribute a person would read (id, aria-*, data-*, label...) kept. Each id becomes p0, p1...
    and every reference to it (url(#id), href="#id") follows, so the drawing is the same. The writer is shown the drawing
    and nothing it could read as an instruction."""
    root = ET.fromstring(svg)
    names = {}
    for el in root.iter():
        el.text = el.tail = None
        if el.tag.rsplit("}", 1)[-1] in ("text", "title", "desc", "metadata"):
            el.clear()
            continue
        for k in list(el.attrib):
            local = k.rsplit("}", 1)[-1]
            if local not in DRAW_ATTRS:  # the names a person words, and any other: dropped
                del el.attrib[k]
            elif local == "id":
                el.attrib[k] = names.setdefault(el.attrib[k], f"p{len(names)}")
    for el in root.iter():
        for k, v in list(el.attrib.items()):  # a reference to an id here; one that names no kept id points at nothing
            if k.rsplit("}", 1)[-1] == "href" and v.startswith("#"):
                el.attrib[k] = "#" + names.get(v[1:], "none")
            elif "url(" in v:
                el.attrib[k] = re.sub(r"(url\(\s*['\"]?#)([^\s)'\"]+)", lambda m: m.group(1) + names.get(m.group(2), "none"), v)
    return w._text(root)


def bar(dirname, kind, writer):
    """What the writer `writer` of works of type `kind` is told before a draft (T-3111): (change, picked), the latest rewrite
    row's change text for that type and writer ("" when none), and up to EXEMPLARS picked works of the type as (id, svg),
    best rank first. The svg is the picked work's drawing with no words in it (_wordless)."""
    d = dirname or store_dir()
    change = ""
    for r in flags(d):
        if r.get("type") == kind and r.get("writer") == writer:
            change = _plain(r.get("change"), 600)
    kept, marks = load(d), labels(d)
    return change, [(x["id"], _wordless(x["svg"])) for x in _picked(kept, marks, kind)
                    if len(x["svg"]) <= BAR_SVG][:EXEMPLARS]


def _styles(kept, marks):
    """{(type, writer): [vetoed ids]} of the works whose latest label is a veto."""
    out = {}
    for wid, work in kept.items():
        if marks.get(wid, (None,))[0] == "veto":
            out.setdefault((work["type"], work["writer"]), []).append(wid)
    return out


def _flag(d, kept, marks, now):
    """Append a rewrite row for each style that reached VETOES vetoes since its last row (a style with 3 gets one row, 6 a
    second, a pick that clears one resets nothing); the rows written."""
    prior = {}
    for r in flags(d):
        prior[(r.get("type"), r.get("writer"))] = max(prior.get((r.get("type"), r.get("writer")), 0), int(_number(r.get("vetoes"))))
    out = []
    for (kind, writer), ids in sorted(_styles(kept, marks).items()):
        n = len(ids)
        if n < VETOES or n // VETOES <= prior.get((kind, writer), 0) // VETOES:
            continue
        bar = _picked(kept, marks, kind)[:EXEMPLARS]
        ids = sorted(ids)
        row = {"ts": round(now, 3), "kind": "prompt_rewrite", "type": kind, "writer": writer, "vetoes": n, "vetoed": ids,
               "picked": [x["id"] for x in bar],
               "change": (f"Rewrite the {kind} prompt of writer '{writer}': {n} of its works were vetoed ({', '.join(ids)}). "
                          + (f"Aim at the picked works ({', '.join(x['id'] for x in bar)}): keep what they share. "
                             if bar else "No work of this type is picked yet: write for what the vetoed ones lack. ")
                          + "Drop what the vetoed works share.")}
        c.append_line(os.path.join(d, REWRITES), json.dumps(row, ensure_ascii=False))
        out.append(row)
    return out


def record(wid, label, now=None, dirname=None):
    """Record the user's verdict on work `wid` (ValueError for an unknown work or label): a picks.jsonl row of id, label and
    the time, then the rewrite rows it brings due. {row, rank, flagged}. label `clear` takes the work back to no label."""
    d = dirname or store_dir()
    if label not in VERDICTS:
        raise ValueError(f"label is one of {', '.join(VERDICTS)}")
    if not valid_id(wid):
        raise ValueError("not a work id")
    os.makedirs(d, exist_ok=True)
    # two picks at once must not both write a style's flag; not blocking, a pick that finds the lock
    # held is refused at once, so a stuck holder cannot hang the verb or the live request behind it
    lock = c.lock_hold(os.path.join(d, LOCK), blocking=False)
    if lock is None:  # fail closed: without the lock two picks could both write (or both skip) a style's rewrite row
        raise OSError("could not take the works label lock; try the pick again")
    try:
        kept = load(d)
        if wid not in kept:
            raise ValueError(f"no work {wid} in the store")
        if len(_rows(os.path.join(d, PICKS))) >= MAX_ROWS:  # the readers stop there: a pick past it would count nowhere
            raise OSError(f"the picks log holds {MAX_ROWS} rows, the most the gallery reads; the pick is not recorded")
        now = time.time() if now is None else now
        row = {"id": wid, "label": label, "ts": round(now, 3)}
        c.append_line(os.path.join(d, PICKS), json.dumps(row))
        marks = labels(d)
        return {"row": row, "rank": rank(kept[wid], label), "flagged": _flag(d, kept, marks, now)}
    finally:
        lock.close()


def cmd_pick(args):
    """sampo works pick ID pick|veto|clear: the user's verdict on a work, with the time; exit 1 when there is no such work."""
    from sampo import cli, shot
    if len(args.files) != 2:
        raise cli.UsageError("usage: sampo works pick ID pick|veto|clear")
    wid, label = args.files
    p = cli.resolve(args)
    try:
        got = record(wid, label, dirname=store_dir(p))
    except (ValueError, OSError) as e:
        raise cli.UsageError(shot.safe(str(e)))
    from sampo import rune
    rune.kick(p)  # T-3111: the verdict goes to main's works page on the next publish, not a later day's
    live = bool(c.read_meta(p).get("genesis_live"))
    text = [f"{wid}: {label} recorded, rank now {got['rank']:g}"]
    text += [f"style flagged for a prompt rewrite: {r['type']} writer '{shot.safe(r['writer'])}' ({r['vetoes']} vetoes)"
             for r in got["flagged"]]
    if not live:  # with live off nothing publishes, so main's Works page stays as it was, and it says so
        text.append("main's Works page is not updated: live publishing is off (sampo genesis live on, then sampo genesis publish)")
    cli.out(args, {"id": wid, "label": label, "ts": got["row"]["ts"], "rank": got["rank"], "flagged": got["flagged"],
                   "live": live}, "\n".join(text))
