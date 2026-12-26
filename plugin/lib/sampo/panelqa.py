"""Deterministic checks on the kit's SVG and terminal drawings, including motion phases."""
# map-links: plugin/lib/sampo/panels.py plugin/cards/_lib/panelkit.py plugin/lib/sampo/panelterm.py
import re
import unicodedata
import xml.etree.ElementTree as ET

from sampo import panelcells, panels, panelterm as term

PHASES = (0, .25, .5, .75)
SCHEMES = ("dark", "light")


def sizes(panel):
    k = panels.kit()
    w, h = k.KINDS[panel["kind"]]["size"]
    return {"min": (k.MIN_W, k.MIN_H), "default": (w, h), "double": (2*w, 2*h)}


def _walk(el, up):
    ctx = term._ctx(el, up)
    if term._tag(el) in ("svg", "g"):
        for child in el:
            yield from _walk(child, ctx)
    else:
        yield el, ctx


def _cut(text, words):
    """A prefix ending inside a source word needs an ellipsis. Another whole label can itself be a prefix."""
    return any(c.isalpha() for c in text) and text not in words and not text.endswith("…") and any(
        w.startswith(text) and len(w) > len(text) and w[len(text)-1].isalnum() and w[len(text)].isalnum()
        for w in words)


def svg_faults(svg, panel, theme):
    k = panels.kit()
    root = ET.fromstring(svg)
    w, h = term._num(root, "width"), term._num(root, "height")
    words = set(k._words(panel.get("data", {}), []) + [panel["title"].upper(), panel.get("empty", ""),
                                                       panel.get("foot", ""), panel.get("stat", "")])
    faults, boxes, grounds = set(), [], []
    content = False
    ctx = dict(aff=term._IDENT, fill=(0., 0., 0.), fs=16., op=1., fop=1., sop=1., anchor="start")
    for el, state in _walk(root, ctx):
        tag = term._tag(el)
        _, _, _, _, dx, dy = state["aff"]
        colour, alpha = state["fill"], state["op"] * state["fop"]
        x, y = term._num(el, "x") + dx, term._num(el, "y") + dy
        if tag == "rect" and colour and alpha:
            grounds.append((x, y, x + term._num(el, "width"), y + term._num(el, "height"), colour, alpha))
        if tag in term.SHAPES and dy >= k.HEAD and state["op"] and (colour or state.get("stroke")):
            content = True
        if tag != "text" or not alpha or not colour:
            continue
        label = "".join(el.itertext()).strip()
        if not label:
            continue
        size = state["fs"]
        width = k.tw(label, size, term._num(el, "letter-spacing"))
        x -= width * {"middle": .5, "end": 1}.get(state["anchor"], 0)
        left, top, right, bottom = x, y - size * .8, x + width, y + size * .2
        if left < 0 or top < 0 or right > w or bottom > h:
            faults.add("text outside")
        if any(left < r and right > l and top < b and bottom > t for l, t, r, b in boxes):
            faults.add("overlap")
        boxes.append((left, top, right, bottom))
        if _cut(label, words):
            faults.add("cut without ellipsis")
        if dy >= k.HEAD:
            content = True
        ground = term._rgb(theme.bg)
        for l, t, r, b, fill, opacity in grounds:
            if l <= left and t <= top and r >= right and b >= bottom:
                ground = term._mix(ground, fill, opacity)
        if k.contrast(term._hex(term._mix(ground, colour, alpha)), term._hex(ground)) < 4.5:
            faults.add("contrast")
    if not content:
        faults.add("empty content")
    return faults


def cell_faults(rows, pane, frame):
    """Use the drawn labels as references, including generated labels and any SVG ellipses."""
    visible = False
    faults = set()
    words = {word for el in ET.fromstring(frame).iter() if term._tag(el) == "text"
             for word in re.findall(r"\w+…?", "".join(el.itertext()))}
    for row in rows:
        text = "".join(run[0] for run in row)
        if sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text) > pane:
            faults.add("wide row")
        if text.strip():
            visible = True
        if any(_cut(token, words) for token in re.findall(r"\w+…?", text)):
            faults.add("cut without ellipsis")
    if not visible:
        faults.add("blank panel")
    return faults


def check(spec, *, cell_cases=None):
    """Return fault coordinates, never the labels in a user's drawing. Keep CLI output bounded."""
    k = panels.kit()
    result = {"checks": 0, "count": 0, "faults": []}
    for i, panel in enumerate(spec["panels"], 1):
        seen = {}  # repeated stills (idle panels, static labels, clamped sizes) yield identical terminal grids
        for size, (w, h) in sizes(panel).items():
            p = dict(panel, w=w, h=h)
            for style in k.STYLES_NAMES:
                for scheme in SCHEMES:
                    theme = k.theme(style, scheme)
                    svg = k.panel_svg(p, theme, i, f"qa{i}")
                    for phase in PHASES:
                        frame = term.still(svg, phase)
                        coords = dict(panel=i, kind=p["kind"], size=size, theme=scheme, style=style, phase=phase)
                        _record(result, coords, "svg", svg_faults(frame, p, theme))
                        if cell_cases is not None and (size, style, scheme, phase) not in cell_cases:
                            continue
                        for width in (80, 160):
                            key = (frame, width, theme.panel)
                            if key not in seen:
                                single = dict(p, n=p.get("n", i), accent=p.get("accent", i - 1))
                                rows, = panelcells.grid({"panels": [single]}, width, phase, theme=theme)
                                _, pane = panelcells.layout(width)
                                seen[key] = cell_faults(rows, pane, frame)
                            _record(result, dict(coords, width=width), "cells", seen[key])
    return result


def _record(result, coords, renderer, faults):
    result["checks"] += 1
    result["count"] += len(faults)
    for fault in sorted(faults):
        if len(result["faults"]) < 100:
            result["faults"].append(dict(coords, renderer=renderer, fault=fault))
