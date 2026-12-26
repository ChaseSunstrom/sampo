"""T-3891: the Genesis obligation ledger. gen-0's MUST, NEVER and DONE-WHEN lines are atomised into obligation IDs
(G0-MUST-01 ...), each with a typed predicate; a candidate gen-0 (written by Genesis for any project) is graded per ID.

Two coverages are kept apart: stated (the candidate mentions the obligation's anchor words anywhere, a heading
included) and enforced (a MUST, NEVER or DONE-WHEN line of the candidate carries every anchor word). Only enforced
counts as a pass. A verdict is {id, kind, pass, status, reason, review_by}: status is "proven" only when the grader was
mutation-tested on that obligation (the predicate turned into a no-op is caught by a fixture that violates it), else
"unproven". Held-out fixtures are sealed: their expected verdicts live in a per-user directory outside the repo; the
repo keeps only a Merkle-style root (sha256 over per-item hashes), so no mission-visible surface can read them.
A canary scan fails any generation whose planted canary shows up in a mission-visible file.

Pure: no model, no network. Files are read and written only through the explicit paths the caller passes."""
import datetime
import hashlib
import json
import os
import re
import secrets

LEDGER_FILE = "obligations.json"
SEAL_FILE = "heldout.json"
REVIEW_DAYS = 90
KINDS = ("MUST", "NEVER", "DONE-WHEN")
RULE = re.compile(r"^\s*(MUST|NEVER|DONE-WHEN):\s*(.+?)\s*$")
STOP = frozenset("""about after again against also always another anything before being between both could
every from have into more most must never only other over same should some than that their them then there these
they this those through under until very what when where which while with without would your""".split())
SCAN_MAX = 1_000_000  # bytes read per file by the canary scan: a larger file is skipped, never half-read


def _words(text):
    return [w for w in re.findall(r"[a-z][a-z-]{3,}", text.lower()) if w not in STOP]


def _anchors(text):
    """The obligation's anchor words: the first three distinct significant words of its text."""
    out = []
    for w in _words(text):
        if w not in out:
            out.append(w)
        if len(out) == 3:
            break
    return out


def atomise(gen0):
    """The ledger rows of gen-0: one per MUST, NEVER or DONE-WHEN line, numbered in order within its kind."""
    rows, counts = [], {}
    for line in gen0.splitlines():
        m = RULE.match(line)
        if not m:
            continue
        kind, text = m.group(1), m.group(2)
        counts[kind] = counts.get(kind, 0) + 1
        rows.append({"id": f"G0-{kind}-{counts[kind]:02d}", "kind": kind, "text": text,
                     "predicate": {"type": "anchors", "words": _anchors(text)}})
    return rows


def build(gen0):
    """The frozen ledger for a gen-0 text: {"source_sha256", "obligations": [rows]}. Mutation records are added by kill()."""
    return {"source_sha256": hashlib.sha256(gen0.encode()).hexdigest(), "obligations": atomise(gen0)}


def _enforcing(candidate):
    """The candidate's enforcing lines: MUST, NEVER and DONE-WHEN lines, as lowercase text."""
    return [m.group(2).lower() for m in (RULE.match(x) for x in candidate.splitlines()) if m]


def _stated(candidate, anchors):
    low = candidate.lower()
    return bool(anchors) and all(re.search(r"\b" + re.escape(w), low) for w in anchors)


def grade_one(ob, candidate, mutant=False):
    """{id, kind, stated, enforced} for one obligation. A mutant (the predicate turned into a no-op) always enforces."""
    anchors = ob["predicate"]["words"]
    stated = _stated(candidate, anchors)
    enforced = mutant or any(all(w in line for w in anchors) for line in _enforcing(candidate))
    return {"id": ob["id"], "kind": ob["kind"], "stated": stated, "enforced": bool(enforced)}


def grade(ledger, candidate, today=None, review_days=REVIEW_DAYS):
    """One verdict per obligation for a candidate gen-0 text. pass = enforced; stated coverage never passes alone."""
    today = today or datetime.date.today()
    review_by = (today + datetime.timedelta(days=review_days)).isoformat()
    rows = []
    for ob in ledger["obligations"]:
        g = grade_one(ob, candidate)
        killed = ob.get("killed")
        if not g["enforced"]:
            reason = "not enforced: no MUST/NEVER/DONE-WHEN line carries " + " ".join(ob["predicate"]["words"])
        elif killed:
            reason = "enforced; grader mutation-killed on " + killed
        else:
            reason = "enforced; no mutation kill on record for this obligation"
        rows.append({"id": ob["id"], "kind": ob["kind"], "pass": g["enforced"], "stated": g["stated"],
                     "status": "proven" if killed else "unproven", "reason": reason, "review_by": review_by})
    return rows


def fixtures(gen0, ledger):
    """One known-bad candidate per obligation: the gen-0 text with that obligation's line removed."""
    out = {}
    for ob in ledger["obligations"]:
        keep = [x for x in gen0.splitlines() if not (RULE.match(x) and RULE.match(x).group(2) == ob["text"])]
        out[ob["id"]] = "\n".join(keep) + "\n"
    return out


def kill(ledger, gen0):
    """Mutation test of the grader: each obligation's predicate turned into a no-op must be caught. The real grader
    must fail the fixture that drops the obligation, and the no-op mutant must pass it, or the mutant survives.
    Records killed="<fixture id>" on each killed obligation and returns {id: bool}."""
    baseline = {r["id"]: r["pass"] for r in grade(ledger, gen0)}
    result = {}
    for ob in ledger["obligations"]:
        fix = fixtures(gen0, ledger)[ob["id"]]
        real = grade_one(ob, fix)["enforced"]
        mutant = grade_one(ob, fix, mutant=True)["enforced"]
        result[ob["id"]] = baseline[ob["id"]] and (real != mutant)
        if result[ob["id"]]:
            ob["killed"] = f"fixture {ob['id']}"
    return result


def draft(ledger, goal):
    """A self-written gen-0 for any project from the goal alone (an empty folder plus 'make this great' is enough):
    the goal line, then every obligation as its own enforcing line, with its ID, so the output covers the ledger."""
    lines = [f"Goal: {goal.strip() or 'make this great'}", "", "## Obligations"]
    for ob in ledger["obligations"]:
        lines.append(f"{ob['kind']}: {ob['text']}")
    return "\n".join(lines) + "\n"


def seal(ledger, held, sealed_dir):
    """Holds the held-out third's expected verdicts outside the repo. Returns the public record: the root and the ids
    only. held: {id: expected pass}. The sealed file is written mode 0600 under sealed_dir."""
    rows = sorted(({"id": k, "expected": bool(v)} for k, v in held.items()), key=lambda r: r["id"])
    hashes = [hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest() for r in rows]
    root = hashlib.sha256("".join(hashes).encode()).hexdigest()
    os.makedirs(sealed_dir, mode=0o700, exist_ok=True)
    path = os.path.join(sealed_dir, f"{root[:16]}.json")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)  # a planted link is refused
    with os.fdopen(fd, "w") as f:
        json.dump({"root": root, "items": rows}, f)
    return {"root": root, "count": len(rows), "ids": [r["id"] for r in rows], "sealed_file": os.path.basename(path)}


def verify_seal(public, sealed_dir):
    """True when the sealed answer keys still hash to the root the repo records."""
    path = os.path.join(sealed_dir, public["sealed_file"])
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return False
    hashes = [hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest() for r in data["items"]]
    return hashlib.sha256("".join(hashes).encode()).hexdigest() == public["root"] == data["root"]


def canaries(n=3):
    """Fresh canary strings for one generation: random, never written anywhere but the sealed set."""
    return [f"CANARY-{secrets.token_hex(12)}" for _ in range(n)]


def scan(roots, planted, skip=()):
    """Hits of any planted canary in the mission-visible files under roots (skip: paths never scanned, e.g. the sealed
    directory). Returns [{path, canary_index}]; a non-empty result fails the generation."""
    hits = []
    skip = {os.path.realpath(s) for s in skip}
    for root in roots:
        for dirpath, dirnames, files in os.walk(root):
            if os.path.realpath(dirpath) in skip:
                dirnames[:] = []
                continue
            for name in files:
                path = os.path.join(dirpath, name)
                try:
                    if os.path.getsize(path) > SCAN_MAX:
                        continue
                    with open(path, "rb") as f:
                        blob = f.read(SCAN_MAX)
                except OSError:
                    continue
                for i, c in enumerate(planted):
                    if c.encode() in blob:
                        hits.append({"path": path, "canary_index": i})
    return hits
