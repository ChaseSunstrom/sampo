"""T-5897: the user's own prompt words to one guarded verb. The guard keeps some commands the user's to run (a trigger
budget, a risk switch): an agent that runs one is refused, and a user who asked for it in plain words should not have to
type a command themselves. The prompt hook sees the user's words verbatim, so a Verb here pairs a matcher over those
words with the one guarded call it stands for; `apply` is the hook's single entry.

A grant is one use and short: its key (verb, arguments, the words) is spent by the ledger row `user_grant` that names
the prompt, and the same words again inside EXPIRY_S are the same grant (a prompt delivered twice), never a second use.
Words inside a quote, a code span, a block quote or a paste are somebody's text, not the user's ask: they match nothing
(unquoted). Only a short, plain sentence counts (MAX_WORDS), never a question, a conditional or a negation; the one question that
counts is a polite request to keep main pushed ("can you make sure to keep pushing to main?", T-6359). The hook
calls apply only for a person's own prompt (not a program's, an agent's, nor another session's text).

A new verb: write a find(clean_text) -> args dict or None and a run(p, args) -> one line, add a Verb to VERBS, and a test
beside test_userwords. Nothing else decides who may call it: the call site (the hook) does, once, for every verb."""
import datetime
import hashlib
import json
import re
from typing import Callable, NamedTuple

from sampo import core as c

EXPIRY_S = 120   # the same words inside this are the one grant, spent already
MAX_WORDS = 30   # a grant is a short sentence; a long request that happens to hold the phrase is a request


class Verb(NamedTuple):
    name: str
    find: Callable   # (clean text) -> an args dict, or None when these words don't ask for it
    run: Callable    # (project, args) -> the one line to tell the user
    ask: bool = False  # True: the verb judges questions itself (a polite request counts), see find_keep_pushed


# ---------------------------------------------------------------- the user's words, minus what is quoted

_QUOTED = (re.compile(r"```.*?(?:```|\Z)", re.S), re.compile(r"`[^`\n]*`"), re.compile(r"<pasted_content[^>]*>.*?(?:</pasted_content[^>]*>|\Z)", re.S),
           re.compile(r"<(code|pre)\b[^>]*>.*?(?:</\1\s*>|\Z)", re.S | re.I),
           re.compile(r"(?m)^(?: {4}|\t).*$"), re.compile(r"(?m)^[ \t]*>.*$"), re.compile(r"\"[^\"\n]*\""), re.compile(r"“[^”\n]*”"),
           re.compile(r"‘[^’\n]*’"), re.compile(r"«[^»\n]*»"), re.compile(r"「[^」\n]*」"),
           re.compile(r"(?<!\w)'[^'\n]{3,}'(?!\w)"))
# what is left of a quote after the pairs are cut is an unbalanced one: the span it opened is somebody's text we can't bound
_STRAY = re.compile(r"[\"“”`«»「」‘]|(?<!\w)'(?=\w)|<(?:code|pre)\b|<pasted_content", re.I)
_OPENERS = frozenset("should what why how is are does did whether if when which who can could would will do shall may".split())
# a block Claude Code or Sampo put in the turn, anywhere in it: the text around it is not the user's (core.MACHINE_TAGS)
_MACHINE_ANY = re.compile(r"<\s*(?:" + "|".join(re.escape(t) for t in c.MACHINE_TAGS) + r"|(?:local-)?command-[a-z-]+)(?=[\s>/])", re.I)


def unquoted(text):
    """The text with every quoted, code, block-quoted and pasted span cut out: what the user said in their own voice."""
    text = str(text or "")
    for rx in _QUOTED:
        text = rx.sub(" ", text)
    return " ".join(text.split())


def _sentence(clean, ask=False):
    """The words to match: None for an empty, long or conditional message, or one with an unbalanced quote. A question
    is None too, unless `ask` (a verb that judges its own question: find_keep_pushed), which gets every other word."""
    words = clean.split()
    if not words or len(words) > MAX_WORDS or _STRAY.search(clean):
        return None
    if ask:
        return clean
    if "?" in clean or words[0].lower().strip(",.") in _OPENERS:
        return None
    return clean


# ---------------------------------------------------------------- verb: a trigger's daily budget (T-5897)

_ALL = ("discovered", "followup", "self")
# Tight (T-5897 round 2): an explicit verb, the subject ending at a word boundary (not self-review), the value within a
# few small words of it, and the sentence ending there: "make sure follow-ups have no limit on retries" asks nothing.
_SUBJECT = (r"(?<![\w-])(?:(?P<self>(?:self|auto)[- ]?(?:filed|captured|created)|self)|(?P<disc>discovered)|(?P<fol>follow-?ups?))(?![\w-])")
_THING = r"(?:\s+(?:tasks?|items?|captures?|findings?|filings?)(?![\w-]))?"
_VALUE = r"(?:(?P<unl>unlimited)|no\s+(?:limit|cap|budget)|(?:without|with\s+no)\s+(?:a\s+)?(?:limit|cap)|(?P<n>\d{1,4})\s*(?:a|per|/|each)\s*day)\b"
_VERB = r"\b(?:set|make|let|allow|give|lift|remove|raise|limit|cap)\b(?!\s+sure\b)"
_NEAR = r"(?:\s+(?:to|at|for|of|be|have|has|file|get|go|with|a|the)){0,3}\s+"   # the small words between subject and value
_WORDS = r"(?:\s+[\w'-]+){0,%d}?\s+"
_TAIL = r"(?=\s*(?:[.,!?;:]|$)|\s+(?:please|now|today|thanks)\b)"
_BUDGET = (re.compile(rf"{_VERB}{_WORDS % 6}{_SUBJECT}{_THING}{_NEAR}{_VALUE}{_TAIL}", re.I),
           re.compile(rf"{_VERB}{_WORDS % 3}{_VALUE}{_NEAR}{_SUBJECT}{_THING}{_TAIL}", re.I))
_NEGATED = re.compile(r"\b(?:don'?t|do\s+not|never|cannot|can'?t|won'?t|shouldn'?t|not)\b", re.I)


def find_budget(clean):
    """{"triggers": [...], "budget": "unlimited" or N} for a plain request to lift or set the daily budget of the
    self-filed (discovered, followup, self), discovered or follow-up tasks, else None."""
    if _NEGATED.search(clean):  # a negation anywhere in the sentence: not a plain ask
        return None
    for rx in _BUDGET:
        m = rx.search(clean)
        if not m:
            continue
        n = int(m.group("n")) if m.group("n") else None
        if n == 0:
            continue
        names = _ALL if m.group("self") else ("discovered",) if m.group("disc") else ("followup",)
        return {"triggers": list(names), "budget": n if n else "unlimited"}
    return None


def run_budget(p, args):
    from sampo import triggers
    triggers.set_rows(p, args["triggers"], budget=args["budget"])
    what = "an unlimited budget" if args["budget"] == triggers.UNLIMITED else f"a budget of {args['budget']} a day"
    return f"Trigger budget set from your words: {', '.join(args['triggers'])} now have {what}."


# ---------------------------------------------------------------- verb: keep main pushed (T-5938)

# T-6590: the words that make a keep-pushed sentence a prohibition or a condition ("keep pushing to main unless the build
# is red", "never keep main pushed", "stop keeping main pushed"): none of them is a grant
_NOT_KEPT = re.compile(r"\b(?:forbid\w*|prohibit\w*|disallow\w*|stop|stops|avoid\w*|no|unless|if|when|whenever|once|until|"
                       r"till|provided|only\s+(?:if|when)|as\s+long\s+as|in\s+case)\b", re.I)

# "keep pushing to main", "keep main pushed", "make sure to keep pushing main": a plain, whole-sentence ask to ship trunk
# to the remote's main after each train. The sentence is the quote the standing ship stores.
_KEEP_PUSH = (re.compile(rf"\bkeep\s+(?:on\s+)?(?:pushing|shipping)(?:\s+(?:it|trunk|everything|this))?\s+(?:to\s+)?(?:origin(?:/|\s+)|the\s+remote'?s?\s+)?main\b{_TAIL}", re.I),
              re.compile(rf"\bkeep\s+(?:origin(?:/|\s+))?main\s+(?:pushed|shipped|up\s+to\s+date){_TAIL}", re.I))


# the words before an ask that make it a polite request: "can you ...", "could you ...", "would/will you ...", "please ...",
# then only request words (the "make sure to" of "can you make sure to keep pushing to main?"), never a question's words
# ("can you tell me whether we should …" is a question about the ship, not a request to keep it pushed): see T-6359 review
_REQ_WORDS = "make|sure|to|be|ensure|remember|just|also|still|always|keep|continue|go|on|that|we|you|it|this|the|and|please"
_REQ_LEAD = re.compile(r"(?:(?:and|so|also|but|ok|okay|hey|now|then)\W+)?(?:(?:can|could|would|will)\s+you\b|please\b)"
                       rf"(?:\s+(?:{_REQ_WORDS})\b){{0,5}}\s*$", re.I)


def find_keep_pushed(clean):
    """{"why": the sentence} for an ask to keep main pushed, else None: the one sentence (cut at a . ! ? or ; followed by a
    space or the end) the ask is in, capped at 300, never the rest of the message. A plain statement ("keep main pushed")
    or a polite request ("can you make sure to keep pushing to main?") is the ask. A question is not, unless its sentence
    is that polite request: "should we keep pushing?", "why is main behind?" and any second question in the message are
    refused, and so is a question that comes between the request and the ask."""
    if _NEGATED.search(clean):
        return None
    for rx in _KEEP_PUSH:
        m = rx.search(clean)
        if m:
            ends = [e.end() for e in re.finditer(r"[.!?;]+(?=\s|$)", clean)]
            start = max([e for e in ends if e <= m.start()], default=0)
            end = min([e for e in ends if e >= m.end()], default=len(clean))
            sentence = clean[start:end].strip()
            if "?" in clean or sentence.split()[0].lower().strip(",.") in _OPENERS:  # a question somewhere: the ask must be it
                tail_please = re.search(r"\bplease\W*$", sentence, re.I) and sentence.split()[0].lower().strip(",.") not in _OPENERS
                polite = _REQ_LEAD.match(clean[start:m.start()].strip()) or tail_please
                if clean.count("?") != sentence.count("?") or not polite:
                    return None
            if _NOT_KEPT.search(sentence):  # T-6590: a prohibition or a condition on the push is no ask to keep it pushed
                return None
            if re.search(r"[\"“”`«»]", sentence):  # T-6590: a quoted ask is the user talking about the words, not asking
                return None
            return {"on": True, "why": sentence[:300]}
    return None


def run_keep_pushed(p, args):
    if getattr(p, "lane", None):  # the hook runs in the user's session; a lane's project never turns it on
        return "Standing ship not turned on: this is a builder lane."
    c.set_standing_ship(p, True, args["why"], "the prompt hook")
    return "Keep main pushed, from your words: the standing ship is on, so the land now ships trunk to the remote's main after each train that merged."


# ---------------------------------------------------------------- verb: a project switch the user says (T-11810)

# The guard keeps these switches the user's to type (fmguard.USER_ONLY_FM). Said in plain words, the sentence below is the
# user's own ask, and the refusal names it (fmguard.USER_WORDS: a test keeps the two in step). Each is one meta key, set
# and logged as its CLI verb does it (cli.cmd_posture, cmd_approve_reads, cmd_claude_bench).
_SWITCHES = {  # sentence -> (meta key, its value, the event and its data the CLI logs, the line Sampo says back)
    "sampo posture lite": ("posture", "lite", ("posture", {"posture": "lite"}),
                           "Posture lite, from your words: only the guard's hook runs in this project."),
    "sampo approve-reads on": ("approve_reads", True, ("approve_reads", {"on": True}),
                               "Approve-reads on, from your words: Sampo answers the permission dialog for commands that "
                               "only read."),
    "sampo claude-bench on": ("claude_bench", True, ("claude_bench", {"on": True}),
                              "Claude benchmarks on, from your words: benchmarks, evals and comparisons may call Claude "
                              "models here."),
}


def find_switch(clean):
    """{"sentence": ...} when the words are exactly one switch's sentence (a final full stop or 'please' allowed), else None."""
    said = re.sub(r"\s+", " ", clean.strip().lower()).rstrip(".!")
    said = said[len("please "):] if said.startswith("please ") else said
    return {"sentence": said} if said in _SWITCHES else None


def run_switch(p, args):
    if getattr(p, "lane", None):  # the hook runs in the user's session; a lane's project never gets a switch from it
        return "Not turned on: this is a builder lane."
    key, value, (event, data), line = _SWITCHES[args["sentence"]]
    c.update_meta(p, **{key: value})
    with c.lock(p.dir):
        c.log_event(p, event, data=data)
    return line


VERBS = (Verb("triggers-budget", find_budget, run_budget),
         Verb("standing-ship", find_keep_pushed, run_keep_pushed, ask=True),  # a polite request is its ask (T-6359)
         Verb("project-switch", find_switch, run_switch))


# ---------------------------------------------------------------- the hook's entry

def find(text):
    """[(verb, args)] the user's own words in text ask for. Nothing for a slash command line (Sampo itself types
    "/compact Keep T-x <title>" into the pane: the title is not the user's) or a prompt holding a machine block anywhere."""
    text = str(text or "")
    if text.lstrip().startswith("/") or _MACHINE_ANY.search(text):
        return []
    clean = unquoted(text)
    plain, asked = _sentence(clean), _sentence(clean, ask=True)
    out = []
    for v in VERBS:
        sentence = asked if v.ask else plain
        args = v.find(sentence) if sentence else None
        if args:
            out.append((v, args))
    return out


def _key(verb, args, clean):
    return hashlib.sha256(json.dumps([verb.name, args, clean.lower()], sort_keys=True).encode()).hexdigest()[:12]


def _turn(clean):
    return hashlib.sha256(clean.lower().encode()).hexdigest()[:12]


def apply(p, text, session=None, now=None):
    """Run each verb the user's words ask for, once: the lines to tell the user. Each grant is a `user_grant` ledger row
    (the verb, its arguments, the prompt) written before the verb runs, so a run that fails still spent it. A prompt
    delivered twice is one grant: the words are skipped only while their grant is the newest row inside EXPIRY_S (an
    "unlimited", a "5 a day" and the "unlimited" again are three grants), and the skip says so. Never raises for a
    verb's failure: that says so in its line."""
    found = find(text)
    if not found:
        return []
    now = now or datetime.datetime.now(datetime.timezone.utc)
    since = (now - datetime.timedelta(seconds=EXPIRY_S)).strftime("%Y-%m-%dT%H:%M:%SZ")
    clean = unquoted(text)
    sid = session or c.session_id()
    # only this session's own prompt grants count: a row another writer posted (via, session) is not a spent grant
    rows = [e.get("data") or {} for e in c.ledger_events(p, ["user_grant"], since=since)
            if e.get("session_id") == sid and (e.get("data") or {}).get("via") == "prompt"]
    turn = _turn(clean)
    spent = {r.get("key") for r in rows if r.get("turn") == turn} if rows and rows[-1].get("turn") == turn else set()  # the newest words
    sensitive = bool(c.read_meta(p).get("sensitive"))
    lines = []
    for verb, args in found:
        key = _key(verb, args, clean)
        if key in spent:
            lines.append(f"Sampo: an identical grant is already on the ledger ({verb.name}, a moment ago); nothing was run again.")
            continue
        data = {"verb": verb.name, "args": args, "key": key, "turn": _turn(clean), "via": "prompt", "expires_s": EXPIRY_S}
        if not sensitive:
            data["prompt"] = c.fit(c.redact(c.plain(text)), 300)
        c.log_event(p, "user_grant", data=data, session=session)
        try:
            lines.append(verb.run(p, args) + " (Done by Sampo's prompt hook, not the model.)")
        except Exception as e:  # the grant is spent and logged: say it didn't run rather than let it look done
            if verb.name == "triggers-budget" and isinstance(e, c.LockTimeout):
                lines.append("Task budget unchanged. The state lock was busy and the request did not run.")
            elif verb.name == "triggers-budget":
                lines.append(f"Sampo: {verb.name} did not run ({type(e).__name__}); in a terminal: sampo triggers set NAME --budget N|unlimited.")
            else:
                # A setting may have been written before its follow-up ledger lock failed.
                why = "the state lock was busy" if isinstance(e, c.LockTimeout) else "the operation failed"
                lines.append(f"Could not confirm {verb.name} because {why}. Check the current setting before retrying.")
    return lines


# ---------------------------------------------------------------- "X of X" (T-3318) and incoming units (T-4104)

_OF_OF = re.compile(r"\b([A-Za-z][\w-]*)((?:\s+of\s+\1\b)+)", re.I)
KINDS = ("request", "task", "subtask", "follow-up", "finding")
MERGEABLE = ("subtask", "follow-up", "finding")  # a small unit of these joins the active task it touches
SMALL_FILES = 2  # an S-tier task (1-2 files): a task this size joins an active task it touches too


def of_of(text):
    """T-3318: (name, depth) for "X of X" in the user's words, depth = how many X: "kalevala of kalevala" is 2, a layer on
    top of kalevala. None for anything else."""
    m = _OF_OF.search(str(text or ""))
    return (m.group(1).lower(), 1 + len(re.findall(r"\bof\b", m.group(2), re.I))) if m else None


def layers(name, depth):
    """T-3318: the depth chain for "X of X": depth 1 is X itself, each deeper layer applies X to the one before it
    (`to` names that layer's depth; None for the base)."""
    return [{"depth": k, "applies": name, "to": k - 1 if k > 1 else None} for k in range(1, max(1, int(depth)) + 1)]


def classify_incoming(kind, scope, active):
    """T-4104: where an incoming unit goes. `kind` is the caller's (what the intake says it is). A subtask, follow-up or
    finding, or a task of S-tier size (SMALL_FILES or fewer files), that touches an active task's files joins that task
    (merge_into) instead of becoming a task of its own. A request keeps its own record."""
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}; one of {', '.join(KINDS)}")
    files = set(scope or ())
    mergeable = kind in MERGEABLE or (kind == "task" and 0 < len(files) <= SMALL_FILES)
    join = next((t.get("id") for t in active or () if files & set(t.get("scope") or ())), None) if mergeable else None
    return {"kind": kind, "merge_into": join}


def kind_of(source):
    """T-4104: the incoming kind a capture source files as: a user's ask a request, a followup a follow-up, a discovered
    item a finding, any other source (self, cross-project) a task."""
    return {"user": "request", "followup": "follow-up", "discovered": "finding"}.get(source, "task")
