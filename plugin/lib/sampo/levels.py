"""Levels (T-5041, slice of T-4339): one generic level type that selects among the setups below it, behind a signal
floor. A Unit is a setup id with its per-scenario graded results: a finite number is a closed (graded) scenario, None
is still open and never counts. A Level picks the best of its units by mean closed score, or says NOT_ENOUGH_SIGNAL
when no unit has the floor of closed scenarios or the best is an exact tie. A unit of a Level may be
another Level: it stands for the setup that Level selected, with that setup's score. stack(rungs) is depth N: the
same Level nested N times in one loop, no per-depth code. Pure functions: no clock, no files, not wired into
kalevala.py or the CLI."""
import dataclasses
import math
from collections.abc import Mapping
from fractions import Fraction

NOT_ENOUGH_SIGNAL = "not enough signal"
MAX_DEPTH = 100  # a bound on k only so the walk stays under the interpreter's recursion limit, not a design depth


def _depth(k):
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= MAX_DEPTH:
        raise ValueError(f"level must be an integer from 1 to {MAX_DEPTH}, got {k!r}")
    return k


def _floor(floor):
    if isinstance(floor, bool) or not isinstance(floor, int) or floor < 1:
        raise ValueError("floor must be an integer of 1 or more")
    return floor


def _label(s):
    """A name or id that is safe to print: a non-empty string with no control or escape characters."""
    return isinstance(s, str) and bool(s) and s.isprintable()


def _score(x, what):
    bad = ValueError(f"{what} must be a finite number, or None while still open; got {x!r}")
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise bad
    try:
        f = float(x)  # an int too large for a float raises OverflowError: refused by name, like nan and inf
    except OverflowError:
        raise bad from None
    if not math.isfinite(f):
        raise bad
    return x if isinstance(x, int) else f  # an int stays exact: the means compare as Fractions, so no rounding ties


@dataclasses.dataclass(frozen=True)
class Unit:
    """One setup id and its per-scenario graded results, as a mapping of scenario id to score (None = open)."""
    name: str
    scenarios: Mapping

    def __post_init__(self):
        if not _label(self.name) or self.name == NOT_ENOUGH_SIGNAL:
            raise ValueError(f"unit name must be a non-empty printable string other than {NOT_ENOUGH_SIGNAL!r}")
        if isinstance(self.scenarios, Mapping):
            items = list(self.scenarios.items())
        elif isinstance(self.scenarios, tuple) and all(isinstance(p, tuple) and len(p) == 2 for p in self.scenarios):
            items = list(self.scenarios)  # the stored form, so dataclasses.replace() gives a valid unit back
        else:
            raise ValueError("scenarios must map each scenario id to its graded result (None while open)")
        pairs, seen = [], set()
        for sid, s in items:
            if not _label(sid) or sid in seen:
                raise ValueError("scenario ids must be non-empty printable strings, each once")
            seen.add(sid)
            pairs.append((sid, None if s is None else _score(s, f"scenario {sid!r}")))
        object.__setattr__(self, "scenarios", tuple(pairs))

    def closed(self) -> list:
        return [s for _, s in self.scenarios if s is not None]


@dataclasses.dataclass(frozen=True)
class Level:
    """Level k: the same type at every depth. Its units are the setups below it (Units or lower Levels)."""
    k: int
    units: tuple = ()

    def __post_init__(self):
        _depth(self.k)
        object.__setattr__(self, "units", tuple(self.units))
        if not all(isinstance(u, (Unit, Level)) for u in self.units):
            raise ValueError("a level selects among setups (Unit) or lower levels (Level)")
        if not all(u.k == self.k - 1 for u in self.units if isinstance(u, Level)):
            raise ValueError("a lower level sits exactly one depth below it")
        names = _leaves(self.units)
        if len(set(names)) != len(names):
            raise ValueError("setup names must differ across a level and every level below it")


def _leaves(units):
    """The setup names under these units, through any lower levels."""
    out = []
    for u in units:
        out.extend([u.name] if isinstance(u, Unit) else _leaves(u.units))
    return out


def _found(level, floor):
    """(mean, name) of each candidate a level sees: its Units over the floor, and the best of each lower level that
    has one. A name of None is a contested best: a tie the level below could not break, so it still competes."""
    return [b for b in (_best(u, floor) for u in level.units) if b is not None]


def _pick(found):
    """The best of (mean, name) pairs: the one best when it is alone, (mean, None) when the top two tie, None when
    there are none. A single candidate passes up unchallenged: the level above is where setups are compared."""
    if not found:
        return None
    ordered = sorted(found, key=lambda p: p[0], reverse=True)
    if len(ordered) > 1 and ordered[1][0] == ordered[0][0]:
        return (ordered[0][0], None)
    return ordered[0]


def _best(node, floor):
    """(mean, name) of the best setup under node, or None: a Unit's mean over its closed scenarios (None when under the
    floor), a Level's pick among what it sees."""
    if isinstance(node, Unit):
        closed = node.closed()
        if len(closed) < floor:
            return None
        return (sum((Fraction(s) for s in closed), Fraction(0)) / len(closed), node.name)
    return _pick(_found(node, floor))


def select(level: "Level", floor: int) -> str:
    """The name of the setup with the best mean over its closed scenarios, or NOT_ENOUGH_SIGNAL. A setup with fewer
    than floor closed scenarios never counts; when no setup has the floor, there is no signal; an exact tie for best
    (however deep it was tied) can't tell setups apart, so the level says so instead of choosing."""
    if not isinstance(level, Level):
        raise ValueError("select takes a Level")
    best = _pick(_found(level, _floor(floor)))
    return NOT_ENOUGH_SIGNAL if best is None or best[1] is None else best[1]


def stack(rungs: "tuple | list") -> "Level":
    """Depth N = len(rungs): level 1 selects among rungs[0]; level k selects among the level below it plus rungs[k-1].
    Every depth runs the same code. Setup names must differ across the whole stack."""
    if not isinstance(rungs, (list, tuple)) or not all(isinstance(r, (list, tuple)) for r in rungs):
        raise ValueError("stack takes a list of rungs, each a list of setups (Unit)")
    rungs = tuple(tuple(r) for r in rungs)
    _depth(len(rungs))
    if not all(isinstance(u, Unit) for r in rungs for u in r):
        raise ValueError("each rung holds setups (Unit)")
    node = None  # Level checks that setup names differ across each level and all below it
    for k, rung in enumerate(rungs, start=1):
        node = Level(k, ((node,) if node is not None else ()) + rung)
    return node
