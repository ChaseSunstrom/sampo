"""sampo lib grow: a model of the user's own thinks up library cards that are missing and writes them (T-15256).

For each area it asks for topics until a round brings almost nothing new, then writes one card for each topic. A draft has to
pass the library's own lint, its Python and JSON examples have to parse, and a fresh context that sees only the card names
every statement it holds for wrong; those are mended or taken out, and a card it still finds wrong afterwards is dropped.
What passes is staged under the state folder and read by nobody until a person or an agent moves it into the library.
A rerun goes on where the last one stopped. No Claude model is asked and nothing is fetched."""
import ast
import concurrent.futures
import contextlib
import json
import os
from pathlib import Path
import re
import threading
import time

from sampo import core as c, lib, sealed

ROUND = 40  # topics asked for at once
DRY = 6  # new ones a round must bring, or the area is done
ROUNDS = 12
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
TOPICS = """You plan a reference library for coding agents. A card is one page about one tool, library, framework, platform feature, protocol, file
format, technique or recurring task: how to verify it, test it, do it right, and the traps. Name topics that are missing.
Only things that really exist and that people use today: never invent a package, a command or a feature, and leave out what you are not
sure of. One subject each, small enough for one page: the hard parts of a big tool are cards of their own (for a database: locking, indexes,
migrations, backups). No near-duplicate of a card that exists, and no vague topic such as "best practices".
Answer with one line per topic and nothing else: name in kebab-case | title | what the card must cover that a competent engineer often
gets wrong, with the real names of the commands, functions, versions or failures."""
WRITE = """You write one reference card for coding agents. It is read in the middle of work, so every line must be true, concrete and usable as it
stands. Only what you are sure of: real commands, real flags, real function names, current major versions. Leave out what you are not sure
of; a wrong command is worse than a missing one. No filler and no advice that would fit any tool.
Answer with the card and nothing else, in exactly this form (between 1200 and 3800 characters):
---
name: {name}
title: {title}
area: {area}
tags: [three to six lowercase words]
detect: [{detect}]
related: [names of related cards from the list you are given, at most four]
---
One sentence of at most 150 characters: what this is for and what it decides.

## Verify
- `a command`: what it shows when all is well. Two to four such lines; each command can be run as it stands.

## Test first
One sentence, then one short fenced example of a test, with its language named.

## Do
- Five to eight imperative lines, each with the real name, flag or value.

## Avoid
- Four to six traps: what people do, what then happens, and what to do instead.

## Review
- [ ] Three to five things to check in a change.
detect holds signals that a repository uses it: dep:PACKAGE for a package in a manifest, file:GLOB for a telling file, ext:.EXT. Leave it
empty when there is no sure one."""
CHECK = """You are a hard and exact reviewer of a reference card for coding agents. Someone else wrote it; it may hold inventions. Go through it line by
line: does this command, flag, function, option, package, version or default exist, does it do what the line says, does the example run?
Answer with one line for each statement that is wrong, or that you can't confirm from what you know: the words of the card in quotes, then a
colon, what is wrong, and the right form if you are sure of it. Matters of style don't count. If every statement is right, answer NOTHING."""


def topics(area, have, ask, log, rounds=ROUNDS):
    """New (name, title, what) for one area, until a round brings almost nothing. Each joins `have`, so no area gets its name again."""
    found = {}
    for turn in range(rounds):
        known = sorted(n for n, _ in have.get(area, ()))
        taken = {n for rows in have.values() for n, _ in rows}
        said = ask([dict(role="system", content=TOPICS), dict(role="user", content=f"The area: {area}\nCards that exist in it: {', '.join(known)}\n\nName {ROUND} topics "
                    "that are missing. Go beyond the best-known ones: sweep the whole area, also its older, newer and rarer parts.")], 900, temperature=0.7, seed=turn, effort="low")
        new = 0
        for line in said["reply"].splitlines():
            part = [x.strip(" `*-") if n == 0 else x.strip() for n, x in enumerate(line.split("|", 2))]
            name = part[0].lower()
            if len(part) == 3 and NAME.fullmatch(name) and 2 < len(name) <= 48 and name not in taken and 2 < len(part[1]) <= 90 and part[2]:
                taken.add(name)
                found[name] = dict(area=area, name=name, title=c.plain(part[1]).replace(":", " -"), what=c.plain(part[2])[:400])
                have.setdefault(area, []).append((name, found[name]["title"]))
                log(found[name])
                new += 1
        if new < DRY:
            break
    return list(found.values())


def examples_wrong(text):
    """Why an example of the card can't run, [] when nothing speaks against it."""
    out = []
    for kind, body in re.findall(r"(?ms)^```(\w*)\n(.*?)^```", text):
        try:
            if kind.lower() in ("python", "py"):
                ast.parse(body)
            elif kind.lower() == "json":
                json.loads(body)
        except (SyntaxError, ValueError) as e:
            out.append(f"the {kind} example does not parse: {str(e)[:120]}")
    return out


def card_text(reply):
    text = re.sub(r"^```\w*\n(---.*)\n```\s*$", r"\1", reply.strip(), flags=re.S)
    return text[text.index("---"):].rstrip() + "\n" if "---" in text else text


def write(topic, near, ask, root, draft=""):
    """(the card's text or None, why not). draft: a first version that someone else wrote, held to the same tests."""
    system = WRITE.replace("{name}", topic["name"]).replace("{title}", topic["title"]).replace("{area}", topic["area"]).replace("{detect}", "")
    talk = [dict(role="system", content=system), dict(role="user", content=f"The card: {topic['title']}\nIt must cover: {topic['what']}\nCards it can be related to: {', '.join(near)}")]
    checked = False
    for turn in range(6):
        said = dict(reply=draft) if draft and not turn else ask(talk, 900, temperature=0.2, seed=turn, effort="low")
        text = card_text(said["reply"])
        talk.append(dict(role="assistant", content=said["reply"], reasoning=said.get("thinking", "")))
        wrong = lib.admit_problems(text, root, topic["area"], topic["name"]) + examples_wrong(text)
        if not wrong:
            review = [dict(role="system", content=CHECK), dict(role="user", content=text)]
            said = ask(review, 900, temperature=0.2, seed=100 + turn, effort="low")
            if not said["reply"].strip():  # all its room went into thinking, which says nothing about the card yet: it answers from its notes
                review[1] = dict(role="user", content=text + "\nYour notes from a first reading:\n" + said.get("thinking", "")[-24000:] +
                                 "\n\nEnd of the notes. Give the answer now, in the form asked for.")
                said = ask(review, 900, temperature=0.2, seed=200 + turn, effort="low", think=False)
            doubts = said["reply"].strip()
            if not doubts:
                raise ValueError("the reviewer gave no answer twice")
            if re.fullmatch(r"\W*NOTHING\b.{0,200}", doubts, re.S):
                return text, ""
            if checked and turn >= 4:
                return None, "still doubted: " + c.plain(doubts)[:300]
            checked, wrong = True, ["A reviewer doubts these. Correct each one, or take the statement out when you are not sure:", *doubts.splitlines()[:20]]
        talk = [*talk[:2], talk[-1], dict(role="user", content="Send the whole card again, mended:\n" + c.joinmore([c.fit(x, 400) for x in wrong], 21, "\n"))]
    return None, "; ".join(wrong)[:300]


def cmd(args):
    from sampo import cli, models
    if not args.model:
        raise cli.UsageError("sampo lib grow --model PROFILE [--area AREA] [-n CARDS] [--workers N]")
    profile = models.resolve(args.model)
    if not models.profile_unmetered(profile) and profile.get("own") is not True:
        raise cli.UsageError(f"{profile['name']} is a paid model: this runs on your own ones only")
    place, have = Path(os.path.abspath(args.into)) if args.into else Path(c.state_dir()) / "lib-grow", {}
    (place / "cards").mkdir(parents=True, exist_ok=True)
    for x in lib.cards():
        have.setdefault(x["dir"], []).append((x["stem"], x.get("title", "")))
    areas = [args.area] if args.area else sorted(have, key=lambda a: len(have[a]))
    if set(areas) - set(have):
        raise cli.UsageError(f"no such area; they are {', '.join(sorted(have))}")
    lock, ask = threading.Lock(), sealed.asker(profile, None)

    def rows(file):
        try:
            lines = (place / file).read_text(encoding="utf-8").split("\n")
        except FileNotFoundError:
            return []
        found = []
        for line in lines:
            with contextlib.suppress(ValueError):  # a run killed while it wrote leaves half a line, and the next one adds to it
                found.append(json.loads(line))
        return found

    def sound(x):
        """A row read back is data like any other: its names become paths."""
        return isinstance(x, dict) and x.get("area") in have and isinstance(x.get("name"), str) and NAME.fullmatch(x["name"]) and len(x["name"]) <= 48
    links = [x for x in (place / "cards", place / "topics.jsonl", place / "cards.jsonl", *(place / "cards" / a for a in have)) if x.is_symlink()]
    if links:
        raise cli.UsageError(f"{links[0]} is a link: this writes only into real folders and files of its own")
    listed, ended = [x for x in rows("topics.jsonl") if sound(x) and {"title", "what"} <= set(x)], {x["name"]: x for x in rows("cards.jsonl") if sound(x)}

    def note(file, row):
        with lock, open(place / file, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    for x in listed:
        have.setdefault(x["area"], []).append((x["name"], x["title"]))
    for file in sorted(Path(args.topics).glob("*.tsv")) if args.topics else ():  # topics someone else thought up: AREA.tsv, name TAB title TAB what
        taken = {n for names in have.values() for n, _ in names}
        for line in file.read_text(encoding="utf-8").splitlines():
            part = [x.strip() for x in line.split("\t")]
            if file.stem in have and len(part) == 3 and NAME.fullmatch(part[0]) and len(part[0]) <= 48 and part[0] not in taken and part[1] and part[2]:
                taken.add(part[0])
                listed.append(dict(area=file.stem, name=part[0], title=c.plain(part[1]).replace(":", " -")[:90], what=c.plain(part[2])[:400]))
                have[file.stem].append((part[0], part[1]))
                note("topics.jsonl", listed[-1])
    done = {x["area"] for x in rows("topics.jsonl") if isinstance(x, dict) and x.get("finished") is True and x.get("area") in have}  # one cut short is asked again
    done |= {file.stem for file in Path(args.topics).glob("*.tsv")} if args.topics else set()
    todo = [x for x in listed if x["name"] not in ended and x["area"] in areas]
    root = str(place / "cards")

    def one(topic):
        began = time.monotonic()
        try:
            draft = Path(args.drafts) / topic["area"] / (topic["name"] + ".md") if args.drafts else None
            if draft and not draft.is_file():
                return dict(name=topic["name"], area=topic["area"], waits=True)
            text, why = write(topic, [n for n, _ in have[topic["area"]]][:150], ask, root, draft.read_text(encoding="utf-8") if draft else "")
        except (models.ModelError, OSError, ValueError) as e:
            return dict(name=topic["name"], area=topic["area"], error=c.plain(str(e))[:200])  # no verdict: the next run asks again
        if text:
            to = place / "cards" / topic["area"] / (topic["name"] + ".md")
            to.parent.mkdir(exist_ok=True)
            c.write_atomic(str(to), text)
        row = dict(name=topic["name"], area=topic["area"], staged=bool(text), why=why, seconds=round(time.monotonic() - began), model=profile["name"])
        note("cards.jsonl", row)
        return row
    staged, dropped, errors, left = 0, 0, 0, args.n
    with concurrent.futures.ThreadPoolExecutor(max(1, min(8, args.workers or 1))) as pool:
        for area in areas:
            if area not in done:
                try:
                    todo += topics(area, have, ask, lambda row: note("topics.jsonl", row))
                    note("topics.jsonl", dict(area=area, finished=True))
                except (models.ModelError, OSError) as e:
                    print(f"{area}: no topics: {c.plain(str(e))[:160]}", flush=True)
            now = [x for x in todo if x["area"] == area][:left]
            left -= len(now)
            for row in (x for x in pool.map(one, now) if "waits" not in x):
                staged, dropped, errors = staged + bool(row.get("staged")), dropped + (row.get("staged") is False), errors + ("error" in row)
                print(f"{row['area']}/{row['name']}: {'staged' if row.get('staged') else row.get('error') or row['why'][:140]}", flush=True)
            if left <= 0 or errors > 20:
                break
    print(f"{staged} card(s) staged in {root}, {dropped} dropped, {errors} without an answer; "
          f"{len([x for x in todo if x['name'] not in ended]) - staged - dropped - errors} topic(s) wait")
    return 0
