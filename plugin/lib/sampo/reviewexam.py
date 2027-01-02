"""A local model as a reviewer, on real past changes of this project in which a reviewer did find faults (T-15429).

Each request is a change as it stood when its review began. The next commit of that time fixed what the review had found, and its
own tests prove that the faults were there: red before it, green with it. The model sees the change and the repository, never the
fix, and must prove each finding by a test. A finding counts when its test fails on the change and passes once the real fix is in,
so nobody's opinion is needed: not of the model, and not of whoever would mark it.

  sampo exam review gen [--n 12] [--seed 0]    builds the requests (git and tests only, no model)
  sampo exam review check                      proves the grader: the fix's own tests are found, a test that always fails is not
  sampo exam review run --model PROFILE [ID]   the model reviews; findings, what they proved, tokens and time

A finding whose test fails with the fix in place too stays unproved: a fault nobody fixed then, or none at all.
"""
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import tempfile
import time

from sampo import core as c, leadexam as lead, long, sealed

METHOD = "-1"  # raised when the way of reviewing changes: each way keeps its own answers
SECONDS, TURNS = 5400, 160
CHANGE_MAX, FIX_MAX = 60_000, 150  # characters of a change's code and tests; changed lines of its fix
FILES, TESTS = 6, 12  # of the model's: read and run at most
OWN = re.compile(r"test_review_\d{1,2}\.py")
NOT_THERE = re.compile(r"(?m)^(AttributeError|ImportError|ModuleNotFoundError|NameError|TypeError: .*(unexpected keyword|positional argument))")  # asks for a new name
REVIEW = """You review one change before it is merged. The repository is at /repo, in a sandbox without network, with the change in it as its last
commit: `git show --stat HEAD` lists it, `git show HEAD -- FILE` shows a file's part. You also get what was asked for.
A reviewer who reads and nods is worth nothing. This change has faults its author did not see: find them, and prove each one.

1. Read the request, then the whole change, then the code around each changed place: its callers, the other places that do the same thing.
2. For each changed function ask what could reach it: empty, missing, very long, unusual or hostile input; a path with a link or a space; two at
   once; a failure halfway; a second run; the case beside the one the author thought of. Ask what the change promises (its comments, its help
   text, the request) and whether that is so in every case. Try it with bash: run the function, do not only think about it.
3. For each fault that you saw happen, write a test in a file of its own, {folder}/test_review_1.py, then test_review_2.py and so on. It holds
   one unittest.TestCase class with one or two test methods, which set up what they need, call the project's code, and assert what
   should happen. It must fail now because of the fault, and pass once somebody mends the fault, however they do it: assert behaviour that
   the request or the code promises, never the name of a thing that does not exist yet. The tests beside it show how this project's are set up.
4. Run each one (cd {folder} && python3 -m unittest test_review_1) and read why it fails. An error in the test itself proves nothing.
5. At most {files} files, the worst fault first. Matters of taste, missing tests and wording are no faults. Change no other file.

When you are through, answer without a tool call: DONE, then one line per test file: what goes wrong, for whom, and where in the code."""
AGAIN = """You have looked at some of the change only. Go through its list of files and functions once more, and name to yourself the ones you have not
tried yet. Try those now, each with the inputs that its author is least likely to have thought of, and prove what goes wrong in further
test_review files as before. Read your existing tests again too: one that asserts something nobody promised should go. Then answer DONE as before."""


# ---------------------------------------------------------------- the requests

def begun(pool, commit, tasks):
    """The commit that a change started from: its own commits are those before `commit` in one line that name one of its tasks,
    or fixed an earlier review of it."""
    for row in lead.git(pool, "log", "--first-parent", "-n", "80", "--format=%H%x1f%P%x1f%s", commit).decode(errors="replace").splitlines():
        h, parents, said = row.split("\x1f")
        if " " in parents or not (tasks & set(re.findall(r"T-\d+", said))):
            return h
    return None


def code_of(pool, a, b):
    """The files between two commits without what every change touches, as (code, tests)."""
    files = [f for f in lead.git(pool, "diff", "--name-only", "-z", a, b).decode().split("\0") if f and not lead.SHARED.search(f)]
    tests = [f for f in files if f.startswith(("plugin/tests/", "tests/"))]
    return [f for f in files if f not in tests], tests


def request(p, pool, fix, subject, room):
    """One past review as a request, or the reason why it is none."""
    tasks = set(re.findall(r"T-\d+", subject))
    at = lead.git(pool, "rev-parse", fix + "^").decode().strip()
    base = begun(pool, at, tasks) if tasks else None
    if base is None or base == at:
        return "the change it reviewed is not to be told apart"
    mended, tests = code_of(pool, at, fix)
    code, _ = code_of(pool, base, at)
    size = sum(int(x) for row in lead.git(pool, "diff", "--numstat", at, fix, "--", *mended or ["."]).decode().splitlines() for x in row.split("\t")[:2] if x.isdigit())
    if not tests or not mended or not size <= FIX_MAX or not set(mended) & set(code):
        return "its fix has no tests, is large, or mends something else"
    everything, own_tests = code_of(pool, base, at)
    if len(lead.git(pool, "diff", base, at, "--", *everything, *own_tests)) > CHANGE_MAX:
        return "the change is too large"
    checks = lead.new_tests(pool, at, fix, tests)
    if not 0 < len(checks) <= 20:
        return "its fix adds no tests, or very many"
    green = lead.passing(lead.checkout(pool, fix, room / "tree"), checks)
    before = lead.put(pool, at, lead.git(pool, "diff", "--binary", at, fix, "--", *tests), "tests")
    if not green or not before:
        return "the tests of its fix do not run here"
    tree, faults = lead.checkout(pool, before, room / "tree"), []
    for test in sorted(green):
        good, said = sealed.one_test(tree, test)
        if not good and not NOT_THERE.search(said):
            faults.append(test)
    if not faults:
        return "its tests ask for new names only"
    alone = lead.git(pool, "commit-tree", at + "^{tree}", "-p", base, "-m", "The change under review").decode().strip()
    task = sorted(tasks)[0]
    name = next((x.split("\x1f")[1] for x in lead.git(pool, "log", "--reverse", "--format=%H%x1f%s", f"{base}..{at}").decode(errors="replace").splitlines()), subject)
    return dict(task=task, base=alone, fix=fix, goal=name + long._ticket(p, p.root, task), files=code, folder=os.path.dirname(tests[0]), checks=faults)


def make(p, place, pool, count, seed, say):
    log = lead.git(pool, "log", "--no-merges", "-n", "12000", "-E", "--grep=[Ff]ix review findings", "--format=%H%x1f%s").decode(errors="replace").splitlines()
    kept = [json.loads(x.read_text()) for x in place.glob("request-*/key.json")]
    seen, made, rows, left = {x["task"] for x in kept}, len(kept), [], {}
    random.Random(seed).shuffle(log)
    for row in log:
        if len(rows) >= count:
            break
        fix, subject = row.split("\x1f", 1)
        if seen & set(re.findall(r"T-\d+", subject)):  # one round of a task is one request: its rounds share their code
            continue
        try:
            got = request(p, pool, fix, subject, place / "room")
        except (RuntimeError, subprocess.SubprocessError, OSError) as e:
            got = c.plain(str(e))[:80]
        if isinstance(got, str):
            left[got] = left.get(got, 0) + 1
            continue
        made += 1
        seen.add(got["task"])
        lead.git(pool, "update-ref", f"refs/review/{made}", got["base"])
        (place / f"request-{made}").mkdir()
        (place / f"request-{made}" / "key.json").write_text(json.dumps(got, indent=1))
        rows.append(dict(request=f"request-{made}", task=got["task"], proofs=len(got["checks"])))
        say(rows[-1])
    say(dict(left_out=left))
    shutil.rmtree(place / "room", ignore_errors=True)
    return rows


# ---------------------------------------------------------------- the review and its marks

def review(key, tree, ask, log, seconds=SECONDS, clock=time.monotonic):
    """Lets the model review until it has nothing more to add, once asked to look again; how it ended."""
    end = clock() + seconds
    messages = [dict(role="system", content=REVIEW.replace("{folder}", key["folder"]).replace("{files}", str(FILES))),
                dict(role="user", content="What was asked for\n" + key["goal"] + "\n\nThe change\n" + tree.bash("git show --stat --format= HEAD | cat"))]
    ends = (AGAIN, "")
    for n, more in enumerate(ends):
        for _ in range(3):
            got = sealed.talk(messages, tree, ask, log, clock() + (end - clock()) * (0.65 if more else 1), clock, TURNS, f"look {n + 1}", 7 + 1000 * n, last=end)
            if "stop" in got or re.search(r"\bDONE\b", got["reply"]):
                break
            messages.append(dict(role="user", content="That answer had no tool call. Go on with a tool, or answer DONE with your list."))
        if more:
            messages.append(dict(role="user", content=more))
    return got.get("stop") or "done"


def written(key, tree):
    """{path: text} of the tests the model left, the first ones only."""
    top = tree.work / key["folder"]
    if top.is_symlink() or not top.resolve().is_relative_to(tree.work.resolve()) or not top.is_dir():
        return {}
    out = {}
    for name in sorted((x for x in os.listdir(top) if OWN.fullmatch(x)), key=lambda x: int(re.search(r"\d+", x)[0]))[:FILES]:
        path = f"{key['folder']}/{name}"
        real = tree._real(path)
        if real and real.is_file() and not (top / name).is_symlink() and real.stat().st_size <= 100_000:
            out[path] = real.read_text(errors="replace")
    return out


def grade(key, pool, place, files):
    """What each test shows: 'proved' (red on the change, green with the real fix, both twice), 'no fault' (green on the change) or
    'unproved' (red on both). The trees are fresh ones: nothing else that the model did to the repository counts."""
    tests = [t for path, text in files.items() for t in sorted(long._ids(text, path))][:TESTS]
    trees = {}
    for which in ("base", "fix"):
        trees[which] = lead.checkout(pool, key[which], place / f"grade-{which}")
        for path, text in files.items():
            to = trees[which] / path
            to.parent.mkdir(parents=True, exist_ok=True)
            to.unlink(missing_ok=True)
            to.write_text(text)

    def green(which, test):
        return sealed.one_test(trees[which], test)[0]
    marks = {}
    for test in tests:
        if green("base", test):
            marks[test] = "no fault"
        else:
            marks[test] = "proved" if green("fix", test) and not green("base", test) and green("fix", test) else "unproved"
    for tree in trees.values():
        sealed.discard(tree)
    return dict(found="proved" in marks.values(), proved=sum(x == "proved" for x in marks.values()), tests=len(tests), marks=marks)


NOISE = "import unittest\n\n\nclass Noise(unittest.TestCase):\n    def test_red(self):\n        self.fail('always')\n\n    def test_green(self):\n        pass\n"


def known(key, pool):
    """The fix's own test files, under the names of a model's: what a reviewer who saw every fault would have left."""
    paths = sorted({t.split("::")[0] for t in key["checks"]})[:FILES]
    return {path: lead.git(pool, "show", f"{key['fix']}:{path}").decode(errors="replace") for path in paths}


def check(key, pool, place):
    """Whether the grader tells the fix's own proofs from noise."""
    files, folder = known(key, pool), key["folder"]
    trees = {which: lead.checkout(pool, key[which], place / f"known-{which}") for which in ("base", "fix")}
    for path, text in files.items():
        (trees["base"] / path).write_text(text)
    sees = all(sealed.one_test(trees["fix"], t)[0] and not sealed.one_test(trees["base"], t)[0] for t in key["checks"])
    for tree in trees.values():
        sealed.discard(tree)
    noise = grade(key, pool, place, {f"{folder}/test_review_1.py": NOISE})
    return dict(known=sees, noise=noise["found"], right=sees and not noise["found"] and sorted(noise["marks"].values()) == ["no fault", "unproved"])


def cmd(p, args):
    from sampo import cli, fence, models
    what, only = args.run or "check", list(getattr(args, "rest", None) or [])
    if what not in lead.ACTIONS:
        raise cli.UsageError("sampo exam review gen | check | run --model PROFILE [ID...]")
    on, why, _ = fence.status()
    if not on:
        raise cli.UsageError(f"the review exam runs everything in its sandbox, and that can't start here: {why}")
    place = Path(p.dir) / "exam" / "review"
    place.mkdir(parents=True, exist_ok=True)
    pool = place.parent / "lead" / "pool"  # one copy of the history serves both exams
    if what == "gen":
        if not pool.exists():
            pool.parent.mkdir(parents=True, exist_ok=True)
            top = c._git(p.root, "rev-parse", "--show-toplevel").strip()
            lead.git(top, "clone", "-q", "--bare", "file://" + str(top), str(pool))
        rows = make(p, place, pool, args.n or 12, args.seed or 0, say=lambda row: print(json.dumps(row), flush=True))
        return cli.out(args, dict(requests=rows), f"{len(rows)} new request(s) in {place}")
    folders = sorted((x for x in place.glob("request-*") if not only or x.name in only), key=lambda x: int(x.name.split("-")[1]))
    if not folders:
        raise cli.UsageError("no such request: sampo exam review gen makes them")
    if what == "run":
        if not args.model:
            raise cli.UsageError("sampo exam review run needs --model PROFILE")
        profile = models.resolve(args.model)
        _, leaves = sealed.cleared(p, profile, True)
        if not models.profile_unmetered(profile) and profile.get("own") is not True:
            raise cli.UsageError(f"{profile['name']} is a paid model: this exam runs on your own ones only")
        ask, answers = sealed.asker(profile, p if leaves else None), place / "answers" / (re.sub(r"[^\w-]", "-", profile["name"]) + METHOD)
    rows = []
    for folder in folders:
        key = json.loads((folder / "key.json").read_text())
        with tempfile.TemporaryDirectory(dir=place) as d:
            here, tmp = Path(d), Path(d) / "tmp"
            tmp.mkdir()
            if what == "check":
                row = dict(request=folder.name, **check(key, pool, here))
            else:
                out = answers / folder.name
                kept = json.loads((out / "run.json").read_text()) if (out / "run.json").exists() else None
                if kept and not kept["ended"].startswith("error"):  # a run the server ended is made again
                    rows.append(kept)
                    continue
                out.mkdir(parents=True, exist_ok=True)
                tree = sealed.Folder(lead.opened(here, key, pool), lambda work, command, tmp=tmp: sealed.jail(work, command, tmp=tmp))
                log, began = sealed.Record(out / "events.jsonl"), time.monotonic()
                try:
                    ended = review(key, tree, ask, log)
                except (models.ModelError, OSError, RuntimeError) as e:
                    ended = f"error: {c.plain(str(e))[:200]}"
                took, files = round(time.monotonic() - began), written(key, tree)
                for path, text in files.items():
                    (out / os.path.basename(path)).write_text(text)
                row = dict(request=folder.name, reviewer=profile["name"], ended=ended, seconds=took, **log.spent, **grade(key, pool, here, files))
                c.write_atomic(str(out / "run.json"), json.dumps(row))
                sealed.discard(tree.work)
            sealed.discard(tmp)
        rows.append(row)
        if not args.json:
            print(json.dumps(row), flush=True)
    if what == "check":
        bad = [r["request"] for r in rows if not r["right"]]
        cli.out(args, rows, f"THE GRADER IS WRONG on {', '.join(bad)}" if bad else "the grader tells a proof from noise on every request")
        return int(bool(bad))
    marks = [m for r in rows for m in r["marks"].values()]
    cli.out(args, rows, f"a real fault proved in {sum(r['found'] for r in rows)} of {len(rows)} reviews; of {len(marks)} findings {marks.count('proved')} proved, "
            f"{marks.count('unproved')} unproved, {marks.count('no fault')} no fault")
    return 0
