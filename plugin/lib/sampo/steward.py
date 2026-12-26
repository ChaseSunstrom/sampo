"""T-5012 (slice of T-4315): `sampo steward classify TITLE` reads a task's type and tier from its title in milliseconds, and
`sampo steward train` learns from the project's finished tasks. Cold start (no history, or no readable model) is the
built-in keyword priors alone. Once trained, a hashed bag-of-words naive Bayes (title and raw ask, crc32 into 2^16
buckets, one head for the type and one for the tier) is blended with the priors; the prior's weight is K / (K + n) for
n finished tasks learned, so a small history nudges and a large one decides. The model is research/models/steward.json
of the project's root, written whole and atomically by train (never through a symlink); a missing or malformed file
(bad JSON, a negative count, an unknown label) reads as no model, and the result says so. A title no keyword decides
is a guess, and the result lists it under `unsure`. Models advise: nothing here gates a close or a merge, and nothing is learned from Claude's output. Only
finished tasks train (their type and tier are the outcome the project recorded). `sampo steward dup` and any later
steward action dispatch to the sampo.steward_<action> module."""
import importlib
import json
import math
import os
import re
import tempfile
import time
import zlib

from sampo import core as c

TYPE_LABELS = ("FEATURE", "FIX", "PERFORMANCE", "SECURITY", "CLEAN", "RESEARCH")
TIER_LABELS = c.TIERS  # the project's own tier scale: XL, HUGE and GIANT are labels a trained model can name
MODEL = os.path.join("research", "models", "steward.json")  # under the project's root
DIM = 1 << 16          # hash buckets: a collision of two words is rare at a few hundred words a task
K = 12.0               # the priors' pseudo-count: their weight is K / (K + n) once n finished tasks are learned
EPS = 0.1              # a keyword prior is a smoothed count, so no label is ever zero
MAX_CLIP = 4000        # characters read of a title or a raw ask (a pasted log is clipped before any regex runs)
MAX_TOKENS = 400       # words one task's text keeps
MAX_MODEL = 64 << 20   # bytes of a model file read at most (all 2^16 buckets of every label fit well under it)

_WORD = re.compile(r"[a-z][a-z0-9]+")
STOP = frozenset("a an and are as at be by for from has have in is it its of on or that the this to with when "
                 "was were will not no do does should must can may if then than so but also into per via".split())

# keyword priors: a label's words, and the base count it always has (M is the default tier)
TYPE_WORDS = {
    "FIX": frozenset("fix fixes fixed fixing bug bugs crash crashes crashing broken regression regressions error errors "
                     "fails failing failure wrong rejects rejected hang hangs leak race".split()),
    "FEATURE": frozenset("add adds added adding new support supports implement implements introduce introduces allow "
                         "allows expose exposes feature command option toggle".split()),
    "PERFORMANCE": frozenset("speed faster fast slow slower latency performance optimize optimise throughput memory cpu "
                             "cache caches benchmark".split()),
    "SECURITY": frozenset("security secure auth authentication token tokens injection traversal vulnerability "
                          "vulnerable secret secrets permission permissions sandbox exploit escape csrf xss "
                          "credential credentials".split()),
    "CLEAN": frozenset("clean cleanup dead unused remove removes refactor tidy dedupe simplify rename delete obsolete".split()),
    "RESEARCH": frozenset("research investigate explore spike study survey evaluate compare measure prototype whether why "
                          "understand analyze analyse".split()),
}
TIER_WORDS = {tier: frozenset(words.split()) for tier, words in zip(c.TIERS[:4], (  # the first four of core.TIERS: S, M, L, XL
    "typo typos tiny small trivial quick comment comments docstring wording",
    "",
    "redesign rewrite migrate migration overhaul across every",
    "platform subsystem architecture entire whole",
), strict=True)}  # strict: a four-word table against a shorter or longer TIERS slice is an import error, not a silent cut
TIER_BASE = {"M": 0.5}  # the default tier, when no word says otherwise
TIER_EPS = {"HUGE": 0.01, "GIANT": 0.01}  # no keyword names these two: a cold start starts them low (a trained model can still name them)


def _clip(text):
    return str(text or "")[:MAX_CLIP]


def _words(text):
    """The lower-case words of a clipped text, stop words out, at most MAX_TOKENS of them."""
    out = [w for w in _WORD.findall(_clip(text).lower()) if w not in STOP]
    return out[:MAX_TOKENS]


def _features(title, raw=""):
    """The hashed word counts of a task: its title counted twice (the title is its summary), then its raw ask."""
    feats = {}
    for w in _words(title) * 2 + _words(raw):
        b = zlib.crc32(w.encode("utf-8")) & (DIM - 1)
        feats[b] = feats.get(b, 0) + 1
    return feats


def prior_weight(n):
    """The weight of the keyword priors after n finished tasks learned: 1.0 cold, shrinking as the count grows."""
    return K / (K + max(0, int(n)))


def _kw_probs(table, base, labels, title, eps=None):
    """The keyword priors over labels: each label's count of its words in the title, plus its base, smoothed (eps: a
    label's own smoothing where it differs from EPS)."""
    eps = eps or {}
    toks = set(_words(title))
    score = {lab: base.get(lab, 0.0) + len(toks & table.get(lab, frozenset())) + eps.get(lab, EPS) for lab in labels}
    total = sum(score.values())
    return {lab: score[lab] / total for lab in labels}


def _nb_probs(head, labels, feats):
    """Multinomial naive Bayes over the hashed counts, with Laplace smoothing, as a distribution over labels."""
    docs, total, words = head.get("docs", {}), head.get("total", {}), head.get("words", {})
    n_all = sum(docs.get(lab, 0) for lab in labels)
    # A bucket unseen in every class would only reward the smallest training set
    # via its smaller denominator. Match each input bucket once per head.
    vocabularies = [words.get(lab, {}) for lab in labels]
    known = []
    for bucket, count in feats.items():
        key = str(bucket)
        if any(vocab.get(key, 0) for vocab in vocabularies):
            known.append((key, count))
    logs = []
    for lab in labels:
        lp = math.log((docs.get(lab, 0) + 1) / (n_all + len(labels)))
        wl, denom = words.get(lab, {}), total.get(lab, 0) + DIM
        for key, count in known:
            lp += count * math.log((wl.get(key, 0) + 1) / denom)
        logs.append(lp)
    top = max(logs)
    exps = [math.exp(x - top) for x in logs]
    s = sum(exps)
    return {lab: e / s for lab, e in zip(labels, exps)}


def _tier_label(tier):
    t = c.canonical_tier(tier)
    return t if t in TIER_LABELS else ""


def _empty_head():
    return {"docs": {}, "total": {}, "words": {}}


class ModelPathError(Exception):
    """The model's file or folder is a symlink (or leaves the project): train will not write through it."""


def _count(v):
    """A count in a model: a whole number of zero or more (a bool is not one; a negative would make log(0) of it), and one a
    float holds exactly: past that no history counts so far, and a long one overflowed classify (T-7166)."""
    return isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 2 ** 53


def _valid(model):
    """A model is read only in its own shape: a dict of two heads of non-negative counts under known labels."""
    if not isinstance(model, dict) or not isinstance(model.get("heads"), dict):
        return False
    trained = model.get("trained_on")
    if not isinstance(trained, dict) or any(not _count(trained.get(k, 0)) for k in ("type", "tier")):
        return False
    for name, labels in (("type", TYPE_LABELS), ("tier", TIER_LABELS)):
        head = model["heads"].get(name)
        if not isinstance(head, dict):
            return False
        for key in ("docs", "total"):
            d = head.get(key, {})
            if not isinstance(d, dict) or any(k not in labels or not _count(v) for k, v in d.items()):
                return False
        words = head.get("words", {})
        if not isinstance(words, dict):
            return False
        for lab, wl in words.items():
            if lab not in labels or not isinstance(wl, dict) or any(not _count(v) for v in wl.values()):
                return False
    return True


def model_path(p):
    return os.path.join(p.root, MODEL)


def _path_problem(p):
    """Why the model's file or folder may not be used ('' when fine): a symlink in research/models, or one that leaves
    the project's root, is refused so that train never writes (and classify never reads) outside the project."""
    path = model_path(p)
    folder = os.path.dirname(path)
    root = os.path.realpath(p.root)
    for d in (os.path.join(p.root, "research"), folder):
        if os.path.islink(d):
            return f"{d} is a symlink"
    if os.path.lexists(folder) and not (os.path.realpath(folder) + os.sep).startswith(root + os.sep):
        return f"{folder} leaves the project"
    if os.path.islink(path):
        return f"{path} is a symlink"
    return ""


def _read_model(path, *, dirfd=None):
    """The parsed JSON of the model file, opened without following a symlink, size-capped; FileNotFoundError when absent."""
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0), dir_fd=dirfd)
    with os.fdopen(fd, "rb") as f:
        if os.fstat(f.fileno()).st_size > MAX_MODEL:
            raise ValueError("model file too large")
        return json.loads(f.read().decode("utf-8"))


def _load(p):
    """(model or None, unreadable): a missing model is no model; a bad one is unreadable and read as none."""
    path = model_path(p)
    if _path_problem(p):
        return None, True
    try:
        try:
            model = _read_model(path)
        except FileNotFoundError:
            # T-5125. A private snapshot publishes both intake heads together. An explicit checkout
            # model, when present, remains authoritative.
            from sampo import steward_head
            with steward_head._folder(p) as fd:
                model = _read_model("intake.json", dirfd=fd)
    except FileNotFoundError:
        return None, False
    except (OSError, ValueError, RecursionError):  # ValueError covers bad JSON and bad UTF-8
        return None, True
    if not _valid(model):
        return None, True
    return model, False


def classify(p, title, raw=""):
    """The type and tier of a task from its title (and raw ask), the priors blended with the learned model when there
    is one. Returns the label, its probability, the finished tasks learned, the source and the milliseconds it took."""
    t0 = time.perf_counter()
    model, unreadable = _load(p)
    heads = (model or {}).get("heads", {}) if model else {}
    trained = (model or {}).get("trained_on", {}) if model else {}
    from sampo import steward_base  # T-5124: the machine's shared model, when train --shared has made one
    shared = steward_base.load()
    sh_heads, sh_trained = (shared["heads"], shared["trained_on"]) if shared else ({}, {})
    feats = _features(title, raw)
    out = {"title": _clip(title)[:200]}
    learned = shared_on = 0
    blended = False  # a learned head of either kind (its own or the machine's) was blended in
    unsure = []
    for name, labels, table, base, eps in (("type", TYPE_LABELS, TYPE_WORDS, {}, None),
                                           ("tier", TIER_LABELS, TIER_WORDS, TIER_BASE, TIER_EPS)):
        kw = _kw_probs(table, base, labels, title, eps)
        n = int(trained.get(name, 0)) if isinstance(trained, dict) and not unreadable else 0
        own = bool(n and name in heads)
        sn = int(sh_trained.get(name, 0)) if shared else 0
        sh = bool(sn and name in sh_heads)
        if own or sh:
            blended = True
            if own:
                learned = max(learned, n)
                nb = _nb_probs(heads[name], labels, feats)
            if sh:
                shared_on = max(shared_on, sn)
                nb_sh = _nb_probs(sh_heads[name], labels, feats)
                s = steward_base.share(n) if own else 0.0  # T-5124: its own rows by n / (n + K), the machine's for the rest
                nb = {lab: s * nb[lab] + (1 - s) * nb_sh[lab] for lab in labels} if own else nb_sh
            w = prior_weight(max(n, sn))
            probs = {lab: w * kw[lab] + (1 - w) * nb[lab] for lab in labels}
        else:
            probs = kw
        best = max(labels, key=lambda lab: probs[lab])  # a tie keeps the first label listed ...
        if sum(1 for lab in labels if probs[lab] >= probs[best] - 1e-9) > 1:
            unsure.append(name)  # ... and says so: no word of the title decided it, so the label is a guess
        out[name] = best
        out[name + "_p"] = round(probs[best], 3)
    out["unsure"] = unsure
    out["source"] = "priors" if not blended else ("trained" if learned else "shared")  # T-5124: shared = no history of its own
    out["trained_on"] = learned
    out["shared_on"] = shared_on
    out["model_unreadable"] = bool(unreadable)
    out["ms"] = round((time.perf_counter() - t0) * 1000, 2)
    return out


def _raw(b):
    return " ".join(x[1:].strip() for x in b.section("Raw request").splitlines() if x.startswith(">")).strip()


def tally(p, briefs=None):
    """(heads, n): the type and tier heads learned from the project's finished tasks, and the count each learned."""
    heads = {"type": _empty_head(), "tier": _empty_head()}
    n = {"type": 0, "tier": 0}
    for b in c.load_briefs(p, include_archive=True) if briefs is None else briefs:
        if b.status != "done":
            continue
        feats = _features(b.title, _raw(b))
        labels = {"type": b.type if b.type in TYPE_LABELS else "", "tier": _tier_label(b.tier)}
        for name, lab in labels.items():
            if not lab:
                continue
            h = heads[name]
            n[name] += 1
            h["docs"][lab] = h["docs"].get(lab, 0) + 1
            wl = h["words"].setdefault(lab, {})
            for bk, k in feats.items():
                wl[str(bk)] = wl.get(str(bk), 0) + k
                h["total"][lab] = h["total"].get(lab, 0) + k
    return heads, n


def train(p, *, briefs=None):
    """Learn from the project's finished tasks and write the model whole. Returns the count learned and the path."""
    heads, n = tally(p, briefs)
    model = {"v": 1, "trained_on": n, "heads": heads}
    path = os.path.join(p.root, MODEL)  # T-12025: spelt from p.root (model_path's join), where the privacy walk reads the repo
    problem = _path_problem(p)
    if problem:
        raise ModelPathError(f"steward train: {problem}; it writes only inside the project's own research/models folder")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if _path_problem(p):  # a link made between the first look and the folder's creation
        raise ModelPathError(f"steward train: {_path_problem(p)}; it writes only inside the project's own research/models folder")
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".steward-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(model, f, sort_keys=True, separators=(",", ":"))
        os.chmod(tmp, 0o644)  # mkstemp makes it 0600; a model is a repo file like any other
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return {"trained_on": n["type"], "tier_trained_on": n["tier"], "path": path}


def cmd_steward(args):
    """`sampo steward ACTION`: classify and train here; any other action runs the sampo.steward_ACTION module."""
    action = getattr(args, "action", "")
    if getattr(args, "raw", None) is not None and action != "classify":
        from sampo.cli import UsageError
        raise UsageError("--raw applies only to sampo steward classify")
    if action == "status":
        from sampo import steward_exam
        return steward_exam.cmd_status(args)
    if action == "labels":
        from sampo import steward_labels
        return steward_labels.cmd_labels(args)
    if action == "classify":
        return cmd_classify(args)
    if action == "train":
        return cmd_train(args)
    return importlib.import_module(f"sampo.steward_{action}").cmd_steward(args)


def cmd_classify(args):
    """`sampo steward classify TITLE...`: the type and tier of one title, with where the answer came from."""
    from sampo import cli
    from sampo.cli import UsageError
    title = " ".join(getattr(args, "title", None) or []).strip()
    if not title:
        raise UsageError("sampo steward classify TITLE: give the task's title")
    p = cli.resolve(args)
    res = classify(p, title, getattr(args, "raw", None) or "")
    src = (f"learned from {res['trained_on']} finished task(s)" if res["source"] == "trained"
           else f"the machine's shared model ({res['shared_on']} finished tasks across projects; none here yet)"
           if res["source"] == "shared" else "built-in keyword priors (no history yet)")
    if res["model_unreadable"]:
        src += "; the model file is unreadable, so the priors answer"
    guess = "".join(f" [{n} is a guess: no word of the title decided it]" for n in res["unsure"])
    text = (f"steward classify: {res['type']} ({res['type_p']:.0%}), tier {res['tier']} ({res['tier_p']:.0%}); "
            f"{src}{guess}; {res['ms']} ms")
    cli.out(args, res, text)


def cmd_train(args):
    """`sampo steward train`: learn the model from the project's finished tasks and write it."""
    from sampo import cli
    if getattr(args, "shared", False):  # T-5124: the machine's model over every kept project, written to the state folder
        from sampo import steward_base
        return steward_base.cmd_train(args)
    p = cli.resolve(args)
    try:
        from sampo import steward_retrain
        res = steward_retrain.train_all(p)
    except BlockingIOError:
        raise cli.UsageError("Another steward train is already running.")
    except (ModelPathError, OSError) as e:
        raise cli.UsageError(str(e))
    text = f"steward train: learned {res['trained_on']} finished task(s) into {res['path']} and updated {len(res['heads'])} heads"
    cli.out(args, res, text)
