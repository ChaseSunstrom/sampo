"""T-5120. Steward classifiers reuse the intake features and smoothed counts. They abstain without evidence."""
import contextlib
import json
import math
import os
import stat
import time

from sampo import core as c, steward, steward_labels as labels

HEADS = {"intake-type": steward.TYPE_LABELS, "intake-tier": steward.TIER_LABELS,
         "lead-triage": ("real", "noise"), "dedupe": ("same", "different"),
         **{"audit-" + lens: ("hit", "miss") for lens in c.AUDIT_LENSES if lens != "self"}}
FOLDERS = ("research", "models", "steward")


def rows(p, use):
    if use not in HEADS:
        raise ValueError("Unknown steward head")
    if use.startswith("audit-"):
        return labels.rows(p, "audit-LENS", lens=use[6:])
    return labels.rows(p, use)


def train(rows, classes):
    """Train one compact classifier on (text, label, ...) rows, retaining no raw text."""
    model = dict(steward._empty_head(), classes=list(dict.fromkeys(classes)))
    for text, label, *_ in rows:
        if label not in model["classes"] or not isinstance(text, str):
            continue
        features = steward._features(text)
        if not features:
            continue
        model["docs"][label] = model["docs"].get(label, 0) + 1
        words = model["words"].setdefault(label, {})
        for bucket, count in features.items():
            key = str(bucket)
            words[key] = words.get(key, 0) + count
        model["total"][label] = model["total"].get(label, 0) + sum(features.values())
    return model


def predict(model, text, bar=.8):
    """A held-out caller may request the raw choice with bar=0. A cold or unrelated input gets no guess."""
    start = time.perf_counter()
    if not model or not model.get("docs") or not isinstance(text, str) or not 0 <= bar <= 1:
        return None
    features = steward._features(text)
    if not any(str(k) in counts for k in features for counts in model["words"].values()):
        return None
    probs = steward._nb_probs(model, model["classes"], features)
    choice = max(probs, key=probs.get)
    p = probs[choice]
    if not math.isfinite(p) or p < bar:
        return None
    return dict(choice=choice, p=p, probs=probs, ms=(time.perf_counter() - start) * 1000)


def guess(model, text):
    """Small prediction for a shadow row. No label on an empty or unrelated history."""
    result = predict(model, text, bar=0)
    return {k: result[k] for k in ("choice", "p", "ms")} if result else None


def evaluate(rows, classes=None, *, rule=None, bar=0):
    """Score the most recent fifth against the supplied fallback (defaulting to the training majority)."""
    ordered = sorted(rows, key=lambda row: str(row[2]) if len(row) > 2 else "")
    split = len(ordered) * 4 // 5
    if not split:
        return dict(model=None, rule=None, train=0, test=0)
    train_rows, test = ordered[:split], ordered[split:]
    model = train(train_rows, classes or sorted({row[1] for row in train_rows}))
    counts = model["docs"]
    majority = max(counts, key=counts.get) if counts else None
    baseline = majority if rule is None else rule
    answers = [(predict(model, text, bar) or {}).get("choice", baseline) == label for text, label, *_ in test]
    return dict(model=sum(answers) / len(test), rule=sum(r[1] == baseline for r in test) / len(test),
                train=split, test=len(test))


@contextlib.contextmanager
def _folder(p, create=False):
    """Pin each state directory before descending. Never follow a project-provided link."""
    with contextlib.ExitStack() as stack:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        fd = os.open(p.dir, flags)
        stack.callback(os.close, fd)
        for part in FOLDERS:
            if create:
                with contextlib.suppress(FileExistsError):
                    os.mkdir(part, 0o700, dir_fd=fd)
            fd = os.open(part, flags, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def _valid(model, use):
    if use not in HEADS or not isinstance(model, dict) or model.get("classes") != list(HEADS[use]):
        return False
    if set(model) != {"classes", "docs", "total", "words"}:
        return False
    for key in ("docs", "total", "words"):
        if not isinstance(model[key], dict) or not model[key].keys() <= set(HEADS[use]):
            return False
    for label in HEADS[use]:
        words = model["words"].get(label, {})
        n, total = model["docs"].get(label, 0), model["total"].get(label, 0)
        if not steward._count(n) or n > 2**48 or not steward._count(total) or total > n * steward.MAX_TOKENS * 2:
            return False
        if not isinstance(words, dict) or any(not isinstance(k, str) or not k.isdecimal()
                                              or len(k) > 5 or int(k) >= steward.DIM
                                              or not steward._count(v) for k, v in words.items()):
            return False
        if sum(words.values()) != total or bool(n) != bool(total):
            return False
    return True


def save(p, use, model):
    if not _valid(model, use):
        raise ValueError("Invalid steward head or counts")
    name = use + ".json"
    with _folder(p, create=True) as fd:
        c.write_atomic(name, json.dumps(model), mode=0o600, dirfd=fd)
    return os.path.join(p.dir, *FOLDERS, name)


def load(p, use):
    if use not in HEADS:
        return None
    try:
        with _folder(p) as fd:
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(use + ".json", flags, dir_fd=fd), "rb") as f:
                info = os.fstat(f.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_size > steward.MAX_MODEL:
                    return None
                model = json.loads(f.read(steward.MAX_MODEL + 1))
            return model if _valid(model, use) else None
    except (OSError, ValueError, TypeError, RecursionError):
        return None


def run(p, args=None):
    return {"heads": HEADS}


def cmd_steward(args):
    from sampo import cli
    return cli.out(args, run(cli.resolve(args), args), "\n".join(
        f"{use} predicts {', '.join(labels)}" for use, labels in HEADS.items()))
