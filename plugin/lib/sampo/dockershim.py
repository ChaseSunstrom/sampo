"""T-3746 (T-3747: build, rmi, copy_in for Terminal-Bench): the docker-exec tool shim. A Container is one `sampo-bench-*` container; its read, search, edit, write and run
return the same result text Smith's own tools do, so a Smith run can work inside it (bench_swe, and Terminal-Bench's
adapter). Nothing here touches a container or image that isn't ours: every name starts with PREFIX, and prune() removes
only those.

The docker binary is `docker` or $SAMPO_DOCKER (tests point it at a fake). No library is needed."""
import os
import re
import shlex
import shutil
import subprocess
import uuid

PREFIX = "sampo-bench-"
OUT_CAP = 12000      # characters of a command's output the model sees: the head and the tail of this
RUN_SECONDS = 600    # one run action; the container's `timeout` kills it, not the docker client
# the official SWE-bench images keep their Python in a conda env named testbed; other images have no such file
ACTIVATE = "[ -f /opt/miniconda3/bin/activate ] && source /opt/miniconda3/bin/activate && conda activate testbed; "
LINE_MAX, READ_LINES = 500, 200


class DockerError(Exception):
    pass


def binary():
    return os.environ.get("SAMPO_DOCKER") or os.environ.get("FOREMAN_DOCKER") or "docker"


def _encode(text):
    """T-14180: text read with surrogateescape (a file name or patch with non-UTF-8 bytes) goes back to the same bytes."""
    try:
        return text.encode("utf-8", "surrogateescape")
    except UnicodeEncodeError:
        return text.encode("utf-8", "replace")


def docker(*args, stdin=None, timeout=300, out_only=False, errors="replace"):
    """(exit code, stdout+stderr, or stdout alone with out_only). DockerError when the binary is missing or docker hangs
    past `timeout`. Output decodes with `errors`; stdin is encoded so that surrogateescape text comes back byte for byte
    (T-14180: a git listing or patch round trip keeps a non-UTF-8 file name)."""
    try:
        p = subprocess.run([binary(), *args], input=None if stdin is None else _encode(stdin), capture_output=True,
                           timeout=timeout)
    except FileNotFoundError:
        raise DockerError(f"docker is not installed here ({binary()} not found)") from None
    except subprocess.TimeoutExpired:
        raise DockerError(f"docker {args[0]} took over {timeout} s") from None
    out = (p.stdout or b"").decode("utf-8", errors)
    if out_only:
        return p.returncode, out
    return p.returncode, out + (p.stderr or b"").decode("utf-8", errors)


def unavailable():
    """Why docker can't be used (not installed, daemon down), or None."""
    try:
        code, out = docker("info", timeout=30)
    except DockerError as e:
        return str(e)
    return None if code == 0 else f"the docker daemon doesn't answer: {out.strip()[:200]}"


def free_gb(path=None):
    """Free disk in GB where docker keeps its images (/var/lib/docker when it exists, else /)."""
    path = path or ("/var/lib/docker" if os.access("/var/lib/docker", os.R_OK) else "/")
    return shutil.disk_usage(path).free / 1e9


def has_image(image):
    return docker("image", "inspect", image, timeout=60)[0] == 0


def _owner_gone(name):
    """T-13929: a container's name carries its run's pid (-p<pid>-); true when that process is this one or has exited.
    A name with no pid (made before pids were named) has no live owner to spare."""
    m = re.search(r"-p(\d+)-[0-9a-f]{6}$", name)
    if not m:
        return True
    pid = int(m.group(1))
    if pid == os.getpid():
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except PermissionError:  # alive, another user's
        return False
    return False


def prune():
    """Remove this run's sampo-bench-* containers and those of runs that have exited, and nothing else: another live
    run's containers survive (T-13929)."""
    code, out = docker("ps", "-a", "--format", "{{.Names}}", "--filter", f"name=^{PREFIX}", timeout=60)
    names = [n for n in out.split() if _owner_gone(n)] if code == 0 else []
    if names:
        docker("rm", "-f", *names, timeout=120)
    return len(names)


def _ours(tag):
    if not tag.startswith(PREFIX):
        raise ValueError(f"{tag!r}: the bench only builds and removes images named {PREFIX}*")
    return tag


def build(tag, context, timeout=1800):
    """T-3747: build image `tag` (sampo-bench-*) from a folder; DockerError when it fails or takes too long."""
    code, out = docker("build", "-t", _ours(tag), context, timeout=timeout)
    if code:
        raise DockerError(f"docker build {tag} failed ({code}): {out.strip()[-500:]}")


def rmi(tag):
    """T-3747: remove image `tag` (sampo-bench-* only); its exit code."""
    return docker("rmi", "-f", _ours(tag), timeout=120)[0]


def cap(text, n=OUT_CAP):
    return text if len(text) <= n else text[:n // 2] + f"\n… ({len(text) - n} characters left out) …\n" + text[-n // 2:]


def _timed(call):
    """(code, out) of call(): GNU timeout's 124 read as the time limit (code None), and a docker failure as code -1 with
    docker's message. The one place both exec forms map them (T-9157)."""
    try:
        code, out = call()
    except DockerError as e:
        return -1, f"docker: {e}"
    return (None, out) if code == 124 else (code, out)


class Container:
    """with Container(name, image) as c: c.edit(...) — started on enter, force-removed on exit."""

    def __init__(self, name, image, workdir="/testbed", prefix=ACTIVATE, run_seconds=RUN_SECONDS):
        if not name.startswith(PREFIX):
            name = PREFIX + name
        # T-13929: the owner's pid in the name, so prune() spares a live run's containers
        self.name = f"{name}-p{os.getpid()}-{uuid.uuid4().hex[:6]}"
        self.image, self.workdir, self.prefix = image, workdir, prefix
        self.run_seconds = run_seconds
        self.up = False

    def __enter__(self):
        code, out = docker("run", "-d", "--name", self.name, "-w", self.workdir, self.image, "sleep", "infinity",
                           timeout=120)
        if code:
            raise DockerError(f"can't start {self.image}: {out.strip()[:300]}")
        self.up = True
        return self

    def __exit__(self, *exc):
        self.stop()

    def stop(self):
        if self.up:
            docker("rm", "-f", self.name, timeout=120)
            self.up = False

    def exec(self, cmd, stdin=None, seconds=None):
        """(code, output) of `bash -c cmd` in the workdir; code None on the time limit. Not shell-quoted by us:
        the command is the model's, and it runs inside the container. A docker failure is code -1 with docker's message,
        as exec_quiet (T-9070: a None there read as the time limit)."""
        seconds = seconds or self.run_seconds
        return _timed(lambda: docker("exec", "-i", "-w", self.workdir, self.name, "timeout", "-k", "5", str(seconds),
                                     "bash", "-c", self.prefix + cmd, stdin=stdin, timeout=seconds + 30))

    def exec_quiet(self, cmd, seconds=None):
        """(code, stdout) of `bash -c cmd` in the workdir: no activation prefix, stderr dropped (T-8312), so a shell or
        docker notice never merges into a git listing or patch. Unlike exec, stderr is not returned. code None on the
        time limit; a docker failure is code -1 with docker's message (T-9070: not read as a timeout)."""
        seconds = seconds or self.run_seconds
        return _timed(lambda: self._sh(cmd, seconds=seconds))  # _sh bounds it in the container too (T-13929)

    def reap(self):
        """T-9005: kill the processes a run left in the workdir (a background loop the model started with `&` outlives
        its command: timeout reaches only the command's own group, and a normal exit kills nothing). Those whose cwd is
        the workdir or below it (T-9070: a loop started from tests/ too); never pid 1, this shell or a process above
        it. ponytail: a stray that cd'd outside the workdir survives; add a pid-tree walk."""
        # T-13929: the time limit's own `timeout` stands in the workdir too, so a reap that spared only its shell killed
        # its own wrapper (exit 247)
        script = ('own=" "; q=$$; while [ "${q:-0}" -gt 0 ]; do own="$own$q "; '
                  'q=$(sed -n "s/^PPid:[[:space:]]*//p" "/proc/$q/status" 2>/dev/null); done; '
                  'wd=' + shlex.quote(self.workdir) + '; for d in /proc/[0-9]*; do p=${d#/proc/}; '
                  '[ "$p" -gt 1 ] || continue; case "$own" in *" $p "*) continue;; esac; '
                  'c=$(readlink "$d/cwd" 2>/dev/null); '
                  'case "$c/" in "$wd"/*) kill -9 "$p" 2>/dev/null;; esac; done; true')
        # A failure raises, so the caller stops instead of resetting the files beside a live writer
        code, _ = self._sh(script, seconds=60)
        if code:
            raise DockerError(f"the workdir's processes could not be stopped (exit {code})")

    # -- the tools, result text as Smith's own
    def rel(self, path):
        """The path inside the workdir, or None when it leaves it (an absolute path elsewhere, .., Git's own files)."""
        p = path.strip()
        if p.startswith(self.workdir + "/"):
            p = p[len(self.workdir) + 1:]
        if not p or p.startswith(("/", "-")) or ".." in p.split("/") or p.split("/")[0] == ".git" or "\0" in p:
            return None
        return p

    def read(self, path, start=1, lines=READ_LINES):
        rel = self.rel(path)
        if rel is None:
            return f"refused: {path}: outside the project"
        q, start, lines = shlex.quote(rel), max(start, 1), min(max(lines, 1), 400)
        if self.exec(f"test -d {q}", seconds=30)[0] == 0:
            return cap(self.exec(f"ls -1p {q} | head -300", seconds=30)[1])
        code, out = self.exec(f"test -f {q} && sed -n '{start},{start + lines}p' {q}", seconds=30)
        if code:
            return f"refused: {path} is not a regular file"
        rows = out.split("\n")
        if rows and rows[-1] == "":
            rows.pop()
        shown = [f"{n:>5}  {row.rstrip()[:LINE_MAX]}" for n, row in enumerate(rows[:lines], start)]
        if len(rows) > lines:
            shown.append(f"… (more after line {start + lines - 1}; read on with start={start + lines})")
        return "\n".join(shown) or "(empty, or no lines there)"

    def search(self, pattern, glob=None):
        code, out = self.exec(f"git grep -n -I -E -e {shlex.quote(pattern)} -- {shlex.quote(glob or '.')} | head -80",
                              seconds=60)
        return "no match" if not out.strip() else "\n".join(row[:LINE_MAX] for row in out.splitlines())

    def _sh(self, script, seconds=60):
        """(exit code, stdout) of `bash -c script` in the workdir, no activation prefix and stderr dropped: the
        shell's and docker's notices are not file text (T-3775, T-6686). DockerError when docker fails. T-13929: the
        script is bounded inside the container too (GNU timeout, so a hung read can't outlive its host limit);
        seconds is a str in the shell, not an int: int(0.5) is 0, which timeout reads as no limit at all (T-9070)."""
        wrapped = f"timeout -k 5 {seconds} bash -c {shlex.quote(script)}"
        # surrogateescape: a listing or file text keeps its non-UTF-8 bytes, so it reads back to the same file (T-14180)
        return docker("exec", "-w", self.workdir, self.name, "bash", "-c", wrapped, timeout=seconds + 30, out_only=True,
                      errors="surrogateescape")

    def fetch(self, rel):
        """The file's text, or None when it can't be read: missing, or docker failed (T-3775)."""
        q = shlex.quote(rel)
        try:
            code, out = self._sh(f"test -f {q} && cat {q} 2>/dev/null")
        except DockerError:
            return None
        return out if code == 0 else None

    def exists(self, rel):
        """True when the path is there, or when docker can't say (a file we can't see may still be there, T-3775)."""
        try:
            code, _ = self._sh(f"test -e {shlex.quote(rel)}", seconds=30)
        except DockerError:
            return True
        return code == 0

    def store(self, rel, text):
        d = os.path.dirname(rel)
        code, out = self.exec((f"mkdir -p {shlex.quote(d)} && " if d else "") + f"cat > {shlex.quote(rel)}",
                              stdin=text, seconds=60)
        return code == 0, out

    def copy_in(self, src, dest):
        """T-3747: docker cp a host file or folder to `dest` in the container; OSError when it fails."""
        code, out = docker("cp", src, f"{self.name}:{dest}", timeout=120)
        if code:
            raise OSError(f"copy to {dest}: {out.strip()[-200:]}")

    def edit(self, path, old, new):
        from sampo import smith
        rel = self.rel(path)
        if rel is None:
            return f"refused: {path}: outside the project"
        have = self.fetch(rel)
        if have is None:
            return f"refused: {path} is not a file here"
        if not old:
            return "refused: old is empty; write replaces a whole file"
        mark = smith.elided(new, have)
        if mark:
            return f"refused: the new text elides code ({mark!r}): give the whole text it stands for; nothing changed"
        n = have.count(old)
        if n != 1:
            return (f"refused: old matches {'nowhere' if not n else f'{n} places'} exactly: " + (
                "copy it from a read, whitespace included" if not n else "include more lines around it")
                + ("; it matches once if whitespace is evened out: copy the lines exactly"
                   if isinstance(smith.near_anchor(have, old), tuple) else ""))
        ok, out = self.store(rel, have.replace(old, new, 1))
        return "edited" if ok else f"error: {out.strip()[:300]}"

    def write(self, path, content):
        from sampo import smith
        rel = self.rel(path)
        if rel is None:
            return f"refused: {path}: outside the project"
        have = self.fetch(rel)
        if have is None:
            if self.exists(rel):  # a file that's there but can't be read: a rewrite could truncate it (T-3860)
                return f"refused: {path} exists but could not be read; nothing changed"
            have = ""
        mark = smith.elided(content, have)
        if mark:
            return f"refused: the content elides code ({mark!r}): write the whole file; nothing changed"
        ok, out = self.store(rel, content)
        return f"wrote {path} ({len(content)} characters)" if ok else f"error: {out.strip()[:300]}"

    def run(self, cmd):
        code, out = self.exec(cmd)
        return (f"timed out after {self.run_seconds} s" if code is None else f"exit {code}") + \
            (f"\n{cap(out)}" if out else "")
