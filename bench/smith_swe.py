"""A local model on fresh public tasks whose results for the leading models are published (the SWE-rebench leaderboard).

Each task is a real issue in a public repository, with the image that holds its tree and its installed requirements. The
model works in a container of that image without network (smith_repo's loop: three tools, then a fresh context that tries
the change). What it leaves is one patch. `--score` lays each patch over a new container, puts the hidden tests in place
and runs them. `fetch` keeps what a solver may see (tasks-MONTH.json) apart from the answers (keys-MONTH.json); only the
grader opens the second.
"""
import argparse
import concurrent.futures
import contextlib
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import uuid

import smith_native as native
import smith_repo as repo

ROOT, ENV = "/testbed", "/opt/conda/envs/testbed"  # where these images keep the repository, and the Python that has its requirements
SECONDS = 3000  # for one attempt at a task
JUDGE_SECONDS = 1800
MOST = 64 << 20  # bytes of one command's output that this process reads: the end of it
SEEN = ("instance_id", "repo", "base_commit", "problem_statement", "docker_image", "created_at")
SOURCE = "https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard"


JUDGE = """Several people solved the same issue separately, each without seeing the others. You decide whose change goes in. The repository, as it was
before any change, is at {root}, in a sandbox without network. Their patches are /tmp/candidates/1.patch, 2.patch and so on. Use the tools.
1. Before you open a patch, settle from the issue, the project's docs, its code and its tests exactly what must happen: the values returned,
   the names, the messages, which cases. Where the issue uses one of the project's own words, look up what that word means here.
2. Write a script or test in /tmp that checks this, the reported case first.
3. For each patch: `git apply` it, run your check and the existing tests of that area, note the result, then `git stash -u && git stash drop`.
4. Then read the patches. Wherever two of them behave differently, that difference is the question: run both on that case, and decide by the
   issue's words and the project's own ways which one its maintainers would take. The majority is no proof. A narrow fix that leaves the
   same fault in a sibling place loses to one that covers it; a change that alters what nobody asked about loses too.
Answer without a tool call: two or three sentences of reasons, then a last line BEST: and the number."""


def docker(*argv, stdin=None, timeout=120):
    return subprocess.run(["docker", *argv], input=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)


def drop(*argv):
    """A clean-up call: a docker that doesn't answer leaves something behind, and never costs the answer that is there."""
    with contextlib.suppress(subprocess.TimeoutExpired):
        docker(*argv)


BROKEN = (OSError, RuntimeError, TimeoutError, ValueError, http.client.HTTPException)  # a server that went away, or an answer cut or garbled
SMALL = 20 << 20  # a new file up to this size can be part of an answer


class Box:
    """The repository inside a container that has no network and nothing of this machine."""
    root = ROOT

    def __init__(self, image):
        self.name = f"smith-swe-{uuid.uuid4().hex[:12]}"
        try:
            got = docker("run", "-d", "--name", self.name, "--network", "none", "--cap-drop", "ALL", "--cap-add", "DAC_OVERRIDE", "--cap-add", "CHOWN",
                         "--cap-add", "FOWNER", "--cap-add", "SETUID", "--cap-add", "SETGID", "--security-opt", "no-new-privileges", "--memory", "5g",
                         "--memory-swap", "5g", "--oom-score-adj", "900", "--pids-limit", "1024", "--ulimit", "fsize=1073741824", "--cpus", "2", "--cpu-shares", "64",
                         "-e", f"PATH={ENV}/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "-e", f"CONDA_PREFIX={ENV}",
                         "-e", "CONDA_DEFAULT_ENV=testbed", "-e", "UV_OFFLINE=1", "--entrypoint", "sleep", image, "infinity")
            why = got.stdout.decode(errors="replace")[-300:] if got.returncode else None
        except subprocess.TimeoutExpired:
            why = "docker run gave no answer in time"
        if why is not None:  # docker may have made the container all the same
            self.close()
            raise RuntimeError(f"no container: {why}")

    def close(self):
        drop("rm", "-f", self.name)

    def raw(self, command, seconds=150, stdin=None):
        """(output, exit code) of a bash command at the repository's top; the output is cut in the container's own file."""
        argv = ["prlimit", "--fsize=268435456", "docker", "exec", *(["-i"] if stdin is not None else []), "-w", ROOT, self.name, "timeout", "-k", "5", str(seconds), "bash", "-c", command]
        with tempfile.TemporaryFile() as given, tempfile.TemporaryFile() as said:  # files: a flood never fills this process
            given.write(stdin or b"")
            given.seek(0)
            try:
                code = subprocess.run(argv, stdin=given, stdout=said, stderr=subprocess.STDOUT, timeout=seconds + 60).returncode
            except subprocess.TimeoutExpired:
                return b"", 124
            size = said.seek(0, 2)
            said.seek(max(0, size - MOST))
            return said.read(), code

    def bash(self, command, seconds=150):
        out = f"/tmp/.said-{uuid.uuid4().hex[:8]}"
        # bash -c sees the command alone; its output goes to a file, so a flood stays in the container
        _, code = self.raw(f"bash -c {shlex.quote(command)} > {out} 2>&1 < /dev/null", seconds)
        size, head, tail = f"$(stat -c %s {out})", repo.OUTPUT * 2 // 3, repo.OUTPUT // 3
        text, _ = self.raw(f'n={size}; if [ "$n" -le {repo.OUTPUT} ]; then cat {out}; else head -c {head} {out}; printf "\\n[... %s bytes left out ...]\\n" '
                           f'"$((n - {repo.OUTPUT}))"; tail -c {tail} {out}; fi; rm -f {out}', 30)
        return text.decode(errors="replace") + f"\n[exit {code}{': stopped after ' + str(seconds) + ' s' if code == 124 else ''}]"

    def names(self, path):
        return self.raw(f"test ! -d {shlex.quote(path)}", 20)[1] == 0

    def read(self, path):
        text, code = self.raw(f"test -f {shlex.quote(path)} && test $(stat -Lc %s -- {shlex.quote(path)}) -lt 8000000 && cat -- {shlex.quote(path)} 2>/dev/null", 30)
        return None if code else text.decode(errors="surrogateescape")

    def write(self, path, text):
        q = shlex.quote(path)
        self.raw(f'mkdir -p -- "$(dirname -- {q})" && cat > {q}', 30, stdin=text.encode(errors="surrogateescape"))

    @contextlib.contextmanager
    def copy(self):
        tag = f"smith-swe-copy:{uuid.uuid4().hex[:12]}"
        box = None
        try:
            try:
                failed = docker("commit", self.name, tag, timeout=600).returncode
            except subprocess.TimeoutExpired:
                failed = True
            if failed:
                raise RuntimeError("the container could not be copied")
            box = Box(tag)
            yield box
        finally:
            if box:
                box.close()
            drop("rmi", "-f", tag)

    def patch(self, base):
        """Everything that differs from the commit the task starts at, new files too, as one patch."""
        diff = f"git -c core.fileMode=false diff --binary --no-ext-diff --no-color {shlex.quote(base)}"
        out, code = self.raw(f"git add -A -N . && {diff}", 120)
        if code:  # a file past the size limit ended git add once, and 45 minutes of work with it: name each new file that is no giant
            out, code = self.raw("git ls-files -z -o --exclude-standard | while IFS= read -r -d '' f; do "
                                 f"{{ [ ! -L \"$f\" ] && [ \"$(stat -c %s -- \"$f\")\" -gt {SMALL} ]; }} || git add -N -- \"$f\"; done > /dev/null 2>&1; {diff}", 120)
        if code:
            raise RuntimeError(f"no patch: {out[-300:]!r}")
        return out


@contextlib.contextmanager
def opened(image):
    box = Box(image)
    try:
        yield box
    finally:
        box.close()


def have(image):
    if docker("image", "inspect", image).returncode:
        got = docker("pull", "-q", image, timeout=1800)
        if got.returncode:
            raise RuntimeError(f"no image: {got.stdout.decode(errors='replace')[-300:]}")


def prepare(box):
    """The tree at its start, with no branch, tag or log that names a later commit, and no such commit left in the store; what the
    image left changed belongs to the start."""
    out, code = box.raw(f"git config --global --add safe.directory {ROOT}; git config --global user.email a@example.com; git config --global user.name a; "
                        f"git checkout -q --detach HEAD && git for-each-ref --format='delete %(refname)' | git update-ref --stdin; "
                        f"rm -rf .git/logs .git/FETCH_HEAD .git/ORIG_HEAD .git/objects/pack/*.keep; rm -f /issue.md; "  # gc leaves a kept pack as it is
                        f"git add -A && git -c gc.auto=0 -c maintenance.auto=false commit -q --no-verify --allow-empty -m start && git reflog expire --expire=now --all && git gc -q --prune=now && git rev-parse HEAD", 900)
    start = out.decode(errors="replace").strip().split("\n")[-1]
    if code or not re.fullmatch(r"[0-9a-f]{40,64}", start):
        raise RuntimeError(f"the tree has no clean start: {start[-300:]}")
    return start


def results(log):
    """{test: status} from pytest -rA's short summary, read as the leaderboard's own parser does."""
    said = {}
    for line in log.split("\n"):
        if m := re.match(r"(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\s", line):
            words = (line.replace(" - ", " ") if m[1] == "FAILED" else line).split()
            if len(words) > 1:
                said[words[1]] = m[1]
    return said


def grade(task, key, patch):
    """Whether the hidden tests pass once the patch is in a new container: the ones it had to fix and the ones it had to keep."""
    with opened(task["docker_image"]) as box:
        prepare(box)
        if patch.strip():
            out, code = box.raw("cat > /tmp/answer.patch && git apply --whitespace=nowarn /tmp/answer.patch", 60, stdin=patch)
            if code:
                return dict(resolved=False, why="the patch does not apply: " + out.decode(errors="replace")[-300:])
        hidden = key["test_patch"].encode()
        files = sorted(set(re.findall(r"^(?:---|\+\+\+) [ab]/(.+?)\s*$", key["test_patch"], re.M)))
        for name in files:  # the hidden tests replace whatever the answer did to those files
            q = shlex.quote(name)
            box.raw(f"git cat-file -e HEAD:{q} 2>/dev/null && git checkout -q HEAD -- {q} || rm -f -- {q}", 30)
        out, code = box.raw("cat > /tmp/tests.patch && git apply --whitespace=nowarn /tmp/tests.patch", 60, stdin=hidden)
        if code:
            return dict(resolved=False, why="the hidden tests do not apply: " + out.decode(errors="replace")[-300:])
        config = key["install_config"]
        out, code = box.raw(config["test_cmd"], 1800)
    said = results(out.decode(errors="replace"))
    lists = {k: json.loads(key[k]) if isinstance(key[k], str) else key[k] for k in ("FAIL_TO_PASS", "PASS_TO_PASS")}
    lost = {k: [t for t in v if said.get(t) not in ("PASSED", "XFAIL")] for k, v in lists.items()}
    why = "" if not any(lost.values()) else f"exit {code}; " + json.dumps({k: v[:5] for k, v in lost.items()})[:600] + "\n" + out.decode(errors="replace")[-1500:]
    if not lists["FAIL_TO_PASS"]:  # nothing to fix: an untouched tree would pass
        why = "FAIL_TO_PASS is empty: no test shows that the issue is solved\n" + why
    return dict(resolved=not why, fixed=[len(lists["FAIL_TO_PASS"]) - len(lost["FAIL_TO_PASS"]), len(lists["FAIL_TO_PASS"])],
                kept=[len(lists["PASS_TO_PASS"]) - len(lost["PASS_TO_PASS"]), len(lists["PASS_TO_PASS"])], why=why)


def fetch(folder, months):
    """The tasks of these months, in two files each. Needs duckdb: uv run --no-project --with duckdb python3 bench/smith_swe.py ..."""
    import urllib.request
    import duckdb
    tree = json.load(urllib.request.urlopen(SOURCE.replace("/datasets/", "/api/datasets/") + "/tree/main/data", timeout=60))
    for month in months:
        files = [f"{SOURCE}/resolve/main/{x['path']}" for x in tree if f"/{month}-" in x["path"]]
        db = duckdb.connect()
        db.execute("INSTALL httpfs; LOAD httpfs")
        got = db.execute("SELECT * FROM read_parquet(?)", [files])
        names = [d[0] for d in got.description]
        rows = [dict(zip(names, r)) for r in got.fetchall()]
        for name, pick in (("tasks", SEEN), ("keys", [k for k in names if k not in SEEN or k == "instance_id"])):
            (folder / f"{name}-{month}.json").write_text(json.dumps([{k: r[k] for k in pick} for r in rows], default=str))
        print(month, len(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", type=Path, help="where tasks-MONTH.json and keys-MONTH.json are")
    parser.add_argument("month", nargs="+")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--only", nargs="*", default=())
    parser.add_argument("--part", default="0/1", help="K/N: every Nth task from the Kth on, so that several runs share a month")
    parser.add_argument("--tries", type=int, default=1, help="separate attempts at a task, of which a fresh context picks one")
    parser.add_argument("--minutes", type=int, default=SECONDS // 60, help="for one attempt at a task")
    parser.add_argument("--mixed", action="store_true", help="the tasks in an order that has nothing to do with their projects")
    parser.add_argument("--plain", action="store_true", help="the same model and tools without the method, for comparison")
    parser.add_argument("--limit", type=int, default=10**6)
    parser.add_argument("--model", default="")
    parser.add_argument("--url", default="", help="the user's own model server, https and ending in /v1")
    parser.add_argument("--score", action="store_true", help="grade the saved answers; no model is asked")
    parser.add_argument("--control", action="store_true", help="grade the untouched tree and the real change, to prove the grader")
    parser.add_argument("--drop-images", action="store_true", help="remove an image after its task")
    args = parser.parse_args()
    os.umask(0o077)
    if args.fetch:
        return fetch(args.folder, args.month)
    k, n = map(int, args.part.split("/"))
    config, rows = dict(model=args.model, url=args.url, temperature=0.2, seed=42, plain=args.plain, minutes=args.minutes), []
    tasks = [(m, t) for m in args.month for t in json.loads((args.folder / f"tasks-{m}.json").read_text())]
    keys = {x["instance_id"]: x for m in args.month for x in json.loads((args.folder / f"keys-{m}.json").read_text())} if args.score or args.control else {}
    if args.mixed:  # by a hash of the name: whatever part of a month is done so far is a fair sample of it
        tasks.sort(key=lambda x: hashlib.sha256(x[1]["instance_id"].encode()).digest())
    for month, task in tasks[k::n][:args.limit]:
        name = task["instance_id"]
        if args.only and name not in args.only:
            continue
        if not re.fullmatch(r"\w[\w.-]*", name):  # it names a folder
            raise SystemExit(f"not a task's name: {name!r}")
        image = task["docker_image"]
        if not isinstance(image, str) or not re.fullmatch(r"[A-Za-z0-9][\w.:/@-]*", image, re.A):  # it goes to docker, where a leading - is an option
            raise SystemExit(f"not an image's name: {image!r}")
        place = args.evidence / month / name
        done = place / ("control.json" if args.control else "score.json" if args.score else "run.json")
        if done.exists():
            rows.append(json.loads(done.read_text()))
            continue
        if args.score and not (place / "run.json").exists():
            continue
        row = dict(task=name)
        try:
            have(task["docker_image"])
            if args.control:
                key = keys[name]
                place.mkdir(parents=True, exist_ok=True)
                before, after = grade(task, key, b""), grade(task, key, key["patch"].encode())
                row.update(untouched=before["resolved"], real=after["resolved"], usable=after["resolved"] and not before["resolved"], why=after["why"][-700:])
            elif args.score:
                row.update(grade(task, keys[name], (place / "answer.patch").read_bytes()))
            else:
                row.update(work(task, place, config, args.tries))
        except (*BROKEN, subprocess.SubprocessError) as e:
            row.update(error=str(e)[:300])
        if not row.get("error"):
            done.write_text(json.dumps(row))
        if args.drop_images:
            drop("rmi", task["docker_image"])
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if k != "why"}), flush=True)
    if args.score:
        print(json.dumps(dict(tasks=len(rows), resolved=sum(bool(r.get("resolved")) for r in rows))))
    if args.control:
        print(json.dumps(dict(tasks=len(rows), usable=sum(bool(r.get("usable")) for r in rows))))


class Record:
    """What one conversation writes down: its events in a file, and what it spent."""
    def __init__(self, path):
        self.began, self.stream, self.spent = time.monotonic(), path.open("w"), dict(calls=0, input_tokens=0, output_tokens=0)

    def __call__(self, row):
        print(json.dumps(dict(row, at=round(time.monotonic() - self.began, 1))), file=self.stream, flush=True)
        if row["event"] == "answer":
            self.spent["calls"] += 1
            self.spent["input_tokens"] += row["input_tokens"]
            self.spent["output_tokens"] += row["output_tokens"]


def attempt(task, place, ask, n, plain=False, seconds=SECONDS):
    """One separate try at a task: how it ended and what it spent. Its patch is saved as answer-N.patch."""
    log = Record(place / f"events-{n}.jsonl")
    with opened(task["docker_image"]) as box:
        start_at = prepare(box)
        try:
            terminal = repo.solve(task["problem_statement"], box, ask, log, seconds=seconds, seed=42 + 5000 * n, temperature=0.2 if n == 0 else 0.7, plain=plain)
        except BROKEN as e:
            terminal = "error"
            log(dict(event="error", error=str(e)[:300]))
        (place / f"answer-{n}.patch").write_bytes(box.patch(start_at))
    return dict(terminal=terminal, **log.spent)


def pick(task, place, ask, patches):
    """The number of the patch that a fresh context takes after trying each; the first when it names none."""
    log = Record(place / "events-judge.jsonl")
    with opened(task["docker_image"]) as box:
        prepare(box)
        for n, patch in enumerate(patches, 1):
            box.raw(f"mkdir -p /tmp/candidates && cat > /tmp/candidates/{n}.patch", 60, stdin=patch)
        messages = [dict(role="system", content=JUDGE.replace("{root}", ROOT)),
                    dict(role="user", content=f"The issue\n{task['problem_statement'].strip()}\n\nThere are {len(patches)} patches.")]
        end = time.monotonic() + JUDGE_SECONDS
        try:
            got = repo.talk(messages, box, ask, log, end - 90, time.monotonic, 60, "judge", 9000)
            if "BEST" not in got.get("reply", ""):
                messages.append(dict(role="user", content="Stop here and decide with what you have seen. End with the line BEST: and the number."))
                got = ask(repo.trim(messages), max(60, end - time.monotonic()), temperature=0.2, seed=9999, effort="low")
                log(dict(event="answer", kind="judge", **got))
        except BROKEN as e:
            got = {}
            log(dict(event="error", error=str(e)[:300]))
    said = re.findall(r"BEST\W+(\d+)", got.get("reply", ""))
    best = int(said[-1]) if said and 1 <= int(said[-1]) <= len(patches) else 1
    return best, log.spent


def work(task, place, config, tries=1):
    """One task, from its issue to a saved patch: of one attempt, or of the one picked among several."""
    shutil.rmtree(place, ignore_errors=True)
    place.mkdir(parents=True)
    start = time.monotonic()

    def ask(messages, seconds, **options):
        return native.lan_call(config, messages, seconds, **options)
    with concurrent.futures.ThreadPoolExecutor(tries) as pool:
        ended = list(pool.map(lambda n: attempt(task, place, ask, n, config.get("plain", False), config.get("minutes", SECONDS // 60) * 60), range(tries)))
    spent = [{k: v for k, v in x.items() if k != "terminal"} for x in ended]
    patches = [(place / f"answer-{n}.patch").read_bytes() for n in range(tries)]
    real = [n for n in range(tries) if patches[n].strip() and patches[n] not in patches[:n]]
    best = real[0] if real else 0
    if len(real) > 1:
        chosen, more = pick(task, place, ask, [patches[n] for n in real])
        best = real[chosen - 1]
        spent.append(more)
    (place / "answer.patch").write_bytes(patches[best])
    return dict(terminal=[x["terminal"] for x in ended], picked=best, of=len(real), seconds=round(time.monotonic() - start),
                **{k: sum(x[k] for x in spent) for k in spent[0]})


if __name__ == "__main__":
    main()
