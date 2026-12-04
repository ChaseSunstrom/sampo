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
import json
import os
import re
import time

from sampo import core as c

STAGES = ("intake", "plan", "build", "review", "land", "ship", "outward")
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
GRANT_KEEP = 200  # spent grants kept in meta (gate_grants), newest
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
    return (got if any(v is not None for v in got.values()) else None), note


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
    a = x.autonomy
    if stage == "plan" and x.worst and a != "full":
        return "ask", f"default: {a} autonomy holds a large task's plan for the user's approval"
    if stage == "plan" and x.b is not None and c.needs_approval(x.b, a):
        return "ask", f"default: {a} autonomy holds {x.b.id}'s plan ({x.b.tier}) for the user's approval"
    if stage == "outward" and a != "full":
        return "ask", f"default: {a} autonomy asks before anything goes outward"
    return "auto", f"default: {a} autonomy asks nothing at {stage}"


def _decide(x, stage):
    if stage not in STAGES:
        raise c.PolicyError(f"no stage {stage!r}: the stages are {', '.join(STAGES)}")
    notes, layers = [], []  # layers: (name, label, entry), nearest first
    sources = [("task", f"task {x.b.id} (key stage_{stage})" if x.b else None,
                x.b.meta.get(f"stage_{stage}") if x.b and not x.overridden else None),
               ("project", f"project (meta stages.{stage})", x.table("project").get(stage)),
               ("machine", f"machine profile (settings stages.{stage})", x.table("machine").get(stage))]
    for name, label, raw in sources:
        got, note = _entry(stage, raw, label) if label else (None, None)
        if note:
            notes.append(note)
        if got:
            layers.append((name, label, got))
    explicit = [(n, lab, e) for n, lab, e in layers if e["mode"]]
    dmode, dwhy = _default(x, stage)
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


def _merged(old, mode, timeout, on_timeout, channels):
    e = dict(old) if isinstance(old, dict) else ({"mode": old} if isinstance(old, str) else {})
    e["mode"] = mode
    for k, v in (("timeout", timeout and int(min(timeout, TIMEOUT_MAX))), ("on_timeout", on_timeout), ("channels", channels)):
        if v:
            e[k] = v
    return e


def confinement(p):
    """Why this process may never loosen the table, or "": it runs in a lane's folder (or was handed a lane project), under
    the lane pilot's headless claude or with one of its environment markers set (either spelling, any non-empty value:
    the markers are what the pilot sets, and a child of it that unsets one is still a child), or reads a state a session
    moved (consent_overridden). Decided by the process, never by the cwd alone."""
    for name in (c.HEADLESS_ENV, c.PILOT_LANE_ENV, c.PILOT_MAIN_ENV):
        if os.environ.get(name) or c.env_get("SAMPO_" + name[len("FOREMAN_"):]):  # env_get: the SAMPO_ name or its twin
            return f"the lane pilot's environment ({name} is set)"
    if getattr(p, "lane", None) or c.caller_is_lane():
        return "a lane"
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
    if loosens:
        if confined:
            raise c.PolicyError(f"{confined} never loosens the stage table ({'; '.join(line for _, line in loosens)}): only the "
                                "user's own session does, on their words (--why); from here only a stricter mode, a stricter "
                                "on-timeout or more channels may be set")
        quote, key = _user_quote(p, why, stage, [k for k, _ in loosens])
    with c.lock(p.dir):
        meta = c.read_meta(p)
        if key:  # spent first, under the lock: a second run of the same words finds it gone
            if _spent(set(x for x in meta.get("gate_grants") or [] if isinstance(x, str)), key):
                raise c.PolicyError(f"the user's words for the {stage} stage were already used: ask again")
            meta["gate_grants"] = ([x for x in meta.get("gate_grants") or [] if isinstance(x, str)] + [key])[-GRANT_KEEP:]
        if layer == "task":
            b = c.find_brief(p, task)
            if mode == "unset":
                b.meta.pop(f"stage_{stage}", None)
            else:
                b.meta[f"stage_{stage}"] = mode
            c.save_brief(p, b)
            c.export_mirror(p)
        elif layer == "project":
            meta["stages"] = _edited(meta.get("stages"), stage, mode, timeout, on_timeout, channels)
            if not meta["stages"]:
                del meta["stages"]
        else:
            _write_machine(stage, mode, timeout, on_timeout, channels)
        if layer == "project" or key:
            c.write_meta(p, meta)
        c.log_event(p, "gate_set", task=task if layer == "task" else None,
                    data={"stage": stage, "mode": mode, "layer": layer, "timeout": timeout, "on_timeout": on_timeout,
                          "channels": channels, "loosened": bool(loosens),
                          "granted_by": "the user's words" if quote else "the caller's grant" if loosens else None,
                          "why": quote})
    return policy_for(p, stage, task)


def _edited(table_, stage, mode, timeout, on_timeout, channels):
    out = dict(table_) if isinstance(table_, dict) else {}
    if mode == "unset":
        out.pop(stage, None)
    else:
        out[stage] = _merged(out.get(stage), mode, timeout, on_timeout, channels)
    return out


def _write_machine(stage, mode, timeout, on_timeout, channels):
    from sampo import profile
    folder = profile.folder()
    os.makedirs(folder, mode=0o700, exist_ok=True)
    with c.lock(folder):
        got, ok = _settings()
        if not ok:  # never write over a file that could not be read: the user's other keys are in it
            raise c.PolicyError(f"{profile.settings_path()} can't be read as a JSON object: fix it by hand first")
        got["stages"] = _edited(got.get("stages"), stage, mode, timeout, on_timeout, channels)
        if not got["stages"]:
            del got["stages"]
        c.write_atomic(profile.settings_path(), json.dumps(got, sort_keys=True) + "\n")
        os.chmod(profile.settings_path(), 0o600)


# ---------------------------------------------------------------- the verb

def _line(stage, got):
    extra = f", {got['timeout']}s then {got['on_timeout']} via {','.join(got['channels'])}" if got["mode"] == "ask" else ""
    return f"{stage:<8} {got['mode']:<6} {got['layer']}{extra}"


def cmd_gate(args):
    """sampo gate show [STAGE] [--task ID] | set STAGE MODE [--machine | --task ID] [--timeout S] [--on-timeout X]
    [--channel NAME]... [--why "the user's words"] | explain STAGE [--task ID].  Tightening is free; loosening needs --why,
    a quote of the user's own signed prompt, and never comes from a lane or a headless pilot."""
    from sampo import cli
    p = cli.resolve(args)
    action, words = args.action or "show", list(args.words or [])
    task = getattr(args, "task", None)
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
