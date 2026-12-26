"""Sampo Factory deployment targets (T-10517): the docker, compose and systemd runners, and the agent's deploy hook.

A runner plans the exact command lines for build, deploy, rollback and logs (plan) and runs them (run). Every value
is checked before a command is planned, and commands are argv lists, never a shell. The agent hook (agent_tick)
pulls this machine's queued jobs from the hub, runs each one and posts the result back; a job whose journal entry
cannot be written is not run, and a result the hub did not take is posted again later, never re-run. The hub owns the
queue and decides which machine a job belongs to."""
import collections
import contextlib
import errno
import ipaddress
import json
import logging
import os
import re
import stat
import subprocess
import tempfile
import time
from urllib.parse import quote

from sampo import dockershim
from sampo.base.paths import env_get

try:
    import fcntl
except ImportError:   # not POSIX: no journal lock (see _tick_lock)
    fcntl = None

log = logging.getLogger("sampo.factory.targets")
KINDS = ("docker", "compose", "systemd")
OPS = ("build", "deploy", "rollback", "logs")
SYSTEM_DIRS = ("/usr/local/bin", "/usr/bin", "/bin")   # where systemctl and journalctl are looked for: never PATH
CHILD_PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
JOURNAL_NAME = "factory-targets.json"
JOURNAL_KEEP = 200          # job ids the journal remembers; the oldest go first (the hub reissues recent jobs only)
DEFAULT_SINCE = "1h"
OUTPUT_TAIL = 8000          # characters of command output kept in a result (and posted)
LOG_LINES = 500             # lines read by a logs job, so a chatty container cannot fill memory
RUN_SECONDS = 600           # one command; build gets BUILD_SECONDS
BUILD_SECONDS = 1800
JOBS_PATH = "/api/v1/agent/deploy-jobs"
MAX_JOBS = 8                # jobs run per tick; the rest wait for the next one
TICK_SECONDS = 600          # no new job starts after this much of a tick; the rest wait for the next one
SETTLE_SECONDS = 5          # a new container must still be running this long after it starts (no crash loop passes)
LABEL = "sampo.target"      # the label every container a docker deploy starts carries, valued with the target's name
ENV_FILE = "@env-file"      # the plan's placeholder for the --env-file path run() writes (0600), so no value reaches argv

# tolerate: a failure here does not stop the plan. on_fail: steps run when this one fails and does not tolerate it
# (a rename that must put the old container back under its name; the side container's removal). expect: a check on
# (code, output) that must hold, tolerate or not. settle: seconds to wait before the step runs. file_env: env values
# the step gets through a 0600 --env-file (its argv holds ENV_FILE in their place). refuse: the message a failed expect
# adds to the output. quiet: a check whose own output is not reported when the command itself worked. before: a check made
# right before the command, which fails the step by a ValueError. whole: once begun it has its own full limit: cut
# short by the deadline, nobody would know whether it was done. finish: the work is done and this only clears up after it
# or records it, so it runs past the deadline too, as an undo does. A deadline fails a tolerated step as well, so each
# step from the first one with something to undo names its on_fail.
Step = collections.namedtuple("Step", "argv env tolerate on_fail expect settle file_env refuse quiet before whole finish",
                              defaults=((), None, 0, None, None, False, None, False, False))
Result = collections.namedtuple("Result", "ok code output")

_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
_PORT = re.compile(r"(?:(?:\d{1,3}\.){3}\d{1,3}:)?\d{1,5}(?::\d{1,5})?(?:/(?:tcp|udp))?")
_ENV_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,127}")
_VOLUME = re.compile(r"(?:/[\w./@+-]+|[A-Za-z0-9][A-Za-z0-9._-]{0,127}):/[\w./@+-]+(?::(?:ro|rw))?")
_UNIT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._@-]{0,127}\.(service|timer|socket)")
_IMAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/:@-]{0,255}")
_TAG = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
_SINCE = re.compile(r"(\d{1,6}[smhd]|\d{4}-\d{2}-\d{2}[T ][0-9:.+Z -]{1,40})")
_DAYS = re.compile(r"(\d{1,6})d")
_RELATIVE = re.compile(r"\d{1,6}[smh]")
_JOB_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_UNJOURNALED = {}   # (journal path, job id) -> the settled entry of a job whose journal write failed after it ran


def _value(spec, key, pattern, what):
    v = spec.get(key)
    if not isinstance(v, str) or not pattern.fullmatch(v):
        raise ValueError(f"{what} {key} is not allowed: {v!r}")
    return v


def _path(spec, key):
    v = spec.get(key)
    if not isinstance(v, str) or not os.path.isabs(v) or "\x00" in v:
        raise ValueError(f"{key} must be an absolute path: {v!r}")
    return v


def _since(since):
    since = DEFAULT_SINCE if since is None else since
    if not isinstance(since, str) or not _SINCE.fullmatch(since):
        raise ValueError(f"since is not allowed: {since!r}")
    d = _DAYS.fullmatch(since)
    if d:   # docker's and journalctl's --since take hours, not days: 2d is 48h
        return f"{int(d.group(1)) * 24}h"
    return since


class Runner:
    kind = None

    def __init__(self, bins):
        self.bins = bins

    def plan(self, op, spec, since=None):
        """The steps for `op` on `spec`, in order. Raises ValueError for a bad op or value; runs nothing."""
        if op not in OPS:
            raise ValueError(f"unknown op {op!r}")
        if not isinstance(spec, dict):
            raise ValueError("spec must be an object")
        if op == "logs":
            since = _since(since)
        return self._plan(op, spec, since)

    def run(self, op, spec, since=None, deadline=None):
        """Run the plan. Each step's timeout is its own limit or the time left before `deadline` (a monotonic instant the
        tick set), whichever is less. A step that fails (not tolerated, or its expect does not hold) stops the plan and
        runs its on_fail steps. Env values are written to one 0600 env file, removed when the plan ends."""
        steps = self.plan(op, spec, since)   # ValueError here: nothing has run yet
        limit = BUILD_SECONDS if op == "build" else RUN_SECONDS
        outputs, env_path = [], None
        try:
            for step in steps:
                if step.settle:
                    left = None if deadline is None else deadline - time.monotonic()
                    time.sleep(step.settle if left is None else max(0.0, min(step.settle, left)))
                timeout = limit if deadline is None else min(limit, deadline - time.monotonic())
                if step.finish or (step.whole and timeout > 0):
                    timeout = limit
                why = "the tick's time is spent: this step was not run" if timeout <= 0 else _held_back(step)
                if not why and step.file_env is not None and not env_path:
                    try:
                        env_path = _env_file(step.file_env)
                    except (OSError, ValueError) as e:  # a failed step, not an exception: what the plan undoes is still undone
                        why = f"the env file cannot be written: {getattr(e, 'strerror', None) or type(e).__name__}"  # never a value
                if why:
                    code, out, failed = None, why + "\n", True
                else:
                    bare = Step([env_path if a == ENV_FILE and step.file_env is not None else a for a in step.argv],
                                step.env, step.tolerate)
                    code, out = _execute(bare, timeout)
                    failed = code != 0 and not step.tolerate
                refused = False
                if not failed and step.expect is not None:
                    refused = failed = not step.expect(code, out)
                if not (step.quiet and code == 0):
                    outputs.append(out)
                if refused and step.refuse:  # the refusal in words, not only the raw inspect text
                    outputs.append(step.refuse + "\n")
                if failed:
                    for undo in step.on_fail:
                        outputs.append(_execute(undo, RUN_SECONDS)[1])
                    return Result(False, code or 1, _tail(_secret_masked("".join(outputs))))
            return Result(True, 0, _tail(_secret_masked("".join(outputs))))
        finally:
            if env_path:
                with contextlib.suppress(OSError):
                    os.remove(env_path)

    def build(self, spec):
        return self.run("build", spec)

    def deploy(self, spec):
        return self.run("deploy", spec)

    def rollback(self, spec):
        return self.run("rollback", spec)

    def logs(self, spec, since=None):
        return self.run("logs", spec, since=since)


def _held_back(step):
    """Why the step's own last check refuses it, else None."""
    try:
        if step.before is not None:
            step.before()
    except ValueError as e:
        return str(e)
    return None


def _items(spec, key):
    v = spec.get(key)
    if v is None:
        return []
    if not isinstance(v, list):
        raise ValueError(f"{key} must be a list: {v!r}")
    return v


def _port_ok(p):
    parts = p.split("/")[0].split(":")
    if len(parts) == 3:   # host IP, host port, container port
        try:
            ipaddress.IPv4Address(parts[0])
        except ValueError:
            return False
        parts = parts[1:]
    return all(1 <= int(x) <= 65535 for x in parts)


def _docker_extras(spec):
    """The optional ports, env and volumes of a docker spec: (`docker run` flags, the env dict, the bind mounts as {the path
    given: the folder it is}). Each value is checked against its form first. Env values never reach argv: run() writes them
    to a 0600 --env-file. A bind mount is passed as the folder its path resolved to, so docker follows no link of it."""
    binds = {}
    flags = []
    for p in _items(spec, "ports"):
        if not isinstance(p, str) or not _PORT.fullmatch(p) or not _port_ok(p):
            raise ValueError(f"ports is not allowed: {p!r}")
        flags += ["-p", p]
    env = spec.get("env")
    if env is not None and not isinstance(env, dict):
        raise ValueError(f"env must be an object: {env!r}")
    for k, v in (env or {}).items():
        # a newline would start a second variable in the env file, so it is refused with the NUL; half a surrogate pair
        # is no text, and the file could not be written
        if not isinstance(k, str) or not _ENV_NAME.fullmatch(k) or not isinstance(v, str) \
                or any(c in "\x00\r\n" or "\ud800" <= c <= "\udfff" for c in v):
            raise ValueError(f"env is not allowed: {k!r}")
    for vol in _items(spec, "volumes"):
        if not isinstance(vol, str) or not _VOLUME.fullmatch(vol):
            raise ValueError(f"volumes is not allowed: {vol!r}")
        real = _bind_ok(vol)
        if real is not None:
            src, rest = vol.split(":", 1)
            binds[src], vol = real, f"{real}:{rest}"
            if not _VOLUME.fullmatch(vol):
                raise ValueError(f"volumes is not allowed: {vol!r}")
        flags += ["-v", vol]
    return flags, dict(env or {}), binds


def _owned_by(name, image):
    """The check on the container called `name` before a deploy touches it: absent ("No such"), or carrying this target's
    label, or a container from before the label that runs one of `image` (a string, or the set of images a deploy may
    name: adopted, since Sampo started it under this name). Any other container is refused. The inspect format is
    '<label>|<image>'; docker prints an absent label as an empty string (a Go template index on a missing map key)."""
    images = {image} if isinstance(image, str) else set(image)

    def check(code, out):
        if code != 0:
            return "No such" in out
        label, _, running = out.strip().partition("|")
        return label == name or (label in ("", "<no value>") and running in images)
    return check


def _still(binds):
    """The check right before `docker run`: each bind path is still the folder it was when the plan was checked. Steps ran
    in between, and what they started may have put a link in its place."""
    def check():
        for src, real in binds.items():
            if _bind_ok(src + ":") != real:
                raise ValueError(f"volumes is not allowed: {src} is not the folder it was when this job was checked")
    return check


def _no_writer_above(binds):
    """The check on what the running Sampo containers mount (`docker ps`, one line of sources each): none holds a folder that
    lies above one of these. Such a container can swap a folder on the way for a link while docker mounts it, and no check
    made before the mount would see that. The same folder is no danger: a container can't replace the root of its mount."""
    def check(code, out):
        held = [m.strip().rstrip("/") for line in out.splitlines() for m in line.split(",") if m.strip().startswith("/")]
        return code == 0 and not any(real.startswith(m + "/") for real in binds.values() for m in held)
    return check


def _bind_ok(vol):
    """A bind mount's host path is under a folder this machine lists (SAMPO_FACTORY_BIND_ROOTS, empty by default), has
    no '..' part, and is not the docker socket: a job placed on the hub must not reach the host through its volumes.
    A named volume has no host path and passes (None). Returns the folder the path is, links followed."""
    src = vol.split(":", 1)[0]
    if not src.startswith("/"):
        return None
    real = os.path.realpath(src)
    if ".." in src.split("/") or os.path.basename(src) == "docker.sock" or os.path.basename(real) == "docker.sock":
        raise ValueError(f"volumes is not allowed: {vol!r} (a '..' part, or the docker socket)")
    roots = [os.path.realpath(r) for r in (env_get("SAMPO_FACTORY_BIND_ROOTS") or "").split(os.pathsep)
             if r.startswith("/")]
    if not any(real == r or real.startswith(r.rstrip("/") + "/") for r in roots):
        raise ValueError(f"volumes is not allowed: {vol!r} (its host path is not under a folder this machine lists in "
                         "SAMPO_FACTORY_BIND_ROOTS)")
    return real


def _env_file(values):
    """Write `values` as an env file that only this user can read: returns its path. The caller removes it. A write that
    fails leaves none: nobody else has its path, and it holds secrets."""
    fd, path = tempfile.mkstemp(prefix="sampo-env-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write("".join(f"{k}={v}\n" for k, v in values.items()))
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(path)
        raise
    return path


class DockerRunner(Runner):
    """One container named after the target. Deploy starts the new one under a side name, moves the old one aside,
    renames the new one into place and removes the old one. If that rename fails, the old one is put back."""
    kind = "docker"

    def _plan(self, op, spec, since):
        docker = self.bins["docker"]
        name = _value(spec, "name", _NAME, "container name")
        if op == "build":
            image, context = _value(spec, "image", _IMAGE, "image"), _path(spec, "context")
            if context not in allowed_docker()["build"]:
                raise ValueError(f'{context} is not a folder a Factory job may build on this machine: its owner adds it to '
                                 f'{docker_path()} as {{"build": ["{context}"]}}')
            return [Step([docker, "build", "-t", image, context], {}, False)]
        if op == "logs":
            # the label alone: an unlabelled container is adopted by the image a deploy names, and the hub names that image
            return [Step([docker, "inspect", "--format", '{{index .Config.Labels "%s"}}' % LABEL, name], {}, True,
                         expect=lambda code, out: _owned_by(name, set())(code, out.strip() + "|"), quiet=True,
                         refuse=f"container {name} was not started by Sampo: its logs are not the hub's to read"),
                    Step([docker, "logs", "--tail", str(LOG_LINES), "--since", since, name], {}, False)]
        image_key = "image" if op == "deploy" else "previous_image"
        image = _value(spec, image_key, _IMAGE, "image")
        if name.endswith(("-next", "-prev")):  # the side names below would be this container's own name
            raise ValueError(f"container name {name!r} is reserved for the side containers of a deploy")
        flags, env, binds = _docker_extras(spec)
        # the new container starts under a side name; the old one moves aside only once the new one has started and
        # has stayed up for SETTLE_SECONDS
        nxt, prev = name + "-next", name + "-prev"
        fmt = '{{index .Config.Labels "%s"}}|{{.Config.Image}}' % LABEL
        images = {v for v in (spec.get("image"), spec.get("previous_image")) if isinstance(v, str)}
        drop_next = Step([docker, "rm", "-f", nxt], {}, True)
        run = [docker, "run", "-d", "--label", f"{LABEL}={name}", "--name", nxt, "--restart", "unless-stopped"]
        if env:
            run += ["--env-file", ENV_FILE]
        run += flags + [image]

        def start(undo):
            above = Step([docker, "ps", "--no-trunc", "--filter", f"label={LABEL}", "--format", "{{.Mounts}}"], {}, True, undo,
                         expect=_no_writer_above(binds), quiet=True,
                         refuse="volumes is not allowed: a running Sampo container mounts a folder above this one, and could put a "
                                f"link in its place. If it is {name} itself, which still runs while the new one starts, stop it first, or "
                                "mount the upper folder alone")
            go = Step(run, {}, False, on_fail=undo, file_env=env or None, before=_still(binds) if binds else None)
            return [above, go] if binds else [go]

        # the side names are checked like the main one: a container of another name is never removed (its label says so)
        owned = [Step([docker, "inspect", "--format", fmt, nxt], {}, True, expect=_owned_by(name, set()),
                      refuse=f"container {nxt} was not started by Sampo for {name}; remove or rename it"),
                 Step([docker, "inspect", "--format", fmt, prev], {}, True, expect=_owned_by(name, set()),
                      refuse=f"container {prev} was not started by Sampo for {name}; remove or rename it")]
        head = [Step([docker, "inspect", "--format", fmt, name], {}, True, expect=_owned_by(name, images),
                     refuse=f"container {name} was not started by Sampo; remove or rename it")] + owned
        if not any(":" in p.split("/")[0] for p in _items(spec, "ports")):
            restore = (Step([docker, "rename", prev, name], {}, True), drop_next)
            return head + [
                drop_next,
                *start((drop_next,)),
                Step([docker, "inspect", "--format", "{{.State.Running}}", nxt], {}, False, on_fail=(drop_next,),
                     expect=lambda code, out: out.strip() == "true", settle=SETTLE_SECONDS),
                Step([docker, "rm", "-f", prev], {}, True, on_fail=(drop_next,)),      # a backup an earlier run left behind
                Step([docker, "rename", name, prev], {}, True, on_fail=(drop_next,)),  # no old container: nothing to move aside
                Step([docker, "rename", nxt, name], {}, False, restore, whole=True),
                Step([docker, "rm", "-f", prev], {}, True, finish=True),  # the new one is in place: the old one goes
            ]
        # a host port is held by the old container until it stops: it stops and moves aside before the new one starts,
        # and a failure from there puts it back (the new one is dropped first, so the port is free for it)
        back = (drop_next, Step([docker, "rename", prev, name], {}, True), Step([docker, "start", name], {}, True))
        return head + [
            drop_next,
            Step([docker, "rm", "-f", prev], {}, True),      # a backup an earlier run left behind
            Step([docker, "stop", name], {}, True),          # no old container: nothing to stop
            Step([docker, "rename", name, prev], {}, True, on_fail=back),  # no old container: nothing to move aside
            *start(back),
            Step([docker, "inspect", "--format", "{{.State.Running}}", nxt], {}, False, on_fail=back,
                 expect=lambda code, out: out.strip() == "true", settle=SETTLE_SECONDS),
            Step([docker, "rename", nxt, name], {}, False, on_fail=back, whole=True),
            Step([docker, "rm", "-f", prev], {}, True, finish=True),  # the new one is in place: the old one goes
        ]


class ComposeRunner(Runner):
    """A compose project on this machine, listed with its file in allowed_docker(): any other project or file is refused,
    for every op. The image tag reaches the compose file as SAMPO_IMAGE_TAG."""
    kind = "compose"

    def _plan(self, op, spec, since):
        project, path = _value(spec, "project", _NAME, "project"), _path(spec, "file")
        if allowed_docker()["compose"].get(project) != path:
            raise ValueError(f'compose project {project} with {path} is not one a Factory job may touch on this machine: its '
                             f'owner adds it to {docker_path()} as {{"compose": {{"{project}": "{path}"}}}}')
        base = [self.bins["docker"], "compose", "-p", project, "-f", path]
        if op == "build":
            return [Step(base + ["build"], {"SAMPO_IMAGE_TAG": _value(spec, "tag", _TAG, "tag")}, False)]
        if op == "logs":
            args = base + ["logs", "--no-color", "--tail", str(LOG_LINES), "--since", since]
            if spec.get("service") is not None:
                args.append(_value(spec, "service", _NAME, "service"))
            return [Step(args, {}, False)]
        tag_key = "tag" if op == "deploy" else "previous_tag"
        tag = _value(spec, tag_key, _TAG, "tag")
        return [Step(base + ["up", "-d", "--remove-orphans"], {"SAMPO_IMAGE_TAG": tag}, False)]


UNITS_NAME = "factory-units.json"   # T-14211: the units a Factory job may restart here, kept on the machine by its owner
_RELEASE = re.compile(r"releases/" + _TAG.pattern)


def units_path():
    from sampo import core
    return os.path.join(core.state_dir(), UNITS_NAME)


def _abs(v):
    return isinstance(v, str) and os.path.isabs(v) and "\0" not in v


def _open_owned(path, flags):
    """An opener for a file that says what this machine allows. O_NONBLOCK: a pipe in its place must not hold the tick up."""
    try:
        fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError as e:
        if e.errno == errno.ELOOP:
            raise ValueError("it is a link: put the file itself there") from None
        raise
    st = os.fstat(fd)
    why = ("it is no file" if not stat.S_ISREG(st.st_mode) else "it belongs to another user" if st.st_uid not in (os.geteuid(), 0)
           else "others may write it: chmod 600 it" if st.st_mode & 0o022 else None)
    if why:
        os.close(fd)
        raise ValueError(why)
    return fd


def _owner_list(path, what):
    """The JSON object of one of the machine's own lists. No file: an empty one, so nothing is allowed. ValueError when it
    can't be read, is no object, or is not its owner's alone to write (a link, another user's file, a file that others may
    write): no job runs on a list that is not known."""
    try:
        with open(path, encoding="utf-8", opener=_open_owned) as f:
            got = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError) as e:
        raise ValueError(f"the list of {what} can't be read ({path}): {e}") from None
    if not isinstance(got, dict):
        raise ValueError(f"the list of {what} is not an object: {path}")
    return got


def allowed_units():
    """T-14211: {unit: its release folder, or None} from the machine's own file. The hub names a job's unit, so without a
    list kept here a hub (or whoever holds its owner token) could restart sshd. No file: no unit. An unreadable one or a
    bad row raises ValueError."""
    path = units_path()
    got = _owner_list(path, "units a job may restart")
    if not all(_UNIT.fullmatch(k) and (v is None or _abs(v)) for k, v in got.items()):
        raise ValueError(f'{path} must be {{"app.service": null, or "/the/release/folder"}}')
    return got


DOCKER_NAME = "factory-docker.json"   # the compose projects and build folders a Factory job may name here, kept by the owner


def docker_path():
    from sampo import core
    return os.path.join(core.state_dir(), DOCKER_NAME)


def allowed_docker():
    """{"compose": {project: its file}, "build": [folder]} from the machine's own file, as allowed_units() is. A compose file
    can mount any folder of the host and a build runs what its folder says, so a hub that could name one it did not put
    there would go around SAMPO_FACTORY_BIND_ROOTS. A path counts only when it is written as it is here. No file: none."""
    path = docker_path()
    got = {"compose": {}, "build": [], **_owner_list(path, "compose projects and build folders of this machine")}
    if set(got) != {"compose", "build"} or not isinstance(got["compose"], dict) or not isinstance(got["build"], list) \
            or not all(_NAME.fullmatch(k) and _abs(v) for k, v in got["compose"].items()) or not all(map(_abs, got["build"])):
        raise ValueError(f'{path} must be {{"compose": {{"project": "/the/compose.yaml"}}, "build": ["/the/folder"]}}')
    return got


def _release(root, name):
    """The release a link of the release folder points at ("releases/TAG"), None when there is no link."""
    try:
        to = os.readlink(os.path.join(root, name))
    except FileNotFoundError:
        return None
    except OSError as e:
        raise ValueError(f"{os.path.join(root, name)} is not a link to a release ({e.strerror})") from None
    if not _RELEASE.fullmatch(to):
        raise ValueError(f"{os.path.join(root, name)} must point into releases/, not at {to!r}")
    return to


class SystemdRunner(Runner):
    """A unit on this machine, named in allowed_units(): any other is refused. There is no build step. With a release folder
    (FOLDER/releases/TAG, the unit runs from FOLDER/current), deploy points current at the tag's release, restarts the unit
    and keeps the release it ran before as FOLDER/previous; a unit that is not active after the settle goes back at once.
    Rollback swaps the two. Without a folder deploy only restarts the unit, and a rollback is refused: it would restart the
    same release and report success."""
    kind = "systemd"

    def _point(self, root, name, to):
        """Point a link of the release folder at a release in one rename: a reader sees the old or the new one, never none."""
        new = os.path.join(root, f".{name}.new")
        return (Step([system_bin("ln"), "-sfn", to, new], {}, False),
                Step([system_bin("mv"), "-Tf", new, os.path.join(root, name)], {}, False))

    def _switch(self, op, spec, unit, root):
        now, before = _release(root, "current"), _release(root, "previous")
        if op == "deploy":
            to = "releases/" + _value(spec, "tag", _TAG, "tag")
        elif before is None:
            raise ValueError(f"no staged previous release of {unit} in {root}: nothing to roll back to")
        else:
            to = before
        if not os.path.isdir(os.path.join(root, to)):
            raise ValueError(f"release {to} is not staged in {root}")
        systemctl = self.bins["systemctl"]
        restart = Step([systemctl, "restart", unit], {}, False)
        back = tuple(s._replace(tolerate=True) for s in (*self._point(root, "current", now), restart)) if now and now != to else ()
        return [Step([systemctl, "daemon-reload"], {}, False), *self._point(root, "current", to),
                restart._replace(on_fail=back),
                Step([systemctl, "is-active", unit], {}, True, on_fail=back, expect=lambda code, out: code == 0 and out.split()[:1] == ["active"],
                     settle=SETTLE_SECONDS, refuse=f"{unit} is not active on {to}" + (f": back on {now}" if back else "")),
                *(s._replace(finish=True) for s in (self._point(root, "previous", now) if now and now != to else ()))]

    def _plan(self, op, spec, since):
        unit = _value(spec, "unit", _UNIT, "unit")
        if op == "build":
            raise ValueError("systemd has no build step: a build job is refused, not reported as done")
        units = allowed_units()
        if unit not in units:
            raise ValueError(f'{unit} is not a unit a Factory job may restart or read on this machine: its owner adds it to '
                             f'{units_path()} as {{"{unit}": null}} or with its release folder')
        if op == "logs":  # past the owner's list: a unit's journal is no more the hub's to name than its restart
            flag = f"--since=-{since}" if _RELATIVE.fullmatch(since) else f"--since={since}"
            return [Step([self.bins["journalctl"], "-u", unit, flag, "--no-pager", "-n", str(LOG_LINES)], {}, False)]
        if units[unit]:
            return self._switch(op, spec, unit, units[unit])
        if op == "rollback":
            # a restart of the same release would report success and roll nothing back
            raise ValueError(f"systemd rollback needs a staged previous release: give {unit} its release folder in {units_path()}")
        systemctl = self.bins["systemctl"]
        return [Step([systemctl, "daemon-reload"], {}, False),
                Step([systemctl, "restart", unit], {}, False)]


RUNNERS = {"docker": DockerRunner, "compose": ComposeRunner, "systemd": SystemdRunner}


def system_bin(name, dirs=None):
    """The absolute path of a system binary, resolved once from `dirs` (default SYSTEM_DIRS: never PATH, unless the
    caller passes the agent's own PATH dirs). Not found: the path it would have in the first directory, so the run
    fails as 'not installed here' rather than finding something else."""
    for d in (SYSTEM_DIRS if dirs is None else dirs):
        p = os.path.join(d, name)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return os.path.join(SYSTEM_DIRS[0], name)


def _default_bins(kind):
    if kind in ("docker", "compose"):
        b = dockershim.binary()   # SAMPO_DOCKER, or docker
        if "/" in b:   # a path, absolute or relative: used as given (a relative one is resolved here, once)
            return {"docker": os.path.abspath(b)}
        # a bare name: the system dirs first, then the agent's own PATH, where dockershim has always found docker
        path_dirs = [os.path.abspath(d) for d in os.environ.get("PATH", "").split(os.pathsep) if d]   # "" would be the cwd
        return {"docker": system_bin(b, (*SYSTEM_DIRS, *path_dirs))}
    return {"systemctl": system_bin("systemctl"), "journalctl": system_bin("journalctl")}


def runner_for(kind, bins=None):
    """The runner for a target kind. `bins` maps binary names to paths (tests pass fakes); by default docker
    follows SAMPO_DOCKER and systemd uses the system binaries (system_bin)."""
    if not isinstance(kind, str) or kind not in RUNNERS:
        raise ValueError(f"unknown target kind {kind!r}")
    return RUNNERS[kind](_default_bins(kind) if bins is None else bins)


def _child_env(extra):
    """The environment a child command gets: the agent's own, without its SAMPO_ and FOREMAN_ names (the enrollment
    token among them) and without any name that reads as a secret, with a fixed PATH, then the step's own names."""
    from sampo import core
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("SAMPO_", "FOREMAN_")) and not core.secret_name(k, valued=True)}
    env["PATH"] = CHILD_PATH
    env.update(extra)
    return env


def _execute(step, timeout):
    env = _child_env(step.env)
    try:
        p = subprocess.run(list(step.argv), capture_output=True, text=True, errors="replace", timeout=timeout,
                           env=env, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        return 127, f"{step.argv[0]} is not installed here\n"
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout} s\n"
    except OSError as e:   # e.g. a binary that is not executable: a failed result, not an exception
        return 126, f"{step.argv[0]} cannot run: {e.strerror}\n"
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def _tail(text):
    return text[-OUTPUT_TAIL:]


def _secret_masked(text):
    """Output and messages leave the machine through the secret redaction (core.redact): DB_PASSWORD=…, tokens and keys
    are masked, as in every other Sampo output."""
    from sampo import core
    return core.redact(text)


def run_job(job, deadline=None):
    """One queued job as a result body. ValueError when the job is not one this agent can run. deadline: the monotonic
    instant the tick must end by, which caps every step's timeout."""
    op, kind, spec = job.get("op"), job.get("kind"), job.get("spec")
    if kind == "sampo":  # an order (T-12761): the machine's own list says which ones it takes
        from sampo.factory import orders
        res = orders.run(job, deadline)
        if res.ok is None:  # it runs on: orders.agent_tick posts how it ended
            return {"started": True, "output": _secret_masked(res.output)}
        return {"ok": res.ok, "code": res.code, "output": _secret_masked(res.output)}
    if kind == "target":  # a step of a deployment (T-12211): the hub names one of this machine's own targets, and a ref
        from sampo.factory import deploy_jobs
        res = deploy_jobs.run(job, deadline)
        return {"ok": res.ok, "code": res.code, "output": _secret_masked(res.output)}
    if op not in OPS:
        raise ValueError(f"unknown op {op!r}")
    runner = runner_for(kind)
    res = runner.run(op, spec, since=job.get("since"), deadline=deadline)
    return {"ok": res.ok, "code": res.code, "output": _secret_masked(res.output)}


def default_journal_path():
    from sampo import core
    return os.path.join(core.state_dir(), JOURNAL_NAME)


def _load_journal(path):
    """The journal: {"jobs": {job id: entry}, "applied": {target key: newest deploy seq run}}. A missing file is empty;
    one that cannot be read or parsed raises, so no job runs on a journal that is not known."""
    try:
        with open(path) as f:
            j = json.load(f)
    except FileNotFoundError:
        return {"jobs": {}, "applied": {}}
    if not isinstance(j, dict) or not isinstance(j.get("jobs"), dict) or not isinstance(j.get("applied"), dict) \
            or not all(isinstance(ent, dict) for ent in j["jobs"].values()) \
            or not all(isinstance(seq, int) and not isinstance(seq, bool) for seq in j["applied"].values()):
        raise ValueError("the deploy journal does not hold what it should")
    return j


@contextlib.contextmanager
def _tick_lock(path):
    """flock on a sidecar of the journal: two sessions on one machine can tick at once, and each would read the journal
    before the other saved it and run the same deploy twice. One holds the lock and ticks; the other is told it is not
    held (False) and skips its tick. Without fcntl (not POSIX) there is no lock and the tick always runs."""
    if fcntl is None:
        yield True
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    from sampo import core
    with open(path + ".lock", "a", opener=core.lock_opener) as handle:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        try:
            yield True
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _save_journal(path, j):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".targets-", suffix=".tmp")   # mkstemp makes it 0600
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(j, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def _record(path, j, job_id, entry):
    j["jobs"][job_id] = entry
    while len(j["jobs"]) > JOURNAL_KEEP:
        del j["jobs"][next(iter(j["jobs"]))]
    _save_journal(path, j)


def _target_key(kind, spec):
    """The identity of the thing a job changes: a deploy and a rollback of one container, project or unit share it.
    A compose project is its name alone (docker compose -p finds its containers by name, whatever file made them)."""
    ident = {"docker": ("name",), "compose": ("project",), "systemd": ("unit",), "target": ("target",)}.get(kind, ())
    spec = spec if isinstance(spec, dict) else {}
    return json.dumps([kind] + [spec.get(k) for k in ident])


def _refusal(job, j):
    """Why a job must not run, or None. A rollback runs only when its seq (the hub's job sequence) is not older than
    the newest deploy of its target that this machine has run: a stale rollback can't undo a newer deploy."""
    if job.get("op") != "rollback":
        return None
    seq = job.get("seq")
    if not isinstance(seq, int) or isinstance(seq, bool):
        return "refused: a rollback needs its job sequence (seq) to be ordered against the deploys"
    applied = j["applied"].get(_target_key(job.get("kind"), job.get("spec")))
    if isinstance(applied, int) and seq < applied:
        return f"refused: rollback seq {seq} is older than the applied deploy seq {applied}"
    return None


def _run_body(job, deadline=None):
    try:
        return run_job(job, deadline)
    except ValueError as e:
        return {"ok": False, "code": None, "output": _tail(_secret_masked(str(e)))}


def _post_result(client, job_id, body):
    """True when the hub has the result (a 2xx, even with a reply it could not read), or has refused it for good (a 4xx
    other than 401, 408 and 429: posting it again cannot change that, and it must not hold up every later job). False
    when it should be posted again."""
    try:
        client.post(f"{JOBS_PATH}/{quote(job_id, safe='')}/result", body)
    except (OSError, ValueError) as e:
        status = getattr(e, "status", None)
        if isinstance(status, int) and 200 <= status < 300:   # the hub answered a reply it could not read: it has it
            log.warning("factory targets: the hub answered the result of job %s with a reply it could not read (HTTP %s)",
                        job_id, status)
            return True
        if isinstance(status, int) and 400 <= status < 500 and status not in (401, 408, 429):
            log.warning("factory targets: the hub refused the result of job %s (HTTP %s): not posted again",
                        job_id, status)
            return True
        return False
    return True


def _flush(client, j, path):
    """Settle the journal before pulling: a job the last tick started and did not finish was cut short, so it is
    reported failed and never run again; every result not yet posted is posted. False when the hub refused one."""
    for job_id, ent in list(j["jobs"].items()):
        if ent.get("state") == "started":
            # a job that ran but whose result the journal could not take has its true result in _UNJOURNALED
            from sampo.factory import orders
            ent = _UNJOURNALED.get((path, job_id)) or {"state": "done", "posted": False, "body": orders.going_on(job_id) or {
                "ok": False, "code": None, "output": "interrupted before its result was recorded: not run again"}}
            _record(path, j, job_id, ent)
            _UNJOURNALED.pop((path, job_id), None)
        if ent.get("state") == "done" and not ent.get("posted"):
            if not _post_result(client, job_id, ent["body"]):
                return False
            ent["posted"] = True
            _save_journal(path, j)
    return True


def _tick_jobs(client, path):
    j = _load_journal(path)
    if not _flush(client, j, path):
        return
    try:
        got = client.post(JOBS_PATH, {})
    except (OSError, ValueError):   # a hub outage or refusal (agent.HubError is an OSError): this tick ends quietly
        return
    jobs = got.get("jobs") if isinstance(got, dict) else None
    if not isinstance(jobs, list):
        return
    started = time.monotonic()
    for job in jobs[:MAX_JOBS]:
        if time.monotonic() - started >= TICK_SECONDS:
            return
        if not isinstance(job, dict):
            continue
        job_id = job.get("id")
        if not isinstance(job_id, str) or not _JOB_ID.fullmatch(job_id):
            continue
        ent = j["jobs"].get(job_id)
        if ent is None:
            # the job is journaled as started before it runs: if that save fails, nothing has run
            why = _refusal(job, j)
            if why is None:
                if job.get("op") == "deploy" and isinstance(job.get("seq"), int) and not isinstance(job.get("seq"), bool):
                    key = _target_key(job.get("kind"), job.get("spec"))
                    j["applied"][key] = max(job["seq"], j["applied"].get(key, job["seq"]))
                _record(path, j, job_id, {"state": "started"})
                body = _run_body(job, started + TICK_SECONDS)
            else:
                body = {"ok": False, "code": None, "output": why}
            ent = {"state": "done", "posted": False, "body": body}
            try:
                _record(path, j, job_id, ent)
            except OSError as e:
                # the job has already run and its result is in hand: post it now so the hub gets the true outcome.
                # The journal keeps 'started', so a later tick may report it interrupted (not run again).
                log.warning("factory targets: the result of job %s could not be journaled (%s): posted now", job_id, e)
                # ponytail: kept in memory until the journal takes it; a restart in that window reports the job interrupted
                _UNJOURNALED[(path, job_id)] = {"state": "done", "posted": _post_result(client, job_id, body), "body": body}
                return
        # a job already journaled is not run again: its stored result is posted again, in case the hub lost it
        if not _post_result(client, job_id, ent["body"]):
            return
        ent["posted"] = True
        _save_journal(path, j)


def agent_tick(client, snapshot, journal_path=None):
    """The deploy hook, called by the agent every tick. client is agent.Client: its one verb is post(path, body), so
    the job pull is a POST to JOBS_PATH (as collab's inbox pull is). The snapshot is not needed: the hub sends only
    this machine's jobs. A job is journaled as started before it runs and its result is journaled before it is posted,
    so a job runs at most once here: a result the hub did not take is posted again (never re-run), a job cut short by
    a crash is reported failed, and a job whose journal cannot be written does not run. A rollback older than the
    newest deploy of its target is refused (see _refusal). No job starts once TICK_SECONDS of the tick are spent.
    Never raises: a hub outage ends the tick quietly; an unreadable journal ends it with a log line."""
    path = journal_path or default_journal_path()
    try:
        with _tick_lock(path) as held:
            if held:
                _tick_jobs(client, path)
            else:
                log.info("factory targets: another session is running the deploy tick on this machine: skipped")
    except (OSError, ValueError) as e:   # a journal that cannot be read: no job runs, and the operator is told why
        log.warning("factory targets: the deploy journal cannot be used, so no job runs this tick: %s", e)
        return
