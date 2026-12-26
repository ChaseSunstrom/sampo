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
import hashlib
import json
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


def _stage_trails(p):
    """T-7021: {host id: [(when, to), ...], oldest first}: each host's status changes as the ledger records them (cli
    mutate writes a stage event per change: a close is to "done", a reopen is a change from "done"). A Log line is free
    text any hand can write, so a host's close is read from here, never from its Log."""
    trails = {}
    for e in c.ledger_events(p, kinds=("stage",)):
        data = e.get("data")
        to, when = (data.get("to") if isinstance(data, dict) else None), _when(str(e.get("ts") or ""))
        tid = str(e.get("task") or "").upper()
        if to and when is not None and tid:
            trails.setdefault(tid, []).append((when, str(to)))
    for trail in trails.values():
        trail.sort(key=lambda x: x[0])
    return trails


def _stage_at(trail, when):
    """The status a host had at `when`: its last change at or before it (None when it had none yet)."""
    state = None
    for t, to in trail:
        if t > when:
            break
        state = to
    return state


def _truth(brief, at, briefs, trails):
    """What happened to a capture's own brief, or None (open work, a drop with no host, anything unknown)."""
    if brief is None:
        return None
    host_id = brief.meta.get("done_in")
    if host_id and brief.status == "done":  # closed under a host: the host decides merge or duplicate by its state
        host = briefs.get(str(host_id).upper())
        if host is None or host.status == "dropped":
            return None
        trail = trails.get(str(host_id).upper(), [])
        # T-6477: a host with no ledger close has no close to compare, so its updated stamp does not stand in for one
        if host.status == "done" and not any(to == "done" for _, to in trail):
            return None
        when = _when(at)  # T-6468: the stamps and the capture are compared as times
        if when is None:
            return None
        # a duplicate when the host was closed done at the capture (its last change at or before it is a close); open at
        # the capture otherwise, whatever it became after
        return "duplicate" if _stage_at(trail, when) == "done" else "merge"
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


def rows(p, *, by_backend=None):
    """(text, rule, model, truth, at) per resolved capture. Optionally group scored answers by recorded backend."""
    briefs = {b.id: b for b in c.load_briefs(p, include_archive=True)}
    trails = _stage_trails(p)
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
            truth = _truth(brief, at, briefs, trails)
            title = brief.title if brief is not None else ""
            # T-5250: a join can keep its own brief as well as the exact, id-prefixed step on the host.
            hit, step = placed.get("place"), placed.get("step")
            if (truth is None and brief is not None and brief.status in c.OPEN and isinstance(hit, dict)
                    and hit.get("where") == "join" and isinstance(step, str) and step.startswith(f"{brief.id}: ")):
                truth = _join_truth(briefs.get(str(hit.get("target"))), step)
        else:  # a join: the event's task is the target the step was added to
            target = briefs.get(str(e.get("task") or "").upper())
            truth = _join_truth(target, placed.get("step"))
            title = ""
        if truth is None:
            continue
        rv, mv = _answers(placed.get("place"))
        row = Row(str(placed.get("text") or title or ""), rv, mv, truth, at)
        out.append(row)
        if by_backend is not None and mv is not None and truth != "child":
            backend = placed["place"]["model"].get("backend")
            by_backend.setdefault(backend if isinstance(backend, str) else "", []).append(row)
    return out


NO_MODEL = ("majority", "orchestrator", "rule", "bm25")


def _model_answer(backend):
    """Use the same attribution rule when writing a grade and reading it back for adoption."""
    return isinstance(backend, str) and bool(backend.strip()) and backend.strip().lower() not in NO_MODEL


def _grades(p, run):
    """T-7021: only saved decision or embedding rows from a model answering at least one brief."""
    saved = []
    try:
        with open(c.bench_path(p), encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if (isinstance(r, dict) and r.get("run") == run and r.get("use") == USE
                        and r.get("arm") in ("decision", "embedding")
                        and _model_answer(r.get("backend")) and type(r.get("n")) is int and r["n"] > 0):
                    saved.append(r)
    except OSError:
        return []
    return saved


def _graded(p, run):
    return bool(_grades(p, run))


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


def replay_grades(groups):
    """Grade every backend's complete set of paired decisions. Record one digest per
    backend, never capture text. Order can vary on replay, but multiplicity matters."""
    from sampo import place
    grades = []
    for backend, rs in groups.items():
        # T-11120: a model may choose child when the rule cannot. On a non-child
        # outcome it is a miss. Actual child outcomes remain scored separately.
        if (not rs or not _model_answer(backend)
                or any(r.rule not in place.RULE_P or r.model not in place.WHERE for r in rs)):
            return []
        result = score(rs)
        n = result["model_n"]
        if not n:
            return []
        fingerprint = hashlib.sha256(json.dumps(backend).encode())
        for row in sorted(rs):
            fingerprint.update(json.dumps(row, separators=(",", ":")).encode())
        grades.append(dict(use=USE, arm="decision", source="capture-replay", cohort=fingerprint.hexdigest(),
                           backend=backend, n=n, held=n, errors=0, accuracy=result["model_hits"] / n,
                           path_accuracy=result["rule_hits"] / n, wilson_lb=result["lower"]))
    return grades


def adopt(p, run):
    """capture-place goes live citing `run` when the model's lower bound beats the rule's hit rate on the same rows over
    at least models.LIVE_MIN rows; a live use that no longer does goes to shadow. The rows are read here (rows(p)) and
    scored here: no caller can pass rows or a score in to authorise a live model. Returns (state, why). A second call
    with the same result writes nothing (models.live already reads that state)."""
    if not RUN.fullmatch(str(run or "")):
        raise ValueError(f"adopt needs the exam run id (m + date + time digits), not {run!r}")
    saved = _grades(p, run)
    if not saved:  # T-7021: a made-up id, or a run whose rows were skipped or cut, is no evidence
        raise ValueError(f"adopt needs an exam run the bench saved and graded, not {run!r}")
    if any(r.get("source") == "capture-replay" or "cohort" in r for r in saved):
        # T-10878: a replay grades particular decisions. If the ledger changed, a
        # backend is missing or the run predates fingerprints, require a fresh exam.
        groups = {}
        current = rows(p, by_backend=groups)
        expected = {g["backend"]: g for g in replay_grades(groups)}
        if (len(expected) != len(saved) or {r["backend"] for r in saved} != expected.keys()
                or any(r.get(k) != v for r in saved for k, v in expected[r["backend"]].items())):
            raise ValueError(f"capture-place replay {run} is incomplete or stale: rerun the placement exam")
        res = score(current)
    else:  # older decision and embedding benchmarks used a separate set of briefs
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
