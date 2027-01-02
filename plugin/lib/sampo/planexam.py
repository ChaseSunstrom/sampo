"""A local model as a planner: who does what, and when, under rules that are spread over several papers (T-15519).

A made-up firm refits its workshop. The jobs, the crew and the rooms stand in one paper each, and later notes change some of them: a
job takes longer than written, one is called off, somebody is away, one job turns out to need another first. The model hands in a
plan; the marks are computed: does the plan keep every rule, and does it end as early as the best plan that a long search finds.
A plan that misses the notes breaks a rule, so nobody gets a mark for reading only the first paper.

  sampo exam plan check [--n 6]                    proves the marks: the search's plan is valid, one that overlooks the notes is not
  sampo exam plan run --model PROFILE [--n 6]      the model plans; what is broken, the hour it ends, the best hour, tokens and time
"""
import json
from pathlib import Path
import random
import re
import tempfile
import time

from sampo import core as c, sealed

METHOD = "-1"  # raised when the papers or the way of working change: each way keeps its own answers
SECONDS, TURNS, TRIES = 1800, 60, 6000
NAMES = "Ana Bo Chidi Dana Emre Farid Greta Hugo Ines Jonas Kira Lars Mina Nils Oda Petra".split()
SKILLS = ["wiring", "plumbing", "painting", "joinery", "floors"]
ROOMS = ["hall", "office", "store", "yard", "kitchen", "loft"]
WHAT = dict(wiring=["new sockets", "the lamps", "the alarm", "the fuse box"], plumbing=["the pipes", "the sink", "the boiler", "the drain"],
            painting=["the walls", "the ceiling", "the doors", "the window frames"], joinery=["the shelves", "the bench", "the cupboards", "the stairs"],
            floors=["the tiles", "the boards", "the carpet", "the skirting"])
PLAN = """You make a plan that others will work by. The papers are in /repo, in a sandbox without network; bash and python3 are there.
1. Read every paper in full, the notes last: a note changes what an earlier paper says, and a newer note changes an older one.
2. Write down all rules that hold after the notes: each job's hours, skill, room and what must be finished before it; who is away when.
3. Write a program that searches for the plan that ends earliest, and a second, separate one that checks a plan against every rule. Do not plan by hand.
   Let the search run for a few minutes with many different orders: the first valid plan is seldom the earliest.
4. Read the notes again, line by line, against the rules your checker uses.
Write /repo/plan.json as the task paper says, then answer DONE."""


def drawn(seed):
    """One refit: {files, jobs, crew, before: the rules without the notes}."""
    rng = random.Random(f"plan{seed}")
    crew = {n: dict(skills=sorted(rng.sample(SKILLS, rng.choice([2, 3]))), away=[]) for n in rng.sample(NAMES, 4)}
    for skill in SKILLS:  # everybody's work can be done by somebody
        if not any(skill in x["skills"] for x in crew.values()):
            who = rng.choice(sorted(crew))
            crew[who]["skills"] = sorted({*crew[who]["skills"], skill})
    jobs, taken = {}, set()
    for n in range(1, 15):
        while True:
            skill, room = rng.choice(SKILLS), rng.choice(ROOMS)
            what = f"{rng.choice(WHAT[skill])} in the {room}"
            if what not in taken:
                break
        taken.add(what)
        earlier = list(jobs)
        jobs[f"J{n}"] = dict(what=what, skill=skill, room=room, hours=rng.randrange(2, 9), after=sorted(rng.sample(earlier, min(len(earlier), rng.choice([0, 0, 1, 1, 2]))), key=lambda x: int(x[1:])))
    before = json.loads(json.dumps(dict(jobs=jobs, crew=crew)))
    ids = list(jobs)
    off = rng.choice([j for j in ids if not any(j in x["after"] for x in jobs.values())])
    longer, shorter = rng.sample([j for j in ids if j != off], 2)
    late = rng.choice([j for j in ids[6:] if j != off])
    need = rng.choice([j for j in ids[:ids.index(late)] if j not in jobs[late]["after"] and j != off] or [ids[0]])
    away, start = rng.choice(sorted(crew)), rng.randrange(4, 12)
    hours, wrong = jobs[longer]["hours"] + rng.randrange(2, 5), jobs[longer]["hours"] + rng.randrange(5, 8)
    less = max(1, jobs[shorter]["hours"] - 1)
    del jobs[off]
    jobs[longer]["hours"], jobs[shorter]["hours"] = hours, less
    jobs[late]["after"] = sorted({*jobs[late]["after"], need}, key=lambda x: int(x[1:]))
    crew[away]["away"] = [[start, start + 8]]
    files = {
        "task.md": "# What to hand in\n\nThe refit starts at hour 0 and runs without breaks. Give each job one person and the hour it starts, so that the last job ends as early as possible.\n\n"
                   "- A job is done by one person who has its skill, in one go.\n- A person does one job at a time.\n- In a room only one job runs at a time.\n- A job starts when all the jobs it comes after have ended, or later.\n"
                   "- Nobody works while they are away.\n- Hours are whole numbers. A job of 3 hours that starts at 5 ends at 8, and the next may start at 8.\n\n"
                   'Write plan.json: {"J1": {"who": "Name", "start": 0}, ...} with every job that is to be done and no other.\n',
        "jobs.md": "# The jobs\n\n| Job | What | Skill | Room | Hours | Comes after |\n|---|---|---|---|---|---|\n" + "".join(
            f"| {j} | {x['what']} | {x['skill']} | {x['room']} | {x['hours']} | {', '.join(x['after']) or '-'} |\n" for j, x in before["jobs"].items()),
        "crew.md": "# The crew\n\n" + "".join(f"- {n}: {', '.join(x['skills'])}\n" for n, x in crew.items()),
        "notes/1-monday.md": f"Looked at {before['jobs'][longer]['what']} again: that takes {wrong} hours, not {before['jobs'][longer]['hours']}.\n\n{before['jobs'][off]['what'].capitalize()}: the landlord does that himself. We leave it out.\n",  # example
        "notes/2-tuesday.md": f"{away} is at a course from hour {start} to hour {start + 8} and back after that.\n\nThe coffee machine is mended.\n",  # example
        "notes/3-wednesday.md": f"I was too careful on Monday: {before['jobs'][longer]['what']} takes {hours} hours.\n\n{before['jobs'][shorter]['what'].capitalize()} goes faster than I thought, {less} "  # example
                                f"hour{'s' * (less > 1)} will do.\n\nWe cannot begin with {before['jobs'][late]['what']} before {before['jobs'][need]['what']} is finished; the plan did not say so.\n"}
    return dict(files=files, jobs=jobs, crew=crew, before=before)


def broken(jobs, crew, plan):
    """Every rule the plan breaks, in words; [] when it can be worked by."""
    wrong, good = [], {}
    if not isinstance(plan, dict):
        return ["no plan"]
    for j in jobs:
        x = plan.get(j)
        if not isinstance(x, dict) or not isinstance(x.get("who"), str) or x["who"] not in crew or type(x.get("start")) is not int or x["start"] < 0:
            wrong.append(f"{j} has no person and hour")
        else:
            good[j] = (x["who"], x["start"], x["start"] + jobs[j]["hours"])
    wrong += [f"{j} is not to be done" for j in plan if j not in jobs]
    for j, (who, a, b) in good.items():
        if jobs[j]["skill"] not in crew[who]["skills"]:
            wrong.append(f"{who} can't do {j}")
        wrong += [f"{who} is away during {j}" for s, e in crew[who]["away"] if a < e and s < b]
        wrong += [f"{j} starts before {k} ends" for k in jobs[j]["after"] if k in good and good[k][2] > a]
        for k, (other, s, e) in good.items():
            if k > j and a < e and s < b:
                wrong += [f"{who} does {j} and {k} at once"] * (who == other) + [f"{j} and {k} share the {jobs[j]['room']}"] * (jobs[j]["room"] == jobs[k]["room"])
    return wrong


def ends(jobs, plan):
    return max(plan[j]["start"] + jobs[j]["hours"] for j in jobs)


def search(jobs, crew, tries=TRIES, seed=0):
    """The earliest-ending plan of many: jobs placed one by one at their first free hour, in orders that follow the longest chain, shaken."""
    rng, best, least, tail = random.Random(seed), None, None, {}
    for j in reversed(list(jobs)):
        tail[j] = jobs[j]["hours"] + max([tail[k] for k in jobs if j in jobs[k]["after"]], default=0)
    for n in range(tries):
        plan, shake = {}, rng.choice([0, 2, 5, 12]) if n else 0
        weight = {j: tail[j] + rng.uniform(0, shake) for j in jobs}
        busy, rooms = {w: [tuple(x) for x in crew[w]["away"]] for w in crew}, {}
        while len(plan) < len(jobs):
            j = max((j for j in jobs if j not in plan and all(k in plan for k in jobs[j]["after"])), key=weight.get)
            hours, ready = jobs[j]["hours"], max([plan[k]["start"] + jobs[k]["hours"] for k in jobs[j]["after"]], default=0)
            options = []
            for who in crew:
                if jobs[j]["skill"] in crew[who]["skills"]:
                    taken = busy[who] + rooms.get(jobs[j]["room"], [])
                    at = min(t for t in [ready, *(e for _, e in taken if e > ready)] if all(t >= e or t + hours <= s for s, e in taken))
                    options.append((at, len(crew[who]["skills"]) + rng.random() * shake, who))
            at, _, who = min(options)
            plan[j] = dict(who=who, start=at)
            busy[who].append((at, at + hours))
            rooms.setdefault(jobs[j]["room"], []).append((at, at + hours))
        end = ends(jobs, plan)
        if best is None or end < least:
            best, least = plan, end
    return best, least


def floor(jobs):
    """No plan ends before the longest chain of jobs that wait for each other does, nor before the fullest room is done."""
    done = {}
    for j in jobs:
        done[j] = jobs[j]["hours"] + max([done[k] for k in jobs[j]["after"]], default=0)
    return max([*done.values(), *(sum(x["hours"] for x in jobs.values() if x["room"] == r) for r in ROOMS)])


def check(made):
    """Whether the marks can be trusted: the search's plan keeps the rules, one made without the notes breaks them."""
    plan, end = search(made["jobs"], made["crew"], 300)
    blind, _ = search(made["before"]["jobs"], made["before"]["crew"], 50)
    wrong = broken(made["jobs"], made["crew"], plan) + ([] if broken(made["jobs"], made["crew"], blind) else ["the notes change nothing"])
    wrong += [] if end >= floor(made["jobs"]) else ["a plan ends before any can"]
    return dict(right=not wrong, wrong=wrong)


def work(made, here, ask, log, seconds=SECONDS, clock=time.monotonic):
    """The model's plan, and how it ended."""
    tree, tmp, idle, end = here / "repo", here / "tmp", 0, clock() + seconds
    tmp.mkdir()
    for path, text in made["files"].items():
        (tree / path).parent.mkdir(parents=True, exist_ok=True)
        (tree / path).write_text(text, encoding="utf-8")
    folder = sealed.Folder(tree, lambda work, command: sealed.jail(work, command, tmp=tmp))
    messages, ended = [dict(role="system", content=PLAN), dict(role="user", content=made["files"]["task.md"])], "idle"
    while idle < 4:
        got = sealed.talk(messages, folder, ask, log, end, clock, TURNS, "plan", 1000 + len(messages))
        if "stop" in got or re.search(r"\bDONE\b", got["reply"]):
            ended = got.get("stop", "done")
            break
        idle += 1
        messages.append(dict(role="user", content="That answer had no tool call. Take the next step with a tool, or answer DONE when plan.json is written and checked."))
    try:
        return json.loads(folder.read("plan.json") or "null"), ended
    except ValueError:
        return None, ended


def cmd(p, args):
    from sampo import cli, fence, models
    what = args.run or "check"
    if what not in ("check", "run"):
        raise cli.UsageError("sampo exam plan check | run --model PROFILE [--n 6] [--seed 0]")
    seeds, rows = range(args.seed or 0, (args.seed or 0) + (args.n or 6)), []
    if what == "check":
        rows = [dict(refit=n, **check(drawn(n))) for n in seeds]
        bad = [str(r["refit"]) for r in rows if not r["right"]]
        cli.out(args, rows, f"THE MARKS ARE WRONG on refits {', '.join(bad)}" if bad else f"the marks hold on {len(rows)} refits")
        return int(bool(bad))
    if not args.model:
        raise cli.UsageError("sampo exam plan run needs --model PROFILE")
    on, why, _ = fence.status()
    if not on:
        raise cli.UsageError(f"the plan exam works in its sandbox, and that can't start here: {why}")
    profile = models.resolve(args.model)
    _, leaves = sealed.cleared(p, profile, True)
    if not models.profile_unmetered(profile) and profile.get("own") is not True:
        raise cli.UsageError(f"{profile['name']} is a paid model: this exam runs on your own ones only")
    ask = sealed.asker(profile, p if leaves else None)
    place = Path(p.dir) / "exam" / "plan" / (re.sub(r"[^\w-]", "-", profile["name"]) + METHOD)
    for n in seeds:
        made, out = drawn(n), place / f"refit-{n}"
        kept = json.loads((out / "run.json").read_text()) if (out / "run.json").exists() else None
        if not kept or kept["ended"].startswith("error"):  # a run the server ended is made again
            out.mkdir(parents=True, exist_ok=True)
            log, began, plan = sealed.Record(out / "events.jsonl"), time.monotonic(), None
            with tempfile.TemporaryDirectory(dir=place) as d:
                try:
                    plan, ended = work(made, Path(d), ask, log)
                except (models.ModelError, OSError, RuntimeError) as e:
                    ended = f"error: {c.plain(str(e))[:200]}"
                for tree in Path(d).iterdir():
                    sealed.discard(tree)
            took, wrong = round(time.monotonic() - began), broken(made["jobs"], made["crew"], plan)
            _, best = search(made["jobs"], made["crew"])
            mine = None if wrong else ends(made["jobs"], plan)
            (out / "plan.json").write_text(json.dumps(plan))
            kept = dict(refit=n, model=profile["name"], ended=ended, seconds=took, **log.spent, broken=wrong[:8], ends=mine, best=min(best, mine or best), floor=floor(made["jobs"]))
            c.write_atomic(str(out / "run.json"), json.dumps(kept))
        rows.append(kept)
        if not args.json:
            print(json.dumps(kept), flush=True)
    valid = [r for r in rows if not r["broken"]]
    cli.out(args, rows, f"{len(valid)} of {len(rows)} plans keep every rule; {sum(r['ends'] == r['best'] for r in valid)} end as early as the best plan known")
    return 0
