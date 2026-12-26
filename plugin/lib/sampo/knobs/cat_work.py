"""T-10493: how a project's work runs: the model of each builder tier, how many builders at once, who drives the merge
stage, the landing gate, the CPU goal and what the two everyday triggers may file a day. Every key is a project setting
kept where its verb keeps it (meta.json, trigger-table.json), so the verb and `sampo config` always agree. A write that
would loosen a gate or lift a filing budget is refused here and names the verb: a layer write carries no reason."""
import os
import re

from sampo import core as c
from sampo.knobs import layers as L
from sampo.knobs.cat_spend import _Meta, _project
from sampo.knobs.registry import Knob

BUILDERS, BUILDERS_MAX = 2, 100  # lanes.BUILDERS and BUILDERS_MAX (a test holds them equal: importing lanes here is slow)
CPU_GOAL = 10.0  # cpu.GOAL, likewise
_MODEL = re.compile(r"[\w.:-]+")  # serve._models' own rule for a model name


class _Whole(_Meta):
    """The builder count: 'auto' (sampo lane max auto) is that verb's mode, not a number, so it reads as unset."""

    def read(self, slug):
        v = super().read(slug)
        return v if isinstance(v, int) and not isinstance(v, bool) else L.MISSING


class _RunModel:
    """One tier's entry in the project's run_models (sampo run --models S=sonnet --save)."""

    def __init__(self, tier):
        self.tier = tier

    def read(self, slug):
        v = (c.read_meta(_project(slug)).get("run_models") or {}).get(self.tier)
        return v if isinstance(v, str) and v else L.MISSING

    def check(self, slug, value):
        if value is not L.MISSING and not _MODEL.fullmatch(value or ""):
            raise L.Refused("route.run_%s: want a model name such as sonnet" % self.tier.lower())

    def write(self, slug, value):
        self.check(slug, value)
        p = _project(slug)
        with c.lock(p.dir):
            meta = c.read_meta(p)
            models = dict(meta.get("run_models") or {})
            if value is L.MISSING:
                models.pop(self.tier, None)
            else:
                models[self.tier] = value
            meta["run_models"] = models
            c.write_meta(p, meta)
        c.log_event(p, "knob_meta", data={"field": "run_models"})

    def unset(self, slug):
        self.write(slug, L.MISSING)


class _Filing:
    """A trigger's daily filing budget in trigger-table.json; '' while no row sets one, else a number or 'unlimited'."""

    def __init__(self, trigger):
        self.trigger = trigger

    def _budget(self, slug):
        from sampo import triggers
        return triggers._override(triggers._load(_project(slug), "trigger-table.json").get(self.trigger)).get("budget")

    def read(self, slug):
        v = self._budget(slug)
        return L.MISSING if v is None else str(v)

    def check(self, slug, value):
        old = self._budget(slug)
        if value is L.MISSING:
            if isinstance(old, int):  # no row means the trigger's own allowance, which may be higher
                self._refuse()
            return
        if not re.fullmatch(r"[1-9]\d{0,3}", value):
            raise L.Refused("triggers.%s_a_day: want a whole number from 1" % self.trigger)
        if isinstance(old, int) and int(value) > old:
            self._refuse()

    def _refuse(self):
        raise L.Refused("raising what %s may file a day is yours to do: sampo triggers set %s --budget N"
                        % (self.trigger, self.trigger))

    def write(self, slug, value):
        from sampo import triggers
        self.check(slug, value)
        triggers.set_row(_project(slug), self.trigger, budget=0 if value is L.MISSING else int(value))

    def unset(self, slug):
        self.write(slug, L.MISSING)


class _Shown:
    """A store whose value is more than one setting can hold: shown here, edited by its own verb."""

    read_only = True  # sampo config export leaves it out

    def __init__(self, get, verb):
        self.get, self.verb = get, verb

    def read(self, slug):
        return self.get(_project(slug)) or L.MISSING

    def check(self, slug, value):
        raise L.Refused("read-only here: %s changes it" % self.verb)

    def write(self, slug, value):
        self.check(slug, value)

    def unset(self, slug):
        self.check(slug, L.MISSING)


def _orders(p):
    from sampo import orders
    return ["%s %s" % (o.get("n"), orders._when(o) if o.get("at") or o.get("every") else "on change")
            for o in orders.load(p) if isinstance(o, dict)]


def _gate_guard(value, p):
    if value == "live" and c.read_meta(p).get("train_mode") != "live":
        raise L.Refused("landing before the full suite needs `sampo lane mode live` from the main checkout")


def _pace_guard(value, p):
    if value is False and c.read_meta(p).get("pace_drops") is not False:
        raise L.Refused("going on past the weekly pace needs `sampo drive --pace off` from the main checkout")


def _cargo_cap(p):
    """The set cap alone; without one core.cargo_cap_bytes takes a tenth of the disk, which is what the empty default says."""
    raw = str(os.environ.get("FOREMAN_CARGO_CAP_BYTES") or os.environ.get("SAMPO_CARGO_CAP_BYTES") or "").strip()
    return "%.0f GB" % (int(raw) / 1e9) if raw.isdigit() and int(raw) else ""


def _local_guard(value, p):
    if value is True and not c.read_meta(p).get("local_review_first"):
        raise L.Refused("a local first review needs its measured agreement: sampo localruns --agreement --on")


def _writer_guard(value, p):
    if value is not L.MISSING and value and not _MODEL.fullmatch(str(value)):
        raise L.Refused("checks.writer is empty (off), on, or a model's name")


KNOBS = [
    Knob("checks.writer", "str", "",
         "a separate agent writes each task's check before its builder starts: on (claude-opus-5-6, the cheapest model that passed "
         "the trials: an estimated $0.5 and two minutes a call at list price, one or two calls a task) or a model's name; empty: off"),
    *(Knob("route.run_%s" % t.lower(), "str", "",
           "the model a headless %s-tier builder runs on; empty: Sampo's own route (sampo run --models %s=MODEL --save)" % (t, t))
      for t in c.TIERS[:3]),
    Knob("lanes.builders", "int", BUILDERS, "the most builders out at once in this project (sampo lane max N)", lo=1, hi=BUILDERS_MAX),
    Knob("lanes.review_by", "choice", "pilot",
         "who drives finished lanes to the merge: the review pilot, or the lead (sampo lane mode pilot|lead)", choices=("pilot", "lead")),
    Knob("lanes.landing_gate", "choice", "gated",
         "when a lane may land: gated after the full checks, live at once with the suite behind it (sampo lane mode)",
         choices=("gated", "live"), owner=True),
    Knob("review.local_first", "bool", False,
         "a local model reviews first and Claude confirms (sampo localruns --agreement --on, once it agrees)"),
    Knob("cpu.goal", "float", CPU_GOAL, "the percent of the machine Sampo's own work aims to stay under (sampo cpu goal)", lo=1, hi=100),
    Knob("tests.ambient", "bool", False, "reruns the affected tests in the background after each edit (sampo check ambient on|off)"),
    Knob("lessons.share", "bool", False, "lets this project's lessons reach the other projects on this machine (sampo share on|off)"),
    *(Knob("triggers.%s_a_day" % t, "str", "",
           "the most %s tasks Sampo files for itself a day; empty: its own allowance (sampo triggers set %s --budget)" % (t, t))
      for t in ("discovered", "followup")),
    Knob("orders.standing", "list", (), "the requests that capture themselves on a schedule or a file change, by number (sampo orders)"),
    Knob("notify.command", "bool", False, "whether a command tells you when a task finishes or blocks (sampo notify CMD sets it)"),
    Knob("drive.pace", "bool", True,
         "slows unattended work when the week's usage runs ahead of the week (sampo drive --pace on|off)", owner=True),
    Knob("lanes.cargo_cache_cap", "str", "",
         "the most disk the Rust build cache that lanes share may take; empty: a tenth of the disk (SAMPO_CARGO_CAP_BYTES sets it)"),
]

PROJECT_ADAPTERS = {
    "checks.writer": _Meta("check_writer", guard=_writer_guard),
    **{"route.run_%s" % t.lower(): _RunModel(t) for t in c.TIERS[:3]},
    "lanes.builders": _Whole("builders"),
    "lanes.review_by": _Meta("review_mode"),
    "lanes.landing_gate": _Meta("train_mode", guard=_gate_guard),
    "review.local_first": _Meta("local_review_first", guard=_local_guard),
    "cpu.goal": _Meta("cpu_goal"),
    "tests.ambient": _Meta("ambient"),
    "lessons.share": _Meta("share_lessons"),
    **{"triggers.%s_a_day" % t: _Filing(t) for t in ("discovered", "followup")},
    "orders.standing": _Shown(_orders, "sampo orders"),
    "notify.command": _Shown(lambda p: bool(c.read_meta(p).get("notify")), "sampo notify"),
    "drive.pace": _Meta("pace_drops", guard=_pace_guard),
    "lanes.cargo_cache_cap": _Shown(_cargo_cap, "SAMPO_CARGO_CAP_BYTES in the environment"),
}
