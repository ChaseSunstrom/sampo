"""T-6518: the visual-variety layer's per-repo memory, a JSON-lines ring at <repo>/.sampo/state/variety.jsonl.

It imports nothing heavy, so the card runner (outside the jail, the only reader and writer of a repo's memory) loads it
without the art and panel kits that variety.py pulls in; variety re-exports it. remember() appends one pick under the
file's lock and trims the ring in place; recent() reads the last picks and skips a damaged line; clean() drops what is
not a pick from a list a caller passed.
"""
import fcntl
import json
import os
import time

WINDOW = 24  # how many recent picks the penalty and the judge's novelty look back over
LOCK_WAIT = 5.0  # seconds a writer waits for another writer's lock before giving the memory up for this picture
TAIL_BYTES = 1 << 17  # a read or a trim looks at this much of the file's end: 4 * WINDOW records are a few kilobytes


def memory_path(repo):
    """The per-repo memory file: <repo>/.sampo/state/variety.jsonl (created on the first remember)."""
    return os.path.join(repo, ".sampo", "state", "variety.jsonl")


def sig(kind, style, density):
    return f"{kind}|{style}|{density}"


def _record(p):
    return {"sig": sig(p["kind"], p["style"], p["density"]), "kind": p["kind"], "style": p["style"],
            "density": p["density"]}


def _linked(path):
    """True when the file, .sampo/state or .sampo (memory_path's layout) is a symlink."""
    d = os.path.dirname(path)
    return any(os.path.islink(part) for part in (path, d, os.path.dirname(d)))


def _lock(fd):
    """An exclusive flock on fd, waited for at most LOCK_WAIT seconds (a stuck holder must not hang a picture)."""
    end = time.monotonic() + LOCK_WAIT
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            if time.monotonic() >= end:
                raise TimeoutError("the variety memory is locked by another writer")
            time.sleep(0.005)


def remember(path, p):
    """Append one pick to the ring at path (the directory is made if it is missing). A path whose file, state directory
    or .sampo directory is a symlink is refused: the memory lives in the repo, and a committed link must not send the
    write elsewhere. A writer holds the file's lock for its append and its trim, so a trim never drops a line another
    writer added; a ring whose last line has no newline gets one first, so the new record stays a whole line. The file
    is trimmed back to the window once it has grown well past it, so reads stay short."""
    if _linked(path):
        raise ValueError("the variety memory path has a symlink: refused")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    line = (json.dumps(_record(p), sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW | os.O_CLOEXEC, 0o644)
    try:
        _lock(fd)  # released when fd closes
        size = os.fstat(fd).st_size
        if size and os.pread(fd, 1, size - 1) != b"\n":
            line = b"\n" + line
        os.write(fd, line)
        data = os.pread(fd, TAIL_BYTES, max(0, size + len(line) - TAIL_BYTES))
        lines = data.splitlines(keepends=True)
        if len(lines) > 4 * WINDOW:
            os.ftruncate(fd, 0)
            os.write(fd, b"".join(lines[-WINDOW:]))  # O_APPEND: from the new end, which is 0
    finally:
        os.close(fd)


def _valid(rec):
    return (isinstance(rec, dict) and all(isinstance(rec.get(k), str) and rec.get(k) for k in ("kind", "style"))
            and isinstance(rec.get("sig", ""), str))


def clean(picks):
    """The picks in a list a caller passed (the runner's `recent`): what is not a pick is dropped, the last WINDOW kept."""
    return [r for r in picks if _valid(r)][-WINDOW:] if isinstance(picks, list) else []


def recent(path, n=WINDOW):
    """The last n remembered picks, oldest first; a missing file, a symlinked one or n of 0 is empty and a damaged line
    is skipped. Only the file's last TAIL_BYTES are read, so a ring grown by a stray writer stays cheap."""
    if n <= 0 or _linked(path):
        return []
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError:
        return []
    try:
        size = os.fstat(fd).st_size
        data = os.pread(fd, TAIL_BYTES, max(0, size - TAIL_BYTES))
    finally:
        os.close(fd)
    lines = data.decode("utf-8", "replace").splitlines()
    if size > TAIL_BYTES:
        lines = lines[1:]  # the first line of a cut read is partial
    out = []
    for line in lines:
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if _valid(rec):
            out.append(rec)
    return out[-n:]
