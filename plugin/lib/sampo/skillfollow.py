"""T-11376: whether a skill a hook names is followed. A session names a skill (skill_named: a hook's note, or a
`/sampo:x` the user typed) and follows it when it loads it (a Skill call, or a typed slash). measure() folds a day's
events into {skill: {named, followed, rate, used}}, counted per session; used is loaded or one of its own steps' commands
run after the naming (STEP_VERBS). cores() is a skill's own numbered steps under a byte budget: a builder's brief carries
its stage's cores, since a builder never loads a skill. Hook notes do not carry cores: their per-turn context budgets
(test_hooks) are smaller than one core. `sampo next` prints the steps in one line (hint_steps) under the skill it names."""
import collections
import os
import re

from sampo import core as c

SKILL_EVENTS = ("tool", "skill_named", "slash")  # the events that show a skill's use: a tool's call, a hook's note, a typed slash
FOLLOW_MIN = 0.7  # the share of named sessions that followed a skill (T-11376's criterion)
MIN_NAMED = 5  # a skill named in fewer sessions than this is too few to score
CORE_BYTES = 1200  # per skill: the inlined steps, cut at a line
INLINE_MAX = 2  # skills inlined into one hook output, at most

STEPS_CHARS = 260  # the one-line form of a skill's steps

# The commands of a skill's steps that say a session is at them. One that a tenth of all sessions run whatever they were told
# says nothing and is left out: of the 1,212 sessions of 9 to 23 December, focus was in 37%, task finish 36%, audit 32%,
# capture 23%, next 22%, task prove 14%; none of these is over 6%. A skill with no such command (next, review) has no row:
# whether it was used without a load is not measurable, and never read as used.
STEP_VERBS = {
    "debug-test": {"fail", "whyred", "bisect", "record", "task hypo"},
    "intake": {"intake", "map"},
    "problem-solving": {"bisect", "whyred", "oracle", "task hypo"},
    "refactor": {"graph", "sym"},
    "performance": {"graph", "sym"},
    "security-audit": {"secrets", "find", "prove"},
    "research": {"research", "recall", "lib"},
}

_NUMBERED = re.compile(r"^(?:\d+\. |\s)")
_STEP = re.compile(r"\d+\. (?:\*\*(.+?)\*\*|([^:.(,;]+))")
_HINTED = re.compile(rf"(?:{'|'.join(c.NAMESPACES)}):([a-z][a-z-]*)")


def _body(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return ""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        text = text[end + 4:] if end > 0 else text
    return text


def core_text(name, root=c.PLUGIN_ROOT):
    """The skill's numbered steps: from its first "1. " line through the indented or numbered lines after it. ""
    when it has none."""
    lines = _body(os.path.join(root, "skills", name, "SKILL.md")).splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r"1\. ", ln)), None)
    if start is None:
        return ""
    out = []
    for ln in lines[start:]:
        if ln.strip() == "" or _NUMBERED.match(ln):
            out.append(ln)
        else:
            break
    return "\n".join(out).strip()


def steps(name, root=c.PLUGIN_ROOT):
    """The skill's numbered steps by their leads, on one line ("" when it has none)."""
    leads = [(m[1] or m[2]).strip(" :.") for m in map(_STEP.match, core_text(name, root).splitlines()) if m]
    return c.fit(" → ".join(leads), STEPS_CHARS)


def hint_steps(hint):
    """The steps of the first skill a hint names, "" when it names none that has steps."""
    m = _HINTED.search(hint or "")
    return steps(m[1]) if m else ""


def steps_once(hint, sid):
    """hint_steps, once a session for each skill, as the hooks name a skill; a start or a compaction re-arms it with their
    notes. Told each time when no session is known."""
    m = _HINTED.search(hint or "")
    said = steps(m[1]) if m else ""
    if said and sid:
        from sampo import hooks
        return said if hooks._first_time(sid, f"skill-steps-{m[1]}") else ""
    return said


def used(name, event):
    """True when a tool event ran a command of the named skill's own steps."""
    if event.get("tool") != "Bash":
        return False
    return (event.get("verb") or c.sampo_verb(event.get("target"))) in STEP_VERBS.get(name, ())


STAGE_SKILLS = {"FIX": ("debug-test",), "CLEAN": ("refactor",), "PERFORMANCE": ("performance",),
                "SECURITY": ("security-audit",)}  # a builder of this task type gets these skills' cores in its brief


def stage_skills(task_type):
    return list(STAGE_SKILLS.get(task_type, ()))


def cores(names, root=c.PLUGIN_ROOT):
    """The core steps of the named skills that have one, each cut at CORE_BYTES, as one block ("" when none has one)."""
    parts = []
    for name in list(dict.fromkeys(names))[:INLINE_MAX]:
        text = core_text(name, root)
        if not text:
            continue
        if len(text) > CORE_BYTES:
            text = text[:CORE_BYTES].rsplit("\n", 1)[0] + f"\n(more: skills/{name}/SKILL.md)"
        parts.append(f"Sampo skill {name}, its steps (relative to skills/{name}/):\n{text}")
    return "\n\n".join(parts)


def measure(rows):
    """{skill: {"named": n, "followed": m, "rate": m / n, "used": u}} over a day's events, oldest first. A session names a
    skill (skill_named) and follows it when it loads it: a Skill call, or a typed slash. It used it when it loaded it or
    ran a command of its steps after the naming; None for a skill with no command that would show it (STEP_VERBS)."""
    named =collections.defaultdict(set)
    loaded = collections.defaultdict(set)
    ran = collections.defaultdict(set)
    for e in rows:
        sid, kind = e.get("session_id"), e.get("kind")
        if kind == "skill_named":
            for s in e.get("skills") or []:
                named[s].add(sid)
        elif kind == "slash":
            for s in e.get("skills") or []:
                loaded[s].add(sid)
        elif kind == "tool" and e.get("tool") == "Skill":
            loaded[str(e.get("target") or "").split(":")[-1]].add(sid)
        elif kind == "tool":
            for s in named:
                if sid in named[s] and used(s, e):
                    ran[s].add(sid)
    out = {}
    for s in sorted(named):
        followed = named[s] & loaded[s]
        n = len(named[s])
        out[s] = {"named": n, "followed": len(followed), "rate": round(len(followed) / n, 3),
                  "used": len(followed | ran[s]) if s in STEP_VERBS else None}
    return out


def verdict(rows):
    """(met, lines) of T-11376's 70% over live events: each skill named in MIN_NAMED sessions or more was loaded, or its own
    steps' commands run, in FOLLOW_MIN of them. A skill with no command of its own is judged by its loads alone, and says
    so; one that every idle session names (doctor.IDLE_NAMED), and a workflow, are shown and not judged. With no skill to
    judge it is not met: too few sessions prove nothing."""
    from sampo import doctor
    met, judged, lines = True, 0, []
    for s, r in sorted(measure(rows).items(), key=lambda kv: -kv[1]["named"]):
        if r["named"] < MIN_NAMED or not os.path.isfile(os.path.join(c.PLUGIN_ROOT, "skills", s, "SKILL.md")):
            continue  # few sessions, or a workflow or a typo: no skill
        n = r["named"]
        got = r["followed"] if r["used"] is None else r["used"]
        ok = got >= FOLLOW_MIN * n
        text = (f"{s}: loaded in {got} of {n} sessions; not measurable otherwise" if r["used"] is None else
                f"{s}: {got} of {n} sessions ({got / n:.0%})")
        if s in doctor.IDLE_NAMED:
            lines.append(text + " (every idle session names it: not judged)")
            continue
        judged += 1
        met = met and ok
        lines.append(text + ("" if ok else f", under {FOLLOW_MIN:.0%}"))
    if not judged:
        lines.append(f"no skill was named in {MIN_NAMED} sessions or more: nothing to judge")
    return met and judged > 0, lines
