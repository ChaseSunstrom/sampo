"""T-3222: Sampo's sandbox, in layers. The job tier runs a command in its own user, mount, pid, ipc and uts namespaces
through bwrap (already on most Linux machines; nothing is installed): the system read-only, /tmp and /run fresh (no
session bus, no docker socket), only the job's project and the folders it names writable, credential folders empty
and credential files /dev/null, secret-looking variables gone from its environment, and the network off unless the
job asks for it, or only an allowlist through a filtering proxy outside (net="allow"). What would run later outside
the job (git hooks and config, Claude Code's project settings) is read-only even in its project, and a job may name a
docker image instead (docker_argv). status() also reports the session tier (Claude Code's own sandbox) and Landlock.
Without bwrap or unprivileged user namespaces, available() says why and run() refuses unless its caller accepts
running plain."""
import contextlib
import csv
import errno
import fcntl
import functools
import hashlib
import io
import ipaddress
import json
import os
import pwd
import re
import shlex
import shutil
import signal
import socket
import socketserver
import stat
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlsplit

from sampo.base.text import NO_FILE_PARTS
from sampo import ipembed, jobgit  # T-14034: the IPv4 address an IPv6 one carries, read one way everywhere

# home-relative: a folder reads as empty, a file as /dev/null. ponytail: a fixed list of the usual places; a project's
# own .env or a browser profile elsewhere stays readable (reads are the session tier's denyRead and Landlock's job too)
CREDENTIALS = (".ssh", ".gnupg", ".aws", ".azure", ".kube", ".docker", ".config/gcloud", ".config/gh", ".config/sampo",
               ".password-store", ".local/share/keyrings", ".mozilla", ".config/google-chrome", ".config/chromium",
               ".config/BraveSoftware", ".var/app", ".pki", ".netrc", ".git-credentials", ".pypirc", ".npmrc",
               ".cargo/credentials.toml", ".claude/.credentials.json")
# what a run's own `sampo` verbs open: the test workers' key and the model router's key. Every other credential is nothing to it
RUN_KEYS = (".ssh", ".config/sampo")
SECRET_PARTS = {"KEY", "KEYS", "APIKEY", "PAT", "PWD", "PASS", "AUTH"}  # whole _-separated words
SECRET_WORDS = ("TOKEN", "SECRET", "PASSWORD", "PASSWD", "PASSPHRASE", "CREDENTIAL", "APIKEY", "PRIVATEKEY")  # anywhere
# in a project, what runs later outside the job: Claude Code's and editors' project settings and direnv, and in every
# git dir (the project's, its submodules', nested repos') the hooks and config (core.fsmonitor, filters): read-only in
# there, an empty read-only stand-in where one is missing, and each git dir a mount point so it can't be swapped. EDGES3:
# devcontainer.json too (it names the image the next check runs in, and an editor runs its initializeCommand on this machine)
PROTECTED = (".claude", ".mcp.json", ".envrc", ".vscode", ".devcontainer", ".devcontainer.json")
PROTECTED_FILES = (".mcp.json", ".envrc", ".devcontainer.json", "config", "config.worktree")  # the rest are folders
GIT_PROTECTED = ("hooks", "config", "config.worktree", "worktrees")
# EDGES3: the files of a git folder that say which config, and so which programs, git takes. One list: the pilot
# (lanepilot.GUARD_FILES) and the session tier (serve._sandbox_denied) read it too. GIT_ENTRY's last two belong only in a linked
# worktree's own entry (.git/worktrees/NAME): anywhere else git reads another folder's config through them, and an empty
# stand-in makes git fail, so what a job leaves there is taken away after it (_tidy)
GIT_ENTRY = ("config.worktree", "commondir", "gitdir")
GIT_STEERS = ("config", *GIT_ENTRY)
NO_WALK = {"node_modules", ".venv", "venv", "target", "dist", "build", "__pycache__", ".tox", ".git"}
AGENT_VARS = ("SSH_AUTH_SOCK", "GPG_AGENT_INFO", "DBUS_SESSION_BUS_ADDRESS")  # a door to a key holder outside
NETS = ("off", "allow", "on")
NET_DIR, RELAY_PORT = "/run/sampo-net", 3128  # inside: the proxy's socket folder, and the relay the job's proxy vars name
# inside the job's own network namespace: 127.0.0.1:RELAY_PORT to the proxy's unix socket, then the job itself
RELAY = r'''
import socket, subprocess, sys, threading
sock, cmd = sys.argv[1], sys.argv[2:]
srv = socket.socket()
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", %d))
srv.listen(64)
def pipe(a, b):
    try:
        while d := a.recv(65536):
            b.sendall(d)
    except OSError:
        pass
    try:
        b.shutdown(socket.SHUT_WR)
    except OSError:
        pass
def serve():
    while True:
        c, _ = srv.accept()
        u = socket.socket(socket.AF_UNIX)
        try:
            u.connect(sock)
        except OSError:
            c.close()
            continue
        threading.Thread(target=pipe, args=(c, u), daemon=True).start()
        threading.Thread(target=pipe, args=(u, c), daemon=True).start()
threading.Thread(target=serve, daemon=True).start()
sys.exit(subprocess.call(cmd))
''' % RELAY_PORT


class Unavailable(RuntimeError):
    """The job tier can't run here; the message says why."""


class Busy(Unavailable):
    """EDGES3: another job of the checkout has its turn (_Turn, _beside), and this one's time is up."""


class PathRefused(Unavailable, ValueError):
    """EDGES3: a path the job's walls stand on is not what it seems (a link, a name docker reads as options, a git folder that
    points elsewhere). Never run, never run plain instead, and never told to run on this machine."""


def secret(name):
    """Whether a variable name looks like it holds a secret: a KEY/PWD/PASS/AUTH word, TOKEN/SECRET/PASSWORD/PASSPHRASE
    anywhere in it (PGPASSWORD, NGROK_AUTHTOKEN), AWS_*, an agent socket. The shell's own PWD and OLDPWD aren't.
    T-6300 review: the job's env scrub keeps its own rule; the ledger's redaction (core.secret_name) is separate."""
    up = name.upper()
    if up in ("PWD", "OLDPWD"):
        return False
    return bool(set(up.split("_")) & SECRET_PARTS) or any(w in up for w in SECRET_WORDS) or up.startswith("AWS_") \
        or up in AGENT_VARS


def run_hidden():
    """T-6374: the logins and credentials that no command of an unattended run reads: CREDENTIALS but RUN_KEYS, and Claude
    Code's login in each config folder in use (fence.logins). For the kernel's bounds: landlock.hide, the worker's denyRead."""
    from sampo import fence
    home = os.path.expanduser("~")
    return list(dict.fromkeys([os.path.join(home, x) for x in CREDENTIALS if x not in RUN_KEYS] + fence.helper().logins()))


def clean_env(env):
    return {k: v for k, v in env.items() if not secret(k)}


@functools.lru_cache(maxsize=None)
def available():
    """(ok, why): whether bwrap can make the job's namespaces here, and its version or the reason it can't."""
    exe = shutil.which("bwrap")
    if not exe:
        return False, "no bwrap on PATH (the job tier needs bubblewrap)"
    try:
        r = subprocess.run([exe, "--unshare-all", "--unshare-user", "--disable-userns", "--die-with-parent",
                            "--ro-bind", "/", "/", "true"],
                           capture_output=True, text=True, timeout=20)
        v = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, f"bwrap didn't start: {e}"
    if r.returncode:
        return False, f"bwrap can't make namespaces here: {r.stderr.strip()[:160] or f'exit {r.returncode}'}"
    return True, v or "bwrap"


def _under(path, base):
    return path == base or path.startswith(base.rstrip("/") + "/")


def _entry(e):
    """(host, port or None) of an allowlist entry: pypi.org, *.pythonhosted.org, localhost:11434, [::1]:8080."""
    e = e.strip().lower().rstrip(".")
    if e.startswith("[") and "]:" in e:
        h, p = e[1:].split("]:", 1)
        return h, int(p) if p.isdigit() else None
    h, sep, p = e.rpartition(":")
    return (h, int(p)) if sep and p.isdigit() and ":" not in h else (e.strip("[]"), None)


def _host_is(host, pat):
    host = host.lower().rstrip(".")
    return host.endswith(pat[1:]) if pat.startswith("*.") else host == pat


def allowed(host, port, allow):
    """Whether an allowlist names host (exactly, or by a *.suffix) at port (an entry with no port: any port)."""
    return any(_host_is(host, h) and p in (None, port) for h, p in map(_entry, allow))


def _destinations(ip):
    """Keep checking the carrier as well as any destination it embeds (T-14034: ipembed reads every form)."""
    yield ipembed.mapped(ip)
    embedded = ipembed.carried(ip)
    if embedded is not ip and embedded != ipembed.mapped(ip):
        yield embedded


def vet(host, port, allow):
    """(ok, why, the addresses to try in order): on the allowlist, and every address it resolves to is public, or
    private or loopback with an entry that names this host and port; link-local and reserved addresses (cloud
    metadata) never. Only the addresses vetted are connected, so a second lookup can't swap one in (DNS rebinding)."""
    if not allowed(host, port, allow):
        return False, "not on the allowlist", None
    named = any(host.lower().rstrip(".") == h and p == port for h, p in map(_entry, allow))
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError) as e:
        return False, f"doesn't resolve ({e})", None
    if not infos:
        return False, "no resolved addresses", None
    for info in infos:
        for ip in _destinations(ipaddress.ip_address(info[4][0].split("%")[0])):
            # Python also marks ::1 reserved. It follows the explicit loopback rule below.
            if not ip.is_loopback and (ip.is_link_local or ip.is_multicast or ip.is_unspecified or ip.is_reserved):
                return False, "a link-local or reserved address (cloud metadata lives there)", None
            if not ip.is_global and not named:
                return False, "not a public address: allow it by name with its port", None
    return True, "", list(dict.fromkeys(info[4][0] for info in infos))


def _pipe(a, b):
    try:
        while d := a.recv(65536):
            b.sendall(d)
    except OSError:
        pass
    try:
        b.shutdown(socket.SHUT_WR)
    except OSError:
        pass


class _Proxy(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


def _handler(allow, log):
    class Handler(socketserver.BaseRequestHandler):
        def handle(self):  # one CONNECT host:port, or one plain http:// request; nothing else
            c, head = self.request, b""
            c.settimeout(30)
            while b"\r\n\r\n" not in head and len(head) < 16384:
                d = c.recv(4096)
                if not d:
                    return
                head += d
            words = head.split(b"\r\n", 1)[0].decode("latin-1").split()
            method, target = (words[0].upper(), words[1]) if len(words) == 3 else ("", "")
            try:
                if method == "CONNECT":
                    host, port = _entry(target)
                    rest = head.split(b"\r\n\r\n", 1)[1]
                else:
                    u = urlsplit(target)
                    host, port, rest = (u.hostname or "", u.port or 80, head) if u.scheme == "http" else ("", None, b"")
            except (ValueError, IndexError):  # a port past 65535, a head with no end: a bad request, not a crash
                host, port = "", None
            if port is not None and not 0 < port < 65536:
                port = None
            if not host or not port:
                c.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
                return
            ok, why, addrs = vet(host, port, allow)
            log.append((host, port, ok, why, addrs))
            if not ok:
                c.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
                return
            up = None
            for addr in addrs:  # each vetted address in turn (localhost is ::1 first in some namespaces)
                try:
                    up = socket.create_connection((addr, port), 15)
                    break
                except OSError:
                    continue
            if up is None:
                c.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
                return
            c.settimeout(None)
            up.settimeout(None)
            if method == "CONNECT":
                c.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
            if rest:
                up.sendall(rest)
            t = threading.Thread(target=_pipe, args=(up, c), daemon=True)
            t.start()
            _pipe(c, up)
            t.join()
            up.close()
    return Handler


def _homes(home=None):
    """The home folders whose credentials are masked: the one given (else $HOME's) and the account's own, whatever
    $HOME says."""
    try:
        real = pwd.getpwuid(os.getuid()).pw_dir
    except (KeyError, OSError):
        real = None
    return list(dict.fromkeys(os.path.realpath(h) for h in (home or os.path.expanduser("~"), real) if h))


def _writable(root, writes, homes):
    """[root, writes...] as real paths; ValueError for one that is /, a home folder or above one, or ~/.claude, and
    (EDGES3) PathRefused for one named inside root that leads out of it: a job before this one can have put that link there."""
    top = os.path.realpath(root)
    for w in writes:
        if any(_under(os.path.abspath(w), r) for r in (os.path.abspath(root), top)) and not _under(os.path.realpath(w), top):
            raise PathRefused(f"{w} is in the project and leads out of it, to {os.path.realpath(w)}: name that folder itself")
    rw = list(dict.fromkeys([os.path.realpath(root)] + [os.path.realpath(w) for w in writes if os.path.isdir(w)]))
    for w in rw:
        for h in homes:
            if _under(h, w) or w == os.path.join(h, ".claude"):
                raise ValueError(f"{w} would make {h if _under(h, w) else w} writable: name a project folder")
    return rw


GONE = jobgit.GONE  # nothing is there: a name no file can have and a round of links are nothing git could follow either
LINKS_DEEP, LINKS_MANY = 20, 5000  # submodules in one another, and in all: more is no project's, and is not followed to its end


def _cant(p, why):
    """EDGES3: what the checks around a job can't read, reach or finish is never taken for as it was: PathRefused, with its path."""
    return PathRefused(f"{_shown(p)} can't be checked ({why}), and a job can have left something there that git on this machine "
                       "would run: look at it, and repair or remove it, before you run git or a job in this project")


def _which(path, folder=None):
    """Which file is at path (device and inode), or None with none there."""
    try:
        st = os.stat(path, dir_fd=folder, follow_symlinks=False)
    except OSError as e:
        if e.errno in GONE:
            return None
        raise _cant(path, e.strerror or e) from None
    return st.st_dev, st.st_ino


def _walk(top):
    """os.walk, but a folder of this user it can't read is a refusal. In another user's no job can have made or written anything."""
    def failed(e):
        try:
            mine = os.lstat(e.filename).st_uid == os.getuid()
        except OSError:
            mine = True
        if mine and e.errno not in GONE:
            raise _cant(e.filename, e.strerror or e)
    return os.walk(top, onerror=failed)


def _git_found(w):
    """(the git dirs in a job's folder, its .git files): its own .git, nested repos' up to three folders down, those of the
    submodules its index names wherever they are, and in each git dir its submodules' (.git/modules/**). A link counts as a
    file. ponytail: vendor and build folders aren't walked, so a repo inside one isn't found."""
    dirs, files = set(), set()

    def add(g):
        if _which(g):
            (dirs if os.path.isdir(g) and not os.path.islink(g) else files).add(g)
    for d, subs, _ in _walk(w):
        add(os.path.join(d, ".git"))
        subs[:] = [s for s in subs if s not in NO_WALK] if d[len(w):].count(os.sep) < 3 else []
    for g in list(dirs):
        dirs.update(_modules(g))
    for g in sorted(dirs):
        _no_pointers(g)
    starts = _starts(w, dirs | files)

    def enter(g):
        if _plain_below(os.path.dirname(g), w):
            add(g)
        if g in dirs:
            _no_pointers(g)
        return g in dirs or g in files
    _gitlinks(w, enter, starts=starts)
    return sorted(dirs), sorted(files)


def _starts(w, gits):
    """The checkouts whose index can name a submodule in w: w, each one around it, and those whose .git is among gits, in it."""
    out, top, at = [w], _box_top(w), w
    while top and at != top:
        at = os.path.dirname(at)
        g = os.path.join(at, ".git")
        if _which(g):
            if os.path.isdir(g):
                _no_pointers(g)
            out.append(at)
    return list(dict.fromkeys([*out, *(os.path.dirname(g) for g in sorted(gits) if os.path.basename(g) == ".git")]))


def _raise(e):
    raise e


def _gitlinks(w, enter=lambda g: True, trouble=_raise, starts=None):
    """EDGES3: the submodule folders in w that the index of the checkout at w (or of those at starts) names, set up or not, and
    theirs: `git status` there runs git in each. enter(its .git) says whether to go into one. Read anew each time: a job can write
    an index and set its times back. One behind a link is not gone into, as git does not, nor one folder twice.
    trouble(PathRefused): for an index that can't be
    read or an entry that can't be git's, and past the limits; where it returns, the others are gone through all the same."""
    out, todo = [], [(at, 0) for at in ([w] if starts is None else starts)]
    seen = {_which(at) for at, _ in todo}
    while todo:
        at, depth = todo.pop()
        for link in _links_in_index(at, trouble):
            if not _under(link, w):
                continue  # out of the job's reach
            if depth >= LINKS_DEEP or len(out) >= LINKS_MANY:
                trouble(_cant(os.path.join(at, ".git"), f"its index goes on to more than {LINKS_DEEP} submodules in one another, or {LINKS_MANY} in all"))
                break
            out.append(link)
            g = os.path.join(link, ".git")
            try:
                if enter(g) and _plain_below(g, w) and (which := _which(link)) not in seen:
                    seen.add(which)
                    todo.append((link, depth + 1))
            except PathRefused as e:
                trouble(e)
    return out


def _plain_below(p, root):
    """Whether p is there and is reached through no link, nor is one."""
    try:
        folder, name, at = _reach(p, root)
        try:
            return at == p and not stat.S_ISLNK(os.stat(name, dir_fd=folder, follow_symlinks=False).st_mode)
        finally:
            os.close(folder)
    except OSError as e:
        if e.errno in GONE:
            return False
        raise _cant(p, e.strerror or e) from None


def _no_wait(path, flags):
    return os.open(path, flags | os.O_NONBLOCK)  # a pipe a job put there is not waited for


def _index(w):
    """The index of the checkout at w, by its .git."""
    g = os.path.join(w, ".git")
    if not os.path.isdir(g):
        with open(g, encoding="utf-8", opener=_no_wait) as fh:
            g = os.path.join(w, fh.read(8192).partition("gitdir:")[2].strip())
    return os.path.join(g, "index")


def _links_in_index(w, trouble):
    """The submodule folders the index of w names that git could have made; trouble(PathRefused) for the index, or for others."""
    g = os.path.join(w, ".git")
    try:
        index, rows = _index_names(w, g)
    except PathRefused as e:
        trouble(e)
        return []
    if odd := next((row for row in rows if row[0] not in GIT_MODES), None):
        trouble(_cant(index, f"it has {odd[1]!r} with mode {odd[0]:o}, which git writes for nothing"))
    names = [n for mode, n in rows if mode & 0o170000 == 0o160000]  # as git tells one: by these bits alone
    good = [n for n in names if not set(NO_FILE_PARTS) & set(n.lower().split("/"))]
    if len(good) != len(names):
        trouble(_cant(index, f"it names a submodule {next(n for n in names if n not in good)!r}"))
    return [os.path.join(w, n) for n in good]


def _index_names(w, g):
    try:
        index = _index(w)
        with open(index, "rb", opener=_no_wait) as fh:
            if not stat.S_ISREG(os.fstat(fh.fileno()).st_mode):
                raise _cant(index, "it is no file")
            text = fh.read()
        if text and not text.startswith(b"DIRC"):
            raise _cant(index, "it is no index of git's")
    except UnicodeDecodeError:
        raise _cant(g, "it is no text") from None
    except OSError as e:
        if e.errno in GONE:
            return g, []
        raise _cant(e.filename or g, e.strerror or e) from None
    if not text:
        return index, []
    from sampo import core
    # the repository can be a job's own, config and all, and this is outside the sandbox: a missing object is never fetched, and no
    # transport is allowed, whatever its config says (the second for a git that doesn't know the first)
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "none",
           "LC_ALL": "C"}
    try:
        with jobgit.aside():  # this is the look itself: _no_pointers and _as_before judged the .git it reads
            r = subprocess.run(["git", *core.HARDEN_GIT, "-C", w, "--git-dir=.git", "ls-files", "-s", "-z"], stdin=subprocess.DEVNULL,
                               capture_output=True, timeout=60, env=env)
    except (OSError, subprocess.SubprocessError) as e:
        raise _cant(index, f"git did not list it: {type(e).__name__}") from None
    said = re.search(rb"(?m)^(?:error|fatal): .*", r.stderr or b"")  # git leaves a folder out whose tree it can't read, and may end with 0
    if r.returncode or said:
        raise _cant(index, f"git can't list it: {(said[0] if said else r.stderr or b'').decode('utf-8', 'replace').strip()[:200]}")
    rows = [(int(row.partition(b" ")[0], 8), os.fsdecode(row.partition(b"\t")[2])) for row in (r.stdout or b"").split(b"\0") if row]
    return index, rows


GIT_MODES = (0o100644, 0o100755, 0o120000, 0o160000, 0o040000)  # git writes no other: a file, a link, a submodule, a sparse folder


def _no_pointers(g):
    """PathRefused for a git dir with a commondir or gitdir: asked before any git runs in it."""
    for p in (os.path.join(g, x) for x in ("commondir", "gitdir")):
        if _which(p) and not (os.path.basename(p) == "commondir" and _is_dot(p)):
            raise PathRefused(f"{p} makes git take another folder's config and programs, and no git puts it there: remove it "
                              "before you run git in this project")


def _entry_walls(writes):
    """EDGES3: a linked worktree's own entry in the shared git folder, when the job may write it (a commit does): GIT_ENTRY in
    it is read-only all the same, and so are the walls of the git dirs its submodules have in it, as (path, kind) (_protected)."""
    out = []
    for w in dict.fromkeys(os.path.realpath(w) for w in writes):
        if os.path.lexists(os.path.join(w, "commondir")) and os.path.lexists(os.path.join(w, "gitdir")):
            out += [(p, "have" if os.path.lexists(p) else "file") for p in (os.path.join(w, x) for x in GIT_ENTRY)]
            out += _no_modules(w) + _git_walls(_modules(w))
    return _no_links(out)


def _modules(g):
    """The git dirs of the submodules in git dir g."""
    return sorted(d for d, _, names in _walk(os.path.join(g, "modules")) if "config" in names and "HEAD" in names)


def _git_walls(dirs):
    out = []
    for g in dirs:
        out.append((g, "pin"))
        out += [(p, "have" if os.path.lexists(p) else "file" if n in PROTECTED_FILES else "dir")
                for n, p in ((n, os.path.join(g, n)) for n in GIT_PROTECTED)]
        out += _no_modules(g)
        if _is_dot(os.path.join(g, "commondir")):
            out.append((os.path.join(g, "commondir"), "have"))
    return out


def _no_modules(g):
    """The wall where a git dir has no submodule yet: one a job made there, git would take for the clone of a submodule."""
    p = os.path.join(g, "modules")
    return [] if os.path.lexists(p) else [(p, "dir")]


DOT = b".\n"


def _is_dot(p):
    """Whether p is the commondir Sampo puts in a git dir for a job (_dot), exactly."""
    try:
        with open(p, "rb", opener=lambda path, flags: _no_wait(path, flags | os.O_NOFOLLOW)) as fh:
            return stat.S_ISREG(os.fstat(fh.fileno()).st_mode) and fh.read(len(DOT) + 1) == DOT
    except OSError:
        return False


def _dot(g, root):
    """EDGES3: a commondir that says `.` in git dir g: git goes on taking g itself, a job has it read-only, and so can't make one
    that names a folder of its own, not even when Sampo is killed. Its path, or None: a checkout whose config sets a worktree is
    left alone, as git doesn't look at that setting beside a commondir (a submodule's names the folder its .git is in, which git
    knows anyway), and where it can't be written what a job leaves is looked at after it. _tidy_empty takes it away again: git run
    inside a submodule's git dir fails beside it."""
    p = os.path.join(g, "commondir")
    if _is_dot(p):
        return p
    try:
        if f"{os.sep}modules{os.sep}" not in g:
            with open(os.path.join(g, "config"), "rb", opener=_no_wait) as fh:
                if re.search(rb"(?im)^\s*(?:\[[^\]\n]*\]\s*)?worktree\b", fh.read()):
                    return None
        folder, name, at = _reach(p, root)
        try:
            new = f"commondir.sampo-{os.urandom(4).hex()}"
            with open(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=folder), "wb") as fh:
                fh.write(DOT)
            try:
                if at == p:
                    os.link(new, name, src_dir_fd=folder, dst_dir_fd=folder)  # whole at once: git fails beside an empty one
            finally:
                os.unlink(new, dir_fd=folder)
        finally:
            os.close(folder)
    except OSError:
        pass
    return p if _is_dot(p) else None


def _no_links(paths):
    for p, _ in paths:
        if os.path.islink(p):
            raise PathRefused(f"{p} is a link (to {os.readlink(p)}), and a job could read what it leads to or put its own in "
                              "its place: make it a plain file or folder")
    return paths


def _protected(w):
    """What in a writable folder runs later outside the job, as (path, kind) in mount order: "pin" a git dir (bound onto
    itself: a mount point can't be renamed away and replaced), "have" one that exists (bound read-only), "dir" or
    "file" one that doesn't (an empty read-only stand-in, so the job can't create it). EDGES3: PathRefused when one is a
    link: a mount on it lands on its target, so the job would read that (~/.ssh, say) and could put its own in the link's place."""
    dirs, files = _git_found(w)
    out = _git_walls(dirs)
    out += [(p, "have" if os.path.lexists(p) else "file" if x in PROTECTED_FILES else "dir")
            for x, p in ((x, os.path.join(w, x)) for x in PROTECTED)]
    return _no_links(out + [(g, "have") for g in files])  # a worktree's or a submodule's pointer to its git dir


def _before(root, writes=(), container=None):
    """EDGES3: what _tidy needs from before a job: "empty", the protected paths that aren't there, where a stand-in's empty mount
    point will be, or that are empty folders, which an overlapping job may have left; "follow", {git path: which file it is, None
    for none} of what git would follow: each git dir and .git file, all that lies in a modules folder (in "holders", the git
    dirs that can have one), and the commondir and gitdir no git dir has; "links", the submodules; "dots", Sampo's commondirs
    (_dot), made here, so before the job's argv is. Written down in Sampo's state while the job runs (_record), as for one that
    is killed (finish_killed). Refused while what an earlier job left and could not be taken away is still there (_tidy)."""
    root = os.path.realpath(root)
    top = _box_top(root) or root
    finish_killed(top)
    _no_container(top)
    settle(root)
    entries = [w for w in dict.fromkeys(os.path.realpath(w) for w in writes) if os.path.lexists(os.path.join(w, "gitdir"))]
    _protected(root)  # refused before anything is made in it
    dots = [p for p in (_dot(g, root) for g in (*_git_found(root)[0], *(g for w in entries for g in _modules(w)))) if p]
    walls = [*_protected(root), *_entry_walls(writes)]
    try:
        empty = [p for p, kind in walls if kind in ("dir", "file") or kind == "have" and os.path.isdir(p) and not os.listdir(p)]
    except OSError as e:
        raise _cant(e.filename, e.strerror or e) from None
    dirs, starts = [p for p, kind in walls if kind == "pin"], _starts(root, [p for p, _ in walls if _under(p, root)])
    links = _gitlinks(root, starts=starts)
    follow = [*dirs, *(p for p, _ in walls if os.path.basename(p) == ".git"), *(os.path.join(link, ".git") for link in links),
              *(os.path.join(g, x) for g in dirs for x in ("commondir", "gitdir"))]
    holders = [*dirs, *entries]
    follow += [p for g in holders for p in _in_modules(g, lambda p: p not in dirs)]
    before = {"root": root, "here": _here(root), "container": container, "empty": empty, "dots": dots, "links": links, "starts": starts, "dirs": dirs, "holders": holders,
              "follow": {p: _which(p) for p in follow}, **_repositories(root, links)}
    return {**before, "record": _record(before)}


def _repositories(root, links):
    """JOBGIT: what git is given from now on, where the job can write. "repos": [work tree, git folder, common folder] of the
    checkout root is or lies in, of its submodules (links) that are set up, and of its linked worktrees; "above": the folders above
    root that have a .git; "walls": the folders in root no job can write.
    An earlier job can have written what lies in root, so a repository counts only by what no job can write: the checkout by its own
    folder (its .git is a mount in every job), a submodule by its git folder in the checkout's own .git/modules (one a job made there
    is taken away after it, and not believed before that), a linked worktree by its entry in the checkout's git folder, when its .git
    names that entry back. Any other one below root is not written down, as a job can write it: one the index names with a .git in its
    place, one in a linked worktree's own entry. The gate starts no git there while the record stands.
    PathRefused for a root whose work tree is another folder."""
    above, up = [], os.path.dirname(root)
    while up != os.path.dirname(up):
        if os.path.lexists(os.path.join(up, ".git")):
            above.append(up)
        up = os.path.dirname(up)
    out, has = {}, os.path.lexists(os.path.join(root, ".git"))
    said = _said_of(root)
    if said is None and has:
        raise _cant(os.path.join(root, ".git"), "git names no repository there")
    if said:
        top, git, common = said
        if top != root if has else top not in above:
            raise _cant(os.path.join(root, ".git"), f"the repository there has another folder, {_shown(top)}, for its work tree")
        out[top] = said
        entries = os.path.join(common, "worktrees")
        for n in sorted(os.listdir(entries)) if os.path.isdir(entries) else ():
            entry = os.path.join(entries, n)
            lane = os.path.dirname(os.path.realpath(os.path.join(entry, _pointer(os.path.join(entry, "gitdir")) or "")))
            back = _pointer(os.path.join(lane, ".git"), "gitdir: ")
            if back and os.path.realpath(os.path.join(lane, back)) == entry:
                out.setdefault(lane, [lane, entry, common])
        beside = [[e.moved(x, where) for x in repo[:2]] for e, where in jobgit.standing(jobgit.entries() or (), jobgit.ups(root))
                  if jobgit.under(root, where) or jobgit.under(where, root) for repo in e.repos]
        others = any(jobgit.under(root, where) or jobgit.under(where, root) for _, where in jobgit.standing(jobgit.entries() or (), jobgit.ups(root)))
        for tree in sorted(links):
            tree = os.path.realpath(tree)
            if not os.path.lexists(os.path.join(tree, ".git")) or not (said := _said_of(tree)) or said[0] != tree or tree in out:
                continue
            own = jobgit.under(said[1], os.path.join(common, "modules"))
            if own and said[1] not in {g for _, g, _ in out.values()} and (not others or said[:2] in beside):  # beside another job, only what its record has as well
                out[tree] = said
    return {"repos": list(out.values()), "above": above, "walls": [os.path.join(root, x) for x in PROTECTED if x not in PROTECTED_FILES]}


def _pointer(path, head=""):
    """The one line of a file of git's that names a folder, after `head`, or None for one of any other form."""
    try:
        with open(path, encoding="utf-8", errors="surrogateescape", opener=_no_wait) as fh:
            text = fh.read(8192)
    except OSError:
        return None
    line, _, rest = text.partition("\n")
    return line[len(head):] if line.startswith(head) and line[len(head):] and not rest else None


def _said_of(tree):
    """[work tree, git folder, common folder] as git finds them from tree, or None when it knows no repository there. rev-parse runs
    no program of a repository's; it is hardened all the same."""
    from sampo import core
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "none"}
    try:
        with jobgit.aside():
            r = subprocess.run(["git", *core.HARDEN_GIT, "-C", tree, "rev-parse", "--path-format=absolute", "--show-toplevel", "--absolute-git-dir", "--git-common-dir"],
                               stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="surrogateescape", timeout=30, env=env)
    except (OSError, subprocess.SubprocessError) as e:
        raise _cant(tree, f"git did not say which repository it is: {type(e).__name__}") from None
    lines = r.stdout.splitlines()
    return [os.path.realpath(x) for x in lines] if not r.returncode and len(lines) == 3 else None


def _in_modules(g, enter):
    """All that lies in the modules folder of git dir g, a submodule's name being any path below it; enter(folder) says whether
    to go into one that is there."""
    todo = [os.path.join(g, "modules")]
    while todo:
        folder = todo.pop()
        try:
            names = os.listdir(folder)
        except OSError as e:
            if e.errno in GONE:
                continue
            raise _cant(folder, e.strerror or e) from None
        for p in (os.path.join(folder, n) for n in names):
            yield p
            if enter(p) and os.path.isdir(p) and not os.path.islink(p):
                todo.append(p)


def _record(before):
    """before in a file of Sampo's state, locked while this process lives: (its descriptor, path), or None where the state is
    mounted read-only (a job inside a job: the one outside has its own). Unavailable where it can't be written for another reason,
    a full disk above all: without its record nothing is tidied after a job whose Sampo is killed, so it doesn't begin."""
    from sampo import core
    fd = None
    try:
        while True:
            at = os.path.join(box_folders()[0], f"{_box_key(_box_top(before['root']) or before['root'])}-{os.getpid()}-{os.urandom(4).hex()}.job")
            fd = os.open(at + ".new", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            fcntl.flock(fd, fcntl.LOCK_EX)
            if os.fstat(fd).st_nlink:
                break
            os.close(fd)  # another command took it for a dead one, before the lock
        with open(fd, "w", encoding="utf-8", closefd=False) as fh:
            json.dump({"repos": [], "above": [], "walls": [], **before, "born": _born(before["root"])}, fh)
            fh.flush()
            os.fsync(fd)  # a power cut leaves the whole record, or none and no job begun
        os.rename(at + ".new", at)
        if (folder := _folder(os.path.dirname(at))) is not None:
            try:
                os.fsync(folder)
            finally:
                os.close(folder)
        return fd, at
    except (OSError, Unavailable) as e:
        if fd is not None:
            os.close(fd)
        if _read_only(core.state_dir()):
            return None
        full = getattr(e, "errno", None) in (errno.ENOSPC, errno.EDQUOT, errno.EFBIG)
        raise Unavailable(f"what is in the project before this job can't be written down in Sampo's state ({getattr(e, 'strerror', None) or e}), and "
                          "without that what it leaves could not be told if it is killed: it was not started. "
                          f"{'Make room there' if full else f'Put that right in {os.path.join(core.state_dir(), BOX)}'}, then run it again") from None


def _born(root):
    return [jobgit.born(root), jobgit.born(os.path.join(root, ".git"))]


def _read_only(path):
    """Whether path, or the first folder above it that is there, is on a read-only mount."""
    while not os.path.lexists(path) and os.path.dirname(path) != path:
        path = os.path.dirname(path)
    try:
        return bool(os.statvfs(path).f_flag & os.ST_RDONLY)
    except OSError:
        return False


def _here(root):
    """Which folder root is, and which its .git: what a record says of the checkout it is of."""
    return [_which(root), _which(os.path.join(root, ".git"))]


def _devices(was, now):
    """{a device number in a record: the one it has now}, or None when root or its .git (_here) is another file than it was: not
    the checkout the record is of. A device number can change when the machine starts again, or in a home two machines share;
    an inode number doesn't, and no job can replace the .git, which is a mount in it. Where there was no .git, one can have come
    since, from the job or the person: root alone decides."""
    if any(a and (not b or a[1] != b[1]) for a, b in zip(was, now)):
        return None
    return {a[0]: b[0] for a, b in zip(was, now) if a}


def _runs_on(name, gone, *files):
    """PathRefused's words for a container of the checkout that is not removed (_box_end's answer): no job begins beside it.
    files: what in Sampo's state says it is there."""
    said = f"the container {name} of an earlier job can't be checked or removed, as docker can't be reached: start docker, or, once you know " \
           f"that it is gone, delete {' and '.join(files)}" if gone is None else f"the container {name} of an earlier job can't be removed: docker rm -f {name}"
    return PathRefused(f"{said}. Until then what it does in this project can't be checked")


def _no_container(top):
    """PathRefused while a container an earlier image job of the checkout left can't be removed: its name is in _Turn's lock file,
    and no Sampo holds that. One that is held is the turn of a job that lives."""
    from sampo import core
    at = os.path.join(core.state_dir(), "devcontainer", _box_key(top) + ".lock")
    if not os.path.lexists(at):
        return
    lock = core.lock_hold(at, blocking=False)
    if lock is None:
        return
    with lock:
        name = lock.read(200)
        if _own_container(top, name):
            if not (gone := _box_end(name)):
                raise _runs_on(name, gone, at)
            lock.seek(0)
            lock.truncate()


def _own_container(top, name):
    return re.fullmatch(rf"sampo-{_box_key(top)}-\d+-[0-9a-f]{{8}}", name)


STUCK_FOR = 300  # seconds a sampo command does not ask docker again about a container that was not removed at the last try


def finish_killed(top=None, limit=None):
    """The clean-up after each job whose Sampo was killed, in whichever checkout: its container removed, then what _tidy does.
    Asked before each job and in front of each sampo command, which it never refuses: what can't be done is said, and the gate
    (jobgit) keeps git from it. top: the checkout a job is about to begin in: PathRefused, once the others are done, for what could
    not be done there, and beside a container that runs on. limit: the seconds a command waits for docker in all; a container it
    was tried for in vain is not asked after again for STUCK_FOR. A record goes only once all is done or noted (settle), or for
    another checkout than is there now, in which nothing is touched. The .git at a checkout's top is never touched."""
    stuck, until = None, None if limit is None else time.monotonic() + limit
    folder = jobgit.folder()
    try:
        names = [n for n in os.listdir(folder) if n.endswith((".job", ".job.new"))]
    except OSError as e:
        if e.errno in GONE:
            return
        if top:
            raise _cant(folder, e.strerror or e) from None
        print(f"sampo: warning: what killed jobs left can't be told: {folder}: {e.strerror or e}", file=sys.stderr)
        return
    for n in names:
        why, ours, root = _finish_one(os.path.join(folder, n), top, until)
        if why and ours:
            stuck = stuck or why
        elif why:
            print(f"sampo: warning: {f'in {_shown(root)}: ' if root else ''}{why}", file=sys.stderr)
    if stuck:
        raise stuck


def _finish_one(at, top, until):
    """finish_killed for the record at `at`: (the refusal for what could not be done or None, whether that is one for the job
    about to begin in top, the killed job's folder)."""
    from sampo import core
    key = os.path.basename(at).partition("-")[0]
    ours = bool(top) and (not re.fullmatch("[0-9a-f]{16}", key) or key == _box_key(top))  # until the record itself says whose it is

    def unread(e):
        return PathRefused(f"{at}, the record of a job that was killed, can't be read ({getattr(e, 'strerror', None) or type(e).__name__}), and that job can have "
                           "left something in the project that git on this machine would run: look for a .git that is not yours, then delete the record"), ours, None
    try:
        fh = open(at, encoding="utf-8", opener=core.lock_opener)
    except FileNotFoundError:
        return None, False, None  # another command was faster
    except OSError as e:
        return unread(e)
    with fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return None, False, None  # its Sampo lives
        except OSError as e:
            return unread(e)
        if not os.fstat(fh.fileno()).st_nlink:
            return None, False, None  # another command was faster
        if at.endswith(".new"):  # killed before its job began
            _drop(at)
            return None, False, None
        try:
            before = json.load(fh)
            name, root, here, follow = before["container"], before["root"], before["here"], before["follow"]
            if not (type(root) is str and type(here) is list and len(here) == 2 and type(follow) is dict and type(name) in (str, type(None))):
                raise ValueError(at)
        except (OSError, ValueError, KeyError, TypeError, RecursionError) as e:
            return unread(e)
        why, runs, tried = None, False, at + ".tried"
        if name:
            asked = os.path.getmtime(tried) if os.path.exists(tried) else 0  # under this record's lock, so nobody removes it
            if until and (until <= time.monotonic() or abs(time.time() - asked) < STUCK_FOR):
                runs = True  # docker is not asked now
            elif not (gone := _box_end(name, until)):
                runs = True
                why = _runs_on(name, gone, at, *(p for p in [os.path.join(os.path.dirname(at), name.split("-")[1] + ".lock")] if os.path.lexists(p)))
            else:
                _drop(tried)
        beside = bool(top and _own_container(top, name or ""))  # a job begins beside no container of its checkout
        entry, waits = jobgit.Entry(at, False), at + ".waits"
        if not os.path.isdir(root):
            if top and entry.place([top]):
                return PathRefused(f"{_shown(top)} was moved: a job was killed when it was {_shown(root)}, and can have left something there that git on this machine "
                                   f"would run: move it back and run sampo status in it, or look for a .git that is not yours and delete {at}"), True, root
            if not why and not os.path.lexists(waits):  # said once: a disk that is not mounted, a checkout moved or removed
                why = f"a job was killed in it, and it is not there now: what the job left is tidied when it is back. If it is gone for good, delete {at}"
                with contextlib.suppress(Unavailable):
                    _note(waits, "\n")
            return why, beside, root
        _drop(waits)
        ours = (_box_top(root) or root) == top
        held = None
        try:
            devices = _devices(here, _here(root)) if entry.place([]) else None  # a freed inode number is given out again: by its birth too
            if devices is None:
                if not runs:
                    print(f"sampo: a job was killed in {_shown(root)}, and that is another checkout now: nothing in it is touched", file=sys.stderr)
                    _drop(at)
                return why, beside, root
            if not runs:
                print(f"sampo: a job in {_shown(root)} was killed: tidying what it left", file=sys.stderr)
            before["follow"] = {p: was and (devices.get(was[0], was[0]), was[1]) for p, was in follow.items()}
            before["skip"] = [os.path.join(root, ".git")]
            if any(a != b for a, b in devices.items()):  # then a third device may have a new number as well
                known = {None, *devices.values()}
                untold = [p for p, was in before["follow"].items() if (was and was[0]) not in known and _which(p) not in (None, was)]
                if untold:
                    print("sampo: warning: device numbers changed since, and these are on one the record can't tell, so they are left as "
                          f"they are: {', '.join(_shown(p) for p in untold)}. Look whether each is yours", file=sys.stderr)
                before["skip"] += untold
            if runs:  # docker can be slow to answer. Once: what comes later can be the person's as well, and git is hardened here meanwhile
                if not os.path.lexists(at + ".aside"):
                    _set_aside(before, root, f". A job's container can run there still: {at}")
                    with contextlib.suppress(Unavailable):
                        _note(at + ".aside", "\n")
                if why and not beside:
                    with contextlib.suppress(Unavailable):
                        _note(tried, "\n")
                return why, beside, root
            held = _folder(_box_top(root) or root)
            _tidy(before, root, held)
        except Unavailable as e:
            if not runs and before.get("noted"):
                _drop(at)  # the note says it from now on
            return e, ours, root
        except OSError as e:
            return _cant(e.filename or root, e.strerror or e), ours, root
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            return unread(e)
        finally:
            if held is not None:
                os.close(held)
        for x in (at, at + ".aside"):
            _drop(x)
        return None, False, root


def _drop(at):
    with contextlib.suppress(OSError):  # it is met again by the next
        os.unlink(at)


@contextlib.contextmanager
def _held():
    """SIGTERM, SIGHUP and SIGINT wait while a job is tidied after: the clean-up ends whole, then the signal is raised again."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    came, had = [], {}
    try:
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            if signal.getsignal(sig) not in (signal.SIG_IGN, None):
                had[sig] = signal.signal(sig, lambda s, _frame: came.append(s))
        yield
    finally:
        for sig, old in had.items():
            signal.signal(sig, old)
        for sig in dict.fromkeys(came):
            signal.raise_signal(sig)


@contextlib.contextmanager
def stoppable():
    """EDGES3: SIGTERM and SIGHUP end this process as an exception while a job runs, as smith.cmd_code has it, so its container is
    removed and it is tidied after. A handler of the caller's own, and an ignored signal, stay as they are."""
    from sampo import core  # here, not in the handler: an import there would be one more compile to wait for
    had = {}

    def stop(sig, frame):
        if not core.after_compile(sig, frame):
            raise SystemExit(128 + sig)
    try:
        if threading.current_thread() is threading.main_thread():
            for sig in (signal.SIGTERM, signal.SIGHUP):
                if signal.getsignal(sig) == signal.SIG_DFL:
                    had[sig] = signal.signal(sig, stop)
        yield
    finally:
        for sig, old in had.items():
            signal.signal(sig, old)


@contextlib.contextmanager
def then(clean):
    """clean() after the block. When the block ends in an exception, a stop above all, that one goes on, and what clean refuses is
    said instead of raised."""
    try:
        yield
    except BaseException:
        try:
            clean()
        except PathRefused as e:
            print(f"sampo: warning: {e}", file=sys.stderr)
        raise
    clean()


def settle(root=None):
    """Each note of a plant that could not be taken away, gone through again: what is gone, as it was before, or the person's own
    now is struck off, and a note with nothing left goes. root: a job is about to begin there: PathRefused for a plant that is in
    it, around it or in a git folder it shares."""
    from sampo import core
    known = jobgit.entries()
    if known is None:
        if root:
            raise _cant(jobgit.folder(), "it can't be listed")
        return
    up = jobgit.ups(root) if root else []
    places_of = [(e, e.place(up)) for e in known]
    there = [(e, where) for e, where in places_of if where]
    for e, where in places_of:
        if not e.note:
            continue
        if not where:
            if not e.broken and os.path.isdir(e.root):
                print(f"sampo: what an earlier job left in {_shown(e.root)} is forgotten: that is another checkout now", file=sys.stderr)
                _drop(e.at)
            continue  # one that is not there is known again by its birth when it comes back, moved or not
        left = jobgit.left_of(e, where, there)
        if not e.broken:
            index_of = []
            for x in e.index_of:  # right again when it can be gone through
                try:
                    _gitlinks(x)
                except PathRefused:
                    index_of.append(x)
            if index_of != e.index_of:
                left = [x for x in left if not isinstance(x, jobgit.Index)] + [jobgit.Index(os.path.join(x, ".git", "index")) for x in index_of]
            if not left:
                try:
                    os.unlink(e.at)
                except OSError as why:
                    if root and why.errno not in GONE and not _read_only(e.at):  # inside a job it can't go, and all it told of is right again
                        raise _cant(e.at, why.strerror or why) from None
                continue
            if index_of != e.index_of:
                with core.lock_hold(e.at + "-lock") or contextlib.nullcontext(), contextlib.suppress(Unavailable, KeyError, TypeError):
                    _note_left(e.at, {**_left_note(e.at), "index_of": index_of})
        # a job writes in the whole of its folder, so a plant in it counts, and one around it, but for a worktree of its own there
        mine = jobgit.repo_of(e, where, up[0]) if up and jobgit.under(up[0], where) else None
        lane = mine and os.path.dirname(mine[1]) == os.path.join(mine[2], "worktrees")
        if up and left and (hit := next((p for p in left if jobgit.under(p, up[0]) or jobgit.under(up[0], where) and not lane), None) or jobgit.met(e, left, up[0], mine)):
            raise PathRefused(e.refusal(hit))
    if root and (why := jobgit.judge(root)[1]):
        raise PathRefused(why)


def _note_left(at, note):
    """A note of plants, whole at once: the gate reads it again when its folder changes, which a write in place does not do."""
    new = f"{at}.{os.getpid()}-{os.urandom(4).hex()}.new"
    try:
        _note(new, json.dumps(note))
        os.rename(new, at)
    except OSError as e:
        raise Unavailable(f"devcontainer: {at} can't be written: {e.strerror or e}") from None
    finally:
        _drop(new)


def _left_note(at):
    """The note of what earlier jobs left ({"here": the checkout's _here, "paths": {path: its device and inode, or None},
    "index_of": [checkout]}), or None with none there. PathRefused for one of any other form: what it says can't be told, so it
    is not taken for nothing."""
    from sampo import core
    try:
        with open(at, encoding="utf-8", opener=core.lock_opener) as fh:
            note = json.load(fh)
        here, paths, checkouts = note["here"], note["paths"], note["index_of"]
        note["repos"], note["above"], note["walls"]
        if type(note["root"]) is str and type(note["born"]) is list and type(note["is"]) is dict and type(here) is list and len(here) == 2 and type(paths) is dict and type(checkouts) is list \
                and all(type(p) is str and os.path.isabs(p) for p in (*paths, *checkouts)) \
                and all(was is None or type(was) is list and [type(x) for x in was] == [int, int] for was in (*here, *paths.values())):
            return note
        why = "it does not say which paths"
    except FileNotFoundError:
        return None
    except (OSError, ValueError, TypeError, KeyError) as e:
        why = getattr(e, "strerror", None) or type(e).__name__
    raise _cant(at, why)


def _reach(p, root, repair=False):
    """(the folder p is in, open; its name in it; p), each folder below root opened in the one above it through no link, so what
    is done with them is done there even while another job renames things. Where a link stands above p, that link instead.
    repair: a folder a job closed to its own user (chmod 000) is opened again on the way."""
    at = root if _under(p, root) else p.partition(f"{os.sep}.git{os.sep}")[0]  # a lane's submodules are in the shared git folder
    flags = getattr(os, "O_PATH", os.O_RDONLY) | os.O_DIRECTORY | os.O_NOFOLLOW  # O_PATH: a folder opens whatever its own mode
    folder, (*above, name) = os.open(at, flags), os.path.relpath(p, at).split(os.sep)
    try:
        for part in above:
            if repair:
                _open_up(folder, at)
            at = os.path.join(at, part)
            try:
                below = os.open(part, flags, dir_fd=folder)
            except OSError:
                if stat.S_ISLNK(os.stat(part, dir_fd=folder, follow_symlinks=False).st_mode):
                    return folder, part, at
                raise
            os.close(folder)
            folder = below
        if repair:
            _open_up(folder, at)
        return folder, name, p
    except BaseException:
        os.close(folder)
        raise


def _open_up(folder, path, bits=0o100):
    """The user's own folder, open as `folder`, made theirs to enter again (bits: or to write in), by its descriptor."""
    st = os.fstat(folder)
    if st.st_mode & bits != bits and st.st_uid == os.getuid():
        os.chmod(f"/proc/self/fd/{folder}", stat.S_IMODE(st.st_mode) | 0o700)
        print(f"sampo: warning: {_shown(path)} was closed after the job (mode {stat.S_IMODE(st.st_mode):04o}): opened again",
              file=sys.stderr)


def _as_before(p, was, root, more=""):
    """EDGES3: whether p, a path in root git would follow, is there and is the file it was before the job. Another one is taken
    out of git's way: a link removed (one the job put above p inside a git folder too), a folder renamed beside it. One above p
    elsewhere is left: git does not look behind it. PathRefused when it can't be told, or can't be done."""
    try:
        folder, name, at = _reach(p, root, repair=True)
    except OSError as e:
        if e.errno in GONE:
            return False
        raise _cant(p, e.strerror or e) from None
    try:
        is_now = _which(name, folder)
        if at == p and is_now in (None, was):
            return is_now is not None
        if at != p and f"{os.sep}.git{os.sep}" not in at:
            return False
        _open_up(folder, os.path.dirname(at), 0o300)
        if stat.S_ISDIR(os.stat(name, dir_fd=folder, follow_symlinks=False).st_mode):
            aside = f"{name[:200]}-left-by-a-job-{os.urandom(4).hex()}"
            os.rename(name, aside, src_dir_fd=folder, dst_dir_fd=folder)
            did = f"it is {aside} there now"
        else:
            os.unlink(name, dir_fd=folder)
            did = "it is removed"
        print(f"sampo: warning: the job left {_shown(at)}, from which git would take its config and programs: {did}{more}", file=sys.stderr)
        return False
    except OSError as e:
        raise _cant(at, f"the job left it, and it can't be taken away: {e.strerror or e}") from None
    finally:
        os.close(folder)


def _tidy(before, root, folder=None):
    """What a run left in root, by what was there before it (_before): what git would follow is set aside, and the stand-ins'
    mount points (bwrap and docker create them in the project) go, if still empty and no other job of the checkout runs:
    removing one takes the wall down in every job that has it. folder: the checkout's folder (_folder), locked or not.
    PathRefused, once all else is done, for what it could not check or take away: the job is not believed, and each later one of
    the checkout is refused until that path is gone, as it was, or the person's own (settle). Where the note of that can't be written, or
    this ends in any other error, the record stays, and the next one begins with it again (finish_killed)."""
    done = False
    with _held():
        try:
            _tidy_all(before, os.path.realpath(root), folder)
            done = True
        finally:
            if before.get("record"):
                fd, at = before["record"]
                if done or before.get("noted"):
                    _drop(at)
                os.close(fd)


def _set_aside(before, root, more=""):
    """What a job left that git would follow, taken out of its way while the job's container runs on or could. The walls it has
    stay up (their mount points and Sampo's commondirs), and so does its record: all of it is done again once it is gone. more:
    said after each path."""
    _tidy_all({**before, "empty": [], "dots": [], "more": more}, os.path.realpath(root), None)


def _tidy_all(before, root, folder):
    follow, links, dirs = before["follow"], set(before["links"]), set(before["dirs"])
    from sampo import core
    bad, troubles, now, skip = {}, [], links, set(before.get("skip", ()))

    def as_before(p):
        try:
            if p in skip:  # after a killed job: the checkout's own .git, or on a device the record can't tell any more
                return False
            return _as_before(p, follow.get(p), root, before.get("more", ""))
        except PathRefused as e:
            bad[p] = follow.get(p)
            troubles.append(e)
            return False

    def in_modules():
        """A git dir a job made for a submodule not set up: `git submodule update` would take it for its clone. What kept it from
        the end, or None."""
        try:
            for g in before["holders"]:
                for _ in _in_modules(g, lambda p: as_before(p) and p not in dirs):
                    pass
        except PathRefused as e:
            return e
    walk = in_modules()
    for p in follow:
        as_before(p)
    if walk:  # a folder the job had closed can have been opened again on the way
        walk = in_modules()
    if walk:
        troubles.append(walk)
    # the submodules the index names now: the job can have added one, with a .git of its own there
    lost = []

    def start(at):
        """Whether git may be run in `at` after the job: outside root always; root, when it had a .git and that is the one there; a
        repository below it, when its .git is as before and no link leads to it."""
        if at != root:
            return not _under(at, root) or as_before(os.path.join(at, ".git"))
        had, has = before["here"][1], _which(os.path.join(root, ".git"))
        return bool(had and has and had[1] == has[1])
    try:
        starts = [at for at in before["starts"] if start(at)]
        now = set(_gitlinks(root, as_before, lost.append, starts))
    except (PathRefused, OSError, UnicodeDecodeError) as e:
        lost.append(_as_refused(e, root))
    if lost:  # an index that hides some: every .git below root that wasn't known before the job is taken for one of its
        troubles += lost
        try:
            for p in _every_git(root, bad, troubles):
                as_before(p)
        except (PathRefused, OSError, UnicodeDecodeError) as e:
            troubles.append(_as_refused(e, root))
    elif now != links:
        said = [f"{sign}{os.path.relpath(p, root)}" for sign, some in (("+", now - links), ("-", links - now)) for p in sorted(some)]
        print(f"sampo: warning: the job changed which submodules git knows here: {_shown(' '.join(said))}", file=sys.stderr)
    if bad or lost:
        try:
            top = _box_top(root) or root
            notes = _box_notes(top)
            with core.lock_hold(notes + ".left-lock") or contextlib.nullcontext():  # beside what another job of the checkout left
                note = _left_note(notes + ".left") or {"paths": {}, "is": {}, "index_of": []}  # one that can't be told stays, and refuses
                _note_left(notes + ".left", {"root": top, "born": _born(top), **{k: before.get(k) or note.get(k) or [] for k in ("repos", "above", "walls")}, "here": _here(top), "paths": {**note["paths"], **bad},
                                             "is": {**note["is"], **{p: jobgit.born(p) for p in bad}},
                                             "index_of": sorted({*note["index_of"], *([root] if lost else [])})})
        except Unavailable as e:
            troubles.append(e)
        else:
            before["noted"] = not walk  # that trouble is in no note: then the record stays as well
    _tidy_empty(before["empty"], before["dots"], root, folder)
    if troubles:
        said = list(dict.fromkeys(str(e) for e in troubles))
        raise PathRefused("; ".join(said[:10]) + (f"; and {len(said) - 10} more" if len(said) > 10 else ""))


def _as_refused(e, root):
    return e if isinstance(e, PathRefused) else _cant(getattr(e, "filename", None) or os.path.join(root, ".git"), e)


def _every_git(root, bad, troubles):
    """Each .git below root, however deep. A folder a job closed is opened again; one that can't be is a trouble, and noted by
    the .git it can hide."""
    todo, tried = [root], set()
    while todo:
        closed = []
        for d, subs, names in os.walk(todo.pop(), onerror=closed.append):
            if ".git" in subs or ".git" in names:
                yield os.path.join(d, ".git")
            subs[:] = [s for s in subs if s != ".git"]
        for e in closed:
            hidden = os.path.join(e.filename, ".git")
            try:
                if e.errno in GONE or os.lstat(e.filename).st_uid != os.getuid():
                    continue  # another user's: no job made it
                if e.filename in tried:
                    raise e
                tried.add(e.filename)
                folder, _, at = _reach(hidden, root, repair=True)
                try:
                    if at == hidden:
                        _open_up(folder, e.filename, 0o500)
                        todo.append(e.filename)
                finally:
                    os.close(folder)
            except OSError as why:
                bad[hidden] = None
                troubles.append(_cant(e.filename, why.strerror or why))


def _tidy_empty(empty, dots, root, folder):
    """One that can't be removed is an empty file or folder, which nothing is read from, or a commondir that says `.` (_dot); the
    next job finds it (_before)."""
    if folder is not None:
        try:
            fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return  # the last one does it: it finds them as empty folders
    for p in (*empty, *dots):
        with contextlib.suppress(OSError):
            inside, name, at = _reach(p, root)
            try:
                st = os.stat(name, dir_fd=inside, follow_symlinks=False)
                if at != p:
                    continue  # the job put a link above it, so what is there is not the run's
                if stat.S_ISDIR(st.st_mode):
                    os.rmdir(name, dir_fd=inside)
                elif stat.S_ISREG(st.st_mode) and (not st.st_size or p in dots and _is_dot(p)):
                    os.unlink(name, dir_fd=inside)
            finally:
                os.close(inside)


# What a job sees of the git folder its worktree shares with the main checkout: an allow-list, so hooks, logs, other
# worktrees' folders, submodules, the main checkout's index and any file a tool keeps there are not in the job at all.
GIT_SHOWN = ("HEAD", "packed-refs", "refs", "reftable", "shallow", "objects", "info/exclude", "info/attributes",
             "info/grafts")
_CORE_SHOWN = {"repositoryformatversion", "filemode", "bare", "logallrefupdates", "ignorecase", "precomposeunicode",
               "symlinks", "autocrlf", "eol", "safecrlf", "sparsecheckout", "sparsecheckoutcone", "checkstat", "trustctime",
               "abbrev"}
# git misreads a repository whose format it is not told; worktreeConfig is left out: it would bring config.worktree in uncleaned
_EXTENSIONS_SHOWN = {"objectformat", "compatobjectformat", "refstorage", "noop", "preciousobjects", "relativeworktrees"}
_CLEANED = {}  # the cleaned text of a config file, by its path and stat: one git process a run, not one a command


def _plain_url(url):
    """A remote's url without its user, password, query and fragment; '' for one that names a program (ext::) or is odd.
    The path is shown as it is: a secret in it can't be told from a folder name."""
    if "::" in url or not url.isprintable():
        return ""
    m = re.fullmatch(r"([A-Za-z][A-Za-z0-9+.-]*://)([^/?#]*)([^?#]*).*", url)
    if m:
        return m.group(1) + m.group(2).rsplit("@", 1)[-1] + m.group(3)
    return url if url.startswith(("/", ".", "~")) else url.rsplit("@", 1)[-1]


def _config_shown(key, value):
    """The value of one config key as a job may read it, or None for a key it does not see. An allow-list: credential.*,
    include.*, url.*, http.*, core.hooksPath, core.fsmonitor, filters, drivers and every key not named here are left out.
    So git in a job can differ from git outside it where the repository's own config sets filter.*, core.excludesFile or
    core.attributesFile: a status lists what only that exclude file ignores, and an add stores the raw file, not LFS's pointer."""
    section, _, rest = key.partition(".")
    sub, _, var = rest.rpartition(".")
    if section == "core" and not sub:
        return value if var in _CORE_SHOWN else None
    if section == "extensions" and not sub:
        return value if var in _EXTENSIONS_SHOWN else _plain_url(value) or None if var == "partialclone" else None
    if section == "user" and not sub:
        return value if var in ("name", "email") else None
    if section == "remote" and sub and "@" not in sub and ":" not in sub:
        return _plain_url(value) or None if var in ("url", "pushurl") else value if var == "fetch" else None
    if section == "branch" and sub and ":" not in sub:  # its remote may be a url too; no branch has a colon in its name
        return value if var == "merge" else _plain_url(value) or None if var == "remote" else None
    return None


def clean_config(path):
    """The text of the git config file at path with only what _config_shown lets through; None when git can't read it."""
    try:
        st = os.lstat(path)
        if not stat.S_ISREG(st.st_mode):
            return None
        key = (path, st.st_dev, st.st_ino, st.st_mtime_ns, st.st_ctime_ns, st.st_size)
        if key not in _CLEANED:
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            r = subprocess.run(["git", "config", "--file", path, "--no-includes", "-z", "--list"], cwd="/", env=env,
                               stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
            if r.returncode:
                return None
            out = []
            for row in r.stdout.decode("utf-8", "surrogateescape").split("\0")[:-1]:
                name, eq, value = row.partition("\n")
                value = _config_shown(name, value if eq else "true")
                if value is None:
                    continue
                section, _, rest = name.partition(".")
                sub, _, var = rest.rpartition(".")
                quoted = [x.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") for x in (sub, value)]
                out.append(f'[{section}{f" {chr(34)}{quoted[0]}{chr(34)}" if sub else ""}]\n\t{var} = "{quoted[1]}"\n')
            _CLEANED[key] = "".join(out)
        return _CLEANED[key]
    except (OSError, subprocess.SubprocessError):
        return None


@contextlib.contextmanager
def git_view(common):
    """What a job in a linked worktree may read of the shared git folder `common`, as argv's and shell_job's git: (common,
    [(what is bound, where)]), all of it read-only: the entries of GIT_SHOWN that are plain files or folders and a cleaned
    copy of config (_config_shown says what of it). That copy is in memory, handed to bwrap as a file descriptor open for one
    job inside the with block (Job.fds): no other job can reach it and nothing is left behind, however the job ends. None
    with no common, or with a config that can't be cleaned: the job then sees nothing of that folder, and git fails in it."""
    text = clean_config(os.path.join(common, "config")) if common else None
    if text is None:
        yield None
        return
    shown = []
    for x in GIT_SHOWN:
        p = os.path.join(common, x)
        try:
            mode = os.lstat(p).st_mode
        except OSError:
            continue
        if (stat.S_ISREG(mode) or stat.S_ISDIR(mode)) and os.path.realpath(p) == p:  # never through a link
            shown.append((p, p))
    with os.fdopen(os.memfd_create("sampo-git-config"), "wb") as f:
        # no upkeep of the shared folder from a job: a commit starts it, and the objects are writable
        f.write((text + "[gc]\n\tauto = 0\n[maintenance]\n\tauto = false\n").encode("utf-8", "surrogateescape"))
        f.flush()
        f.seek(0)
        yield common, [*shown, (f.fileno(), os.path.join(common, "config"))]


def _hidden(hide, empty, rw, homes, git):
    """The real files behind hide (nothing mounts on a link). ValueError when one is no file, a credential, a PROTECTED name of
    a writable folder or in a git folder, or when empty is not an empty file outside what the job writes."""
    if hide and not (empty and os.path.isfile(empty) and not os.path.islink(empty) and not os.path.getsize(empty)
                     and not any(_under(os.path.realpath(empty), w) for w in rw)):
        raise ValueError("hide needs an empty file that the job can't write")
    kept = [os.path.realpath(os.path.join(h, x)) for h in homes for x in CREDENTIALS]
    kept += [q for w in rw for x in PROTECTED for q in (os.path.join(w, x), os.path.realpath(os.path.join(w, x)))]
    kept += [os.path.realpath(x) for x in (_box_base(), *(git[:1] if git else ()))]  # the image homes are masked in argv too
    out = []
    for p in hide:
        named, real = os.path.abspath(p), os.path.realpath(p)
        if not os.path.isfile(real) or any(_under(q, k) for q in (named, real) for k in kept) \
                or any(x.lower() == ".git" for q in (named, real) for x in q.split(os.sep)):
            raise ValueError(f"{p} can't be hidden: it is no file, or a credential, project settings or in a git folder")
        out.append(real)
    return list(dict.fromkeys(out))


def root_record_fd():
    """T-14631: a fresh memfd holding the host's record of the system folders root owns (fence.py's _root_data), or None when
    there is none. Inside a user namespace the owner of / /home /run /run/user reads as nobody, so a job's safe_root refuses
    every folder under them: the write fence mounts this record for its own jobs, checked on the host, and so does a job
    sandbox that is given it (argv's record). The caller passes the fd to bwrap and closes its own copy after the spawn. Fresh
    each time: bwrap reads the descriptor from its offset, so a shared one is empty after its first reader. No plugin/fence (an
    incomplete install or a copy) gives None too: the job's safe_root then refuses the system folders, which fails closed."""
    from sampo import fence
    try:
        data = fence.helper()._root_data()
    except ImportError:  # T-14631: nothing vouches for the folders here; run.py's job sees no record, not a crash
        return None
    if not data or not hasattr(os, "memfd_create"):  # some portable builds of Python have none: no record, as without a fence
        return None
    fd = os.memfd_create("sampo-root-owners")
    try:
        if os.write(fd, data) != len(data):
            raise OSError("short write of the root record")
        os.lseek(fd, 0, os.SEEK_SET)
    except BaseException:
        os.close(fd)
        raise
    return fd


def argv(cmd, root, writes=(), net="off", home=None, cwd=None, net_dir=None, nest=False, reads=(), git=None, hide=(), empty=None,
         record=None):
    """bwrap's argv for cmd: root and each existing folder in writes writable, everything else read-only, credentials
    masked (a credential folder that holds a writable one is masked first, then the writable one bound back over it),
    PROTECTED read-only in root. net allow: no network but the proxy's socket folder (net_dir), bound at NET_DIR.
    nest: the job may make namespaces of its own (run.py --sandbox: tests that run bwrap); else --disable-userns.
    git (git_view): that git folder is replaced by an empty read-only one holding only what the view names, and the
    folders in writes that lie inside it. hide: files that exist and that the job reads as empty: empty, a file run() makes
    where the job can't write, is mounted on each. ValueError for one that is masked or read-only for another reason: that
    mount would come after, and undo it. record: the descriptor of the host's root-owner record, bound read-only for
    ideas.safe_root in the job (T-14631; only run.py --sandbox gives one); None binds nothing."""
    if net not in NETS:
        raise ValueError(f"net is one of {', '.join(NETS)}, not {net!r}")
    homes = _homes(home)
    root = os.path.realpath(root)
    rw = _writable(root, writes, homes)
    hidden = _hidden(hide, empty, rw, homes, git)
    a = [shutil.which("bwrap") or "bwrap", "--unshare-user", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
         "--unshare-cgroup-try", *([] if nest else ["--disable-userns"]), "--die-with-parent", "--new-session",
         "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--tmpfs", "/run",
         "--perms", "0700", "--dir", f"/run/user/{os.getuid()}"]  # XDG_RUNTIME_DIR: there, empty, private
    if record is not None:  # T-14631: the host's root record (root_record_fd), read-only where the write fence reads it
        from sampo import fence
        a += ["--ro-bind-data", str(record), fence.helper()._ROOT_FILE]
    if net != "on":
        a.append("--unshare-net")
    if net == "allow":
        a += ["--bind", net_dir, NET_DIR]
    # under a fresh tmpfs, back and read-only: a home there, what the job reads (T-3246: sampo ship's scratch tree is
    # under /tmp) and its working folder
    named = {os.path.realpath(x) for x in reads if x}
    asked = [os.path.realpath(w) for w in writes]  # a folder the caller names writable stays writable
    late = []  # T-12934 review (edge): a state folder the job reads, inside the project root, is bound back read-only
    for r in dict.fromkeys(os.path.realpath(x) for x in [*homes, *reads, cwd or root] if x):
        if not os.path.isdir(r):
            continue
        if r in named and _under(r, root) and not any(_under(r, w) for w in asked):
            late.append(r)
        elif any(_under(r, t) for t in ("/tmp", "/run")) and not any(_under(r, w) for w in rw):
            a += ["--ro-bind", r, r]
    creds = [p for p in dict.fromkeys(os.path.realpath(os.path.join(h, x)) for h in homes for x in CREDENTIALS)
             if os.path.exists(p)]  # a link to nothing has nothing to read (and nothing to mount over: nested runs)

    def mask(p):
        return ["--tmpfs", p] if os.path.isdir(p) else ["--ro-bind", "/dev/null", p]

    def wall(p, kind):
        return {"pin": ["--bind", p, p], "have": ["--ro-bind", os.path.realpath(p), p],
                "file": ["--ro-bind", "/dev/null", p], "dir": ["--tmpfs", p, "--remount-ro", p]}[kind]
    holding = [p for p in creds if any(_under(w, p) for w in rw)]
    for p in holding:
        a += mask(p)
    shared, shown = git or (None, [])
    inner = [w for w in rw[1:] if shared and w != shared and _under(w, shared)]
    for w in rw:
        if w not in inner:
            a += ["--bind", w, w]
    for r in late:  # after the writable binds: read-only again, whichever folder holds it
        a += ["--ro-bind", r, r]
    for p, kind in _protected(root):
        # Missing top-level settings need a read-only, empty mount that contributes no Git entry.
        # A device file makes git add -A fail. Leave actual files and Git metadata as they are.
        if kind == "file" and os.path.dirname(p) == root:
            kind = "dir"
        a += wall(p, kind)
    homes_of_images = _box_base()  # EDGES3: another checkout's image runs with what lies there
    if any(_under(homes_of_images, w) for w in rw):
        with contextlib.suppress(OSError):  # made first: the job could make it otherwise
            os.makedirs(homes_of_images, mode=0o700, exist_ok=True)
        a += ["--tmpfs", os.path.realpath(homes_of_images)]
    if shared:  # after every bind that could hold it (~/.cache is writable: a repository may lie in there)
        a += ["--tmpfs", shared]
        for src, dst in shown:
            a += ["--perms", "0444", "--ro-bind-data", str(src), dst] if isinstance(src, int) else ["--ro-bind", src, dst]
        for w in inner:
            a += ["--bind", w, w]
        a += ["--remount-ro", shared]  # the empty folder itself: nothing new is made beside what is shown, no lock file
    for p, kind in _entry_walls(rw[1:]):
        a += wall(p, kind)
    for p in creds:  # after the binds, so one inside a writable folder is masked all the same
        if p not in holding:
            a += mask(p)
    for p in hidden:  # not mask(): no job can open its /dev/null, and a program may stop on that
        a += ["--ro-bind", empty, p]
    return a + ["--chdir", os.path.realpath(cwd or root), "--", *cmd]


def _for_docker(path):
    """EDGES3: a path as docker is given it, or PathRefused: a folder a job named `x,type=bind,source=/,destination=/b` would
    mount this machine's / into the next one."""
    from sampo import devcontainer
    if devcontainer.MISREAD.search(path):
        raise PathRefused(f"{path!r} has a comma, a colon, a double quote or a control character in its name, which docker would "
                          "read as an option of the mount: rename or remove it")
    return path


def _mount(dst, src=None, ro=False):
    """docker's words for one mount: src at dst, or with no src an empty folder of the container's own. Every one is made here."""
    if src is not None:
        return ["-v", f"{_for_docker(src)}:{_for_docker(dst)}" + (":ro" if ro else "")]
    out = io.StringIO()
    csv.writer(out, lineterminator="").writerow(["type=tmpfs", f"destination={_for_docker(dst)}"])
    return ["--mount", out.getvalue()]


def docker_argv(cmd, root, image, net="off", writes=(), cwd=None, home=None, env=None, mounts=()):
    """docker's argv for cmd in image: no capabilities, no new privileges, a read-only root filesystem with a fresh
    /tmp, this account's uid, only root and writes mounted (at their own paths, PROTECTED read-only), no network unless
    net is on (no allow mode: the proxy is the job tier's). env (a dict) and mounts ("src:dst" strings, T-10595's
    devcontainer plan) add to that, never replace it. A path docker would misread is refused (_for_docker)."""
    if net not in ("off", "on"):
        raise ValueError("an image job's network is off or on")
    from sampo import devcontainer
    if not devcontainer.IMAGE.fullmatch(image):  # docker reads a word that starts with - as an option of its own
        raise ValueError(f"{image!r} is not a plain image reference")
    rw = _writable(root, writes, _homes(home))
    a = ["docker", "run", "--rm", "--read-only", "--tmpfs", "/tmp", "--cap-drop", "ALL", "--security-opt",
         "no-new-privileges", "--pids-limit", "1024", "--user", f"{os.getuid()}:{os.getgid()}",
         "--network", "none" if net == "off" else "bridge"]
    for w in rw:
        a += _mount(w, w)
    prot = _protected(rw[0])
    for m in mounts:  # T-10595: before the protected mounts, and never at one: a later -v would replace its read-only mount
        src, _, dst = m.partition(":")
        ro = dst.endswith(":ro")
        if ro:
            dst = dst[:-3]
        dst = re.sub("^//+", "/", os.path.normpath(dst))  # EDGES3: as docker reads it: /repo/./.claude is /repo/.claude
        if any(dst == p or dst.startswith(p.rstrip(os.sep) + os.sep) for p, _ in prot):
            raise PathRefused(f"a mount at a protected path is refused: {dst}")
        real = os.path.realpath(src)
        if not _under(real, rw[0]):  # EDGES3: judged here each time: the repository's own code ran since the plan was read
            raise PathRefused(f"a mount outside the project is refused: {src} leads to {real}")
        if any(real == p or real.startswith(p.rstrip(os.sep) + os.sep) for p, _ in prot):
            raise PathRefused(f"a mount of a protected path is refused: {src}")  # S-04: an alias of .git/hooks runs on the host
        a += _mount(dst, real, ro)
        for p, kind in prot:  # S-04: a source that holds protected paths is an alias of them: each stays read-only in place
            if p.startswith(real.rstrip(os.sep) + os.sep):
                at = dst.rstrip("/") + p[len(real.rstrip(os.sep)):]
                a += _mount(at) if kind == "dir" else _mount(at, "/dev/null" if kind == "file" else p, ro=True)
    for p, kind in [*prot, *_entry_walls(writes)]:  # a missing folder: a tmpfs, so what the job writes there never reaches here
        a += _mount(p) if kind == "dir" else _mount(p, "/dev/null" if kind == "file" else p, ro=kind != "pin")
    for k, v in sorted((env or {}).items()):  # T-10595: a devcontainer's containerEnv, added to the job's own
        a += ["-e", f"{k}={v}"]
    return a + ["-w", _for_docker(os.path.realpath(cwd or rw[0])), image, *cmd]


def _devcontainer(root):
    """T-10595: the env and mounts a project's .devcontainer/devcontainer.json adds to an image job ({} with no such file).
    A file the plan refuses makes the job unavailable: it never runs without the container the project asked for."""
    from sampo import devcontainer
    try:
        d = devcontainer.plan(root)
    except devcontainer.DevcontainerError as e:
        raise Unavailable(f"devcontainer: {e}") from None
    if d and d["post_create"]:
        print("sampo: note: devcontainer.json's postCreateCommand is not run for --image NAME; --image devcontainer runs it",
              file=sys.stderr)
    return {} if d is None else {"env": d["env"], "mounts": d["mounts"]}


BOX = "devcontainer"  # sandbox run --image devcontainer: the project's own image, prepared by its postCreateCommand
BOX_LIMIT = 1800  # seconds a postCreateCommand may take, and a job with no timeout of its own waits for its turn
BOX_GOING = 60  # seconds a container whose removal has begun gets to be gone


def _box_main(root):
    """The main checkout of the checkout at root (itself, or a linked worktree's), or None when root is no checkout's top."""
    git = os.path.join(root, ".git")
    if os.path.isdir(git):
        return os.path.realpath(root)
    try:
        with open(git, encoding="utf-8") as fh:
            named = fh.read().partition("gitdir:")[2].strip()
    except (OSError, UnicodeDecodeError):
        return None
    main, sep, _ = os.path.realpath(os.path.join(root, named)).rpartition(os.sep + ".git" + os.sep + "worktrees" + os.sep)
    return main if sep else None


def _box_top(path):
    """The top of the checkout that holds path (a submodule's is its superproject's), or None outside one."""
    path = os.path.realpath(path)
    while not _box_main(path):
        up = os.path.dirname(path)
        if up == path:
            return None
        path = up
    return path


def _sampos_own(cmd):
    """Whether cmd is Sampo's alone: the program word of every command in it is `sampo` or `fm`, or this installation's own
    file of that name. No image holds Sampo, so such a line runs here. A line that holds both raises: half of it could
    not run in the image, and the other half may not run here."""
    from sampo import core
    text = re.sub(r"\d*[<>]&(?:\d+|-)", " ", cmd.replace("\\\n", " ").replace("\n", " ; "))
    try:
        lex = shlex.shlex(text, posix=True, punctuation_chars=True)
        lex.whitespace_split, lex.commenters = True, ""  # a # is a word: a comment never hides the commands after it
        words = list(lex)
    except ValueError:
        return False  # bash refuses it too, in the image
    runs = [[]]
    for w in words:
        if set(w) <= set("();<>|&") and set(w) & set(";|&()") and w not in ("&>", "&>>", ">|"):
            runs.append([])
        else:
            runs[-1].append(w)
    here = {os.path.join(core.PLUGIN_ROOT, "bin", n) for n in ("sampo", "fm")}

    def program(run):
        """(its program word is Sampo, it is Sampo with nothing before it that changes how it runs)"""
        i = next((i for i, w in enumerate(run) if not re.match(r"\w+=", w)), len(run))
        sampo = i < len(run) and (run[i] in ("sampo", "fm") or os.path.isabs(run[i]) and os.path.normpath(run[i]) in here)
        clean = all(re.match(r"(?:SAMPO|FOREMAN|FM)_\w*=", w) for w in run[:i]) and not any("$(" in w or "`" in w for w in run)
        return sampo, sampo and clean
    found = [program(r) for r in runs if r]
    if not any(sampo for sampo, _ in found):
        return False
    if all(clean for _, clean in found):
        return True
    raise Unavailable("this line holds a Sampo command and something else: Sampo runs on this machine and the rest in the "
                      "project's devcontainer image, so give each a line of its own")


BOX_GONE = ("this project's checks run in its devcontainer image, and .devcontainer/devcontainer.json is gone from its main "
            "checkout")


def box_plan(root, source=None):
    """T-10595: the plan of the devcontainer.json in root's main checkout (source, for a copy), its mounts inside root, or
    None with no such file. Never the lane's own copy: a lane that could name the image its checks run in could name one
    that passes them."""
    from sampo import devcontainer
    main = source or _box_main(root)
    if not main or not os.path.isfile(os.path.join(main, ".devcontainer", "devcontainer.json")):
        return None
    try:
        return devcontainer.plan(root, source=main)
    except devcontainer.DevcontainerError as e:
        raise Unavailable(f"devcontainer: {e}") from None


def _box_on(root):
    """None, or the network ("on", "off") the project's checks run with: only once `sampo sandbox on --checks` set it,
    whether or not its devcontainer.json is still there."""
    from sampo import core
    main = _box_main(root)
    p = core.find_project(main) if main else None
    got = (core.consent_meta(core.read_meta(p)).get("sandbox") or {}) if p else {}
    return ("on" if got.get("checks_net") else "off") if got.get("checks") else None


def _box_base():
    from sampo import core
    return os.path.join(os.path.dirname(core.scratch_default()), "sampo-devcontainer")


def box_folders():
    """EDGES3: (the folder of the notes, the folder of the image homes), made. What lies there decides which container is removed,
    whether postCreateCommand ran and what the next check finds in its HOME, so no job may write either: the notes are in
    Sampo's state (read-only in the job tier), the homes in the cache, masked in it (argv), and both denied to a session."""
    from sampo import core
    out = os.path.join(core.state_dir(), "devcontainer"), _box_base()
    for folder in out:
        _own_folder(folder)
    return out


def _box_key(root):
    return hashlib.sha256(root.encode("utf-8", "surrogateescape")).hexdigest()[:16]


def _box_home(root):
    """The image's HOME for this checkout, outside the repository, kept between runs: what postCreateCommand installs for
    the user stays (_box_notes removes those of checkouts that are gone)."""
    home = os.path.join(box_folders()[1], _box_key(root))
    _own_folder(home)
    return home


def _box_notes(root):
    """The start of the names of this checkout's notes: .root (its path), .made (the image and command its postCreateCommand
    ran for) and .lock (_Turn). The notes and the home of a checkout that is gone are removed, unless its lock is held."""
    from sampo import core
    notes, homes = box_folders()
    for n in os.listdir(notes):
        if n.endswith(".root"):
            try:
                with open(os.path.join(notes, n), encoding="utf-8", opener=core.lock_opener) as fh:
                    named = fh.read()
            except (OSError, UnicodeDecodeError):
                continue
            if not named or os.path.isdir(named):  # empty: another process is writing it now, its job alive
                continue
            if lock := core.lock_hold(os.path.join(notes, n[:-5] + ".lock"), blocking=False):
                with lock:
                    shutil.rmtree(os.path.join(homes, n[:-5]), ignore_errors=True)
                    for ext in (".made", ".lock", *(() if os.path.lexists(os.path.join(notes, n[:-5] + ".left")) else (".root",))):  # a plant is known till it is gone
                        with contextlib.suppress(OSError):
                            os.unlink(os.path.join(notes, n[:-5] + ext))
    at = os.path.join(notes, _box_key(root))
    _note(at + ".root", root)
    return at


def _own_folder(path):
    """EDGES3: make `path`, or take the one that is there only when it is a folder (no link) of this user that nobody else can
    write: what is read and written in it decides what a check runs in and what is removed. Else Unavailable."""
    try:
        os.makedirs(path, mode=0o700, exist_ok=True)
        st = os.lstat(path)
    except OSError as e:
        raise Unavailable(f"devcontainer: {path} can't be used for the image's home: {e.strerror or e}") from None
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o022:
        raise Unavailable(f"devcontainer: {path} is not a folder that is yours alone to write (a link, another owner, or a mode "
                          "that lets others write it): look at it and move it away, then run the check again")


def _note(path, text):
    """EDGES3: write a small note beside the image's home, never through a planted link. Unavailable when it can't be."""
    from sampo import core
    try:
        with open(path, "w", encoding="utf-8", errors="surrogateescape", opener=core.lock_opener) as fh:
            fh.write(text)
    except OSError as e:
        raise Unavailable(f"devcontainer: {path} can't be written: {e.strerror or e}") from None


def _box_argv(cmd, root, plan, home, net, turn, writes=(), cwd=None):
    """docker's argv, turn.name its container. The image must be here already: nothing is downloaded by a check."""
    try:
        return turn.start(lambda: docker_argv(cmd, root, plan["image"], net, (home, *writes), cwd=cwd, env={**plan["env"], "HOME": home},
                                              mounts=plan["mounts"]), root, writes, "--pull", "never")
    except PathRefused:
        raise
    except ValueError as e:
        raise Unavailable(f"devcontainer: {e}") from None


def _folder(top):
    """The folder `top` itself, open, for a lock on it: the turn every kind of job of a checkout can take without a file of its
    own, or None where it can't be opened. A job inside can take it too, and only make an image job wait and be refused."""
    try:
        return os.open(top, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError:
        return None


def _wait(fd, how, until, who):
    """flock fd, saying at once on stderr who() holds it when it isn't free. Busy at `until`."""
    said = False
    while True:
        try:
            return fcntl.flock(fd, how | fcntl.LOCK_NB)
        except BlockingIOError:
            if not said:
                print(f"sampo: waiting: {who()}", file=sys.stderr, flush=True)
                said = True
        if time.monotonic() >= until:
            raise Busy(f"{who()}, and it did not end in time")
        time.sleep(0.1)


def _in_image(notes):
    """Who has the image of the checkout with these notes, for a person who waits."""
    from sampo import core
    try:
        with open(notes + ".lock", encoding="utf-8", opener=core.lock_opener) as fh:
            name = fh.read(200)
    except OSError:
        name = ""
    return f"container {_shown(name)} runs a job of this checkout (docker stop {_shown(name)} ends it)" if name else \
        "a job of this checkout is starting its container"


class _Turn:
    """EDGES3: one image job at a time in a checkout, from the judging of its paths until its container is gone. Docker looks
    the mounted paths up by name, later than Sampo judged them: another job of the same checkout could put a link in a folder's
    place in between. So one that mounts a path a job could swap also has the checkout's folder to itself (alone), which every
    bwrap job shares (_beside). The lock holds the container's name, so one that outlived a killed Sampo is removed before the
    next job is judged. root: the checkout's top, or a folder outside one."""

    def __init__(self, root, wait=None):
        from sampo import core as c
        self.top = _box_top(root) or os.path.realpath(root)
        self.root, self.notes = self.top, _box_notes(self.top)
        self.began, self.until = time.monotonic(), time.monotonic() + (BOX_LIMIT if wait is None else wait)
        self.name, self.before, self.is_alone, self.waited = None, None, False, 0
        self.folder = _folder(self.top)
        try:
            self.lock = open(self.notes + ".lock", "a+", encoding="utf-8", opener=c.lock_opener)  # T-14814: never through a planted link
        except OSError as e:
            self.close()
            raise Unavailable(f"devcontainer: {self.notes}.lock can't be opened: {e.strerror or e}") from None
        try:
            self.wait(self.lock, lambda: _in_image(self.notes))
            self.lock.seek(0)
            left = self.lock.read(200)
            if _own_container(self.top, left):  # this checkout's, never another's
                self.name = left
                self.ended()
        except BaseException:
            self.close()
            raise

    def wait(self, fd, who, how=fcntl.LOCK_EX):
        began = time.monotonic()
        _wait(fd, how, self.until, who)
        self.waited += time.monotonic() - began

    def close(self):
        if self.folder is not None:
            os.close(self.folder)
            self.folder = None
        if getattr(self, "lock", None):
            self.lock.close()

    def holds(self, name):
        self.lock.seek(0)
        self.lock.truncate()
        self.lock.write(name)
        self.lock.flush()

    def start(self, argv_of, root, writes, *options):
        """docker's argv from argv_of(), named and with options: built again once this job is alone when it mounts what another
        could swap."""
        name, self.root = f"sampo-{_box_key(self.top)}-{os.getpid()}-{os.urandom(4).hex()}", root
        if self.folder is not None and not self.is_alone:  # shared, as a bwrap job's: none tidies the walls away meanwhile
            self.wait(self.folder, lambda: "a sandboxed job of this checkout is being tidied after", fcntl.LOCK_SH)
        self.before = _before(root, writes, name)
        a = argv_of()
        if not self.is_alone and self.swappable(a):
            if self.folder is None:
                raise Unavailable(f"devcontainer: {self.top} can't be locked, so its folders can't be mounted safely")
            self.wait(self.folder, lambda: "a sandboxed job of this checkout runs, and this one mounts folders it could change")
            self.is_alone = True
            _tidy(self.before, root, self.folder)  # what the others left since is not taken for what was there
            self.before = None
            self.before = _before(root, writes, name)
            a = argv_of()
        self.name = name
        self.holds(self.name)
        return [*a[:2], *options, "--name", self.name, *a[2:]]

    def swappable(self, a):
        """Whether docker's argv mounts a path of the checkout a job beside this one could rename: any but its top and what
        every job has as a mount of its own, directly in the top or its .git."""
        fixed = {self.top, *(os.path.join(self.top, x) for x in (".git", *PROTECTED)),
                 *(os.path.join(self.top, ".git", x) for x in (*GIT_PROTECTED, "commondir"))}
        return any(_under(src, self.top) and src not in fixed for src in (w.partition(":")[0] for o, w in zip(a, a[1:]) if o == "-v"))

    def ended(self):
        """The container removed, then what it left tidied, and its name forgotten. PathRefused while it runs on, or could: its
        name, its walls and the record of what was there stay then, for the next job to begin with (finish_killed)."""
        with _held():
            if self.name:
                if not (gone := _box_end(self.name)):
                    files = [self.notes + ".lock"]
                    if self.before:
                        try:
                            _set_aside(self.before, self.root)
                        except (Unavailable, OSError) as e:  # its record stays all the same, and says so to the next
                            print(f"sampo: warning: {e}", file=sys.stderr)
                    if self.before and self.before["record"]:
                        os.close(self.before["record"][0])
                        files.append(self.before["record"][1])
                    name, self.name, self.before = self.name, None, None  # the lock file keeps it; it is not tried twice here
                    raise _runs_on(name, gone, *files)
                self.holds("")
            before, self.name, self.before = self.before, None, None
            try:
                if before:
                    _tidy(before, self.root, self.folder)
            finally:
                if self.folder is not None and not self.is_alone:
                    fcntl.flock(self.folder, fcntl.LOCK_UN)

    def end(self):
        try:
            self.ended()
        finally:
            self.close()


@contextlib.contextmanager
def _beside(root, writes=(), wait=None):
    """EDGES3: a bwrap job's turn: beside others of its kind, never beside an image job that mounts what it could change. It
    shares the folder of the checkout of root, and of each folder in writes. What it left is tidied at the end (_tidy). Yields
    the seconds it waited. A folder that can't be locked is no image job's either."""
    from sampo import core
    tops = dict.fromkeys(_box_top(x) or os.path.realpath(x) for x in (root, *(w for w in writes if f"{os.sep}.git{os.sep}" not in w)))
    began, held = time.monotonic(), []
    until = began + (BOX_LIMIT if wait is None else wait)
    try:
        for top in tops:
            fd = _folder(top)
            held.append(fd)
            if fd is not None:
                with contextlib.suppress(OSError):  # no lock on this file system: an image job is refused there
                    _wait(fd, fcntl.LOCK_SH, until, lambda: _in_image(os.path.join(core.state_dir(), "devcontainer", _box_key(top))))
        with stoppable():
            before = _before(root, writes)
            with then(lambda: _tidy(before, root, held[0])):
                yield time.monotonic() - began
    finally:
        for fd in held:
            if fd is not None:
                os.close(fd)


def _less(kw, waited):
    """subprocess.run's keywords, the time already waited taken off its timeout."""
    return {**kw, "timeout": max(1, kw["timeout"] - waited)} if kw.get("timeout") else kw


def _box_ready(root, plan, home, turn):
    """Run postCreateCommand once per checkout, image and command, with the network on, as an editor does when it makes the
    container. Unavailable when it fails: a check in a half-made toolchain would blame the change. It is the repository's own
    code with the checkout writable, so no path judged before it is trusted after it: docker_argv judges them all again."""
    if not plan["post_create"]:
        return
    want = hashlib.sha256(json.dumps([plan["image"], plan["post_create"]]).encode()).hexdigest()
    from sampo import core as c
    with contextlib.suppress(OSError), open(turn.notes + ".made", encoding="utf-8", opener=c.lock_opener) as fh:
        if fh.read() == want:
            return
    a = _box_argv(["sh", "-c", plan["post_create"]], root, plan, home, "on", turn)
    with then(turn.ended):
        try:
            r = subprocess.run(a, env=clean_env(dict(os.environ)), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, errors="replace", timeout=BOX_LIMIT)
            why = f"exit {r.returncode}: {r.stdout.strip()[-600:]}" if r.returncode else None
        except subprocess.TimeoutExpired:
            why = f"it did not end in {BOX_LIMIT} s"
    if why:
        raise Unavailable(f"devcontainer: postCreateCommand failed ({why})")
    _note(turn.notes + ".made", want)


def _box_end(name, until=None):
    """A killed docker client leaves its container running: it goes by name. True when it is gone: a removal that has begun is
    waited out, as the container may run until its end. False when docker won't, None when docker can't be reached (not here, not
    running, or silent). until: the moment to have an answer by."""
    def docker():
        r = subprocess.run(["docker", "rm", "-f", name], env=clean_env(dict(os.environ)), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE, text=True, errors="replace", timeout=max(0.1, until - time.monotonic()) if until else 30)
        return r.returncode, (r.stderr or "").lower()
    try:
        code, said = docker()
        end = until or time.monotonic() + BOX_GOING
        while code and "already in progress" in said and time.monotonic() < end:
            time.sleep(0.2)
            code, said = docker()
    except (OSError, subprocess.SubprocessError):
        return None
    if not code or "no such container" in said:
        return True
    return None if re.search(r"docker (?:daemon|api)\b", said) else False


@stoppable()
def check_box(root, cmd, pipefail=False, copy=None, env=None, wait=None):
    """T-10595: (argv, end) that runs the check `cmd` in the project's devcontainer image, or None: the project did not ask
    for it, or cmd is Sampo's own throughout (what it starts comes back here). end() must be called after the run.
    Unavailable when the project asked and it can't: a check never quietly runs on this machine instead. root may be a
    folder inside the checkout. copy: (the folder copied from, the copy): the first decides, the second is what runs, with
    env's HOME (sampo prove). wait: the seconds it waits for another job's turn, the check's own timeout; end.waited says how
    many it did."""
    top = _box_top(copy[0] if copy else root)
    net = _box_on(top) if top else None
    if net is None or _sampos_own(cmd):
        return None
    work, plan = os.path.realpath(copy[1]) if copy else top, box_plan(copy[1] if copy else top, source=_box_main(top))
    if plan is None:
        raise Unavailable(BOX_GONE)
    if not shutil.which("docker"):
        raise Unavailable("no docker on PATH, and this project's checks run in its devcontainer image")
    more = {}
    if copy:  # a home of its own, as a proof on this machine has; what the run was given beside it
        home, more = env["HOME"], {k: env[k] for k in ("PYTHONPATH", "PYTHONDONTWRITEBYTECODE") if k in env}
    else:
        home = _box_home(work)
    shell = f'b=$(command -v bash || echo sh); exec "$b" {"-o pipefail " if pipefail else ""}-c "$0"'
    turn = _Turn(work, wait)
    try:
        _box_ready(work, plan, home, turn)
        a = _box_argv(["sh", "-c", shell, cmd], work, {**plan, "env": {**plan["env"], **more}}, home, net, turn, cwd=root)
    except BaseException:
        with then(turn.end):
            raise

    def end():
        turn.end()
    end.waited = turn.waited
    return a, end


@stoppable()
def run_box(cmd, root, net="off", writes=()):
    """`sampo sandbox run --image devcontainer`: cmd in the image its checks run in; the exit code."""
    top = _box_top(root)
    plan = box_plan(top) if top else None
    if plan is None:
        raise Unavailable("no .devcontainer/devcontainer.json in this repository's main checkout")
    if not shutil.which("docker"):
        raise Unavailable("no docker on PATH")
    home, turn = _box_home(top), _Turn(top)
    with then(turn.end):
        _box_ready(top, plan, home, turn)
        a = _box_argv(list(cmd), top, plan, home, net, turn, writes, cwd=root)
        return subprocess.run(a, env=clean_env(dict(os.environ))).returncode


@stoppable()
def _run_image(cmd, root, image, net, writes, cwd, home, env, kw):
    """run()'s image job, in the checkout's turn as a check's is (EDGES3). A path the plan or the caller names that is refused
    makes the job Unavailable: it never runs without it, nor plain."""
    more, turn = _devcontainer(root), _Turn(root, kw.get("timeout"))
    with then(turn.end):
        try:
            a = turn.start(lambda: docker_argv(cmd, root, image, net, writes, cwd, home, **more), root, writes)
        except PathRefused:
            raise
        except ValueError as e:
            raise Unavailable(str(e)) from None
        return subprocess.run(a, env=clean_env(env), **_less(kw, turn.waited))


def run(cmd, root, writes=(), net="off", home=None, cwd=None, env=None, fallback=False, allow=(), image=None, hide=(), **kw):
    """subprocess.run of cmd in the job tier. Unavailable here: Unavailable(why), or with fallback=True cmd runs plain,
    exactly as it would without Sampo (its environment untouched). net allow: the job reaches only allow, through a
    proxy outside. The result's .net lists (host, port, ok, why) per request with bounded, printable display text,
    and each refusal is named on stderr.
    image: the job runs in that docker image instead (docker_argv), with no variables from here.
    hide: files the job reads as empty (argv), never without the tier; an image or net allow can't do that and is refused
    with it."""
    if hide and (image or net == "allow"):
        raise ValueError("hide works only without an image and without net allow")
    base = dict(os.environ if env is None else env)
    if image:
        if not shutil.which("docker"):
            if not fallback:
                raise Unavailable("no docker on PATH for --image")
            return subprocess.run(list(cmd), cwd=cwd or root, env=base, **kw)
        return _run_image(cmd, root, image, net, writes, cwd, home, base, kw)
    ok, why = available()
    if not ok:
        if not fallback or hide:
            raise Unavailable(why)
        return subprocess.run(list(cmd), cwd=cwd or root, env=base, **kw)
    with _beside(root, writes, kw.get("timeout")) as waited, _nothing(root) if hide else contextlib.nullcontext() as empty:
        kw = _less(kw, waited)
        if net == "allow":
            return _run_allowed(cmd, root, writes, home, cwd, base, list(allow), kw)
        return subprocess.run(argv(cmd, root, writes, net, home, cwd, reads=_state_reads(base), hide=hide, empty=empty),
                              env=job_env(base, root, writes), **kw)


@contextlib.contextmanager
def _nothing(root):
    """An empty file beside root, where the job writes nothing (_hidden asks), for argv's hide; gone after the job."""
    fd, path = tempfile.mkstemp(prefix="sampo-empty-", dir=os.path.dirname(os.path.realpath(root)))
    os.close(fd)
    try:
        yield path
    finally:
        os.unlink(path)


def _state_reads(env):
    """T-12934: the Sampo state folders the environment names, bound read-only in the job. Under a /tmp or /run the job
    replaces with its own tmpfs they would otherwise be invisible: a write to them lands in that tmpfs and is thrown
    away, so `sandbox off` reported off while the project kept its setting. Named as fence's env paths are (colon
    separated, ~ expanded, relative to the caller's cwd, symlinks resolved). Never a system root, the job's own /tmp
    or /run, or the user's runtime folder (its bus and agent sockets), which the job must not see at all."""
    out = []
    for k in ("FOREMAN_HOME", "FOREMAN_STATE"):
        for raw in (env.get(k) or "").split(":"):
            if not raw:
                continue
            p = os.path.realpath(os.path.abspath(os.path.expanduser(raw)))
            if p in ("/", "/tmp", "/run") or any(_under(p, x) for x in ("/run/user", "/proc", "/dev", "/sys")):
                continue
            out.append(p)
    return list(dict.fromkeys(out))


def job_env(base, root, writes=()):
    """base without secrets, TMPDIR the job's own fresh /tmp unless the caller's is in a folder bound in, and Sampo's
    state read-only in place (FOREMAN_STATE_FALLBACK=0: no copy of it all into the job's /tmp)."""
    env = clean_env(base)
    env["FOREMAN_STATE_FALLBACK"] = "0"
    for k in ("FOREMAN_HOME", "FOREMAN_STATE"):  # T-12934 review: the job resolves a relative name against its own root
        if env.get(k):
            env[k] = ":".join(os.path.realpath(os.path.abspath(os.path.expanduser(x)))
                              for x in env[k].split(":") if x)
    rw = [os.path.realpath(root)] + [os.path.realpath(w) for w in writes]
    tmp = env.get("TMPDIR")
    if not tmp or not any(_under(os.path.realpath(tmp), w) for w in rw):
        env["TMPDIR"] = "/tmp"
    return env


def _endpoint(host, port):
    """An inert host and port. Never keep credentials, paths, zone IDs, options or command text."""
    if not isinstance(host, str) or type(port) is not int or not 0 < port < 65536 or len(host) > 254 or "%" in host:
        return None
    host = host.lower().rstrip(".")
    try:
        ip = ipaddress.ip_address(host)
        return str(ip), port
    except ValueError:
        if all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", part) for part in host.split(".")):
            return host, port


def _public_answers(answers):
    from sampo import concerns
    try:
        return bool(answers) and all(concerns._public(ipaddress.ip_address(ip)) for ip in answers)
    except (ValueError, TypeError):
        return False


def _record_job(project, events):
    """T-3234. One bounded project event, including requests made before a timeout. No command or URL."""
    if not project or not events:
        return
    from sampo import core
    hosts, held = {}, {}
    omitted = False
    denied = 0
    for host, port, ok, why, answers in events:
        denied += int(not ok)
        key = _endpoint(host, port)
        if not key:
            continue
        public = ok and _public_answers(answers)
        hold = not public and (ok or why != "not on the allowlist")
        if len(hosts) >= 64 and key not in hosts:
            # A late private answer must still withdraw an earlier hint, even from another job.
            # Keep one hold per name ahead of any public hint or redundant endpoint.
            if not hold or key[0] in held or omitted:
                continue
            spare = next((k for k in reversed(hosts) if held.get(k[0]) != k), None)
            if spare is None:
                omitted = True
                continue
            del hosts[spare]
        row = hosts.setdefault(key, dict(host=key[0], port=port, allowed=0, denied=0))
        row["allowed" if ok else "denied"] += 1
        if public:
            row["public"] = True
        elif hold:
            row["held"] = True
            held.setdefault(key[0], key)
    data = dict(requests=len(events), denied=denied, hosts=list(hosts.values()))
    if omitted:
        data["holds_omitted"] = True
    try:
        core.log_event(project, "sandbox_job", data=data, wait=False)
    except OSError:
        pass  # best effort; a telemetry failure cannot repeat or override a command


def learn(project):
    """Offline proposals only. An off-list name has no DNS evidence. A public literal needs no lookup.
    DNS answers belong to the name, so a held answer on any port rules out suggesting that name on every port."""
    from sampo import core
    proposed, held = set(), set()
    for event in core.ledger_tail(project, n=5000, kinds=("sandbox_job",)):
        data = event.get("data")
        if not isinstance(data, dict):
            continue
        if data.get("holds_omitted"):
            return []  # a retained job had more distinct withheld names than fit, so no hint is safe
        hosts = data.get("hosts")
        for row in hosts if isinstance(hosts, list) else ():
            key = _endpoint(row.get("host"), row.get("port")) if isinstance(row, dict) else None
            if not key or any(type(row.get(k)) is not int or row[k] < 0 for k in ("allowed", "denied")):
                continue
            host, port = key
            entry = f"[{host}]:{port}" if ":" in host else f"{host}:{port}"
            if row.get("held"):
                held.add(host)
            elif _public_answers([host]) and (row["allowed"] or row["denied"]):
                proposed.add((host, entry))
            elif (row.get("public") is True and row["allowed"] and "." in host and ":" not in host
                  and re.fullmatch("[a-z]{2,63}", host.rsplit(".", 1)[1])
                  and not host.endswith((".localhost", ".local", ".internal", ".lan", ".home", ".arpa", ".corp"))):
                proposed.add((host, entry))
    return sorted(entry for host, entry in proposed if host not in held)


def _bind_proxy(directory, handler):
    """Linux AF_UNIX allows 107 pathname bytes. Bind via a short fd alias when needed, keeping the same private
    TMPDIR and the same proxy.sock in the directory mounted into the job. The fd is only needed during bind."""
    path = os.path.join(directory, "proxy.sock")
    if len(os.fsencode(path)) <= 107:
        return _Proxy(path, handler)
    fd = os.open(directory, os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        return _Proxy(f"/proc/self/fd/{fd}/proxy.sock", handler)
    finally:
        os.close(fd)


def _run_allowed(cmd, root, writes, home, cwd, base, allow, kw):
    from sampo import core
    try:
        project = core.find_project(root)
    except (OSError, core.CorruptState):
        project = None
    log = []
    with tempfile.TemporaryDirectory(prefix="sampo-net-") as d:
        srv = _bind_proxy(d, _handler(allow, log))
        threading.Thread(target=srv.serve_forever, args=(0.1,), daemon=True).start()
        try:
            proxy = f"http://127.0.0.1:{RELAY_PORT}"
            env = {k: v for k, v in base.items() if k.lower() not in ("no_proxy", "all_proxy")}
            env.update({k: proxy for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy")})
            relay = [sys.executable, "-I", "-c", RELAY, f"{NET_DIR}/proxy.sock", *cmd]
            r = subprocess.run(argv(relay, root, writes, "allow", home, cwd, net_dir=d, reads=_state_reads(base)),
                               env=job_env(env, root, writes), **kw)
        finally:
            srv.shutdown()
            srv.server_close()
            _record_job(project, log)

    def shown(text):
        # T-11748: bound terminal fields after recording. A clipped name must never become a ledger candidate.
        text = text[:253]
        return text if text.isprintable() else "".join(ch if ch.isprintable() else "?" for ch in text)

    log = [(shown(h), p, ok, shown(why)) for h, p, ok, why, _ in log]  # run().net's public four-field format
    refused = "".join(f"sampo sandbox: refused {h}:{p} ({why})\n" for h, p, ok, why in log if not ok)
    if refused and isinstance(r.stderr, str):
        r.stderr += refused
    elif refused and isinstance(r.stderr, bytes):
        r.stderr += refused.encode()
    elif refused:
        sys.stderr.write(refused)
    r.net = log
    return r


class Job:
    """A shell command's job-tier line: line runs it (run_bounded's cmd), env is what it adds to its caller's environment,
    net is the list its network requests land in while it runs (host, port, ok, why), refusals named in why. fds are the
    descriptors line reads (git_view's config): whoever runs it passes them on."""

    def __init__(self, line, env, net, git=None):
        self.line, self.env, self.net = line, env, net
        self.fds = tuple(src for src, _ in (git[1] if git else ()) if isinstance(src, int))


# T-3231: Landlock is entered inside the job, before the command, not before bwrap: bwrap writes its uid map under
# /proc, which Landlock refuses (its writable set holds no /proc, and it should not). The wrapper locks itself, then execs.
# The grant spec comes in the environment, in SPEC_CHUNK pieces: a grant list can be longer than one argument (128 KiB).
SPEC_CHUNK = 96 * 1024
LANDLOCK = r'''
import json, os, sys
sys.path.insert(0, sys.argv[1])
from sampo import landlock
parts = []
while f"SAMPO_JOB_SPEC{len(parts)}" in os.environ:
    parts.append(os.environ.pop(f"SAMPO_JOB_SPEC{len(parts)}"))
spec = json.loads("".join(parts))
try:
    landlock.enter(landlock.prepare_jail(spec["reads"], spec["writes"], spec["ports"]))
except OSError as e:
    sys.exit(f"sampo: Landlock couldn't be entered in the job ({e}); the command was not run")
os.execvp(sys.argv[2], sys.argv[2:])
'''
LIB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# T-3231: what a job's command may read, as Landlock's allow-list (everything else is refused, credentials included): the
# system folders, Sampo's own lib, the interpreters and tool folders on PATH, and these home-relative toolchain folders.
# A credential folder inside an allowed one is carved out (_carve), so it stays unreadable in every case.
JOB_READS = ("/usr", "/lib", "/lib32", "/lib64", "/bin", "/sbin", "/etc", "/opt", "/nix", "/srv", "/var", "/proc", "/sys",
             "/dev")
JOB_HOME_READS = (".local", ".cargo", ".rustup", ".nvm", ".pyenv", ".rbenv", ".asdf", ".volta", ".deno", ".bun", ".npm",
                  ".gem", ".gradle", ".m2", ".sdkman", ".cache", "go", ".gitconfig")
# T-3231: tokens the tool folders above hold that CREDENTIALS doesn't name; carved out of the job's Landlock reads only
JOB_SECRETS = (".cache/huggingface", ".gradle/gradle.properties", ".m2/settings.xml", ".gem/credentials", ".npmrc",
               ".claude.json", ".cargo/credentials", ".cargo/config.toml")


# T-14216: the known places in the tool folders a job may write from which something outside runs or takes its settings later. The rest of
# them is a plain cache and stays writable. What a job may not write at all needs no line: ~/.cargo/config.toml, ~/.npmrc, the shells'
# and git's own files. ponytail: a program or package kept in a cache (npm's _npx, uv's tools, a jar) can still be changed.
JOB_ORDERS = (
    ".gradle/init.d", ".gradle/init.gradle", ".gradle/init.gradle.kts", ".gradle/gradle.properties",
    ".gradle/wrapper/dists/*/*/*/",  # an unpacked Gradle: its program and its own init.d (its lock files beside it stay writable)
    ".m2/toolchains.xml", ".m2/extensions.xml", ".m2/wrapper/dists/*/*/*/",  # the JDKs Maven runs, what it loads, an unpacked Maven
    ".local/share/pnpm/*", ".local/share/pnpm/.*",  # on the user's PATH; all but the store
    ".cache/ccache/ccache.conf", ".cache/node/corepack",  # a program put before the compiler; the yarn and pnpm that node starts
    ".cache/pre-commit",  # the programs of git hooks (it reads a folder it can't write)
    *(".cache/" + x for x in (  # what a shell or an editor reads as it starts
        "p10k-*", "gitstatus", "zsh", "zcompdump*", ".zcompdump*", "zsh4humans", "oh-my-zsh", "oh-my-posh", "antidote", "antibody", "sheldon",
        "starship", "wal", "fish",
        "nvim/luac")),
    *(".cache/" + x for x in (  # found from any folder below it: a lane can lie there
        ".git", ".cargo", ".claude", "CLAUDE.md", ".mcp.json", ".envrc", "uv.toml", "pyproject.toml", "node_modules", "package.json")),
    ".cache/claude-ops",  # scripts that sessions run outside a job (a project that lies in there is the job's own all the same: _job_grants)
    # Claude Code runs the first two before a command; the third holds its memory and its transcripts, and it reads the others back
    ".claude/shell-snapshots", ".claude/session-env", ".claude/projects", ".claude/plans", ".claude/file-history")
JOB_PLAIN = (".local/share/pnpm/store",)
CCACHE = (*"0123456789abcdef", "tmp", "lock")


def _orders(homes):
    """T-14216: where JOB_ORDERS are for these homes, there or not. A pattern stays in the list as it is written, a path that nobody has:
    so the folder it names is opened entry by entry (_carve), and a job makes nothing new in it. A place that is a link counts with
    what it leads to."""
    import glob
    spots = [(h, x) for h in homes for x in JOB_ORDERS]
    if os.path.isabs(cache := os.environ.get("XDG_CACHE_HOME") or ""):  # a worker is granted it as it is ~/.cache
        spots += [(cache, x.removeprefix(".cache/")) for x in JOB_ORDERS if x.startswith(".cache/")]
    plain = {os.path.realpath(os.path.join(h, x)) for h in homes for x in JOB_PLAIN}
    out = {}
    for base, x in spots:
        for p in (os.path.join(base, x), *(glob.glob(os.path.join(glob.escape(base), x)) if "*" in x else ())):
            p = p.rstrip(os.sep)
            for real in (os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p)), os.path.realpath(p)):
                if real not in plain:
                    out[real] = True
    for h in homes:  # a Gradle or Maven whose download broke off: a job could put the program in, and a later build would run it
        for d in (d for t in (".gradle", ".m2") for d in glob.glob(os.path.join(glob.escape(h), t, "wrapper", "dists", "*", "*"))):
            if not any(os.path.isdir(x) for x in glob.glob(os.path.join(glob.escape(d), "*"))):
                out[os.path.realpath(d)] = True
    return list(out)


def session_denies(writable, kept, home=None):
    """T-14216: what a worker's own sandbox (serve._sandbox) denies below writable, its cache folders: what a job's grants lose there
    (JOB_ORDERS, JOB_SECRETS, CREDENTIALS). kept: folders that stay writable though named inside such a place (the worker's tree), so
    that place is denied entry by entry. A link is denied by its name and by where it leads, and what can't be listed whole: what a
    deny list leaves out stays writable, so _carve (made for grants) isn't it. ponytail: only what is there, a deny of a missing path
    isn't relied on and no stand-in goes into the user's home; a worker can still make a missing one, replace a link in a cache, or
    rename a folder above a denied one (~/.cache/node, for node/corepack) and make both anew (T-15846).
    Stopping that needs the caches granted entry by entry, as a job's are."""
    homes = _homes(home)
    under = [os.path.realpath(w) for w in writable]
    kept = [os.path.realpath(k) for k in kept if k]
    out = []

    def deny(p, depth=0):
        real = os.path.realpath(p)
        if any(_under(real, k) for k in kept):
            return
        names = None
        if any(_under(k, real) for k in kept):
            if depth and os.path.islink(p):
                return  # an entry that leads above a kept folder: not walked (it can lead to the home), and its deny would take the folder
            with contextlib.suppress(OSError):
                names = os.listdir(real) if depth < 12 else None
        if names is None:  # holds no kept folder, or can't be opened: whole
            out.extend(x for x in (p, real) if os.path.lexists(x))
            return
        for n in names:
            deny(os.path.join(real, n), depth + 1)

    for x in (*_orders(homes), *(os.path.join(os.path.realpath(h), x) for h in homes for x in (*CREDENTIALS, *JOB_SECRETS))):
        x = os.path.join(os.path.realpath(os.path.dirname(x)), os.path.basename(x))  # ~/.cache itself can be a link
        if os.path.lexists(x) and any(_under(x, w) or _under(os.path.realpath(x), w) for w in under):
            deny(x)
    return list(dict.fromkeys(out))


def _carve(paths, secret, homes=(), depth=0):
    """T-3231: the real paths in paths, minus every secret (a folder or file in the secret list, or inside one). A folder
    that holds a secret is granted entry by entry, so the secret stays out of reach. Symlinks inside it are never
    followed (a job can plant one in a folder it writes: it would reach the home), and nothing that holds a home folder
    is granted (a grant of / or of the home itself)."""
    out = []
    for p in dict.fromkeys(os.path.realpath(x) for x in paths):
        if any(_under(p, s) for s in secret) or any(_under(h, p) for h in homes):
            continue
        if os.path.isdir(p) and any(_under(s, p) for s in secret):
            if depth >= 12:  # too deep to carve safely: grant nothing of it (fail closed)
                continue
            try:
                kids = [os.path.join(p, e) for e in os.listdir(p)]
            except OSError:
                continue  # unlistable: granted nothing of it
            out += _carve([k for k in kids if not os.path.islink(k)], secret, homes, depth + 1)
        else:
            out.append(p)
    return out


def _job_guard(home=None):
    """T-3231: the homes a job's grants never cover: the account's own (_homes) and every human account's home (uid 1000
    and up, from the passwd file), so a folder beside the home (/home/other beside /home/u) is never granted whole."""
    out = list(_homes(home))
    try:
        out += [pw.pw_dir for pw in pwd.getpwall() if pw.pw_uid >= 1000 and pw.pw_dir not in ("", "/")]
    except OSError:
        pass
    return [os.path.realpath(h) for h in dict.fromkeys(out)]


def _open(p, homes, depth=0):
    """T-3231: the real path of p for a read grant. A home itself grants nothing; a folder above a home (/var when the
    account's home is /var/home/...) grants its folders that hold no home, so /var stays readable for the job."""
    rp = os.path.realpath(p)
    if rp in homes:
        return []
    if not any(_under(h, rp) for h in homes):
        return [rp]
    if depth >= 12 or not os.path.isdir(rp):
        return []
    try:
        kids = os.listdir(rp)
    except OSError:
        return []
    return [g for e in kids if not os.path.islink(os.path.join(rp, e))
            for g in _open(os.path.join(rp, e), homes, depth + 1)]


def _secrets(homes):
    return [os.path.realpath(os.path.join(h, x)) for h in homes for x in (*CREDENTIALS, *JOB_SECRETS)]


def _make_ccache(home):
    """ccache's config lies beside its cache, so its folder is opened entry by entry: the entries it makes as it goes along are
    made first."""
    if os.path.isdir(cache := os.path.join(home, ".cache", "ccache")) and not os.path.islink(cache):
        with contextlib.suppress(OSError):
            for x in CCACHE:
                os.makedirs(os.path.join(cache, x), exist_ok=True)


def _written(paths, secret, orders, homes):
    """The write grants for paths: each loses the secrets and the places that give orders (_orders) at or below it. One that was
    named inside such a place (a project in ~/.cache/claude-ops) keeps its own."""
    return list(dict.fromkeys(g for w in dict.fromkeys(os.path.realpath(x) for x in paths)
                              for g in _carve([w], [*secret, *(x for x in orders if _under(x, w))], homes)))


# T-15846: what tools and sampo make in ~/.cache on first use. A worker can't make an entry there itself
CACHES_MADE = ("pip", "uv", "go-build", "sampo")
# T-15846: the caches a build or a test writes. A worker is granted these and no other entry of ~/.cache: each grant is a
# mount on every Bash call, and all of them sit in the one --settings argument. pre-commit is not here: JOB_ORDERS has it
TOOL_CACHES = (*CACHES_MADE, "Cypress", "bazel", "black", "ccache", "composer", "coursier", "deno", "electron", "fontconfig",
               "golangci-lint", "gopls", "matplotlib", "mesa_shader_cache", "mypy", "node", "node-gyp", "pnpm", "prisma",
               "puppeteer", "pylint", "pypoetry", "ms-playwright", "ruff", "sccache", "turbo", "typescript", "virtualenv",
               "yarn", "zig")


def session_caches(home=None, denied=(), granted=()):
    """T-15846: what a worker's own sandbox (serve._sandbox) may write of ~/.cache and ~/.npm: of ~/.cache only the
    TOOL_CACHES that are there (a link among them is not followed), never the folder itself, so none of them can be renamed
    and made anew. Those in CACHES_MADE and ccache's folders are made here first: a worker can't. Each is carved as a job's
    grants are (_carve): one that holds a secret, a place in JOB_ORDERS or one of denied (the worker's denyWrite) is granted
    entry by entry. Nothing of Sampo's scratch roots is granted here: their trees are other processes'; the worker's own
    folder is in granted (core.scratch_worker_folder). Nothing in granted (the folders the worker has whole) is listed: as a
    mount of its own, no file could be renamed onto it."""
    from sampo import core
    home = os.path.realpath(home or os.path.expanduser("~"))
    for x in CACHES_MADE:
        with contextlib.suppress(OSError):
            os.makedirs(os.path.join(home, ".cache", x), mode=0o700, exist_ok=True)
    _make_ccache(home)
    homes = _job_guard(home)
    roots = (core.scratch_base(), os.path.join(home, ".cache", core.SCRATCH_NAME % os.getuid()))  # the one in use, and the default
    kept = [*_secrets(homes), *map(os.path.realpath, (*denied, *roots))]
    caches = [os.path.join(home, ".cache", x) for x in TOOL_CACHES]
    there = [x for x in caches if os.path.exists(x) and not os.path.islink(x)]
    got = _written([*there, os.path.join(home, ".npm")], kept, _orders(_homes(home)), homes)
    whole = [os.path.realpath(x) for x in granted]
    return [x for x in got if not any(_under(x, w) for w in whole)]


def _job_grants(writes, home=None, path=None, git=None):
    """T-3231: (reads, writes) for the job's Landlock: reads are JOB_READS, Sampo's lib, the folders on PATH (and their
    bin folder's parent unless that is a home folder), JOB_HOME_READS beneath the account's own home, and what git
    (git_view) shows of the shared git folder; writes are the given set. Credential folders (CREDENTIALS) are carved out
    of both, and the places that give orders (JOB_ORDERS) out of the writes."""
    homes = _job_guard(home)
    secret = _secrets(homes)
    reads = [x for j in (*JOB_READS, LIB_DIR, sys.prefix, sys.base_prefix) for x in _open(j, homes)]
    for p in (path or "").split(os.pathsep):
        # a relative entry (., an empty one) is the cwd: never granted. An entry above a home (/, /home) is never granted
        # either: its other folders could be another account's home
        if os.path.isabs(p) and not any(_under(h, os.path.realpath(p)) for h in homes):
            reads.append(p)
            if os.path.basename(p) in ("bin", "sbin") and not any(
                    _under(h, os.path.realpath(os.path.dirname(p))) for h in homes):
                reads.append(os.path.dirname(p))  # a venv's or a tool's bin: its folder, to reach its libraries
    reads += [os.path.join(h, x) for h in _homes(home) for x in JOB_HOME_READS]  # the account's own, never another's
    reads += [dst for _, dst in (git[1] if git else ())]  # entry by entry: the wall holds if the mounts ever did not
    for h in _homes(home):
        _make_ccache(h)
    return _carve(reads, secret, homes), _written(writes, secret, _orders(_homes(home)), homes)


def _shown(text):
    """A logged field for display: 253 characters at most, printable only (a clipped name never reads as a command)."""
    text = str(text)[:253]
    return text if text.isprintable() else "".join(ch if ch.isprintable() else "?" for ch in text)


@contextlib.contextmanager
def shell_job(cmd, root, writes=(), allow=(), home=None, env=None, cwd=None, confine=None, git=None, wait=None):
    """T-3231, T-3233: the shell line cmd (run by bash) as a job-tier line for run_bounded. allow empty: no network; allow:
    only those entries, through the filtering proxy outside, as run(net="allow") does. confine (a writable set, or None):
    Landlock with those writable, entered inside the job before the command; the caller refuses when it is None. The
    proxy lives while the with block does; its requests land in job.net and in the project's ledger when the block ends.
    git: git_view's, what a job in a linked worktree reads of the shared git folder. wait: the seconds it waits for an image
    job of the checkout (_beside), else Busy; what the command left in root is tidied when the block ends.
    Unavailable(why) when bwrap can't run: the command is then refused by the caller, never run bare."""
    ok, why = available()
    if not ok:
        raise Unavailable(why)
    with _beside(root, writes, wait), _shell_job(cmd, root, writes, allow, home, env, cwd, confine, git) as job:
        yield job


@contextlib.contextmanager
def _shell_job(cmd, root, writes, allow, home, env, cwd, confine, git):
    base = dict(os.environ if env is None else env)
    bash = ["bash", "--noprofile", "--norc", "-c", cmd]
    spec_env = {}  # the Landlock grants, in the environment: the job line is one argument, and it must stay under 128 KiB
    if confine is not None:
        reads, writes_ll = _job_grants(list(confine), home, base.get("PATH"), git)
        text = json.dumps({"reads": reads, "writes": writes_ll, "ports": [RELAY_PORT] if allow else []})
        spec_env = {f"SAMPO_JOB_SPEC{i}": text[k:k + SPEC_CHUNK] for i, k in enumerate(range(0, len(text), SPEC_CHUNK))}
        bash = [sys.executable, "-I", "-c", LANDLOCK, LIB_DIR, *bash]
    state = _state_reads(base)
    log = []
    if not allow:
        yield Job(shlex.join(argv(bash, root, writes, "off", home, cwd, reads=state, git=git)),
                  {**job_env(base, root, writes), **spec_env}, log, git)
        return
    try:
        from sampo import core
        project = core.find_project(root)
    except (OSError, core.CorruptState):
        project = None
    with tempfile.TemporaryDirectory(prefix="sampo-net-") as d:
        srv = _bind_proxy(d, _handler(list(allow), log))
        threading.Thread(target=srv.serve_forever, args=(0.1,), daemon=True).start()
        try:
            e = {k: v for k, v in base.items() if k.lower() not in ("no_proxy", "all_proxy")}
            e.update({k: f"http://127.0.0.1:{RELAY_PORT}" for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy")})
            relay = [sys.executable, "-I", "-c", RELAY, f"{NET_DIR}/proxy.sock", *bash]
            yield Job(shlex.join(argv(relay, root, writes, "allow", home, cwd, net_dir=d, reads=state, git=git)),
                      {**job_env(e, root, writes), **spec_env}, log, git)
        finally:
            srv.shutdown()
            srv.server_close()
            _record_job(project, log)
            log[:] = [(_shown(h), p, ok, _shown(why)) for h, p, ok, why, _ in log]  # run().net's four-field format


# what Claude Code's sandbox runs outside it: plain ssh can't pass its proxy (git over ssh.github.com:443 among them)
EXCLUDED = ("git push *", "git fetch *", "git pull *", "git clone *", "git ls-remote *", "sampo ship *", "fm ship *",
            "ssh *", "scp *")
GITHUB = ("github.com", "api.github.com", "codeload.github.com", "objects.githubusercontent.com",
          "raw.githubusercontent.com")


def _settings_path():
    return os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"),
                        "settings.json")


def _backup_path():
    from sampo import core as c
    return os.path.join(c.state_dir(), "sandbox-session.json")


def session_domains(p=None):
    """The hosts a session's Bash may reach: GitHub, the project's list (its remote and package registries, or sampo
    sandbox allow) and the hosts of configured model endpoints that aren't this machine."""
    from sampo import models, serve
    out = list(GITHUB)
    if p is not None:
        out += serve._sandbox_domains(p)
    try:
        hosts = [urlsplit(x.get("base_url") or "").hostname for x in models.configured()[1].values()]
    except Exception:  # noqa: BLE001 - an unreadable models.json names no hosts
        hosts = []
    out += [h for h in hosts if h and h not in ("localhost", "127.0.0.1", "::1")]
    return list(dict.fromkeys(out))


def session_on(p=None):
    """Claude Code's own sandbox in settings.json: enabled, credential folders read-denied, ssh git and sampo ship
    excluded, session_domains allowed. The first on keeps the file as it was, for off. (path, the sandbox written)"""
    from sampo import core as c
    path, bak = os.path.realpath(_settings_path()), _backup_path()  # a linked settings.json is written through it
    before, data = _read_session_settings(path)
    if os.path.exists(bak):
        rec = _read_session_backup(bak)
        if before is None and rec.get("before") is not None:  # would replace the kept original and recreate the file
            raise _settings_gone(path, bak)
        # edited since the last on: off puts back this, with the sandbox key as it was. A file still absent where none was
        # before keeps that original (None), so off removes what on writes instead of leaving "{}"
        if before is not None and before != rec.get("wrote"):
            kept = {k: v for k, v in data.items() if k != "sandbox"}
            if rec.get("had"):
                kept["sandbox"] = rec.get("prior")
            rec["before"] = json.dumps(kept, indent=2, ensure_ascii=False) + "\n"
    else:
        rec = {"path": path, "before": before, "had": "sandbox" in data, "prior": data.get("sandbox")}
    box = {"enabled": True, "filesystem": {"denyRead": ["~/" + x for x in CREDENTIALS]},
           "excludedCommands": list(EXCLUDED), "network": {"allowedDomains": session_domains(p)}}
    data["sandbox"] = box = _merge(rec.get("prior") if rec.get("had") else None, box)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, text)
    rec["wrote"] = text
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    c.write_atomic(bak, json.dumps(rec))
    return path, box


def _merge(old, new):
    """new's keys over old's: dicts merged, lists unioned (old's entries first), old's other keys kept."""
    out = dict(old) if isinstance(old, dict) else {}
    for k, v in new.items():
        if isinstance(v, dict):
            out[k] = _merge(out.get(k), v)
        elif isinstance(v, list) and isinstance(out.get(k), list):
            out[k] = list(dict.fromkeys(out[k] + v))
        else:
            out[k] = v
    return out


def _settings_text(v):
    """A backup's settings text: nothing, blank, or JSON text that is an object (else refused, not raised)."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return True
    if not isinstance(v, str):
        return False
    try:
        v.encode("utf-8")
        return isinstance(json.loads(v), dict)
    except (ValueError, RecursionError):  # T-13679: text nested past the decoder's limit is refused, not raised
        return False


def _settings_gone(path, bak):
    """The settings file was deleted after on while the backup still holds the one from before on (a2c-43): neither
    command deletes the backup or recreates the file, so the operator decides on a restore. Names files, never text."""
    from sampo import core as c
    return c.PolicyError(f"{path} is gone, but {bak} holds the settings from before sandbox on: both left as they "
                         f"are. To restore them, write its \"before\" value (JSON text) to {path} and run off again; "
                         f"to discard them, delete {bak}")


def _read_session_settings(path):
    """Keep decoder exceptions, which carry the input, out of both session commands' tracebacks."""
    from sampo import core as c
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return None, {}
    except UnicodeDecodeError:
        text = None
    if text is None:
        raise c.PolicyError(f"{_settings_path()} is not UTF-8 text: left as it is")
    try:
        data = json.loads(text) if text.strip() else {}
    except (ValueError, RecursionError):
        data = None
    if not isinstance(data, dict):
        raise c.PolicyError(f"{_settings_path()} is no longer a JSON object: left as it is")
    return text, data


def _read_session_backup(bak):
    """Validate the saved restore target before either command changes the settings or backup."""
    from sampo import core as c
    kind = None
    try:  # T-13679: a corrupt, mis-encoded or over-nested backup is refused with its type, not a raw decode error
        with open(bak, encoding="utf-8") as f:
            rec = json.load(f)
    except (ValueError, RecursionError) as e:
        kind = type(e).__name__
    if kind is not None:  # raised outside the except: no decoder error rides along as context (.doc, .object)
        raise c.PolicyError(f"{bak} is not readable JSON ({kind}): left as it is")
    if not isinstance(rec, dict):
        raise c.PolicyError(f"{bak} is not a JSON object: left as it is")
    path = rec.get("path")
    # T-12934 review: the backup sits in state a sandboxed worker could once write, so it is data, not a plan: it may put
    # back only the settings file this account's Claude Code reads, and only text that is a JSON object (or nothing)
    # T-13679: the supplied value is never echoed, only its kind; a NUL byte is refused before realpath can raise on it
    try:
        real = os.path.realpath(path) if isinstance(path, str) else None
        same = real is not None and real == os.path.realpath(_settings_path())
    except (ValueError, OSError):
        same = False
    if not same:
        names = (f"a {type(path).__name__} value" if not isinstance(path, str)
                 else "a path with a NUL byte" if "\x00" in path else "another file")
        raise c.PolicyError(f"{bak} names {names}, which is not the settings file of this shell's CLAUDE_CONFIG_DIR "
                            f"({_settings_path()}): left as it is; run `sampo sandbox off --session` from the shell "
                            "that turned it on")
    prior = rec.get("prior")
    texts_ok = all(_settings_text(rec.get(k)) for k in ("before", "wrote"))
    if ("before" not in rec or not texts_ok or not isinstance(rec.get("had", False), bool)
            or not (prior is None or isinstance(prior, dict))):
        raise c.PolicyError(f"{bak} holds incomplete or invalid settings: left as it is")
    # Resolved once, here, where it was checked: the callers act on this real path, so a link swapped in after the
    # check cannot redirect the write or the removal (review of the link fix)
    rec["path"] = real
    return rec


def session_off():
    """Restore settings, preserving unrelated edits since session_on. Return None if no backup exists."""
    from sampo import core as c
    bak = _backup_path()
    if not os.path.exists(bak):
        return None
    rec = _read_session_backup(bak)
    # The backup's spelling may be a link to the settings file: _read_session_backup returns the real path it checked,
    # so off acts on the real file, as on does; the atomic write never replaces a link and removal never drops one
    path, before, wrote = rec["path"], rec["before"], rec.get("wrote")
    now, data = _read_session_settings(path)
    if now is None and before is not None:  # dropping the backup would lose the only copy of the original
        raise _settings_gone(path, bak)
    if now is not None and not (wrote and wrote.strip()):
        # T-13679. No saved write can explain a change to an existing file, even when before was absent.
        raise c.PolicyError(f"{bak} has no record of the settings written: both files left as they are")
    if wrote is not None and now == wrote:  # unchanged since on: the file as it was before on
        if before is None:
            if set(data) != {"sandbox"} or not isinstance(data["sandbox"], dict):
                raise c.PolicyError(f"{bak} cannot account for the current settings: left as they are")
            os.remove(path)
        else:
            c.write_atomic(path, before)
    elif now is not None:
        data.pop("sandbox", None)
        if rec.get("had"):
            data["sandbox"] = rec.get("prior")
        # T-13679. JSON escapes can decode to lone surrogates even in a UTF-8 backup.
        # Finish encoding before touching either file. Encoder exceptions can carry the settings text.
        kind = None
        try:
            restored = (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        except (ValueError, RecursionError) as exc:
            kind = type(exc).__name__
        if kind:
            raise c.PolicyError(f"Cannot restore the edited settings ({kind}): both files left as they are")
        c.write_atomic(path, restored)
    os.remove(bak)
    return path


def _session(settings):
    try:
        with open(settings, encoding="utf-8") as f:
            box = (json.load(f) or {}).get("sandbox") or {}
    except (OSError, ValueError, AttributeError, RecursionError):  # T-13679: nested text reads as no sandbox
        box = {}
    return bool(box.get("enabled")) if isinstance(box, dict) else False


def status():
    """[(layer, live, what it confines or why not)] for the job tier, the session tier, Landlock and docker."""
    from sampo import landlock
    ok, why = available()
    ll_ok, ll_why = landlock.available()
    on = _session(_settings_path())
    return [("job", ok, f"{why}: sampo sandbox run confines a job's writes, credential reads, network and processes"
             if ok else why),
            ("session", on, "Claude Code's sandbox confines this session's Bash commands" if on
             else "Claude Code's sandbox is off for this session's Bash commands"),
            ("landlock", ll_ok, f"{ll_why}: fm code workers write only in their run's tree" if ll_ok else ll_why),
            ("docker", bool(shutil.which("docker")), "present; used only when a job names an image (--image)"
             if shutil.which("docker") else "not installed (never needed)")]


def cmd_sandbox(args):
    from sampo import cli, serve
    if args.action in ("on", "off") and args.session:
        if args.action == "on":
            try:
                p = cli.resolve(args)
            except Exception:  # noqa: BLE001 - outside a project: GitHub and the model hosts
                p = None
            path, box = session_on(p)
            print(f"Claude Code's sandbox is on for your sessions ({path}): credential folders unreadable, "
                  f"{len(box['network']['allowedDomains'])} domains allowed, ssh git and sampo ship run outside it; "
                  "it applies from the next session. sampo sandbox off --session puts the file back.")
        else:
            path = session_off()
            print(f"Claude Code's sandbox settings are back as they were ({path})." if path
                  else "Nothing to undo: sampo sandbox on --session hasn't run here.")
        return 0
    if args.action in ("on", "off", "allow", "show"):  # T-1086: sampo run's Claude Code sandbox, a project setting
        args.domains = list(args.rest or [])
        return serve.cmd_sandbox(args)
    if args.action == "learn":
        proposals = learn(cli.resolve(args, create=False))
        if args.json:
            print(json.dumps(proposals))
        else:
            print("Recent public destinations for review. No settings changed.")
            for entry in proposals:
                print(entry)
        return 0
    if args.action == "status":
        rows = status()
        if args.json:
            print(json.dumps([{"layer": n, "live": ok, "what": w} for n, ok, w in rows]))
        else:
            for n, ok, w in rows:
                print(f"{'✓' if ok else '·'} {n}: {w}")
        return 0
    cmd = list(args.rest or [])
    if cmd[:1] == ["--"]:
        cmd = cmd[1:]
    if not cmd:
        raise cli.UsageError("sampo sandbox run -- COMMAND [ARGS...]")
    root = os.path.realpath(args.root or os.getcwd())
    try:
        allow = list(args.allow or [])
        if args.net == "allow":
            try:
                allow += serve._sandbox_domains(cli.resolve(args))
            except Exception:  # noqa: BLE001 - outside a project: the --allow hosts alone
                pass
        if args.image == BOX:
            if args.net == "allow":
                raise ValueError("an image job's network is off or on")
            return run_box(cmd, root, args.net, args.write or ())
        return run(cmd, root, writes=args.write or (), net=args.net, allow=allow, image=args.image).returncode
    except ValueError as e:
        raise cli.UsageError(f"sampo sandbox run: {e}")
    except Unavailable as e:
        print(f"sampo: not run: the job sandbox isn't available here: {e}", file=sys.stderr)
        return 3
