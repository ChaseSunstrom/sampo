"""fm shot (T-1636): what a page looks like, from a headless Chromium this machine already has (FOREMAN_CHROME, one on
PATH, or Playwright's download; nothing is ever installed). fm shot URL|FILE... [--frames N] [--every MS] [--frozen]
[--out DIR] writes, per page, viewport.png once it has loaded, frame-00.png… N frames --every ms apart in real time
(headless virtual time barely runs requestAnimationFrame) and, when the frames differ, poster.png: the frame with the
most painted pixels (those off the frame's commonest colour). --height H sets the viewport's height (1 to 10000) and
--full shoots the whole page, below the fold, in every one of them (T-6029). --frozen applies fm smoke's frozen profile first (the
clock fixed at 2026-01-15 10:00 UTC, CSS animations and transitions paused), so the frames should match. Shots go in
<project state>/shots/<page>/ unless --out names a folder (never a link); a rerun replaces its own files. Each page
also lists the errors it logged while it loaded (console.error, uncaught exceptions, failed requests; T-3759); a
report, not a failure: --json has them under "console". Without a browser it exits 0 and says why.

The browser is driven over --remote-debugging-pipe (fd 3 in, fd 4 out, NUL-separated JSON): stdlib only, the way
test_site_hero's devtools() does (T-1610)."""
import atexit
import base64
import collections
import contextlib
import glob
import json
import math
import os
import pathlib
import re
import select
import shutil
import signal
import sys
import tempfile
import time
import unicodedata

from sampo import core as c
from sampo import img as simg
from sampo import killsafe

SIZE = (1280, 800)
MAX_FRAMES, MIN_EVERY, MAX_EVERY = 60, 10, 10000
MAX_WIDTH, MAX_VIEWS = 10000, 12  # --width: a viewport's width, and how many of them one run shoots per page
MAX_HEIGHT, MAX_FULL = 10000, 16384  # --height: a viewport's height; --full: the tallest page shot, in css px
FULL_ROUNDS = 8  # --full: measures until the page's layout fits the viewport it is shot in (T-8008; 2 at most in practice)
PICTURES_S = 10  # --full: how long the pictures of that last layout may take
PICTURES_JS = ("Promise.race([new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))), new Promise(r => setTimeout(r, 400))])"
               ".then(() => !document.querySelector('[data-loading]') && [...document.images].every(i => i.complete"
               " || i.getBoundingClientRect().top > innerHeight))")
LOAD_S, CALL_S, SETTLE_S = 30, 30, 0.5
FONTS_S = 10  # the fonts check: its own 5 s wait plus the walk; a slow page leaves fonts unchecked, not the run hung
NOISY = 0.05  # a baseline floor over this share of the page's pixels: an animated baseline, a loose pass line
MAX_MSG = 64 << 20  # one DevTools message: a screenshot's base64 is a few MB at most
LOCK_S, CLOSE_S = 120, 5
WATCH = {"Page.loadEventFired"}  # the only events kept (a page can send endless others)
# T-3759: what the page logged as an error while it loaded and shot; each one's text cut, at most MAX_LOGGED a page
LOGGED = ("Runtime.exceptionThrown", "Runtime.consoleAPICalled", "Log.entryAdded")
MAX_LOGGED, LOGGED_CHARS = 50, 300
FROZEN_MS = 1768471200000  # 2026-01-15T10:00:00Z, smoke_web.cjs's NOW
# smoke_web.cjs's freeze(): CSS animations and transitions held still (test_fmshot keeps the two in step)
FREEZE_CSS = ("*, *::before, *::after { animation-play-state: paused !important; transition: none !important; "
              "caret-color: transparent !important; scroll-behavior: auto !important }")
FREEZE = """(() => {
  const D = Date, T = %d;
  function F(...a) { return new.target ? new D(...(a.length ? a : [T])) : new D(T).toString(); }
  F.prototype = D.prototype; F.now = () => T; F.parse = D.parse; F.UTC = D.UTC;
  window.Date = F;
  const put = () => { const s = document.createElement("style"); s.textContent = %s; document.documentElement.appendChild(s); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", put); else put();
})();""" % (FROZEN_MS, json.dumps(FREEZE_CSS))
# Headless Chromium keeps running a CSS animation under the paused rule until something recalculates style (even a
# pause() from a load listener didn't hold it); asked once the page has loaded, getAnimations() does. A finite
# animation (Web Animations too) is finished, so a `fadein .6s forwards` hero shows its end state; an endless one is
# held at its start. Either way a frozen shot is the same on every run.
HOLD = ("document.getAnimations().forEach(a => { try { const t = a.effect && a.effect.getComputedTiming(); "
        "if (t && isFinite(t.endTime)) a.finish(); else { a.pause(); a.currentTime = 0; } } catch (e) { a.pause(); } })")
# The layout is judged at set moments, not at whichever one the check happened to meet (a box that grows and shrinks for ever
# was a flaw in one run and none in the next): HOLD first, then each endless animation at its start, middle and end.
MOMENTS = (0, 0.5, 0.999)
AT = ("(at => document.getAnimations().filter(a => { try { const t = a.effect && a.effect.getComputedTiming(); "
      "if (!t || a.timeline !== document.timeline || isFinite(t.endTime)) return false; "
      "a.currentTime = t.delay + at * (Number(t.duration) || 0); return true; } catch (e) { return false; } }).length)")
# T-1637: the font families the page drew text in a fallback for, once its fonts settle (5 s at most): a family that
# visible text names first (its element's own non-blank text, outside script/style, checkVisibility() true; the first
# 20,000 text nodes) with a face that failed or none loaded. A declared face no visible text uses isn't one, so a
# canvas page with body{font-family:X} passes. ponytail: a family that's neither declared nor installed, or canvas
# text in a failed font, falls back unseen (document.fonts lists only @font-face faces).
FONTS = """Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 5000))]).then(() => {
  const bare = s => s.trim().replace(/^["']|["']$/g, "").toLowerCase(), used = new Set(), faces = new Map();
  const walk = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  for (let n, i = 0; (n = walk.nextNode()) && i < 20000; i++) {
    const el = n.parentElement;
    if (!el || !n.data.trim() || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TITLE)$/.test(el.tagName)) continue;
    if (el.checkVisibility ? !el.checkVisibility({visibilityProperty: true}) : !el.getClientRects().length) continue;
    used.add(bare(getComputedStyle(el).fontFamily.split(",")[0]));
  }
  document.fonts.forEach(f => { const k = f.family.trim().replace(/^["']|["']$/g, "");
    faces.set(k, (faces.get(k) || []).concat(f.status)); });
  const bad = [];
  faces.forEach((st, fam) => { if (used.has(bare(fam)) && (st.includes("error") || !st.includes("loaded")))
    bad.push({family: fam, status: [...new Set(st)].join("/")}); });
  return bad;
})"""
# T-8104: the flaws a person would point out, read from the page's own boxes at a phone's and at the shot's width: the page
# scrolls sideways (named by the widest box past the edge that no scroller holds), and two texts lie on each other. A text
# placed on purpose (absolute, fixed or sticky, or in such a box, or in an svg or a canvas) and one nobody sees is no flaw.
NARROW, OVERLAP_SHARE, MAX_FAULTS = 390, 0.3, 5
LAYOUT = """(([share, most]) => {
  const out = [], root = document.scrollingElement || document.documentElement, W = document.documentElement.clientWidth;
  const name = el => { const c = typeof el.className === "string" ? el.className.trim().split(/\\s+/)[0] : "";
    return (el.tagName.toLowerCase() + (el.id ? "#" + el.id : c ? "." + c : "")).slice(0, 60); };
  const seen = el => el.checkVisibility ? el.checkVisibility({visibilityProperty: true, opacityProperty: true}) : el.getClientRects().length > 0;
  const held = el => { for (let p = el.parentElement; p && p !== root && p !== document.body; p = p.parentElement)
    if (getComputedStyle(p).overflowX !== "visible") return true; return false; };
  if (root.scrollWidth > W + 1 && !["hidden", "clip"].includes(getComputedStyle(root).overflowX) &&
      !["hidden", "clip"].includes(getComputedStyle(document.body || root).overflowX)) {
    let far = null, edge = W + 1;
    for (const el of [...document.querySelectorAll("body *")].slice(0, 20000)) {
      const r = el.getBoundingClientRect(), right = r.right + root.scrollLeft;
      if (right > edge && r.width && seen(el) && !held(el)) { far = el; edge = right; }
    }
    out.push({kind: "sideways", by: root.scrollWidth - W, what: far ? name(far) : "the page"});
  }
  const placed = el => { for (let p = el; p && p !== document.body; p = p.parentElement) {
    if (p.ownerSVGElement || p.tagName === "svg" || ["absolute", "fixed", "sticky"].includes(getComputedStyle(p).position)) return true; }
    return false; };
  const texts = [], walk = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  for (let n, i = 0; (n = walk.nextNode()) && i < 20000 && texts.length < 1500; i++) {
    const el = n.parentElement;
    if (!el || !n.data.trim() || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TITLE|OPTION)$/.test(el.tagName) || !seen(el) || placed(el) || held(el)) continue;
    const range = document.createRange(); range.selectNodeContents(n);
    for (const r of range.getClientRects()) if (r.width > 2 && r.height > 2) texts.push({el, r, t: n.data.trim().slice(0, 40)});
  }
  texts.sort((a, b) => a.r.top - b.r.top);
  for (let i = 0; i < texts.length && out.length < most; i++) for (let k = i + 1; k < texts.length && texts[k].r.top < texts[i].r.bottom; k++) {
    const a = texts[i], b = texts[k];
    if (a.el === b.el) continue;
    const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
    if (w > 1 && h > 1 && w * h >= share * Math.min(a.r.width * a.r.height, b.r.width * b.r.height)) {
      out.push({kind: "overlap", what: name(a.el) + " and " + name(b.el), text: a.t}); break; }
  }
  return out;
})"""
CLICK = "(sel => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; })(%s)"  # T-13897
OURS = re.compile(r"(viewport|poster|frame-\d+)\.png")
NAMES = ("chrome-headless-shell", "chromium", "chromium-browser", "google-chrome")
NONE = ("no browser found (looked for FOREMAN_CHROME, chrome-headless-shell, chromium, chromium-browser or "
        "google-chrome on PATH, and Playwright's download in PLAYWRIGHT_BROWSERS_PATH or ~/.cache/ms-playwright); "
        "fm shot installs nothing: set FOREMAN_CHROME=<a Chromium binary> or install one yourself")


def _usable(p):
    return bool(p) and os.path.isfile(p) and os.access(p, os.X_OK)


def chrome(*, probe=None):  # Optional startup probe rejects unusable candidates in discovery order.
    """A headless Chromium: FOREMAN_CHROME, one on PATH, or Playwright's newest download; None if absent or
    FOREMAN_CHROME=none (a browser that starts, then crashes: T-1806)."""
    if os.environ.get("FOREMAN_CHROME") == "none":
        return None
    root = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    root = root if root and root != "0" else os.path.expanduser("~/.cache/ms-playwright")  # 0: inside node_modules
    builds = glob.glob(os.path.join(root, "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"))
    build = lambda p: int((re.search(r"chromium_headless_shell-(\d+)/", p) or (0, -1))[1])  # noqa: E731
    found = [os.environ.get("FOREMAN_CHROME")] + [shutil.which(n) for n in NAMES] + sorted(builds, key=build,
                                                                                         reverse=True)
    return next((p for p in found if _usable(p) and (probe is None or probe(p))), None)


def painted(img):
    """Pixels off the image's commonest colour (its background)."""
    px = memoryview(img.rgba).cast("I")
    return len(px) - collections.Counter(px).most_common(1)[0][1] if len(px) else 0


def _safe(text):
    """A URL or path for the terminal: every control, format (zero-width, bidi, tag, soft hyphen), private-use or
    surrogate character a ? (T-1642)."""
    return "".join("?" if unicodedata.category(ch) in ("Cc", "Cf", "Co", "Cs") else ch for ch in str(text))


safe, usable = _safe, _usable  # the names other verbs use (fm flow)


def find_browser(who):
    """(path, note) for verb `who`: a browser and a note when FOREMAN_CHROME was set but unusable, or (None, why)."""
    env = os.environ.get("FOREMAN_CHROME")
    bad = f"FOREMAN_CHROME={_safe(env)!r} isn't an executable file" if env and not _usable(env) else None
    path = chrome()
    return (path, bad) if path else (None, (bad + "; " if bad else "") + NONE.replace("fm shot", who))


@contextlib.contextmanager
def killable():
    """SIGTERM unwinds (SystemExit) while this holds, so a browser's group dies and its profile goes."""
    def stop(signum, frame):
        if not c.after_compile(signum, frame):
            raise SystemExit(128 + signum)
    old = signal.signal(signal.SIGTERM, stop)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, old)


class Browser:
    """One headless Chromium over the DevTools pipe; close() kills its whole process group (its own group, not
    setsid: a Python built on an old glibc, uv's python-build-standalone, has no POSIX_SPAWN_SETSID; T-1799)."""

    def __init__(self, path, size, scale=1, reduced=False, env=None, args=()):
        """env: the browser's environment (None: ours); args: more switches (sampo works: no network, T-3106)."""
        import fcntl
        self.pid, self.feed, self.out, fds = None, None, None, []
        self.size, self.scale = tuple(size), scale  # the viewport last set (full() clips to its width)
        self.profile = tempfile.TemporaryDirectory(prefix="fm-shot-")
        self.log = os.path.join(self.profile.name, "fm-shot-stderr.log")
        self.buf, self.scan, self.n, self.events = bytearray(), 0, 0, set()
        self.on = {}  # event method -> handler(params), run as the event is read (fm flow answers Fetch.requestPaused)
        try:
            child_in, self.feed = os.pipe()
            fds.append(child_in)
            self.out, child_out = os.pipe()
            fds.append(child_out)
            fds += [fcntl.fcntl(fd, fcntl.F_DUPFD_CLOEXEC, 10) for fd in (child_in, child_out)]
            self.pid = os.posix_spawn(path, [
                path, "--headless", "--remote-debugging-pipe", "--user-data-dir=" + self.profile.name,
                "--no-first-run", "--hide-scrollbars", "--mute-audio", "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader", f"--window-size={size[0]},{size[1]}", *args, "about:blank"],
                os.environ if env is None else env,
                setpgroup=0, file_actions=[(os.POSIX_SPAWN_DUP2, fds[2], 3), (os.POSIX_SPAWN_DUP2, fds[3], 4),
                                           (os.POSIX_SPAWN_OPEN, 0, os.devnull, os.O_RDONLY, 0),
                                           (os.POSIX_SPAWN_OPEN, 1, os.devnull, os.O_WRONLY, 0),
                                           (os.POSIX_SPAWN_OPEN, 2, self.log, os.O_WRONLY | os.O_CREAT, 0o600)])
            killsafe.started_pid(self.pid)  # T-8023: no Popen recorded it, so close()'s killpg needs this
            for fd in fds:
                os.close(fd)
            fds = []
            tid = self.call("Target.createTarget", url="about:blank")["targetId"]
            self.sid = self.call("Target.attachToTarget", targetId=tid, flatten=True)["sessionId"]
            self.call("Page.enable", self.sid)
            self.call("Emulation.setDeviceMetricsOverride", self.sid, width=size[0], height=size[1],
                      deviceScaleFactor=scale, mobile=False)
            if reduced:  # before any navigation: the page's first paint already sees it
                self.call("Emulation.setEmulatedMedia", self.sid,
                          features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
        except BaseException as e:  # never leave a browser, a pipe or the profile behind a failed start
            last = self.last_words()
            for fd in fds:
                os.close(fd)
            self.close()
            if last and isinstance(e, (OSError, RuntimeError, EOFError, ValueError)):
                raise RuntimeError(f"{e}; its last words: {last}") from e
            raise

    def emulate(self, size, scale, scheme=None, reduced=False):
        """Another view in the same browser. setEmulatedMedia replaces the whole feature list: send all of it."""
        self.size, self.scale = tuple(size), scale
        self.call("Emulation.setDeviceMetricsOverride", self.sid, width=size[0], height=size[1],
                  deviceScaleFactor=scale, mobile=False)
        feats = ([{"name": "prefers-color-scheme", "value": scheme}] if scheme else []) + \
                ([{"name": "prefers-reduced-motion", "value": "reduce"}] if reduced else [])
        self.call("Emulation.setEmulatedMedia", self.sid, features=feats)

    def last_words(self):
        """The browser's last stderr lines (why it didn't start), capped."""
        try:
            with open(self.log, "rb") as f:
                f.seek(max(0, os.fstat(f.fileno()).st_size - 2000))
                lines = f.read().decode("utf-8", "replace").strip().splitlines()[-3:]
        except OSError:
            return ""
        return _safe(" / ".join(x.strip() for x in lines))[:500]

    def _next(self, deadline, what):
        """The next message; TimeoutError past `deadline` even while messages keep coming."""
        while True:
            if time.monotonic() >= deadline:
                raise TimeoutError(f"no answer to {what} in time")
            end = self.buf.find(b"\0", self.scan)
            if end >= 0:
                line = bytes(self.buf[:end])
                del self.buf[:end + 1]
                self.scan = 0
                return json.loads(line)
            self.scan = len(self.buf)  # the next search starts where this one stopped
            if len(self.buf) > MAX_MSG:
                raise RuntimeError(f"an answer over {MAX_MSG >> 20} MB during {what}")
            if not select.select([self.out], [], [], max(0.0, deadline - time.monotonic()))[0]:
                continue
            chunk = os.read(self.out, 1 << 16)
            if not chunk:
                raise EOFError(f"the browser closed during {what}")
            self.buf += chunk

    def call(self, method, session=None, _within=None, **params):
        """The answer's result; TimeoutError after _within seconds (CALL_S by default). A late answer is skipped."""
        mine = self.send(method, session, **params)
        deadline = time.monotonic() + (c.load_scaled(CALL_S) if _within is None else _within)  # T-16034: a loaded host paints slowly
        while True:
            got = self._next(deadline, method)
            if got.get("id") == mine:
                if "error" in got:
                    raise RuntimeError(f"{method}: {got['error'].get('message', got['error'])}")
                return got.get("result") or {}
            self._event(got)

    def send(self, method, session=None, **params):
        """Ask without waiting for the answer (it is skipped when it comes); its id."""
        if "url" in params:  # T-3691: run.py's test recorder judges each page whether it may load the repo's files
            sys.audit("sampo.page", params["url"])
        self.n += 1
        os.write(self.feed, json.dumps({"id": self.n, "method": method, "params": params,
                                        **({"sessionId": session} if session else {})}).encode() + b"\0")
        return self.n

    def _event(self, got):
        if got.get("method") in WATCH:
            self.events.add(got["method"])
        if got.get("method") in self.on:
            self.on[got["method"]](got.get("params") or {})

    def wait(self, event, seconds):
        """True once `event` has come (since the events were last cleared), False after `seconds`."""
        deadline = time.monotonic() + seconds
        try:
            while event not in self.events:
                self._event(self._next(deadline, event))
            return True
        except TimeoutError:
            return False
        finally:
            self.events.clear()

    def png(self):
        return base64.b64decode(self.call("Page.captureScreenshot", self.sid, format="png")["data"])

    def _content_height(self):
        """The page's content height in css px at the viewport now set (Page.getLayoutMetrics); RuntimeError when
        the browser gives none."""
        m = self.call("Page.getLayoutMetrics", self.sid)
        tall = (m.get("cssContentSize") or m.get("contentSize") or {}).get("height")
        if isinstance(tall, bool) or not isinstance(tall, (int, float)) or not tall > 0:
            raise RuntimeError("Page.getLayoutMetrics gave no content size")
        return math.ceil(tall)  # a fractional height rounds up: never a pixel cut off

    def full(self):
        """(png, note) of the whole page, not the viewport (T-6029): its content height from Page.getLayoutMetrics,
        at least the viewport's and at most MAX_FULL css px (the pure-Python decoder's side and pixel caps, one
        texture's height). The note says when it was cut.

        T-8008: a page whose heights follow the viewport (vh, the Board's cards) lays out taller once the viewport
        grows, so a capture beyond the viewport cut its bottom off. The viewport is therefore set to the height it is
        shot at first, the page is measured there, and the measure repeats until the layout fits the viewport it is
        captured in; the viewport is then set back. RuntimeError when the browser gives no content size."""
        width, vh = self.size
        dpr = max(1, math.ceil(self.scale))
        cap = max(1, min(MAX_FULL, simg.MAX_SIDE // dpr, simg.MAX_PIXELS // (width * dpr * dpr)))
        h = applied = vh
        tall, settled = None, False
        try:
            for _ in range(FULL_ROUNDS):
                if h != applied:
                    self._viewport(width, h)
                    applied = h
                tall = max(self._content_height(), vh)
                want = min(tall, cap)
                if want <= h:  # the page as laid out fits the viewport it is measured in
                    settled = True
                    break
                h = want
            if h != applied:  # the last height it asked for is the viewport it is shot in
                self._viewport(width, h)
                applied = h
            notes = []
            if applied != vh and not self._pictures():
                notes.append(f"a picture was still loading {PICTURES_S} s after the page took its full height")
            if tall > cap:
                notes.append(f"the page is {tall} px tall; --full shot its first {cap} px "
                             f"(at most {MAX_FULL}, and {simg.MAX_PIXELS >> 20} M pixels)")
            if not settled:
                notes.append(f"the page's height follows the viewport and did not settle in {FULL_ROUNDS} measures: "
                             "its bottom may be cut")
            # a settled page fits the viewport, so no capture beyond it (which would resize it and lay it out taller)
            data = self.call("Page.captureScreenshot", self.sid, format="png", captureBeyondViewport=not settled,
                             clip={"x": 0, "y": 0, "width": width, "height": min(tall, cap), "scale": 1})["data"]
        finally:
            if applied != vh:
                self._viewport(width, vh)
        return base64.b64decode(data), "; ".join(notes) or None

    def _pictures(self):
        """T-5174: whether every picture in view has loaded, waited for up to PICTURES_S. A taller viewport brings lazy
        images into view and makes a page that draws to its size (the Board) ask for new ones (data-loading) a frame
        later, so two frames pass before the first look. A browser that can't say is not waited for."""
        end = time.monotonic() + PICTURES_S
        while True:
            got = self.call("Runtime.evaluate", self.sid, expression=PICTURES_JS, awaitPromise=True, returnByValue=True)
            if (got.get("result") or {}).get("value") is not False:
                return True
            if time.monotonic() >= end:
                return False
            time.sleep(0.1)

    def _viewport(self, width, height):
        self.call("Emulation.setDeviceMetricsOverride", self.sid, width=width, height=height,
                  deviceScaleFactor=self.scale, mobile=False)

    def close(self):
        if self.pid:
            try:
                killsafe.killpg(self.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            except PermissionError:  # the group can't be signalled: the browser itself, at least
                with contextlib.suppress(OSError):
                    killsafe.kill(self.pid, signal.SIGKILL)
            end = time.monotonic() + CLOSE_S  # a browser that can't be killed is left, not waited on forever
            with contextlib.suppress(ChildProcessError):
                while not os.waitpid(self.pid, os.WNOHANG)[0] and time.monotonic() < end:
                    time.sleep(0.02)
            self.pid = None
        for fd in (self.feed, self.out):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)
        self.feed = self.out = None
        self.profile.cleanup()


_SHARED = {}  # (path, args, env) -> the Browser this process shares; after a kill -9 (no atexit) Chromium exits itself when
# its DevTools pipe closes (test_a_killed_test_process_leaves_no_browser_behind)


class Lease:
    """One test's page in a shared Browser (T-3296): its own context (no cookies, storage or handlers from the last
    user); close() drops the context and leaves the browser. Everything else is the Browser's."""

    def __init__(self, b, size, scale, reduced):
        if getattr(b, "leased", False):  # one session id, one handler table: two live leases would trample each other
            raise AssertionError("shot.shared: the browser already has a live lease; close it first")
        self.b = b
        b.on.clear()
        b.events.clear()
        self.ctx = b.call("Target.createBrowserContext")["browserContextId"]
        try:
            tid = b.call("Target.createTarget", url="about:blank", browserContextId=self.ctx)["targetId"]
            b.sid = b.call("Target.attachToTarget", targetId=tid, flatten=True)["sessionId"]
            b.call("Page.enable", b.sid)
            b.emulate(size, scale, reduced=reduced)
        except BaseException:  # no half-built lease keeps a context alive in the shared browser
            with contextlib.suppress(OSError, RuntimeError, EOFError, ValueError):
                b.call("Target.disposeBrowserContext", browserContextId=self.ctx)
            raise
        b.leased = True

    def __getattr__(self, name):
        return getattr(self.b, name)

    def close(self):
        self.b.leased = False
        self.b.on.clear()
        with contextlib.suppress(OSError, RuntimeError, EOFError, ValueError):  # a dead browser has no context to drop
            self.b.call("Target.disposeBrowserContext", browserContextId=self.ctx)


def shared(path, size, scale=1, reduced=False, args=(), env=None):
    """A Lease on this process's one browser for (path, args, env), launched on first use and again if it died. args and
    env are launch-time settings (no network, a scrubbed environment), so a caller that passes others gets its own
    browser (T-3631); a caller that passes the same ones shares it, as works, motion, flow and the rest do."""
    key = (path, tuple(args), tuple(sorted((os.environ if env is None else env).items())))  # None is ours, as launched
    for _ in range(2):
        b = _SHARED.get(key)
        if b is None:
            b = _SHARED[key] = Browser(path, size, scale, reduced, env=env, args=args)
            _arm_exit()
        try:
            return Lease(b, size, scale, reduced)
        except (OSError, RuntimeError, EOFError, ValueError):  # crashed or hung between uses: start over once
            _SHARED.pop(key, None).close()
    b = _SHARED[key] = Browser(path, size, scale, reduced, env=env, args=args)
    _arm_exit()
    try:
        return Lease(b, size, scale, reduced)
    except BaseException:  # a browser that can't even lease is not kept for the next test
        _SHARED.pop(key, None)
        b.close()
        raise


def close_shared():
    while _SHARED:
        _SHARED.popitem()[1].close()


_ARMED = []


def _arm_exit():
    """The shared browsers close at exit. The hook is registered when the first one is kept, not at import (importing every
    module changes no state a process can see: test_land_ship.LoadCodeIsFree)."""
    if not _ARMED:
        _ARMED.append(True)
        atexit.register(close_shared)


_LOOPBACK = ("localhost", "127.0.0.1", "::1")


def _url(target, remote=False):
    from sampo import cli
    from urllib.parse import urlsplit
    if re.match(r"(?i)https?://", target):
        # T-13963: a shot reaches this machine's own app; another host (or a page on the open net) needs --remote
        if not remote and (urlsplit(target).hostname or "").lower() not in _LOOPBACK:
            raise cli.UsageError(f"fm shot takes a localhost URL unless --remote is given: {_safe(target)!r}")
        return target
    if re.match(r"(?i)file://", target):
        return target
    if not os.path.isfile(target):  # javascript:, data:, chrome: and the rest are refused here too
        raise cli.UsageError(f"fm shot takes an http(s) or file URL or an existing file: {_safe(target)!r}")
    return pathlib.Path(os.path.abspath(target)).as_uri()


def _slug(url, taken):
    """The page's folder name: a file's name without its extension, or host and path; lower case, unique per run."""
    m = re.match(r"(?i)[a-z]+://([^/?#]*)([^?#]*)", url)
    if not m:
        raw = url
    elif url.lower().startswith("file:"):
        raw = os.path.splitext(os.path.basename(m[2]))[0]
    else:
        raw = m[1] + os.path.splitext(m[2])[0]
    slug = re.sub(r"[^a-z0-9._-]+", "-", raw.lower()).strip("-.")[:60] or "page"
    name, i = slug, 1
    while name in taken:
        i += 1
        name = f"{slug}-{i}"
    taken.add(name)
    return name


def _folder(base, name):
    """The page's folder, the last run's shots cleared; OSError for a link (that page fails, the rest go on)."""
    folder = os.path.join(base, name)
    os.makedirs(folder, exist_ok=True)
    if os.path.islink(folder):
        raise OSError(f"{folder} is a link: fm shot never writes through one")
    for f in os.listdir(folder):  # a rerun leaves none of the last run's frames behind
        if OURS.fullmatch(f):
            os.unlink(os.path.join(folder, f))
    return folder


def _write(folder, name, data):
    path = os.path.join(folder, name)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)  # cleared just before
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    return path


def fonts(b):
    """[{family, status}] the page drew in a fallback font (FONTS), at most 20; None if the page wouldn't say in
    FONTS_S (a closed browser still raises: the next call would fail anyway)."""
    try:
        got = b.call("Runtime.evaluate", b.sid, min(FONTS_S, CALL_S), expression=FONTS, awaitPromise=True,
                     returnByValue=True)
    except (RuntimeError, TimeoutError):
        return None
    found = (got.get("result") or {}).get("value")
    if "exceptionDetails" in got or not isinstance(found, list):
        return None
    return [{"family": str(f.get("family"))[:100], "status": str(f.get("status"))[:40]}
            for f in found[:20] if isinstance(f, dict)]


def floor(folder):
    """(the baseline's viewport shot, its noise floor, its frame count): the floor is the most pixels any of its
    frames differs from that shot, 0 without frames. ponytail: pure-Python diffs, about a second a megapixel each."""
    view = simg.load(os.path.join(folder, "viewport.png"))
    frames = sorted(f for f in os.listdir(folder) if re.fullmatch(r"frame-\d+\.png", f))
    return view, max((simg.diff(view, simg.load(os.path.join(folder, f)))["changed"] for f in frames),
                     default=0), len(frames)


def compare(page, base):
    """The page's viewport shot against BASE/<its folder's name>/: {baseline, changed, total, floor, frames, bbox,
    ok}, or {baseline, error, ok: False} when the baseline is missing, unreadable, another size or the page's own
    folder (through a link)."""
    ref = os.path.join(base, os.path.basename(page["folder"]))
    try:
        if os.path.realpath(ref) == os.path.realpath(page["folder"]):
            raise ValueError(f"{ref} is this page's own folder (a link): the baseline was cleared before the shot")
        view, noise, n = floor(ref)
        d = simg.diff(view, simg.load(page["shots"][0]))
    except (OSError, ValueError) as e:
        return {"baseline": ref, "error": str(e), "ok": False}
    return {"baseline": ref, "changed": d["changed"], "total": d["total"], "floor": noise, "frames": n,
            "bbox": d["bbox"], "ok": d["changed"] <= noise}


def load(b, url):
    """Open url and wait for its load event (LOAD_S at most), then SETTLE_S: notes. fm shot and fm critique share it."""
    b.events.clear()  # the last page's load is not this one's
    nav = b.call("Page.navigate", b.sid, url=url)
    if nav.get("errorText"):
        raise RuntimeError(f"did not load: {nav['errorText']}")
    if not nav.get("loaderId"):  # T-13897: a same-document navigation (a hash change) fires no load event: nothing to wait for
        notes = []
    else:
        notes = [] if b.wait("Page.loadEventFired", LOAD_S) else [f"still loading after {LOAD_S} s; taken as it stood"]
    b.wait("fm-shot.settle", SETTLE_S)  # an event that never comes: held requests are answered meanwhile
    return notes


def _log_errors(b, found):
    """T-3759: the page's own errors, added to `found` ({"errors": one entry per distinct error, "more": how many
    distinct ones came past MAX_LOGGED}) as the browser sends them: uncaught exceptions (kind exception), console.error
    and console.assert (error), and a network failure or other error the browser logs (failed, or error). Logs from
    javascript and console are the two above, not twice. The domains are enabled once a session: a second enable
    would replay the last page's messages onto this one."""
    if getattr(b, "watching", None) != b.sid:
        b.call("Runtime.enable", b.sid)
        b.call("Log.enable", b.sid)
        b.watching = b.sid

    def add(kind, text, url=None, line=None):
        text = " ".join(str(text or kind).split())[:LOGGED_CHARS]
        key = (kind, text, url, line)
        if key in found["errors"]:
            return
        if len(found["errors"]) < MAX_LOGGED:
            found["errors"][key] = {"kind": kind, "text": text, "url": url, "line": line}
        else:
            found["more"] += 1

    def exception(p):
        d = p.get("exceptionDetails") or {}
        add("exception", (d.get("exception") or {}).get("description") or d.get("text"), d.get("url"), d.get("lineNumber"))

    def console(p):
        if p.get("type") in ("error", "assert"):
            text = " ".join(str(a["value"]) if "value" in a else str(a.get("description", "")) for a in p.get("args") or [])
            frame = ((p.get("stackTrace") or {}).get("callFrames") or [{}])[0]
            add("error", text, frame.get("url") or None, frame.get("lineNumber"))

    def entry(p):
        e = p.get("entry") or {}
        if e.get("level") == "error" and e.get("source") not in ("javascript", "console"):
            add("failed" if e.get("source") == "network" else "error", e.get("text"), e.get("url") or None,
                e.get("lineNumber"))

    b.on.update({"Runtime.exceptionThrown": exception, "Runtime.consoleAPICalled": console, "Log.entryAdded": entry})


def _proof_guard(b):
    """T-11582: in a proof (flow.PROOF_ORIGIN set), a shot's requests obey flow's rule before navigation: the page's own
    origin and in-project files continue, and a subresource on any other origin is failed. Otherwise unchanged."""
    from sampo import flow  # local: flow imports this module
    if os.environ.get(flow.PROOF_ORIGIN):
        flow.guard(b, os.getcwd(), False)


def shoot(b, url, folder, frames, every, frozen, full=False, clicks=()):
    """One page: {url, folder, shots, animated, poster_of, fallback_fonts, notes, console}. full: every shot (the
    viewport one, each frame, so the poster) is the whole page, not the viewport (T-6029). console: the errors the
    page logged while it loaded and shot (T-3759). clicks: selectors clicked in order before the shots (T-13897). ponytail: the poster's decode is pure Python, about a second a
    megapixel a frame: a 16,000 px page at 1280 wide is 20 s a frame."""
    found = {"errors": {}, "more": 0}
    _log_errors(b, found)
    _proof_guard(b)
    try:
        notes = load(b, url)
        fell = fonts(b)
        for sel in clicks:  # T-13897: a click reaches the page before the frames; a selector with no element fails the page
            if (b.call("Runtime.evaluate", b.sid, expression=CLICK % json.dumps(sel), returnByValue=True).get("result") or {}).get("value") is not True:
                raise RuntimeError(f"--click {sel}: no element on the page matches")
            b.wait("fm-shot.settle", SETTLE_S)
        if frozen:
            b.call("Runtime.evaluate", b.sid, expression=HOLD)

        def snap():
            if not full:
                return b.png()
            data, note = b.full()
            if note and note not in notes:
                notes.append(note)
            return data

        shots = [_write(folder, "viewport.png", snap())]
        pngs, start = [], time.monotonic()
        for i in range(frames):
            time.sleep(max(0.0, start + i * every / 1000 - time.monotonic()))
            pngs.append(snap())
            shots.append(_write(folder, f"frame-{i:02d}.png", pngs[-1]))
        animated, poster_of = len(set(pngs)) > 1, None
        if animated:  # ponytail: pure-Python decode, about a second a megapixel per frame; fine at a viewport's size
            counts = [painted(simg.decode(x)) for x in pngs]
            best = counts.index(max(counts))
            poster_of = f"frame-{best:02d}.png"
            shots.append(_write(folder, "poster.png", pngs[best]))
            if frozen:
                notes.append("still moves with the clock frozen and CSS animations paused (a canvas, video, timer or "
                             "requestAnimationFrame loop)")
        b.call("Runtime.evaluate", b.sid, expression="0", awaitPromise=True, returnByValue=True)  # its answer reads
        # the events sent before it
    finally:
        for name in LOGGED:
            b.on.pop(name, None)
    return {"url": url, "folder": folder, "shots": shots, "animated": animated, "poster_of": poster_of,
            "fallback_fonts": fell, "notes": notes, "console": list(found["errors"].values()),
            "console_more": found["more"]}


UNCHECKED = "layout not checked"  # starts the note of a page that was shot and whose layout could not be read


def layout(b, url, size, scale, reduced=False):
    """T-8104: the page's layout flaws (LAYOUT) at a phone's width and at the shot's own, the same on every run (MOMENTS):
    [{width, kind, what, by|text}], or None when the page could not be read. T-13924: each width is read again in the dark
    theme, with no second load, and a flaw that only dark has carries scheme "dark". ponytail: a page whose script asks for the
    theme once, while it loads, keeps its light layout here; a second load per width would see it."""
    out = []
    for width in dict.fromkeys((min(NARROW, size[0]), size[0])):  # the shot's own size last: the browser is left at it
        seen = set()
        for scheme in (None, "dark"):
            b.emulate((width, size[1]), scale, scheme, reduced)
            if scheme is None:
                load(b, url)
            b.call("Runtime.evaluate", b.sid, expression=HOLD)  # for each theme: a change of theme can start animations of its own
            found = {}
            for at in MOMENTS:
                moving = b.call("Runtime.evaluate", b.sid, expression=f"{AT}({at})", returnByValue=True)
                got = b.call("Runtime.evaluate", b.sid, expression=f"{LAYOUT}({json.dumps([OVERLAP_SHARE, MAX_FAULTS])})", returnByValue=True)
                rows = (got.get("result") or {}).get("value")
                if not isinstance(rows, list):
                    return None
                for r in rows:
                    if isinstance(r, dict):  # one flaw once, at its worst
                        key = (r.get("kind"), r.get("what"))
                        found[key] = max(found.get(key, r), r, key=lambda x: x.get("by") or 0)
                if not (moving.get("result") or {}).get("value"):
                    break  # nothing moves: one look is all
            rows = [r for key, r in found.items() if key not in seen][:MAX_FAULTS]
            seen |= set(found)
            out += [dict(r, width=width, **({"scheme": scheme} if scheme else {})) for r in rows]
        b.emulate((width, size[1]), scale, None, reduced)
    return out


def _layout_line(f):
    what, at = _safe(str(f.get("what") or "")), f"{f['width']} px" + (" in dark" if f.get("scheme") == "dark" else "")
    return (f"layout at {at}: the page scrolls sideways by {f.get('by')} px, past the edge: {what}" if f.get("kind") == "sideways"
            else f"layout at {at}: texts lie on each other: {what} (\"{_safe(str(f.get('text') or ''))}\")")


def height(args):
    """--height H as an int, or None without it. UsageError for anything but a whole number 1 to MAX_HEIGHT."""
    from sampo import cli
    raw = getattr(args, "height", None)
    if raw is None:
        return None
    raw = str(raw).strip()
    if not (raw.isascii() and raw.isdigit() and 1 <= int(raw) <= MAX_HEIGHT):
        raise cli.UsageError(f"--height is one whole number 1 to {MAX_HEIGHT}: {_safe(args.height)!r}")
    return int(raw)


def view(args):
    """(size, scale) for --profile (fm critique's table), else the default viewport; --height replaces its height."""
    from sampo import critique
    p = critique.PROFILES.get(getattr(args, "profile", None))
    (w, h), scale = ((p["width"], p["height"]), p["scale"]) if p else (SIZE, 1)
    return (w, height(args) or h), scale


def views(args):
    """[(width|None, scheme|None)] from --width W[,W…] and --scheme: widths outer, light before dark; [(None, None)]
    with neither. UsageError for a width that isn't a whole number 1 to MAX_WIDTH or over MAX_VIEWS widths."""
    from sampo import cli
    raw = getattr(args, "width", None)
    widths = [None]
    if raw is not None:
        parts = [x.strip() for x in raw.split(",")]
        if not all(x.isascii() and x.isdigit() and 1 <= int(x) <= MAX_WIDTH for x in parts) or len(parts) > MAX_VIEWS:
            raise cli.UsageError(f"--width is up to {MAX_VIEWS} whole numbers 1 to {MAX_WIDTH}, comma-separated: "
                                 f"{_safe(raw)!r}")
        widths = [int(x) for x in parts]
    scheme = getattr(args, "scheme", None)
    return [(w, s) for w in widths for s in ({"both": ["light", "dark"], None: [None]}.get(scheme) or [scheme])]


def _checks_layout(args):
    """The project's own pages are checked (a file, this machine's app); another site's (--remote) and a page whose layout is
    meant to break the rule (--no-layout) are only shot."""
    return not getattr(args, "remote", False) and not getattr(args, "no_layout", True)


def _run(path, urls, base, args):
    """Every page through one browser: (pages, failed). A view per --width and --scheme, in PAGE-W-SCHEME/."""
    pages, failed, taken = [], [], set()
    try:
        size, scale = view(args)
        b = Browser(path, size, scale, getattr(args, "reduced_motion", False))
    except (OSError, RuntimeError, EOFError, ValueError) as e:  # TimeoutError is an OSError
        return pages, [{"url": ", ".join(urls), "error": f"the browser ({path}) did not start: {e}"}]
    try:
        if args.frozen:
            b.call("Page.addScriptToEvaluateOnNewDocument", b.sid, source=FREEZE)
        matrix, dead = views(args), False
        for url in urls:
            slug = _slug(url, taken)
            for width, scheme in matrix:
                name = "-".join(str(x) for x in (slug, width, scheme) if x)
                try:
                    if width or scheme:
                        b.emulate((width or size[0], size[1]), scale, scheme, getattr(args, "reduced_motion", False))
                    full = bool(getattr(args, "full", False))
                    pages.append(shoot(b, url, _folder(base, name), args.frames, args.every, args.frozen, full,
                                                 clicks=getattr(args, "click", None) or ()))
                    if width or scheme:
                        pages[-1].update(width=width or size[0], scheme=scheme)
                    if full:
                        pages[-1]["full"] = True
                    if args.diff is not None:
                        pages[-1]["diff"] = compare(pages[-1], args.diff)
                except (OSError, RuntimeError, EOFError, ValueError) as e:
                    failed.append({"url": url, "error": str(e)})
                    if isinstance(e, (EOFError, TimeoutError)):  # the browser is gone or hung: the rest would wait too
                        failed += [{"url": u, "error": "not tried: the browser stopped answering"}
                                   for u in urls[urls.index(url) + 1:]]
                        dead = True
                        break
            if dead:
                break
            if pages and pages[-1]["url"] == url and _checks_layout(args):
                try:
                    pages[-1]["layout"] = layout(b, url, size, scale, getattr(args, "reduced_motion", False))
                    if pages[-1]["layout"] is None:
                        raise ValueError("the page gave no answer")
                except (RuntimeError, ValueError, TimeoutError) as e:  # the shots are taken: only the check is missing
                    pages[-1]["notes"].append(f"{UNCHECKED}: {e}")
    except (OSError, RuntimeError, EOFError, ValueError) as e:
        failed.append({"url": ", ".join(urls), "error": f"the browser ({path}) failed: {e}"})
    finally:
        b.close()
    return pages, failed


def cmd_shot(args):
    from sampo import cli
    if not 0 <= args.frames <= MAX_FRAMES:
        raise cli.UsageError(f"--frames is 0 to {MAX_FRAMES}")
    if not MIN_EVERY <= args.every <= MAX_EVERY:
        raise cli.UsageError(f"--every is {MIN_EVERY} to {MAX_EVERY} ms")
    views(args)  # a bad --width or --height is refused before anything starts
    height(args)
    urls = [_url(t, getattr(args, "remote", False)) for t in args.targets]
    if args.out:
        base = os.path.abspath(args.out)
        if os.path.islink(base):
            raise cli.UsageError(f"--out {_safe(base)} is a link: name a real folder")
        if os.path.exists(base) and not os.path.isdir(base):
            raise cli.UsageError(f"--out {_safe(base)} isn't a folder")
    else:
        base = os.path.join(cli.resolve(args).dir, "shots")
    if args.diff is not None:  # "" too: a gate given an empty BASE must not pass having compared nothing
        if not args.diff.strip() or not os.path.isdir(args.diff):
            raise cli.UsageError(f"--diff {_safe(args.diff)!r} isn't a folder: name an earlier fm shot --out")
        args.diff = os.path.abspath(args.diff)
        mine, theirs = os.path.realpath(base), os.path.realpath(args.diff)
        if theirs == mine or theirs.startswith(mine + os.sep):  # a page's folder is cleared before it's shot
            raise cli.UsageError(f"--diff {_safe(args.diff)} is where these shots go and would be cleared: "
                                   "shoot into another --out")
    path, bad = find_browser("fm shot")
    if not path:
        why = bad
        if args.diff is None:
            return cli.out(args, {"skipped": why}, f"fm shot: skipped: {why}.")
        cli.out(args, {"skipped": why, "compared": False}, f"✗ fm shot --diff: not compared: {why}.")
        sys.exit(1)
    os.makedirs(base, exist_ok=True)
    # a second run into Foreman's folder waits for the first; --out is the user's folder: no .lock left in it
    with killable(), contextlib.nullcontext() if args.out else c.lock(base, timeout=LOCK_S):
        pages, failed = _run(path, urls, base, args)
    if pages:
        try:  # T-12269: the user's next message may judge this screen
            from sampo import taste
            taste.shown(os.path.join(pages[-1]["folder"], "viewport.png"))
        except OSError:  # a shot never fails over it
            pass
    lines = [f"note: {bad}; used {_safe(path)}"] if bad else []
    for pg in pages:
        names = [os.path.basename(s) for s in pg["shots"]]
        frames = [n for n in names if n.startswith("frame-")]
        lines.append(f"fm shot: {_safe(pg['url'])} → {_safe(pg['folder'])}")
        lines.append("  viewport.png" + (" (the whole page)" if pg.get("full") else ""))
        if frames:
            lines.append(f"  {frames[0]}" + (f" … {frames[-1]}" if len(frames) > 1 else "")
                         + f" ({len(frames)} frames {args.every} ms apart, real time"
                         + (", frozen clock" if args.frozen else "") + ")")
        if pg["poster_of"]:
            lines.append(f"  poster.png ({pg['poster_of']}: the most painted of {len(frames)})")
        elif len(frames) > 1:
            lines.append("  no poster: the page held still")
        lines += [f"  note: {n}" for n in pg["notes"]]
        mark = "  ✗ " if args.diff else "  note: "  # under --diff a font problem fails the run
        if pg["fallback_fonts"] is None:
            lines.append(mark + "fonts couldn't be checked (document.fonts didn't answer in time)")
        elif pg["fallback_fonts"]:
            lines.append(mark + "fonts fell back: " + ", ".join(
                f"{_safe(f['family'])} ({_safe(f['status'])})" for f in pg["fallback_fonts"]))
        logged, more = pg.get("console") or [], pg.get("console_more", 0)
        if logged:  # T-3759: the page's own errors, the first three, quoted: it is the page's text, not ours
            total = len(logged) + more
            lines.append(f"  note: console: {total} logged error{'s' if total != 1 else ''}: "
                         + "; ".join(f'"{_safe(e["text"][:100])}" ({e["kind"]})' for e in logged[:3])
                         + (" …" if len(logged) > 3 or more else ""))
        lines += [f"  ✗ {_layout_line(f)}" for f in pg.get("layout") or ()]
        d = pg.get("diff")
        if d and "error" in d:
            lines.append(f"  ✗ diff: no usable baseline: {_safe(d['error'])}")
        elif d and not d["changed"]:
            lines.append(f"  diff: identical to {_safe(d['baseline'])}")
        elif d:
            x0, y0, x1, y1 = d["bbox"]
            fl = f"floor {d['floor']}, from the baseline's {d['frames']} frames" if d["frames"] else \
                "floor unmeasured: the baseline has no frames, so any change fails"
            lines.append(("  diff: " if d["ok"] else "  ✗ diff: ") + f"{d['changed']} pixels changed in "
                         f"x {x0}-{x1 - 1}, y {y0}-{y1 - 1} ({fl}): " + ("within it" if d["ok"] else "over it"))
        if d and "error" not in d and d["floor"] > NOISY * d["total"]:
            lines.append(f"  note: animated baseline: its frames differ by {100 * d['floor'] / d['total']:.0f}% of "
                         "the page, so the pass line is loose; shoot the baseline and this run with --frozen")
    lines += [f"✗ {_safe(f['url'])}: {_safe(f['error'])}" for f in failed]
    cli.out(args, {"browser": path, "pages": pages, "failed": failed}, "\n".join(lines))
    if failed or any(p.get("layout") for p in pages) or (args.diff is not None and any(not p["diff"]["ok"] or p["fallback_fonts"] is None
                                                or p["fallback_fonts"] for p in pages)):
        sys.exit(1)
    return None
