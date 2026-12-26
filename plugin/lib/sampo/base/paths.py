"""Where Sampo's files live (T-11018, step 1): the plugin and rules paths, the environment mirrors, the state home and its
fallbacks, the account's own folders and the project slugs. Stdlib only (see __init__.py); the state folder itself
(state_dir, which writes a fallback) stays in core.py until the writers move.
"""
import json
import os
import re

from sampo.base.infra import gettempdir, lazy, sha1, shutil

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))  # base/ up 4: plugin/
# T-5048 (slice of T-4334): the rules file is plugin/rules/sampo.md; plugin/rules/foreman.md stays a symlink to it, so a
# reader or a user link that still says the old name resolves. Every reader takes the name from here (fmguard is stdlib
# only and keeps its own pair, which test_rules_name holds equal to these).
RULES_FILE = "sampo.md"
RULES_OLD = "foreman.md"  # the plugin symlink and the legacy name of the user's rules link
RULES_NAMES = (RULES_FILE, RULES_OLD)
# rules_path stays in core.py: its default reads PLUGIN_ROOT, which tests patch on core (a patch follows the reader)


def claude_path(env):
    """T-0990: env with ~/.local/bin (Claude Code's native install) on PATH when claude isn't on it already, so fm's
    gates, fm run and doctor find it from a shell that predates the install. FOREMAN_NATIVE_BIN overrides the folder
    (T-0992: the tests point it at nothing, so a test that replaces PATH can't reach the paid binary)."""
    local = env.get("FOREMAN_NATIVE_BIN") or os.path.join(env.get("HOME") or os.path.expanduser("~"), ".local", "bin")
    if local not in env.get("PATH", "").split(os.pathsep) and os.access(os.path.join(local, "claude"), os.X_OK) \
            and not shutil.which("claude", path=env.get("PATH")):  # T-2023: which() scans PATH only when it can matter
        env["PATH"] = local + os.pathsep + env.get("PATH", "")
    return env


def mirror_env(env):
    """T-2766: SAMPO_X is FOREMAN_X's new name and wins when both are set. Its value moves to FOREMAN_X, the name the
    code reads, and SAMPO_X leaves the environment: a child given its own FOREMAN_X (a test's scratch home, a bench)
    must get that one, not an inherited SAMPO_X that would win again in the child.
    Local-only routing is a restriction. Either name can impose it at launch."""
    for k in [k for k in env if k.startswith("SAMPO_") and len(k) > 6]:
        value = env.pop(k)
        if k == "SAMPO_LOCAL_ONLY" and env.get("FOREMAN_LOCAL_ONLY") == "1":
            continue
        env["FOREMAN_" + k[6:]] = value
    return env


def env_get(name):
    """T-6650: the value of SAMPO_X, else FOREMAN_X (None when neither is set). Once this module has loaded, mirror_env has
    moved a SAMPO_X the user set to FOREMAN_X, so a read of the SAMPO_ name alone finds nothing; a constant read takes this."""
    if not name.startswith("SAMPO_"):
        return os.environ.get(name)
    if name == "SAMPO_LOCAL_ONLY" and os.environ.get("FOREMAN_LOCAL_ONLY") == "1":
        return "1"
    return os.environ.get(name) or os.environ.get("FOREMAN_" + name[len("SAMPO_"):])


def restore_env(saved):
    """Put back the values a `{name: os.environ.get(name)}` snapshot recorded; a None value removes the name."""
    for k, v in saved.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v


def _default_home(base=None):
    """The home with no environment variable naming it: <base>/sampo or <base>/foreman (base: ~/.claude, or the folder
    given: prove names the account database's). Kept apart from foreman_home (sampo-fast mirrors that one byte for
    byte): the two must choose alike."""
    base = base or os.path.join(os.path.expanduser("~"), ".claude")
    new, old = os.path.join(base, "sampo"), os.path.join(base, "foreman")
    # T-5060: sampo's folder only once the old name is no real folder (gone, or the link the move leaves): a stray
    # mkdir of ~/.claude/sampo must not hide the real home's state and code
    return new if os.path.isdir(new) and (os.path.islink(old) or not os.path.isdir(old)) else old


def foreman_home():
    h = os.environ.get("FOREMAN_HOME")
    if h:
        return os.path.abspath(os.path.expanduser(h))
    base = os.path.join(os.path.expanduser("~"), ".claude")
    new, old = os.path.join(base, "sampo"), os.path.join(base, "foreman")
    # T-5060: sampo's folder only once the old name is no real folder (gone, or the link the move leaves): a stray
    # mkdir of ~/.claude/sampo must not hide the real home's state and code
    return new if os.path.isdir(new) and (os.path.islink(old) or not os.path.isdir(old)) else old


def state_overridden():
    """T-2282: whether the environment moves the state off the default: FOREMAN_STATE is set, or FOREMAN_HOME names a
    folder other than the default home. SAMPO_HOME and SAMPO_STATE arrive as those two: mirror_env moves them at import
    (T-2766). A consent kept in state (a trusted tree) must not be read where a session's variable points, since the
    session wrote what is there. The sandbox fallback (a marker, no variable) is not an override HERE, but the consent
    readers also fail closed under it (consent_overridden, T-5378): the fallback is a folder in /tmp that a session writes."""
    if os.environ.get("FOREMAN_STATE"):
        return True
    h = os.environ.get("FOREMAN_HOME")
    return bool(h) and os.path.realpath(os.path.expanduser(h)) != os.path.realpath(_default_home())


def users_own(path, pw):
    """Whether path is the account's: owned by this uid, not world-writable, and group-writable only when its group is
    the user's private one (gid is the account's, named for it, no other member): under umask 002 (the Fedora and RHEL
    default) a folder made without a mode is 0o775 in such a group, which no one else can enter."""
    if _private(path):
        return True
    try:
        st, own = os.stat(path), os.lstat(path)
        if own.st_uid != st.st_uid or st.st_uid != os.getuid() or st.st_mode & 0o002:
            return False
        if not st.st_mode & 0o020:  # T-5378: a group that can't write it adds nobody; its name is no test
            return True
        import grp
        g = grp.getgrgid(st.st_gid)
        return st.st_gid == pw.pw_gid and g.gr_name == pw.pw_name and not g.gr_mem
    except (ImportError, KeyError, OSError, AttributeError):
        return False


def _account():
    """(the account database's entry for this uid, its ~/.claude), or (None, None): not $HOME, which a session sets."""
    try:
        import pwd
        pw = pwd.getpwuid(os.getuid())
        return pw, os.path.join(pw.pw_dir, ".claude")
    except (ImportError, KeyError, OSError):
        return None, None


# real_state_dirs stays in core.py: it reads _account, which tests patch on core (a patch follows the reader)


def _writable(path):
    """Whether path, or its nearest existing ancestor, can be written (EROFS and permissions both count)."""
    while not os.path.exists(path):
        parent = os.path.dirname(path)
        if parent == path:
            return False
        path = parent
    return os.access(path, os.W_OK)


MIRROR = ".sampo"  # T-3342: fm sync's in-repo mirror; repos from before the rename still hold it as .foreman
MIRRORS = (MIRROR, ".foreman")
MIRROR_DIRS = tuple(d + "/" for d in MIRRORS)
NS = "sampo"  # T-2879: the plugin's name, so its namespace (/sampo:next, sampo:builder) and its id's first part
NAMESPACES = (NS, "foreman")  # the name installs had before T-2879: settings, logs and habits keep it, read for good
MARKET = "sampo"  # T-3707: the marketplace's name; an install keeps the name it was added under (T-2879-probe)
OLD_MARKET = "foreman"  # its name before: such an install has ids @foreman (the old plugin names, or sampo once the
# marketplace's renames map ran), which sampo migrate plugins moves


_STATE_MARKER = ".foreman-state.json"


def state_fallbacks():
    xdg = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state")
    tmp, uid = gettempdir(), os.getuid()  # T-5060: sampo's names first (a fallback made now), the foreman ones kept (a marker already there)
    return [os.path.join(xdg, "sampo"), os.path.join(xdg, "foreman"), os.path.join(tmp, f"sampo-state-{uid}"),
            os.path.join(tmp, f"foreman-state-{uid}")]


def _private(path):
    """Owned by this user and not writable by anyone else: /tmp is shared, and a fallback (or marker) someone else
    planted would redirect all of this user's Sampo state."""
    try:
        st, own = os.stat(path), os.lstat(path)
    except OSError:
        return False
    # T-1317: the link itself is ours too: someone else's /tmp link to one of our private dirs (~/.ssh) would pass
    return own.st_uid == st.st_uid == os.getuid() and not st.st_mode & 0o022


def _marker_default(alt):
    marker = os.path.join(alt, _STATE_MARKER)
    if not (_private(alt) and _private(marker)):
        return None
    try:
        with open(marker) as f:
            return json.load(f).get("default")
    except (OSError, ValueError, AttributeError):
        return None


SLUG_ALIASES = "slug-aliases.json"  # T-5060: under the home: {root: slug}, a root that moved and the slug it keeps
_SLUG_SHAPE = lazy(r"[a-z0-9]+(?:-[a-z0-9]+)*")  # what slug_for makes: a record can name no other (never a path)


def natural_slug(root):
    name = re.sub(r"[^a-z0-9]+", "-", os.path.basename(root.rstrip("/")).lower()).strip("-") or "root"
    return f"{name}-{sha1(root.encode()).hexdigest()[:6]}"


def _slug_aliases():
    """{root: slug} from the alias record; {} when it is missing, unreadable or not an object. Entries that aren't a
    slug's shape are dropped: the value becomes a folder name under state/projects."""
    try:
        with open(os.path.join(foreman_home(), SLUG_ALIASES), encoding="utf-8") as f:
            data = json.loads(f.read(1 << 20))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str) and len(v) <= 120
            and _SLUG_SHAPE.fullmatch(v)} if isinstance(data, dict) else {}


def slug_for(root):
    """T-5060: the project's folder name: its root's name and a hash of the root, unless the root moved here and an alias
    record (pin_slug) keeps the slug it had, so its tasks, state, units and lanes stay. Every other root hashes as ever."""
    alias = _slug_aliases().get(root.rstrip("/") or "/")
    return alias or natural_slug(root)
