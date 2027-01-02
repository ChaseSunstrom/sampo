"""Lazy imports, hashing, the temp folder and the lazy regex (T-11018, step 1): what a hook's import path must not pay for.

Stdlib only (see __init__.py). core.py re-exports every name here.
"""
import os
import re
import sys


class _Later:
    """T-2023: a standard module imported on first attribute use: a hook that runs no process skips subprocess
    (~2.5 ms). Attributes come from the real module each time, so mock.patch("subprocess.run") still applies."""

    def __init__(self, name):
        self._name = name

    def __getattr__(self, attr):
        if attr.startswith("__") or attr == "_name":
            raise AttributeError(attr)
        return getattr(__import__(self._name, fromlist=["_"]), attr)  # fromlist: a dotted name returns its own module


# T-3577: off every hook's path too (tempfile brings shutil, random and the compression modules: ~5 ms a hook)
hashlib, shutil, tempfile = map(_Later, ("hashlib", "shutil", "tempfile"))


def _builtin_hash(module, name):
    """hashlib's constructor `name`: the interpreter's own when built in (T-3577: hashlib loads OpenSSL, ~2 ms of a
    hook's CPU; the digests are the same)."""
    try:
        return getattr(__import__(module), name)
    except (ImportError, AttributeError):
        return getattr(hashlib, name)


def sha1(data=b"", **kw):
    return _builtin_hash("_sha1", "sha1")(data, **kw)


def sha256(data=b"", **kw):
    return _builtin_hash("_sha2", "sha256")(data, **kw)


def which(name):
    """shutil.which(name) without importing shutil on a hook's path (T-3577; it brings bz2 and lzma): the first
    executable file of that name on PATH, else None. shutil answers once it is loaded, and a name with a folder in it."""
    if "shutil" in sys.modules or os.path.dirname(name) or os.name != "posix" or not os.environ.get("PATH"):
        return shutil.which(name)
    for d in dict.fromkeys(os.environ["PATH"].split(os.pathsep)):
        path = os.path.join(d, name)
        if os.path.exists(path) and os.access(path, os.F_OK | os.X_OK) and not os.path.isdir(path):
            return path
    return None


TEMP_VARS = ("TMPDIR", "TEMP", "TMP")  # the names a temp folder comes from, in the order tempfile asks them
_TEMPDIR = None


def gettempdir():
    """tempfile.gettempdir(), without importing tempfile on a hook's path (T-3577): the same candidates in order, each
    tried as tempfile tries it (a fresh file created, written and removed); tempfile answers once it is loaded."""
    global _TEMPDIR
    if "tempfile" in sys.modules:
        return tempfile.gettempdir()
    if _TEMPDIR is None:
        dirs = [d for d in (os.getenv(k) for k in TEMP_VARS) if d] + ["/tmp", "/var/tmp", "/usr/tmp"]
        try:
            dirs.append(os.getcwd())
        except OSError:
            dirs.append(os.curdir)
        for d in dirs:
            d = d if d == os.curdir else os.path.abspath(d)
            try:
                fd, name = mkstemp(d, "tmp", "")
                try:
                    try:
                        os.write(fd, b"blat")
                    finally:
                        os.close(fd)
                finally:
                    os.unlink(name)
                _TEMPDIR = d
                return d
            except OSError:
                continue
        return tempfile.gettempdir()  # none usable: its own FileNotFoundError
    return _TEMPDIR


class lazy:  # lowercase: reads like re.compile at each site
    """T-2020: a module-level pattern compiled on first use; a hook uses few of the ~190 its modules define."""

    def __init__(self, pattern, flags=0):
        self._args = (pattern, flags)

    def __getattr__(self, name):  # only reached for what isn't cached yet
        if name.startswith("__") or name == "_args":
            raise AttributeError(name)
        attr = getattr(re.compile(*self._args), name)
        setattr(self, name, attr)
        return attr


def nofollow(path, flags):
    """The opener= for a built-in open() that writes a temp file under a name someone could guess (PATH.<pid>.tmp): a link
    planted at that name fails the open, where it would have sent the text into the link's target (T-14291)."""
    return os.open(path, flags | getattr(os, "O_NOFOLLOW", 0), 0o666)  # 0o666: what open() itself asks for


def mkstemp(d, prefix, suffix):
    """tempfile.mkstemp(suffix, prefix, d) without importing tempfile on a hook's path (T-3577): a new file made
    exclusively (O_EXCL, never through a link) at an unguessable name, mode 0600; (fd, its absolute path)."""
    d = os.path.abspath(d)
    for _ in range(100):  # tempfile.TMP_MAX
        name = os.path.join(d, prefix + os.urandom(6).hex() + suffix)
        try:
            return os.open(name, os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600), name
        except FileExistsError:
            continue
    raise FileExistsError(17, "No usable temporary file name found")  # errno.EEXIST
