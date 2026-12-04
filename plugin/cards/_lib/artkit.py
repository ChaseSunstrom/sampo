"""T-4995 (a slice of T-3311): what the art cards share. An art card is a panel-* card (card.json, gen.py, check.py,
tests.json) whose slots are at most 8 typed values and whose gen.py draws one picture as STEM-dark.svg and
STEM-light.svg, coloured only from the design tokens (panelkit's styles: bg, panel, line, ink, muted, six accents).

gen.py: art_main(draw) checks the call's slots against the card's own card.json and writes the pair; draw(slots, T)
returns (body, defs, the keyframe names used, desc). Everything is drawn inside a clip to the 640x400 frame, so nothing paints past the viewBox.
Motion is CSS from the `motion` slot (a duration from an enum, or none); works judges the still frame only.

check.py: art_check() runs the source gates the card jail can judge itself, then renders both files through
sampo.works (the headless browser of `sampo works check`). Unrendered is never green: no browser on the box, or the
callcards jail (no socket, no read of Sampo's library), exits 1 with `environment: missing a render: not rendered`,
which callcards reports as status environment, not as the card's failure."""
import hashlib
import json
import math
import os
import random
import re
import sys
import xml.etree.ElementTree as ET

from panelkit import N, esc, rng, theme, validate

W, H = 640, 400
SIZE_CAP, SHAPES = 120_000, (2, 1500)  # works' card type: bytes, shapes
SVG_NS = "http://www.w3.org/2000/svg"
SHAPE_TAGS = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text", "use", "image"}
SKIP_GATES = {"motion", "unique"}  # T-3311 non-goals: no animation check beyond a still frame; a pair is one picture
KEYFRAMES = {
    "spin": "@keyframes spin{to{transform:rotate(360deg)}}",
    "spinr": "@keyframes spinr{to{transform:rotate(-360deg)}}",
    "drift": "@keyframes drift{to{transform:translateX(-640px)}}",  # a strip drawn twice, 640 apart, loops seamlessly
    "sweep": "@keyframes sweep{from{transform:translateX(-280px)}to{transform:translateX(640px)}}",
    "pulse": "@keyframes pulse{50%{opacity:.2}}",  # stepped per half: steps(N) applies between each keyframe pair
}


def fail(msg):
    sys.stderr.write(str(msg).rstrip() + "\n")
    sys.exit(1)


# ---------------------------------------------------------------- drawing helpers

def seq(slots, *keys):
    """A deterministic number stream for these slots: the same slots draw the same picture, byte for byte."""
    return rng(":".join(str(slots[k]) for k in keys)).__next__


def smooth(pts, close=None):
    """A Catmull-Rom curve through pts as an SVG path; close=(y) runs it down to y at both ends and shuts it."""
    if len(pts) < 2:
        return ""
    d = [f"M{N(pts[0][0])} {N(pts[0][1])}"]
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{N(c1[0])} {N(c1[1])} {N(c2[0])} {N(c2[1])} {N(p2[0])} {N(p2[1])}")
    if close is not None:
        d.append(f"L{N(pts[-1][0])} {N(close)}L{N(pts[0][0])} {N(close)}Z")
    return "".join(d)


def poly(pts, close=None):
    """Straight segments through pts (a ridge's jagged line); close as smooth's."""
    d = "M" + "L".join(f"{N(x)} {N(y)}" for x, y in pts)
    return d + (f"L{N(pts[-1][0])} {N(close)}L{N(pts[0][0])} {N(close)}Z" if close is not None else "")


def attrs(**kw):
    """name="value" pairs, None left out, trailing underscores and inner underscores as SVG's dashes."""
    return "".join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in kw.items() if v is not None)


def el(tag, extra="", **kw):
    """An empty element; extra is raw attribute text appended as is (anim()'s class and style)."""
    return f"<{tag}{attrs(**kw)}{extra}/>"


def anim(cls, motion, factor=1.0, origin=None, delay=0.0):
    """class and style attributes that run keyframes `cls` at motion x factor, or nothing for a still picture."""
    if motion == "none":
        return ""
    style = []
    if origin:
        style.append(f"transform-origin:{N(origin[0])}px {N(origin[1])}px")
    if factor != 1.0:
        style.append(f"animation-duration:{N(seconds(motion) * factor)}s")
    if delay:
        style.append(f"animation-delay:-{N(delay)}s")
    return f' class="{cls}"' + (f' style="{";".join(style)}"' if style else "")


def seconds(motion):
    return float(motion.rstrip("s"))


def css(motion, used):
    """The stylesheet for the keyframes used, each looping forever at the slot's duration; reduced motion stops all."""
    if motion == "none" or not used:
        return ""
    # everything changes in fine steps, never on every frame: under load Chromium re-rasters a whole SVG-as-image for
    # each frame anything in it moves, and starves the screenshot past works' 30 s (measured: drift 6 ribbons 55 s and
    # a timeout linear, 8.6 s in steps(320), steps(160) halves it again; a mountain day with an eased halo pulse timed out); a 4 px or half-degree
    # step still reads as a glide
    timing = {"pulse": "steps(16)", "spin": "steps(720)", "spinr": "steps(720)"}
    rules = [f".{k}{{animation:{k} {motion} {timing.get(k, 'steps(160)')} infinite}}" for k in sorted(used)]
    return "".join(rules + [KEYFRAMES[k] for k in sorted(used)]) + \
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def glow(gid, colour, cx, cy, r, op):
    """A radial glow: colour at op in the middle, gone at the rim (a local url(#id): it reaches nothing)."""
    return (f'<radialGradient id="{gid}" cx="{N(cx)}" cy="{N(cy)}" r="{N(r)}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{colour}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>')


def ramp(gid, stops, x2=0, y2=1, frame=False):
    """A linear gradient, top to bottom by default: stops [(offset, colour[, opacity])]. frame: (0,0)-(x2,y2) are
    picture coordinates, so every shape that uses it shares one ramp across the frame."""
    units = ' gradientUnits="userSpaceOnUse"' if frame else ""
    return (f'<linearGradient id="{gid}"{units} x1="0" y1="0" x2="{N(x2)}" y2="{N(y2)}">'
            + "".join(f'<stop offset="{N(st[0])}" stop-color="{st[1]}"'
                      + (f' stop-opacity="{N(st[2])}"' if len(st) > 2 else "") + "/>" for st in stops)
            + "</linearGradient>")


# ---------------------------------------------------------------- procedural engine (T-6515)
# Five generators, each one picture from a seed taken from its subject's own text: the same subject and density draw
# the same bytes, another subject draws another picture, and nothing is a fixed template with a value swapped in.
# Every colour is a theme token (T.a(i) for the accents, the line and ink), so a dark and a light scheme are one design.

ENGINE_KINDS = ("flow", "terrain", "lsystem", "voronoi", "particles", "isometric", "mechanism")
LSYSTEM_CHARS = 2600  # the rewritten string's cap: a rule is applied only while its next string stays this short


def subject_seed(subject):
    """A 63-bit seed from a subject's text (case and spacing ignored): the same subject, the same picture."""
    norm = " ".join(str(subject).lower().split())
    if not norm:
        raise ValueError("a subject is text")
    return int.from_bytes(hashlib.sha256(norm.encode("utf-8")).digest()[:8], "big") >> 1


class _Noise:
    """Smooth value noise on a seeded lattice: noise(x, y) in [0, 1), the same for the same seed everywhere."""

    def __init__(self, rnd):
        self.table = [rnd.random() for _ in range(256)]

    def __call__(self, x, y):
        xi, yi = math.floor(x), math.floor(y)
        fx, fy = x - xi, y - yi
        u, v = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

        def h(i, j):
            return self.table[((i * 73856093) ^ (j * 19349663)) & 255]
        top = h(xi, yi) + (h(xi + 1, yi) - h(xi, yi)) * u
        bottom = h(xi, yi + 1) + (h(xi + 1, yi + 1) - h(xi, yi + 1)) * u
        return top + (bottom - top) * v


def _check_density(density):
    if not isinstance(density, int) or isinstance(density, bool) or not 1 <= density <= 9:
        raise ValueError("density is a whole number from 1 to 9")


def _flow(rnd, W, H, T, n):
    """Streamlines through a noise-driven angle field: each line starts at a random point and follows the field."""
    noise, scale = _Noise(rnd), 0.008 + 0.006 * rnd.random()
    out = []
    for i in range(10 + 4 * n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        pts = [(x, y)]
        for _ in range(40):
            a = noise(x * scale, y * scale) * 4 * math.pi
            x, y = x + 2.2 * math.cos(a), y + 2.2 * math.sin(a)
            if not (0 <= x <= W and 0 <= y <= H):
                break
            pts.append((x, y))
        if len(pts) > 2:
            out.append(f'<path d="{smooth(pts)}" fill="none" stroke="{T.a(i)}" stroke-width="1" opacity=".75"/>')
    return out


def _terrain(rnd, W, H, T, n):
    """Stacked ridgelines, far to near: each ridge is a noise profile that fills down to the frame's foot."""
    noise, rows, amp = _Noise(rnd), 8 + 2 * n, H * 0.22
    out = []
    for r in range(rows):
        base = H * (0.25 + 0.7 * r / max(1, rows - 1)) - amp * 0.5
        pts = [(x, base - amp * noise(x * 0.02, r * 0.61)) for x in [W * k / 24 for k in range(25)]]
        out.append(f'<path d="{smooth(pts, close=H)}" fill="{T.bg}" stroke="{T.a(r)}" stroke-width="1.2"/>')
    return out


_RULES = ("F[+F]F[-F]F", "FF-[-F+F]+[+F-F]", "F+F-F[+F]F")  # three branching rules; the seed picks one


def _lsystem(rnd, W, H, T, n):
    """A branching L-system: F rewritten by the seed's rule, drawn by a turtle and fitted into the frame."""
    rule, s = _RULES[rnd.randrange(len(_RULES))], "F"
    depth = 0
    cap = LSYSTEM_CHARS * n / 9  # density scales how far the rule is applied: 1 is sparse, 9 the full string
    while depth < 6 and len(s) * len(rule) <= cap:
        s, depth = "".join(rule if ch == "F" else ch for ch in s), depth + 1
    x, y, a, stack, segs = 0.0, 0.0, -math.pi / 2, [], []
    turn = math.radians(25 + 10 * rnd.random())
    for ch in s:
        if ch == "F":
            nx, ny = x + math.cos(a), y + math.sin(a)
            segs.append(((x, y), (nx, ny)))
            x, y = nx, ny
        elif ch == "+":
            a += turn
        elif ch == "-":
            a -= turn
        elif ch == "[":
            stack.append((x, y, a))
        elif ch == "]" and stack:
            x, y, a = stack.pop()
    if not segs:
        return []
    xs = [p for seg in segs for p in (seg[0][0], seg[1][0])]
    ys = [p for seg in segs for p in (seg[0][1], seg[1][1])]
    k = min((W * 0.9) / max(1e-9, max(xs) - min(xs)), (H * 0.9) / max(1e-9, max(ys) - min(ys)))
    ox, oy = W / 2 - k * (max(xs) + min(xs)) / 2, H / 2 - k * (max(ys) + min(ys)) / 2
    d = "".join(f"M{N(ox + k * p[0][0])} {N(oy + k * p[0][1])}L{N(ox + k * p[1][0])} {N(oy + k * p[1][1])}"
                for p in segs)
    return [f'<path d="{d}" fill="none" stroke="{T.a(0)}" stroke-width="1" opacity=".85"/>']


def _voronoi(rnd, W, H, T, n):
    """Nearest-site cells on a coarse grid, runs of one colour merged into one rect; a dot marks each site."""
    sites = [(rnd.uniform(0, W), rnd.uniform(0, H), i) for i in range(6 + 3 * n)]
    cell = 20.0
    cols, rows = int(W // cell), int(H // cell)
    out = []
    for j in range(rows):
        cy = (j + 0.5) * cell
        run, start = None, 0
        for i in range(cols + 1):
            owner = None
            if i < cols:
                cx = (i + 0.5) * cell
                owner = min(sites, key=lambda s: (s[0] - cx) ** 2 + (s[1] - cy) ** 2)[2]
            if owner != run:
                if run is not None:
                    out.append(f'<rect x="{N(start * cell)}" y="{N(j * cell)}" width="{N((i - start) * cell)}" '
                               f'height="{N(cell)}" fill="{T.a(run)}" opacity=".8"/>')
                run, start = owner, i
    out += [f'<circle cx="{N(x)}" cy="{N(y)}" r="2.5" fill="{T.ink}"/>' for x, y, _ in sites]
    return out


def _particles(rnd, W, H, T, n):
    """Short trails that start at random points and bend with a noise field, each one thinner and fainter."""
    noise, scale = _Noise(rnd), 0.01 + 0.008 * rnd.random()
    out = []
    for i in range(30 + 10 * n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        pts = [(x, y)]
        for _ in range(12):
            a = noise(x * scale, y * scale) * 2 * math.pi
            x, y = x + 4 * math.cos(a), y + 4 * math.sin(a)
            pts.append((x, y))
        out.append(f'<path d="{smooth(pts)}" fill="none" stroke="{T.a(i)}" stroke-width="{N(0.6 + rnd.random())}" '
                   f'opacity="{N(0.35 + 0.5 * rnd.random())}"/>')
    return out


def _isometric(rnd, W, H, T, n):
    """An isometric block scene: a grid of extruded columns, heights from noise, painted back to front, fitted to the frame."""
    noise, g, c30 = _Noise(rnd), 4 + n // 2, math.cos(math.pi / 6)
    cols = []
    for i in range(g):
        for j in range(g):
            z = 0.5 + 2.5 * noise(i * 0.9, j * 0.9)  # column height, in tile units
            cols.append((i, j, z))
    cols.sort(key=lambda c: c[0] + c[1])  # back to front: a column never paints over one in front of it

    def corners(i, j, z):  # the tile's diamond, lifted by z: top (A, B, C, D) and the foot (same order)
        cx, cy = (i - j) * c30, (i + j) * 0.5
        top = [(cx, cy - z), (cx + c30, cy + 0.5 - z), (cx, cy + 1 - z), (cx - c30, cy + 0.5 - z)]
        foot = [(cx, cy), (cx + c30, cy + 0.5), (cx, cy + 1), (cx - c30, cy + 0.5)]
        return top, foot

    xs, ys = [], []
    for i, j, z in cols:
        top, foot = corners(i, j, z)
        for x, y in top + foot:
            xs.append(x)
            ys.append(y)
    k = min((W * 0.9) / max(1e-9, max(xs) - min(xs)), (H * 0.9) / max(1e-9, max(ys) - min(ys)))
    ox, oy = W / 2 - k * (max(xs) + min(xs)) / 2, H / 2 - k * (max(ys) + min(ys)) / 2

    def pts(ps):
        return " ".join(f"{N(ox + k * x)},{N(oy + k * y)}" for x, y in ps)
    out = []
    for i, j, z in cols:
        top, foot = corners(i, j, z)
        left = [top[3], top[2], foot[2], foot[3]]
        right = [top[2], top[1], foot[1], foot[2]]
        out.append(f'<polygon points="{pts(left)}" fill="{T.ink}" opacity=".16" stroke="{T.line}" stroke-width=".6"/>')
        out.append(f'<polygon points="{pts(right)}" fill="{T.ink}" opacity=".3" stroke="{T.line}" stroke-width=".6"/>')
        out.append(f'<polygon points="{pts(top)}" fill="{T.a(i + j)}" opacity=".75" stroke="{T.line}" stroke-width=".6"/>')
    return out


def _mechanism(rnd, W, H, T, n):
    """An illustrated mechanism: a train of gears on one row, the last crank driving a slider along a guide, with pivots."""
    count, y = 2 + n // 3, H * 0.5  # 2 to 5 gears
    base = min(H * 0.16, W * 0.45 / (2 * (count - 1)))  # the train spans about half the frame, whatever its size
    gears, x = [], None
    for g in range(count):
        r = base * (0.85 + 0.3 * rnd.random())
        x = W * 0.04 + r if x is None else x + gears[-1][2] + r  # meshing gears: centres one pitch radius apart
        gears.append((x, y + H * 0.06 * (rnd.random() - 0.5), r, max(8, int(r // 4)), rnd.random() * math.pi))
    out = []
    for g, (cx, cy, r, teeth, phase) in enumerate(gears):
        pts = [(cx + (r if t % 2 == 0 else r * 0.82) * math.cos(phase + t * math.pi / teeth),
                cy + (r if t % 2 == 0 else r * 0.82) * math.sin(phase + t * math.pi / teeth)) for t in range(teeth * 2)]
        out.append(f'<path d="{poly(pts, close=None)}Z" fill="{T.bg}" stroke="{T.a(g)}" stroke-width="1.2"/>')
        out.append(f'<circle cx="{N(cx)}" cy="{N(cy)}" r="{N(r * 0.22)}" fill="{T.ink}" opacity=".7"/>')
    gx, gy, gr, _, _ = gears[-1]
    a, rod = rnd.random() * 2 * math.pi, W * 0.22  # the crank pin sits on the last gear; the rod is a fixed length
    px, py = gx + 0.6 * gr * math.cos(a), gy + 0.6 * gr * math.sin(a)
    sx = px + math.sqrt(max(0.0, rod * rod - (py - gy) ** 2))  # the slider meets the rod on the crank's own row
    out.append(f'<line x1="{N(gx + gr)}" y1="{N(gy)}" x2="{N(W * 0.97)}" y2="{N(gy)}" stroke="{T.line}" '
               f'stroke-width=".8" stroke-dasharray="3 3"/>')
    out.append(f'<line x1="{N(px)}" y1="{N(py)}" x2="{N(sx)}" y2="{N(gy)}" stroke="{T.ink}" stroke-width="2"/>')
    out.append(f'<rect x="{N(sx - 9)}" y="{N(gy - 6)}" width="18" height="12" rx="2" fill="{T.panel}" stroke="{T.a(0)}"/>')
    out.append(f'<circle cx="{N(px)}" cy="{N(py)}" r="3" fill="{T.a(1)}"/>')
    return out


_GEN = {"flow": _flow, "terrain": _terrain, "lsystem": _lsystem, "voronoi": _voronoi, "particles": _particles,
        "isometric": _isometric, "mechanism": _mechanism}


def engine_body(kind, subject, T, W=W, H=H, density=5):
    """(body, desc): one engine picture inside the frame, drawn from subject; ValueError on a kind or density not listed."""
    if kind not in _GEN:
        raise ValueError(f"an engine kind is one of {', '.join(ENGINE_KINDS)}, not {kind!r}")
    _check_density(density)
    rnd = random.Random(subject_seed(subject))
    body = "".join(_GEN[kind](rnd, W, H, T, density))
    return body, f"{kind} drawn from {' '.join(str(subject).split())}"


def document(slots, T, body, defs, style, desc):
    """The whole picture: role=img with a title and desc, the token ground, the art clipped to the frame."""
    ident = "art"
    return (f'<svg xmlns="{SVG_NS}" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-labelledby="{ident}-t {ident}-d"><title id="{ident}-t">{esc(slots["title"])}</title>'
            f'<desc id="{ident}-d">{esc(desc)}</desc>' + (f"<style>{style}</style>" if style else "")
            + f'<defs>{defs}<clipPath id="{ident}-frame"><rect width="{W}" height="{H}"/></clipPath></defs>'
            f'<rect width="{W}" height="{H}" fill="{T.bg}"/><g clip-path="url(#{ident}-frame)">{body}</g></svg>\n')


# ---------------------------------------------------------------- gen.py

def _card(here):
    with open(os.path.join(here, "card.json"), encoding="utf-8") as f:
        return json.load(f)


def art_main(draw):
    """gen.py: the slots checked against card.json (each error names its slot), defaults filled, then the pair."""
    here = os.path.dirname(os.path.abspath(sys.argv[0]))
    schema = _card(here)["inputs"]
    payload = json.load(sys.stdin)
    inp = payload.get("inputs")
    errs = []
    validate(inp, schema, "inputs", errs)
    if not errs and (os.path.isabs(inp["out"]) or ".." in inp["out"].replace("\\", "/").split("/")):
        errs.append(f"inputs.out {inp['out'][:60]!r} must be a new path inside the project")  # callcards' newpath
    if errs:
        fail("; ".join(errs[:4]))
    slots = {k: s["default"] for k, s in schema["properties"].items() if "default" in s}
    slots.update(inp)
    import variety  # here, not at the top: variety imports this module (T-6518)
    subject = slots.get("subject") or slots["title"]
    picks = variety.clean(payload.get("recent"))  # the runner's picks from the repo's memory; none outside a call
    slots["style"] = variety.style_for(subject, picks, inp.get("style"), slots["style"])  # a named style is kept
    kind = variety.pick(subject, picks)["kind"] if slots.get("composition") == "engine" else \
        slots.get("composition") or os.path.basename(here)
    slots["pick"] = {"kind": kind, "style": slots["style"], "density": slots.get("density", slots.get("layers", 0))}
    os.makedirs(os.path.dirname(slots["out"]) or ".", exist_ok=True)
    for scheme in ("dark", "light"):
        T = theme(slots["style"], scheme)
        body, defs, used, desc = draw(slots, T)
        text = document(slots, T, body, defs, css(slots["motion"], used), desc)
        with open(f"{slots['out']}-{scheme}.svg", "w", encoding="utf-8") as f:
            f.write(text)
    print(json.dumps({"pick": slots["pick"]}))  # the runner remembers it (callcards, T-6518)


# ---------------------------------------------------------------- check.py

def source_problems(data):
    """[problems] the jail can see in one file by its source alone: well formed, a viewBox, labelled, not too big or
    bare, and safe (nothing that runs, loads or reaches out). works re-checks all of it, and the palette, rendered."""
    if len(data) > SIZE_CAP:
        return [f"size: {len(data)} bytes, over {SIZE_CAP}"]
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        return [f"xml: not well-formed ({e})"]
    if root.tag != f"{{{SVG_NS}}}svg" or len((root.get("viewBox") or "").split()) != 4:
        return ["xml: no svg root with a viewBox"]
    bad, tags = [], [e.tag.rsplit("}", 1)[-1] for e in root.iter()]
    for e in root.iter():
        tag = e.tag.rsplit("}", 1)[-1]
        if tag in ("script", "foreignObject", "image", "iframe"):
            bad.append(f"not safe: a {tag} element")
        if tag == "style" and re.search(r"@import|url\(\s*['\"]?\s*(?!#)|\\\\|image(-set)?\s*\(", e.text or "", re.I):
            bad.append("not safe: a style that reaches out")
        for k, v in e.attrib.items():
            name = k.rsplit("}", 1)[-1]
            if name.lower().startswith("on"):
                bad.append(f"not safe: {tag} has a {name} handler")
            elif name == "href" and not v.strip().startswith("#"):
                bad.append(f"not safe: {tag} links outside itself")
            elif re.search(r"url\(\s*['\"]?\s*(?!#)", v, re.I):
                bad.append(f"not safe: {tag}.{name} reaches out")
    if root.get("role") != "img" or "title" not in tags or "desc" not in tags:
        bad.append("labels: no role=img, title and desc")
    shapes = sum(t in SHAPE_TAGS for t in tags)
    if not SHAPES[0] <= shapes <= SHAPES[1]:
        bad.append(f"shapes: {shapes}, outside {SHAPES[0]}-{SHAPES[1]}")
    return bad[:5]


def _works():
    """(works, shot, None) from Sampo's own library beside this one, or (None, None, why): the card jail reads only
    the card, this folder and the scratch copy."""
    lib = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
    if lib not in sys.path:
        sys.path.append(lib)
    try:
        from sampo import shot, works
    except Exception as e:  # a jail's refusal surfaces as any of several errors; each one means no render here
        return None, None, f"sampo.works can't load here ({type(e).__name__}): the card jail reads only the card"
    return works, shot, None


def unrendered(paths, why):
    fail("environment: missing a render: these cards cannot deliver output inside the card jail yet (the pair is "
         f"discarded, nothing is applied); not rendered, {' and '.join(paths)}: {why}")


def art_check():
    """check.py: both files exist and pass the source gates, then render through works and pass every gate it judges
    on the still frame (motion and unique aside: T-3311's non-goals). Prints one line per file when green."""
    inp = json.load(sys.stdin)
    stem = inp["inputs"]["out"]
    paths = [f"{stem}-{s}.svg" for s in ("dark", "light")]
    datas = []
    for p in paths:
        if not os.path.isfile(p):
            fail(f"{p} wasn't written")
        with open(p, "rb") as f:
            datas.append(f.read())
    for p, data in zip(paths, datas):
        bad = source_problems(data)
        if bad:
            fail(f"{p}: " + "; ".join(bad))
    works, shot, why = _works()
    if works is None:
        unrendered(paths, why)
    ws = []
    for p, data in zip(paths, datas):
        w = works.inspect(data, "card")
        w["path"] = p
        bad = [f"{g['gate']}: {g['got']} ({g['bar']})" for g in w["gates"] if g["ok"] is False]
        if bad:
            fail(f"{p}: " + "; ".join(bad))
        ws.append(w)
    browser, why = shot.find_browser("art check")
    if not browser:
        unrendered(paths, why)
    try:
        with shot.killable():
            works._render_all(browser, ws, None)
    except Exception as e:  # the browser, not the work: _render_all already charges a work that hangs it
        unrendered(paths, f"the render broke ({type(e).__name__}: {str(e)[:200]})")
    lines = []
    for w in ws:
        bad = [f"{g['gate']}: {g['got']} ({g['bar']})" for g in w["gates"]
               if g["ok"] is False and g["gate"] not in SKIP_GATES]
        if bad:
            fail(f"{w['path']}: " + "; ".join(bad))
        if not w.get("rendered"):
            unrendered([w["path"]], w.get("error") or "the browser rendered nothing")
        seen = ", ".join(f"{g['gate']} {g['got']}" for g in w["gates"] if g["ok"] is not None
                         and g["gate"] not in SKIP_GATES)
        lines.append(f"{w['path']}: rendered, passed ({seen})")
    print("\n".join(lines))
