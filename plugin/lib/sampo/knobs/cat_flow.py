"""T-10565 (k5 of T-10493): the model default and the nightly schedule. Both are read-only: no layer sets them.
route.default is models.json's "default" profile name (the file the models verb edits; a layer write would leave the
file and the setting disagreeing). night.nightly_at is the time night.units() writes into the nightly timer, a
constant of this module that the timer and the catalogue share. Stdlib only; a value is never echoed into an error.

cat_work.py holds the per-tier builder routes, the everyday triggers' budgets, the standing orders and the landing gate. Not
here: the other triggers' rows (trigger-table.json is keyed by name, an open set) and the close gates (sampo gates names
them by tier and type; they have no off switch, so there is nothing to set)."""
import json
import os

from sampo import core as c
from sampo.knobs import layers as L
from sampo.knobs.registry import Knob

NIGHTLY_AT = "02:30"  # the nightly timer's OnCalendar time (night.units writes it as *-*-* HH:MM)


class _ModelsDefault:
    """models.json's "default" profile name, read from the file; no layer writes it (a write would leave the file and the
    setting disagreeing, and the file is the user's to edit)."""

    read_only = True

    def read(self, p):
        try:
            with open(os.path.join(c.foreman_home(), "models.json"), encoding="utf-8") as f:
                name = json.load(f).get("default")
        except (OSError, ValueError, AttributeError):  # no file, or one that is not an object: the code default holds
            return L.MISSING
        return name if isinstance(name, str) and name else L.MISSING

    def write(self, p, value):
        raise L.Refused("route.default is read-only here: edit the \"default\" in models.json")

    def unset(self, p):
        self.write(p, None)


class _Fixed:
    """A key whose value is a code constant: no layer may set it, and reading it gives the code default."""

    read_only = True

    def __init__(self, why):
        self.why = why

    def read(self, p):
        return L.MISSING

    def write(self, p, value):
        raise L.Refused("%s is read-only: %s" % self.why)

    def unset(self, p):
        self.write(p, None)


KNOBS = [
    Knob("route.default", "str", "",
         "the default model profile name: models.json's \"default\" (empty: the first local server or keyed cloud answers)"),
    Knob("night.nightly_at", "str", NIGHTLY_AT,
         "the local time the nightly fm night timer runs at (HH:MM, fixed: the timer unit writes it)"),
]

ADAPTERS = {
    "route.default": _ModelsDefault(),
    "night.nightly_at": _Fixed(("night.nightly_at", "the timer unit is written from night.py's schedule")),
}
