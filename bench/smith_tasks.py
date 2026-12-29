"""Run full Ledger tasks through Smith on a local Ollama model, then independently test the resulting package.

Linux with Landlock. Run from the repository root with PYTHONPATH=plugin/lib.
Only use on a disposable development machine suitable for running model-written code.
"""
import argparse
import http.client
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

from sampo import callcards, core, models, smith, smithbench

sys.path.insert(0, str(Path(__file__).resolve().parent / "spec-suite"))
import hard  # noqa: E402
import queue_suite  # noqa: E402

VERIFY = "python3 -m unittest discover -s tests"
SECONDS = 360
# Leave time for startup, unwinding and a terminal event before the outer hard stop.
WORKER_SECONDS = SECONDS - 10
STEPS = 32
EXAMPLES = {
    "alignment": """
        from ledger import text
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            self.assertEqual(text.pad("a", 3, text.RIGHT), "  a")
            self.assertEqual(text.pad("a", 3), "a  ")
        with self.assertWarns(DeprecationWarning):
            self.assertEqual(text.pad("a", 3, "center"), " a ")
    """,
    "wrap": r"""
        from ledger.text import wrap
        self.assertEqual(wrap("one\n\n\ntwo", 10), ["one", "", "two"])
        self.assertEqual(wrap("- item one two", 8, indent="  ", first_indent=""), ["- item", "  one", "  two"])
        self.assertEqual(wrap("a supercalifragilistic b", 5), ["a", "super", "calif", "ragil", "istic", "b"])
    """,
    "interval": """
        from ledger.interval import Interval
        from fractions import Fraction
        self.assertEqual(Interval(-2, 3) ** 2, Interval(0, 9))
        self.assertEqual(1 / Interval(2, 3), Interval(Fraction(1, 3), Fraction(1, 2)))
        self.assertEqual(Interval(1, 2) & Interval(2, 3), Interval(2))
    """,
}


def example(name):
    return "import unittest\n\nclass Examples(unittest.TestCase):\n    def test_example(self):\n" + EXAMPLES[name].rstrip() + "\n"


def cases():
    return {t["name"]: t for t in queue_suite.TASKS if t["name"] in EXAMPLES}


def local_id(name):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=10)
    try:
        conn.request("GET", "/api/tags")
        installed = json.loads(conn.getresponse().read())["models"]
    finally:
        conn.close()
    for model in installed:
        if (model["name"] == name and not model.get("remote_host") and not model.get("remote_model")
                and "cloud" not in name.lower() and model.get("size", 0) > 0):
            return model["digest"][:12]
    raise SystemExit(f"Specify an installed local model tag, including its version. Could not find {name!r}.")


def package(repo):
    """Take only the flat Python package, including new modules and accounting for deletions."""
    folder = repo / "ledger"
    if folder.is_symlink() or not folder.is_dir() or repo.is_symlink():
        raise ValueError("missing package or linked directory")
    files = {}
    for path in sorted(folder.glob("*.py")):
        if not path.stem.isidentifier() or len(files) >= 64:
            raise ValueError("unexpected package layout")
        with core.open_regular(path) as f:
            data = f.read(512 * 1024 + 1)
        if len(data) > 512 * 1024:
            raise ValueError("oversized module")
        files["ledger/" + path.name] = data.decode()
    return files


# Independent test discovery in a read-only tree. A zero exit on zero tests, skips or truncated output fails.
RUNNER = """
import sys, unittest
sys.path.insert(0, ".")
suite = unittest.defaultTestLoader.discover("tests")
result = unittest.TextTestRunner().run(suite)
if not result.testsRun or result.skipped or not result.wasSuccessful():
    sys.exit(1)
print("passed", result.testsRun)
"""


def verify(source, tests, timeout=20):
    with tempfile.TemporaryDirectory(prefix="smith-grade-") as temp:
        tree = Path(temp) / "tree"
        scratch = Path(temp) / "scratch"
        (scratch / "tmp").mkdir(parents=True)
        smithbench._write(tree, {**source, **tests})
        result = callcards._spawn([sys.executable, "-I", "-B", "-c", RUNNER], str(tree), "",
                                  callcards._system_reads() + [str(tree)], [], str(scratch), timeout)
        if result["jail"]:
            raise RuntimeError(result["jail"])
        passed = (result["rc"] == 0 and not result["timed_out"] and not result["over"]
                  and bool(re.fullmatch(r"passed [1-9]\d*\n", result["out"])))
        detail = (result["err"] + "\n" + result["out"]).strip().replace(str(tree), ".")
        if result["timed_out"]:
            detail += "\nCheck timed out. Look for a non-terminating loop."
        if result["over"]:
            detail += "\nCheck exceeded the output limit."
        return passed, detail[-3500:]


def check(source, tests):
    return verify(source, tests)[0]


BASE = {p: s for p, s in hard.BASE_FILES.items() if p.startswith("ledger/")}
TESTS = {p: s for p, s in hard.BASE_FILES.items() if p.startswith("tests/")}


def regressions(name):
    """Two expectations in the old suite explicitly change under the wrap specification."""
    tests = dict(TESTS)
    if name == "wrap":
        tests["tests/test_text.py"] = tests["tests/test_text.py"].replace(
            '["a", "supercalifragilistic", "b"]', '["a", "super", "calif", "ragil", "istic", "b"]')
        tests["tests/test_invoice.py"] = tests["tests/test_invoice.py"].replace(
            '"Payable within 30 days to account DE89370400440532013000.",',
            '"  Payable within 30 days to account DE89370400440532013000.",').replace(
            '"Thank you for your business!",', '"  Thank you for your business!",')
    return tests


def grade(source, task):
    return dict(regressions=check(source, regressions(task["name"])),
                example=check(source, {"tests/test_contract.py": example(task["name"])}),
                held_out=check(source, {task["hidden"]: task["tests"]}))


def calibrate(task):
    """Check both ends of the grade without calling a model or writing a reference into a run."""
    if grade(BASE, task) != dict(regressions=task["name"] != "wrap", example=False, held_out=False):
        raise RuntimeError("starting package did not have the expected failures")
    reference = dict(BASE)
    for name, edits in task["files"].items():
        if isinstance(edits, str):
            reference[name] = edits
        else:
            for old, new in edits:
                if old not in reference[name]:
                    raise RuntimeError("reference edit no longer applies")
                reference[name] = reference[name].replace(old, new)
    if not all(grade(reference, task).values()):
        raise RuntimeError("reference solution failed")


def score(repo, task, mode, model, digest, events, rc, timed_out):
    end = smithbench._terminal(events)
    timed_out = timed_out or (end.get("event") == "error" and
                              str(end.get("text", "")).startswith("fm code: stopped: out of time (--deadline "))
    tokens = [e for e in events if e["event"] == "tokens"]
    closed = rc == 0 and not timed_out and end.get("event") == "closed" and not end.get("more")
    try:
        source = package(repo)
    except (OSError, ValueError):
        source = {}
    checks = grade(source, task) if source else dict(regressions=False, example=False, held_out=False)
    changed = bool(source and source != BASE)
    return dict(task=task["name"], mode=mode, model=model, local_id=digest, exit_code=rc,
                terminal="timeout" if timed_out else end.get("event", "interrupted"),
                changed=changed, **checks, passed=bool(closed and changed and all(checks.values())),
                calls=len(tokens), input_tokens=sum(t["call_in"] for t in tokens),
                output_tokens=sum(t["call_out"] for t in tokens))


def run(work, model, digest, task, mode, evidence=None):
    repo, home, state = work / "repo", work / "home", work / "foreman"
    profile = dict(kind="openai", model=model, base_url="http://127.0.0.1:11434/v1",
                   context=32768, tools=True, think=False, own=True)
    config = dict(default="local-eval", profiles={"local-eval": profile})
    smithbench._write(state, {"models.json": json.dumps(config)})
    smithbench._write(home, {".gitconfig": smithbench.GITCONFIG})
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), FOREMAN_HOME=str(state), TMPDIR=str(work),
               GIT_CONFIG_GLOBAL=str(home / ".gitconfig"), FOREMAN_INHIBITED="1", FM_BENCH_SEED=str(work),
               FOREMAN_LOCAL_ONLY="1", SAMPO_LOCAL_ONLY="1")
    files = dict(hard.BASE_FILES)
    flags = []
    if mode == "example":
        files.update(regressions(task["name"]))
        files["tests/test_contract.py"] = example(task["name"])
        flags = ["--verify", VERIFY]
    smithbench._write(repo, files)
    for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "starting tree"]):
        subprocess.run(["git", *args], cwd=repo, env=env, check=True)
    smithbench.as_worktree(str(repo))
    paths, note = smith.worker_confinement(str(repo))
    if paths is None:
        raise RuntimeError(note)
    argv = [sys.executable, smithbench.FM, "code", task["message"].strip(), *flags, "--model", "local-eval",
            "--json", "--max-steps", str(STEPS), "--deadline", str(WORKER_SECONDS),
            "--stale-ok", "a throwaway repository for local evaluation"]
    timed_out = False
    # Keep events outside the worker's writable tree, including interrupted trials.
    trace = work if evidence is None else evidence
    with (trace / "events").open("x") as out, (trace / "error").open("x") as err:
        proc = subprocess.Popen(argv, cwd=repo, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                start_new_session=True)
        try:
            proc.wait(SECONDS)
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            if proc.poll() is None:
                core.kill_group(proc)
                proc.wait()
            smithbench.kill_marked(str(work))
    events = list(smithbench._events((trace / "events").read_text(errors="replace")))
    return score(repo, task, mode, model, digest, events, proc.returncode, timed_out)


def main():
    tasks = cases()
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--model", help="Installed local Ollama tag")
    group.add_argument("--self-test", action="store_true", help="Check the grader against the starting and reference code")
    parser.add_argument("--allow-local-eval", action="store_true",
                        help="Allow this local benchmark even when normal local inference is switched off")
    parser.add_argument("--evidence", type=Path, help="New private folder for raw traces and per-attempt scores")
    parser.add_argument("--mode", choices=["request", "example"], default="request")
    parser.add_argument("--task", choices=list(tasks), action="append", help="Repeat to select tasks. Default runs all.")
    args = parser.parse_args()
    if args.model and models.local_off() and not args.allow_local_eval:
        parser.error("local models are off. An isolated evaluation requires explicit --allow-local-eval consent.")
    digest = local_id(args.model) if args.model else None
    evidence = args.evidence
    if evidence:
        if not args.model:
            parser.error("--evidence requires a model")
        evidence.mkdir(mode=0o700, parents=True, exist_ok=False)
    for index, name in enumerate(args.task or tasks, 1):
        task = tasks[name]
        if args.self_test:
            calibrate(task)
            print(name, "grader OK")
        else:
            started = time.monotonic()
            trace = evidence / f"{index:02d}-{name}" if evidence else None
            if trace:
                trace.mkdir(mode=0o700)
            with tempfile.TemporaryDirectory(prefix="smith-task-") as temp:
                row = run(Path(temp), args.model, digest, task, args.mode, trace)
            row["elapsed_seconds"] = round(time.monotonic() - started, 3)
            if trace:
                (trace / "score.json").write_text(json.dumps(row, indent=2) + "\n")
            print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
