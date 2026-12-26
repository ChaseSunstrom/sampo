"""T-3662: sampo panels: a typed JSON spec of panels drawn as SVG pictures of mechanisms (a funnel through a gate, an
orbit, tanks filling, a load chart of work by kind (T-5147); T-3736's eight move, in SMIL loops: a state machine, swimlanes, a conveyor, a network, a chord ring,
a protocol stack, a circuit board, a constellation of modules; T-3737's eight more: a git metro map, a trace waterfall, a
treemap, log rain, a health radar, hourglass budgets, a decision tree, a circle pack, a tile grid, a brief flow, a waterfall
bridge, a heatmap, a load chart) in the Board look, as dark and light
pairs. The drawing lives in plugin/cards/_lib/panelkit.py, stdlib only, so the 34 calling cards
(plugin/cards/panel-KIND) run the same code confined; this module is the project
side: it loads the kit, applies a repo's own colours, checks the gates and writes the files.

  sampo panels render SPEC.json [--style board|blueprint|paper] [--treatment T] [--out DIR]   one NN-KIND-dark/light.svg pair per panel
  sampo panels sheet SPEC.json [--out STEM]                                    every panel in one STEM-dark/light.svg
                                                                               (refuses a spec holding private text, as render does)
  sampo panels sample [--style S]                                              a spec with one panel of every kind
  sampo panels plan [ROOT] [--out FILE]                                        a spec of a repo's real parts (T-3733)
  sampo panels live [queue,lanes,cost] [--stats] [--out FILE]                  a spec of this machine's live numbers, or with
                                                                               --stats the feed that keeps them fresh (T-6411)
  sampo panels kinds                                                           the kinds and what each draws"""
import importlib.util
import json
import os
import random
import re
import sys
import threading

from sampo import core as c

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
KIT = os.path.join(ROOT, "plugin", "cards", "_lib", "panelkit.py")
OUT = os.path.join("docs", "assets", "panels")
_lock, _kit = threading.Lock(), []


def kit():
    """The panel kit module, loaded once by file path (it lives under the cards' _lib, which a card can read)."""
    with _lock:
        if not _kit:
            spec = importlib.util.spec_from_file_location("panelkit", KIT)
            mod = importlib.util.module_from_spec(spec)
            sys.modules["sampo_panelkit"] = mod  # where an exposed Factory hub's pin looks for what was loaded (T-11325)
            spec.loader.exec_module(mod)
            _kit.append(mod)
    return _kit[0]


def load(path):
    """The spec, checked against the kit's types: ValueError lists what is wrong, each naming its field path."""
    if isinstance(path, dict):  # live hands the renderers its spec in memory, subject to the same checks
        spec = path
    else:
        try:
            with open(path, encoding="utf-8") as f:
                spec = json.load(f)
        except (OSError, ValueError) as e:
            raise ValueError(f"can't read {path}: {e}") from None
    if isinstance(spec, dict) and spec.get("panels") == []:
        raise ValueError(f"{path} has no panels: nothing to draw (sampo panels plan prints why a repo has none)")
    errs = kit().check_spec(spec)
    if errs:
        raise ValueError("; ".join(errs[:6]) + (f"; and {len(errs) - 6} more" if len(errs) > 6 else ""))
    return spec


def themes(root, style):
    """({dark, light} themes, source): the repo's own colours (DESIGN.md, tokens or CSS) when it has them, else the style."""
    from sampo import readme
    k, pal = kit(), readme.palette(root)
    if pal["source"] == "the Board look":
        return {s: k.theme(style, s) for s in ("dark", "light")}, f"the {style} style"
    return {s: k.theme(style, s, pal[s]) for s in ("dark", "light")}, pal["source"]


def _check(files):
    from sampo import works
    return [f"{os.path.basename(p)}: {g['gate']} {g['got']} ({g['bar']})" for p, text in files
            for g in works.inspect(text.encode(), "figure")["gates"] if g["ok"] is False]


# ---------------------------------------------------------------- drawing treatments (T-6516)
# A treatment is laid over a panel's finished svg, so every kind gets all of them with no change to its drawing. Each one
# uses only the theme's colours and no url(), so the kit's own gates still pass. flat is the drawing as it is.

TREATMENTS = ("sketch", "isometric", "blueprint", "flat", "editorial", "shaded")
_VIEW = re.compile(r'viewBox="0 0 ([\d.]+) ([\d.]+)"')
_LABELS = re.compile(r'\s*(<title\b[^>]*>[^<]*</title>)?\s*(<desc\b[^>]*>[^<]*</desc>)?\s*')


_RECT = re.compile(r"<rect\b[^>]*/>\s*$")


def _under_labels(inner, overlay, W=None):
    """The overlay over the drawing's shapes but under its labels: a hatch, grid or band laid over text dims the text it
    frames and fails the works contrast gate (T-8417). A drawing with no text takes it at the end. T-14199: a label's
    small plate (a badge drawn just before its text) is under the overlay too, or the grid lightened the badge under the
    title and read 4.3:1 on the light blueprint; a wide rect (the panel's ground) is not a plate."""
    m = re.search(r"<text[\s>]", inner)
    if m is None:
        return inner + overlay
    at = m.start()
    plate = _RECT.search(inner[:at])
    if plate and W is not None:
        tag = plate.group(0)
        w, h = re.search(r'\swidth="([\d.]+)"', tag), re.search(r'\sheight="([\d.]+)"', tag)
        if w and h and float(w.group(1)) < W - 2 and float(h.group(1)) <= 24:
            at = plate.start()
    return inner[:at] + overlay + inner[at:]


def _sketch(W, H, T, ident, inner):
    """A pencil hatch over the drawing: fine diagonal strokes in the line colour, each nudged by the seed, each cut to
    the frame (T-6855: an uncut stroke ran outside the viewBox and the work check failed clip)."""
    rnd, d = random.Random("sketch" + ident), []
    for x in range(-int(H), int(W), 14):
        x0 = x + rnd.uniform(-1.2, 1.2)  # the stroke starts at (x0, H) and climbs to the right at 45 degrees
        lo, hi = max(0.0, H + x0 - W), min(H, H + x0)  # the y span where the stroke is inside the frame
        if lo < hi:
            d.append(f"M{kit().N(x0 + H - hi)} {kit().N(hi)}L{kit().N(x0 + H - lo)} {kit().N(lo)}")
    return _under_labels(inner, f'<path d="{"".join(d)}" fill="none" stroke="{T.line}" stroke-width=".6" opacity=".28"/>', W)


def _isometric(W, H, T, ident, inner):
    """The drawing seen isometrically: the frame tilted onto the plane and scaled to fit, on the same ground."""
    cx, cy = kit().N(W / 2), kit().N(H / 2)
    # the largest scale at which the rotated frame's corners stay inside the viewBox (T-6855: a fixed .68 clipped a sheet)
    s = int(min(W / (.87 * (W + H)), H / (.5 * (W + H))) * 1000) / 1000  # truncated, so the rounding never overflows
    return (kit().rect(0, 0, W, H, T.bg) + f'<g transform="translate({cx} {cy}) matrix(.87 .5 -.87 .5 0 0) '
            f'scale({s}) translate(-{cx} -{cy})">{inner}</g>')


def _blueprint(W, H, T, ident, inner):
    """A technical grid over the drawing: a fine line every 16 units, faint, as on squared paper."""
    d = [f"M0 {y}H{int(W)}" for y in range(16, int(H), 16)] + [f"M{x} 0V{int(H)}" for x in range(16, int(W), 16)]
    return _under_labels(inner, f'<path d="{"".join(d)}" fill="none" stroke="{T.line}" stroke-width=".5" opacity=".22"/>', W)


def _editorial(W, H, T, ident, inner):
    """A magazine's furniture: an accent rule along the top and a hairline along the foot.
    It is the treatment the editorial diagram rules (skills/readme-visuals/references/procedure.md) name for a
    prose-led page, and their only chrome. Opt-in only: nothing applies it by default, a caller asks with
    --treatment editorial, and sampo readme diagram draws flat (T-12170)."""
    return inner + (f'<rect x="0" y="0" width="{kit().N(W)}" height="3" fill="{T.a(0)}"/>'
                    f'<rect x="0" y="{kit().N(H - 1)}" width="{kit().N(W)}" height="1" fill="{T.line}"/>')


def _shaded(W, H, T, ident, inner):
    """Shadow falling toward the foot: six bands over the lower half, each darker than the last. Opacity keeps two
    decimals (kit().N rounds to one, which made bands 2-4 equal) and steps .02 so the text under them still passes
    the works contrast bar (T-8417)."""
    edge = [round(H * (0.5 + 0.5 * k / 6), 1) for k in range(6)] + [H]  # shared edges: the bands tile with no gap or overlap
    bands = [f'<rect x="0" y="{kit().N(edge[k])}" width="{kit().N(W)}" height="{kit().N(round(edge[k + 1] - edge[k], 1))}" '
             f'fill="{T.ink}" opacity="{format(round(0.02 * (k + 1), 2), "g")}"/>'
             for k in range(6)]
    return _under_labels(inner, "".join(bands), W)


_LAYERS = {"sketch": _sketch, "isometric": _isometric, "blueprint": _blueprint, "editorial": _editorial,
           "shaded": _shaded}


def treat(text, treatment, T, ident=""):
    """The panel's svg text with one drawing treatment over it (T-6516). None and flat leave it as drawn; a name not in
    TREATMENTS is a ValueError. ident seeds the sketch's strokes, so one panel's hatch is the same every render."""
    if treatment is None or treatment == "flat":
        return text
    if treatment not in TREATMENTS:
        raise ValueError(f"a treatment is one of {', '.join(TREATMENTS)}, not {treatment!r}")
    m = _VIEW.search(text)
    if not m:
        raise ValueError("a treatment needs a panel svg with a viewBox")
    W, H = float(m.group(1)), float(m.group(2))
    start, end = text.index(">", text.index("<svg")) + 1, text.rindex("</svg>")
    labels = _LABELS.match(text, start, end).group(0)  # the title and desc stay the root's own children
    return text[:start] + labels + _LAYERS[treatment](W, H, T, ident, text[start + len(labels):end]) + text[end:]


def _stilled(made, k):
    """T-13892: each drawing as it reads at the start of its loop, with no animation left in it. An svg shown as an image
    can't read the reader's reduced-motion setting (SMIL has no media query), so the still file is asked for by name."""
    from sampo import panelmotion
    return [(path, panelmotion.frame(text, 0, k.LOOP_S)) for path, text in made]


def render(root, spec_path, out=None, style=None, treatment=None, still=False):
    """{files, snippets, source, failed}: NN-KIND-dark.svg and -light.svg per panel, written only after every one is drawn
    and the whole spec (and its words) passed. treatment (T-6516) lays one drawing treatment over every panel; still:
    no panel moves."""
    from sampo import readme
    k, spec = kit(), load(spec_path)
    hits = readme.private_hits(readme.drawing_text(spec))
    if hits:
        raise ValueError(f"the spec holds private text: {readme._said(hits)}")
    th, source = themes(root, style or spec.get("style") or "board")
    out = os.path.abspath(out or os.path.join(root, OUT))
    made = []
    for i, p in enumerate(spec["panels"], 1):
        stem = f"{i:02d}-{p['kind']}"
        for s in ("dark", "light"):
            text = treat(k.panel_svg(p, th[s], i, f"p{i}"), treatment, th[s], f"p{i}")
            made.append((os.path.join(out, f"{stem}-{s}.svg"), text))
    made = _stilled(made, k) if still else made
    failed = _check(made) + [f"{os.path.basename(a)}: {b}" for a, t in made for b in k.check_svg(t)]
    if not failed:
        os.makedirs(out, exist_ok=True)
        for path, text in made:
            c.write_atomic(path, text)
    rel = lambda p: os.path.relpath(p, root).replace(os.sep, "/")  # noqa: E731
    snippets = [readme.picture(rel(made[j][0]), rel(made[j + 1][0]), f"{p['title']}: {k.KINDS[p['kind']]['brief']}")
                for j, p in zip(range(0, len(made), 2), spec["panels"])]
    return {"files": [p for p, _ in made], "snippets": snippets, "source": source, "failed": failed}


def sheet(root, spec_path, stem, style=None, treatment=None, still=False):
    """{files, source, failed}: every panel in one grid svg, STEM-dark.svg and STEM-light.svg; treatment lays one over the
    sheet. Refused, as render refuses, when the spec holds private text. Gated as render is (T-7406): the works gates
    (a 200 KB size bar among them) and the structure check run on both svgs, and a sheet that fails any of them is not
    written; its failures come back in failed."""
    from sampo import readme
    k, spec = kit(), load(spec_path)
    hits = readme.private_hits(readme.drawing_text(spec))
    if hits:
        raise ValueError(f"the spec holds private text: {readme._said(hits)}")
    th, source = themes(root, style or spec.get("style") or "board")
    made = [(os.path.abspath(f"{stem}-{s}.svg"), treat(k.sheet_svg(spec["panels"], th[s]), treatment, th[s], "sheet"))
            for s in ("dark", "light")]
    made = _stilled(made, k) if still else made
    failed = _check(made) + [f"{os.path.basename(a)}: {b}" for a, t in made for b in k.check_svg(t)]
    if failed:
        return {"files": [], "source": source, "failed": failed}
    files = []
    for path, text in made:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c.write_atomic(path, text)
        files.append(path)
    return {"files": files, "source": source, "failed": []}


# ---------------------------------------------------------------- plan (T-3733)

# the kind that pictures each kind of part: never a guess, a part with no kind here has no panel
PART_KINDS = {"routes, commands, queues, stores and services, and how they connect": "arch",
              "jobs enqueued into a queue, counted by their call sites": "funnel",
              "CI jobs in file order, and scheduled jobs": "lanes",
              "store files: tables, models and structs, one opened": "filetree",
              "test files and their test counts": "terminal",
              "compose services, or a Dockerfile's build stages": "tanks"}
_BROKERS = ("redis", "rabbitmq", "kafka")
_DATABASES = ("postgres", "sqlite", "mysql", "mariadb", "mongodb", "elasticsearch")


def _fit(text, n):
    text = str(text).rstrip()
    return text if len(text) <= n else text[:n - 1] + "…"


def _tail(path, n=40):
    return path if len(path) <= n else "…" + path[-(n - 1):]


def _arch(found):
    """(panel or None, parts, the one label found when there is nothing to connect it to)."""
    nodes, edges, parts = [], [], []

    def node(nid, label, sub, rel):
        if not rel or len(nodes) >= 10:
            return None
        nodes.append({"id": nid, "label": _fit(label, 16), **({"sub": _fit(sub, 22)} if sub else {})})
        parts.append({"kind": "arch", "name": label, "file": rel, "what": sub or ""})
        return nid

    def edge(a, b, label=""):
        if a and b and a != b:
            edges.append({"from": a, "to": b, **({"label": _fit(label, 12)} if label else {})})
    app = node("app", os.path.basename(found["entry"][0]), "entry", found["entry"][0]) if found["entry"] else None
    routes = found["pages"] + found["api"]
    web = node("routes", "Routes", " ".join(routes[:3]), found["route_file"]) if routes else None  # not a list: a box caption, cut again to 22 characters by _fit
    edge(app, web, "serves")
    for i, cmd in enumerate(found["commands"][:3]):
        edge(app or web, node(f"cmd{i}", cmd["name"], _tail(cmd["file"], 22), cmd["file"]))
    top = web or app
    queue = work = None
    for q in found["queues"][:1]:
        queue = node("queue", q["name"], f"{len(q['jobs'])} jobs", q["file"])
        work = node("worker", os.path.basename(q["worker"]), "runs the jobs", q["worker"])
        edge(top, queue, "enqueues")
        edge(queue, work, "runs")
    store = None
    if found["stores"]:
        first = found["stores"][0]["file"]
        n = found["totals"]["stores"]
        store = node("store", os.path.basename(first), f"{n} store file{'s' * (n != 1)}", first)
        edge(top or work, store, "reads/writes")
    for i, dep in enumerate(d for d in found["deps"] if d["name"] != "celery"):
        d = node(f"dep{i}", dep["name"], "", dep["file"])
        src = (queue if dep["name"] in _BROKERS else store if dep["name"] in _DATABASES else None) or work or top
        edge(src, d)
    if len(nodes) < 2 or not edges:
        return None, [], [x["label"] for x in nodes]
    return ({"kind": "arch", "title": "How the parts connect", "stat": f"{len(nodes)} parts",
             "foot": "each box is a file or service found in the repo", "data": {"nodes": nodes, "edges": edges}}, parts, [])


def _funnels(found):
    out, skipped = [], []
    for q in found["queues"][:2]:
        jobs = [j for j in q["jobs"] if j["calls"] >= 1]
        if len(jobs) < 2:
            skipped.append({"part": q["name"], "file": q["file"], "kind": "funnel",
                            "why": "fewer than two jobs are enqueued anywhere: a funnel needs two sources"})
            continue
        jobs = sorted(jobs, key=lambda j: -j["calls"])[:8]
        runner = q["worker"] or q["file"]
        out.append(({"kind": "funnel", "title": _fit(f"Jobs into {q['name']}", 40),
                     "stat": f"{sum(j['calls'] for j in jobs)} call sites", "foot": "call sites that enqueue each job",
                     "data": {"sources": [{"label": _fit(j["name"], 18), "value": j["calls"]} for j in jobs],
                              "gate": _fit(q["name"], 14),
                              "result": {"label": _fit(os.path.basename(runner), 14), "sub": "runs the jobs"}}},
                    [{"kind": "funnel", "name": j["name"], "file": j["file"], "what": f"{j['calls']} call sites"}
                     for j in jobs] + [{"kind": "funnel", "name": q["name"], "file": runner, "what": "runs them"}]))
    return out, skipped


def _lanes(found):
    out, skipped = [], []
    for p in found["pipelines"][:2]:
        if len(p["stages"]) < 2:
            skipped.append({"part": p["name"], "file": p["file"], "kind": "lanes",
                            "why": "one job: lanes need two stages"})
            continue
        stages = [_fit(s, 10) for s in p["stages"][:7]]
        out.append(({"kind": "lanes", "title": _fit(f"Pipeline: {p['name']}", 40), "stat": f"{len(stages)} stages",
                     "foot": "the jobs in the order the file lists them",
                     "data": {"stages": stages, "lanes": [{"label": _fit(p["name"], 16), "at": len(stages) - 1}]}},
                    [{"kind": "lanes", "name": p["name"], "file": p["file"], "what": f"{len(stages)} stages"}]))
    names = list(dict.fromkeys(j["name"] for j in found["jobs"]))
    if len(names) >= 2:
        first = found["jobs"][0]["file"]
        stages = [_fit(n, 10) for n in names[:7]]
        out.append(({"kind": "lanes", "title": "Scheduled jobs", "stat": f"{found['totals']['jobs']} jobs",
                     "foot": "handlers registered with a scheduler",
                     "data": {"stages": stages, "lanes": [{"label": _fit(os.path.basename(first), 16), "at": len(stages) - 1}]}},
                    [{"kind": "lanes", "name": j["name"], "file": j["file"], "what": "scheduled"} for j in found["jobs"][:7]]))
    elif found["jobs"]:
        skipped.append({"part": found["jobs"][0]["name"], "file": found["jobs"][0]["file"], "kind": "lanes",
                        "why": "one scheduled job: lanes need two stages"})
    return out, skipped


def _tree(found):
    stores = found["stores"]
    if not stores:
        return None, [], []
    shown = next((s for s in stores if s["lines"]), None)
    if not shown:
        return None, [], [{"part": os.path.basename(stores[0]["file"]), "file": stores[0]["file"], "kind": "filetree",
                           "why": "no class, table or struct lines to open as a document"}]
    files = sorted(s["file"] for s in stores)[:16]
    total = found["totals"]["stores"]
    return ({"kind": "filetree", "title": "Where the data lives", "stat": f"{total} files",
             "foot": "files that define tables, models or structs" + (f", the first {len(stores)} shown" if total > len(stores) else ""),
             "data": {"files": [_tail(f) for f in files], "focus": _tail(shown["file"]),
                      "doc": {"title": _fit(os.path.basename(shown["file"]), 24),
                              "lines": [_fit(x, 34) for x in shown["lines"][:9]]}}},
            [{"kind": "filetree", "name": os.path.basename(s["file"]), "file": s["file"], "what": "store"} for s in stores],
            [])


def _terminal(found):
    tests = found["tests"]
    if not tests:
        return None, [], []
    rows = [[_fit(os.path.basename(t["file"]), 18), str(t["count"])] for t in tests[:8]]
    total, files = found["totals"]["test_count"], found["totals"]["tests"]
    return ({"kind": "terminal", "title": "Tests", "stat": f"{total} tests", "h": max(260, 142 + 24 * len(rows)),  # every row fits
             "foot": f"{files} test files, counted from the source" + (", the first 8 shown" if files > 8 else ""),
             "data": {"command": _fit(found["test_cmd"], 40), "columns": ["file", "tests"], "rows": rows}},
            [{"kind": "terminal", "name": os.path.basename(t["file"]), "file": t["file"], "what": f"{t['count']} tests"}
             for t in tests[:8]], [])


def _tanks(found):
    skipped = []
    for d in found["deploy"]:
        items = d["services"] if d["kind"] == "compose" else d["stages"]
        if len(items) < 2:
            if d["kind"] == "compose" or not any(x["kind"] == "compose" for x in found["deploy"]):
                skipped.append({"part": os.path.basename(d["file"]), "file": d["file"], "kind": "tanks",
                                "why": f"one {'compose service' if d['kind'] == 'compose' else 'build stage'} and no second "
                                       "to compare: no tanks to fill"})
            continue
        big = sorted(items, key=lambda x: -x["lines"])[:6]
        items = [x for x in items if x in big]
        top = max(x["lines"] for x in items)
        what = "compose services" if d["kind"] == "compose" else "build stages"
        return ({"kind": "tanks", "title": _fit(f"{what.capitalize()}", 40), "stat": f"{len(items)} {what.split()[1]}",
                 "foot": "fill: lines of config each takes, a size and not a load",
                 "data": {"tanks": [{"label": _fit(x["name"], 12), "value": round(100 * x["lines"] / top) if top else 0}
                                    for x in items]}},
                [{"kind": "tanks", "name": x["name"], "file": d["file"], "what": f"{x['lines']} lines"} for x in items], skipped)
    return None, [], skipped


def _empty(name, reason, parts=(), skipped=()):
    # the reason is beside the spec, not in it: the kit's spec has no such field (and wants a panel, so render says "no panels")
    return {"spec": {"name": _fit(name, 40), "panels": []}, "parts": list(parts),
            "skipped": list(skipped), "reason": reason}


def plan(root, *, local_only=False):
    """{spec, parts, skipped, reason}: a panel spec (what sampo panels render takes) of a repo's real parts, one kind of
    panel per kind of part (PART_KINDS). parts name the file each box or row was read from, skipped what was found and
    not drawn, and why. A repo with nothing to draw is an empty-panels spec with a reason: no part is ever invented."""
    from sampo import readme
    root = os.path.abspath(root)
    name = os.path.basename(root.rstrip("/")) or "project"
    # The name becomes a heading even when there are no panels. Screen before clipping and JSON quoting.
    if readme.private_hits(name):
        name = "<private>"
    if not os.path.isdir(root):
        return _empty(name, f"{root} is not a folder")
    found = readme.scan(root, parts=True, local_only=local_only)
    built, skipped = [], []
    arch, aparts, lone = _arch(found)
    if arch:
        built.append((arch, aparts))
    fun, left = _funnels(found)
    built += fun
    skipped += left
    lanes, left = _lanes(found)
    built += lanes
    skipped += left
    for make in (_tree, _terminal, _tanks):
        panel, parts, left = make(found)
        if panel:
            built.append((panel, parts))
        skipped += left
    spec, parts, kept = {"name": _fit(name, 40), "title": _fit(f"{name}: its real parts", 80), "panels": []}, [], []
    for panel, got in built:  # the net: a panel the kit refuses, or one that holds private text, is left out and said
        errs = kit().check_spec({"panels": [panel]})
        hits = readme.private_hits(readme.drawing_text([panel, got]))
        if errs or hits:
            skipped.append({"part": panel["title"], "file": got[0]["file"] if got and not hits else "", "kind": panel["kind"],
                            "why": errs[0] if errs else f"holds private text: {readme._said(hits)}"})
            continue
        spec["panels"].append(panel)
        parts += got
    if not spec["panels"]:
        if lone:
            why = f"found only {', '.join(lone)}: one part has nothing to connect to, so nothing is drawn"
        elif skipped:
            why = "found parts, but none can be drawn: " + "; ".join(f"{s['part']}: {s['why']}" for s in skipped)[:400]
        else:
            why = ("no services, routes, queues, jobs, stores, pipelines, tests or deploy files found: nothing to draw "
                   "that isn't invented")
        return _empty(name, why, skipped=skipped)
    return {"spec": spec, "parts": parts, "skipped": skipped, "reason": ""}


def cmd_plan(args, root):
    """sampo panels plan [ROOT] [--out FILE] [--json]: the spec on stdout (or in FILE), what was left out on stderr."""
    from sampo import cli
    try:  # The heading and panel values are checked before the final document.
        res = plan(root)
        text = json.dumps(res["spec"], indent=2, ensure_ascii=False)
        if args.out:
            body = c.redact_local(text + "\n")
    except c.PrivateTermsUnreadable:
        raise c.PolicyError(c.PRIVATE_UNREADABLE) from None
    if args.out:
        c.write_atomic(os.path.abspath(args.out), body)
    notes = [f"sampo panels plan: {len(res['spec']['panels'])} panels from {len(res['parts'])} parts in {root}"]
    notes += [f"  left out: {s['part']} ({s['file']}): {s['why']}" for s in res["skipped"]]
    notes += [f"  {res['reason']}"] if res["reason"] else []
    notes += ["  render it: sampo panels render " + (args.out or "SPEC.json")] if res["parts"] else []
    if getattr(args, "json", False):
        cli.out(args, res, None)
    elif args.out:
        print("\n".join(notes))
        return None
    else:
        print(text)
    print("\n".join(notes), file=sys.stderr)
    return None


# ---------------------------------------------------------------- specs from live data (T-6411)
# sampo panels live queue,lanes,cost: a spec drawn from this machine's live report (live.report(): the same snapshot the
# Factory hub gets, a sensitive project already left out); --stats prints the matching feed ({"panels": [{"stat": ...}]},
# one entry per panel in spec order) that `render --html --feed URL` polls to keep each panel's number fresh.

LIVE_SOURCES = ("queue", "lanes", "cost")
LIVE_STAGES = ("ready", "executing", "verifying", "docs", "auditing", "closing")  # a lane's stages as the kit's rails (10 characters each)
LIVE_AT_WORK = {"executing": 1, "verifying": 2, "documenting": 3, "auditing": 4, "closing": 5}  # live.AT_WORK, on those rails
LIVE_LANES = 6  # the kit draws at most six lanes


def _share(counts):
    """[{label, value}]: each count as a whole percent of their sum (the kit's tanks hold 0 to 100)."""
    total = sum(n for _, n in counts)
    return [{"label": name, "value": round(100 * n / total)} for name, n in counts]


def _live_queue(rep):
    t = rep.get("tasks") or {}
    counts = [("active", t.get("active", 0)), ("queued", t.get("queued", 0)), ("blocked", t.get("blocked", 0)),
              ("done today", t.get("done_today", 0))]
    if not sum(n for _, n in counts):
        raise ValueError("queue: no tasks counted in the report")
    return {"kind": "tanks", "title": "task queue", "stat": f"{counts[1][1]} queued", "foot": "live: this machine's tasks",
            "data": {"tanks": _share(counts)}}


def _live_lanes(rep):
    at_work = [lane for lane in rep.get("lanes") or [] if lane.get("stage") in LIVE_AT_WORK]
    if not at_work:
        raise ValueError("lanes: no lane in flight in the report")
    shown = [{"label": str(lane.get("task") or "?")[:16], "at": LIVE_AT_WORK[lane["stage"]]} for lane in at_work[:LIVE_LANES]]
    return {"kind": "lanes", "title": "lanes in flight", "stat": f"{len(at_work)} in flight", "foot": "live: this machine's lanes",
            "data": {"stages": list(LIVE_STAGES), "lanes": shown}}


def _live_cost(rep):
    today = str(rep.get("at") or "")[:10]
    by = {}
    for row in rep.get("usage") or []:
        if str(row.get("at") or "")[:10] == today:
            by[row.get("project") or "unknown"] = by.get(row.get("project") or "unknown", 0) + float(row.get("cost_usd") or 0)
    ranked = sorted(((p[:12], usd) for p, usd in by.items() if usd > 0), key=lambda x: -x[1])
    if not ranked:
        raise ValueError("cost: no spend today in the report")
    if len(ranked) < 2:
        raise ValueError("cost: today's spend is one project, and a share needs two")
    if len(ranked) > 6:  # the kit draws at most six tanks: the tail is one tank
        ranked = ranked[:5] + [("other", sum(usd for _, usd in ranked[5:]))]
    return {"kind": "tanks", "title": "spend today", "stat": f"${sum(by.values()):.0f} today",
            "foot": "live: share of today's spend", "data": {"tanks": _share(ranked)}}


def live_spec(sources, rep):
    """The spec of the named sources (queue, lanes, cost), drawn from rep (live.report()'s shape): one panel per source, in
    the order given. ValueError names a source with nothing to draw, or one that is not a source."""
    drawn = {"queue": _live_queue, "lanes": _live_lanes, "cost": _live_cost}
    bad = [s for s in sources if s not in drawn]
    if bad or not sources:
        raise ValueError(f"live sources are {', '.join(LIVE_SOURCES)}" + (f" (not {', '.join(map(repr, bad))})" if bad else ""))
    return {"name": "live", "title": "Sampo, live", "style": "board", "panels": [drawn[s](rep) for s in sources]}


def live_feed(spec):
    """The feed that goes with spec: each panel's stat, in order, the shape the animated page's --feed polls."""
    return {"panels": [{"stat": p.get("stat", "")} for p in spec["panels"]]}


def cmd_live(args):
    """sampo panels live [SOURCES] [--stats] [--out FILE]: the spec (or, with --stats, its feed) on stdout or in FILE."""
    from sampo import cli, live
    names = (args.target or ",".join(LIVE_SOURCES)).replace(" ", "").split(",")
    names = list(LIVE_SOURCES) if names == ["all"] else [n for n in names if n]
    try:
        spec = live_spec(names, live.report())
    except ValueError as e:
        raise cli.UsageError(f"sampo panels live: {e}") from None
    res = live_feed(spec) if getattr(args, "stats", False) else spec
    text = json.dumps(res, indent=2, ensure_ascii=False)
    if args.out:
        try:  # a project name in the file is private text the repo must not hold (as plan does)
            body = c.redact_local(text + "\n")
        except c.PrivateTermsUnreadable as e:
            raise c.PolicyError(c.PRIVATE_UNREADABLE) from e
        c.write_atomic(os.path.abspath(args.out), body)
        print(f"sampo panels live: {len(spec['panels'])} panels written to {args.out}")
        return None
    cli.out(args, res, text)
    return None


def _qa_project(args):
    from sampo import cli
    if getattr(args, "project", None) or os.environ.get("FOREMAN_PROJECT"):
        return cli.resolve(args, create=False)
    return c.find_project(args.root or os.getcwd(), create=False)


def _board_spec(args):
    """Collect only the fields used here. Never initialize a checkout just to display it."""
    from sampo import live, panelfeed
    p = _qa_project(args)
    snapshot = {}
    if p:
        snapshot = {"project": {"slug": p.slug}, "board": live.board(p)}
        if not os.environ.get("FOREMAN_NO_NET"):
            try:
                snapshot["models"] = live.models(p)
            except Exception:  # like live.snapshot, an unavailable collector leaves its own panel empty
                snapshot["models"] = []
    try:
        return load(panelfeed.spec(snapshot))
    except c.PrivateTermsUnreadable as e:
        raise c.PolicyError(c.PRIVATE_UNREADABLE) from e


def _cells(args, root):
    from sampo import panelcells, panelterm
    width = 80 if args.width is None else args.width
    if not panelterm.MIN_W <= width <= panelterm.MAX_W:
        raise ValueError(f"--width must be {panelterm.MIN_W} to {panelterm.MAX_W}")
    spec = load(args.target)
    th, _ = themes(root, args.style or spec.get("style") or "board")
    per, pane = panelcells.layout(width)
    n = 1 if args.frames is None else args.frames
    frames = panelcells.frames(spec, width, n, theme=th["dark"])
    print(json.dumps({"width": width, "per": per, "pane": pane, "frames": frames}, ensure_ascii=False))


PINS = os.path.join(ROOT, "plugin", "tests", "fixtures", "panel_pins.json")


def drawing_pins():
    """Each digest covers the three styles. Pin SVG including motion and a terminal still including text weight."""
    import hashlib
    from sampo import panelcells, panelqa
    k = kit()
    pins = {}
    for panel in k.sample_spec()["panels"]:
        drawings = pins[panel["kind"]] = {}
        for size, (w, h) in panelqa.sizes(panel).items():
            p = dict(panel, w=w, h=h)
            for scheme in panelqa.SCHEMES:
                svg, cells = [], []
                for style in k.STYLES_NAMES:
                    theme = k.theme(style, scheme)
                    svg.append(k.panel_svg(p, theme, 1, "pin"))
                    for cols in (80, 160):
                        rows, = panelcells.grid({"panels": [p]}, cols, theme=theme)
                        cells.append([[[*r, r.bold] for r in row] for row in rows])
                for key, data in (("svg", svg), ("cells", cells)):
                    raw = json.dumps(data, separators=(",", ":"), ensure_ascii=True).encode()
                    drawings[f"{size}/{scheme}/{key}"] = hashlib.sha256(raw).hexdigest()
    return {"version": k.KIT_VERSION, "kinds": pins}


def pin():
    """Require an explicit version advance before replacing a baseline in this source checkout."""
    from sampo import cli
    try:
        with open(PINS, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError) as e:
        raise cli.UsageError(f"cannot read panel pins: {e}") from None
    if not isinstance(old, dict) or type(old.get("version")) is not int or not isinstance(old.get("kinds"), dict):
        raise cli.UsageError("invalid panel pins")
    if old["version"] > kit().KIT_VERSION:
        raise cli.UsageError("the pins are newer than KIT_VERSION")
    fresh = drawing_pins()
    if old["version"] == kit().KIT_VERSION:
        a, b = old["kinds"], fresh["kinds"]
        changed = [k for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]
        if changed:
            raise cli.UsageError("changed or missing panel pins for " + ", ".join(changed) + ". Bump KIT_VERSION first")
        return "current"
    if os.path.realpath(PINS) != PINS or os.path.realpath(os.getcwd()) != os.path.realpath(ROOT):
        raise cli.UsageError("refresh panel pins at the root of this kit's source checkout")
    c.write_atomic(PINS, json.dumps(fresh, sort_keys=True, indent=2) + "\n")
    return "updated"


def cmd_panels(args):
    from sampo import cli, readme
    if getattr(args, "treatment", None) and (args.action in ("plan", "kinds", "sample") or getattr(args, "html", False)
                                             or getattr(args, "term", False)):
        raise cli.UsageError("--treatment lays over the SVG files of render and sheet: it does nothing with "
                             f"{args.action}, --html or --term")  # T-6855: refused rather than silently dropped
    k, root = kit(), os.path.abspath(args.root) if args.root else readme.repo_root()
    cells = getattr(args, "cells", False)
    if getattr(args, "still", False) and (args.action not in ("render", "sheet", "live") or cells or args.html or args.term
                                          or args.action == "live" and not args.out):
        raise cli.UsageError("--still draws the SVG files of render and sheet without motion: a page (--html) follows the "
                             "reader's own reduced-motion setting")
    if getattr(args, "frames", None) is not None and not cells:
        raise cli.UsageError("--frames requires --cells")
    if cells and (args.action not in ("render", "live") or args.html or args.term or args.feed is not None
                  or args.out or args.stats or args.treatment):
        raise cli.UsageError("--cells prints JSON for render or live and takes only --frames, --width and --style")
    if getattr(args, "live", False) and args.action != "qa":
        raise cli.UsageError("--live selects the Board for panels qa")
    if args.action == "pin":
        if (args.target or args.out or args.stats or args.term or args.html or args.feed is not None
                or args.width is not None or args.treatment or args.style or args.root):
            raise cli.UsageError("sampo panels pin uses the kit's own samples and fixture")
        state = pin()
        cli.out(args, {"version": k.KIT_VERSION, "pins": state}, f"Kit {k.KIT_VERSION} pins {state}")
        return None
    if args.action == "qa":
        from sampo import panelqa
        if (args.live and args.target or args.out or args.stats or args.term or args.html or args.feed is not None
                or args.width is not None or args.treatment or args.style):
            raise cli.UsageError("sampo panels qa [SPEC.json|--live] checks all sizes, styles and themes")
        try:
            spec = _board_spec(args) if args.live else load(args.target) if args.target else k.sample_spec()
            res = panelqa.check(spec)
        except ValueError as e:
            raise cli.UsageError(f"sampo panels qa: {e}") from None
        project = _qa_project(args)
        if project:
            c.log_event(project, "panel_qa", data={"checks": res["checks"], "faults": res["count"]})
        text = [f"{res['checks']} panel checks, {res['count']} faults"]
        for f in res["faults"]:
            text.append(" ".join(f"{name}={val}" for name, val in f.items()))
        cli.out(args, res, "\n".join(text))
        if res["count"]:
            raise SystemExit(1)
        return None
    if args.action == "live":
        # Preserve T-6411 source lists, feed polling and file exports.
        if args.target or args.stats or (args.out and args.out.lower().endswith(".json") and not args.html):
            if cells or args.html or args.term or args.width is not None or args.feed is not None or args.treatment:
                raise cli.UsageError("draw the Board with panels live without a source list, --stats or .json file")
            return cmd_live(args)
        try:
            spec = _board_spec(args)
        except ValueError as e:
            raise cli.UsageError(f"sampo panels live: {e}") from None
        if not (cells or args.out or args.html or args.term):
            if args.width is not None or args.feed is not None or args.treatment:
                raise cli.UsageError("choose --cells, --html, --term or --out DIR for drawing options")
            cli.out(args, spec, json.dumps(spec, indent=2, ensure_ascii=False))
            return None
        from argparse import Namespace
        args = Namespace(**{**vars(args), "action": "render", "target": spec})
    if args.action == "plan":
        return cmd_plan(args, os.path.abspath(args.target) if args.target else root)
    if args.action == "kinds":
        w = max(map(len, k.KINDS))
        cli.out(args, {n: v["brief"] for n, v in k.KINDS.items()},
                "\n".join(f"{n:<{w}}  {v['brief']}" for n, v in k.KINDS.items()))
        return None
    if args.action == "sample":
        text = json.dumps(k.sample_spec(args.style or "board"), indent=2, ensure_ascii=False)
        cli.out(args, json.loads(text), text)
        return None
    if not args.target:
        raise cli.UsageError(f"sampo panels {args.action} SPEC.json: {{name, style, panels: [{{kind, title, stat, foot, w, h, "
                             "data}]}}; sampo panels sample prints one")
    try:
        if args.action == "sheet":
            res = sheet(root, os.path.abspath(args.target), args.out or "panels-sheet", args.style, args.treatment,
                        still=getattr(args, "still", False))
            if res["failed"]:  # T-7406: as render does, nothing is written and the failing gates are named
                text = "\n".join([f"sampo panels sheet: nothing written, drawn in {res['source']} fails the works gates:"]
                                 + [f"  ✗ {x}" for x in res["failed"]]
                                 + ["  a sheet holds fewer panels than the spec: split it, or render the panels one by one"])
                cli.out(args, res, text)
                raise SystemExit(1)
            cli.out(args, res, f"sampo panels sheet: drawn in {res['source']}:\n" + "\n".join(f"  {p}" for p in res["files"]))
            return None
        if cells:
            return _cells(args, root)
        from sampo import panelhtml
        if panelhtml.dispatch(args, root):  # T-3734: --html (an animated page) and --term (drawn in the terminal)
            return None
        res = render(root, args.target, args.out, args.style, args.treatment, still=getattr(args, "still", False))
    except ValueError as e:
        raise cli.UsageError(f"sampo panels {args.action}: {e}") from None
    text = "\n".join([f"sampo panels render: {len(res['files'])} files, drawn in {res['source']}:"]
                     + [f"  {os.path.relpath(f, root)}" for f in res["files"]] + [f"  ✗ {x}" for x in res["failed"]]
                     + ["", "Paste into the README:", ""] + res["snippets"])
    cli.out(args, res, text)
    if res["failed"]:
        raise SystemExit(1)
    return None
