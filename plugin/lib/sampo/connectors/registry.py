"""T-10529 (c1 of T-10492): the connector registry. A Kind is one service's definition: its name, its actions (each marked
read, act or send) and `call(action, args, cfg, env) -> dict`, the only thing a kind implements. A Connector is one stored
instance of a kind: a name, plain config values and secret_refs, the NAMES of environment variables or secrets.env keys.
connectors.json holds names and plain values only: add refuses a value where a name belongs and a secret in the config,
so no secret value is ever written, listed or echoed. Every refusal is a ConnectorError that names what was refused."""
import fcntl
import hashlib
import json
import math
import os
import re
from dataclasses import dataclass, field

from sampo import core as c

ACCESS = ("read", "act", "send")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
REF = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,63}")
KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]{0,63}")
MAX_BYTES = 1_000_000  # a store read past this is refused, never slurped
MAX_CONNECTORS = 500
MAX_CONFIG = 50  # keys per connector
MAX_VALUE = 2000  # characters in one config string
FILE = "connectors.json"
_KINDS = {}  # kind name -> Kind
_LISTING_FAILED = {}  # T-13960: connector name -> how its last listing failed (shown text), cleared by a listing that works
_LIST = list  # the builtin: `list` below is this module's own, the interface name (list_all is the same function)


class ConnectorError(Exception):
    """A refusal: its text names what was refused (a kind, an action, a connector, a secret's name; never a value)."""


@dataclass(frozen=True)
class Action:
    """One thing a kind can do. access says how far it reaches: read (looks only), act (changes the service) or send (a
    message or request that reaches a person or another system). params names its arguments."""
    access: str
    params: tuple = ()

    def __post_init__(self):
        if self.access not in ACCESS:
            raise ConnectorError(f"an action's access is one of {', '.join(ACCESS)}, not {self.access!r}")
        object.__setattr__(self, "params", tuple(self.params))


class Kind:
    """A service definition. A subclass sets name and actions and implements call; nothing else. A dynamic kind (T-10535,
    an MCP server's tools) sets dynamic and lists its actions per connector in actions_for, so `actions` may stay empty."""
    name = ""
    actions = {}  # action name -> Action
    dynamic = False
    # Static messaging kinds opt into durable drafts. Only their outbox path calls deliver().
    send_modes = ()

    def validate_send(self, action, args):
        """Optional local value checks for a messaging kind. Must never contact a service."""

    def declared_action(self, cfg, action):
        """Local policy metadata only. A dynamic kind must declare its access without running discovery."""
        return self.actions.get(action)

    def actions_for(self, cfg, env):
        """The actions of one connector of this kind, from its plain config and its declared secrets (env)."""
        return dict(self.actions)

    def call(self, action, args, cfg, env):
        raise NotImplementedError


def register(kind):
    """Make `kind` (an instance) known by its name. A name taken by another kind is refused, so a later module cannot
    replace a kind another one defined."""
    name = getattr(kind, "name", "")
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ConnectorError(f"a kind's name is plain letters, digits and . _ -, not {name!r}"[:200])
    acts = getattr(kind, "actions", None)
    if not isinstance(acts, dict) or (not acts and not getattr(kind, "dynamic", False)) or not all(
            isinstance(k, str) and NAME.fullmatch(k) and isinstance(a, Action) for k, a in acts.items()):
        raise ConnectorError(f"kind {name!r} needs actions: a name for each Action")
    old = _KINDS.get(name)
    if old is not None and type(old) is not type(kind):
        raise ConnectorError(f"kind {name!r} is already registered")
    _KINDS[name] = kind
    return kind


def kinds():
    return dict(sorted(_KINDS.items()))


def kind(name):
    if name not in _KINDS:
        raise ConnectorError(f"unknown connector kind {_shown(name)} (kinds: {', '.join(sorted(_KINDS)) or 'none'})")
    return _KINDS[name]


def _shown(x):
    return repr(str(x))[:90]  # repr escapes control characters; the cut bounds what a refusal prints


def listing_failure(name):
    """T-13960: how the connector's last listing failed (shown text), or None when its last listing worked."""
    return _LISTING_FAILED.get(name)


@dataclass(frozen=True)
class Connector:
    name: str
    kind: str
    config: dict = field(default_factory=dict)
    secret_refs: tuple = ()

    @property
    def actions(self):
        """The kind's actions for this connector; none when the kind is not registered (a stored connector of a retired
        kind still lists), and none when a dynamic kind's server does not answer (call names that failure)."""
        return self.listed_actions(spawn=True)

    def listed_actions(self, spawn=True):
        """As `actions`. spawn=False answers a dynamic kind with none and starts no server: its server is the stored
        command, and it must not run before the connector's perms rules are read (T-10535)."""
        k = _KINDS.get(self.kind)
        if k is None or (not spawn and k.dynamic):
            return {}
        try:
            acts = dict(k.actions_for(dict(self.config), self._known_env(None)))
        except ConnectorError as e:
            _LISTING_FAILED[self.name] = _shown(e)  # T-13960: kept, so a call that finds no action can name it
            return {}
        _LISTING_FAILED.pop(self.name, None)
        return acts

    def _known_env(self, environ):
        """The declared secrets that are set. A missing one is refused by call, not here, so listing never fails on it."""
        env = {}
        for ref in self.secret_refs:
            val = _secret(ref, environ)
            if val:
                env[ref] = val
        return env

    def declared_action(self, action):
        """The access used for permission checks, with no server or secret lookup."""
        k = kind(self.kind)
        spec = k.declared_action(self.config, action) if isinstance(action, str) else None
        if spec is None:
            raise ConnectorError(f"connector {self.name!r} (kind {self.kind}) has no action {_shown(action)} "
                                 f"(actions: {', '.join(sorted(k.actions)) or 'none'})")
        return spec

    def checked_action(self, action, env):
        """Only after permission. Discovery must confirm the action with the same access."""
        declared = self.declared_action(action)
        acts = kind(self.kind).actions_for(dict(self.config), dict(env))
        if action not in acts:
            raise ConnectorError(f"connector {self.name!r} (kind {self.kind}) has no action {_shown(action)} "
                                 f"(actions: {', '.join(sorted(acts)) or 'none'})")
        if acts[action].access != declared.access:
            raise ConnectorError(f"connector {self.name!r} changed action access during discovery")
        return acts[action]

    def call(self, action, args, environ=None, *, path, actor):
        """Run one action for `actor` (role:NAME or task:T-N): refused by name when the kind or the action is unknown, when
        the connector's rules do not allow it for that actor (perms: a call no rule allows asks a person), or when a
        declared secret is missing. The kind gets a copy of the config and only the declared secrets as env, never the
        whole environment. `environ` is a mapping to read the secrets from; None reads the process environment, then the
        private secrets.env. `path` is the connectors.json the rules are read from."""
        return self._call(action, args, environ, path=path, actor=actor, delivery=False)

    def _call(self, action, args, environ, *, path, actor, delivery):
        k = kind(self.kind)
        from sampo.connectors import perms  # late: perms imports this module
        answer = perms.allowed(path, self.name, action, actor, environ, expected=self)
        if answer == "deny":
            raise ConnectorError(f"connector {self.name!r} may not {action} for {_shown(actor)}: its rules deny it "
                                 f"(sampo connect who {self.name} {action})")
        if answer != "allow":  # ask: no rule allows it, and nothing asks mid-call, so a person grants it by a rule
            raise ConnectorError(f"connector {self.name!r} may not {action} for {_shown(actor)}: no rule allows it, so a "
                                 f"person must grant it (sampo connect allow {self.name} {action} --for {_shown(actor)})")
        if not isinstance(args, dict):
            raise ConnectorError(f"the arguments of {self.name}.{action} are a mapping")
        env = {}
        for ref in self.secret_refs:
            val = _secret(ref, environ)
            if not val:
                raise ConnectorError(f"connector {self.name!r} needs the secret {ref}, and it is not set")
            env[ref] = val
        spec = self.checked_action(action, env)
        if delivery and (spec.access != "send" or not k.send_modes):
            raise ConnectorError("only a send action can deliver a held message")
        if spec.access == "send" and getattr(k, "send_modes", ()) and perms.in_lane():
            raise ConnectorError("a lane cannot deliver messages")
        invoke = k.deliver if delivery else k.call
        out = invoke(action, dict(args), dict(self.config), env)
        if not isinstance(out, dict):
            raise ConnectorError(f"kind {self.kind} answered {self.name}.{action} with a {type(out).__name__}, not a mapping")
        return out

    def to_json(self):
        return {"kind": self.kind, "config": dict(self.config), "secret_refs": [*self.secret_refs]}


def message_binding(conn, row):
    """Detect stale authorizations across edits and connector replacement. Never include secret values."""
    payload = [conn.name, conn.to_json(), row["id"], row["action"], row["actor"], row["args"]]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def delivery_confirmed(out, *, expected=None):
    """A send needs a positive receipt without a contradictory error, hold or nonterminal status."""
    if (not isinstance(out, dict) or out.get("ok", out.get("sent")) is not True
            or ("sent" in out and out["sent"] is not True and (not expected or out["sent"] != expected))
            or any(out.get(k) for k in ("draft", "held", "pending", "error", "failed", "truncated"))):
        return False
    if "status" not in out:
        return True
    status = out["status"]
    if isinstance(status, str):
        return status.strip().lower() in {"sent", "delivered", "done", "success", "ok"}
    return isinstance(status, int) and 200 <= status < 300 and status != 202


def _secret(ref, environ):
    if environ is not None:
        return str(environ.get(ref) or "").strip()
    from sampo import models
    return models.secret(ref)


def store_path(p):
    return os.path.join(p.dir, FILE)


def _load(path):
    """The stored file as it is (entries a later child extends keep their keys), {} when there is none. A file that is
    not a JSON object of connectors is refused: add would write the loss back."""
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read(MAX_BYTES + 1)
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeDecodeError) as e:
        raise ConnectorError(f"{FILE} can't be read ({e.__class__.__name__}); fix or remove {path}") from None
    if len(text) > MAX_BYTES:
        raise ConnectorError(f"{FILE} is over {MAX_BYTES} bytes; fix or remove {path}")
    try:
        data = json.loads(text)
    except ValueError:
        raise ConnectorError(f"{FILE} isn't valid JSON; fix or remove {path}") from None
    if not isinstance(data, dict) or not isinstance(data.get("connectors", {}), dict) \
            or not all(isinstance(v, dict) for v in data.get("connectors", {}).values()):
        raise ConnectorError(f"{FILE} isn't a JSON object of connectors; fix or remove {path}")
    return data


def _parse(name, entry):
    refs, conf = entry.get("secret_refs") or [], entry.get("config") or {}
    if not isinstance(refs, _LIST) or not isinstance(conf, dict) or not isinstance(entry.get("kind"), str):
        raise ConnectorError(f"connector {name!r} in {FILE} is malformed")
    return Connector(name, entry["kind"], conf, tuple(str(r) for r in refs))


def list_all(path):
    """Every stored connector, by name."""
    return [_parse(n, e) for n, e in sorted(_load(path).get("connectors", {}).items())]


def get(path, name):
    entry = _load(path).get("connectors", {}).get(name)
    if entry is None:
        raise ConnectorError(f"no connector named {_shown(name)}")
    return _parse(name, entry)


def _holds_secret(key, value):
    from sampo import secrets
    text = f"{key}: {value}"
    return bool(c.secret_kinds(text) or secrets.scan_text(f'{key} = "{value}"') or secrets.scan_text(str(value)))


def _check(name, kind_name, config, secret_refs):
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ConnectorError(f"a connector's name is 1 to 64 letters, digits and . _ -, starting with a letter or digit, "
                             f"not {_shown(name)}")
    kind(kind_name)
    if not isinstance(config, dict) or len(config) > MAX_CONFIG:
        raise ConnectorError(f"config is up to {MAX_CONFIG} KEY=VALUE pairs")
    for k, v in config.items():
        if not isinstance(k, str) or not KEY.fullmatch(k):
            raise ConnectorError(f"a config key is letters, digits and . _ -, not {_shown(k)}")
        if v is not None and not isinstance(v, (str, int, float, bool)) or isinstance(v, str) and len(v) > MAX_VALUE \
                or isinstance(v, float) and not math.isfinite(v):
            raise ConnectorError(f"config {k} is a plain value (text up to {MAX_VALUE} characters, a number, true, false or null)")
        if _holds_secret(k, v):
            raise ConnectorError(f"config {k} holds what looks like a secret: store its NAME as a secret ref (--secret NAME), "
                                 "never the value")
    if not isinstance(secret_refs, (_LIST, tuple)) or len(set(secret_refs)) != len(secret_refs) or len(secret_refs) > MAX_CONFIG:
        raise ConnectorError("secret refs are a list of distinct names")
    for ref in secret_refs:  # the value is never echoed: a pasted token reads as a refused name, nothing more
        if not isinstance(ref, str) or not REF.fullmatch(ref) or _holds_secret("name", ref):
            raise ConnectorError("a secret ref is the NAME of an environment variable or secrets.env key (like SLACK_TOKEN), "
                                 "not its value")


def lock_open(path):
    """The store's lock file, opened for an exclusive flock. A lock that cannot be opened (a read-only folder, a directory
    in its place) is a named refusal, never a bare OSError."""
    try:
        return os.open(path + ".lock", os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
    except OSError as e:
        raise ConnectorError(f"{FILE}'s lock can't be opened ({e.__class__.__name__}); fix the folder's permissions "
                             f"next to {FILE}") from None


def add(path, name, kind_name, config=None, secret_refs=()):
    """Store a new connector and return it. Refused by name: an unknown kind, a taken or bad name, a secret value where a
    name belongs. Nothing is written on a refusal."""
    config, secret_refs = dict(config or {}), tuple(secret_refs or ())
    _check(name, kind_name, config, secret_refs)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fd = lock_open(path)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)  # two adds at once each keep the other's entry
        data = _load(path)
        found = data.setdefault("connectors", {})
        if name in found:
            raise ConnectorError(f"a connector named {name!r} exists already")
        if len(found) >= MAX_CONNECTORS:
            raise ConnectorError(f"{MAX_CONNECTORS} connectors is the most one project holds")
        conn = Connector(name, kind_name, config, secret_refs)
        found[name] = conn.to_json()
        data.setdefault("schema", 1)
        c.write_atomic(path, json.dumps(data, indent=2, sort_keys=True) + "\n", mode=0o600)
    finally:
        os.close(fd)
    return conn


list = list_all  # the interface's name; after every use of the builtin
