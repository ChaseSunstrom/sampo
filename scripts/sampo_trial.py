"""Exercise the Sampo CLI at a selected worker width on disposable fixtures. No model or live queue."""
import argparse
import collections
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

from sampo_flow import counts

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "plugin" / part) for part in ("lib", "tests")]
from test_serve import RunCase, c, FM  # noqa: E402

LAUNCH, SESSION = ("run_lane", "run_serial"), "run_session"
BLOCKS = ("run_escalated", "run_contract_hold", "run_stalled", "task_block", "close_audit_held", "close_fields_held",
          "retry_close_stalled")


def _clip(value, max_text):
    if isinstance(value, str):
        return value if len(value) <= max_text else value[:max_text] + "…"
    if isinstance(value, dict):
        return {k: _clip(v, max_text) for k, v in value.items()}
    if isinstance(value, list):
        return [_clip(v, max_text) for v in value[:20]]
    return value


def mismatch_report(events, ids, max_text=200, max_events=80):
    """T-14556: compact evidence for a short batch, kept before the fixture is cleaned up. Fixture ledgers only."""
    wanted = set(ids)
    launched, sessions, pending, blocks = [], set(), collections.Counter(), {}
    exits, kinds = collections.Counter(), collections.Counter()
    per_task, run_level = collections.defaultdict(list), []
    for event in events:
        key, tid, data = event.get("event"), event.get("task"), event.get("data") or {}
        kinds[key] += 1
        kept = {k: _clip(event[k], max_text) for k in ("event", "ts", "data") if k in event}
        if not tid:
            run_level.append(kept)
            continue
        per_task[tid].append(kept)
        if key in LAUNCH:
            launched.append(tid)
            pending[tid] += 1
            blocks.pop(tid, None)
        elif key == SESSION:
            sessions.add(tid)
            if pending[tid]:
                pending[tid] -= 1
            stop = data.get("stop")
            exits[f"stop {stop}" if stop else f"exit {data.get('exit')}"] += 1
        if key in BLOCKS:
            blocks[tid] = key
        elif key == "task_done":
            blocks.pop(tid, None)
    missing = [t for t in ids if t not in sessions or pending[t]]
    return dict(requested=len(ids), launches=len(launched), sessions=kinds[SESSION], missing_session=missing,
                never_launched=[t for t in ids if t not in launched],
                unmatched_launches=sorted(t for t, n in pending.items() if n),
                unrequested=sorted({t for t in per_task if t not in wanted}), session_exits=dict(exits),
                last_blocks=blocks, event_kinds=dict(kinds),
                missing_events={t: per_task[t][-max_events:] for t in missing[:25]}, run_events=run_level[-max_events:])


class Trial(RunCase):
    evidence = None  # a folder outside the fixture; a short or failing batch leaves its ledger and report there
    batch = 1

    def keep_evidence(self, project, ids, run):
        """Never raises: the trial's own failure is what the caller reports."""
        try:
            ledger = Path(project.dir, "ledger.jsonl")
            Path(self.evidence).mkdir(mode=0o700, parents=True, exist_ok=True)
            prefix = f"batch-{self.batch:03}-{time.strftime('%Y%m%dT%H%M%S')}-"
            out = Path(tempfile.mkdtemp(prefix=prefix, dir=self.evidence))
            # Preserve the bytes before decoding. A stopped writer can leave a partial final line.
            for src in [ledger, *Path(project.dir).glob("*.log")]:
                if not src.is_symlink() and src.is_file() and src.stat().st_size <= 20 * 2**20:
                    shutil.copyfile(src, out / src.name)
            saved = out / ledger.name
            events, malformed = [], 0
            if saved.is_file():
                with saved.open("rb") as stream:
                    for line in stream:
                        if not line.strip():
                            continue
                        try:
                            row = json.loads(line)
                        except (ValueError, RecursionError):
                            malformed += 1
                            continue
                        if (not isinstance(row, dict) or not isinstance(row.get("event"), str)
                                or not isinstance(row.get("task"), (str, type(None)))
                                or not isinstance(row.get("data"), (dict, type(None)))):
                            malformed += 1
                            continue
                        events.append(row)
            report = mismatch_report(events, ids)
            report.update(ledger_saved=saved.is_file(), malformed_lines=malformed)
            if run is not None:
                report.update(run_exit=getattr(run, "returncode", None), run_stdout_tail=(getattr(run, "stdout", "") or "")[-4000:],
                              run_stderr_tail=(getattr(run, "stderr", "") or "")[-4000:])
            (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
            print(f"trial evidence kept: {out}", file=sys.stderr, flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"trial evidence not kept: {type(e).__name__}: {e}", file=sys.stderr, flush=True)

    def exercise(self, n, width=1):
        project = c.find_project(self.repo)
        Path(project.dir, "run.require-proof").touch()
        fm = shlex.join([sys.executable, FM])
        self.stub("claude", f"""set -eu
t=$FOREMAN_DRIVE_TASK
{fm} focus "$t" >/dev/null
echo broken > "sample-$t"
cmd="grep -qx green sample-$t"
if {fm} task evidence "$t" --run "$cmd" >/dev/null; then exit 3; fi
echo green > "sample-$t"
git add -- "sample-$t"
git commit -qm "Fixture repair $t" -- "sample-$t"
{fm} task finish "$t" --run "$cmd" --audit "compared recorded value"
""")
        env = self.env(PATH=self.bin + os.pathsep + os.defpath)
        if width > 1:
            self.fm("lane", "max", str(width), env=env)
        ids = []
        for i in range(1, n + 1):
            tid = f"T-{i:04}"
            task = json.loads(self.fm("task", "new", f"Repair fixture {i}", "--type", "FIX", "--tier", "S", "--scope", f"sample-{tid}",
                                     "--ac", f"green value :: grep -qx green sample-{tid}", "--step", "fix it",
                                     "--json", env=env).stdout)
            self.assertEqual(task["id"], tid)
            ids.append(tid)
        run = None
        try:
            start = time.monotonic()
            run = self.fm("run", "--parallel", str(width), "--max", str(n), timeout=30 + n * 12, env=env, check=False)
            duration = time.monotonic() - start
            self.assertEqual(run.returncode, 0, "run exit")
            return self._check(project, ids, n, width, duration)
        except BaseException:
            if self.evidence:
                self.keep_evidence(project, ids, run)
            raise

    def _check(self, project, ids, n, width, duration):
        events = [json.loads(line) for line in Path(project.dir, "ledger.jsonl").read_text().splitlines()]
        result = counts(events, root=self.repo)
        running = peak = 0
        for event in events:
            if event["event"] in ("run_lane", "run_serial"):
                running += 1
                peak = max(peak, running)
            elif event["event"] == "run_session":
                running -= 1
        self.assertEqual(running, 0)
        self.assertLessEqual(peak, width)
        for key in ("sessions", "launches", "done", "verified"):
            self.assertEqual(result[key], n, key)
        self.assertEqual(result["launch_cohort"]["verified"], n)
        self.assertEqual(result["worker_runtime"]["stops"], {"exited": n})
        for key in ("stalled", "retries", "unmatched_launches", "last_blocks"):
            self.assertFalse(result[key], key)
        for tid in ids:
            b = c.find_brief(project, tid)
            self.assertEqual(b.status, "done")
            self.assertEqual(b.red_green_cmd(), f"grep -qx green sample-{tid}")
            content = subprocess.check_output(["git", "show", f"HEAD:sample-{tid}"], cwd=self.repo)
            self.assertEqual(content, b"green\n")
        return duration, peak


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=2)
    parser.add_argument("--batch", type=int, default=25, help="Use a fresh fixture for each batch")
    parser.add_argument("--width", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--evidence", default=os.path.expanduser("~/.cache/claude-ops/trial/evidence"),
                        help="Folder a short or failing batch leaves its ledger and report in ('' keeps nothing)")
    args = parser.parse_args()
    if args.count < 1 or not 1 <= args.batch <= 100:
        parser.error("positive count and batch size 1–100 required")
    Trial.evidence = args.evidence and os.path.abspath(args.evidence)  # resolved before HOME moves to the fixture
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="sampo-trial-") as root:
        os.environ.clear()
        os.environ.update(HOME=root, PATH=os.defpath, LANG="C.UTF-8", TMPDIR=root, XDG_RUNTIME_DIR=root,
                          GIT_CONFIG_NOSYSTEM="1", SAMPO_SLOTS="1")
        tempfile.tempdir = root
        for i in range(0, args.count, args.batch):
            n = min(args.batch, args.count - i)
            case = Trial()
            case.batch = i // args.batch + 1
            try:
                case.setUp()
                elapsed, peak = case.exercise(n, args.width)
            finally:
                case.doCleanups()
            print(json.dumps(dict(fixtures=i+n, width=args.width, peak=peak, batch=n, worker_seconds=round(elapsed, 3),
                                  wall_seconds=round(time.monotonic() - start, 3))), flush=True)


if __name__ == "__main__":
    main()
