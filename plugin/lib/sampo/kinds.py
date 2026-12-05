"""T-10542 (child of T-10491): the kinds of work that are not a code change. One table, `KINDS`, holds each kind's tag, its
done-when, its verify command, whether its result reaches outside the repo (`outward`) and the lens a review reads it
with. core.TYPES and core.WORK_TAGS take their names from it, so `DOCUMENT:`, `ANALYSIS:`, `OPS:` and `MESSAGE:` lines
intake as tasks, and `fill` seeds each one's criterion from the table.

`policy(kind, meta)` is "ask" for an outward kind (OPS acts on a machine or a service, MESSAGE reaches a person) and
"auto" for the rest; a meta key overrides it. A kind the table does not know asks, so a typo never runs on its own, and
a code kind (FIX, FEATURE, ...) is auto: the guard already judges what it runs. The verify seed is a start, not a proof of
quality: the plan's own verify replaces it. Pure data and string work: it imports nothing from Sampo, so core can import it.
"""
import re
import shlex
from collections import namedtuple  # not a dataclass: core imports this on every hook's start

POLICIES = ("ask", "auto")
CODE = ("RESEARCH", "CLEAN", "PERFORMANCE", "SECURITY", "FIX", "FEATURE")  # core's own kinds: no entry here, always auto
_OFFICE = (".docx", ".xlsx", ".xlsm")  # sampo check office reads these
# patterns as strings: re caches each on first use, so importing this module (the hooks do) compiles none (LazyPatterns)
_GLOB = r"[*?\[\]{}]"
_OWN_VERIFY = r"(?i)\s*—\s*verify with\b.*$"
_SEED = "git show --stat --format= HEAD | grep -q ."  # no path named: the last commit changed a file


class Kind(namedtuple("Kind", "name tag done_when verify verify_at outward lens")):
    """verify: the command when the request names no file; verify_at: when it names one ({path}, shell-quoted)."""
    __slots__ = ()

    @property
    def policy(self):
        return "ask" if self.outward else "auto"


KINDS = {k.name: k for k in (
    Kind("DOCUMENT", "DOCUMENT",
         "the document is written in full at its path, for its reader, with no placeholder text left",
         _SEED, "test -s {path} && ! grep -qEi 'TODO|TBD|FIXME|lorem ipsum' {path}", False,
         "the reader: does it answer what they came for, in the order they need it"),
    Kind("ANALYSIS", "ANALYSIS",
         "the analysis is written with its conclusion, and every number in it can be traced to its source",
         _SEED, "test -s {path}", False,
         "the evidence: each claim rests on data that was read, not recalled"),
    Kind("OPS", "OPS",
         "the operation ran, a read-back shows the new state, and the way to undo it is written down",
         _SEED, "test -e {path}", True,
         "the blast radius: what it touches, who sees it, how it is undone"),
    Kind("MESSAGE", "MESSAGE",
         "the message is drafted in full, shown to the user, and sent only after their yes",
         _SEED, "test -s {path}", True,
         "the recipient: tone, accuracy, and nothing sent that was not approved"),
)}
NAMES = tuple(KINDS)
TAGS = {k.tag: k.name for k in KINDS.values()}


def get(kind):
    """The registry entry for a kind name (any case), or None."""
    return KINDS.get(kind.strip().upper()) if isinstance(kind, str) else None


def _valid(value):
    value = value.strip().lower() if isinstance(value, str) else None
    return value if value in POLICIES else None


def policy(kind, meta=None):
    """"ask" or "auto" for a kind. meta is a task's or a project's metadata: its `policy` key (this task's own) wins, then
    its `kind_policy` table ({"MESSAGE": "auto"}); a value that is not ask or auto is ignored, never read as a yes."""
    name = kind.strip().upper() if isinstance(kind, str) else ""
    meta = meta if isinstance(meta, dict) else {}
    table = meta.get("kind_policy")
    table = {str(k).strip().upper(): v for k, v in table.items()} if isinstance(table, dict) else {}
    got = _valid(meta.get("policy")) or _valid(table.get(name))
    if got:
        return got
    if name in CODE:
        return "auto"
    k = KINDS.get(name)
    return k.policy if k else "ask"


def _path(scopes):
    """The first scope that names one file (no glob, no line break), else None."""
    for s in scopes or ():
        if isinstance(s, str) and s.strip() and not re.search(_GLOB, s) and "\n" not in s and "\0" not in s:
            s = s.strip()
            return "./" + s if s.startswith("-") else s  # not an option to test or grep
    return None


def verify_for(kind, scopes=()):
    """The verify command a kind's criterion starts with: its file form when a scope names one file, else its path-free
    form; None for a kind this table does not hold."""
    k = get(kind)
    if not k:
        return None
    path = _path(scopes)
    if not path:
        return k.verify
    if k.name == "DOCUMENT" and path.lower().endswith(_OFFICE):
        return f"sampo check office {shlex.quote(path)}"
    return k.verify_at.format(path=shlex.quote(path))


def fill(b, done_when=(), scopes=()):
    """Seed brief b's acceptance criteria from its kind: the user's DONE-WHEN lines (else the kind's) with the kind's
    verify. True when a criterion was added; a code kind, or a brief that already has one, is left as it is."""
    k = get(b.type)
    if not k or b.acceptance():
        return False
    text = re.sub(_OWN_VERIFY, "", " ".join(" ".join(map(str, done_when or ())).split())).strip()
    b.add_ac(text or k.done_when, verify_for(k.name, scopes))
    return True
