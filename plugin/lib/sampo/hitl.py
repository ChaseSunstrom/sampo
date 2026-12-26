"""T-10552: the stage table, the first layer of a human in the loop at any point (T-10494).

Seven stages (intake, plan, build, review, land, ship, outward) each have a mode: auto (go on), ask (a human says yes
first), notify (go on, tell a human after) or off (skip the stage). policy_for(p, stage, task) is the one function every
stage asks. It never returns none: a stage nobody set takes the default its autonomy level implies, so a project that sets
no stage behaves as it did before (standard autonomy holds an L plan and asks before a message goes outward; full asks
nothing).

The layers, nearest first (what each is, where it lives):
  task          the task's own key `stage_<name>` in its brief (a mode)
  project       the project's meta key `stages` ({stage: mode | {mode, timeout, on_timeout, channels}})
  machine       the machine profile's settings.json key `stages`, same shape (state/profile/settings.json, 0600)
  organization  settings.json key `org_stages` ({stage: mode}): a floor the machine's organization sets; it only tightens
  default       what the autonomy level implies (core.effective_autonomy)

How they combine: the nearest layer with a mode decides; but an ask in any layer beats an auto or a notify in a nearer
one (ask wins), and the table loosens only what the autonomy default asked: an entry of auto frees an L plan the default
held. The organization floor then raises the answer (auto < notify < ask < off) and never lowers it. A settings file that
exists but cannot be read fails closed: every stage asks, named as the organization's floor. Off is refused at build and
land, in every layer, because skipping either loses the work itself. The table is a softer layer above the guard: it
never opens a guard category, and the stricter of the two wins at the call that asks both.

The gate verb (sampo gate show | set | explain) reads and writes the project, machine and task layers; the organization
floor is only ever read (an agent that could lower it would loosen it).

Who may change the table (T-10552 security): tightening (a stricter mode, a stricter on-timeout, no channel dropped) is
free from anywhere. Loosening (a layer's own entry or the merged answer gets less strict, off or unset, a lower on-timeout
(deny > pause > proceed), a timeout that goes on sooner (shorter under proceed, longer otherwise), a dropped channel, at the
project, machine or task layer alike: a nearer ask never excuses a farther layer's loosening) takes the user's own words:
--why quotes one whole sentence of theirs (four words or more, cut at . ! ; and line breaks, an opening please or ok
aside) that orders it: an instruction verb (set, make, turn, switch...) with that stage and the mode it moves to (auto,
off, notify, unset, proceed, a timeout, a channel), no was, if or maybe in it, found in a signed, non-headless prompt of theirs on the ledger (the record `sampo ship auto on --why`
reads, T-5938), a plain ask (no question, no negation, short), at most a day old, spent once per prompt and stage across
all layers. What decides is that grant and the process's markers, never the folder it runs in: a lane's folder, the
lane pilot's environment markers (FOREMAN_ or SAMPO_ PILOT_HEADLESS, PILOT_LANE, PILOT_MAIN) and a moved state loosen
nothing, with or without words."""
import collections
import contextlib
import copy
import hashlib
import hmac
import json
import math
import os
import re
import secrets
import sys
import time

from sampo import core as c

STAGES = c.GATE_STAGES
MODES = ("auto", "ask", "notify", "off")
ON_TIMEOUT = ("pause", "deny", "proceed")
TIMEOUT_DEFAULT = 1800  # an ask from background work expires after 30 minutes unless a layer says otherwise
TIMEOUT_MAX = 7 * 86400
CHANNELS_MAX = 8
CHANNEL_DEFAULT = ["terminal"]
_CHANNEL = re.compile(r"[a-z0-9_-]{1,32}")
OFF_REFUSED = {"build": "skipping the build loses the work itself", "land": "skipping the land strands built work"}
RANK = {"auto": 0, "notify": 1, "ask": 2, "off": 3}  # how much a mode holds back: a floor takes the higher
LAYERS = ("task", "project", "machine", "organization", "default")
WRITABLE = ("project", "machine", "task")
GRANT_TTL = 86400  # a prompt older than a day grants no loosening
GRANT_KEEP = 200  # spent grants kept in meta (gate_grants), newest: each names its prompt, stage and entry
PLAIN_MAX = 400  # a prompt longer than this is a message about something else, not a plain ask
_NEGATION = re.compile(r"\b(?:not|never|no|don'?t|dont|without|cancel|stop|undo|revert|instead)\b", re.I)


# ---------------------------------------------------------------- reading the layers

def _settings():
    """(the machine's settings.json as a dict, whether it could be read). A missing file is no settings, read fine; one
    that is there and unreadable, not JSON, or not an object is not read: the caller fails closed."""
    from sampo import profile
    try:
        with open(profile.settings_path(), encoding="utf-8") as f:
            got = json.load(f)
    except FileNotFoundError:
        return {}, True
    except (OSError, ValueError, RecursionError):  # UnicodeDecodeError is a ValueError
        return {}, False
    return (got, True) if isinstance(got, dict) else ({}, False)


def _timeout(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v < 1:  # nan, 0, negative, under a second
        return None
    return int(min(v, TIMEOUT_MAX))  # min first: int(inf) raises, and json.load reads Infinity


def _channels(v):
    if not isinstance(v, list):
        return None
    names = [x for x in v if isinstance(x, str) and _CHANNEL.fullmatch(x)][:CHANNELS_MAX]
    return names or None


def _entry(stage, raw, label):
    """(the layer's entry {mode, timeout, on_timeout, channels} with None for what it lacks, or None when it holds
    nothing usable; a why line when something in it was ignored)."""
    if isinstance(raw, str):
        raw = {"mode": raw}
    if not isinstance(raw, dict):
        return None, None
    note, mode = None, raw.get("mode")
    if mode is not None and mode not in MODES:
        note, mode = f"{label}: {str(mode)[:40]!r} is not a mode ({', '.join(MODES)}); ignored", None
    elif mode == "off" and stage in OFF_REFUSED:
        note, mode = f"{label}: off refused at {stage} ({OFF_REFUSED[stage]}); ignored", None
    got = {"mode": mode, "timeout": _timeout(raw.get("timeout")),
           "on_timeout": raw.get("on_timeout") if raw.get("on_timeout") in ON_TIMEOUT else None,
           "channels": _channels(raw.get("channels"))}
    return (dict(got, granted=raw.get("granted")) if any(v is not None for v in got.values()) else None), note


class _Ctx:
    """What one or seven answers share: the brief, the project's meta, the machine's settings, the autonomy level."""

    def __init__(self, p, task):
        self.p = p
        self.b = task if isinstance(task, c.Brief) else (c.find_brief(p, task) if isinstance(task, str) and task else None)
        self.meta = c.read_meta(p)
        self.settings, self.readable = _settings()
        self.overridden = c.consent_overridden()  # T-5378: a session's own state grants nothing: only tightening is read
        self._autonomy = None
        self.worst = False  # a what-if read (loosens): the plan default holds as if some task of this project were L
        self.bare = False  # plan_freed: what the layers say without the autonomy default, which asks plan_freed itself
        self.strict = False  # plan_freed: an entry that frees a plan without the user's words does not count at all
        self.judging = False  # _loosens: a write is judged as if it had its words, else it would look like no loosening

    @property
    def autonomy(self):
        if self._autonomy is None:
            self._autonomy = c.effective_autonomy(self.p, self.meta)
        return self._autonomy

    def table(self, which):
        got = (self.meta if which == "project" else self.settings).get("stages")
        return got if isinstance(got, dict) and not self.overridden else {}


def _default(x, stage):
    """(the mode the autonomy level implies at this stage, its why line)."""
    if x.bare:
        return "auto", "default: not asked"
    a = x.autonomy
    if stage == "plan" and x.worst and a != "full":
        return "ask", f"default: {a} autonomy holds a large task's plan for the user's approval"
    if stage == "plan" and x.b is not None and c.needs_approval(x.b, a):
        return "ask", f"default: {a} autonomy holds {x.b.id}'s plan ({x.b.tier}) for the user's approval"
    if stage == "outward" and a != "full":
        return "ask", f"default: {a} autonomy asks before anything goes outward"
    return "auto", f"default: {a} autonomy asks nothing at {stage}"


def _worded(x, layer, stage, e):
    """Whether the user's own words set this entry: it carries the key of the signed prompt that granted it (set_stage), and that key
    is known here for this very entry (_known). For one written before the key was kept, the newest gate_set event of that entry
    holds the words and the same mode."""
    key = e.get("granted")
    if key is not None:
        return isinstance(key, str) and key.endswith(f":{stage}") and _known(x, layer, key, stage, e["mode"])
    task = x.b.id if layer == "task" and x.b is not None else None
    for ev in reversed(c.ledger_events(x.p, ["gate_set"])):
        d = ev.get("data") if isinstance(ev.get("data"), dict) else {}
        if (d.get("stage"), d.get("layer")) == (stage, layer) and (layer != "task" or ev.get("task") == task):
            return d.get("mode") == e["mode"] and d.get("granted_by") == "the user's words" and _orders(str(d.get("why") or ""), e["mode"])
    return False


def _orders(words, mode):
    """Whether these words name this mode, and no other one beside it: "from auto to ask" names auto and orders ask."""
    return not _says(words, [f"mode:{mode}"]) and not set(re.findall(rf"\b(?:{'|'.join(MODES)})\b", words.lower())) - {mode}


def _where(layer, task):
    """How a spent key names the entry it was used for."""
    return str(task).upper() if layer == "task" else layer


def _known(x, layer, key, stage, mode):
    """Whether the key was spent for this entry (meta gate_grants), or, once it left that list, is that of a prompt signed here that
    orders this: a key somebody wrote into a brief or a table proves nothing. The machine's entries name the project whose user said the words."""
    p, meta = x.p, x.meta
    if layer == "machine":
        slug, _, key = key.rpartition("/")
        if not re.fullmatch(r"[A-Za-z0-9][\w.-]*", slug, re.A):
            return False
        if slug != p.slug:
            p = c.Project(slug, "", os.path.join(c.projects_dir(), slug))
            meta = c.read_meta(p) if os.path.isdir(p.dir) else {}
    where = f"{key}:{_where(layer, x.b.id if x.b is not None else None)}"
    used = [d for d in meta.get("gate_grants") or [] if isinstance(d, str) and _spent([d], key)]
    if used:
        return where in used
    text = next((str(ev["data"].get("text") or "") for ev in c.genuine_prompts(p) if ev["data"]["mac"] == key.rpartition(":")[0]), "")
    return "?" not in text and not _NEGATION.search(text) and any(
        _instruction(s, stage) and _orders(s, mode) for s in _sentences(text))


def _own(x, stage):
    """What the layers below the organization say: (name, label, mode, lines, notes, layers), with the default when none does. An
    auto or a notify at plan that carries no words of the user's is ignored where the autonomy level holds the plan: it was
    free to write because nothing was held then (a smaller tier, full autonomy), and it must not free what is held now."""
    notes, layers = [], []  # layers: (name, label, entry), nearest first
    dmode, dwhy = _default(x, stage)
    sources = [("task", f"task {x.b.id} (key stage_{stage})" if x.b else None, _task_entry(x.b, stage) if x.b and not x.overridden else None),
               ("project", f"project (meta stages.{stage})", x.table("project").get(stage)),
               ("machine", f"machine profile (settings stages.{stage})", x.table("machine").get(stage))]
    for name, label, raw in sources:
        got, note = _entry(stage, raw, label) if label else (None, None)
        if note:
            notes.append(note)
        if (got and stage == "plan" and got["mode"] in ("auto", "notify") and not x.judging and (x.strict or dmode == "ask")
                and not _worded(x, name, stage, got)):
            notes.append(f"{label}: {got['mode']} without the user's own words frees no plan the autonomy level holds; ignored "
                         "(sampo gate set plan auto --why \"their words\")")
            got = dict(got, mode=None)
        if got:
            layers.append((name, label, got))
    explicit = [(n, lab, e) for n, lab, e in layers if e["mode"]]
    name, label, mode = ("default", None, dmode)
    lines = []
    if explicit:
        name, label, e = explicit[0]
        mode = e["mode"]
        asks = [(n, lab) for n, lab, e2 in explicit if e2["mode"] == "ask"]
        if mode in ("auto", "notify") and asks:  # ask wins: a nearer auto or notify does not loosen it
            lines.append(f"{asks[0][1]}: ask wins over {name}'s {mode}")
            name, label, mode = asks[0][0], asks[0][1], "ask"
    for n, lab, e in explicit:
        lines.append(f"{lab}: {e['mode']}" + (" (decides)" if n == name else ""))
    lines.append(dwhy + (" (decides)" if name == "default" else " (the table above it overrides)"))
    return name, label, mode, lines, notes, layers


def _task_entry(b, stage):
    """A task's own entry: its key holds the mode, and stage_<name>_granted the key of the words that set it."""
    raw, key = b.meta.get(f"stage_{stage}"), b.meta.get(f"stage_{stage}_granted")
    return {"mode": raw, "granted": key} if isinstance(raw, str) and key else raw


def _decide(x, stage):
    if stage not in STAGES:
        raise c.PolicyError(f"no stage {stage!r}: the stages are {', '.join(STAGES)}")
    name, label, mode, lines, notes, layers = _own(x, stage)
    floor = _floor(x, stage)
    if floor and RANK[floor[0]] > RANK[mode]:
        lines.insert(0, f"{floor[1]}: {floor[0]} tightens {mode}")
        name, label, mode = "organization", floor[1], floor[0]
    elif floor:
        lines.append(f"{floor[1]}: {floor[0]} (no tighter than {mode}; the floor only tightens)")
    fields = [e for n, lab, e in sorted(layers, key=lambda t: t[0] != name)]  # the deciding layer's first, then nearest
    pick = lambda key, default: next((e[key] for e in fields if e[key] is not None), default)  # noqa: E731
    return {"mode": mode, "timeout": pick("timeout", TIMEOUT_DEFAULT), "on_timeout": pick("on_timeout", "pause"),
            "channels": pick("channels", list(CHANNEL_DEFAULT)), "layer": name,
            "why": [f"decided by {name}: {mode}"] + notes + lines}


def _floor(x, stage):
    """(the organization floor's mode for the stage, its label), or None. An unreadable settings file, or a floor entry
    that is not a mode, reads as ask: a floor that cannot be read must not be a floor that is not there."""
    label = f"organization floor (settings org_stages.{stage})"
    if not x.readable:
        return "ask", "organization floor (settings file unreadable: every stage asks until it is fixed)"
    org = x.settings.get("org_stages")
    if org is None or stage not in (org if isinstance(org, dict) else {stage: None}):
        return None
    raw = org.get(stage) if isinstance(org, dict) else None
    if raw in MODES and not (raw == "off" and stage in OFF_REFUSED):
        return raw, label
    return "ask", label  # not a mode, or off at build or land (refused like any off there): hold for a human


def policy_for(p, stage, task=None):
    """The one function every stage asks: {"mode": auto|ask|notify|off, "timeout": seconds, "on_timeout": pause|deny|
    proceed, "channels": [names], "why": [layer lines], "layer": the deciding layer's name}. task: a Brief or a task id."""
    return _decide(_Ctx(p, task), stage)


def table(p, task=None):
    """Every stage's policy, in STAGES order, from one read of the layers."""
    x = _Ctx(p, task)
    return {s: _decide(x, s) for s in STAGES}


# ---------------------------------------------------------------- writing the layers

def _valid_fields(timeout, on_timeout, channels):
    if timeout is not None and _timeout(timeout) is None:
        raise c.PolicyError(f"--timeout is a number of seconds, 1 to {TIMEOUT_MAX}, not {timeout!r}")
    if on_timeout is not None and on_timeout not in ON_TIMEOUT:
        raise c.PolicyError(f"--on-timeout is one of {', '.join(ON_TIMEOUT)}, not {on_timeout!r}")
    if channels is not None and (len(channels) > CHANNELS_MAX or not all(isinstance(n, str) and _CHANNEL.fullmatch(n)
                                                                         for n in channels)):
        raise c.PolicyError(f"--channel names are at most {CHANNELS_MAX} words of a-z, 0-9, - and _ (32 characters each)")


def _merged(old, mode, timeout, on_timeout, channels, key=None):
    """The entry after a write. The words that granted its mode stay with it only while the mode does."""
    e = dict(old) if isinstance(old, dict) else ({"mode": old} if isinstance(old, str) else {})
    if key or e.get("mode") != mode:
        e.pop("granted", None)
    if key:
        e["granted"] = key
    e["mode"] = mode
    for k, v in (("timeout", timeout and int(min(timeout, TIMEOUT_MAX))), ("on_timeout", on_timeout), ("channels", channels)):
        if v:
            e[k] = v
    return e


def confinement(p, person=False):
    """Why this process may never loosen the table, or "": it runs in a lane's folder (or was handed a lane project), under
    the lane pilot's headless claude or with one of its environment markers set (either spelling, any non-empty value:
    the markers are what the pilot sets, and a child of it that unsets one is still a child), or reads a state a session
    moved (consent_overridden). Decided by the process, never by the cwd alone. person: asked of somebody no agent runs
    (agent_session told them apart): a terminal below a tmux server that was started in a lane is still theirs."""
    for name in c.BUILDER_MARKS:
        if os.environ.get(name) or c.env_get("SAMPO_" + name[len("FOREMAN_"):]):  # env_get: the SAMPO_ name or its twin
            return f"the lane pilot's environment ({name} is set)"
    if getattr(p, "lane", None) or c.caller_is_lane():
        return "a lane"
    if not person and (why := c.builder_why(p)):  # a cd to the main checkout leaves the lane's folder, not the session that sits in it
        return f"a builder's session: {why}"
    if c.consent_overridden():
        return "a session whose Sampo state was moved (its own consent is none)"
    return ""


LOOSE = {"off": -1, "auto": 0, "notify": 1, "ask": 2}  # how much a mode holds back, off the least: it skips the stage
ON_RANK = {"proceed": 0, "pause": 1, "deny": 2}  # deny holds most, proceed goes on without an answer
# the words a quote may use for each kind of loosening (it must name every kind its write makes)
KIND_WORDS = {"mode:auto": ("auto", "automatic", "automatically"), "mode:notify": ("notify", "notified", "notification"),
              "mode:off": ("off", "skip", "skipped"), "mode:ask": ("ask",),
              "unset": ("unset", "remove", "clear", "reset", "delete", "default"),
              "on_timeout:proceed": ("proceed", "proceeds", "continue", "go on"), "on_timeout:pause": ("pause",),
              "on_timeout:deny": ("deny",), "timeout": ("timeout", "time out", "wait", "longer", "shorter", "seconds", "minutes", "hours"),
              "channel": ("channel", "channels")}


def _eff(e):
    """A layer's entry with what it lacks filled by the plain defaults, so two entries compare field by field."""
    e = e or {}
    return {"mode": e.get("mode") or "auto", "timeout": e.get("timeout") or TIMEOUT_DEFAULT,
            "on_timeout": e.get("on_timeout") or "pause", "channels": e.get("channels") or list(CHANNEL_DEFAULT)}


def _slack(before, after, unset=False):
    """The ways `after` holds less back than `before` (each a {mode, timeout, on_timeout, channels} dict), as (kind, line)
    pairs. Mode, on-timeout and timeout are judged together: with on-timeout proceed in effect a shorter timeout goes on
    sooner, so it is the loosening there, and a stricter on-timeout excuses the timeout that goes with it."""
    out = []
    bm, am = before["mode"], after["mode"]
    if LOOSE[am] < LOOSE[bm]:
        out.append(("unset" if unset else f"mode:{am}",
                    f"off skips the stage" if am == "off" else f"{am} is less strict than {bm}"))
    bo, ao = before["on_timeout"], after["on_timeout"]
    if ON_RANK[ao] < ON_RANK[bo]:
        out.append((f"on_timeout:{ao}", "on-timeout proceed goes on without an answer" if ao == "proceed"
                    else f"on-timeout {ao} holds less than {bo}"))
    if ON_RANK[ao] <= ON_RANK[bo]:
        if (ao == "proceed" and after["timeout"] < before["timeout"]) or (ao != "proceed" and after["timeout"] > before["timeout"]):
            out.append(("timeout", f"a timeout of {after['timeout']}s instead of {before['timeout']}s goes on sooner"
                        if ao == "proceed" else f"a timeout of {after['timeout']}s is longer than {before['timeout']}s"))
    if set(before["channels"]) - set(after["channels"]):
        out.append(("channel", "a channel is dropped"))
    return out


def _layer_entry(x, stage, layer):
    raw = x.b.meta.get(f"stage_{stage}") if layer == "task" and x.b is not None else x.table(layer).get(stage)
    return _entry(stage, raw, layer)[0]


def _loosens(p, stage, mode, layer, task, timeout, on_timeout, channels):
    """The ways this write makes the table less strict, as (kind, line) pairs (empty: it only tightens or changes nothing).
    Two judgements, both must be clean: the layer's own entry before and after (a nearer ask hides a looser write at a
    farther layer, which surfaces the day the nearer entry goes), and the merged answer before and after over all the
    layers (the plan default taken at its strictest for the project and machine layers: a table entry there frees every
    L plan)."""
    x = _Ctx(p, task if layer == "task" else None)
    x.worst = layer != "task"
    x.judging = True
    x.overridden = False  # a moved state folder hides the layers a write would loosen: judge the write against them all
    before, own_before = _decide(x, stage), _eff(_layer_entry(x, stage, layer))
    if layer == "project":
        x.meta = dict(x.meta, stages=_edited(x.meta.get("stages"), stage, mode, timeout, on_timeout, channels))
    elif layer == "machine":
        x.settings = dict(x.settings, stages=_edited(x.settings.get("stages"), stage, mode, timeout, on_timeout, channels))
    elif x.b is not None:
        x.b.meta = {k: v for k, v in x.b.meta.items() if k != f"stage_{stage}"}
        if mode != "unset":
            x.b.meta[f"stage_{stage}"] = mode
    after, own_after = _decide(x, stage), _eff(_layer_entry(x, stage, layer))
    got = _slack(own_before, own_after, mode == "unset") + _slack(before, after, mode == "unset")
    if mode == "unset":  # one thing let go of: the entry, with whatever it held
        return [("unset", "; ".join([f"unset removes the {layer} layer's entry"] + [line for _, line in got]))] if got or \
            any(own_before[k] != own_after[k] for k in own_before) else []
    seen = {}
    for kind, line in got:
        seen.setdefault(kind, line)
    return list(seen.items())


def _says(quote, kinds):
    """The kinds of loosening the quote does not name (it must say what it lets go of: auto, off, notify, unset, proceed,
    a timeout, a channel)."""
    return [k for k in kinds if not any(re.search(rf"\b{re.escape(w)}\b", quote, re.I) for w in KIND_WORDS[k])]


_SENTENCE_STOP = re.compile(r"[.!;\n\r…․。．！；‼⁇-⁉।؛]+")
_FILLER = re.compile(r"^(?:(?:please|pls|ok|okay|hey|so|now|then|and|also|just|kindly|alright)\b[\s,:-]*)+", re.I)
_INSTRUCTION = re.compile(r"\b(?:set|make|turn|switch|change|put|let|move|mark|flip|allow|run|go|use|keep|leave|have)\b", re.I)
# a sentence that tells what was, what might be, or asks what if, is no instruction (the same words in a command pass)
_NARRATIVE = re.compile(r"\b(?:was|were|been|is|are|am|had|has|did|if|whether|unless|when|would|could|might|maybe|perhaps|"
                        r"think|guess|wonder|wish|hope|yesterday|earlier|before|already)\b", re.I)


def _sentences(text):
    """The sentences of a prompt, each lowercased with its space folded, its quotes and its opening filler (please, ok,
    and) cut. Cut at . ! ; a line break and their unicode forms: an abbreviation splits too, which only refuses more."""
    out = []
    for part in _SENTENCE_STOP.split(text):
        s = _FILLER.sub("", " ".join(part.split()).strip(" \"'“”`,:-")).strip(" \"'“”`,:-").lower()
        if s:
            out.append(s)
    return out


def _instruction(sentence, stage):
    """Whether the sentence is an order about the stage: the stage named, an instruction verb, no narrative or doubt."""
    return bool(re.search(rf"\b{stage}\b", sentence) and _INSTRUCTION.search(sentence) and not _NARRATIVE.search(sentence))


def _spent(done, key):
    return any(d == key or d.startswith(key + ":") for d in done)  # an older key also named the layer: it spends the pair


def _user_quote(p, why, stage, kinds=()):
    """(the quote, its spend key) when `why` is four words or more, names the stage and each thing the write lets go of
    (kinds: the target mode, proceed, a timeout, a channel), and sits inside a plain ask of the user's own on the ledger;
    else raises PolicyError naming what is missing. A prompt counts when its MAC verifies and it is not a program's
    (genuine_prompts; the flag rule of standing_ship_quote), is short, has no question mark and no negation, is at most
    GRANT_TTL old, and has not been spent for this stage (in any layer: one prompt is one loosening)."""
    quote = " ".join(str(why or "").split()).strip("\"'“”`")
    ask = (f"loosening the stage table takes the user's own words: --why \"<four words or more the user said about the "
           f"{stage} stage>\"")
    if len(quote.split()) < 4:
        raise c.PolicyError(f"{ask} (got {len(quote.split())} words)")
    if not re.search(rf"\b{stage}\b", quote, re.I):
        raise c.PolicyError(f"{ask}: the quote must name the {stage} stage")
    missing = _says(quote, kinds)
    if missing:
        raise c.PolicyError(f"{ask}: the quote must also name what it lets go of ({', '.join(KIND_WORDS[k][0] for k in missing)})")
    wanted = _sentences(c.redact(quote))  # the ledger holds the prompt redacted
    if len(wanted) != 1 or not _instruction(wanted[0], stage):
        raise c.PolicyError(f"{ask}: the quote must be one whole sentence of theirs that orders it (set, make, turn or "
                            f"switch the {stage} stage to the mode), not a fragment, two sentences or a remark about the stage")
    want, old, spent = wanted[0], False, False
    done = c.read_meta(p).get("gate_grants")
    done = set(x for x in done if isinstance(x, str)) if isinstance(done, list) else set()
    for e in reversed(c.genuine_prompts(p)):  # newest first
        data = e.get("data") or {}
        text, flag = data.get("text"), data.get("headless")
        if not isinstance(text, str) or flag is True or not isinstance(data.get("mac"), str):
            continue
        if flag is not False and not str(e.get("ts") or "") < c.PROMPT_FLAG_FROM:
            continue
        norm = " ".join(text.split())
        if want not in _sentences(text) or len(norm) > PLAIN_MAX or "?" in norm or _NEGATION.search(norm):
            continue
        at = c.parse_ts(e.get("ts"))
        if at is None or time.time() - at.timestamp() > GRANT_TTL:
            old = True
            continue
        key = f"{data['mac']}:{stage}"
        if _spent(done, key):
            spent = True
            continue
        return c.redact(quote)[:300], key
    detail = ("the prompt that holds it is older than a day: ask again" if old else
              "the prompt that holds it was already used for this stage" if spent else
              "no plain ask of theirs holds that text (a question, a negation, a long message or a program's prompt is none): "
              f"I looked in the signed `prompt` events on {p.slug}'s ledger")
    raise c.PolicyError(f"{ask}: {detail}")


def set_stage(p, stage, mode, layer="project", task=None, timeout=None, on_timeout=None, channels=None,
              why=None, confined="", granted=False):
    """Set (or, with mode "unset", remove) one stage's entry in the project, machine or task layer. Refuses off at build
    and land, an unknown stage, mode or field, the organization layer, and any loosening (see the module doc) that has
    neither the user's words (why: the quote) nor granted=True (the caller already holds the user's yes: a verified reply,
    never a flag a verb passes on its own say) and from a confined process (confined: confinement()'s reason) always.
    Returns the policy afterwards."""
    if stage not in STAGES:
        raise c.PolicyError(f"no stage {stage!r}: the stages are {', '.join(STAGES)}")
    if layer == "organization":
        raise c.PolicyError("the organization floor is the organization's own (settings org_stages): this verb never writes it, "
                            "since an agent that could lower it would loosen it")
    if layer not in WRITABLE:
        raise c.PolicyError(f"no layer {layer!r} to write: {', '.join(WRITABLE)}")
    if mode != "unset" and mode not in MODES:
        raise c.PolicyError(f"no mode {mode!r}: {', '.join(MODES)}, or unset")
    if mode == "off" and stage in OFF_REFUSED:
        raise c.PolicyError(f"{stage} can't be off: {OFF_REFUSED[stage]}; ask holds it for a human instead")
    _valid_fields(timeout, on_timeout, channels)
    fields = timeout is not None or on_timeout is not None or channels is not None
    if layer == "task" and fields:
        raise c.PolicyError("a task key holds a mode only: set the timeout, on-timeout and channels on the project or machine")
    if fields and mode == "unset":
        raise c.PolicyError("unset removes the entry: it takes no --timeout, --on-timeout or --channel")
    if layer == "task" and not task:
        raise c.PolicyError("--task ID names the task whose key to set")
    if layer == "task" and not c.find_brief(p, task):
        raise c.PolicyError(f"no task {task} in {p.slug}")
    loosens = [] if granted else _loosens(p, stage, mode, layer, task, timeout, on_timeout, channels)
    quote = key = None
    frees = stage == "plan" and mode in ("auto", "notify")  # the key kept with such an entry frees large plans: its words must order that
    if frees and why and not granted and not confined and not _orders(str(why), mode):
        raise c.PolicyError(f"the user's words for the plan stage must order {mode} itself and name no other mode, whatever else they "
                            f"change (a timeout, a channel): --why \"<their sentence that sets the plan stage to {mode}>\"",
                            then=f"ask the user for one sentence of their own that sets the plan stage to {mode}, then run this again with it in --why")
    if loosens:
        if confined:
            who, _, cause = confined.partition(": ")
            raise c.PolicyError(f"{who} never loosens the stage table ({'; '.join(line for _, line in loosens)}): only the "
                                "user's own session does, on their words (--why); from here only a stricter mode, a stricter "
                                f"on-timeout or more channels may be set{'. This call counts as one: ' + cause if cause else ''}")
        quote, key = _user_quote(p, why, stage, [k for k, _ in loosens])
    elif why and frees and not confined and not granted:
        # nothing is held now (a small task, full autonomy): the words are kept with the entry, for the plan it holds later
        quote, key = _user_quote(p, why, stage, [f"mode:{mode}"])
    with c.lock(p.dir):
        meta = c.read_meta(p)
        if key:  # spent first, under the lock: a second run of the same words finds it gone
            if _spent(set(x for x in meta.get("gate_grants") or [] if isinstance(x, str)), key):
                raise c.PolicyError(f"the user's words for the {stage} stage were already used: ask again")
            meta["gate_grants"] = ([x for x in meta.get("gate_grants") or [] if isinstance(x, str)]
                                   + [f"{key}:{_where(layer, task)}" + (f":{mode}" if stage == "plan" and not frees else "")])[-GRANT_KEEP:]
        if layer == "task":
            b = c.find_brief(p, task)
            if key or b.meta.get(f"stage_{stage}") != mode:
                b.meta.pop(f"stage_{stage}_granted", None)
            if mode == "unset":
                b.meta.pop(f"stage_{stage}", None)
            else:
                b.meta[f"stage_{stage}"] = mode
            if key and mode != "unset":
                b.meta[f"stage_{stage}_granted"] = key
            c.save_brief(p, b)
            c.export_mirror(p)
        elif layer == "project":
            meta["stages"] = _edited(meta.get("stages"), stage, mode, timeout, on_timeout, channels, key)
            if not meta["stages"]:
                del meta["stages"]
        else:
            _write_machine(stage, mode, timeout, on_timeout, channels, key and f"{p.slug}/{key}")
        if layer == "project" or key:
            c.write_meta(p, meta)
        c.log_event(p, "gate_set", task=task if layer == "task" else None,
                    data={"stage": stage, "mode": mode, "layer": layer, "timeout": timeout, "on_timeout": on_timeout,
                          "channels": channels, "loosened": bool(loosens),
                          "granted_by": "the user's words" if quote else "the caller's grant" if loosens else None,
                          "why": quote})
    return policy_for(p, stage, task)


def _edited(table_, stage, mode, timeout, on_timeout, channels, key=None):
    out = dict(table_) if isinstance(table_, dict) else {}
    if mode == "unset":
        out.pop(stage, None)
    else:
        out[stage] = _merged(out.get(stage), mode, timeout, on_timeout, channels, key)
        if stage == "plan" and mode in ("auto", "notify") and not key and not _same_mode(table_, stage, mode):
            out[stage]["granted"] = ""  # written without words: never taken for an entry from before the key was kept (_worded)
    return out


def _same_mode(table_, stage, mode):
    old = table_.get(stage) if isinstance(table_, dict) else None
    return (old.get("mode") if isinstance(old, dict) else old) == mode


def _write_machine(stage, mode, timeout, on_timeout, channels, key=None):
    from sampo import profile
    folder = profile.folder()
    os.makedirs(folder, mode=0o700, exist_ok=True)
    with c.lock(folder):
        got, ok = _settings()
        if not ok:  # never write over a file that could not be read: the user's other keys are in it
            raise c.PolicyError(f"{profile.settings_path()} can't be read as a JSON object: fix it by hand first")
        got["stages"] = _edited(got.get("stages"), stage, mode, timeout, on_timeout, channels, key)
        if not got["stages"]:
            del got["stages"]
        state_path = profile.settings_path()  # <state_dir>/profile/settings.json, the machine's own file
        c.write_atomic(state_path, json.dumps(got, sort_keys=True) + "\n")
        os.chmod(state_path, 0o600)


# ---------------------------------------------------------------- the verb

def _line(stage, got):
    extra = f", {got['timeout']}s then {got['on_timeout']} via {','.join(got['channels'])}" if got["mode"] == "ask" else ""
    return f"{stage:<8} {got['mode']:<6} {got['layer']}{extra}"


# A channel tells a person elsewhere that a stage waits (T-10555); it never takes the answer. deliver(p, card, text) raises
# when it could not. Whoever reads a file, a page or an agent's terminal is not proven to be the person, so no text that goes
# out holds the ask's command, and nothing that comes back over one of the four built-ins is read. An answer counts from a person
# at a terminal, from their own typed prompt, and as a signed reply to a connector they paired (sampo connect answers): that
# one's message alone carries a one-time code, and the reply needs both the code and the pair's signing key (answer_reply).
Channel = collections.namedtuple("Channel", "name status deliver")
CHANNELS = {}  # name -> Channel: the four built-ins below; a connector or a test registers its own


def register(name, deliver, status=None):
    """Add a channel. status(p) says (ready, word) for `sampo gate channels` and `sampo gate test`."""
    if not _CHANNEL.fullmatch(name):
        raise ValueError(f"channel name {name!r}: a-z, 0-9, - and _, at most 32")
    CHANNELS[name] = Channel(name, status or (lambda p: (True, "registered")), deliver)


def channel_status(p, name):
    """Local capability check. Never prompt, invoke a configured command or infer a person's consent."""
    if name in CHANNELS:
        ready, status = CHANNELS[name].status(p)
        return {"name": name, "ready": ready, "status": status, "accepts_approval": ready and name == "terminal"}
    meta = c.read_meta(p)
    targets = meta.get("notify_to")
    ready = any(isinstance(t, dict) and t.get("connector") == name for t in (targets if isinstance(targets, list) else []))
    was = ready and isinstance(meta.get("stage_replies"), dict) and name in meta["stage_replies"]
    paired = False
    if was:
        from sampo.connectors import inbound
        paired = inbound.pair_of(p, name) is not None
    return {"name": name, "ready": ready, "status": "connector, takes signed replies" if paired else
            "connector, its settings changed since it was paired, so it answers nothing" if was else "connector" if ready else "unknown",
            "accepts_approval": paired}


def _terminal_status(p):
    ready = bool(sys.stdin and sys.stdin.isatty() and not agent_session(p))
    return ready, "available" if ready else "unavailable"


def _terminal_deliver(p, card, text):
    """The verb's own error stream. A confined process (a lane, a headless pilot) has nobody at the other end."""
    if confinement(p, person=True) or not (os.environ.get("CLAUDECODE") or (sys.stdin and sys.stdin.isatty())):
        raise OSError("no person at this terminal")
    out = sys.__stderr__ or sys.stderr
    out.write(text + "\n")
    out.flush()


def _notify_status(p):
    value = c.read_meta(p).get("notify")
    ready = isinstance(value, str) and bool(value.strip())
    return ready, "configured" if ready else "unset"


def _notify_deliver(p, card, text):
    from sampo import serve
    if not _notify_status(p)[0]:
        raise OSError("no notify command is set")
    serve._notify(p, text)
    got = c.read_meta(p).get("notify_result")
    if not (isinstance(got, dict) and got.get("ok") is True):
        raise OSError(str(got.get("error") if isinstance(got, dict) else "no result")[:120])


def inbox_path(p):
    return os.path.join(p.dir, "ask-inbox.txt")


def _inbox_deliver(p, card, text):
    fd = os.open(inbox_path(p), os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0), 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        f.write(f"{c.now()} {text}\n")


def _page_status(p):
    from sampo.factory import serve as fserve
    return (True, "configured") if fserve.known_hub_url() else (False, "unavailable")


def _page_path(p):
    return os.path.join(p.dir, "page-asks.json")


def _page_deliver(p, card, text):
    ready, why = _page_status(p)
    if not ready:
        raise OSError(why)
    row = {"id": card["id"], "text": text, "expires": card["expires"], "note": bool(card.get("note"))}
    with c.lock(p.dir, timeout=5):  # two asks told at once are both kept
        c.write_atomic(_page_path(p), json.dumps([*page_asks(p), row][-ASK_KEEP:]), mode=0o600)


def page_asks(p):
    """What the hub's Queue page lists as waiting (live.feeds carries it): [{id, text, expires, note}], these fields alone.
    An ask leaves when it is answered or its time is over. A sensitive project lists nothing."""
    if c.read_meta(p).get("sensitive"):
        return []
    try:
        with open(_page_path(p), encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError):
        return []
    open_, now = {a["id"] for a in pending_asks(p)}, time.time()
    return [{k: r.get(k) for k in ("id", "text", "expires", "note")} for r in rows if isinstance(r, dict) and (
        isinstance(r.get("expires"), (int, float)) and r["expires"] > now if r.get("note") else r.get("id") in open_)] \
        if isinstance(rows, list) else []


register("terminal", _terminal_deliver, _terminal_status)
register("notify-command", _notify_deliver, _notify_status)
register("inbox-file", _inbox_deliver, lambda p: (os.access(p.dir, os.W_OK), "available"))
register("page", _page_deliver, _page_status)


def _connector_deliver(p, name, text):
    """One line to a connector the person made a target of run messages (sampo connect notify-to NAME), as role:notify: the
    person's own grant there is what lets it go out, and a connector that is no target is no channel."""
    from sampo import serve
    from sampo.connectors import gateway, registry
    targets = serve._targets_by_name(c.read_meta(p).get("notify_to")).get(name) or []
    if len(targets) != 1:
        raise OSError("no such channel" if not targets else "two notify targets of that name")
    path = registry.store_path(p)
    conn = registry.get(path, name)
    res = gateway.call(path, name, targets[0]["action"], serve._notify_args(conn, targets[0], text), "role:notify",
                       timeout=serve.TARGET_TIMEOUT, expected=conn, ledger=lambda ev: c.log_event(p, "connector_call", data=ev))
    if res.status != "done":
        raise OSError(f"{res.status}: {res.error}" if res.error else res.status)


CONNECTOR_CHARS = 220  # of an ask's text in a connector's message; the reply's code comes after it


def _screened(text):
    return c.redact_local(c.redact(c.plain(" ".join(str(text).split()))), c.private_terms())


def deliver(p, card, text, channels, codes=None):
    """[(channel, "" or why it failed)] of one message, each channel of its setting tried in order: a failure is recorded and
    the next one is tried. A name that is no built-in channel is a connector (_connector_deliver). codes: {channel: the
    one-time code its reply carries}, added to that channel's text alone (T-10555). The text is one line without secrets,
    paths of this machine or the user's private words, and an unreadable list of those stops the message
    (PrivateTermsUnreadable). A sensitive project sends nothing at all."""
    if c.read_meta(p).get("sensitive"):
        return []
    text = c.fit(_screened(text), 280)
    out = []
    for name in channels:
        code = (codes or {}).get(name) or ""
        try:
            if name not in CHANNELS:
                _connector_deliver(p, name, c.fit(text, CONNECTOR_CHARS) + (f" Reply yes or no with code {code}." if code else ""))
            else:
                send = CHANNELS[name].deliver  # by its own name: the text is screened above, once
                send(p, card, text)
            why = ""
        except Exception as e:  # noqa: BLE001  one channel's fault never costs the next one
            said = f"{e}" or type(e).__name__
            why = c.sender_error(said.replace(code, "[code]") if code else said)
        out.append((name, why))
    c.log_event(p, "ask_sent", task=card.get("task"),
                data={"id": card["id"], "stage": card["stage"], "sent": [n for n, w in out if not w], "failed": {n: w for n, w in out if w}})
    return out


def _cmd_rules(args, p, words):
    """sampo gate rules | rules ask STAGE [TYPE] [TIER] | rules drop ID. An ask rule tightens and is free to add; an allow rule is
    only ever saved by the person's "always". Dropping an ask rule loosens, so it takes a person at a terminal."""
    from sampo import cli
    if words[:1] == ["ask"] and 2 <= len(words) <= 4:
        stage, more = words[1], [w.upper() for w in words[2:]]
        types, tier = [w for w in more if w in c.TYPES], [w for w in more if w in c.TIERS]
        if stage not in STAGES or len(types) > 1 or len(tier) > 1 or len(types) + len(tier) != len(more):
            raise cli.UsageError(f"sampo gate rules ask STAGE [TYPE] [TIER]: STAGE is {', '.join(STAGES)}")
        text = f"always ask at the {stage} stage{f' for {types[0]} tasks' if types else ''}{f' from tier {tier[0]} up' if tier else ''}"
        with c.lock(p.dir):
            meta = c.read_meta(p)
            rule = _add_rule(meta, {"id": secrets.token_hex(4), "effect": "ask", "stage": stage, "tool": "*", "types": types or None,
                                    "tier": tier[0] if tier else None, "text": text, "by": "sampo gate rules"})
            c.write_meta(p, meta)
        _log(p, "gate_rule", data={"id": rule["id"], "text": rule["text"], "stage": stage, "by": rule["by"]})
        return cli.out(args, rule, f"Rule {rule['id']}: {rule['text']}.")
    if words[:1] == ["drop"] and len(words) == 2:
        with c.lock(p.dir):
            meta = c.read_meta(p)
            rule = next((r for r in meta.get("stage_rules") or [] if isinstance(r, dict) and r.get("id") == words[1]), None)
            if rule is None:
                raise c.PolicyError(f"no rule {words[1]} (sampo gate rules lists them)", then="sampo gate rules")
            if rule.get("effect") != "allow" and (why := _person_here(p)):
                raise c.PolicyError(f"dropping a rule that asks loosens the stage, so only the user does it, in their own terminal ({why})",
                                    then=f"the user runs sampo gate rules drop {words[1]} in their own terminal; until then the stage keeps asking")
            meta["stage_rules"] = [r for r in meta["stage_rules"] if r is not rule]
            c.write_meta(p, meta)
        _log(p, "gate_rule", data={"id": words[1], "text": f"dropped: {rule.get('text')}", "stage": rule.get("stage"), "by": "sampo gate rules"})
        return cli.out(args, {"dropped": words[1]}, f"Rule {words[1]} dropped.")
    if words:
        raise cli.UsageError("sampo gate rules | rules ask STAGE [TYPE] [TIER] | rules drop ID")
    rules = [r for r in c.read_meta(p).get("stage_rules") or [] if _rule_ok(r)]
    return cli.out(args, {"rules": rules}, "\n".join(f"{r['id']} {r['effect']:<5} {c.plain(r['text'])}" for r in rules) or
                   "no rules (answer an ask with always ID to save one)")


def cmd_gate(args):
    """sampo gate show [STAGE] [--task ID] | set STAGE MODE [--machine | --task ID] [--timeout S] [--on-timeout X]
    [--channel NAME]... [--why "the user's words"] | explain STAGE [--task ID] | pending | answer ID yes|no|always | rules |
    log [N].  Tightening is free; loosening needs --why, a quote of the user's own signed prompt, and never comes from a lane
    or a headless pilot."""
    from sampo import cli
    action, words = args.action or "show", list(args.words or [])
    inspect = action in ("channels", "test", "digest")
    p = cli.resolve(args, create=not inspect)
    task = getattr(args, "task", None)
    if inspect:
        if (args.machine or args.channel or args.timeout is not None or args.on_timeout or args.why is not None
                or (action == "channels" and words) or (action == "digest" and (words or task))
                or (action == "test" and (task or len(words) != 1 or not _CHANNEL.fullmatch(words[0])))):
            raise cli.UsageError("sampo gate channels [--task ID] | test NAME | digest")
        if action == "digest":
            if args.json:
                return cli.out(args, _digest(c.read_meta(p)), None)
            return show_digest(p, lambda line: print(line, flush=True))
        note = "Local checks only. A configured command is never executed by this check. Only a person at a terminal can answer."
        if action == "test":
            got = channel_status(p, words[0])
            cli.out(args, got, f"{words[0]} {got['status']}\n{note}")
            return int(not got["ready"])
        stages = {s: pol["channels"] for s, pol in table(p, task).items()}
        names = ["terminal", "notify-command", "inbox-file", "page"]
        names.extend(name for channels in stages.values() for name in channels)
        checks = {name: channel_status(p, name) for name in dict.fromkeys(names)}
        lines = [f"{k} {v['status']}" for k, v in checks.items()]
        lines.extend(f"{stage}  {' → '.join(channels)}" for stage, channels in stages.items())
        return cli.out(args, {"stages": stages, "channels": checks}, "\n".join([*lines, note]))
    if action == "set":
        if len(words) != 2:
            raise cli.UsageError("sampo gate set STAGE MODE [--machine | --task ID] [--timeout S] [--on-timeout "
                                 f"{'|'.join(ON_TIMEOUT)}] [--channel NAME]: MODE is {', '.join(MODES)} or unset")
        if getattr(args, "machine", False) and task:
            raise cli.UsageError("--machine and --task name two layers: set one at a time")
        layer = "machine" if getattr(args, "machine", False) else "task" if task else "project"
        got = set_stage(p, words[0], words[1], layer=layer, task=task, timeout=args.timeout, on_timeout=args.on_timeout,
                        channels=args.channel or None, why=getattr(args, "why", None), confined=confinement(p))
        return cli.out(args, dict(got, stage=words[0], set_in=layer),
                       f"{words[0]} {words[1]} in the {layer} layer; now {got['mode']} (decided by {got['layer']}).")
    if action == "pending":  # T-10553: the open asks; never a token (only its hash is stored, and that is not shown either)
        _, more = _file_asks(p, None, False)  # the waiting tasks' asks are here even when no run has filed them yet
        if not _person_here(p):  # a person reads this list: they are told of what is on it
            for a in pending_asks(p):
                _edit_card(p, a["id"], lambda x: (_mark_told(x, time.time()), x.update(shown=True)))  # the list below cuts nothing
        rows = [{**{k: a.get(k) for k in ("id", "stage", "task", "tool", "params", "expires")}, "by_id": bool(a.get("subject"))}
                for a in pending_asks(p)]
        tail = [f"{more} more task{'s wait' if more > 1 else ' waits'} behind these: each is asked about once one of these is answered"] if more else []
        return cli.out(args, {"pending": rows, "more": more}, "\n".join([
            f"{r['id']} {r['stage']:<8} {r['task']} {r['tool']} expires {time.strftime('%H:%M:%S', time.localtime(r['expires']))}"
            + (f"\n  {c.plain(str(r['params']['title']))}" if (r["params"] or {}).get("title") else "")
            + (f"\n  {c.plain(str(r['params']['changed']))}" if (r["params"] or {}).get("changed") else "")
            + (f"\n  it would use the connectors {c.plain(str(r['params']['connectors']))}" if (r["params"] or {}).get("connectors") else "")
            + (f"\n  in your own terminal: {c.plain(str(r['params']['command']))}" if (r["params"] or {}).get("command") else "")
            + (f"\n  or type as your own prompt: yes {r['id']}, no {r['id']} or always {r['id']}" if r["by_id"] else "")
            + (f"\n  {SHIP_COVERS}" if r["by_id"] and r["stage"] == "ship" else "")
            for r in rows] + tail) or "no open asks")
    if action == "answer":  # T-10554: a person at a terminal
        if len(words) != 2 or words[1] not in ASK_ANSWERS:
            raise cli.UsageError("sampo gate answer ID yes|no|always (sampo gate pending lists the ids)")
        note = answer_here(p, words[0].lower(), words[1])
        return cli.out(args, {"id": words[0], "answer": words[1], "note": note}, note)
    if action == "log":  # T-10559
        if len(words) > 1 or words and not words[0].isdecimal():
            raise cli.UsageError("sampo gate log [N]: the newest N rows (50)")
        rows = action_log(p, max(1, int(words[0])) if words else 50)
        return cli.out(args, {"log": rows}, "\n".join(
            " ".join(c.plain(str(x)) for x in (r["at"], r["what"], r["stage"], r["task"] or "", r["id"] or "", r["detail"]) if x)
            + (f" (by {c.plain(str(r['by']))})" if r["by"] else "") for r in rows) or "nothing on the log")
    if action == "rules":  # T-10557
        return _cmd_rules(args, p, words)
    if action == "explain":
        if len(words) != 1:
            raise cli.UsageError(f"sampo gate explain STAGE [--task ID]: STAGE is {', '.join(STAGES)}")
        got = policy_for(p, words[0], task)
        return cli.out(args, dict(got, stage=words[0]),
                       f"{words[0]}: {got['mode']} (decided by {got['layer']}; {got['timeout']}s then {got['on_timeout']} "
                       f"via {', '.join(got['channels'])})\n" + "\n".join(f"  {w}" for w in got["why"]))
    if len(words) > 1:
        raise cli.UsageError(f"sampo gate show [STAGE] [--task ID]: STAGE is {', '.join(STAGES)}")
    if words and words[0] not in STAGES:
        raise cli.UsageError(f"no stage {words[0]!r}: the stages are {', '.join(STAGES)}")
    rows = table(p, task)
    rows = {words[0]: rows[words[0]]} if words else rows
    cli.out(args, {"stages": rows}, "\n".join(_line(s, g) for s, g in rows.items())
            + "\n(sampo gate explain STAGE names each layer that spoke; sampo gate set STAGE MODE changes one)")


# ---------------------------------------------------------------- the gate a person or agent meets (T-13430)

HOLD_RANK = {"auto": 0, "notify": 1, "ask": 2, "off": 3}  # the stricter mode holds more: auto < notify < ask < off
APPROVAL_FD_ENV = "FOREMAN_LAND_APPROVAL_FD"  # the read end of the approval pipe the approver opened (not a file, not a nonce)
APPROVAL_PID_ENV = "FOREMAN_LAND_APPROVER"  # the pid of the process that wrote it: this one (an exec) or its parent (a spawn)
APPROVAL_ACK_ENV = "FOREMAN_LAND_APPROVAL_ACK"  # a spawn's ack pipe: the child writes one byte once it has spent the approval
APPROVAL_MAX = 60000  # Upper bound in bytes. The actual pipe can be smaller.


def agent_session(p=None):
    """The reason an agent (Claude Code, or a lane pilot's builder) runs this process, or "": an agent's marker in the
    environment (automations.AGENT_ENV, any CLAUDE* marker but the user's own config folder), a claude process above this
    one (a pty wrapper such as script -c keeps it; an `env -u` cannot blank it), or a confined process (confinement)."""
    from sampo import automations
    if any(os.environ.get(k) for k in automations.AGENT_ENV) or \
            any(k.startswith("CLAUDE") and k != "CLAUDE_CONFIG_DIR" for k in os.environ):
        return "an agent's environment marker is set"
    if automations._claude_above():
        return "an agent's process runs this shell"
    if p is not None:
        return confinement(p, person=True)
    return ""


def _terminal_yes(question):
    """A person's yes at a real terminal. The question goes to stderr, so a caller that captured stdout still shows it."""
    if not sys.stdin.isatty():
        return False
    out = sys.__stderr__ or sys.stderr
    out.write(question)
    out.flush()
    return sys.stdin.readline().strip().lower() in ("y", "yes")


# T-10556. Only stage counts, never command text, task ids or approvals. A decision to proceed need not
# mean an operation succeeded. The digest is local and only a person's successful terminal read drains it.
def _counts(meta):
    counts = meta.get("stage_counts")
    return {s: counts[s] for s in STAGES if isinstance(counts, dict)
            and type(counts.get(s)) is int and 0 < counts[s] <= 10**9}


def _digest(meta):
    counts = _counts(meta)
    pending = sum(counts.values())
    due = pending >= 5 or "outward" in counts
    return {"due": due, "pending": pending, "stages": counts if due else {}}


def _notify_decision(p, stage):
    try:
        with c.lock(p.dir, timeout=0.2):
            meta = c.read_meta(p)
            counts = _counts(meta)
            counts[stage] = min(counts.get(stage, 0) + 1, 10**9)
            meta["stage_counts"] = counts
            c.write_meta(p, meta)
    except (OSError, ValueError, c.LockTimeout):
        print("sampo gate: could not record a notify decision", file=sys.stderr)
        return
    try:
        send_digest(p)
    except (OSError, ValueError, c.LockTimeout, c.PolicyError) as e:  # a notify stage never holds, nor does its message
        print(f"sampo gate: the digest was not sent ({type(e).__name__})", file=sys.stderr)


def _digest_line(counts):
    return "Notify decisions  " + ", ".join(f"{s} {n}" for s, n in counts.items())


def send_digest(p):
    """T-10556: the due digest, once, over the channels its stages name beside the terminal (a person's `sampo gate digest`
    reads it there). The queue is cleared only when one of them took it; an empty or a small queue sends nothing. Returns
    the channels that took it."""
    meta = c.read_meta(p)
    digest = _digest(meta)
    if not digest["due"]:
        return []
    channels = dict.fromkeys(ch for s in digest["stages"] for ch in policy_for(p, s)["channels"] if ch != "terminal")
    if not channels:
        return []
    card = {"id": "digest", "stage": "digest", "task": None, "expires": time.time() + 7 * 86400, "note": True}
    took = [n for n, why in deliver(p, card, f"Sampo, {p.slug}: {_digest_line(digest['stages'])}", channels) if not why]
    if took:
        _drain(p, meta, digest["stages"], wait=5)  # it is out: a busy lock must not leave it queued, to be told again
    return took


def _drain(p, meta, counts, wait=0.2):
    """Take the counts a reader saw out of the queue, unless another reader took that batch first."""
    with c.lock(p.dir, timeout=wait):
        current = c.read_meta(p)
        if current.get("stage_ack") != meta.get("stage_ack"):
            return
        remainder = {s: n - counts.get(s, 0) for s, n in _counts(current).items() if n > counts.get(s, 0)}
        current.update(stage_counts=remainder, stage_ack=os.urandom(8).hex())
        c.write_meta(p, current)


def show_digest(p, emit):
    meta = c.read_meta(p)
    digest = _digest(meta)
    if not digest["due"]:
        return
    counts = digest["stages"]
    consume = sys.stdout.isatty() and sys.stdin and sys.stdin.isatty() and not agent_session(p)
    emit(_digest_line(counts))
    if consume:  # no lock during terminal I/O
        _drain(p, meta, counts)


ABSENT_S = 12 * 3600  # T-10556: no prompt and no reply for this long: the person is away, and a stage that asks stops asking


def last_heard(p):
    """The epoch of the person's last own prompt (genuine_prompts: signed, never a program's) or answer at a terminal or over a
    paired channel (meta stage_heard), None when there is neither."""
    rows = c.genuine_prompts(p)
    at = c.parse_ts(rows[-1].get("ts")) if rows else None
    heard = c.read_meta(p).get("stage_heard")
    seen = [at.timestamp()] if at else []
    return max(seen + ([float(heard)] if type(heard) in (int, float) and heard <= time.time() else []), default=None)


def _same_ask(p, stage, tasks, verb, subject=None):
    """The open asks of this stage, tasks and verb. subject: only the ask about exactly this state (an ask about a tip that
    has moved is about something else)."""
    return [a for a in pending_asks(p) if (a.get("stage"), a.get("task"), a.get("tool")) == (stage, tasks, verb)
            and (subject is None or a.get("subject", "") == subject)]


def _task_words(ids):
    return ",".join(sorted(str(i) for i in ids if i)) or None


def _log(p, event, task=None, data=None):
    """One line of the action log (sampo gate log). A ledger that can't be written never stops the verb it tells about."""
    try:
        c.log_event(p, event, task=task, data=data)
    except (OSError, ValueError, c.LockTimeout) as e:
        print(f"sampo gate: {event} not logged ({type(e).__name__})", file=sys.stderr)


def _drop_asks(p, gone):
    """Take the asks with these ids off the list."""
    if gone:
        with c.lock(p.dir, timeout=2):
            meta = c.read_meta(p)
            meta["pending_asks"] = [a for a in meta.get("pending_asks") or [] if not isinstance(a, dict) or a.get("id") not in gone]
            c.write_meta(p, meta)


def _paused(p, stage, tasks, channels):
    """Whether the asking stages are paused because the person is away (T-10556): then no ask goes out. The first look that
    finds them away tells it once and keeps the open asks."""
    if c.read_meta(p).get("stage_absent"):  # only the person ends it (_back)
        return True

    def away():
        heard = last_heard(p)
        return heard is not None and time.time() - heard >= ABSENT_S
    if not away():
        return False
    c.private_terms()  # an unreadable list stops the note: then it stops the pause too, before either
    with c.lock(p.dir):  # judged again: a prompt, or another verb held at the same moment, may have come first
        meta = c.read_meta(p)
        if meta.get("stage_absent"):
            return True
        if not away():
            return False
        meta["pending_asks"] = [dict(a, kept=True) for a in _live(meta.get("pending_asks"), time.time())]
        meta["stage_absent"] = time.time()
        c.write_meta(p, meta)
    card = {"id": "absent", "stage": stage, "task": tasks, "expires": time.time() + 7 * 86400, "note": True}
    deliver(p, card, f"Sampo, {p.slug}: no word from you for {ABSENT_S // 3600} h, so the stages that ask are paused; "
                     f"{len(meta['pending_asks'])} ask(s) kept. Your next prompt in a session on this machine resumes them.",
            [ch for ch in channels if ch != "terminal"])
    return True


TELL_AGAIN_S = 600  # an ask no channel took is tried again after this long, not each round


def _edit_card(p, ask_id, change):
    """change(card) on the open ask with this id, under the lock."""
    with c.lock(p.dir, timeout=5):
        meta = c.read_meta(p)
        for a in meta.get("pending_asks") or []:
            if isinstance(a, dict) and a.get("id") == ask_id:
                change(a)
        c.write_meta(p, meta)


def _mark_told(a, now):
    """The person was told of this ask: its time runs from here, and only from here may it end in a yes or a no (_expire)."""
    if not a.get("told"):
        a.update(told=now, expires=now + (a.get("secs") or TIMEOUT_DEFAULT))
        a.pop("late", None)
        a.pop("kept", None)


def _untold(a):
    """Whether an open ask should be told now: nobody was yet, and the last try is not fresh."""
    return not a.get("told") and time.time() - (a.get("tried") or 0) >= TELL_AGAIN_S


def _uses_note(uses, limit):
    """(what a text says about the connectors a plan would use, whether it names them all). Never a part of the list, which would
    read like all of it: a yes gives a task its connectors only once all of them were shown (_answer_in)."""
    if len(uses) <= limit:
        return f"it would use {uses}", True
    return f"it would use {uses.count(', ') + 1} connector entries, all hidden here", False


def _tell_ask(p, card, what, channels, uses=""):
    """The ask over its channels, with a new one-time code for each that may answer it: the names that took it. The terminal
    counts as telling the person only when one sits there: an agent's session prints for the agent. uses: the connectors a plan
    would use, named when the message can carry them all."""
    remote = [ch for ch in channels if ch != "terminal"]
    codes = _reply_codes(p, remote, card["stage"], card.get("tier")) if card.get("subject") else {}
    hashes = {ch: _token_hash(code) for ch, code in codes.items()}
    _edit_card(p, card["id"], lambda a: a.update(reply=hashes, tried=time.time()))
    how = f"sampo gate answer {card['id']} yes" if card.get("subject") else "sampo gate pending names the command that asks for your yes"
    said = lambda note: (f"Sampo, {p.slug}: ask {card['id']}: {what}{note}. Answer in your own terminal on that machine: {how}.")  # noqa: E731
    text, whole = said(f" ({_uses_note(uses, CONNECTOR_CHARS)[0]})" if uses else ""), False
    if uses:
        whole = uses in text and len(text) <= CONNECTOR_CHARS and _screened(text) == text
        text = text if whole else said(f" ({_uses_note(uses, 0)[0]})")
    took = [n for n, why in deliver(p, card, text, channels, codes) if not why]
    told = any(ch != "terminal" for ch in took) or "terminal" in took and not _person_here(p)

    def record(a):
        a["reply"] = {ch: h for ch, h in hashes.items() if ch in took}  # not sent, or held as a draft here: that code answers nothing
        if told:
            _mark_told(a, time.time())
            if whole:
                a["shown"] = True
    _edit_card(p, card["id"], record)
    return took


def ask_away(p, stage, ids, verb, command, pol, subject="", tips=None, each=False):
    """File the ask of a held stage and tell the person over the channels the stage names (T-10555): what the held line adds
    about it, "" for a sensitive project and for a stage left on the terminal alone whose ask has no subject (its held line is
    the ask). One ask per stage, verb, tasks and subject is open at a time, so a loop that meets the same hold tells nothing
    again. With the person away (ABSENT_S) no ask goes out: the asking stages pause with one note, and the open asks are kept
    until the person is heard again (T-10556). The hold itself never lifts here. subject: what the yes would cover (_subject);
    with one the ask is answered by its id, without one only at the verb's own terminal prompt. tips: {id: tip} of a land's
    lanes; each: the answer is about each of them by itself."""
    remote = [ch for ch in pol["channels"] if ch != "terminal"]
    if c.read_meta(p).get("sensitive") or not (remote or subject):
        return ""
    tasks = _task_words(ids)
    try:
        if remote and _paused(p, stage, tasks, pol["channels"]):
            return "; you are away: the asking stages are paused, and their asks are kept"
        card = next(iter(_same_ask(p, stage, tasks, verb, subject)), None)
        if card and card.get("told") and remote:
            return "; it was told already and waits for you" + _by_id(card)
        if card and remote and not _untold(card):
            return "; no channel took the ask yet (sampo gate channels)" + _by_id(card)
        if card is None:
            _drop_asks(p, {a["id"] for a in _same_ask(p, stage, tasks, verb)})  # about a tip that moved: nothing left to answer
            card, _ = open_ask(p, stage, tasks, verb, {"command": command}, timeout=pol["timeout"], answerable=False,
                               subject=subject, on_timeout=pol["on_timeout"], tips=tips, lanes=tips if each else None)
        if not remote:
            return _by_id(card)
        covers = f"; {SHIP_COVERS}" if subject and stage == "ship" else ""
        took = _tell_ask(p, card, f"{verb} waits at the {stage} stage{f' ({tasks})' if tasks else ''}{covers}", pol["channels"])
        return (f"; told over {', '.join(took)}" if took else "; no channel took the ask (sampo gate channels)") + _by_id(card)
    except (OSError, ValueError, c.LockTimeout, c.PolicyError) as e:
        return f"; the ask was not sent ({type(e).__name__})"


SHIP_COVERS = "a yes covers the end result, not each commit"


def _by_id(card):
    more = f"; {SHIP_COVERS}" if card.get("stage") == "ship" else ""
    return f"; or the user types yes {card['id']} as their own prompt, then the same command runs once{more}" if card.get("subject") else ""


def _close_ask(p, stage, ids, verb, subject):
    """A person said yes at the terminal: the ask that waited for it leaves the list, and the yes is kept as one that a run used
    (stage_spent), so that an older no is told from one they say while this run is under way (_taken_back)."""
    tasks = _task_words(ids)
    try:
        asked = {a["id"] for a in _same_ask(p, stage, tasks, verb)}
        _drop_asks(p, asked)
        tips = {i: _lane_at(p, i) for i in sorted({str(i) for i in ids if i})} if stage == "land" else {}
        row = {"id": next(iter(sorted(asked)), secrets.token_hex(4)), "stage": stage, "task": tasks, "tool": verb, "subject": subject,
               "answer": "yes", "by": "terminal", "at": time.time(), **({"tips": tips} if tips and _set_subject(tips) == subject else {})}
        with c.lock(p.dir, timeout=10):
            meta = c.read_meta(p)
            used = [a for a in meta.get("stage_spent") or [] if isinstance(a, dict) and a.get("id") != row["id"]]
            meta["stage_spent"] = [*used, row][-SPENT_KEEP:]
            c.write_meta(p, meta)
    except (OSError, ValueError, c.LockTimeout) as e:
        print(f"sampo gate: this yes was not kept ({type(e).__name__}); an older no to the same work may still hold it", file=sys.stderr)
    _log(p, "ask_answered", task=tasks, data={"stage": stage, "tool": verb, "answer": "yes", "by": "terminal"})


def asks(p, stage, task_ids, verb):
    """Whether this verb will ask at the stage: what a caller finds out for the ask alone (the remote's main) is worth it then."""
    return _effective(p, stage, list(task_ids) or [None], verb)[0]["mode"] == "ask"


def stage_hold(p, stage, task_ids, verb, command, approved=False, pushed=None, base=None, prompt=True, yes=None, each=False):
    """None to let the verb go on, else the one line that holds it. The strictest mode among the tasks' stage answers
    decides (policy_for, never copied here), then the rules the person's "always" saved (_ruled). An ask is answered at a
    real terminal by a person, or by its id (their own typed prompt, sampo gate answer, a signed reply over a paired
    channel): that yes covers exactly the lane tips a land takes, or the change a ship pushes (pushed: its commit, base: where the
    caller just found the remote's main; without both only the terminal prompt answers), once (give_back). An
    agent session never answers it, and the line names the user's own ways. task_ids: a list (or one id, or None for the
    project's answer). approved: a valid approval covering these lanes answers an ask (never an off: the table's off holds
    whatever approval is presented). prompt=False: a run under way asks by the ask's id alone and never waits at a terminal.
    yes: a list that gets what the person's yes covered (_subject) when one was used now, and nothing when the stage let it
    through unasked: only this read of the mode knows which. each: a land that can take some of these lanes and leave others, so an
    answer to its ask is one about each lane at its tip (_about)."""
    ids = list(task_ids) if isinstance(task_ids, (list, tuple)) else [task_ids]
    pol, rule = _effective(p, stage, ids or [None], verb)
    mode, layer = pol["mode"], pol["layer"]
    if mode in ("auto", "notify"):
        if mode == "notify":
            _notify_decision(p, stage)
        if rule or layer != "default":
            _log(p, "rule_answer" if rule else "auto_pass", task=_task_words(ids),
                 data={"stage": stage, "tool": verb, "mode": mode, "by": layer})
        return None
    if mode == "ask":
        if approved:
            return None
        _SPENT.pop((p.dir, stage, _task_words(ids), verb), None)
        subject = _subject(p, stage, ids, pushed, base)
        said = _verdict(p, stage, _task_words(ids), verb, subject)
        yes = [] if yes is None else yes
        if said and said["answer"] == "yes":
            yes.append(subject)
            return None
        agent = agent_session(p)
        if prompt and not agent and _terminal_yes(f"{verb}: the {stage} stage asks ({layer}). Type yes to go on: "):
            _close_ask(p, stage, ids, verb, subject)
            yes.append(subject)
            return None
        if said:
            who = "nobody answered in time" if said.get("by") == "timeout" else "you said no"
            return (f"{verb}: held: the {stage} stage asks ({layer}) and {who} (ask {said['id']}); "
                    f"sampo gate answer {said['id']} yes, in your own terminal, changes it")
        # a person who was asked here and did not say yes has answered: no ask follows them elsewhere
        tips = {i: _lane_at(p, i) for i in sorted({str(i) for i in ids if i})} if stage == "land" else {}
        tips = tips if tips and _set_subject(tips) == subject else None  # one moved since: the answer is about the set as it was
        asked = ask_away(p, stage, ids, verb, command, pol, subject, tips, each and len(ids) > 1) if agent or not prompt or not (sys.stdin and sys.stdin.isatty()) else ""
        if agent:
            return (f"{verb}: held: the {stage} stage asks ({layer}), and an agent session ({agent}) never answers it; "
                    f"the user runs `{command}` in their own terminal and types yes at the prompt{asked}")
        return f"{verb}: held: the {stage} stage asks ({layer}); a person answers yes at a terminal, nothing ran{asked}"
    return f"{verb}: held: the {stage} stage is {mode} ({layer}), nothing ran"


# ---------------------------------------------------------------- answers by an ask's id, and saved rules (T-10554, T-10555, T-10557)
# An ask with a subject (a digest of what the yes would cover) is answered by its id. The id is no secret: what makes an answer
# count is who gives it (_resolve: the person's own typed prompt; answer_here: a person at a real terminal; answer_reply: a
# signed reply with a one-time code). meta stage_answers keeps them. A yes to a land or a ship covers one run of it; a yes to a
# task's intake, plan or build stands as long as the request or the plan it was about is the same. No answer and no rule touches
# a guard category: those stay sampo ask's.

ANSWER_KEEP = 200
SPENT_KEEP = 20  # the newest yeses that runs used (meta stage_spent): a no to one's id still counts while its run is under way
RULES_MAX = 20
RULE_CHARS = 1000
REPLY_TRIES = 5  # wrong codes until an ask takes no reply over a channel any more
ASKS_OPEN = 5  # asks of waiting tasks open at a time: a long queue asks about its first tasks, not about all of them
TASK_TOOL = "task"
ASK_BY_ID = re.compile(r"(yes|no|always)\s+([0-9a-f]{8})")


def _finger(*parts):
    return hashlib.sha256("\0".join(str(x) for x in parts).encode("utf-8", "replace")).hexdigest()[:32]


def _tip(p, ref):
    return c.full_sha(c._git(p.root, "rev-parse", "--verify", f"{ref}^{{commit}}", fresh=True, timeout=10).strip())


def _pushed(p, sha, base):
    """What a push of this commit changes on the remote's main, which its caller just found at base: each file with its new content.
    The same change picked onto a main that moved elsewhere is the same, so a yes to it is not old by the time the push is due.
    "" when base is not known here or the commit does not hold it (no such push goes through)."""
    if not c.full_sha(sha or "") or not c.full_sha(base or "") or _tip(p, sha) != sha or _tip(p, base) != base:
        return ""
    if c._git(p.root, "merge-base", base, sha, fresh=True, timeout=10).strip() != base:
        return ""
    diff = c._git(p.root, "diff", "--raw", "--no-abbrev", "--no-renames", base, sha, fresh=True, timeout=30)
    return _finger("push", diff) if diff.strip() else ""


def _lane_at(p, tid):
    """The tip of what a land of this task puts on the trunk: its lane's branch, or a big task's own (it has no lane). "" when
    there is none or git can't say."""
    try:
        b = c.find_brief(p, str(tid))
        branch = "" if b is None else f"big/{b.id}" if c.is_big(b) else str(b.meta.get("lane_branch") or f"foreman/{b.id}")
        return _tip(p, f"refs/heads/{branch}") or "" if branch else ""
    except (OSError, ValueError):
        return ""


def _subject(p, stage, ids, pushed=None, base=None):
    """What a yes to a verb covers: the tips of the lanes a land takes, or what a ship pushes (pushed: the commit, base: where the
    remote's main is). "" when git can't say, or for a verb that has no such thing: then only the verb's own terminal prompt
    answers."""
    try:
        if stage == "ship":
            return _pushed(p, pushed, base)
        names = sorted({str(i) for i in ids if i})
        if stage != "land" or not names:
            return ""
        parts = ["land"]
        for name in names:
            sha = _lane_at(p, name)
            if not sha:
                return ""
            parts += [name, sha]
        return _finger(*parts)
    except (OSError, ValueError):
        return ""


def task_subject(b, stage):
    """What a yes to a task's stage covers: the request (intake), or its plan as written (plan and build)."""
    if stage == "intake":
        return _finger(stage, b.id, b.title, b.section("Raw request"))
    return _finger(stage, b.id, b.title, b.tier, *sorted(str(x) for x in b.meta.get("scope") or []), "uses", *sorted(_uses(b)), "plan",
                   *(b.section(x) for x in ("Interpretation", "Approach (options → choice → why)", "Non-goals")),
                   *(a.text for a in b.acceptance()), *(s.text for s in b.steps()),
                   # a race's side is also the option it is told to build, and holds the grants of the task it was copied from
                   *(("race", b.section("Race"), b.type, *_grants(b)) if b.meta.get("race_of") else ()))


def _grants(b):
    return sorted(str(x) for x in b.meta.get("allow") or [])


def _covers(b):
    """The parts of a task's plan (task_subject), kept with its ask so that the next ask can say what changed since. Words for a
    person only: a yes covers the exact plan, whatever these say."""
    short = lambda *parts: _finger(*parts)[:12]  # noqa: E731
    return {"head": short(b.title, b.tier), "scope": sorted(str(x) for x in b.meta.get("scope") or []), "uses": sorted(_uses(b)),
            "plan": short(*(b.section(x) for x in ("Interpretation", "Approach (options → choice → why)", "Non-goals"))),
            "criteria": [short(a.text) for a in b.acceptance()], "steps": [short(s.text) for s in b.steps()],
            **({"option": short(b.section("Race")), "grants": _grants(b)} if b.meta.get("race_of") else {})}


def _changed(was, b):
    """What changed in this task's plan since `was` (_covers), in words, or "". A new step or criterion is quoted: it is an order
    to the next builder, or a command Sampo runs."""
    now, out = _covers(b), []
    if now["head"] != was.get("head"):
        out.append("its title or tier changed")
    old, new = was.get("scope") or [], now["scope"]
    if old and not new:
        out.append("its scope was taken away, so nothing bounds it")
    elif more := [x for x in new if x not in old]:
        out.append("its scope got " + c.joinmore(more, 3))
    elif new != old:
        out.append("its scope lost " + c.joinmore([x for x in old if x not in new], 3))
    if more := [x for x in now["uses"] if x and x not in (was.get("uses") or [])]:
        out.append("it would use " + c.joinmore(more, 3))
    if more := [x for x in now.get("grants") or [] if x not in (was.get("grants") or [])]:
        out.append("it was granted " + c.joinmore(more, 3))
    if now["plan"] != was.get("plan") or now.get("option") != was.get("option"):
        out.append("its plan was written anew")
    for what, one, texts in (("criteria", "criterion", [a.text for a in b.acceptance()]), ("steps", "step", [s.text for s in b.steps()])):
        before = was.get(what) or []
        if gone := collections.Counter(before) - collections.Counter(now[what]):
            out.append(f"{sum(gone.values())} of its {what} changed or went")
        out += [f"a new {one}: {c.fit(c.plain(t), 80)}" for t, mark in zip(texts, now[what]) if mark not in before][:3]
    return "; ".join(out)


# A rule: {id, effect, stage, tool, types, tier, text, by, at}. allow answers the same later ask without a person; ask makes the
# stage ask. ask wins over allow, and an organization's rules (settings org_rules) can only ask.

def _rule_ok(r):
    return (isinstance(r, dict) and r.get("effect") in ("allow", "ask") and r.get("stage") in STAGES
            and isinstance(r.get("tool"), str) and isinstance(r.get("id"), str) and isinstance(r.get("text"), str)
            and len(r["text"]) <= RULE_CHARS and (r.get("types") is None or isinstance(r["types"], list))
            and (r.get("tier") is None or r["tier"] in c.TIERS))


def _fits(r, stage, tool, b):
    if r["stage"] != stage or r["tool"] not in (tool, "*"):
        return False
    if r.get("types") is not None and (b is None or b.type not in r["types"]):
        return False
    if r.get("tier") is None:
        return True
    # an allow reaches up to its tier, an ask from its tier up
    return b is not None and (c.at_least(r["tier"], b.tier) if r["effect"] == "allow" else c.at_least(b.tier, r["tier"]))


def _ruled(x, stage, tool, briefs):
    """The rule that decides here, or None: an ask rule that fits any of the tasks, else an allow for every one of them."""
    org = x.settings.get("org_rules")
    if org is not None:
        org = [dict(r, id="org") if isinstance(r, dict) else r for r in org] if isinstance(org, list) else [None]
        if not all(_rule_ok(r) for r in org):  # rules that can't be read must not be rules that are not there
            return {"id": "org", "effect": "ask", "text": "the organization's rules can't be read: every stage asks until they are fixed"}
    own = [] if x.overridden else [r for r in x.meta.get("stage_rules") or [] if _rule_ok(r)]
    for r in [r for r in org or [] if r["effect"] == "ask"] + own:
        if r["effect"] == "ask" and any(_fits(r, stage, tool, b) for b in briefs):
            return r
    allows = [next((r for r in own if r["effect"] == "allow" and _fits(r, stage, tool, b)), None) for b in briefs]
    return allows[0] if allows and all(allows) else None


def _with_rule(pols, rule):
    """(the strictest of these policies as the rule leaves it, the allow rule that freed it or None). An organization's floor
    is never freed by a rule."""
    pol = max(pols, key=lambda x: HOLD_RANK[x["mode"]])
    if not rule:
        return pol, None
    layer = f"rule {rule['id']}: {rule['text']}"
    if rule["effect"] == "ask":
        return (dict(pol, mode="ask", layer=layer) if HOLD_RANK[pol["mode"]] < HOLD_RANK["ask"] else pol), None
    if pol["mode"] == "ask" and not any(q["layer"] == "organization" and q["mode"] in ("ask", "off") for q in pols):
        return dict(pol, mode="auto", layer=layer), rule
    return pol, None


def _effective(p, stage, ids, tool):
    """The policy of a verb over these tasks (a None id: the project's own answer), rules counted: see _with_rule."""
    return _with_rule([policy_for(p, stage, t) for t in ids],
                      _ruled(_Ctx(p, None), stage, tool, [c.find_brief(p, i) if i else None for i in ids]))


def _word_on(p, x, lane, tip):
    """Whether the person's word x is about this lane's work at `tip`. A no counts unless git shows that the work is other work; a
    yes only where git proves that it is the same."""
    if lane not in str(x.get("task") or "").split(","):
        return False
    at = (x.get("tips") or {}).get(lane) or (tip if x.get("subject") == _set_subject({lane: tip}) else "")
    root = c.main_worktree(p.root) or p.root
    if at == tip or x.get("answer") == "yes":
        return at == tip or bool(at) and _same_work(root, at, tip)
    old, new = ([_on_main(root, t), _own_commits(root, t)] if t else ["", None] for t in (at, tip))
    return "" in (old[0], new[0]) or None in (old[1], new[1]) or old[0] == new[0] or old[1] == new[1]


def _unrefused(p, meta, a):
    """A yes no person gave holds only as long as no person has said no about the same thing. What is left of such a yes, or of the
    ask it would come from: `a` itself, fewer lanes where each is answered by itself, or None. The person's newest own answer at
    this stage decides, to whatever verb: at the ship stage about the same push, whatever the task. Asked when the time of an ask
    is over (_expire) and again when the yes is used (_verdict)."""
    stage, tips = a.get("stage"), a.get("tips") or {}
    said = [x for x in meta.get("stage_answers") or [] if isinstance(x, dict) and x.get("stage") == stage and x.get("by") != "timeout"]

    def refused(hits):
        last = max(hits, key=lambda x: (_when(x, math.inf if x.get("answer") != "yes" else -math.inf), x.get("answer") != "yes"), default=None)
        return last is not None and last.get("answer") != "yes"
    if stage != "land":
        return None if refused([x for x in said if x.get("subject") == a["subject"] and (stage == "ship" or x.get("task") == a.get("task"))]) else a
    left = {i: t for i, t in tips.items() if not refused([x for x in said if _word_on(p, x, i, t)])}
    return None if not left else a if left == tips else _part(a, left) if a.get("lanes") else None


def _taken_back(p, lanes):
    """What says that the person said no to one of these lanes {id: tip} since the yes that the run under way spent, or "": their newest own
    word about that very work is a no. A run's gates take minutes, and people change their minds in them."""
    meta = c.read_meta(p)
    land = lambda rows: [a for a in rows or [] if isinstance(a, dict) and a.get("stage") == "land"]  # noqa: E731
    said = [a for a in land(meta.get("stage_answers")) if a.get("by") != "timeout"]
    no = {}
    for i, tip in lanes.items():
        since = max((_when(a, -math.inf) for a in land(meta.get("stage_spent")) if i in str(a.get("task") or "").upper().split(",")), default=-math.inf)
        words = [a for a in said if _when(a, math.inf) >= since and _word_on(p, a, i, tip)]
        last = max(words, key=lambda a: (_when(a, math.inf if a.get("answer") != "yes" else -math.inf), a.get("answer") != "yes"), default=None)
        if last is not None and last.get("answer") != "yes":
            no.setdefault(str(last.get("id")), []).append(i)
    return "; ".join(f"you said no (ask {ask}) to {', '.join(ids)} while this run was under way" for ask, ids in no.items())


def _asks_git(meta, a):
    """Whether _unrefused compares commits for this overdue ask: a person spoke about one of its lanes at another tip."""
    tips = a.get("tips") or {}
    return a.get("stage") == "land" and any(
        i in str(x.get("task") or "").split(",") and (x.get("tips") or {}).get(i) != t
        for x in meta.get("stage_answers") or [] if isinstance(x, dict) and x.get("stage") == "land" and x.get("by") != "timeout"
        for i, t in tips.items())


def _expire(p, meta, now, hook=False):
    """Settle the asks whose time is over, in meta (the caller holds the lock and saves it): pause keeps the ask, late but still
    open to an answer; deny is a no; proceed is a yes, when the stage's setting still says proceed today. An ask nobody was
    told about only pauses, whatever its setting. One without a subject just leaves, as it did. hook: the prompt hook asks, which
    is stopped after five seconds: an ask that git has to judge first is left for the next command, so that what the person typed
    is recorded. Returns the ledger rows for _log_expired."""
    rows, keep = [], []
    for a in meta.get("pending_asks") or []:
        if not isinstance(a, dict) or not isinstance(a.get("expires"), (int, float)):
            continue
        if a["expires"] > now or a.get("kept") is True:
            keep.append(a)
            continue
        if not a.get("subject"):
            continue
        how = a.get("on_timeout") if a.get("on_timeout") in ON_TIMEOUT else "pause"
        if how == "proceed" and any(policy_for(p, a["stage"], t or None)["on_timeout"] != "proceed"
                                    for t in str(a.get("task") or "").split(",")):
            how = "pause"
        if not a.get("told"):  # nobody was told, so silence says nothing: neither a yes nor a no
            how = "pause"
        if how == "proceed" and hook and _asks_git(meta, a):
            keep.append(a)
            continue
        if how == "proceed":  # silence is no word over a no of the person's own
            free = _unrefused(p, meta, a)
            how, a = ("proceed", free) if free else ("pause", a)
        rows.append({"id": a["id"], "stage": a["stage"], "tool": a["tool"], "task": a.get("task"), "outcome": how, "by": "timeout"})
        if how == "pause":
            keep.append(dict(a, kept=True, late=True))
        else:
            _keep_answer(meta, a, "yes" if how == "proceed" else "no", "timeout", now)
            if how == "deny" and (gone := _take_back(p, meta, a, f"no answer to ask {a['id']} in time")):
                rows[-1]["took_back"] = gone
    meta["pending_asks"] = keep
    return rows


def _log_expired(p, rows):
    """The ledger rows of _expire, and for each proceed a decision row the final report lists. The caller holds the lock."""
    for row in rows:
        r = dict(row)
        task = r.pop("task")
        _log(p, "ask_expired", task=task, data=r)
        if r["outcome"] == "proceed":
            from sampo import cli
            try:
                cli._write_decision(p, f"{r['tool']} goes on at the {r['stage']} stage with no answer to ask {r['id']}",
                                    "its setting says proceed when nobody answers in time", "waiting longer",
                                    "outward" if r["stage"] in ("ship", "outward") else "costly", task=task, locked=True)
            except (OSError, ValueError, c.LockTimeout) as e:
                print(f"sampo gate: the decision to go on was not recorded ({type(e).__name__})", file=sys.stderr)


def _settle(p):
    """_expire under the lock, when an ask is past its time."""
    now = time.time()
    if not any(isinstance(a, dict) and isinstance(a.get("expires"), (int, float)) and a["expires"] <= now and not a.get("kept")
               for a in c.read_meta(p).get("pending_asks") or []):
        return
    with c.lock(p.dir, timeout=5):
        meta = c.read_meta(p)
        rows = _expire(p, meta, now)
        c.write_meta(p, meta)
        _log_expired(p, rows)


def _set_subject(lanes):
    """What _subject says of a land of these lanes at these tips."""
    return _finger("land", *(x for i in sorted(lanes) for x in (i, lanes[i])))


def _part(said, lanes):
    """The ask's answer for these of its lanes alone."""
    return dict(said, tips=lanes, lanes=lanes, task=_task_words(lanes), subject=_set_subject(lanes))


def _about(a, tasks, subject):
    """Whether an answer is about exactly this: the same tasks and subject, or one lane at the tip its ask named."""
    if (a.get("task"), a.get("subject")) == (tasks, subject):
        return True
    lanes = a.get("lanes")
    return isinstance(lanes, dict) and bool(lanes.get(tasks)) and _set_subject({tasks: lanes[tasks]}) == subject


def _keep_answer(meta, card, word, by, now):
    row = {k: card.get(k) for k in ("id", "stage", "task", "tool", "subject", "types", "tier", "params", "shown")}
    if card.get("covers"):
        row["covers"] = card["covers"]
    row.update((k, card[k]) for k in ("tips", "lanes") if card.get(k))
    old = [a for a in meta.get("stage_answers") or [] if isinstance(a, dict) and a.get("id") != card["id"]]
    meta["stage_answers"] = (old + [dict(row, answer=word, by=by, at=now)])[-ANSWER_KEEP:]


def _find_answer(meta, stage, tasks, tool, subject):
    """The newest answer about exactly this, by its time: at the same time or at one that can't be read, a no. A session's own
    state (consent_overridden) holds none of the person's."""
    if not subject or c.consent_overridden():
        return None
    rows = [a for a in reversed(meta.get("stage_answers") or []) if isinstance(a, dict) and a.get("answer") in ("yes", "no")
            and (a.get("stage"), a.get("tool")) == (stage, tool) and _about(a, tasks, subject)]
    return max(rows, key=lambda a: (_when(a, math.inf if a["answer"] == "no" else -math.inf), a["answer"] == "no"), default=None)


def _when(a, unread):
    at = a.get("at")
    return at if type(at) in (int, float) and math.isfinite(at) else unread


def _overruled(rows, said, tasks, subject):
    """Whether the person said something else about one of these tasks at this stage since the yes `said`, under whatever verb: a
    no, a yes to another tip or change, or a word that is no yes. At the same time, or at one that can't be read, it counts."""
    ids = set(str(tasks or "").split(","))
    return any(isinstance(a, dict) and a.get("id") != said.get("id") and a.get("stage") == said.get("stage")
               and ids & set(str(a.get("task") or "").split(","))
               and not (a.get("answer") == "yes" and _about(a, tasks, subject))
               and _when(a, math.inf) >= _when(said, -math.inf) for a in rows)


def _still(rows, said):
    """What of a spent yes may come back beside these answers: each lane by itself, or None."""
    if not said.get("lanes"):
        return None if _overruled(rows, said, said.get("task"), said.get("subject")) else said
    left = {i: t for i, t in said["lanes"].items() if not _overruled(rows, said, i, _set_subject({i: t}))}
    return _part(said, left) if left else None


def _verdict(p, stage, tasks, tool, subject):
    """The person's answer to this verb's ask, or None. A yes is spent here: it covers one run. One lane of a yes to many is
    spent by itself: the others keep theirs."""
    if not subject:
        return None
    try:
        _settle(p)
        if not _find_answer(c.read_meta(p), stage, tasks, tool, subject):
            return None
        with c.lock(p.dir, timeout=10):  # two runs at once: one finds it gone
            meta = c.read_meta(p)
            said = _find_answer(meta, stage, tasks, tool, subject)
            if said and said["answer"] == "yes":
                left = {i: t for i, t in said["lanes"].items() if i != tasks} if said.get("task") != tasks else {}
                part = _part(said, {tasks: said["lanes"][tasks]}) if left else said
                gone = said.get("by") == "timeout" and _unrefused(p, meta, part) != part  # what is left of it is asked about anew
                meta["stage_answers"] = [_part(a, left) if a is said else a for a in meta["stage_answers"] if a is not said or left]
                if gone:
                    c.write_meta(p, meta)
                    return None
                said = part
                used = [a for a in meta.get("stage_spent") or [] if isinstance(a, dict)]
                old = next((a for a in used if a.get("id") == said.get("id") and a.get("lanes") and said.get("lanes")), None)
                meta["stage_spent"] = [*(a for a in used if a.get("id") != said.get("id")),
                                       _part(said, {**old["lanes"], **said["lanes"]}) if old else said][-SPENT_KEEP:]
                c.write_meta(p, meta)
                _SPENT[(p.dir, stage, tasks, tool)] = said
        return said
    except (OSError, ValueError, c.LockTimeout) as e:  # an answer that can't be spent is none: the stage still holds
        print(f"sampo gate: the answers could not be read ({type(e).__name__})", file=sys.stderr)
        return None


_SPENT = {}  # (project folder, stage, tasks, verb) -> the yes this process's last run of it spent


def give_back(p, stage, task_ids, verb):
    """The run that spent a yes did nothing (a push that failed): the yes stands again, for the same change, as the publish grant
    does. What they said since about the same lane stands before it (_still). Never raises: an answer that can't be put back is
    asked for again."""
    said = _SPENT.pop((p.dir, stage, _task_words(task_ids), verb), None)
    if said is None:
        return
    try:
        with c.lock(p.dir, timeout=10):
            meta = c.read_meta(p)
            rows = meta.get("stage_answers") or []
            said = _still(rows, said)
            if said is None:
                return
            same = next((a for a in rows if isinstance(a, dict) and a.get("id") == said.get("id")), None)
            if same is None:
                rows = [*rows, said][-ANSWER_KEEP:]
            elif same.get("lanes") and said.get("lanes"):  # the rest of the same ask, with what they say of it by now
                rows = [_part(a, {**said["lanes"], **a["lanes"]}) if a is same else a for a in rows]
            meta["stage_answers"] = rows
            c.write_meta(p, meta)
    except (OSError, ValueError, c.LockTimeout) as e:
        print(f"sampo gate: the yes was not given back ({type(e).__name__}); the next run asks again", file=sys.stderr)


_AT_DOOR = None  # the landing whose merge runs now in this process: whatever moves the trunk for it looks once more (at_the_door)


class landing:
    """The one way through a door to the trunk (test_land_doors lists them all). The person's yes and the merge are about the same
    commits at the same moment. `sampo lane` land, train, merge and drive --land pick, gate and merge many lanes in one run:

        with hitl.landing(p, ids, verb, command) as door:
            door.ask(each=True)                 # the land stage: a yes covers each lane it named, whatever else finished since
            with door.scope():                  # the run merges these lanes at these tips (scope_filter, not_covered)
                the run

    A big task's close, a race's pick and a run's own merge make one merge:

        with hitl.landing(p, ids, verb, command) as door:
            door.ask()                          # before the gates: the land stage, a refusal that only asks to wait
            door.same_work(tip)                 # only after a rebase of this run's own, once it proved the commits the same
            with the trunk's locks:
                door.put(lambda: the merge)     # looks again: the same tips, the stage not tightened; then merges

    A yes is spent by a trunk that moved, whatever the merge said of itself. Where it did not move, the yes stands again, and so
    does the one of a lane that a run of many lanes left off the trunk."""

    def __init__(self, p, ids, verb, command):
        self.p, self.ids, self.verb, self.command = p, list(ids), verb, command
        self.mode = self.about = ""
        self.landed = self.moved = False  # moved: the trunk did, during a run of many lanes
        self.tips = {}  # lane id -> the tip the person said yes to; "" where the stage asked nobody
        self.spent = []  # the ids of each yes this landing spent

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if not self.landed:
            for ids in self.spent:
                if not self.moved or self.left_off(ids):
                    give_back(self.p, "land", ids, self.verb)

    def left_off(self, ids):
        """git proves that the one lane is not on the trunk: it stands at the tip of the yes, and a merge of it adds something."""
        from sampo import lanes
        tip = self.tips.get(str(ids[0]).upper()) if len(ids) == 1 else ""
        if not tip or _lane_at(self.p, ids[0]) != tip:
            return False
        root = c.main_worktree(self.p.root) or self.p.root
        r = lanes._git(root, "merge-tree", "--write-tree", "--no-messages", "HEAD", tip)
        now, merged = lanes._git(root, "rev-parse", "HEAD^{tree}"), c.full_sha(r.stdout.strip())
        return not r.returncode and not now.returncode and bool(merged) and merged != now.stdout.strip()

    def ask(self, approved=None, each=False):
        """approved: the {id: tip} an earlier process of this same land was let through with (approved_for). each: this land may
        take some of its lanes and leave others. Then each lane that was answered about at this tip goes by that answer, and the
        rest are asked about one by one: the next lane to finish makes no yes useless."""
        self.about = _subject(self.p, "land", self.ids)  # read first: a tip that moves while they answer is not what they said yes to
        at, yes = {i: _lane_at(self.p, i) for i in sorted({str(i) for i in self.ids if i})}, []
        given = approved or {}
        approved = given if {i.upper() for i in at} <= set(given) else None  # one it does not name is asked about
        if each and not approved and _effective(self.p, "land", self.ids or [None], self.verb)[0]["mode"] == "ask" and (
                any(given.values()) or self.answered(at)):
            return self.one_by_one(at, given)
        if hold := stage_hold(self.p, "land", self.ids or [None], self.verb, self.command, approved=bool(approved), yes=yes, each=each):
            raise c.PolicyError(hold, then="sampo gate pending", wait=True)
        self.mode = "ask" if yes or approved and any(approved.values()) else "auto"
        covered = yes == [_set_subject(at)]  # the yes was about these very tips
        self.tips = {i.upper(): approved.get(i.upper(), "") if approved else t if covered else "" for i, t in at.items()}
        self.spent = [self.ids or [None]]

    def answered(self, at):
        """Whether the person answered about one of these lanes at the tip it has now."""
        try:
            _settle(self.p)
            meta = c.read_meta(self.p)
        except (OSError, ValueError, c.LockTimeout):
            return False  # the ask of them all meets the same and holds
        return any(_find_answer(meta, "land", i, self.verb, _set_subject({i: t})) for i, t in at.items() if t)

    def one_by_one(self, at, given):
        """A lane with no yes stays in the run at no tip: scope_filter asks again at its turn and leaves it, as one that moved."""
        self.mode, holds = "ask", []
        for i, tip in at.items():
            key, yes = i.upper(), []
            self.tips[key] = given.get(key, "")
            if self.tips[key]:
                continue
            if hold := stage_hold(self.p, "land", [i], self.verb, self.command, prompt=False, yes=yes):
                holds.append(hold)
                continue
            self.tips[key] = tip if yes == [_set_subject({i: tip})] else ""
            self.spent.append([i])
        if len(holds) == len(at):
            raise c.PolicyError("; ".join(dict.fromkeys(holds)), then="sampo gate pending", wait=True)

    @contextlib.contextmanager
    def scope(self):
        """This process merges these lanes and no other, at these tips. Where the trunk stands still after it, nothing landed."""
        global _LAND_SCOPE, _SCOPE_DOOR
        before, _LAND_SCOPE, _SCOPE_DOOR = self.trunk(), self.tips, self
        try:
            yield
        finally:
            _LAND_SCOPE = _SCOPE_DOOR = None
            after = self.trunk()
            self.landed = self.landed or not before or not after
            self.moved = self.moved or after != before

    def trunk(self):
        main = c.main_worktree(self.p.root) or self.p.root
        return c.full_sha(c._git(main, "rev-parse", "--verify", "HEAD^{commit}", fresh=True, timeout=10).strip())

    def same_work(self, tip):
        """The one lane's commits stand at `tip` now, proved to be the ones the stage was asked about."""
        self.about = _finger("land", *self.ids, tip)

    def look(self):
        """Why the merge may not be made now, or ""."""
        if not self.mode:
            return f"{self.verb}: the land stage was not asked"
        if self.mode == "ask" and (not self.about or _subject(self.p, "land", self.ids) != self.about):
            return f"{self.verb}: held: the work moved after the land stage was asked about it (or its tip can't be read); nothing was merged"
        if _effective(self.p, "land", self.ids, self.verb)[0]["mode"] in ("auto", "notify"):
            return ""  # open as it was: the ask above told of it once
        if self.mode == "ask" and (no := _taken_back(self.p, {str(i).upper(): _lane_at(self.p, i) for i in self.ids if i})):
            return f"{self.verb}: held: {no}; nothing was merged"
        return stage_hold(self.p, "land", self.ids, self.verb, self.command, approved=self.mode == "ask") or ""

    def put(self, merge):  # trunk-path: calls the merge its door hands it, after that door's own review hold; each door is placed by itself
        global _AT_DOOR
        if why := self.look():
            raise c.PolicyError(why, then="sampo gate pending", wait=True)
        before, outer, _AT_DOOR = self.trunk(), _AT_DOOR, self
        try:
            return merge()
        finally:
            _AT_DOOR = outer
            self.landed = self.landed or not before or self.trunk() != before  # one that can't be read: spent, so it is asked again


def at_the_door():
    """Why the trunk may not move now for the landing under way in this process, or "": its merge may run gates of its own first."""
    return _AT_DOOR.look() if _AT_DOOR else ""


def _rule_from(card):
    """The plain rule an "always" saves: the same stage and verb, for the same kinds of task up to the same tier."""
    types, tier = card.get("types") or None, card.get("tier") or None
    what = "" if card["tool"] == TASK_TOOL else f" ({card['tool']})"
    who = f" for {', '.join(types)} tasks" if types else ""
    return {"id": secrets.token_hex(4), "effect": "allow", "stage": card["stage"], "tool": card["tool"], "types": types, "tier": tier,
            "text": f"go on without asking at the {card['stage']} stage{what}{who}{f' up to tier {tier}' if tier else ''}"}


def _add_rule(meta, rule):
    """Save a rule in meta (the caller holds the lock and saves it), or find the same one there. Refused past RULES_MAX rules or
    RULE_CHARS characters."""
    rules = [r for r in meta.get("stage_rules") or [] if _rule_ok(r)]
    for r in rules:
        if all(r.get(k) == rule.get(k) for k in ("effect", "stage", "tool", "types", "tier")):
            return r
    if len(rule["text"]) > RULE_CHARS:
        raise c.PolicyError(f"a rule is one plain sentence of at most {RULE_CHARS} characters",
                            then="the user answers this one ask with yes or no: that saves no rule")
    if len(rules) >= RULES_MAX:
        raise c.PolicyError(f"there are {RULES_MAX} rules already: sampo gate rules lists them, sampo gate rules drop ID ends one", then="sampo gate rules")
    meta["stage_rules"] = rules + [dict(rule, at=c.now())]
    return rule


def _take_back(p, meta, card, why):
    """A no to a task's plan ends what the yes to an ask gave it before: its connectors and, for a large task, the approval. The keys
    that went. The caller holds the lock and saves meta."""
    from sampo.connectors import taskuse
    b = c.find_brief(p, card["task"]) if (card["stage"], card["tool"]) == ("plan", TASK_TOOL) else None
    if b is None:
        return []
    taskuse.give(meta, b.id, [])
    gone = [k for k in ("connectors_ok", "approved") if b.meta.get(k) and (k != "approved" or b.meta.get("approved_ask"))]
    if gone:
        for k in (*gone, "approved_ask"):
            b.meta.pop(k, None)
        b.append_log(f"taken back by {why}: {', '.join(gone)}")
        c.save_brief(p, b)
    return gone


NOTE_USES = 1000  # of a connectors list in a prompt's note: the note of the longest line would fill the hook's room


def _answer_in(p, meta, ask_id, word, by):
    """Record the person's yes, no or always to the ask with this id, in meta (the caller holds the lock, proved the person and
    saves it). An ask answered before is changed by its id. Returns (the note, whether anything was recorded)."""
    now = time.time()
    card = next((a for a in meta.get("pending_asks") or [] if isinstance(a, dict) and a.get("id") == ask_id and a.get("subject")), None) \
        or next((a for a in meta.get("stage_answers") or [] if isinstance(a, dict) and a.get("id") == ask_id), None)
    used = None if card or word != "no" else next((a for a in meta.get("stage_spent") or [] if isinstance(a, dict) and a.get("id") == ask_id), None)
    card = card or used
    if card is None:
        return f"Ask not answered: no open ask {ask_id} (sampo gate pending lists them).", False
    more, itself = "", by in ("typed prompt", "terminal")  # a right to act outside is never given over a channel
    asked = str((card.get("params") or {}).get("connectors") or "")
    if word != "no" and itself and asked and not card.get("shown"):  # nobody says yes to what they were not shown
        note, card["shown"] = _uses_note(c.plain(asked), sys.maxsize if by == "terminal" else NOTE_USES)
        return (f"Ask {ask_id} not answered yet: {note}. " + ("The same answer again gives it these." if card["shown"] else
                                                             "sampo gate pending, in your own terminal, names them."), False)
    if word == "always":
        try:
            rule = _add_rule(meta, dict(_rule_from(card), by=by))
        except c.PolicyError as e:
            return f"Ask not answered, it stays open: {e}", False
        more = f" Saved as rule {rule['id']}: {rule['text']} (sampo gate rules drop {rule['id']} ends it)."
        _log(p, "gate_rule", task=card.get("task"), data={"id": rule["id"], "text": rule["text"], "stage": card["stage"], "by": by})
    _keep_answer(meta, card, "no" if word == "no" else "yes", by, now)
    meta["pending_asks"] = [a for a in meta.get("pending_asks") or [] if a is not card]
    meta["stage_heard"] = now
    if word != "no" and card["stage"] == "plan" and card["tool"] == TASK_TOOL:
        b = c.find_brief(p, card["task"])  # the yes to a large task's plan is the approval its tier waits for too
        same = b is not None and task_subject(b, "plan") == card["subject"]
        large = same and c.at_least(b.tier, "L") and not (b.meta.get("approved") or b.meta.get("confirm") or b.meta.get("plan_hold"))
        uses = same and itself and bool(_uses(b)) and asked == ", ".join(_uses(b))
        if large:
            b.meta.update(approved=True, approved_ask=ask_id)
        if uses:  # the ask showed the whole line, and the plan it covers holds it
            from sampo.connectors import taskuse
            b.meta["connectors_ok"] = _uses(b)
            taskuse.give(meta, b.id, _uses(b))  # and where the code a worker runs can't write it
        if large or uses:
            b.append_log(f"plan approved: the user's {word} to ask {ask_id}" + (f"; it may use {', '.join(_uses(b))}" if uses else ""))
            c.save_brief(p, b)
    gone = _take_back(p, meta, card, f"the user's no to ask {ask_id}") if word == "no" else []
    _log(p, "ask_answered", task=card.get("task"),
         data={"id": ask_id, "stage": card["stage"], "tool": card["tool"], "answer": word, "by": by, **({"took_back": gone} if gone else {})})
    more += f" Taken back: {', '.join(gone)}." if gone else ""
    if used:
        more += (" A run had used that yes: " + (
            "if it is still under way it lands nothing more of it, save a merge that is being made this moment" if card["stage"] == "land"
            else "if it is still under way it may still push what it covered") + " (sampo pause --now stops it); the yes does not come back.")
    what = f"{card['stage']}, {card['task'] if card['tool'] == TASK_TOOL else card['tool']}"
    return f"Ask {ask_id} ({what}) answered: {word}.{more}", True


def _person_here(p):
    """Why this process is no person at a real terminal, or ""."""
    return agent_session(p) or ("" if sys.stdin and sys.stdin.isatty() else "no person at a terminal")


def answer_here(p, ask_id, word):
    """sampo gate answer ID yes|no|always: a person at a real terminal. An agent's process, a lane and a pipe are refused."""
    if why := _person_here(p):
        raise c.PolicyError(f"only the user answers an ask ({why}): they type {word} {ask_id} as their own prompt, or run "
                            f"sampo gate answer {ask_id} {word} in their own terminal",
                            then=f"the user types {word} {ask_id} as their own prompt; the ask waits for it, and other work goes on")
    with c.lock(p.dir):
        meta = c.read_meta(p)
        rows = _expire(p, meta, time.time())
        note, ok = _answer_in(p, meta, ask_id, word, "terminal")
        back = _back(meta, time.time()) if ok else []
        c.write_meta(p, meta)
        _log_expired(p, rows)
    if not ok:
        raise c.PolicyError(note, then="sampo gate pending")
    return " ".join([note, *back])


def _reply_fits(stage, tier):
    """Whether an ask may be answered over a channel at all. The plan of a large task never is: that yes is the approval its tier
    waits for, and it takes the person's own terminal or prompt. Guard grants, trust and spending limits are no asks of the stage
    table, so no reply can reach them."""
    return stage in STAGES and not (stage == "plan" and (not tier or c.at_least(tier, "L")))


def _reply_codes(p, channels, stage, tier):
    """{channel: a new one-time code} for each channel the person paired to take answers (sampo connect answers)."""
    if not _reply_fits(stage, tier):
        return {}
    if not c.read_meta(p).get("stage_replies"):
        return {}
    from sampo.connectors import inbound
    return {ch: secrets.token_hex(8) for ch in channels if ch not in CHANNELS and inbound.pair_of(p, ch)}


def answer_reply(p, channel, ask_id, word, code, pair):
    """A reply over a paired channel, whose signature and sender the listener checked against this pair (connectors.inbound). It
    counts only while that very pair still stands, looked at again under the lock that an end of the pair takes, and with the code
    that went out over that same channel for that ask, once; yes or no, never always (a standing rule takes the person's own
    terminal or prompt). It ends an absence as their own prompt does (T-10556). Returns (HTTP code, why, task)."""
    if word not in ("yes", "no") or not isinstance(ask_id, str) or not isinstance(code, str):
        return 400, "a reply holds ask, code and answer (yes or no)", None
    from sampo.connectors import inbound
    with c.lock(p.dir, timeout=5):
        if not pair or inbound.pair_of(p, channel) != pair:
            return 409, "the pair of this channel ended", None
        meta = c.read_meta(p)
        rows = _expire(p, meta, time.time())
        card = next((a for a in meta["pending_asks"] if a.get("id") == ask_id and a.get("subject")), None)
        want = str((card.get("reply") or {}).get(channel) or "") if card and _reply_fits(card["stage"], card.get("tier")) else ""
        good = bool(want) and hmac.compare_digest(want, _token_hash(code))
        if good:
            _answer_in(p, meta, ask_id, word, f"reply over {channel}")
            _back(meta, time.time())
        elif card:
            card["tries"] = int(card.get("tries") or 0) + 1
            if card["tries"] >= REPLY_TRIES:
                card.pop("reply", None)
        c.write_meta(p, meta)
        _log_expired(p, rows)
    return (200, "ok", card.get("task")) if good else (409, "no open ask takes that code", None)


# ---------------------------------------------------------------- a queued task waits at its stages (T-10554)

_WAITS = {"captured": ("intake", "plan"), "planned": ("plan", "build")}
_BASE = {}  # project folder -> (the stamp of its meta and the machine's settings, the layers read, whether none speaks of a queued task)


def _stamp(path):
    try:
        st = os.stat(path)
        return st.st_mtime_ns, st.st_size, st.st_ino
    except OSError:
        return None


def _base(b):
    """(the layers as last read, None when no one above the default says anything about this queued task), kept until meta.json
    or the settings change: a queue has hundreds of briefs, and each is asked about several times a round."""
    from sampo import profile
    path = getattr(b, "path", None)
    if not path:
        return None
    folder = os.path.dirname(os.path.dirname(path))
    key = (_stamp(os.path.join(folder, "meta.json")), _stamp(profile.settings_path()), c.consent_overridden())
    if key[0] is None:  # a brief outside a project (a preview, a copy) has no table
        return None
    if (_BASE.get(folder) or (None,))[0] != key:
        x = _Ctx(c.Project(os.path.basename(folder), "", folder), None)
        said = any(isinstance(t, dict) and set(t) & {"intake", "plan", "build"} for t in (x.meta.get("stages"), x.settings.get("stages")))
        quiet = x.readable and not said and not x.meta.get("stage_rules") and x.settings.get("org_stages") is None \
            and x.settings.get("org_rules") is None
        _BASE[folder] = (key, x, quiet)
    _, x, quiet = _BASE[folder]
    if quiet and not any(b.meta.get(f"stage_{s}") for s in ("intake", "plan", "build")):
        return None
    x = copy.copy(x)
    x.b, x.bare = b, True  # what the autonomy level implies about a plan is needs_approval's, and is not asked here
    return x


def _task_policy(x, stage):
    return _with_rule([_decide(x, stage)], _ruled(x, stage, TASK_TOOL, [x.b]))


OWN_WORDS = "their own prompt"
WORDS_KEEP = 500  # rows kept in meta prompt_tasks, newest: [the prompt's key, the task, its first sentence in the prompt, how many]


def _runs_of(part, whole):
    """Where these sentences stand in the whole, one after the other."""
    return [i for i in range(len(whole) - len(part) + 1) if whole[i:i + len(part)] == part] if part else []


_LINE_PREFIX = re.compile(r"(\s*)((?:[-+*]|\d{1,9}[.)])\s+)?(?:(#{1,6})\s+)?")
_NO_TASKS = re.compile(r"(?:(?:do not|don['’]?t|never)(?: do)?(?: (?:any of )?(?:these|this|the following)"
                       r"(?: things| tasks| items)?)?|(?:things |tasks )?not to do|out of scope|not now|avoid|"
                       r"(?:do not|don['’]?t) touch)", re.I)


def _intake_sentences(text):
    """Keep the sentence numbers used by prompt_tasks, but no request can use or cross a 'Do not do these' section."""
    if "\n" not in text and "\r" not in text and ":" not in text:
        return _sentences(text)
    out, blocked = [], None
    for raw in re.split(r"[\r\n]+", text):
        sentences = _sentences(raw)
        if not sentences:
            continue
        prefix = _LINE_PREFIX.match(raw)
        indent, item, level = len(prefix[1].expandtabs(4)), bool(prefix[2]), len(prefix[3] or "")
        title = " ".join(raw[prefix.end():].strip("*_# \t").split())
        label = _FILLER.sub("", title.rstrip(":!. *_"))
        if blocked:
            parent, rank, in_list = blocked
            # A Markdown section includes its subheadings. A list item runs to its next sibling.
            if item:
                peer = in_list
            elif rank:
                peer = 0 < level <= rank
            else:
                # A category like "Files:" can still enumerate prohibited work. Require an explicit change of intent.
                peer = (level or title.endswith(":")) and label.casefold() in {
                    "instead", "do these", "do this", "do the following", "requested work", "what to do"}
            if indent <= parent and peer:
                blocked = None
        # An inline list can contain more than one sentence. Keep all of its positions reserved.
        if not blocked and _NO_TASKS.fullmatch(label.partition(":")[0].rstrip(" *_")):
            blocked = (indent, level, item)
        out.extend([None] * len(sentences) if blocked else sentences)
    return out


def _own_prompt(p, b, rows):
    """[key, task, first sentence, count] of the signed prompt that is this task's request, or None: the whole request is the prompt,
    or whole sentences of it in their order, and the title is the request's own. The prompt is a day old at most, the ledger holds
    all of its text, and no other task used one of these sentences (rows: prompt_tasks), so a message with three wishes backs three
    tasks. The brief's source says user by default (sampo capture), so it proves nothing."""
    from sampo import cli
    raw = re.sub(r"(?m)^\s*>[ \t]?", "", b.section("Raw request")).strip()
    want = _sentences(c.redact(raw))  # the ledger holds the prompt redacted
    tag = c._TAG_LINE.match(raw.partition("\n")[0])  # "FIX: ..." is titled without its tag
    titles = {cli._title(raw), cli._title(tag.group("text") if tag else raw)}
    if b.meta.get("source") != "user" or len(raw.split()) < 3 or not (b.title in titles or _runs_of(_sentences(b.title), want)):
        return None
    for e in reversed(c.genuine_prompts(p)):
        data, at = e.get("data") or {}, c.parse_ts(e.get("ts"))
        if (data.get("whole") or not isinstance(data.get("text"), str)
                or at is None or time.time() - at.timestamp() > GRANT_TTL):
            continue
        taken = {i for mac, task, first, n in rows if mac == data["mac"] and task != b.id for i in range(first, first + n)}
        for first in _runs_of(want, _intake_sentences(data["text"])):
            if not taken & set(range(first, first + len(want))):
                return [data["mac"], b.id, first, len(want)]
    return None


def take_words(p, briefs):
    """Answer the intake ask of each of these waiting tasks whose request is the person's own prompt, or sentences of it: those words
    are their yes to it, once, for the task that took them first. A stage that holds nothing writes nothing."""
    held = [] if c.consent_overridden() else [(b, got) for b in briefs if (got := _task_held(b)) and got["stage"] == "intake" and not got["said"]]
    if not any(_own_prompt(p, b, []) for b, _ in held):
        return
    with c.lock(p.dir, timeout=5):
        meta = c.read_meta(p)
        rows = [r for r in meta.get("prompt_tasks") or [] if isinstance(r, list) and len(r) == 4]
        for b, got in sorted(held, key=lambda t: (len(t[0].id), t[0].id)):
            if not (row := _own_prompt(p, b, rows)):
                continue
            rows.append(row)
            card = next((a for a in meta.get("pending_asks") or [] if isinstance(a, dict) and (a.get("task"), a.get("subject")) == (b.id, got["subject"])),
                        {"id": secrets.token_hex(4), "stage": "intake", "task": b.id, "tool": TASK_TOOL, "subject": got["subject"]})
            _keep_answer(meta, card, "yes", OWN_WORDS, time.time())
            meta["pending_asks"] = [a for a in meta.get("pending_asks") or [] if a is not card]
            _log(p, "ask_answered", task=b.id, data={"id": card["id"], "stage": "intake", "tool": TASK_TOOL, "answer": "yes", "by": OWN_WORDS})
        meta["prompt_tasks"] = rows[-WORDS_KEEP:]
        c.write_meta(p, meta)


def _last_covers(meta, stage, b):
    """The person's answers to this task's asks at the stage that say what they covered, newest first."""
    return [a for a in reversed(meta.get("stage_answers") or []) if isinstance(a, dict) and isinstance(a.get("covers"), dict)
            and a.get("answer") in ("yes", "no") and (a.get("stage"), a.get("task"), a.get("tool")) == (stage, b.id, TASK_TOOL)]


SPLITS_KEEP = 60  # sides of races kept in meta race_splits, newest


def _split_digest(of, side):
    """What a race's side is when it is exactly what the race made of this task: the plans of both."""
    return _finger("side", task_subject(of, "build"), task_subject(side, "build"))


def race_split(p, of, sides):
    """A race wrote these copies of a task right after it asked for the task's yes (lanes.race, which holds the project's lock): the
    yes covers each of them as it was written, with the title, option, tier and steps the race itself gave it. Kept in the
    project's meta: a key in a side's own brief would prove nothing."""
    meta = c.read_meta(p)
    old = meta.get("race_splits")
    rows = {**(old if isinstance(old, dict) else {}), **{b.id: {"digest": _split_digest(of, b), "covers": _covers(b)} for b in sides}}
    meta["race_splits"] = dict(list(rows.items())[-SPLITS_KEEP:])
    c.write_meta(p, meta)


def _split(x, b):
    """(the task this side races for, what race_split kept of the side), each None when it is not there."""
    rows = x.meta.get("race_splits")
    row = rows.get(b.id) if isinstance(rows, dict) else None
    of = c.find_brief(x.p, str(b.meta["race_of"]))
    return (of if of and not of.meta.get("race_of") else None), (row if isinstance(row, dict) else None)  # a race never starts from a side


def _side_yes(x, stage, b):
    """The standing yes to the exact plan of the task this side races for, while the side and that plan are what they were at the
    split; else None. Anything that changed since is asked about as the side's own."""
    if stage == "intake" or not b.meta.get("race_of") or c.consent_overridden():
        return None
    of, row = _split(x, b)
    said = _find_answer(x.meta, stage, of.id, TASK_TOOL, task_subject(of, stage)) if of and row else None
    return said if said and said["answer"] == "yes" and row.get("digest") == _split_digest(of, b) else None


def _race_waits(p, b):
    """Whether the task this side races for waits itself, or is gone: then that one is asked about, not the side."""
    if not b.meta.get("race_of"):
        return False
    parent = c.find_brief(p, str(b.meta["race_of"]))
    return parent is None or _task_held(parent if parent.status in _WAITS else _queued(parent)) is not None


def _queued(b):
    """A task whose lane stopped, as the planned one it becomes when its next builder starts."""
    q = c.Brief.parse(b.render())
    q.path, q.meta["status"] = b.path, "planned"
    return q


def ask_follow_up(p, tid):
    """The next builder of this task is refused for want of a yes (lanes._ask_again): its ask is opened, though it is no queued task,
    and stays on the list while it waits (yes_again on the brief: when, and the status it had; a start takes it off, and it counts
    for nothing once the task is closed after it). One ask for each change: the same refusal again finds it open. Never raises: a
    start that is refused stays refused."""
    try:
        with c.lock(p.dir, timeout=5):
            b = c.find_brief(p, tid)
            if b is None or b.status in c.CLOSED and b.status != "done":
                return
            if str(b.meta.get("yes_again") or "").partition("|")[2] != b.status:
                b.meta["yes_again"] = f"{c.now()}|{b.status}"
                c.save_brief(p, b)
        _file_asks(p, None, True)
    except (OSError, ValueError, c.LockTimeout, c.PolicyError) as e:
        print(f"sampo gate: the ask of {tid} was not filed ({type(e).__name__}); sampo gate pending files it", file=sys.stderr)


def _task_held(b):
    """The stage that holds this queued task: {stage, mode, layer, policy, subject, said}, or None. A pure read. Only what
    somebody set speaks here: what the autonomy level implies about a plan stays needs_approval's. A captured task waits at
    intake (the person's own words are their yes to it: take_words) and, with plan off, stays unplanned; a planned one waits at plan, then
    at build."""
    x = _base(b) if b.status in _WAITS else None
    if x is None:
        return None
    for stage in _WAITS[b.status]:
        pol, _ = _task_policy(x, stage)
        if pol["layer"] == "default" or pol["mode"] in ("auto", "notify"):
            continue
        # a plan that is not written yet can't be asked about; plan off writes none by itself, and one that is there goes on
        if stage == "plan" and (pol["mode"] == "off") == (b.status == "planned"):
            continue
        subject = task_subject(b, stage)
        said = _find_answer(x.meta, stage, b.id, TASK_TOOL, subject) or _side_yes(x, stage, b)
        if pol["mode"] != "ask" and not (said and stage == "intake" and said.get("by") == OWN_WORDS):  # off lets in what they typed
            said = None
        if said and said["answer"] == "yes":
            continue
        return {"stage": stage, "mode": pol["mode"], "layer": pol["layer"], "policy": pol, "subject": subject, "said": said}
    return None


def task_wait(b):
    """Why a queued task waits for the person at a stage of the table, else None. core.waits_on_user asks, so the run, the drive
    and the next-task pick all pass it over and take the next one. A pure read: file_asks files the ask."""
    held = _task_held(b)
    if held is None:
        return None
    if held["mode"] == "off":
        return f"the {held['stage']} stage is off ({held['layer']})"
    if held["said"]:
        who = "no answer in time" if held["said"].get("by") == "timeout" else "you said no"
        return f"{who} at the {held['stage']} stage (sampo gate answer {held['said']['id']} yes changes it)"
    more = "; approved=true does not answer it, since an agent can write that" if held["stage"] == "plan" and b.meta.get("approved") else ""
    return f"awaiting your yes at the {held['stage']} stage (sampo gate pending){more}"


def plan_freed(b):
    """Whether the person freed this plan, which the autonomy level alone would hold: their own words set the entry that decides
    among the task, the project and the machine (_worded), or their "always" saved a rule that covers it. An organization never
    frees one: its floor and its rules can only hold it."""
    x = _base(b)
    if x is None:
        return False
    x.strict = True
    floor, rule = _floor(x, "plan"), _ruled(x, "plan", TASK_TOOL, [b])
    if floor and floor[0] in ("ask", "off"):
        return False
    name, _, mode, *_ = _own(x, "plan")
    if rule:
        return rule["effect"] == "allow" and mode != "off"
    return name in WRITABLE and mode in ("auto", "notify")


def tier_rose(b):
    """A task's tier goes up (task set tier=): an auto or a notify at its plan that no words of the user's set goes, since it was
    free to write only while the task was small. The caller saves the brief."""
    if b.meta.get("stage_plan") in ("auto", "notify") and not b.meta.get("stage_plan_granted"):
        del b.meta["stage_plan"]
        b.append_log("its own plan entry went with the higher tier: no words of the user's had set it")


def _moved(p, a):
    """Whether a late ask of a verb is about a tip that is not the tip any more: no yes to it could count."""
    ids = str(a.get("task") or "").split(",")
    if a.get("stage") == "review":
        b = c.find_brief(p, ids[0])
        branch = str(b.meta.get("lane_branch") or "") if b else ""
        tip = _tip(p, f"refs/heads/{branch}") if branch else None
        return not tip or _finger("review", ids[0], tip) != a.get("subject")
    if a.get("lanes"):  # answered for each of them: a yes counts while one stands where it stood
        return not any(t and _lane_at(p, i) == t for i, t in a["lanes"].items())
    # what a ship pushes is known only while it runs: the next one drops an ask about other commits (ask_away)
    return a.get("stage") == "land" and _subject(p, "land", ids) != a.get("subject")


def file_asks(p, briefs=None, tell=True):
    """Open the ask of each queued task that waits at a stage, the first ASKS_OPEN in queue order, and tell each that nobody was
    told about over the stage's channels. An ask whose task moved on, or whose request or plan changed, leaves the list. Returns
    the cards opened. tell=False opens them for the list alone; the next round tells them."""
    return _file_asks(p, briefs, tell)[0]


def _file_asks(p, briefs, tell):
    """(the cards opened, how many waiting tasks have no ask yet)."""
    _settle(p)
    held, briefs = {}, c.load_briefs(p) if briefs is None else briefs
    inbox = [b for b in briefs if b.status == "captured"]  # the queue's order leaves these out
    take_words(p, inbox)
    again = [b if b.status == "planned" else _queued(b) for b in briefs if b.meta.get("yes_again")  # ask_follow_up
             and b.status not in ("captured", "dropped") and (b.status != "done" or str(b.meta["yes_again"]).endswith("|done"))]
    first = {b.id for b in again}  # before the queue, and past ASKS_OPEN: work that is half done waits for them
    for b in again + [b for b in c.order_queue(briefs)[0] if b.id not in first] + inbox:
        got = _task_held(b)
        if got and got["mode"] == "ask" and not got["said"] and not _race_waits(p, b):
            held[b.id] = (b, got)
    cards = [a for a in pending_asks(p) if a.get("tool") == TASK_TOOL and a.get("subject")]
    current = [a for a in cards if a.get("task") in held and held[a["task"]][1]["subject"] == a["subject"]]
    moved = {a["id"] for a in pending_asks(p) if a.get("late") and a.get("tool") != TASK_TOOL and _moved(p, a)}
    _drop_asks(p, moved | {a["id"] for a in cards} - {a["id"] for a in current})
    asked, out = {a["task"]: a for a in current}, []
    for tid, (b, got) in held.items():
        pol, stage, card = got["policy"], got["stage"], asked.get(tid)
        if card is None and len(asked) >= ASKS_OPEN and tid not in first:
            continue
        remote = [ch for ch in pol["channels"] if ch != "terminal"] if tell else []
        if card and not (remote and _untold(card)):
            continue
        if remote and _paused(p, stage, tid, pol["channels"]):
            break
        uses = ", ".join(_uses(b)) if stage == "plan" else ""
        if card is None:
            before = next(iter(_last_covers(c.read_meta(p), stage, b)), None)
            of, row = (b.meta.get("race_of"), _split(_base(b), b)[1]) if b.meta.get("race_of") else (None, None)
            changed = ("since your last answer " + (_changed(before["covers"], b) or "its plan changed") if before else
                       f"since the race of {of} was split " + (_changed(row.get("covers") or {}, b) or f"the plan of {of} changed")
                       if row else f"a side of the race of {of} that was not noted at the split" if of else
                       "it was started before this stage asked" if tid in first else "")
            card, _ = open_ask(p, stage, tid, TASK_TOOL, {"title": b.title, **({"connectors": uses} if uses else {}),
                                                          **({"changed": changed} if changed else {})},
                               timeout=pol["timeout"], answerable=False, subject=got["subject"], on_timeout=pol["on_timeout"],
                               covers=_covers(b) if stage != "intake" else None)
            asked[tid] = card
            out.append(card)
        if remote:
            since = str((card.get("params") or {}).get("changed") or "")
            _tell_ask(p, card, f"{tid} waits at the {stage} stage: {c.fit(b.title, 30 if uses or since else 80)}"
                               + (f" ({c.fit(since, 140)})" if since else ""), remote, uses)
    return out, len(held.keys() - asked.keys())


def _uses(b):
    """The entries of the brief's connectors line, as text (connectors.taskuse)."""
    raw = b.meta.get("connectors") or []
    return [str(x).strip() for x in (raw if isinstance(raw, list) else str(raw).split(","))]


REVIEW_TOOL = "lane review"


def review_wait(p, b, tip, dry=False):
    """Why the pilot leaves this lane's paid review for now, or "" to start it (lanepilot.gate asks, right before a round): the
    review stage asks and nobody answered yet, somebody said no, or it is off, and then the lane waits for a hand accept. A yes
    covers this tip. dry: a preview, which files no ask and counts nothing."""
    try:
        pol, rule = _effective(p, "review", [b.id], REVIEW_TOOL)
        mode, layer = pol["mode"], pol["layer"]
        if mode in ("auto", "notify"):
            if not dry and layer != "default":
                if mode == "notify":
                    _notify_decision(p, "review")
                _log(p, "rule_answer" if rule else "auto_pass", task=b.id,
                     data={"stage": "review", "tool": REVIEW_TOOL, "mode": mode, "by": layer})
            return ""
        if mode == "off":
            return f"the review stage is off ({layer}): this lane waits for a hand accept"
        subject = _finger("review", b.id, tip)
        if not dry:
            _settle(p)
        said = _find_answer(c.read_meta(p), "review", b.id, REVIEW_TOOL, subject)
        if said and said["answer"] == "yes":
            return ""
        if said:
            who = "nobody answered in time" if said.get("by") == "timeout" else "you said no"
            return f"the review stage asks and {who} (sampo gate answer {said['id']} yes changes it)"
        told = "" if dry else ask_away(p, "review", [b.id], REVIEW_TOOL, f"sampo lane pilot {b.id}", pol, subject)
        return f"the review stage asks ({layer}) (sampo gate pending){told}"
    except (OSError, ValueError, c.LockTimeout) as e:
        return f"the review stage could not be read ({type(e).__name__})"


def outward_mode(p, actor):
    """What the outward stage says about a call of a connector that acts or sends (connectors.gateway asks): its mode, or None when
    only the autonomy level speaks, since each connector action has a mode of its own and the stricter of the two holds."""
    task = actor[len("task:"):] if isinstance(actor, str) and actor.startswith("task:") else None
    pol, _ = _effective(p, "outward", [task], "connector")
    return None if pol["layer"] == "default" else pol["mode"]


def outward_passed(p, res, conn, action, task=None):
    """A call that acted or sent with the outward stage on notify is counted for the digest."""
    if res.status == "done" and conn.declared_action(action).access != "read" and outward_mode(p, f"task:{task}" if task else None) == "notify":
        _notify_decision(p, "outward")


_TICK = {}  # project folder -> when this process last filed its asks


_STARTED = []  # (project, brief) of the starts whose passed stages are not counted yet


def task_started(p, b):
    """The runner started this queued task (the brief as it was picked). It says so under the project's lock, which the count
    needs too, so the count waits for the next round or the run's end (_count_started)."""
    if b is not None:
        if not _STARTED:
            import atexit
            atexit.unregister(_count_started)
            atexit.register(_count_started)
        _STARTED.append((p, b))


def _count_started():
    while _STARTED:
        task_passed(*_STARTED.pop(0))


def run_tick(p, every=60):
    """What the runner calls each round, without the project's lock: the tasks started since are counted, and the waiting tasks'
    asks filed, at most once a minute. Never raises: an ask that can't be filed leaves its task waiting, and the run goes on
    with the others."""
    _count_started()
    if time.monotonic() - _TICK.get(p.dir, -every) < every:
        return []
    _TICK[p.dir] = time.monotonic()
    try:
        return file_asks(p)
    except (OSError, ValueError, c.LockTimeout, c.PolicyError) as e:
        print(f"sampo gate: the waiting tasks' asks were not filed ({type(e).__name__})", file=sys.stderr)
        return []


def task_passed(p, b):
    """A queued task starts: each of its stages on notify is counted for the digest that tells the person after, and each stage
    somebody set is on the log with what let it pass. b: the brief as it was picked. Never raises."""
    try:
        x = _base(b) if b is not None and b.status == "planned" else None
        for stage in ("intake", "plan", "build") if x else ():
            pol, rule = _task_policy(x, stage)
            if pol["layer"] == "default" or pol["mode"] not in ("auto", "notify"):
                continue
            if pol["mode"] == "notify":
                _notify_decision(p, stage)
            _log(p, "rule_answer" if rule else "auto_pass", task=b.id,
                 data={"stage": stage, "tool": TASK_TOOL, "mode": pol["mode"], "by": pol["layer"]})
    except (OSError, ValueError, c.LockTimeout, c.PolicyError) as e:
        print(f"sampo gate: a stage that passed was not counted ({type(e).__name__})", file=sys.stderr)


# ---------------------------------------------------------------- the action log and the doctor's reading (T-10559)

LOG_EVENTS = ("gate_set", "gate_rule", "gate_replies", "ask_opened", "ask_sent", "ask_answered", "ask_expired", "auto_pass", "rule_answer",
              "connector_call")
CHANNEL_FAILS = 3


def _log_detail(kind, d):
    if kind == "gate_set":
        return f"{d.get('mode')} in the {d.get('layer')} layer"
    if kind == "gate_rule":
        return str(d.get("text"))
    if kind == "gate_replies":
        return f"{d.get('channel')} takes {'signed answers' if d.get('on') else 'no answers'}"
    if kind == "ask_sent":
        failed = d.get("failed") if isinstance(d.get("failed"), dict) else {}
        return "; ".join([f"told over {', '.join(d.get('sent') or []) or 'nothing'}"] + [f"{k} failed: {v}" for k, v in failed.items()])
    last = {"ask_answered": "answer", "ask_expired": "outcome", "auto_pass": "mode", "rule_answer": "mode"}.get(kind)
    gone = f" (taken back: {', '.join(d['took_back'])})" if d.get("took_back") else ""
    return str(d.get("tool")) + (f": {d.get(last)}" if last else "") + gone


def action_log(p, n=50):
    """The newest n rows of what was set, asked, told, answered, let pass or held as a draft, oldest first:
    {at, what, stage, task, id, by, detail}."""
    out = []
    for e in reversed(c.ledger_events(p, list(LOG_EVENTS))):
        d, kind = e.get("data") if isinstance(e.get("data"), dict) else {}, e.get("event")
        if kind == "connector_call":  # what an agent would send or do outside, as far as it was held
            if d.get("status") not in ("draft", "pending", "denied"):
                continue
            row = {"what": d["status"], "stage": "outward", "id": d.get("call"), "by": d.get("actor"),
                   "detail": f"{d.get('connector')}.{d.get('action')}"}
        elif d.get("stage") not in (*STAGES, "digest"):
            continue  # sampo decide has an ask_answered of its own
        else:
            row = {"what": kind.replace("ask_", "").replace("gate_", ""), "stage": d["stage"], "id": d.get("id"),
                   "by": d.get("by") or d.get("granted_by"), "detail": _log_detail(kind, d)}
        out.append({"at": e.get("ts"), "task": e.get("task"), **row})
        if len(out) >= n:
            break
    return out[::-1]


def health(p, now=None):
    """What sampo doctor warns about: {"stuck": the ids of asks past their time with no answer, "channels": {name: how many
    times in a row it failed} for each that failed CHANNEL_FAILS times or more}."""
    now = time.time() if now is None else now
    cards = c.read_meta(p).get("pending_asks")
    stuck = [str(a.get("id")) for a in (cards if isinstance(cards, list) else []) if isinstance(a, dict) and (
        a.get("late") or isinstance(a.get("expires"), (int, float)) and a["expires"] <= now and not a.get("kept"))]
    fails, settled = {}, set()
    for e in reversed(c.ledger_events(p, ["ask_sent"])):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        settled.update(d.get("sent") or [])
        for name in d.get("failed") or {}:
            if name not in settled:
                fails[name] = fails.get(name, 0) + 1
    return {"stuck": stuck, "channels": {k: v for k, v in fails.items() if v >= CHANNEL_FAILS}}


# The lanes this process may merge (review 3): set by a gated entry (lanes.cmd_lane, lanedrive.land) to the lanes its gate
# passed for, and widened only by a keep loop's new lane that passes the gate itself. None: no gated entry is running.
_LAND_SCOPE = None


_SCOPE_DOOR = None  # the landing whose scope this is


def land_scope():
    return None if _LAND_SCOPE is None else set(_LAND_SCOPE)


def _raw_git(root, *args, given=None):
    """git's answer in bytes, hardened as every call in a lane is (core.hardened_git), or None when it gave none."""
    r = c.hardened_git(root, args, timeout=120, raw=True, given=given or b"")
    return None if r.returncode else r.stdout


_EXACT = ("--root", "--no-commit-id", "--no-ext-diff", "--no-textconv", "--no-renames", "--ignore-submodules=none")


def _own_commits(root, rev):
    """What each commit of `rev` that the main line lacks changes, in order: the patch id of its exact bytes, white space in, and
    for each file its modes, and its contents' ids where they are no text. A merge that adds nothing of its own is left out: what
    it brought in is on the main line, or its commits are in the list. None where git can't say it exactly."""
    from sampo import lanes
    log = _raw_git(root, "rev-list", "--reverse", "--topo-order", "--parents", f"HEAD..{rev}")
    if log is None or lanes.patch_ids_why():
        return None
    out = []
    for row in log.decode("ascii").splitlines():
        sha, *parents = row.split()
        if len(parents) > 1:
            if lanes.merge_own_content(root, sha):
                return None  # what a hand put into a merge is compared by nothing here
            continue
        patch = _raw_git(root, "diff-tree", "-p", "--full-index", "--binary", *_EXACT, sha)
        files = _raw_git(root, "diff-tree", "-r", "-z", "--raw", "--no-abbrev", *_EXACT, sha)
        counts = _raw_git(root, "diff-tree", "-r", "-z", "--numstat", *_EXACT, sha)
        if patch is None or files is None or counts is None:
            return None
        said = _raw_git(root, *lanes._patch_id_cmd("")[1:], given=patch) if patch else b""  # the library's one patch-id command
        blobs = {x.split(b"\t", 2)[2] for x in counts.split(b"\0") if x.startswith(b"-\t-\t")}  # no text: told by their contents' ids
        rows = files.split(b"\0")[:-1]
        if said is None or len(rows) % 2 or b"\n@@ " in patch and not said:
            return None
        out.append((said.split()[:1], [(path, *(info.split() if path in blobs else [*info.split()[:2], info.split()[4]]))
                                       for info, path in zip(rows[::2], rows[1::2])]))
    return out


def _on_main(root, rev):
    """The main line's tree with this merged into it, "" where git gives none (a conflict, a commit it can't read)."""
    from sampo import lanes
    r = lanes._git(root, "merge-tree", "--write-tree", "--no-messages", "HEAD", rev)
    return "" if r.returncode else c.full_sha(r.stdout.strip()) or ""


def _same_work(root, asked, tip):
    """Whether the lane at `tip` is the work the person saw at `asked`, with only the main line merged in or put below it: the same
    changes commit by commit, and the very same tree once it is on the main line. Whatever git can't prove is not the same."""
    tree = _on_main(root, asked)
    if not tree or tree != _on_main(root, tip):
        return False
    own = _own_commits(root, asked)
    return own is not None and own == _own_commits(root, tip)


def not_covered(p, tid, tip):
    """Why this land may not merge the lane at `tip`, or "": the stage asks, and the person's yes was about other commits. A
    merge of the main line into the lane, or a rebase onto it, is the same work only where git proves it."""
    if _LAND_SCOPE is None:
        return ""
    key = str(tid).upper()
    if key not in _LAND_SCOPE:
        return "it was not in this land's gate"
    if _effective(p, "land", [key], _SCOPE_DOOR.verb if _SCOPE_DOOR else "lane land")[0]["mode"] in ("auto", "notify"):
        return ""
    asked = _LAND_SCOPE[key]
    if not asked or not tip:
        return "the land stage asks now, and nobody was asked about it" if tip else "its tip can't be read"
    if asked == tip or _same_work(c.main_worktree(p.root) or p.root, asked, tip):
        return _taken_back(p, {key: tip})
    return f"it moved after the land stage was asked about it ({asked[:9]}, now {tip[:9]})"


def _ask_again(p, key, tip):
    """The land stage for one lane of a run under way, without a wait: "" when a yes to this tip is there, else what holds it."""
    door = _SCOPE_DOOR
    verb = door.verb if door else "lane land"
    yes = []
    hold = stage_hold(p, "land", [key], verb, door.command if door else "sampo lane land", prompt=False, yes=yes)
    if hold is None:
        _LAND_SCOPE[key] = tip if yes == [_finger("land", key, tip)] else ""  # let through unasked: a stage that asks later asks
        if door:
            door.spent.append([key])
    return hold or ""


def scope_filter(ids, verb, p):
    """The lanes a merge may take: those in the gated scope (no scope: no gated entry runs here, so nothing is narrowed), at the
    tips the person said yes to. A lane outside is left, and the log says so: a land that runs its own gate lands it (review 3: no
    late lane rides an earlier gate). One that moved is asked about again by itself, and left until the yes; the others go on."""
    ids = list(ids)
    if _LAND_SCOPE is None:
        return ids
    kept = []
    for i in ids:
        key = str(i).upper()
        if key not in _LAND_SCOPE:  # one that a keep loop asked about keeps the word of that ask (extend_land_scope)
            sys.stderr.write(f"{verb}: {i} left out: {left_why(i)}\n")
            continue
        _LEFT.pop(key, None)
        tip = _lane_at(p, key)
        why = not_covered(p, key, tip)
        if why and (hold := _ask_again(p, key, tip)):
            _LEFT[key] = f"{why}; {hold}"
            sys.stderr.write(f"{verb}: {i} left out: {_LEFT[key]}\n")
        else:
            kept.append(i)
    return kept


_LEFT = {}  # lane id -> why the last look (scope_filter) left it out, where it asks again


def asks_again(tid):
    return str(tid).upper() in _LEFT


def left_why(tid):
    return _LEFT.get(str(tid).upper(), "it was not in this land's gate; a land that runs its own gate lands it")


def landed():
    """This land put something where it lands, though the trunk stands still (a big task's branch)."""
    if _SCOPE_DOOR:
        _SCOPE_DOOR.landed = True


def extend_land_scope(p, ids, verb, command):
    """A keep loop's lanes that arrived since its gate: the gate runs for them now, and they join the scope only if it passes.
    None when they joined; else the line that holds the rest (they are left, not merged). A stage that asks is asked for each
    by itself: asked together, a yes would be about a set that the next lane to finish changes."""
    global _LAND_SCOPE
    ids = sorted({str(i).upper() for i in ids if i})
    _LAND_SCOPE = {} if _LAND_SCOPE is None else _LAND_SCOPE
    if _effective(p, "land", ids or [None], verb)[0]["mode"] != "ask":
        hold = stage_hold(p, "land", ids or [None], verb, command)
        if hold is None:
            _LAND_SCOPE.update(dict.fromkeys(ids, ""))
        return hold
    held = {i: _ask_again(p, i, _lane_at(p, i)) for i in ids}
    for i, hold in held.items():  # each waits for its answer: a train that leaves it out parks it no more than one that moved
        _LEFT.pop(i, None)
        if hold:
            _LEFT[i] = hold
    return "; ".join(filter(None, held.values())) or None


class Approval:
    """An approval minted by a land whose gate passed for these lanes (T-13430, review): the lane list in a pipe this process
    wrote and closed, handed to the child by fd. `env` names the fd and this pid; `fds` are the fds the child must inherit;
    `ack_read` is set for a spawn, whose parent waits on it (settle) before it exits."""

    def __init__(self, env, fds, ack_read, ack_write, ino):
        self.env, self.fds, self.ack_read, self.ack_write, self.ino = env, tuple(fds), ack_read, ack_write, ino  # ino: the pipe's

    def settle(self, wait_s=10.0):
        """The parent's side after a spawn: close its copies, then wait (bounded) until the child has spent the approval or
        exited, so the approver is still alive when the child checks that it is its parent."""
        import select
        for fd in self.fds:
            if fd != self.ack_write:
                _close(fd)
        _close(self.ack_write)
        if self.ack_read is None:
            return
        try:
            select.select([self.ack_read], [], [], wait_s)
        finally:
            _close(self.ack_read)


def _close(fd):
    try:
        os.close(fd)
    except OSError:
        pass


def mint_approval(p, ids, *, ack=False):
    """The approval for these lanes. Only a land whose gate just passed for them calls this (lanes.cmd_lane sets gate_ids,
    and train.py mints from it); an approval names the lanes it covers, so none is refused, and the tip of each that the person
    said yes to ("": nobody was asked). ack: a background spawn. The yes goes with it: this process gives none back."""
    ids = sorted({str(i) for i in ids if i})
    if not ids:
        raise c.PolicyError("an approval names the lanes it covers: none were gated, so none is minted")
    tips = {i: (_LAND_SCOPE or {}).get(i.upper(), "") for i in ids}
    payload = json.dumps([p.slug, os.path.realpath(p.dir), tips], separators=(",", ":")).encode("utf-8")
    if len(payload) > APPROVAL_MAX:
        raise c.PolicyError("too many lanes for one approval: the land is gated by its own run instead")
    r, w = os.pipe()
    try:
        # There is no reader until we return. Never wait for space or pass a truncated list.
        os.set_blocking(w, False)
        if os.write(w, payload) != len(payload):
            raise BlockingIOError("short approval write")
        ino = os.fstat(r).st_ino
        ack_r, ack_w = os.pipe() if ack else (None, None)
    except OSError as exc:
        _close(r)
        raise c.PolicyError("the approval pipe was unavailable or too small, run the land gate again") from exc
    finally:
        _close(w)
    if _SCOPE_DOOR:
        _SCOPE_DOOR.landed = True
    env, fds = {APPROVAL_FD_ENV: str(r), APPROVAL_PID_ENV: str(os.getpid())}, [r]
    if ack:
        env[APPROVAL_ACK_ENV] = str(ack_w)
        fds.append(ack_w)
    return Approval(env, fds, ack_r, ack_w, ino)


def _read_all(fd, wait_s=5.0):
    """Only a complete, bounded message terminated by EOF can carry an approval."""
    import select
    out, deadline = bytearray(), time.monotonic() + wait_s
    while True:
        left = deadline - time.monotonic()
        if left <= 0 or not select.select([fd], [], [], left)[0]:
            raise ValueError("incomplete approval")
        chunk = os.read(fd, APPROVAL_MAX + 1 - len(out))
        if not chunk:
            return out.decode("utf-8")
        out.extend(chunk)
        if len(out) > APPROVAL_MAX:
            raise ValueError("oversized approval")


def _is_land_process(pid):
    """Check the interpreter, CLI path and actual verb. Arguments somewhere in a command are insufficient."""
    try:
        if not os.path.samefile(f"/proc/{pid}/exe", sys.executable):
            return False
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            argv = [os.fsdecode(a) for a in f.read().rstrip(b"\0").split(b"\0")][1:]
        while argv and argv[0] in ("-B", "-s", "-E", "-I", "-u"):
            argv.pop(0)
        if not argv:
            return False
        path = os.path.realpath(os.path.join(f"/proc/{pid}/cwd", argv.pop(0)), strict=True)
        if path not in (os.path.realpath(os.path.join(c.PLUGIN_ROOT, "bin", n)) for n in ("fm", "sampo")):
            return False
    except (OSError, ValueError, OverflowError):
        return False
    if argv and argv[0] in ("-p", "--project"):
        argv = argv[2:]
    elif argv and argv[0].startswith("--project="):
        argv = argv[1:]
    return argv[:2] == ["lane", "land"]


def forget_approval_env():
    """The approval is spent (or refused): this process drops its variables, so no descendant inherits them."""
    for k in (APPROVAL_FD_ENV, APPROVAL_PID_ENV, APPROVAL_ACK_ENV):
        os.environ.pop(k, None)


def _pipe_end(fd, writable=False):
    """The Linux approval handoff uses an anonymous pipe in a specific direction."""
    import fcntl
    import stat
    info = os.fstat(fd)
    if (fd >= 3 and stat.S_ISFIFO(info.st_mode)
            and fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_ACCMODE == (os.O_WRONLY if writable else os.O_RDONLY)
            and os.readlink(f"/proc/self/fd/{fd}") == f"pipe:[{info.st_ino}]"):
        return info.st_ino
    return None


def _same_pipe(fd, ino):
    """The inherited descriptor is the pipe the approver recorded (its inode, passed as an argument): anything else refuses."""
    try:
        return ino is not None and _pipe_end(fd) == int(ino)
    except (OSError, ValueError, OverflowError):
        return False


def approved_for(p, ids, ino=None, some=False):
    """{id: the tip its yes was about, "" where nobody was asked} when the approval in the environment covers every lane in ids. It is spent here: the pipe is read once and
    closed. Refused in an agent session (the gate decides there), and unless it was written by this very process (a
    restart's exec) or by its parent (a background spawn, which waits for the ack this writes). Anything else: False. some: also
    where a lane it does not name finished since, for a caller that asks about that one (landing.ask)."""
    fd_s, pid_s = os.environ.get(APPROVAL_FD_ENV, ""), os.environ.get(APPROVAL_PID_ENV, "")
    if not fd_s or not pid_s or not ids:
        return False
    try:
        fd, approver = int(fd_s), int(pid_s)
    except ValueError:
        return False
    if not _same_pipe(fd, ino):
        return False  # A stale variable must not close somebody else's file.
    ok = False
    try:
        if not agent_session(p) and approver in (os.getpid(), os.getppid()) and _is_land_process(approver):
            os.set_blocking(fd, False)
            message = json.loads(_read_all(fd))
            if (isinstance(message, list) and len(message) == 3 and message[:2] == [p.slug, os.path.realpath(p.dir)]
                    and isinstance(message[2], dict) and all(i and isinstance(t, str) for i, t in message[2].items())):
                names, named = {str(i) for i in ids}, set(message[2])
                ok = (names <= named or some and bool(names & named)) and {i.upper(): t for i, t in message[2].items()}
    except (OSError, ValueError, RecursionError):  # a closed or foreign descriptor is no approval
        ok = False
    finally:
        _close(fd)
    if ok and os.environ.get(APPROVAL_ACK_ENV):
        try:
            ack = int(os.environ[APPROVAL_ACK_ENV])
            if _pipe_end(ack, writable=True) is not None:
                try:
                    os.set_blocking(ack, False)
                    os.write(ack, b"1")
                finally:
                    _close(ack)
        except (OSError, ValueError, OverflowError):
            pass
    return ok


# ---------------------------------------------------------------- asks (T-10553)
# An ask is a card in meta pending_asks: stage, task, tool, redacted params and expiry. The ask of a held stage (ask_away,
# file_asks) has no token: it is settled by the person's yes at the verb's terminal prompt (_close_ask) or, when it says what
# the yes covers, by its id (_answer_in). A card opened with answerable=True also keeps the hash of a six-hex token, which its
# caller shows to the person alone: their next typed prompt that is exactly "yes|no|always TOKEN" answers it, anything else
# leaves it open. An answer records a decision and never grants a guard category.

ASK_ANSWERS = ("yes", "no", "always")
ASK_REPLY = re.compile(r"(yes|no|always)\s+([0-9a-f]{6})")  # matched against the whole prompt, never a line of it
ASK_KEEP = 50  # open cards kept in meta, newest


def _token_hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _redacted(params):
    """The card's parameters with secrets masked: core.redact for pasted secrets, core.redact_command for the shell forms
    it misses (curl -u user:password, T-6300)."""
    if isinstance(params, dict):
        return {k: _redacted(v) for k, v in params.items()}
    if isinstance(params, list):
        return [_redacted(v) for v in params]
    if isinstance(params, str):
        return c.redact_command(c.redact(params))
    return params


def _live(cards, now):
    return [a for a in cards or [] if isinstance(a, dict) and isinstance(a.get("expires"), (int, float))
            and (a["expires"] > now or a.get("kept") is True)]  # kept: opened before the person went away (T-10556)


def pending_asks(p, now=None):
    """The open cards: not yet expired, in the order they were opened."""
    return _live(c.read_meta(p).get("pending_asks"), time.time() if now is None else now)


def open_ask(p, stage, task, tool, params, session=None, timeout=None, answerable=True, subject="", on_timeout=None, covers=None, tips=None, lanes=None):
    """File a card and return (card, token). The token is returned once, to the caller that shows it to a person; only its
    hash is stored, so meta and sampo gate pending never hold a token that could answer. answerable=False: no token at all
    ("" is returned), so there is no hash to try 16 million tokens on. subject: what a yes covers; such a card is answered by
    its id (_answer_in), and its on_timeout is applied when nobody does (_expire). _tell_ask tells it, marks it told and keeps
    the hashes of the one-time codes a signed reply needs (64 random bits each)."""
    if stage not in STAGES:
        raise c.PolicyError(f"no stage {stage!r}: the stages are {', '.join(STAGES)}")
    secs = _timeout(timeout) or TIMEOUT_DEFAULT
    now = time.time()
    token = secrets.token_hex(3) if answerable else ""
    card = {"id": secrets.token_hex(4), "stage": stage, "task": task, "tool": tool, "params": _redacted(params),
            "opened": now, "secs": secs, "expires": now + secs, "session": session or ""}
    if token:
        card["token_hash"] = _token_hash(token)
    if subject:
        briefs = [b for b in (c.find_brief(p, t) for t in str(task or "").split(",") if t) if b]
        card.update(subject=subject, on_timeout=on_timeout or "pause", types=sorted({b.type for b in briefs}) or None,
                    tier=max((b.tier for b in briefs), key=c.tier_rank, default=None), **({"covers": covers} if covers else {}),
                    **({"tips": tips} if tips else {}), **({"lanes": lanes} if lanes else {}))
    with c.lock(p.dir):
        meta = c.read_meta(p)
        rows = _expire(p, meta, now)
        meta["pending_asks"] = (meta["pending_asks"] + [card])[-ASK_KEEP:]
        c.write_meta(p, meta)
        _log_expired(p, rows)
    _log(p, "ask_opened", task=task, data={"id": card["id"], "stage": stage, "tool": tool})
    return card, token


def _back(meta, now):
    """T-10556: the person is heard again: the asking stages ask again, and each kept ask has its time anew."""
    if not meta.pop("stage_absent", None):
        return []
    kept = [a for a in meta.get("pending_asks") or [] if isinstance(a, dict) and a.pop("kept", None)]
    for a in kept:
        a["expires"] = now + (a.get("secs") or TIMEOUT_DEFAULT)  # its own setting's time
        a.pop("late", None)
    return [f"The stages that ask are on again; {len(kept)} ask(s) were kept while you were away (sampo gate pending)."] if kept else []


def resolve_asks(p, meta, text, sid="", program=False, doubt=None):
    """Notes for the prompt hook. Edits meta in place (the caller holds the lock and saves it). Only a whole prompt
    "yes|no|always ID" (a stage's ask) or "yes|no|always TOKEN" (a card with a token) from a person at the terminal answers;
    a print-mode prompt, a wrapped message, a token-less reply or a wrong token leaves every card open. An answered card
    leaves the list and is logged; nothing is granted. doubt() says why this prompt may not be the owner's ("" when it is): a
    yes or an always then leaves the card open (T-13950); a no counts. Any prompt of the person's own also ends an absence
    (_back, T-10556); one in doubt does not, since nobody is back. A waiting task's ask is named once, at the first prompt
    after it opened."""
    away = meta.get("stage_absent") and (program or doubt and doubt())
    notes = ([] if away else _back(meta, time.time())) + _resolve(p, meta, text, sid, program, doubt)
    new = [] if program else [a for a in meta.get("pending_asks") or [] if a.get("tool") == TASK_TOOL and a.get("subject") and not a.get("named")]
    named = []
    for a in new:
        a["named"], params = True, a.get("params") or {}
        about = c.fit(c.plain(str(params.get("title") or "")), 60)
        if params.get("connectors"):
            note, whole = _uses_note(c.plain(str(params["connectors"])), NOTE_USES)
            about += f"; {note}" + ("" if whole else " (sampo gate pending, in their own terminal, names them)")
            if whole and not (doubt and doubt()):
                a["shown"] = True
        named.append(f"{a['task']} at the {a['stage']} stage ({about}): yes {a['id']}, no {a['id']} or always {a['id']}")
    if named:
        notes.append("Waiting for the user's own answer: " + "; ".join(named) + ". Only a prompt they type themselves counts")
    return notes


def _resolve(p, meta, text, sid, program, doubt):
    _log_expired(p, _expire(p, meta, time.time(), hook=True))  # an ask past its time is settled at the first prompt after it
    cards = meta["pending_asks"]
    by_id = ASK_BY_ID.fullmatch(text.strip().lower()) if isinstance(text, str) else None
    if by_id:
        word, ask_id = by_id.groups()
        if program:
            return ["Ask not answered: a print-mode reply can't answer an ask (answer at the terminal)."]
        if word != "no" and doubt and (why := doubt()):
            return [f"Ask not answered, it stays open: {why}"]
        return [_answer_in(p, meta, ask_id, word, "typed prompt")[0]]
    tokened = [a for a in cards if a.get("token_hash")]
    if not tokened or not isinstance(text, str):
        return []
    word = text.strip().split(" ", 1)[0].lower() if text.strip() else ""
    if word not in ASK_ANSWERS:
        return []  # not an answer at all: an ordinary prompt
    if program:
        return ["Ask not answered: a print-mode reply can't answer an ask (answer at the terminal)."]
    m = ASK_REPLY.fullmatch(text.strip())
    if m is None:
        return ["Ask not answered: reply with the answer word and the token shown with the ask (e.g. yes ab12cd)."]
    th = _token_hash(m.group(2))
    hit = next((a for a in tokened if hmac.compare_digest(str(a["token_hash"]), th)), None)
    if hit is None:
        return [f"Ask not answered: {m.group(2)} is not the token of an open ask."]
    if m.group(1) == "always":  # T-10557: an answer saves no rule (T-10553: nothing is granted); the card stays open
        return ["Ask not answered: always saves no rule. Answer yes or no; a standing answer is a stage setting "
                "(sampo gate set STAGE auto), not an answer."]
    if m.group(1) == "yes" and doubt and (why := doubt()):
        return [f"Ask not answered, it stays open: {why}"]
    meta["pending_asks"] = [a for a in cards if a is not hit]
    c.log_event(p, "ask_answered", task=hit.get("task"), session=sid,
                data={"id": hit["id"], "stage": hit["stage"], "tool": hit["tool"], "answer": m.group(1)})
    return [f"Ask {hit['id']} ({hit['stage']}, {hit['tool']}) answered: {m.group(1)}. Nothing was granted."]
