"""T-8998: review lenses earn their place. A yield ledger per lens, tier and path class, and a same-family check.

Yield: the lane pilot writes one `lens_yield` event per lens it ran (did the lens report a MEDIUM-or-worse finding?), keyed by
the lane's tier and the class of the files it changed (docs, tests or code). A lens that ran YIELD_WINDOW times on a class and
found nothing in any of those runs is skipped there, and the pilot says so; one lane in LOCAL_SAMPLE (the pilot's own sample)
still runs it, so a skipped lens can earn its place back. A skip never takes the last lens of a close-gate group, never
leaves a lane with no lens, and never applies to a sensitive lane.

Only a Claude first read of the whole diff counts toward a skip (a local verdict, a delta read and a cached replay are weak
reads), and the adversary lens is never skipped. Paths are classed by an allowlist: a name that merely looks like a test or a
doc (conftest.py, setup files, .txt, a rules page) is code.

Same family: a lane built by a Claude model and read by Claude's adversary lens is read by the builder's own family. The check
flags it, and names the other reader: a backend of another family whose price is at most Haiku's, never a Claude model unless
claude_bench is on. That reader adds a second, advisory read; Claude's adversary read still decides. Models advise, proof
decides: the pilot's gates, the audits and the close gate stand as they were."""
import re

from sampo import core as c

YIELD_KIND = "lens_yield"
SAME_FAMILY_KIND = "same_family"
YIELD_WINDOW = 20  # runs of one lens on one class (and tier) that must all have found nothing before the lens is skipped
CLAUDE = "claude"  # the vendor name every Claude model shares
REVIEWER_MODEL = "haiku"  # what the adversary lens runs on today: the price a move may not exceed
SOURCE_TAIL = 5000  # ledger events read
RULE_DIRS = (".claude", "skills", "agents", "rules", "commands", "hooks")  # a page under one of these steers a model: code, not docs
NEVER_SKIPPED = ("adversary",)  # the security reader: no record of findings takes it out of a plan


def _kind(path):
    """"tests", "docs" or "code" for one path, by an allowlist: anything that is not plainly a test module or a page of
    prose is code, so a name can never pass a file that runs or steers something as a test or a doc. A test is a Python
    module named test_*.py or *_test.py, or any .py file under a tests/ folder, except the files that configure or start a
    suite (conftest, setup*, __init__). A doc is a Markdown or reStructuredText page that no model reads as a rule: not
    under .claude, skills, agents, rules, commands or hooks, and not CLAUDE.md or AGENTS.md. Plain text, shell, JSON,
    scripts, files with no extension and executables are code."""
    parts = str(path).lower().split("/")
    base = parts[-1]
    dirs = parts[:-1]
    stem, dot, ext = base.rpartition(".")
    if not dot:
        return "code"
    if ext == "py":
        if base == "conftest.py" or base == "__init__.py" or stem.startswith("setup"):
            return "code"
        if stem.startswith("test_") or stem.endswith("_test") or "tests" in dirs:
            return "tests"
        return "code"
    if ext in ("md", "rst") and base not in ("claude.md", "agents.md") and not any(d in RULE_DIRS for d in dirs):
        return "docs"
    return "code"


def path_class(names):
    """"docs", "tests" or "code" for the files a lane changes ('' with none, or when the diff could not be read): code when
    any file is code, else tests when any is a test, else docs (_kind's allowlist)."""
    if not names:
        return ""
    seen = {_kind(x) for x in names}
    return "code" if "code" in seen else "tests" if "tests" in seen else "docs"


def rows(p):
    """The recorded runs, oldest first: each lens_yield event's data with its task id under "task"."""
    try:
        return [dict(e.get("data") or {}, task=e.get("task")) for e in c.ledger_tail(p, SOURCE_TAIL, kinds=(YIELD_KIND,))]
    except (OSError, c.CorruptState):
        return []


def strong(r):
    """True for a row that counts toward a skip: a first read by Claude of the whole diff, not a replayed (cached) verdict. A
    local model's verdict, a read of only the fix since a stamped tip and a row with no backend or scope (an older or a
    damaged one) are weak reads, and a lens never earns a skip from them."""
    return (r.get("backend") == CLAUDE and r.get("scope") == "whole" and not r.get("cached") and not r.get("skipped"))


def window(data, lens, tier, pclass):
    """(runs, paid) of a lens's last YIELD_WINDOW runs on this tier and path class: a run is paid when the lens reported a
    MEDIUM-or-worse finding. A skipped row and a weak read (strong) are no run."""
    mine = [r for r in data if r.get("lens") == lens and r.get("tier") == tier and r.get("class") == pclass
            and strong(r)][-YIELD_WINDOW:]
    return len(mine), sum(1 for r in mine if int(r.get("found") or 0) > 0)


def never_pays(data, lens, tier, pclass):
    """True when the lens has a full window on this class and none of its runs found anything."""
    runs, paid = window(data, lens, tier, pclass)
    return runs >= YIELD_WINDOW and paid == 0


def groups(b, ptiers=()):
    """The close-gate groups (sets of lenses) the lane may be asked for: at each process tier given (the ones this review was
    planned and scored at), the one the brief claims and the one stored on it."""
    out = []
    for pt in dict.fromkeys(x for x in (*ptiers, c.claimed_ptier(b), c.stored_ptier(b)) if x):
        for g in c.audit_groups(b.tier, pt):
            if g not in out:
                out.append(g)
    return out


def skips(data, b, lenses, pclass, sensitive, probe, ptiers=lambda: (), cut=()):
    """(kept lenses, {lens: why}): the lenses whose yield says they do not pay on this class, taken out of the plan. Nothing
    is skipped on a sensitive lane, on a lane of no known class, on a probe lane (the sample that keeps the ledger honest),
    or when it would leave a lane with no lens or a close-gate group with none of its lenses in the plan. `ptiers` is a
    function giving the process tiers to read the groups at, called only when a lens has no yield to show. `cut` (T-12188)
    names the lenses an operator cut for this lane (lensledger.cut_on): they drop by the same guards."""
    kept, out = list(lenses), {}
    if sensitive or probe or not pclass:
        return kept, out
    tier = str(b.tier)
    why = {x: f"no finding in its last {YIELD_WINDOW} runs on {tier}/{pclass}" for x in lenses
           if x not in NEVER_SKIPPED and never_pays(data, x, tier, pclass)}
    why.update({x: f"cut by sampo lens act on {tier}/{pclass} (lane outside slot 0)" for x in cut
                if x in lenses and x not in NEVER_SKIPPED and x not in why})
    cands = [x for x in lenses if x in why]
    if not cands:
        return kept, out
    need = groups(b, ptiers())
    for x in cands:
        if len(kept) < 2:
            continue  # never a lane with no lens
        rest = [y for y in kept if y != x]
        if any(x in g and any(y in g for y in kept) and not any(y in g for y in rest) for g in need):
            continue  # the last lens of a group the close gate asks for
        kept = rest
        out[x] = why[x]
    return kept, out


def paid(findings, lens):
    """How many MEDIUM-or-worse findings of review()'s "lens: SEVERITY file:line text" lines belong to this lens."""
    n = 0
    for f in findings:
        who, _, rest = str(f).partition(": ")
        words = rest.split(None, 1)
        if who == lens and words and words[0].upper() in c.BLOCKING_SEVERITIES:
            n += 1
    return n


def reads(queue):
    """{lens: (backend, scope, cached)} of the round's pilot_lens lines (the lines the reviewers wrote as they ran): who read
    each lens ("local" for a local model's settled verdict, else Claude), how much of the diff ("whole" or "delta") and
    whether the verdict was replayed from the cache. A lens with no line is not here."""
    out = {}
    for ev, _tid, d in queue or ():
        if ev == "pilot_lens" and isinstance(d, dict) and d.get("lens"):
            out[d["lens"]] = ("local" if d.get("scope") == "local" else CLAUDE, str(d.get("scope") or ""), bool(d.get("cached")))
    return out


def lines(b, data, pclass, tip, ran, verdicts, findings, skipped, family, queue=()):
    """The ledger lines ((event, task, data)) of one first-round review: one lens_yield per lens that answered (not twice for
    a tip already recorded), one per lens skipped, and the same_family flag when the check raised one. Each lens_yield row
    carries its backend, scope and cached flag (reads of `queue`, the round's pilot_lens lines): a lens with none has no
    known reader and its row counts for nothing."""
    seen = {(r.get("task"), r.get("lens"), r.get("tip")) for r in data if not r.get("skipped")}
    how = reads(queue)
    out = []
    for x in ran:
        if verdicts.get(x) in ("ok", "changes needed") and (b.id, x, tip) not in seen:
            backend, scope, cached = how.get(x, ("", "", False))
            out.append((YIELD_KIND, b.id, {"lens": x, "tier": str(b.tier), "class": pclass, "tip": tip,
                                           "found": paid(findings, x), "verdict": verdicts[x], "backend": backend,
                                           "scope": scope, "cached": cached}))
    for x, why in skipped.items():
        out.append((YIELD_KIND, b.id, {"lens": x, "tier": str(b.tier), "class": pclass, "tip": tip, "skipped": True,
                                       "why": why}))
    if family:
        out.append((SAME_FAMILY_KIND, b.id, {k: family[k] for k in ("lens", "builder", "reviewer", "target", "moved")}))
    return out


# ---------------------------------------------------------------- the same-family check


def vendor(model):
    """The family a model id belongs to: "claude" for any Claude model, else the known family it names, else its own first
    word (two unknown models are the same family only when they share it). '' for no model."""
    from sampo import models
    m = str(model or "").strip().lower()
    if not m or m == "default":  # "default" names whatever the CLI runs: no family is known
        return ""
    fam = models._family(m)
    if fam in models.CLAUDE_FAMILIES:
        return CLAUDE
    return fam or m.split("/")[-1].split(":")[0].split("-")[0]


def family_of(profile):
    """The family a model profile calls: Claude for an Anthropic profile and for a CLI profile (the claude CLI), else its
    model's vendor. '' when it is not known: such a backend is never a move target."""
    from sampo import models
    prof = profile or {}
    if models.is_claude(prof) or prof.get("kind") == "cli":
        return CLAUDE
    return vendor(prof.get("model"))


def _usd(profile, table):
    """USD per million tokens (input plus output) of a backend, or None when it is not known: an explicit price, zero for a
    loopback server of this machine, the price table's for a Claude model. An unknown price is never read as cheap."""
    from sampo import models
    price = (profile or {}).get("price")
    if isinstance(price, dict):
        try:
            return float(price["in"]) + float(price["out"])
        except (KeyError, TypeError, ValueError):
            return None
    if models.profile_local(profile or {}):
        return 0.0
    if models.is_claude(profile):
        words = re.split(r"[^a-z]+", str((profile or {}).get("model") or "").lower())  # "claude-opus-4" names opus
        row = next((table[w] for w in words if w in table and w in models.CLAUDE_FAMILIES), None) or {}
        return float(row["input"]) + float(row["output"]) if "input" in row and "output" in row else None
    return None


def limit(table):
    """What the adversary lens costs now, USD per million tokens: Haiku's input plus output, None without a price table."""
    row = (table or {}).get(REVIEWER_MODEL) or {}
    return float(row["input"]) + float(row["output"]) if "input" in row and "output" in row else None


def alternatives(p, family, cost, table):
    """The backends the adversary lens could move to, cheapest first: [{name, family, cost, local}]. Another family than
    `family`, a price known and at most `cost`, and never a Claude model unless claude_bench is on for the project."""
    from sampo import models
    if cost is None:
        return []
    try:
        reg, claude_ok = models.registry(), models.claude_on(p)
    except Exception:  # an unreadable model list moves nothing: the review stays as it was
        return []
    out = []
    for e in reg:
        prof = e["profile"]
        fam, usd = family_of(prof), _usd(prof, table)
        if not fam or fam == family or usd is None or usd > cost:
            continue
        if models.is_claude(prof) and not claude_ok:
            continue
        out.append({"name": prof.get("name"), "family": fam, "cost": usd, "local": bool(e["local"])})
    return sorted(out, key=lambda x: (x["cost"], not x["local"]))


def local_pick():
    """The profile auditrun.ask_local will ask first (callcards._ask's own choice), or None: the only backend a review can
    move to today, so a move is made only when it is the one picked."""
    from sampo import models
    try:
        local = [x["profile"] for x in models.registry() if x["local"] and x["profile"].get("kind") != "systemone"]
        able = models.route("structured", local)
    except Exception:
        return None
    return able[0] if able else None


def builder_family(b):
    """The family of the model that built the lane, from its brief's builder_model: '' when it names none."""
    m = str(b.meta.get("builder_model") or "").strip().lower()
    if m == "local":
        pick = local_pick()
        return vendor((pick or {}).get("model"))
    return CLAUDE if m in ("haiku", "sonnet", "opus") else ""


def same_family(p, b, lenses, sensitive):
    """None, or the same-family flag of this lane's review: {lens, builder, reviewer, target, moved}. Raised when the
    adversary lens runs on Haiku (Claude) and the builder was a Claude model too. `target` names the backend of another
    family that should read it (alternatives: another family, at most Haiku's price, no Claude unless claude_bench is on;
    '' when none), and `moved` is True only when that backend is the local model the pilot's local path asks, on a lane
    that is not sensitive: the one other-family read the pilot can make. That read is a second opinion: Claude's own
    adversary read stands beside it and decides, and the local one only adds an advisory finding (the security reader is
    never settled by a local verdict)."""
    if "adversary" not in lenses or builder_family(b) != CLAUDE:
        return None
    from sampo import cost
    table = cost.prices().get("families") or {}
    found = alternatives(p, CLAUDE, limit(table), table)
    target = found[0] if found else None
    pick = local_pick()
    moved = bool(target and not sensitive and pick and target["name"] == pick.get("name") and target["local"])
    return {"lens": "adversary", "builder": CLAUDE, "reviewer": CLAUDE, "target": target["name"] if target else "",
            "moved": moved}


def note(skipped, family):
    """The words a report adds for the skips and the same-family flag: '' when there are none."""
    parts = []
    if skipped:
        parts.append("skipped " + ", ".join(f"{x} ({why})" for x, why in skipped.items()))
    if family:
        where = f"also read by {family['target']} (advisory)" if family["moved"] else (
            f"could also be read by {family['target']}" if family["target"] else "no cheaper backend of another family")
        parts.append(f"same family: adversary read by {family['reviewer']}, built by {family['builder']}; {where}")
    return "; ".join(parts)
