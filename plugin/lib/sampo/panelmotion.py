"""T-5148: the kit's SMIL played at a phase. frame(svg, t, loop_s) is the svg as it reads at time t * loop_s of a loop: every
animation element is gone, and its effect is written into the element's own attributes and transform, so the result is a
still svg any renderer or terminal can draw. Phase 0 and phase 1 are the same frame when every dur divides loop_s.

The subset is what panelkit writes, and nothing else:
  animate        a numeric attribute (x y width height r rx ry cx cy x1 y1 x2 y2 opacity fill-opacity stroke-opacity
                 stroke-width stroke-dashoffset font-size); values or from/to; keyTimes; calcMode linear or discrete
  animateMotion  one subpath of M L H V C Q Z (absolute or relative), keyPoints with keyTimes; added as a translate after
                 the element's own transform
  animateTransform  type rotate, translate or scale; values or from/to; keyTimes; additive replace (SMIL's default: the
                 element's own transform is dropped) or sum (added to it)
Every animation repeats with repeatCount="indefinite". A begin is a phase shift: the local time is (time - begin) mod dur,
so a negative begin and a begin of one whole cycle draw alike. Anything outside the subset is refused by name."""
import math
import re
import xml.etree.ElementTree as ET
from bisect import bisect_right

SVG_NS = "http://www.w3.org/2000/svg"
ANIMATE = ("animate", "animateMotion", "animateTransform")
NUMERIC = {"x", "y", "width", "height", "r", "rx", "ry", "cx", "cy", "x1", "y1", "x2", "y2", "opacity", "fill-opacity",
           "stroke-opacity", "stroke-width", "stroke-dashoffset", "font-size"}
TRANSFORMS = {"rotate": (1, 3), "translate": (1, 2), "scale": (1, 2)}
MAX_DEPTH = 200  # nesting a svg may have; deeper is refused by name, never a RecursionError
MIN_DUR, MAX_DUR = 1e-3, 1e6  # seconds: a dur under a millisecond makes the phase overflow
_TIMING = {"begin", "dur", "repeatCount", "calcMode", "keyTimes", "additive", "accumulate", "id"}
ALLOWED = {  # every attribute each element plays; anything else on it is refused by name, never ignored
    "animate": _TIMING | {"attributeName", "values", "from", "to"},
    "animateTransform": _TIMING | {"attributeName", "values", "from", "to", "type"},
    "animateMotion": _TIMING | {"path", "keyPoints", "rotate"},
}
_NUM =r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
_NUMS = re.compile(_NUM)
_TOK = re.compile(rf"[A-Za-z]|{_NUM}")
_TIME = re.compile(r"\s*([-+]?(?:\d+\.?\d*|\.\d+))(ms|s)?\s*$")
_FN = re.compile(r"([A-Za-z]+)\s*\(([^()]*)\)")
_TAIL = re.compile(r"\s*,?")  # the comma after a function; always matches, so no retry
_SEP = re.compile(r"\s*,?\s*")  # the separator before one; always matches, so no retry


def frame(svg_text, t, loop_s=1.0):
    """The svg as it reads at phase t (time t * loop_s) of a loop of loop_s seconds. ValueError names what's refused."""
    if not (isinstance(loop_s, (int, float)) and math.isfinite(loop_s) and loop_s > 0):
        raise ValueError(f"loop_s={loop_s!r}: a loop of more than 0 seconds")
    if not (isinstance(t, (int, float)) and math.isfinite(t)):
        raise ValueError(f"t={t!r}: a phase, a finite number")
    if "<!DOCTYPE" in svg_text or "<!ENTITY" in svg_text:
        raise ValueError("a DOCTYPE or ENTITY can't be played: the kit's svg declares none")
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError as e:
        raise ValueError(f"not well-formed svg: {e}") from None
    if _local(root.tag) != "svg":
        raise ValueError(f"<{_local(root.tag)}> is not an svg")
    _play(root, float(t) * float(loop_s))
    out = []
    _write(root, out)
    return "".join(out)


# ---------------------------------------------------------------- walking the tree

def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _is_anim(el):
    tag = _local(el.tag)
    return tag.startswith("animate") or tag in ("set", "discard")


def _drop(el, c):
    """Remove child c, keeping the text that followed it (its tail) in the text before it."""
    kids = list(el)
    i = next(n for n, k in enumerate(kids) if k is c)
    if c.tail:
        if i == 0:
            el.text = (el.text or "") + c.tail
        else:
            kids[i - 1].tail = (kids[i - 1].tail or "") + c.tail
    el.remove(c)


def _play(el, time, depth=0):
    if depth > MAX_DEPTH:
        raise ValueError(f"<{_local(el.tag)}> nested more than {MAX_DEPTH} deep: refused")
    anims = [c for c in list(el) if _is_anim(c)]
    for c in anims:
        _drop(el, c)
    if anims:
        _apply(el, [_spec(c) for c in anims], time)
    for ch in list(el):
        _play(ch, time, depth + 1)


def _apply(el, specs, time):
    fns, motion, animated, replaced = [], [], False, False
    for s in specs:
        if time < s["begin"]:  # T-13892: a positive begin holds the element's base value until it, as SVG does
            continue
        p = round(round((time - s["begin"]) / s["dur"], 9) % 1.0, 9)  # the phase of this animation, a whole cycle wraps to 0
        if s["kind"] == "attr":
            el.set(s["name"], _fmt(_key(s, p)[0]))
        elif s["kind"] == "transform":
            v = _key(s, p)
            if s["additive"] == "sum":
                fns.append((s["type"], v))
            else:  # replace: this value is the element's transform, earlier animations and its own with it
                fns, replaced = [(s["type"], v)], True
            animated = True
        else:
            frac = _key({"vecs": [[k] for k in s["points"]], "times": s["times"], "discrete": s["discrete"]}, p)[0] \
                if s["points"] is not None else p
            motion.append(("translate", list(_at(s["geom"], frac * s["geom"][1][-1]))))
            animated = True
    if not animated:
        return
    base = [] if replaced else _base(el.get("transform"))
    out = _canon(base + fns + motion)
    if out:
        el.set("transform", " ".join(_fn_text(name, v) for name, v in out))
    else:
        el.attrib.pop("transform", None)


# ---------------------------------------------------------------- one animation element

def _spec(a):
    tag = _local(a.tag)
    if tag not in ANIMATE:
        raise ValueError(f"<{tag}> is outside the SMIL subset panelmotion plays (animate, animateMotion, animateTransform): refused")
    if len(a):
        raise ValueError(f"<{tag}> holds <{_local(a[0].tag)}>: refused, the subset has no children")
    for k in a.keys():
        if k.startswith("{") or _local(k) not in ALLOWED[tag]:  # a prefixed name would be read as unset, so refuse it
            raise ValueError(f"<{tag} {_local(k)}={a.get(k)!r}>: not in the subset, refused (it would be ignored, not played)")
    dur = _time(a.get("dur"), tag, "dur")
    if dur is None or not MIN_DUR <= dur <= MAX_DUR:
        raise ValueError(f"<{tag} dur={a.get('dur')!r}>: a time from 1ms to 1e6 s, like dur=\"2s\"")
    begin = _time(a.get("begin"), tag, "begin", 0.0)
    if a.get("repeatCount") != "indefinite":
        raise ValueError(f'<{tag} repeatCount={a.get("repeatCount")!r}>: only repeatCount="indefinite" plays here')
    calc = a.get("calcMode", "linear")
    if calc not in ("linear", "discrete"):
        raise ValueError(f"<{tag} calcMode={calc!r}>: linear or discrete only")
    add = a.get("additive", "replace")
    if add not in ("replace", "sum") or (add == "sum" and tag == "animate"):
        raise ValueError(f"<{tag} additive={add!r}>: replace, or sum on an animateTransform")
    if a.get("accumulate", "none") != "none":
        raise ValueError(f'<{tag} accumulate={a.get("accumulate")!r}>: not in the subset')
    discrete = calc == "discrete"
    if discrete and tag == "animateMotion":
        raise ValueError('<animateMotion calcMode="discrete">: a motion path is linear')
    base = {"dur": dur, "begin": begin, "discrete": discrete, "additive": add}
    if tag == "animateMotion":
        if a.get("rotate") not in (None, "0"):
            raise ValueError(f"<animateMotion rotate={a.get('rotate')!r}>: refused, a motion path is drawn unrotated")
        geom = _path(a.get("path"))
        if (a.get("keyPoints") is None) != (a.get("keyTimes") is None):
            raise ValueError("<animateMotion>: keyPoints and keyTimes go together")
        points = _nums_attr(a, "keyPoints", tag)
        if points is not None and any(not 0 <= k <= 1 for k in points):
            raise ValueError(f"<animateMotion keyPoints={a.get('keyPoints')!r}>: fractions from 0 to 1")
        times = _times(a, tag, len(points)) if points is not None else None
        return dict(base, kind="motion", geom=geom, points=points, times=times)
    if tag == "animateTransform":
        name = a.get("attributeName")
        if name != "transform":
            raise ValueError(f"<animateTransform attributeName={name!r}>: transform only")
        typ = a.get("type")
        if typ not in TRANSFORMS:
            raise ValueError(f"<animateTransform type={typ!r}>: rotate, translate or scale only")
        vecs = [_pad(typ, v) for v in _vectors(a, tag, "transform", TRANSFORMS[typ])]
        return dict(base, kind="transform", type=typ, vecs=vecs, times=_times(a, tag, len(vecs)))
    name = a.get("attributeName")
    if name not in NUMERIC:
        raise ValueError(f'<animate attributeName="{name}">: only numeric attributes animate here '
                         f"({', '.join(sorted(NUMERIC))})")
    vecs = _vectors(a, tag, name, (1,))
    return dict(base, kind="attr", name=name, vecs=vecs, times=_times(a, tag, len(vecs)))


def _vectors(a, tag, name, arity):
    raw = a.get("values")
    if raw is not None:
        items = raw.split(";")
    elif a.get("from") is not None and a.get("to") is not None:
        items = [a.get("from"), a.get("to")]
    else:
        raise ValueError(f'<{tag} attributeName="{name}">: values, or from and to (by is not in the subset)')
    vecs = [_nums(it.strip(), f'<{tag} attributeName="{name}">') for it in items]
    if len(vecs) < 1 or any(len(v) not in arity for v in vecs):
        raise ValueError(f'<{tag} attributeName="{name}" values={raw!r}>: {" or ".join(map(str, arity))} numbers a value')
    if len({len(v) for v in vecs}) != 1:
        raise ValueError(f'<{tag} attributeName="{name}" values={raw!r}>: every value the same count of numbers')
    return vecs


def _pad(typ, v):
    if typ == "rotate":
        return v + [0.0] * (3 - len(v))
    if typ == "translate":
        return v + [0.0] * (2 - len(v))
    return v * 2 if len(v) == 1 else v  # scale: one number scales both axes


def _semis(raw, where):
    """A ;-separated list of single numbers (keyTimes, keyPoints)."""
    out = []
    for item in raw.split(";"):
        vals = _nums(item.strip(), where)
        if len(vals) != 1:
            raise ValueError(f"{where}: one number a ';' item, got {raw!r}")
        out += vals
    return out


def _times(a, tag, n):
    raw = a.get("keyTimes")
    if raw is None:
        return None
    times = _semis(raw, f"<{tag} keyTimes>")
    if len(times) != n or any(not 0 <= x <= 1 for x in times) or any(y < x for x, y in zip(times, times[1:])):
        raise ValueError(f"<{tag} keyTimes={raw!r}>: {n} times from 0 to 1, in order")
    return times


def _nums_attr(a, name, tag):
    raw = a.get(name)
    return None if raw is None else _semis(raw, f"<{tag} {name}>")


def _time(v, tag, attr, default=None):
    if v is None:
        return default
    m = _TIME.match(v)
    if not m:
        raise ValueError(f"<{tag} {attr}={v!r}>: a time like 2s, 500ms or -1s")
    x = float(m.group(1)) / (1000.0 if m.group(2) == "ms" else 1.0)
    if not math.isfinite(x):
        raise ValueError(f"<{tag} {attr}={v!r}>: a finite time")
    return x


def _nums(s, where):
    if re.sub(_NUMS, "", s).replace(",", "").strip():
        raise ValueError(f"{where}: numbers only, got {s!r}")
    vals = [float(x) for x in _NUMS.findall(s)]
    if not all(math.isfinite(v) for v in vals):
        raise ValueError(f"{where}: finite numbers only, got {s!r}")
    return vals


# ---------------------------------------------------------------- values at a phase

def _key(s, p):
    """The value vector at phase p: linear between keys, or held (discrete). Keys are evenly spaced unless keyTimes."""
    vecs, n, times = s["vecs"], len(s["vecs"]), s["times"]
    if n == 1:
        return list(vecs[0])
    if times is None:
        times = [k / n for k in range(n)] if s["discrete"] else [k / (n - 1) for k in range(n)]
    if s["discrete"]:
        k = max((j for j in range(n) if times[j] <= p), default=0)
        return list(vecs[k])
    if p <= times[0]:
        return list(vecs[0])
    k = bisect_right(times, p) - 1
    if k >= n - 1:
        return list(vecs[-1])
    t0, t1 = times[k], times[k + 1]
    f = 0.0 if t1 <= t0 else (p - t0) / (t1 - t0)
    return [a + f * (b - a) for a, b in zip(vecs[k], vecs[k + 1])]


# ---------------------------------------------------------------- paths

def _tokens(d):
    if re.sub(_TOK, "", d).replace(",", "").strip():
        raise ValueError(f"path {d!r}: characters that are not path data")
    return _TOK.findall(d)


def _path(d):
    """The motion path as ((points), (cumulative lengths)): a single subpath of M L H V C Q Z, curves sampled."""
    if d is None:
        raise ValueError("<animateMotion> has no path")
    toks = _tokens(d)
    pts, cmd, i = [], None, 0

    def take(k):
        nonlocal i
        if i + k > len(toks) or any(t[0].isalpha() for t in toks[i:i + k]):
            raise ValueError(f"path {d!r}: a command needs {k} numbers")
        vals = [float(x) for x in toks[i:i + k]]
        i += k
        if not all(math.isfinite(v) for v in vals):
            raise ValueError(f"path {d!r}: finite numbers only")
        return vals

    while i < len(toks):
        if toks[i][0].isalpha():
            cmd = toks[i]
            i += 1
            c = cmd.upper()
            if c not in "MLHVCQZ":
                raise ValueError(f"path command {cmd!r} is outside the subset: M L H V C Q Z only")
            if c == "M" and pts:
                raise ValueError(f"path {d!r}: one subpath only, a single M")
            if c == "Z":
                if not pts:
                    raise ValueError(f"path {d!r} must start with M")
                if pts[-1] != pts[0]:
                    pts.append(pts[0])
                continue
        elif cmd is None or cmd.upper() == "Z":
            raise ValueError(f"path {d!r}: numbers with no command")
        c, rel = cmd.upper(), cmd.islower()
        if c == "M":
            x, y = take(2)
            pts.append((x, y))
            cmd = "l" if rel else "L"  # numbers after a moveto are lineto
            continue
        if not pts:
            raise ValueError(f"path {d!r} must start with M")
        ox, oy = pts[-1]
        if c == "L":
            x, y = take(2)
            pts.append((x + ox, y + oy) if rel else (x, y))
        elif c == "H":
            x = take(1)[0]
            pts.append((x + ox if rel else x, oy))
        elif c == "V":
            y = take(1)[0]
            pts.append((ox, y + oy if rel else y))
        elif c == "Q":
            x1, y1, x, y = take(4)
            if rel:
                x1, y1, x, y = x1 + ox, y1 + oy, x + ox, y + oy
            for k in range(1, 17):
                t = k / 16.0
                u = 1 - t
                pts.append((u * u * ox + 2 * u * t * x1 + t * t * x, u * u * oy + 2 * u * t * y1 + t * t * y))
        elif c == "C":
            x1, y1, x2, y2, x, y = take(6)
            if rel:
                x1, y1, x2, y2, x, y = x1 + ox, y1 + oy, x2 + ox, y2 + oy, x + ox, y + oy
            for k in range(1, 17):
                t = k / 16.0
                u = 1 - t
                a, b, c3, d = u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3
                pts.append((a * ox + b * x1 + c3 * x2 + d * x, a * oy + b * y1 + c3 * y2 + d * y))
    if not pts:
        raise ValueError(f"path {d!r} is empty")
    cum = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(x1 - x0, y1 - y0))
    return pts, cum


def _at(geom, s):
    pts, cum = geom
    if cum[-1] <= 0:
        return pts[0]
    s = min(max(s, 0.0), cum[-1])
    k = min(max(bisect_right(cum, s) - 1, 0), len(pts) - 2)
    seg = cum[k + 1] - cum[k]
    f = 0.0 if seg <= 0 else (s - cum[k]) / seg
    (x0, y0), (x1, y1) = pts[k], pts[k + 1]
    return (x0 + f * (x1 - x0), y0 + f * (y1 - y0))


# ---------------------------------------------------------------- transforms

def _base(v):
    """The element's own transform as [(name, numbers)]: translate, rotate, scale, matrix; anything else refused."""
    if v is None or not v.strip():
        return []
    out = []
    pos = 0
    while True:
        pos = _SEP.match(v, pos).end()
        if pos >= len(v):
            if not out:  # only commas and blanks: nothing parsed, so refuse rather than drop the transform
                raise ValueError(f"the transform {v!r} is outside the subset: translate, rotate, scale, matrix")
            return out
        m = _FN.match(v, pos)
        if m is None:
            raise ValueError(f"the transform {v!r} is outside the subset: translate, rotate, scale, matrix")
        pos = _TAIL.match(v, m.end()).end()
        name = m.group(1)
        if name not in ("translate", "rotate", "scale", "matrix"):
            raise ValueError(f"the transform {name}() is outside the subset: translate, rotate, scale, matrix")
        nums = _nums(m.group(2), f"{name}()")
        if name == "matrix":
            ok = len(nums) == 6
        else:
            lo, hi = TRANSFORMS[name]
            ok = lo <= len(nums) <= hi
        if not ok:
            raise ValueError(f"{name}() takes {_arity(name)} numbers, got {len(nums)}")
        out.append((name, nums))


def _arity(name):
    if name == "matrix":
        return "6"
    lo, hi = TRANSFORMS[name]
    return f"{lo} or {hi}"


def _canon(fns):
    """Identities dropped, adjacent translates summed, so a terminal sees one translate where the frame is a shift."""
    out = []
    for name, v in fns:
        if name == "translate":
            tx, ty = v[0], (v[1] if len(v) > 1 else 0.0)
            if out and out[-1][0] == "translate":
                out[-1] = ("translate", [out[-1][1][0] + tx, out[-1][1][1] + ty])
                continue
            out.append(("translate", [tx, ty]))
        elif name == "rotate":
            if v[0] % 360 != 0:
                out.append(("rotate", list(v)))
        elif name == "scale":
            sx, sy = v[0], (v[1] if len(v) > 1 else v[0])
            if (sx, sy) != (1, 1):
                out.append(("scale", [sx, sy]))
        else:
            if list(v) != [1, 0, 0, 1, 0, 0]:
                out.append(("matrix", list(v)))
    return [(n, v) for n, v in out if not (n == "translate" and v[0] == 0 and v[1] == 0)]


def _fn_text(name, v):
    if name == "translate":
        return f"translate({_fmt(v[0])} {_fmt(v[1])})"
    if name == "rotate":
        return f"rotate({' '.join(_fmt(x) for x in v)})"
    if name == "scale":
        return f"scale({_fmt(v[0])} {_fmt(v[1])})"
    return f"matrix({' '.join(_fmt(x) for x in v)})"


def _fmt(v):
    s = f"{round(float(v), 4):.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


# ---------------------------------------------------------------- writing the still svg

_PREFIXES = {"http://www.w3.org/XML/1998/namespace": "xml", "http://www.w3.org/1999/xlink": "xlink"}


def _attr_name(k):
    """xml: and xlink: keep their prefix (xlink:href must still resolve); other names drop the namespace."""
    if k.startswith("{"):
        ns, local = k[1:].split("}", 1)
        if ns in _PREFIXES:
            return f"{_PREFIXES[ns]}:{local}"
    return _local(k)


def _write(el, out):
    tag = _local(el.tag)
    out.append("<" + tag)
    if el.tag.startswith("{") and tag == "svg" and el.tag[1:].split("}", 1)[0] == SVG_NS and not el.get("xmlns"):
        out.append(f' xmlns="{SVG_NS}"')
    if tag == "svg" and any(k.startswith("{http://www.w3.org/1999/xlink}") for e in el.iter() for k in e.attrib):
        out.append(' xmlns:xlink="http://www.w3.org/1999/xlink"')
    for k, v in el.attrib.items():
        out.append(f' {_attr_name(k)}="{_esc(v, True)}"')
    if len(el) == 0 and not el.text:
        out.append("/>")
        return
    out.append(">" + _esc(el.text or ""))
    for ch in el:
        _write(ch, out)
        out.append(_esc(ch.tail or ""))
    out.append(f"</{tag}>")


def _esc(s, attr=False):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    if attr:
        s = s.replace('"', "&quot;").replace("\t", "&#9;").replace("\n", "&#10;").replace("\r", "&#13;")
    return s
