"""T-5150: the panels as cells, as data. grid(spec, cols, t) is each panel of a spec as rows of runs at phase t of its loop:
a row is a tuple of runs (text, fg, bg), fg and bg hex colours (fg None where a run has no ink), each run's bold attribute
is its weight (panelterm.Run), and the cells of a
row add up to the panel's width. frames(spec, cols, n) is one loop of n such grids, the first grid(spec, cols, 0).

The grid is the single source: panelterm writes --term from it (ansi_line), and nothing else re-draws a panel. A grid
is cached by the spec's digest, the theme, the width, the phase and the colour depth, so a second call with the same
ones reads the cache (cache_stats). Results are tuples: a caller can't change what the cache holds."""
import hashlib
import json
import math
import threading
from collections import OrderedDict

from sampo import panelterm

CACHE_MAX = 256  # grids kept
MAX_FRAMES = CACHE_MAX  # a loop's frames: more is refused by name, never built; a whole loop stays cached
_lock = threading.Lock()
_cache = OrderedDict()
_stats = {"hits": 0, "misses": 0}


def layout(cols):
    """(per, pane): the panels a row holds and each panel's width, for a terminal `cols` wide: one panel per 79 columns,
    side by side (the same split panelterm.draw writes)."""
    width = panelterm._clamp(cols)
    per = max(1, (width + 1) // panelterm.PANE)
    return per, (width - (per - 1)) // per


def grid(spec, cols, t=0.0, *, theme=None, depth=24, body_only=False):
    """Each panel of spec as a tuple of rows of runs, `pane` cells wide (see layout) at phase t of its loop (0 <= t < 1).
    t None is the static drawing: the svg's own attributes, no animation (what the terminal shows, T-7211).
    theme defaults to the spec's style, dark; depth is the terminal's colour depth (0: no colour, 8, 24 or 256).
    body_only leaves the title, number and caption to the surface mounting the kit (T-5268).
    ValueError names a phase outside the loop or a spec the kit can't draw."""
    from sampo import panels
    t = None if t is None else float(t)
    if t is not None and (not math.isfinite(t) or not 0 <= t < 1):
        raise ValueError(f"the phase t={t!r}: a point in the loop, 0 <= t < 1")
    k = panels.kit()
    if theme is None:
        theme = k.theme(spec.get("style") or "board", "dark")
    cols, depth = panelterm._clamp(cols), int(depth)
    key = (_digest(json.dumps(spec, sort_keys=True, default=str)), _digest(repr(sorted(vars(theme).items()))),
           cols, t, depth, body_only)
    with _lock:
        hit = _cache.get(key)
        if hit is not None:
            _cache.move_to_end(key)
            _stats["hits"] += 1
            return hit
        _stats["misses"] += 1
    out = _build(spec, theme, cols, t, depth, k, body_only)
    with _lock:
        _cache[key] = out
        while len(_cache) > CACHE_MAX:
            _cache.popitem(last=False)
    return out


def frames(spec, cols, n, *, theme=None, depth=24, body_only=False):
    """One loop of n frames: frames[i] is grid(spec, cols, i / n), so frames[0] is grid(spec, cols, 0)."""
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= MAX_FRAMES:
        raise ValueError(f"n={n!r} frames: a whole number from 1 to {MAX_FRAMES}")
    return tuple(grid(spec, cols, i / n, theme=theme, depth=depth, body_only=body_only) for i in range(n))


def cache_stats():
    """{hits, misses, size} of the grid cache since the process started."""
    with _lock:
        return {**_stats, "size": len(_cache)}


def _digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _build(spec, theme, cols, t, depth, k, body_only):
    _per, pane = layout(cols)
    panels_out = []
    for i, p in enumerate(spec["panels"], 1):
        svg = k.panel_svg(p, theme, i, f"t{i}-", body_only=body_only)
        if t is None:  # T-7211: the static attributes only; panelmotion never runs (the terminal holds one frame)
            panelterm._no_doctype(svg)
            rows = panelterm.raster_cells(svg, pane, depth, theme.panel)
        else:
            rows = panelterm.raster_cells(panelterm.still(svg, t), pane, depth, theme.panel)
        panels_out.append(tuple(panelterm.runs_of(r) for r in rows))
    return tuple(panels_out)
