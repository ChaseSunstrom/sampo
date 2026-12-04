"""T-5247: the capture-place bench. What happened to each capture (merged or duplicated under a host, folded into a big
task, joined as a step, or kept as its own task) is the truth; the rule's verdict and a model's answer, both recorded on
the capture's placement record (data.placed of the capture ledger event), are scored against it. adopt writes the
capture-place use live only when the model's Wilson lower bound beats the rule's hit rate on the same rows, else shadow.

Reads the ledger and the briefs; asks no model. Writes decisions.md only, through models._set_state (adopt).

Placement record (data.placed of a "capture" event, written by T-5021 and T-5250):
  new    the new brief's id, or absent for a join (the capture became a step on its target)
  text   the capture's text (read when present, else the new brief's title)
  step   a join: the exact text of the step it added on the target (the event's task)
  place  place_capture's answer {where, target, reason, backend, probability}, plus
         rule {where, target}: the rule's own answer (the shadow row keeps it even when a live model answered), and
         model {choice, probability, backend, cleared} or None: the best answer a model gave
Truth (from what happened to the brief, never from a model): done_in HOST gives merge when HOST was open at the capture
and duplicate when it was done by then; folded_into gives child; a join whose target closed done with the step still in
it gives join; a brief closed done on its own gives new. Open work, a drop with no host and anything unknown give no row.
"""
import datetime
import re
from typing import NamedTuple

from sampo import core as c
from sampo import models

USE = "capture-place"  # the decision use models.live reads
RUN = re.compile(r"m\d{8}-\d{9}")  # the exam's model bench run id (T-2976): date and time digits


class Row(NamedTuple):
    text: str      # the capture's text (or the new brief's title)
    rule: str      # the rule's verdict: merge, duplicate, join or new (None when the record gives none)
    model: str     # the model's verdict, None when no model answered
    truth: str     # merge, duplicate, child, join or new
    at: str        # when the capture landed (ledger time)


def _answers(place):
    """(rule verdict, model verdict) of one placement record. The rule's answer is place.rule.where, else the record's
    own where when its backend is the rule; the model's is place.model.choice when a model answered."""
    if not isinstance(place, dict):
        return None, None
    rule = place.get("rule") if isinstance(place.get("rule"), dict) else {}
    rv = rule.get("where") or (place.get("where") if place.get("backend") == "rule" else None)
    model = place.get("model") if isinstance(place.get("model"), dict) else {}
    # an uncleared model answer is never used live (place.py), so the bench does not score it either
    mv = model.get("choice") if model.get("cleared") is True else None
    return (rv if isinstance(rv, str) else None), (mv if isinstance(mv, str) else None)


def _when(s):
    """T-6468: a stamp as a time, so two stamps compare as times and not as text ('+02:00' and 'Z' differ as text);
    None when unreadable. A stamp with no offset is UTC, as the ledger's are."""
    t = c.parse_ts(s) if s else None
    if t is None and s:
        try:
            t = datetime.datetime.fromisoformat(str(s))
        except ValueError:
            return None
        t = t.replace(tzinfo=datetime.timezone.utc) if t.tzinfo is None else t.astimezone(datetime.timezone.utc)
    return t


def _truth(brief, at, briefs):
    """What happened to a capture's own brief, or None (open work, a drop with no host, anything unknown)."""
    if brief is None:
        return None
    host_id = brief.meta.get("done_in")
    if host_id and brief.status == "done":  # closed under a host: the host decides merge or duplicate by its state
        host = briefs.get(str(host_id).upper())
        if host is None or host.status == "dropped":
            return None
        if host.status == "done":
            # a capture is a duplicate when the host was closed done at or before it (a host closed again after the
            # capture was done then too). T-6477: a host with no done line has no close to compare, so its updated stamp
            # does not stand in for one; T-6468: the stamps and the capture are compared as times
            closes = [_when(h) for h in re.findall(r"(?m)^- (\S+) done\b", host.section("Log"))]
            closes, when = [t for t in closes if t is not None], _when(at)
            if not closes or when is None:
                return None
            return "duplicate" if any(t <= when for t in closes) else "merge"  # closed by the capture: duplicate; else open
        return "merge"  # open at the capture
    if brief.meta.get("folded_into"):
        return "child"
    if brief.status == "done":
        return "new"
    return None


def _join_truth(target, step):
    """join when the target closed done and the step the join added is still on it; else None."""
    if target is None or target.status != "done" or not isinstance(step, str) or not step.strip():
        return None
    return "join" if any(s.text.strip() == step.strip() for s in target.steps()) else None


def rows(p):
    """(text, rule, model, truth, at) per capture event whose record (data.placed) gives a truth, oldest first."""
    briefs = {b.id: b for b in c.load_briefs(p, include_archive=True)}
    out = []
    for e in c.ledger_events(p, kinds=("capture",)):
        data = e.get("data")
        placed = data.get("placed") if isinstance(data, dict) else None
        if not isinstance(placed, dict):
            continue
        at = str(e.get("ts") or "")
        if not at:  # no ledger time: nothing to compare the host's close with
            continue
        if placed.get("new"):
            brief = briefs.get(str(placed["new"]).upper())
            truth = _truth(brief, at, briefs)
            title = brief.title if brief is not None else ""
        else:  # a join: the event's task is the target the step was added to
            target = briefs.get(str(e.get("task") or "").upper())
            truth = _join_truth(target, placed.get("step"))
            title = ""
        if truth is None:
            continue
        rv, mv = _answers(placed.get("place"))
        out.append(Row(str(placed.get("text") or title or ""), rv, mv, truth, at))
    return out


def score(rs):
    """{n, model_n, model_hits, rule_hits, lower, child_n, child_model_hits, child_rule_hits}: over every main row, n;
    over the main rows a model answered (model_n), the model's hits, the rule's hits on those same rows, and the model's
    Wilson lower bound. T-6478: a child row (folded into a big task) is scored apart, never in the main numbers: no
    caller yet lets a rule answer child, so its rows would count as misses for both and move the live decision."""
    rs = list(rs)
    kids = [r for r in rs if r.truth == "child"]
    rs = [r for r in rs if r.truth != "child"]
    mine = [r for r in rs if r.model is not None]
    model_hits = sum(r.model == r.truth for r in mine)
    kid_mine = [r for r in kids if r.model is not None]
    return {"n": len(rs), "model_n": len(mine), "model_hits": model_hits,
            "rule_hits": sum(r.rule == r.truth for r in mine), "lower": models.wilson_lower(model_hits, len(mine)),
            "child_n": len(kids), "child_model_hits": sum(r.model == r.truth for r in kid_mine),
            "child_rule_hits": sum(r.rule == r.truth for r in kids)}


def adopt(p, run):
    """capture-place goes live citing `run` when the model's lower bound beats the rule's hit rate on the same rows over
    at least models.LIVE_MIN rows; a live use that no longer does goes to shadow. The rows are read here (rows(p)) and
    scored here: no caller can pass rows or a score in to authorise a live model. Returns (state, why). A second call
    with the same result writes nothing (models.live already reads that state)."""
    if not RUN.fullmatch(str(run or "")):
        raise ValueError(f"adopt needs the exam run id (m + date + time digits), not {run!r}")
    res = score(rows(p))
    n = res["model_n"]
    rule_rate = res["rule_hits"] / n if n else 0.0
    thin = n < models.LIVE_MIN  # too few rows to judge either way: a live use stays live, nothing new goes live
    beats = not thin and res["lower"] > rule_rate
    why = (f"exam {run}: model lower bound {res['lower']:.3f} over {n} rows, the rule {rule_rate:.3f} on the same rows"
           + ("" if beats else f" (needs {models.LIVE_MIN} rows and a bound above the rule)"))
    was = models.live(p, USE)
    if beats and not was:
        models._set_state(p, "live", USE, why)
    elif was and not beats and not thin:
        models._set_state(p, "shadow", USE, why)
    live_now = beats or (was and thin)
    return ("live" if live_now else "shadow"), why
