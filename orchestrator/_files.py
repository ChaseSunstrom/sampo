"""How the package writes files: never through a path another user could have pre-placed a symlink at.

A new log is created with O_EXCL|O_NOFOLLOW at mode 0600 (an existing file or symlink at the path is an error, not a
file to follow), in a directory the package made private (0700). A saved document is written to a random temp name in
its own directory (mkstemp is O_EXCL, 0600) and renamed over the target, so a reader never sees half a file.
"""
import os
import tempfile


def private_dir(prefix="orchestrator-"):
    """A fresh 0700 directory under the system temp dir (mkdtemp creates it exclusively)."""
    return tempfile.mkdtemp(prefix=prefix)


def create_new(path):
    """Open `path` for binary writing; FileExistsError when anything (a file, a symlink) is already there."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0), 0o600)
    return os.fdopen(fd, "wb")


def open_append(path):
    """A line-buffered text append handle; a symlink at `path` is an error (OSError), a new file is 0600."""
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0), 0o600)
    return os.fdopen(fd, "a", encoding="utf-8", buffering=1)


def atomic_write(path, text):
    d = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".orch-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return path
