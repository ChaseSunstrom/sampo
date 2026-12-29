"""Offline paired-module read proposals and a separate coverage diagnostic for the six development tasks.

The selector accepts a public case only. It uses paths, definition names and boundaries, and line sizes.
The grader is only imported when scoring previously saved proposals. No prompts or model calls.
"""
import argparse
from collections import Counter
from difflib import SequenceMatcher, unified_diff
import hashlib
import json
from pathlib import Path
import re

import smith_workspace as worker
from smith_workspace_run import GRADER, PUBLIC, read, require


def ranked_files(case, symbols):
    """Prefer named paths and module.member references, then shared filenames and matching definitions."""
    message = case["message"]
    words = set(re.findall(r"[\w$]+", message))
    lower = {s.casefold() for s in words}
    qualified = set(re.findall(r"\b(\w+)\.\w+", message))
    filenames = set(re.findall(r"[\w./-]+", message))
    stems = Counter(Path(p).stem for p in symbols)

    def priority(p):
        path = Path(p)
        stem = path.stem
        named = stem.casefold() in lower or (stem.endswith("s") and stem[:-1].casefold() in lower)
        matched = {name for name, _, _ in symbols[p] if len(name) > 2 and name in words}
        return (p in filenames, path.name in filenames, stem in qualified, named and stems[stem] > 1,
                named, stem in case["regression"], len(matched), -worker.size(case["base"][p]))

    return sorted(sorted(symbols), key=priority, reverse=True)


def ranges(path, text, symbols, message, budget):
    """Take whole files when possible. Otherwise favor requested definitions, keeping complete lines."""
    costs = [worker.size(s) for s in text.splitlines(keepends=True)]
    if sum(costs) <= budget:
        return [[path, 1, len(costs)]]
    words = {s.casefold() for s in re.findall(r"[\w$]+", message)}
    # One contiguous block per top-level definition, including gaps up to the next definition.
    starts = {first - 1: name for name, first, _ in symbols}
    starts.setdefault(0, "")
    offsets = sorted(starts)
    blocks = list(zip(offsets, offsets[1:] + [len(costs)]))

    def priority(block):
        start, stop = block
        name = starts[start].casefold()
        parts = set(re.findall(r"[a-z0-9]+", name))
        return (name in words, len(words & parts), start == 0, stop == len(costs))

    spans = []
    for start, stop in sorted(blocks, key=priority, reverse=True):
        # A single definition may exceed the budget. Only include lines that actually fit.
        end = start
        while end < stop and costs[end] <= budget:
            budget -= costs[end]
            end += 1
        if end > start:
            spans = worker.coalesce(spans + [(start, end)])
        if len(spans) == 16 or not budget:
            break
    return [[path, a + 1, b] for a, b in spans]


def propose(case):
    base = case["base"]
    symbols = {p: list(worker.symbols(p, text)) for p, text in base.items() if text}
    pair = ranked_files(case, symbols)[:2]
    available = worker.READ_BYTES
    reads = []
    # Reserve half for each module. Spend any unused share on the larger one.
    for i, p in enumerate(sorted(pair, key=lambda p: worker.size(base[p]))):
        chosen = ranges(p, base[p], symbols[p], case["message"], available // (len(pair) - i))
        windows, errors = worker.selections(base, chosen)
        require(not errors, "invalid read proposal")
        available -= worker.read_size(base, windows)
        reads.extend(chosen)
    return reads


def select(cases):
    require(worker.fingerprint(cases) == PUBLIC, "wrong public export")
    return {case["name"]: propose(case) for case in cases}


def needed(before, after):
    """Original line numbers for replacements and deletions. Count one adjacent anchor for a pure insertion."""
    lines = before.splitlines(keepends=True)
    result = set()
    for tag, start, stop, _, _ in SequenceMatcher(None, lines, after.splitlines(keepends=True), autojunk=False).get_opcodes():
        if tag == "insert" and lines:
            result.add(min(start, len(lines) - 1))
        elif tag != "equal":
            result.update(range(start, stop))
    return result


def applicable(case, edits, windows):
    """Can the original patcher reproduce every reference byte with normal three-line diff context?"""
    base = case["base"]
    lines = ["*** Begin Patch"]
    for path, after in edits.items():
        lines.append("*** Update File: " + path)
        lines.extend(list(unified_diff(base[path].splitlines(), after.splitlines(), lineterm=""))[2:])
    lines.append("*** End Patch")
    try:
        _, _, actual = worker.apply(case, base, windows, "\n".join(lines))
    except ValueError:
        return False
    return edits == actual


def coverage(case, edits, reads):
    base = case["base"]
    windows, errors = worker.selections(base, reads)
    require(not errors and len(reads) <= 32, "invalid proposal")
    missing = total = 0
    for path, text in edits.items():
        targets = needed(base[path], text)
        total += len(targets)
        missing += sum(not any(a <= n < b for a, b in windows.get(path, [])) for n in targets)
    return dict(language=case["language"], read_bytes=worker.read_size(base, windows), files_read=len(windows),
                both=set(edits) <= windows.keys(), lines=total, covered=total - missing,
                applicable=applicable(case, edits, windows))


def report(proposals, grader):
    batch = list(grader.cases())
    require(grader.digest(grader.manifest(batch)) == GRADER, "wrong private evaluation")
    require(proposals == select([row[0] for row in batch]), "saved proposals differ from public selection")
    rows = []
    for case, _, reference, _ in batch:
        edits = grader.changes(case["base"], reference)
        require(len(edits) == 2, "expected paired modules")
        rows.append(coverage(case, edits, proposals[case["name"]]))
    return dict(public=PUBLIC, grader=GRADER, script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                selection=worker.fingerprint(proposals), limit=worker.READ_BYTES, tasks=len(rows),
                both=sum(r["both"] for r in rows), complete=sum(r["both"] and r["lines"] == r["covered"] for r in rows),
                applicable=sum(r["applicable"] for r in rows), rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--public", type=Path, help="pinned public cases, outputs private read proposals")
    group.add_argument("--score", type=Path, help="saved proposals, requires the trusted challenge package on PYTHONPATH")
    args = parser.parse_args()
    if args.public:
        result = select(read(args.public))
    else:
        import challenge
        result = report(read(args.score), challenge)
    print(json.dumps(result, indent=2))
