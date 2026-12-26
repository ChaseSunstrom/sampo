"""T-5245 (slice of T-4324): the type and the tier of a capture. `classify(p, text, type_, tier, backends, timeout)` gives
{type, tier, left}, each of type and tier as {choice, backend, probability, reason, rule, model}:

- a type or tier the user typed stands: backend 'user', probability 1.0, no model call (a tag is never overridden);
- an untagged type is the rule's FEATURE, an untagged tier the rule's guess_tier of the chosen type (cli's default);
- a use is asked of a model only when it is live (models.live_decision on intake-type or steward-intake-type, intake-tier or
  steward-intake-tier): one models.decide call per use, under the rule answer and at least BAR, so a backend's answer replaces the
  rule only when it clears the bar. A use in shadow costs no model call: its rule answer is the path.
- every untagged use writes its shadow row with the rule answer as its path, even when a live model answered, so the
  exam keeps scoring models against the rule (T-2488);
- one shared deadline (timeout seconds) for the whole call: type is asked first, tier gets what is left; a backend that
  raises or runs past the deadline leaves the rule, and `left` is the seconds of the deadline still unspent.
- a sensitive project asks no model at all: the rule answers (models.decide would skip cloud backends, this goes further).

Models advise, proof decides: nothing here writes a task, and no model gates a capture."""
import re
import threading
import time

from sampo import core as c

BAR = 0.8  # a model's answer clears it; the rule's own never does
RULE_P = 0.7  # the rule's confidence: under BAR, so only a cleared model answer replaces it
TIMEOUT = 8  # seconds: the one deadline shared by every model call of a capture
BACKENDS = 2  # at most this many backends are asked, cheapest first (models.own_backends)
TEXT = 600  # characters of the request a model reads
TYPE_RULE = "FEATURE"  # an untagged request's type: cli's default
TYPE_USES = ("intake-type", "steward-intake-type")  # the type use, and the steward head that may answer it
TIER_USES = ("intake-tier", "steward-intake-tier")  # the tier use, and the steward head that may answer it


def _live_use(p, uses):
    """The first active use, its named backend (if any) and the minimum confidence.
    Keep the exact use so the exam scores the model under the decision that authorized it."""
    from sampo import models
    try:
        for use in uses:
            decision = models.live_decision(p, use)
            if not decision:
                continue
            # Louhi's frozen and leave-one-project-out exams promote a specific decision backend.
            # Other exams (including steward heads) grant the use without naming a backend.
            detail = re.match(r"\s*model-live:\s*[\w.-]+:\s*exam m\d{8}-\d{9}:\s*(.*)", decision)
            if not detail:
                return use, None, BAR
            winner = re.match(r"backend (\S+) beat ", detail[1])
            if winner:
                return use, winner[1], BAR
            winner = models.HELD_OUT_ROUTE.search(decision)
            if winner and 0 <= (threshold := float(winner[3])) <= 1:
                return use, winner[2], max(BAR, threshold)
            return None
    except Exception:  # a capture never fails on a broken decisions file: the rule answers
        return None


def _sensitive(p):
    """A sensitive project asks no model. Unreadable meta is not known to be safe, so it counts as sensitive."""
    try:
        return bool(c.read_meta(p).get("sensitive"))
    except Exception:
        return True


def _backends(backends):
    """The backends asked: the given list, else the user's own and loopback ones (none when models.json is unreadable)."""
    if backends is not None:
        return list(backends)
    from sampo import models
    try:
        return list(models.own_backends(BACKENDS))
    except Exception:  # a broken models.json is advice lost, not a capture lost: the rule answers
        return []


def _promoted(backends, name):
    """A unique eligible SystemOne profile. Benchmark-only contestants have no interchangeable runtime model."""
    from sampo import models
    if name in ("pipeline", "majority", "bm25"):
        return []
    pool = models.registry() if backends is None else backends
    found = [b for b in pool if b.get("name") == name]
    if not found and backends is None:
        found = [{"name": name, "local": True, "profile": prof} for prof in models.systemone_profiles()
                 if prof.get("name") == name and models.profile_local(prof)]
    if len(found) != 1:
        return []
    b = found[0]
    return found if (b.get("local") or b.get("own")) and b.get("profile", {}).get("kind") == "systemone" else []


class Row(tuple):
    """T-15065: a kept shadow row (use, text, the rule's answer) with the id its live answer was booked under."""
    id = None
    local_input = False


def _ask(p, route, prompt, choices, rule_ans, backends, deadline, ref=None, *, local_input=False):
    """(models.decide's answer or None, note): one decide call on its own thread, joined until the deadline; None (with
    the reason in note) when it raised or ran past the deadline. decide books the rule answer when no model gave one.
    ref: the shadow row's id, so the booked answer counts as that row's."""
    from sampo import models
    kind, winner, bar = route
    box = {}

    def run():
        # Classification runs on a separate thread. Pin the transport here, retaining the
        # project for the prediction book and the decision's sensitive-project checks.
        pin = models._PILOT_LOCAL.set(True) if local_input else None
        try:
            if kind.startswith("steward-"):
                available = None  # models.decide confines this route to CPU inference
            else:
                available = _promoted(backends, winner) if winner else _backends(backends)
                if local_input:
                    available = [b for b in available if models.profile_local(b["profile"])]
            if winner and not available:
                box["note"] = f"exam winner {winner} has no unique eligible decision backend"
                return
            left = deadline - time.monotonic()
            if left <= 0:
                return
            box["got"] = models.decide(kind, prompt, choices, rule=lambda _: (rule_ans, RULE_P), bar=bar, p=p,
                                       backends=available, timeout=left, ref=ref)
        except Exception as e:  # a model is advice: a refusal, a transport failure or a broken backend leaves the rule
            box["err"] = e
        finally:
            if pin is not None:
                models._PILOT_LOCAL.reset(pin)

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(max(0.0, deadline - time.monotonic()))
    if t.is_alive() or time.monotonic() >= deadline:
        return None, "no model answered before the deadline"
    if "err" in box:
        return None, f"a model raised ({type(box['err']).__name__})"
    return box.get("got"), box.get("note", "")


def _settle(rule_ans, why, got, note, choices_desc, bar):
    """One use's verdict from decide's answer: a cleared model answer replaces the rule, anything else keeps it."""
    if got is None or got.get("backend") == "rule":  # no model answered: the rule's answer stands
        return {"choice": rule_ans, "backend": "rule", "probability": RULE_P, "model": None, "rule": rule_ans,
                "reason": why + (f" ({note})" if note else "")}
    pr = round(float(got["probability"]), 3)
    model = {"choice": got["choice"], "probability": pr, "backend": got["backend"], "cleared": bool(got["cleared"])}
    if not got["cleared"]:
        return {"choice": rule_ans, "backend": "rule", "probability": RULE_P, "model": model, "rule": rule_ans,
                "reason": f"{why} (a model said {got['choice']} at {pr:.0%}, under the {bar:.0%} bar)"}
    meaning = choices_desc.get(got["choice"])
    reason = f"{got['backend']} read it as {got['choice']} at {pr:.0%}" + (f": {meaning}" if meaning else "")
    return {"choice": got["choice"], "backend": got["backend"], "probability": pr, "model": model, "rule": rule_ans,
            "reason": reason}


def _use(p, text, use, rule_ans, why, uses, prompt, choices, backends, deadline, rows=None, *, local_input=False):
    """One untagged use (type or tier): the shadow row always, the model call only when the use is live and the
    project is not sensitive and time is left; otherwise the rule's answer, with the reason it stands."""
    from sampo import models
    rule = {"choice": rule_ans, "backend": "rule", "probability": RULE_P, "model": None, "rule": rule_ans}
    if p is None:  # no project: nothing to read, log or ask
        return dict(rule, reason=f"{why} (no project)")
    desc = choices if isinstance(choices, dict) else {}
    if rows is None:  # T-6458: a caller that files a task after this keeps the row to write with the task id
        row_id = models.shadow(p, use, text, rule_ans, local_input=local_input)  # T-2488: the rule's answer is the path; the exam scores models against it
    else:
        row = Row((use, text, rule_ans))
        row.local_input = local_input
        row.id = row_id = models.shadow_id(use)
        rows.append(row)
    live = _live_use(p, uses)
    if live is None:
        return dict(rule, reason=f"{why} (shadow: {use} is not yet proven live)")
    if _sensitive(p):
        return dict(rule, reason=f"{why} (a sensitive project asks no model)")
    if time.monotonic() >= deadline:
        return dict(rule, reason=f"{why} (no time left for a model)")
    if live[0].startswith("steward-"):
        prompt = c.fit(c.redact(c.plain(text)), TEXT)
    # a steward head's answer is not the chat model's: that row still waits for the night's own ask
    got, note = _ask(p, live, prompt, choices, rule_ans, backends, deadline, ref=row_id if live[0] == use else None,
                     local_input=local_input)
    return _settle(rule_ans, why, got, note, desc, live[2])


def classify(p, text, type_=None, tier=None, backends=None, timeout=TIMEOUT, rows=None, *, local_input=False):
    """{type, tier, left}: the type and the tier of the request `text`, each a verdict dict (choice, backend, probability,
    reason, rule, model); `left` is the seconds of the shared deadline still unspent. `backends` None means the user's own
    and loopback backends (models.own_backends). A named promotion restricts either pool to the winner. rows: a list the shadow
    rows (use, text, the rule's answer; .id the row id to write it under) are appended to instead of being written, for a
    caller that writes them with the task id once it has filed the task (T-6458). For a file or outside
    source, local_input confines both live uses to this machine, even if a LAN server is available."""
    text = str(text or "").strip()
    deadline = time.monotonic() + float(timeout)
    from sampo import models
    shadow_uses = models.shadow_uses()
    body = c.fit(c.redact(c.plain(text)), TEXT) if text else ""
    # the type: a tag stands; else the rule, asked of a live model, first so the tier reads the type it chose
    if type_:
        t = c.WORK_TAGS.get(str(type_).upper(), str(type_).upper())
        if t not in c.TYPES:
            raise ValueError(f"unknown type {type_!r}; one of {', '.join(c.TYPES)}")
        typed = {"choice": t, "backend": "user", "probability": 1.0, "model": None, "rule": TYPE_RULE,
                 "reason": "you tagged it"}
    elif not text:
        typed = {"choice": TYPE_RULE, "backend": "rule", "probability": RULE_P, "model": None, "rule": TYPE_RULE,
                 "reason": f"the rule: {TYPE_RULE}, the default for an untagged request (empty text)"}
    else:
        prompt = f"What kind of work is this request? Request: {body!r}"
        typed = _use(p, text, "intake-type", TYPE_RULE, f"the rule: no tag, so {TYPE_RULE}, the default",
                     TYPE_USES, prompt, shadow_uses["intake-type"], backends, deadline, rows, local_input=local_input)
    chosen = typed["choice"]
    # the tier: a tier the user passed stands; else the rule's guess_tier of the chosen type
    tier_rule = c.guess_tier(chosen, text) if text else "M"
    if tier:
        tt = str(tier).upper()
        if tt not in c.TIERS:
            raise ValueError(f"tier must be one of {', '.join(c.TIERS)}")
        tiered = {"choice": tt, "backend": "user", "probability": 1.0, "model": None, "rule": tier_rule,
                  "reason": "you passed the tier"}
    elif not text:
        tiered = {"choice": tier_rule, "backend": "rule", "probability": RULE_P, "model": None, "rule": tier_rule,
                  "reason": f"the rule: {tier_rule}, for an empty request"}
    else:
        prompt = f"How big is this {chosen} request? Request: {body!r}"
        tiered = _use(p, text, "intake-tier", tier_rule, f"the rule: size from the words and the type, {tier_rule}",
                      TIER_USES, prompt, shadow_uses["intake-tier"], backends, deadline, rows, local_input=local_input)
    return {"type": typed, "tier": tiered, "left": round(max(0.0, deadline - time.monotonic()), 3)}
