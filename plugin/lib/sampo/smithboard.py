"""T-5268: the live Board feed in Smith Code. The Feed thread collects snapshots. A visible panel's
kit cells are cached by its content, dimensions and phase. The terminal owns the frame and the keys."""
import math
import os
import re
import threading
import time

from sampo import smithtui as T

HOME = re.compile(r"/(?:home|Users)/[^/\s\"']+")
TASK = re.compile(r"\bT-\d+\b")


def s(x, n=60):
    """x as one line of at most n cells, a home path cut to ~ (the Board's str)."""
    return T.fit(HOME.sub("~", " ".join(str("" if x is None else x).split())), n)


def _num(x, d=0.0):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else d


def _int(x):
    return max(0, int(round(_num(x))))


def _d(x):
    return x if isinstance(x, dict) else {}


def _l(x):
    return x if isinstance(x, list) else []


def _cols(w, n):
    return max(1, min(n, 3 if w >= 180 else 2 if w >= 110 else 1))


# T-5268: the feed supplies the panel data, titles and captions. Keep the terminal's own chrome.
KEYS = T.BOARD_PANELS


def _task(st):
    t = TASK.search(str(st.task or ""))
    return t.group(0) if t else s(st.task, 12) if st.task else ""


def _snapshot(st, source):
    """Overlay this run on a copy. The collector's project snapshot is shared with the Feed thread."""
    board = dict(_d(source.get("board")))
    if st.request:
        board.pop("loops", None)
        board["loop"] = dict(id=_task(st), words=st.request, title=_d(st.plan).get("title"),
                             stage={"planning": "planned", "running": "active", "fixing": "verifying",
                                    "closed": "done"}.get(st.status, st.status),
                             criteria=[dict(text=c.get("text"), ok=c.get("state") == "pass") for c in st.criteria],
                             steps=[dict(text=x.get("text"), done=x.get("state") == "done" or st.status == "closed",
                                         current=x.get("state") == "now") for x in st.steps])
        prior = [r for r in _l(board.get("lanes")) if _d(r).get("task") != _task(st)]
        files = set(st.stat) | {p for paths in st.files.values() for p in _l(paths) if isinstance(p, str)}
        # The shared lane feed uses the file count. It does not need the raw file paths.
        prior.append(dict(task=_task(st) or "this run", state=st.status, more=len(files)))
        board["lanes"] = prior
    if not _d(board.get("tests")).get("modules") and st.criteria:
        board["tests"] = dict(modules=[dict(name=c.get("text"), state=c.get("state")) for c in st.criteria])
    if not board.get("commands") and st.verify:
        board["commands"] = [dict(cmd=v.get("cmd") or v.get("label"), ok=not v.get("exit")) for v in st.verify[-8:]]
    return dict(source, board=board)


def _order(st, m, keys):
    # An explicit layout is authoritative. Keep run and failure focus on the built-in grid.
    layout = m["layout"]
    if layout:
        shown = T.board_panels(layout=layout)
        if layout.get("from") != "builtin":
            return [k for k in shown if k in keys]
        keys = [k for k in keys if k in shown]
    return sorted(keys, key=lambda k: 0 if k == "loop" and st.request else 1 if k in m["urgent"]
                  else 2 if k in m["active"] else 3)


def model(st, app=None):
    """Compute the read-only projection once for each revision. No collectors run on the drawing path."""
    from sampo import panelfeed
    feed = getattr(app, "board_feed", None)
    key = (id(feed), getattr(feed, "rev", 0), id(st), st.rev, st.status)
    hit = getattr(app, "board_model", None)
    if hit and hit[0] == key:
        return hit[1]
    snap = _snapshot(st, _d(getattr(feed, "snap", None)))
    board = snap["board"]

    def empty(name, kind):
        return dict(title=name.capitalize(), kind=kind, empty="Snapshot unavailable")

    try:
        spec = panelfeed.spec(snap, on_error=empty)
        m = dict(zip(panelfeed.PARTS, spec["panels"]))
    except Exception:  # A private-terms failure must never fall back to the unredacted input.
        m = {name: empty(name, kind) for name, kind in panelfeed.PARTS.items()}
    m["layout"] = _d(board.get("layout"))
    tests = _d(board.get("tests"))
    m["urgent"] = {"tests"} if any(_d(x).get("state") == "fail" for x in _l(tests.get("modules"))) else set()
    work = {"lanes": any(_d(x).get("state") == "building" for x in _l(board.get("lanes"))),
            "train": _d(board.get("train")).get("running"), "tests": tests.get("running"), "loop": board.get("loop")}
    m["active"] = {k for k, v in work.items() if v}
    m["sig"] = {k: repr(m[k]) for k in KEYS}
    if app is not None:
        app.board_model = (key, m)
    return m


class Feed:
    """The project's live snapshot, read on a thread: never on the drawing path (a cold read is seconds of CPU)."""
    REFRESH = 30.0  # seconds between reads while a run is live
    IDLE = 300.0  # and while nothing is: an idle screen costs a read each five minutes, not each 30 s
    SLOW = 600.0  # the stats (every card and moon file read) at most this often: they cost the most

    def __init__(self, root=None, snap=None):
        self.root, self.snap, self.rev, self.at, self.busy = root, snap, 1 if snap else 0, -math.inf, False
        self.slow_at = -math.inf

    @classmethod
    def fixed(cls, snap):
        return cls(None, snap)

    def want(self, now, live=True):
        if self.busy or not self.root or now - self.at < (self.REFRESH if live else self.IDLE):
            return
        self.at, self.busy = now, True
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        try:
            from sampo import core, live
            p = core.find_project(self.root, create=False)
            if p is None:
                return
            old, now = _d(self.snap), time.monotonic()
            slow, snap = now - self.slow_at >= self.SLOW or "stats" not in old, {}
            for name, fn in live.COLLECTORS.items():
                if name == "stats" and not slow:
                    snap[name] = old["stats"]
                    continue
                try:
                    snap[name] = fn(p)
                except Exception:  # as live.snapshot: a collector that raises leaves its field empty
                    snap[name] = live.EMPTY.get(name, [])
            self.slow_at = now if slow else self.slow_at
            if snap != self.snap:  # the same content again is no news: no new rev, so no redraw
                self.snap, self.rev = snap, self.rev + 1
        except Exception:
            pass
        finally:
            self.busy = False


def fresh(app):
    """True once per new snapshot (the loop redraws); asks for the next read while the Board is on screen."""
    feed = getattr(app, "board_feed", None)
    if feed is None:
        return False
    if getattr(app, "board", False) and getattr(app, "mode", "main") == "main":
        st = getattr(app, "state", None)
        feed.want(time.monotonic(), getattr(app, "running", lambda: False)() or getattr(st, "status", "") in T.LIVE)
    if feed.rev != getattr(app, "board_rev", 0):
        app.board_rev = feed.rev
        return True
    return False


# ---------------------------------------------------------------- the grid and the chrome

def _grid_rows(order, layout, width):
    """Group whole panels like the mod's gridRows. A short row still uses the full screen width."""
    cols = _cols(width, len(order))
    settings, spans = _d(layout.get("panels")), _d(layout.get("span"))
    rows, used = [], 0
    for key in order:
        raw = _d(settings.get(key)).get("span", spans.get(key))
        span = min(cols, raw) if type(raw) is int and raw > 0 else 1
        if not rows or used + span > cols:
            rows.append([])
            used = 0
        rows[-1].append((key, span))
        used += span
    for row in rows:
        room, total = width - len(row) + 1, sum(span for _, span in row)
        widths = [room * span // total for _, span in row]
        extra = room - sum(widths)
        if total == len(row):  # Equal columns align to the header. Its last column owns any spare cells.
            widths[-1] += extra
        else:
            for i in range(extra):
                widths[i] += 1
        yield [(key, widths[i]) for i, (key, _) in enumerate(row)]


def draw(cv, st, app, cfg, grid, y0, body_h, w):
    """The pictures on the grid from row y0, body_h rows: whole rows, the scroll's; the order drawn."""
    m = model(st, app)
    keys = list(dict.fromkeys(k for k in grid if k in KEYS)) or KEYS
    order = _order(st, m, keys)
    if not order:
        if app is not None:
            app.scroll = 0
        cv.put(y0, 2, "All Board panels hidden by layout", "dim")
        return []
    groups = list(_grid_rows(order, m["layout"], w))
    rows = len(groups)
    vis = min(rows, rows if rows * 16 + rows - 1 <= body_h else max(1, body_h // 17))
    note_y = y0 + body_h - 1 if vis < rows else None  # a scrolled grid says so on its own row, never on a frame
    ph = (body_h - (vis - 1) - (vis < rows)) // vis
    top = max(0, min(getattr(app, "scroll", 0) or 0, rows - vis))
    cache = {}
    if app is not None:
        app.scroll = top
        look = (id(cfg), id(cfg.get("theme")), cfg.get("preset"))
        if getattr(app, "board_look", None) != look:
            app.board_cache, app.board_look = {}, look
        cache = app.board_cache
    fx = T.current()
    moving = (app is not None and fx.moving and st.status in T.LIVE
              and m["layout"].get("motion", "full") == "full")
    phase = 0.0
    if moving:
        from sampo import panels
        # Three samples per kit loop like the mod. The terminal's fast clock does not rasterize 15 panels a tick.
        loop = panels.kit().LOOP_S
        phase = int((fx.t % loop) * 3 / loop) / 3
    for r in range(top, top + vis):
        x, y = 0, y0 + (r - top) * (ph + 1)
        for i, (k, ww) in enumerate(groups[r]):
            t = phase if m[k].get("data") else 0.0
            sig = (m["sig"][k], ww, ph, order.index(k) + 1, t)
            hit = cache.get(k)
            if not hit or hit[0] != sig:
                hit = cache[k] = (sig, panel(k, m[k], cfg, ww, ph, order.index(k) + 1, t))
            pc = hit[1]
            for rr in range(pc.h):
                if 0 <= y + rr < cv.h:
                    cv.cells[y + rr][x:x + pc.w] = pc.cells[rr]
                    cv.bg[y + rr][x:x + pc.w] = pc.bg[rr]
            lo, hi = getattr(pc, "gap", (0, 0))
            if moving and hi - lo >= 9:  # a comet runs a live board's footers, in the row above the frame
                cv.put(y + pc.h - 2, x + lo + int(fx.t * 8 + i * 7) % (hi - lo - 2), "━━━", T.BOARD_INKS[KEYS.index(k) % len(T.BOARD_INKS)])
            x += ww + 1
    if note_y is not None:
        above = sum(map(len, groups[:top]))
        more = sum(map(len, groups[top + vis:]))
        segs = ([(f"↑ {above} above", "dim")] if top else []) + ([("  ", "text")] if top and more else []) + \
            ([(f"↓ {more} more", "dim")] if more else []) + [("  ", "text"), (" ↑↓ ", "cap"), (" scroll", "dim")]
        cv.line(note_y, max(2, w - 2 - sum(T.width(t) for t, _ in segs)), segs, w - 2)
    return order


def _whole(pc, y, x, segs, right):
    """segs at (y, x) only when all of them fit before right: words are shown whole or not at all."""
    if x + sum(T.width(t) for t, _ in segs) > right:
        return x
    for t, style in segs:
        x = pc.put(y, x, t, style)
    return x


def _parts(parts, n):
    """As many whole parts, joined with " · ", as fit in n cells: a caption never ends cut."""
    out = ""
    for p in parts:
        nxt = f"{out} · {p}" if out else p
        if T.width(nxt) > n:
            break
        out = nxt
    return out


def _frame(pc, top, bottom, rows, cfg):
    """The panel's hairline frame in the `border` setting; rounded, the default, draws square as the web Board's."""
    w, border = pc.w, cfg.get("border")
    tl, tr, bl, br, hz, vt = T.BORDERS["square" if border not in T.BORDERS or border == "rounded" else border]
    for y, (a, b) in ((top, (tl + hz, hz + tr)), (bottom, (bl + hz, hz + br))):
        pc.put(y, 0, a, "bracket")
        pc.put(y, 2, hz * (w - 4), "line")
        pc.put(y, w - 2, b, "bracket")
    for y in range(top + 1, bottom):
        style = "bracket" if y in rows else "line"
        pc.put(y, 0, vt, style)
        pc.put(y, w - 1, vt, style)


def _body(pc, data, cfg, phase):
    """Fit the complete kit body between the frame's rails, including on a short terminal."""
    from sampo import panelcells, panels
    kit = panels.kit()
    w, h = kit.size_of(data)
    bw, bh = w - 2 * kit.PAD, h - kit.HEAD - (kit.FOOT if data.get("foot") else 12)
    cols = min(120, pc.w, int(2 * pc.h * bw / bh))
    if cols < 20:
        pc.put(0, 0, s(data.get("empty") or data.get("stat"), pc.w), "muted")
        return
    colour = T.col(cfg, "accent") is not None
    theme = kit.theme("board", "light" if cfg.get("preset") in ("board_paper", "paper") else "dark")
    rows = panelcells.grid({"panels": [data]}, cols, phase, theme=theme, depth=24 if colour else 0, body_only=True)[0]
    for y, row in enumerate(rows, max(0, (pc.h - len(rows)) // 2)):
        x = (pc.w - cols) // 2
        for run in row:
            text, fg, bg = run
            x = pc.put(y, x, text, T.rgb(fg, bg, run.bold) if colour else "text")


def panel(key, d, cfg, w, h, n, phase=0.0):
    """One picture in the Board's chrome, w×h: its number, name, label, the picture, its caption and stat."""
    name = d["title"].upper()
    ink = T.BOARD_INKS[KEYS.index(key) % len(T.BOARD_INKS)]
    label, foot, stat = d["kind"], d.get("foot") or "", d.get("stat") or ""
    pc = T.Canvas(w, h)
    pc.tint(0, 0, h, w, T.col(cfg, "panel", "bg"))
    chip = f" {n:02d} "
    if h < 5 or w < 8:
        pc.line(0, 0, [(chip, f"chip_{ink}"), (f" {name}", "strong")], w)
        return pc
    py = 3 if h >= 12 else 2
    sub = T.Canvas(w - 4, max(1, h - 2 - py))
    try:
        _body(sub, d, cfg, phase)
    except Exception as e:  # a picture that can't draw says why, in its own frame
        sub = T.Canvas(w - 4, max(1, h - 2 - py))
        foot = f"Panel unavailable ({type(e).__name__})"
    for r in range(min(sub.h, h - 2 - py)):
        pc.cells[py + r][2:2 + sub.w] = sub.cells[r]
        for c, bg in enumerate(sub.bg[r]):
            if bg is not None:
                pc.bg[py + r][2 + c] = bg
    _frame(pc, 0, h - 1, (1, h - 2), cfg)
    x = pc.put(1, 2, chip, f"chip_{ink}")
    x = pc.put(1, x, f" {name}", "strong", right=w - 2)
    label = s(label, 28).upper()
    if label and w - 2 - T.width(label) - x >= 2:
        pc.put(1, w - 2 - T.width(label), label, ink)
    sx, stat = w - 2, s(stat, max(0, w // 2))
    if stat:
        sx = w - 2 - T.width(stat)
        pc.put(h - 2, sx, stat, ink)
    end = pc.put(h - 2, 2, T.fit(foot, sx - 4), "dim")
    pc.gap = (end + 2, sx - 2)  # the footer's free cells: a live board's comet runs there, never on the frame
    return pc


# ---------------------------------------------------------------- the framed header

def _strip(st, fx):
    """The header's stats: the run's status chip, then small dim labels and their values."""
    chip = T.STATUS_CHIP.get(st.status, "chip_todo")
    status = f" {fx.spin()} {st.status.upper()} " if st.status in T.LIVE and fx.moving else f" {st.status.upper()} "
    paths = {p for v in st.files.values() for p in _l(v)} | set(st.stat)
    add, rm = (sum(_int((_l(v) + [0, 0])[i]) for v in st.stat.values()) for i in (0, 1))
    passed = sum(c.get("state") == "pass" for c in st.criteria)
    value = lambda v: (v, "strong") if v else ("–", "dim")
    return [[(status, chip)],
            [("TASK ", "dim"), value(_task(st))],
            [("STEP ", "dim"), value(f"{st.step}/{len(st.steps)}" if st.steps else "")],
            [("CHECKS ", "dim"), value(f"{passed}/{len(st.criteria)}" if st.criteria else "")],
            [("FILES ", "dim"), value(f"{len(paths)}" if paths else "")] + ([(f" +{add} −{rm}", "dim")] if paths and st.stat else []),
            [("TOKENS ", "dim"), value(T.human(sum(st.tokens)) if sum(st.tokens) else "")]]


def header(cv, st, app, cfg):
    """The Board's framed header, rows 0-3: the wordmark on the frame with the project and where the run runs, the
    stats on the grid's columns, the task now, and an amber callout only when something needs the user."""
    w, fx = cv.w, T.current()
    cv.tint(0, 0, 4, w, T.col(cfg, "panel", "bg"))
    _frame(cv, 0, 3, (1, 2), cfg)
    brand = " ⊖ SAMPO CODE "  # T-2876: the anvil-stone mark
    a, b, glow, ink = fx.c("accent"), fx.c("accent2"), fx.c("glow"), T.col(fx.cfg, "brand")
    live = fx.moving and st.status in T.LIVE  # a still screen's name holds still: its 10 s redraw writes nothing
    sweep = (fx.t % 7) / 1.4 * (len(brand) + 8) - 4 if live else -99  # a glint crosses the name now and then
    for i, ch in enumerate(brand):
        bg = T.mix(T.mix(a, b, i / (len(brand) - 1)), glow, 0.55 * max(0.0, 1 - abs(i - sweep) / 3))
        cv.put(0, 2 + i, ch, T.rgb(fg=ink, bg=bg, bold=True) if bg else "brand")
    x = 2 + len(brand)
    clock = T.elapsed(st, app)
    bits = [st.worker and f"worker {st.worker}" or st.model or "", st.containment or "", clock and f"⏱ {clock}"]
    for drop in ((), (2,), (2, 0), (2, 0, 1)):  # the clock goes first, then the worker: the containment stays
        right = "   ".join(v for i, v in enumerate(bits) if v and i not in drop)
        if not right or x + 2 + T.width(right) + 2 <= w - 3:
            break
    end = w - 2
    if right:
        end = cv.put(0, w - 4 - T.width(right), f" {right} ", "dim") - T.width(right) - 2
    root = getattr(app, "root", None)
    project = os.path.basename(os.path.abspath(str(root))) if root else ""  # a root like a/b/.. names b's parent
    if project:
        _whole(cv, 0, x + 1, [(" PROJECT ", "dim"), (f"{project} ", "strong")], end - 1)
    cols = _cols(w, len(set(k for k in ((cfg.get("layout") or T.DEFAULTS["layout"]).get("grid") or KEYS)
                            if k in KEYS)) or 9)
    pw, items = (w - (cols - 1)) // cols, _strip(st, fx)
    if cols == 1:  # one column: the stats packed by their own widths, details then whole stats dropped, a … says so
        wid, cut = lambda segs: sum(T.width(t) for t, _ in segs), False
        while len(items) > 1 and sum(map(wid, items)) + 2 * (len(items) - 1) > w - 4:
            long = [i for i, segs in enumerate(items) if len(segs) > 2]
            if long:
                items[long[-1]] = items[long[-1]][:2]
            else:
                items = items[:-2 if cut else -1] + [[("…", "dim")]]
                cut = True
        gap, x = (w - 4 - sum(map(wid, items))) / max(1, len(items) - 1), 2
        for i, segs in enumerate(items):
            _whole(cv, 1, int(x + i * gap), segs, w - 2)
            x += wid(segs)
        items = []
    while len(items) > 1 and pw // -(-len(items) // cols) < 16:  # a stat never shares less than 16 cells
        items.pop()
    k = max(1, -(-len(items) // cols))
    slot = pw // k
    for i, segs in enumerate(items):  # each stat whole, its detail first to go: FILES 3 +56 −3, then FILES 3
        x = (i // k) * (pw + 1) + 2 + (i % k) * slot
        for n in range(len(segs), min(2, len(segs)) - 1, -1):
            if _whole(cv, 1, x, segs[:n], min(w - 2, x + slot - 1)) != x:
                break
    need = None
    try:
        need = T.card(st, app)
    except Exception:
        need = None
    callout = s(f" ⚠ NEEDS YOU · {need[1]}: {need[2][0][1]} ", max(12, w // 2)) + " " if need else ""
    right = w - 2 - (T.width(callout) + 1 if callout else 0)
    x = cv.put(2, 2, " NOW ", "chip_cyan")
    tickets, rail = list(getattr(app, "tickets", None) or []), []  # T-1350: the requests that run after this one
    for n in range(min(len(tickets), len(T.CIRCLED)), 0, -1):  # whole tickets, at most half the strip; the rest counted
        rail = [("NEXT ", "dim")] + [seg for i, t in enumerate(tickets[:n]) for seg in (
            (f"{T.CIRCLED[i]} ", "accent"), (T.fit(T._one_line(t), 24) + "  ", "text"))] + \
            ([(f"+{len(tickets) - n} ", "dim")] if len(tickets) > n else [])
        if sum(T.width(t) for t, _ in rail) <= (right - x) // 2:
            break
    else:
        rail = []
    rw = sum(T.width(t) for t, _ in rail)
    if rail:
        cv.line(2, right - rw, rail, right)
        right -= rw + 1
    receipt = next((e.get("text") for e in reversed(st.log) if e.get("kind") == "receipt"), None) \
        if st.status == "closed" else None
    if receipt:  # T-1305: the closed run's receipt, the line the scrollback keeps: whole parts, the title only whole
        room = right - x - 12
        got = _parts(str(receipt).split(" · "), room)
        title = f" · {s(_d(st.plan).get('title') or st.request, 200)}"
        segs = [(" ▣ ", "accent"), ("receipt  ", "dim"), (got, "strong")] + \
            ([(title, "dim")] if T.width(got + title) <= room else [])
    elif st.task or st.request:
        step = st.steps[st.step - 1]["text"] if 0 < st.step <= len(st.steps) and st.status in T.LIVE else \
            st.closed if st.status == "closed" else ""
        segs = [(" ", "text")] + ([(_task(st), "strong"), (" · ", "dim")] if _task(st) else []) + \
            [(s(_d(st.plan).get("title") or st.request, 200), "strong")] + ([(f" › {s(step, 120)}", "dim")] if step else [])
    else:
        segs = [("  nothing running · ", "dim"), (" n ", "cap"), (" for a new request", "dim")]
    cv.line(2, x, segs, right)
    if callout:
        cv.put(2, w - 2 - T.width(callout), callout, "chip_yellow")


def _register():
    titles = {"cpu": "CPU"}
    for k in KEYS:
        def fn(st, w, h, app, k=k):
            m = model(st, app)
            pc = panel(k, m[k], app.cfg if app is not None else T.current().cfg, max(1, w), max(1, h or 16),
                       KEYS.index(k) + 1)
            return [T._segments(row) for row in pc.cells]
        T.PANELS[k] = (titles.get(k, k.capitalize()), fn)
        T.BUILTIN_PANELS[k] = fn


_register()
