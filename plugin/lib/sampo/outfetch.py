"""T-6128. Read a bounded part of a compact save, only by ID in this session.
The descriptor checks and isolated regular expression match adapt 93d4449f24."""
import json
import os
import re
import stat
import subprocess
import sys

from sampo import core as c

SHOWN_MAX, WIDTH = 40, 500
SAVE_MAX = 2_000_000
GREP_S = 3


def _read(session, ident=None):
    if not re.fullmatch(r"[\w-]{1,100}", session or "") or (ident is not None and not re.fullmatch(r"[0-9a-f]{12}", ident)):
        raise ValueError("use a compact output ID from this session")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    root = os.open(os.path.join(c.state_dir(), "outputs"), flags)
    try:
        folder = os.open(session, flags, dir_fd=root)
    finally:
        os.close(root)
    try:
        fd = os.open(".compact.json" if ident is None else ident + ".txt", os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=folder)
    finally:
        os.close(folder)
    with os.fdopen(fd, "rb") as f:
        st = os.fstat(f.fileno())
        if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_uid != os.getuid()
                or st.st_mode & 0o077 or st.st_size > 4 * SAVE_MAX + 1024):
            raise ValueError("not a private saved output")
        text = f.read((256 << 10) if ident is None else 4 * SAVE_MAX + 1025).decode("utf-8")
    if len(text) > SAVE_MAX + 256:
        raise ValueError("oversize saved output")
    return text


def _hits(text, grep):
    """Time-box even a pathological regex. The child sees only the read bytes on stdin."""
    if not 1 <= len(grep) <= 200:
        raise ValueError("expected a regex of 1 to 200 characters")
    code = """import itertools, json, re, sys
rx = re.compile(sys.argv[1])
rows = sys.stdin.buffer.read().decode("utf-8").splitlines()
hits = (i for i, line in enumerate(rows, 1) if rx.search(line))
print(json.dumps(list(itertools.islice(hits, 41))))
"""
    try:
        p = subprocess.run([sys.executable, "-I", "-S", "-c", code, grep], input=text.encode(),
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=GREP_S)
    except subprocess.TimeoutExpired:
        raise ValueError("pattern took too long, try a simpler one")
    if p.returncode:
        raise ValueError("could not match that pattern")
    return json.loads(p.stdout)


def select(text, grep=None, lines=None, around=None):
    """(rows, the line numbers to show) for one part of a saved text (T-6128): grep hits with context, or a line
    range. ValueError says what was asked wrongly. Shared with sampo code's retrieve tool (toolcompress.fetch)."""
    rows = text.splitlines()
    if around is not None and (grep is None or not 0 <= around <= 20):
        raise ValueError("use --around 0 to 20 with --grep")
    if grep is not None:
        n = 2 if around is None else around
        keep = sorted({j for i in _hits(text, grep) for j in range(max(1, i - n), min(len(rows), i + n) + 1)})
    else:
        a, b = 1, len(rows)
        if lines is not None:
            span = re.fullmatch(r"([0-9]{1,8})-([0-9]{1,8})", lines)
            if not span or not 1 <= (a := int(span[1])) <= (b := int(span[2])) or a > len(rows):
                raise ValueError("use --lines A-B with 1 <= A <= B and A inside this output")
        keep = range(a, min(len(rows), b) + 1)
    return rows, keep


def render(rows, keep):
    """(the numbered lines to show, whether more follow)."""
    shown = [f"{i}: {c.fit(c.plain(rows[i-1]), WIDTH)}" for i in keep[:SHOWN_MAX]]
    more = len(keep) > SHOWN_MAX
    if more:
        shown.append(f"More lines available. Use --lines starting after {keep[SHOWN_MAX-1]}.")
    return shown, more


def cmd_out(args):
    from sampo import cli
    session = c.session_id()
    try:
        # Search only the redacted stream. A requested range can start in the middle of a key.
        text = c.redact_output(_read(session, args.saved_id), keep_lines=True)
        rows, keep = select(text, args.grep, args.lines, args.around)
    except (OSError, UnicodeError):
        raise cli.UsageError("no readable output with that ID in this session")
    except ValueError as error:
        raise cli.UsageError(str(error))
    shown, more = render(rows, keep)
    return cli.out(args, dict(id=args.saved_id, lines=len(rows), shown=shown, more=more), "\n".join(shown) or "No matches.")

def status():
    """Only aggregate values leave this session's bounded ledger."""
    try:
        data = json.loads(_read(c.session_id()))
        lines = []
        for cls in ("delta", "json", "log"):
            rows = data.get(cls)
            if not isinstance(rows, list) or not 0 < len(rows) <= 200:
                continue
            if any(type(row.get("fetch")) is not bool or type(row.get("saved")) is not int
                   or not 0 < row["saved"] <= SAVE_MAX for row in rows):
                continue
            chars = sum(row["saved"] for row in rows)
            misses = sum(row["fetch"] for row in rows)
            lines.append(f"{cls} could save {chars:,} characters, {misses}/{len(rows)} outputs requested again")
        return lines
    except (OSError, ValueError, AttributeError, TypeError, RecursionError):
        return []
