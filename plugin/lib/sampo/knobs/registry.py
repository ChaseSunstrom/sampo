"""T-10562 (k1 of T-10493): the setting registry. A Knob is one setting: a dotted key (area.name), a type (bool, int, float,
choice, list, secret_ref), a default and the one line saying what it changes. The registry registers a key once and refuses a
clashing second definition (the same definition again is a no-op, so a catalogue loaded twice is harmless). validate()
cleans a value by its type and raises BadValue naming the key, and for a choice the choices, for an int the range.

A secret_ref holds the NAME of a secret (an env var or a vault entry), never the secret: a literal that looks like a
token is refused, and the refusal never echoes it back.

Catalogue modules are cat_*.py files in this package; each defines KNOBS, a list of Knob. load_catalog() imports them in
name order, then the sibling modules in EXTRA_MODULES (bare module names in this package, nothing else), and registers
every KNOBS entry. Stdlib only; nothing here reads or writes a file of the user's."""
import builtins
import importlib
import math
import os
import pkgutil
import re
import threading

from sampo.base.text import OFF_WORDS, ON_WORDS

TYPES = ("bool", "int", "float", "choice", "list", "secret_ref", "str")  # float: a USD cap or a percent-like number (T-10564); str: T-12442 text
LIST_MAX = 200  # a list setting holds at most this many items
ITEM_MAX = 200  # and each item at most this many characters
NAME_MAX = 64  # a secret_ref name
EXTRA_MODULES = []  # sibling modules of this package, loaded after the cat_*.py ones: names only, no dots or paths

_KEY = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z0-9][a-z0-9_]*)+$")
_MODNAME = re.compile(r"^[a-z][a-z0-9_]*$")
# An uppercase environment name, or words separated as in vault keys.
# This is a syntax check. Never read the environment to validate a reference.
_SECRET_NAME = re.compile(r"[A-Z][A-Z0-9]*|[A-Za-z][A-Za-z0-9]*(?:[_.-][A-Za-z0-9]+)+")
_GROUPED_KEY = re.compile(r"[A-Za-z0-9]{4}(?:-[A-Za-z0-9]{4}){3,}")
# the shapes of credentials people paste: a vendor prefix, a JWT, a long hex or base64 run
_TOKEN_PREFIX = re.compile(r"^(sk-|sk_|pk_|rk_|whsec_|ghp_|gho_|ghu_|ghs_|ghr_|github_pat_|glpat-|xox[abprs]-|xapp-|AKIA|ASIA|AIza|"
                           r"eyJ|ya29\.|npm_|pypi-|shpat_|hf_)")
_LONG_RUN = re.compile(r"^[A-Za-z0-9]{32,}$")
# T-10869: a base64 or base64url token (with - _ + / and = padding) that no prefix above names: 32 or more characters
# (_looks_like_symbol_token then applies the letter and digit rules per symbol)
_TOKEN_SYMBOLS = re.compile(r"^[A-Za-z0-9_+/=-]{32,}$")
_SEGMENT_SPLIT = re.compile(r"[-_]")
_UUID_SHAPE = re.compile(r"^[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$")  # T-10869 r2: a UUID is a token whatever it holds


class BadValue(ValueError):
    """A value the knob's type refuses; the message names the key."""


class BadDefinition(ValueError):
    """A Knob that is itself malformed (bad key, type, doc or default)."""


class Clash(ValueError):
    """A key registered twice with different definitions."""


class CatalogError(ValueError):
    """A catalogue module that is missing, mis-named or has no KNOBS."""


def _scalar_ok(v):
    return isinstance(v, (str, int, float)) and not isinstance(v, bool)


def _looks_like_credential(s):
    if len(s) >= 20 and _TOKEN_PREFIX.match(s):  # a short "hf_token" or "npm_token" is a name, not a credential
        return True
    # a long unbroken letters-and-digits run with a digit is a key, not a name (names join words with _ - .)
    return bool(_LONG_RUN.match(s)) and any(ch.isdigit() for ch in s)


def _mixed_component(s):
    # A key can occupy one component. Keep this stricter shape check local to stored values.
    return any(len(part) >= 16 and any(ch.islower() for ch in part) and any(ch.isupper() for ch in part)
               and any(ch.isdigit() for ch in part) for part in re.split(r"[_.-]", s))


def _looks_like_symbol_token(s):
    """Check grouped keys regardless of length or digits. For other long values,
    keep the UUID, slash and mixed-run checks shared by lists and references.
    A short mixed segment such as a7b2c9d4 is common in legitimate names."""
    if _GROUPED_KEY.fullmatch(s):
        return True
    if not _TOKEN_SYMBOLS.match(s):
        return False
    if _UUID_SHAPE.match(s):
        return True
    if any(ch in "+=" for ch in s):
        return True
    if not (any(ch.isdigit() for ch in s) and any(ch.isalpha() for ch in s)):
        return False
    if "/" in s:
        return True
    return any(len(seg) >= 12 and any(ch.isdigit() for ch in seg) and any(ch.isalpha() for ch in seg)
               for seg in _SEGMENT_SPLIT.split(s))


def _looks_like_token(s):
    return _looks_like_credential(s) or _looks_like_symbol_token(s)


class Knob:
    """One setting. Immutable by convention: the registry compares definitions by their fields."""
    __slots__ = ("key", "type", "default", "doc", "area", "choices", "lo", "hi", "owner")

    def __init__(self, key, type, default, doc, area="", choices=(), lo=None, hi=None, owner=False):
        self.key = key
        self.type = type
        self.doc = doc
        self.choices = tuple(choices or ())
        self.lo = lo
        self.hi = hi
        self.area = area or (key.split(".", 1)[0] if isinstance(key, str) else "")
        self.default = default
        self.owner = bool(owner)  # T-11205: in an org only an owner sets it: it says how much runs unasked, or past which gate

    def fields(self):
        d = self.default
        return (self.key, self.type, tuple(d) if isinstance(d, list) else d, self.doc, self.area, self.choices,
                self.lo, self.hi, self.owner)

    def __eq__(self, other):
        return isinstance(other, Knob) and self.fields() == other.fields()

    def __hash__(self):
        return hash(self.fields())

    def __repr__(self):
        return "Knob(%r, %s, default=%r)" % (self.key, self.type, self.default)

    def check_definition(self):
        """Raise BadDefinition unless the key, type, doc and options are well formed; set default to its cleaned form."""
        if not isinstance(self.key, str) or not _KEY.match(self.key):
            raise BadDefinition("knob key %r: want lowercase area.name (letters, digits, _; one dot or more)" % (self.key,))
        if self.type not in TYPES:
            raise BadDefinition("knob %s: type %r is none of %s" % (self.key, self.type, ", ".join(TYPES)))
        if not isinstance(self.doc, str) or not self.doc.strip():
            raise BadDefinition("knob %s: doc (what it changes) is empty" % self.key)
        if not isinstance(self.area, str) or not self.area:
            raise BadDefinition("knob %s: area is empty" % self.key)
        if self.choices and self.type not in ("choice", "list"):
            raise BadDefinition("knob %s: choices on a %s knob" % (self.key, self.type))
        if self.type == "choice" and not self.choices:
            raise BadDefinition("knob %s: a choice knob needs choices" % self.key)
        if (self.lo is not None or self.hi is not None) and self.type not in ("int", "float"):
            raise BadDefinition("knob %s: lo/hi on a %s knob" % (self.key, self.type))
        for b in (self.lo, self.hi):
            if b is not None and (not _is_number(b) or not math.isfinite(b)):
                raise BadDefinition("knob %s: range bound %r is no number" % (self.key, b))
            if b is not None and self.type == "int" and not (isinstance(b, int) or float(b).is_integer()):
                raise BadDefinition("knob %s: range bound of an int knob must be whole" % self.key)  # T-11591: %d would show 0.5 as 0
        if self.lo is not None and self.hi is not None and self.lo > self.hi:
            raise BadDefinition("knob %s: lo %d is above hi %d" % (self.key, self.lo, self.hi))
        if not builtins.all(isinstance(c, str) and c for c in self.choices):  # all() below is the registry's
            raise BadDefinition("knob %s: choices must be non-empty strings" % self.key)
        try:
            if self.type == "secret_ref" and self.default == "":
                pass  # no secret named yet: only a default may say so
            else:
                self.default = clean(self, self.default)
        except BadValue as e:
            raise BadDefinition("default of %s" % e)


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _range_text(k):
    f = "%d" if k.type == "int" else "%g"
    if k.lo is not None and k.hi is not None:
        return (f + " to " + f) % (k.lo, k.hi)
    return (">= " + f) % k.lo if k.lo is not None else ("<= " + f) % k.hi


def _kind(value):
    """The type of a refused value, named in its place: a refusal never shows the value (T-10867)."""
    return "none" if value is None else type(value).__name__


def clean(k, value):
    """The value of knob k in its type, or BadValue naming k.key, the rule and the type of what was given (never the value)."""
    t = k.type
    if t == "bool":
        if isinstance(value, bool):
            return value
        if isinstance(value, str) and value.strip().lower() in ON_WORDS + OFF_WORDS:
            return value.strip().lower() in ON_WORDS
        raise BadValue("%s: want a bool (true, false, yes, no, on, off, 1, 0), got %s" % (k.key, _kind(value)))
    if t == "int":
        n = None
        if isinstance(value, int) and not isinstance(value, bool):
            n = value
        elif isinstance(value, str) and re.match(r"^[+-]?[0-9]{1,18}$", value.strip()):
            n = int(value.strip())
        if n is None:
            raise BadValue("%s: want a whole number, got %s" % (k.key, _kind(value)))
        if (k.lo is not None and n < k.lo) or (k.hi is not None and n > k.hi):
            raise BadValue("%s: want %s" % (k.key, _range_text(k)))
        return n
    if t == "float":
        n = None
        try:
            if _is_number(value):
                n = float(value)
            elif isinstance(value, str):
                n = float(value.strip())
        except (ValueError, OverflowError):  # a huge int is no float: a refusal, not an OverflowError
            n = None
        if n is None or not math.isfinite(n):
            raise BadValue("%s: want a finite number, got %s" % (k.key, _kind(value)))
        if (k.lo is not None and n < k.lo) or (k.hi is not None and n > k.hi):
            raise BadValue("%s: want %s" % (k.key, _range_text(k)))
        return n
    if t == "choice":
        if isinstance(value, str) and value.strip() in k.choices:
            return value.strip()
        raise BadValue("%s: want one of %s, got %s" % (k.key, ", ".join(k.choices), _kind(value)))
    if t == "list":
        if isinstance(value, str):
            items = value.split(",")
            glued = "".join(it.strip() for it in items)  # T-10869 r2: a secret split at a comma is still one secret
            if _looks_like_token(glued):
                raise BadValue("%s: a list item looks like a secret, not a name: put the secret's NAME there" % k.key)
        elif isinstance(value, (list, tuple)):
            items = list(value)
        else:
            raise BadValue("%s: want a list or a comma-separated string, got %s" % (k.key, _kind(value)))
        if len(items) > LIST_MAX * 50:  # bound the raw size before the dedupe walks it
            raise BadValue("%s: %d items, at most %d" % (k.key, len(items), LIST_MAX))
        out, seen = [], set()
        for it in items:
            if not isinstance(it, str):
                raise BadValue("%s: a list item is %s, want a string" % (k.key, _kind(it)))
            it = it.strip()
            if not it or it in seen:
                continue
            if _looks_like_token(it) or _mixed_component(it):  # a list is logged in clear
                raise BadValue("%s: a list item looks like a secret, not a name: put the secret's NAME there" % k.key)
            seen.add(it)
            if len(it) > ITEM_MAX:
                raise BadValue("%s: a list item is over %d characters" % (k.key, ITEM_MAX))
            if k.choices and it not in k.choices:
                raise BadValue("%s: a list item is none of %s" % (k.key, ", ".join(k.choices)))
            out.append(it)
        if len(out) > LIST_MAX:
            raise BadValue("%s: %d items, at most %d" % (k.key, len(out), LIST_MAX))
        return out
    if t == "str":  # T-12442: one line of text, bounded, and never a secret (a str is logged in clear, as a list is)
        if not isinstance(value, str):
            raise BadValue("%s: want a string, got %s" % (k.key, _kind(value)))
        if any(ch < " " or ch == "\x7f" for ch in value):
            raise BadValue("%s: a string holds no control characters or newlines" % k.key)
        if len(value) > ITEM_MAX:
            raise BadValue("%s: a string is over %d characters" % (k.key, ITEM_MAX))
        if _looks_like_token(value) or _mixed_component(value):
            raise BadValue("%s: a string looks like a secret: put the secret's NAME in a secret_ref knob" % k.key)
        return value
    # secret_ref: the NAME of a secret, never the secret; the refusal does not echo the value
    if not isinstance(value, str):
        raise BadValue("%s: a secret_ref is the name of a secret (a string)" % k.key)
    name = value.strip()
    if (len(name) > NAME_MAX or not _SECRET_NAME.fullmatch(name) or _looks_like_token(name) or _mixed_component(name)
            or len(name) >= 20 and name.isalnum() and any(ch.isdigit() for ch in name)
            or "." in name and any(_looks_like_token(part) for part in name.split("."))):
        raise BadValue("%s: want the NAME of a secret (uppercase env name or words joined by _ . -, up to %d characters), not "
                       "the secret itself; the value is not shown" % (k.key, NAME_MAX))
    return name


class Registry:
    def __init__(self):
        self._knobs = {}
        self._lock = threading.Lock()

    def register(self, knob):
        knob.check_definition()
        with self._lock:
            old = self._knobs.get(knob.key)
            if old is None:
                self._knobs[knob.key] = knob
                return knob
            if old == knob:
                return old
        raise Clash("knob %s is already defined (%s, default %r); a second definition (%s, default %r) clashes"
                    % (knob.key, old.type, old.default, knob.type, knob.default))

    def get(self, key):
        try:
            return self._knobs[key]
        except KeyError:
            raise KeyError("no setting %r" % (key,)) from None

    def all(self):
        with self._lock:
            return [self._knobs[k] for k in sorted(self._knobs)]

    def areas(self):
        out = {}
        for k in self.all():
            out.setdefault(k.area, []).append(k.key)
        return {a: sorted(out[a]) for a in sorted(out)}

    def validate(self, key, value):
        return clean(self.get(key), value)


DEFAULT = Registry()


def register(knob):
    return DEFAULT.register(knob)


def get(key):
    return DEFAULT.get(key)


def all():
    return DEFAULT.all()


def areas():
    return DEFAULT.areas()


def validate(key, value):
    return DEFAULT.validate(key, value)


def catalog_names():
    """The cat_*.py modules in this package, by name, sorted, then EXTRA_MODULES (each name checked)."""
    here = os.path.dirname(os.path.abspath(__file__))
    found = sorted(m.name for m in pkgutil.iter_modules([here]) if m.name.startswith("cat_"))
    for name in EXTRA_MODULES:
        if not isinstance(name, str) or not _MODNAME.match(name):
            raise CatalogError("EXTRA_MODULES entry %r: want a bare module name of this package (lowercase, no dots or "
                               "paths)" % (name,))
        if name not in found:
            found.append(name)
    return found


def load_catalog(reg=None):
    """Import every catalogue module and register its KNOBS in reg (the default registry); returns the names loaded."""
    reg = DEFAULT if reg is None else reg
    names = catalog_names()
    for name in names:
        full = __package__ + "." + name
        try:
            mod = importlib.import_module(full)
        except ModuleNotFoundError as e:
            if e.name != full:
                raise  # the module exists and failed on one of its own imports: say so
            raise CatalogError("catalogue module %s is missing from the package" % name) from None
        knobs = getattr(mod, "KNOBS", None)
        if knobs is None:
            raise CatalogError("catalogue module %s defines no KNOBS list" % name)
        for kn in knobs:
            reg.register(kn)
    return names
