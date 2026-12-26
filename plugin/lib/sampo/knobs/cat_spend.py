"""T-10564 (k3 of T-10493): the spend, autonomy, drive and pause settings. Each key names the store its existing verb writes:
budget.json for the caps and the horizon (budget.py), the machine profile's settings.json for the standing autonomy
(profile.py), and the project's meta.json for the usage stop, autonomy, drive and risk cap. An adapter reads and writes
only that store. A layer write carries no --because reason, so an adapter refuses any raise of a cap or the usage stop
(lowering stays allowed): the user raises it through the verb, which records the costly decision. Stdlib only; a value
is never echoed into an error."""
import json
import os

from sampo import budget as bud
from sampo import core as c
from sampo import profile
from sampo import risk
from sampo.knobs import layers as L
from sampo.knobs.registry import Knob


class _Caps:
    """budget.json's cap (day or run, in USD): budget.caps() reads it, budget.set_caps() writes it."""

    def __init__(self, field):
        self.field = field

    def read(self, p):
        v = bud._cap(bud._raw(), self.field)
        return L.MISSING if v is None else v

    def _refuse_raise(self):
        raise L.Refused("raising budget.%s needs `sampo budget set --%s N --because \"<why>\"` (a costly decision)"
                        % (self.field, self.field))

    def _compare(self, data, value):
        new = bud.DEFAULTS[self.field] if value is L.MISSING else float(value)
        if new > bud._caps(data)[self.field]:
            self._refuse_raise()

    def check(self, p, value):
        try:
            self._compare(bud._raw_or_refuse(), value)
        except bud.BudgetError as e:
            raise L.Refused(str(e)) from None

    def write(self, p, value):
        try:
            with bud._edit_budget() as data:
                self._compare(data, value)
                if value is L.MISSING:
                    data.pop(self.field, None)
                else:
                    data[self.field] = float(value)
        except bud.BudgetError as e:
            raise L.Refused(str(e)) from None

    def unset(self, p):
        self.write(p, L.MISSING)


class _Horizon:
    """budget.json's "until": the usage horizon as an epoch; 0 clears it (budget.set_horizon(None))."""

    def read(self, p):
        v = bud._raw().get("until")  # 'reset' is a horizon too: the verb's value, shown as it is
        return v if v == "reset" or (isinstance(v, (int, float)) and not isinstance(v, bool)) else L.MISSING

    def write(self, p, value):
        try:
            bud.set_horizon(int(value) if value else None)
        except bud.BudgetError as e:
            raise L.Refused(str(e)) from None

    def unset(self, p):
        self.write(p, None)


class _Standing:
    """The machine profile's standing autonomy, settings.json's "autonomy" (sampo autonomy LEVEL --standing)."""

    def read(self, p):
        a = profile.standing_autonomy(machine=True)
        return L.MISSING if a is None else a

    def write(self, p, value):
        try:
            profile.set_standing_autonomy(value)
        except c.PolicyError as e:
            raise L.Refused(str(e)) from None

    def unset(self, p):
        path = profile.settings_path()
        with c.lock(profile.folder()):
            try:
                got = profile._settings_for_update()
            except c.PolicyError as e:
                raise L.Refused(str(e)) from None
            if got.pop("autonomy", None) is not None:
                c.write_atomic(path, json.dumps(got, sort_keys=True) + "\n", mode=0o600)  # the profile's key: owner only


def _project(slug):
    p = c.project_by_slug(slug)
    if p is None:
        # T-11591: core.all_projects skips a project whose meta cannot be read, so a folder with a meta file is not "no such"
        if os.path.basename(slug) == slug and slug not in ("", ".", "..") and \
                os.path.isfile(os.path.join(c.projects_dir(), slug, "meta.json")):
            raise L.Refused("project %s: its meta cannot be read: fix it or remove it" % slug)
        raise L.Refused("no such project: the name is not shown")
    return p


class _Meta:
    """Keep the cap comparison and meta update under the same project lock."""

    def __init__(self, field, guard=None):
        self.field = field
        self._guard = guard

    def read(self, slug):
        p = _project(slug)
        try:
            meta = c.read_meta(p)
        except (OSError, c.CorruptState) as e:  # a refusal the layers report, as they do for a bad layer file
            raise L.Refused("project %s: its meta cannot be read (%s): fix it or remove it" % (slug, e.__class__.__name__))
        v = c.consent_meta(meta).get(self.field)  # under a state override the granting keys read as none, as the readers do
        return L.MISSING if v is None else v

    def check(self, slug, value):
        if self._guard is not None:
            self._guard(value, _project(slug))

    def write(self, slug, value):
        p = _project(slug)
        with c.lock(p.dir):
            meta = c.read_meta(p)
            if self._guard is not None:
                self._guard(value, p)
            before = meta.get(self.field, L.MISSING)
            if value is L.MISSING:
                meta.pop(self.field, None)
            else:
                meta[self.field] = value
            changed = meta.get(self.field, L.MISSING) != before
            c.write_meta(p, meta)
        if changed:  # T-11591: a changed setting is an event, and the views show it
            c.log_event(p, "knob_meta", data={"field": self.field})
            c.regen_views(p)

    def unset(self, slug):
        self.write(slug, L.MISSING)


def _risk_guard(value, p):
    new = risk.CAP if value is L.MISSING else value
    if new > risk.cap(p):
        raise L.Refused('raising risk.cap needs sampo risk set --day N --because "<why>"')


def _stop_guard(value, p):  # the verb's rule: raising this project's usage stop is a costly decision, given --because
    new = bud.STOP_PERCENT if value is L.MISSING else value
    if new > bud.stop_percent(p):
        raise L.Refused("raising budget.stop_percent needs `sampo budget set --stop-percent N --because \"<why>\"` "
                        "(a costly decision)")


KNOBS = [
    Knob("budget.day", "float", bud.DEFAULTS["day"],
         "caps the USD one day of agent work may spend on this machine (sampo budget set --day)", lo=0, owner=True),
    Knob("budget.run", "float", bud.DEFAULTS["run"],
         "caps the USD one command may spend on this machine (sampo budget set --run)", lo=0, owner=True),
    Knob("budget.stop_percent", "int", bud.STOP_PERCENT,
         "the weekly usage percent this project leans and starts no headless run at (sampo budget set --stop-percent)",
         lo=1, hi=100, owner=True),
    Knob("budget.horizon", "int", 0,
         "the epoch the usage horizon runs to, 0 for none: optional work waits on the pace until it passes "
         "(sampo budget set --until; 'reset' stays on that verb)", lo=0, owner=True),
    Knob("autonomy.level", "choice", "standard",
         "how much runs unattended: standard asks before L plans and ? items, full runs on its own (sampo autonomy)",
         choices=("standard", "full"), owner=True),
    Knob("drive.on", "bool", True,
         "keeps the Stop hook continuing open work when a turn ends: off lets the turn end (sampo drive on|off)"),
    Knob("risk.cap", "float", risk.CAP,
         "the risk points a day this project may spend before it slows to standard (sampo risk set --day)", lo=0, owner=True),
]

# the machine layer: the store of a key that has one machine-wide value
ADAPTERS = {
    "budget.day": _Caps("day"),
    "budget.run": _Caps("run"),
    "budget.horizon": _Horizon(),
    "autonomy.level": _Standing(),
}

# the project layer: the project's meta.json key its verb writes
PROJECT_ADAPTERS = {
    "budget.stop_percent": _Meta("usage_stop", guard=_stop_guard),
    "autonomy.level": _Meta("autonomy"),
    "drive.on": _Meta("drive"),
    "risk.cap": _Meta("risk_cap", guard=_risk_guard),
}
