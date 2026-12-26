"""fm marks (T-1555): a project's marks, offline and stdlib only.

    fm marks icons [--out DIR] [--stroke W]   each icon as NAME.svg, and icons.svg holding them all as <symbol>s
    fm marks empty [--out DIR] [--stroke W]   empty-state illustrations built from the same icons
    fm marks wordmark NAME [--out FILE]       the name set beside a monogram tile, in a hue drawn from the name
    fm marks fonts [--subset FONT --text TEXT --out FILE]   the font shelf: vetted pairings against the families
                                              installed here (fc-list), and a subset for self-hosting (fontTools)

Every icon is drawn on one 24-unit grid, 2 units in from each edge, as stroked paths only: one stroke width, round
caps and joins, no fill, currentColor, so the set is consistent by construction and takes its colour from the page.
Nothing is fetched or installed: fc-list and fontTools are used when present and said to be missing when not."""
import colorsys
import hashlib
import html
import math
import os
import random
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

GRID = 24
ICONS = {  # paths on the 24 grid, 2 in from each edge
    "home": "M3 11L12 3l9 8M5 9.5V21h5v-6h4v6h5V9.5",
    "search": "M10.5 4a6.5 6.5 0 1 1 0 13a6.5 6.5 0 1 1 0-13zM15.5 15.5L21 21",
    "settings": "M4 6h9M17 6h3M15 4v4M4 12h3M11 12h9M9 10v4M4 18h11M19 18h1M17 16v4",  # sliders
    "user": "M12 4a4 4 0 1 1 0 8a4 4 0 1 1 0-8zM4 21c0-4.4 3.6-7 8-7s8 2.6 8 7",
    "check": "M4 12.5l5 5L20 6.5",
    "close": "M5 5l14 14M19 5L5 19",
    "plus": "M12 4v16M4 12h16",
    "minus": "M4 12h16",
    "arrow-left": "M20 12H4M10 6l-6 6l6 6",
    "arrow-right": "M4 12h16M14 6l6 6l-6 6",
    "menu": "M3 6h18M3 12h18M3 18h18",
    "trash": "M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6M14 11v6",
    "edit": "M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4",
    "download": "M12 3v12M7 10l5 5l5-5M4 21h16",
    "upload": "M12 21V9M7 14l5-5l5 5M4 3h16",
    "info": "M12 3a9 9 0 1 1 0 18a9 9 0 1 1 0-18zM12 11v6M12 7.5v.5",
    "warning": "M12 3l10 18H2zM12 10v5M12 18v.5",
    "inbox": "M3 13l3-8h12l3 8v7H3zM3 13h5l1 3h6l1-3h5",
    "cloud-off": "M3 3l18 18M7 18h10a4 4 0 0 0 1.5-7.7A6 6 0 0 0 8 8.2M5.6 10.6A4 4 0 0 0 7 18",
}
LINE = 36  # characters of an empty state's line that fit its 240 width at 12px
EMPTY = {  # name: (icon, title, the one line under it, at most LINE characters)
    "no-results": ("search", "Nothing matches", "Try fewer words or another spelling."),
    "empty-inbox": ("inbox", "All clear", "New items will show up here."),
    "offline": ("cloud-off", "You're offline", "Changes sync when you're back."),
    "all-done": ("check", "All done", "Nothing is left to do."),
}
PAIRINGS = [  # (heading, body, why): vetted pairings, each free to self-host
    ("Inter", "Source Serif 4", "a UI sans with a reading serif for long text"),
    ("IBM Plex Sans", "IBM Plex Serif", "one superfamily: matched metrics, a technical voice"),
    ("Noto Sans", "Noto Serif", "every script, so nothing falls back mid-sentence"),
    ("Source Sans 3", "Source Serif 4", "Adobe's matched pair: calm and legible"),
    ("Work Sans", "Lora", "a friendly grotesque over a brushed serif"),
    ("Space Grotesk", "Space Mono", "a technical display with its own mono"),
    ("Fira Sans", "Fira Mono", "a humanist sans and its code face"),
    ("Adwaita Sans", "Adwaita Mono", "GNOME's own pair, already on many Linux desktops"),
]
_attrs = 'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"'


def icon_svg(name, stroke=2.0, size=GRID):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {GRID} {GRID}" '
            f'{_attrs} stroke-width="{stroke:g}" aria-hidden="true"><path d="{ICONS[name]}"/></svg>\n')


def sprite(stroke=2.0):
    """All the icons as <symbol>s in one file: <svg><use href="icons.svg#home"/></svg> draws one."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n'
            + "".join(f'<symbol id="{n}" viewBox="0 0 {GRID} {GRID}" {_attrs} stroke-width="{stroke:g}">'
                      f'<path d="{d}"/></symbol>\n' for n, d in ICONS.items()) + "</svg>\n")


def empty_svg(name, stroke=2.0):
    """One empty state, 240x180: its icon three times its size on a soft disc (the stroke scaled back, so it matches
    the icons'), a title and one line, in currentColor."""
    icon, title, line = EMPTY[name]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="180" viewBox="0 0 240 180" role="img" '
            f'aria-label="{html.escape(title)}"><circle cx="120" cy="66" r="50" fill="currentColor" opacity=".08"/>'
            f'<g transform="translate(84 30) scale(3)" {_attrs} stroke-width="{stroke / 3:g}"><path d="{ICONS[icon]}"/>'
            f'</g><text x="120" y="146" text-anchor="middle" font-family="system-ui, sans-serif" font-size="16" '
            f'font-weight="600" fill="currentColor">{html.escape(title)}</text><text x="120" y="168" '
            f'text-anchor="middle" font-family="system-ui, sans-serif" font-size="12" fill="currentColor" '
            f'opacity=".7">{html.escape(line)}</text></svg>\n')


def wordmark(name):
    """The project's wordmark: a monogram tile and the name, both in one hue drawn from the name (the same name, the
    same mark), set in the system's UI face."""
    name = " ".join(str(name).split())[:40] or "Untitled"
    hue = sum(map(ord, name)) * 47 % 360
    width = 96 + 25 * len(name)
    first = html.escape(name[0].upper())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="72" viewBox="0 0 {width} 72" role="img" '
            f'aria-label="{html.escape(name)}"><rect x="4" y="4" width="64" height="64" rx="16" '
            f'fill="hsl({hue} 55% 42%)"/><text x="36" y="50" text-anchor="middle" font-family="system-ui, sans-serif" '
            f'font-size="38" font-weight="700" fill="#ffffff">{first}</text><text x="84" y="50" '
            f'font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif" font-size="40" font-weight="700" '
            f'letter-spacing="-0.5" fill="hsl({hue} 45% 22%)">{html.escape(name)}</text></svg>\n')


MARK_KINDS = ("monogram", "geometric", "pixel", "emblem", "wordmark", "glyph")
PAGES = {"light": "#ffffff", "dark": "#0b0d12"}  # the page a mark stands on in each theme
MONO = "#6b7280"  # one colour that clears 3:1 on both pages (3.98:1 dark, 4.8:1 light): the mono mark's ink
TARGET_LUM = 0.195  # a mark's own colour: between the two pages' floors, and white reads on it at 4.3:1
MARK = 48  # the seeded marks' grid
SHAPES = ("path", "rect", "circle", "ellipse", "polygon", "line", "text")
HEX = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")
DROP_AT_FAVICON = "drop"  # data-favicon: this element is not drawn at favicon size (a wordmark's name)
_XML_BAD = re.compile("[^\t\n\r\x20-퟿-�\U00010000-\U0010ffff]")  # what XML 1.0 forbids in text


def _hash(*parts):
    return int.from_bytes(hashlib.sha256("|".join(parts).encode("utf-8")).digest()[:8], "big")


def _lum(colour):
    """WCAG relative luminance of a hex colour."""
    h = colour[1:]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def _ratio(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _hue_colour(name):
    """The name's own colour: its hue, at the lightness whose luminance is TARGET_LUM."""
    hue = _hash("hue", name.lower()) % 360 / 360
    options = []
    for step in range(20, 81):
        r, g, b = colorsys.hls_to_rgb(hue, step / 100, 0.55)
        options.append("#%02x%02x%02x" % tuple(round(c * 255) for c in (r, g, b)))
    return min(options, key=lambda c: abs(_lum(c) - TARGET_LUM))


def _pick(options, family, rng):
    """One of options, starting at the meaning's family index, so the meaning steers every kind; the seed picks within two."""
    return options[(family + rng.randrange(2)) % len(options)]


def seeded_mark(name, meaning="", seed=0, kind=None):
    """One mark from a name and what it means: the name gives the colour and the letter, the meaning gives the shape
    family and, with the name and seed, the variant (the same inputs give the same mark). kind is one of MARK_KINDS,
    or None to let the seed choose."""
    name = " ".join(_XML_BAD.sub("", str(name)).split())[:40] or "Untitled"
    meaning = " ".join(str(meaning).split())[:200].lower()
    rng = random.Random(f"mark|{kind}|{name.lower()}|{seed}")  # T-11714: the meaning steers only through its family
    if kind is None:
        kind = rng.choice(MARK_KINDS)
    if kind not in MARK_KINDS:
        raise ValueError(f"kind {kind!r} is not one of {MARK_KINDS}")
    colour = _hue_colour(name)
    letter = html.escape(name[0].upper())
    family = _hash("meaning", meaning) % 3
    if kind == "monogram":
        body = (f'<rect data-role="ground" x="4" y="4" width="40" height="40" rx="{_pick([4, 10, 16, 20], family, rng)}" '
                f'fill="{colour}"/><text data-on="ground" x="24" y="33" text-anchor="middle" '
                f'font-family="system-ui, sans-serif" font-size="24" font-weight="{_pick([600, 700, 800], family, rng)}" '
                f'fill="#ffffff">{letter}</text>')
    elif kind == "geometric":
        order = ["circle", "rect", "polygon"][family:] + ["circle", "rect", "polygon"][:family]
        body = ""
        for shape in order[:2 + rng.randrange(2)]:
            x, y = rng.randrange(8, 22), rng.randrange(8, 22)  # origins near the middle: the mass sits centred
            if shape == "circle":
                body += f'<circle cx="{x + 8}" cy="{y + 8}" r="{rng.randrange(6, 12)}" fill="{colour}"/>'
            elif shape == "rect":
                body += f'<rect x="{x}" y="{y}" width="{rng.randrange(10, 18)}" height="{rng.randrange(10, 18)}" ' \
                        f'fill="{colour}"/>'
            else:
                body += f'<path d="M{x} {y + 16}L{x + 9} {y}L{x + 18} {y + 16}Z" fill="{colour}"/>'
    elif kind == "pixel":  # a symmetric 6 by 6 grid of 8-unit pixels, one path, with enough of them to read
        cells = set()
        density = (0.4, 0.5, 0.6)[family]
        for _ in range(50):
            cells = {(c, r) for r in range(6) for c in range(3) if rng.random() < density}
            if len(cells) >= 8:
                break
        drawn = sorted(cells | {(5 - c, r) for c, r in cells})
        d = "".join(f"M{c * 8} {r * 8}L{c * 8 + 8} {r * 8}L{c * 8 + 8} {r * 8 + 8}L{c * 8} {r * 8 + 8}Z"
                    for c, r in drawn)
        body = f'<path d="{d}" fill="{colour}"/>'
    elif kind == "emblem":  # a ground disc with a white glyph on it
        glyph = _pick(['<path d="M24 14L34 33L14 33Z"', '<rect x="15" y="15" width="18" height="18"',
                       '<circle cx="24" cy="24" r="9"'], family, rng)
        body = (f'<circle data-role="ground" cx="24" cy="24" r="22" fill="{colour}"/>'
                f'{glyph} data-on="ground" fill="#ffffff"/>')
    elif kind == "wordmark":  # a tile with its letter, and the name beside it (dropped at favicon size)
        width = 56 + 16 * len(name) + 8  # the name at 26px bold is about 0.6em a letter; 16 a letter leaves room
        body = (f'<rect data-role="ground" x="2" y="2" width="44" height="44" rx="{_pick([6, 12, 16], family, rng)}" '
                f'fill="{colour}"/><text data-on="ground" x="24" y="33" text-anchor="middle" '
                f'font-family="system-ui, sans-serif" font-size="24" font-weight="700" fill="#ffffff">{letter}</text>'
                f'<text data-favicon="{DROP_AT_FAVICON}" x="56" y="34" font-family="system-ui, sans-serif" '
                f'font-size="26" font-weight="700" fill="{colour}">{html.escape(name)}</text>')
        return _wrap(width, body, name)
    else:  # glyph: one abstract stroke, round-capped; the meaning's family picks a quadratic or a cubic curve
        xs = [rng.randrange(8, 40) for _ in range(6)]
        end = (rng.randrange(8, 40), rng.randrange(8, 40))
        curve = f"Q{xs[2]} {xs[3]}" if family == 1 else f"C{xs[2]} {xs[3]} {xs[4]} {xs[5]}"
        body = (f'<path d="M{xs[0]} {xs[1]}{curve} {end[0]} {end[1]}" fill="none" '
                f'stroke="{colour}" stroke-width="{(3.5, 4.0, 4.5)[family]}" stroke-linecap="round"/>')
    return _wrap(MARK, body, name)


def _wrap(width, body, name):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{MARK}" viewBox="0 0 {width} {MARK}" '
            f'role="img" aria-label="{html.escape(name)}">{body}</svg>\n')


def to_mono(svg):
    """The mark in one colour: every drawn colour becomes MONO, and what is data-on the ground becomes white."""
    def tag(m):
        text = m.group(0)
        target = "#ffffff" if 'data-on="ground"' in text else MONO
        return re.sub(r'(fill|stroke)="#[0-9a-fA-F]{3,6}"', lambda a: f'{a.group(1)}="{target}"', text)
    return re.sub(r"<[^>]+>", tag, svg)


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def paint(e, attr, parents):
    """The colour a shape draws with: its own, else its nearest ancestor's, else SVG's default (black fill, no stroke)."""
    node = e
    while node is not None:
        if node.get(attr) is not None:
            return node.get(attr)
        node = parents.get(node)
    return "#000000" if attr == "fill" else None


def _drawn(e, parents):
    """Whether a shape is drawn at all: not zero-size, and not hidden or made transparent by it or an ancestor."""
    try:
        if _local(e.tag) == "circle":
            size = float(e.get("r") or 0)
        else:
            size = min(float(e.get("width") or 0), float(e.get("height") or 0))
        node = e
        while node is not None:
            hidden = node.get("display") == "none" or node.get("visibility") == "hidden"
            if hidden or float(node.get("opacity") or 1) <= 0:
                return False
            node = parents.get(node)
    except ValueError:
        return False
    return size > 0


def checks(svg, mono=False):
    """What a mark fails, as messages (none when it passes). Every drawn colour clears 3:1 on both pages, or, when the
    element is data-on="ground", on the mark's ground; at favicon size (16) a stroke is at least 1px, the text is at
    least 6px (except what is data-favicon="drop"), and there are at most 6 shapes; at hero size (256) a stroke is
    under a tenth of the mark and path coordinates sit inside the viewBox. mono checks the one-colour rendering too."""
    if re.search(r"<!(?:DOCTYPE|ENTITY)", svg, re.I):
        raise ValueError("a mark with a DTD or entities is refused")
    if mono:
        svg = to_mono(svg)
    root = ET.fromstring(svg)
    vb = (root.get("viewBox") or "").split()
    try:
        width, height = (float(v) for v in vb[2:4]) if len(vb) == 4 else (0.0, 0.0)
    except ValueError:
        width = height = 0.0
    if not (math.isfinite(width) and math.isfinite(height) and width > 0 and height > 0):  # float() takes "nan"
        return ["no viewBox to size the mark by"]
    if any(e.get("style") is not None or _local(e.tag) == "style" for e in root.iter()):
        return ["a colour set by a style attribute or a stylesheet is not measured; set fill and stroke on the shape"]
    parents = {child: parent for parent in root.iter() for child in parent}
    els = [e for e in root.iter() if _local(e.tag) in SHAPES]
    grounds = [paint(e, "fill", parents) for e in els if e.get("data-role") == "ground" and _drawn(e, parents)]
    grounds = [g for g in grounds if HEX.fullmatch(g or "")]
    ground = grounds[0] if grounds else None
    fails = []
    for e in els:
        for attr in ("fill", "stroke"):
            value = paint(e, attr, parents)
            if value in (None, "none", "currentColor"):
                continue
            if not HEX.fullmatch(value):
                fails.append(f"{attr} {value!r} is not a hex colour")
            elif e.get("data-on") == "ground":
                if ground is None:
                    fails.append(f"{value} is on the ground, but the mark has none")
                elif _ratio(value, ground) < 3:
                    fails.append(f"{value} on the ground {ground} is {_ratio(value, ground):.1f}:1, under 3:1")
            else:
                for theme, page in PAGES.items():
                    if _ratio(value, page) < 3:
                        fails.append(f"{value} on the {theme} page is {_ratio(value, page):.1f}:1, under 3:1")
    ink = [e for e in els if e.get("data-role") != "ground" and e.get("data-favicon") != DROP_AT_FAVICON]
    favicon = 16 / height  # a favicon is the mark's square crop, so it scales by the height
    if len(ink) > 6:
        fails.append(f"at 16px the mark has {len(ink)} shapes, more than 6 reads as noise")
    for e in ink:
        sw = float(e.get("stroke-width") or 0) if e.get("stroke") not in (None, "none") else 0
        if sw and sw * favicon < 1:
            fails.append(f"at 16px a stroke of {sw * favicon:.2f}px is under 1px")
        if _local(e.tag) == "text" and e.get("font-size") is None:
            fails.append("a text has no font-size, so its size at 16px is not measured")
        elif _local(e.tag) == "text" and float(e.get("font-size")) * favicon < 6:
            fails.append(f"at 16px the text is {float(e.get('font-size')) * favicon:.1f}px, under 6px")
    hero = 256 / height
    for e in els:
        sw = float(e.get("stroke-width") or 0) if e.get("stroke") not in (None, "none") else 0
        if sw and sw * hero > 0.1 * 256:
            fails.append(f"at 256px the stroke is {sw * hero:.0f}px, over a tenth of the mark")
        if _local(e.tag) == "path":
            nums = [float(x) for x in re.findall(r"-?\d*\.?\d+", e.get("d") or "")]
            if any(n < 0 or n > max(width, height) for n in nums):
                fails.append("a path's coordinates sit outside the viewBox")
    return fails


def best_of(name, meaning="", n=8, seed=0, kind=None):
    """The best of n seeded marks: each candidate passes checks in colour and mono; the score is 100 less 10 a failed
    check and 2 a shape away from two (a mark reads best with a ground and a letter, or two forms). kind None cycles
    through MARK_KINDS, so the best of 8 covers each kind once. Ties go to a seed-hashed pick, so the kind that wins
    varies by seed rather than always being the first."""
    if n < 1:
        raise ValueError("best_of needs at least one candidate")
    best = None
    for i in range(n):
        k = MARK_KINDS[i % len(MARK_KINDS)] if kind is None else kind
        svg = seeded_mark(name, meaning, seed=f"{seed}.{i}", kind=k)
        fails = checks(svg) + checks(svg, mono=True)
        shapes = len([e for e in ET.fromstring(svg).iter() if _local(e.tag) in SHAPES])
        score = max(0, 100 - 10 * len(fails) - 2 * abs(shapes - 2))
        cand = {"svg": svg, "kind": k, "seed": f"{seed}.{i}", "score": score, "checks": fails}
        rank = (score, _hash("pick", cand["seed"]))
        if best is None or rank > best["_rank"]:
            best = dict(cand, _rank=rank)
    best.pop("_rank")
    best["candidates"] = n
    return best


def installed():
    """The font families installed here (fc-list), or None when fc-list isn't."""
    tool = shutil.which("fc-list")
    if not tool:
        return None
    try:
        out = subprocess.run([tool, ":", "family"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return {f.strip() for line in out.splitlines() for f in line.split(",") if f.strip()}


def shelf(families=None):
    """[{heading, body, why, have: [installed?, installed?]}]: the vetted pairings, each marked by what is installed."""
    families = installed() if families is None else families
    return [{"heading": h, "body": b, "why": w, "have": None if families is None else [h in families, b in families]}
            for h, b, w in PAIRINGS]


def subset(font, text, out):
    """A subset of font holding only text's characters, as WOFF2 when brotli is installed (else the font's own
    format), for self-hosting; needs fontTools, never installed here."""
    try:
        from fontTools import subset as ft
    except ImportError:
        raise RuntimeError("subsetting needs fontTools (pip install fonttools brotli), which isn't installed; "
                           f"the recipe: pyftsubset {font} --text='…' --flavor=woff2 --output-file={out}")
    args = [font, f"--text={text}", f"--output-file={out}", "--layout-features=*"]
    try:
        import brotli  # noqa: F401
        args.append("--flavor=woff2")
    except ImportError:
        pass
    ft.main(args)
    return out


def _write(folder, name, text):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def cmd_marks(args):
    from sampo import cli
    from sampo import core
    words = list(args.words or [])  # T-6772: every file below is written to a path the user gave (--out or the default folder)
    what = words[0] if words else ""
    stroke = args.stroke if args.stroke is not None else 2.0
    if not 0.5 <= stroke <= 4:
        raise cli.UsageError("--stroke takes 0.5 to 4 grid units")
    if what == "icons":
        folder = args.out or "icons"
        # text= by keyword: the walk (test_private_sink_inventory) reads _write's 2nd argument as its text, not its 3rd
        paths = [_write(folder, f"{n}.svg", text=core.redact_local(core.redact(icon_svg(n, stroke)))) for n in ICONS] + [
            _write(folder, "icons.svg", text=core.redact_local(core.redact(sprite(stroke))))]
        return cli.out(args, {"icons": list(ICONS), "files": paths},
                         f"wrote {len(ICONS)} icons and icons.svg to {folder} (24 grid, stroke {stroke:g}, currentColor)")
    if what == "empty":
        folder = args.out or "empty-states"
        paths = [_write(folder, f"{n}.svg", text=core.redact_local(core.redact(empty_svg(n, stroke)))) for n in EMPTY]
        return cli.out(args, {"empty": list(EMPTY), "files": paths},
                         f"wrote {len(paths)} empty states to {folder}: {', '.join(EMPTY)}")
    if what == "wordmark":
        if len(words) < 2:
            raise cli.UsageError("fm marks wordmark NAME [--out FILE]")
        text = wordmark(" ".join(words[1:]))
        if args.out:
            _write(os.path.dirname(os.path.abspath(args.out)), os.path.basename(args.out),
                   text=core.redact_local(core.redact(text)))
            return cli.out(args, {"out": args.out}, f"wrote {args.out}")
        return cli.out(args, {"svg": text}, text.rstrip("\n"))
    if what == "fonts":
        if args.subset:
            if not (args.text and args.out):
                raise cli.UsageError("fm marks fonts --subset FONT --text TEXT --out FILE")
            try:
                subset(args.subset, args.text, args.out)
            except (RuntimeError, OSError) as e:
                raise cli.UsageError(str(e))
            return cli.out(args, {"out": args.out}, f"wrote {args.out}: {len(set(args.text))} characters")
        rows = shelf()
        mark = lambda h: "?" if h is None else "✓" if h else "·"  # noqa: E731
        return cli.out(args, {"pairings": rows, "fc_list": rows[0]["have"] is not None}, "\n".join(
            [f"Font shelf (✓ installed here, · not{'' if rows[0]['have'] is not None else '; fc-list is missing'}):"]
            + [f"  {mark(r['have'] and r['have'][0])} {r['heading']} + {mark(r['have'] and r['have'][1])} {r['body']}: "
               f"{r['why']}" for r in rows]
            + ["Self-host one: fm marks fonts --subset FONT --text 'the characters you use' --out FILE (fontTools)"]))
    raise cli.UsageError("fm marks icons|empty|wordmark NAME|fonts (fm marks -h)")
