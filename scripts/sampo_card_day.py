"""Read-only UTC slice of the Sampo project ledger. No transcript, global state or call text.

Count whole builder windows only. Report py-outline observations separately from
library notes and command routes. Absence of telemetry never establishes zero use.
Builder card counts describe observed touch events and pre-output offers only.
The ledger lacks touch-time library matches and receipts for delivered sections.
Those omissions leave the once-per-task coverage and its 70% target unknown.
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import re
import stat

PROJECT = "foreman-4a056f"
MAX_BYTES = 32 << 20
MAX_ROW = 256 << 10


def _file(state):
    # Resolve the fixed project and file below one explicit state directory. Never follow a link into another project.
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | getattr(os, "O_NOATIME", 0)
    fd = os.open(state, flags | os.O_DIRECTORY)
    try:
        for name in ("projects", PROJECT):
            child = os.open(name, flags | os.O_DIRECTORY, dir_fd=fd)
            os.close(fd)
            fd = child
        source = os.open("ledger.jsonl", flags, dir_fd=fd)
    finally:
        os.close(fd)
    if not stat.S_ISREG(os.fstat(source).st_mode):
        os.close(source)
        raise ValueError("regular ledger required")
    return os.fdopen(source, "rb")


def _rows(f, limit, report, end_byte):
    available = os.fstat(f.fileno()).st_size
    size = available if end_byte is None else end_byte
    if not 0 <= size <= available:
        raise ValueError("ledger cut outside available bytes")
    report["end_byte"] = size
    digest = hashlib.sha256()
    pos = max(size - limit, 0)
    report["prefix_omitted"] = pos > 0
    skip = False
    if pos:
        f.seek(pos - 1)
        prefix = f.read(1)
        digest.update(prefix)
        skip = prefix != b"\n"
    while f.tell() < size:
        raw = f.readline(min(MAX_ROW, size - f.tell()))
        if not raw:
            raise ValueError("ledger changed")
        digest.update(raw)
        if skip or not raw.endswith(b"\n"):
            if not skip:
                report["skipped_rows"] += 1
            skip = not raw.endswith(b"\n")
            continue
        try:
            row = json.loads(raw)
            if not isinstance(row, dict) or not isinstance(row.get("data"), dict) or not row.get("project"):
                raise ValueError
            if row["project"] != PROJECT:
                continue
            ts = datetime.datetime.fromisoformat(row["ts"])
            if not ts.tzinfo or not isinstance(row["event"], str):
                raise ValueError
            yield ts.astimezone(datetime.timezone.utc), row
        except (KeyError, ValueError, TypeError, OverflowError, RecursionError):
            report["skipped_rows"] += 1
    report["tail_sha256"] = digest.hexdigest()


def _identity(task, key):
    return (isinstance(task, str) and re.fullmatch(r"T-[0-9]+(?:\.[0-9]+)*", task)
            and isinstance(key, str) and re.fullmatch("[a-f0-9]{24}", key))


def measure(state, day, limit=MAX_BYTES, *, end_byte=None):
    r = dict(day=day.isoformat(), replay=False, skipped_rows=0, has_earlier_rows=False, has_later_rows=False,
             rows=0, started=0, returned=0, read_routes=0, library_notes=0, invalid_outlines=0, unmatched_outlines=0)
    launches = collections.defaultdict(list)
    ends = collections.defaultdict(list)
    calls, context = [], []
    with _file(state) as f:
        for ts, row in _rows(f, min(limit, MAX_BYTES), r, end_byte):
            if ts.date() != day:
                r["has_earlier_rows" if ts.date() < day else "has_later_rows"] = True
                continue
            r["rows"] += 1
            point = (ts, r["rows"])  # Same-second events must still be inside the recorded start and return.
            event, d, task = row["event"], row["data"], row.get("task")
            if event in ("run_lane", "run_serial", "run_session"):
                end = event == "run_session"
                r["returned" if end else "started"] += 1
                key = d.get("session_hash")
                if _identity(task, key):
                    (ends if end else launches)[key].append((task, point))
            elif event in ("read_route", "touched") or (event == "enforce" and d.get("kind") == "card_injected"):
                card = None
                if event == "touched":
                    path = d.get("file")
                    if (d.get("tool") not in ("Edit", "Write", "MultiEdit", "NotebookEdit", "Bash")
                            or not isinstance(path, str) or not os.path.isabs(path)):
                        continue
                    kind = "touched"
                else:
                    kind = "read_routes" if event == "read_route" else "library_notes"
                    r[kind] += 1
                    name = d.get("card")
                    if kind == "library_notes" and isinstance(name, str) and re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", name):
                        card = name
                # Mirror budget.session_hash in memory only. read_route usually has no task.
                sid = row.get("session_id")
                if isinstance(sid, str) and re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", sid):
                    context.append((kind, task, hashlib.sha256(sid.lower().encode()).hexdigest()[:24], point, card))
            elif event == "outline_call":
                key = row.get("session_id")
                if (not _identity(task, key) or set(d) != {"passed", "machine", "usable"}
                        or any(type(x) is not int or x not in (0, 1) for x in d.values())
                        or d["usable"] > d["passed"] or d["passed"] + d["machine"] > 1):
                    r["invalid_outlines"] += 1
                else:
                    calls.append((task, key, point, d))
    pairs = {}
    for key, starts in launches.items():
        if len(starts) == len(ends.get(key, ())) == 1:
            task, start = starts[0]
            other, stop = ends[key][0]
            if task == other and start < stop:
                pairs[key] = task, start, stop
    r["paired_builders"] = len(pairs)
    related = r["builder_context"] = dict(read_routes=0, read_sessions=0, library_notes=0, note_sessions=0)
    touched, offers = set(), collections.Counter()
    reads, notes = set(), set()
    for kind, task, key, point, card in context:
        pair = pairs.get(key)
        if not pair or not pair[1] < point < pair[2] or (task != pair[0] and not (kind == "read_routes" and task is None)):
            continue
        if kind == "touched":
            touched.add(task)
        elif kind == "library_notes":
            related[kind] += 1
            notes.add(key)
            if card:
                offers[task, card] += 1
        else:
            related[kind] += 1
            reads.add(key)
    related.update(read_sessions=len(reads), note_sessions=len(notes))
    # Claim markers are per task across sessions. A test can offer without a write,
    # a shell write need not trigger a note, and a recorded note can miss the hook output.
    r["builder_cards"] = dict(touched_tasks=len(touched), offered_tasks=len({t for t, _ in offers}),
                              task_card_pairs=len(offers), repeat_offers=sum(n - 1 for n in offers.values()),
                              unidentified_offers=related["library_notes"] - sum(offers.values()),
                              eligible_tasks=None, received_once=None, coverage=None, at_least_70_percent=None)
    r["builder_outline"] = dict(observed_sessions=0, calls=None, passes=None, machine=None,
                                usable=None, pass_rate=None, saved_tokens=None)
    seen = set()
    counts = collections.Counter()
    for task, key, point, data in calls:
        pair = pairs.get(key)
        if not pair or task != pair[0] or not pair[1] < point < pair[2]:
            r["unmatched_outlines"] += 1
            continue
        seen.add(key)
        counts["calls"] += 1
        counts.update(data)
    if n := counts["calls"]:
        # Observed raw share, including machine failures. No smoothing, token proxy or success threshold.
        r["builder_outline"].update(observed_sessions=len(seen), calls=n, passes=counts["passed"],
                                    machine=counts["machine"], usable=counts["usable"],
                                    pass_rate=counts["passed"] / n)
    return r


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", required=True, help="Sampo state directory")
    parser.add_argument("--day", required=True, type=datetime.date.fromisoformat, help="UTC date")
    parser.add_argument("--end-byte", type=int, help="repeat an earlier cut, compare tail_sha256 before reuse")
    args = parser.parse_args()
    try:
        print(json.dumps(measure(args.state, args.day, end_byte=args.end_byte), sort_keys=True))
    except (OSError, ValueError):
        parser.error("unable to read a stable local Sampo project ledger")
