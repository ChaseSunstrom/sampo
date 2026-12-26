"""T-5378: the check the consent-patching fixtures (fm_trusting.py, hook_trusting.py) make before they patch anything.

Those fixtures make core.consent_overridden answer False for the whole process, so any consent a state holds is read as
the user's. That is only safe for a test's own scratch home. The harness (helpers.mark_harness, called by helpers.fm and
helpers.hook) writes a marker beside the home it made: a file in the home's parent that this uid owns. T-10002: its text
is no longer only this tree's helpers.py path -- it names the process that wrote it (that pid, that pid's /proc start
time), and the marker binds to the writer itself: mark_harness holds the file open, and the guard accepts only while the
pid it names still lives with the start time it had AND holds an open descriptor on that file (read through
/proc/<pid>/fd, which a same-uid reader can). So a marker forged beside a planted home -- even one naming a live pid
and a true start time, both world-readable -- a live marker copied into another file, and a finished run's marker
replayed after its harness died, all refuse. A fixture run by hand against a planted state has no such marker and
refuses. There is no environment variable that skips the check, and the user's own default home is refused whatever
stands beside it. The residual line: a same-uid process that rewrites the marker in place keeps its inode, and with it
the writer's held descriptor -- but such a process can already write the test's own state, code and tmp folders, so the
guard's line is hand runs, forgeries, copies and replays, not an attacker of the writer's own uid. The binding reads
/proc (Linux): on a host without it no marker is ever accepted, which is the safe side of the failure.
"""
import os
import re

MARKER = ".sampo-test-harness"


def proc_start(pid):
    """T-10002: the start time of process `pid` in clock ticks since boot (field 22 of /proc/<pid>/stat), or None when
    the pid does not exist or its stat cannot be read. comm may hold spaces and parentheses, so the fields are read
    after the last ')'."""
    try:
        with open(f"/proc/{int(pid)}/stat", "rb") as f:
            data = f.read()
    except (OSError, ValueError):
        return None
    rest = data[data.rfind(b")") + 2:].split()
    try:
        return int(rest[19])  # state is field 3, so field 22 sits at index 19 past it
    except (IndexError, ValueError):
        return None


def holds_open(pid, path):
    """T-10002: True when the process `pid` holds an open descriptor on the file at `path`: /proc/<pid>/fd links name
    it. A descriptor whose file was since unlinked reads "<path> (deleted)" and does not count, so a marker replaced by
    a forged file refuses even while the writer lives. False when the pid's descriptors cannot be read (it is gone, or
    another uid's), which is the safe side. T-13474: a Landlock-confined reader can't read another process's fd links
    on this kernel (readlink is refused), so holds_lock answers for it: the flock the writer holds on the same file."""
    real = os.path.realpath(path)
    try:
        fds = os.listdir(f"/proc/{int(pid)}/fd")
    except (OSError, ValueError):
        return holds_lock(pid, real)
    refused = False  # a confined reader's readlink is refused: only then does the flock answer for the descriptor
    for fd in fds:
        try:
            target = os.readlink(f"/proc/{int(pid)}/fd/{fd}")
        except OSError:
            refused = True
            continue
        if not target.endswith(" (deleted)") and os.path.realpath(target) == real:
            return True
    # review (T-13477, adversary): every link was readable and none named the file, so the flock must not answer: a
    # hard link of a live writer's marker shares its inode and would pass the lock's device-and-inode match
    return holds_lock(pid, real) if refused else False


def holds_lock(pid, path):
    """T-13474: True when the process `pid` holds a flock on the file at `path`, read from /proc/locks, which any process
    may read (a confined one included). mark_harness takes a shared flock on each marker it holds, so the lock names
    the writer exactly as its descriptor does: a file the writer never locked, or a lock another pid holds, is refused."""
    try:
        st = os.stat(os.path.realpath(path))
        with open("/proc/locks", encoding="utf-8") as f:
            rows = f.read().splitlines()
    except (OSError, ValueError):
        return False
    want = (os.major(st.st_dev), os.minor(st.st_dev), st.st_ino)
    for row in rows:
        parts = row.split()  # "1: FLOCK  ADVISORY  READ <pid> <maj:min:inode> 0 EOF"; a waiter's row reads "1: -> FLOCK"
        if len(parts) < 6 or parts[1] != "FLOCK" or parts[4] != str(int(pid)):
            continue
        try:
            maj, mnr, ino = parts[5].split(":")  # the device in hex, the inode in decimal
            if (int(maj, 16), int(mnr, 16), int(ino)) == want:
                return True
        except ValueError:
            continue
    return False


def marker_text(tests_dir):
    """What the harness writes: the real path of the helpers.py of the tree the fixture belongs to, plus the writing
    process's identity (T-10002): its pid and that pid's /proc start time. The text is public -- what binds the marker
    is the file the writer holds open (helpers.mark_harness keeps it open), which refusal checks through /proc."""
    return (f"sampo test harness: {os.path.realpath(os.path.join(tests_dir, 'helpers.py'))}"
            f" pid={os.getpid()} start={proc_start(os.getpid())}")


def refusal(home, default_home, tests_dir):
    """"" when home is a scratch home the harness marked, else the sentence that says why the fixture won't run."""
    why = "this fixture belongs to the test harness (plugin/tests/helpers.py) and runs only against a home it made"
    if not home:
        return f"{why}: FOREMAN_HOME is not set"
    real = os.path.realpath(os.path.expanduser(home))
    if real == os.path.realpath(default_home):
        return f"{why}: {home} is your own home"
    path = os.path.join(os.path.dirname(real), MARKER)
    try:
        st = os.lstat(path)
        if not os.path.isfile(path) or os.path.islink(path) or st.st_uid != os.getuid():
            return f"{why}: {path} is not the harness's own file"
        if st.st_nlink != 1:  # a hard link of the harness's marker shares its inode: any second name is a copy, refused
            return f"{why}: {path} has more than one name, so it is a copy and not the harness's own file"
        with open(path, encoding="utf-8") as f:
            text = f.read(4096)
    except OSError:
        return f"{why}: {home} has no marker beside it"
    # T-10002: the text is this tree's prefix plus the writer's identity, and that identity is a process still living
    # with the start time the marker names AND holding the marker file open: a forged, copied or replayed file fails
    # here, not at a constant compare (the pid and start time are world-readable; the held descriptor is not)
    want = "sampo test harness: " + os.path.realpath(os.path.join(tests_dir, 'helpers.py'))
    m = re.fullmatch(r" pid=(\d+) start=(\d+)", text[len(want):]) if text.startswith(want) else None
    if not m:
        return f"{why}: the marker beside {home} is not this tree's"
    start = proc_start(int(m.group(1)))
    if start is None:
        return f"{why}: the marker beside {home} names a process that is not running"
    if start != int(m.group(2)):
        return f"{why}: the marker beside {home} names a process whose start time has changed"
    if not holds_open(int(m.group(1)), path):
        return f"{why}: the marker beside {home} names a process that holds no open file where it stands"
    return ""


def check(plugin):
    """Exit with the refusal, when there is one; the fixtures call this first, before any import of core's state."""
    import sys
    sys.path.insert(0, os.path.join(plugin, "lib"))
    from sampo import core
    # the account's own default home, not $HOME's: a test moves HOME to a scratch folder (test_migrate) and must still
    # be able to run its own scratch home beside that marker
    why = refusal(os.environ.get("FOREMAN_HOME"), core._default_home(core._account()[1]), os.path.join(plugin, "tests"))
    if why:
        sys.stderr.write(f"refusing to run: {why}\n")
        sys.exit(2)
