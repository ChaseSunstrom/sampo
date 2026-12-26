"""T-5164. Mount the kit feed in Board order and draw bodies on demand. No project collection or HTTP."""
# map-links: plugin/lib/sampo/panelfeed.py plugin/lib/sampo/boardspecs/__init__.py plugin/lib/sampo/panels.py
import hashlib
import json
import logging
import re
import threading
from collections import OrderedDict
from functools import lru_cache

from sampo import boardspecs, core as c, panelfeed, panels as renderer, readme

_LIMIT = 128
STEP_W, STEP_H = 24, 32  # board.js's bodyOf rounds a card's body down to these, so a resize asks for few pictures
_sources = OrderedDict()
_lock = threading.Lock()


def _reason(key, kind):
    logging.getLogger(__name__).warning("Board panel %s unavailable", key)
    return {"kind": kind, "title": key.capitalize(), "empty": "Panel data unavailable"}


def _visible(value, hidden):
    if isinstance(value, dict):
        if isinstance(value.get("slug"), str) and value["slug"] in hidden:
            return None
        if isinstance(value.get("project"), str) and value["project"] in hidden:
            return None
        return {k: _visible(v, hidden) for k, v in value.items()}
    if isinstance(value, list):
        return [r for x in value if (r := _visible(x, hidden)) is not None]
    return value


def _extra(spec, snapshot, ctx, terms):
    def clean(value):
        if isinstance(value, str):
            return c.redact_local(c.redact(c.plain(value)), terms)
        if isinstance(value, dict):
            return {k: clean(v) for k, v in value.items()}
        if isinstance(value, list):
            return [clean(v) for v in value]
        return value

    try:
        item = clean(spec["build"](snapshot, dict(ctx or {}, clean=clean)))
        if not isinstance(item, dict) or item.keys() - {"data", "stat", "foot", "empty"}:
            raise ValueError("unexpected builder result")
        return dict(item, title=spec["title"], kind=spec["kind"])
    except Exception:
        return _reason(spec["key"], spec["kind"])


def _source(key, panel):
    """Only immutable, validated kit input enters the cache. Layout position and unrelated facts stay out."""
    k = renderer.kit()
    if k.check_spec({"panels": [panel]}):
        raise ValueError("invalid kit data")
    raw = json.dumps(panel, sort_keys=True, allow_nan=False, separators=(",", ":"))
    if len(raw) > 65536:
        raise ValueError("panel too large")
    digest = hashlib.sha256(raw.encode()).hexdigest()
    with _lock:
        _sources[key, digest] = raw
        _sources.move_to_end((key, digest))
        if len(_sources) > _LIMIT:
            _sources.popitem(last=False)
    return digest


def panels(snapshot, ctx=None, hidden=()):
    """Return ordered metadata. Callers must supply a snapshot and machine context already scoped to the viewer."""
    if hidden:
        omitted = set(hidden)
        scope = (snapshot.get("project") or {}).get("slug")
        snapshot = {} if scope in omitted else _visible(snapshot, omitted) or {}
        ctx = _visible(ctx, omitted)
    kit = renderer.kit()
    feed = panelfeed.spec(snapshot, on_error=_reason)
    items = dict(zip(panelfeed.PARTS, feed["panels"]))
    defs = boardspecs.discover()
    extra = {d["key"]: d for d in defs}
    if extra:
        terms = c.private_terms()
        for key, d in extra.items():
            items[key] = _extra(d, snapshot, ctx, terms)
    layout = (snapshot.get("board") or {}).get("layout") or {}
    order = dict.fromkeys([*(layout.get("order") or []), *items])
    entries = []
    for key in order:
        settings = (layout.get("panels") or {}).get(key) or {}
        if key not in items or settings.get("hidden"):
            continue
        p, info = items[key], extra.get(key, {})
        kind = panelfeed.PARTS.get(key) or info["kind"]
        try:
            if p.get("kind") != kind:
                raise ValueError("unexpected kind")
            digest = _source(key, p)
        except Exception:
            p = _reason(key, kind if kind in kit.KINDS else "tiles")
            digest = _source(key, p)
        entries.append(dict(key=key, n=len(entries) + 1, kind=p["kind"], title=p["title"],
                            what=info.get("what") or kit.KINDS[p["kind"]]["brief"],
                            accent=info.get("accent", len(entries) % 6), stat=p.get("stat", ""), foot=p.get("foot", ""),
                            hash=digest, span=settings.get("span", 1), view=info.get("view", "board")))
    return entries


def shape(text):
    """The card body (w, h) in px that a page asks a picture for; None when it is no size on board.js's steps. The steps
    and the bounds keep a page from filling the cache with one picture per pixel."""
    m = re.fullmatch(r"([0-9]{2,4})x([0-9]{2,4})", text)
    if not m:
        return None
    w, h = int(m[1]), int(m[2])
    return (w, h) if 0 < w <= 4080 and 0 < h <= 2048 and not w % STEP_W and not h % STEP_H else None


PHONE_W = 384  # a card this narrow is read on a phone: its 11 px text is shown at 12
LOW_W = 284  # the narrowest body the kinds of the page lay out whole (test_panel_qa holds every real card to it)


def _shaped(k, body):
    """T-5174: the body to draw for a card's: its own size, so the picture fills any card and its text keeps its size; each
    kind finds room in its own layout. A little larger on a phone. Only a shape no card has is drawn at another scale,
    which the browser takes back."""
    w, h = (x * k.SZ / 12 for x in body) if body[0] <= PHONE_W else body
    low, high = (LOW_W, k.MIN_H - k.HEAD - k.FOOT), (k.MAX_W - 2 * k.PAD, k.MAX_H - k.HEAD - k.FOOT)
    s = min(max(1, low[0] / w, low[1] / h), high[0] / w, high[1] / h)
    return max(low[0], round(w * s)), max(low[1], round(h * s))


@lru_cache(maxsize=_LIMIT)
def _draw(raw, scheme, body=None):
    k, p = renderer.kit(), json.loads(raw)
    theme = k.theme("board", scheme, readme.BOARD[scheme])
    return k.panel_svg(p, theme, 1, "board-", nested=True, body_only=True, body=body and _shaped(k, body))


def svg(key, scheme, digest, body=None):
    """A digest identifies a cached picture. A serving layer must also match the viewer's current entry.
    body: the (w, h) that shape() read, else the picture has its kind's own shape."""
    if scheme not in ("dark", "light"):
        raise ValueError("unknown panel scheme")
    with _lock:
        raw = _sources.get((key, digest))
        if raw is None:
            return None
        _sources.move_to_end((key, digest))
    try:
        return _draw(raw, scheme, body)
    except Exception:
        return _draw(json.dumps(_reason(key, "tiles")), scheme, body)
