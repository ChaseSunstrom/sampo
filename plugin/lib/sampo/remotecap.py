"""T-8900: a per-remote concurrency cap on Sampo's network calls. Several pushes, fetches or gh calls to one host at once
trip its rate limits, and the concurrency is many separate processes (lane pilots, the runner, ship, fleet claims), so
the cap is a counting semaphore shared across processes: N flock files per host in <state>/remote-cap/, one per slot. A
caller holds a slot only around the one subprocess it runs (never across another lock or a nested call), so a nested
call can't deadlock at cap 1; the kernel drops a flock when its process exits, so a killed holder frees its slot.

The key is the remote's host, lower-cased with credentials, port and path removed (ssh, scp-style and https forms of one
forge share a budget; api.github.com and ssh.github.com are github.com); a file:// URL and a local path key by their own
absolute path. Only the network subcommands (push, fetch, pull, ls-remote, clone) take a slot; local git takes none.
SAMPO_REMOTE_CAP sets the cap per host (default 2; 0, off or no switches it off; at most 64). The wait is bounded
(WAIT_MAX, and never past the caller's own timeout): past it the call proceeds without a slot and one line goes to
<state>/remote-cap.log, so a stuck holder can't hang a run. A FOREMAN_NO_NET run takes no slot. No retry or backoff on a
rate-limit answer: this caps concurrency only. A process with a different cap sees the same slot files: a lower cap
uses the first slots only, so mixed caps are never stricter than the larger one."""
import contextlib
import fcntl
import hashlib
import os
import random
import re
import subprocess
import time

CAP_DEFAULT = 2
CAP_MAX = 64
WAIT_MAX = 60.0  # the longest a call waits for a slot before it proceeds without one
NETWORK = ("push", "fetch", "pull", "ls-remote", "clone")  # the git subcommands that talk to a remote
LOG_MAX = 64 * 1024
# options of the network subcommands that take their value as the next word (so it isn't read as the remote)
_VALUE_OPTS = frozenset(("-o", "--push-option", "--server-option", "--receive-pack", "--exec", "--upload-pack", "--depth",
                         "--deepen", "--shallow-since", "--shallow-exclude", "-j", "--jobs", "--refmap", "-b", "--branch",
                         "--origin", "-c", "--config", "--reference", "--template", "--filter", "--separate-git-dir",
                         "--negotiation-tip", "--strategy", "-s", "-X", "--strategy-option"))
_FORGE = {"api.github.com": "github.com", "ssh.github.com": "github.com", "www.github.com": "github.com"}
_SCHEME = re.compile(r"([A-Za-z][A-Za-z0-9+.-]*)://(.*)", re.S)
_SCP = re.compile(r"(?:[^@/:\s]+@)?([^/:\s]+):(?!//)")  # [user@]host:path, the colon before any slash


def cap():
    """Slots per host: SAMPO_REMOTE_CAP, default 2; 0 means off (also off, no, false, none and a negative number);
    anything unreadable is the default."""
    # sampo.core's mirror_env moves a SAMPO_ name the user set to its FOREMAN_ twin on import: read both
    raw = os.environ.get("SAMPO_REMOTE_CAP", os.environ.get("FOREMAN_REMOTE_CAP"))
    if raw is None:
        return CAP_DEFAULT
    s = raw.strip().lower()
    if s in ("off", "no", "false", "none"):
        return 0
    try:
        return max(0, min(int(s), CAP_MAX))
    except ValueError:
        return CAP_DEFAULT


def _path(p, root=None):
    return os.path.abspath(os.path.join(root, p) if root and not os.path.isabs(p) else p)


def _host(authority):
    """The lower-case host of a URL's authority: userinfo (a credential) and port gone, a forge's aliases one name."""
    a = authority.rsplit("@", 1)[-1].strip()
    h = a[:a.find("]") + 1] if a.startswith("[") and "]" in a else a.split(":", 1)[0]
    h = h.lower().rstrip(".")
    return _FORGE.get(h, h)


def host_of(target, root=None):
    """The key of a remote given as a URL or a path (a configured remote's name is resolved by git_host first)."""
    t = str(target).strip()
    m = _SCHEME.fullmatch(t)
    if m:
        scheme, rest = m.groups()
        if scheme.lower() == "file":
            from urllib.parse import unquote
            return _path(unquote(rest[rest.find("/"):] if "/" in rest else rest), root)  # file://localhost/x is /x
        return _host(rest.split("/", 1)[0])
    if t.startswith(("/", ".", "~")) or "/" in t.split(":", 1)[0]:
        return _path(t, root)
    s = _SCP.match(t)
    if s:
        return _host(s.group(1))
    return _host(t)  # a bare host (github.com), or a remote name that git did not know: its own name


def _resolve(where, name):
    """A configured remote's push URL (git applies insteadOf), or the word itself when git does not know it."""
    if "://" in name or name.startswith(("/", ".", "~")):
        return name
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        r = subprocess.run(["git", "-C", where, "remote", "get-url", "--push", "--", name], capture_output=True, text=True,
                           errors="replace", timeout=5, env=env, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return name
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else name


def _target(argv):
    """The remote word of a network subcommand's argv (after the subcommand), or None when none is named."""
    skip = after = False
    for a in argv:
        a = str(a)
        if skip:
            skip = False
        elif after:
            return a
        elif a == "--":
            after = True
        elif a.startswith("--repo="):
            return a[7:]
        elif a.startswith("-"):
            skip = a in _VALUE_OPTS
        else:
            return a
    return None


def git_host(where, argv):
    """The host key a git call's network subcommand talks to, or None for any other command. `argv` starts at the
    subcommand; `where` is the directory git runs in (a remote name is looked up there). No remote named is origin."""
    argv = [str(a) for a in argv]
    if not argv or argv[0] not in NETWORK:
        return None
    try:
        t = _target(argv[1:])
        if argv[0] == "clone":
            return host_of(t, where) if t else None  # the argument is the URL itself
        return host_of(_resolve(where, t or "origin"), where)
    except (ValueError, TypeError):  # a word that can't be a path: no key, no cap, the call itself runs and fails as it would
        return None


def gh_host():
    """The forge host a gh call talks to: GH_HOST when set, else github.com."""
    return host_of(os.environ["GH_HOST"]) if os.environ.get("GH_HOST", "").strip() else "github.com"


def slot_dir():
    from sampo import core as c
    d = os.path.join(c.state_dir(), "remote-cap")
    os.makedirs(d, mode=0o700, exist_ok=True)
    return d


def _note(host, why):
    """One line in <state>/remote-cap.log (reset once past LOG_MAX); never raises, never holds a credential (a host)."""
    try:
        from sampo import core as c
        p = os.path.join(c.state_dir(), "remote-cap.log")
        try:
            mode = "w" if os.path.getsize(p) > LOG_MAX else "a"
        except OSError:
            mode = "a"
        safe = "".join(ch if ch.isprintable() else "?" for ch in str(host))[:200]
        with open(p, mode, encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} pid {os.getpid()} {safe}: {why}\n")
    except Exception:  # a log line must never fail the call it describes
        pass


def _acquire(host, n, wait):
    """The held slot's descriptor, or None after the bound (or when the slots can't be used): the call proceeds."""
    try:
        d = slot_dir()
    except OSError as e:
        _note(host, f"no slot folder, proceeding without a slot ({type(e).__name__})")
        return None
    key = hashlib.sha256(str(host).encode("utf-8", "replace")).hexdigest()[:20]
    end, delay = time.monotonic() + wait, 0.02
    while True:
        for i in range(n):
            try:
                fd = os.open(os.path.join(d, f"{key}.{i}"), os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o600)
            except OSError as e:
                _note(host, f"slot file unusable, proceeding without a slot ({type(e).__name__})")
                return None
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fd
            except BlockingIOError:
                os.close(fd)  # held by another caller: try the next slot
            except OSError as e:  # no flock here (a network folder): the cap can't be kept, so don't wait for it
                os.close(fd)
                _note(host, f"flock unavailable, proceeding without a slot ({type(e).__name__})")
                return None
        left = end - time.monotonic()
        if left <= 0:
            _note(host, f"waited {wait:g} s for one of {n} slots, proceeding without one")
            return None
        time.sleep(min(left, delay * (1 + random.random())))
        delay = min(delay * 1.5, 0.25)


@contextlib.contextmanager
def slot(host, wait=None):
    """Hold one of the host's slots around the body; yields True when held, False when the call proceeds without one (no
    host, the cap off, a FOREMAN_NO_NET run, the wait past its bound, an unusable slot folder). `wait` is the caller's own
    timeout in seconds: the wait never passes it or WAIT_MAX."""
    n = cap()
    if not host or n <= 0 or os.environ.get("FOREMAN_NO_NET"):
        yield False
        return
    bound = WAIT_MAX if wait is None else max(0.0, min(float(wait), WAIT_MAX))
    fd = _acquire(host, n, bound)
    try:
        yield fd is not None
    finally:
        if fd is not None:
            os.close(fd)  # closing drops the flock
