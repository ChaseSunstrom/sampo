"""T-9047. Time real brief, land and close commands against disposable LandCase fixtures.
No models, project checkouts or real worker sessions are involved. These timings exclude builder work.
"""
import argparse
import json
import os
import statistics
import subprocess
import sys
import time


def cpu_s():
    """CPU seconds of this process and every child it waited for: what the self-change gate compares (T-9047)."""
    return sum(os.times()[:4])


def run_once(clock=time.perf_counter):
    from test_lane_land import LandCase, OLD
    case = LandCase()
    times = {}
    try:
        case.setUp()
        start = clock()
        task = case.fm("task", "new", "Check the queue", "--type", "FIX", "--tier", "S", "--scope", "a.txt",
                       "--ac", "queue is ready :: true", "--step", "check it", "--json")
        tid = json.loads(task.stdout)["id"]
        output = case.fm("lane", "brief", tid, "--json")
        if tid not in output.stdout or not json.loads(output.stdout):
            raise RuntimeError("brief missing")
        times["brief"] = clock() - start
        for offset in (0, 3):
            group = range(offset + 1, offset + 4)
            ids = [case.lane(i, f"f{i}.txt", when=OLD) for i in group]
            case.audited(*ids)
            for i, task_id in zip(group, ids):
                case.returned(task_id, f"Lane {i}")
            if offset:
                for i in group:
                    subprocess.run(["git", "-C", case.repo, "merge", "--no-ff", "-q", "-m", f"merge lane {i}",
                                    f"foreman/lane{i}"], check=True, capture_output=True)
            start = clock()
            if offset:
                case.land("--merged")
            else:
                case.land()
            times["merged" if offset else "land"] = clock() - start
            if any(case.brief(t).status != "done" for t in ids):
                raise RuntimeError("incomplete lane closure")
            if any(case.git("show", f"HEAD:f{i}.txt") != str(i) for i in group):
                raise RuntimeError("missing landed changes")
        return times
    finally:
        case.doCleanups()


STAGES = ("brief", "land", "merged")


def _validate(report, runs):
    def valid(row):
        return (isinstance(row, dict) and set(row) == set(STAGES)
                and all(type(v) in (int, float) and 0 < v < 86400 for v in row.values()))

    if (not isinstance(report, dict) or report.get("regressions", []) != []
            or type(report.get("runs")) is not int or report["runs"] not in (3, 5, 7, 9)
            or not valid(report.get("bench")) or not valid(report.get("record", report["bench"]))):
        raise ValueError("expected a complete passing pipeline report with 3, 5, 7 or 9 samples")
    if report["runs"] != runs:
        raise ValueError("different sample counts")


def judge(sample, baseline):
    """A failing comparison never advances any stage. Keep passing medians from creeping upwards."""
    _validate(sample, sample.get("runs"))
    _validate(baseline, sample["runs"])
    earlier = baseline.get("record", baseline["bench"])
    now = sample["bench"]
    slower = [s for s in STAGES if now[s] * 100 > earlier[s] * 115]
    record = earlier if slower else {s: min(earlier[s], now[s]) for s in STAGES}
    return {**sample, "record": record, "regressions": slower}


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    recovery = ("To remeasure a suspect record, run the same sample count without --against on the trusted "
                "reference checkout on this host. Save stdout to a new file and compare the candidate against it.")
    parser = argparse.ArgumentParser(description=__doc__, epilog=recovery)
    parser.add_argument("--runs", type=int, choices=range(1, 10), default=3)
    parser.add_argument("--against", help="prior successful JSON report from this host")
    parser.add_argument("--cpu", action="store_true", help="count CPU seconds of the run and its children, not the clock")
    args = parser.parse_args()
    if args.against:
        try:
            with open(args.against, encoding="utf-8") as src:
                baseline = json.loads(src.read(4096))
                if src.read(1):
                    raise ValueError("oversized benchmark report")
            _validate(baseline, args.runs)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
    if args.cpu:  # the tests' fork server is a process of its own: its workers' CPU never reaches cpu_s (every stage read 0)
        os.environ["FOREMAN_FORK_CLI"] = "0"
    rows = [run_once(cpu_s) if args.cpu else run_once() for _ in range(args.runs)]
    medians = {key: round(statistics.median(row[key] for row in rows), 4) for key in rows[0]}
    result = {"runs": len(rows), "bench": medians}
    if args.against:
        result = judge(result, baseline)
        if result["regressions"]:
            stages = ", ".join(result["regressions"])
            print(f"{stages} exceeded the fastest passing median by over 15%. {recovery}", file=sys.stderr)
    print(json.dumps(result))
    return int(bool(result.get("regressions")))


if __name__ == "__main__":
    sys.exit(main())
