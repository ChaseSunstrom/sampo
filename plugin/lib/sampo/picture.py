"""T-14205: the station map as a picture in the user's terminal (sampo picture).

A picture is drawn by direct placement: the cursor goes to an absolute row and column, then one kitty graphics
transmit-and-display (a=T) with C=1, so the cursor stays put. Inside tmux the sequence rides tmux's DCS passthrough
(ESC P tmux; ... ESC \\, every ESC doubled), which tmux forwards only with allow-passthrough on and only from a visible
pane. Konsole (26.08.3, measured 2026-12-14) takes direct placement; it has no Unicode placeholders, so the host's
placeholder-anchored Image does not work there. Anywhere the picture path is off, the same map is drawn as braille
cells. Every number in an escape is an int, and every word from outside is cleaned before it is drawn."""
import base64
import fcntl
import functools
import io
import json
import math
import os
import re
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import termios
import time

IMAGE_BASE = 1401  # a pane's picture id is IMAGE_BASE + its tmux pane number: two panes never share one
HOOK_BASE = 1500  # a pane's window-switch hook is after-select-window[HOOK_BASE + its pane number]


def pane_number(pane):
    """The N of a tmux pane id (%N), or 0 when there is none."""
    try:
        return int(str(pane).lstrip("%"))
    except ValueError:
        return 0


def image_id(pane):
    """The picture id for a tmux pane (%N): panes in one terminal never share a placement."""
    return IMAGE_BASE + pane_number(pane)


CHUNK = 4096  # kitty's payload limit per escape
FPS_MAX = 5  # the picture's frame rate ceiling (the user's ask)
RENDER_SHARE = 0.10  # target duty cycle for expensive live updates
SUPER = 2  # supersampling factor for the anti-aliased render
MIN_COLS, MIN_ROWS = 70, 24  # the labels need this much room; below it the braille map shows (the pane's own rule)
CELL = (9, 18)  # cell pixels when the terminal reports none (9x18 is Konsole's default size)
_CTRL = re.compile("[\x00-\x1f\x7f-\x9f]")
_FONTS = ("/usr/share/fonts/noto/NotoSansMono-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
          "/usr/share/fonts/TTF/DejaVuSansMono.ttf")
PALETTE = {"bg": (17, 21, 29), "panel": (27, 33, 44), "track": (48, 56, 72), "ink": (226, 232, 240),
           "dim": (120, 132, 150), "accent": (96, 190, 255), "ok": (110, 210, 150), "warn": (240, 180, 80),
           "bad": (240, 110, 110)}


def _int(v, name):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError(f"{name} must be an int")
    return v


def _wrap(seq, tmux):
    return "\x1bPtmux;" + seq.replace("\x1b", "\x1b\x1b") + "\x1b\\" if tmux else seq


def place(png, pic_id, row, col, cols, rows, *, tmux):
    """The escape that puts one PNG at (row, col), 1-based, cols x rows cells, and leaves the cursor where it was."""
    image_id, row, col, cols, rows = (_int(v, n) for v, n in
                                     ((pic_id, "id"), (row, "row"), (col, "col"), (cols, "cols"), (rows, "rows")))
    b64 = base64.b64encode(png).decode("ascii")
    parts = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)] or [""]
    out = ["\x1b7", f"\x1b[{row};{col}H"]
    for i, part in enumerate(parts):
        more = 1 if i < len(parts) - 1 else 0
        if i == 0:
            out.append(f"\x1b_Ga=T,f=100,i={image_id},p=1,q=2,C=1,c={cols},r={rows},m={more};{part}\x1b\\")
        else:
            out.append(f"\x1b_Gm={more};{part}\x1b\\")
    out.append("\x1b8")
    return _wrap("".join(out), tmux)


def delete(pic_id, *, tmux):
    """Remove the picture's placement and its data (the picture leaves the screen)."""
    return _wrap(f"\x1b_Ga=d,d=i,i={_int(pic_id, 'id')},q=2\x1b\\", tmux)


def mode(env, passthrough, force=None):
    """'kitty' (direct placement, outside tmux), 'kitty-tmux' (through tmux's passthrough) or 'braille'. The terminal's
    own markers decide outside tmux. Inside tmux the outer terminal is not visible to the pane, so the picture is on
    when allow-passthrough is on; force ('kitty', 'kitty-tmux', 'braille') overrides the gate."""
    if force in ("kitty", "kitty-tmux", "braille"):
        if force == "kitty" and env.get("TMUX"):  # raw kitty escapes die in tmux: the passthrough wrap is the only route
            return "kitty-tmux"
        return force
    if env.get("TMUX"):
        return "kitty-tmux" if passthrough else "braille"
    term, program = env.get("TERM", ""), env.get("TERM_PROGRAM", "")
    if env.get("KONSOLE_VERSION") or env.get("KITTY_WINDOW_ID") or re.search("kitty|ghostty", term) \
            or program == "ghostty":
        return "kitty"
    return "braille"


def origin(top, left, *, status_top, status_on):
    """The 1-based row and column the pane's top-left takes on the outer terminal (the status line, if on top, shifts the
    window down one row)."""
    return top + 1 + (1 if status_top and status_on else 0), left + 1


def clean(s):
    """A word from outside (a title, a stage): control characters dropped, so no escape can ride along."""
    return _CTRL.sub("", str(s))


@functools.lru_cache(maxsize=16)
def _font(px):
    from PIL import ImageFont  # lazy: the window-switch hook runs this module and must stay cheap
    for path in _FONTS:
        if os.path.exists(path):
            return ImageFont.truetype(path, px)
    return ImageFont.load_default(size=px)


def stations(view):
    """The Lot-Map's stations from a `sampo ui --json` view: each a name, a line of figures, a colour and whether it is
    busy (busy stations move; idle ones hold still)."""
    lanes = (view.get("lanes") or {}).get("building") or []
    train = view.get("train") or {}
    cpu = view.get("cpu") or {}
    loop = view.get("loop") or {}
    budget = view.get("budget") or {}
    cap = (budget.get("caps") or {}).get("day") or 0
    inbox_yours = int(view.get("inbox_yours") or 0)
    blocked = int(view.get("blocked_total") or 0)
    now, goal = float(cpu.get("now") or 0), float(cpu.get("goal") or 0)
    rows = [
        ("LANES", f"{len(lanes)} building", "ok" if lanes else "dim", bool(lanes)),
        ("QUEUE", f"{int(view.get('queue_total') or 0)} queued", "accent", int(view.get("queue_total") or 0) > 0),
        ("INBOX", f"{int(view.get('inbox_total') or 0)} · {inbox_yours} yours", "warn" if inbox_yours else "dim",
         inbox_yours > 0),
        ("BLOCKED", f"{blocked} blocked", "bad" if blocked else "dim", blocked > 0),
        ("TRAIN", f"{len(train.get('landed') or [])} landed", "ok",
         bool(train.get("running"))),
        ("CPU", f"{now:.0f}% of {goal:.0f}%", "warn" if goal and now > goal else "ok", bool(goal and now > goal)),
        ("LOOP", f"round {loop.get('round', 0)}" if loop.get("on") else "off", "accent" if loop.get("on") else "dim",
         bool(loop.get("on"))),
        ("BUDGET", f"${float(budget.get('today_usd') or 0):.0f} / ${float(cap):.0f}"
         + (f" (${unsure:.0f} assumed)" if (unsure := float(budget.get("today_assumed_usd") or 0)) >= 0.5 else ""), "ok", False),
    ]
    return [{"name": clean(n), "head": clean(h), "color": PALETTE[c], "hot": hot} for n, h, c, hot in rows]


def _working(view):
    """A backlog is a gauge. Only building lanes and a running train animate."""
    return bool((view.get("lanes") or {}).get("building") or (view.get("train") or {}).get("running"))


def core(view):
    """The core: the task in focus (or the first one building), its stage and its steps."""
    act = view.get("active")
    lanes = (view.get("lanes") or {}).get("building") or []
    lane = act or (lanes[0] if lanes else None)
    if not lane:
        return {"id": "IDLE", "stage": "no lane building", "done": 0, "total": 0, "busy": False}
    return {"id": clean(lane.get("id", "?")), "stage": clean(lane.get("title", "")),
            "done": int(lane.get("steps_done") or 0), "total": int(lane.get("steps_total") or 0),
            "busy": bool(lanes or (view.get("train") or {}).get("running"))}


def _scene(d, W, H, view, t, labels, S):
    """One frame on an ImageDraw of W x H pixels (already supersampled by S)."""
    st, c = stations(view), core(view)
    busy = _working(view)
    u = min(W * 0.75, H * 0.9)  # the unit the labels and nodes scale with: a narrow picture keeps its words in their room
    cx, cy = W * 0.5, H * 0.52
    R = min(W * 0.12, H * 0.26)
    n = len(st)
    left = math.ceil(n / 2)
    pos = []
    for i, s in enumerate(st):
        side = -1 if i < left else 1
        m = left if side < 0 else n - left
        j = i if side < 0 else i - left
        theta = 0.0 if m == 1 else -0.95 + 1.9 * j / (m - 1)
        x = cx + side * max(R * 1.7, W * 0.25 * math.cos(theta))
        y = cy + H * 0.40 * math.sin(theta)
        pos.append((x, y, side))
    # spokes, then the packets riding the busy ones
    for i, (x, y, side) in enumerate(pos):
        col = st[i]["color"] if st[i]["hot"] else PALETTE["track"]
        d.line((cx, cy, x, y), fill=col, width=max(1, 2 * S))
        if st[i]["hot"] and busy:
            f = (t * 0.35 + i * 0.17) % 1.0
            px, py = cx + (x - cx) * f, cy + (y - cy) * f
            d.ellipse((px - 4 * S, py - 4 * S, px + 4 * S, py + 4 * S), fill=PALETTE["ink"])
    # the core: a track, a ring filled by steps, and a comet that turns while work runs
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=PALETTE["panel"], outline=PALETTE["track"], width=2 * S)
    ring = (cx - R * 0.86, cy - R * 0.86, cx + R * 0.86, cy + R * 0.86)
    frac = c["done"] / c["total"] if c["total"] else 0.0
    if frac > 0:
        d.arc(ring, -90, -90 + 360 * frac, fill=PALETTE["accent"], width=max(2, int(R * 0.12)))
    if c["busy"]:
        a = (t * 240.0) % 360
        d.arc(ring, a - 40, a, fill=PALETTE["ink"], width=max(2, int(R * 0.12)))
    if labels:
        f1, f2 = _font(int(R * 0.30)), _font(int(R * 0.16))
        d.text((cx, cy - R * 0.12), c["id"], fill=PALETTE["ink"], font=f1, anchor="mm")
        # A larger ring also enlarges its font. Use the clear band above the stations for longer titles.
        stage = c["stage"]
        room = W - 8 * S
        if f2.getlength(stage) <= int(R * 1.2):
            lines = [(cy + R * 0.32, stage)]
        elif f2.getlength(stage) <= room:
            lines = [(H * 0.06, stage)]
        else:
            limit = _prefix_len(stage, room, f2, "")
            cut = stage.rfind(" ", 0, limit + 1)
            if cut <= 0:
                cut = limit
            lines = [(H * 0.033, stage[:cut].rstrip()), (H * 0.085, _fit(stage[cut:].lstrip(), room, f2))]
        for y, line in lines:
            d.text((cx, y), line, fill=PALETTE["dim"], font=f2, anchor="mm")
    # stations: a node, its name and its figures
    node = max(5, int(u * 0.045))
    for i, (x, y, side) in enumerate(pos):
        s = st[i]
        if s["hot"]:
            d.ellipse((x - node * 1.8, y - node * 1.8, x + node * 1.8, y + node * 1.8), fill=_mix(s["color"], 0.22))
        d.ellipse((x - node, y - node, x + node, y + node), fill=s["color"])
        if labels:
            f1, f2 = _font(int(u * 0.036)), _font(int(u * 0.031))
            tx = x + side * (node * 2.2 + 6 * S)
            room = int(tx - 4 * S) if side < 0 else int(W - tx - 4 * S)  # up to the picture's edge
            anchor = "lm" if side > 0 else "rm"
            d.text((tx, y - u * 0.02), _fit(s["name"], room, f1), fill=s["color"], font=f1, anchor=anchor)
            if f2.getlength(s["head"]) <= room:  # a figure line only where it fits whole; a narrow map keeps the names
                d.text((tx, y + u * 0.03), _fit(s["head"], room, f2), fill=PALETTE["dim"], font=f2, anchor=anchor)


def _mix(c, a):
    return tuple(int(PALETTE["panel"][k] + (c[k] - PALETTE["panel"][k]) * a) for k in range(3))


def _prefix_len(text, width, font, suffix):
    """Find the longest prefix that leaves room for the suffix."""
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if font.getlength(text[:mid] + suffix) <= width:
            lo = mid
        else:
            hi = mid - 1
    return lo


def _fit(text, width, font):
    if font.getlength(text) <= width:
        return text
    lo = _prefix_len(text, width, font, "…")
    return text[:lo].rstrip() + "…" if lo else ""


def station_map_png(cols, rows, view, t, cell=CELL):
    """The Lot-Map as a PNG of cols x rows cells: anti-aliased (drawn at SUPER times the size, then reduced)."""
    from PIL import Image, ImageDraw
    w, h = cols * cell[0], rows * cell[1]
    big = Image.new("RGB", (w * SUPER, h * SUPER), PALETTE["bg"])
    _scene(ImageDraw.Draw(big), w * SUPER, h * SUPER, view, t, True, SUPER)
    out = big.resize((w, h), Image.LANCZOS)
    buf = io.BytesIO()
    out.save(buf, "PNG")
    return buf.getvalue()


def braille_map(cols, rows, view, t):
    """The same scene as braille dots, one line of cols characters per row: the fallback where no picture shows."""
    from PIL import Image, ImageDraw
    W, H = cols * 2, rows * 4
    im = Image.new("RGB", (W, H), (0, 0, 0))
    _scene(ImageDraw.Draw(im), W, H, view, t, False, 1)
    px = im.convert("L").load()
    lines = []
    for r in range(rows):
        chars = []
        for c in range(cols):
            bits = 0
            for dx, dy, bit in ((0, 0, 1), (0, 1, 2), (0, 2, 4), (1, 0, 8), (1, 1, 16), (1, 2, 32), (0, 3, 64), (1, 3, 128)):
                x, y = c * 2 + dx, r * 4 + dy
                if x < W and y < H and px[x, y] > 60:
                    bits |= bit
            chars.append(chr(0x2800 + bits) if bits else " ")
        lines.append("".join(chars))
    return lines


def _tmux(*args):
    try:
        r = subprocess.run(["tmux", *args], capture_output=True, text=True, timeout=5)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def passthrough_on(pane, query=None):
    """Whether tmux passes the picture through for this pane: the window's own allow-passthrough when it is set there,
    else the server's (a window option unset on the window reads as empty)."""
    query = query or _tmux
    value = (query("show", "-wv", "-t", pane, "allow-passthrough") if pane else "") or \
        query("show", "-gwv", "allow-passthrough")
    return value in ("on", "all")


def use_picture(m, cols, rows):
    """The picture is drawn when the terminal takes it and the pane has the room its labels need."""
    return m != "braille" and cols >= MIN_COLS and rows >= MIN_ROWS


def _cell_px():
    """A cell's pixel size from the terminal's window size; the default when it reports none (tmux often does not)."""
    try:
        buf = fcntl.ioctl(sys.stdout.fileno(), termios.TIOCGWINSZ, struct.pack("HHHH", 0, 0, 0, 0))
        rows, cols, xp, yp = struct.unpack("HHHH", buf)
        if rows and cols and xp and yp:
            return (max(4, xp // cols), max(8, yp // rows))
    except (OSError, ValueError):
        pass
    return CELL


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def clear_clients(session, iid):
    """Delete this pane's picture (id iid) on the attached terminals of the session. tmux drops passthrough from a
    hidden pane, so when the window is left the picture cannot take itself down: the after-select-window hook runs
    this, which writes the delete straight to each client's tty. The tty is opened without blocking, so a stalled
    terminal costs one dropped clear, not a hung hook."""
    data = delete(iid, tmux=False).encode("utf-8")
    args = ["list-clients", "-F", "#{client_tty}", "-t", session]
    for tty in _tmux(*args).split():
        try:
            fd = os.open(tty, os.O_WRONLY | os.O_NONBLOCK | os.O_NOCTTY)
            try:
                os.write(fd, data)
            finally:
                os.close(fd)
        except OSError:
            pass


def _owner_gone(owner):
    """True when the picture process that installed a hook has exited (killed without its cleanup)."""
    try:
        os.kill(owner, 0)
        return False
    except ProcessLookupError:
        return True
    except (PermissionError, ValueError):
        return False


def _hook_name(pane):
    """This pane's own slot in the session's after-select-window hook: an indexed hook, so a user's hook (and another
    picture's) is never overwritten or removed."""
    return f"after-select-window[{HOOK_BASE + pane_number(pane)}]"


def _hook_command(session, pane):
    """The run-shell line for the hook: each argument shell-quoted, then the whole line double-quoted for tmux."""
    argv = [sys.executable, os.path.abspath(__file__), "--clear", "--session", session, "--id", str(image_id(pane)),
            "--owner", str(os.getpid()), "--slot", _hook_name(pane)]
    line = shlex.join(argv)
    return 'run-shell "' + line.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _hook(session, pane, on):
    """Install (or remove) this picture's window-switch hook: switching windows clears its picture."""
    if not session:
        return
    if on:
        _tmux("set-hook", "-t", session, _hook_name(pane), _hook_command(session, pane))
    else:
        _tmux("set-hook", "-u", "-t", session, _hook_name(pane))


def cmd_picture(a):
    """sampo picture [--view FILE] [--picture auto|kitty|braille] [--fps N] [--once]: the Lot-Map in this pane."""
    if not a.view:
        sys.stderr.write("sampo picture: --view FILE is required (sampo ui --json > FILE, or sampo ui --demo)\n")
        return 2
    try:
        view = _load(a.view)
    except (OSError, ValueError) as e:
        sys.stderr.write(f"sampo picture: cannot read the view {a.view}: {e}\n")
        return 2
    force = None if a.picture == "auto" else a.picture
    pane = os.environ.get("TMUX_PANE", "")
    m = mode(os.environ, passthrough_on(pane), force=force)
    if m == "braille" and pane and force is None:
        sys.stderr.write("sampo picture: this pane takes no graphics (tmux allow-passthrough is off): braille map. "
                         "Turn it on with: tmux set -w allow-passthrough on\n")
    if a.once:
        cols, rows = 80, 24
        if not use_picture(m, cols, rows):
            sys.stdout.write("\n".join(braille_map(cols, rows, view, 0.0)) + "\n")
        else:
            png = station_map_png(cols, rows, view, 0.0, _cell_px())
            sys.stdout.write(place(png, image_id(pane), 1, 1, cols, rows, tmux=m == "kitty-tmux"))
        sys.stdout.flush()
        return 0
    fps = max(1.0, min(FPS_MAX, a.fps))
    session = _tmux("display", "-p", "-t", pane, "#{session_id}") if pane else ""
    _hook(session, pane, True)
    stop = {"now": False}
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):  # a closed pane or terminal ends the loop cleanly, so
        signal.signal(sig, lambda *_: stop.update(now=True))   # the finally below removes the hook and the picture
    iid = image_id(pane)
    misses = 0
    t0, last_geo, geo, cols, rows, mtime, shown, last_key = time.monotonic(), -math.inf, None, 0, 0, 0.0, False, None
    try:
        while not stop["now"]:
            t = time.monotonic()
            # twice a second while shown (a window switch back redraws within half a second), once a second while hidden
            if t - last_geo > (0.5 if geo and geo[2] else 1.0):
                last_geo = t
                fields = _tmux("display", "-p", "-t", pane, "#{pane_top} #{pane_left} #{pane_width} #{pane_height} "
                               "#{window_active}") if pane else ""
                if pane:
                    try:
                        top, left, cols, rows, active = (int(x) for x in fields.split())
                        if min(top, left) < 0 or min(cols, rows) <= 0 or active not in (0, 1):
                            raise ValueError
                    except ValueError:
                        geo = None  # never draw at a stale location, even while waiting for a temporary failure
                        misses += 1
                        if misses >= 3:
                            sys.stderr.write("sampo picture: lost pane geometry three times. Stopping.\n")
                            return 1
                    else:
                        misses = 0
                        geo = origin(top, left, status_top=_tmux("show", "-gv", "status-position") == "top",
                                     status_on=_tmux("show", "-gv", "status") != "off") + (bool(active),)
                else:
                    size = shutil.get_terminal_size((80, 24))
                    cols, rows, geo = size.columns, size.lines, (1, 1, True)
                try:
                    mt = os.path.getmtime(a.view)
                    if mt != mtime:
                        view, mtime = _load(a.view), mt
                except (OSError, ValueError):
                    pass
            if geo and cols and rows and geo[2]:  # only the visible window's pane takes passthrough
                tt = t - t0
                # a still map (nothing busy) is sent once per change, not five times a second; a busy one moves
                busy = _working(view)
                key = (cols, rows, geo, m, core(view), stations(view), use_picture(m, cols, rows))
                if busy or key != last_key:
                    if use_picture(m, cols, rows):
                        png = station_map_png(cols, rows, view, tt, _cell_px())
                        frame = place(png, iid, geo[0], geo[1], cols, rows, tmux=m == "kitty-tmux")
                        shown = True
                    else:  # too small for the labels: the braille map, and the picture (if any) comes down
                        frame = (delete(iid, tmux=m == "kitty-tmux") if shown else "") + "\x1b[H" + \
                            "\n".join(braille_map(cols, rows, view, tt)) + "\n"
                        shown = False
                    sys.stdout.write(frame)
                    sys.stdout.flush()
                last_key = key
            else:
                last_key = None  # hidden: the window's switch cleared the picture, so the next showing redraws it
            elapsed = time.monotonic() - t
            # Five fps is a ceiling. A costly render should leave the processor to the workers.
            time.sleep(max(1.0 / fps - elapsed, min(1.0, elapsed * (1.0 / RENDER_SHARE - 1))))
    finally:
        _hook(session, pane, False)
        if m != "braille":
            # the delete goes to the terminals directly: a pane closing is hidden, and tmux drops its passthrough
            if session:
                clear_clients(session, iid)
            sys.stdout.write(delete(iid, tmux=m == "kitty-tmux"))
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(prog="sampo picture")
    ap.add_argument("--view", metavar="FILE")
    ap.add_argument("--picture", choices=("auto", "kitty", "braille"), default="auto")
    ap.add_argument("--fps", type=float, default=FPS_MAX)
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--clear", action="store_true", help="take the picture down on every attached terminal")
    ap.add_argument("--session", default="", help="--clear: only this tmux session's clients")
    ap.add_argument("--id", type=int, default=IMAGE_BASE, help="--clear: the picture id to delete")
    ap.add_argument("--owner", type=int, default=0, help="--clear: the picture process that installed the hook")
    ap.add_argument("--slot", default="", help="--clear: the hook slot to remove once its owner is gone")
    args = ap.parse_args()
    if args.clear:
        if args.session:
            clear_clients(args.session, args.id)
            if args.slot and args.owner and _owner_gone(args.owner):  # killed without cleanup: the hook goes too
                _tmux("set-hook", "-u", "-t", args.session, args.slot)
        sys.exit(0)
    sys.exit(cmd_picture(args))
