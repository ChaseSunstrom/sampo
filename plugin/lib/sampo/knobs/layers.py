"""T-10563 (k2 of T-10493): the four setting layers over the registry (T-10562).

A setting's value is read from the layers that set it, narrowest first: task, project, organization, machine; a key no
layer sets has its registry default. resolve() returns the value, the layer it came from, the default and the chain of
every layer that sets it. explain() lists every layer's value (None when unset) with the default. set() and unset()
validate first (a bad value or a bad name is refused as Refused before anything is written), then write the layer,
then append one line to state/config/log.jsonl.

Where each layer lives: machine -> state/config/machine.json, or the key's ADAPTER when one is registered (the old store
stays the source of truth); project -> state/config/project/NAME.json; task -> state/config/task/T-N.json; org ->
org_provider, whose default is the file state/config/org/NAME.json and which a Factory-backed provider replaces (k11).
A layer file holds only the keys that are set; unset removes the key, and a file left empty is removed.

T-10570: set and unset call pins.check first, so a pin refuses a write that loosens it. T-10568: every log row holds who, the
value before (old, was) and after (value), and optionally batch and undo_of (extra); a secret_ref's values are never logged
(sampo.knobs.history reads the log and undoes through set and unset). The CLI lives in knobs.cli (T-10566). Stdlib only, and no
value is ever echoed into an error from a name."""
import collections
import contextlib
import errno
import importlib
import json
import os
import re
import stat

from sampo import core
from sampo.knobs import registry

LAYERS = ("task", "project", "org", "machine")  # narrowest first: the order of precedence
DEFAULT_LAYER = "default"
MISSING = object()  # a layer that does not set the key
REG = registry.DEFAULT  # the registry keys are looked up in; a test swaps in its own
ADAPTERS = {}  # key -> an object with read(p) -> value or MISSING, write(p, value), unset(p): the machine store of that key
PROJECT_ADAPTERS = {}  # T-10564: key -> the same shape, for the project layer: p is the project's slug, the store its meta
_CATALOGUE_LOADED = [False]

_NAME = re.compile(r"^[a-z0-9][a-z0-9_.-]{0,63}$")  # lowercase only: names differing by case share a file on some disks
_TASK = re.compile(r"^T-[0-9]{1,9}$")

Resolved = collections.namedtuple("Resolved", "value layer default chain")


class Refused(ValueError):
    """A change or read the layers refuse; the message names the key, the layer or the value, and says what to do."""


class WrittenNotLogged(Refused):
    """T-10858: the change is in its layer, but its audit row is not in state/config/log.jsonl. may_be_recorded is True when
    every byte of the row was written and only a later step failed, so the row may or may not count. A plain Refused means
    nothing was written; this one tells callers (presets, history, the page) that the value is in place."""

    def __init__(self, msg, may_be_recorded=False):
        super().__init__(msg)
        self.may_be_recorded = may_be_recorded


class FileOrgProvider:
    """The default organization layer: one JSON file per organization under state/config/org/."""

    def _path(self, org):
        if not isinstance(org, str) or not _NAME.fullmatch(org):
            raise Refused("the organization name is not valid (lowercase letters, digits, _ . - ; no slash); "
                          "the value is not shown")
        return os.path.join(core.state_dir(), "config", "org", org + ".json")

    def read(self, org):
        return _read_file(self._path(org))

    def write(self, org, key, value):
        path = self._path(org)
        with _locked(path):
            data = _read_file(path)
            data[key] = value
            _write_file(path, data)

    def unset(self, org, key):
        path = self._path(org)
        with _locked(path):
            data = _read_file(path)
            data.pop(key, None)
            _write_file(path, data)

    def orgs(self):
        folder = os.path.join(core.state_dir(), "config", "org")
        if not os.path.isdir(folder):
            return []
        return sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json") and _NAME.fullmatch(f[:-5]))


org_provider = FileOrgProvider()


def _read_file(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError, RecursionError) as e:  # RecursionError: JSON nested past the interpreter's limit
        raise Refused("layer file %s cannot be read (%s): fix it or remove it" % (path, e.__class__.__name__)) from None
    if not isinstance(data, dict):
        raise Refused("layer file %s is not a JSON object: fix it or remove it" % path)
    return data


def _mkdirs(folder):
    """T-10870: a folder that cannot be made (permissions, read-only disk) is a Refused that says so, not a raw OSError."""
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as e:
        raise Refused("the settings folder %s cannot be made (%s): fix its permissions or its disk" %
                      (folder, e.__class__.__name__)) from None


def _write_file(path, data):
    if not data:
        try:
            os.remove(path)
        except FileNotFoundError:  # already gone (another session emptied it first): nothing to remove
            pass
        return
    _mkdirs(os.path.dirname(path))
    core.write_atomic(path, json.dumps(data, indent=2, sort_keys=True) + "\n")


@contextlib.contextmanager
def _locked(path):
    """An exclusive lock on path's .lock file, held across one read-modify-write: two sessions setting different keys
    in one layer file each keep the other's key (the connector registry locks its file the same way)."""
    _mkdirs(os.path.dirname(path))
    held = core.lock_wait(path + ".lock", 5.0)
    if held is None:
        raise Refused("%s is locked and cannot be written: try again" % path)
    with held:
        yield


def _config(*parts):
    return os.path.join(core.state_dir(), "config", *parts)


def _load_catalogue():
    if REG is registry.DEFAULT and not _CATALOGUE_LOADED[0]:
        for name in registry.load_catalog(REG):
            # T-10564: a catalogue module may name the stores its keys read and write (ADAPTERS, PROJECT_ADAPTERS)
            mod = importlib.import_module(registry.__package__ + "." + name)
            for table, new in ((ADAPTERS, getattr(mod, "ADAPTERS", {})), (PROJECT_ADAPTERS, getattr(mod, "PROJECT_ADAPTERS", {}))):
                for key in new:  # T-11591: a second module's adapter for a key would silently replace the first's store
                    if key in table and table[key] is not new[key]:  # the same module loaded again re-adds its own objects
                        raise registry.BadDefinition("adapter %s is registered by another module" % key)
                table.update(new)
        _CATALOGUE_LOADED[0] = True


def _knob(key):
    _load_catalogue()
    try:
        return REG.get(key)
    except KeyError:
        raise Refused("no setting named %r" % (key,)) from None


def validate(key, value):
    """The value of setting `key` cleaned by its type, or Refused (an unknown name, or a value the type refuses; the value
    is not echoed). For a writer that stores a layer itself, as the Factory's organization layer does (T-10572)."""
    _knob(key)
    try:
        return REG.validate(key, value)
    except registry.BadValue as e:
        raise Refused(str(e)) from None


def _want_name(value, what, pattern, shape):
    if value is None:
        raise Refused("this layer needs a %s (%s)" % (what, shape))
    # Scope names are used verbatim for filenames and undo. Never substitute
    # a redacted placeholder for an identifier that selects a write target.
    if not isinstance(value, str) or not pattern.fullmatch(value) or registry._looks_like_token(value):
        raise Refused("the %s name is not valid (%s); the value is not shown" % (what, shape))


def _names(p, task, org):
    """Every name that was given must be a plain name: it becomes a file name, and a path is refused."""
    if p is not None:
        _want_name(p, "project", _NAME, "lowercase letters, digits, _ . - ; no slash")
    if task is not None:
        _want_name(task, "task", _TASK, "like T-42")
    if org is not None:
        _want_name(org, "organization", _NAME, "lowercase letters, digits, _ . - ; no slash")


def _check_layer(layer, p, task, org):
    if layer not in LAYERS:
        raise Refused("no such layer: want one of %s" % ", ".join(LAYERS))
    if layer == "project":
        _want_name(p, "project", _NAME, "lowercase letters, digits, _ . - ; no slash")
    elif layer == "task":
        _want_name(task, "task", _TASK, "like T-42")
    elif layer == "org":
        _want_name(org, "organization", _NAME, "lowercase letters, digits, _ . - ; no slash")


def _stored(layer, key, p, task, org):
    """The value layer sets for key, or MISSING. A layer whose name was not given sets nothing."""
    if layer == "machine":  # one machine, so its adapter is never given a project
        if key in ADAPTERS:
            return ADAPTERS[key].read(None)
        return _read_file(_config("machine.json")).get(key, MISSING)
    if layer == "project":
        if p is None:
            return MISSING
        if key in PROJECT_ADAPTERS:
            return PROJECT_ADAPTERS[key].read(p)
        return _read_file(_config("project", p + ".json")).get(key, MISSING)
    if layer == "task":
        return _read_file(_config("task", task + ".json")).get(key, MISSING) if task is not None else MISSING
    if layer == "org":
        return org_provider.read(org).get(key, MISSING) if org is not None else MISSING
    raise Refused("no such layer")


def _chain(key, p, task, org):
    """Strict: every layer must read cleanly (set and unset validate every layer before a write)."""
    return tuple((layer, v) for layer in LAYERS for v in [_stored(layer, key, p, task, org)] if v is not MISSING)


def _settled_chain(key, p, task, org):
    """T-10870: the layers that set key, narrowest first, read down to the answer. Every layer above the narrowest set one
    must read (an unreadable one could set key), but a layer below it cannot change the value: when it cannot be read it
    is left out of the chain, and explain() still names it. With nothing set, every layer must read."""
    chain = []
    for layer in LAYERS:
        try:
            v = _stored(layer, key, p, task, org)
        except Refused:
            if not chain:
                raise
            continue  # below the answering layer: the value is settled, so this one only leaves the chain
        if v is not MISSING:
            chain.append((layer, v))
    return tuple(chain)


def resolve(key, p=None, task=None, org=None):
    """The effective value of key for this project, task and organization: the narrowest layer that sets it wins."""
    k = _knob(key)
    _names(p, task, org)
    chain = _settled_chain(key, p, task, org)
    if chain:
        layer, value = chain[0]
    else:
        value, layer = k.default, DEFAULT_LAYER
    return Resolved(value, layer, k.default, chain)


def explain(key, p=None, task=None, org=None):
    """Every layer's value for key, narrowest first, then the default: (layer, value or None, set?) rows."""
    k = _knob(key)
    _names(p, task, org)
    rows = []
    for layer in LAYERS:
        v = _stored(layer, key, p, task, org)
        rows.append((layer, None if v is MISSING else v, v is not MISSING))
    rows.append((DEFAULT_LAYER, k.default, False))
    return rows


def _log_folder():
    _mkdirs(os.path.dirname(_config("log.jsonl")))


class _MaybeRecorded(OSError):
    """T-10858: every byte of an audit row was written and a later step (the close) failed, so the row may or may not count."""


def _cut_back(fd, size, line):
    """Only roll back this writer's incomplete prefix, under the shared settings lock."""
    try:
        added = os.fstat(fd).st_size - size
        if added >= len(line):
            raise _MaybeRecorded("the complete line could be present")
        if added > 0 and os.pread(fd, added, size) == line[:added]:
            os.ftruncate(fd, size)
    except _MaybeRecorded:
        raise
    except OSError:
        pass  # Leave uncertain bytes in place. The next append checks the final byte.


def _close_log(fd, complete):
    """Close the log's descriptor. A close error after the whole row was written means the row may be recorded, so it is
    said; the complete line stays, since removing it would drop a row the writer already made. A close error after a failed
    write adds nothing to the report, so the write's error is the one raised."""
    try:
        os.close(fd)
    except OSError as e:
        err = e
    else:
        return
    if complete:
        raise _MaybeRecorded(err.errno, "the log closed with an error after the row was written")


def _log(rec):
    rec = dict(rec, at=core.now())
    line = (json.dumps(rec, sort_keys=True) + "\n").encode("utf-8")
    path = _config("log.jsonl")
    _log_folder()
    _append_line(path, line)


def _append_line(path, line):
    """Append one whole line to a private JSON-lines log, under the caller's lock (pins._locked_pins for every knobs
    log): a failed write is cut back on the same descriptor, a fragment an earlier writer left is kept on its own line,
    and a delayed close error never removes a complete line. The settings log and the pins event log both use it."""
    fd = os.open(path, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    complete = False
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise OSError("expected a private log file")
        size = info.st_size
        if size and os.pread(fd, 1, size - 1) != b"\n":
            # A killed writer or failed rollback left an unterminated line.
            # Preserve it for inspection and keep strict undo blocked on malformed history.
            line = b"\n" + line
        try:
            done = 0
            while done < len(line):
                n = os.write(fd, line[done:])
                if n <= 0:
                    raise OSError(errno.EIO, "the log took no bytes")
                done += n
        except OSError:
            _cut_back(fd, size, line)
            raise
        complete = True
    finally:
        _close_log(fd, complete)


def _check_store(layer, key, value, p):
    """Predict a store refusal for previews and undo. The writer always checks again."""
    stores = ADAPTERS if layer == "machine" else PROJECT_ADAPTERS if layer == "project" else {}
    check = getattr(stores.get(key), "check", None)
    if check is not None:
        check(p if layer == "project" else None, value)


def _write(layer, key, value, p, task, org):
    """Put value on one layer; MISSING removes the key from it (a file left empty is removed)."""
    if layer == "machine" and key in ADAPTERS:
        if value is MISSING:
            ADAPTERS[key].unset(None)
        else:
            ADAPTERS[key].write(None, value)
        return
    if layer == "org":
        if value is MISSING:
            org_provider.unset(org, key)
        else:
            org_provider.write(org, key, value)
        return
    if layer == "project" and key in PROJECT_ADAPTERS:
        if value is MISSING:
            PROJECT_ADAPTERS[key].unset(p)
        else:
            PROJECT_ADAPTERS[key].write(p, value)
        return
    if layer == "machine":
        path = _config("machine.json")
    elif layer == "project":
        path = _config("project", p + ".json")
    else:
        path = _config("task", task + ".json")
    with _locked(path):
        data = _read_file(path)
        if value is MISSING:
            data.pop(key, None)
        else:
            data[key] = value
        _write_file(path, data)


EXTRA_FIELDS = ("batch", "undo_of")  # what a caller may add to a log row: the group a change belongs to, the row it reverses


def _extra(extra):
    if not extra:
        return {}
    bad = sorted(str(k) for k in extra if k not in EXTRA_FIELDS)
    if bad:
        raise Refused("a log row may carry only %s, not %s" % (", ".join(EXTRA_FIELDS), ", ".join(bad)))
    if extra.get("batch") is not None and not isinstance(extra["batch"], str):
        raise Refused("a batch identifier must be text")
    if "undo_of" in extra and (type(extra["undo_of"]) is not int or extra["undo_of"] < 1):
        raise Refused("undo requires a positive row number")
    return dict(extra)


def _who(who):
    return who or os.environ.get("USER") or os.environ.get("LOGNAME") or "unknown"


def _log_text(value):
    """Screen audit notes, including the registry's grouped and symbol keys."""
    if not isinstance(value, str):
        return None
    if core.sensitive_output(value) or any(registry._looks_like_token(word)
                                            for word in re.findall(r"[A-Za-z0-9_+/=-]+", core.secret_text(value))):
        return "[REDACTED]"
    return value


def _loggable(knob, value):
    """T-10568: what the log may hold for a value: a secret_ref's value never (it names a secret), and nothing that no longer
    passes the key's own checks (a hand-planted token in a layer file is not copied into the log). MISSING and None log as None."""
    if value is MISSING or value is None:
        return None
    if knob.type == "secret_ref":
        return None
    try:
        return REG.validate(knob.key, value)
    except registry.BadValue:
        return None


def _log_change(knob, layer, key, old, new, p, task, org, who, why, extra):
    rec = {"layer": layer, "key": key, "value": _loggable(knob, new), "old": _loggable(knob, old),
           "was": old is not MISSING, "p": p, "task": task, "org": org,
           "who": _log_text(_who(who)), "why": _log_text(why)}
    if knob.type == "secret_ref":
        rec["secret"] = True  # the values are left out: the history cannot restore them, and says so
    try:
        _log(dict(rec, **extra))
    except (OSError, Refused) as e:  # The layer has already been written. Keep storage details private.
        maybe = isinstance(e, _MaybeRecorded)
    else:
        return
    # raised after the except block, so the OSError is not kept as the refusal's context
    if maybe:
        msg = ("the change was written; the audit row may or may not have been recorded: the %s value of %s stays in place; "
               "check state/config/log.jsonl" % (layer, key))
    else:
        msg = ("the %s value of %s was written but not logged (the audit row could not be appended): the change stays in "
               "place; check state/config/log.jsonl" % (layer, key))
    raise WrittenNotLogged(msg, may_be_recorded=maybe)


def _change_locked(layer, key, clean, p, task, org, who, why, extra):
    """Check and record the prior value under the same lock as the write."""
    from sampo.knobs import pins
    old = _stored(layer, key, p, task, org)
    if clean is MISSING and old is MISSING:
        return
    pins.check(layer, key, clean, REG, unsetting=clean is MISSING, org=org)
    _chain(key, p, task, org)
    _log_folder()
    _write(layer, key, clean, p, task, org)
    _log_change(_knob(key), layer, key, old, clean, p, task, org, who, why, extra)  # a WrittenNotLogged if the row fails


def set(layer, key, value, p=None, task=None, org=None, who=None, why=None, extra=None):  # noqa: A001
    """Validate before taking the shared settings lock. Check pins inside it."""
    from sampo.knobs import pins
    clean = validate(key, value)
    _check_layer(layer, p, task, org)
    _names(p, task, org)
    extra = _extra(extra)
    with pins._locked_pins():
        _change_locked(layer, key, clean, p, task, org, who, why, extra)
        return resolve(key, p=p, task=task, org=org)


def unset(layer, key, p=None, task=None, org=None, who=None, why=None, extra=None):
    """Removing an absent value makes no change and writes no log row."""
    from sampo.knobs import pins
    _knob(key)
    _check_layer(layer, p, task, org)
    _names(p, task, org)
    extra = _extra(extra)
    with pins._locked_pins():
        _change_locked(layer, key, MISSING, p, task, org, who, why, extra)
        return resolve(key, p=p, task=task, org=org)
