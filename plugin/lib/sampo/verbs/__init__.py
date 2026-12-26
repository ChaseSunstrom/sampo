"""T-10731: a new verb is one file in this folder, never an edit to cli._build_parser (the top lane-to-lane conflict site:
11 of 48 conflicts were cli.py), so two lanes that each add a verb touch different files and merge clean.

A verb file declares plain literals and one function, nothing else a scanner must run:

    NAME = "dev"                       # the verb, [a-z][\\w-]*
    TIER = ("Every task", 99)          # fm help's tier title and the position in it
    HELP = "what it does"
    FN = ("sampo.new", "cmd_dev")      # the handler (module, function), imported only when the verb runs
    ALIASES = ()                       # optional: other names for it, each listed in the same tier
    def arguments(s):                  # optional: add the verb's own flags to its parser s
        s.add_argument("--once", action="store_true")

cli._build_parser calls register() once, before the tiers are sorted; it adds each declared verb through the same add()
and lazy() the hand-written ones use, so --json, -p, only= and the help tiers behave alike. A scanner that cannot import
a tree (the doctor reading a lane's, selfgate, rune) reads names(plugin): the same literals through ast, never run."""
import ast
import importlib
import importlib.util
import os
import re
from collections import namedtuple

Verb = namedtuple("Verb", "name tier help fn aliases arguments path")

_NAME = re.compile(r"[a-z][\w-]*\Z")
_STEM = re.compile(r"[a-z]\w*\.py\Z")
_MAX_FILES = 500  # a folder of more is not a verbs folder
_MAX_BYTES = 65536  # a verb file past this is not read as another tree's declaration


class VerbError(ValueError):
    """A verb file that cannot declare its verb: raised by name, so a bad file is never a silently missing verb."""


def _folders():
    """The folders whose files declare verbs (a test patches this to its own)."""
    return [os.path.dirname(os.path.abspath(__file__))]


def _files(folder, strict=True):
    """The verb files of a folder. Adversary review: a .py file whose name can't be a module (my-tool.py), a symlink, a
    file past _MAX_BYTES or a folder past _MAX_FILES entries is a VerbError, never a verb that goes missing quietly
    (the scanners, _literals, read none of those, so the parser and doctor would disagree). strict=False (names(), the
    scanners of a tree) lists only the files that can be verbs: the runtime parser is where a bad one is an error."""
    try:  # scandir: the link test is the entry's own (no stat of a verb file the task path never needs to open)
        with os.scandir(folder) as it:
            entries = sorted(it, key=lambda e: e.name)
    except OSError:
        return []
    if not strict:
        return [e.path for e in entries if _STEM.match(e.name) and not e.is_symlink()][:_MAX_FILES]  # T-11138: filter, then cap
    if len(entries) > _MAX_FILES:
        raise VerbError(f"{folder}: {len(entries)} entries, more than {_MAX_FILES}: not a verbs folder")
    out = []
    for e in entries:
        n = e.name
        if not n.endswith(".py") or n.startswith("_"):
            continue
        path = e.path
        if not _STEM.match(n):
            raise VerbError(f"{n}: a verb file's name is a module name (lower case, digits and _; NAME may hold -)")
        if e.is_symlink():
            raise VerbError(f"{n}: a verb file is a plain file, not a link")
        try:
            big = e.stat(follow_symlinks=False).st_size > _MAX_BYTES
        except OSError:
            big = False
        if big:
            raise VerbError(f"{n}: past {_MAX_BYTES} bytes, more than a verb's declaration")
        out.append(path)
    return out


def _check(where, got):
    """(name, tier, help, fn, aliases) from the literals `got` (a dict of what the file set), or a VerbError naming where."""
    name, tier, text, fn, aliases = (got.get(k) for k in ("NAME", "TIER", "HELP", "FN", "ALIASES"))
    if not isinstance(name, str) or not _NAME.match(name):
        raise VerbError(f"{where}: NAME must be a string like 'dev' (lower case, digits, - and _), not {name!r}")
    if not (isinstance(tier, (tuple, list)) and len(tier) == 2 and isinstance(tier[0], str) and tier[0]
            and isinstance(tier[1], int) and not isinstance(tier[1], bool)):
        raise VerbError(f"{where}: TIER must be (help tier title, position), e.g. ('Every task', 99), not {tier!r}")
    if not isinstance(text, str) or not text.strip():
        raise VerbError(f"{where}: HELP must be the verb's help text, not {text!r}")
    if not (isinstance(fn, (tuple, list)) and len(fn) == 2 and all(isinstance(x, str) and x for x in fn)):
        raise VerbError(f"{where}: FN must be (module, function) of the handler, not {fn!r}")
    if aliases is None:
        aliases = ()
    if not (isinstance(aliases, (tuple, list)) and all(isinstance(a, str) and _NAME.match(a) for a in aliases)):
        raise VerbError(f"{where}: ALIASES must be a list of names, not {aliases!r}")
    return name, (tier[0], tier[1]), text, (fn[0], fn[1]), tuple(aliases)


def _load(path):
    """The module at path: the repo's own folder through the import system (cached, its .pyc), any other by its path."""
    stem = os.path.basename(path)[:-3]
    if os.path.dirname(path) == os.path.dirname(os.path.abspath(__file__)):
        return importlib.import_module(f"{__name__}.{stem}")
    spec = importlib.util.spec_from_file_location(f"sampo_verbfile_{stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def declared():
    """Every verb the folders declare, as Verb tuples sorted by name. A file that does not import or declare, or a name
    (or alias) two files claim, is a VerbError: a verb never goes missing quietly."""
    out, seen = [], {}
    for folder in _folders():
        for path in _files(folder):
            base = os.path.basename(path)
            try:
                mod = _load(path)
            except (Exception, SystemExit) as e:  # a file that raises, even SystemExit, is named, not skipped
                raise VerbError(f"{base}: cannot be imported: {type(e).__name__}: {e}") from None
            name, tier, text, fn, aliases = _check(base, {k: getattr(mod, k, None) for k in
                                                          ("NAME", "TIER", "HELP", "FN", "ALIASES")})
            args = getattr(mod, "arguments", None)
            if args is not None and not callable(args):
                raise VerbError(f"{base}: arguments must be a function taking the verb's parser, not {args!r}")
            for n in (name, *aliases):
                if n in seen:
                    raise VerbError(f"{n} repeats: {seen[n]} and {base} both declare it")
                seen[n] = base
            out.append(Verb(name, tier, text, fn, aliases, args, path))
    return sorted(out, key=lambda v: v.name)


def register(add, lazy, tiered):
    """cli._build_parser's one call: add every declared verb through its own add() (the tier entry, --json, -p, only=)
    and lazy() (the handler imported when it runs), then its arguments; an alias is listed in its verb's tier."""
    have = {t[2] for t in tiered}
    for v in declared():
        for n in (v.name, *v.aliases):
            if n in have:
                raise VerbError(f"{n} repeats: {os.path.basename(v.path)} declares a verb that cli.py registers too")
            have.add(n)
        s = add(v.name, lazy(*v.fn), tier=v.tier, help=v.help, **({"aliases": list(v.aliases)} if v.aliases else {}))
        tiered.extend((v.tier[1], v.tier[0], a) for a in v.aliases)
        if v.arguments is not None:
            v.arguments(s)


def _literals(path):
    """{NAME, TIER, HELP, FN, ALIASES: the literal each is set to} of a verb file, read with ast; {} when it cannot be read."""
    try:
        if os.path.islink(path):  # T-11138: a link is never opened, whatever it points at
            return {}
        with open(path, "rb") as f:
            raw = f.read(_MAX_BYTES + 1)
        if len(raw) > _MAX_BYTES:
            return {}
        tree = ast.parse(raw)
    except (OSError, SyntaxError, ValueError, RecursionError, MemoryError):
        return {}
    return _fields(tree)


def _fields(tree):
    """The same static declaration for the current file and for historical blobs in a task diff."""
    got = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in ("NAME", "TIER", "HELP", "FN", "ALIASES"):
            try:
                got[node.targets[0].id] = ast.literal_eval(node.value)
            except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
                pass
    return got


def names(plugin):
    """{verb or alias: its help tier title} the verb files under plugin (a plugin folder: lib/sampo/verbs/) declare, read
    with ast and never imported, for the scanners that judge a tree by its files (the doctor on a lane's tree). A file
    that does not declare is left out here; declared() is where it is an error."""
    out = {}
    for path in _files(os.path.join(plugin, "lib", "sampo", "verbs"), strict=False):
        got = _literals(path)
        try:
            name, tier, _, _, aliases = _check(os.path.basename(path), dict(got, HELP=got.get("HELP") or "-",
                                                                            FN=got.get("FN") or ("-", "-")))
        except VerbError:
            continue
        for n in (name, *aliases):
            out.setdefault(n, tier[0])
    return out


def own_names():
    """names() of the plugin this module sits in."""
    here = os.path.abspath(__file__)  # plugin/lib/sampo/verbs/__init__.py
    for _ in range(4):
        here = os.path.dirname(here)
    return names(here)
