"""T-6514: style packs, stdlib only. A pack is one choice from each axis: the type pairing (marks.PAIRINGS), the palette
family (a seed colour through design.palette), the surface (glass, paper, metal, neon, clay), the density, the corner
and stroke grammar, and the motion personality. A pack is refused unless every text, border and accent pair clears its
floor in both themes (design.PAIRS); each accepted pack carries a small SVG preview in its "preview" field.

    packs(seed, n, avoid=())   n distinct packs drawn from the axes by seed; ids in avoid are never returned
    build(axes, palette=None)  one pack from {axis: choice}; ValueError when a pair in either theme fails
    failures(palette)          the pairs under their floor, per theme: [{theme, fg, bg, ratio, need}]

Every pick is a random.Random seeded from the run's seed, so the same seed gives the same packs; a run that passes the
ids another run made as avoid never repeats one of them."""
import copy
import functools
import html
import random

from sampo import design, marks

FAMILIES = {  # palette family: its seed colour (design.palette takes it from here)
    "ocean": "#1d6fb8", "cobalt": "#2a4fd6", "teal": "#0f7f78", "moss": "#4f7a1e", "amber": "#b26a00",
    "ember": "#c2410c", "rose": "#be185d", "plum": "#86198f", "violet": "#6d4ccf", "slate": "#55606e",
    "crimson": "#b3261e", "lime": "#5c8a00",
}
SURFACE = {  # surface: what sits behind the content, as data a stylesheet or an SVG reads
    "glass": {"blur": 12, "alpha": 0.72, "edge": "rgba(255,255,255,.22)", "shadow": "0 8px 32px rgba(0,0,0,.18)"},
    "paper": {"blur": 0, "alpha": 1.0, "edge": "rgba(0,0,0,.08)", "shadow": "0 1px 2px rgba(0,0,0,.08)"},
    "metal": {"blur": 0, "alpha": 1.0, "edge": "rgba(255,255,255,.35)",
              "shadow": "inset 0 1px 0 rgba(255,255,255,.4), 0 2px 6px rgba(0,0,0,.25)"},
    "neon": {"blur": 0, "alpha": 1.0, "edge": "currentColor", "shadow": "0 0 0 1px currentColor, 0 0 18px -4px currentColor"},
    "clay": {"blur": 0, "alpha": 1.0, "edge": "rgba(0,0,0,.04)", "shadow": "inset 0 -3px 0 rgba(0,0,0,.08), 0 6px 14px rgba(0,0,0,.12)"},
}
DENSITY = {"compact": {"unit": 4, "gap": 8}, "comfortable": {"unit": 6, "gap": 12}, "airy": {"unit": 8, "gap": 18}}
CORNER = {"sharp": 2, "soft": 10, "round": 20}  # radius, px
STROKE = {"hairline": 1.0, "regular": 1.5, "bold": 2.5}  # border width, px
MOTION = {"calm": {"ms": 240, "ease": "cubic-bezier(.2,0,0,1)"},
          "snappy": {"ms": 140, "ease": "cubic-bezier(.2,.9,.1,1)"},
          "playful": {"ms": 360, "ease": "cubic-bezier(.34,1.56,.64,1)"}}
AXES = {  # axis: its options, in the order an id is written
    "type": [f"{h} / {b}" for h, b, _ in marks.PAIRINGS],
    "palette": list(FAMILIES),
    "surface": list(SURFACE),
    "density": list(DENSITY),
    "corner": list(CORNER),
    "stroke": list(STROKE),
    "motion": list(MOTION),
}


def space_size():
    """How many distinct packs the axes make."""
    size = 1
    for options in AXES.values():
        size *= len(options)
    return size


@functools.lru_cache(maxsize=None)
def _palette(family):
    return design.palette(FAMILIES[family])


def failures(pal):
    """The pairs under their floor in either theme: [{theme, fg, bg, ratio, need}]; none when the pack may ship."""
    out = []
    for theme in ("light", "dark"):
        for fg, bg, light_need, dark_need in design.PAIRS:
            need = dark_need if theme == "dark" else light_need
            ratio = design.contrast(pal[theme][fg]["rgb"], pal[theme][bg]["rgb"])
            if ratio < need:
                out.append({"theme": theme, "fg": fg, "bg": bg, "ratio": round(ratio, 2), "need": need})
    return out


def _id(axes):
    return "|".join(axes[a] for a in AXES)


def _swatch(x, theme, pal, pack):
    r, sw = CORNER[pack["axes"]["corner"]], STROKE[pack["axes"]["stroke"]]
    surface = pal["surface"]["hex"]
    return (f'<rect x="{x}" y="0" width="180" height="176" fill="{surface}"/>'
            f'<rect x="{x + 16}" y="20" width="148" height="72" rx="{r}" fill="{pal["surface-raised"]["hex"]}" '
            f'stroke="{pal["border"]["hex"]}" stroke-width="{sw:g}"/>'
            f'<rect x="{x + 28}" y="36" width="80" height="10" rx="3" fill="{pal["text"]["hex"]}"/>'
            f'<rect x="{x + 28}" y="56" width="110" height="6" rx="3" fill="{pal["text-muted"]["hex"]}"/>'
            f'<rect x="{x + 28}" y="112" width="84" height="26" rx="{min(r, 13)}" fill="{pal["accent"]["hex"]}"/>'
            f'<text x="{x + 16}" y="164" font-family="system-ui, sans-serif" font-size="10" '
            f'fill="{pal["text"]["hex"]}">{theme} {surface}</text>')


def preview(pack):
    """A 360 by 176 SVG: the pack's light and dark pages side by side, with its corner, stroke and accent."""
    light, dark = pack["palette"]["light"], pack["palette"]["dark"]
    title = html.escape(" · ".join(pack["axes"][a] for a in ("palette", "surface", "density")))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="360" height="176" viewBox="0 0 360 176" role="img">'
            f'<title>{title}</title>' + _swatch(0, "light", light, pack) + _swatch(180, "dark", dark, pack)
            + "</svg>\n")


def build(axes, palette=None):
    """One pack from {axis: choice}. The palette is the family's own unless one is given (a test passes its own to
    see a bad pair refused). ValueError names the first pair under its floor."""
    for axis, options in AXES.items():
        if axes.get(axis) not in options:
            raise ValueError(f"{axis}: {axes.get(axis)!r} is not one of {options}")
    pal = copy.deepcopy(palette if palette is not None else _palette(axes["palette"]))
    bad = failures(pal)
    if bad:
        first = bad[0]
        raise ValueError(f"pack refused: {first['fg']} on {first['bg']} is {first['ratio']}:1 in {first['theme']}, "
                         f"under {first['need']}:1")
    heading, body = axes["type"].split(" / ", 1)
    pack = {"id": _id(axes), "axes": {a: axes[a] for a in AXES}, "type": {"heading": heading, "body": body},
            "surface": dict(SURFACE[axes["surface"]], name=axes["surface"]), "density": DENSITY[axes["density"]],
            "corner": CORNER[axes["corner"]], "stroke": STROKE[axes["stroke"]], "motion": MOTION[axes["motion"]],
            "palette": pal}
    pack["preview"] = preview(pack)
    return pack


_ISSUED = set()  # every pack id this process has returned: the default avoid, so runs in one process never repeat


def packs(seed, n, avoid=None):
    """n distinct packs from the axes, drawn by seed: a pack whose id is in avoid, or whose palette is refused, is
    never returned. avoid defaults to every id this process has already issued, so two seeded runs never share a
    pack; pass avoid=() to get the same seed's packs back exactly (reproducible, but then runs may repeat).
    Raises ValueError when the space can't give n more.

    ponytail: the ledger is per process, so two processes can repeat; add a persisted id list if that must hold."""
    rng = random.Random(f"styles:{seed}")
    taken = set(_ISSUED if avoid is None else avoid)
    out, tries = [], 0
    while len(out) < n:
        tries += 1
        if tries > max(1000, 50 * n):
            raise ValueError(f"only {len(out)} of {n} packs fit: {space_size()} packs in all, {len(taken)} taken")
        axes = {a: rng.choice(options) for a, options in AXES.items()}
        pid = _id(axes)
        if pid in taken:
            continue
        taken.add(pid)
        try:
            out.append(build(axes, palette=_palette(axes["palette"])))
        except ValueError:
            continue
    _ISSUED.update(p["id"] for p in out)
    return out
