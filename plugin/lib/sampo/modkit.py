"""T-5267. The UI poll reads a private, bounded rendering of the 15 live feed panels.
Only the existing detached Board refresh collects or paints. One recent width per project.
"""
import base64
import hashlib
import json
import os
import struct
import time
import unicodedata

from sampo import core as c

MIN_COLS, MAX_COLS = 20, 120  # one pane in panelcells.layout
LEASE_S, MAX_BYTES, FRAMES = 120, 8 << 20, 3
_REQUEST, _CACHE = "kit-request.json", "kit.json"
_LIGHT = ":light"  # T-13718: ends the scope of pictures drawn for a light terminal, so a dark pane never shows them


def _path(p, name):
    return os.path.join(p.dir, "cache", name)


def _scope(p):
    """A project or redaction change invalidates cached pictures before the next draw."""
    if c.read_meta(p).get("sensitive"):
        return None
    return hashlib.sha256(json.dumps([p.slug, c.private_terms()]).encode()).hexdigest()


def _wanted(p, ttl):
    """The pane's last request while it is fresh: its width, or [width, "light"] from a pane in the light look (T-13718)."""
    try:
        with c.open_regular(_path(p, _REQUEST)) as f:
            if 0 <= time.time() - os.fstat(f.fileno()).st_mtime < ttl:
                want = json.loads(f.read(32))
                width = want[0] if isinstance(want, list) and want[1:] == ["light"] else want
                if type(width) is int and MIN_COLS <= width <= MAX_COLS:
                    return want
    except (OSError, ValueError):
        pass
    return None


def _want(cols, light):
    return [cols, "light"] if light else cols


def request(p, cols, light=False):
    if os.environ.get("FOREMAN_NO_BACKGROUND") or not MIN_COLS <= cols <= MAX_COLS:
        return
    if _wanted(p, LEASE_S // 2) != _want(cols, light) and _scope(p):
        c.write_atomic(_path(p, _REQUEST), json.dumps(_want(cols, light)), durable=False, mode=0o600)


def view(p, cols, have=None, svg=False, light=False):
    """Only the small header is read for unchanged polls. The whole file is one atomic JSON object."""
    empty = dict(cols=cols, digest="", panels=[])
    try:
        with c.open_regular(_path(p, _CACHE)) as f:
            st = os.fstat(f.fileno())
            if st.st_mode & 0o077 or st.st_uid != os.getuid():
                return empty
            if st.st_size > MAX_BYTES or not 0 <= time.time() - st.st_mtime < LEASE_S:
                return empty
            head = json.loads(f.readline(65536).rstrip().removesuffix(b",") + b"}")
            if set(head) != {"scope", "cols", "panels", "digest"}:
                return empty
            scope = head.pop("scope")
            if head["cols"] != cols or not scope or _scope(p) != scope.removesuffix(_LIGHT) or scope.endswith(_LIGHT) != light:
                return empty
            if have == head["digest"]:
                return head
            body = f.read(MAX_BYTES)
            if hashlib.sha256(body).hexdigest() != head["digest"]:
                return empty
            payload = json.loads(b"{" + body)
            head["frames"] = payload["frames"]
            if svg:
                head["svg"] = payload["svg"]
            return head
    except (OSError, ValueError, KeyError, TypeError, AttributeError, c.PrivateTermsUnreadable, RecursionError):
        return empty


def _cells(rows, cols):
    """RasterProps: little-endian u32 character, ink and ground. Preserve a wide glyph's two slots."""
    buf = bytearray()
    for row in rows:
        start = len(buf)
        for text, fg, bg in row:
            ink = int((fg or "#ffffff")[1:], 16)
            ground = int(bg[1:], 16) if bg else 0x1000000
            for ch in text:
                wide = unicodedata.east_asian_width(ch) in "WF"
                valid = (ord(ch) <= 0xffff and ch.isprintable() and not wide
                         and unicodedata.category(ch)[0] not in "MC")
                buf.extend(struct.pack("<III", ord(ch) if valid else 63, ink, ground))
                if wide:
                    buf.extend(struct.pack("<III", 32, ink, ground))
        if len(buf) - start != cols * 12:
            raise ValueError("unexpected Raster width")
    return base64.b64encode(buf).decode("ascii")


def _snapshot(p, extras):
    """Reuse the Board cache. Never probe models, contact a forge or merge machine job lists."""
    from sampo import board
    data = dict(extras)
    for key in ("lanes", "train", "loop", "asks", "usage", "guard", "bigs", "bigs_more", "sessions"):
        try:
            data[key] = board.PARTS[key](p)
        except Exception:
            data[key] = None
    sessions = data.get("sessions") or {}
    data["sessions"] = {"rows": [r for r in sessions.get("rows") or [] if r.get("mine") and r.get("project") == p.slug],
                        "agents": sessions.get("agents") or []}  # T-12917: the roster stays with the pane's own rows
    # The local shipped tip is evidence of a push. Do not guess CI
    # success or contact the remote to fill in a missing tip.
    from sampo import release
    try:
        sha = board._git(p.root, "rev-parse", "--verify", "-q", release.SHIPPED_TIP + "^{commit}")
        if sha:
            data["ship"] = dict(sha=sha[:7])
    except Exception:
        pass
    models = {}
    for e in c.ledger_tail(p, 300):
        row = e.get("data") or {}
        if isinstance(row, dict) and isinstance(row.get("model"), str) and row["model"]:
            models[row["model"]] = dict(name=row["model"], last_call=e.get("ts"), where="ledger")
    return dict(project=dict(slug=p.slug), board=data, models=list(models.values()))


def _draw(snapshot, cols, light=False):
    from sampo import panelcells, panelfeed, panels
    kit = panels.kit()
    spec = panelfeed.spec(snapshot)
    theme = kit.theme("board", "light" if light else "dark")
    loops = panelcells.frames(spec, cols, FRAMES, theme=theme, body_only=True)
    entries, frames, images = [], {}, {}
    for i, (key, panel) in enumerate(zip(panelfeed.PARTS, spec["panels"])):
        kind = panel["kind"]
        entries.append(dict(key=key, n=i + 1, kind=kind, title=panel["title"], what=kit.KINDS[kind]["brief"],
                            accent=i % 6, stat=panel.get("stat", ""), foot=panel.get("foot", "")))
        frames[key] = [_cells(grid[i], cols) for grid in loops]
        image = kit.panel_svg(panel, theme, i + 1, f"mod{i}-", body_only=True)
        if len(image) >= 131072:
            raise ValueError("oversized kit SVG")
        images[key] = image
    return entries, frames, images


def refresh(p, extras):
    """Fresh request only. Losing this optional cache never breaks the ordinary Board."""
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        return
    want = _wanted(p, LEASE_S)
    if not want:
        return
    light = isinstance(want, list)
    cols = want[0] if light else want
    scope = _scope(p)
    if not scope:
        return
    entries, frames, images = _draw(_snapshot(p, extras), cols, light)
    body = json.dumps(dict(frames=frames, svg=images), separators=(",", ":"))[1:]
    head = dict(cols=cols, panels=entries, scope=scope + _LIGHT * light, digest=hashlib.sha256(body.encode()).hexdigest())
    text = json.dumps(head)[:-1] + ",\n" + body
    if len(text) <= MAX_BYTES and scope == _scope(p) and want == _wanted(p, LEASE_S):
        c.write_atomic(_path(p, _CACHE), text, durable=False, mode=0o600)
