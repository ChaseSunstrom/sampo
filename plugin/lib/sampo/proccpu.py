"""Small best-effort process counters. Never wait for a competing writer in a hook."""
import fcntl
import json
import os
import stat
import time

from sampo import core as c

CAP = 4 * 1024 * 1024
_SAFE = os.O_NOFOLLOW | os.O_NONBLOCK


def own_cpu_ms():
    return round(time.process_time_ns() / 1e6, 3)


def kids_cpu_ms():
    t = os.times()
    return round((t.children_user + t.children_system) * 1000, 3)


def _regular(fd):
    st = os.fstat(fd)
    return stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_uid == os.geteuid()


def append(row):
    """One append, rotating under the active file lock. A racing writer may drop a sample."""
    try:
        data = (json.dumps(dict(t=c.now(), **row), separators=(',', ':'), allow_nan=False) + '\n').encode()
        state = c.state_dir()
        os.makedirs(state, mode=0o700, exist_ok=True)
        path = os.path.join(state, 'cpu.jsonl')
        for _ in range(2):
            fd = os.open(path, _SAFE | os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                if not _regular(fd):
                    return
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                st = os.fstat(fd)
                if not os.path.samestat(st, os.lstat(path)):
                    continue
                if st.st_size >= CAP:
                    os.replace(path, path + '.1')
                    continue
                os.write(fd, data)
                return
            finally:
                os.close(fd)
    except (OSError, ValueError, TypeError):
        pass


def read(path, *, required=False):
    """An interrupted final write, a broken row or a missing file costs only that sample."""
    try:
        with open(path, 'rb', opener=lambda p, flags: os.open(p, flags | _SAFE)) as f:
            if not _regular(f.fileno()):
                return
            for line in f:
                try:
                    row = json.loads(line)
                    if isinstance(row, dict):
                        yield row
                except (ValueError, RecursionError):
                    continue
    except OSError:
        if required:
            raise


def rows(state=None):
    path = os.path.join(state or c.state_dir(), 'cpu.jsonl')
    yield from read(path + '.1')
    yield from read(path)


def hook(event, tool):
    if not isinstance(tool, str) or len(tool) > 96 or not tool.replace('_', '').replace('-', '').isalnum():
        tool = ''
    append(dict(kind='hook_cpu', event=event, tool=tool, cpu=own_cpu_ms()))


def parent_id():
    value = c.env_get('SAMPO_VERB_ID') or ''
    if len(value) <= 64 and value.isascii() and value.replace('-', '').replace('_', '').isalnum():
        return value
    return None


def append_cost(row):
    """Serialize short writes and prune once per UTC day under a stable lock across renames."""
    import tempfile
    state = c.state_dir()
    os.makedirs(state, mode=0o700, exist_ok=True)
    path = os.path.join(state, 'costs.jsonl')
    lock = os.open(path + '.lock', _SAFE | os.O_WRONLY | os.O_CREAT, 0o600)
    try:
        if not _regular(lock):
            return
        # Only a test launcher waits here. Keep simultaneous completions across the
        # daily rename without making a hung writer block a test result indefinitely.
        for delay in (0.002, 0.004, 0.008, 0.016, 0.032, 0.064, 0):
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if not delay:
                    return
                time.sleep(delay)
        day = int(time.time() // 86400)
        if os.fstat(lock).st_size == 0 or os.fstat(lock).st_mtime // 86400 != day:
            if os.path.lexists(path):
                st = os.lstat(path)
                if not stat.S_ISREG(st.st_mode) or st.st_uid != os.geteuid() or st.st_nlink != 1:
                    return
                cutoff = time.time() - 14 * 86400
                with tempfile.NamedTemporaryFile(dir=state, delete=False) as tmp:
                    try:
                        for old in read(path, required=True):
                            if isinstance(old.get('t'), (int, float)) and old['t'] >= cutoff:
                                tmp.write((json.dumps(old) + '\n').encode())
                        tmp.flush()
                        os.replace(tmp.name, path)
                    finally:
                        if os.path.exists(tmp.name):
                            os.unlink(tmp.name)
            os.write(lock, b'1')
        fd = os.open(path, _SAFE | os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            if _regular(fd):
                os.write(fd, (json.dumps(row, allow_nan=False) + '\n').encode())
        finally:
            os.close(fd)
    finally:
        os.close(lock)
