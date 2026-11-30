"""T-6518 with T-7379 (batch T-8317): the visual-variety layer that every picture Sampo draws can pass through.

pick(subject, recent) chooses a (kind, style, density) for a subject from the art engine's kinds and the style packs.
It is deterministic for the same subject and the same recent history, and it avoids what recent pictures used: a
penalty that grows with how often, and how lately, a signature, kind or style came up. Nothing is hard-banned, so a
small kind list never deadlocks.

remember(path, pick) appends one record to a per-repo JSON-lines ring (memory_path); recent(path) reads the last
WINDOW of them and skips a damaged line instead of failing.

writer(subject, ask, recent) is the scene-graph writer: ask(prompt) -> text is the model seam (a local model when the
caller passes one). With no ask, or an answer that is not a kind and a density from the engine's own lists, the
deterministic pick stands and the record says why.

judge(svg, recent_svgs, ask) scores one picture from 0 to 1: enough drawn shapes, at least two colours, and not
alike a recent picture. A model judge (ask) can only lower the score, never raise it.
"""
import json
import os
import random
import re
import xml.etree.ElementTree as ET

import artkit
import panelkit

WINDOW = 24  # how many recent picks the penalty and the judge's novelty look back over
MIN_SHAPES = 8  # fewer drawn shapes than this is a blank picture
DENSITIES = (3, 5, 7)
STYLES = panelkit.STYLES_NAMES
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
ALIKE = 0.9  # a picture whose shape signature overlaps a recent one this much looks alike


def memory_path(repo):
    """The per-repo memory file: <repo>/.sampo/state/variety.jsonl (created on the first remember)."""
    return os.path.join(repo, ".sampo", "state", "variety.jsonl")


def _sig(kind, style, density):
    return f"{kind}|{style}|{density}"


def _record(p):
    return {"sig": _sig(p["kind"], p["style"], p["density"]), "kind": p["kind"], "style": p["style"],
            "density": p["density"]}


def pick(subject, recent=(), kinds=artkit.ENGINE_KINDS, styles=STYLES):
    """{kind, style, density, sig} for subject: the candidate the recent window used least; ties go to the subject's
    own seed order, so the same subject and history always draw the same pick."""
    cands = [(k, s, d) for k in kinds for s in styles for d in DENSITIES]
    random.Random(artkit.subject_seed(subject)).shuffle(cands)
    sig_w, kind_w, style_w = {}, {}, {}
    window = list(recent)[-WINDOW:]
    for i, rec in enumerate(window):  # oldest first: a newer use weighs more
        w = 1 + i / WINDOW
        sig = rec.get("sig") or _sig(rec.get("kind"), rec.get("style"), rec.get("density"))
        sig_w[sig] = sig_w.get(sig, 0) + w
        kind_w[rec.get("kind")] = kind_w.get(rec.get("kind"), 0) + w
        style_w[rec.get("style")] = style_w.get(rec.get("style"), 0) + w

    def penalty(c):
        k, s, d = c
        return sig_w.get(_sig(k, s, d), 0) + 0.5 * kind_w.get(k, 0) + 0.25 * style_w.get(s, 0)
    k, s, d = min(cands, key=penalty)  # min keeps the first of equals: the seed's own order
    return {"kind": k, "style": s, "density": d, "sig": _sig(k, s, d)}


def remember(path, p):
    """Append one pick to the ring at path (the directory is made if it is missing). A path whose file, state directory
    or .sampo directory is a symlink is refused: the memory lives in the repo, and a committed link must not send the
    write elsewhere. The file is trimmed back to the window once it has grown well past it, so reads stay short."""
    d = os.path.dirname(path)
    for part in (path, d, os.path.dirname(d)):  # the file, .sampo/state and .sampo (memory_path's layout)
        if os.path.islink(part):
            raise ValueError("the variety memory path has a symlink: refused")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(_record(p), sort_keys=True) + "\n")
    if os.path.isfile(path):
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        if len(lines) > 4 * WINDOW:
            with open(path, "w", encoding="utf-8") as f:
                f.writelines(lines[-WINDOW:])


def recent(path, n=WINDOW):
    """The last n remembered picks, oldest first; a missing file is empty and a damaged line is skipped."""
    if not os.path.isfile(path):
        return []
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if isinstance(rec, dict) and all(isinstance(rec.get(k), str) and rec.get(k)
                                             for k in ("kind", "style")) and isinstance(rec.get("sig", ""), str):
                out.append(rec)
    return out[-n:]


SCENE_PROMPT = ("Choose one picture kind for the subject below, from: {kinds}; and a density from 1 to 9. "
                'Answer with JSON only: {{"kind": "<kind>", "density": <number>}}.\nSubject: {subject}')


def _scene(raw):
    """(kind, density, why): the model's answer checked against the engine's own lists, or why it is refused."""
    try:
        obj = json.loads(raw)
    except (TypeError, ValueError):
        return None, None, "the answer is not JSON"
    if not isinstance(obj, dict):
        return None, None, "the answer is not an object"
    kind, density = obj.get("kind"), obj.get("density")
    if kind not in artkit.ENGINE_KINDS:
        return None, None, f"kind {kind!r} is not an engine kind"
    if not isinstance(density, int) or isinstance(density, bool) or not 1 <= density <= 9:
        return None, None, "density is not a whole number from 1 to 9"
    return kind, density, ""


def writer(subject, ask=None, recent_picks=()):
    """The scene graph for subject: {kind, style, density, sig, source, why}. recent_picks is the history pick() avoids.
    source is "model" only when ask's answer passes the checks; otherwise "deterministic" with the reason."""
    base = pick(subject, recent_picks)
    if ask is None:
        return dict(base, source="deterministic", why="no model asked")
    try:
        raw = ask(SCENE_PROMPT.format(kinds=", ".join(artkit.ENGINE_KINDS), subject=" ".join(str(subject).split())))
    except Exception as e:  # a model that is down, slow or refusing: the deterministic pick is the answer
        return dict(base, source="deterministic", why=f"model failed ({type(e).__name__})")
    kind, density, why = _scene(raw)
    if kind is None:
        return dict(base, source="deterministic", why=why)
    return dict(kind=kind, style=base["style"], density=density, sig=_sig(kind, base["style"], density),
                source="model", why="")


def _parse(text):
    """The root element of an SVG string. A DOCTYPE or an entity is refused before parsing: the stdlib parser would
    expand it (defusedxml is not installed here), and a picture never needs one."""
    if re.search(r"<!\s*(DOCTYPE|ENTITY)", text, re.IGNORECASE):
        raise ET.ParseError("a DOCTYPE or entity is refused")
    return ET.fromstring(text)


def _shapes(root):
    return [e for e in root.iter() if e.tag.rsplit("}", 1)[-1] in artkit.SHAPE_TAGS]


def _colours(shapes):
    out = set()
    for e in shapes:
        for attr in ("fill", "stroke"):
            out.update(c.lower() for c in HEX.findall(e.get(attr) or ""))
    return out


def _signature(shapes):
    return {(e.tag.rsplit("}", 1)[-1], e.get("fill"), e.get("stroke")) for e in shapes}


def judge(svg, recent_svgs=(), ask=None):
    """{score, reasons}: 0 for a picture that is not SVG or is blank; else shape count, colour spread and novelty
    against recent_svgs (Jaccard overlap of shape signatures) multiplied together, each capped at 1."""
    text = svg.decode("utf-8", "replace") if isinstance(svg, bytes) else str(svg)
    try:
        root = _parse(text)
    except ET.ParseError:
        return {"score": 0.0, "reasons": ["not well-formed SVG"]}
    shapes = _shapes(root)
    if len(shapes) < MIN_SHAPES:
        return {"score": 0.0, "reasons": [f"blank: {len(shapes)} shapes, need {MIN_SHAPES}"]}
    reasons = []
    colours = _colours(shapes)
    spread = min(1.0, max(0, len(colours) - 1) / 2)
    if spread < 1:
        reasons.append(f"{len(colours)} colour(s): a flat picture")
    variety = min(1.0, len(shapes) / 24)
    mine = _signature(shapes)
    alike = 0.0
    for other in recent_svgs:
        try:
            theirs = _signature(_shapes(_parse(other.decode("utf-8", "replace")
                                               if isinstance(other, bytes) else str(other))))
        except ET.ParseError:
            continue
        union = mine | theirs
        if union:
            alike = max(alike, len(mine & theirs) / len(union))
    if alike >= ALIKE:
        reasons.append(f"looks alike a recent picture ({alike:.2f} overlap)")
    score = variety * spread * (1 - alike)
    if ask is not None:
        try:
            model = float(json.loads(ask(f"Score this picture from 0 to 1 for variety and clarity: {len(shapes)} "
                                         f"shapes, {len(colours)} colours. Answer with the number only.")))
            if 0 <= model <= 1:
                score = min(score, model)  # the model can lower a score, never raise one
        except Exception:
            reasons.append("model judge gave no usable score; the heuristic stands")
    return {"score": round(score, 3), "reasons": reasons}
